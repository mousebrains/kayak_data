"""Apply the new reach-7 trace to a scratch DB: geom, put-in, length, arc-length midpoint."""
import sqlite3, sys, importlib.util
db, geom_file = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("rm", "docs/one-offs/recompute_midpoints.py")
rm = importlib.util.module_from_spec(spec); spec.loader.exec_module(rm)
from kayak.utils.simplify import parse_geom
from kayak.tracing.trace import total_distance
con = sqlite3.connect(db)
old = con.execute("select geom, latitude, longitude from reach where id=7").fetchone()
mid_old = rm.arc_length_midpoint(parse_geom(old[0]))
print("null test: stored midpoint", old[1], old[2], "recomputed", round(mid_old[1], 6), round(mid_old[0], 6))
geom = open(geom_file).read().strip()
coords = parse_geom(geom)
miles = total_distance([(lat, lon) for lon, lat in coords])
mid = rm.arc_length_midpoint(coords)
print("new length mi", round(miles, 3), "midpoint", round(mid[1], 6), round(mid[0], 6))
con.execute("""update reach set geom=?, latitude_start=45.427539, longitude_start=-122.231842,
               length=?, latitude=?, longitude=?, updated_at=CURRENT_TIMESTAMP where id=7""",
            (geom, round(miles, 1), round(mid[1], 6), round(mid[0], 6)))
con.commit()
print(con.execute("select length, latitude, longitude, latitude_start, longitude_start, updated_at from reach where id=7").fetchone())
