"""Does flow scale with drainage area among Cascadia's neighbours?  Daily ratio neighbour / Cascadia
against three predictors: drainage-area ratio, area x basin-precipitation ratio, and NHDPlus EROM
mean-annual-flow ratio (QAMA).

usage: python3 -I scripts/ratios.py data/daily.json data/basins.json data/canyon_profile.json data/ratios.json

"Efficiency" = observed ratio / predicted ratio: 1.0 means the predictor is right for that basin.
Also: the intervening area between Upper Soda and Cascadia (Cascadia - Upper Soda), which holds Canyon Creek."""
import json, sys
from collections import defaultdict
import numpy as np

DAILY, BASINS, PROFILE, OUT = sys.argv[1:5]
CASC = "14185000"
q = defaultdict(dict)
for r in json.load(open(DAILY))["rows"]:
    q[r["site"]][r["date"]] = r["cfs"]
B = {r["key"]: r for r in json.load(open(BASINS))["rows"]}
site2key = {r["usgs_site"]: k for k, r in B.items() if r["usgs_site"]}

def area(k):  # USGS published area where there is one, else NHD
    return B[k]["usgs_sqmi"] or B[k]["totda_sqmi"]

c = B["cascadia"]
def predictors(k):
    return {"area": area(k) / area("cascadia"),
            "area_precip": area(k) * B[k]["precip_mm"] / (area("cascadia") * c["precip_mm"]),
            "erom_qama": B[k]["QAMA_cfs"] / c["QAMA_cfs"]}

BANDS = [("all days", 0, 1e9), ("Cascadia < 500", 0, 500), ("500-1,200", 500, 1200),
         ("1,200-3,600 (reach 179 range)", 1200, 3600), ("1,400-2,000 (SS#5 350-500 / 0.25)", 1400, 2000),
         ("3,600-8,000", 3600, 8000), ("> 8,000", 8000, 1e9)]
WET = {10, 11, 12, 1, 2, 3, 4}   # reach season Oct-Apr

def stats(v):
    v = np.asarray(v, float)
    m = float(np.median(v)); return m, float(np.median(np.abs(v - m))), len(v)

out = []
def run(label, key, pairs, pred):
    print(f"\n== {label}   area {area(key) if key else '-'} sq mi   predicted: " +
          ", ".join(f"{n} {p:.3f}" for n, p in pred.items()))
    for bname, lo, hi in BANDS:
        for season in ("all", "Oct-Apr"):
            sel = [(d, x, y) for d, x, y in pairs if lo <= y < hi and (season == "all" or int(d[5:7]) in WET)]
            if len(sel) < 5:
                continue
            m, mad, n = stats([x / y for _, x, y in sel])
            eff = {p: m / v for p, v in pred.items()}
            out.append({"site": label, "band": bname, "season": season, "n": n, "ratio_median": round(m, 4),
                        "ratio_mad": round(mad, 4), **{f"eff_{p}": round(e, 3) for p, e in eff.items()},
                        "first": min(d for d, _, _ in sel), "last": max(d for d, _, _ in sel)})
            print(f"  {bname:36s} {season:7s} n {n:6d}  ratio {m:.3f} (MAD {mad:.3f})  eff area {eff['area']:.2f}"
                  f"  area*P {eff['area_precip']:.2f}  EROM {eff['erom_qama']:.2f}")

NEIGH = ["14187000", "14185900", "14185865", "14185800", "14185700", "14185600", "14184300"]
for s in NEIGH:
    k = site2key[s]
    pairs = [(d, x, q[CASC][d]) for d, x in q[s].items() if d in q[CASC] and q[CASC][d] > 0]
    run(f"{s} {k}", k, pairs, predictors(k))

# intervening Upper Soda -> Cascadia
u = B["upper_soda"]
ia = area("cascadia") - area("upper_soda")
ip = (area("cascadia") * c["precip_mm"] - area("upper_soda") * u["precip_mm"]) / ia
pairs = [(d, q[CASC][d] - x, q[CASC][d]) for d, x in q["14184300"].items() if d in q[CASC] and q[CASC][d] > 0]
B["intervening"] = {"usgs_sqmi": ia, "precip_mm": ip, "QAMA_cfs": c["QAMA_cfs"] - u["QAMA_cfs"], "totda_sqmi": ia}
run("Cascadia - Upper Soda (intervening)", "intervening", pairs, predictors("intervening"))

# what each predictor says for Canyon Creek
prof = json.load(open(PROFILE))["rows"]
km = np.array([r["km_from_putin"] for r in prof]); sh = np.array([r["share_of_cascadia"] for r in prof])
seg = np.diff(np.concatenate([[0.0], km]))
len_wt = float(np.sum(seg * sh) / np.sum(seg))
canyon = {k: predictors(k) for k in ("canyon_putin", "canyon_mouth")}
canyon["reach_length_weighted_area_share"] = round(len_wt, 4)
print("\nCanyon Creek predicted share of Cascadia:")
for k in ("canyon_putin", "canyon_mouth"):
    print(" ", k, {n: round(v, 3) for n, v in canyon[k].items()})
print("  length-weighted area share over the run:", round(len_wt, 3))

json.dump({"rows": out, "canyon": canyon,
           "meta": [{"label": "ratios.py", "value": open(__file__).read(), "type": "code", "lang": "python"}]},
          open(OUT, "w"), indent=1)
