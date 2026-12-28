# Fills the copper areas and runs KiCad's design rule check (from Python, KiCad 7).  python3 fill.py [lamp skin stand]      Each board gets a process of its own
import re,sys,subprocess,collections,design as d
K=dict(lamp='',skin='-skin',stand='-stand')
if len(sys.argv)==3 and sys.argv[1]=='one':
    import pcbnew; n=d.NAME+K[sys.argv[2]]; p=f'../{n}.kicad_pcb'; b=pcbnew.LoadBoard(p)
    if len(b.Zones()): pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(p); b=pcbnew.LoadBoard(p)
    r=f'/tmp/drc_{n}.txt'; pcbnew.WriteDRCReport(b,r,pcbnew.EDA_UNITS_MILLIMETRES,True); s=open(r).read(); print(n,dict(collections.Counter(re.findall(r'^\[(\w+)\]',s,re.M))),re.findall(r'\*\* Found.*',s)); sys.exit()
for k in sys.argv[1:] or K: subprocess.run([sys.executable,__file__,'one',k],check=True,timeout=900)
