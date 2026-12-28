#!/bin/bash
# Makes everything in data/ again from the numbers in tools/design.py and the maps in sources/, and compares it with what is there.   bash make_data.sh   (about a minute; Python with numpy, scipy, shapely, ezdxf)
# KEEP=1 puts the new files into data/
set -e -o pipefail; cd "$(dirname "$0")/.."; T=$(mktemp -d); cp data/matrix_route.csv "$T/"
python3 plan/tools/make_globe.py plan/sources "$T" > "$T/log"; tail -1 "$T/log"; python3 plan/tools/parts.py "$T" > "$T/log"; head -1 "$T/log"; python3 plan/tools/route_check.py | tail -1
python3 plan/tools/wiring.py "$T" | tail -1; python3 plan/tools/nest.py "$T" | tail -1; python3 plan/tools/bom.py "$T"; node plan/tools/test_core.mjs "$T/test_vectors.json" | tail -1
BAD=0; for f in "$T"/*; do n=$(basename "$f"); [ "$n" = log ] && continue; case $n in *.dxf) python3 - "$f" "data/$n" <<'P' || { echo "DIFFERENT $n"; BAD=1; }
import sys,ezdxf
r=lambda f:[(e.dxf.layer,[(round(x,4),round(y,4)) for x,y,*_ in e.get_points()]) for e in ezdxf.readfile(f).modelspace().query('LWPOLYLINE')]
sys.exit(r(sys.argv[1])!=r(sys.argv[2]))
P
;; *) cmp -s "$f" "data/$n" || { echo "DIFFERENT $n"; BAD=1; };; esac; done
[ -n "$KEEP" ] && cp "$T"/*.csv "$T"/*.json "$T"/*.dxf "$T"/*.drl data/; rm -rf "$T"; [ $BAD = 0 ] && echo "ALL OK: data/ made again, the same" || { echo "SOMETHING IS DIFFERENT"; exit 1; }
