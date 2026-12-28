# Reads the three finished KiCad files again and compares them with the plan.  python3 check_boards.py   (KiCad 7 with Python, shapely, ezdxf)
import csv,json,math,sys,re,collections,numpy as np,pcbnew,ezdxf
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union,polygonize
from shapely.strtree import STRtree
import design as d, place as q
T=pcbnew.ToMM; F,B=pcbnew.F_Cu,pcbnew.B_Cu; bad=0
def say(ok,t,*a):
    global bad; print('OK ' if ok else 'NG ',t,*a); bad+=not ok
def load(n): b=pcbnew.LoadBoard('../'+d.NAME+n+'.kicad_pcb'); o=b.GetDesignSettings().GetAuxOrigin(); return b,(lambda p:(T(p.x-o.x),-T(p.y-o.y)))
def shp(ps,f): return unary_union([Polygon([f(ps.Outline(i).CPoint(k)) for k in range(ps.Outline(i).PointCount())]).buffer(0) for i in range(ps.OutlineCount())])
def edge(b,f): L=[LineString([f(z.GetStart()),f(z.GetEnd())]) for z in b.GetDrawings() if z.IsOnLayer(pcbnew.Edge_Cuts)]; return sorted(polygonize(unary_union(L)),key=lambda p:-p.area)[0]
def plan(f): R=[[(x,y) for x,y,*_ in e.get_points()] for e in ezdxf.readfile(d.D+f).modelspace().query('LWPOLYLINE[layer=="EDGE"]')]; R=sorted((Polygon(r) for r in R),key=lambda p:-p.area); return Polygon(R[0].exterior,[r.exterior for r in R[1:]])
def off(a,b): return max(max(b.boundary.distance(Point(p)) for r in[a.exterior,*a.interiors] for p in r.coords),max(a.boundary.distance(Point(p)) for r in[b.exterior,*b.interiors] for p in r.coords))
# ================ skin
print('---- skin'); b,f=load('-skin'); E=edge(b,f); P=plan('skin.dxf'); say(off(E,P)<.02,'outline: largest difference to data/skin.dxf %.4f mm'%off(E,P),'%.1f x %.1f mm'%(E.bounds[2]-E.bounds[0],E.bounds[3]-E.bounds[1]))
ST=[]; D_=None; tool={}
for l in open(d.D+'stars.drl'):
    m=re.match(r'T(\d+)C([\d.]+)',l)
    if m: tool[m[1]]=float(m[2]); continue
    m=re.match(r'T(\d+)\s*$',l)
    if m: D_=tool.get(m[1]); continue
    m=re.match(r'X(-?[\d.]+)Y(-?[\d.]+)',l)
    if m: ST.append((round(float(m[1]),3),round(float(m[2]),3),D_))
sky=next(x for x in b.GetFootprints() if x.GetReference()=='SKY1'); H={(*(round(v,3) for v in f(a.GetPosition())),round(T(a.GetDrillSize().x),3)):a.GetNumber() for a in sky.Pads()}
say(len(ST)==1601 and set(H)==set(ST),'star holes in the board',len(H),', the same places and sizes as data/stars.drl:',len(set(H)&set(ST)))
Z={(z.GetNetname(),l):shp(z.GetFilledPolysList(l),f) for z in b.Zones() for l in(F,B) if z.IsOnLayer(l)}; one=[n for (n,l),g in Z.items() if len([p for p in getattr(g,'geoms',[g]) if p.area>.5])!=1]
say(len(Z)==16 and not one,'16 areas of copper, 8 on each side, each in one piece',one); area={n:round(g.area/100,1) for (n,l),g in Z.items() if l==F}; print('    cm2',area)
star={r['touch_area'] for r in csv.DictReader(open(d.D+'star-holes.csv'))}; wrong=[k for k,n in H.items() if not Z[(n+'_SKIN',F)].buffer(.3).contains(Point(k[:2]))]; say(not wrong,'every star hole is in its own touch area',wrong[:3])
# light: where is there no copper on either side, although it is neither a star nor a cut of the outline?
cop=unary_union(list(Z.values())+[Point(x,y).buffer(r/2+.2) for x,y,r in ST]); J=json.load(open(d.D+'flat-pattern.json')); XS=math.pi*J['R']; hide=unary_union([Point(0,0).buffer(13.4),Point(XS,0).buffer(13.4)]); dark=E.buffer(-.21).difference(hide).difference(cop).buffer(-.02); say(dark.is_empty or dark.area<.02,'light can only come through the stars and at the edges of the petals: other places without copper %.3f mm2'%dark.area)
mask=sum(1 for a in sky.Pads() if a.IsOnLayer(pcbnew.F_Mask) and a.IsOnLayer(pcbnew.B_Mask)); say(mask==1601,'coverlay open on both sides of all',mask,'holes'); say(min(min(r) for r in ST for r in[(r[2],)])>=.25,'smallest hole 0.25 mm, largest',max(r[2] for r in ST)); S_=STRtree([Point(x,y) for x,y,_ in ST]); web=min(math.dist(a[:2],ST[j][:2])-(a[2]+ST[j][2])/2 for i,a in enumerate(ST) for j in S_.query(Point(a[:2]).buffer(2)) if j!=i); say(web>=.30,'least material between two holes %.3f mm'%web)
# tongues: contact at tau -> place on the lamp board.  +X tongue: lamp y = -tau (see plan/README.md); compared with the socket that is there
for ref,sock,e in(('J21','J1','P'),('J22','J2','M')):
    t=next(x for x in b.GetFootprints() if x.GetReference()==ref); t0=-math.radians(J['ph0']); y={}
    for a in t.Pads(): x_,y_=f(a.GetPosition()); x_=x_ if e=='P' else XS-x_; y[round(y_*math.cos(t0)-x_*math.sin(t0),2)]=a.GetNetname().replace('_SKIN','')
    k={round(-q.at(sock,n)[1],2):q.BY[sock]['pins'][str(n)] for n in range(1,7)}; same=sorted(y)==sorted(k) and all(('GND' in y[v] and k[v]=='GND') or 'E_'+y[v]==k[v] for v in y); say(same,f'tongue at {"+-"[e=="M"]}X end fits the socket {sock}: contact, line, line',[(v,y[v],k.get(v)) for v in sorted(y)])
# ================ lamp
print('---- lamp'); b,f0=load(''); f=lambda p:(lambda c:(c[0]-d.LAMP['size'][0]/2,c[1]-(d.LAMP['size'][1]-d.LAMP['flat']/2-d.LAMP['margin'])))(f0(p)); E=edge(b,f); say(off(E,plan('lamp.dxf'))<.02,'outline: largest difference to data/lamp.dxf %.4f mm'%off(E,plan('lamp.dxf')),'%.2f x %.2f mm'%(E.bounds[2]-E.bounds[0],E.bounds[3]-E.bounds[1]))
FP={x.GetReference():x for x in b.GetFootprints()}; worst=0; pol=0; n=0
for k,fc in enumerate(d.FACES):
    for l in d.LAMP['leds']:
        x=FP[f"D{k+1}{l['i']*5+l['j']+1:02d}"]; c=f(x.GetPosition()); worst=max(worst,math.dist(c,(l['x'],d.FY[k]+l['y']))); pads={a.GetNumber():a for a in x.Pads()}; a,c=f(pads['2'].GetPosition()),f(pads['1'].GetPosition()); ang=math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]))%180; pol+=pads['2'].GetNetname()=='5V' and pads['1'].GetNetname()==f"{fc}_K{l['i']}{l['j']}" and abs((ang-l['turn']+90)%180-90)<1; n+=1
say(n==100 and pol==100 and worst<.001,f'{n} LEDs in their places (off by {worst:.4f} mm), turned as planned, plus on 5 V, minus on its own wire:',pol)
W=collections.defaultdict(dict)
for r in csv.DictReader(open(d.D+'connections.csv')): W[r['part']][r['pin']]=r['net']
RN={**{f'FINGER_{n}{e}':f'J{11+k+4*(e=="-X")}' for k,n in enumerate(d.FACES) for e in('+X','-X')}}; FG={'V':'1','D-':'2','D+':'3','GND':'4'}; diff=[]; m=0; plan_n=collections.defaultdict(set); real=collections.defaultdict(set)
for part,P_ in W.items():
    r=RN.get(part,part)
    if r not in FP: continue
    pins={a.GetNumber():a.GetNetname() for a in FP[r].Pads()}
    for p_,net in P_.items():
        p_={'EP':'47' if r[0]=='U' and len(r)==2 and r in('U1','U2','U3','U4') else '33','K':'1','A':'2'}.get(p_,FG.get(p_,p_) if part in RN else p_)
        if net=='(open)': 
            if pins.get(p_) and not pins[p_].startswith('unconnected'): diff.append((r,p_,'open',pins[p_]))
        else: plan_n[net].add((r,p_)); real[pins.get(p_)].add((r,p_))
        m+=1
sw=[(sorted(plan_n[n]^real[n])[:4],n) for n in plan_n if plan_n[n]!=real[n]]; two=[x for x in sw if not all(r[0][0] in'RC' for r in x[0])]; say(not diff and not two,'data/connections.csv:',m,'pins are on the net they should have (two ends of a resistor or capacitor may be exchanged)',diff[:4],two[:4])
fold=unary_union(q.FOLD); inb=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and fold.buffer(.2).contains(Point(f(t.GetPosition())))]; pf=[r for r,x in FP.items() for a in x.Pads() if a.GetNumber() and fold.intersects(Point(f(a.GetPosition())))]; say(not inb and not pf,'no hole and no part in the three places that are bent',len(inb),pf[:3])
vf=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA' for y in d.FY for e in(1,-1) if box(e*72.74-2.05,y-4.1,e*72.74+2.05,y+4.1).contains(Point(f(t.GetPosition())))]; say(not vf,'no hole in the gold fingers',len(vf)); tw=collections.Counter(round(T(t.GetWidth()),3) for t in b.GetTracks() if t.GetClass()!='PCB_VIA'); print('    widths of the wires',dict(tw)); say(min(tw)>=.12,'thinnest wire',min(tw))
# ---- the bar in the stand: which net meets which spring pin?  All four faces, both ways round.  Room: X along the bar towards the power arm, Z up, Y = Z x X
A=d.GEO['power_arm']['pins']; want={0:'GND',1:'USB_DP',2:'USB_DM',3:'V'}; b2,f2=load('-stand'); arm=d.STAND['pieces']['ARM_POWER']; J4=next(x for x in b2.GetFootprints() if x.GetReference()=='J4'); pins={}
for a in J4.Pads(): x_,y_=f2(a.GetPosition()); pins[round(x_-arm['dx'],2)]=a.GetNetname()      # x of the arm, seen from outside: to the right = +Y of the room
okk=0; txt=[]
for turned in(0,1):
    for k,fc in enumerate(d.FACES):
        # face k points down: normal n = -Z.  Bar axis a = +X (or -X when it is put in the other way round).  y of the drawing of a face = n x a
        a=np.array([1.,0,0])*(-1 if turned else 1); nn=np.array([0,0,-1.]); yy=np.cross(nn,a); pads=FP[f'J{11+k+4*turned}'].Pads(); hit={}
        for p_ in pads:
            x_,y_=f(p_.GetPosition()); w=x_*a+(y_-d.FY[k])*yy; hw=T(p_.GetSize().y)/2; assert abs(w[0]-A_x)<.02 if (A_x:=d.GEO['along_bar']['pins']) else 1
            for px,net in pins.items():
                if abs(px-w[1])<=hw: hit[net.replace('_ST','')]=p_.GetNetname()
        good=hit=={'GND':'GND','DP':'USB_DP','DM':'USB_DM','VOUT':f'V_{fc}'}; okk+=good
        if not good: txt.append((fc,turned,hit))
say(okk==8,'bar put into the stand, four faces, both ways round: 5 V, D-, D+, GND meet the right spring pins in',okk,'of 8',txt[:2])
# ================ stand
print('---- stand'); g2=lambda p:f2(p); E=edge(b2,g2); P=plan('stand.dxf'); say(off(E,P)<.02,'outline: largest difference to data/stand.dxf %.4f mm'%off(E,P),'%.1f x %.1f mm'%(E.bounds[2]-E.bounds[0],E.bounds[3]-E.bounds[1]))
bi=next(x for x in b2.GetFootprints() if x.GetReference()=='BITES'); say(len(bi.Pads())==len(d.STAND['bites']),'holes for breaking',len(bi.Pads()))
from shapely import affinity
miss=[]
for n_,r in d.STAND['pieces'].items():
    k={'BASE':'base','ARM_POWER':'arm','ARM_OUT':'arm','ARM_IN1':'arm_inner','ARM_IN2':'arm_inner','RIB1':'rib','RIB2':'rib','RING1':'collar','RING2':'collar'}[n_]; g=d.GEO['stand'][k]; p_=affinity.translate(affinity.rotate(Polygon(g[0],g[1:]),r['rot_deg'],origin=(0,0)),r['dx'],r['dy']); miss+=[n_] if p_.difference(E).area>.6 else []
say(not miss,len(d.STAND['pieces']),'pieces are in the sheet, whole',miss); print('ALL OK' if not bad else 'SOMETHING IS WRONG'); sys.exit(bool(bad))
