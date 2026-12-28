"""The stand on one sheet of 1.6 mm: base, arms, supports, rings, held by bridges that break off.  Writes data/stand.dxf (EDGE, BRIDGE, BITES) and data/stand.json.   python3 nest.py [folder]"""
import json,sys,os,numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union,nearest_points
from shapely.affinity import rotate,translate
H=os.path.dirname(os.path.abspath(__file__)); D_=os.path.join(H,'..','..','data'); G=json.load(open(D_+'/geometry.json'))['stand']; P=lambda k:Polygon(G[k][0],G[k][1:])
GAP=1.6; SP=2.0; RAIL=6.0; R0=RAIL+GAP
PIECES=dict(BASE=P('base'),ARM_POWER=P('arm'),ARM_OUT=P('arm'),ARM_IN1=P('arm_inner'),ARM_IN2=P('arm_inner'),RIB1=P('rib'),RIB2=P('rib'),RING1=P('collar'),RING2=P('collar'))
pc={}; place={}
def put(n,x,y,rot=0): q=rotate(PIECES[n],rot,origin=(0,0)); b=q.bounds; pc[n]=translate(q,x-b[0],y-b[1]); place[n]=(rot,round(x-b[0],3),round(y-b[1],3)); return pc[n].bounds
b=put('BASE',R0,R0); x=b[2]+SP; X=x
for n in('ARM_POWER','ARM_OUT','ARM_IN1','ARM_IN2'): q=put(n,x,R0); x=q[2]+SP
y=q[3]+SP; q=put('RIB1',X,y+1,90); put('RIB2',X,q[3]+SP,90); q=put('RING1',q[2]+SP+3,y+4); put('RING2',q[2]+SP+3,y+4)
W=round(max(q.bounds[2] for q in pc.values())+R0,1); Hh=round(max(q.bounds[3] for q in pc.values())+R0,1)
free=box(0,0,W,Hh).difference(unary_union([q.buffer(GAP,join_style=1) for q in pc.values()])).buffer(-1).buffer(1); fr=sorted([f for f in getattr(free,'geoms',[free]) if f.area>12],key=lambda f:-f.area)
N=dict(pc); [N.__setitem__(f'frame{i}',f) for i,f in enumerate(fr)]; TB=[]; deg={n:0 for n in N}; comp={n:n for n in N}
def root(n):
    while comp[n]!=n: n=comp[n]
    return n
def take(t): TB.append(t); deg[t[0]]+=1; deg[t[1]]+=1; comp[root(t[0])]=root(t[1])
AT=lambda n,x0,y0,x1,y1:translate(rotate(box(x0,y0,x1,y1),place[n][0],origin=(0,0)),*place[n][1:])
ban={n:unary_union([AT(n,-11,-1,11,3),AT(n,-9,58,9,80),AT(n,11,3,16,20)]) for n in pc if n.startswith('ARM')}      # no bridge where the arm sits in the base, in the notch for the bar, at the USB socket
ban.update({n:AT(n,1,-1,14,3) for n in('RIB1','RIB2')}); cand=[]; names=list(N)
for i,a in enumerate(names):
    for b in names[:i]:
        A,B=N[a],N[b]
        if A.distance(B)>4.5: continue
        for L in [A.exterior]+[r for r in A.interiors if r.length>60 or a.startswith('frame')]:
            for k in range(int(L.length/1.5)):
                p=L.interpolate(k*1.5); d=B.distance(p)
                if not .2<d<4.5: continue
                q=nearest_points(B.boundary,p)[0]
                if any(m in ban and(ban[m].contains(p) or ban[m].contains(q)) for m in(a,b)): continue
                v=np.array([q.x-p.x,q.y-p.y])/d; w=np.array([-v[1],v[0]])*1.2; p_,q_=np.array([p.x,p.y])-v*.3,np.array([q.x,q.y])+v*.3; br=LineString([p_,q_]).buffer(1.2,cap_style=2)
                if any(N[o].intersects(br) for o in N if o not in(a,b)) or not all(Z.buffer(.02).contains(Point(*(c+k_*w))) for Z,c in((A,p_),(B,q_)) for k_ in(-1,1)): continue
                cand.append((a,b,p,q,br,d))
for n in sorted(pc,key=lambda n:-pc[n].area):
    want=8 if n=='BASE' else 5 if n.startswith('ARM') else 4
    while deg[n]<want:
        have=[np.array(t[4].centroid.coords[0]) for t in TB if n in t[:2]]; c0=np.array(pc[n].centroid.coords[0]); best=None
        for t in cand:
            if n not in t[:2] or any(t[4].distance(o[4])<3 for o in TB): continue
            o_=t[1] if t[0]==n else t[0]
            if o_.startswith('frame') and o_!='frame0' and deg[o_]==0: continue
            m=np.array(t[4].centroid.coords[0]); s=min((np.linalg.norm(m-h) for h in have),default=np.linalg.norm(m-c0))-6*t[5]
            if best is None or s>best[0]: best=(s,t)
        if best is None or(have and best[0]<-12): break
        take(best[1])
for _ in range(3):
    for t in sorted(cand,key=lambda t:t[5]):
        used=lambda n:not n.startswith('frame') or n=='frame0' or deg[n]>0
        if root(t[0])!=root(t[1]) and used(t[0]) and used(t[1]) and all(t[4].distance(o[4])>1.5 for o in TB): take(t)
for n in [n for n in N if n.startswith('frame') and n!='frame0' and deg[n]==0]: N.pop(n)
HO=[]
for a,b_,p,q,br,d in TB:
    v=np.array([q.x-p.x,q.y-p.y]); v/=np.linalg.norm(v); w=np.array([-v[1],v[0]])
    for e,s,n in((p,-1,a),(q,1,b_)):
        if n.startswith('frame'): continue
        for k in(-.85,0,.85): c_=np.array([e.x,e.y])+w*k+v*s*.12; HO.append([round(float(c_[0]),3),round(float(c_[1]),3)])
sheet=unary_union([*N.values(),*[t[4] for t in TB]]); near=min(p.distance(q) for i,p in enumerate(pc.values()) for q in list(pc.values())[:i])
print(f'stand sheet {W} x {Hh} mm, {len(pc)} pieces, {len(TB)} bridges, {len(HO)} holes, in one piece {sheet.geom_type=="Polygon"}, nearest pieces {near:.2f}, bridges',{n:deg[n] for n in pc})
if __name__=='__main__':
    import ezdxf; O=sys.argv[1] if len(sys.argv)>1 else D_; assert sheet.geom_type=='Polygon' and near>=GAP-1e-6
    d=ezdxf.new('R2000'); d.units=4; m=d.modelspace(); [d.layers.add(l) for l in('EDGE','BRIDGE')]
    for r in [sheet.exterior,*sheet.interiors]: m.add_lwpolyline([(round(x,4),round(y,4)) for x,y in list(r.simplify(.002).coords)[:-1]],close=True,dxfattribs=dict(layer='EDGE'))
    for t in TB: m.add_lwpolyline(list(t[4].exterior.coords)[:-1],close=True,dxfattribs=dict(layer='BRIDGE'))
    d.saveas(os.path.join(O,'stand.dxf')); json.dump(dict(unit='mm',size=[W,Hh],pieces={n:dict(rot_deg=place[n][0],dx=place[n][1],dy=place[n][2]) for n in pc},bites=HO),open(os.path.join(O,'stand.json'),'w'))
