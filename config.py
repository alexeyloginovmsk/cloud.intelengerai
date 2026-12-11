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

SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"
MAX_CONTENT_LENGTH = 1024 * 1024
ACCOUNT_ENABLED = bool(SECRET_KEY and (database_url or os.getenv("POSTGRES_PASSWORD")))

# Operator-approved OpenAI-compatible HTTPS base URLs, not user-supplied network targets.
AI_MANAGED_URL = os.getenv("AI_MANAGED_URL", "")
AI_MANAGED_KEY = os.getenv("AI_MANAGED_KEY", "")
AI_MANAGED_MODEL = os.getenv("AI_MANAGED_MODEL", "")
AI_CUSTOM_PROVIDERS = os.getenv("AI_CUSTOM_PROVIDERS", '{"OpenAI":"https://api.openai.com/v1"}')
AI_ENCRYPTION_KEY = os.getenv("AI_ENCRYPTION_KEY", "")
