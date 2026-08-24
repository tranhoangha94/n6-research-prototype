import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import eval_db

ADMIN_KEY = "vinuni-labcoach-2026"

def test_admin_soft_delete_and_restore():
    client = TestClient(app)
    
    # 1. Tạo bài nộp mẫu
    sub_id = "test-soft-delete-123"
    eval_db[sub_id] = {
        "id": sub_id,
        "mssv": "20260001",
        "name": "Nguyen Van A",
        "email": "a@vinuni.edu.vn",
        "repo1_url": "https://github.com/example/repo",
        "test_completed": True,
        "is_deleted": False,
        "created_at": "2026-08-24T19:00:00"
    }

    # 2. Kiểm tra truy cập không có key -> 403
    resp = client.get("/api/admin/submissions")
    assert resp.status_code == 403

    # 3. Truy cập với Header X-Admin-Key -> 200
    resp = client.get("/api/admin/submissions", headers={"X-Admin-Key": ADMIN_KEY})
    assert resp.status_code == 200
    subs = resp.json()["submissions"]
    assert any(s["id"] == sub_id and s["is_deleted"] is False for s in subs)

    # 4. Thực hiện Xóa Mềm qua endpoint soft-delete
    resp = client.post(f"/api/admin/submissions/{sub_id}/soft-delete", headers={"X-Admin-Key": ADMIN_KEY})
    assert resp.status_code == 200
    assert resp.json()["is_deleted"] is True
    assert eval_db[sub_id]["is_deleted"] is True
    assert "deleted_at" in eval_db[sub_id]

    # 5. Kiểm tra truy cập bài nộp đã bị xóa mềm bằng student endpoint -> 410 Gone
    resp = client.get(f"/api/submissions/{sub_id}")
    assert resp.status_code == 410

    # 6. Kiểm tra lookup theo MSSV -> Không trả về bài đã xóa mềm
    resp = client.get("/api/submissions/lookup/20260001")
    assert resp.status_code == 200
    assert len(resp.json()["submissions"]) == 0

    # 7. Khôi phục bài nộp
    resp = client.post(f"/api/admin/submissions/{sub_id}/restore", headers={"X-Admin-Key": ADMIN_KEY})
    assert resp.status_code == 200
    assert resp.json()["is_deleted"] is False
    assert eval_db[sub_id]["is_deleted"] is False

    # 8. Kiểm tra student endpoint và lookup sau khi khôi phục -> 200
    resp = client.get(f"/api/submissions/{sub_id}")
    assert resp.status_code == 200

    resp = client.get("/api/submissions/lookup/20260001")
    assert resp.status_code == 200
    assert len(resp.json()["submissions"]) == 1

    # Dọn dẹp
    del eval_db[sub_id]
