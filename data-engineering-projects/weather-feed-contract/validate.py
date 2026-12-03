"""Reject malformed JSON Lines weather feeds before downstream ingestion."""
import argparse
import json
import sys
from datetime import date


def validate(lines):
    seen = set()
    errors = []
    for line_number, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or set(row) != {"station", "day", "temp_tenths_c"}:
                raise ValueError("expected station, day, and temp_tenths_c")
            station, day, temperature = row["station"], row["day"], row["temp_tenths_c"]
            if not isinstance(station, str) or not station.strip() or station != station.strip():
                raise ValueError("station must be a nonempty trimmed string")
            if not isinstance(day, str) or date.fromisoformat(day).isoformat() != day:
                raise ValueError("day must use YYYY-MM-DD")
            if type(temperature) is not int or not -900 <= temperature <= 650:
                raise ValueError("temperature must be an integer from -900 through 650")
            key = (station, day)
            if key in seen:
                raise ValueError("duplicate station and day")
            seen.add(key)
        except ValueError as error:
            errors.append({"line": line_number, "error": str(error)})
    if not seen and not errors:
        errors.append({"line": None, "error": "empty feed"})
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feed", type=argparse.FileType("r", encoding="utf-8"))
    args = parser.parse_args()
    with args.feed:
        errors = validate(args.feed)
    print(json.dumps({"passed": not errors, "errors": errors}, indent=2))
    sys.exit(1 if errors else 0)
