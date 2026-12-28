"""src/tables.h from the data of the design: which LED shows which cell of the picture, which touch area is on which side when a country is up, which areas are read together.
The sides are calculated from the places of the areas on the globe, the picture from the places of the LEDs; both must fit together, or this stops."""
import csv,json,os,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/../../data/'; F=['JP','ES','BR','NZ']; AREA=['P0','P1','P2','P3','M0','M1','M2','M3']
leds=list(csv.DictReader(open(D+'leds.csv'))); G=json.load(open(D+'geometry.json')); J=json.load(open(D+'flat-pattern.json')); L={(q['i'],q['j']):(q['x'],q['y']) for q in G['lamp']['leds']}
light=[]
for f in F:
    M={int(r['output'][3:]):(4-int(r['i']))*5+4-int(r['j']) for r in leds if r['face']==f}; assert sorted(M)==list(range(5,30)); light.append([M[k] for k in range(5,30)])
assert all(x==light[0] for x in light) and sorted(light[0])==list(range(25))
# ---- the globe: z = the bar, towards its +X end; x looks out of Japan, y out of Spain. On each face y = up x bar
B=np.array(J['frame']); stars=list(csv.DictReader(open(D+'star-holes.csv'))); V={a:np.zeros(3) for a in AREA}
for r in stars: la,lo=math.radians(float(r['lat'])),math.radians(float(r['lon'])); V[r['touch_area']]+=B@np.array([math.cos(la)*math.cos(lo),math.cos(la)*math.sin(lo),math.sin(la)])
bar=np.array([0,0,1.]); side=[]
top=[np.array([math.cos(math.radians(a)),math.sin(math.radians(a)),0]) for a in(0,90,180,270)]
tl=lambda la,lo:B@np.array([math.cos(math.radians(la))*math.cos(math.radians(lo)),math.cos(math.radians(la))*math.sin(math.radians(lo)),math.sin(math.radians(la))])
for k,(la,lo) in enumerate([(34.4,129.3),(44.7,-3.3),(-34.4,-50.7),(-44.7,176.7)]): assert tl(la,lo)@top[k]>.9999,F[k]                      # Japan, Spain, Brazil, New Zealand look up
for k,up in enumerate(top):
    y=np.cross(up,bar); di=[L[1,0][n]-L[0,0][n] for n in(0,1)]; dj=[L[0,1][n]-L[0,0][n] for n in(0,1)]; to3=di[0]*bar+di[1]*y; to0=dj[0]*bar+dj[1]*y; to3/=np.linalg.norm(to3); to0/=np.linalg.norm(to0)
    want=[to0,-to3,-to0,to3]; assert np.allclose(np.cross(up,to0),want[1],atol=.001)                                                             # a hole turns the picture round; the sides are counted to the left, seen from above
    o=[]
    for a in AREA:
        v=V[a]/np.linalg.norm(V[a]); lift=v@up; h=v-lift*up; n=np.linalg.norm(h); s=[h@w/n for w in want]; b=int(np.argmax(s)); o.append(b if s[b]>.85 and -.8<lift<.3 else -1)
    side.append(o)
assert all(sorted(x for x in o if x>=0)==[0,1,2,3] for o in side),side
# ---- the touch controller
P={r['net']:(r['name'],r['what']) for r in csv.DictReader(open(D+'pins.csv')) if r['net'].startswith(('T_','CS','ON_'))}; ch={}
for a in AREA: g,i=int(P['T_'+a][1][5]),int(P['T_'+a][1][9]); ch[a]=(g,i)
caps=sum(1<<(4*(int(P[f'CS{n}'][1][5])-1)+int(P[f'CS{n}'][1][9])-1) for n in(1,2,3)); R=[('M0','M2','P3'),('M3','P2','P0'),('M1',),('P1',)]; assert sorted(x for r in R for x in r)==sorted(AREA)
rows=[]
for r in R:
    ar=[-1]*3
    for a in r: assert ar[ch[a][0]-1]<0; ar[ch[a][0]-1]=AREA.index(a)
    rows.append('{0x%03X,%d,{%s}}'%(sum(1<<(4*(ch[a][0]-1)+ch[a][1]-1) for a in r),sum(1<<(ch[a][0]-1) for a in r),','.join(map(str,ar))))
on={f:P['ON_'+f][0] for f in F}; assert on['BR'][1]==on['NZ'][1]==on['ES'][1]=='A' and on['JP'][1]=='B'
open(H+'/../src/tables.h','w').write(f'''// Written by tools/make_tables.py from data/. Do not change by hand
#pragma once
#include <stdint.h>
static const uint8_t LIGHT[25]={{{','.join(map(str,light[0]))}}};           // driver output OUT5 + n shows this cell of the picture
static const int8_t SIDE[4][8]={{{','.join('{'+','.join(map(str,o))+'}' for o in side)}}};      // [country that is up][P0 to P3, M0 to M3] -> side 0 to 3, -1 = on top or unused
#define TSC_CAPS 0x{caps:03X}                                   // the three pins with a 10 nF capacitor
#define TSC_SET (1u|2u<<5|4u<<12|7u<<24|7u<<28)          // on, unused pins to ground, at most 1023 portions, 3 MHz, 2.7 us in and 2.7 us out
static const struct{{ uint16_t channels; uint8_t groups; int8_t area[3]; }} ROUND[4]={{{','.join(rows)}}};       // areas that are read together. Never two neighbours
''' + f'enum{{ ON_NZ_A={on["NZ"][2:]},ON_ES_A={on["ES"][2:]},ON_BR_A={on["BR"][2:]},ON_JP_B={on["JP"][2:]} }};\n')
print('faces',dict(zip(F,side)))
