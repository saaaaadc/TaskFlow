# TaskFlow 2.0
Authenticated task management REST API built with Flask, SQLAlchemy, JWT and Alembic. Supports task CRUD, priorities, dates, timestamps, search, filters, sorting and pagination. Each user sees only their own tasks.

## Windows quick start
In the project directory with the virtual environment activated:
```powershell
python -m pip install -r requirements.txt
$env:JWT_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python -m flask --app wsgi db upgrade
python -m pytest -q
python app.py
```
Open http://127.0.0.1:5000/docs (Swagger assets require internet). Register using POST /auth/register, log in with POST /auth/login, copy access_token into Swagger Authorize, then create and list tasks. Tokens expire after 15 minutes by default. Keep the secret private; set a stable secret for deployment.

## Data and compatibility
The new version uses instance/taskflow_v2.db by default, leaving the original tasks.db untouched. Old anonymous tasks are not automatically imported. API now requires authentication and GET /tasks returns a paginated object. Tests use an isolated in-memory database. Timestamps are UTC; SQLite may return them without an offset.

## PostgreSQL and deployment
Set DATABASE_URL to a PostgreSQL connection string and JWT_SECRET_KEY to a strong persistent secret. Run `python -m flask --app wsgi db upgrade` before serving. Docker: `docker build -t taskflow .` then `docker run --rm -p 8000:8000 -e JWT_SECRET_KEY -e DATABASE_URL taskflow` (export both variables first). On a Linux hosting service use `gunicorn wsgi:app --bind 0.0.0.0:$PORT` after migration. Use persistent PostgreSQL for cloud hosting; verify provider pricing and limits before creating resources. No live deployment is claimed. GitHub Actions runs pytest on push and pull requests; deployment is manual.

## Endpoints
- GET /health
- POST /auth/register and /auth/login
- GET /tasks?status=pending&priority=high&search=learn&page=1&per_page=10&sort=-created_at
- POST /tasks
- GET, PUT, DELETE /tasks/{id}
- GET /docs and /openapi.json

## Limitations
No refresh tokens, password reset, rate limiting or automatic deployment. Local development server is not intended for production. Review hosting security before public use.
