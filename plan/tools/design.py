"""Every number of the design in one place.  mm, degrees."""
import numpy as np
def vec(la,lo): la,lo=np.radians(la),np.radians(lo); return np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)
def latlon(p): p=np.asarray(p,float); p=p/np.linalg.norm(p,axis=-1,keepdims=True); return np.degrees(np.arcsin(p[...,2])),np.degrees(np.arctan2(p[...,1],p[...,0]))
# ---- the globe on its bar: X = the bar, tops of the four faces are T[0..3], at right angles
BALL=120.0; R=BALL/2; SKIN=0.24                     # flex 0.11 + clear adhesive 0.13
TOP_JP=(34.4,129.3)                                 # Tsushima, Japan
SPAIN=(43.0,-5.0)                                   # wanted; turned to be square to Japan
T0=vec(*TOP_JP); t=vec(*SPAIN); T1=t-(t@T0)*T0; T1/=np.linalg.norm(T1)
AX=np.cross(T0,T1)                                  # the bar: +X end
FACES=[('JP',T0),('ES',T1),('BR',-T0),('NZ',-T1)]   # roll 0, 90, 180, 270 degrees about +X
# ---- skin
N=24; STEP=15.0; PH0=7.5                            # petal k has its middle at roll 7.5+15k, slits at multiples of 15
CAP=15.0; CAP_LONG=12.0                             # slits end this many degrees from the bar; the 4 slits between touch areas go further in
JOINT=0                                             # petal that joins the two flowers (roll 7.5: next to Japan)
SLIT=.15; HOLE_BAR=16.0
DRILLS=[.25,.3,.35,.4,.5,.6,.7,.8,1.0]; DMAX=1.0; RING=.15; EDGE=.40; WEB=.30; BORDER=.30; MAG=5.0
# ---- lamp
BAR=10.0; STIFF=.2; GLUE=.1; FLEX=.11; LED=(.6,.3,.15)
Z_LED=BAR/2+STIFF+GLUE+FLEX+LED[2]                  # light comes from here, above the middle of the ball
PITCH=.8; I_LED=.0147                               # A
CD_10=.6; CD=.85                                    # candela of one LED: at 10 mA as in GLOBE 1601, at 14.7 mA (both estimated from 80 mcd at 1 mA)
CEIL=1700.0                                         # middle of the ball to the ceiling
