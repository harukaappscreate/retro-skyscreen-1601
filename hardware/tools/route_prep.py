# Writes the job for the router (route.cpp): what is in the way, all pads, and which pads belong together. GND is a copper area on both sides: each GND pad only needs a hole nearby.
# The router works in a window on the sheet, y down. Its layers: 0 = front, 1 = not used, 2 = back.   python3 route_prep.py lamp|stand
import json, math, sys
import place as q, design as d, fixed as fx
from collections import defaultdict
from shapely.geometry import box, Point, LineString, Polygon
DRV=sys.argv[1]=='driver'; BD='lamp' if DRV else sys.argv[1]; NAME=sys.argv[1]; G=q.BOARD[BD]; X0,Y0,X1,Y1=G.bounds; X0-=.2; Y0-=.2; X1+=.2; Y1+=.2
if DRV: x0,y0=q.S(BD,-20.0,4.25); x1,y1=q.S(BD,-10.4,-4.55); X0,Y0,X1,Y1=x0,y0,x1,y1              # one LED driver and the ends of its 25 wires, on a fine grid
WIN=box(X0,Y0,X1,Y1); BW,BH=X1-X0,Y1-Y0; L=lambda x,y:(x-X0,y-Y0); B=lambda x,y:L(*q.S(BD,x,y)); PLANE={'GND','GND_ST'}
CL={'VBUS_ST':3,'VOUT_ST':3,'GND':2,'GND_ST':2,'3V3':2,'5V':2,'USB_DP':1,'USB_DM':1}
M3={1:1,2:4,3:7}; ML={0:1,1:4}; PARTS=[p for p in d.PARTS if p['board']==BD and (not DRV or p['ref']=='U1')]
names=sorted({n for p in d.PARTS if p['board']==BD for n in p['pins'].values() if n})+['~']; nid={n:i for i,n in enumerate(names)}; K=[]
def obj(kind,a,b,c,e,r,mask,tr,vi,clr,net=-1):
    if DRV and (max(a,c if kind!=1 else a)+r<-1 or min(a,c if kind!=1 else a)-r>BW+1 or min(b,e if kind!=1 else b)-r>BH+1): return
    K.append((kind,a,b,c,e,r,mask,int(tr),int(vi),clr,net))
def line(p,w,mask=7,clr=.15,net=-1,tr=1,vi=1):
    for a,b in zip(p,p[1:]): obj(2,*a,*b,w/2,mask,tr,vi,clr,net)
def fill(z,put,small):
    def f(x0,y0,x1,y1):
        b=box(x0,y0,x1,y1)
        if not z.intersects(b): return
        if z.contains(b) or max(x1-x0,y1-y0)<small: put(x0-X0,y0-Y0,x1-X0,y1-Y0); return
        xm,ym=(x0+x1)/2,(y0+y1)/2; [f(*c) for c in((x0,y0,xm,ym),(xm,y0,x1,ym),(x0,ym,xm,y1),(xm,ym,x1,y1))]
    if not z.is_empty: f(*z.bounds)
fill(WIN.difference(G).buffer(-.05),lambda *r:obj(0,*r,0,7,1,1,0.),.6)
for r in [G.exterior,*G.interiors]: line([L(*c) for c in r.simplify(.01).coords],0,7,.3)
if BD=='lamp':
    for f in q.FOLD: x0,y0,x1,y1=q.sheet(BD,f).bounds; obj(0,x0-X0,y0-Y0-.3,x1-X0,y1-Y0+.3,0,7,0,1,0.)                     # no holes where it is bent
    for f in q.FACE: x0,y0,x1,y1=q.sheet(BD,box(-72.74-2.1,f.bounds[1],-72.74+2.1,f.bounds[3])).bounds; obj(0,x0-X0,y0-Y0,x1-X0,y1-Y0,0,7,0,1,0.); obj(0,BW-(x1-X0),y0-Y0,BW-(x0-X0),y1-Y0,0,7,0,1,0.)      # nor in the gold fingers
    for y in d.FY: x0,y0,x1,y1=q.sheet(BD,box(-6.5,y-3.2,4.9,y+3.2)).bounds; obj(0,x0-X0,y0-Y0,x1-X0,y1-Y0,0,7,1,1,0.)     # among the LEDs: only the wires of fixed.py
    for y in d.FY: x0,y0,x1,y1=q.sheet(BD,box(-9.0,y-3.4,7.6,y+3.4)).bounds; obj(0,x0-X0,y0-Y0,x1-X0,y1-Y0,0,7,0,1,0.)
if BD=='lamp' and not DRV:
    for x,y in q.FID: obj(1,*B(x,y),0,0,.5,7,1,1,.52)                           # the marks for the machine
if DRV:
    for y0,y1,m,c in((3.4,5,4,.13),(-5,-3.4,4,.13),(4.34,5,1,0.),(-5,-4.34,1,0.)): x0,yy0,x1,yy1=q.sheet(BD,box(-21,y0,-8,y1)).bounds; obj(0,x0-X0,yy0-Y0,x1-X0,yy1-Y0,0,m,1,1,c)      # on the back the wide 5 V wires run along both edges of the face
if BD=='stand':
    n0,n1=d.GEO['stand']['notch']; w=q.sheet(BD,box(-6,59,6,80)); x0,y0,x1,y1=w.bounds; obj(0,x0-X0,y0-Y0,x1-X0,y1-Y0,0,7,1,1,0.)
for n,x,y,w in fx.VIA[BD]: obj(1,*B(x,y),0,0,w/2,7,1,0,.128,nid[n]); obj(1,*B(x,y),0,0,.1,7,0,1,.25)
for n,l,x0,y0,x1,y1,w in fx.SEG[BD]: line([B(x0,y0),B(x1,y1)],w,ML[l],.125,nid[n])
NAMEOF={}; pads=[]; bynet=defaultdict(list); grp=defaultdict(list); units=[]
def shape(a):
    (x,y),w,h,r=L(a['x'],a['y']),a['w'],a['h'],a['a']%180; md=min(w,h)
    if a['shape']==0 or (a['shape']==2 and abs(w-h)<1e-6): return (1,x,y,0,0,w/2)
    if abs(r-90)<.01: w,h=h,w
    elif min(r,180-r)>.01: k=md/2; e=max(w,h)/2-k; c=math.radians(-r) if a['w']>a['h'] else math.radians(90-r); return (2,x-e*math.cos(c),y-e*math.sin(c),x+e*math.cos(c),y+e*math.sin(c),k)
    if a['shape']==2: k=md/2; return (2,x-(w/2-k),y-(h/2-k),x+(w/2-k),y+(h/2-k),k)
    return (0,x-w/2,y-h/2,x+w/2,y+h/2,0)
def pad(n,mask,sh,cx,cy,md,smd,cl): pads.append((nid[n],mask,*sh,cx,cy,md,smd,cl)); return len(pads)-1
if BD=='lamp':
    for n,(c,l) in ({k:v for k,v in fx.END.items() if isinstance(k,str) and k.startswith('JP_')} if DRV else fx.END).items(): m=n if isinstance(n,str) else n[0]; x,y=B(*c); bynet[m].append(pad(m,ML[l],(1,x,y,0,0,.06 if m!='5V' else .15),x,y,.12 if m!='5V' else .3,0,0 if m!='5V' else 3))
for p in PARTS:
    if p['kind']=='LED': continue                                       # wired by fixed.py
    for a in p['pads']:
        x,y=L(a['x'],a['y']); m=M3[a['mask']]
        if a['t']=='npth': obj(1,x,y,0,0,a['drill'][0]/2,7,1,1,.25); continue
        n=p['pins'].get(a['n']); md=min(a['w'],a['h']); cl=3 if md>=.45 else 2 if md>=.29 else 1; sh=shape(a)
        pads.append((nid[n] if n else -1,m,*sh,x,y,md,int(a['t']=='smd'),cl)); i=len(pads)-1; NAMEOF[i]=(p['ref'],a['n'])
        if min(a['a']%90,90-a['a']%90)>.5: line([L(*z) for z in a['poly'].simplify(.01).exterior.coords],0,m,.155,nid[n] if n else -1)
        if DRV and not str(n).startswith('JP_K') or not DRV and '_K' in str(n): continue
        if not n or (p['ref'],a['n']) in fx.DONE: continue
        if n in PLANE:
            if a['t']=='smd': units.append((nid[n],1,min(cl,2),0,[i],[]))
        else: bynet[n].append(i)
if BD=='lamp' and not DRV:
    for n,j in fx.JOIN.items():
        done={(a+str(b),str(c)) for a,b,c in j['have']}; bynet[n]=[i for i in bynet[n] if NAMEOF.get(i) not in done]
        for m,(l,x0,y0,x1,y1) in enumerate(j['line']):
            (a,b),(c,e)=B(x0,y0),B(x1,y1); i=pad(n,ML[l],(2,a,b,c,e,.07),(a+c)/2,(b+e)/2,.14,0,1); (grp if m==0 else bynet)[n].append(i)
        if n.startswith('V_'): i=next(i for i,v in NAMEOF.items() if v==('D'+str(d.FACES.index(n[2:])+1),'2')); grp[n].append(i)
one=[]
for n in sorted(bynet):
    v=bynet[n]; g=grp.get(n,[])
    if len(v)+bool(g)<2: one.append(n); continue
    xs=[pads[i][8] for i in v]; ys=[pads[i][9] for i in v]; units.append((nid[n],0,CL.get(n,1),max(xs)-min(xs)+max(ys)-min(ys)+5,v,g))
with open(f'/tmp/route_{NAME}.in','w') as f:
    w=lambda *a:print(*a,file=f)
    w(BW,BH,len(names)); w(len(K)); [w(*(round(v,4) if isinstance(v,float) else v for v in k)) for k in K]
    w(len(pads)); [w(*(round(v,4) if isinstance(v,float) else v for v in p)) for p in pads]
    w(len(units)); [w(n,pl,c,round(pr,2),len(v),*v,len(g),*g) for n,pl,c,pr,v,g in units]
    w(0); w(nid['~'],nid['~']); w(0)
json.dump(dict(names=names,x0=X0,y0=Y0,gnd=nid['GND' if BD=='lamp' else 'GND_ST']),open(f'/tmp/route_{NAME}.json','w')); print('window %.1f x %.1f'%(BW,BH),'things',len(K),'pads',len(pads),'jobs',len(units),'with one end only',one)
