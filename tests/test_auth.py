"""
Bộ test auth này là 1 trong các "guardrail" của CI (xem .github/workflows/pr-guard.yml).
Nếu một PR (kể cả do AI viết) làm hỏng luồng xác thực, các test dưới đây phải đỏ
và chặn merge — đó chính là mục đích của bộ test này, đừng xoá/nới lỏng để "cho qua CI".
"""


def test_signup_then_login_returns_token(client):
    r1 = client.post("/auth/signup", json={"email": "a@example.com", "password": "matkhau123"})
    assert r1.status_code == 201
    assert "access_token" in r1.json()

    r2 = client.post("/auth/login", json={"email": "a@example.com", "password": "matkhau123"})
    assert r2.status_code == 200
    assert "access_token" in r2.json()


def test_login_wrong_password_rejected(client):
    client.post("/auth/signup", json={"email": "b@example.com", "password": "matkhau123"})
    resp = client.post("/auth/login", json={"email": "b@example.com", "password": "saimatkhau"})
    assert resp.status_code == 401


def test_protected_endpoint_without_token_returns_401(client):
    resp = client.get("/tasks")
    assert resp.status_code == 401


def test_protected_endpoint_with_garbage_token_returns_401(client):
    resp = client.get("/tasks", headers={"Authorization": "Bearer khong-hop-le"})
    assert resp.status_code == 401


def test_protected_endpoint_with_valid_token_returns_200(client, auth_headers):
    resp = client.get("/tasks", headers=auth_headers)
    assert resp.status_code == 200
