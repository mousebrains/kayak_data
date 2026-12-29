# West Fork Bruneau (NV/ID): which gauge, and what flow range

Work done 2026-12-28. Question (Pat): reach 145 (`h=2l`, AW 535) showed AW's 450–2,500 cfs against the Rowland gauge at its put-in. Is that range really for the Bruneau near Hot Spring, which gauge suits the run, and what about reach 159 (`h=2z`, AW 4139)?

## Decisions

| Reach | Gauge | Range before | Range now | Who / why |
|---|---|---|---|---|
| 145 Below Rowland to Indian Hot Springs | 152 (kept) | 450–2,500 | **150–650** | Pat. The old range was in Hot Spring cfs |
| 159 Rowland to Black Rock | 152 (kept) | 800–1,500 | **200–650** | Pat. AW lists the old range at Rowland, but the gauge almost never reaches it |

Gauge 152 is USGS 13161500, Bruneau at Rowland, NV (382 sq mi). Gauge 9 is USGS 13168500, Bruneau near Hot Spring (2,686 sq mi).

AW's ranges come from the `correlations` data embedded in each reach page, read 2026-12-28: 535 is 450–2,500 on 13168500; 4139 is 800–1,500 on 13161500.

## Results

All numbers are in `data/results.json`.

**Hot Spring to Rowland** (daily means, March–June, 1914 and 1967–2026, days with Hot Spring within 15% of the value; interval from resampling whole years):

| Hot Spring (cfs) | Rowland median [95%] | Mar–Apr | May–Jun | Years |
|---|---|---|---|---|
| 450 | 118 [107–135] | 156 | 86 | 59 |
| 800 | 217 [193–239] | 315 | 170 | 56 |
| 1,000 | 274 [252–303] | 394 | 233 | 57 |
| 1,500 | 443 [411–462] | 607 | 377 | 42 |
| 2,500 | 650 [561–729] | 968 | 619 | 23 |

**Rowland tracks the run better.** USGS has hand-measured the Bruneau just above the Jarbidge (13162050), at the take-out. For the 17 March–June visits (7 years, 2012–2026), a log-log fit to each gauge, tested with each visit's whole year held out:

| Median error | Rowland | Hot Spring |
|---|---|---|
| All 17 visits | 21% | 36% |
| The 13 visits at 80 cfs or more | 10% | 33% |

At 80 cfs or more the take-out was typically 8 cfs above Rowland. When Hot Spring reads 450–2,500, Rowland is below 200 on 36% of days.

**What makes up Hot Spring.** On 11 spring days when USGS measured both forks at their confluence, the West Fork Bruneau was 23% of the next day's Hot Spring flow, the Jarbidge 60%, and everything else 16% (8–36%), mainly Sheep Creek and the East Fork Bruneau. Hot Spring is about 2.5 times the plain sum of the Rowland and Jarbidge (13162225) gauges, because the Jarbidge gauge covers only 30.6 sq mi. A fit gives 1.78 × Rowland + 3.0 × Jarbidge + 38, median error 13% on years left out of the fit.

**Days in range at Rowland** (60 years):

| Range | Days per year | Years with none |
|---|---|---|
| 450–2,500 (old 145) | 20 | 21 |
| 800–1,500 (old 159) | 3 | 42 |
| 150–650 | 61 | 2 |
| 200–650 | 48 | 7 |

**Other flow advice.** AW's text for 535 calls 220–250 cfs at Rowland "ample". BLM's boating guide says the West Fork is runnable by kayak at "around 300 cfs and above on the Rowland USGS gauge". It gives no maximum there.

Kayak Idaho (read 2026-12-28) lists "West Fork, Lower" at 900–1,500 and doesn't name the gauge. It showed 0 cfs while the Bruneau showed 65, so it isn't reading Hot Spring, and Rowland was reporting no flow that day. Taken as Rowland cfs, 900–1,500 occurs about 2 days a year and never in 47 of 60 years. Taken as Hot Spring cfs it converts to about 250–440 at Rowland, close to AW's 800–1,500 converted the same way.

## Limits

- 13162050 has spot measurements only, no continuous record. Four of its spring visits were above 300 cfs; the highest was 720.
- The minimums are judgment, between AW's converted 118 and BLM's 300.
- AW's 800–1,500 for 4139 and Kayak Idaho's 900–1,500 may both be Hot Spring cfs carried over to the Rowland gauge, but neither page says so. If they really are Rowland cfs, the 650 maximum is too low.
- Recent USGS values are provisional.

## Reproduce

```bash
python3 analysis/WFBruneau/scripts/compare_gauges.py --cache /tmp/wfbruneau
```

Standard library only; downloads seven USGS files.
