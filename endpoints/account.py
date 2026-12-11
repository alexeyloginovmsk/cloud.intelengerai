import re
from flask import abort, current_app, render_template, request, redirect, url_for, session
from flask_login import current_user, login_user, logout_user, login_required
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db
from models import User

# Fixed dummy hash makes unknown-account login perform comparable password work.
DUMMY_HASH = generate_password_hash("not-a-user-password", method="pbkdf2:sha256:1000000")


def register_account_routes(app):
    def available():
        return bool(current_app.config.get("ACCOUNT_ENABLED") and current_app.secret_key)

    def form_page(template, error=None, status=200):
        return render_template(template, error=error, account_enabled=available()), status

    @app.get("/")
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("workspace"))
        if request.method == "POST":
            if not available():
                abort(503)
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if len(email) > 254 or not 1 <= len(password) <= 128:
                return form_page("login.html", "Неверная почта или пароль.", 400)
            user = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()
            valid = user.check_password(password) if user else check_password_hash(DUMMY_HASH, password)
            if not user or not valid:
                return form_page("login.html", "Неверная почта или пароль.", 401)
            session.clear()
            login_user(user)
            return redirect(url_for("workspace"), code=303)
        return form_page("login.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("workspace"))
        if request.method == "POST":
            if not available():
                abort(503)
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if len(email) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
                return form_page("register.html", "Введите корректную почту.", 400)
            if not 12 <= len(password) <= 128:
                return form_page("register.html", "Пароль должен содержать от 12 до 128 символов.", 400)
            if password != request.form.get("confirm_password"):
                return form_page("register.html", "Пароли не совпадают.", 400)
            user = User(email=email)
            user.set_password(password)
            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                return form_page("register.html", "Не удалось создать аккаунт. Попробуйте войти.", 409)
            session.clear()
            login_user(user)
            return redirect(url_for("workspace"), code=303)
        return form_page("register.html")

    @app.post("/logout")
    @login_required
    def logout():
        logout_user()
        session.clear()
        return redirect(url_for("login"), code=303)
