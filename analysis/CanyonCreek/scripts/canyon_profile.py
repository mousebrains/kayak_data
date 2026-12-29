"""Drainage area along Canyon Creek, 7 Mile Bridge (put-in) to the South Santiam (take-out), from NHDPlus HR.

usage: /opt/homebrew/bin/python3 -I scripts/canyon_profile.py <NHDPLUS_H_1709_HU4_GDB.gdb> data/basins.json data/canyon_profile.json
Walks down DnHydroSeq from the put-in flowline to the mouth flowline (both from basins.json), printing
river km from the put-in, TotDASqKm in sq mi, the share of Cascadia's drainage area (USGS 174 sq mi),
and the named tributaries that join at each step with their own drainage areas."""
import json, sys
from collections import defaultdict
from osgeo import gdal, ogr

gdal.UseExceptions()
GDB, BASINS, OUT = sys.argv[1:4]
ds = ogr.Open(GDB)
SQKM_PER_SQMI = 2.58998811
CASCADIA_SQMI = 174.0

b = {r["key"]: r for r in json.load(open(BASINS))["rows"]}
put, mouth = b["canyon_putin"]["nhdplusid"], b["canyon_mouth"]["nhdplusid"]

vaa = {}
for f in ds.GetLayerByName("NHDPlusFlowlineVAA"):
    vaa[f["NHDPlusID"]] = dict(hs=f["HydroSeq"], dn=f["DnHydroSeq"], tot=f["TotDASqKm"], km=f["FromMeas"],
                               len=None, lp=f["LevelPathI"])
hs2id = {v["hs"]: k for k, v in vaa.items()}
ups = defaultdict(list)
for k, v in vaa.items():
    if v["dn"]:
        ups[v["dn"]].append(k)
names, lengths = {}, {}
fl = ds.GetLayerByName("NHDFlowline")
for f in fl:
    names[f["NHDPlusID"]] = f["GNIS_Name"]
    lengths[f["NHDPlusID"]] = f["LengthKM"]

path, cur = [], put
while True:
    path.append(cur)
    if cur == mouth:
        break
    nxt = hs2id.get(vaa[cur]["dn"])
    if nxt is None or len(path) > 2000:
        raise SystemExit("did not reach the mouth")
    cur = nxt

rows, km = [], 0.0
prev_tot = None
for nid in path:
    tot = vaa[nid]["tot"] / SQKM_PER_SQMI
    tribs = []
    for u in ups[vaa[nid]["hs"]]:
        if u in path:
            continue
        t = vaa[u]["tot"] / SQKM_PER_SQMI
        if t >= 0.5:
            tribs.append({"name": names.get(u) or "(unnamed)", "sqmi": round(t, 2)})
    km += lengths.get(nid) or 0.0
    rows.append({"nhdplusid": int(nid), "name": names.get(nid), "km_from_putin": round(km, 2),
                 "sqmi": round(tot, 2), "share_of_cascadia": round(tot / CASCADIA_SQMI, 3), "tributaries_in": tribs})
    if tribs or prev_tot is None or nid == mouth:
        print(f"{km:6.2f} km  {tot:6.2f} sq mi  share {tot / CASCADIA_SQMI:.3f}  {names.get(nid)}  {tribs}")
    prev_tot = tot

meta = [{"label": "canyon_profile.py", "value": open(__file__).read(), "type": "code", "lang": "python"}]
json.dump({"rows": rows, "meta": meta}, open(OUT, "w"), indent=1)
print("path flowlines", len(path), "length km", round(km, 2), "mi", round(km / 1.609344, 2))
