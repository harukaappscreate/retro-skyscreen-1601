#!/bin/zsh
# ERC and DRC with KiCad 10 (macOS). The reports go to checks/
KICAD=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
cd "$(dirname "$0")" || exit 1
N=retro-skyscreen-1601
mkdir -p checks
$KICAD version
echo "== ERC"; $KICAD sch erc --format report --units mm --severity-all -o checks/ERC.rpt $N.kicad_sch 2>&1 | grep -v Fontconfig
for B in $N $N-skin $N-stand; do
  echo "== DRC $B"; $KICAD pcb drc --format report --units mm --severity-all --refill-zones -o checks/DRC-$B.rpt $B.kicad_pcb
done
echo "== done"
