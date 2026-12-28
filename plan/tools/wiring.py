"""data/connections.csv, data/leds.csv, data/pins.csv; checks that nothing hangs loose."""
import csv,sys,os,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from design import *
OUT=sys.argv[1] if len(sys.argv)>1 else 'data'; J=lambda n:os.path.join(OUT,n); C=[]; F=[n for n,_ in FACES]
def w(board,ref,pin,name,net): C.append((board,ref,str(pin),name,net))
L='lamp'
# which cathode goes to which output: in the order in which the tracks leave the matrix (data/matrix_route.csv), from -y to +y
ports={}
for r in csv.DictReader(open('data/matrix_route.csv')):
    if r['what']=='track' and r['net']!='A' and min(float(r['x0']),float(r['x1']))<-8.9: ports[r['net']]=(float(r['y0']) if float(r['x0'])<-8.9 else float(r['y1']),r['layer'])
order=sorted(ports,key=lambda n:ports[n]); assert len(order)==25
with open(J('leds.csv'),'w',newline='') as f:
    q=csv.writer(f); q.writerow('face,driver,address,led,i,j,output,pin'.split(','))
    for k,n in enumerate(F):
        for o,c in enumerate(order): q.writerow([n,f'U{k+1}',hex(0x30+k),f'D{k+1}{int(c[1])*5+int(c[2])+1:02d}',c[1],c[2],f'OUT{o+5}',o+6])
for k,n in enumerate(F):
    u=f'U{k+1}'
    for o,c in enumerate(order): led=f'D{k+1}{int(c[1])*5+int(c[2])+1:02d}'; w(L,u,o+6,f'OUT{o+5}',f'{n}_{c}'); w(L,led,'K','cathode',f'{n}_{c}'); w(L,led,'A','anode','5V')      # OUT5 to OUT29, in the order of the wires: no crossing
    for o in [*range(5),*range(30,36)]: w(L,u,o+1,f'OUT{o}','(open)')
    for p,nm,net in((37,'GND','GND'),(38,'ADDR0','3V3' if k&1 else 'GND'),(39,'ADDR1','3V3' if k&2 else 'GND'),(40,'VCC','3V3'),(41,'SDA','SDA'),(42,'SCL','SCL'),(43,'EN','LED_EN'),(44,'IREF',f'IREF{k+1}'),(45,'VCAP',f'VCAP{k+1}'),(46,'GND','GND'),('EP','GND','GND')): w(L,u,p,nm,net)
    for r,a,b in((f'C{k+1}',f'VCAP{k+1}','GND'),(f'C{k+5}','3V3','GND'),(f'R{k+1}',f'IREF{k+1}','GND'),(f'C{k+9}','5V','GND'),(f'R{k+5}',f'V_{n}',f'ON_{n}'),(f'R{k+9}',f'ON_{n}','GND')): w(L,r,1,'',a); w(L,r,2,'',b)
    w(L,f'D{k+1}','A','anode',f'V_{n}'); w(L,f'D{k+1}','K','cathode','5V')
    for e in('+X','-X'):
        for nm,net in(('V',f'V_{n}'),('D-','USB_DM'),('D+','USB_DP'),('GND','GND')): w(L,f'FINGER_{n}{e}',nm,'gold finger',net)
# which pin does what: chosen so that the wires cross as little as possible.  Three groups of the touch controller (G1 to G3); touch.c reads them in four rounds, never two neighbours at once
PIN=[(1,'VDD','3V3',''),(2,'PF0','LED_EN','wakes the four LED drivers'),(3,'PF1','(open)',''),(4,'NRST','NRST','reset, to a pad'),(5,'VDDA','3V3',''),(6,'PA0','T_M3','TSC_G1_IO1'),(7,'PA1','T_M0','TSC_G1_IO2'),(8,'PA2','T_M1','TSC_G1_IO3'),(9,'PA3','CS1','TSC_G1_IO4, sampling capacitor'),(10,'PA4','T_M2','TSC_G2_IO1'),(11,'PA5','T_P2','TSC_G2_IO2'),(12,'PA6','T_P1','TSC_G2_IO3'),(13,'PA7','CS2','TSC_G2_IO4, sampling capacitor'),(14,'PB0','T_P0','TSC_G3_IO2'),(15,'PB1','T_P3','TSC_G3_IO3'),(16,'PB2','CS3','TSC_G3_IO4, sampling capacitor'),(17,'VDDIO2','3V3','supply of PA8 to PA15'),(18,'PA8','(open)',''),(19,'PA9','ON_BR','1: Japan on top'),(20,'PA10','ON_NZ','1: Spain on top'),(21,'PA11','USB_DM','USB'),(22,'PA12','USB_DP','USB'),(23,'PA13','SWDIO','to a pad'),(24,'PA14','SWCLK','to a pad'),(25,'PA15','ON_ES','1: New Zealand on top'),(26,'PB3','ON_JP','1 when the Japan side is down on the pins, so Brazil is on top'),(27,'PB4','(open)',''),(28,'PB5','(open)',''),(29,'PB6','SCL','I2C1, 400 kHz'),(30,'PB7','SDA','I2C1'),(31,'PF11-BOOT0','BOOT0','10 k to GND, to a pad'),(32,'PB8','(open)',''),('EP','GND','GND','')]
for p,n,net,_ in PIN: w(L,'U5',p,n,net)
with open(J('pins.csv'),'w',newline='') as f: q=csv.writer(f); q.writerow(['pin','name','net','what']); q.writerows(PIN)
for r,a,b in(('C13','3V3','GND'),('C14','3V3','GND'),('C15','3V3','GND'),('C16','CS1','GND'),('C17','CS2','GND'),('C18','CS3','GND'),('C19','5V','GND'),('C20','3V3','GND'),('R13','SDA','3V3'),('R14','SCL','3V3'),('R15','BOOT0','GND')): w(L,r,1,'',a); w(L,r,2,'',b)
for i,(e,q_) in enumerate([(e,q_) for e in 'PM' for q_ in range(4)]): w(L,f'R{16+i}',1,'',f'E_{e}{q_}'); w(L,f'R{16+i}',2,'',f'T_{e}{q_}')
for j,u,e,o in(('J1','U7','P',(3,0,1,2)),('J2','U8','M',(2,1,0,3))):        # the order in which the lines of the tongue lie (flat-pattern.json, contact_y_on_lamp).  J1 is turned the other way round than J2
    w(L,j,1,'','GND'); w(L,j,6,'','GND')
    for k_,q_ in enumerate(o): w(L,j,k_+2,'',f'E_{e}{q_}')
    for p,t_,q_ in((1,10,o[0]),(2,9,o[1]),(4,7,o[2]),(5,6,o[3])): w(L,u,p,f'D{(1,2,4,5).index(p)+1}',f'E_{e}{q_}'); w(L,u,t_,'through',f'E_{e}{q_}')
    w(L,u,3,'GND','GND'); w(L,u,8,'GND','GND')
    for q_ in range(4): w('skin',f'TOUCH_{e}{q_}','','copper of both layers and all plated star holes in it',f'E_{e}{q_}')
for p,n,net in((1,'VIN','5V'),(2,'GND','GND'),(3,'EN','5V'),(4,'NC','(open)'),(5,'VOUT','3V3')): w(L,'U6',p,n,net)
for i,net in enumerate(('SWDIO','SWCLK','NRST','BOOT0','3V3','GND')): w(L,'TP1',i+1,'pad',net)
A='power arm'
for p,n,net in(('A4 A9 B4 B9','VBUS','USB_5V'),('A1 A12 B1 B12 S','GND','GND'),('A5','CC1','CC1'),('B5','CC2','CC2'),('A6 B6','D+','USB_DP'),('A7 B7','D-','USB_DM'),('A8 B8','SBU','(open)')): w(A,'J3',p,n,net)
for r,a,b in(('R24','CC1','GND'),('R25','CC2','GND'),('F1','USB_5V','V_OUT'),('C21','V_OUT','GND')): w(A,r,1,'',a); w(A,r,2,'',b)
for p,n,net in((1,'I/O1','USB_DP'),(6,'I/O1','USB_DP'),(3,'I/O2','USB_DM'),(4,'I/O2','USB_DM'),(2,'GND','GND'),(5,'VBUS','USB_5V')): w(A,'U9',p,n,net)
for p,net in((1,'GND'),(2,'USB_DP'),(3,'USB_DM'),(4,'V_OUT')): w(A,'J4',p,'spring pin',net)
with open(J('connections.csv'),'w',newline='') as f: q=csv.writer(f); q.writerow('board,part,pin,pin_name,net'.split(',')); q.writerows(C)
N=collections.defaultdict(list); [N[(b if b!='skin' else L,n)].append(r) for b,r,p,m,n in C if n!='(open)']
one=[k for k,v in N.items() if len(v)<2]; parts={r for b,r,*_ in C if b==L and not r.startswith('FINGER') and not(r[0]=='D' and len(r)==4)}
import json; geo={p['ref'] for p in json.load(open('data/geometry.json'))['lamp']['parts']}; print('rows',len(C),'nets',len(N),'nets with one end',one,'| in the wiring but not placed',sorted(parts-geo),'| placed but not wired',sorted(geo-parts)); sys.exit(bool(one or parts^geo))
