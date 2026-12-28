# Wires that are drawn by rule and not by the router: the wiring of the 5 x 5 LEDs on each face (data/matrix_route.csv) and the holes in the middle pads of the chips.
# Places in the drawing of each board (y up). Layers: 0 front, 1 back
import csv, math, json, os
import design as d, place as q
d_at=q.at
DONE=set(); SEG={'lamp':[],'stand':[]}; VIA={'lamp':[],'stand':[]}; END={}                 # net, layer, x0,y0,x1,y1, width / net, x, y, size of the pad / net -> (place, layer): where the router takes over
R=list(csv.DictReader(open(d.D+'matrix_route.csv'))); X9=-9.0; XE=-10.6; PIT=.25; GR=.05
def rows(y,off):                                                                # the wires leave the LEDs 0.24 mm apart. Here they go to lines 0.25 mm apart on the grid of the router
    z=[[v-PIT*i,1] for i,v in enumerate(y)]; o=[]
    for v in z:
        o.append(v)
        while len(o)>1 and o[-2][0]>o[-1][0]: a,b=o.pop(),o.pop(); o.append([(a[0]*a[1]+b[0]*b[1])/(a[1]+b[1]),a[1]+b[1]])
    f=[v for v,n in o for _ in range(n)]; return [round(round((v-off)/GR)*GR+off+PIT*i,4) for i,v in enumerate(f)]
for k,f in enumerate(d.FACES):
    y=d.FY[k]; off=0; ends={0:[],1:[]}
    for r in R:
        n='5V' if r['net']=='A' else f"{f}_{r['net']}"; x0,y0,x1,y1=(float(r[c]) for c in('x0','y0','x1','y1'))
        if r['what']=='track':
            l=int(r['layer']=='B.Cu')
            if r['net']!='A' and min(x0,x1)<-8.9: assert y0==y1; x0,x1=max(x0,x1),X9; ends[l].append((y0,n))
            SEG['lamp'].append((n,l,x0,y+y0,x1,y+y1,float(r['width_or_pad'])))
        elif r['what']=='via': VIA['lamp'].append((n,x0,y+y0,float(r['width_or_pad'])))
    for l,E in ends.items():
        E.sort(); T=rows([v for v,_ in E],off); up=[i for i in range(len(E)) if T[i]>E[i][0]+1e-6]; dn=[i for i in range(len(E)) if T[i]<E[i][0]-1e-6]
        for i,(v,n) in enumerate(E):
            t=T[i]; late=.13*(sum(j>i for j in up) if i in up else sum(j<i for j in dn) if i in dn else 0); a=X9-late; b=a-abs(t-v); assert b>XE,(b,n)
            for p,q_ in(((X9,v),(a,v)),((a,v),(b,t)),((b,t),(XE,t))):
                if math.dist(p,q_)>1e-6: SEG['lamp'].append((n,l,p[0],y+p[1],q_[0],y+q_[1],.12))
            END[n]=((XE,round(y+t,4)),l)
    if os.path.exists('routes/driver.txt'):                                     # from there to the driver: found once by the router for the first face (route_prep.py driver), the same on all four
        J=json.load(open('routes/driver.json'))
        for t in (l.split() for l in open('routes/driver.txt')):
            n=J['names'][int(t[1])]
            if not n.startswith('JP_K'): continue
            n=f+n[2:]; X=lambda v:round(float(v)+J['x0']-d.LAMP['size'][0]/2,4); Y=lambda v:round(d.LAMP['flat']/2+d.LAMP['margin']-float(v)-J['y0']+y,4)
            if t[0]=='S': SEG['lamp'].append((n,{0:0,2:1}[int(t[7])],X(t[2]),Y(t[3]),X(t[4]),Y(t[5]),float(t[6])))
            else: VIA['lamp'].append((n,X(t[2]),Y(t[3]),.42))
    END['5V',k]=((5.25,round(y+.01,3)),0)
    cx,cy=d.at(f'U{k+1}'); VIA['lamp']+=[('GND',cx+a,cy+b,.5) for a in(-1.25,0,1.25) for b in(-.7,.7)]
cx,cy=d.at('U5'); VIA['lamp']+=[('GND',cx+a,cy+b,.5) for a in(-.95,.95) for b in(-.95,.95)]
# ---- the wide wires.  V_xx = the 5 V of one face, from the fingers at both ends to its diode.  5V = behind the diodes
LINK=dict(V=[],USB=[])
def path(b,n,l,w,*p): SEG[b].extend((n,l,*map(float,a),*map(float,c),w) for a,c in zip(p,p[1:]) if math.dist(a,c)>1e-6)
for k,f in enumerate(d.FACES):
    y=d.FY[k]; n='V_'+f; Y=lambda v:round(y+v,3)
    path('lamp',n,1,.65,(-68.3,Y(3.7)),(68.3,Y(3.7)))                          # on the back, along the edge of the face
    for x in(68.05,68.7): VIA['lamp'].append((n,x,Y(3.7),.5)); VIA['lamp'].append((n,-x,Y(3.7),.5))
    path('lamp',n,1,.65,(68.3,Y(3.7)),(68.7,Y(3.7))); path('lamp',n,1,.65,(-68.3,Y(3.7)),(-68.7,Y(3.7)))
    path('lamp',n,0,.65,(68.05,Y(3.7)),(68.7,Y(3.7)),(68.95,Y(3.45)),(72.7,Y(3.45))); path('lamp',n,0,.65,(-68.05,Y(3.7)),(-68.7,Y(3.7))); path('lamp',n,0,.65,(-68.35,Y(3.7)),(-68.35,Y(-3.2)),(-68.65,Y(-3.45)),(-72.7,Y(-3.45)))
    ax,ay=d.at(f'D{k+1}'); path('lamp',n,0,.6,(ax-1.05,ay),(ax-1.05,Y(3.7))); VIA['lamp']+=[(n,ax-1.05,Y(3.7),.5),(n,ax-1.7,Y(3.7),.5)]; path('lamp',n,0,.6,(ax-1.7,Y(3.7)),(ax-1.05,Y(3.7)))
    path('lamp','5V',0,.6,(ax+1.05,ay),(ax+2.3,ay))
    path('lamp','5V',0,.5,(5.25,Y(.01)),(6.6,Y(.01)),(7.39,Y(-.775)),(10.3,Y(-.775)))
    for e in(1,-1):                                                               # USB: short wires to two lines across the faces
        for w_,yy,x in(('USB_DM',1.27,70.0),('USB_DP',-1.27,69.5)): path('lamp',w_,0,.2,(e*70.9,Y(e*yy)),(e*x,Y(e*yy))); VIA['lamp'].append((w_,e*x,Y(e*yy),.45))
path('lamp','5V',0,.7,(10.3,-.775),(10.3,d.FY[3]-3.6)); path('lamp','5V',0,.7,(50.3,1.8),(50.3,d.FY[3]-3.6)); path('lamp','5V',1,.8,(50.3,d.FY[3]-3.6),(10.3,d.FY[3]-3.6))      # one wide wire from the diodes to the LEDs, on the back of the last face
VIA['lamp']+=[('5V',x,d.FY[3]+y,.5) for x in(10.3,50.3) for y in(-3.65,-3.05)]; path('lamp','5V',1,.7,(10.3,d.FY[3]-3.6),(10.3,d.FY[3]-3.05)); path('lamp','5V',1,.7,(50.3,d.FY[3]-3.6),(50.3,d.FY[3]-3.05))
for e in(1,-1):
    for w_,yy,x in(('USB_DM',1.27,70.0),('USB_DP',-1.27,69.5)): path('lamp',w_,1,.15,(e*x,e*yy),(e*x,round(d.FY[3]+e*yy,3)))
for a,b in zip(d.FY,d.FY[1:]):                                                    # GND from face to face: bridges on the front, over the V_xx wires that lie on the back
    for x in(-60.0,-46.0,-30.0,15.5,37.0,60.0): path('lamp','GND',0,.8,(x,round(a-2.9,3)),(x,round(b+2.75,3))); VIA['lamp']+=[('GND',x,round(a-2.9,3),.5),('GND',x,round(b+2.75,3),.5)]
# ---- each driver: the control side.  Four lines run across all faces on the front: SDA, SCL, LED_EN, 3V3
BUS=dict(SDA=-23.0,SCL=-23.5,LED_EN=-24.0); X3=-24.6
YT=dict(SDA=.2,SCL=-.2,LED_EN=-.72); YT['3V3']=1.4                          # height of the branch on each face
for n,x in[*BUS.items(),('3V3',X3)]: path('lamp',n,0,.15 if n!='3V3' else .3,(x,YT[n]),(x,d.FY[3]+YT[n]))
for k,f in enumerate(d.FACES):
    y=d.FY[k]; Y=lambda v:round(y+v,3); u=f'U{k+1}'; P=lambda n:d_at(u,n); xp=P(41)[0]-.62
    path('lamp','SDA',0,.15,P(41),(BUS['SDA'],P(41)[1]))
    for n,p,yy,xv in(('SCL',42,-.24,-22.4),('LED_EN',43,-.72,-22.0)): path('lamp',n,0,.15,P(p),(xp,P(p)[1]),(xp-.1,Y(yy)),(xv,Y(yy))); path('lamp',n,1,.15,(xv,Y(yy)),(BUS[n],Y(yy))); VIA['lamp']+=[(n,xv,Y(yy),.45),(n,BUS[n],Y(yy),.45)]
    c=d_at(f'C{k+5}',1); path('lamp','3V3',0,.15,P(40),(xp-.2,P(40)[1]),(c[0]+.2,c[1]-.2),c); path('lamp','3V3',0,.25,c,(c[0],Y(2.05)),(-22.3,Y(2.05))); path('lamp','3V3',1,.3,(-22.3,Y(2.05)),(X3,Y(2.05)),(X3,Y(1.4))); VIA['lamp']+=[('3V3',-22.3,Y(2.05),.5),('3V3',X3,Y(1.4),.5)]
    if k&1: path('lamp','3V3',0,.15,P(38),(xp,P(38)[1]),(xp,P(40)[1]))
    if k&2: path('lamp','3V3',0,.15,P(39),(xp,P(39)[1]),(xp,P(40)[1]))
    path('lamp',f'IREF{k+1}',0,.15,P(44),(xp-.1,P(44)[1]),(xp-.45,P(44)[1]-.35),d_at(f'R{k+1}',1)); c=d_at(f'C{k+1}',1); path('lamp',f'VCAP{k+1}',0,.15,P(45),(xp+.05,P(45)[1]),(xp-.1,P(45)[1]-.15),(c[0]+.3,c[1]+.3),c)
    for p,on in((37,1),(38,not k&1),(39,not k&2),(46,1)):                          # GND pins go inwards to the pad in the middle
        if on: a=P(p); path('lamp','GND',0,.15,a,(a[0]+.55,a[1]),(-17.6,min(max(a[1],Y(-1.2)),Y(1.2)))); DONE.add((u,str(p)))
    DONE.add((u,'47'))
for k in range(4):                                                                # ground of the small parts that sit between other wires
    for r_,x in((f'C{k+5}',-22.45),(f'R{k+9}',49.3)): c=d_at(r_,2); path('lamp','GND',0,.25,c,(x,c[1])); VIA['lamp'].append(('GND',x,c[1],.5)); DONE.add((r_,'2'))
for k in range(4): c=d_at(f'C{k+9}',2); path('lamp','GND',0,.4,c,(c[0]+.5,round(c[1]+1.3,3))); VIA['lamp'].append(('GND',c[0]+.5,round(c[1]+1.3,3),.5)); DONE.add((f'C{k+9}','2'))
DONE.add(('U5','33'))
JOIN={'3V3':dict(have=[('U',k+1,p) for k in range(4) for p in(38,39,40)]+[('C',k+5,1) for k in range(4)],line=[(0,X3,YT['3V3'],X3,round(d.FY[3]+YT['3V3'],3))]),
 **{n:dict(have=[('U',k+1,p) for k in range(4)],line=[(0,BUS[n],YT[n],BUS[n],round(d.FY[3]+YT[n],3))]) for n,p in(('SDA',41),('SCL',42),('LED_EN',43))},
 **{f'IREF{k+1}':dict(have=[('U',k+1,44),('R',k+1,1)],line=[]) for k in range(4)},**{f'VCAP{k+1}':dict(have=[('U',k+1,45),('C',k+1,1)],line=[]) for k in range(4)},'5V':dict(have=[('C',k+9,1) for k in range(4)]+[('D',k+1,1) for k in range(4)]+[('C',9,1)],line=[(0,10.3,-.775,10.3,round(d.FY[3]-3.75,3))]),           # what is joined already, and where the router may take over
 **{'V_'+f:dict(have=[('D',k+1,2),('J',11+k,1),('J',15+k,1)],line=[]) for k,f in enumerate(d.FACES)},
 **{w_:dict(have=[('J',11+k,p) for k in range(8)],line=[(1,x,yy,x,round(d.FY[3]+yy,3)),(1,-x,-yy,-x,round(d.FY[3]-yy,3))]) for w_,yy,x,p in(('USB_DM',1.27,70.0,2),('USB_DP',-1.27,69.5,3))}}
END={k:v for k,v in END.items() if isinstance(k,str)}
if os.path.exists('routes/driver.txt'): END={k:v for k,v in END.items() if not k[2:4]=='_K'}
