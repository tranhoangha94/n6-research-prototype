# Test dưới đây ứng với bài B9 (xem README.md). Còn FAILED nghĩa là bài chưa
# làm — GET /notes/search chưa tồn tại; làm đúng bài thì test chuyển sang PASSED.

def test_b9_notes_search_relevant(client):
    client.post("/notes", json={"content": "FastAPI la mot web framework Python"})
    client.post("/notes", json={"content": "Meo con thich choi bong"})
    client.post("/notes", json={"content": "Machine learning dung nhieu Python"})

    resp = client.get("/notes/search", params={"q": "Python framework"})
    assert resp.status_code == 200
    results = resp.json()
    assert len(results) >= 1
    assert results[0]["content"] == "FastAPI la mot web framework Python"


def test_b9_notes_search_empty_query_rejected(client):
    resp = client.get("/notes/search", params={"q": "   "})
    assert resp.status_code == 422
