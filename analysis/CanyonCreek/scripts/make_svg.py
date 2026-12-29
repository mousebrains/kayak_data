"""Hand-built SVG for the published report regression/canyon_from_cascadia.svg.

usage: python3 -I scripts/make_svg.py <project_dir> <out.svg>

Plain svg/title/rect/line/polyline/circle/text only, with presentation attributes, so it passes the
engine's allowlist (kayak.web.regression.validate_svg): no style, no href, no matplotlib defs.
Plots Canyon Creek's drainage area along the run as a share of Cascadia's, the 0.25 factor, the
virtual-gauge site, and Wiley Creek's observed share of Cascadia (median +/- MAD) as a band."""
import json, sys

P, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
KM_PER_MI = 1.609344
prof = json.load(open(f"{P}/data/canyon_profile.json"))["rows"]
B = {r["key"]: r for r in json.load(open(f"{P}/data/basins.json"))["rows"]}
R = json.load(open(f"{P}/data/ratios.json"))
BAND = "1,400-2,000 (SS#5 350-500 / 0.25)"
w = next(r for r in R["rows"] if r["site"].startswith("14187000") and r["band"] == BAND and r["season"] == "all")

W, H = 640, 430
X0, X1, Y0, Y1 = 70, 615, 380, 50          # plot box (pixels): left, right, bottom, top
XMAX, YMIN, YMAX = 8.0, 0.10, 0.34
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#1a1a1a", "#666666", "#e6e6e6"
sx = lambda mi: X0 + (X1 - X0) * mi / XMAX
sy = lambda v: Y0 - (Y0 - Y1) * (v - YMIN) / (YMAX - YMIN)
f = lambda v: f"{v:.1f}"

o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif">',
     "<title>Canyon Creek = 0.25 x South Santiam at Cascadia</title>",
     f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>']
# grid + ticks
for v in (0.10, 0.15, 0.20, 0.25, 0.30):
    o.append(f'<line x1="{X0}" y1="{f(sy(v))}" x2="{X1}" y2="{f(sy(v))}" stroke="{GRID}" stroke-width="1"/>')
    o.append(f'<text x="{X0 - 8}" y="{f(sy(v) + 4)}" font-size="11" text-anchor="end" fill="#333">{v:.2f}</text>')
for mi in range(0, 9):
    o.append(f'<line x1="{f(sx(mi))}" y1="{Y0}" x2="{f(sx(mi))}" y2="{Y0 + 5}" stroke="#333" stroke-width="1"/>')
    o.append(f'<text x="{f(sx(mi))}" y="{Y0 + 18}" font-size="11" text-anchor="middle" fill="#333">{mi}</text>')
o.append(f'<line x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}" stroke="#333" stroke-width="1"/>')
o.append(f'<line x1="{X0}" y1="{Y0}" x2="{X0}" y2="{Y1}" stroke="#333" stroke-width="1"/>')
# Wiley band
lo, hi, md = w["ratio_median"] - w["ratio_mad"], w["ratio_median"] + w["ratio_mad"], w["ratio_median"]
o.append(f'<rect x="{X0}" y="{f(sy(hi))}" width="{X1 - X0}" height="{f(sy(lo) - sy(hi))}" fill="{ORANGE}" fill-opacity="0.14"/>')
for i, line in enumerate(("shaded: Wiley Creek (51.8 sq mi) ÷ Cascadia, observed:",
                          f"median {md:.2f} ± MAD {w['ratio_mad']:.2f} on {w['n']:,} days",
                          "with Cascadia 1,400–2,000 cfs (1947–2026)")):
    o.append(f'<text x="{f(sx(3.0))}" y="{f(sy(lo) + 14 + 13 * i)}" font-size="10.5" fill="{INK}">{line}</text>')
# 0.25 line
o.append(f'<line x1="{X0}" y1="{f(sy(0.25))}" x2="{X1}" y2="{f(sy(0.25))}" stroke="{INK}" stroke-width="1.3" stroke-dasharray="6 4"/>')
o.append(f'<text x="{X1 - 4}" y="{f(sy(0.25) + 15)}" font-size="11" text-anchor="end" fill="{INK}">calc factor 0.25</text>')
# area step line
pts, prev = [], prof[0]["share_of_cascadia"]
pts.append((0.0, prev))
for r in prof:
    mi = r["km_from_putin"] / KM_PER_MI
    pts.append((mi, prev)); pts.append((mi, r["share_of_cascadia"])); prev = r["share_of_cascadia"]
o.append(f'<polyline points="{" ".join(f"{f(sx(a))},{f(sy(b))}" for a, b in pts)}" fill="none" stroke="{BLUE}" stroke-width="2.2"/>')
# tributary + site labels
for name, dx, dy, anchor in (("Owl Creek", 8, 18, "start"), ("Black Creek", 8, 26, "start"), ("Queen Creek", -6, -14, "end")):
    r = next(r for r in prof if any(t["name"] == name for t in r["tributaries_in"]))
    x, y = sx(r["km_from_putin"] / KM_PER_MI), sy(r["share_of_cascadia"])
    o.append(f'<text x="{f(x + dx)}" y="{f(y + dy)}" font-size="10.5" text-anchor="{anchor}" fill="{MUTED}">+ {name}</text>')
site = next(r for r in prof if any(t["name"] == "Black Creek" for t in r["tributaries_in"]))
cx, cy = sx(site["km_from_putin"] / KM_PER_MI), sy(0.25)
o.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="5.5" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
o.append(f'<text x="{f(cx - 10)}" y="{f(cy - 10)}" font-size="11" text-anchor="end" fill="{INK}">virtual gauge, 43.5 sq mi</text>')
o.append(f'<text x="{f(sx(0) + 6)}" y="{f(sy(prof[0]["share_of_cascadia"]) + 16)}" font-size="10.5" fill="{MUTED}">7 Mile Bridge put-in, {B["canyon_putin"]["totda_sqmi"]:.1f} sq mi</text>')
o.append(f'<text x="{f(sx(prof[-1]["km_from_putin"] / KM_PER_MI))}" y="{f(sy(prof[-1]["share_of_cascadia"]) - 8)}" font-size="10.5" text-anchor="end" fill="{MUTED}">mouth {B["canyon_mouth"]["totda_sqmi"]:.1f} sq mi</text>')
# titles
o.append(f'<text x="{X0}" y="22" font-size="14" font-weight="bold" fill="{INK}">Canyon Creek drainage area as a share of Cascadia (174 sq mi)</text>')
o.append(f'<text x="{X0}" y="38" font-size="11" fill="{MUTED}">blue: NHDPlus HR drainage area down the 7.7-mi run; circle: the calc gauge site below Black Creek</text>')
o.append(f'<text x="{(X0 + X1) / 2:.1f}" y="{Y0 + 36}" font-size="12" text-anchor="middle" fill="#333">miles down the run from 7 Mile Bridge</text>')
o.append(f'<text x="18" y="{(Y0 + Y1) / 2:.1f}" font-size="12" text-anchor="middle" fill="#333" transform="rotate(-90 18 {(Y0 + Y1) / 2:.1f})">share of South Santiam at Cascadia</text>')
o.append("</svg>")
open(OUT, "w").write("\n".join(o) + "\n")
print("wrote", OUT)
