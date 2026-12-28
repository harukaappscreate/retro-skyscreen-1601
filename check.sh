#!/bin/bash
# Repeats the checks. What is not installed is skipped.   bash check.sh   (about 3 minutes)
cd "$(dirname "$0")" || exit 1; T=$(mktemp -d); BAD=0; export PYTHONWARNINGS=ignore PYTHONDONTWRITEBYTECODE=1
run(){ n=$1; want=$2; shift 2; if ( "$@" ) > "$T/log" 2>&1 && grep -q -- "$want" "$T/log"; then echo "OK    $n: $(grep -- "$want" "$T/log" | tail -1 | cut -c1-170)"; else echo "NG    $n"; tail -5 "$T/log"; BAD=1; fi; }
has(){ for m in "$@"; do python3 -c "import $m" 2>/dev/null || return 1; done; }
build(){ cp -r firmware data "$T/" && bash "$T/firmware/build.sh" && for f in retro-skyscreen-1601 retro-skyscreen-1601-game; do cmp "$T/firmware/dist/$f.bin" "firmware/dist/$f.bin" || return 1; done; mkdir -p firmware/build; cp "$T/firmware/build/"*.elf firmware/build/; echo "built again: identical"; }
language(){ python3 - <<'P'
import os,re,sys
bad=[]; ok={'web/src/text.js','docs/index.html','check.sh'}; n=0
for r,ds,f in os.walk('.'):
    ds[:]=[x for x in ds if x not in('.git','node_modules','__pycache__','build')]
    for x in f:
        p=os.path.join(r,x)[2:]
        if p in ok or not x.endswith(('.md','.txt','.py','.c','.h','.ld','.cpp','.sh','.js','.mjs','.json','.csv','.svg','.rpt','.html','.kicad_sch','.kicad_pcb','.kicad_pro','.kicad_mod','.kicad_sym','.net')): continue
        n+=1; s=open(p,encoding='utf-8',errors='replace').read()
        if re.search('[\u3040-\u30ff\u4e00-\u9fff]',s): bad.append(p)
print(n,'text files, with Japanese in them:',bad); sys.exit(bool(bad))
P
}
links(){ python3 - <<'P'
import re,os,sys,glob
miss=[]
for f in ['README.md','THIRD_PARTY_NOTICES.md']+glob.glob('*/README.md')+glob.glob('docs/*.md'):
    for p in re.findall(r'\]\(([^)#:]+)(?:#[^)]*)?\)',open(f,encoding='utf-8').read()):
        if not os.path.exists(os.path.join(os.path.dirname(f),p)): miss.append((f,p))
print('links in the guides that lead nowhere:',miss); sys.exit(bool(miss))
P
}
if has numpy scipy shapely ezdxf && command -v node > /dev/null; then run "data made again" "ALL OK" bash plan/make_data.sh; run "pictures on the ceiling" "largest difference 0.0000 mm" python3 plan/calc/sky.py; else echo "SKIP  the plan (Python with numpy, scipy, shapely, ezdxf; Node)"; fi
if has pcbnew ezdxf shapely; then run "finished boards" "ALL OK" bash -c "cd hardware/tools && python3 check_boards.py"; else echo "SKIP  boards (KiCad 7 with Python, ezdxf, shapely)"; fi
command -v node > /dev/null && run "720 games" "games all right" node plan/tools/test_core.mjs
if command -v gcc > /dev/null && command -v node > /dev/null; then run "chip and page, same rules" "ALL THE SAME" bash firmware/test/compare.sh; else echo "SKIP  rules (gcc, Node)"; fi
if command -v arm-none-eabi-gcc > /dev/null; then run firmware identical build; if has unicorn; then run emulator "ALL OK" python3 firmware/test/run_emulator.py; else echo "SKIP  emulator (unicorn)"; fi; else echo "SKIP  firmware (arm-none-eabi-gcc)"; fi
run language "in them: \[\]" language
run links "nowhere: \[\]" links
rm -rf "$T"; [ $BAD = 0 ] && echo "ALL OK" || { echo "SOMETHING IS WRONG"; exit 1; }
