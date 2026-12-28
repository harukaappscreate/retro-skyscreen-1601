# Builds the three KiCad 7 boards: lamp (flexible, all the parts round the bar), skin (flexible, the globe), stand (1.6 mm, nine pieces, one with parts).   python3 make_pcb.py [lamp skin stand]
# Outlines, holes, gold and print come from data/ as numbers.
import sys, json, math, re, pcbnew, ezdxf, numpy as np
from pcbnew import VECTOR2I
import design as d
from words import text, dots
from shapely.geometry import Polygon, MultiPolygon, box, Point, LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
OUT='../'; MM=lambda v:pcbnew.FromMM(float(v)); F,B=pcbnew.F_Cu,pcbnew.B_Cu; FM,BM,FS,BS=pcbnew.F_Mask,pcbnew.B_Mask,pcbnew.F_SilkS,pcbnew.B_SilkS; E=pcbnew.Edge_Cuts; STIFF=pcbnew.User_1; LIBP=OUT+'lib/'+d.L+'.pretty'
polys=lambda s:[a for a in getattr(s,'geoms',[s]) if a.geom_type=='Polygon' and not a.is_empty]
def rings(f,layer): return [[(x,y) for x,y,*_ in e.get_points()] for e in ezdxf.readfile(d.D+f).modelspace().query(f'LWPOLYLINE[layer=="{layer}"]')]
class Board:
    """x to the right, y down on the paper. ox, oy = place of 0,0; up = the drawing has y up"""
    def __init__(s,name,th,ox,oy,**k):
        s.name,s.ox,s.oy=name,ox,oy; s.nets={}; b=s.b=pcbnew.BOARD(); b.SetCopperLayerCount(2); ds=b.GetDesignSettings(); ds.SetBoardThickness(MM(th)); q=dict(track=.12,via=.42,drill=.2,clear=.12,edge=.2,hh=.25,hole=.19,ring=.11); q.update(k)
        ds.m_TrackMinWidth=MM(q['track']); ds.m_ViasMinSize=MM(q['via']); ds.m_MinThroughDrill=MM(q['drill']); ds.m_MinClearance=MM(q['clear']); ds.m_CopperEdgeClearance=MM(q['edge']); ds.m_HoleToHoleMin=MM(q['hh']); ds.m_HoleClearance=MM(q['hole']); ds.m_ViasMinAnnularWidth=MM(q['ring']); ds.m_SolderMaskMinWidth=MM(0); ds.m_SilkClearance=0; ds.m_MinResolvedSpokes=1
        nc=ds.m_NetSettings.m_DefaultNetClass; nc.SetClearance(MM(q['clear'])); nc.SetTrackWidth(MM(.15)); nc.SetViaDiameter(MM(.5)); nc.SetViaDrill(MM(.2))
    def V(s,x,y): return VECTOR2I(MM(round(float(s.ox+x),4)),MM(round(float(s.oy+y),4)))
    def origin(s,x,y): ds=s.b.GetDesignSettings(); ds.SetAuxOrigin(s.V(x,y)); ds.SetGridOrigin(s.V(x,y))
    def net(s,n):
        if n not in s.nets: i=pcbnew.NETINFO_ITEM(s.b,n); s.b.Add(i); s.nets[n]=i
        return s.nets[n]
    def fpt(s,name,pos,rot=0,ref='',art=False,back=False):
        f=pcbnew.FootprintLoad(LIBP,name); f.SetFPID(pcbnew.LIB_ID(d.L,name)); f.SetReference(ref); s.b.Add(f); f.SetPosition(s.V(*pos))
        if back: f.Flip(f.GetPosition(),False)
        f.SetOrientationDegrees(rot); f.Reference().SetVisible(False); f.Value().SetVisible(False)
        if art: f.SetAttributes(f.GetAttributes()|pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        return f
    def part(s,p,rec,pos,rot):
        f=s.fpt(p['fp'].split(':')[1],pos,rot,p['ref']); f.SetValue(p['value']); r=rec[p['ref']]; f.SetPath(pcbnew.KIID_PATH('/'+r['sheet']+'/'+r['sym'])); f.SetProperty('Sheetname',r['sheetname']); f.SetProperty('Sheetfile',r['sheetfile'])
        if p['mpn']: f.SetProperty('MPN',p['mpn'])
        if p['nobom']: f.SetAttributes(f.GetAttributes()|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        for a in f.Pads():
            n=p['pins'].get(a.GetNumber())
            if n: a.SetNet(s.net(n))
        return f
    def geo(s,g,layer,least=.004,tol=.002):
        n=0; g=g.simplify(tol)
        for a in polys(g):
            if a.area<least: continue
            ps=pcbnew.SHAPE_POLY_SET(); ps.NewOutline(); [ps.Append(s.V(x,y)) for x,y in list(a.exterior.coords)[:-1]]
            for h in a.interiors: hi=ps.NewHole(0); [ps.Append(s.V(x,y).x,s.V(x,y).y,0,hi) for x,y in list(h.coords)[:-1]]
            ps.Fracture(pcbnew.SHAPE_POLY_SET.PM_FAST)
            for i in range(ps.OutlineCount()): one=pcbnew.SHAPE_POLY_SET(); one.AddOutline(ps.Outline(i)); z=pcbnew.PCB_SHAPE(s.b); z.SetLayer(layer); z.SetWidth(0); z.SetShape(pcbnew.SHAPE_T_POLY); z.SetFilled(True); z.SetPolyShape(one); s.b.Add(z); n+=1
        return n
    def track(s,n,l,a,c,w):
        if math.dist(a,c)<.004: return
        t=pcbnew.PCB_TRACK(s.b); t.SetStart(s.V(*a)); t.SetEnd(s.V(*c)); t.SetWidth(MM(w)); t.SetLayer((F,B)[l]); t.SetNet(s.net(n)); s.b.Add(t)
    def via(s,n,x,y,dia): v=pcbnew.PCB_VIA(s.b); v.SetPosition(s.V(x,y)); v.SetDrill(MM(.2)); v.SetWidth(MM(dia)); v.SetNet(s.net(n)); s.b.Add(v)
    def ring(s,pts,layer=E,w=.05,least=.003):
        p=[]
        for c in(s.V(*q) for q in pts):
            if not p or math.hypot(c.x-p[-1].x,c.y-p[-1].y)>MM(least): p.append(c)
        while math.hypot(p[0].x-p[-1].x,p[0].y-p[-1].y)<=MM(least): p.pop()
        for a,c in zip(p,p[1:]+p[:1]): z=pcbnew.PCB_SHAPE(s.b); z.SetLayer(layer); z.SetWidth(MM(w)); z.SetShape(pcbnew.SHAPE_T_SEGMENT); z.SetStart(a); z.SetEnd(c); s.b.Add(z)
    def zone(s,layer,n,g,clr=.15,minw=.15,solid=False,pri=0,keep=False):
        for a in polys(g):
            z=pcbnew.ZONE(s.b); z.SetLayer(layer); z.SetNet(s.net(n)); o=z.Outline(); o.NewOutline(); [o.Append(s.V(x,y).x,s.V(x,y).y) for x,y in list(a.exterior.coords)[:-1]]
            for h in a.interiors: hi=o.NewHole(0); [o.Append(s.V(x,y).x,s.V(x,y).y,0,hi) for x,y in list(h.coords)[:-1]]
            z.SetLocalClearance(MM(clr)); z.SetMinThickness(MM(minw)); z.SetThermalReliefGap(MM(.2)); z.SetThermalReliefSpokeWidth(MM(.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetAssignedPriority(pri); s.b.Add(z)
    def number(s,x,y,h=1.2,rot=0,back=True):                                     # PCBWay puts its order number where WayWayWay is written
        t=pcbnew.PCB_TEXT(s.b); t.SetText('WayWayWay'); t.SetLayer(BS if back else FS); t.SetMirrored(back); t.SetTextSize(VECTOR2I(MM(h),MM(h))); t.SetTextThickness(MM(.16)); t.SetPosition(s.V(x,y)); t.SetTextAngleDegrees(rot); s.b.Add(t)
    def save(s): s.b.Save(OUT+s.name+'.kicad_pcb'); print('saved',s.name)
REC=lambda:json.load(open(OUT+'symbol_records.json'))
def wires(s,bd,q,fx):
    J=json.load(open(f'routes/{bd}.json')); names=J['names']; X0,Y0=J['x0'],J['y0']; seen=[]; nt=0; S=lambda x,y:q.S(bd,x,y)
    def via(n,x,y,dia):
        if any(m==n and math.hypot(a-x,c-y)<.3 for a,c,m in seen): return
        seen.append((x,y,n)); s.via(n,x,y,dia)
    for n,x,y,w in fx.VIA[bd]: via(n,*S(x,y),w)
    for n,l,x0,y0,x1,y1,w in fx.SEG[bd]: s.track(n,l,S(x0,y0),S(x1,y1),w); nt+=1
    for a in (l.split() for l in open(f'routes/{bd}.txt')):
        n=names[int(a[1])]
        if a[0]=='S': x0,y0,x1,y1,w=map(float,a[2:7]); s.track(n,{0:0,2:1}[int(a[7])],(X0+x0,Y0+y0),(X0+x1,Y0+y1),w); nt+=1
        else: via(n,X0+float(a[2]),Y0+float(a[3]),.5)
    print(bd,'tracks',nt,'holes for wires',len(seen)); return seen
def stitch(s,bd,gnd,free,no,step=.4,far=4.0,clr=.15):
    """more holes between the GND areas of front and back: first where a piece of copper would hang alone, then every few millimetres.  free = where GND copper may be on each layer, no = where holes may not be (shapes on the sheet)"""
    T=pcbnew.ToMM; ob=[[],[]]; holes=[]; mine=[]; own=[[],[]]; vias=[]; xy=lambda v:(T(v.x)-s.ox,T(v.y)-s.oy)
    for t in s.b.GetTracks():
        g=t.GetNetname()==gnd
        if t.GetClass()=='PCB_VIA': c=Point(xy(t.GetPosition())); holes.append(c); ((mine.append(c),vias.append((c,t))) if g else [o.append(c.buffer(T(t.GetWidth())/2)) for o in ob])
        else: (own if g else ob)[1 if t.GetLayer()==B else 0].append(LineString([xy(t.GetStart()),xy(t.GetEnd())]).buffer(T(t.GetWidth())/2))
    for f in s.b.GetFootprints():
        for a in f.Pads():
            ps=pcbnew.SHAPE_POLY_SET(); a.TransformShapeToPolygon(ps,F if a.IsOnLayer(F) else B,0,MM(.01)); P=[Polygon([(T(ps.Outline(i).CPoint(k).x)-s.ox,T(ps.Outline(i).CPoint(k).y)-s.oy) for k in range(ps.Outline(i).PointCount())]) for i in range(ps.OutlineCount())]
            if a.GetDrillSize().x: holes.append(Point(xy(a.GetPosition())).buffer(T(a.GetDrillSize().x)/2-.1))
            for l,L in enumerate((F,B)):
                if a.IsOnLayer(L) and P and a.GetNetname()!=gnd: ob[l]+=P
                if a.IsOnLayer(L) and P and a.GetNetname()==gnd and not a.GetDrillSize().x: no=no.union(P[0].buffer(.1))
    ob=[unary_union(o) for o in ob]; comp=[[p for p in polys(free[l].difference(ob[l].buffer(clr)).buffer(-.061).buffer(.061)) if p.area>.1] for l in(0,1)]; tr=[STRtree(c) for c in comp]; par={(l,i):(l,i) for l in(0,1) for i in range(len(comp[l]))}
    def root(a):
        while par[a]!=a: a=par[a]
        return a
    at=lambda l,p:next(((l,int(i)) for i in tr[l].query(p) if comp[l][i].contains(p)),None)
    for l in(0,1):
        for g in own[l]:
            k=[(l,int(i)) for i in tr[l].query(g) if comp[l][i].intersects(g)]
            for a in k[1:]: par[root(a)]=root(k[0])
    allown=unary_union(own[0]+own[1]+[p for p in getattr(no,'geoms',[no]) if p.area<9])
    for v,t in vias:
        a,b=at(0,v),at(1,v)
        if a and b: par[root(a)]=root(b)
        elif not allown.intersects(v.buffer(.1)): s.b.Remove(t); mine.remove(v)                      # a hole of the router that joins nothing
    HT=STRtree(holes); put=[]; bad=unary_union([no,ob[0].buffer(.25+.13),ob[1].buffer(.25+.13)]); x0,y0,x1,y1=free[0].union(free[1]).bounds; C=[Point(x0+step*i,y0+step*k) for i in range(int((x1-x0)/step)) for k in range(int((y1-y0)/step))]; ok=free[0].buffer(-.3).intersection(free[1].buffer(-.3)); from shapely.prepared import prep; ok,bad=prep(ok),prep(bad); C=[c for c in C if ok.contains(c) and not bad.intersects(c)]
    def room(c,d_): return holes[HT.nearest(c)].distance(c)>=max(.46,d_) and all(c.distance(q)>=max(.46,d_) for q in put)
    for d_ in(0,far):
        for c in C:
            if not room(c,d_): continue
            a,b=at(0,c),at(1,c)
            if not(a and b): continue
            if d_ or root(a)!=root(b): put.append(c); par[root(a)]=root(b); s.via(gnd,c.x,c.y,.5)
    from collections import Counter
    big=Counter(root(k) for k in par).most_common(1)[0][0]; padsG=[p.representative_point() for p in getattr(no,'geoms',[no]) if p.area<9]; need={root((l,i)) for l in(0,1) for i,c in enumerate(comp[l]) if any(c.buffer(.05).contains(m) for m in padsG)}
    import heapq, shapely
    for k in list(need-{big}):                                                      # a ground pad without a way out: draw one, 0.15 mm wide, with holes where it must change sides
        isl=[(l,i) for l in(0,1) for i in range(len(comp[l])) if root((l,i))==k]; b=unary_union([comp[l][i] for l,i in isl]).buffer(7).bounds; gx,gy=round(b[0],1),round(b[1],1); NX,NY=int((b[2]-b[0])/.1),int((b[3]-b[1])/.1)
        X,Y=np.meshgrid(gx+.1*np.arange(NX),gy+.1*np.arange(NY),indexing='ij'); Pt=shapely.points(X,Y); fr=[]; go=[]; st=[]
        for l in(0,1):
            loc=ob[l].intersection(box(*b)); g=free[l].buffer(-.08); shapely.prepare(g); shapely.prepare(loc); fr.append(shapely.contains(g,Pt)&~shapely.dwithin(loc,Pt,.2)); m=unary_union([c for i,c in enumerate(comp[l]) if root((l,i))==big]).buffer(-.05); shapely.prepare(m); go.append(shapely.contains(m,Pt)); m=unary_union([comp[l][i] for q_,i in isl if q_==l]); shapely.prepare(m); st.append(shapely.contains(m,Pt))
        hv=np.ones(X.shape,bool)
        for l in(0,1): hv&=~shapely.dwithin(ob[l].intersection(box(*b)),Pt,.38)
        nn=no.intersection(box(*b)); shapely.prepare(nn); hv&=~shapely.intersects(nn,Pt); H_=[h.centroid for h in holes+put if box(*b).contains(h.centroid)]; hv&=~shapely.dwithin(shapely.union_all(H_),Pt,.47) if H_ else True
        Q=[]; D_={}; fm={}
        for l in(0,1):
            for a_,c_ in zip(*np.nonzero(st[l]&fr[l])): D_[(l,a_,c_)]=0; heapq.heappush(Q,(0,l,int(a_),int(c_)))
        end=None
        while Q:
            w,l,a_,c_=heapq.heappop(Q)
            if w>D_.get((l,a_,c_),9e9): continue
            if go[l][a_,c_]: end=(l,a_,c_); break
            for da,dc,co in((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.42),(1,-1,1.42),(-1,1,1.42),(-1,-1,1.42),(0,0,12)):
                n_=(l if da or dc else 1-l,a_+da,c_+dc)
                if not(0<=n_[1]<NX and 0<=n_[2]<NY) or not fr[n_[0]][n_[1],n_[2]] or (n_[0]!=l and not hv[a_,c_]): continue
                if w+co<D_.get(n_,9e9): D_[n_]=w+co; fm[n_]=(l,a_,c_); heapq.heappush(Q,(w+co,*n_))
        if end is None: print('   no way out for the ground pad near',[round(float(v),2) for v in comp[k[0]][k[1]].representative_point().coords[0]]); continue
        path=[end]
        while path[-1] in fm: path.append(fm[path[-1]])
        xy_=lambda q_:(float(X[q_[1],q_[2]]),float(Y[q_[1],q_[2]]))
        for a_,c_ in zip(path,path[1:]):
            if a_[0]!=c_[0]: s.via(gnd,*xy_(a_),.5); put.append(Point(xy_(a_)))
            else: s.track(gnd,a_[0],xy_(a_),xy_(c_),.15)
        for q_ in isl: par[root(q_)]=big
        print('   a way out for the ground near',[round(v,1) for v in xy_(path[-1])],'steps',len(path))
    for k in set(): l,i=k; print('   a ground pad hangs alone: near',[round(float(v),2) for v in comp[l][i].representative_point().coords[0]])
    for v,t in vias:                                                               # holes in copper that hangs alone and has no pad: out, KiCad then leaves the copper out too
        a=at(0,v) or at(1,v)
        if a and root(a)!=big and root(a) not in need and not allown.intersects(v.buffer(.1)): s.b.Remove(t)
    print(bd,'more GND holes',len(put),'pieces of copper in',len({root(k) for k in par}),'groups'); return [(c.x,c.y,gnd) for c in put]
def lamp():
    import place as q, fixed as fx
    s=Board(d.NAME,.11,20,20); s.origin(0,q.LH); rec=REC()
    for p in d.PARTS:
        if p['board']!='lamp': continue
        f=s.part(p,rec,p['s'],p['ks'])
        for a in f.Pads():
            if (p['fp'].endswith('EP3.45x3.45mm') and a.GetNumber()=='33') or a.GetNumber()=='47' or p['kind']=='LED': a.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    s.ring(list(q.BOARD['lamp'].exterior.coords)[:-1]); seen=wires(s,'lamp',q,fx)
    # copper areas: 5 V among the LEDs, GND everywhere else. Where it is bent there is copper only on the back, so that it bends easily
    led=[box(-8.2,y-3.25,7.2,y+3.25) for y in d.FY]; fold=unary_union(q.FOLD); body=q.SHAPE['lamp'].buffer(-.25)
    five=unary_union([box(-4.4,y-3.1,5.35,y+3.1) for y in d.FY]); s.zone(F,'5V',q.sheet('lamp',five),.12,.12,True,2)
    s.zone(F,'GND',q.sheet('lamp',body.difference(fold.buffer(.1))),.125,.12); s.zone(B,'GND',q.sheet('lamp',body),.125,.12)
    # stiffeners of steel: on the back, one for each face
    x,y,t=d.LAMP['stiffener']
    for fy in d.FY: s.ring(list(q.sheet('lamp',box(-x/2,fy-y/2,x/2,fy+y/2)).exterior.coords)[:-1],STIFF,.1)
    near=q.sheet('lamp',unary_union([fold.buffer(.3),*[box(-7.2,y-3.4,7.2,y+3.4) for y in d.FY],*[box(e*72.74-2.2,y-4.2,e*72.74+2.2,y+4.2) for y in d.FY for e in(1,-1)],*[Point(*v).buffer(1.2) for v in q.FID]]))
    seen+=stitch(s,'lamp','GND',[q.sheet('lamp',body.difference(fold.buffer(.1)).difference(five.buffer(.13))),q.sheet('lamp',body)],near,clr=.13)
    import lamp_words; print('print',s.geo(q.sheet('lamp',lamp_words.words(q,d,[q.home('lamp',Point(a,b)).coords[0] for a,b,_ in seen])),FS))
    for i,(x,y) in enumerate(q.FID): s.fpt('Fiducial_1mm_Mask2mm',q.S('lamp',x,y),ref=f'FID{i+1}',art=True)
    s.save()
def skin():
    J=json.load(open(d.D+'flat-pattern.json')); T=J['tongue']; s=Board(d.NAME+'-skin',.11,115,110,drill=.25,via=.45,edge=.19,hh=.29,hole=.1,clear=.12); up=lambda g:affinity.scale(g,1,-1,origin=(0,0)); s.origin(0,0); rec=REC(); P={p['ref']:p for p in d.PARTS}
    for r in('SKY1','J21','J22'): f=s.part(P[r],rec,(0,0),0)
    ol=J['outline']; [s.ring([(x,-y) for x,y in r[:-1]],least=.01) for r in ol]; outline=Polygon(ol[0],ol[1:])
    n=lambda a:a+'_SKIN'
    for l,k in((F,'touch'),(B,'touch_back')):
        for a,r in J[k].items(): s.zone(l,n(a),up(Polygon(r)),.12,.15,True)
    for i,w in enumerate(J['wires']):
        for a,c in zip(w['points'],w['points'][1:]): s.track(n(w['net'] if w['net']!='GND' else 'GND'+'PM'[w['points'][0][0]>90]),0,(a[0],-a[1]),(c[0],-c[1]),T['line'])
    # windows in the coverlay: the land (front only) and the holes. Windows closer than 0.26 mm (PCBWay: 10 mil) become one
    import csv; ST=[(float(r['x_mm']),float(r['y_mm']),float(r['drill_mm'])) for r in csv.DictReader(open(d.D+'star-holes.csv'))]; OPEN=.15
    land=unary_union([Polygon(g[0],g[1:]).buffer(0) for g in J['gold']]); holes=unary_union([Point(x,y).buffer(q/2+OPEN,32) for x,y,q in ST]); close=lambda g:g.buffer(.13).buffer(-.13)
    top=close(unary_union([land,holes])); top=MultiPolygon([Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>.06]) for p in top.geoms]); bottom=close(holes); tr=STRtree([Point(x,y) for x,y,_ in ST])
    joined=[p for p in bottom.geoms if len(tr.query(p.buffer(-.05),predicate='contains'))>1]
    print('windows front',s.geo(up(top),FM),'joined windows back',s.geo(up(unary_union(joined)),BM))
    import skin_words; [s.geo(up(g),FS if side=='F' else BS) for side,g in skin_words.words(J,outline,top,bottom,s)]
    # the tongues get a stiffener on the back, so that they are 0.3 mm thick for the socket
    t0=-math.radians(J['ph0']); XS=math.pi*J['R']; c,sn=math.cos(t0),math.sin(t0); e0=J['hole']/2-T['length']; R4=[(r*c-t*sn,r*sn+t*c) for r,t in((e0,-1.75),(e0+3.5,-1.75),(e0+3.5,1.75),(e0,1.75))]
    for m in(0,1): s.ring([((XS-x if m else x),-y) for x,y in R4],STIFF,.1)
    s.save()
def stand():
    import place as q, fixed as fx, stand_words
    s=Board(d.NAME+'-stand',1.6,20,20,track=.15,via=.5,clear=.127,edge=.25,ring=.15); W,H=d.STAND['size']; s.origin(0,H); rec=REC()
    for p in d.PARTS:
        if p['board']=='stand': s.part(p,rec,p['s'],p['ks'])
    k=0
    for r in rings('stand.dxf','EDGE'): s.ring([(x,H-y) for x,y in r]); k+=1
    s.fpt('Bites_stand',(0,0),ref='BITES',art=True); print('cut lines',k,'holes for breaking',len(d.STAND['bites'])); wires(s,'stand',q,fx)
    arm=q.SHAPE['stand'].buffer(-.4); g=q.sheet('stand',arm.intersection(box(-14,3.0,14,60)))
    for l in(F,B): s.zone(l,'GND_ST',g,.2,.2)
    stitch(s,'stand','GND_ST',[g,g],q.sheet('stand',box(-6,50,6,60)),far=6.0,clr=.2)
    n=[0,0,0]
    for piece,side,gold,white in stand_words.art():                                # gold = bare copper, white = print
        r=d.STAND['pieces'][piece]; a=math.radians(r['rot_deg']); c,sn=math.cos(a),math.sin(a); M=[c,-sn,-sn,-c,r['dx'],H-r['dy']]; f=lambda g:affinity.affine_transform(g,M); cu,ma,si=(F,FM,FS) if side=='F' else (B,BM,BS)
        if not gold.is_empty: n[0]+=s.geo(f(gold),cu); s.geo(f(gold.buffer(.05)),ma)
        n[1]+=s.geo(f(white),si)
    print('gold',n[0],'print',n[1])
    for i,(x,y) in enumerate(((3,12),(W-3,12),(3,H-12))): s.fpt('Fiducial_1mm_Mask2mm',(x,y),ref=f'FID{i+1}',art=True)
    for i,(x,y) in enumerate(((3,3),(W-3,3),(3,H-3),(W-3,H-3))): s.fpt('Tooling_2mm',(x,y),ref=f'HOLE{i+1}',art=True)
    x,y=stand_words.NUMBER; r=d.STAND['pieces']['BASE']; s.number(r['dx']+x,H-r['dy']-y,1.4); s.save()
if __name__=='__main__':
    for k in sys.argv[1:] or('lamp','skin','stand'): globals()[k]()
