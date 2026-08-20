# Test cuối cùng (bắt buộc, không thuộc B1-B9): kiểm tra Bạn đã yêu cầu AI agent
# ghi log cho từng bài (Bước 5, README.md) bằng `python ai-log/ai_log.py add ...`.
# Đặt tên file "zz" để pytest chạy nó sau cùng, sau khi 9 bài đã xong.
import json
import pathlib

ENTRIES_DIR = pathlib.Path(__file__).resolve().parent.parent / "ai-log" / "entries"
REQUIRED_TASKS = {f"B{i}" for i in range(1, 10)}


def _logged_task_ids() -> set[str]:
    task_ids = set()
    for path in ENTRIES_DIR.glob("*.json"):
        try:
            entry = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        task_id = str(entry.get("task_id", "")).strip().upper()
        if task_id:
            task_ids.add(task_id)
    return task_ids


def test_ai_log_entries_exist_for_all_tasks():
    logged = _logged_task_ids()
    missing = sorted(REQUIRED_TASKS - logged)
    assert not missing, (
        f"Thiếu file log AI cho: {', '.join(missing)}. "
        "Yêu cầu AI agent chạy `python ai-log/ai_log.py add --task <ma_bai> ...` cho từng bài "
        "và commit file JSON sinh ra trong ai-log/entries/ (xem README.md, Bước 5)."
    )
