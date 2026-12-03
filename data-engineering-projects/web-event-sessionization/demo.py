"""Run SQL sessionization against synthetic web events."""
import sqlite3
from pathlib import Path

with sqlite3.connect(":memory:") as db:
    db.execute("""CREATE TABLE events (
        event_id INTEGER PRIMARY KEY, visitor_id TEXT NOT NULL,
        event_minute INTEGER NOT NULL, event_type TEXT NOT NULL)""")
    db.executemany("INSERT INTO events VALUES (?, ?, ?, ?)", [
        (1, "A", 0, "view"), (2, "A", 29, "signup"),
        (3, "A", 59, "view"), (4, "B", 3, "view"),
        (5, "A", 59, "view"),
    ])
    query = Path(__file__).with_name("sessions.sql").read_text(encoding="utf-8")
    rows = db.execute(query).fetchall()
    expected = [("A", 1, 0, 29, 2, 1), ("A", 2, 59, 59, 2, 0), ("B", 1, 3, 3, 1, 0)]
    if rows != expected:
        raise AssertionError(rows)
    for row in rows:
        print(*row, sep=" | ")
