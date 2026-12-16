import argparse, sys
from kayak.cli.trace_reach import trace
p, t, out, osm = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1"
trace(argparse.Namespace(putin=p, takeout=t, name="Bull Run", huc4=None, output=out, csv_only=False,
                         osm=osm, osm_source="Trace-cache/OSM/named_waterways.gpkg"))
