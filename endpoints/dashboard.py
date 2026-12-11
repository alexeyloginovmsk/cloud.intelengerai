from flask import render_template, abort, jsonify
from flask_login import login_required

SECTIONS = {
    "home": ("Главная", "Ваше творческое пространство"),
    "studio": ("AI Studio", "Создание контента"),
    "projects": ("Проекты", "Организуйте свою работу"),
    "library": ("Библиотека", "Ваши материалы и шаблоны"),
    "brands": ("Бренд-киты", "Фирменный стиль в одном месте"),
    "editor": ("Редактор", "Работа с дизайном"),
    "calendar": ("Контент-план", "Планирование публикаций"),
    "team": ("Команда", "Совместная работа"),
    "settings": ("Настройки", "Управление рабочим пространством"),
}

def register_dashboard_routes(app):
    @app.get("/preview")
    @app.get("/preview/<section>")
    def dashboard(section="home"):
        if section not in SECTIONS:
            abort(404)
        return render_template("dashboard.html", section=section, sections=SECTIONS, preview=True)

    @app.get("/workspace")
    @app.get("/workspace/<section>")
    @login_required
    def workspace(section="home"):
        if section not in SECTIONS:
            abort(404)
        return render_template("dashboard.html", section=section, sections=SECTIONS, preview=False)

    @app.get("/api/health")
    def health():
        return jsonify(status="ok")
