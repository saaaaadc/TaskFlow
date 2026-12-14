import pytest
from app import create_app
from models import db


@pytest.fixture
def client():
    app = create_app("sqlite:///:memory:", testing=True)
    with app.app_context():
        db.create_all()
    return app.test_client()


def auth(c, email="a@example.com"):
    data = {"email": email, "password": "password123"}
    assert c.post("/auth/register", json=data).status_code == 201
    return {
        "Authorization": "Bearer "
        + c.post("/auth/login", json=data).json["access_token"]
    }


def test_health(client):
    assert client.get("/health").status_code == 200


def test_auth_required(client):
    assert client.get("/tasks").status_code == 401


def test_duplicate(client):
    auth(client)
    assert (
        client.post(
            "/auth/register", json={"email": "a@example.com", "password": "password123"}
        ).status_code
        == 409
    )


def test_wrong_password(client):
    auth(client)
    assert (
        client.post(
            "/auth/login", json={"email": "a@example.com", "password": "wrong"}
        ).status_code
        == 401
    )


def test_crud(client):
    h = auth(client)
    r = client.post(
        "/tasks",
        headers=h,
        json={"title": "Test", "due_date": "2026-12-20", "priority": "high"},
    )
    assert r.status_code == 201 and r.json["due_date"] == "2026-12-20"
    p = "/tasks/" + str(r.json["id"])
    assert client.get(p, headers=h).status_code == 200
    assert client.put(p, headers=h, json={"due_date": None}).json["due_date"] is None
    assert client.delete(p, headers=h).status_code == 200
    assert client.get(p, headers=h).status_code == 404


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"title": ""},
        {"title": "x", "due_date": "2026-02-30"},
        {"title": "x", "due_date": "20261220"},
        {"title": "x", "priority": []},
        {"title": "x", "status": "bad"},
    ],
)
def test_invalid(client, data):
    assert client.post("/tasks", headers=auth(client), json=data).status_code == 400


def test_ownership(client):
    a = auth(client)
    b = auth(client, "b@example.com")
    r = client.post("/tasks", headers=a, json={"title": "Private"})
    p = "/tasks/" + str(r.json["id"])
    assert client.get("/tasks", headers=b).json["total"] == 0
    for method in ["get", "put", "delete"]:
        assert getattr(client, method)(p, headers=b).status_code == 404


def test_filter(client):
    h = auth(client)
    for title, priority in [("Alpha", "high"), ("Beta", "low")]:
        client.post("/tasks", headers=h, json={"title": title, "priority": priority})
    assert client.get("/tasks?priority=high&search=Alpha", headers=h).json["total"] == 1
    assert len(client.get("/tasks?per_page=1", headers=h).json["items"]) == 1
    assert client.get("/tasks?page=0", headers=h).status_code == 400
