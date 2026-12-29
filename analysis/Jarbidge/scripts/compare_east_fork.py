#!/usr/bin/env python3
"""What does the East Fork Jarbidge's flow range mean on its own gauge?

Compares Idaho Power's East Fork gauge (13162500) with USGS 13162225, Jarbidge
below Jarbidge, over their shared daily record. Standard library only. Downloads
two files into --cache (kept between runs), then writes ../data/east_fork.json
and prints it.

    python3 analysis/Jarbidge/scripts/compare_east_fork.py --cache /tmp/jarbidge
"""

import argparse
import csv
import datetime as dt
import json
import math
import random
import statistics as st
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

END = dt.date(2026, 12, 27)  # last complete day when this was run
SOURCES = {
    "ipc_13162500.csv": (
        "https://idastream.idahopower.com/Export/BulkExport?DateRange=EntirePeriodOfRecord"
        "&TimeZone=0&Interval=PointsAsRecorded&ExportFormat=csv"
        "&Datasets%5B0%5D.DatasetName=Flow.DayMean%4013162500"
        "&Datasets%5B0%5D.Calculation=Instantaneous&Datasets%5B0%5D.UnitId="
    ),
    "dv_13162225_ef.rdb": (
        "https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites=13162225&parameterCd=00060"
        f"&statCd=00003&startDT=2006-01-01&endDT={END}"
    ),
}


def fetch(cache: Path, name: str, url: str) -> None:
    path = cache / name
    if not path.exists():
        with urllib.request.urlopen(url, timeout=60) as r:
            path.write_bytes(r.read())


def keep(out, day, text):
    try:
        value = float(text)
    except ValueError:
        return  # ice, equipment, blank
    if day <= END and not math.isnan(value) and value > 0:
        out[day] = value


def idaho_power(path: Path) -> dict[dt.date, float]:
    """Daily means, stamped 07:00 UTC: midnight MST at the start of the day."""
    out: dict[dt.date, float] = {}
    for row in csv.reader(path.read_text().splitlines()):
        if row and row[0][:4].isdigit():
            keep(out, dt.date.fromisoformat(row[0][:10]), row[1])
    return out


def usgs(path: Path) -> dict[dt.date, float]:
    out: dict[dt.date, float] = {}
    col = None
    for line in path.read_text().splitlines():
        cells = line.split("\t")
        if line.startswith("#"):
            continue
        if col is None:
            col = next(i for i, c in enumerate(cells) if c.endswith("00060_00003"))
        elif cells[0] == "USGS":
            keep(out, dt.date.fromisoformat(cells[2]), cells[col])
    return out


def quantile(v, p):
    s = sorted(v)
    return s[min(len(s) - 1, int(p * len(s)))]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, required=True)
    cache = ap.parse_args().cache
    cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda kv: fetch(cache, *kv), SOURCES.items()))
    east, jar = idaho_power(cache / "ipc_13162500.csv"), usgs(cache / "dv_13162225_ef.rdb")
    rng = random.Random(1)
    days = [t for t in east if t in jar]
    season = [t for t in days if 4 <= t.month <= 7]
    high = [east[t] / jar[t] for t in season if jar[t] >= 100]
    res: dict = {
        "end_date": str(END),
        "shared_days": len(days),
        "first_shared_day": str(min(days)),
        "ratio_when_jarbidge_at_least_100": {
            "median": round(st.median(high), 2),
            "p10_p90": [round(quantile(high, p), 2) for p in (0.1, 0.9)],
            "days": len(high),
        },
        "jarbidge_to_east_fork_apr_jul": {},
    }
    for centre in (70, 100, 150, 200, 300, 400):
        by_year = defaultdict(list)
        for t in season:
            if 0.85 * centre <= jar[t] <= 1.15 * centre:
                by_year[t.year].append(east[t])
        years = list(by_year)
        v = [x for g in by_year.values() for x in g]
        boot = [
            st.median(x for y in rng.choices(years, k=len(years)) for x in by_year[y])
            for _ in range(1000)
        ]
        res["jarbidge_to_east_fork_apr_jul"][centre] = {
            "median": round(st.median(v)),
            "ci95": [round(quantile(boot, 0.025)), round(quantile(boot, 0.975))],
            "p10_p90": [round(quantile(v, 0.1)), round(quantile(v, 0.9))],
            "days": len(v),
            "years": len(years),
        }
    years = range(2007, 2027)
    res["days_per_year_2007_2026"] = {
        name: round(sum(lo <= g[t] <= hi for t in g if t.year in years) / len(years), 1)
        for name, g, lo, hi in (
            ("jarbidge_100_1000", jar, 100, 1000),
            ("east_fork_100_1000", east, 100, 1000),
            ("east_fork_165_1000", east, 165, 1000),
            ("east_fork_165_250", east, 165, 250),
        )
    }
    res["east_fork_days_over_1000"] = [str(t) for t in sorted(east) if east[t] > 1000]
    out = Path(__file__).resolve().parent.parent / "data" / "east_fork.json"
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
