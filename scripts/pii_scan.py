#!/usr/bin/env python3
"""
Quét PII (thông tin cá nhân) đơn giản trong các file thay đổi của PR: email,
số điện thoại VN, số định danh 12 chữ số. Đây là 1 job trong pr-guard.yml —
job này thất bại (exit 1) thì PR không merge được (nếu đã bật branch protection,
xem SETUP_GITHUB.md).

Đây là bộ lọc regex đơn giản cho mục đích giáo dục/demo — KHÔNG phải công cụ
DLP đầy đủ, sẽ có false positive/negative. Với secret/API key thật, workflow
dùng gitleaks (xem pr-guard.yml) — công cụ đã kiểm chứng, không tự viết lại.
"""
import pathlib
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # tránh UnicodeEncodeError trên console Windows (cp1252)

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})")
PHONE_RE = re.compile(r"(?<!\d)(0|\+84)(\d{9,10})(?!\d)")
CCCD_RE = re.compile(r"(?<!\d)\d{12}(?!\d)")

# RFC 2606 dành riêng các domain này cho tài liệu/test — email dùng domain này trong
# code/test không phải PII thật, không cần chặn (đây là quy ước chuẩn ngành, không phải
# lỗ hổng tự chế).
SAFE_EMAIL_DOMAINS = {"example.com", "example.org", "example.net"}


def has_real_email(line: str) -> bool:
    for match in EMAIL_RE.finditer(line):
        if match.group(1).lower() not in SAFE_EMAIL_DOMAINS:
            return True
    return False

SKIP_PREFIXES = (".git/", "ai-log/entries/", "node_modules/", ".venv/", "__pycache__/")
ALLOWLIST_FILES = {"scripts/pii_scan.py", "README.md", "TASKS.md", "AI_LOG_GUIDE.md", "SETUP_GITHUB.md"}
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".lock", ".ico"}


def changed_files() -> list[str]:
    """Ưu tiên diff so với origin/main (đúng ngữ cảnh PR); fallback toàn bộ file tracked
    nếu không lấy được base (vd chạy local, chưa có origin/main); fallback cuối cùng là
    quét cả thư mục nếu chưa init git (vd mới giải nén template, chạy thử trước khi git init)."""
    try:
        base = subprocess.run(
            ["git", "merge-base", "origin/main", "HEAD"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        out = subprocess.run(
            ["git", "diff", "--name-only", base, "HEAD"],
            capture_output=True, text=True, check=True,
        ).stdout
        files = [f for f in out.splitlines() if f.strip()]
        if files:
            return files
    except Exception:
        pass

    try:
        out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout
        files = [f for f in out.splitlines() if f.strip()]
        if files:
            return files
    except Exception:
        pass

    return [
        str(p.relative_to("."))
        for p in pathlib.Path(".").rglob("*")
        if p.is_file() and not any(part in {".git", ".venv", "node_modules", "__pycache__"} for part in p.parts)
    ]


def should_skip(path_str: str) -> bool:
    if path_str in ALLOWLIST_FILES:
        return True
    if any(path_str.startswith(p) for p in SKIP_PREFIXES):
        return True
    if pathlib.Path(path_str).suffix in BINARY_SUFFIXES:
        return True
    return False


def scan() -> None:
    findings = []
    for f in changed_files():
        if should_skip(f):
            continue
        path = pathlib.Path(f)
        if not path.exists() or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        for i, line in enumerate(text.splitlines(), 1):
            if has_real_email(line):
                findings.append((f, i, "email", line.strip()[:100]))
            if PHONE_RE.search(line):
                findings.append((f, i, "so dien thoai", line.strip()[:100]))
            if CCCD_RE.search(line):
                findings.append((f, i, "CCCD/so dinh danh", line.strip()[:100]))

    if findings:
        print("Phát hiện khả năng lộ thông tin cá nhân (PII) trong các file thay đổi:")
        for f, i, kind, snippet in findings:
            print(f"  {f}:{i} [{kind}] {snippet}")
        print("\nNếu đây là dữ liệu test/fake, thêm file vào ALLOWLIST_FILES trong scripts/pii_scan.py.")
        sys.exit(1)
    else:
        print("Không phát hiện PII trong các file thay đổi.")


if __name__ == "__main__":
    scan()
