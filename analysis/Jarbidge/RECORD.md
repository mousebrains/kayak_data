# Jarbidge River (ID/NV): which gauge, and what flow range

Work done 2026-12-28. Question (Pat): reach 127 (Forks to Bruneau, AW 561) showed AW's 700–2,500 cfs against the Jarbidge gauge, but AW reads that range on the Bruneau gauge. Which gauge suits the run, and what should the range be?

## Decisions

| Reach | Gauge | Range before | Range now | Who / why |
|---|---|---|---|---|
| 127 Forks to Bruneau | 153 | 700–2,500 | **70–400** | Pat. The old range was in Bruneau cfs |
| 157 East Fork (AW 4140) | **269** (was 153) | 100–1,000 | **165–1,000** | Pat. Moved to its own Idaho Power gauge later the same day; see "The East Fork on its own gauge" |
| 158 West Fork (AW 4142) | 153 | 200–1,000 | unchanged | Pat confirmed AW's range, on this gauge |

Gauge 153 is USGS 13162225, Jarbidge below Jarbidge, NV (30.6 sq mi, on the West Fork). Gauge 9 is USGS 13168500, Bruneau near Hot Spring (2,686 sq mi).

AW's ranges come from the `correlations` data embedded in each reach page, read 2026-12-28: 561 is 700–2,500 on 13168500; 4140 is 100–1,000 and 4142 is 200–1,000, both on 13162225.

## Results

All numbers are in `data/results.json`. Daily means, 1998-04-22 to 2026-12, 10,374 shared days.

**The old range could not work.** The highest daily mean at 13162225 is 633 cfs, so reach 127 was never in range on a daily mean. USGS annual peaks passed 700 cfs in three years (1999, 2005, 2006).

**The Jarbidge gauge tracks the run better.** USGS has hand-measured the Jarbidge above its mouth (13162670), at the take-out. For the 17 March–June visits (16 dates, 2014–2019), a log-log fit to each gauge, tested with each date held out:

| | Jarbidge gauge | Bruneau gauge |
|---|---|---|
| Median error | 12% | 62% |
| Closer to the measured flow | 16 of 17 | 1 of 17 |

The Bruneau fails mostly in early spring, when other tributaries supply it: on 2019-04-04 it read 847 cfs with 159 measured on the Jarbidge; on 2014-05-28 it read 835 with 612 and 679 measured.

**Converting Bruneau readings** (April 15 – June 30, days with the Bruneau within 15% of the value; interval from resampling whole years):

| Bruneau (cfs) | Jarbidge gauge median [95%] | Years |
|---|---|---|
| 500 | 70 [58–83] | 23 |
| 700 | 96 [86–107] | 26 |
| 1,000 | 138 [124–152] | 26 |
| 1,500 | 170 [151–198] | 16 |
| 2,500 | 256 [182–304] | 9 |
| 4,000 | 311 [284–429] | 3 |

So 70–400 is close to the Whitewater Guidebook's 500–4,000 on the Bruneau. The gauge is in 70–400 about 50 days a year and above 400 about 1.

Flow at the mouth ≈ 8.15 × (Jarbidge gauge)^0.824, from the 14 visits with at least 100 cfs there.

**The forks.** USGS gauged the East Fork (13162500) until 1971, with no overlap with 13162225. (Idaho Power has run a gauge there since 2006; the next section uses it and replaces this estimate.) Matching days by Bruneau flow, the East Fork carries about 1.7 times the Jarbidge gauge (95% intervals about 1.1–2.6). The 100 cfs minimum is then about 170 cfs in the East Fork. The 1,000 cfs maximum is never reached: the gauge's highest daily mean is 633. One dated West Fork trip (AW, early June 2019, Bruneau "around 4000") was at roughly 280–315 cfs on this gauge.

## The East Fork on its own gauge

Added 2026-12-28. Idaho Power publishes 15-minute flow for "E Fk Jarbidge Riv nr Three Creek", under the old USGS number 13162500, about 130 m from the take-out of reach 157. Numbers are in `data/east_fork.json`: daily means, 2006-03-30 to 2026-12-27, 7,428 days shared with 13162225.

| Jarbidge gauge (cfs, Apr–Jul) | East Fork median [95%] | Years |
|---|---|---|
| 70 | 141 [130–153] | 20 |
| 100 | 183 [172–199] | 20 |
| 200 | 336 [318–369] | 18 |
| 400 | 644 [578–730] | 6 |

When the Jarbidge gauge reads 100 or more, the East Fork carries about 1.8 times as much (middle 80% of days 1.4–2.5).

Pat set 165–1,000. The minimum is also Kayak Idaho's for this run (165–250); AW's 100 on the Jarbidge gauge converts to 183. The maximum is AW's number, now read on the East Fork, and is close to no limit: only two days since 2006 were above it (19–20 May 2006). The East Fork is in 165–1,000 about 46 days a year; the old range on the Jarbidge gauge gave 37.

## Limits

- The top of the 70–400 range is much less certain than the bottom: few high-water days, and the highest hand measurement was 1,090 cfs.
- No measurements at the reach 127 put-in, or of the West Fork below 13162225 during a boating season.
- The hand measurements are compared with same-day mean flow. Recent USGS values are provisional.
- The Bruneau gauge remains the right one for the Bruneau canyon (reach 6).

## Reproduce

```bash
python3 analysis/Jarbidge/scripts/compare_gauges.py --cache /tmp/jarbidge
```

Standard library only; downloads four USGS files.

```bash
python3 analysis/Jarbidge/scripts/compare_east_fork.py --cache /tmp/jarbidge
```

Standard library only; downloads one Idaho Power and one USGS file. Related USGS work on flow at the mouth: SIR 2014-5143.
