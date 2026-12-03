# Weather Feed Contract Gate

Validate a synthetic daily weather feed before a warehouse load. The gate checks exact columns, station identifiers, calendar dates, integer temperature bounds in tenths of a degree Celsius, nonempty feeds, and uniqueness at station-day grain.

Use Python 3.11+ and run `python validate.py valid.jsonl` for a passing JSON report and exit code 0. Run `python validate.py invalid.jsonl` for errors on lines 2 and 3 and exit code 1. Orchestrators can use the exit code to block downstream loading. Validation tracks station-day keys in memory, so this demo is sized for small files.
