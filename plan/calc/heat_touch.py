"""Heat, light, touch: simple sums with every guess in view."""
import sys; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../tools')); from design import *
e0=8.854e-12
print('--- light, one lit LED, straight up on a ceiling %.1f m above the middle of the ball'%(CEIL/1000))
g=np.linspace(-1.2,1.2,601); X,Y=np.meshgrid(g,g); H=CEIL-Z_LED; hole=R-Z_LED; M=(H-hole)/hole
def cover(d,z=0): r=d/2*(CEIL-z)/(CEIL-R); on=(abs(X)<=LED[0]/2)&(abs(Y)<=LED[1]/2); return (on&(X*X+Y*Y<=r*r)).sum()/on.sum()
for d in DRILLS: 
    old=min(d,1.6); print(f'hole {d:4.2f}: {CD/(H/1000)**2*cover(d,Z_LED):.3f} lx   RETRO GLOBE 1601 {CD_10/(CEIL/1000)**2*cover(old):.3f} lx   dot {M*LED[0]+d*H/hole:.0f} x {M*LED[1]+d*H/hole:.0f} mm')
print('step between dots %.1f mm, picture %.0f mm'%(M*PITCH,M*(4*PITCH+.45)))
for a in(20,35,50): th=np.radians(a); c=R*np.cos(th)-Z_LED; m=(CEIL-R*np.cos(th))/c; print(f'  {a} deg from straight up: picture {m*(4*PITCH+.45):.0f} mm, light x{(np.cos(np.arctan2(R*np.sin(th),c))**4)*1.0:.2f} (lamp taken as equally bright in all directions x cos)')
print('--- current and heat')
for n,k in((1,1),(9,1),(25,1),(25,.6)):
    I=n*I_LED*k; vled=2.95; usb=5.0; vd=.35; P=I*usb+.03*usb; pl=n*I_LED*k*vled; pc=I*(usb-vd-vled)
    out=1/(9*4*np.pi*.0605**2); ins=1/(1/(1/(10*.043*.12))+1/(1/(10*.043*.03)+.045/(45*1e-4))); film=50e-6/(.2*36e-6)+100e-6/(.2*36e-6)
    print(f'{n:2d} LEDs x{k}: {I*1000+30:.0f} mA from USB, {P:.2f} W, LEDs {pl:.2f} W, driver {pc:.2f} W | ball wall +{P*out:.0f}, bar +{P*(out+ins):.0f}, LED spot +{P*(out+ins)+pl*film:.0f} deg over the room')
print('--- touch'); A=53.8e-4; slit=2*.078+.0785*np.pi/4; self_=4*np.pi*e0*.06/8*1.8; mut=e0*2/np.pi*np.log(4*30/.35)*slit
line=e0*3.4*.15e-3*75e-3/25e-6; print(f'one area {A*1e4:.0f} cm2: to the air {self_*1e12:.0f} pF, to its neighbours {mut*1e12:.0f} pF, line and tail {line*1e12:.0f}+4 pF, chip 5 pF, sum {(self_+mut+line+9e-12)*1e12:.0f} pF')
for h in(5,30): c=1/(1/(e0*3.2*h*1e-4/50e-6)+1/120e-12); print(f'  hand on {h} cm2 through 50 um: {e0*3.2*h*1e-4/50e-6*1e12:.0f} pF to the hand; with 120 pF from body to ground: +{c*1e12:.0f} pF; with a battery pack (body to device 40 pF): +{1/(1/(e0*3.2*h*1e-4/50e-6)+1/40e-12)*1e12:.0f} pF')
print('--- magnet and springs')
import itertools
def pull(gap,a=10e-3,b=3e-3,h=3e-3,Br=1.28,n=(20,6)):
    """force of a block magnet on thick iron: image method, sheets of charge"""
    s=Br/(4*np.pi*1e-7); q=s*a*b/(n[0]*n[1]); xs=(np.arange(n[0])+.5)/n[0]*a; ys=(np.arange(n[1])+.5)/n[1]*b; P=np.array([(x,y) for x in xs for y in ys]); F=0
    for z1,s1 in((0,1),(h,-1)):
        for z2,s2 in((0,-1),(h,1)): dz=2*gap+z1+z2; d=P[:,None]-P[None]; r2=(d**2).sum(-1)+dz*dz; F+=-s1*s2*(q*q*4*np.pi*1e-7/(4*np.pi)*dz/r2**1.5).sum()
    return F
for g_ in(.3,.5,.7,1.,1.5): print(f'  gap {g_} mm: {pull(g_*1e-3):.2f} N')
m=dict(bar=7.85e-3*100*150,ball=4*np.pi*59**2*2*1.19e-3,skin=22,lamp=14,collars=4); print('  weight',{k:round(v) for k,v in m.items()},'sum %.0f g, %.2f N on each end'%(sum(m.values()),sum(m.values())*9.81e-3/2))
