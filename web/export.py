"""Writes web/src/data.json: the stars, the pieces, the places of the parts, and pictures of the boards, taken from the finished KiCad files.   python3 export.py   (KiCad 7, rsvg-convert, OpenCV; run hardware/tools/make_all.sh first)"""
import sys,os,json,base64,subprocess,math,csv,numpy as np,cv2
H=os.path.dirname(os.path.abspath(__file__))+'/'; R=H+'../'; D=R+'data/'; GEO=json.load(open(D+'geometry.json')); J=json.load(open(D+'flat-pattern.json')); ST=json.load(open(D+'stand.json'))
def pic(board,side,z,q):                                                # picture of a board: z dots per mm in KiCad, made smaller afterwards
    n,(k,w)=board,z; im=cv2.imread(f'/tmp/sky_{n}_{side}.png'); im=cv2.resize(im,(w,round(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA); e=cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])[1]; return 'data:image/webp;base64,'+base64.b64encode(e).decode()
Z=dict(skin=(10,3072),lamp=(24,1800),stand=(12,1944))
for k,(z,w) in Z.items(): subprocess.run([sys.executable,'look.py',k,str(z)],cwd=R+'hardware/tools',check=True,stdout=subprocess.DEVNULL)
pics=dict(skin=pic('skin','front',Z['skin'],82),skinB=pic('skin','back',(10,1536),70),lamp=pic('lamp','front',Z['lamp'],84),stand=pic('stand','front',Z['stand'],84),standB=pic('stand','back',(12,1400),74))
M=np.array(J['frame']); drills=[.25,.3,.35,.4,.5,.6,.7,.8,1.0]; rows=list(csv.DictReader(open(D+'star-holes.csv'))); la,lo=(np.radians([float(r[k]) for r in rows]) for k in('lat','lon')); P=np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)@M.T
size=''.join(str(drills.index(round(float(r['drill_mm']),2))) for r in rows)
# ---- one picture that is easy to read, near the middle of the ceiling, for each country: far from other bright ones
sys.path[:0]=[R+'plan/tools']; import design as d
focus=[]
for k in range(4):
    a=math.pi/2*k; up=P@np.array([math.cos(a),math.sin(a),0]); t=P@np.array([math.sin(a),-math.cos(a),0]); b=P[:,2]; ok=up*60>d.Z_LED+9; s=(d.CEIL-d.Z_LED)/np.where(ok,up*60-d.Z_LED,1); X=np.stack([b*60*s,t*60*s],-1); dr=np.array([drills[int(c)] for c in size]); half=(s-1)*2.0; best=None
    for i in np.where(ok&(np.hypot(*X.T)<1000)&(dr>=.35)&(dr<=.8))[0]:
        gap=np.abs(X-X[i]).max(1)-(half+half[i]); gap[i]=1e9; gap=np.where(ok,gap,1e9); score=min(gap.min(),25)-np.hypot(*X[i])*.03+dr[i]*30
        if best is None or score>best[0]: best=(score,i)
    focus.append(int(best[1])); print('country',k,'star',rows[best[1]]['hip'],'hole',dr[best[1]],'at',X[best[1]].round(),'gap',round(best[0]))
def rings(g): return [[round(v,2) for q in r[:-1] for v in q] for r in g]
S=GEO['stand']; pieces={k:rings(S[k]) for k in('base','arm','arm_inner','rib','collar')}
bdf=open(R+'plan/tools/haruka_apps_8.bdf').read().split('STARTCHAR ')[1:]; font={}
for c in bdf:
    L=c.split('\n'); e=int(next(l for l in L if l.startswith('ENCODING')).split()[1]); bb=list(map(int,next(l for l in L if l.startswith('BBX')).split()[1:])); i=L.index('BITMAP')+1; font[chr(e)]=(bb,[int(l,16) for l in L[i:i+bb[1]]],int(next(l for l in L if l.startswith('DWIDTH')).split()[1]))
def dots(t):
    o=[]; x=0
    for ch in t:
        (w,h,ox,oy),rowsb,adv=font[ch]; n=(w+7)//8*8
        for j,v in enumerate(rowsb):
            for i in range(w):
                if v>>(n-1-i)&1: o.append((x+i+ox,-(oy+h-1-j)))
        x+=adv
    return o,x
t,w=dots('RETRO SKYSCREEN 1601'); y0=min(y for _,y in t); hh=max(y for _,y in t)-y0+1; title=f'<svg viewBox="0 0 {w} {hh}" role="img" aria-label="RETRO SKYSCREEN 1601"><path d="'+''.join(f'M{x} {y-y0}h.86v.86h-.86z' for x,y in t)+'"/></svg>'
json.dump(dict(R=d.R,zled=round(d.Z_LED,3),pitch=d.PITCH,led=d.LED[:2],ceil=d.CEIL,drills=drills,stars=base64.b64encode((np.round(P*32000)).astype('<i2').tobytes()).decode(),size=size,focus=focus,ph0=J['ph0'],leds=[[q['i'],q['j'],q['x'],q['y'],q['turn']] for q in GEO['lamp']['leds']],parts=[[q['ref'],q['face'],q['x'],q['y'],q['l'],q['w'],q['h']] for q in GEO['lamp']['parts']],lamp=[GEO['lamp']['size'],GEO['lamp']['face_y'],GEO['lamp']['flat'],GEO['lamp']['bend_radius'],GEO['lamp']['arc']],bar=[GEO['bar']['size'],GEO['bar']['length'],GEO['bar']['outside']],along=GEO['along_bar'],axle=S['axle_z'],pins=GEO['power_arm']['pins'],pieces=pieces,at=ST['pieces'],sheet=ST['size'],title=title,pics=pics),open(H+'src/data.json','w'),separators=(',',':'))
print('data.json %.2f MB'%(os.path.getsize(H+'src/data.json')/1e6),{k:len(v)//1000 for k,v in pics.items()})
