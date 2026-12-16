"""Move the part of a traced geom that crosses a bluff onto the channel; the rest of the trace is unchanged.

Cedar River (reach 433): the NHD HR line cuts across the tip of the north-bank bluff at ~47.3821, -122.0051
(2.4 mi below the put-in). Both the 1 m (King County 2021) and 1/3" DEMs put the water ~20 m south at
~441 ft, while the line samples 460-512 ft there. A plain channel-minimum snap (the engine's
snap_reach_to_channel_min) hops onto the lower floodplain past the hairpin (~425-430 ft), so instead:

- vertices i0..i1 are densified to <= STEP_M;
- REF = the lowest DEM elevation on the line over the first few (upstream) points of the window;
- a point moves only if it samples > REF + LIFT_FT (it is on the bluff, not the water). It moves to the
  NEAREST point along the perpendicular (|offset| <= SEARCH_M) that is within TOL_FT of REF, i.e. the
  same water surface, not the lowest ground in reach;
- 3-point smoothing inside the window; the window's end vertices are fixed.

usage (engine repo root): .venv/bin/python local_snap.py <geom.sql.txt> <dem_dir> <i0> <i1> <out.geom.sql.txt>"""
import importlib.util, math, sys
from pathlib import Path
geom_file, dem_dir, i0, i1, out = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
spec = importlib.util.spec_from_file_location("snap", "docs/one-offs/snap_reach_to_channel_min.py")
snap = importlib.util.module_from_spec(spec); spec.loader.exec_module(snap)
index = snap.sre.build_tile_index(dem_dir)
STEP_M, SEARCH_M, LIFT_FT, TOL_FT, REF_PTS = 15.0, 40.0, 10.0, 3.0, 6
v = [tuple(map(float, p.split())) for p in open(geom_file).read().strip().split(",")]
seg = []
for i in range(i0, i1):
    (x0, y0), (x1, y1) = v[i], v[i + 1]
    n = max(1, math.ceil(snap._haversine_m(y0, x0, y1, x1) / STEP_M))
    seg += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
seg.append(v[i1])
elev = [snap._sample_elev_ft(index, lo, la) for lo, la in seg]
REF = min(elev[:REF_PTS])
print(f"REF (channel level, min of first {REF_PTS} window points) = {REF:.1f} ft")
moved = [seg[0]]
for k in range(1, len(seg) - 1):
    (pl, pa), (lo, la), (nl, na) = seg[k - 1], seg[k], seg[k + 1]
    if elev[k] <= REF + LIFT_FT:
        moved.append((lo, la)); print(f"{k:3d} {elev[k]:6.1f} ft  on channel"); continue
    perp = (snap._bearing(pa, pl, na, nl) + 90.0) % 360.0
    best = None
    for step in range(1, int(SEARCH_M) + 1):
        for off in (step, -step):
            olat, olon = snap._offset_along_bearing(la, lo, off, perp)
            e = snap._sample_elev_ft(index, olon, olat)
            if e is not None and abs(e - REF) <= TOL_FT:
                best = (off, olon, olat, e); break
        if best: break
    if best is None:
        moved.append((lo, la)); print(f"{k:3d} {elev[k]:6.1f} ft  NO channel-level point within {SEARCH_M} m, kept"); continue
    moved.append((best[1], best[2])); print(f"{k:3d} {elev[k]:6.1f} ft -> {best[3]:6.1f} ft at {best[0]:+d} m  MOVED")
moved.append(seg[-1])
sm = [moved[0]] + [((moved[k-1][0]+moved[k][0]+moved[k+1][0])/3, (moved[k-1][1]+moved[k][1]+moved[k+1][1])/3) for k in range(1, len(moved)-1)] + [moved[-1]]
new = v[:i0] + sm + v[i1 + 1:]
open(out, "w").write(",".join(f"{lon:.6f} {lat:.6f}" for lon, lat in new))
print(f"vertices {len(v)} -> {len(new)}; window {i0}..{i1} became {len(sm)} points")
