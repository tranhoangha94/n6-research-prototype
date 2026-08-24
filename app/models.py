from pydantic import BaseModel, field_validator


class TaskCreate(BaseModel):
    title: str
    description: str | None = None  # B4: thêm description tùy chọn

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Title không được rỗng hoặc chỉ chứa khoảng trắng")
        return v.strip()


# TODO B3/B5 (xem README.md): khi thêm PATCH /tasks/{task_id}, cân nhắc tạo schema riêng
# để request update không bắt buộc phải gửi đủ mọi field.

class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("Title không được rỗng hoặc chỉ chứa khoảng trắng")
        return v.strip() if v else v


class TaskOut(BaseModel):
    id: int
    title: str
    done: bool
    description: str | None = None  # B4: thêm description vào response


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


# B8: Schema cho phân trang
class PaginatedTasks(BaseModel):
    items: list[TaskOut]
    total: int
    page: int
    page_size: int
