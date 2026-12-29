"""NHDPlus HR (HUC4 1708) drainage area at the two gauges and at the calc-gauge site below the confluence.

usage: /opt/homebrew/bin/python3 -I scripts/nhd_area.py <NHDPLUS_H_1708_HU4_GDB.gdb>
Snaps each point to the nearest flowline with the expected GNIS name (search box +-0.01 deg) and prints
VAA TotDASqKm (drainage area at the flowline's downstream end) and the snap distance."""
import sys, math
from osgeo import gdal, ogr, osr
gdal.UseExceptions()
ds = ogr.Open(sys.argv[1])
SQKM_PER_SQMI = 2.58998811
POINTS = [
    ("Bull Run gauge 14140000", 45.4373, -122.1796556, "Bull Run River", 107.0),
    ("Little Sandy gauge 14141500", 45.41539777, -122.1714746, "Little Sandy River", 23.1),
    ("calc site below confluence", 45.426030, -122.207816, "Bull Run River", None),
    ("new put-in", 45.427539, -122.231842, "Bull Run River", None),
]
vaa = {}
for f in ds.GetLayerByName("NHDPlusFlowlineVAA"):
    vaa[f["NHDPlusID"]] = (f["TotDASqKm"], f["AreaSqKm"], f["HydroSeq"], f["DnHydroSeq"])
fl = ds.GetLayerByName("NHDFlowline")
wgs = osr.SpatialReference(); wgs.ImportFromEPSG(4326); wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
src = fl.GetSpatialRef(); src.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
tr = osr.CoordinateTransformation(wgs, src)
for key, lat, lon, gnis, usgs_da in POINTS:
    x, y, _ = tr.TransformPoint(lon, lat)
    fl.SetSpatialFilterRect(x - 0.01, y - 0.01, x + 0.01, y + 0.01)
    pt = ogr.Geometry(ogr.wkbPoint); pt.AddPoint_2D(x, y)
    best = None
    for f in fl:
        if f["GNIS_Name"] != gnis: continue
        d = f.GetGeometryRef().Distance(pt)
        if best is None or d < best[0]: best = (d, f["NHDPlusID"])
    fl.SetSpatialFilter(None)
    tot, area, hs, dn = vaa[best[1]]
    m = best[0] * 111320 * math.cos(math.radians(lat))
    print(f"{key:30s} snap {m:6.0f} m  NHDPlusID {int(best[1])}  TotDA {tot/SQKM_PER_SQMI:7.2f} sq mi "
          f"(own catchment {area/SQKM_PER_SQMI:.2f})  USGS {usgs_da}")
