"""independent check of data/matrix_route.csv: distances between different nets, every net in one piece"""
import csv,sys,math
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
f=sys.argv[1] if len(sys.argv)>1 else 'data/matrix_route.csv'; L={'F.Cu':{},'B.Cu':{}}; vias={}; ports=set()
for r in csv.DictReader(open(f)):
    n=r['net']; x0,y0,x1,y1=(float(r[k]) for k in('x0','y0','x1','y1'))
    if r['what']=='pad': a,b=(float(z)/2 for z in r['width_or_pad'].split(' x ')); g=Polygon([(x0+s*a*x1-t*b*y1,y0+s*a*y1+t*b*x1) for s,t in((1,1),(-1,1),(-1,-1),(1,-1))]); L['F.Cu'].setdefault(n,[]).append(g); continue
    w=float(r['width_or_pad'])
    if r['what']=='via':
        g=Point(x0,y0).buffer(w/2,32); vias.setdefault(n,[]).append(g); [L[l].setdefault(n,[]).append(g) for l in L]
    else:
        g=(LineString([(x0,y0),(x1,y1)]) if (x0,y0)!=(x1,y1) else Point(x0,y0)).buffer(w/2,16); L[r['layer']].setdefault(n,[]).append(g)
        if n!='A' and min(x0,x1)<-8.9: ports.add(n)
U={l:{n:unary_union(g) for n,g in d.items()} for l,d in L.items()}; m=(9,)
for l,d in U.items():
    k=list(d); 
    for i in range(len(k)):
        for j in range(i): m=min(m,(d[k[i]].distance(d[k[j]]),l,k[i],k[j]))
split=[]
for n in set(U['F.Cu'])|set(U['B.Cu']):
    P=[(l,p) for l in U if n in U[l] for p in(U[l][n].geoms if hasattr(U[l][n],'geoms') else [U[l][n]])]; par=list(range(len(P))); 
    def fd(a): 
        while par[a]!=a: a=par[a]
        return a
    for v in vias.get(n,[]):
        t=[i for i,(l,p) in enumerate(P) if p.intersects(v)]; [par.__setitem__(fd(i),fd(t[0])) for i in t]
    if len({fd(i) for i in range(len(P))})>1: split.append(n)
xs=[g.bounds for d in U.values() for g in d.values()]; print('matrix wiring: nets',len(set(U['F.Cu'])|set(U['B.Cu'])),'| closest two different nets %.3f mm (%s %s %s)'%m,'| in more than one piece',split,'| cathodes that reach the left edge',len(ports),'| across the face %.2f to %.2f'%(min(b[1] for b in xs),max(b[3] for b in xs))); sys.exit(bool(split or m[0]<.115 or len(ports)<25))
