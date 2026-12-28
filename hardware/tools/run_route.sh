#!/bin/bash
# The router for everything that fixed.py does not draw.  bash run_route.sh [driver lamp stand]     Result: routes/<board>.txt and .json     SEEDS="1 2 3" for more tries
set -e; cd "$(dirname "$0")"; X=${TMPDIR:-/tmp}/route_sky; [ $X -nt route.cpp ] || g++ -O3 -march=native -o $X route.cpp; [ ${X}5 -nt route.cpp ] || g++ -O3 -march=native -DGRID=.05 -DVR=.21 -o ${X}5 route.cpp; [ ${X}L -nt route.cpp ] || g++ -O3 -march=native -DGRID=.05 -o ${X}L route.cpp; mkdir -p routes
for b in ${@:-driver lamp stand}; do
  [ $b = driver ] && { E=${X}5; rm -f routes/driver.*; } || E=$X; python3 route_prep.py $b; G=$(python3 -c "import json;print(json.load(open('/tmp/route_$b.json'))['gnd'])"); B=999999
  for s in ${SEEDS:-1 2 3}; do [ $b = driver ] && G=-1; R=$($E /tmp/route_$b.in /tmp/sky_$b$s.txt ${IT:-60} $s $G 2>&1 | tee /tmp/sky_$b$s.log | grep -E "NOT|conflict net|end" | tr '\n' ' '); echo "$b $s $R"
    if [[ "$R" == *"end conflict 0"* && "$R" != *NOT* ]]; then L=$(echo "$R" | sed 's/.*len \([0-9]*\).*/\1/'); if [ $L -lt $B ]; then B=$L; cp /tmp/sky_$b$s.txt routes/$b.txt; cp /tmp/route_$b.json routes/$b.json; fi; fi; done; echo "$b best $B"; [ $B -lt 999999 ]
done
