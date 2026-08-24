# AI Log - Ghi nhận quá trình cộng tác với AI

## Mục đích

AI Log là công cụ thu thập dữ liệu cho nghiên cứu **N6** về hiệu quả cộng tác giữa lập trình viên và AI agent. Mỗi entry ghi nhận một lượt cộng tác hoàn thành (hoặc thử hoàn thành) một bài tập B1-B9.

## Cấu trúc file

```
ai-log/
├── ai_log.py           # CLI để ghi log
├── analyze.py          # Phân tích thống kê cơ bản
├── entries/
│   ├── log.jsonl      # File log chính (tất cả entries)
│   ├── claude__b1__20260824T021835Z.json  # File riêng cho mỗi entry
│   ├── claude__b2__20260824T021917Z.json
│   └── ...
└── README.md          # File này
```

## Cách sử dụng

### Ghi một entry mới

```bash
python ai-log/ai_log.py add \
  --member "Ten Sinh Vien" \
  --task B1 \
  --tool claude \
  --turns 3 \
  --outcome pass \
  --prompt "Mô tả prompt chính đã dùng" \
  --response "Mô tả những gì AI đã thực hiện" \
  --notes "Ghi chú thêm (nếu có)"
```

### Các tham số bắt buộc

| Tham số | Mô tả | Ví dụ |
|---------|--------|--------|
| `--member` | Tên hoặc MSSV người thực hiện | `Nguyen Van A` |
| `--task` | Mã bài tập | `B1`, `B2`, ..., `B9` |
| `--tool` | Công cụ AI đã dùng | `claude`, `chatgpt`, `copilot`, `cursor`, `gemini`, `khac` |
| `--turns` | Số lượt hỏi-đáp | `1`, `2`, `3` |
| `--outcome` | Kết quả | `pass` (hoàn thành), `partial` (một phần), `fail` (thất bại) |

### Các tham số tùy chọn

| Tham số | Mô tả |
|---------|--------|
| `--prompt` | Tóm tắt hoặc nguyên văn prompt chính |
| `--response` | Tóm tắt những gì AI đã thực hiện |
| `--tokens` | Số token thực tế (nếu có) |
| `--notes` | Ghi chú thêm về quá trình |

## Phân tích thống kê

Sau khi đã có log, chạy:

```bash
python ai-log/analyze.py
```

Script sẽ hiển thị thống kê:
- Số lượt cộng tác theo từng tool
- Tỷ lệ pass/partial/fail
- Số turns trung bình
- Ước lượng token đã sử dụng

## Quy tắc quan trọng

1. **Mỗi bài B1-B9 cần một entry riêng** - ghi ngay sau khi hoàn thành bài đó
2. **Commit cùng code** - file JSON riêng phải được commit cùng với code của bài tương ứng
3. **Ghi trung thực** - số turns thực tế, không phải số mong muốn
4. **Bắt buộc ghi cả khi fail** - log entry vẫn là dữ liệu nghiên cứu có giá trị

## Ví dụ

### Entry thành công
```json
{
  "timestamp": "2026-08-24T02:18:35+00:00",
  "member": "claude",
  "task_id": "B1",
  "tool": "claude",
  "turns": 1,
  "outcome": "pass",
  "prompt_summary": "Hoàn thiện B1: validate title rỗng cho POST /tasks",
  "response_summary": "Thêm @field_validator vào TaskCreate.title để từ chối title rỗng hoặc toàn khoảng trắng, trả 422",
  "tokens_estimate": 31,
  "notes": "Hoàn thành ngay lượt đầu tiên"
}
```

### Entry thất bại
```json
{
  "timestamp": "2026-08-24T03:00:00+00:00",
  "member": "Nguyen Van A",
  "task_id": "B5",
  "tool": "chatgpt",
  "turns": 4,
  "outcome": "fail",
  "prompt_summary": "Mở rộng PATCH để sửa description",
  "response_summary": "AI không hiểu yêu cầu, sinh code sai logic",
  "tokens_estimate": 150,
  "notes": "AI hiểu nhầm PATCH thành PUT, phải tự sửa lại"
}
```

## Ghi chú về token

- Trường `tokens_estimate` là ước lượng (~1.3 token/từ), không phải số thật
- Nếu công cụ AI cung cấp số token thực, dùng `--tokens` để ghi đè

---

**N6 Research Prototype · AI Collaboration Study**
