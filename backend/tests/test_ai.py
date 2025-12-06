from fastapi.testclient import TestClient


def register_user(client: TestClient, email: str = "user2@example.com", password: str = "secret"):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "AI User"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


def login_user(client: TestClient, email: str = "user2@example.com", password: str = "secret") -> str:
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def test_sentiment_positive(client: TestClient):
    resp = client.post("/api/v1/ai/sentiment", json={"text": "Отлично и удобно"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["label"] == "positive"
    assert data["sentiment"] == 1
    assert data["score"] > 0


def test_review_sentiment_persisted(client: TestClient):
    register_user(client)
    token = login_user(client)

    create_object = client.post(
        "/api/v1/objects",
        json={"name": "Магазин", "category": "shop", "latitude": 54.1, "longitude": 37.6},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert create_object.status_code == 200, create_object.text

    review_resp = client.post(
        "/api/v1/reviews/object/1",
        json={"rating": 5, "comment": "Отлично, чисто и удобно"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert review_resp.status_code == 200, review_resp.text
    assert review_resp.json()["sentiment"] == 1
