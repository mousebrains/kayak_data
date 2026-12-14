"""Convert Siuslaw-at-Mapleton flow limits to Lake Creek at Swisshome.

Usage: python3 -I scripts/thresholds.py data/extended.json

For each Siuslaw threshold, prints the Lake Creek flow from four estimators,
for the virtual (1967-89), observed (2024 on) and pooled daily records:
  power  - the global power-law fit, Mapleton = a * LC^b, inverted
  band   - median LC on days with Mapleton within +/-10% of the threshold
           (with MAD and n)
  loc125 - log-log OLS of LC on Mapleton, using days with Mapleton within a
           factor of 1.25 of the threshold, evaluated at the threshold
  loc150 - the same with a factor of 1.5
Also prints the median LC/Mapleton ratio by Mapleton flow class.
"""

import json
import math
import statistics as st
import sys

THRESHOLDS = (1900, 2000, 8000, 20000)
EDGES = (500, 700, 1000, 1400, 2000, 2800, 4000, 5600, 8000, 11300, 16000, 22600, 32000, 46000)


def ols(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    b = sxy / sxx
    return my - b * mx, b


def power(rs, s):
    a, b = ols([math.log10(r["lake_cfs"]) for r in rs], [math.log10(r["mapleton_cfs"]) for r in rs])
    return 10 ** ((math.log10(s) - a) / b)


def band(rs, s):
    v = [r["lake_cfs"] for r in rs if abs(r["mapleton_cfs"] / s - 1) <= 0.10]
    if not v:
        return "n=0"
    m = st.median(v)
    return f"{m:6.0f} MAD {st.median([abs(x - m) for x in v]):4.0f} n={len(v)}"


def local(rs, s, w):
    sub = [r for r in rs if s / w <= r["mapleton_cfs"] <= s * w]
    if len(sub) < 3:
        return float("nan"), len(sub)
    a, b = ols([math.log10(r["mapleton_cfs"]) for r in sub], [math.log10(r["lake_cfs"]) for r in sub])
    return 10 ** (a + b * math.log10(s)), len(sub)


def main(path):
    rows = [r for r in json.load(open(path))["rows"] if r["lake_cfs"] and r["mapleton_cfs"]]
    groups = {
        "virtual": [r for r in rows if r["kind"] == "virtual"],
        "observed": [r for r in rows if r["kind"] == "observed"],
        "pooled": rows,
    }
    for name, rs in groups.items():
        print(f"\n{name} (n={len(rs)} days)")
        for s in THRESHOLDS:
            l1, n1 = local(rs, s, 1.25)
            l2, n2 = local(rs, s, 1.5)
            print(
                f"  Siuslaw {s:>6}: power {power(rs, s):6.0f} | band {band(rs, s):<24} | "
                f"loc125 {l1:6.0f} (n={n1}) | loc150 {l2:6.0f} (n={n2})"
            )
    print("\nMedian LC/Mapleton by Mapleton class (virtual | observed)")
    for lo, hi in zip(EDGES, EDGES[1:], strict=False):
        cells = []
        for name in ("virtual", "observed"):
            v = [r["lake_cfs"] / r["mapleton_cfs"] for r in groups[name] if lo <= r["mapleton_cfs"] < hi]
            cells.append(f"{st.median(v):.3f} n={len(v):<4}" if v else f"{'-':>5} n=0   ")
        print(f"  {lo:>6}-{hi:<6} {cells[0]} | {cells[1]}")


if __name__ == "__main__":
    main(sys.argv[1])
