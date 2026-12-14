# TaskFlow

A REST API for managing personal tasks, built using Python and Flask. Users can create accounts, manage their tasks, set priorities and track deadlines through authenticated API endpoints.

## Features

- User registration and login
- JWT-based authentication and password hashing
- Create, retrieve, update and delete tasks
- Task priorities, status and due dates
- Search, filtering, sorting and pagination
- User-specific task access
- Input validation and error handling
- Interactive Swagger API documentation

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend | Flask |
| ORM | SQLAlchemy |
| Database | SQLite, PostgreSQL support |
| Authentication | JWT |
| Database migrations | Alembic, Flask-Migrate |
| Testing | Pytest |
| API documentation | Swagger / OpenAPI |
| Containerization | Docker |
| Continuous integration | GitHub Actions |

## Project Structure

    TaskFlow/
    |-- app.py
    |-- models.py
    |-- test_app.py
    |-- wsgi.py
    |-- requirements.txt
    |-- openapi.json
    |-- docs.html
    |-- Dockerfile
    |-- migrations/
    |-- .github/workflows/
    |-- README.md

## Database Design

The application uses two tables:

- User: stores account details and hashed passwords.
- Task: stores task details, priorities, deadlines and timestamps.

Each task belongs to a user through a foreign key relationship. Authenticated users can only access their own tasks.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check API status |
| POST | /auth/register | Register a user |
| POST | /auth/login | Obtain an access token |
| GET | /tasks | List and filter tasks |
| POST | /tasks | Create a task |
| GET | /tasks/{task_id} | Retrieve a task |
| PUT | /tasks/{task_id} | Update a task |
| DELETE | /tasks/{task_id} | Delete a task |

All task endpoints require JWT authentication.

## Getting Started

Clone the repository:

```bash
git clone https://github.com/saaaaadc/TaskFlow.git
cd TaskFlow
```

Create and activate a virtual environment on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies and initialize the database:

```powershell
python -m pip install -r requirements.txt
$env:JWT_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python -m flask --app wsgi db upgrade
python app.py
```

## API Documentation

Open http://127.0.0.1:5000/docs in a browser.

Register a user, log in, and use the returned access token to authorize requests in Swagger. Access tokens expire after 15 minutes by default.

Swagger assets require an internet connection.

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

Local test results: 13 tests passed.

The tests cover authentication, CRUD operations, input validation, duplicate registration, task ownership, filtering and pagination.

## Deployment

Docker and GitHub Actions configurations are included.

PostgreSQL can be configured through the DATABASE_URL environment variable. A persistent JWT_SECRET_KEY is required for deployment.

Apply database migrations before starting the production server.

```bash
python -m flask --app wsgi db upgrade
gunicorn wsgi:app --bind 0.0.0.0:$PORT
```

Docker execution, remote CI and cloud deployment are pending verification.

## Future Improvements

- Refresh tokens and token revocation
- Password reset
- Login rate limiting
- Frontend interface

## Version Notes

Version 2 uses a separate SQLite database. Tasks from the original anonymous API are not automatically imported.

