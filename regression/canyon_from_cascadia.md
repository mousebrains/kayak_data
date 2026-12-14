# Surrogate: Canyon Creek (South Santiam) ← South Santiam below Cascadia (drainage-area scaling)

**Status:** **deployed**. `calc_expression` id 28 (`provenance_slug = canyon_from_cascadia`) feeds the virtual gauge `Canyon_Cascadia_calc` (gauge 263, source 402). Reach 179 (Canyon Creek, 7 Mile Bridge to the South Santiam, class V) reads it, with a runnable range of **350–500 cfs** (Soggy Sneakers, 5th ed.).

**Goal:** Canyon Creek has no flow record: USGS lists no daily-discharge site on it. Reach 179 read the South Santiam below Cascadia (USGS 14185000) directly, at 1,200–3,600 cfs. That range matches the legacy site's 4.5–6.5 ft converted through today's Cascadia rating (4.5 ft → 1,227 cfs, 6.5 ft → 3,561 cfs); that is probably where it came from, though no record says so. The legacy site had also carried a Canyon Creek estimate, `CANYON_calc` = **0.25 × Cascadia**, and the guidebook range of 350–500 cfs is written against that estimate. Nobody had recorded why the factor was 0.25. This report rebuilds the reasoning and restores the estimate.

![Canyon Creek drainage area along the run, as a share of Cascadia](./canyon_from_cascadia.svg)

## The surrogate

> **Canyon Creek ≈ 0.25 × South Santiam below Cascadia**

The estimate is aimed at the **upper/middle run**, the hard part of the reach. The virtual gauge sits just below the Black Creek confluence, 2.6 mi below 7 Mile Bridge (44.3604, −122.3829). There Canyon Creek drains **43.5 sq mi**, exactly a quarter of Cascadia's 174 sq mi. Four lines of evidence agree:

| Method | Canyon ÷ Cascadia |
|---|---|
| Drainage area at the calc site, below Black Creek (43.5 ÷ 174) | **0.250** |
| Drainage area averaged over the run's length | 0.26 |
| Wiley Creek (51.8 sq mi, next basin west, also on the south bank) ÷ Cascadia, observed on days with Cascadia at 1,400–2,000 cfs | **0.250** (MAD 0.042, n = 1,938 days, 1947–2026) |
| Drainage area at the mouth / take-out (54.0 ÷ 174) | 0.31 (0.315 weighted by precipitation, 0.32 from NHDPlus EROM) |

Drainage area changes sharply down the run. The put-in drains only 20.6 sq mi (0.12). Owl Creek (15.3 sq mi) joins 0.1 mi below it, Black Creek (3.2) at 2.6 mi and Queen Creek (2.4) at 5.5 mi. A single factor can only be right at one point; 0.25 puts that point in the upper/middle run, which is the part of the reach that matters most.

## Does flow scale with area here?

Each gauged neighbour's observed share of Cascadia, divided by the share its drainage area predicts. A value of 1 means area is right. Days with Cascadia at 1,400–2,000 cfs (the guidebook range), daily means:

| Gauge (sq mi) | n days | Observed share, median (MAD) | Observed ÷ area | Observed ÷ (area × precip) |
|---|---|---|---|---|
| S Santiam at Upper Soda, 14184300 (41.6) | 63 | 0.242 (0.017) | 1.01 | 0.98 |
| Wiley Cr nr Foster, 14187000 (51.8) | 1,938 | 0.250 (0.042) | 0.84 | 0.86 |
| Quartzville Cr blw Galena, 14185865 (40.8) | 71 | 0.314 (0.063) | 1.34 | 1.15 |
| Quartzville Cr nr Cascadia, 14185900 (99.2) | 1,747 | 0.769 (0.111) | 1.35 | 1.21 |
| M Santiam nr Santiam Jct, 14185600 (32.5) | 6 | 0.231 (0.022) | 1.23 | 1.19 |
| M Santiam nr Upper Soda, 14185700 (74.6) | 365 | 0.485 (0.061) | 1.13 | 1.10 |
| M Santiam nr Cascadia, 14185800 (104) | 493 | 0.758 (0.106) | 1.27 | 1.22 |

- **Within the South Santiam main stem, area works.** Upper Soda, upstream of Canyon Creek, carries its area share of Cascadia (1.00–1.05 at every Cascadia flow below 3,600 cfs, 2023 on). So the 132 sq mi between Upper Soda and Cascadia, which holds Canyon Creek, yields flow in proportion to its area.
- **Separate basins depart from area by −15% to +35%.** The Middle Santiam and Quartzville basins north of the river run high; Wiley runs low. PRISM precipitation explains part of the north-side excess and almost none of Wiley's deficit.
- **Wiley is the closest analog.** It is next door, on the same bank, and nearly the same size. Its share of Cascadia is nearly constant above 500 cfs (0.23–0.25 across flow bands) and stable by decade (0.23–0.25 from the 1940s to the 2020s; the 1980s read 0.275 on only 44 days). A constant multiplier fits.

Canyon Creek's basin resembles a small Cascadia basin: mean annual precipitation 2,204 mm against 2,168, mean flowline elevation 838 m against 822, and 8% of its area above 1,200 m against 10% (NHDPlus HR, PRISM normals).

## Caveats

- **Treat the estimate as ±20%.** Canyon Creek has no record to calibrate against; the ±20% reflects how far neighbouring basins depart from area. Day-to-day scatter around any constant factor adds about ±15% (Wiley's MAD is 0.04 on 0.25).
- **The factor is for the upper/middle run.** At the take-out, area says about 0.31: Queen Creek and the lower tributaries add about 25% to the flow shown. On the Wiley analog (0.84–0.87 of area) the mouth factor would be about 0.26–0.27.
- **Timing (reasoning, not measured).** Cascadia is downstream and integrates a larger basin, so on a sharp rise Canyon Creek likely peaks a few hours before this estimate shows it.
- **Cascadia's rating.** The estimate inherits the Cascadia rating (USGS rating 34.0 in late 2026) and its shifts.

## `calc_expression` row

```
id:              28
data_type:       flow
expression:      round(0.25 * ca::S_Santiam_Cascadia_merge::flow)
time_expression: ca::S_Santiam_Cascadia_merge::flow
provenance_slug: canyon_from_cascadia
```

Gauge 263 `Canyon_Cascadia_calc` ("Canyon Creek below Black Cr (calc)", 43.5 sq mi, HUC12 170900060207); source 402 (Calculation) in `sources.yaml`; reach 179 `gauge_id` 102 → 263; `reach_class` 126 changes from 1,200–3,600 (Cascadia cfs) to 350–500 (Canyon Creek cfs). The guidebook range in Cascadia cfs is 1,400–2,000.

## Reproduce

The analysis scripts, data snapshots and a longer write-up live in `analysis/CanyonCreek/` in this repository (`RECORD.md` has every command). In short:

```
# NHDPlus HR HUC4 1709 (unzip first): drainage areas, PRISM precipitation, EROM flow, the area profile down the run
nhd_basins.py, canyon_profile.py, gauge_site.py
# USGS daily discharge, 8 sites
https://waterservices.usgs.gov/nwis/dv/?format=json&parameterCd=00060&statCd=00003&siteStatus=all&sites=14185000,14184300,14187000,14185900,14185865,14185800,14185700,14185600
# ratios against area, area x precipitation and EROM predictors, by Cascadia flow band
ratios.py
```

Legacy source: the engine repository's first metadata snapshot (commit `9b2d4bf`, 2026-04-15) holds `CANYON_calc` (source 241, calc 2, `0.25 * S_Santiam_Cascadia_merge flow`) and legacy reach 665. Engine commit `70d00c2` (2026-04-16) removed both.
