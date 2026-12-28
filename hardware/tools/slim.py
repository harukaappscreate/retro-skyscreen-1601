# Takes the empty space out of the board files (KiCad writes one corner on each line). The numbers stay as they are.
import re,design as d
for n,w,h in(('',190,80),('-skin',420,230),('-stand',300,180)):
    p=f'../{d.NAME}{n}.kicad_pcb'; s=open(p).read(); a=len(s); s=re.sub(r'\n\s+(?=\(xy )',' ',s); s=re.sub(r'\n {4,}',lambda m:'\n'+' '*4,s); s=re.sub(r' {2,}\(xy ',' (xy ',s); s=s.replace('(paper "A4")',f'(paper "User" {w} {h})',1); open(p,'w').write(s); print('board file %.1f -> %.1f MB'%(a/1e6,len(s)/1e6))
