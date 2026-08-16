from fastapi import APIRouter, Depends, HTTPException

from app.auth import get_current_user
from app.database import next_task_id, tasks_db
from app.models import TaskCreate, TaskOut

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate, user: str = Depends(get_current_user)):
    tid = next_task_id()
    tasks_db[tid] = {"id": tid, "title": payload.title, "done": False, "owner": user}
    return tasks_db[tid]


@router.get("", response_model=list[TaskOut])
def list_tasks(user: str = Depends(get_current_user)):
    # TODO T2 (xem TASKS.md): thêm phân trang (?page=&page_size=) cho endpoint này.
    return [t for t in tasks_db.values() if t["owner"] == user]


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int, user: str = Depends(get_current_user)):
    task = tasks_db.get(task_id)
    if not task or task["owner"] != user:
        raise HTTPException(status_code=404, detail="Không tìm thấy task")
    return task


@router.patch("/{task_id}/complete", response_model=TaskOut)
def complete_task(task_id: int, user: str = Depends(get_current_user)):
    task = tasks_db.get(task_id)
    if not task or task["owner"] != user:
        raise HTTPException(status_code=404, detail="Không tìm thấy task")
    # TODO T5 (xem TASKS.md): sau khi đánh dấu hoàn thành, hỗ trợ filter GET /tasks?done=true|false
    task["done"] = True
    return task


# TODO T3 (xem TASKS.md): thêm rate limiting cho POST /tasks (vd tối đa 5 request/phút/user).
# TODO T4 (xem TASKS.md): sửa lỗi N+1 giả lập khi mở rộng model Task có "tags" (xem TASKS.md để biết chi tiết).
