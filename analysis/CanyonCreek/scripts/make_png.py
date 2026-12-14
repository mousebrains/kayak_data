"""Two-panel summary: the Canyon Creek factor from drainage area along the run, and how well area
predicts the gauged neighbours.

usage: python3 -I scripts/make_png.py <project_dir>   ->  <project_dir>/canyon_factor.png"""
import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

P = sys.argv[1].rstrip("/")
BLUE, ORANGE, INK, MUTED, GRID, RED = "#257de0", "#f47230", "#1a1a1a", "#6b6b6b", "#e6e6e6", "#c62828"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 11.5,
                     "axes.titleweight": "bold", "axes.titlelocation": "left"})
KM_PER_MI = 1.609344
prof = json.load(open(f"{P}/data/canyon_profile.json"))["rows"]
B = {r["key"]: r for r in json.load(open(f"{P}/data/basins.json"))["rows"]}
R = json.load(open(f"{P}/data/ratios.json"))
BAND = "1,400-2,000 (SS#5 350-500 / 0.25)"

def style(ax):
    ax.grid(True, color=GRID, linewidth=0.8); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5.6), dpi=200, gridspec_kw={"width_ratios": [1.15, 1]})

# ---- panel 1: drainage-area share along the run
style(a1)
x = [0.0] + [r["km_from_putin"] / KM_PER_MI for r in prof]
y = [prof[0]["share_of_cascadia"]] + [r["share_of_cascadia"] for r in prof]
wiley = next(r for r in R["rows"] if r["site"].startswith("14187000") and r["band"] == BAND and r["season"] == "all")
lo, hi = wiley["ratio_median"] - wiley["ratio_mad"], wiley["ratio_median"] + wiley["ratio_mad"]
a1.axhspan(lo, hi, color=ORANGE, alpha=0.13, linewidth=0)
a1.axhline(wiley["ratio_median"], color=ORANGE, linewidth=1.2)
a1.text(1.0, lo - 0.006, f"Shaded: Wiley Creek ({B['wiley_foster']['usgs_sqmi']:.1f} sq mi) ÷ Cascadia, observed on\n"
        f"{wiley['n']:,} days with Cascadia 1,400–2,000 cfs: median {wiley['ratio_median']:.2f} ± MAD {wiley['ratio_mad']:.2f}",
        color=INK, fontsize=7.8, va="top")
a1.step(x, y, where="pre", color=BLUE, linewidth=2, label="Canyon Creek drainage area ÷ Cascadia's 174 sq mi")
a1.axhline(0.25, color=INK, linestyle=(0, (5, 3)), linewidth=1.3)
a1.text(x[-1], 0.25 - 0.006, "legacy factor 0.25", ha="right", va="top", fontsize=8.5, color=INK)
lw = R["canyon"]["reach_length_weighted_area_share"]
for name, dx, dy in (("Owl Creek", 0.15, -0.035), ("Black Creek", 0.1, -0.045), ("Queen Creek", -1.75, 0.03)):
    for r in prof:
        if any(t["name"] == name for t in r["tributaries_in"]):
            xm = r["km_from_putin"] / KM_PER_MI
            a1.annotate(f"+ {name}", (xm, r["share_of_cascadia"]), xytext=(xm + dx, r["share_of_cascadia"] + dy),
                        fontsize=8, color=MUTED, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
a1.text(x[0] + 0.05, y[0] - 0.008, f"7 Mile Bridge put-in\n{B['canyon_putin']['totda_sqmi']:.1f} sq mi", fontsize=8, color=MUTED, va="top")
a1.text(x[-1] - 0.05, y[-1] + 0.006, f"mouth {B['canyon_mouth']['totda_sqmi']:.1f} sq mi", fontsize=8, color=MUTED, ha="right")
a1.set_xlim(-0.1, x[-1] + 0.1); a1.set_ylim(0.08, 0.36)
a1.set_xlabel("Miles down the run from the put-in (NHDPlus HR flowlines)")
a1.set_ylabel("Share of South Santiam at Cascadia")
a1.set_title(f"Drainage area crosses 0.25 a third of the way down;\nlength-weighted mean over the run {lw:.2f}, mouth {y[-1]:.2f}")
a1.legend(loc="lower right", frameon=False, fontsize=8)

# ---- panel 2: observed / predicted for the gauged neighbours
style(a2)
order = [("14184300", "S Santiam at Upper Soda (41.6)"), ("14187000", "Wiley Cr nr Foster (51.8)"),
         ("14185865", "Quartzville blw Galena (40.8)"), ("14185900", "Quartzville nr Cascadia (99.2)"),
         ("14185600", "M Santiam nr Santiam Jct (32.5)"), ("14185700", "M Santiam nr Upper Soda (74.6)"),
         ("14185800", "M Santiam nr Cascadia (104)")]
for i, (site, label) in enumerate(order):
    r = next((r for r in R["rows"] if r["site"].startswith(site) and r["band"] == BAND and r["season"] == "all"), None)
    if r is None:
        continue
    yy = len(order) - 1 - i
    pred_area = r["ratio_median"] / r["eff_area"]
    a2.errorbar(r["eff_area"], yy + 0.12, xerr=r["ratio_mad"] / pred_area, fmt="o", color=BLUE, ms=6, capsize=2.5,
                elinewidth=1.1, label="area" if i == 0 else None)
    a2.plot(r["eff_area_precip"], yy - 0.12, "o", ms=6, mfc="white", mec=ORANGE, mew=1.6,
            label="area × precip" if i == 0 else None)
    a2.text(1.62, yy, f"n {r['n']:,}", fontsize=7.5, color=MUTED, va="center")
a2.axvline(1.0, color=INK, linewidth=1)
a2.set_yticks(range(len(order))); a2.set_yticklabels([lab for _, lab in reversed(order)], fontsize=8.2)
a2.set_xlim(0.55, 1.75)
a2.set_xlabel("Observed ÷ predicted share (median; bar = MAD)")
a2.set_title("Does area predict a gauge's share?\nDays with Cascadia 1,400–2,000 cfs")
a2.legend(loc="lower left", frameon=True, framealpha=0.92, edgecolor="none", fontsize=8, title="predicted from", title_fontsize=8)
a2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}"))

fig.suptitle("Canyon Creek (South Santiam trib.): why about a quarter of Cascadia", x=0.01, ha="left", fontsize=14, fontweight="bold")
fig.text(0.01, 0.012, "Areas, PRISM precipitation and flowlines: NHDPlus HR 1709 (NHD areas match USGS within 1% at all 8 gauges). Flows: USGS daily means; "
         "Upper Soda, Quartzville blw Galena and M Santiam nr Santiam Jct 2023 on;\nM Santiam nr Cascadia and nr Upper Soda 1963–94; "
         "Wiley 1947 on; Quartzville nr Cascadia 1963 on. Days are paired with South Santiam below Cascadia (14185000). Gauge drainage areas in sq mi in brackets.", fontsize=7.3, color=MUTED)
fig.tight_layout(rect=(0, 0.05, 1, 0.96))
fig.savefig(f"{P}/canyon_factor.png")
print("wrote", f"{P}/canyon_factor.png")
