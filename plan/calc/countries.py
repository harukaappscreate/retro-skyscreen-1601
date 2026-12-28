"""Which four places can be on top of one square bar?  A square bar has four faces at right angles, so the four tops are T1, T2, -T1, -T2.
Finds the turn of the globe that keeps every top as near as possible to its country (0 = inside it)."""
import json,sys,numpy as np
from scipy.optimize import minimize
from shapely.geometry import shape
def v(la,lo): la,lo=np.radians(la),np.radians(lo); return np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)
def ll(p): p=p/np.linalg.norm(p); return round(float(np.degrees(np.arcsin(p[2]))),1),round(float(np.degrees(np.arctan2(p[1],p[0]))),1)
F={f['properties']['ADM0_A3']:shape(f['geometry']) for f in json.load(open(sys.argv[1]))['features']}
def main(c,box=None):
    """outline points of the large parts of a country; box = lon0,lat0,lon1,lat1"""
    from shapely.geometry import box as B
    g=F[c].intersection(B(*box)) if box else F[c]; P=[]
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.area>1.0: P+=list(p.segmentize(.25).exterior.coords)
    P=np.array(P); return g,v(P[:,1],P[:,0])
C=dict(JPN=main('JPN',(129,30,146,46)),BRA=main('BRA'),AUS=main('AUS',(110,-45,155,-9)),USA=main('USA',(-126,24,-66,50)),ESP=main('ESP',(-10,35.5,4.5,44)),NZL=main('NZL',(165,-48,179.9,-34)))
from shapely.geometry import Point
def off(c,t):
    g,P=C[c]; la,lo=ll(t)
    if g.contains(Point(lo,la)): return 0.
    return float(np.degrees(np.arccos(np.clip(P@t,-1,1)).min()))
def frame(q):
    a,b,c=q; ca,sa,cb,sb,cc,sc=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(c),np.sin(c)
    return np.array([[ca*cb,ca*sb*sc-sa*cc,ca*sb*cc+sa*sc],[sa*cb,sa*sb*sc+ca*cc,sa*sb*cc-ca*sc],[-sb,cb*sc,cb*cc]])
def best(names):
    def cost(q): M=frame(q); T=(M[:,0],M[:,1],-M[:,0],-M[:,1]); e=[off(c,t) for c,t in zip(names,T)]; return max(e)+.05*sum(e)
    r=min((minimize(cost,s,method='Nelder-Mead',options=dict(maxiter=500,xatol=1e-3,fatol=1e-2)) for s in np.random.default_rng(2).uniform(-3.2,3.2,(14,3))),key=lambda r:r.fun)
    M=frame(r.x); T=(M[:,0],M[:,1],-M[:,0],-M[:,1]); return [(c,ll(t),round(off(c,t),1)) for c,t in zip(names,T)],ll(M[:,2])
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    S=[('JPN','USA','BRA','AUS'),('JPN','AUS','BRA','USA'),('JPN','ESP','BRA','NZL'),('JPN','USA','BRA','NZL'),('JPN','NZL','BRA','ESP')]
    with ProcessPoolExecutor(4) as ex:
        for s,(r,n) in zip(S,ex.map(best,S)): print(s,'worst',max(x[2] for x in r),r,'axle',n)
