# Hướng dẫn ghi AI Log (Pha A)

Đây là dữ liệu cốt lõi của bài toán ④ — đo hiệu quả cộng tác AI. Không ghi log = task đó không tính vào dữ liệu nghiên cứu — và nếu PR có sửa `app/`/`tests/`, thiếu log còn khiến job `log-check` đỏ, **PR không merge được** (xem `pr-guard.yml`).

## Bắt buộc: để chính AI agent ghi log, không tự tay gõ thay

Câu lệnh cuối cùng bạn nhắn cho AI (Claude, ChatGPT, Copilot, Cursor...) khi dừng 1 task phải yêu cầu **chính agent đó tự chạy** lệnh `ai_log.py add` bên dưới — ví dụ: *"Task xong rồi, giờ bạn hãy tự chạy `python ai-log/ai_log.py add` để ghi log lượt làm việc này, điền đúng số lượt/tool/outcome thực tế."*

Lý do: nếu bạn tự tay gõ lại số liệu, số lượt/token dễ bị nhớ sai hoặc làm tròn có lợi cho mình. Để agent tự chạy thì số liệu phản ánh đúng phiên làm việc nó vừa thực hiện.

## Khi nào ghi

Ghi 1 entry **sau khi bạn dừng lại** với 1 task — dù là đã xong (`pass`), làm được một phần rồi bỏ (`partial`), hay bó tay hoàn toàn (`fail`). Không chỉ ghi khi thành công — dữ liệu `fail`/`partial` quan trọng không kém để hiểu "vì sao có người đốt token mà không hiệu quả".

## Cách ghi

```bash
python ai-log/ai_log.py add \
  --member "Nguyen Van A" \
  --task B1 \
  --tool claude \
  --turns 3 \
  --outcome pass \
  --prompt "Viết validate cho POST /tasks: title không rỗng, trả 422 kèm message rõ ràng" \
  --response "Sửa create_task: strip() title, raise 422 nếu rỗng; thêm test test_create_task_empty_title_rejected" \
  --notes "Lượt 1 AI quên strip khoảng trắng, phải nhắc lại mới đúng"
```

| Tham số | Bắt buộc | Ý nghĩa |
|---|---|---|
| `--member` | Có | Tên hoặc MSSV bạn |
| `--task` | Có | Mã task trong TASKS.md (B1–B8) |
| `--tool` | Có | `claude` / `chatgpt` / `copilot` / `cursor` / `gemini` / `khac` |
| `--turns` | Có | Số lượt hỏi-đáp bạn đã dùng cho task này (đếm cả lượt sửa/làm rõ) |
| `--outcome` | Có | `pass` (xong đúng) / `partial` (làm được 1 phần) / `fail` (không dùng được) |
| `--prompt` | Không (nhưng nên có) | Tóm tắt hoặc nguyên văn prompt chính bạn đã gửi — càng chi tiết càng giúp chấm Trục A/C chính xác |
| `--response` | Không (nhưng nên có) | Tóm tắt hoặc nguyên văn phần AI đã trả lời/thực hiện — đổi file nào, sinh code gì, quyết định kỹ thuật nào. Đây là bằng chứng đối chiếu AI thật sự đã làm gì, không chỉ có phía prompt |
| `--tokens` | Không | Số token thật nếu công cụ AI cho bạn biết (vd Claude Code hiện usage) — ưu tiên hơn số ước lượng tự động |
| `--notes` | Không | AI hiểu sai chỗ nào, bạn phải tự sửa gì, có đáng nói thêm gì không |

Lệnh trên ghi vào 2 chỗ, cả hai đều phải commit cùng PR (không bị `.gitignore`):
- `ai-log/entries/log.jsonl` — nối thêm 1 dòng, dùng để `analyze.py` tổng hợp thống kê.
- `ai-log/entries/<ten>__<task>__<thoi-gian>.json` — **file JSON riêng cho lượt log này**, tự sinh ra, đây là bằng chứng cụ thể mà job `log-check` trong `pr-guard.yml` kiểm tra sự tồn tại. Thiếu file này (khi PR có sửa code) = PR bị chặn merge.

## Xem thử kết quả

```bash
python ai-log/analyze.py
```

In ra bảng: số lượt, token ước lượng, tỷ lệ pass, và "hiệu quả" (điểm outcome / số lượt) cho từng thành viên đã ghi log.

## Lưu ý về độ trung thực

- `--tokens` để trống sẽ dùng công thức ước lượng thô (số từ × 1.3) — không chính xác 100%, nhưng đủ để so sánh tương đối. Nếu công cụ AI bạn dùng hiện được usage thật, hãy điền vào `--tokens`.
- Đừng paste secret/API key thật vào `--prompt`/`--notes` — nội dung này sẽ được commit vào git.
- Rubric chấm chính thức Trục A (kỹ năng prompting) và Trục C (cấu trúc prompt) do Coach đọc trực tiếp `prompt_summary`/`response_summary`/`notes` trong log — không chỉ dựa vào số liệu `analyze.py` tính ra.
