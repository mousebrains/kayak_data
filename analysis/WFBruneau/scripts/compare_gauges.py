#!/usr/bin/env python3
"""Which gauge suits the West Fork Bruneau, and what do its flow ranges mean there?

Standard library only. Downloads USGS daily and field-measured discharge into
--cache (kept between runs), then writes ../data/results.json and prints it.

    python3 analysis/WFBruneau/scripts/compare_gauges.py --cache /tmp/wfbruneau
"""

import argparse
import datetime as dt
import json
import math
import random
import statistics as st
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROWLAND, HOT_SPRING, JARBIDGE = "13161500", "13168500", "13162225"
SHEEP, EAST_FORK_OLD = "13164600", "13167500"
TAKE_OUT, JARBIDGE_MOUTH = "13162050", "13162670"  # hand measurements only
END = "2026-12-17"  # last day both Rowland and Hot Spring reported
DAY = dt.timedelta(days=1)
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


def measured(cache: Path, site: str) -> dict[dt.date, float]:
    """{local date (MST): cfs} of the hand measurements at a site."""
    feats = json.loads((cache / f"fm_{site}.json").read_text())["features"]
    out = {}
    for f in feats:
        when = dt.datetime.fromisoformat(f["properties"]["time"]) - dt.timedelta(hours=7)
        out[when.date()] = float(f["properties"]["value"])
    return dict(sorted(out.items()))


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
    """|log error| at each visit, fitted with that visit's whole year left out."""
    errs = []
    for date, gauge, truth in rows:
        s, c = fit([(g, q) for d, g, q in rows if d.year != date.year])
        errs.append(abs(math.log(truth) - c - s * math.log(gauge)))
    return errs


def solve(rows, y):
    """Least squares by normal equations (a handful of columns)."""
    n = len(rows[0])
    a = [
        [sum(r[i] * r[j] for r in rows) for j in range(n)] + [sum(r[i] * t for r, t in zip(rows, y))]
        for i in range(n)
    ]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(a[k][i]))
        a[i], a[p] = a[p], a[i]
        for k in range(n):
            if k != i:
                f = a[k][i] / a[i][i]
                a[k] = [u - f * w for u, w in zip(a[k], a[i])]
    return [a[i][n] / a[i][i] for i in range(n)]


def convert(hs, row, centre, months, rng):
    """Rowland on days Hot Spring is within 15% of centre; CI resamples whole years."""
    by_year = defaultdict(list)
    for t, h in hs.items():
        if t.month in months and t in row and 0.85 * centre <= h <= 1.15 * centre:
            by_year[t.year].append(row[t])
    v = [x for g in by_year.values() for x in g]
    years = list(by_year)
    boot = [
        st.median(x for y in rng.choices(years, k=len(years)) for x in by_year[y])
        for _ in range(500)
    ]
    return {
        "median": round(st.median(v)),
        "ci95": [round(quantile(boot, 0.025)), round(quantile(boot, 0.975))],
        "p10_p90": [round(quantile(v, 0.1)), round(quantile(v, 0.9))],
        "days": len(v),
        "years": len(years),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, required=True)
    cache = ap.parse_args().cache
    cache.mkdir(parents=True, exist_ok=True)
    sites = (ROWLAND, HOT_SPRING, JARBIDGE, SHEEP, EAST_FORK_OLD)
    jobs = [(f"dv_{s}.rdb", DV.format(s)) for s in sites]
    jobs += [(f"fm_{s}.json", FM.format(s)) for s in (TAKE_OUT, JARBIDGE_MOUTH)]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda j: fetch(cache, *j), jobs))

    row, hs, jar, sheep, ef = (daily(cache, s) for s in sites)
    row = {t: v for t, v in row.items() if v > 0}
    rng = random.Random(1)
    pct = lambda e: round(100 * (math.exp(e) - 1))
    spring = range(3, 7)
    res: dict = {"end_date": END, "rowland_max_daily_mean": max(row.values())}

    res["hot_spring_to_rowland"] = {
        name: {c: convert(hs, row, c, months, rng) for c in (450, 800, 1000, 1500, 2500)}
        for name, months in (("mar_jun", spring), ("mar_apr", (3, 4)), ("may_jun", (5, 6)))
    }

    truth = measured(cache, TAKE_OUT)
    visits = [
        (d, row[d], hs[d], q) for d, q in truth.items() if d in row and d in hs and d.month in spring
    ]
    res["take_out_test_mar_jun"] = {"rows": [[str(d), r, h, q] for d, r, h, q in visits]}
    for name, sel in (("all", visits), ("at_least_80_cfs", [v for v in visits if v[3] >= 80])):
        er = holdout_errors([(d, r, q) for d, r, _, q in sel])
        eh = holdout_errors([(d, h, q) for d, _, h, q in sel])
        res["take_out_test_mar_jun"][name] = {
            "visits": len(sel),
            "years": len({v[0].year for v in sel}),
            "rowland_median_error_pct": pct(st.median(er)),
            "hot_spring_median_error_pct": pct(st.median(eh)),
            "rowland_closer": sum(a < b for a, b in zip(er, eh)),
            "take_out_minus_rowland_median_cfs": round(st.median(q - r for _, r, _, q in sel)),
        }

    # Hot Spring runs about a day behind Rowland, so budgets use the next day.
    mouth = measured(cache, JARBIDGE_MOUTH)
    parts = [
        (truth[d] / hs[d + DAY], mouth[d] / hs[d + DAY])
        for d in truth
        if d in mouth and d + DAY in hs and d.month in spring
    ]
    res["share_of_hot_spring_measured_mar_jun"] = {
        "visits": len(parts),
        "west_fork_bruneau": round(st.median(a for a, _ in parts), 2),
        "jarbidge": round(st.median(b for _, b in parts), 2),
        "rest": round(st.median(1 - a - b for a, b in parts), 2),
        "rest_range": [round(f(1 - a - b for a, b in parts), 2) for f in (min, max)],
    }
    res["share_of_hot_spring_by_month"] = {
        name: {
            m: round(st.median(g[t] / hs[t + DAY] for t in g if t.month == m and t + DAY in hs), 2)
            for m in spring
        }
        for name, g in (("sheep_creek_2024_26", sheep), ("east_fork_bruneau_to_1971", ef))
    }

    days = [t for t in jar if t.month in spring and t in row and t + DAY in hs]
    x = {t: (row[t] / hs[t + DAY], jar[t] / hs[t + DAY], 1 / hs[t + DAY]) for t in days}
    errs, coefs = [], []
    for y in sorted({t.year for t in days}):
        train = [t for t in days if t.year != y]
        c = solve([x[t] for t in train], [1.0] * len(train))
        coefs.append(c)
        errs += [abs(sum(a * b for a, b in zip(x[t], c)) - 1) for t in days if t.year == y]
    ratio = [hs[t + DAY] / (row[t] + jar[t]) for t in days]
    res["hot_spring_from_gauges_mar_jun"] = {
        "days": len(days),
        "over_plain_sum": round(st.median(ratio), 2),
        "over_plain_sum_p10_p90": [round(quantile(ratio, p), 2) for p in (0.1, 0.9)],
        "fit_rowland_jarbidge_constant": [round(st.median(c), 2) for c in zip(*coefs)],
        "fit_median_error_pct": round(100 * st.median(errs)),
    }

    counts = defaultdict(int)
    for t in row:
        counts[t.year] += 1
    years = [y for y in range(1967, 2027) if counts[y] > 300]
    res["rowland_days_per_year"] = {"years": len(years)}
    for lo, hi in ((150, 650), (200, 650), (450, 2500), (800, 1500)):
        n = {y: 0 for y in years}
        for t, v in row.items():
            if t.year in n and lo <= v <= hi:
                n[t.year] += 1
        res["rowland_days_per_year"][f"{lo}-{hi}"] = {
            "mean": round(st.mean(n.values()), 1),
            "years_with_none": sum(v == 0 for v in n.values()),
        }
    seen = [row[t] for t in row if t in hs and t.year in years and 450 <= hs[t] <= 2500]
    res["rowland_when_hot_spring_450_2500"] = {
        f"below_{c}_pct": round(100 * sum(v < c for v in seen) / len(seen)) for c in (150, 200)
    }

    out = Path(__file__).resolve().parent.parent / "data" / "results.json"
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
