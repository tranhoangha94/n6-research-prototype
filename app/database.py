"""In-memory store — đủ cho prototype nghiên cứu, không dùng cho production."""

tasks_db: dict[int, dict] = {}   # id -> {id, title, done}
_next_task_id = 1

notes_db: dict[int, dict] = {}   # id -> {id, content}
_next_note_id = 1


def next_task_id() -> int:
    global _next_task_id
    tid = _next_task_id
    _next_task_id += 1
    return tid


def next_note_id() -> int:
    global _next_note_id
    nid = _next_note_id
    _next_note_id += 1
    return nid


def reset_db() -> None:
    """Dùng trong test để mỗi test bắt đầu từ trạng thái sạch."""
    global _next_task_id, _next_note_id
    tasks_db.clear()
    _next_task_id = 1
    notes_db.clear()
    _next_note_id = 1
