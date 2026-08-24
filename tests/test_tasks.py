# Mỗi test dưới đây ứng với 1 bài (B1-B8, xem README.md). Test nào còn FAILED
# nghĩa là bài đó chưa làm; làm đúng bài thì test của bài đó chuyển sang PASSED.

def test_b1_create_task_empty_title_rejected(client):
    resp = client.post("/tasks", json={"title": ""})
    assert resp.status_code == 422


def test_b1_create_task_blank_title_rejected(client):
    resp = client.post("/tasks", json={"title": "   "})
    assert resp.status_code == 422


def test_b1_create_task_title_only_whitespace_chars_rejected(client):
    """B1 additional test: title với tab, newline và space bị từ chối"""
    resp = client.post("/tasks", json={"title": "\t\n  \t"})
    assert resp.status_code == 422


def test_b2_delete_task_then_get_returns_404(client):
    created = client.post("/tasks", json={"title": "Task to delete"}).json()
    resp = client.delete(f"/tasks/{created['id']}")
    assert resp.status_code in (200, 204)
    assert client.get(f"/tasks/{created['id']}").status_code == 404


def test_b2_delete_nonexistent_task_returns_404(client):
    """B2 additional test: xóa task không tồn tại phải trả 404"""
    resp = client.delete("/tasks/99999")
    assert resp.status_code == 404


def test_b3_patch_task_title_success(client):
    created = client.post("/tasks", json={"title": "Old title"}).json()
    resp = client.patch(f"/tasks/{created['id']}", json={"title": "New title"})
    assert resp.status_code == 200
    assert resp.json()["title"] == "New title"


def test_b3_patch_task_title_empty_rejected(client):
    created = client.post("/tasks", json={"title": "Old title"}).json()
    resp = client.patch(f"/tasks/{created['id']}", json={"title": ""})
    assert resp.status_code == 422


def test_b3_patch_nonexistent_task_returns_404(client):
    """B3 additional test: cập nhật task không tồn tại phải trả 404"""
    resp = client.patch("/tasks/99999", json={"title": "New title"})
    assert resp.status_code == 404


def test_b4_create_task_with_description(client):
    resp = client.post("/tasks", json={"title": "Task", "description": "Chi tiet task"})
    assert resp.status_code == 201
    assert resp.json()["description"] == "Chi tiet task"


def test_b4_create_task_without_description(client):
    """B4 additional test: tạo task không có description mặc định là None"""
    resp = client.post("/tasks", json={"title": "Task without desc"})
    assert resp.status_code == 201
    assert resp.json()["description"] is None


def test_b5_patch_task_description(client):
    created = client.post("/tasks", json={"title": "Task", "description": "Cu"}).json()
    resp = client.patch(f"/tasks/{created['id']}", json={"description": "Moi"})
    assert resp.status_code == 200
    assert resp.json()["description"] == "Moi"
    assert resp.json()["title"] == "Task"


def test_b5_patch_nonexistent_task_returns_404(client):
    """B5 additional test: cập nhật task không tồn tại phải trả 404"""
    resp = client.patch("/tasks/99999", json={"description": "New desc"})
    assert resp.status_code == 404


def test_b6_reopen_task(client):
    created = client.post("/tasks", json={"title": "Task"}).json()
    client.patch(f"/tasks/{created['id']}/complete")
    resp = client.patch(f"/tasks/{created['id']}/reopen")
    assert resp.status_code == 200
    assert resp.json()["done"] is False


def test_b6_reopen_nonexistent_task_returns_404(client):
    """B6 additional test: reopen task không tồn tại phải trả 404"""
    resp = client.patch("/tasks/99999/reopen")
    assert resp.status_code == 404


def test_b7_filter_tasks_by_done(client):
    t1 = client.post("/tasks", json={"title": "Task A"}).json()
    client.post("/tasks", json={"title": "Task B"})
    client.patch(f"/tasks/{t1['id']}/complete")

    resp = client.get("/tasks", params={"done": "true"})
    assert resp.status_code == 200
    ids = [t["id"] for t in resp.json()]
    assert ids == [t1["id"]]


def test_b7_filter_tasks_by_not_done(client):
    """B7 additional test: lọc task chưa hoàn thành (done=false)"""
    t1 = client.post("/tasks", json={"title": "Task A"}).json()
    client.post("/tasks", json={"title": "Task B"})
    client.patch(f"/tasks/{t1['id']}/complete")

    resp = client.get("/tasks", params={"done": "false"})
    assert resp.status_code == 200
    ids = [t["id"] for t in resp.json()]
    assert ids == [t1["id"] + 1]


def test_b8_pagination(client):
    for i in range(12):
        client.post("/tasks", json={"title": f"Task {i}"})

    resp = client.get("/tasks", params={"page": 2, "page_size": 5})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["items"]) == 5
    assert body["total"] == 12


def test_b8_pagination_with_filter(client):
    """B8 additional test: pagination kết hợp với filter done"""
    for i in range(10):
        client.post("/tasks", json={"title": f"Task {i}"})

    # Hoàn thành 3 task đầu
    for i in range(1, 4):
        client.patch(f"/tasks/{i}/complete")

    resp = client.get("/tasks", params={"done": "true", "page": 1, "page_size": 2})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["items"]) == 2
    assert body["total"] == 3  # Chỉ 3 task hoàn thành
