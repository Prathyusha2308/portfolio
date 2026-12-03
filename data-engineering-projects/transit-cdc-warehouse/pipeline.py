"""Apply transit route changes and retain the history of each route."""
import argparse
import csv
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS event_log (
    route_id TEXT NOT NULL, source_seq INTEGER NOT NULL,
    effective_at TEXT NOT NULL, action TEXT NOT NULL, route_name TEXT NOT NULL,
    PRIMARY KEY (route_id, source_seq)
);
CREATE VIEW IF NOT EXISTS route_history AS
WITH versions AS (
    SELECT *, LEAD(effective_at) OVER (
        PARTITION BY route_id ORDER BY effective_at, source_seq
    ) AS valid_to
    FROM event_log
)
SELECT route_id, route_name, effective_at AS valid_from, valid_to
FROM versions WHERE action = 'upsert' AND
    (valid_to IS NULL OR valid_to > effective_at);
"""


def load(database, source):
    with closing(sqlite3.connect(database)) as db:
        db.executescript(SCHEMA)
        with db, open(source, newline="", encoding="utf-8") as stream:
            db.execute("BEGIN IMMEDIATE")
            for row in csv.DictReader(stream):
                route = row["route_id"].strip()
                sequence = int(row["source_seq"])
                stamp = datetime.fromisoformat(row["effective_at"])
                action = row["action"]
                name = row["route_name"].strip()
                if not route or sequence < 1 or stamp.utcoffset() is None:
                    raise ValueError(f"Invalid identity or timestamp: {row}")
                if action not in {"upsert", "delete"} or (action == "upsert" and not name):
                    raise ValueError(f"Invalid route change: {row}")
                event = (route, sequence, stamp.astimezone(timezone.utc)
                         .isoformat(timespec="microseconds"), action, name)
                prior = db.execute(
                    "SELECT * FROM event_log WHERE route_id = ? AND source_seq = ?",
                    event[:2],
                ).fetchone()
                if prior is None:
                    db.execute("INSERT INTO event_log VALUES (?, ?, ?, ?, ?)", event)
                elif prior != event:
                    raise ValueError(f"Conflicting replay: {event[:2]}")
        return db.execute("SELECT * FROM route_history ORDER BY route_id, valid_from").fetchall()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database")
    parser.add_argument("source")
    args = parser.parse_args()
    for version in load(args.database, args.source):
        print(*version, sep=" | ")
