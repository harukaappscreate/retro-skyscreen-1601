#!/usr/bin/env python3
"""Flat pattern of the skin: outline, land, star holes, touch areas.  Made from make_globe.py of RETRO GLOBE 1601 (MIT, haruka_apps),
but the two flowers now have their middles at the two ends of the bar, not at the poles.
Flat: mm, Y up, seen from OUTSIDE the ball (= F.Cu).  (0,0) = where the +X end of the bar comes out, (pi*R,0) = the -X end.
usage: python3 make_globe.py SOURCE_DIR OUT_DIR [ball diameter]"""
import csv,json,math,sys,os
from datetime import datetime,timezone
import numpy as np
from shapely.geometry import Polygon,MultiPolygon,Point,LineString,box,shape
from shapely.ops import unary_union,nearest_points
from shapely.prepared import prep
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import design as D,time; _t=time.time(); tick=lambda s:print('  %5.1f s'%(time.time()-_t),s,file=sys.stderr)
from design import *
SRC,OUT=sys.argv[1],sys.argv[2]; R=(float(sys.argv[3]) if len(sys.argv)>3 else BALL)/2; XS=math.pi*R
B=np.array([D.T0,D.T1,D.AX])                        # earth -> bar frame: x = top of roll 0 (Japan), y = roll 90 (Spain), z = +X end of the bar
def bar(lon,lat):
    """earth lon, lat -> roll, height above the seam (deg)"""
    p=vec(lat,lon)@B.T; return np.degrees(np.arctan2(p[...,1],p[...,0])),np.degrees(np.arcsin(np.clip(p[...,2],-1,1)))
def flat(lon,lat):
    """bar frame -> flat"""
    s=lat<0; k=math.floor(((lon-PH0+180)%360-180)/STEP+.5); u=math.radians((lon-PH0+180)%360-180-k*STEP); th=math.radians(90-abs(lat)); al,ac=R*th,R*math.sin(th)*u; a=math.radians(k*STEP+PH0)
    x,y=al*math.cos(a)-ac*math.sin(a),al*math.sin(a)+ac*math.cos(a); c,sn=math.cos(-math.radians(PH0)),math.sin(-math.radians(PH0)); x,y=x*c-y*sn,x*sn+y*c      # turn so that the joint petal lies on the X axis
    return (XS-x,y) if s else (x,y)
def unflat(x,y):
    s=x>XS/2; x=XS-x if s else x; r=math.hypot(x,y); a=math.degrees(math.atan2(y,x)); k=math.floor(a/STEP+.5); da=math.radians(a-k*STEP); th=r*math.cos(da)/R
    if th<1e-9: return (0.,-90. if s else 90.)
    u=math.degrees(r*math.sin(da)/(R*math.sin(th))); lat=90-math.degrees(th)
    if lat<-1e-6 or abs(u)>STEP/2+1e-6: return None
    return ((PH0+k*STEP+u+180)%360-180,-lat if s else lat)
LONG=[k for k in range(N) if ((k+1)*STEP-45)%90==0]                 # slits at roll 45, 135, 225, 315: between two touch areas
def petal(k):
    ths=np.radians(np.linspace(CAP,90,76)); L=[];M=[]
    for th in ths:
        r=R*th; w=min(R*math.sin(th)*math.radians(STEP/2),r*math.tan(math.radians(STEP/2))-SLIT/2/math.cos(math.radians(STEP/2))); L.append((r,w)); M.append((r,-w))
    a=math.radians(k*STEP); c,s=math.cos(a),math.sin(a); return Polygon([(x*c-y*s,x*s+y*c) for x,y in [(R*math.radians(CAP)*.6,0)]+M+L[::-1]])
north=unary_union([petal(k) for k in range(N)]+[Point(0,0).buffer(R*math.radians(CAP),128)])
for k in range(N):
    a=math.radians((k+.5)*STEP); r=R*math.radians(CAP_LONG if k in LONG else CAP)+.1
    if k in LONG: north=north.difference(LineString([(r*math.cos(a),r*math.sin(a)),((R*math.radians(CAP)+.5)*math.cos(a),(R*math.radians(CAP)+.5)*math.sin(a))]).buffer(SLIT/2,cap_style=2))
    north=north.difference(Point(r*math.cos(a),r*math.sin(a)).buffer(.25,16))
# hole for the bar with a tongue (6 lines, 0.5 mm apart) that plugs into the lamp board.  It lies on the Japan face, roll 0.
TW,TL=3.5,8.5; t0=-math.radians(PH0); c,s=math.cos(t0),math.sin(t0)
tongue=Polygon([(x*c-y*s,x*s+y*c) for x,y in [(HOLE_BAR/2+.6,-TW/2),(HOLE_BAR/2-TL,-TW/2),(HOLE_BAR/2-TL,TW/2),(HOLE_BAR/2+.6,TW/2)]])
north=north.difference(Point(0,0).buffer(HOLE_BAR/2,64).difference(tongue.buffer(.0)))
mirror=lambda g: Polygon([(XS-x,y) for x,y in g.exterior.coords],[[(XS-x,y) for x,y in h.coords] for h in g.interiors])
south=mirror(north); joint=box(XS/2-.05,-R*math.radians(STEP/2),XS/2+.05,R*math.radians(STEP/2)); outline=unary_union([north,south,joint])
assert outline.geom_type=='Polygon',outline.geom_type
# ---- land
land=[]
for f in json.load(open(f'{SRC}/ne_50m_land.geojson'))['features']: g=shape(f['geometry']); land+=list(g.geoms) if g.geom_type=='MultiPolygon' else [g]
lakes=[shape(f['geometry']) for f in json.load(open(f'{SRC}/ne_50m_lakes.geojson'))['features'] if f['properties'].get('scalerank',9)<=0]
# cut the land on the globe, not in lon/lat: make it from a fine picture of the flat board (0.1 mm) so that poles and seams need no care
landu=unary_union([g.buffer(0) for g in land]).difference(unary_union([g.buffer(0) for g in lakes]))
import shapely
def land_mask(px=.1):
    b=outline.bounds; xs=np.arange(b[0]+px/2,b[2],px); ys=np.arange(b[1]+px/2,b[3],px); X,Y=np.meshgrid(xs,ys); s=X>XS/2; x=np.where(s,XS-X,X); r=np.hypot(x,Y); a=np.degrees(np.arctan2(Y,x)); k=np.floor(a/STEP+.5); da=np.radians(a-k*STEP); th=r*np.cos(da)/R
    with np.errstate(all='ignore'): u=np.degrees(r*np.sin(da)/(R*np.sin(th)))
    ok=(th<=math.pi/2+.004)&(abs(np.nan_to_num(u))<=STEP/2+.05); lo=np.radians(PH0+k*STEP+np.nan_to_num(u)); la=np.where(s,-1,1)*(math.pi/2-th)
    p=np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)@B; lat,lon=latlon(p); m=np.zeros(X.shape,bool); shapely.prepare(landu); m[ok]=shapely.contains_xy(landu,lon[ok],lat[ok]); return m,xs,ys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
tick('outline'); m,xs,ys=land_mask(); tick('land mask'); cs=plt.contour(xs,ys,m.astype(float),[.5]); segs=[q for q in cs.allsegs[0] if len(q)>3]; plt.close()
from scipy.interpolate import RegularGridInterpolator
polys=[q for q in(Polygon(s).buffer(0) for s in segs) if q.area>.02]; look=RegularGridInterpolator((ys,xs),m.astype(float),method='nearest',bounds_error=False,fill_value=0)
def inside(q):                                          # is it land just inside this line?
    g=max(q.geoms,key=lambda p:p.area) if hasattr(q,'geoms') else q; w=g.exterior.interpolate(.5,normalized=True); c=nearest_points(g.buffer(-.12) if not g.buffer(-.12).is_empty else g.representative_point(),w)[0]; return look((c.y,c.x))>.5
isl=[inside(q) for q in polys]; gold=unary_union([q for q,k in zip(polys,isl) if k]).difference(unary_union([q for q,k in zip(polys,isl) if not k]))
gold=gold.buffer(.12).buffer(-.24).buffer(.12).intersection(outline.buffer(-BORDER)).buffer(-.12).buffer(.12).simplify(.04)
gold=MultiPolygon([p for p in(gold.geoms if hasattr(gold,'geoms') else [gold]) if p.area>.35])
tick('gold')
# ---- stars, same rules and same moment as RETRO GLOBE 1601: 2027-01-01 00:00 in Japan
def precess(ra,de,year):
    T=(year-2000)/100; z1=math.radians((2306.2181*T+.30188*T*T)/3600); z=math.radians((2306.2181*T+1.09468*T*T)/3600); t=math.radians((2004.3109*T-.42665*T*T)/3600); a,d=math.radians(ra),math.radians(de)
    A_=math.cos(d)*math.sin(a+z1); B_=math.cos(t)*math.cos(d)*math.cos(a+z1)-math.sin(t)*math.sin(d); C_=math.sin(t)*math.cos(d)*math.cos(a+z1)+math.cos(t)*math.sin(d); return math.degrees(math.atan2(A_,B_)+z)%360,math.degrees(math.asin(C_))
JD=2440587.5+datetime(2026,12,31,15,tzinfo=timezone.utc).timestamp()/86400; GMST=(280.46061837+360.98564736629*(JD-2451545))%360; stars=[]
for f in json.load(open(f'{SRC}/stars.6.json'))['features']:
    mag=float(f['properties']['mag'])
    if mag>MAG: continue
    ra,de=precess(*f['geometry']['coordinates'][:2],2027.); stars.append(dict(hip=[f['id']],mag=mag,ra=ra,dec=de,lon=(ra-GMST+180)%360-180,lat=de))
stars.sort(key=lambda s:s['mag']); keep=[]
for s in stars:
    s['v']=vec(s['lat'],s['lon'])
    for t in keep:
        if np.linalg.norm(t['v']-s['v'])*60<.30: t['mag']=-2.5*math.log10(10**(-.4*t['mag'])+10**(-.4*s['mag'])); t['hip']+=s['hip']; break
    else: keep.append(s)
for s in keep:
    want=.25*10**((5-s['mag'])/5); s['d']=min(DRILLS,key=lambda q:abs(math.log(q/min(max(want,.25),DMAX)))); s['p']=np.array(flat(*map(float,bar(s['lon'],s['lat']))))
ringL=[Point(c,0).buffer(R*math.radians(CAP_LONG)+1.2,64) for c in(0,XS)]                  # under the collar: no stars there, they would only leak
under=[s for s in keep if any(g.contains(Point(*s['p'])) for g in ringL)]
seam=LineString([(XS/2,-R*math.radians(STEP/2)),(XS/2,R*math.radians(STEP/2))]).buffer(.8,cap_style=2)     # the copper is cut here between the two halves
edge=unary_union([outline.boundary,seam.boundary]+[g.boundary for g in ringL]); free=prep(outline.difference(seam).difference(unary_union(ringL)))
def fix_edge(s):
    need=s['d']/2+EDGE; pt=Point(*s['p']); inside=free.contains(pt); dist=edge.distance(pt)
    if inside and dist>=need: return 0
    q=np.array(nearest_points(edge,pt)[0].coords[0]); n=(s['p']-q) if inside else (q-s['p']); L=np.linalg.norm(n)
    if L<1e-6: n=np.array([1.,0]) ; L=1
    s['p']=q+n/L*(need+.005); return 1
for it in range(60):
    mv=sum(fix_edge(s) for s in keep); P=np.array([s['p'] for s in keep]); Dm=np.array([s['d'] for s in keep])
    for i in range(len(keep)):
        dd=P[i+1:]-P[i]; di=np.hypot(dd[:,0],dd[:,1]); nd=(Dm[i+1:]+Dm[i])/2+WEB
        for j in np.where(di<nd-1e-4)[0]:
            u=dd[j]/max(di[j],1e-6); g=(nd[j]-di[j])/2+.002; wi,wj=Dm[i+1+j],Dm[i]; tot=wi+wj; keep[i]['p']=keep[i]['p']-u*2*g*wi/tot; keep[i+1+j]['p']=keep[i+1+j]['p']+u*2*g*wj/tot; mv+=1
    if not mv: break
def fits(i,p):
    q=Point(*p); dd=np.hypot(*(P-p).T)-(Dm+Dm[i])/2; dd[i]=9; return dd.min()>=WEB and free.contains(q) and edge.distance(q)>=Dm[i]/2+EDGE
P=np.array([s['p'] for s in keep]); searched=0                      # the few that got stuck: nearest free place to the true one
for i in sorted(range(len(keep)),key=lambda i:Dm[i]):
    if fits(i,P[i]) : continue
    o=np.array(flat(*map(float,bar(keep[i]['lon'],keep[i]['lat'])))); c=[(rr,o+rr*np.array([math.cos(a),math.sin(a)])) for rr in np.arange(.05,16,.05) for a in np.linspace(0,2*math.pi,48,endpoint=False)]
    for rr,q in c:
        if fits(i,q): P[i]=q; keep[i]['p']=q; searched+=1; break
mv=sum(not fits(i,P[i]) for i in range(len(keep)))
tick('spacing')
for s in keep:
    ll=unflat(*np.round(s['p'],3)); assert ll,('off the petals',s['hip']); s['b']=vec(ll[1],ll[0]); s['err']=math.degrees(2*math.asin(min(1,np.linalg.norm(s['b']@B-s['v'])/2)))
    la,lo=latlon(s['b']@B); s['glat'],s['glon']=float(la),float(lo); s['area']=('P' if ll[1]>0 else 'M')+str(int(((ll[0]+45)%360)//90))
err=np.array([s['err'] for s in keep]); P=np.array([s['p'] for s in keep]); Dm=np.array([s['d'] for s in keep])
web=min((np.hypot(*(P[i+1:]-P[i]).T)-(Dm[i+1:]+Dm[i])/2).min() for i in range(len(keep)-1)); bad=[s for s in keep if s['d']/2+EDGE-.01>edge.distance(Point(*s['p']))]; near=len(bad); print([(s['hip'],s['d'],s['p'].round(2).tolist(),round(edge.distance(Point(*s['p'])),2)) for s in bad],file=sys.stderr)
print(f'stars {len(keep)} | placed by search {searched}, not fitting {mv} | moved away from under the collars {len(under)} | off the real sky: over 1 deg {(err>1).sum()}, middle {np.median(err):.3f}, 95% {np.percentile(err,95):.2f}, most {err.max():.2f} deg | smallest web {web:.3f} | too near an edge {near}')
os.makedirs(OUT,exist_ok=True); J=lambda n:os.path.join(OUT,n)
with open(J('star-holes.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow('hip mag ra_2027 dec_2027 lon lat x_mm y_mm drill_mm moved_deg touch_area'.split())
    for s in sorted(keep,key=lambda s:s['mag']): w.writerow(['+'.join(map(str,s['hip'])),f"{s['mag']:.2f}",f"{s['ra']:.4f}",f"{s['dec']:.4f}",f"{s['lon']:.4f}",f"{s['lat']:.4f}",f"{s['p'][0]:.3f}",f"{s['p'][1]:.3f}",s['d'],f"{s['err']:.3f}",s['area']])
cnt={}
with open(J('stars.drl'),'w') as f:
    f.write('M48\n; star holes, plated, seen from the outside of the ball\n; origin = +X end of the bar, Y up\nFMAT,2\nMETRIC\n'); used=[d for d in DRILLS if any(s['d']==d for s in keep)]
    for i,d in enumerate(used): f.write(f'T{i+1}C{d:.3f}\n')
    f.write('%\nG90\nG05\n')
    for i,d in enumerate(used):
        g=sorted([s for s in keep if s['d']==d],key=lambda s:(round(s['p'][0]/8),s['p'][1])); cnt[d]=len(g); f.write(f'T{i+1}\n'+''.join(f"X{s['p'][0]:.3f}Y{s['p'][1]:.3f}\n" for s in g))
    f.write('M30\n')
b=outline.bounds; rnd=lambda r:[[round(x,3),round(y,3)] for x,y in r.coords]; ol=outline.simplify(.01)
# ---- touch areas: copper of both layers, 8 pieces.  Slits part them; under the collars and on the joint petal the cut is in the copper
rot=lambda g,a:shapely.affinity.rotate(g,a,origin=(0,0)); import shapely.affinity
# The joint petal: the two halves overlap by 0.5 mm, one on the front, one on the back, so that no light comes through between them.
R_IN=10.0; cop=outline.buffer(-.2); areas={}; back={}
def area(q,end):
    a0,a1=math.radians(q*90-45-PH0),math.radians(q*90+45-PH0); wedge=Polygon([(0,0)]+[(300*math.cos(a),300*math.sin(a)) for a in np.linspace(a0,a1,40)])
    g=cop.intersection(wedge).intersection(box(-300,-300,end,300)).difference(Point(0,0).buffer(R_IN,64)); cuts=[LineString([(0,0),(40*math.cos(a),40*math.sin(a))]).buffer(.15) for a in(a0,a1)]
    g=g.difference(unary_union(cuts)); return max(g.geoms,key=lambda p:p.area) if hasattr(g,'geoms') else g
for q in range(4): areas[f'P{q}']=area(q,XS/2+.25); areas[f'M{q}']=mirror(area(q,XS/2-.45)); back[f'P{q}']=area(q,XS/2-.45); back[f'M{q}']=mirror(area(q,XS/2+.25))
# ---- the six lines of a tongue: they run round the hole, under the collar, to the four areas.  Front only.  tau = across the tongue, towards growing roll
W=.25; TAU=dict(GND=(-1.25,1.25),P3=(-.75,),P0=(-.25,),P1=(.25,),P2=(.75,)); END=HOLE_BAR/2-TL+.5; lines=[]
def pt(r,roll): a=math.radians(roll-PH0); return (r*math.cos(a),r*math.sin(a))
def tg(r,tau): return (r*math.cos(t0)-tau*math.sin(t0),r*math.sin(t0)+tau*math.cos(t0))
arc=lambda r,f,t: [pt(r,x) for x in np.linspace(f,t,max(2,int(abs(t-f)/2)+1))]
def up(tau,r): return [tg(END,tau),tg(math.sqrt(r*r-tau*tau),tau)],math.degrees(math.asin(tau/r))
u,a=up(-1.25,8.5); v,_=up(1.25,8.5); lines.append(('GND',u+arc(8.5,a,a-360-2*a)[1:]+v[::-1]))
for n,tau,r,to in(('P2',.75,8.95,150),('P1',.25,9.4,60),('P3',-.75,8.95,-60)): u,a=up(tau,r); lines.append((n,u+arc(r,a,to)[1:]+[pt(R_IN+.4,to)]))
lines.append(('P0',[tg(END,-.25),tg(R_IN+.4,-.25)]))
wires=[(n,[[round(float(x),4),round(float(y),4)] for x,y in p]) for n,p in lines]+[(n.replace('P','M'),[[round(float(XS-x),4),round(float(y),4)] for x,y in p]) for n,p in lines]
for l,A in(('front',areas),('back',back)):                                 # lines and areas: at least 0.15 mm apart, and each line ends in its own area
    if l=='back': continue
    for i,(n,p) in enumerate(wires):
        g=LineString(p).buffer(W/2)
        for k,q in A.items():
            d_=g.distance(q); assert (d_==0)==(n==k) and (d_==0 or d_>=.15),(n,k,d_)
        for m,q in wires[:i]: assert g.distance(LineString(q).buffer(W/2))>=.15,(n,m)
gold=gold.difference(unary_union([box(XS/2-.8,-20,XS/2+.8,20),Point(0,0).buffer(13.2,64),Point(XS,0).buffer(13.2,64)])).buffer(-.1).buffer(.1)      # no gold on the cut of the joint petal nor under the collars; gold=MultiPolygon([p for p in(gold.geoms if hasattr(gold,'geoms') else [gold]) if p.area>.35])
# where a contact of the tongue lies on the lamp board (face y of the Japan side): y = -tau, at both ends
json.dump(dict(R=R,frame=B.round(6).tolist(),petals=N,ph0=PH0,cap=CAP,cap_long=CAP_LONG,hole=HOLE_BAR,tongue=dict(width=TW,length=TL,line=W,end=round(END,3),contact_y_on_lamp={n:[-t for t in v] for n,v in TAU.items()}),outline=[rnd(ol.exterior)]+[rnd(h) for h in ol.interiors],gold=[[rnd(p.exterior)]+[rnd(h) for h in p.interiors] for p in gold.geoms],touch={k:rnd(g.simplify(.02).exterior) for k,g in areas.items()},touch_back={k:rnd(g.simplify(.02).exterior) for k,g in back.items()},wires=[dict(net=n,points=p) for n,p in wires]),open(J('flat-pattern.json'),'w'),separators=(',',':'))
def dxf(name,layers):
    import ezdxf; d=ezdxf.new('R2000'); d.units=4; m=d.modelspace()
    for lay,rings in layers:
        if lay not in d.layers: d.layers.add(lay)
        for r in rings: m.add_lwpolyline([(x,y) for x,y in r[:-1]],close=True,dxfattribs=dict(layer=lay))
    d.saveas(J(name))
dxf('skin.dxf',[('EDGE',[rnd(ol.exterior)]+[rnd(h) for h in ol.interiors]),('LAND',[rnd(r) for p in gold.geoms for r in[p.exterior,*p.interiors]])]+[('TOUCH_'+k,[rnd(g.simplify(.02).exterior)]) for k,g in areas.items()]+[('TOUCH_BACK_'+k,[rnd(g.simplify(.02).exterior)]) for k,g in back.items()])
print('sheet %.1f x %.1f mm'%(b[2]-b[0],b[3]-b[1]),'| drills',cnt,'sum',sum(cnt.values()),'| gold %.1f%%'%(100*gold.area/outline.area),'| touch areas cm2',{k:round(g.area/100,1) for k,g in areas.items()},'| slits in outline: rings',len(ol.interiors))
