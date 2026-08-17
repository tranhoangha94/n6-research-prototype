# Prototype Project — Bài toán ④ N6 (Learning R&D)

Mini-project mẫu để học viên vibe-code trên đó, phục vụ nghiên cứu "chấm quy trình cộng tác với AI như một năng lực" — xem `PlanB.md` ở thư mục gốc khóa học để biết bối cảnh đầy đủ.

## Project này dùng để làm gì

Một API quản lý task đơn giản (**TaskFlow API** — FastAPI, có auth JWT), cố ý để lại vài nhiệm vụ chưa hoàn thiện (xem [TASKS.md](TASKS.md)). Mọi nhóm/HV nhận **cùng một bộ nhiệm vụ** để có thể so sánh công bằng: ai vibe-code hiệu quả (ít lượt/ít token, ra đúng), ai đốt nhiều tài nguyên mà không hiệu quả.

Ba mảnh chính:

| Mảnh | Vai trò |
|---|---|
| `app/` — TaskFlow API | Sản phẩm nền để HV thêm tính năng vào, có test baseline chạy xanh sẵn. Sửa code tại các comment `# TODO Bx` trong `app/routers/tasks_routes.py`. |
| `ai-log/` | Công cụ HV tự ghi log mỗi lượt cộng tác AI — dữ liệu Pha A |
| `.github/workflows/pr-guard.yml` + `scripts/` | Bot review chặn merge PR lộ key/PII/thiếu log/lỗi build/lỗi auth |

## Chạy thử local

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Test:

```bash
pytest -v
```

## Quy trình làm việc đề xuất cho học viên

1. Đọc [TASKS.md](TASKS.md), chọn 1 nhiệm vụ (B1–B8).
2. Vibe-code với AI để hoàn thành — dùng công cụ bất kỳ (Claude, ChatGPT, Cursor, Copilot...).
3. Viết test cho tính năng vừa thêm, đảm bảo `pytest -v` xanh hết (baseline + test mới).
4. Sau khi dừng lại (xong hoặc bỏ cuộc), yêu cầu **chính AI agent** tự ghi log — xem [AI_LOG_GUIDE.md](AI_LOG_GUIDE.md).
5. Mở PR — bot `pr-guard` tự chạy 4 kiểm tra (secret, PII, AI log, build+test). PR chỉ merge được khi cả 4 xanh.

## Dựng thành repo GitHub thật

Xem [SETUP_GITHUB.md](SETUP_GITHUB.md) — gồm cả cách bật branch protection để bot thật sự **chặn được** merge, không chỉ chạy cho có.
