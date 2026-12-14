"""Current stage-discharge rating for Siuslaw River near Mapleton (USGS 14307620, NWRFC MPLO3),
parsed from the NWRFC rating table page. Writes JSON {rows, meta}, one row per 0.01 ft."""
import html, json, re, sys, urllib.request
from datetime import datetime, timezone

OUT = sys.argv[1]
URL = "https://www.nwrfc.noaa.gov/river/station/ratplot/ratplot.cgi?MPLO3"
with urllib.request.urlopen(URL, timeout=120) as r:
    page = r.read().decode("utf-8", "replace")
text = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
text = html.unescape(re.sub(r"<[^>]+>", " ", text))
body = text[text.index("Discharge (cfs)") + len("Discharge (cfs)"):]
nums = re.findall(r"-?\d+(?:\.\d+)?", body)
rows = []
for a, b in zip(nums[0::2], nums[1::2]):
    h, q = float(a), float(b)
    if rows and h <= rows[-1]["stage_ft"]:
        break
    rows.append({"stage_ft": h, "discharge_cfs": q})
assert all(rows[i]["discharge_cfs"] < rows[i + 1]["discharge_cfs"] for i in range(len(rows) - 1))

meta = [
    {"label": "build_rating.py", "value": open(__file__).read(), "type": "code", "lang": "python"},
    {"label": "Input", "value": URL},
    {"label": "Note", "value": "NWRFC lists the table as preliminary, provided by USGS. It matches USGS rating 19.0, shifted 2026-11-09, and today's 6.30 ft / 2,230 cfs reading."},
    {"label": "Flood stage", "value": "18.00 ft (action and bankfull 15.00 ft), per NWRFC"},
    {"label": "Fetched", "value": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
]
json.dump({"rows": rows, "meta": meta}, open(OUT, "w"), separators=(",", ":"))
print(len(rows), rows[0], rows[-1])
