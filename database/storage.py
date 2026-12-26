import sqlite3, json
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent / "fde_history.sqlite3"

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            label TEXT NOT NULL,
            report_json TEXT NOT NULL
        )""")

def save_analysis(label: str, report: dict) -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as con:
        cur = con.execute(
            "INSERT INTO analyses(created_at,label,report_json) VALUES(?,?,?)",
            (datetime.now(timezone.utc).isoformat(), label, json.dumps(report, ensure_ascii=False, default=str))
        )
        return cur.lastrowid

def list_analyses():
    init_db()
    with sqlite3.connect(DB_PATH) as con:
        return con.execute("SELECT id, created_at, label FROM analyses ORDER BY id DESC").fetchall()
