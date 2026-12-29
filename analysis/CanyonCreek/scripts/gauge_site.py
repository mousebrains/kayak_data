"""Site of the Canyon Creek virtual gauge: just below the Black Creek confluence, where Canyon Creek's
drainage area first reaches 1/4 of Cascadia's (NHDPlus HR).

usage: /opt/homebrew/bin/python3 -I scripts/gauge_site.py <NHDPLUS_H_1709_HU4_GDB.gdb> <wbd.gpkg> data/canyon_profile.json
Prints lat/lon of the confluence (upstream vertex of the flowline Black Creek joins), its smoothed
elevation (ft), the drainage area at the end of that flowline, and the WBD HUC12 containing the point."""
import json, sys
from osgeo import gdal, ogr, osr

gdal.UseExceptions()
GDB, WBD, PROFILE = sys.argv[1:4]
prof = json.load(open(PROFILE))["rows"]
row = next(r for r in prof if any(t["name"] == "Black Creek" for t in r["tributaries_in"]))
nid = row["nhdplusid"]
ds = ogr.Open(GDB)
fl = ds.GetLayerByName("NHDFlowline")
fl.SetAttributeFilter(f"NHDPlusID = {nid}")
f = fl.GetNextFeature()
g = f.GetGeometryRef().Clone()
wgs = osr.SpatialReference(); wgs.ImportFromEPSG(4326); wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
src = fl.GetSpatialRef().Clone(); src.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
g.Transform(osr.CoordinateTransformation(src, wgs))
line = g.GetGeometryRef(0) if g.GetGeometryCount() else g
lon, lat = line.GetX(0), line.GetY(0)
vaa = ds.GetLayerByName("NHDPlusFlowlineVAA"); vaa.SetAttributeFilter(f"NHDPlusID = {nid}")
v = vaa.GetNextFeature()
elev_ft = v["MaxElevSmo"] / 100.0 / 0.3048
w = ogr.Open(WBD)
huc = None
for i in range(w.GetLayerCount()):
    L = w.GetLayerByIndex(i)
    if "12" not in L.GetName():
        continue
    sr = L.GetSpatialRef().Clone(); sr.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    pt = ogr.Geometry(ogr.wkbPoint); pt.AddPoint_2D(lon, lat); pt.Transform(osr.CoordinateTransformation(wgs, sr))
    L.SetSpatialFilter(pt)
    for h in L:
        if h.GetGeometryRef().Contains(pt):
            huc = h["huc12"] if "huc12" in h.keys() else h["HUC12"]
print(json.dumps({"nhdplusid": nid, "lat": round(lat, 6), "lon": round(lon, 6), "elev_ft": round(elev_ft, 1),
                  "sqmi_below_confluence": row["sqmi"], "km_from_putin": row["km_from_putin"], "huc12": huc}))
