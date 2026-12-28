# Letters as shapes: haruka_apps_8, my own pixel letters (MIT). The height is that of the capitals, 7 dots
import os, re
from shapely.geometry import box as sbox
from shapely.ops import unary_union
from shapely import affinity
G8={int(m[1]):m[2].split() for m in re.finditer(r'STARTCHAR.*?ENCODING (\d+).*?BITMAP\n(.*?)ENDCHAR',open(os.path.dirname(os.path.abspath(__file__))+'/haruka_apps_8.bdf').read(),re.S)}
def dots(t,h):
    """middle of the capitals at 0,0; y up"""
    u=h/7; w=len(t)*8*u-u; x0=-w/2; o=[]
    for k,ch in enumerate(t):
        for r,q in enumerate(G8[ord(ch)][:8]):
            v=int(q,16); n=len(q)*4; c=0
            while c<8:
                if v>>(n-1-c)&1:
                    e=c
                    while e<8 and v>>(n-1-e)&1: e+=1
                    a=x0+(k*8+c)*u-.002; o.append(sbox(a,h/2-(r+1)*u-.002,a+(e-c)*u+.004,h/2-r*u+.002)); c=e
                else: c+=1
    return unary_union(o)
def text(x,y,t,h,anchor='m',rot=0):
    g=dots(t,h); w=(len(t)*8-1)*h/7
    if anchor!='m': g=affinity.translate(g,w/2*(1 if anchor=='l' else -1),0)
    if rot: g=affinity.rotate(g,rot,origin=(0,0))
    return affinity.translate(g,x,y)
