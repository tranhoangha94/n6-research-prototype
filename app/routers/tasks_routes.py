from fastapi import APIRouter, HTTPException, Query

from app.database import next_task_id, tasks_db
from app.models import PaginatedTasks, TaskCreate, TaskOut, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate):
    # TODO B1 (xem README.md): validate title không rỗng/toàn khoảng trắng -> 422 kèm message rõ.
    tid = next_task_id()
    tasks_db[tid] = {
        "id": tid,
        "title": payload.title,
        "done": False,
        "description": payload.description,  # B4: lưu description
    }
    return tasks_db[tid]


@router.get("", response_model=list[TaskOut] | PaginatedTasks)
def list_tasks(
    done: bool | None = Query(None, description="Lọc theo trạng thái hoàn thành"),
    page: int | None = Query(None, ge=1, description="Số trang (bắt đầu từ 1)"),
    page_size: int | None = Query(None, ge=1, description="Số item mỗi trang"),
):
    """B7: Lọc theo done, B8: Phân trang."""
    tasks = list(tasks_db.values())

    # B7: Lọc theo done
    if done is not None:
        tasks = [t for t in tasks if t.get("done") == done]

    # B8: Phân trang
    if page is not None or page_size is not None:
        page = page or 1
        page_size = page_size or 10
        start = (page - 1) * page_size
        end = start + page_size
        return PaginatedTasks(
            items=tasks[start:end],
            total=len(tasks),
            page=page,
            page_size=page_size,
        )

    return tasks


@router.patch("/{task_id}", response_model=TaskOut)
def patch_task(task_id: int, payload: TaskUpdate):
    """B3/B5: Cập nhật title hoặc description của task."""
    task = tasks_db.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy task")
    if payload.title is not None:
        task["title"] = payload.title
    if payload.description is not None:
        task["description"] = payload.description
    return task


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


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int):
    """B2: Xóa task theo id. Không tìm thấy thì trả 404."""
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Không tìm thấy task")
    del tasks_db[task_id]
    return None


# TODO B3 (xem README.md): thêm PATCH /tasks/{task_id} để sửa title (tái dùng rule validate ở B1).
# TODO B5 (xem README.md): mở rộng PATCH /tasks/{task_id} để sửa description.
# TODO B6 (xem README.md): thêm PATCH /tasks/{task_id}/reopen để đổi done từ True về False.

@router.patch("/{task_id}/reopen", response_model=TaskOut)
def reopen_task(task_id: int):
    """B6: Mở lại task đã hoàn thành, đặt done=False."""
    task = tasks_db.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy task")
    task["done"] = False
    return task
