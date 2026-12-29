# Lake Creek / Siuslaw gauge analysis — record

Work done 2026-12-13. Dashboard: https://claude.ai/artifact/V5FUFdpYH5vvhGHSfVW6z4 ("Lake Creek vs Siuslaw flow", private to owner until shared).

## Gauges

| USGS id | Name | Drainage area | Record used |
|---|---|---|---|
| 14307580 | Lake Creek near Deadwood, OR | 174 sq mi | Daily discharge 1967-10-01 to 1989-09-29 (8,035 days). Discontinued. |
| 14307605 | Lake Creek at Swisshome, OR | 223 sq mi | 15-min and daily discharge + gage height from 2024-09-19 (815 days at time of writing). |
| 14307620 | Siuslaw River near Mapleton, OR (NWRFC id MPLO3) | 588 sq mi | Daily discharge since 1967-10-01; 15-min discharge since 1986; 15-min gage height since 2007-10-01 (daily gage height only 1998-02 to 2001-09). |

The two Lake Creek gauges never overlap. There is one major tributary between their sites (per Pat).
Lake Creek joins the Siuslaw upstream of Mapleton.

## Dashboard contents

1. **Latest readings**: Lake Creek cfs, Siuslaw cfs, Siuslaw ft, each with change over 24 hours, and Lake Creek's share of Siuslaw flow.
2. **Recent chart (15-min, last 30 days, hourly points)**: x = Lake Creek at Swisshome cfs; left y = Siuslaw at Mapleton cfs; right y = Siuslaw at Mapleton gage height ft. Window buttons: 48 h / 7 d / 30 d.
3. **Extended record (daily, log-log)**: x = Lake Creek at Swisshome cfs (virtual 1967–89 + observed 2024 on); left y = Mapleton cfs; right y = Mapleton ft from the current rating; dashed red line at flood stage 18 ft. Power-law fits per record and pooled, with a table.

## Method: virtual Swisshome record

- Virtual Swisshome = Deadwood daily cfs × (223 / 174) = × 1.2816 (drainage-area ratio). This was Pat's choice.
- Pooled with the observed Swisshome daily record, each day paired with Mapleton daily cfs.
- Fit: log10(Mapleton) = log10(a) + b·log10(Lake Creek), ordinary least squares on daily means.

Results (as of 2026-12-13):

| Record | Days | Highest Lake Creek cfs | a | b | R² | Mapleton at 1,000 cfs Lake Creek |
|---|---|---|---|---|---|---|
| Virtual Swisshome 1967–89 | 8,035 | 21,275 | 3.36 | 0.948 | 0.993 | ≈ 2,350 cfs |
| Observed Swisshome 2024 on | 815 | 12,500 | 2.04 | 0.996 | 0.985 | ≈ 1,980 cfs |
| Pooled | 8,850 | 21,275 | 3.17 | 0.954 | 0.990 | ≈ 2,310 cfs |

### Diagnostic: share of Mapleton flow (scripts/ratio.py)

- Deadwood ÷ Mapleton, 1967–89: median 0.318 (steady at 0.29–0.34 every year); by volume 0.336. Area ratio 174/588 = 0.296.
- Swisshome ÷ Mapleton, 2024 on: median 0.51; by volume 0.475. Area ratio 223/588 = 0.379.
- Implied Deadwood→Swisshome factor ≈ 1.4–1.6 (by Mapleton flow class: ~1.75 below 1,500 cfs, ~1.47 at 1,500–5,000, ~1.21 above 5,000), against 1.28 from area.
- Swisshome carries more of Mapleton's flow than area predicts, mostly at low and mid flows. Possible causes: a wet intervening tributary, Swisshome's new provisional rating, Mapleton rating change since the 1980s. Mapleton Aug–Sep median flows are lower now (76–86 cfs in 2025–26, against 89–247 in 1968–89).
- Result: the virtual and observed fits differ by about 15–20%.

## Caveats

- **Mapleton rating changes over time** (Pat's caveat). The cfs in 1967–89 and 2024 on come from different ratings. Recent data is provisional.
- The **feet axis on the extended chart** uses today's rating. For 1967–89 days it shows the stage that flow would reach now, not the stage observed then.
- Swisshome has only about 2 years of record and a young rating.

## Current Mapleton rating

- Source: NWRFC https://www.nwrfc.noaa.gov/river/station/ratplot/ratplot.cgi?MPLO3 (USGS-provided, preliminary). 2.66–33.00 ft at 0.01 ft steps, 25.75–63,800 cfs.
- Matches USGS rating 19.0 (STGQ, log expansion, offset 2.1, "similar to Rt 17.0"), shifted 2026-11-09. Check: 6.30 ft → 2,229 cfs on the table, against a live reading of 6.30 ft / 2,230 cfs.
- USGS file linked from the NWRFC page: https://api.waterdata.usgs.gov/stac-files/ratings/USGS.14307620.exsa.rdb
- NWRFC stages: flood 18.00 ft; action and bankfull 15.00 ft.
- Note: the old `waterdata.usgs.gov/nwisweb/get_ratings` URL returned 403 to scripted requests.

## Files here

- `scripts/fetch_gauges.py OUT.json`: last 30 days of 15-min data (Swisshome cfs, Mapleton cfs + ft) → `data/gauges.json`.
- `scripts/build_extended.py OUT.json`: daily Deadwood (scaled), Swisshome and Mapleton → `data/extended.json`.
- `scripts/build_rating.py OUT.json`: parses the NWRFC table → `data/rating.json`.
- `scripts/ratio.py`: the share-of-Mapleton diagnostic. It expects USGS daily JSON in `dv/<site>.json` (from `https://waterservices.usgs.gov/nwis/dv/?format=json&sites=<site>&parameterCd=00060&statCd=00003&startDT=1967-10-01&siteStatus=all`).
- `data/*.json`: the snapshots uploaded to the dashboard, as `{rows, meta}`; `meta` holds the script text.
- `scripts/make_pngs.py <project_dir>`: redraws all four PNGs below from `data/*.json` (matplotlib, 1800 px wide).
- `recent_30day.png`: the 30-day chart (Lake Creek cfs against Mapleton cfs on the left and ft on the right).
- `extended_record.png`: the extended log-log chart with fits, the feet axis from the current rating, and flood stage.
- `extended_record_above_1500cfs.png` (added 2026-12-14; not kept in the repo, the script draws it): the same chart, drawing only days with Mapleton above 1,500 cfs (2,993 virtual + 239 observed). The fits are still the all-days fits.
- `extended_record_11.5-12.5ft_linear.png` (added 2026-12-14; not kept in the repo, the script draws it): linear axes, only days with a Mapleton daily mean of 9,630–11,301 cfs, which is 11.5–12.5 ft on today's rating (93 virtual + 4 observed days). It shows the all-days fits, a local in-band fit of Lake Creek on Mapleton, and the in-band Lake Creek median (MAD) per record.

### Siuslaw 11.5–12.5 ft in Lake Creek cfs (2026-12-14)

Reproduce: `python3 -I scripts/make_pngs.py .` (the numbers are printed on `extended_record_11.5-12.5ft_linear.png`).

| Days in band | n | Lake Creek median (MAD) | Range |
|---|---|---|---|
| Virtual 1967–89 | 93 | 4,460 (231) | 3,281–5,344 |
| Observed 2024 on | 4 | 3,950 (175) | 3,690–4,330 |
| Pooled | 97 | 4,447 (231) | 3,281–5,344 |

- The local in-band fit (OLS of Lake Creek on Mapleton, pooled) gives 4,245 cfs at 11.5 ft and 4,648 at 12.5 ft. The days were picked by their Mapleton flow, so Lake Creek is regressed on Mapleton and not the other way round.
- The pooled all-days power law, inverted, gives 4,472–5,289 over the band (4,874 at 12.0 ft), about 9% above the local fit. That matches the finding above: the global law reads high at high flows.
- Only 4 observed days fall in the band, and they sit low (Lake Creek's share of Mapleton is 0.37, against 0.43 for the virtual days). That is too few days to separate rating differences from chance.
- These are daily means. The 15-min record (Mapleton gage height since 2007, Swisshome since 2024-09) would give measured stage and many more in-band hours for 2024 on.

Run scripts with `python3 -I scripts/<name>.py data/<out>.json`.

USGS Water Services notes: requests over long 15-min periods get redirected to nwis.waterservices.usgs.gov and can return 503. Fetch month by month instead.

## Refreshing the dashboard

The dashboard data are attached files, not live; the page can't fetch USGS and there is no USGS connector. To refresh, rerun the scripts and upload the new JSON to replace the matching source in the dashboard (Sources panel, or ask Claude). Dataset ids in the dashboard: `gauges`, `extended`, `rating`. Calculations: `latest`, `fits`.

## Reach flow limits: Siuslaw → Lake Creek (2026-12-13)

Reproduce: `python3 -I scripts/thresholds.py data/extended.json`.

Pat's Siuslaw-gauge limits: Fish Creek → Deadwood (reach 336) 2,000–8,000; Deadwood → Siuslaw (reach 192) 1,900–20,000; below Triangle Lake (reach 189) none.
The dataset's values at the time were 336: 600–1,200, 192: 1,600–31,000, 189: 1,600–10,000. None matched; 192 and 189 are on the Siuslaw scale.

Lake Creek cfs at each Siuslaw threshold (daily means):

| Siuslaw cfs | Pooled power law (inverted) | Pooled, local | Observed 2024 on, local | Virtual 1967–89, local |
|---|---|---|---|---|
| 1,900 | 814 | 815–830 | 1,010–1,030 | 806–816 |
| 2,000 | 859 | 861–877 | 1,053–1,066 | 854–862 |
| 8,000 | 3,669 | 3,454–3,504 | 3,350–3,462 (n = 8–37) | 3,467–3,507 |
| 20,000 | 9,582 | 7,824–8,278 | 8,080–8,291 (n = 1–7) | 7,767–8,287 |

"Local" spans the ±10% band median and the local log-log fits in windows ×/÷1.25 and ×/÷1.5. Day-to-day scatter (MAD) is 6–15% of the value.

Findings:
- **The global power law is the wrong shape at high flows.** The Lake Creek share of Mapleton falls from about 0.44 at 3,000–8,000 cfs to 0.40 at 16,000–32,000, in both records. The power law fits mostly low-flow days, so it reads about 20% high at Siuslaw 20,000 (9,600 vs about 8,000) and about 5% high at 8,000.
- **At high flows the two records agree** (share about 0.40–0.44 above 4,000 cfs). **At low flows they don't**: the observed share is 0.50–0.58 and the virtual one is 0.40–0.42, so the Siuslaw 1,900–2,000 limits come out about 20–25% apart (about 1,000–1,050 vs 800–850).
- Recommended values (nearest 50): 336 = 1,050–3,450; 192 = 1,000–8,000. The low ends come from the observed record, which is the gauge the site shows, under the current Mapleton rating. The high ends come from the pooled local estimates, since both records agree there and the observed record is thin. Using only the pooled power law instead gives 850–3,650 and 800–9,600.
- Applied in kayak_data #95 (963994f, 2026-12-13): 336 = 1,050–3,450 and 192 = 1,000–8,000 in Swisshome cfs. Reach 189's range was cleared (`no_flow_range` = 1).
