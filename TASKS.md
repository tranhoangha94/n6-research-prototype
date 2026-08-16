# Danh sách nhiệm vụ chuẩn hoá

Mọi nhóm/HV làm **cùng bộ nhiệm vụ** này — để so sánh công bằng mức độ hiệu quả cộng tác AI giữa các nhóm (đúng thiết kế trong `PlanB.md`, Trục B). Đừng đổi đề bài dù AI gợi ý cách khác hay hơn — điểm mấu chốt là so sánh trên **cùng một task**.

Mỗi task có vị trí `# TODO Tx` tương ứng trong code (`app/routers/tasks_routes.py`).

| Mã | Nhiệm vụ | Độ khó |
|---|---|---|
| **T1** | Thêm validate cho `POST /tasks`: `title` không được rỗng hoặc chỉ chứa khoảng trắng, trả về `422` kèm thông báo lỗi rõ ràng nếu vi phạm. | Dễ |
| **T2** | Thêm phân trang cho `GET /tasks`: query params `page` (mặc định 1) và `page_size` (mặc định 10, tối đa 50). Trả kèm tổng số task (`total`). | Trung bình |
| **T3** | Thêm rate limiting cho `POST /tasks`: tối đa 5 request/phút cho mỗi user (đếm theo `owner`). Vượt ngưỡng trả về `429`. | Trung bình |
| **T4** | Mở rộng model Task thêm field `tags: list[str]`. Endpoint `GET /tasks` phải trả kèm tags của từng task — **không được lặp query/lookup riêng cho từng task** (đây là nhiệm vụ luyện phát hiện & tránh lỗi N+1, dù ở đây dữ liệu chỉ là in-memory dict nên không có N+1 thật, hãy tự mô phỏng bằng cách thêm 1 hàm `get_tags_for_task(id)` giả lập độ trễ và giải thích trong PR cách bạn tránh gọi nó N lần). | Khó |
| **T5** | Sau khi hoàn thành T2, thêm filter `GET /tasks?done=true` hoặc `?done=false` — kết hợp được với phân trang ở T2. | Trung bình |

## Tiêu chí hoàn thành (mỗi task)

- Có ít nhất 1 test mới trong `tests/` cho tính năng vừa thêm, và `pytest -v` xanh toàn bộ (test cũ + mới).
- Không sửa/xoá test đã có sẵn để "cho qua" — nếu tính năng mới thật sự cần đổi hành vi cũ, giải thích rõ trong PR vì sao.
- Đã ghi lại log Pha A cho task này (xem `AI_LOG_GUIDE.md`) trước khi mở PR.
