# Print on the skin: small words on the sea, straight for somebody who holds the globe with north up. They look for a place between the stars by themselves.
import math, numpy as np
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
from words import text
import design as d
def words(J,outline,top,bottom,board):
    R=J['R']; XS=math.pi*R; F=np.array(J['frame']); N=J['petals']; ST=360/N; P0=J['ph0']; c0,s0=math.cos(math.radians(-P0)),math.sin(math.radians(-P0))
    def flat(lon,lat):                                                         # place on the earth -> place on the drawing (y up); None where a petal ends
        a,b=math.radians(lon),math.radians(lat); v=F@np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); lo,la=math.degrees(math.atan2(v[1],v[0])),math.degrees(math.asin(max(-1,min(1,v[2]))))
        k=math.floor(((lo-P0+180)%360-180)/ST+.5); u=math.radians((lo-P0+180)%360-180-k*ST); th=math.radians(90-abs(la)); al,ac=R*th,R*math.sin(th)*u; a=math.radians(k*ST+P0); x,y=al*math.cos(a)-ac*math.sin(a),al*math.sin(a)+ac*math.cos(a); x,y=x*c0-y*s0,x*s0+y*c0
        return (XS-x,y) if la<0 else (x,y)
    body=outline.buffer(-.5); keep=unary_union([box(XS/2-1.2,-10,XS/2+1.2,10)]+[box(cx-14.5,-14.5,cx+14.5,14.5) for cx in(0,XS)]); o=[]
    def block(L,gap=.75):
        y=0; g=[]
        for s,h in L: g.append(text(0,y-h/2,s,h)); y-=h+gap
        g=unary_union(g); x0,y0,x1,y1=g.bounds; return affinity.translate(g,-(x0+x1)/2,-(y0+y1)/2)
    def place(L,side,want):
        g=block(L) if isinstance(L,list) else L; g=affinity.scale(g,-1,1,origin=(0,0)) if side=='B' else g; hull=g.envelope.buffer(.3); W=[p for p in (top if side=='F' else bottom).geoms]; T=STRtree(W); best=None
        for lat in np.arange(-70,71,2.0):
            for lon in np.arange(-180,180,2.0/max(.3,math.cos(math.radians(lat)))):
                far=math.degrees(math.acos(max(-1,min(1,math.sin(math.radians(lat))*math.sin(math.radians(want[1]))+math.cos(math.radians(lat))*math.cos(math.radians(want[1]))*math.cos(math.radians(lon-want[0]))))))
                if best and far>=best[0]: continue
                x,y=flat(lon,lat); nx,ny=flat(lon,lat+.3); n=math.hypot(nx-x,ny-y)
                if n>2: continue
                nx,ny=(nx-x)/n,(ny-y)/n; M=[ny,nx,-nx,ny,x,y]; q=affinity.affine_transform(hull,M)
                if not body.contains(q) or q.intersects(keep) or any(a==side and q.distance(h_)<1.5 for a,h_ in used) or len(T.query(q,predicate='intersects')): continue
                best=(far,lon,lat,M,q)
        assert best,('no place for',L); used.append((side,best[4])); print('  ',side,L[0][0] if isinstance(L,list) else 'number','at lon %.0f lat %.0f'%best[1:3]); return affinity.affine_transform(g,best[3]),best
    used=[]; T_=[('RETRO',1.2),('SKYSCREEN',1.2),('1601',1.2)]
    for L,want in((T_,(-140,-20)),([('REV '+d.REV,1.1),('2026',1.1)],(-125,-35)),([('HARUKA',1.1),('_APPS',1.1)],(-150,10))): o.append(('F',place(L,'F',want)[0]))
    for L,want in((T_,(-140,-20)),([('THIS SIDE',1.1),('TO THE BALL',1.1)],(-30,-20)),([('LET THE HOLES',1.1),('OPEN',1.1)],(80,-30))): o.append(('B',place(L,'B',want)[0]))
    _,b=place(box(-5.6,-1,5.6,1),'B',(-110,20)); M=b[3]; board.number(M[4],-M[5],1.2,-math.degrees(math.atan2(M[1],M[0])) if 0 else math.degrees(math.atan2(-M[1],M[0])))
    return o
