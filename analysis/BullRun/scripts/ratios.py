"""Scaling factor F = (Bull Run + Little Sandy) / Bull Run on days with Bull Run 200-4,000 cfs.

usage: python3 -I scripts/ratios.py data/daily.json data/ratios.json
Daily means, USGS 14140000 (B, Bull Run nr Bull Run, river only) and 14141500 (L, Little Sandy
nr Bull Run), same-date pairs only. 200-4,000 cfs is reach 7's range on 14140000 before this change."""
import json, sys, statistics as st
from collections import defaultdict

rows = json.load(open(sys.argv[1]))["rows"]
by = defaultdict(dict)
for r in rows:
    by[r["site"]][r["date"]] = r["cfs"]
B, L = by["14140000"], by["14141500"]
both = sorted(set(B) & set(L))
print(f"B record {min(B)}..{max(B)} n={len(B)}; L record {min(L)}..{max(L)} n={len(L)}")
print(f"same-date pairs {len(both)} ({both[0]}..{both[-1]})")

def mad(x):
    m = st.median(x)
    return st.median([abs(v - m) for v in x])

def stats(days, label):
    r = [(B[d] + L[d]) / B[d] for d in days]
    sb = sum(B[d] for d in days); sl = sum(L[d] for d in days)
    q = sorted(r)
    p = lambda f: q[min(len(q) - 1, int(f * len(q)))]
    out = dict(n=len(r), median=round(st.median(r), 4), mad=round(mad(r), 4), mean=round(st.fmean(r), 4),
               ratio_of_sums=round((sb + sl) / sb, 4), p10=round(p(0.10), 4), p90=round(p(0.90), 4),
               first=days[0], last=days[-1])
    print(f"{label:24s} n={out['n']:6d} median={out['median']:.3f} MAD={out['mad']:.3f} mean={out['mean']:.3f} "
          f"sum-ratio={out['ratio_of_sums']:.3f} p10-p90={out['p10']:.3f}-{out['p90']:.3f}")
    return out

band = [d for d in both if 200 <= B[d] <= 4000]
res = {"overall": stats(band, "B 200-4000, all")}
wet = {d for d in band if int(d[5:7]) in (10, 11, 12, 1, 2, 3, 4)}
res["oct_apr"] = stats([d for d in band if d in wet], "B 200-4000, Oct-Apr")
res["may_sep"] = stats([d for d in band if d not in wet], "B 200-4000, May-Sep")
print("-- by Bull Run flow band (cfs)")
res["bands"] = {}
for lo, hi in [(200, 250), (200, 400), (400, 600), (600, 1000), (800, 1000), (1000, 1500),
               (1500, 2000), (2000, 3000), (3000, 4000), (3500, 4000)]:
    res["bands"][f"{lo}-{hi}"] = stats([d for d in band if lo <= B[d] < hi], f"B {lo}-{hi}")
print("-- by era")
res["eras"] = {}
for a, b in [(1911, 1959), (1960, 2009), (2010, 2026)]:
    res["eras"][f"{a}-{b}"] = stats([d for d in band if a <= int(d[:4]) <= b], f"{a}-{b}")
print("-- by decade")
res["decades"] = {}
for dec in range(1910, 2030, 10):
    dd = [d for d in band if dec <= int(d[:4]) < dec + 10]
    if dd:
        res["decades"][f"{dec}s"] = stats(dd, f"{dec}s")
# Adopted (Pat, 2026-12-15): each limit scaled by the factor of the band nearest it.
NEAREST = {200: "200-250", 900: "800-1000", 4000: "3500-4000"}
res["scaled"] = {str(x): {"band": k, "factor": res["bands"][k]["median"], "value": round(x * res["bands"][k]["median"], 1)}
                 for x, k in NEAREST.items()}
res["scaled_single_factor"] = {str(x): round(x * res["overall"]["median"], 1) for x in NEAREST}
print("scaled by nearest band:", res["scaled"])
print("-- nearest bands by era")
res["nearest_by_era"] = {}
for x, k in NEAREST.items():
    lo, hi = map(int, k.split("-"))
    for a, b in [(1911, 1959), (1960, 2009), (2010, 2026)]:
        res["nearest_by_era"][f"{k} {a}-{b}"] = stats([d for d in band if lo <= B[d] < hi and a <= int(d[:4]) <= b], f"B {k}, {a}-{b}")
print("scaled by the full-band median", res["overall"]["median"], ":", res["scaled_single_factor"])
json.dump(res, open(sys.argv[2], "w"), indent=1)
