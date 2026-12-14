"""Render the dashboard's two charts, plus two views of the extended record, as PNGs from data/*.json.

usage: python3 -I scripts/make_pngs.py <project_dir>
writes, in <project_dir>:
  recent_30day.png                      last 30 days, 15-min (hourly points)
  extended_record.png                   daily record, log-log, with power-law fits
  extended_record_above_1500cfs.png     the same, only days with Mapleton above 1,500 cfs
  extended_record_11.5-12.5ft_linear.png  linear axes, days with Mapleton 11.5-12.5 ft (today's rating)"""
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
Ha, Qa = np.array(H), np.array(Q)

def fit(rs):
    xs = [math.log10(r["lake_cfs"]) for r in rs]; ys = [math.log10(r["mapleton_cfs"]) for r in rs]
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    sxy = sum((a-mx)*(b-my) for a, b in zip(xs, ys)); sxx = sum((a-mx)**2 for a in xs); syy = sum((b-my)**2 for b in ys)
    b = sxy/sxx; la = my - b*mx
    sse = sum((y - (la + b*x))**2 for x, y in zip(xs, ys))
    return 10**la, b, 1 - sse/syy, n

virt = [r for r in e if r["kind"] == "virtual"]; obs = [r for r in e if r["kind"] == "observed"]
# fits always use every day, whatever a chart shows
fits = [(name, fit(rs), col, ls) for name, rs, col, ls in
        [("Virtual 1967–89", virt, BLUE, "-"), ("Observed 2024 on", obs, ORANGE, "-"), ("Pooled", e, INK, "--")]]
VIRT_LABEL = "Virtual Swisshome, 1967–89 (Deadwood × 223/174)"
OBS_LABEL = "Observed Swisshome, 2024 on"
RATING_NOTE = ("Right axis: today's Mapleton rating (NWRFC MPLO3 / USGS rating 19.0, shifted Nov 2026). For 1967–89 it shows the stage that flow\n"
               "would reach now, not the stage observed then. Mapleton cfs in the two periods come from different ratings; Swisshome's rating is provisional.")

def logticks(lo, hi, mant=(1, 2, 5)):
    out = []
    for k in range(math.floor(math.log10(lo)), math.ceil(math.log10(hi)) + 1):
        out += [m * 10**k for m in mant if lo <= m * 10**k <= hi]
    return out

def feet_axis(ax, ticks, fmt, label="Siuslaw near Mapleton, ft (current rating)"):
    sec = ax.secondary_yaxis("right", functions=(lambda q: np.interp(np.asarray(q, float), Qa, Ha),
                                                 lambda h: np.interp(np.asarray(h, float), Ha, Qa)))
    sec.set_yticks(ticks)
    sec.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt.format(v)))
    sec.yaxis.set_minor_locator(NullLocator())
    sec.set_ylabel(label)
    return sec

def extended_chart(out, ymin=None, title="Extended record: Siuslaw at Mapleton against Lake Creek, daily means\n",
                   subtitle="Deadwood (USGS 14307580, 174 sq mi) scaled by area to stand in for Swisshome (223 sq mi); the gauges never overlapped.",
                   mant=(1, 2, 5), xmant=None, legend_kw=None, flood_left=False):
    """Log-log scatter + fits. With ymin, show only days with Mapleton cfs >= ymin (the fits still use every day)."""
    shown = e if ymin is None else [r for r in e if r["mapleton_cfs"] >= ymin]
    sv = [r for r in shown if r["kind"] == "virtual"]; so = [r for r in shown if r["kind"] == "observed"]
    fig, ax = plt.subplots(figsize=(9, 6.2), dpi=200)
    style(ax)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.scatter([r["lake_cfs"] for r in sv], [r["mapleton_cfs"] for r in sv], s=3 if ymin is None else 5, color=BLUE,
               alpha=0.22 if ymin is None else 0.3, linewidths=0, label=VIRT_LABEL if ymin is None else f"{VIRT_LABEL}, n {len(sv):,}")
    ax.scatter([r["lake_cfs"] for r in so], [r["mapleton_cfs"] for r in so], s=7 if ymin is None else 10, color=ORANGE, alpha=0.75,
               linewidths=0, label=OBS_LABEL if ymin is None else f"{OBS_LABEL}, n {len(so):,}")
    x0 = min(r["lake_cfs"] for r in shown); x1 = max(r["lake_cfs"] for r in shown)
    xs = [x0 * (x1/x0)**(i/60) for i in range(61)]
    for name, (a, b, r2, n), col, ls in fits:
        ax.plot(xs, [a * v**b for v in xs], color=col, linestyle=ls, linewidth=1.8 if ls == "--" else 1.4,
                label=f"{name} fit: Q = {a:.2f}·L^{b:.3f}  (R² {r2:.3f}, n {n:,})")
    ylo, yhi = min(r["mapleton_cfs"] for r in shown), max(r["mapleton_cfs"] for r in shown)
    ax.set_xlim(x0 / 1.1, x1 * 1.1); ax.set_ylim(ylo / 1.1 if ymin is None else ymin, yhi * 1.1)
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(comma); axis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_locator(FixedLocator(logticks(*ax.get_xlim(), xmant or mant)))
    ax.yaxis.set_major_locator(FixedLocator(logticks(*ax.get_ylim(), mant)))
    qf = q_of_h(18.0)
    ax.axhline(qf, color=RED, linestyle=(0, (4, 4)), linewidth=1.3)
    if flood_left:
        ax.text(x0 * 1.02, qf * 1.04, "Flood stage 18 ft (NWRFC)", color=RED, fontsize=8.5, ha="left")
    else:
        ax.text(x1 / 1.15, qf * 1.07, "Flood stage 18 ft (NWRFC)", color=RED, fontsize=8.5, ha="right")
    lo_h, hi_h = h_of_q(max(Q[0], ax.get_ylim()[0])), h_of_q(min(Q[-1], ax.get_ylim()[1]))
    # integer feet, thinned so labels stay at least ~4% of the axis apart in log-cfs space
    ticks, last = [], -1
    for f in range(math.ceil(lo_h), math.floor(hi_h) + 1):
        pos = math.log10(q_of_h(f))
        if last < 0 or pos - last >= 0.045 * (math.log10(ax.get_ylim()[1]) - math.log10(ax.get_ylim()[0])):
            ticks.append(f); last = pos
    feet_axis(ax, ticks, "{:.0f}")
    ax.set_xlabel("Lake Creek at Swisshome, cfs (log scale)")
    ax.set_ylabel("Siuslaw near Mapleton, cfs (log scale)")
    ax.set_title(title, loc="left")
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, fontsize=8.5, color=MUTED)
    lg = ax.legend(**(legend_kw or dict(loc="lower right")), frameon=True, framealpha=0.92, edgecolor="none", fontsize=8)
    for hnd in lg.legend_handles: hnd.set_alpha(1)
    fig.text(0.01, 0.01, RATING_NOTE, fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.055, 1, 1))
    fig.savefig(out)
    plt.close(fig)
    return out

written = [f"{P}/recent_30day.png", extended_chart(f"{P}/extended_record.png")]

# ---------- Chart 3: the same, zoomed to Siuslaw above 1,500 cfs ----------
ZOOM_CFS = 1500
written.append(extended_chart(
    f"{P}/extended_record_above_1500cfs.png", ymin=ZOOM_CFS, mant=(1, 1.5, 2, 3, 5, 7), xmant=(1, 2, 3, 5),
    legend_kw=dict(loc="upper left", bbox_to_anchor=(0, 0.74)), flood_left=True,
    title=f"Siuslaw at Mapleton above {ZOOM_CFS:,} cfs against Lake Creek, daily means\n",
    subtitle=f"Only days with Mapleton above {ZOOM_CFS:,} cfs are shown; fits use every day. Deadwood (× 223/174) stands in for Swisshome."))

# ---------- Chart 4: linear axes, days in the Siuslaw 11.5-12.5 ft band ----------
FT_LO, FT_HI = 11.5, 12.5
q_lo, q_hi = q_of_h(FT_LO), q_of_h(FT_HI)
band = [r for r in e if q_lo <= r["mapleton_cfs"] <= q_hi]
bv = [r for r in band if r["kind"] == "virtual"]; bo = [r for r in band if r["kind"] == "observed"]

def med_mad(v):
    m = float(np.median(v)); return m, float(np.median(np.abs(np.asarray(v) - m)))

fig, ax = plt.subplots(figsize=(9, 7.4), dpi=200)
style(ax)
ax.scatter([r["lake_cfs"] for r in bv], [r["mapleton_cfs"] for r in bv], s=16, color=BLUE, alpha=0.55, linewidths=0,
           label=f"{VIRT_LABEL}, n {len(bv)}")
ax.scatter([r["lake_cfs"] for r in bo], [r["mapleton_cfs"] for r in bo], s=46, color=ORANGE, alpha=0.95,
           edgecolors="white", linewidths=1.2, label=f"{OBS_LABEL}, n {len(bo)}", zorder=4)
lx = [r["lake_cfs"] for r in band]
pad = 0.06 * (max(lx) - min(lx))
x0, x1 = min(lx) - pad, max(lx) + pad
xs = np.linspace(x0, x1, 200)
for name, (a, b, r2, n), col, ls in fits:
    ax.plot(xs, a * xs**b, color=col, linestyle=ls, linewidth=1.8 if ls == "--" else 1.4,
            label=f"{name} fit (all days): Q = {a:.2f}·L^{b:.3f}")
# local fit in the band, Lake on Mapleton: the days are selected on Mapleton, so regress the other way round
lb, la = np.polyfit([r["mapleton_cfs"] for r in band], [r["lake_cfs"] for r in band], 1)
qq = np.array([q_lo, q_hi])
ax.plot(la + lb * qq, qq, color=MUTED, linestyle=(0, (6, 2, 1.5, 2)), linewidth=1.8,
        label=f"Local fit in band (Lake on Mapleton): {la + lb * q_lo:,.0f}–{la + lb * q_hi:,.0f} cfs over {FT_LO}–{FT_HI} ft")
ypad = 0.04 * (q_hi - q_lo)
ax.set_xlim(x0, x1); ax.set_ylim(q_lo - ypad, q_hi + ypad)
for q in (q_lo, q_hi):
    ax.axhline(q, color=MUTED, linestyle=(0, (2, 3)), linewidth=0.9)
ax.xaxis.set_major_formatter(comma); ax.yaxis.set_major_formatter(comma)
feet_axis(ax, [round(FT_LO + 0.1 * k, 1) for k in range(int(round((FT_HI - FT_LO) / 0.1)) + 1)], "{:.1f}")
ax.set_xlabel("Lake Creek at Swisshome, cfs")
ax.set_ylabel("Siuslaw near Mapleton, cfs")
ax.set_title(f"Siuslaw at Mapleton {FT_LO}–{FT_HI} ft against Lake Creek, daily means (linear)\n", loc="left")
ax.text(0, 1.015, f"Days with Mapleton daily mean {q_lo:,.0f}–{q_hi:,.0f} cfs, which is {FT_LO}–{FT_HI} ft on today's rating (dotted lines). "
        "Fits use every day.", transform=ax.transAxes, fontsize=8.5, color=MUTED)
stats = ["Lake Creek cfs in this band: median (MAD), range"]
for name, rs in (("Virtual 1967–89", bv), ("Observed 2024 on", bo), ("Pooled", band)):
    v = [r["lake_cfs"] for r in rs]; m, d = med_mad(v)
    stats.append(f"{name}: {m:,.0f} ({d:,.0f}), {min(v):,.0f}–{max(v):,.0f}, n {len(v)}")
lg = ax.legend(loc="upper left", bbox_to_anchor=(-0.01, -0.09), frameon=False, fontsize=8)
for hnd in lg.legend_handles: hnd.set_alpha(1)
fig.text(0.01, 0.01, RATING_NOTE.replace("Right axis:", "Band and right axis:") +
         "\nDaily means: a day that touched 12 ft for a few hours can have a mean outside the band. USGS reports these daily means to 3 significant figures,\n"
         "hence the rows of points.", fontsize=7.5, color=MUTED)
fig.tight_layout(rect=(0, 0.075, 1, 1))
fig.text(0.645, 0.205, "\n".join(stats), fontsize=8, color=INK, va="top", linespacing=1.5)
fig.savefig(f"{P}/extended_record_11.5-12.5ft_linear.png")
plt.close(fig)
written.append(f"{P}/extended_record_11.5-12.5ft_linear.png")
print("wrote", *written)
