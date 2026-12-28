"""Rays through the real drill file: what the ceiling and the walls look like.  room(k,level) gives pictures of each surface.
Also checks the page: the same star must land in the same place there."""
import sys,os; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../tools')); from design import *; import rays as E
P,D=E.stars(); DI=np.sqrt(.5)
def room_dirs(k):
    a=np.pi/2*k; up=np.array([np.cos(a),np.sin(a),0]); X=np.array([0,0,1.]); Y=np.cross(up,X)
    b,t,z=P@X,P@Y,P@up; return np.stack([(b-t)*DI,(b+t)*DI,z],-1)           # room: x towards side 3, y towards side 0, z up
def leds():
    """LED (i,j) in the room frame, long side along x or y"""
    return [((i-2)*PITCH,(j-2)*PITCH,LED if (i+j)%2==0 else (LED[1],LED[0],0),i,j) for i in range(5) for j in range(5)]
class Room:
    """ceiling at height h, walls at x = +-wx and y = y0,y1; mm; origin = middle of the ball"""
    def __init__(s,k,h=2000.,wx=1900.,y0=-2300.,y1=1900.,floor=-400.,mm=2.5,n=70,dmin=0):
        s.k=k; rng=np.random.default_rng(4); Q=room_dirs(k); sel=(Q[:,2]*R>Z_LED+.6)&(D>=dmin); Q=Q[sel]; d=D[sel]; s.mm=mm
        s.box=(-wx,wx,y0,y1,floor,h); s.size=dict(ceil=(int((y1-y0)/mm),int(2*wx/mm)),back=(int((h-floor)/mm),int(2*wx/mm)),left=(int((h-floor)/mm),int((y1-y0)/mm)),right=(int((h-floor)/mm),int((y1-y0)/mm)))
        # one ray bundle per hole and LED; kept as sparse hits so that any picture can be summed at once
        N=len(d); t1=np.cross(Q,[0.123,.9,.2]); t1/=np.linalg.norm(t1,axis=1,keepdims=True); t2=np.cross(Q,t1); s.hits=[]
        for cx,cy,(lx,ly,*_),*_ in leds():
            rr=np.sqrt(rng.random((N,n)))*d[:,None]/2; f=rng.random((N,n))*2*np.pi; H=R*Q[:,None]+rr[...,None]*(np.cos(f)[...,None]*t1[:,None]+np.sin(f)[...,None]*t2[:,None]); S=np.stack([cx+lx*(rng.random((N,n))-.5),cy+ly*(rng.random((N,n))-.5),np.full((N,n),Z_LED)],-1); V=H-S; L=np.linalg.norm(V,axis=-1)
            # light: LED candela x cos, through the hole area seen from there
            flux=(d**2*np.pi/4)[:,None]*np.maximum((V*Q[:,None]).sum(-1)/L,0)/L**2*np.maximum(V[...,2]/L,0)/n                                                    # solid angle x candela(=1) -> lumen per ray
            with np.errstate(all='ignore'):
                T=np.stack([np.where(V[...,2]>0,(h-S[...,2])/V[...,2],1e9),np.where(V[...,1]>0,(y1-S[...,1])/V[...,1],1e9),np.where(V[...,0]<0,(-wx-S[...,0])/V[...,0],1e9),np.where(V[...,0]>0,(wx-S[...,0])/V[...,0],1e9),np.where(V[...,1]<0,(y0-S[...,1])/V[...,1],1e9)],-1)
            w=T.argmin(-1); X=S+V*T.min(-1)[...,None]; o={}
            for i,nm in enumerate(('ceil','back','left','right')):
                q=w==i; A=X[q]; hh,ww=s.size[nm]; u={'ceil':(A[:,0]+wx,y1-A[:,1]),'back':(A[:,0]+wx,h-A[:,2]),'left':(A[:,1]-y0,h-A[:,2]),'right':(y1-A[:,1],h-A[:,2])}[nm]; c=(u[0]/mm).astype(int); r=(u[1]/mm).astype(int); g=(c>=0)&(c<ww)&(r>=0)&(r<hh); o[nm]=(r[g]*ww+c[g],flux[q][g])
            s.hits.append(o)
    def image(s,out):
        """out[u*5+v] = brightness on the ceiling cell; result in lux for one LED of CD candela at 1"""
        im={}
        for nm,(hh,ww) in s.size.items():
            a=np.zeros(hh*ww)
            for (_,_,_,i,j),o in zip(leds(),s.hits):
                b=out[(4-i)*5+(4-j)]
                if b>0: np.add.at(a,o[nm][0],o[nm][1]*b)
            im[nm]=a.reshape(hh,ww)*CD/(s.mm/1000)**2
        return im
def soft(im,s=1.0):
    from scipy.ndimage import gaussian_filter; return gaussian_filter(im,s)
if __name__=='__main__':
    # the page against the rays: middle of the light of one hole and one LED
    worst=0; k=1; a=np.pi/2*k; Q=room_dirs(k); I=np.nonzero(Q[:,2]>.75)[0][::7]; ux,uy=np.cos(a),np.sin(a)
    for i in I:
        for cx,cy,_,li,lj in leds()[::6]:
            S=np.array([cx,cy,Z_LED]); V=R*Q[i]-S; X=S+V*(CEIL-Z_LED)/V[2]                                   # ray through the middle of the hole
            x,y,z=P[i]; up=(x*ux+y*uy)*R; s=(CEIL-Z_LED)/(up-Z_LED); bx,by=z*R*s,(x*uy-y*ux)*R*s; r,d=(bx-by)*DI,(bx+by)*DI; u,v=4-li,4-lj; page=np.array([r+(u-2)*PITCH*(s-1),d+(v-2)*PITCH*(s-1)]); worst=max(worst,np.hypot(*(page-X[:2])))
    print(f'page against rays: {len(I)} stars x 5 LEDs, largest difference {worst:.4f} mm on the ceiling')
    for k,(n,_) in enumerate(FACES):
        q,m,ok=E.cast(P,k); on=ok&(np.hypot(*q.T)<CEIL*np.tan(np.radians(50))); w=m*(4*PITCH+.45); I=np.nonzero(on)[0]; dd=np.abs(q[I][:,None]-q[I][None]).max(-1); np.fill_diagonal(dd,1e9); lim=(w[I][:,None]+w[I][None])/2; br=np.minimum(D[I],.6)**2; clean=(dd>lim).all(1); read=((dd>lim*.75)|(br[None]<br[:,None]*.6)).all(1)
        a=np.pi/2*k; print(n,'holes over the horizon',int((P@np.array([np.cos(a),np.sin(a),0])>0).sum()),'| on the ceiling within 50 deg',int(on.sum()),'| of those, touching no other picture',int(clean.sum()),'| easy to read',int(read.sum()))
    from PIL import Image
    r=Room(0,h=1700.); one=np.zeros(25); one[12]=1; c=r.image(one)['ceil']; c=soft(c,2); print('brightest dot %.2f lx, middle of all lit places %.3f lx'%(c.max(),np.median(c[c>.02])))
