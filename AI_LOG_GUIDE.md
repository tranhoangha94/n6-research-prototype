# Hướng dẫn ghi AI Log (Pha A)

Đây là dữ liệu cốt lõi của bài toán ④ — đo hiệu quả cộng tác AI. Không ghi log = task đó không tính vào dữ liệu nghiên cứu, dù code vẫn merge được bình thường.

## Khi nào ghi

Ghi 1 entry **sau khi bạn dừng lại** với 1 task — dù là đã xong (`pass`), làm được một phần rồi bỏ (`partial`), hay bó tay hoàn toàn (`fail`). Không chỉ ghi khi thành công — dữ liệu `fail`/`partial` quan trọng không kém để hiểu "vì sao có người đốt token mà không hiệu quả".

## Cách ghi

```bash
python ai-log/ai_log.py add \
  --member "Nguyen Van A" \
  --task T1 \
  --tool claude \
  --turns 3 \
  --outcome pass \
  --prompt "Viết validate cho POST /tasks: title không rỗng, trả 422 kèm message rõ ràng" \
  --notes "Lượt 1 AI quên strip khoảng trắng, phải nhắc lại mới đúng"
```

| Tham số | Bắt buộc | Ý nghĩa |
|---|---|---|
| `--member` | Có | Tên hoặc MSSV bạn |
| `--task` | Có | Mã task trong TASKS.md (T1–T5) |
| `--tool` | Có | `claude` / `chatgpt` / `copilot` / `cursor` / `gemini` / `khac` |
| `--turns` | Có | Số lượt hỏi-đáp bạn đã dùng cho task này (đếm cả lượt sửa/làm rõ) |
| `--outcome` | Có | `pass` (xong đúng) / `partial` (làm được 1 phần) / `fail` (không dùng được) |
| `--prompt` | Không (nhưng nên có) | Tóm tắt hoặc nguyên văn prompt chính — càng chi tiết càng giúp chấm Trục A/C chính xác |
| `--tokens` | Không | Số token thật nếu công cụ AI cho bạn biết (vd Claude Code hiện usage) — ưu tiên hơn số ước lượng tự động |
| `--notes` | Không | AI hiểu sai chỗ nào, bạn phải tự sửa gì, có đáng nói thêm gì không |

Log được ghi vào `ai-log/entries/log.jsonl` — **nhớ commit file này cùng PR** (không bị `.gitignore`).

## Xem thử kết quả

```bash
python ai-log/analyze.py
```

In ra bảng: số lượt, token ước lượng, tỷ lệ pass, và "hiệu quả" (điểm outcome / số lượt) cho từng thành viên đã ghi log.

## Lưu ý về độ trung thực

- `--tokens` để trống sẽ dùng công thức ước lượng thô (số từ × 1.3) — không chính xác 100%, nhưng đủ để so sánh tương đối. Nếu công cụ AI bạn dùng hiện được usage thật, hãy điền vào `--tokens`.
- Đừng paste secret/API key thật vào `--prompt`/`--notes` — nội dung này sẽ được commit vào git.
- Rubric chấm chính thức Trục A (kỹ năng prompting) và Trục C (cấu trúc prompt) do Coach đọc trực tiếp `prompt_summary`/`notes` trong log — không chỉ dựa vào số liệu `analyze.py` tính ra.
