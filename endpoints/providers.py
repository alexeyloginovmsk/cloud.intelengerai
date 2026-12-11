import json
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler
from urllib.error import URLError
from cryptography.fernet import Fernet, InvalidToken
from flask import current_app, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user, fresh_login_required
from extensions import db
from models import ProviderPreference, WorkspaceItem


def provider_catalog():
    try:
        values = json.loads(current_app.config["AI_CUSTOM_PROVIDERS"])
        return {name: url for name, url in values.items()
                if isinstance(name, str) and len(name) <= 80 and isinstance(url, str)
                and valid_url(url)}
    except (ValueError, AttributeError, TypeError):
        return {}


def valid_url(url):
    try:
        parsed = urlsplit(url)
        return bool(parsed.scheme == "https" and parsed.hostname and not parsed.username
                    and not parsed.password and not parsed.query and not parsed.fragment)
    except ValueError:
        return False


def managed_ready():
    return bool(valid_url(current_app.config["AI_MANAGED_URL"])
                and current_app.config["AI_MANAGED_KEY"] and current_app.config["AI_MANAGED_MODEL"])


def cipher():
    return Fernet(current_app.config["AI_ENCRYPTION_KEY"].encode())


def preference():
    return db.session.get(ProviderPreference, current_user.id)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def generate_text(url, key, model, prompt):
    # URL is selected exclusively from operator configuration. No redirects or environment proxy.
    payload = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}],
                          "max_tokens": 1024}).encode()
    req = Request(url.rstrip("/") + "/chat/completions", data=payload,
                  headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
                  method="POST")
    with build_opener(ProxyHandler({}), NoRedirect()).open(req, timeout=30) as response:
        raw = response.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        raise ValueError("response too large")
    result = json.loads(raw)["choices"][0]["message"]["content"]
    if not isinstance(result, str) or not result.strip():
        raise ValueError("empty response")
    return result[:20000]


def register_provider_routes(app):
    @app.context_processor
    def provider_context():
        def settings_data(preview):
            pref = None if preview else preference()
            return {"catalog": provider_catalog(), "managed_ready": managed_ready(),
                    "mode": pref.mode if pref else "managed",
                    "provider": pref.provider if pref else "",
                    "model": pref.model if pref else "",
                    "has_key": bool(pref and pref.encrypted_key)}
        return {"provider_settings": settings_data}

    @app.post("/workspace/settings/provider")
    @fresh_login_required
    def save_provider():
        mode = request.form.get("mode")
        name = request.form.get("provider", "")
        model = request.form.get("model", "").strip()
        key = request.form.get("api_key", "").strip()
        target = url_for("workspace", section="settings", tab="integrations")
        pref = preference()
        if mode not in ("managed", "custom"):
            abort(400)
        if mode == "custom":
            if name not in provider_catalog() or not 1 <= len(model) <= 120 or len(key) > 4096:
                flash("Выберите провайдера и укажите модель.", "error")
                return redirect(target, code=303)
            if not key and not (pref and pref.provider == name and pref.encrypted_key):
                flash("Введите API-ключ.", "error")
                return redirect(target, code=303)
            try:
                encrypted = cipher().encrypt(key.encode()).decode() if key else pref.encrypted_key
            except (ValueError, TypeError):
                flash("Администратор должен настроить ключ шифрования.", "error")
                return redirect(target, code=303)
        else:
            name, model, encrypted = "", "", None
        if pref is None:
            pref = ProviderPreference(user_id=current_user.id)
            db.session.add(pref)
        pref.mode, pref.provider, pref.model, pref.encrypted_key = mode, name, model, encrypted
        db.session.commit()
        flash("Настройки провайдера сохранены.", "success")
        return redirect(target, code=303)

    @app.post("/api/generate/text")
    @login_required
    def generate_text_route():
        prompt = request.form.get("prompt", "").strip()
        if not 1 <= len(prompt) <= 2000:
            abort(400)
        pref = preference()
        target = url_for("workspace", section="studio")
        try:
            if pref and pref.mode == "custom":
                url = provider_catalog().get(pref.provider)
                if not url or not pref.encrypted_key:
                    raise ValueError("not configured")
                key = cipher().decrypt(pref.encrypted_key.encode()).decode()
                model = pref.model
            else:
                if not managed_ready():
                    raise ValueError("not configured")
                url, key, model = (current_app.config[k] for k in ("AI_MANAGED_URL","AI_MANAGED_KEY","AI_MANAGED_MODEL"))
            result = generate_text(url, key, model, prompt)
        except (URLError, OSError, ValueError, TypeError, KeyError, IndexError, InvalidToken):
            flash("Не удалось выполнить генерацию. Проверьте настройки провайдера.", "error")
            return redirect(target, code=303)
        item = WorkspaceItem(user_id=current_user.id, kind="text", title=prompt[:160], body=result)
        db.session.add(item)
        db.session.commit()
        return redirect(url_for("workspace", section="library"), code=303)
