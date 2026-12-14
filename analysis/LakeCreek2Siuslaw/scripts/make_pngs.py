"""Render the dashboard's two charts as PNGs from data/*.json.

usage: python3 -I scripts/make_pngs.py <project_dir>
writes <project_dir>/recent_30day.png and <project_dir>/extended_record.png"""
import json, math, sys
from bisect import bisect_left
from datetime import datetime, timedelta, timezone
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

P = sys.argv[1].rstrip("/")
BLUE, ORANGE, INK, MUTED, GRID, RED = "#257de0", "#f47230", "#1a1a1a", "#6b6b6b", "#e6e6e6", "#c62828"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 13,
                     "axes.titleweight": "bold", "axes.titlelocation": "left"})
comma = FuncFormatter(lambda v, _: f"{v:,.0f}")

def rows(name):
    return json.load(open(f"{P}/data/{name}.json"))["rows"]

def style(ax):
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top",):
        ax.spines[s].set_visible(False)

# ---------- Chart 1: recent 15-min data, hourly points, last 30 days ----------
g = [r for r in rows("gauges") if None not in (r["lake_cfs"], r["siuslaw_cfs"], r["siuslaw_ft"])]
t = [datetime.fromisoformat(r["time"].replace("Z", "+00:00")) for r in g]
end = t[-1]
pts = [(ti, r) for ti, r in zip(t, g) if ti.minute == 0 and ti >= end - timedelta(days=30)]
t0 = pts[0][0]
span = (end - t0).total_seconds() or 1
alpha = [0.15 + 0.65 * (ti - t0).total_seconds() / span for ti, _ in pts]
x = [r["lake_cfs"] for _, r in pts]
yq = [r["siuslaw_cfs"] for _, r in pts]
yh = [r["siuslaw_ft"] for _, r in pts]

fig, ax = plt.subplots(figsize=(9, 5.6), dpi=200)
style(ax)
ax2 = ax.twinx()
ax2.spines["top"].set_visible(False)
ax.scatter(x, yq, s=10, c=[(0x25/255, 0x7d/255, 0xe0/255, a) for a in alpha], linewidths=0, label="Siuslaw discharge, cfs (left)")
ax2.scatter(x, yh, s=10, c=[(0xf4/255, 0x72/255, 0x30/255, a) for a in alpha], linewidths=0, label="Siuslaw gage height, ft (right)")
lx, lq, lh = x[-1], yq[-1], yh[-1]
ax.scatter([lx], [lq], s=90, facecolors="none", edgecolors=BLUE, linewidths=1.8)
ax2.scatter([lx], [lh], s=90, facecolors="none", edgecolors=ORANGE, linewidths=1.8)
ax.set_xlabel("Lake Creek at Swisshome (USGS 14307605), cfs")
ax.set_ylabel("Siuslaw near Mapleton (USGS 14307620), cfs", color=BLUE)
ax2.set_ylabel("Siuslaw near Mapleton, gage height ft", color=ORANGE)
ax.xaxis.set_major_formatter(comma); ax.yaxis.set_major_formatter(comma)
loc = lambda d: d.astimezone(timezone(timedelta(hours=-8))).strftime("%b %-d, %Y")
ax.set_title(f"Siuslaw at Mapleton against Lake Creek at Swisshome\n", loc="left")
ax.text(0, 1.015, f"Hourly points from 15-minute USGS provisional data, {loc(t0)} to {loc(end)}. Older points fade; rings mark the latest reading.",
        transform=ax.transAxes, fontsize=8.5, color=MUTED)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
lg = ax.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False, fontsize=9)
for hnd in lg.legend_handles: hnd.set_alpha(1)
fig.text(0.01, 0.01, "Mapleton discharge comes from gage height through a USGS rating that is shifted over time; recent values are provisional.",
         fontsize=7.5, color=MUTED)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{P}/recent_30day.png")
plt.close(fig)

# ---------- Chart 2: extended daily record, log-log, feet on the right ----------
e = [r for r in rows("extended") if r["lake_cfs"] > 0 and r["mapleton_cfs"] > 0]
rat = rows("rating")
H = [r["stage_ft"] for r in rat]; Q = [r["discharge_cfs"] for r in rat]
def interp(xs, ys, v):
    i = min(max(1, bisect_left(xs, v)), len(xs) - 1)
    return ys[i-1] + (ys[i] - ys[i-1]) * (v - xs[i-1]) / (xs[i] - xs[i-1])
q_of_h = lambda h: interp(H, Q, h)
h_of_q = lambda q: interp(Q, H, q)

def fit(rs):
    xs = [math.log10(r["lake_cfs"]) for r in rs]; ys = [math.log10(r["mapleton_cfs"]) for r in rs]
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    sxy = sum((a-mx)*(b-my) for a, b in zip(xs, ys)); sxx = sum((a-mx)**2 for a in xs); syy = sum((b-my)**2 for b in ys)
    b = sxy/sxx; la = my - b*mx
    sse = sum((y - (la + b*x))**2 for x, y in zip(xs, ys))
    return 10**la, b, 1 - sse/syy, n

virt = [r for r in e if r["kind"] == "virtual"]; obs = [r for r in e if r["kind"] == "observed"]
fits = [("Virtual 1967–89", virt, BLUE, "-"), ("Observed 2024 on", obs, ORANGE, "-"), ("Pooled", e, INK, "--")]

fig, ax = plt.subplots(figsize=(9, 6.2), dpi=200)
style(ax)
ax.set_xscale("log"); ax.set_yscale("log")
ax.scatter([r["lake_cfs"] for r in virt], [r["mapleton_cfs"] for r in virt], s=3, color=BLUE, alpha=0.22, linewidths=0,
           label="Virtual Swisshome, 1967–89 (Deadwood × 223/174)")
ax.scatter([r["lake_cfs"] for r in obs], [r["mapleton_cfs"] for r in obs], s=7, color=ORANGE, alpha=0.75, linewidths=0,
           label="Observed Swisshome, 2024 on")
x0 = min(r["lake_cfs"] for r in e); x1 = max(r["lake_cfs"] for r in e)
xs = [x0 * (x1/x0)**(i/60) for i in range(61)]
for name, rs, col, ls in fits:
    a, b, r2, n = fit(rs)
    ax.plot(xs, [a * v**b for v in xs], color=col, linestyle=ls, linewidth=1.8 if ls == "--" else 1.4,
            label=f"{name} fit: Q = {a:.2f}·L^{b:.3f}  (R² {r2:.3f}, n {n:,})")
ylo, yhi = min(r["mapleton_cfs"] for r in e), max(r["mapleton_cfs"] for r in e)
ax.set_xlim(x0 / 1.1, x1 * 1.1); ax.set_ylim(ylo / 1.1, yhi * 1.1)
for axis in (ax.xaxis, ax.yaxis):
    axis.set_major_formatter(comma); axis.set_minor_locator(NullLocator())
def logticks(lo, hi):
    out = []
    for k in range(math.floor(math.log10(lo)), math.ceil(math.log10(hi)) + 1):
        out += [m * 10**k for m in (1, 2, 5) if lo <= m * 10**k <= hi]
    return out
ax.xaxis.set_major_locator(FixedLocator(logticks(*ax.get_xlim())))
ax.yaxis.set_major_locator(FixedLocator(logticks(*ax.get_ylim())))
qf = q_of_h(18.0)
ax.axhline(qf, color=RED, linestyle=(0, (4, 4)), linewidth=1.3)
ax.text(x1 / 1.15, qf * 1.07, "Flood stage 18 ft (NWRFC)", color=RED, fontsize=8.5, ha="right")
Ha, Qa = np.array(H), np.array(Q)
sec = ax.secondary_yaxis("right", functions=(lambda q: np.interp(np.asarray(q, float), Qa, Ha),
                                             lambda h: np.interp(np.asarray(h, float), Ha, Qa)))
lo_h, hi_h = h_of_q(max(Q[0], ax.get_ylim()[0])), h_of_q(min(Q[-1], ax.get_ylim()[1]))
# integer feet, thinned so labels stay at least ~4% of the axis apart in log-cfs space
ticks, last = [], -1
for f in range(math.ceil(lo_h), math.floor(hi_h) + 1):
    pos = math.log10(q_of_h(f))
    if last < 0 or pos - last >= 0.045 * (math.log10(ax.get_ylim()[1]) - math.log10(ax.get_ylim()[0])):
        ticks.append(f); last = pos
sec.set_yticks(ticks)
sec.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
sec.yaxis.set_minor_locator(NullLocator())
sec.set_ylabel("Siuslaw near Mapleton, ft (current rating)")
ax.set_xlabel("Lake Creek at Swisshome, cfs (log scale)")
ax.set_ylabel("Siuslaw near Mapleton, cfs (log scale)")
ax.set_title("Extended record: Siuslaw at Mapleton against Lake Creek, daily means\n", loc="left")
ax.text(0, 1.015, "Deadwood (USGS 14307580, 174 sq mi) scaled by area to stand in for Swisshome (223 sq mi); the gauges never overlapped.",
        transform=ax.transAxes, fontsize=8.5, color=MUTED)
lg = ax.legend(loc="lower right", frameon=True, framealpha=0.92, edgecolor="none", fontsize=8)
for hnd in lg.legend_handles: hnd.set_alpha(1)
fig.text(0.01, 0.01, "Right axis: today's Mapleton rating (NWRFC MPLO3 / USGS rating 19.0, shifted Nov 2026). For 1967–89 it shows the stage that flow\n"
         "would reach now, not the stage observed then. Mapleton cfs in the two periods come from different ratings; Swisshome's rating is provisional.",
         fontsize=7.5, color=MUTED)
fig.tight_layout(rect=(0, 0.055, 1, 1))
fig.savefig(f"{P}/extended_record.png")
plt.close(fig)
print("wrote", f"{P}/recent_30day.png", f"{P}/extended_record.png")
