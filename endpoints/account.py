from flask import render_template

def register_account_routes(app):
    @app.get("/")
    @app.get("/login")
    def login():
        return render_template("login.html")
