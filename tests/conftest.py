import pytest
from fastapi.testclient import TestClient

from app.database import reset_db
from app.main import app


@pytest.fixture
def client():
    reset_db()
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    client.post("/auth/signup", json={"email": "hv@example.com", "password": "matkhau123"})
    resp = client.post("/auth/login", json={"email": "hv@example.com", "password": "matkhau123"})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
