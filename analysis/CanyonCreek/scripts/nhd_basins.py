"""Basin characteristics from NHDPlus HR (HUC4 1709) for Canyon Creek and the gauged neighbours.

usage: /opt/homebrew/bin/python3 -I scripts/nhd_basins.py <NHDPLUS_H_1709_HU4_GDB.gdb | .zip> data/basins.json
(unzip the HU4 zip first: reading the GDB inside the zip is very slow)

For each point: snap to the nearest NHD flowline carrying the expected GNIS name, then
  - drainage area: VAA TotDASqKm of that flowline (at its downstream end)
  - basin precipitation: area-weighted mean of the 12 monthly incremental PRISM normals
    (NHDPlusIncrPrecipMMxx, mm x 100) over every catchment upstream (walked up DnHydroSeq)
  - basin elevation proxy: area-weighted mean of each upstream flowline's smoothed mid-elevation
    (VAA (MaxElevSmo + MinElevSmo) / 2, cm), and the share of area whose flowline sits above 1,200 m
  - EROM mean annual flow: QAMA (runoff model), QBMA (+ excess ET), QEMA (gauge adjusted), cfs
Needs the GDAL Python bindings (brew python on the dev Mac)."""
import json, sys
from collections import defaultdict
from osgeo import gdal, ogr, osr

gdal.UseExceptions()
ZIP, OUT = sys.argv[1], sys.argv[2]
# a .gdb directory (fast) or the HU4 zip (works, but random reads inside the zip take tens of minutes)
GDB = ZIP if ZIP.rstrip("/").endswith(".gdb") else \
    f"/vsizip/{ZIP}/" + [s for s in gdal.ReadDir(f"/vsizip/{ZIP}") if s.endswith(".gdb")][0]
ds = ogr.Open(GDB)
SQKM_PER_SQMI = 2.58998811

# (key, lat, lon, GNIS name, USGS site, USGS drainage area sq mi or None, pick)
# pick "nearest" = nearest named flowline; "max" = largest TotDASqKm named flowline within the search box
POINTS = [
    ("cascadia", 44.39179225, -122.4975817, "South Santiam River", "14185000", 174.0, "nearest"),
    ("upper_soda", 44.40475, -122.278, "South Santiam River", "14184300", 41.6, "nearest"),
    ("canyon_mouth", 44.397594, -122.448572, "Canyon Creek", None, None, "max"),
    ("canyon_putin", 44.333936, -122.361995, "Canyon Creek", None, None, "nearest"),
    ("wiley_foster", 44.37234769, -122.6231384, "Wiley Creek", "14187000", 51.8, "nearest"),
    ("quartzville", 44.54012357, -122.4359155, "Quartzville Creek", "14185900", 99.2, "nearest"),
    ("quartzville_galena", 44.58105556, -122.335, "Quartzville Creek", "14185865", 40.8, "nearest"),
    ("msantiam_cascadia", 44.5151239, -122.3720249, "Middle Santiam River", "14185800", 104.0, "nearest"),
    ("msantiam_uppersoda", 44.5123463, -122.2656332, "Middle Santiam River", "14185700", 74.6, "nearest"),
    ("msantiam_jct", 44.5013333, -122.1690556, "Middle Santiam River", "14185600", 32.5, "nearest"),
]

# ---- VAA: network + areas + elevations
vaa = {}
L = ds.GetLayerByName("NHDPlusFlowlineVAA")
for f in L:
    vaa[f["NHDPlusID"]] = (f["HydroSeq"], f["DnHydroSeq"], f["TotDASqKm"], f["AreaSqKm"],
                           f["MaxElevSmo"], f["MinElevSmo"], f["Divergence"])
hs2id = {v[0]: k for k, v in vaa.items()}
up = defaultdict(list)            # main-path network: hydroseq -> upstream hydroseqs
for k, (hs, dn, *_rest) in vaa.items():
    if dn:
        up[dn].append(hs)

print("vaa", len(vaa), file=sys.stderr)
# ---- catchment areas + annual precip (sum of monthly normals)
cat_area = {f["NHDPlusID"]: f["AreaSqKm"] for f in ds.GetLayerByName("NHDPlusCatchment")}
precip = defaultdict(float)
for m in range(1, 13):
    lay = ds.GetLayerByName(f"NHDPlusIncrPrecipMM{m:02d}")
    for f in lay:
        precip[f["NHDPlusID"]] += f[f"PrecipMM{m:02d}"] / 100.0   # mm x 100 -> mm
print("precip", len(precip), file=sys.stderr)
erom = {}
for f in ds.GetLayerByName("NHDPlusEROMMA"):
    erom[f["NHDPlusID"]] = (f["QAMA"], f["QBMA"], f["QEMA"])

# ---- snapping
fl = ds.GetLayerByName("NHDFlowline")
wgs = osr.SpatialReference(); wgs.ImportFromEPSG(4326); wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
src = fl.GetSpatialRef(); src.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
to_src = osr.CoordinateTransformation(wgs, src)

def snap(lat, lon, name, pick, box=0.02):
    x, y, _ = to_src.TransformPoint(lon, lat)
    pt = ogr.Geometry(ogr.wkbPoint); pt.AddPoint_2D(x, y)
    fl.SetSpatialFilterRect(x - box, y - box, x + box, y + box)
    fl.SetAttributeFilter(f"GNIS_Name = '{name}'")
    cands = []
    for f in fl:
        nid = f["NHDPlusID"]
        if nid in vaa:
            cands.append((f.GetGeometryRef().Distance(pt), vaa[nid][2], nid))
    fl.SetSpatialFilter(None); fl.SetAttributeFilter(None)
    if not cands:
        raise SystemExit(f"no {name} flowline near {lat},{lon}")
    if pick == "max":
        d, a, nid = max(cands, key=lambda c: c[1])
    else:
        d, a, nid = min(cands)
    return nid, d

def upstream(nid):
    seen, stack = set(), [vaa[nid][0]]
    while stack:
        hs = stack.pop()
        if hs in seen:
            continue
        seen.add(hs)
        stack.extend(up.get(hs, []))
    return [hs2id[h] for h in seen if h in hs2id]

rows = []
for key, lat, lon, name, site, usgs_sqmi, pick in POINTS:
    nid, dist = snap(lat, lon, name, pick)
    ids = upstream(nid)
    a_sum = p_sum = e_sum = hi_area = 0.0
    for i in ids:
        a = cat_area.get(i, 0.0)
        if not a:
            continue
        a_sum += a
        p_sum += a * precip.get(i, 0.0)
        mx, mn = vaa[i][4], vaa[i][5]
        if mx is not None and mn is not None and mx > -9000 and mn > -9000:
            mid_m = (mx + mn) / 200.0
            e_sum += a * mid_m
            if mid_m > 1200:
                hi_area += a
    tot = vaa[nid][2]
    qa, qb, qe = erom.get(nid, (None, None, None))
    rows.append({
        "key": key, "gnis": name, "usgs_site": site, "lat": lat, "lon": lon, "nhdplusid": int(nid),
        "snap_distance_deg": round(dist, 5), "n_catchments": len(ids),
        "totda_sqkm": round(tot, 2), "totda_sqmi": round(tot / SQKM_PER_SQMI, 2),
        "catchment_sum_sqmi": round(a_sum / SQKM_PER_SQMI, 2), "usgs_sqmi": usgs_sqmi,
        "precip_mm": round(p_sum / a_sum, 0) if a_sum else None,
        "elev_mid_m": round(e_sum / a_sum, 0) if a_sum else None,
        "frac_above_1200m": round(hi_area / a_sum, 3) if a_sum else None,
        "QAMA_cfs": qa, "QBMA_cfs": qb, "QEMA_cfs": qe,
    })
    print(rows[-1])

meta = [
    {"label": "nhd_basins.py", "value": open(__file__).read(), "type": "code", "lang": "python"},
    {"label": "Input", "value": ZIP.split("/")[-1] + " (NHDPlus HR, HUC4 1709)"},
]
json.dump({"rows": rows, "meta": meta}, open(OUT, "w"), indent=1)
