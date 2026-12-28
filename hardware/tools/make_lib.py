# Symbols and footprints. The standard ones are copied from KiCad 7, so they look the same in every version of KiCad.
# My own: the star map, the tongues of the skin, the gold fingers, the LED, the socket, the spring pins.
import os, shutil, copy, uuid, random, json, math
from sexp import *
import libinfo, design as d
OUT='../lib/'; LB=d.L; PT=OUT+LB+'.pretty/'; shutil.rmtree(PT,ignore_errors=True); os.makedirs(PT); S=Sym
_R=random.Random(1601); U=lambda:str(uuid.UUID(int=_R.getrandbits(128),version=4))
own=[]
def boxsym(name,desc,left,right,top=(),bottom=(),w=10.16):
    """a box with named pins: lists of (number, name, type), None leaves a gap"""
    n=max(len(left),len(right)); h=(n+1)*1.27; fn=lambda t:[t,[S('effects'),[S('font'),[S('size'),1.27,1.27]]]]
    prop=lambda k,v,x,y,hd=False:[S('property'),k,v,[S('at'),x,y,0],[S('effects'),[S('font'),[S('size'),1.27,1.27]],*([S('hide')] if hd else [])]]
    pin=lambda p,x,y,r:[S('pin'),S(p[2]),S('line'),[S('at'),round(x,2),round(y,2),r],[S('length'),2.54],[S('name'),*fn(p[1])],[S('number'),*fn(str(p[0]))]]
    h=round(math.ceil(h/2.54)*2.54,2); b=[pin(p,-w-2.54,h-2.54*(i+1),0) for i,p in enumerate(left) if p]+[pin(p,w+2.54,h-2.54*(i+1),180) for i,p in enumerate(right) if p]
    b+=[pin(p,(i-(len(top)-1)//2)*2.54,h+2.54,270) for i,p in enumerate(top)]+[pin(p,(i-(len(bottom)-1)//2)*2.54,-h-2.54,90) for i,p in enumerate(bottom)]
    return [S('symbol'),name,[S('pin_names'),[S('offset'),1.016]],[S('in_bom'),S('yes')],[S('on_board'),S('yes')],prop('Reference','U',-w,h+3.81),prop('Value',name,w,h+3.81),prop('Footprint','',0,0,True),prop('Datasheet','~',0,0,True),prop('ki_description',desc,0,0,True),
            [S('symbol'),name+'_0_1',[S('rectangle'),[S('start'),-w,h],[S('end'),w,-h],[S('stroke'),[S('width'),.254],[S('type'),S('default')]],[S('fill'),[S('type'),S('background')]]]],[S('symbol'),name+'_1_1',*b]]
B='bidirectional'; I='input'; O='output'; PI='power_in'
PA='passive'
OWNSYM={'StarMap':lambda:starmap(),'TPD4E05U06DQA':lambda:boxsym('TPD4E05U06DQA','Four surge protectors, USON-10. Pins 6, 7, 9, 10 are not connected inside: the lines run through under them',[(1,'D1',PA),(2,'D2',PA),(4,'D3',PA),(5,'D4',PA)],[(10,'D1',PA),(9,'D2',PA),(7,'D3',PA),(6,'D4',PA)],(),[(3,'GND',PI),(8,'GND',PI)],7.62)}
def starmap():      # the globe: 8 touch areas. The dots are Orion
    q=boxsym('StarMap','All star holes and the copper of the globe: 8 touch areas',[(a,a,PA) for a in('P0','P1','P2','P3')],[(a,a,PA) for a in('M0','M1','M2','M3')],w=12.7)
    find1(q,'property')[2]='SKY'; g=[x for x in q if x[0]=='symbol'][0]
    g+=[[S('circle'),[S('center'),x*.8,y*.8],[S('radius'),r],[S('stroke'),[S('width'),0],[S('type'),S('default')]],[S('fill'),[S('type'),S('outline')]]] for x,y,r in ((-3.6,6.6,.5),(2.6,5.4,.35),(-1.0,.9,.3),(0.0,.3,.3),(1.0,-.3,.3),(-3.0,-5.6,.35),(3.4,-6.4,.5))]
    return q
for l,n in d.SRC_SYM:
    if n in OWNSYM: own.append(OWNSYM[n]()); continue
    q=copy.deepcopy(libinfo.resolve(l,n))
    for p in find(q,'property'):
        if p[1]=='Footprint' and p[2]: p[2]=LB+':'+p[2].split(':')[-1]
    own.append(q)
open(OUT+LB+'.kicad_sym','w').write(dump([S('kicad_symbol_lib'),[S('version'),S('20220914')],[S('generator'),S('kicad_symbol_editor')],*own])+'\n')
ln=lambda x1,y1,x2,y2,ly,w:[S('fp_line'),[S('start'),x1,y1],[S('end'),x2,y2],[S('stroke'),[S('width'),w],[S('type'),S('solid')]],[S('layer'),ly],[S('tstamp'),S(U())]]
rect=lambda x0,y0,x1,y1,ly,w:[ln(*a,ly,w) for a in ((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0))]
circ=lambda x,y,r,ly,w=0,fill='solid':[S('fp_circle'),[S('center'),x,y],[S('end'),round(x+r,3),y],[S('stroke'),[S('width'),w],[S('type'),S('solid')]],[S('fill'),S(fill)],[S('layer'),ly],[S('tstamp'),S(U())]]
tx=lambda k,v,x,y,s=1:[S('fp_text'),S(k),v,[S('at'),x,y],[S('layer'),'F.Fab'],[S('effects'),[S('font'),[S('size'),s,s],[S('thickness'),s*.15]]],[S('tstamp'),S(U())]]
def pad(n,t,shape,x,y,w,h,layers,drill=None,extra=()): return [S('pad'),str(n),S(t),S(shape),[S('at'),round(x,4),round(y,4)],[S('size'),w,h]]+([[S('drill'),*drill]] if drill else [])+[[S('layers'),*layers],*extra,[S('tstamp'),S(U())]]
FCM=('F.Cu','F.Mask'); FCP=('F.Cu','F.Paste','F.Mask'); ALL=('*.Cu','*.Mask'); RR=lambda r:([S('roundrect_rratio'),r],)
own3d=lambda n:[S('model'),'${KIPRJMOD}/lib/'+LB+'.3dshapes/'+n+'.wrl',[S('offset'),[S('xyz'),0,0,0]],[S('scale'),[S('xyz'),1,1,1]],[S('rotate'),[S('xyz'),0,0,0]]]
def fp(n,desc,body,attr=('smd',),tie=None): open(PT+n+'.kicad_mod','w').write(dump([S('footprint'),n,[S('version'),S('20221018')],[S('generator'),S('pcbnew')],[S('layer'),'F.Cu'],[S('descr'),desc],[S('attr'),*[S(a) for a in attr]],*([[S('net_tie_pad_groups'),tie]] if tie else []),tx('reference','REF**',0,-1.2),tx('value',n,0,1.2),*body])+'\n')
HAND=('exclude_from_pos_files','exclude_from_bom'); ART=('board_only','exclude_from_pos_files','exclude_from_bom')
def take(l,n,src=None,new=None,descr=None,mod=None):
    q=parse(open(src or f'/usr/share/kicad/footprints/{l}.pretty/{n}.kicad_mod').read())[0]; q[1]=new or n
    q=[x for x in q if not(isinstance(x,list) and x and (x[0]=='zone' or str(x[0]).startswith('fp_') and x[0]!='fp_text' and find1(x,'layer')[1]=='F.SilkS'))]
    if descr: find1(q,'descr')[1]=descr
    if mod: q=mod(q)
    s=dump(q)+'\n'; open(PT+(new or n)+'.kicad_mod','w').write(s)


FLAT=json.load(open(d.D+'flat-pattern.json')); XS=math.pi*FLAT['R']
def led():          # Everlight data sheet CSP0603AN101-WP30300563001-3T, Rev.6, page 6: two pads of 0.14 x 0.16 mm, 0.18 mm between them. Seen from above the left one is the anode
    fp('LED_CSP0603_Everlight','White LED 0.6 x 0.3 x 0.15 mm. Left = anode (2), right = cathode (1), seen from above. Data sheet CSP0603AN101-WP30300563001-3T Rev.6, page 6',
       [*rect(-.3,-.15,.3,.15,'F.Fab',.03),ln(.18,-.15,.18,.15,'F.Fab',.03),*rect(-.34,-.17,.34,.17,'F.CrtYd',.01),*[pad(n,'smd','rect',x,0,.14,.16,FCP,extra=([S('solder_mask_margin'),.025],)) for n,x in(('2',-.16),('1',.16))]])
def fh34():         # Hirose catalogue FH34(S) 2012.3, pages 3 and 4. The cable enters on the side of the two metal fittings (y > 0 here = towards the bottom), the contacts come out on the other side
    b=[pad(i+1,'smd','rect',-1.25+.5*i,-1.25,.3,.8,FCP) for i in range(6)]+[pad('','smd','rect',x,1.25,.4,.8,FCP) for x in(-2.25,2.25)]
    fp('Hirose_FH34SRJ-6S-0.5SH','Hirose FH34SRJ-6S-0.5SH(50), 6 contacts, 0.5 mm, 1.0 mm high, flip lock at the back. The cable enters at the bottom of this drawing',b+rect(-2.5,-1.3,2.5,1.65,'F.Fab',.1)+[ln(-2.5,-1.9,2.5,-1.9,'F.Fab',.1)]+rect(-2.75,-2.4,2.75,1.95,'F.CrtYd',.05))
def fingers(sg):
    L=d.LAMP['fingers']['plus_x' if sg>0 else 'minus_x']; o={'V':1,'D-':2,'D+':3,'GND':4}
    fp('Fingers_'+('+X' if sg>0 else '-X'),'Gold fingers of one face, bare. The spring pins of the stand press on them',[pad(o[q['net']],'smd','rect',0,-q['y'],4.0,q['w'],FCM) for q in L]+rect(-2.1,-4.2,2.1,4.2,'F.CrtYd',.05),HAND)
def starmap_():
    import csv; b=[]
    for r in csv.DictReader(open(d.D+'star-holes.csv')): D_=float(r['drill_mm']); b.append(pad(r['touch_area'],'thru_hole','circle',float(r['x_mm']),-float(r['y_mm']),round(D_+.4,3),round(D_+.4,3),ALL,(D_,),([S('solder_mask_margin'),-.05],[S('zone_connect'),2])))
    fp('StarMap_1601',f'{len(b)} star holes, plated, open on both sides. Light comes through them. Place 0,0 = the +X end of the bar',b,('through_hole','exclude_from_pos_files','exclude_from_bom')); print('stars',len(b))
def tongue(e):      # the six contacts of a tongue, with one window in the coverlay
    t0=-math.radians(FLAT['ph0']); T=FLAT['tongue']; end=FLAT['hole']/2-T['length']; f=(lambda x,y:(x,y)) if e=='P' else (lambda x,y:(XS-x,y)); g=lambda r,t:(lambda q:(round(q[0],4),round(-q[1],4)))(f(r*math.cos(t0)-t*math.sin(t0),r*math.sin(t0)+t*math.cos(t0)))
    a=math.degrees(t0) if e=='P' else 180-math.degrees(t0); b=[]
    for i in range(6): x,y=g(end+.2+.75,-1.25+.5*i); q=pad(i+1,'smd','rect',x,y,1.5,.3,('F.Cu','F.Mask'),extra=([S('solder_mask_margin'),.11],)); q[4]=[S('at'),x,y,round(a%360,3)]; b.append(q)      # the openings touch each other: one window for all six
    fp('Tongue_'+e,'The contacts of the tongue at the '+('+' if e=='P' else '-')+'X end, in the drawing of the whole skin',b,(*HAND,'allow_soldermask_bridges'))
def millmax():      # tails 0.635 mm. The makers' papers give two lengths from tail to tip, so the holes are slots
    q=d.GEO['power_arm']['pins']; t=q['slot_z'][1]-q['slot_z'][0]; w=q['slot_width']
    fp('MillMax_829_4_slots','Mill-Max 829-22-004-20-001101, 4 spring pins lying flat, 2.54 mm. Slots: slide it until the tips stand 0.7 mm over the bottom of the notch, then solder',[pad(i+1,'thru_hole','oval',q['y'][i],0,1.7,round(t+w+.8,2),ALL,(S('oval'),w,round(t+w,2))) for i in range(4)]+rect(-5.2,-8,5.2,2.4,'F.Fab',.1)+rect(-5.4,-2.6,5.4,2.6,'F.CrtYd',.05),HAND)
OWN={'LED_CSP0603_Everlight':led,'Hirose_FH34SRJ-6S-0.5SH':fh34,'Fingers_+X':lambda:fingers(1),'Fingers_-X':lambda:fingers(-1),'StarMap_1601':starmap_,'Tongue_P':lambda:tongue('P'),'Tongue_M':lambda:tongue('M'),'MillMax_829_4_slots':millmax,
 'Pads_TP':lambda:fp('Pads_TP','Six pads for a programmer: SWDIO SWCLK NRST / BOOT0 3V3 GND',[pad(i+1,'smd','circle',(i%3-1)*2.0,-1.0 if i<3 else 1.0,1.4,1.4,FCM) for i in range(6)]+rect(-2.9,-1.9,2.9,1.9,'F.CrtYd',.05),HAND)}
for f in d.SRC_FP:
    l,n=f.split(':'); OWN[n]() if l==LB else take(l,n)
def hole(n,dia,desc): fp(n,desc,[pad('','np_thru_hole','circle',0,0,dia,dia,ALL,(dia,))],ART)
B_=d.STAND['bites']; H_=d.STAND['size'][1]; fp('Bites_stand',f'{len(B_)} holes of 0.5 mm where the pieces break out',[pad('','np_thru_hole','circle',round(x,4),round(H_-y,4),.5,.5,ALL,(.5,)) for x,y,*_ in B_],ART)
hole('Tooling_2mm',2.0,'Hole of 2 mm in the frame, for the machine that puts the parts on'); take('Fiducial','Fiducial_1mm_Mask2mm')
for k,e in(('sym','kicad_sym'),('fp','pretty')): open(f'../{k}-lib-table','w').write(f'({k}_lib_table\n  (version 7)\n  (lib (name "{LB}")(type "KiCad")(uri "${{KIPRJMOD}}/lib/{LB}.{e}")(options "")(descr "{d.TITLE}"))\n)\n')
print(len(os.listdir(PT)),'footprints',len(own),'symbols')
