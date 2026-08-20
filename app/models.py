from pydantic import BaseModel


class TaskCreate(BaseModel):
    title: str
    # TODO B4 (xem README.md): thêm description tùy chọn cho task.


# TODO B3/B5 (xem README.md): khi thêm PATCH /tasks/{task_id}, cân nhắc tạo schema riêng
# để request update không bắt buộc phải gửi đủ mọi field.


class TaskOut(BaseModel):
    id: int
    title: str
    done: bool
    # TODO B4 (xem README.md): response cần trả kèm description sau khi field này được thêm.


class NoteCreate(BaseModel):
    content: str


class NoteOut(BaseModel):
    id: int
    content: str


class NoteSearchResult(BaseModel):
    id: int
    content: str
    score: float
    # TODO B9 (xem README.md): đây là schema gợi ý cho GET /notes/search — có thể chỉnh nếu cần.
