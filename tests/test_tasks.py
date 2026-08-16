def test_create_and_list_task(client, auth_headers):
    r1 = client.post("/tasks", json={"title": "Viết prompt log"}, headers=auth_headers)
    assert r1.status_code == 201
    task = r1.json()
    assert task["title"] == "Viết prompt log"
    assert task["done"] is False

    r2 = client.get("/tasks", headers=auth_headers)
    assert r2.status_code == 200
    assert len(r2.json()) == 1


def test_complete_task(client, auth_headers):
    created = client.post("/tasks", json={"title": "Task X"}, headers=auth_headers).json()
    resp = client.patch(f"/tasks/{created['id']}/complete", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["done"] is True


def test_cannot_access_other_users_task(client, auth_headers):
    created = client.post("/tasks", json={"title": "Của HV A"}, headers=auth_headers).json()

    client.post("/auth/signup", json={"email": "hv-b@example.com", "password": "matkhau123"})
    login_b = client.post("/auth/login", json={"email": "hv-b@example.com", "password": "matkhau123"})
    headers_b = {"Authorization": f"Bearer {login_b.json()['access_token']}"}

    resp = client.get(f"/tasks/{created['id']}", headers=headers_b)
    assert resp.status_code == 404
