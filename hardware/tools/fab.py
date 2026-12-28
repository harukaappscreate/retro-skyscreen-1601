# Files for the factory: Gerber, drill, positions, parts list, notes, and one zip for each of the three boards
import subprocess, os, csv, shutil, glob, zipfile, re, design as d
P='../'; O=P+'manufacturing/'; shutil.rmtree(O,ignore_errors=True); r=lambda *a:subprocess.run(['kicad-cli',*a],capture_output=True,text=True,check=True)
base='F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts'; fac=[p for p in d.PARTS if not p['nobom']]; num=lambda r:(re.sub(r'\d','',r),int(re.sub(r'\D','',r)))
S={r['part']:r for r in csv.DictReader(open(d.D+'bom.csv'))}; L={}
for k,board,layers in(('','lamp',base+',F.Paste,User.1'),('-skin','skin',base+',User.1'),('-stand','stand',base+',F.Paste')):
    n=d.NAME+k; G=O+'gerber'+k+'/'; os.makedirs(G); r('pcb','export','gerbers',P+n+'.kicad_pcb','-o',G,'-l',layers,'--use-drill-file-origin'); r('pcb','export','drill',P+n+'.kicad_pcb','-o',G,'--format','excellon','--excellon-separate-th','--drill-origin','plot','--generate-map','--map-format','gerberx2')
    for x in glob.glob(G+'*User_1*'): os.rename(x,G+n+'-STIFFENER_BACK.gbr')
    z=zipfile.ZipFile(O+n+'_gerbers.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9); [z.write(x,os.path.basename(x)) for x in sorted(glob.glob(G+'*'))]; z.close()
    here=[p for p in fac if p['board']==board]
    if not here: continue
    r('pcb','export','pos',P+n+'.kicad_pcb','-o',O+'pos.tmp','--format','csv','--units','mm','--side','front','--use-drill-file-origin'); q=list(csv.reader(open(O+'pos.tmp'))); os.remove(O+'pos.tmp'); refs={p['ref'] for p in here}; body=[x for x in q[1:] if x[0] in refs]; assert {x[0] for x in body}==refs,refs^{x[0] for x in body}
    with open(O+f'{n}_positions.csv','w',newline='') as f: w=csv.writer(f); w.writerow(['Ref','Value','Package','X mm','Y mm','Rotation','Side']); w.writerows(body)
    with open(O+f'{n}_bom.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['Refs','Qty','What','Package','Manufacturer','MPN','Side','Stock and price as read','Shop and day']); K={}
        for p in here: K.setdefault(p['mpn'],[]).append(p); L.setdefault(p['mpn'],[]).append(p)
        for m,v in K.items(): s=S[m]; w.writerow([' '.join(sorted((p['ref'] for p in v),key=num)),len(v),s['use'].split(' (C21')[0],v[0]['fp'].split(':')[1],s['maker'],m,'top',s['stock and price as read'],s['shop and day']])
    print(board,'kinds of parts',len(K),'pieces',len(here))
for m,v in L.items(): assert int(S[m]['count'])==len(v),(m,S[m]['count'],len(v))
nl=sum(p['board']=='lamp' for p in fac); kl=len({p['mpn'] for p in fac if p['board']=='lamp'}); ns=len(fac)-nl; ks=len({p['mpn'] for p in fac if p['board']=='stand'})
open(O+'ORDER_NOTES.txt','w').write(f'''RETRO SKYSCREEN 1601 - what to write in the order (rev {d.REV}, {d.DATE})

Three boards. Together they make a globe of 12 cm that throws games onto the ceiling.

   file                                      size            what it is
   retro-skyscreen-1601_gerbers.zip          150.0 x 39.8    LAMP: flexible, 2 layers, 0.11 mm, {nl} parts on the top, steel stiffeners on the back
   retro-skyscreen-1601-skin_gerbers.zip     377.0 x 188.5   SKIN: flexible, 2 layers, 0.11 mm, no parts, 1,601 open holes
   retro-skyscreen-1601-stand_gerbers.zip    259.2 x 139.2   STAND: FR-4, 2 layers, 1.6 mm, {ns} parts on the top of one piece

QUESTIONS BEFORE THE ORDER (please answer first, nothing here has been made before)
   1. SKIN: can 1,601 plated holes of 0.25 to 1.0 mm stay OPEN?  Light goes through every one of them.
   2. SKIN: the least material between two holes is 0.300 mm. Is that all right for holes of this size?
   3. LAMP: can the 100 LEDs of 0.6 x 0.3 mm be placed? They sit 0.8 mm apart, each turned by 90 degrees to the next, with 0.35 mm between them.
   4. LAMP: it is bent once, at three places, to an inside radius of 1.1 mm. That is 10 times its thickness. Is the material good for that?

THE SKIN
   Polyimide 25 um, copper 12 um (1/3 oz) on both sides, coverlay BLACK on both sides, about 0.11 mm in all. Surface ENIG. Print WHITE, on both sides.
   >>> THE 1,601 PLATED HOLES ARE WINDOWS FOR LIGHT. DO NOT FILL, PLUG, TENT OR CLOSE THEM. DO NOT LEAVE ANY OUT. DO NOT MAKE THEM SMALLER THAN 0.05 mm UNDER THE DRAWING. <<<
   The coverlay is open round every hole, on both sides.
   The gold land is copper without coverlay, on purpose. It is on the front only.
   STIFFENER: polyimide on the BACK of the two tongues (file STIFFENER_BACK), so that copper, film and stiffener are 0.30 mm +-0.03 together. The tongues go into a socket of 0.5 mm pitch (Hirose FH34SRJ).
   Outline by laser, please. The cuts between the petals end in the material.
   Order number: at the word WayWayWay on the back. Please no other marks and no date code.
   Please send it flat.

THE LAMP BOARD
   Polyimide 25 um, copper 12 um (1/3 oz) on both sides, coverlay BLACK, about 0.11 mm in all. Surface ENIG. Print WHITE, on the front only.
   Lines and gaps 0.12 mm or more. Holes 0.2 mm in pads of 0.42 to 0.45 mm.
   STIFFENER: FOUR pieces of STAINLESS STEEL, 150.0 x 8.4 x 0.2 mm, on the BACK (file STIFFENER_BACK). Between them are three strips of 1.8 mm WITHOUT stiffener: here the board is bent later. There are no holes and no parts in the strips. Please put no glue there.
   Parts: {nl} pieces, {kl} kinds, all on the TOP. The four round gold marks are for the machine.
   LEDs D101 to D425: pad 2 is +, pad 1 is -. They stand at 45 or 135 degrees (rotation in the position file, as KiCad gives it). Their place matters: 0.1 mm.
   U1 to U4 and U5 have a metal pad below.
   Order number, if you need one: on the back, on one of the steel pieces.
   Please send it flat, and do not bend it.

THE STAND
   FR-4, 1.6 mm, copper 35 um. Solder mask MATT BLACK, both sides. Print WHITE, both sides. Surface ENIG.
   Panel by customer: 9 pieces, held by bridges with 0.5 mm holes. Router bit 1.6 mm or smaller. Please add no other tabs.
   Parts: {ns} pieces, {ks} kinds, all on the TOP, all on the piece "POWER ARM". Three round gold marks and four 2 mm holes are on the frame.
   The four long plated slots of J4 stay EMPTY. The builder solders the spring pins by hand, because their height is set in the finished stand.
   Order number: at the word WayWayWay on the back of the base.
   Please send the sheet unbroken.

ALL
   Positions in millimetres. The origin is the lower left corner of the board, seen from the front, y up, as in the Gerber files.
   J4, the magnets, the steel bar, the ball and the tape are not put in by the factory. They are in data/bom.csv.
''')
for x in sorted(glob.glob(O+'**',recursive=True)):
    if os.path.isfile(x): print(os.path.getsize(x),x[len(O):])
