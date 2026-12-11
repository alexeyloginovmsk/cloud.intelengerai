import os
from dotenv import load_dotenv
from sqlalchemy.engine import URL

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY") or None
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SQLALCHEMY_TRACK_MODIFICATIONS = False

database_url = os.getenv("DATABASE_URL")
if database_url:
    if database_url.startswith("postgres://"):
        database_url = "postgresql+psycopg://" + database_url[len("postgres://"):]
    elif database_url.startswith("postgresql://"):
        database_url = "postgresql+psycopg://" + database_url[len("postgresql://"):]
    SQLALCHEMY_DATABASE_URI = database_url
elif os.getenv("POSTGRES_PASSWORD"):
    SQLALCHEMY_DATABASE_URI = URL.create(
        "postgresql+psycopg",
        username="intelenger",
        password=os.environ["POSTGRES_PASSWORD"],
        host="127.0.0.1",
        port=5434,
        database="intelenger",
    )
else:
    # Only for the existing public UI preview; no persistent accounts.
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
