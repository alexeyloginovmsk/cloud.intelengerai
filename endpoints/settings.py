from flask import request, redirect, url_for, flash
from flask_login import login_required, current_user, fresh_login_required, logout_user
from extensions import db


def register_settings_routes(app):
    @app.post("/workspace/settings/password")
    @fresh_login_required
    def change_password():
        current = request.form.get("current_password", "")
        new = request.form.get("new_password", "")
        confirmation = request.form.get("confirm_password", "")
        if not 1 <= len(current) <= 128 or not current_user.check_password(current):
            flash("Текущий пароль указан неверно.", "error")
        elif not 12 <= len(new) <= 128 or new != confirmation:
            flash("Новый пароль: от 12 до 128 символов. Пароли должны совпадать.", "error")
        elif new == current:
            flash("Новый пароль должен отличаться от текущего.", "error")
        else:
            current_user.set_password(new)
            db.session.commit()
            logout_user()
            return redirect(url_for("login"), code=303)
        return redirect(url_for("workspace", section="settings", tab="security"), code=303)
