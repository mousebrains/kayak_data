"""Figure: (B+L)/B vs Bull Run flow, and by decade, with the adopted factor.

usage: python3 -I scripts/make_png.py data/daily.json data/ratios.json bullrun_factor.png  (needs matplotlib)"""
import json, sys
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = json.load(open(sys.argv[1]))["rows"]
res = json.load(open(sys.argv[2]))
by = defaultdict(dict)
for r in rows:
    by[r["site"]][r["date"]] = r["cfs"]
B, L = by["14140000"], by["14141500"]
both = [d for d in B if d in L and B[d] > 0]
x = [B[d] for d in both]; y = [(B[d] + L[d]) / B[d] for d in both]
F = res["overall"]["median"]
INK, INK2, GRID, BLUE, CLOUD = "#191919", "#666666", "#e6e6e6", "#257de0", "#b6d5f8"

fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5), gridspec_kw={"width_ratios": [3, 2]})
for a in (a1, a2):
    a.set_facecolor("white"); a.grid(True, color=GRID, lw=0.8); a.set_axisbelow(True)
    for s in ("top", "right"): a.spines[s].set_visible(False)
    for s in ("left", "bottom"): a.spines[s].set_color(INK2)
    a.tick_params(colors=INK2); a.set_ylim(1.0, 1.7)

a1.scatter(x, y, s=3, color=CLOUD, alpha=0.35, lw=0, rasterized=True)
bands = [k for k in res["bands"] if k in ("200-400", "400-600", "600-1000", "1000-1500", "1500-2000", "2000-3000", "3000-4000")]
bx = [(int(k.split("-")[0]) * int(k.split("-")[1])) ** 0.5 for k in bands]
by_ = [res["bands"][k]["median"] for k in bands]; be = [res["bands"][k]["mad"] for k in bands]
a1.errorbar(bx, by_, yerr=be, fmt="o", ms=8, color=BLUE, mec="white", mew=2, elinewidth=2, capsize=0, zorder=3)
a1.axhline(F, color=INK, lw=1.5, ls="--")
a1.text(9000, F + 0.012, f"F = {F:.3f}", color=INK, fontsize=10, ha="right")
for v in (200, 4000):
    a1.axvline(v, color=INK2, lw=1, ls=":")
a1.text(205, 1.67, "200", color=INK2, fontsize=9, va="top"); a1.text(4100, 1.67, "4,000 cfs", color=INK2, fontsize=9, va="top")
a1.text(bx[0] * 1.08, by_[0] + 0.07, "band median ± MAD", color=INK, fontsize=9)
a1.set_xscale("log"); a1.set_xlim(50, 20000)
a1.set_xlabel("Bull Run nr Bull Run (USGS 14140000), daily mean cfs", color=INK)
a1.set_ylabel("(Bull Run + Little Sandy) / Bull Run", color=INK)
a1.set_title("Daily ratio, 1911–2026 (all days; F from 200–4,000 cfs)", color=INK, fontsize=11, loc="left")

dec = list(res["decades"]); dy = [res["decades"][k]["median"] for k in dec]; de = [res["decades"][k]["mad"] for k in dec]
xs = range(len(dec))
a2.errorbar(xs, dy, yerr=de, fmt="o", ms=8, color=BLUE, mec="white", mew=2, elinewidth=2, capsize=0)
a2.axhline(F, color=INK, lw=1.5, ls="--")
a2.set_xticks(list(xs)); a2.set_xticklabels([k[:-1][-3:] + "0s" if False else k for k in dec], rotation=45, color=INK2)
a2.set_title("By decade, Bull Run 200–4,000 cfs", color=INK, fontsize=11, loc="left")
a2.set_ylabel("median ± MAD", color=INK)
fig.tight_layout()
fig.savefig(sys.argv[3], dpi=110, facecolor="white")
