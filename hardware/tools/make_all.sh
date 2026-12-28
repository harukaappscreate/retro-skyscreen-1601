#!/bin/bash
# Makes everything in hardware/ again: library, schematic, the three boards, factory files, checks.  bash make_all.sh   (KiCad 7 with Python, ezdxf, shapely; about two minutes)
# The wires of the lamp board and of the power arm are kept (routes/, from run_route.sh). ROUTE=1 looks for new ones
set -e -o pipefail; cd "$(dirname "$0")"; mkdir -p ../checks; rm -f ../*.kicad_sch
python3 make_lib.py; python3 place.py; bash run_sch.sh
[ -n "$ROUTE" ] && bash run_route.sh driver lamp stand
for b in lamp skin stand; do python3 make_pcb.py $b | tail -1; done
python3 fill.py; python3 stackup.py; python3 slim.py
python3 check_boards.py > ../checks/boards.txt; tail -1 ../checks/boards.txt
python3 fab.py
