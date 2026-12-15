# TaskFlow

A REST API for managing personal tasks, built using Python and Flask. Users can create accounts, manage their tasks, set priorities and track deadlines through authenticated API endpoints.

## Live Demo

- Live API: https://taskflow-bryi.onrender.com
- Interactive API documentation: https://taskflow-bryi.onrender.com/docs
- Health check: https://taskflow-bryi.onrender.com/health

The application is deployed on Render using Docker, with Neon PostgreSQL for persistent cloud database storage.

The free hosting instance may take approximately 50 seconds or longer to respond after inactivity.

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
| Local database | SQLite |
| Cloud database | Neon PostgreSQL |
| Authentication | JWT |
| Database migrations | Alembic, Flask-Migrate |
| Testing | Pytest |
| API documentation | Swagger / OpenAPI |
| Containerization | Docker |
| Continuous integration | GitHub Actions |
| Production server | Gunicorn |
| Cloud hosting | Render |
| Version control | Git and GitHub |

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

The application uses two main tables:

- User: stores account details and hashed passwords.
- Task: stores task details, priorities, deadlines and timestamps.

Each task belongs to a user through a foreign key relationship. Authenticated users can only access their own tasks.

SQLite is used for local development, while Neon PostgreSQL provides persistent database storage for the deployed application.

Database schema changes are managed using Alembic and Flask-Migrate.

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

    git clone https://github.com/saaaaadc/TaskFlow.git
    cd TaskFlow

Create and activate a virtual environment on Windows:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1

Install dependencies and initialize the database:

    python -m pip install -r requirements.txt
    $env:JWT_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
    python -m flask --app wsgi db upgrade
    python app.py

## API Documentation

Local documentation:

http://127.0.0.1:5000/docs

Live documentation:

https://taskflow-bryi.onrender.com/docs

To test the API:

1. Register a user.
2. Log in using the registered credentials.
3. Copy the returned access token.
4. Click Authorize in Swagger and enter the token.
5. Use the authenticated task endpoints.

Access tokens expire after 15 minutes by default.

Swagger assets require an internet connection.

## Testing

Run the automated test suite:

    python -m pytest -v

Local test results: 13 tests passed.

The tests cover authentication, CRUD operations, input validation, duplicate registration, task ownership, filtering and pagination.

The GitHub Actions CI workflow has also been executed successfully.

## Deployment

TaskFlow is deployed on Render using Docker and Gunicorn, with Neon PostgreSQL as its cloud database.

The Docker container automatically applies database migrations before starting the application.

Required deployment environment variables:

| Variable | Purpose |
|---|---|
| DATABASE_URL | PostgreSQL database connection |
| JWT_SECRET_KEY | Secret key for JWT authentication |

Sensitive credentials are configured through environment variables and should not be committed to version control.

## Deployment Verification

The following checks have been completed:

- Successful Docker build and cloud deployment
- Live API health check
- Interactive Swagger documentation
- User registration and login
- JWT authorization
- Authenticated task creation and retrieval
- Database migrations
- PostgreSQL user and task storage
- Password hashing verification
- Persistent task storage across sessions

## Future Improvements

- Refresh tokens and token revocation
- Password reset
- Login rate limiting
- Frontend interface

## Limitations

This application is a developer portfolio project. The free hosting instance may experience cold starts and resource limitations.

Additional security and operational features would be required before using the application in a production environment with real customer data.

## Version Notes

Version 2 introduces authenticated task management, database migrations, automated testing, Docker deployment and cloud PostgreSQL integration.

Version 2 uses a separate SQLite database for local development. Tasks from the original anonymous API are not automatically imported.