from fastapi import APIRouter, Depends, HTTPException

from app.auth import get_current_user
from app.database import next_task_id, tasks_db
from app.models import TaskCreate, TaskOut

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate, user: str = Depends(get_current_user)):
    # TODO B1 (xem TASKS.md): validate title không rỗng/toàn khoảng trắng -> 422 kèm message rõ.
    tid = next_task_id()
    tasks_db[tid] = {"id": tid, "title": payload.title, "done": False, "owner": user}
    return tasks_db[tid]


@router.get("", response_model=list[TaskOut])
def list_tasks(user: str = Depends(get_current_user)):
    # TODO B4 (xem TASKS.md): thêm phân trang (?page=&page_size=), trả kèm "total".
    # TODO B5 (xem TASKS.md): thêm filter ?done=true|false, kết hợp được với B4.
    # TODO B8 (xem TASKS.md): thêm ?search=keyword và ?sort_by=title|id&order=asc|desc, kết hợp được với B4 + B5.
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
    task["done"] = True
    tasks_db[task_id] = task
    return task


# TODO B2 (xem TASKS.md): thêm DELETE /tasks/{task_id} — chỉ owner mới xoá được, không thì 404.
# TODO B3 (xem TASKS.md): thêm PATCH /tasks/{task_id} để sửa title (tái dùng rule validate ở B1).
# TODO B6 (xem TASKS.md): thêm rate limiting cho POST /tasks (vd tối đa 5 request/phút/user).
# TODO B7 (xem TASKS.md): mở rộng model Task thêm "tags", tránh gọi hàm giả lập N+1 lần.
