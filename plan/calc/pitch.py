import sys; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../tools')); from design import *
print('tops',[(n,tuple(np.round(latlon(t),1))) for n,t in FACES],'bar',np.round(latlon(AX),1),np.round(latlon(-AX),1),'Z_LED',round(Z_LED,2))
M=(CEIL-Z_LED-R)/(R-Z_LED); print('one LED step on the ceiling, straight up: %.1f mm at pitch %.2f; whole picture %.0f mm'%(M*PITCH,PITCH,M*(4*PITCH+.45)))
# contrast: light in the middle of a dark cell between two lit ones, against the middle of a lit cell
g=np.linspace(-2,2,401); X,Y=np.meshgrid(g,g)
def spot(d,cx,cy,rot): # LED seen through a hole of d: share of the hole disc covered by the LED, at the point (0,0)
    r=d/2*(CEIL-Z_LED)/(CEIL-R); a,b=(LED[0]/2,LED[1]/2) if not rot else (LED[1]/2,LED[0]/2); disc=X*X+Y*Y<=r*r
    return (disc&(abs(X-cx)<=a)&(abs(Y-cy)<=b)).sum()/max(disc.sum(),1)
for p in (.7,.8):
    out=[]
    for d in DRILLS+[1.2,1.4,1.6]:
        # checkerboard of lit cells, dark cell in the middle: 4 neighbours lit
        dark=sum(spot(d,i*p,j*p,(i+j)%2) for i,j in((1,0),(-1,0),(0,1),(0,-1))); lit=spot(d,0,0,0)+sum(spot(d,i*p,j*p,0) for i,j in((1,1),(-1,1),(1,-1),(-1,-1)))
        out.append((d,round(dark/lit,2)))
    print('pitch',p,'gap between parts %.2f'%(p-.45),'dark/lit',out)
# how many pictures can be read: calc/sky.py
