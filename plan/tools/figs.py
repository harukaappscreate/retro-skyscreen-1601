"""Drawings for the guides, from the data files.   python3 plan/tools/figs.py [names]   ->  images/"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(H,'../..'); sys.path[:0]=[H,os.path.join(H,'../calc')]; os.chdir(ROOT)
import json,csv,math,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Polygon as MP,Circle,Rectangle,FancyBboxPatch,Wedge,PathPatch; from matplotlib import font_manager as fm; from matplotlib.path import Path; from design import *
F=os.path.join(H,'../fonts/InterDisplay-Bold.otf'); fm.fontManager.addfont(F)
plt.rcParams.update({'font.family':[fm.FontProperties(fname=F).get_name(),'DejaVu Sans'],'font.size':12,'axes.edgecolor':'#777','figure.facecolor':'#faf7f1','axes.facecolor':'#faf7f1','savefig.facecolor':'#faf7f1','axes.unicode_minus':False})
INK='#22242c';MUT='#77736b';GOLD='#c99a34';C4=['#c2412d','#1f6f8b','#3c8a4e','#b8861b']; LAND=['Japan','Spain','Brazil','New Zealand']; G=json.load(open('data/geometry.json')); SK=json.load(open('data/flat-pattern.json'))
def save(f,n): f.savefig(f'images/{n}',dpi=110,bbox_inches='tight',pad_inches=.18); plt.close(f); print(n)
def rings(ax,rs,**k):
    v=[];c=[]
    for r in rs: v+=[*map(tuple,r)]; c+=[Path.MOVETO]+[Path.LINETO]*(len(r)-2)+[Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(v,c),**k))
def note(ax,xy,t,at,c=INK,ha='left',fs=12): ax.annotate(t,xy=xy,xytext=at,color=c,fontsize=fs,ha=ha,va='center',arrowprops=dict(arrowstyle='-',color='#999',lw=.9,shrinkA=2,shrinkB=0))
def fig_faces():
    f,ax=plt.subplots(1,2,figsize=(14.5,6),gridspec_kw=dict(wspace=.28)); a=ax[0]; a.add_patch(Circle((0,0),60.2,fc='#15171d',ec=GOLD,lw=2)); a.add_patch(Circle((0,0),57.5,fc='#faf7f1',ec='#999',lw=.6)); a.add_patch(Rectangle((-5,-5),10,10,fc='#9a9da3',ec=INK))
    for k in range(4):
        q=math.pi/2-k*math.pi/2; d=np.array([math.cos(q),math.sin(q)]); n=np.array([-d[1],d[0]]); c=d*5.6; a.plot(*zip(c-n*2,c+n*2),color=C4[k],lw=6,solid_capstyle='butt')
        if k==0: [a.plot([c[0],c[0]+60*math.sin(math.radians(s))],[c[1],c[1]+60*math.cos(math.radians(s))],color='#e0b64c',lw=.9,alpha=.8) for s in(-60,-40,-20,0,20,40,60)]
        la,lo=latlon(FACES[k][1]); a.text(*(d*(74 if k%2==0 else 66)),f'{LAND[k]}\n{abs(la):.0f}° {"N" if la>0 else "S"}, {abs(lo):.0f}° {"E" if lo>0 else "W"}',ha='center' if k%2==0 else('left' if k==1 else 'right'),va='center',color=C4[k],fontsize=13)
    a.text(0,-14,'steel bar, 10 mm square\n25 LEDs on each side',ha='center',va='top',fontsize=12); a.set_title('Seen along the bar. Only the side that looks up is lit',fontsize=13,color=INK); a.set_xlim(-125,125); a.set_ylim(-90,90); a.set_aspect('equal'); a.axis('off')
    a=ax[1]; phi=np.linspace(-55,55,200); a.plot(phi,np.ones(200),color=C4[2],lw=3); t=math.radians(41); a.plot(phi,np.abs(math.cos(t)+np.tan(np.radians(phi))*math.sin(t)),color=C4[0],lw=3); a.axhspan(0,.5,color='#c2412d',alpha=.08); a.text(54,.04,'thinner than half: hard to read',color=C4[0],ha='right',va='bottom'); a.text(-54,1.05,'square bar: right everywhere',ha='left',va='bottom',color=C4[2]); a.text(8,.80,'one tilted board\n(the light of RETRO GLOBE 1601)',color=C4[0],va='top'); a.set_ylim(0,2); a.set_xlabel('angle from straight up'); a.set_ylabel('height of a picture / width'); a.set_xticks([-50,-25,0,25,50]); a.set_xticklabels([f'{abs(v)}°' for v in(-50,-25,0,25,50)]); a.set_title('How the pictures on the ceiling are squeezed',fontsize=13,color=INK); [a.spines[s].set_visible(False) for s in('top','right')]; save(f,'faces.png')
def fig_section():
    f,a=plt.subplots(figsize=(14,7.6)); b=G['along_bar']; z=G['stand']['axle_z']; a.add_patch(Circle((0,0),60.24,fc='none',ec=INK,lw=3)); a.add_patch(Circle((0,0),58.8,fc='none',ec='#8fb7c9',lw=5,alpha=.6)); a.add_patch(Rectangle((-75,-5),150,10,fc='#a7aab0',ec=INK,lw=.8))
    for s in(1,-1):
        a.add_patch(Rectangle((s*b['collar'][0]-(0 if s>0 else 1.6),-13.5),1.6,8,fc='#2a2c35')); a.add_patch(Rectangle((s*b['collar'][0]-(0 if s>0 else 1.6),5.5),1.6,8,fc='#2a2c35')); x=lambda v,w: v if s>0 else -v-w
        a.add_patch(Rectangle((x(62.6,3.5),5.4),3.5,1.2,fc='#d8cfb4',ec=INK,lw=.6)); [a.add_patch(Rectangle((x(q,1.6),-z+1.6),1.6,z-1.6-5.4,fc=c,ec=INK,lw=.6)) for q,c in((67,'#3a3d49'),(68.6,'#23252e'))]; [a.add_patch(Rectangle((x(q,1.6),-5.4),1.6,14.4,fc='none',ec=INK,lw=.8,ls=':')) for q in(67,68.6)]
        a.add_patch(MP([(s*70.2,-z+1.6),(s*83.2,-z+1.6),(s*83.2,-z+7.6),(s*73.2,-z+51.6),(s*70.2,-z+51.6)],fc='#4a4e5c',ec=INK,lw=.6,alpha=.7)); a.add_patch(Rectangle((x(67.1,3),-8.7),3,3,fc='#c2412d'))
    a.add_patch(Rectangle((-88,-z),176,1.6,fc='#23252e')); a.add_patch(Rectangle((-74.6,-18.5),4.2,4.3,fc='#111')); a.add_patch(Rectangle((-73.5,-14.2),1.5,8.8,fc=GOLD)); a.add_patch(Rectangle((-2.5,5.4),5,.9,fc='#ffb000',ec=INK,lw=.4))
    for t in range(-70,71,14): r=math.radians(t); d=np.array([math.sin(r),math.cos(r)]); a.plot([0,d[0]*92],[5.6,5.6+d[1]*86],color='#e0b64c',lw=.9)
    note(a,(0,6.4),'the 25 LEDs that look up',(92,72)); note(a,(-59.5,14),'skin: flexible board\non a clear ball of 120 mm',(-92,56),ha='center'); note(a,(35,-5),'steel bar 10 x 10 x 150 mm',(24,-20),ha='center'); note(a,(61,10),'ring, keeps the light in',(92,36)); note(a,(64.4,6.5),'socket for the tongue of the skin',(92,25)); note(a,(69,4),'notch: two boards thick',(92,13)); note(a,(68.6,-7),'magnet 10 x 3 x 3 mm',(92,1)); note(a,(77,-40),'rib',(92,-34)); note(a,(-72.7,-8),'four spring pins:\n5 V, ground, USB',(-96,-14),ha='right'); note(a,(-78,-66.5),'base 124 x 124 mm',(-96,-50),ha='right')
    a.annotate('',(0,-z),(0,-60.3),arrowprops=dict(arrowstyle='<->',color='#555')); a.text(2,-64,'7.8 mm',va='center',fontsize=11); a.annotate('',(126,0),(126,-z),arrowprops=dict(arrowstyle='<->',color='#555')); a.text(128,-52,'68 mm',va='center',fontsize=11); a.set_xlim(-140,152); a.set_ylim(-74,96); a.set_aspect('equal'); a.axis('off'); save(f,'section.png')
def fig_skin():
    f,a=plt.subplots(figsize=(15,8)); rings(a,SK['outline'],fc='#15171d',ec='none'); [rings(a,g,fc=GOLD,ec='none') for g in SK['gold']]
    for k,r in SK['touch'].items(): q=int(k[1]); rings(a,[r+[r[0]]],fc=C4[q],ec=C4[q],lw=1.6,alpha=.28)
    Q=list(csv.DictReader(open('data/star-holes.csv'))); a.scatter([float(h['x_mm']) for h in Q],[float(h['y_mm']) for h in Q],s=[float(h['drill_mm'])**2*3.2 for h in Q],c='w',lw=0)
    for q in range(4):
        t=math.radians(90*q-7.5); x,y=80*math.cos(t),80*math.sin(t); X=math.pi*60
        for s,(cx,sg) in(('P',(0,1)),('M',(X,-1))): a.text(cx+sg*x,y,s+str(q),color='w',fontsize=15,ha='center',va='center',bbox=dict(boxstyle='round,pad=.25',fc=C4[q],ec='none'))
    a.text(0,-105,'one end of the bar: Indian Ocean',ha='center',fontsize=13); a.text(math.pi*60,-105,'other end of the bar: Pacific',ha='center',fontsize=13); a.text(94.2,104,'Eight touch areas. Each is the copper of six petals, front and back joined by the star holes',ha='center',fontsize=13); a.set_xlim(-98,286); a.set_ylim(-110,110); a.set_aspect('equal'); a.axis('off'); save(f,'skin.png')
def fig_touch():
    f,ax=plt.subplots(1,2,figsize=(14,6.4),gridspec_kw=dict(width_ratios=[1,1.1])); a=ax[0]; a.add_patch(Rectangle((-62,-62),124,124,fc='#23252e')); a.add_patch(Circle((0,0),60,fc='#15171d',ec=GOLD,lw=2))
    for i,(ang,t) in enumerate(((90,'far'),(180,'left'),(270,'near'),(0,'right'))): a.add_patch(Wedge((0,0),60,ang-44,ang+44,width=26,fc=C4[i],alpha=.75)); r=math.radians(ang); a.text(47*math.cos(r),47*math.sin(r),t,ha='center',va='center',color='w',fontsize=13); a.text(82*math.cos(r),76*math.sin(r),['3P','4P','1P','2P'][i],ha='center',va='center',fontsize=16)
    q=math.sqrt(.5); a.plot([-75*q,75*q],[-75*q,75*q],color='#b9bcc2',lw=9,zorder=0); a.plot([-30*q,30*q],[-30*q,30*q],color='#b9bcc2',lw=9)
    for i in range(5):
        for j in range(5): a.add_patch(Rectangle(((i-2)*4.4-1.6,(j-2)*4.4-1.6),3.2,3.2,fc='#ffe9b0'))
    a.set_title('Seen from above: four players, one side each',fontsize=13); a.set_xlim(-98,98); a.set_ylim(-86,86); a.set_aspect('equal'); a.axis('off')
    a=ax[1]; a.axis('off'); T=[['on top','far','left','near','right','not used']]
    for k in range(4): T.append([LAND[k],f'P{(k-1)%4}',f'M{(k-1)%4}',f'M{(k+1)%4}',f'P{(k+1)%4}',f'P{k}, M{k}'])
    t=a.table(cellText=T,loc='center',cellLoc='center',colWidths=[.26,.13,.13,.13,.13,.2]); t.auto_set_font_size(False); t.set_fontsize(13); t.scale(1,2.4); [(c.set_edgecolor('#bbb'),c.set_facecolor('#efe9da' if r==0 else '#faf7f1')) for (r,_),c in t.get_celld().items()]; a.set_title('Another country on top: other areas are at the sides',fontsize=13); save(f,'touch.png')
def fig_optics():
    import sky; f,ax=plt.subplots(1,6,figsize=(15,3.4)); rng=np.random.default_rng(1); Q=[(c,r) for c in range(5) for r in range(5) if (c+r)%2==0]
    for a,d in zip(ax,(.25,.4,.6,.8,1.0,1.6)):
        n=9000; im=np.zeros((130,130))
        for c,r in Q:
            u=(rng.random(n)-.5); v=(rng.random(n)-.5); lx,ly=(LED[:2] if (c+r)%2==0 else LED[1::-1]); q=np.sqrt(rng.random(n))*d/2*1.033; w=rng.random(n)*6.283; x=(c-2)*PITCH+u*lx+q*np.cos(w); y=(r-2)*PITCH+v*ly+q*np.sin(w); np.add.at(im,(np.clip(((y+3.2)/6.4*130).astype(int),0,129),np.clip(((x+3.2)/6.4*130).astype(int),0,129)),d*d)
        g=sky.soft(im,.9); a.imshow((g/np.percentile(g,98.5)).clip(0,1)**.8,cmap='gray',vmin=0,vmax=1); a.set_title(f'{d} mm'+(' (not used)' if d>1 else ''),fontsize=12.5,color=INK); a.axis('off')
    f.suptitle('What star holes of different size draw on the ceiling, when every other LED is lit',fontsize=13.5,y=1.06); save(f,'optics.png')
def fig_wiring():
    f,a=plt.subplots(figsize=(14.5,7))
    def bx(x,y,w,h,t,c='#efe9da'): a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.02,rounding_size=.12',fc=c,ec=INK,lw=1.1)); a.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=11.5)
    def ar(p,q,t='',dy=.16,c=INK): a.annotate('',q,p,arrowprops=dict(arrowstyle='-|>',color=c,lw=1.5)); t and a.text((p[0]+q[0])/2,(p[1]+q[1])/2+dy,t,ha='center',fontsize=10.5,color=c)
    for x,w,c,t in((0,3.5,'#e4eaee','power arm of the stand'),(3.9,7.5,'#eef0e2','LED board, inside the ball'),(11.8,2.5,'#f4e3d8','skin')): a.add_patch(Rectangle((x,.2),w,6.4,fc=c,ec='none')); a.text(x+w/2,6.3,t,ha='center',fontsize=13)
    bx(.3,4.6,2.8,1.0,'USB-C (J3)\n5 V, 500 mA at most'); bx(.3,3.0,2.8,1.0,'fuse F1 0.75 A\nspark guard U9'); bx(.3,1.2,2.8,1.1,'spring pins J4\nGND, D+, D−, 5 V'); ar((1.7,4.6),(1.7,4.0)); ar((1.7,3.0),(1.7,2.3))
    bx(4.2,1.2,2.2,1.1,'gold fingers\nfour sides, both ends'); ar((3.1,1.75),(4.2,1.75),'dropped\nin',.12); bx(4.2,2.9,2.2,.95,'diodes D1 to D4\njoin the 5 V'); ar((5.3,2.3),(5.3,2.9)); bx(4.2,4.5,2.2,.95,'3.3 V (U6)'); ar((5.3,3.85),(5.3,4.5))
    bx(7.2,1.2,1.8,3.1,'chip U5\nSTM32F042\n\nrules, touch,\nUSB'); ar((6.4,1.75),(7.2,1.75),'which\nside?',.12); ar((6.4,4.8),(7.2,4.1)); bx(9.6,3.6,1.6,2.2,'LED drivers\nU1 to U4,\none for\neach side'); ar((9.0,3.9),(9.6,4.2),'I²C',.2); ar((6.4,3.4),(9.6,5.3),'5 V',.15,C4[0]); bx(9.6,1.0,1.6,1.9,'sockets J1, J2\nspark guards\n2.2 kΩ'); ar((9.6,2.0),(9.0,2.0),'8 lines',.12); bx(12.0,1.0,2.1,1.9,'8 touch areas\nP0 to P3\nM0 to M3'); ar((12.0,1.95),(11.2,1.95),'tongue',.12); bx(12.0,3.6,2.1,2.2,'1,601 star holes'); ar((11.2,4.7),(12.0,4.7),'light',.14,GOLD); a.set_xlim(-.1,14.4); a.set_ylim(.1,6.8); a.axis('off'); save(f,'wiring.png')
def fig_games():
    f,ax=plt.subplots(4,6,figsize=(13,9.4)); E=lambda *q:{(c,r):b for c,r,b in q}; S=[('Snake\n(Japan)',[E((2,2,1)),E((2,2,1),(4,2,.35)),E((4,2,1),(3,2,.75),(1,3,.35)),E((0,2,1),(4,2,.75),(3,2,.75),(1,3,.35)),E(*[(c,r,.75) for r in range(3) for c in range(5)],(2,3,1),(4,4,.35)),E(*[(c,r,1) for r in range(5) for c in range(5)])],['just a night sky','touch: food appears','it eats and grows','the edges are joined','15 cells','25 cells: full bloom']),
     ('Stars out\n(Spain)',[E((2,2,1)),E((2,2,1),(1,1,.55),(0,2,.55),(1,2,.55),(1,3,.55),(2,3,.55),(3,3,.55),(4,3,.55),(3,4,.55),(3,2,.55)),E((1,2,1),(1,1,.55),(0,2,.55),(2,2,.55),(1,3,.55),(2,3,.55),(3,3,.55),(4,3,.55),(3,4,.55),(3,2,.55)),E((1,2,.2),(2,3,.55),(3,3,.55),(4,3,.55),(3,4,.55),(3,2,.55)),E((3,3,.2)),{}],['just a night sky','you are the bright cell','touch a side: move','both hands: turn over','once more','all out: dark']),
     ('Ping-pong\n(Brazil)',[E((2,2,1)),E((2,1,1),(1,4,.45),(2,4,.45)),E((3,3,1),(3,4,.45),(4,4,.45)),E((2,2,1),(3,4,.45),(4,4,.45)),E((4,2,1),*[(k,0,.14) for k in(1,2,3)],*[(k,4,.14) for k in(1,2,3)],*[(0,k,.14) for k in(1,2,3)],*[(4,k,.4) for k in(1,2,3)]),E(*[(c,4-r,1) for r in range(2) for c in range(5)],(0,2,1),(1,2,1))],['just a night sky','the bar hits it back','touch left or right','back it goes','family: 2P, your ball','12 hits: the score']),
     ('Dodge\n(New Zealand)',[E((2,2,1)),E((2,4,1),(1,0,.42),(3,0,.42)),E((2,4,1),(2,2,.42),(4,2,.42)),E((1,4,1),(2,3,.42),(4,3,.42),(0,0,.42)),E((2,2,1),(4,0,.42),(4,1,.42),(4,3,.42)),E(*[(c,4-r,1) for r in range(3) for c in range(5)],(0,1,1))],['just a night sky','stars fall','watch out','you move to the left','family: from all sides','16 rows: the score'])]
    for i,(t,fr,cp) in enumerate(S):
        for j,(e,c) in enumerate(zip(fr,cp)):
            a=ax[i][j]; a.add_patch(Rectangle((-.6,-.6),5.2,5.2,fc='#0c0d13'))
            for y in range(5):
                for x in range(5): b=e.get((x,y),0); a.add_patch(Rectangle((x-.36,4-y-.36),.72,.72,fc=(1,.95,.82) if b else '#1b1d26',alpha=b if b else 1))
            a.set_xlim(-.7,4.7); a.set_ylim(-.7,4.7); a.set_aspect('equal'); a.axis('off'); a.set_title(c,fontsize=11,pad=4,color=INK); j==0 and a.text(-1.5,2,t,rotation=90,ha='center',va='center',fontsize=12.5)
    f.subplots_adjust(hspace=.28,wspace=.06); save(f,'games.png')
if __name__=='__main__':
    for n in(sys.argv[1:] or [k[4:] for k in list(globals()) if k.startswith('fig_')]): globals()['fig_'+n]()
