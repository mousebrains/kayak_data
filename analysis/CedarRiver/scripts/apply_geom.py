"""Apply a traced geom to one reach in a scratch DB: geom, length (1 dp), arc-length midpoint.

usage (engine repo root): PYTHONPATH=src /opt/homebrew/bin/python3 apply_geom.py <db> <reach_id> <geom.sql.txt>"""
import sqlite3, sys, importlib.util
db, rid, geom_file = sys.argv[1], int(sys.argv[2]), sys.argv[3]
spec = importlib.util.spec_from_file_location("rm", "docs/one-offs/recompute_midpoints.py")
rm = importlib.util.module_from_spec(spec); spec.loader.exec_module(rm)
from kayak.utils.simplify import parse_geom
from kayak.tracing.trace import total_distance
geom = open(geom_file).read().strip()
coords = parse_geom(geom)
miles = total_distance([(lat, lon) for lon, lat in coords])
mid = rm.arc_length_midpoint(coords)
con = sqlite3.connect(db)
con.execute("update reach set geom=?, length=?, latitude=?, longitude=? where id=?",
            (geom, round(miles, 1), round(mid[1], 6), round(mid[0], 6), rid))
con.commit()
print(con.execute("select id, length, latitude, longitude, latitude_start, longitude_start, latitude_end, longitude_end from reach where id=?", (rid,)).fetchone(), "trace mi", round(miles, 3))
