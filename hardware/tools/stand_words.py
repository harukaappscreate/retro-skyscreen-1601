# Gold and print of the stand: data/art.json, the title, warnings, and the names on the power arm.  Everything in the drawing of each piece (y up), seen from its front
import json, math
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from shapely import affinity
import design as d
from words import text
NUMBER=(-30,-40); E=Polygon()
def art():
    A=json.load(open(d.D+'art.json')); o=[]; P=lambda L:unary_union(L) if L else E
    fill=lambda a:P([Polygon(p).buffer(0) for p in a['gold_fill']]+[LineString(l['p']).buffer(l['w']/2,cap_style=2) for l in a['gold_lines']])
    def dots(a): return P([affinity.rotate(box(x-p/2-.002,y-p/2-.002,x+p/2+.002,y+p/2+.002),t) for w in a['white'] for x,y,p,t in w['pixels']])
    b=A['base']; t=[text(21.5,-12.6,'RETRO',2.1),text(21.5,-17.0,'SKYSCREEN',2.1),text(21.5,-21.4,'1601',2.1),text(21.5,-25.0,'REV '+d.REV,1.3)]
    o.append(('BASE','F',fill(b),unary_union([dots(b),*t])))
    m=lambda g:affinity.scale(g,-1,1,origin=(0,0))                              # print on the back, as seen through the board
    L=[('RETRO SKYSCREEN 1601',2.6,30),('HARUKA_APPS 2026  MIT LICENSE',1.7,24),('DESIGNED WITH AI. NOT TESTED. NO WARRANTY',1.4,12),('MAGNETS IN THE ARMS: KEEP AWAY FROM SMALL CHILDREN',1.4,7),('5 V ON THE SPRING PINS: PUT NOTHING OF METAL ON THEM',1.4,2)]
    o.append(('BASE','B',E,m(unary_union([text(0,y,s,h) for s,h,y in L]))))
    a=A['arm']; o.append(('ARM_OUT','F',fill(a),dots(a)))
    for p in('ARM_IN1','ARM_IN2'): o.append((p,'F',E,text(0,30,'INNER ARM',1.5)))
    for p in('RING1','RING2'): o.append((p,'F',fill(A['collar']),E))
    # the power arm has wires where the others have gold: here the same signs are print
    w=[Polygon([(-4,44.5),(4,44.5),(0,39)]),text(-10.6,38,'INSERT PLANET',2.4,rot=90)]
    w+=[text(x,y,s,1.1) for x,y,s in((3.81,49.2,'GND'),(1.27,47.4,'D+'),(-1.27,49.2,'D-'),(-3.81,47.4,'5V'))]
    w+=[text(8.3,36.0,'POWER',1.4),text(8.3,33.2,'ARM',1.4),text(9.8,4.4,'USB-C',1.2)]
    for r,x,y in(('F1',-7.0,25.0-.6),('C21',-7.2,29.0),('U9',7.2,25.0),('R24',4.3,5.6),('R25',4.3,18.8)): w.append(text(x,y,r,1.2))
    o.append(('ARM_POWER','F',E,unary_union(w)))
    return o
