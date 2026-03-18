import pytest
from fastapi.testclient import TestClient

from backend.auth.app import app


@pytest.fixture
def client():
    return TestClient(app)


def test_register_login_me(client):
    # register
    r = client.post("/register", json={"username": "txuser", "password": "secret"})
    assert r.status_code == 200
    data = r.json()
    assert data["username"] == "txuser"
    uid = data["id"]

    # login
    r = client.post("/login", json={"username": "txuser", "password": "secret"})
    assert r.status_code == 200
    token = r.json().get("access_token")
    assert token

    # me
    r = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    data = r.json()
    assert data["username"] == "txuser"
    assert data["id"] == uid
