from fastapi.testclient import TestClient
from jose import jwt

from app.core.config import settings


def register_user(client: TestClient, email: str = "user@example.com", password: str = "secret"):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


def login_user(client: TestClient, email: str = "user@example.com", password: str = "secret") -> str:
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def test_healthcheck_ok(client: TestClient):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_register_and_login(client: TestClient):
    user = register_user(client)
    assert user["email"] == "user@example.com"

    token = login_user(client)
    assert isinstance(token, str) and token


def test_create_object_requires_auth(client: TestClient):
    payload = {
        "name": "Площадка",
        "category": "sports",
        "latitude": 54.1,
        "longitude": 37.6,
    }
    resp = client.post("/api/v1/objects", json=payload)
    assert resp.status_code == 401


def test_create_object_adds_points(client: TestClient):
    register_user(client)
    token = login_user(client)
    payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    assert payload.get("sub") == "1"

    me = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200

    payload = {
        "name": "Спорт площадка",
        "category": "sports",
        "latitude": 54.1,
        "longitude": 37.6,
    }

    resp = client.post(
        "/api/v1/objects",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["is_verified"] is False

    me = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["points"] == 5
