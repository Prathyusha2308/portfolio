# Web Event Sessionization

Turn synthetic website events into one row per visitor session. The SQL uses `LAG` to measure inactivity and a running sum to assign session IDs. A gap of at least 30 minutes opens a new session. Event ID makes ordering deterministic when timestamps tie.

Run `python demo.py` with Python 3.11+. The demo verifies the exact 30-minute boundary, tied timestamps, visitor isolation, and signup counts. Expect three output rows across two visitors. Columns are visitor, session number, start minute, end minute, event count, and signup count.

The example processes one complete batch, with times expressed as minutes from a common origin.
