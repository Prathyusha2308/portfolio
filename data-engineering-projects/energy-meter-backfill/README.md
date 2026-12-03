# Energy Meter Backfill

A utility receives readings in batches. Some readings arrive late and others are corrected. This local pipeline updates affected historical daily aggregates using synthetic readings.

## Run the demo

From this directory, use Python 3.11 or later.

```sh
python pipeline.py energy.db initial.csv
python pipeline.py energy.db late.csv
python pipeline.py energy.db late.csv
```

The first batch reports 300 Wh on January 1 and 400 Wh on January 2. The second batch updates January 1 to 550 Wh across two intervals and leaves January 2 at 400 Wh. The replay produces the same result.

The reading grain is one meter per 15-minute UTC interval. The latest revision wins, and an older revision is ignored. A conflict at the current revision rolls back the batch. Updates to readings and daily totals commit together. Only meter-days touched by a new or revised reading are recalculated.

The daily table includes the observed interval count. A full UTC day has 96 intervals, so consumers can identify incomplete daily totals. The pipeline reports observed energy without filling missing readings.
