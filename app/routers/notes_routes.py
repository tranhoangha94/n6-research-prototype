from fastapi import APIRouter

from app.database import next_note_id, notes_db
from app.models import NoteCreate, NoteOut

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("", response_model=NoteOut, status_code=201)
def create_note(payload: NoteCreate):
    nid = next_note_id()
    notes_db[nid] = {"id": nid, "content": payload.content}
    return notes_db[nid]


@router.get("", response_model=list[NoteOut])
def list_notes():
    return list(notes_db.values())


# TODO B9 (xem README.md): thêm GET /notes/search?q=...&top_k=3 — mini RAG retrieval.
# Tính điểm liên quan giữa q và content của từng note (không dùng embedding/LLM API
# ngoài — xem README.md để biết gợi ý thuật toán), trả về top_k note điểm cao nhất
# giảm dần, loại bỏ note điểm 0. response_model=list[NoteSearchResult] (xem app/models.py).
