"""Validate the published samples. No container access required."""
import csv
from datetime import time
from pathlib import Path

with Path(__file__).with_name("health.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))
if len(rows) != 11:
    raise SystemExit("Expected 11 observations")
for field in ("sample_pst", "last_probe_start_pst"):
    times = [time.fromisoformat(r[field]) for r in rows]
    if any(a >= b for a, b in zip(times, times[1:])):
        raise SystemExit(f"Stale or unordered timestamps in {field}")
for i, row in enumerate(rows, 1):
    if (row["status"], row["failing_streak"], row["exit_code"]) != ("healthy", "0", "0"):
        raise SystemExit(f"Check sample {i}")
print("11 healthy samples with distinct, advancing probe times")
