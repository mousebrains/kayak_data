# Bull Run (reach 7): put-in moved below the Little Sandy, calc gauge = Bull Run + Little Sandy

Work done 2026-12-15. Request (Pat):

- The river is now closed upstream of a new put-in at **45°25'39.14"N 122°13'54.63"W** (45.427539, −122.231842). Move reach 7's put-in there. The take-out is unchanged.
- The run is below the Little Sandy confluence. Read it from a virtual gauge that sums **gauge 10** (USGS 14140000, Bull Run nr Bull Run, river only) and **gauge 100** (USGS 14141500, Little Sandy nr Bull Run). Site it just below the confluence at **45.426030, −122.207816**.
- Scale the reach's limits up to the new gauge by one factor: (Bull Run + Little Sandy) / Bull Run over the combined record, on days with Bull Run in reach 7's range of **200–4,000 cfs**.

## What changed in the dataset

| Item | Before | After |
|---|---|---|
| reach 7 gauge | 10 (14140000) | **264** `BullRun_LittleSandy_calc` |
| reach 7 range (reach_class 294, III) | 200–4,000 cfs on 14140000 | **240–4,800 cfs** on the sum |
| reach 7 optimal_flow | 900 | **1,100** |
| put-in (latitude_start, longitude_start) | 45.42508, −122.216818 | 45.427539, −122.231842 |
| length (mi) | 10.04 | 9.2 (trace 9.174) |
| midpoint (arc length) | 45.461455, −122.271885 | 45.466556, −122.276182 |
| elevation / elevation_lost (ft) | 392 / 322 | 332 / 262 |
| gradient / max_gradient (ft/mi) | 32.1 / 75.7 | 28.5 / 61.5 |
| geom (reaches.json), gradient_profile (reaches-gradient.json) | from the old put-in | re-traced and re-sampled |
| huc | 170800010506 | unchanged (WBD point-in-polygon at the new put-in) |

New rows: calc_expression 29 `round(br::14140000::flow + ls::14141500::flow)`; gauge 264 at 45.42603, −122.207816, 427.8 ft (EPQS, NAVD88), 133.5 sq mi (NHDPlus HR), HUC12 170800010506; source 403 (Calculation) via sources.yaml + `levels generate-sources`. Like the other pure sum/difference calcs (9, 13), it has no regression report or provenance_slug.

## The scaling factor (`data/ratios.json`, `bullrun_factor.png`)

USGS daily mean discharge (`waterservices.usgs.gov/nwis/dv`, fetched 2026-12-15): 14140000 from 1907-10-01, 14141500 from 1911-05-01, both to 2026-12-14. Same-date pairs: 39,826. Days with Bull Run at 200–4,000 cfs: **n = 23,268** (1911–2026).

| Subset | n | median (B+L)/B | MAD | ratio of sums |
|---|---|---|---|---|
| **All, Bull Run 200–4,000** | 23,268 | **1.208** | 0.034 | 1.208 |
| Oct–Apr | 17,565 | 1.206 | 0.033 | 1.205 |
| May–Sep | 5,703 | 1.212 | 0.037 | 1.222 |
| Bull Run 200–250 (low limit) | 1,613 | 1.230 | 0.091 | 1.286 |
| Bull Run 800–1,000 (optimal) | 2,494 | 1.205 | 0.025 | 1.209 |
| Bull Run 3,000–4,000 (high limit) | 533 | 1.174 | 0.021 | 1.180 |
| 1911–1959 | 11,072 | 1.194 | 0.023 | 1.193 |
| 1960–2009 | 8,866 | 1.244 | 0.053 | 1.229 |
| 2010–2026 | 3,330 | 1.208 | 0.035 | 1.201 |

**Adopted F = 1.208**, the median over the whole band, as requested. The median and the ratio of sums agree (1.208), and there is no seasonal difference.

Scaled limits: 200 × 1.208 = 242 → **240**; 4,000 × 1.208 = 4,832 → **4,800**; optimal 900 × 1.208 = 1,087 → **1,100**. They are rounded to two significant figures because the spread (MAD ±0.034, about ±3%) does not support more.

**Caveats:**
- **The ratio depends on flow.** It falls from 1.24 at 200–400 cfs to 1.17 at 3,000–4,000. With a factor measured at each limit, the range would be about 250–4,700 instead of 240–4,800. Both ends are within 2–4% of the single-factor values, inside the low end's spread (MAD 0.09 at 200–250).
- **1960–2009 runs higher** (1.24) than both the years before (1.19) and after (1.21). This is a conjecture and has not been checked against operating records. Bull Run below the Portland water-supply dams is regulated, and storage and diversion changed in that era (a second dam in the early 1960s; minimum-flow releases under the City's Habitat Conservation Plan around 2009–10). The Little Sandy is not regulated. The adopted factor is the full-record median, and it matches the 2010–2026 median (1.208), so the choice of window does not move it.
- **The sum covers 97.6% of the area at the calc site.** NHDPlus HR drainage area is 107.12 sq mi at the Bull Run gauge (USGS 107), 23.13 at the Little Sandy gauge (USGS 23.1) and 133.46 at the calc site, so 3.2 sq mi is ungauged. At the new put-in the area is 136.34 sq mi, so 4.5% is ungauged there. If flow scales with area (not verified), the sum reads 2–5% low for the run. The limits were converted onto the same sum, so readings and limits stay consistent.

## Geometry (dev re-trace, per the engine's reach re-trace runbook)

- `levels trace` (NHD HR, HUC4 1708) from the new put-in to the existing take-out gives 9.174 mi and 286 vertices. The `--osm` trace is identical. Every vertex of the new trace lies on the old stored geom (max 4.8 m); only the top 0.86 mi is cut. The new put-in snaps 16.7 m to the flowline.
- Null tests on the unchanged reach: the arc-length midpoint of the old geom reproduces the stored one within about 2 m. EPQS reproduces 392 / 322 / 32.1 exactly. `compute_reach_gradient` on the cached profile reproduces 75.7. Re-sampling the stored geom gives 76.1, about 0.5% of tool noise, because the cache came from a slightly earlier geom.
- Elevation profile: 25 m interval, USGS 1/3″ tile `USGS_13_n46w123_20260406` (the only tier the old profile used: 648/648 1arc3), 592 samples, none missed.

## Reproduce

From the engine repo root (`kayak_python`), with a scratch DB built from this dataset (`init-db`, `sync-metadata`, `scripts/import_metadata.py`) and this directory as `A`:

```bash
python3 -I $A/scripts/fetch_daily.py data/daily.json                     # USGS daily values (5 MB; not committed)
python3 -I $A/scripts/ratios.py data/daily.json $A/data/ratios.json      # factor tables above
/opt/homebrew/bin/python3 -I $A/scripts/make_png.py data/daily.json $A/data/ratios.json $A/bullrun_factor.png
/opt/homebrew/bin/python3 -I $A/scripts/nhd_area.py <unzipped NHDPLUS_H_1708_HU4_GDB.gdb>   # drainage areas
PYTHONPATH=src /opt/homebrew/bin/python3 $A/scripts/run_trace.py 45.427539,-122.231842 45.491372,-122.307366 <out>/new 0
PYTHONPATH=src /opt/homebrew/bin/python3 $A/scripts/apply_geom.py <scratch.db> <out>/new.geom.sql.txt
.venv/bin/python docs/one-offs/sample_reach_elevations.py --db <scratch.db> --cache-dir <c> --dem-cache DEM-cache --interval-m 25 --reach-ids 7 --force
.venv/bin/python docs/one-offs/compute_reach_gradient.py --db <scratch.db> --cache-dir <c> --reach-ids 7 --apply
.venv/bin/python scripts/refresh_reach_elevations.py --db <scratch.db> --reach-ids 7 --apply
levels assign-huc --db sqlite:///<scratch.db> --reach-id 7 --gpkg Trace-cache/wbd.gpkg --dry-run   # unchanged
levels recover-metadata --db sqlite:///<scratch.db> --out <rec>          # reach 7 row + the two JSONs
```

The two JSON sidecars were copied from `<rec>` whole: a recover of the unmodified DB is byte-identical to this repo. The reach 7 row was spliced into `reach.csv` by column name, because the recovered column order differs.
