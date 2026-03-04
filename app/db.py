import sqlite3
from contextlib import contextmanager
from .settings import Settings

settings = Settings()

def init_db() -> None:
    with sqlite3.connect(settings.db_path) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            long_url TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            is_disabled INTEGER NOT NULL DEFAULT 0,
            clicks INTEGER NOT NULL DEFAULT 0
        )
        """)

                # Migration: add clicks column if upgrading an existing DB
        cols = conn.execute("PRAGMA table_info(links)").fetchall()
        col_names = {row[1] for row in cols}  # row[1] is column name
        if "clicks" not in col_names:
            conn.execute("ALTER TABLE links ADD COLUMN clicks INTEGER NOT NULL DEFAULT 0")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_links_disabled ON links(is_disabled)")
        conn.commit()

def get_clicks(link_id: int) -> int | None:
    with get_conn() as conn:
        cur = conn.execute("SELECT clicks FROM links WHERE id = ?", (link_id,))
        row = cur.fetchone()
        return int(row["clicks"]) if row else None

@contextmanager
def get_conn():
    conn = sqlite3.connect(settings.db_path)
    try:
        conn.row_factory = sqlite3.Row
        yield conn
    finally:
        conn.close()

def insert_link(long_url: str) -> int:
    with get_conn() as conn:
        cur = conn.execute("INSERT INTO links (long_url) VALUES (?)", (long_url,))
        conn.commit()
        return int(cur.lastrowid)

def get_link_by_id(link_id: int):
    with get_conn() as conn:
        cur = conn.execute(
            "SELECT id, long_url, is_disabled FROM links WHERE id = ?",
            (link_id,),
        )
        return cur.fetchone()

def disable_link(link_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("UPDATE links SET is_disabled = 1 WHERE id = ?", (link_id,))
        conn.commit()
        return cur.rowcount > 0


def increment_clicks(link_id: int) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE links SET clicks = clicks + 1 WHERE id = ? AND is_disabled = 0",
            (link_id,),
        )
        conn.commit()
