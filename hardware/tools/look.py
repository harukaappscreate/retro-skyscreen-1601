# Pictures of the finished boards, made from the KiCad files: black paint, copper under the paint, gold, white print, bare board, holes.
# python3 look.py lamp|skin|stand [dots per mm]  ->  /tmp/sky_<board>_front.png, _back.png (the back as seen through the board, from the front) and _k.npy: 0 nothing, 1 paint, 2 copper under paint, 3 gold, 4 print, 5 bare board
import subprocess, sys, os, numpy as np, cv2, design as d, ezdxf, pcbnew
k=sys.argv[1]; Z=float(sys.argv[2]) if len(sys.argv)>2 else 10; N=d.NAME+{'lamp':'','skin':'-skin','stand':'-stand'}[k]; P='../'+N; T=pcbnew.ToMM
b=pcbnew.LoadBoard(P+'.kicad_pcb'); bb=b.GetBoardEdgesBoundingBox(); w_=.05; X0,Y0=T(bb.GetX())+w_/2,T(bb.GetY())+w_/2; PW,PH=T(bb.GetWidth())-w_,T(bb.GetHeight())-w_; W,H=round(PW*Z),round(PH*Z)
def layer(n):
    o=f'/tmp/l_{k}_{n}.svg'; subprocess.run(['kicad-cli','pcb','export','svg',P+'.kicad_pcb','-l',n+',Edge.Cuts','-o',o,'--page-size-mode','2','--exclude-drawing-sheet','--black-and-white'],capture_output=True)
    subprocess.run(['rsvg-convert','--unlimited','-w',str(W),'-h',str(H),'-b','white','-o',o[:-3]+'png',o],check=True); a=255-cv2.imread(o[:-3]+'png',0); os.remove(o); os.remove(o[:-3]+'png'); return a.astype(np.float32)/255
if k=='lamp': LL=[(1,np.array([[0,0],[W*16,0],[W*16,H*16],[0,H*16]],np.int32))]
else:
    oy=PH if k=='stand' else -Y0+110; ox=0 if k=='stand' else 115-X0; LL=[]
    for e in ezdxf.readfile(d.D+f'{k}.dxf').modelspace().query('LWPOLYLINE[layer=="EDGE"]'): pts=np.array([[(x+ox)*Z*16,(oy-y)*Z*16] for x,y,*_ in e.get_points()]).round().astype(np.int32); LL.append((abs(cv2.contourArea(pts.astype(np.float32))),pts))
M=np.zeros((H,W),np.uint8); [cv2.fillPoly(M,[p],255 if i==0 else 0,cv2.LINE_AA,4) for i,(a,p) in enumerate(sorted(LL,key=lambda q:-q[0]))]
for f in b.GetFootprints():
    for a in f.Pads():
        r=a.GetDrillSize()
        if r.x and k!='lamp': c=a.GetPosition(); cv2.ellipse(M,(round((T(c.x)-X0)*Z*16),round((T(c.y)-Y0)*Z*16)),(round(T(r.x)*Z*8),round(T(r.y)*Z*8)),-a.GetOrientation().AsDegrees(),0,360,0,-1,cv2.LINE_AA,4)
C=dict(paint=(24,25,27),under=(38,40,43),gold=(222,176,92),bare=(150,132,84),silk=(236,236,232)); ed=layer('Eco1.User')
mix=lambda a,b,m:a*(1-m[...,None])+np.array(b,np.float32)*m[...,None]; m=M.astype(np.float32)/255
for s,n in(('F','front'),('B','back')):
    cu,ma,si=(np.clip(layer(s+x)-ed,0,1) for x in('.Cu','.Mask','.Silkscreen')); a=np.zeros((H,W,3),np.float32)+C['paint']; a=mix(a,C['under'],cu); g=np.zeros_like(a)+C['bare']; g=mix(g,C['gold'],cu); a=a*(1-ma[...,None])+g*ma[...,None]; a=mix(a,C['silk'],si*(1-ma)); a=a*m[...,None]
    cv2.imwrite(f'/tmp/sky_{k}_{n}.png',a[...,::-1].clip(0,255).astype(np.uint8)); np.save(f'/tmp/sky_{k}_{n}_k.npy',np.uint8(np.where(m<.5,0,np.where(ma>.5,np.where(cu>.5,3,5),np.where(si>.5,4,np.where(cu>.5,2,1))))))
print(k,W,H,'size %.2f x %.2f mm'%(PW,PH))
