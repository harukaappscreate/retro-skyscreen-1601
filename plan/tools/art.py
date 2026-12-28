"""Print of the boards: gold (bare copper with ENIG) and white, as pictures for the drawings and as data/art.json for KiCad.  The title is left open."""
import json,math,sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); G={}
def font():
    enc=None;rows=None
    for l in open(H+'/haruka_apps_8.bdf',encoding='utf-8',errors='ignore'):
        w=l.split()
        if not w: continue
        if w[0]=='ENCODING': enc=int(w[1])
        elif w[0]=='DWIDTH': dw=int(w[1])
        elif w[0]=='BBX': bx=list(map(int,w[1:5]))
        elif w[0]=='BITMAP': rows=[]
        elif w[0]=='ENDCHAR': G[enc]=(dw,bx,rows);rows=None
        elif rows is not None: rows.append(int(w[0],16)<<(32-4*len(w[0])))
font()
def text(s,h,x,y,turn=0,anchor='c'):
    """pixel letters as squares: list of (cx,cy,size); h = height of 8 pixels in mm"""
    p=h/8; o=[]; cx=0
    for c in s:
        dw,(bw,bh,bx,by),rows=G.get(ord(c),G[32]); 
        for r,v in enumerate(rows):
            for b in range(bw):
                if v>>(31-b)&1: o.append((cx+bx+b+.5,by+bh-1-r+.5))
        cx+=dw
    off=cx/2 if anchor=='c' else 0; a=math.radians(turn); return [(round(x+((u-off)*math.cos(a)-(v-3.5)*math.sin(a))*p,3),round(y+((u-off)*math.sin(a)+(v-3.5)*math.cos(a))*p,3),round(p,3),turn) for u,v in o]
J=json.load(open('data/geometry.json'))
def ring(r,n=180): return [(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n+1)]
def rot(P,a): a=math.radians(a); return [(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)) for x,y in P]
A=dict(base=dict(gold_lines=[],gold_fill=[],white=[]),arm=dict(gold_lines=[],gold_fill=[],white=[]),collar=dict(gold_lines=[],gold_fill=[],white=[]))
B=A['base']; s=58.5; B['gold_lines']+=[*[dict(w=.6,p=rot([(s,-44),(s,44)],90*k)) for k in range(4)],dict(w=.25,p=ring(44)),dict(w=.25,p=ring(42.6))]
for k in range(4):
    a=-90+90*k; 
    B['gold_fill'].append(rot([(20,-7),(32,-7),(39,0),(32,7),(20,7)],a)); B['gold_fill'].append(rot([(-7.5,-7),(18,-7),(18,7),(7.5,7)],a) if 0 else rot([(7.2,-6.8),(18,-6.8),(18,6.8),(7.2,6.8)],a))
    c=rot([(51.5,0)],a)[0]; B['white']+=[dict(t=f'{k+1}P',h=5.2,x=round(c[0],2),y=round(c[1],2),turn=(a+90))]
B['white']+=[dict(t='INSERT PLANET TO START',h=2.6,x=0,y=-46.6,turn=0),dict(t='1,601 SCREENS   1 TO 4 PLAYERS   0 TVS',h=1.9,x=0,y=46.6,turn=180)]
M=A['arm']; M['gold_fill']+=[[(-5,44),(5,44),(0,37)],]; M['gold_lines']+=[dict(w=.4,p=[(-11.5,6),(-11.5,68)]),dict(w=.4,p=[(11.5,6),(11.5,68)])]; M['white']+=[dict(t='INSERT PLANET',h=3.0,x=-6.6,y=34,turn=90)]
C=A['collar']; C['gold_lines']+=[dict(w=.4,p=ring(12.6))]
for v in A.values():
    for w in v['white']: w['pixels']=text(w['t'],w['h'],w['x'],w['y'],w['turn'])
A['note']='mm, seen from the front.  base: middle of the plate = 0,0, 1P side is at -y.  arm: x across, y up from the table, print on the outer face.  white: haruka_apps_8 pixel letters, each square of size p.  The title is not here: put it on the base under the ball when the name is chosen.'
if __name__=='__main__':
    json.dump(A,open('data/art.json','w'),separators=(',',':'))
    S=20
    def pic(name,x0,y0,x1,y1,col=(17,18,23)):
        w,h=int((x1-x0)*S),int((y1-y0)*S); im=Image.new('RGB',(w,h),col); m=Image.new('RGB',(w,h),(0,115,0)); d,e=ImageDraw.Draw(im),ImageDraw.Draw(m); P=lambda p:[((x-x0)*S,(y1-y)*S) for x,y in p]
        for f in A[name]['gold_fill']: d.polygon(P(f),fill=(214,172,72)); e.polygon(P(f),fill=(255,70,0))
        for l in A[name]['gold_lines']: d.line(P(l['p']),fill=(214,172,72),width=max(2,int(l['w']*S)),joint='curve'); e.line(P(l['p']),fill=(255,70,0),width=max(2,int(l['w']*S)),joint='curve')
        for t in A[name]['white']:
            for x,y,p,a in t['pixels']: q=p/2; d.polygon(P([(x+u*q*math.cos(math.radians(a))-v*q*math.sin(math.radians(a)),y+u*q*math.sin(math.radians(a))+v*q*math.cos(math.radians(a))) for u,v in((1,1),(-1,1),(-1,-1),(1,-1))]),fill=(232,230,222))
        im.save(f'tex/{name}_c.png'); m.save(f'tex/{name}_m.png'); return im
    a=pic('base',-62,-62,62,62); pic('arm',-14,0,14,77); pic('collar',-13.5,-13.5,13.5,13.5); a.resize((800,800),Image.LANCZOS).save('/tmp/base.png')
