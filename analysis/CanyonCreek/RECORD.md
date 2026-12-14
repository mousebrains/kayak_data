# Canyon Creek (South Santiam tributary, OR): rationalizing Canyon ≈ 0.25 × Cascadia

Work done 2026-12-14. Question (Pat): the legacy system estimated Canyon Creek as a quarter of the South Santiam at Cascadia, and Soggy Sneakers 5th ed. (SS#5) gives a runnable level of 350–500 cfs on that estimate. Nobody remembers why it was 1/4. USGS has no daily flow record for Canyon Creek (checked: NWIS sites with daily discharge in HUC 17090006), so this needs a drainage-area argument, checked against gauged neighbours where possible.

## What the legacy system had

From the first metadata snapshot in the engine repo (commit `9b2d4bf`, 2026-04-15, `data/db/*.csv`):

- Source 241 / gauge 256 `CANYON_calc`, calc expression 2: `round(greatest(0, 0.25 * S_Santiam_Cascadia_merge flow))`, i.e. **Canyon Creek = 0.25 × USGS 14185000**.
- Legacy reach 665 "Canyon ac" (Canyon 2) read it: class V–VI, 7.5 mi, 784 ft drop, "302fpm for 2mi. intense", optimal 500 cfs. Levels on the estimate: low < 300, okay 300–600, high > 600 (Cascadia 1,200–2,400).
- Legacy reach 5467 (aw_3193, "7 Mile Bridge to South Santiam River", V) read Cascadia directly: 4.5–6.5, labeled flow but clearly feet.
- Engine commit `70d00c2` (2026-04-16, "Reach reviews") deleted reach 665 and `CANYON_calc` as superseded. aw_3193 became today's **reach 179** on gauge 102 (Cascadia) at **1,200–3,600 cfs**. That matches 4.5–6.5 ft through the current USGS Cascadia rating 34.0 (4.5 ft → 1,227 cfs, 6.5 ft → 3,561 cfs). This is inferred: the commit message doesn't say so.

SS#5's 350–500 cfs on the 0.25 estimate is **1,400–2,000 cfs at Cascadia**. That Cascadia number holds whatever factor is used for display.

## Data

| Source | What |
|---|---|
| NHDPlus HR, HUC4 1709 (`Trace-cache/NHD/hr/NHDPLUS_H_1709_HU4_GDB.zip`, unzipped) | Flowline network (VAA), TotDASqKm, catchment areas, monthly PRISM precipitation normals per catchment, EROM mean annual flow (QAMA/QEMA) |
| USGS daily discharge (`waterservices.usgs.gov/nwis/dv`), fetched 2026-12-14 | 14185000 S Santiam below Cascadia (1935 on), 14184300 S Santiam at Upper Soda (2023 on), 14187000 Wiley Cr nr Foster (1947 on), 14185900 Quartzville Cr nr Cascadia (1963 on), 14185865 Quartzville blw Galena (2023 on), 14185800 / 14185700 / 14185600 Middle Santiam (1963–81 / 1980–94 / 2023 on) |

**NHD areas checked against USGS:** within 1% at all 8 gauges (Cascadia 173.0 vs 174; Upper Soda 41.25 vs 41.6; Wiley 51.54 vs 51.8; Quartzville 98.63 vs 99.2; Galena 40.76 vs 40.8; M Santiam 104.38 / 75.15 / 32.45 vs 104 / 74.6 / 32.5 sq mi). The traced run from the put-in (44.3339, −122.3620) to the take-out (44.3976, −122.4486) is 7.69 mi, against 7.6 in reach.csv.

## Results

### 1. Drainage area along the run (`data/canyon_profile.json`)

| Point | sq mi | ÷ Cascadia (174) |
|---|---|---|
| 7 Mile Bridge put-in | 20.6 | 0.118 |
| + Owl Creek (15.3 sq mi), 0.1 mi down | 35.9 | 0.206 |
| + Black Creek (3.2), 2.6 mi down | 43.5 | **0.250** |
| + Queen Creek (2.4), 5.5 mi down | 50.8 | 0.292 |
| Mouth (take-out) | 54.0 | 0.310 |
| Length-weighted mean over the run | | **0.26** |

Basin precipitation (PRISM normals, area-weighted): Canyon mouth 2,204 mm, Cascadia 2,168 mm. Mean flowline elevation: Canyon 838 m, Cascadia 822 m. Share of area above 1,200 m: Canyon 0.08, Cascadia 0.10. Canyon Creek is a small copy of the Cascadia basin.

Predicted share at the mouth: area 0.310, area × precipitation 0.315, EROM QAMA 0.322. At the put-in: 0.118 / 0.125 / 0.130.

### 2. Does flow scale with area here? (`data/ratios.json`)

Observed daily ratio of each gauge to Cascadia, compared with its area share ("efficiency" = observed ÷ predicted, 1 = area is right). Days with Cascadia 1,400–2,000 cfs (the SS#5 band), all seasons:

| Gauge (sq mi) | n days | Observed share, median (MAD) | Eff., area | Eff., area × precip |
|---|---|---|---|---|
| S Santiam at Upper Soda (41.6) | 63 | 0.242 (0.017) | 1.01 | 0.98 |
| Wiley Cr nr Foster (51.8) | 1,938 | 0.250 (0.042) | 0.84 | 0.86 |
| Quartzville blw Galena (40.8) | 71 | 0.314 (0.063) | 1.34 | 1.15 |
| Quartzville nr Cascadia (99.2) | 1,747 | 0.769 (0.111) | 1.35 | 1.21 |
| M Santiam nr Santiam Jct (32.5) | 6 | 0.231 (0.022) | 1.23 | 1.19 |
| M Santiam nr Upper Soda (74.6) | 365 | 0.485 (0.061) | 1.13 | 1.10 |
| M Santiam nr Cascadia (104) | 493 | 0.758 (0.106) | 1.27 | 1.22 |

The full table (every Cascadia flow band, all seasons and Oct–Apr) is printed by `ratios.py`.

- **Within the South Santiam main stem, area works.** Upper Soda's share of Cascadia equals its area share (efficiency 1.00–1.05 at Cascadia below 3,600 cfs, 2023 on). So the 132 sq mi between Upper Soda and Cascadia, which contains Canyon Creek, produces flow in proportion to its area. This is one test, not two: the intervening flow is Cascadia − Upper Soda.
- **Other basins are off by −15% to +35%.** Wiley runs 13–16% below area; the Middle Santiam and Quartzville basins north of the river run 13–35% above. PRISM precipitation explains part of Quartzville's excess and almost none of Wiley's deficit.
- **Wiley Creek is the closest analog**: next to Canyon, also on the south bank, and almost the same size (51.8 vs 54.0 sq mi). Its share is nearly constant above 500 cfs at Cascadia (0.233–0.252 across flow bands; 0.259 Oct–Apr in the SS#5 band). Decade medians in the SS#5 band run 0.24–0.25 from the 1940s to the 2010s (1980s 0.275 on n = 44; 2020s 0.227 on n = 169), so a constant multiplier fits.

## Rationalization

**0.25 is defensible, and two independent arguments land on it.**

1. **Drainage area at the run.** Canyon Creek's area reaches exactly a quarter of Cascadia's 2.6 mi below 7 Mile Bridge, below Owl and Black Creeks. The length-weighted mean over the run is 0.26. A factor of 0.25 is "the flow in the run's upper half".
2. **The gauged twin.** Wiley Creek, nearly the same size and next door on the same bank, carries 0.25 × Cascadia (MAD 0.04, n 1,938 days) in exactly SS#5's 1,400–2,000 cfs band, and has done so since 1947.

If the estimate should mean flow **at the take-out (mouth)**, area alone says 0.31. The main-stem check supports area (0.31); the Wiley analog says area overstates by about 15% (0.31 × 0.84–0.87 ≈ 0.26–0.27). So the mouth factor is 0.26–0.31. Against that, 0.25 is slightly conservative at the mouth and about right mid-run.

**Confidence:** moderate. No Canyon Creek flow record exists, so the factor can't be calibrated directly. Neighbouring basins depart from area by up to ±35%, so a factor of 0.25 could be off by about ±20% on average for Canyon Creek. Day-to-day scatter around any constant factor is another ±15% (Wiley MAD 0.04 / 0.25).

**For the site:** SS#5's 350–500 cfs is 1,400–2,000 cfs at Cascadia. Reach 179 today shows 1,200–3,600 cfs at Cascadia (the old 4.5–6.5 ft). Its low end agrees with SS#5; its high end is 80% above SS#5's 2,000. If a Canyon Creek calc gauge is restored, the range has to be expressed in the same factor: 350–500 at 0.25 is 435–620 at 0.31.

## Deployed (2026-12-14, Pat's call)

Pat chose 0.25, aimed at the upper/middle run ("the hard part where we want the best estimate"), with the guidebook range:

- `calc_expression` 28: `round(0.25 * ca::S_Santiam_Cascadia_merge::flow)`, `provenance_slug` `canyon_from_cascadia`. It reads gauge 102 by name, so it takes the highest of the USGS 14185000 and NWS SSCO3 readings.
- Gauge 263 `Canyon_Cascadia_calc`, "Canyon Creek below Black Cr (calc)": 44.360373, −122.382902 (the Black Creek confluence, `scripts/gauge_site.py`), 1,285 ft, 43.5 sq mi, HUC12 170900060207 (WBD point-in-polygon). Source 402 in `sources.yaml`.
- Reach 179 → gauge 263; `reach_class` 126 changes from 1,200–3,600 (Cascadia cfs) to **350–500** (SS#5, Canyon cfs).
- Published report: `regression/canyon_from_cascadia.{md,svg,json}` (the SVG comes from `scripts/make_svg.py`).

## Reproduce

From this folder:

```bash
unzip -q <Trace-cache>/NHD/hr/NHDPLUS_H_1709_HU4_GDB.zip -d /tmp/nhd1709         # 1.2 GB; reading inside the zip is far too slow
/opt/homebrew/bin/python3 -I scripts/nhd_basins.py /tmp/nhd1709/NHDPLUS_H_1709_HU4_GDB.gdb data/basins.json        # ~80 s, needs GDAL (brew python)
/opt/homebrew/bin/python3 -I scripts/canyon_profile.py /tmp/nhd1709/NHDPLUS_H_1709_HU4_GDB.gdb data/basins.json data/canyon_profile.json
/opt/homebrew/bin/python3 -I scripts/gauge_site.py /tmp/nhd1709/NHDPLUS_H_1709_HU4_GDB.gdb <Trace-cache>/wbd.gpkg data/canyon_profile.json   # calc gauge site
python3 -I scripts/fetch_daily.py data/daily.json                                                    # USGS daily values, all 8 sites
python3 -I scripts/ratios.py data/daily.json data/basins.json data/canyon_profile.json data/ratios.json
python3 -I scripts/make_png.py .                                                                     # -> canyon_factor.png
python3 -I scripts/make_svg.py . ../../regression/canyon_from_cascadia.svg                           # the published report's plot
```

## Files

- `canyon_factor.png`: left, Canyon Creek's area share along the run, with the 0.25 line and Wiley's observed share shaded; right, observed ÷ predicted share for each gauged neighbour.
- `data/basins.json`: NHD area, PRISM precipitation, elevation proxy and EROM flow for Canyon (put-in, mouth) and the 8 gauges.
- `data/canyon_profile.json`: flowline-by-flowline drainage area down the run, with the tributaries that join.
- `data/daily.json`: USGS daily discharge for the 8 sites (fetched 2026-12-14). **Not committed** (5.6 MB). `scripts/fetch_daily.py` refetches it; provisional values after 2025 may since have been revised.
- `data/ratios.json`: the ratio and efficiency table, and the Canyon Creek predictions.
