from fastapi import APIRouter, HTTPException

from app.database import next_task_id, tasks_db
from app.models import TaskCreate, TaskOut

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate):
    # TODO B1 (xem README.md): validate title không rỗng/toàn khoảng trắng -> 422 kèm message rõ.
    # TODO B4 (xem README.md): nhận thêm description tùy chọn và lưu vào task.
    tid = next_task_id()
    tasks_db[tid] = {"id": tid, "title": payload.title, "done": False}
    return tasks_db[tid]


@router.get("", response_model=list[TaskOut])
def list_tasks():
    # TODO B7 (xem README.md): thêm filter ?done=true|false.
    # TODO B8 (xem README.md): thêm phân trang đơn giản (?page=&page_size=), trả kèm total.
    return list(tasks_db.values())


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int):
    task = tasks_db.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy task")
    return task


@router.patch("/{task_id}/complete", response_model=TaskOut)
def complete_task(task_id: int):
    task = tasks_db.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy task")
    task["done"] = True
    return task


# TODO B2 (xem README.md): thêm DELETE /tasks/{task_id}; không tìm thấy thì 404.
# TODO B3 (xem README.md): thêm PATCH /tasks/{task_id} để sửa title (tái dùng rule validate ở B1).
# TODO B5 (xem README.md): mở rộng PATCH /tasks/{task_id} để sửa description.
# TODO B6 (xem README.md): thêm PATCH /tasks/{task_id}/reopen để đổi done từ True về False.
