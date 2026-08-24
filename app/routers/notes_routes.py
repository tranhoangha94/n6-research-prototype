from collections import Counter

from fastapi import APIRouter, HTTPException, Query

from app.database import next_note_id, notes_db
from app.models import NoteCreate, NoteOut, NoteSearchResult

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("", response_model=NoteOut, status_code=201)
def create_note(payload: NoteCreate):
    nid = next_note_id()
    notes_db[nid] = {"id": nid, "content": payload.content}
    return notes_db[nid]


@router.get("", response_model=list[NoteOut])
def list_notes():
    return list(notes_db.values())


def _tokenize(text: str) -> list[str]:
    """B9: Tokenize đơn giản - chuyển về lowercase, tách theo khoảng trắng."""
    return text.lower().split()


def _compute_score(query: str, content: str) -> float:
    """B9: Tính điểm liên quan dùng word overlap với TF-like weighting."""
    q_tokens = _tokenize(query)
    c_tokens = _tokenize(content)
    c_counter = Counter(c_tokens)

    if not q_tokens:
        return 0.0

    score = 0.0
    for token in q_tokens:
        score += c_counter.get(token, 0)

    # Normalize by query length
    return score / len(q_tokens)


@router.get("/search", response_model=list[NoteSearchResult])
def search_notes(
    q: str = Query(..., description="Từ khóa tìm kiếm"),
    top_k: int = Query(3, ge=1, description="Số kết quả tối đa"),
):
    """B9: Tìm kiếm note theo điểm liên quan sử dụng word overlap."""
    # Từ chối query rỗng hoặc chỉ khoảng trắng
    if not q or not q.strip():
        raise HTTPException(status_code=422, detail="Query không được rỗng")

    results = []
    for nid, note in notes_db.items():
        score = _compute_score(q, note["content"])
        if score > 0:
            results.append(NoteSearchResult(
                id=nid,
                content=note["content"],
                score=score,
            ))

    # Sắp xếp theo score giảm dần
    results.sort(key=lambda x: x.score, reverse=True)

    return results[:top_k]
