"""Star holes from the drill file, and where each of them throws its picture.  Run from the top folder:  python3 plan/tools/rays.py"""
import json,sys,os,re,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from design import *
J=json.load(open('data/flat-pattern.json')); XS=np.pi*R
def drill(f):
    T={};c=None;o=[]
    for l in open(f):
        m=re.match(r'T(\d+)C([\d.]+)',l); 
        if m: T[m[1]]=float(m[2]); continue
        m=re.match(r'T(\d+)\s*$',l)
        if m: c=T.get(m[1]); continue
        m=re.match(r'X(-?[\d.]+)Y(-?[\d.]+)',l)
        if m: o.append((float(m[1]),float(m[2]),c))
    return np.array(o)
def ball(x,y):
    s=x>XS/2; x=np.where(s,XS-x,x); r=np.hypot(x,y); a=np.degrees(np.arctan2(y,x)); k=np.floor(a/STEP+.5); da=np.radians(a-k*STEP); th=r*np.cos(da)/R; u=r*np.sin(da)/(R*np.sin(th)); lo=np.radians(PH0+k*STEP)+u; la=np.where(s,-1,1)*(np.pi/2-th)
    return np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)
def stars(f='data/stars.drl'): d=drill(f); return ball(d[:,0],d[:,1]),d[:,2]
def cast(P,k,H=CEIL):
    """where the light of each hole meets the ceiling with face k on top: x along the bar, y = top x bar, and how much the picture is enlarged"""
    a=np.radians(90*k); up=np.array([np.cos(a),np.sin(a),0]); X=np.array([0,0,1.]); Y=np.cross(up,X); z=R*(P@up); ok=z>Z_LED+4; s=(H-Z_LED)/np.where(ok,z-Z_LED,1); return np.stack([R*(P@X)*s,R*(P@Y)*s],-1),s-1,ok
def free(k,q,m,ok,D):
    """pictures that no other picture touches"""
    w=m*(4*PITCH+.45); i=np.nonzero(ok&(np.hypot(*q.T)<CEIL*1.3))[0]; d=np.abs(q[i][:,None]-q[i][None]).max(-1); np.fill_diagonal(d,1e9); lim=(w[i][:,None]+w[i][None])/2; return i[(d>lim).all(1)]
if __name__=='__main__':
    P,D=stars(); print('stars from the drill file',len(D))
    for k in range(4):
        q,m,ok=cast(P,k); f=free(k,q,m,ok,D); f=[i for i in f if .35<=D[i]<=.8]; r=np.hypot(*q[f].T); print(FACES[k][0],'over the horizon',int((P@np.array([np.cos(np.pi/2*k),np.sin(np.pi/2*k),0])>0).sum()),'| on the ceiling within 50 deg',int((ok&(np.hypot(*q.T)<CEIL*1.19)).sum()),'| clean pictures',len(f),'| the one nearest to the middle:',int(r.min()),'mm away')
