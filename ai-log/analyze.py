#!/usr/bin/env python3
"""
Phân tích ai-log/entries/log.jsonl — tính thử chỉ số hiệu quả cộng tác AI theo Trục B
(chất lượng đầu ra / chi phí bỏ ra) đã chốt trong PlanB.md.

Chạy: python ai-log/analyze.py
"""
import json
import pathlib
import sys
from collections import defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # tránh UnicodeEncodeError trên console Windows (cp1252)

LOG_FILE = pathlib.Path(__file__).parent / "entries" / "log.jsonl"
OUTCOME_WEIGHT = {"pass": 1.0, "partial": 0.5, "fail": 0.0}


def load_entries() -> list[dict]:
    if not LOG_FILE.exists():
        return []
    with open(LOG_FILE, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def analyze() -> None:
    entries = load_entries()
    if not entries:
        print(f"Chưa có log nào trong {LOG_FILE}")
        print("Chạy `python ai-log/ai_log.py add --help` để xem cách ghi log.")
        return

    by_member = defaultdict(list)
    for e in entries:
        by_member[e["member"]].append(e)

    header = f"{'Thành viên':<24} {'Số task':>8} {'Tổng lượt':>10} {'Token ước lượng':>16} {'Tỷ lệ pass':>12} {'Hiệu quả':>10}"
    print(header)
    print("-" * len(header))

    rows = []
    for member, es in by_member.items():
        total_turns = sum(e["turns"] for e in es)
        total_tokens = sum(e.get("tokens_estimate", 0) for e in es)
        outcome_score = sum(OUTCOME_WEIGHT[e["outcome"]] for e in es)
        pass_rate = outcome_score / len(es)
        efficiency = outcome_score / total_turns if total_turns else 0
        rows.append((member, len(es), total_turns, total_tokens, pass_rate, efficiency))

    for member, n_tasks, total_turns, total_tokens, pass_rate, efficiency in sorted(rows, key=lambda r: -r[5]):
        print(f"{member:<24} {n_tasks:>8} {total_turns:>10} {total_tokens:>16} {pass_rate * 100:>11.0f}% {efficiency:>10.3f}")

    print()
    print("Ghi chú:")
    print("  Hiệu quả = (điểm outcome: pass=1, partial=0.5, fail=0 cộng dồn) / tổng số lượt hỏi-đáp.")
    print("  Số càng cao = càng ít lượt hỏi mà vẫn ra được kết quả đúng — đúng ý 'ai vibe-code chất, ai đốt token'.")
    print("  Đây là số liệu THÔ để tham khảo nhanh — khi chấm chính thức Trục A/C (kỹ năng prompting,")
    print("  cấu trúc prompt) vẫn cần giám khảo đọc prompt_summary/notes trong log.jsonl, không chỉ dựa số này.")


if __name__ == "__main__":
    analyze()
