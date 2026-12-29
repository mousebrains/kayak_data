#!/usr/bin/env python3
"""Which gauge suits the Jarbidge run, and what do its flow ranges mean there?

Standard library only. Downloads USGS daily and field-measured discharge into
--cache (kept between runs), then writes ../data/results.json and prints it.

    python3 analysis/Jarbidge/scripts/compare_gauges.py --cache /tmp/jarbidge
"""

import argparse
import datetime as dt
import json
import math
import random
import statistics as st
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

JARBIDGE, BRUNEAU, EAST_FORK = "13162225", "13168500", "13162500"
MOUTH = "13162670"  # Jarbidge above mouth: hand measurements only
END = "2026-12-27"
DV = (
    "https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites={}&parameterCd=00060"
    "&statCd=00003&startDT=1900-01-01&endDT=" + END
)
FM = (
    "https://api.waterdata.usgs.gov/ogcapi/v0/collections/field-measurements/items"
    "?f=json&monitoring_location_id=USGS-{}&parameter_code=00060&limit=5000"
)


def fetch(cache: Path, name: str, url: str) -> None:
    path = cache / name
    for attempt in range(3):  # USGS occasionally stalls; a retry usually clears it
        if path.exists():
            return
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                path.write_bytes(r.read())
        except OSError:
            if attempt == 2:
                raise


def daily(cache: Path, site: str) -> dict[dt.date, float]:
    out: dict[dt.date, float] = {}
    col = None
    for line in (cache / f"dv_{site}.rdb").read_text().splitlines():
        if line.startswith("#"):
            continue
        cells = line.split("\t")
        if col is None:
            col = next(i for i, c in enumerate(cells) if c.endswith("00060_00003"))
        elif cells[0] == "USGS":
            try:
                out[dt.date.fromisoformat(cells[2])] = float(cells[col])
            except ValueError:
                pass  # ice, equipment, blank
    return out


def measured(cache: Path) -> list[tuple[dt.date, float]]:
    """(local date, cfs) of each hand measurement at the mouth, MST."""
    feats = json.loads((cache / f"fm_{MOUTH}.json").read_text())["features"]
    rows = []
    for f in feats:
        when = dt.datetime.fromisoformat(f["properties"]["time"]) - dt.timedelta(hours=7)
        rows.append((when.date(), float(f["properties"]["value"])))
    return sorted(rows)


def quantile(v, p):
    s = sorted(v)
    return s[min(len(s) - 1, int(p * len(s)))]


def fit(pairs):
    """log-log least squares: returns (exponent, log coefficient)."""
    x = [math.log(a) for a, _ in pairs]
    y = [math.log(b) for _, b in pairs]
    mx, my = st.mean(x), st.mean(y)
    s = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    return s, my - s * mx


def holdout_errors(rows):
    """|log error| at each visit, fitted with that visit's date left out."""
    errs = []
    for date, gauge, truth in rows:
        s, c = fit([(g, q) for d, g, q in rows if d != date])
        errs.append(abs(math.log(truth) - c - s * math.log(gauge)))
    return errs


def spring(t):
    return (4, 15) <= (t.month, t.day) <= (6, 30)


def by_year(days, values, given, centre):
    out: dict[int, list[float]] = {}
    for t in days:
        if spring(t) and 0.85 * centre <= given[t] <= 1.15 * centre:
            out.setdefault(t.year, []).append(values[t])
    return out


def year_boot(groups, rng):
    years = list(groups)
    return st.median(v for y in rng.choices(years, k=len(years)) for v in groups[y])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, required=True)
    cache = ap.parse_args().cache
    cache.mkdir(parents=True, exist_ok=True)
    jobs = [(f"dv_{s}.rdb", DV.format(s)) for s in (JARBIDGE, BRUNEAU, EAST_FORK)]
    jobs.append((f"fm_{MOUTH}.json", FM.format(MOUTH)))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda j: fetch(cache, *j), jobs))

    jar, bru, ef = (daily(cache, s) for s in (JARBIDGE, BRUNEAU, EAST_FORK))
    rng = random.Random(1)
    pct = lambda e: round(100 * (math.exp(e) - 1))
    both = sorted(t for t in jar if t in bru and jar[t] > 0)
    res: dict = {
        "end_date": END,
        "shared_days": len(both),
        "jarbidge_max_daily_mean": max(jar.values()),
        "east_fork_max_daily_mean": max(ef.values()),
    }

    res["monthly_medians"] = {
        m: {
            "jarbidge": st.median(jar[t] for t in both if t.month == m),
            "bruneau": st.median(bru[t] for t in both if t.month == m),
        }
        for m in range(3, 8)
    }

    visits = [
        (d, jar[d], bru[d], q)
        for d, q in measured(cache)
        if d in jar and d in bru and 3 <= d.month <= 6
    ]
    ej = holdout_errors([(d, j, q) for d, j, _, q in visits])
    eb = holdout_errors([(d, b, q) for d, _, b, q in visits])
    res["mouth_test_mar_jun"] = {
        "visits": len(visits),
        "dates": len({v[0] for v in visits}),
        "jarbidge_median_error_pct": pct(st.median(ej)),
        "bruneau_median_error_pct": pct(st.median(eb)),
        "jarbidge_closer": sum(a < b for a, b in zip(ej, eb)),
        "rows": [[str(d), j, b, q] for d, j, b, q in visits],
    }

    s, c = fit([(j, q) for _, j, _, q in visits if q >= 100])
    res["mouth_from_jarbidge"] = {"coefficient": round(math.exp(c), 2), "exponent": round(s, 3)}

    res["bruneau_to_jarbidge_apr15_jun30"] = {}
    res["east_fork_over_jarbidge_apr15_jun30"] = {}
    ef_days = [t for t in ef if t in bru]
    for centre in (500, 700, 1000, 1500, 2500, 4000):
        gj, ge = by_year(both, jar, bru, centre), by_year(ef_days, ef, bru, centre)
        vj = [v for g in gj.values() for v in g]
        ve = [v for g in ge.values() for v in g]
        bj = [year_boot(gj, rng) for _ in range(1000)]
        br = [year_boot(ge, rng) / year_boot(gj, rng) for _ in range(1000)]
        res["bruneau_to_jarbidge_apr15_jun30"][centre] = {
            "median": round(st.median(vj)),
            "ci95": [round(quantile(bj, 0.025)), round(quantile(bj, 0.975))],
            "days": len(vj),
            "years": len(gj),
        }
        res["east_fork_over_jarbidge_apr15_jun30"][centre] = {
            "ratio": round(st.median(ve) / st.median(vj), 2),
            "ci95": [round(quantile(br, 0.025), 2), round(quantile(br, 0.975), 2)],
            "east_fork_years": len(ge),
        }

    years = range(1999, 2027)
    res["days_per_year"] = {}
    for lo, hi in ((70, 400), (100, 400), (200, 400), (700, 2500), (100, 1000), (200, 1000)):
        v = [jar[t] for t in jar if t.year in years]
        res["days_per_year"][f"{lo}-{hi}"] = {
            "in_range": round(sum(lo <= x <= hi for x in v) / len(years), 1),
            "above": round(sum(x > hi for x in v) / len(years), 1),
        }

    out = Path(__file__).resolve().parent.parent / "data" / "results.json"
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
