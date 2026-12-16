# Cedar River (WA), Landsburg to Renton: new reach 433 + gauge 265

Work done 2026-12-15. Request (Pat): add the Cedar River, AW 2078. Gauge USGS 12117600 ("the NWRFC gauge is LNDW1, I think"). Put-in 47.374339850343524, −121.9697147495272; take-out 47.49845085433111, −122.21501896547788. Range 400–1,200 cfs, class II–II+. Bennett (*A Guide to the Whitewater Rivers of Washington*, 2nd ed.) p. 118 run 88 and p. 119 run 89.

## What was added

| Item | Value |
|---|---|
| reach 433 `aw_2078` | Cedar, "Landsburg Bridge to Renton", II–II+, sort_name `Cedar ag 01`, river `Cedar` |
| endpoints | put-in 47.37434, −121.969715; take-out 47.498451, −122.215019 (Pat's, to 6 dp) |
| length / midpoint | 21.8 mi (trace 21.795; AW 22.0) / 47.441302, −122.070111 |
| elevation / elevation_lost / gradient | 524 / 506 ft / 23.2 ft/mi (EPQS); take-out 18 ft, vs 18.8 ft at USGS 12119000 Renton |
| max_gradient, gradient_profile | 40.9 ft/mi; 1,404 samples at 25 m, all 1 m lidar (King County 2021), 99.1% of the profile significant |
| huc / basin | 171100120105 / Lake Washington (`assign-huc`) |
| reach_class 444 | II–II+, 400–1,200 cfs |
| reach_state | WA (5) |
| reach_guidebook | Bennett (6): page `118,119`, run `88,89` (the PK is reach+guidebook, so both runs share one row, as reaches 77, 97 and 98 do) |
| gauge 265 `12117600` | Cedar below Landsburg Diversion, 47.379546, −121.983448, 490 ft (USGS, NGVD29), 134 sq mi, HUC12 171100120105 (WBD at the site = USGS huc_cd) |
| source 404 | `12117600`, USGS (fetch-usgs-ogc: flow, stage, temperature) |

AW 2078 is "Landsburg bridge to Maplewood Roadside Park", II, 22 mi, 400–1,200 cfs on USGS 12117600, which matches Pat's range and gauge. AW's take-out coordinate (47.499982, −122.215729) is at the river mouth in Renton, 180 m from Pat's, not at Maplewood. The description therefore says "to Renton".

## LNDW1 is not this gauge

NWPS `gauges/LNDW1`: "Cedar River (WA) near Landsburg", `usgsId` **12117500**, 47.3939, −121.9533. That is the gauge **above** Seattle's Landsburg diversion. 12117600 is the gauge below it, 1.2 km downstream of the put-in; the trace passes 31 m from it. Live readings 2026-12-15 18:15–18:30 PST: 12117500 = 574 cfs, 12117600 = 446 cfs. A gauge reports the MAX of its sources, so linking LNDW1 to gauge 265 would show the above-diversion flow, about 130 cfs too high at that moment. NWPS has no point for 12117600 (the WA Cedar points are LNDW1, MORW1 Chester Morse Lake, RNTW1 Renton), so gauge 265 is USGS only.

## Geometry

`levels trace` (NHD HR, HUC4 1711): 826 vertices, 21.802 mi. The `--osm` trace is identical. Endpoints snap 10 m / 7 m. The line passes 31 m from USGS 12117600 and 1 m from USGS 12119000 (Renton).

**One bluff crossing, fixed locally.** The first profile gave max_gradient **80.2 ft/mi**, not credible for a II–II+ run averaging 23 ft/mi. It came from four samples at 2.4 mi (47.3821, −122.0051) reading 471–513 ft between neighbours at 441–446 ft. A DEM grid around the spot shows the NHD line cutting the tip of the north-bank bluff at a hairpin meander, with the water about 20 m south at ~441 ft. The 1 m and 1/3″ DEMs agree, so this is terrain, not a bridge left in the lidar.

- The engine's whole-reach `snap_reach_to_channel_min.py` (dry run) moved 164/826 vertices, mean drop 5.1 ft, mean offset 37 m. By the runbook rule that is a skip for a lowland river.
- A local channel-*minimum* snap was tried and rejected: with a 60 m or 30 m search it jumped to the lower floodplain past the hairpin (~425–430 ft).
- Instead, `scripts/local_snap.py` densifies vertices 77–84 to 15 m. It moves only the points that sample > 10 ft above the channel level upstream (442.6 ft), each to the **nearest** point within 3 ft of that level (offsets 1–12 m), then smooths within the window. 9 points moved; the vertex count goes from 826 to 845. See `bluff_bend.png` (red = NHD, blue = after the snap).

After the snap, max_gradient is **40.9 ft/mi**, which fits the 35–48 ft/mi bars over the first four miles. Length is unchanged at 21.8 mi. Three smaller bumps remain: single-sample spikes of 15–19 ft at 2.53 and 5.31 mi, and a 9 ft rise at 7.5 mi. Interpolating them out moves max_gradient only to 40.1 (2%), so they stay, as the standard pipeline leaves them.

## Reproduce

From the engine repo root, with a scratch DB built from this dataset plus the new rows (`init-db`, `sync-metadata`, `scripts/import_metadata.py`), with this directory as `A` and a work dir as `WORK`:

```bash
PYTHONPATH=src /opt/homebrew/bin/python3 $A/scripts/run_trace.py 47.37434,-121.969715 47.498451,-122.215019 $WORK/nhd 0
.venv/bin/python docs/one-offs/fetch_dem_tiles.py --db <scratch.db> --emit-manifest $WORK/dem/manifest.json --pad-deg 0.01   # trim to reach 433
.venv/bin/python docs/one-offs/fetch_dem_tiles.py --manifest $WORK/dem/manifest.json --dataset 1m --cache-dir $WORK/dem --apply     # 9 tiles, 3.0 GiB
.venv/bin/python docs/one-offs/fetch_dem_tiles.py --manifest $WORK/dem/manifest.json --dataset 1arc3 --cache-dir $WORK/dem --apply  # 2 tiles, 0.8 GiB
.venv/bin/python $A/scripts/local_snap.py $WORK/nhd.geom.sql.txt $WORK/dem 77 84 $WORK/snapped.geom.sql.txt
PYTHONPATH=src /opt/homebrew/bin/python3 $A/scripts/apply_geom.py <scratch.db> 433 $WORK/snapped.geom.sql.txt
.venv/bin/python scripts/refresh_reach_elevations.py --db <scratch.db> --reach-ids 433 --apply
levels assign-huc --db sqlite:///<scratch.db> --reach-id 433 --gpkg Trace-cache/wbd.gpkg
.venv/bin/python docs/one-offs/sample_reach_elevations.py --db <scratch.db> --cache-dir $WORK/elev --dem-cache $WORK/dem --interval-m 25 --reach-ids 433 --force
.venv/bin/python docs/one-offs/compute_reach_gradient.py --db <scratch.db> --cache-dir $WORK/elev --reach-ids 433 --apply
levels recover-metadata --db sqlite:///<scratch.db> --out <rec>
WORK=$WORK .venv/bin/python $A/scripts/bend_extract.py 47.3825 -122.0055 250 $WORK/nhd.geom.sql.txt $WORK/snapped.geom.sql.txt
WORK=$WORK /opt/homebrew/bin/python3 -I $A/scripts/bend_plot.py "NHD HR trace" "after the local snap"
```

`reaches.json`, `reaches-gradient.json`, `reach_class.csv`, `reach_state.csv` and `reach_guidebook.csv` were copied from `<rec>` whole (a recover of the unmodified DB is byte-identical to this repo). The reach and gauge rows were appended by column name, since `reach.csv` and `gauge.csv` use a different column order from the recover.
