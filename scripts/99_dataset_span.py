"""Utility: compute min/max datetime span of journeys.csv.

Run:
    python scripts/99_dataset_span.py
"""

import csv
import datetime
from pathlib import Path


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    path = project_root / "journeys.csv"

    sep = ";"
    min_start: datetime.datetime | None = None
    max_end: datetime.datetime | None = None
    n = 0

    with path.open("r", encoding="utf-8") as f:
        reader = csv.reader(f, delimiter=sep)
        header = next(reader)
        idx = {name: i for i, name in enumerate(header)}

        for row in reader:
            try:
                sy = int(row[idx["Start Year"]])
                sm = int(row[idx["Start Month"]])
                sd = int(row[idx["Start Date"]])
                sh = int(row[idx["Start Hour"]])
                smin = int(row[idx["Start Minute"]])

                ey = int(row[idx["End Year"]])
                em = int(row[idx["End Month"]])
                ed = int(row[idx["End Date"]])
                eh = int(row[idx["End Hour"]])
                emin = int(row[idx["End Minute"]])
            except Exception:
                continue

            if sy < 100:
                sy += 2000
            if ey < 100:
                ey += 2000

            start_dt = datetime.datetime(sy, sm, sd, sh, smin)
            end_dt = datetime.datetime(ey, em, ed, eh, emin)

            if min_start is None or start_dt < min_start:
                min_start = start_dt
            if max_end is None or end_dt > max_end:
                max_end = end_dt

            n += 1

    print(f"rows={n}")
    print(f"min_start={min_start}")
    print(f"max_end={max_end}")


if __name__ == "__main__":
    main()
