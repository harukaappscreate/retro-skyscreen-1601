# The print on the lamp board. Names of the parts find a free place by themselves.
from shapely.geometry import box, Point, Polygon
from shapely.ops import unary_union
from words import text
from design import CITY, TOP, FACES, FY, TITLE, REV
def words(q,d,vias):
    o=[]; P=[p for p in d.PARTS if p['board']=='lamp']; pads=unary_union([q.home('lamp',k['poly']) for p in P for k in p['pads']]).buffer(.15); body=unary_union([q.home('lamp',p['court']) for p in P if p['kind']!='LED']); led=unary_union([box(-3.5,y-3.5,3.5,y+3.5) for y in FY]); fid=unary_union([Point(x,y).buffer(1.2) for x in(-45,42.5) for y in(FY[0],FY[3])]); flat=unary_union([f.buffer(-.25) for f in q.FACE]); no=unary_union([pads,led,fid])
    def put(x,y,t,h,a='m'): g=text(x,y,t,h,a); assert flat.contains(g.envelope) and not g.envelope.intersects(unary_union([no,body])),(t,x,y); o.append(g)
    for k,f in enumerate(FACES):
        w=2.2 if k in(0,3) else 1.3; put(-38,FY[k]+w,CITY[f].upper()+' SIDE',1.4); put(-38,FY[k]-w-.1,'DOWN = '+TOP[f].upper()+' UP',1.1)
    put(25.5,FY[3]+1.1,TITLE,1.25)
    put(25.5,FY[3]-1.4,'REV '+REV+' HARUKA_APPS 2026',1.1); put(60.4,FY[3]+1.1,'DESIGNED WITH AI',1.05); put(60.4,FY[3]-1.4,'NOT TESTED',1.1)
    miss=[]
    for p in sorted(P,key=lambda p:-p['court'].area):
        if p['kind']=='LED' or p['ref'][0]=='J' and len(p['ref'])==3: continue
        b=q.home('lamp',p['court']).bounds; t=p['ref']; h=1.05; w=(len(t)*8-1)*h/7; done=0; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2; taken=unary_union([no,body,*[g.envelope.buffer(.2) for g in o]])
        for dd in(.0,.3,.7,1.2,1.8,2.5):
            for x,y in((cx,b[3]+h/2+.1+dd),(cx,b[1]-h/2-.1-dd),(b[2]+w/2+.15+dd,cy),(b[0]-w/2-.15-dd,cy),(b[2]+w/2+.15+dd,cy+.6),(b[0]-w/2-.15-dd,cy-.6)):
                g=text(x,y,t,h); e=g.envelope
                if flat.contains(e) and not e.intersects(taken): o.append(g); done=1; break
            if done: break
        if not done: miss.append(t)
    print('names without a place',miss); return unary_union(o)
