#!/usr/bin/env python3
"""
Xác nhận PR có kèm file log AI (JSON) do agent xuất ra — bắt buộc theo AI_LOG_GUIDE.md.
Job này trong pr-guard.yml chặn merge nếu PR sửa app/tests mà không có file log tương
ứng trong ai-log/entries/*.json — tránh trường hợp merge code mà quên/lười ghi log AI
(dữ liệu Pha A là mục đích chính của bài toán 4, N6).
"""
import sys

from pii_scan import changed_files  # tái dùng logic lấy diff của PR

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # tránh UnicodeEncodeError trên console Windows (cp1252)

CODE_PREFIXES = ("app/", "tests/")


def check() -> None:
    files = changed_files()
    if not any(f.startswith(CODE_PREFIXES) for f in files):
        print("PR không sửa app/ hoặc tests/ — bỏ qua kiểm tra AI log.")
        return

    log_files = [f for f in files if f.startswith("ai-log/entries/") and f.endswith(".json")]
    if not log_files:
        print("PR có sửa code nhưng KHÔNG thấy file log AI mới trong ai-log/entries/*.json.")
        print("Bắt buộc: yêu cầu AI agent chạy `python ai-log/ai_log.py add ...` sau khi làm xong task")
        print("(xem AI_LOG_GUIDE.md) — lệnh này tự sinh 1 file JSON, nhớ commit file đó cùng PR.")
        sys.exit(1)

    print(f"Tìm thấy {len(log_files)} file log AI trong PR: {', '.join(log_files)}")


if __name__ == "__main__":
    check()
