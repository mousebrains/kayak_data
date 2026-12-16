import sys, numpy as np, rasterio, rasterio.windows
from rasterio.warp import transform
import os
S = os.environ.get("WORK", ".").rstrip("/") + "/"  # work dir: dem/1m/<tile>.tif, bend.npz, bend.png
lat0, lon0, half = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
geoms = sys.argv[4:]
ds = rasterio.open(S + "dem/1m/USGS_1M_10_x57y525_WA_KingCounty_2021_B21.tif")
cx, cy = transform("EPSG:4326", ds.crs, [lon0], [lat0]); cx, cy = cx[0], cy[0]
win = rasterio.windows.from_bounds(cx - half, cy - half, cx + half, cy + half, ds.transform)
z = ds.read(1, window=win) * 3.28084
out = {"z": z, "ext": np.array([cx - half, cx + half, cy - half, cy + half])}
for i, f in enumerate(geoms):
    v = [tuple(map(float, p.split())) for p in open(f).read().strip().split(",")]
    xs, ys = transform("EPSG:4326", ds.crs, [p[0] for p in v], [p[1] for p in v])
    out[f"g{i}"] = np.array([xs, ys])
np.savez(S + "bend.npz", **out)
