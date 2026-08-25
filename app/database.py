import sqlite3
import json
import os

DB_PATH = os.getenv("DATABASE_URL", "vibe_eval.db")
# Nếu có "sqlite:///", cắt bỏ nó đi
if DB_PATH.startswith("sqlite:///"):
    DB_PATH = DB_PATH.replace("sqlite:///", "")

class SQLiteDict:
    def __init__(self, table_name):
        self.table_name = table_name
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(f"CREATE TABLE IF NOT EXISTS {table_name} (key TEXT PRIMARY KEY, value TEXT)")

    def _get_conn(self):
        # Tạo kết nối mới cho mỗi request để tránh lỗi cross-thread của SQLite trong FastAPI
        return sqlite3.connect(DB_PATH, timeout=10.0)

    def __getitem__(self, key):
        with self._get_conn() as conn:
            cur = conn.execute(f"SELECT value FROM {self.table_name} WHERE key=?", (str(key),))
            row = cur.fetchone()
            if row:
                return json.loads(row[0])
            raise KeyError(key)

    def __setitem__(self, key, value):
        with self._get_conn() as conn:
            conn.execute(
                f"INSERT OR REPLACE INTO {self.table_name} (key, value) VALUES (?, ?)",
                (str(key), json.dumps(value))
            )

    def __contains__(self, key):
        with self._get_conn() as conn:
            cur = conn.execute(f"SELECT 1 FROM {self.table_name} WHERE key=?", (str(key),))
            return cur.fetchone() is not None

    def __delitem__(self, key):
        with self._get_conn() as conn:
            conn.execute(f"DELETE FROM {self.table_name} WHERE key=?", (str(key),))


    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    def values(self):
        with self._get_conn() as conn:
            cur = conn.execute(f"SELECT value FROM {self.table_name}")
            return [json.loads(row[0]) for row in cur.fetchall()]

    def clear(self):
        with self._get_conn() as conn:
            conn.execute(f"DELETE FROM {self.table_name}")


users_db = SQLiteDict("users")
tasks_db = SQLiteDict("tasks")
eval_db = SQLiteDict("evaluations")

def next_task_id() -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("SELECT MAX(CAST(key AS INTEGER)) FROM tasks")
        row = cur.fetchone()
        return (row[0] or 0) + 1

def reset_db() -> None:
    """Dùng trong test để mỗi test bắt đầu từ trạng thái sạch."""
    users_db.clear()
    tasks_db.clear()


def init_db() -> None:
    path = DB_PATH
    if path.startswith("sqlite:///"):
        path = path.replace("sqlite:///", "")
    with sqlite3.connect(path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ontic_telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                submission_id INTEGER,
                user_id TEXT NOT NULL DEFAULT 'anonymous',
                raw_events_encrypted TEXT,
                kps REAL,
                cad REAL,
                sv REAL,
                hl REAL,
                err REAL,
                bur REAL,
                archetype TEXT,
                coherence_score REAL,
                resonance_index REAL,
                is_sovereign INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


from contextlib import contextmanager

@contextmanager
def get_conn():
    path = DB_PATH
    if path.startswith("sqlite:///"):
        path = path.replace("sqlite:///", "")
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

