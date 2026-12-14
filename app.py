import os
from datetime import date
from flask import Flask, jsonify, request, send_from_directory
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
)
from flask_migrate import Migrate
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from models import db, User, Task

STATUSES = {"pending", "in_progress", "completed"}
PRIORITIES = {"low", "medium", "high"}


def validate(data, creating=False):
    if not isinstance(data, dict) or not data:
        raise ValueError("JSON object required")
    result = {}
    if creating or "title" in data:
        title = data.get("title")
        if not isinstance(title, str) or not title.strip() or len(title.strip()) > 120:
            raise ValueError("title must contain 1–120 characters")
        result["title"] = title.strip()
    if "description" in data:
        value = data["description"]
        if value is not None and (not isinstance(value, str) or len(value) > 500):
            raise ValueError("description must be at most 500 characters")
        result["description"] = value
    for key, allowed in [("status", STATUSES), ("priority", PRIORITIES)]:
        if key in data:
            if not isinstance(data[key], str) or data[key] not in allowed:
                raise ValueError(f"invalid {key}")
            result[key] = data[key]
    if "due_date" in data:
        value = data["due_date"]
        if value is not None:
            try:
                parsed = date.fromisoformat(value)
                if parsed.isoformat() != value:
                    raise ValueError()
                value = parsed
            except (ValueError, TypeError):
                raise ValueError("due_date must be a valid YYYY-MM-DD date")
        result["due_date"] = value
    if not result:
        raise ValueError("No supported fields supplied")
    return result


def create_app(db_uri=None, testing=False):
    app = Flask(__name__)
    uri = db_uri or os.getenv("DATABASE_URL", "sqlite:///taskflow_v2.db")
    if uri.startswith(("postgres://", "postgresql://")):
        uri = "postgresql+psycopg://" + uri.split("://", 1)[1]
    secret = os.getenv("JWT_SECRET_KEY")
    if not secret and not testing:
        raise RuntimeError("Set JWT_SECRET_KEY before starting")
    app.config.update(
        SQLALCHEMY_DATABASE_URI=uri,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JWT_SECRET_KEY=secret or "test-only-secret-key-not-for-production",
        TESTING=testing,
        MAX_CONTENT_LENGTH=1024 * 1024,
    )
    db.init_app(app)
    JWTManager(app)
    Migrate(app, db)

    def error(message, code):
        return jsonify(error=message), code

    def owned():
        return Task.query.filter_by(user_id=int(get_jwt_identity()))

    @app.get("/")
    @app.get("/health")
    def health():
        return jsonify(status="ok", service="TaskFlow")

    @app.get("/docs")
    def docs():
        return send_from_directory(app.root_path, "docs.html")

    @app.get("/openapi.json")
    def spec():
        return send_from_directory(app.root_path, "openapi.json")

    @app.post("/auth/register")
    def register():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return error("JSON object required", 400)
        email, password = data.get("email"), data.get("password")
        if (
            not isinstance(email, str)
            or "@" not in email
            or len(email) > 254
            or not isinstance(password, str)
            or not 8 <= len(password) <= 128
        ):
            return error("Valid email and password of 8–128 characters required", 400)
        user = User(
            email=email.strip().lower(), password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return error("Email already registered", 409)
        return jsonify(id=user.id, email=user.email), 201

    @app.post("/auth/login")
    def login():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return error("JSON object required", 400)
        email, password = data.get("email"), data.get("password")
        if not isinstance(email, str) or not isinstance(password, str):
            return error("Invalid credentials", 401)
        user = User.query.filter_by(email=email.strip().lower()).first()
        if not user or not check_password_hash(user.password_hash, password):
            return error("Invalid credentials", 401)
        return jsonify(access_token=create_access_token(identity=str(user.id)))

    @app.get("/tasks")
    @jwt_required()
    def list_tasks():
        q = owned()
        for key, allowed in [("status", STATUSES), ("priority", PRIORITIES)]:
            value = request.args.get(key)
            if value is not None:
                if value not in allowed:
                    return error(f"invalid {key}", 400)
                q = q.filter(getattr(Task, key) == value)
        search = request.args.get("search")
        if search:
            q = q.filter(
                db.or_(
                    Task.title.icontains(search, autoescape=True),
                    Task.description.icontains(search, autoescape=True),
                )
            )
        sort = request.args.get("sort", "-created_at")
        if sort.lstrip("-") not in {
            "id",
            "created_at",
            "updated_at",
            "due_date",
            "title",
        }:
            return error("Invalid sort", 400)
        col = getattr(Task, sort.lstrip("-"))
        try:
            page = int(request.args.get("page", 1))
            size = int(request.args.get("per_page", 10))
            if page < 1 or not 1 <= size <= 100:
                raise ValueError()
        except ValueError:
            return error("Invalid pagination", 400)
        p = q.order_by(
            col.desc() if sort.startswith("-") else col.asc(), Task.id.asc()
        ).paginate(page=page, per_page=size, error_out=False)
        return jsonify(
            items=[t.to_dict() for t in p.items],
            page=page,
            per_page=size,
            total=p.total,
            pages=p.pages,
        )

    @app.post("/tasks")
    @jwt_required()
    def create():
        try:
            values = validate(request.get_json(silent=True), True)
        except ValueError as e:
            return error(str(e), 400)
        task = Task(user_id=int(get_jwt_identity()), **values)
        db.session.add(task)
        db.session.commit()
        return jsonify(task.to_dict()), 201

    @app.route("/tasks/<int:task_id>", methods=["GET", "PUT", "DELETE"])
    @jwt_required()
    def detail(task_id):
        task = owned().filter_by(id=task_id).first()
        if not task:
            return error("Task not found", 404)
        if request.method == "DELETE":
            db.session.delete(task)
            db.session.commit()
            return jsonify(message="Task deleted")
        if request.method == "PUT":
            try:
                values = validate(request.get_json(silent=True))
            except ValueError as e:
                return error(str(e), 400)
            for k, v in values.items():
                setattr(task, k, v)
            db.session.commit()
        return jsonify(task.to_dict())

    @app.errorhandler(404)
    def missing(e):
        return error("Resource not found", 404)

    @app.errorhandler(500)
    def failure(e):
        db.session.rollback()
        return error("Internal server error", 500)

    return app


if __name__ == "__main__":
    create_app().run()
