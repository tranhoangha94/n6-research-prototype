"""In-memory store — đủ cho prototype nghiên cứu, không dùng cho production."""

users_db: dict[str, dict] = {}   # email -> {email, hashed_password}
tasks_db: dict[int, dict] = {}   # id -> {id, owner, title, done}
_next_task_id = 1


def next_task_id() -> int:
    global _next_task_id
    tid = _next_task_id
    _next_task_id += 1
    return tid


def reset_db() -> None:
    """Dùng trong test để mỗi test bắt đầu từ trạng thái sạch."""
    global _next_task_id
    users_db.clear()
    tasks_db.clear()
    _next_task_id = 1
