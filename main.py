import config
from flask import Flask
from endpoints.account import register_account_routes
from endpoints.dashboard import register_dashboard_routes

app = Flask(__name__)
app.config.from_object(config)
register_account_routes(app)
register_dashboard_routes(app)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=3000)
