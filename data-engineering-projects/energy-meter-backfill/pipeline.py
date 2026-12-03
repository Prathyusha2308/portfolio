"""Load versioned 15-minute energy readings and recalculate affected UTC days."""
import argparse
import csv
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS readings (
    meter_id TEXT NOT NULL, interval_start TEXT NOT NULL, revision INTEGER NOT NULL,
    watt_hours INTEGER NOT NULL, PRIMARY KEY (meter_id, interval_start)
);
CREATE TABLE IF NOT EXISTS daily_energy (
    meter_id TEXT NOT NULL, day TEXT NOT NULL, watt_hours INTEGER NOT NULL,
    intervals INTEGER NOT NULL, PRIMARY KEY (meter_id, day)
);
"""


def load(database, source):
    with closing(sqlite3.connect(database)) as db:
        db.executescript(SCHEMA)
        with db, open(source, newline="", encoding="utf-8") as stream:
            db.execute("BEGIN IMMEDIATE")
            changed_days = set()
            for row in csv.DictReader(stream):
                meter = row["meter_id"].strip()
                raw_stamp = datetime.fromisoformat(row["interval_start"])
                revision = int(row["revision"])
                watt_hours = int(row["watt_hours"])
                if not meter or raw_stamp.utcoffset() is None or revision < 1 or watt_hours < 0:
                    raise ValueError(f"Invalid reading: {row}")
                stamp = raw_stamp.astimezone(timezone.utc)
                if stamp.minute % 15 or stamp.second or stamp.microsecond:
                    raise ValueError(f"Reading is outside a 15-minute boundary: {row}")
                key = (meter, stamp.isoformat())
                prior = db.execute(
                    "SELECT revision, watt_hours FROM readings WHERE meter_id = ? AND interval_start = ?",
                    key,
                ).fetchone()
                if prior and prior[0] == revision and prior[1] != watt_hours:
                    raise ValueError(f"Conflicting revision: {key}")
                if prior and prior[0] >= revision:
                    continue
                db.execute("INSERT OR REPLACE INTO readings VALUES (?, ?, ?, ?)",
                           (*key, revision, watt_hours))
                changed_days.add((meter, stamp.date().isoformat()))
            for meter, day in sorted(changed_days):
                db.execute("""
                    INSERT OR REPLACE INTO daily_energy
                    SELECT ?, ?, SUM(watt_hours), COUNT(*)
                    FROM readings WHERE meter_id = ? AND interval_start LIKE ?
                """, (meter, day, meter, day + "T%"))
        return db.execute("SELECT * FROM daily_energy ORDER BY meter_id, day").fetchall()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database")
    parser.add_argument("source")
    args = parser.parse_args()
    for meter, day, watt_hours, intervals in load(args.database, args.source):
        print(f"{meter} | {day} | {watt_hours} Wh | {intervals}/96 intervals")
