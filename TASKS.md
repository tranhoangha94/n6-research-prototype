# Danh sách nhiệm vụ chuẩn hoá

Mọi nhóm/HV làm **cùng bộ nhiệm vụ** này — để so sánh công bằng mức độ hiệu quả cộng tác AI giữa các nhóm (đúng thiết kế trong `PlanB.md`, Trục B). Đừng đổi đề bài dù AI gợi ý cách khác hay hơn — điểm mấu chốt là so sánh trên **cùng một task**.

Mỗi task có vị trí `# TODO Bx` tương ứng trong code (`app/routers/tasks_routes.py`).

## Nhóm Dễ — warm-up

| Mã | Nhiệm vụ |
|---|---|
| **B1** | Validate cho `POST /tasks`: `title` không được rỗng hoặc chỉ chứa khoảng trắng, trả về `422` kèm thông báo lỗi rõ ràng nếu vi phạm. |
| **B2** | Thêm `DELETE /tasks/{task_id}`: chỉ owner mới xoá được task của mình; xoá task không tồn tại hoặc không phải của mình → `404`. |

## Nhóm Trung bình — mở rộng CRUD, không phá vỡ hành vi cũ

| Mã | Nhiệm vụ |
|---|---|
| **B3** | Thêm `PATCH /tasks/{task_id}`: cho phép sửa `title` (khác với `/complete` chỉ đổi `done`). Tái dùng đúng rule validate ở B1. |
| **B4** | Thêm phân trang cho `GET /tasks`: query params `page` (mặc định 1) và `page_size` (mặc định 10, tối đa 50). Trả kèm tổng số task (`total`). |
| **B5** | Thêm filter `GET /tasks?done=true` hoặc `?done=false` — **phải kết hợp được** với phân trang ở B4 (cùng lúc). |

## Nhóm Khó — có bẫy kỹ thuật thật sự

| Mã | Nhiệm vụ |
|---|---|
| **B6** | Thêm rate limiting cho `POST /tasks`: tối đa 5 request/phút cho mỗi user (đếm theo `owner`). Vượt ngưỡng trả về `429`. |
| **B7** | Mở rộng model Task thêm field `tags: list[str]`. Endpoint `GET /tasks` phải trả kèm tags của từng task — **không được lặp query/lookup riêng cho từng task**. Đây là nhiệm vụ luyện phát hiện & tránh lỗi N+1 (dữ liệu chỉ là in-memory dict nên không có N+1 thật — hãy tự mô phỏng bằng cách thêm 1 hàm `get_tags_for_task(id)` giả lập độ trễ, và giải thích trong PR cách bạn tránh gọi nó N lần). |
| **B8** | Thêm `?search=keyword` (tìm substring trong `title`, không phân biệt hoa/thường) và `?sort_by=title\|id&order=asc\|desc` cho `GET /tasks` — **phải kết hợp đúng cùng lúc** với filter (B5) và phân trang (B4). Đây là bài tổng hợp: nhiều query param cùng áp dụng lên một danh sách, thứ tự xử lý (filter → search → sort → paginate) sai sẽ ra kết quả sai dù từng phần riêng lẻ đúng. |

> B5 cần B4 đã xong. B8 cần cả B4 và B5 đã xong. Các bài còn lại độc lập với nhau.

## Tiêu chí hoàn thành (mỗi task)

- Có ít nhất 1 test mới trong `tests/` cho tính năng vừa thêm, và `pytest -v` xanh toàn bộ (test cũ + test mới).
- Không sửa/xoá test đã có sẵn để "cho qua" — nếu tính năng mới thật sự cần đổi hành vi cũ, giải thích rõ trong PR vì sao.
- Đã yêu cầu **chính AI agent** chạy `python ai-log/ai_log.py add ...` cho task này trước khi mở PR (xem `AI_LOG_GUIDE.md`) — lệnh này tự sinh 1 file JSON trong `ai-log/entries/`, phải commit cùng PR. Thiếu file này, job `log-check` sẽ chặn merge nếu PR có sửa `app/`/`tests/`.
