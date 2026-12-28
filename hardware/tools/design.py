# RETRO SKYSCREEN 1601: all parts of the three boards.
#   lamp   150 x 39.2 mm, flexible, wound round a square steel bar: 100 LEDs, the chip, everything else
#   skin   377 x 188.5 mm, flexible, glued onto the ball: 1,601 plated star holes in 8 touch areas, no parts
#   stand  1.6 mm sheet with 9 pieces. One of them, the power arm, has the USB socket and the spring pins
# Places are millimetres of the drawing of each board, y up, seen from the outside (front). lamp: 0,0 = middle of the bar on the Japan face; the other faces lie below it. stand: the power arm, 0,0 = middle of its foot, y = height over the table
# What is wired to what was planned in ../../data/connections.csv; netcmp.py and check_boards.py compare
import os, json, csv
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/../../data/'
NAME='retro-skyscreen-1601'; TITLE='RETRO SKYSCREEN 1601'; DATE='2026-12-28'; REV='0.1'; L='SkyParts'; LICENSE='MIT'
GEO=json.load(open(D+'geometry.json')); LAMP=GEO['lamp']; FY=LAMP['face_y']; FACES=LAMP['faces']; STAND=json.load(open(D+'stand.json')); PLACE={q['ref']:q for q in LAMP['parts']}
R4='Resistor_SMD:R_0402_1005Metric'; C4='Capacitor_SMD:C_0402_1005Metric'; C6='Capacitor_SMD:C_0603_1608Metric'
RM={v:'RC0402FR-07'+m for v,m in {'1k':'1KL','1.5k':'1K5L','2.2k':'2K2L','4.7k':'4K7L','4.99k':'4K99L','5.1k':'5K1L','10k':'10KL'}.items()}
CM={'1u':('CL05A105KA5NQNC',C4),'100n':('CL05B104KO5NNNC',C4),'10u':('CL10A106KP8NNNC',C6),'10n C0G':('GRM1885C1H103JA01J',C6),'1u 25V':('CL10A105KA8NNNC',C6)}
PARTS=[]; _g=['','','']; SUF={'lamp':'','skin':'_SKIN','stand':'_ST'}
def G(board,block,t): _g[:]=[board,block,t]
def add(ref,lib,sym,val,fp,pins,pos,rot=0,mpn='',nobom=False,kind=None):
    s=SUF[_g[0]]; PARTS.append(dict(ref=ref,lib=lib,sym=sym,value=val,fp=fp,pins={str(k):(None if v is None else v+s) for k,v in pins.items()},board=_g[0],block=_g[1],grp=_g[2],pos=pos,rot=rot,side='F',kind=kind or ref.rstrip('0123456789'),mpn=mpn,nobom=nobom or not mpn,note=''))
def at(ref): q=PLACE[ref]; return (q['x'],round(FY[q['face']]+q['y'],3))
def R(n,v,a,b,rot=0,pos=None): add(f'R{n}','Device','R',v,R4,{1:a,2:b},pos or at(f'R{n}'),rot,RM[v])
def C(n,v,a,b,rot=0,pos=None): add(f'C{n}','Device','C',v,CM[v][1],{1:a,2:b},pos or at(f'C{n}'),rot,CM[v][0])
CITY=dict(JP='Japan',ES='Spain',BR='Brazil',NZ='New Zealand'); TOP=dict(JP='Brazil',ES='New Zealand',BR='Japan',NZ='Spain')
LEDS=list(csv.DictReader(open(D+'leds.csv'))); LEDREF=lambda face,led:f"D{FACES.index(face)+1}{int(led[-2])*5+int(led[-1])+1:02d}"
# ==== lamp: power ====
G('lamp','POWER','Gold fingers at both ends of the bar, on all four faces. The face that lies on the spring pins of the stand gets the 5 V: that tells which country is on top')
for k,n in enumerate(FACES):
    for e,t in((0,'plus_x'),(1,'minus_x')): add(f'J{11+k+4*e}','Connector_Generic','Conn_01x04',f'{CITY[n]} side, {"+" if e==0 else "-"}X end',L+':Fingers_'+('+X' if e==0 else '-X'),{1:f'V_{n}',2:'USB_DM',3:'USB_DP',4:'GND'},(LAMP['fingers']['x'][e],FY[k]),0,kind='J')
G('lamp','POWER','Four diodes: whichever face gets the 5 V feeds the board. The dividers tell the chip which one it is (3.0 V). Small resistors on purpose: the diodes leak a little when they are warm')
for k,n in enumerate(FACES): add(f'D{k+1}','Device','D_Schottky','B5819WS','Diode_SMD:D_SOD-323',{1:'5V',2:f'V_{n}'},at(f'D{k+1}'),180,'B5819WS'); R(5+k,'1k',f'V_{n}',f'ON_{n}'); R(9+k,'1.5k',f'ON_{n}','GND')
G('lamp','POWER','3.3 V for the chip and the LED drivers')
add('U6','Regulator_Linear','AP2112K-3.3','AP2112K-3.3','Package_TO_SOT_SMD:SOT-23-5',{1:'5V',2:'GND',3:'5V',4:None,5:'3V3'},at('U6'),0,'AP2112K-3.3TRG1'); C(19,'1u 25V','5V','GND',90); C(20,'10u','3V3','GND',90)
# ==== lamp: brain ====
G('lamp','BRAIN','STM32F042K6U6: rules of the games, touch, USB. PF11 is BOOT0. No crystal')
PIN={int(r['pin']):(None if r['net']=='(open)' else r['net']) for r in csv.DictReader(open(D+'pins.csv')) if r['pin'].isdigit()}; PIN[33]='GND'
add('U5','MCU_ST_STM32F0','STM32F042K6Ux','STM32F042K6U6','Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm',PIN,at('U5'),0,'STM32F042K6U6'); C(13,'100n','3V3','GND'); C(14,'100n','3V3','GND',180); C(15,'1u','3V3','GND',180); R(15,'10k','BOOT0','GND'); R(13,'4.7k','SDA','3V3'); R(14,'4.7k','SCL','3V3')
G('lamp','BRAIN','Three capacitors for the touch sensing: the charge of a touch area is counted into them')
for i in range(3): C(16+i,'10n C0G',f'CS{i+1}','GND',270)
G('lamp','BRAIN','Pads for a programmer, only for an emergency. Normally USB is enough. When it is built they are inside the ball')
add('TP1','Connector_Generic','Conn_01x06','SWDIO SWCLK NRST BOOT0 3V3 GND',L+':Pads_TP',{1:'SWDIO',2:'SWCLK',3:'NRST',4:'BOOT0',5:'3V3',6:'GND'},at('TP1'),0,kind='TP')
G('lamp','BRAIN','The tongues of the skin plug in here, one at each end of the ball. U7, U8 take sparks from fingers, the resistors slow them down')
for j,u,e,r0,o in(('J1','U7','P',16,(3,0,1,2)),('J2','U8','M',20,(2,1,0,3))):          # o = order of the lines in the tongue, data/flat-pattern.json
    add(j,'Connector_Generic','Conn_01x06','FH34SRJ-6S-0.5SH(50)',L+':Hirose_FH34SRJ-6S-0.5SH',{1:'GND',**{k+2:f'E_{e}{q}' for k,q in enumerate(o)},6:'GND'},at(j),270 if e=='P' else 90,'FH34SRJ-6S-0.5SH(50)',kind='J')
    add(u,'Power_Protection','TPD4E05U06DQA','TPD4E05U06DQAR','Package_SON:USON-10_2.5x1.0mm_P0.5mm',{1:f'E_{e}{o[0]}',2:f'E_{e}{o[1]}',3:'GND',4:f'E_{e}{o[2]}',5:f'E_{e}{o[3]}',6:f'E_{e}{o[3]}',7:f'E_{e}{o[2]}',8:'GND',9:f'E_{e}{o[1]}',10:f'E_{e}{o[0]}'},at(u),0 if e=='P' else 180,'TPD4E05U06DQAR')
    for q in range(4): R(r0+q,'2.2k',f'E_{e}{q}',f'T_{e}{q}',180 if e=='P' else 0)
# ==== lamp: light ====
OUT0=5                                                                      # the wires of the matrix go to OUT5 to OUT29 in their order: no crossings
for k,n in enumerate(FACES):
    G('lamp',f'FACE{k+1}',f'Face of {CITY[n]}: 25 LEDs in a square of 5 x 5, 14.7 mA each (R{k+1}), driver at address 0x{0x30+k:02X}. It lights when this face looks up')
    P={o+1:None for o in range(36)}; M=[r for r in LEDS if r['face']==n]
    for r in M: P[int(r['pin'])]=f"{n}_{'K'+r['i']+r['j']}"
    P.update({37:'GND',38:'3V3' if k&1 else 'GND',39:'3V3' if k&2 else 'GND',40:'3V3',41:'SDA',42:'SCL',43:'LED_EN',44:f'IREF{k+1}',45:f'VCAP{k+1}',46:'GND',47:'GND'})
    add(f'U{k+1}','Driver_LED','LP5036','LP5036RJVR','Package_DFN_QFN:VQFN-46-1EP_5x6mm_P0.4mm_EP2.8x3.8mm',P,at(f'U{k+1}'),90,'LP5036RJVR')
    C(k+1,'1u',f'VCAP{k+1}','GND',180); C(k+5,'100n','3V3','GND',180); R(k+1,'4.99k',f'IREF{k+1}','GND',180); C(k+9,'10u','5V','GND',90)
    for q in LAMP['leds']:
        # land pattern: pad 2 = anode on the left, pad 1 = cathode on the right. data/matrix_route.csv has the places of the pads
        add(f"D{k+1}{q['i']*5+q['j']+1:02d}",'Device','LED','white',L+':LED_CSP0603_Everlight',{1:f"{n}_K{q['i']}{q['j']}",2:'5V'},(q['x'],round(FY[k]+q['y'],4)),None,'CSP0603AN101-WP30300563001-3T',kind='LED')
_pad={}
for r in csv.DictReader(open(D+'matrix_route.csv')):
    if r['what']=='pad': _pad.setdefault(r['net'],[]).append((float(r['x0']),float(r['y0'])))
import math
for p in PARTS:
    if p['kind']!='LED': continue
    q=LAMP['leds'][(int(p['ref'][2:])-1)]; kx,ky=_pad[q['name']][0]; p['rot']=round(math.degrees(math.atan2(ky-q['y'],kx-q['x'])))%360; assert abs(math.hypot(kx-q['x'],ky-q['y'])-.16)<.002
# ==== skin ====
G('skin','SKIN','The skin of the globe: the copper of both layers is cut into 8 touch areas. 1,601 plated star holes, open for the light, join front and back')
AREA=[e+str(q) for e in 'PM' for q in range(4)]
add('SKY1',L,'StarMap','1601 stars',L+':StarMap_1601',{a:a for a in AREA},(0,0),0,kind='SKY')
for i,e in enumerate('PM'): add(f'J{21+i}','Connector_Generic','Conn_01x06',f'tongue at the {"+" if e=="P" else "-"}X end',L+':Tongue_'+e,{1:'GND'+e,2:f'{e}3',3:f'{e}0',4:f'{e}1',5:f'{e}2',6:'GND'+e},None,0,kind='J')      # pin 1 at tau = -1.25
# ==== stand ====
G('stand','STAND','Power arm: USB-C, fuse, and four spring pins that press on the bar from below. The same socket writes new games')
add('J3','Connector','USB_C_Receptacle_USB2.0_16P','USB-C','Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal',{**{a:'GND' for a in('A1','A12','B1','B12','S1')},**{a:'VBUS' for a in('A4','A9','B4','B9')},'A5':'CC1','B5':'CC2','A6':'DP_J','B6':'DP_J','A7':'DM_J','B7':'DM_J','A8':None,'B8':None},(14-3.675,12.0),90,'USB4105-GF-A')
R(24,'5.1k','CC1','GND',90,(4.3,7.6)); R(25,'5.1k','CC2','GND',90,(4.3,16.6))
add('U9','Power_Protection','USBLC6-2SC6','USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6',{1:'DP_J',6:'DP',3:'DM_J',4:'DM',2:'GND',5:'VBUS'},(3.4,25.0),90,'USBLC6-2SC6')
add('F1','Device','Polyfuse','0.75 A','Fuse:Fuse_1812_4532Metric',{1:'VBUS',2:'VOUT'},(-7.0,20.0),270,'MF-MSMF075-2'); C(21,'10u','VOUT','GND',0,(-7.2,27.0))
add('J4','Connector_Generic','Conn_01x04','829-22-004-20-001101',L+':MillMax_829_4_slots',{1:'GND',2:'DP',3:'DM',4:'VOUT'},(0,round(sum(GEO['power_arm']['pins']['slot_z'])/2,3)),0,nobom=True,kind='J')
PWR_FLAGS=['GND','5V','GND_ST','VBUS_ST']
SRC_SYM=sorted({(p['lib'],p['sym']) for p in PARTS}); SRC_FP=sorted({p['fp'] for p in PARTS}); BLOCKS=[]
for p in PARTS:
    p['lib']=L; p['fp']=L+':'+p['fp'].split(':')[1]
    if p['grp'] not in [b[1] for b in BLOCKS]: BLOCKS.append((p['block'],p['grp']))
if __name__=='__main__':
    import collections
    print(len(PARTS),'parts',sum(not p['nobom'] for p in PARTS),'to solder',len(SRC_SYM),'symbols',len(SRC_FP),'footprints',len({n for p in PARTS for n in p['pins'].values() if n}),'nets')
    print([ (p['ref'],p['pos']) for p in PARTS if p['kind']=='LED'][:2])
