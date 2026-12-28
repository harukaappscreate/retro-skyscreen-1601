# Puts every part of the lamp board and of the power arm in its place (with KiCad itself), so that pads, courtyards and overlaps are the real ones.
# Units: millimetres on the sheet as KiCad sees it: x to the right, y DOWN, zero = the upper left corner of the sheet. S(board, x, y) comes from the drawing of the board (y up).
import pcbnew, math, json, os
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
import design as d
MM=lambda v:pcbnew.FromMM(float(v)); T=pcbnew.ToMM; LIBP='../lib/'+d.L+'.pretty'; HERE=os.path.dirname(os.path.abspath(__file__))+'/'
LW,LH=d.LAMP['size']; SW,SH=d.STAND['size']; ARM=d.STAND['pieces']['ARM_POWER']
def M(bd):                                                    # drawing (y up) -> sheet (y down)
    if bd=='lamp': return [1,0,0,-1,LW/2,d.LAMP['flat']/2+d.LAMP['margin']]
    if bd=='stand': r=math.radians(ARM['rot_deg']); c,s=math.cos(r),math.sin(r); return [c,-s,-s,-c,ARM['dx'],SH-ARM['dy']]
    return [1,0,0,-1,0,0]
def S(bd,x,y): a,b,c,e,u,v=M(bd); return (a*x+b*y+u,c*x+e*y+v)
def I(bd,X,Y): a,b,c,e,u,v=M(bd); X-=u; Y-=v; k=a*e-b*c; return ((e*X-b*Y)/k,(a*Y-c*X)/k)
def sheet(bd,g): return affinity.affine_transform(g,M(bd))
def home(bd,g):
    a,b,c,e,u,v=M(bd); k=a*e-b*c; A,B,C,E=e/k,-b/k,-c/k,a/k; return affinity.affine_transform(g,[A,B,C,E,-(A*u+B*v),-(C*u+E*v)])
ROT={'lamp':0,'stand':ARM['rot_deg'],'skin':0}; F_=d.LAMP
SHAPE={'lamp':box(-LW/2,F_['flat']/2+F_['margin']-LH,LW/2,F_['flat']/2+F_['margin']),'stand':Polygon(d.GEO['stand']['arm'][0],d.GEO['stand']['arm'][1:])}; BOARD={k:sheet(k,g) for k,g in SHAPE.items()}
FACE=[box(-LW/2,y-F_['flat']/2,LW/2,y+F_['flat']/2) for y in d.FY]; FOLD=[box(-LW/2,(a+b)/2-F_['arc']/2,LW/2,(a+b)/2+F_['arc']/2) for a,b in zip(d.FY,d.FY[1:])]      # flat faces, and the strips that are bent round the edges of the bar
FID=[(-45,0),(42.5,0),(-45,d.FY[3]),(42.5,d.FY[3])]
V=lambda x,y:pcbnew.VECTOR2I(MM(round(float(x),4)),MM(round(float(y),4)))
_b=pcbnew.BOARD(); _b.SetCopperLayerCount(2)
def poly(ps): return unary_union([Polygon([(T(ps.Outline(i).CPoint(k).x),T(ps.Outline(i).CPoint(k).y)) for k in range(ps.Outline(i).PointCount())]).buffer(0) for i in range(ps.OutlineCount())])
def load(name,pos,rot=0,back=False,board=None):
    f=pcbnew.FootprintLoad(LIBP,name); (board or _b).Add(f); f.SetPosition(V(*pos))
    if back: f.Flip(f.GetPosition(),False)
    f.SetOrientationDegrees(rot); return f
def pads(f):
    o=[]
    for a in f.Pads():
        k={pcbnew.PAD_ATTRIB_SMD:'smd',pcbnew.PAD_ATTRIB_CONN:'smd',pcbnew.PAD_ATTRIB_PTH:'pth',pcbnew.PAD_ATTRIB_NPTH:'npth'}[a.GetAttribute()]
        m=3 if k!='smd' else (1 if a.IsOnLayer(pcbnew.F_Cu) else 0)+(2 if a.IsOnLayer(pcbnew.B_Cu) else 0); p=a.GetPosition(); dr=a.GetDrillSize()
        if not m: continue
        ps=pcbnew.SHAPE_POLY_SET(); a.TransformShapeToPolygon(ps,pcbnew.F_Cu if m&1 else pcbnew.B_Cu,0,MM(.005))
        o.append(dict(n=a.GetNumber(),t=k,mask=m,x=T(p.x),y=T(p.y),w=T(a.GetSize().x),h=T(a.GetSize().y),a=a.GetOrientation().AsDegrees(),shape=a.GetShape(),poly=poly(ps),drill=(T(dr.x),T(dr.y))))
    return o
def court(f): f.BuildCourtyardCaches(); ps=f.GetCourtyard(pcbnew.F_CrtYd); return poly(ps) if ps.OutlineCount() else None
def put(p):
    p['s']=S(p['board'],*p['pos']); p['ks']=(p['rot']+ROT[p['board']])%360; f=load(p['fp'].split(':')[1],p['s'],p['ks']); p['pads']=pads(f); c=court(f); p['court']=c if c is not None else unary_union([a['poly'] for a in p['pads']])
for p in d.PARTS:
    if p['board']!='skin': put(p)
BY={p['ref']:p for p in d.PARTS}; PAD={(p['ref'],k['n']):k for p in d.PARTS if 'pads' in p for k in p['pads'] if k['n']}
def at(ref,n): k=PAD[ref,str(n)]; return I(BY[ref]['board'],k['x'],k['y'])          # a pad, in the drawing of its board
if __name__=='__main__':
    err=[]; L=[p for p in d.PARTS if p['board']!='skin']
    rib=box(-1.0,0,1.0,51.6)
    for i,a in enumerate(L):
        c=home(a['board'],a['court']); body=unary_union([home(a['board'],k['poly']) for k in a['pads']]); n=(a['ref'],a['value'],a['pos'])
        if a['board']=='lamp':
            if not any(f.buffer(-.05).contains(body) for f in FACE): err.append(('pads not on one flat face',*n))
            if any(c.intersects(f.buffer(-.01)) for f in FOLD): err.append(('in a fold',*n))
        elif not SHAPE['stand'].buffer(-.2).contains(body) and a['ref']!='J3': err.append(('over the edge',*n))
        elif c.intersects(rib) and a['ref']!='J4': err.append(('where the support stands',*n))
        for q in L[i+1:]:
            if q['board']!=a['board']: continue
            A=a['court'].intersection(q['court']).area
            if A>.002: err.append(('overlap',*n,q['ref'],q['pos'],round(A,3)))
    print(len(L),'parts'); print('problems',len(err)); [print('  ',e) for e in err[:60]]
