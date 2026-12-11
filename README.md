# Intelenger AI

Local development: Docker Desktop runs PostgreSQL; Flask runs in a local virtual environment.

1. Copy .env.example to .env if it does not exist. Set POSTGRES_PASSWORD and SECRET_KEY to independently generated random values (python -c "import secrets; print(secrets.token_hex(32))").
2. Run docker compose up -d and check docker compose ps.
3. Install dependencies: python -m pip install -r requirements.txt.
4. Initialize migrations once: python -m flask --app main db init (only if migrations/ does not exist), then python -m flask --app main db migrate -m "Create users table" and python -m flask --app main db upgrade. Review and commit migrations.
5. Run python -m unittest discover -s tests -v.
6. Run python -m flask --app main run --port 0 --debug.

PostgreSQL is bound only to 127.0.0.1:5434. Without DATABASE_URL or POSTGRES_PASSWORD the app uses an ephemeral SQLite database for preview. Model tests use isolated SQLite. Do not deploy the preview as an authenticated service.

API routes remain in endpoints/. No Blueprints. Local registration, password login and POST logout are available when SECRET_KEY and PostgreSQL settings are configured and migrations applied. /workspace requires login; /preview contains only demo content. Set SESSION_COOKIE_SECURE=1 when serving HTTPS. Before public deployment, add rate limiting, email verification, password recovery, production WSGI and security review. QR, AI generation, storage and publishing are not connected yet.

## Provider and content MVP
After pulling, create and review a new Alembic migration (db migrate -m "Provider preferences and workspace items") then db upgrade. Existing local migration history must be preserved. Configure AI_ENCRYPTION_KEY using Fernet.generate_key() and restart. Managed provider uses server env AI_MANAGED_URL, AI_MANAGED_KEY, AI_MANAGED_MODEL. Only operator-approved HTTPS endpoints in AI_CUSTOM_PROVIDERS are available for custom keys. Do not configure untrusted network targets. Text generation uses OpenAI-compatible chat/completions; no images/video, provider-specific protocol, quota enforcement or production rate limits yet. Do not expose publicly until rate limits, spending limits and security review are complete. Projects, brand notes, publication drafts and text documents are private basic CRUD records; not full collaboration or graphics editing.
