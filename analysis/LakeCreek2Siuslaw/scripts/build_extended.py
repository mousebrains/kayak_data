"""Virtual Lake Creek at Swisshome record from Lake Creek near Deadwood.

Daily mean discharge from USGS:
  14307580 Lake Creek near Deadwood (1967-1989), drainage area 174 sq mi
  14307605 Lake Creek at Swisshome (2024-), drainage area 223 sq mi
  14307620 Siuslaw River near Mapleton, drainage area 588 sq mi
Deadwood is scaled by the drainage-area ratio 223/174 to stand in for Swisshome,
then paired by day with Mapleton. Observed Swisshome days are paired the same way.
Writes JSON {rows, meta}."""
import json, sys, urllib.request
from datetime import datetime, timezone

OUT = sys.argv[1]
AREA_DEADWOOD, AREA_SWISSHOME = 174.0, 223.0
FACTOR = AREA_SWISSHOME / AREA_DEADWOOD
BASE = ("https://waterservices.usgs.gov/nwis/dv/?format=json&parameterCd=00060&statCd=00003"
        "&startDT=1967-10-01&siteStatus=all&sites=")

def daily(site):
    with urllib.request.urlopen(BASE + site, timeout=300) as r:
        ts = json.load(r)["value"]["timeSeries"][0]
    nodata = ts["variable"].get("noDataValue")
    out = {}
    for v in ts["values"][0]["value"]:
        x = float(v["value"])
        if x < 0 or (nodata is not None and x == nodata):
            continue
        out[v["dateTime"][:10]] = x
    return out

dead, swiss, mapl = daily("14307580"), daily("14307605"), daily("14307620")
rows = []
for d in sorted(dead):
    if d in mapl:
        rows.append({"date": d, "kind": "virtual", "lake_cfs": round(dead[d] * FACTOR, 1),
                     "deadwood_cfs": dead[d], "mapleton_cfs": mapl[d]})
for d in sorted(swiss):
    if d in mapl:
        rows.append({"date": d, "kind": "observed", "lake_cfs": swiss[d],
                     "deadwood_cfs": None, "mapleton_cfs": mapl[d]})

meta = [
    {"label": "build_extended.py", "value": open(__file__).read(), "type": "code", "lang": "python"},
    {"label": "Input", "value": "USGS daily values: " + BASE + "{14307580,14307605,14307620}"},
    {"label": "Scaling", "value": f"Deadwood x {AREA_SWISSHOME:.0f}/{AREA_DEADWOOD:.0f} = {FACTOR:.4f}"},
    {"label": "Fetched", "value": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
]
json.dump({"rows": rows, "meta": meta}, open(OUT, "w"), separators=(",", ":"))
v = [r for r in rows if r["kind"] == "virtual"]; o = [r for r in rows if r["kind"] == "observed"]
print(len(v), len(o), "virtual lake range", min(r["lake_cfs"] for r in v), max(r["lake_cfs"] for r in v),
      "observed range", min(r["lake_cfs"] for r in o), max(r["lake_cfs"] for r in o))
