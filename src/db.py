import sqlite3
from pathlib import Path


DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "nerdnook.db"


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS readers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    membership_card TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS clerks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS comic_issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    series TEXT NOT NULL,
    issue_number INTEGER NOT NULL,
    universe TEXT NOT NULL,
    rental_days INTEGER NOT NULL DEFAULT 7
);

CREATE TABLE IF NOT EXISTS comic_copies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    comic_issue_id INTEGER NOT NULL REFERENCES comic_issues(id),
    inventory_code TEXT NOT NULL UNIQUE,
    condition_note TEXT NOT NULL DEFAULT 'good'
);

CREATE TABLE IF NOT EXISTS rentals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reader_id INTEGER NOT NULL REFERENCES readers(id),
    comic_copy_id INTEGER NOT NULL REFERENCES comic_copies(id),
    clerk_id INTEGER REFERENCES clerks(id),
    reserved_at TEXT NOT NULL,
    due_at TEXT,
    returned_at TEXT,
    status TEXT NOT NULL CHECK (status IN ('Reserved', 'Active', 'Returned', 'Cancelled', 'Overdue'))
);

CREATE TABLE IF NOT EXISTS notification_outbox (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipient TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TEXT NOT NULL,
    sent_at TEXT
);
"""


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_SQL)

    reader_count = conn.execute("SELECT COUNT(*) AS cnt FROM readers").fetchone()["cnt"]
    if reader_count == 0:
        conn.executemany(
            "INSERT INTO readers (name, email, membership_card) VALUES (?, ?, ?)",
            [
                ("Alex Mercer", "alex.example@nerdnook.local", "NN-001"),
                ("Samira Vance", "samira.example@nerdnook.local", "NN-002"),
            ],
        )

    clerk_count = conn.execute("SELECT COUNT(*) AS cnt FROM clerks").fetchone()["cnt"]
    if clerk_count == 0:
        conn.execute(
            "INSERT INTO clerks (name, email) VALUES (?, ?)",
            ("Jordan Lee", "jordan.clerk@nerdnook.local"),
        )

    issue_count = conn.execute("SELECT COUNT(*) AS cnt FROM comic_issues").fetchone()["cnt"]
    if issue_count == 0:
        conn.executemany(
            "INSERT INTO comic_issues (title, series, issue_number, universe, rental_days) VALUES (?, ?, ?, ?, ?)",
            [
                ("Batman: Year One", "Batman", 404, "DC", 7),
                ("Spider-Man: Blue", "Spider-Man: Blue", 1, "Marvel", 7),
            ],
        )

    copy_count = conn.execute("SELECT COUNT(*) AS cnt FROM comic_copies").fetchone()["cnt"]
    if copy_count == 0:
        conn.executemany(
            "INSERT INTO comic_copies (comic_issue_id, inventory_code, condition_note) VALUES (?, ?, ?)",
            [
                (1, "BAT-404-01", "intact"),
                (1, "BAT-404-02", "intact"),
                (1, "BAT-404-03", "intact"),
            ],
        )

    conn.commit()