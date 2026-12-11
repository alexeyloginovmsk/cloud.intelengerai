import config
from flask import Flask
from extensions import db, migrate, login_manager, csrf
from models import User
from endpoints.account import register_account_routes
from endpoints.dashboard import register_dashboard_routes
from endpoints.settings import register_settings_routes
from endpoints.providers import register_provider_routes
from endpoints.items import register_item_routes


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(config)
    if test_config is not None:
        app.config.update(test_config)
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    register_account_routes(app)
    register_dashboard_routes(app)
    register_settings_routes(app)
    register_provider_routes(app)
    register_item_routes(app)
    return app


@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=3000)
