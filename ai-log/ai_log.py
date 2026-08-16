#!/usr/bin/env python3
"""
Ghi lại 1 lượt cộng tác với AI khi làm 1 nhiệm vụ trong TASKS.md.

Đây là công cụ thu dữ liệu Pha A (đo hiệu quả cộng tác AI) cho bài toán 4 — N6.
Chạy sau mỗi lần bạn dùng AI để hoàn thành (hoặc thử hoàn thành) một task.

Ví dụ:
    python ai-log/ai_log.py add \
        --member "Nguyen Van A" \
        --task T1 \
        --tool claude \
        --turns 3 \
        --outcome pass \
        --prompt "Viết endpoint POST /tasks validate title không rỗng, trả 201 kèm task vừa tạo" \
        --notes "AI ra đúng ngay lượt 1, 2 lượt sau chỉ để sửa response model"

Xem AI_LOG_GUIDE.md để biết quy ước ghi log đầy đủ.
"""
import argparse
import datetime
import json
import pathlib
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # tránh UnicodeEncodeError trên console Windows (cp1252)

LOG_FILE = pathlib.Path(__file__).parent / "entries" / "log.jsonl"


def estimate_tokens(text: str) -> int:
    """Ước lượng thô số token từ số từ — KHÔNG phải số token thật từ API.
    Dùng khi không có --tokens chính xác. ~1.3 token/từ là xấp xỉ cho văn bản
    tiếng Anh kỹ thuật; với tiếng Việt tỷ lệ thực tế thường cao hơn (xem PlanB.md)."""
    if not text:
        return 0
    return max(1, round(len(text.split()) * 1.3))


def add_entry(args: argparse.Namespace) -> None:
    entry = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "member": args.member,
        "task_id": args.task,
        "tool": args.tool,
        "turns": args.turns,
        "outcome": args.outcome,
        "prompt_summary": args.prompt,
        "tokens_estimate": args.tokens if args.tokens else estimate_tokens(args.prompt),
        "notes": args.notes or "",
    }
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(
        f"Đã ghi log: task={entry['task_id']} tool={entry['tool']} "
        f"turns={entry['turns']} outcome={entry['outcome']} "
        f"tokens~{entry['tokens_estimate']}"
    )
    print(f"   → {LOG_FILE}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ghi log quá trình cộng tác AI (Pha A) — bài toán 4, N6")
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Thêm 1 entry log sau khi làm xong (hoặc bỏ cuộc) 1 task")
    add_p.add_argument("--member", required=True, help="Tên hoặc MSSV thành viên đã thực hiện")
    add_p.add_argument("--task", required=True, help="Mã nhiệm vụ trong TASKS.md, vd T1, T2...")
    add_p.add_argument(
        "--tool", required=True,
        choices=["claude", "chatgpt", "copilot", "cursor", "gemini", "khac"],
    )
    add_p.add_argument("--turns", type=int, required=True, help="Số lượt hỏi-đáp đã dùng cho task này")
    add_p.add_argument(
        "--outcome", required=True, choices=["pass", "fail", "partial"],
        help="pass = xong đúng yêu cầu, partial = làm được một phần, fail = không ra được gì dùng được",
    )
    add_p.add_argument("--prompt", default="", help="Tóm tắt hoặc nguyên văn prompt chính đã dùng")
    add_p.add_argument("--tokens", type=int, default=0, help="Số token thật nếu công cụ AI cho biết (ưu tiên hơn ước lượng)")
    add_p.add_argument("--notes", default="", help="Ghi chú thêm (vd: AI hiểu sai yêu cầu ở đâu, phải sửa gì)")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "add":
        add_entry(args)


if __name__ == "__main__":
    main()
