"""All the parts that are not the skin: lamp board (laid flat), stand, collars.  Writes data/geometry.json and data/stand.dxf, data/lamp.dxf; checks that things fit.
x = along the bar, 0 = middle of the ball; y = across; z = up."""
import json,math,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from design import *
from shapely.geometry import box,Point,Polygon; from shapely.ops import unary_union; from shapely import affinity
OUT=sys.argv[1] if len(sys.argv)>1 else 'data'; J=lambda n:os.path.join(OUT,n)
# ---- lamp board
LB=150.0; FLAT=8.5; BEND_R=1.1; ARC=round(BEND_R*math.pi/2,2); PF=round(FLAT+ARC,2); FACE_Y=[-k*PF for k in range(4)]; STIFF_W=8.4
top=BAR/2+STIFF+GLUE+FLEX                                                         # outside of a face, from the middle of the bar
MARGIN=.3; lamp=box(-LB/2,FACE_Y[3]-FLAT/2-MARGIN,LB/2,FACE_Y[0]+FLAT/2+MARGIN)      # the two free edges stand out 0.3 mm more: room for the outermost wires
# name, face, x, y, length along x, width across, height, what
P=[]
for k in range(4):
    P+=[(f'U{k+1}',k,-16.0,0,6.8,5.8,.9,'LED driver'),(f'C{k+1}',k,-21.2,-2.6,1.0,.5,.5,'1 uF VCAP'),(f'C{k+5}',k,-21.2,1.1,1.0,.5,.5,'100 nF VCC'),(f'R{k+1}',k,-21.2,-1.5,1.0,.5,.4,'4.99 k, sets the LED current'),(f'C{k+9}',k,8.0,0,1.6,.8,.8,'10 uF at the 5 V of this face'),
        (f'D{k+1}',k,48.0,1.8,2.5,1.25,.8,'Schottky'),(f'R{k+5}',k,48.0,-.6,1.0,.5,.4,'1 k, 5 V of this face to ON_'),(f'R{k+9}',k,48.0,-1.8,1.0,.5,.4,'1.5 k, ON_ to GND')]
P+=[('U5',0,20.0,0,5.0,5.0,.6,'chip with the games'),('C13',0,25.2,-1.9,1.0,.5,.5,'100 nF'),('C14',0,14.8,1.75,1.0,.5,.5,'100 nF'),('C15',0,14.8,.2,1.0,.5,.5,'1 uF'),('C16',1,17.0,2.3,1.6,.8,.8,'10 nF C0G touch'),('C17',1,20.0,2.3,1.6,.8,.8,'10 nF C0G touch'),('C18',1,23.0,2.3,1.6,.8,.8,'10 nF C0G touch'),
    ('J1',0,64.35,0,3.5,6.0,1.0,'socket for the tongue of the skin, +X'),('J2',0,-64.35,0,3.5,6.0,1.0,'socket for the tongue of the skin, -X'),('U7',0,56.0,0,1.4,2.5,.5,'surge protection'),('U8',0,-56.0,0,1.4,2.5,.5,'surge protection'),
    ('U6',1,33.0,0,2.9,2.8,1.25,'3.3 V'),('C19',1,29.6,0,1.6,.8,.8,'1 uF in'),('C20',1,36.6,0,1.6,.8,.8,'10 uF out'),('R13',1,14.0,1.2,1.0,.5,.4,'4.7 k SDA'),('R14',1,14.0,0,1.0,.5,.4,'4.7 k SCL'),('R15',2,24.0,1.2,1.0,.5,.4,'10 k BOOT0'),('TP1',2,28.0,0,6.0,4.0,0,'pads: SWDIO SWCLK NRST BOOT0 3V3 GND')]
for i in range(8): P.append((f'R{16+i}',0,(1 if i<4 else -1)*52.0,[.5,-.5,-1.5,1.5][i%4],1.0,.5,.4,'2.2 k in the touch line'))
FING=[('V',3.45,1.2),('D-',1.27,1.5),('D+',-1.27,1.5),('GND',-3.45,1.2)]; XF=72.74
bad=[]; rmax=0
for f in range(4):
    r=[(n,box(x-l/2,y-w/2,x+l/2,y+w/2)) for n,k,x,y,l,w,h,_ in P if k==f]+[('LEDs',Point(0,0).buffer(3.4))]
    for i in range(len(r)):
        if abs(r[i][1].bounds[1])>FLAT/2 or abs(r[i][1].bounds[3])>FLAT/2: bad.append((r[i][0],'over the edge'))
        for j in range(i):
            if r[i][1].distance(r[j][1])<.25: bad.append((r[i][0],r[j][0],round(r[i][1].distance(r[j][1]),2)))
for n,k,x,y,l,w,h,_ in P: rmax=max(rmax,math.hypot(top+h,abs(y)+w/2),math.hypot(top,FLAT/2+MARGIN))
corner=math.sqrt(2)*(BAR/2+STIFF+GLUE+FLEX/2-BEND_R)+BEND_R+FLEX/2
EDGE_C=.3                                                                          # edges of the bar filed off by this much
gapcorner=BEND_R-FLEX/2-(math.sqrt(2)*abs(BAR/2-(BAR/2+STIFF+GLUE+FLEX/2-BEND_R))-EDGE_C/math.sqrt(2))
shade=max(math.degrees(math.atan2(h-LED[2],abs(x)-l/2)) for n,k,x,y,l,w,h,_ in P if h>LED[2])
print(f'lamp board {LB} x {lamp.bounds[3]-lamp.bounds[1]:.1f} mm | parts {len(P)} + 100 LEDs | clashes {bad} | widest point {max(rmax,corner):.2f} mm from the middle, hole in the ball {HOLE_BAR/2} | bend clears the edge of the bar by {gapcorner:.2f} mm | parts on the same face hide the lowest {shade:.1f} deg')
# ---- where things are along the bar
RO=R+SKIN; rim=math.sqrt(RO**2-(HOLE_BAR/2)**2); COL_T=1.6; COL_R=13.5; G0=67.0; T=1.6; A0=G0+T; A1=A0+T
print(f'along the bar: skin at the hole {rim:.1f}, collar to {rim+COL_T:.1f}, socket {64.35-1.75:.1f} to {64.35+1.75:.1f}, stand {G0} to {A1}, pins at {A1+2.54:.2f}, end {LB/2}')
# ---- collar: ring that carries the ball on the bar.  Touches the bar at the four corners, room for parts and tongue at the four sides
hb=top+.12; col=Point(0,0).buffer(COL_R,96).difference(unary_union([box(-hb,-hb,hb,hb),box(-hb-1.6,-3.6,hb+1.6,3.6),box(-3.6,-hb-1.6,3.6,hb+1.6)]))
under=RO-math.sqrt(RO**2-COL_R**2)-(RO-rim)
# ---- stand
ZT=1.6; ZAX=68.0; NW=2*top+.45; ZN=ZAX-top-.02; AW=28.0; ATOP=ZAX+9
notch=unary_union([box(-NW/2,ZN,NW/2,ATOP+1),Polygon([(-NW/2,ATOP-3),(-NW/2-2,ATOP+.1),(NW/2+2,ATOP+.1),(NW/2,ATOP-3)]),box(-5.1,ZN-3.3,5.1,ZN+.1)])
def rnd(g,r=1.5): return g.buffer(r).buffer(-2*r).buffer(r)
arm=box(-AW/2,ZT,AW/2,ATOP); arm=arm.difference(unary_union([box(-AW/2-1,ATOP-6,-AW/2,ATOP+1)])); arm=arm.buffer(-2.5).buffer(2.5); arm=unary_union([arm,box(-AW/2,ZT,AW/2,ZT+4),box(-10,0,10,ZT+1)]).difference(notch)
# the inner arms are glued to the back of the outer ones: room for the solder at the back of the spring pins and of the USB socket.  Slots in the power arm: the tails of the spring pins can slide 2.5 mm up and down, because the makers' papers give two lengths (8.64 and 10.54 mm)
TIP=ZN+.7; TAIL=(TIP-10.9,TIP-8.3); SLOT=.9; USBZ=12.0; PINY=[3.81,1.27,-1.27,-3.81]
inner=arm.difference(unary_union([box(-5.6,TAIL[0]-1.2,5.6,TAIL[1]+1.2).buffer(-1).buffer(1),box(5.4,USBZ-5.4,AW/2+1,USBZ+5.4)]))
RIB_L,RIB_H=13.0,50.0; rib=unary_union([Polygon([(0,ZT),(RIB_L,ZT),(RIB_L,ZT+6),(3,ZT+RIB_H),(0,ZT+RIB_H)]),box(2,0,11,ZT+.1)])
S=124.0; base=box(-S/2,-S/2,S/2,S/2).buffer(-6).buffer(6); q=affinity.rotate
slots=[]
for s in(1,-1): slots+=[q(box(s*68.6-1.65,-10.1,s*68.6+1.65,10.1),45,origin=(0,0)),q(box(min(s*(A1+1.9),s*(A1+11.1)),-.85,max(s*(A1+1.9),s*(A1+11.1)),.85),45,origin=(0,0))]
base=base.difference(unary_union(slots)); assert base.geom_type=='Polygon'; foot=q(unary_union([box(s*68.6-1.6,-AW/2,s*68.6+1.6,AW/2) for s in(1,-1)]+[box(min(s*A1,s*(A1+RIB_L)),-.8,max(s*A1,s*(A1+RIB_L)),.8) for s in(1,-1)]),45,origin=(0,0))
print(f'stand {S} x {S} mm, bar {ZAX} mm over the table, ball {ZAX-RO:.1f} mm over the table | arms stand inside the base: {base.convex_hull.contains(foot)} | notch {NW:.2f} for a bar of {2*top:.2f} | collar opening half {hb:.2f}, gap under the edge of the collar {under:.2f}')
E=22000; k1=3*E*(1.6*(RIB_L+3.2)**3/12)/70**3; print(f'pushed along the bar the arm gives {5/k1:.2f} mm for 5 N (glue taken as solid)')
# springs, magnet, weight (calc/heat_touch.py)
c=lambda g:[[ [round(x,3),round(y,3)] for x,y in r.coords] for r in [g.exterior,*g.interiors]]
leds=[dict(name=f'K{i}{j}',i=i,j=j,x=round(((i-2)+(j-2))*PITCH*math.sqrt(.5),4),y=round(((j-2)-(i-2))*PITCH*math.sqrt(.5),4),turn=45 if (i+j)%2 else -45) for i in range(5) for j in range(5)]
G=dict(bar=dict(size=BAR,length=LB,outside=round(2*top,2)),z_led=round(Z_LED,3),lamp=dict(size=[LB,round(lamp.bounds[3]-lamp.bounds[1],2)],face_y=[round(v,2) for v in FACE_Y],flat=FLAT,margin=MARGIN,arc=ARC,bend_radius=BEND_R,stiffener=[LB,STIFF_W,STIFF],faces=[n for n,_ in FACES],leds=leds,parts=[dict(ref=n,face=k,x=x,y=y,l=l,w=w,h=h,what=t) for n,k,x,y,l,w,h,t in P],fingers=dict(x=[XF,-XF],length=4.0,plus_x=[dict(net=n,y=y,w=w) for n,y,w in FING],minus_x=[dict(net=n,y=-y,w=w) for n,y,w in FING])),
  along_bar=dict(skin=round(rim,2),collar=[round(rim,2),round(rim+COL_T,2)],socket=[62.6,66.1],guide=[G0,A0],arm=[A0,A1],pins=round(A1+2.54,2),end=LB/2),stand=dict(axle_z=ZAX,base=c(base),arm=c(arm),arm_inner=c(inner),rib=c(rib),collar=c(col),notch=[round(NW,2),round(ZN,2)],magnet=[10,3,3],turn=45,thickness=T),
  power_arm=dict(side='outer face of one arm',usb=dict(z=USBZ,mouth='side edge, y = +14'),pins=dict(tip_free_z=round(TIP,2),slot_z=[round(v,2) for v in TAIL],slot_width=SLOT,y=PINY,nets=['GND','D+','D-','V'],note='room directions: x along the bar towards this arm, z up, y = z cross x. When you look at the outer face of the arm, +y is on the RIGHT')))
json.dump(G,open(J('geometry.json'),'w'),separators=(',',':'))
def dxf(name,L):
    import ezdxf; d=ezdxf.new('R2000'); d.units=4; m=d.modelspace()
    for lay,rs in L:
        if lay not in d.layers: d.layers.add(lay)
        for r in rs: m.add_lwpolyline([(x,y) for x,y in r[:-1]],close=True,dxfattribs=dict(layer=lay))
    d.saveas(J(name))
R_=lambda x,y,l,w:c(box(x-l/2,y-w/2,x+l/2,y+w/2))
dxf('lamp.dxf',[('EDGE',c(lamp)),('STIFFENER',[r for y in FACE_Y for r in R_(0,y,LB,STIFF_W)]),('FOLD',[r for k in range(3) for r in R_(0,(FACE_Y[k]+FACE_Y[k+1])/2,LB,ARC)]),('PARTS',[r for n,k,x,y,l,w,h,_ in P for r in R_(x,FACE_Y[k]+y,l,w)]),('LEDS',[r for y in FACE_Y for d in leds for r in c(affinity.translate(affinity.rotate(box(-.3,-.15,.3,.15),d['turn'],origin=(0,0)),d['x'],d['y']+y))]),('FINGERS',[r for fy in FACE_Y for sgn in(1,-1) for n,y,w in FING for r in R_(sgn*XF,fy+sgn*y,4.0,w)])])
sys.exit(bool(bad) or max(rmax,corner)>HOLE_BAR/2-.3 or gapcorner<0 or not base.convex_hull.contains(foot))
