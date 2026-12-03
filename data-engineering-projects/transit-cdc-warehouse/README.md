# Transit Route CDC Warehouse

Transit analysts need to know the route name that was valid on the day a trip happened. This local warehouse ingests synthetic change-data-capture events and exposes a Type 2 route history in SQLite.

## Run the demo

From this directory, use Python 3.11 or later.

```sh
python pipeline.py transit.db events.csv
python pipeline.py transit.db events.csv
```

Both runs print three history rows. R1 is Downtown Express in January, Central Express in February, and inactive starting March 1. R2 has an open-ended Airport Link version.

Each event is keyed by route ID and source sequence. An identical replay is idempotent, while a conflicting replay rolls back the batch. The history view sorts by effective time and uses source sequence to break ties. It handles a deletion by ending the prior active interval. All timestamps are normalized to UTC.

## Query the warehouse

To join a trip to its historical route name, use route ID and a half-open validity interval. Store the trip timestamp in the same canonical UTC format as the dimension.

```sql
SELECT route_name
FROM route_history
WHERE route_id = :route_id
  AND valid_from <= :trip_timestamp
  AND (valid_to IS NULL OR :trip_timestamp < valid_to);
```

The demo ingests CSV change events. It computes history at query time and keeps the full source event log for replay.
