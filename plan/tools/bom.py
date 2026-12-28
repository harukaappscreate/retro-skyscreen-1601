"""data/bom.csv: every part with maker, number, stock and the day it was seen; checks it against data/connections.csv and data/leds.csv.   python3 plan/tools/bom.py [folder with the data]"""
import csv,sys,os
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../data')
T='https://www.trustedparts.com/en/part/'; S='https://www.lcsc.com/product-detail/'
R=lambda a,b:[f'R{i}' for i in range(a,b+1)]; C=lambda *a:[f'C{i}' for i in a]; NO='not looked up (a common part)'; YES='saved page of '
# where, refs, count, use, maker, part number, stock and price as read, shop and day, link
B=[
('lamp',['D101 to D425'],100,'white LED 0.6 x 0.3 x 0.15 mm','Everlight','CSP0603AN101-WP30300563001-3T','5,050; 0.0688 USD (from 10)','LCSC C6768746, 2026-12-27',S+'C6768746.html'),
('lamp',['U1','U2','U3','U4'],4,'LED driver, 36 outputs, 29 kHz','Texas Instruments','LP5036RJVR','27,073; 3.58 USD','DigiKey, 2026-12-28 (Mouser: 79)',T+'texas-instruments/LP5036RJVR'),
('lamp',['U5'],1,'the chip: rules, touch, USB','STMicroelectronics','STM32F042K6U6','1,914; 3.07 USD','Mouser, 2026-12-28 (DigiKey: 2,803)',T+'stmicroelectronics/STM32F042K6U6'),
('lamp',['U6'],1,'3.3 V','Diodes Incorporated','AP2112K-3.3TRG1','196,379; 0.28 USD','Mouser, 2026-12-28','https://www.digikey.ca/en/products/detail/diodes-incorporated/AP2112K-3-3TRG1/4505257'),
('lamp',['U7','U8'],2,'takes sparks from fingers, 0.5 pF','Texas Instruments','TPD4E05U06DQAR','478,060; 0.91 USD','Mouser, '+YES+'2026-12-23',T+'texas-instruments/TPD4E05U06DQAR'),
('lamp',['D1','D2','D3','D4'],4,'diode 1 A, SOD-323','JSCJ','B5819WS','313,560; 0.0127 USD','LCSC C22624, '+YES+'2026-12-25',S+'C22624.html'),
('lamp',['J1','J2'],2,'socket for the tongue of the skin, 6 contacts, 0.5 mm, 1.0 mm high','Hirose','FH34SRJ-6S-0.5SH(50)','47,860; 0.052 USD','LCSC C224194, '+YES+'2026-12-25',S+'C224194.html'),
('lamp',R(1,4),4,'4.99k 1% 0402, current of the LEDs','Yageo','RC0402FR-074K99L','532,600; 0.0006 USD','LCSC C137965, '+YES+'2026-12-19','https://lcsc.com/product-detail/Chip-Resistor-Surface-Mount_YAGEO-RC0402FR-074K99L_C137965.html'),
('lamp',R(5,8),4,'1k 1% 0402, which country is up','Yageo','RC0402FR-071KL',NO,'',''),
('lamp',R(9,12),4,'1.5k 1% 0402, which country is up','Yageo','RC0402FR-071K5L',NO,'',''),
('lamp',['R15'],1,'10k 1% 0402','Yageo','RC0402FR-0710KL','6,643,900; 0.0006 USD','LCSC C60490, '+YES+'2026-12-26',S+'C60490.html'),
('lamp',['R13','R14'],2,'4.7k 1% 0402','Yageo','RC0402FR-074K7L',NO,'',''),
('lamp',R(16,23),8,'2.2k 1% 0402','Yageo','RC0402FR-072K2L',NO,'',''),
('lamp',C(1,2,3,4,15),5,'1 uF 25 V X5R 0402','Samsung','CL05A105KA5NQNC','6,654,600','LCSC C52923, '+YES+'2026-12-27',S+'C52923.html'),
('lamp',C(5,6,7,8,13,14),6,'100 nF 16 V X7R 0402','Samsung','CL05B104KO5NNNC','7,665,300','LCSC C1525, '+YES+'2026-12-27',S+'C1525.html'),
('lamp + stand',C(9,10,11,12,20,21),6,'10 uF 25 V X5R 0603 (C21 on the power arm)','Samsung','CL10A106KP8NNNC','149,320','LCSC C19702, '+YES+'2026-12-27',S+'C19702.html'),
('lamp',C(16,17,18),3,'10 nF 50 V C0G 0603, measures the touch','muRata','GRM1885C1H103JA01J','3,360; 0.0366 USD','LCSC C2215227, '+YES+'2026-12-22',S+'C2215227.html'),
('lamp',C(19),1,'1 uF 25 V 0603','Samsung','CL10A105KA8NNNC',NO,'',''),
('stand',['J3'],1,'USB-C socket','GCT','USB4105-GF-A','331,096; 0.80 USD','Mouser, '+YES+'2026-12-26','https://www.mouser.es/ProductDetail/640-USB4105-GF-A'),
('stand',['F1'],1,'fuse that comes back, 0.75 A, 1812','Bourns','MF-MSMF075-2','77,737; 0.32 USD','DigiKey, 2026-12-28 (Mouser: 11,589)',T+'bourns/MF-MSMF075-2'),
('stand',['U9'],1,'takes sparks from the USB plug','STMicroelectronics','USBLC6-2SC6','53,579; 0.61 USD','DigiKey, '+YES+'2026-12-25',T+'stmicroelectronics/USBLC6-2SC6'),
('stand',['R24','R25'],2,'5.1k 1% 0402','Yageo','RC0402FR-075K1L',NO,'',''),
('by hand',['J4'],1,'four spring pins, right angle. Soldered by the builder, not by the factory: its height is set in the stand','Mill-Max','829-22-004-20-001101','839; 8.23 USD','Mouser, 2026-12-28 (DigiKey: 442)',T+'mill-max/829-22-004-20-001101'),
('by hand',['magnet'],2,'neodymium magnet 10 x 3 x 3 mm, magnetized through 3 mm, N45','NeoMag','NB01000300311','in stock; 77 JPY','NeoMag, 2026-12-28','https://neomagshop.jp/products/NB01000300311'),
('by hand',['bar'],1,'square bar of bright mild steel 10 x 10 x 150 mm. It must be steel: the magnets pull it','any','cut to length','the shop lists 10 x 10; its price was not visible (8 x 8: 1,538 JPY)','MonotaRO, 2026-12-28','https://www.monotaro.com/g/01126683/'),
('by hand',['ball'],1,'clear plastic ball, 120 mm outside, in two halves','any','clear ball box 120 mm','1,028 JPY','Hands, 2026-12-27','https://item.rakuten.co.jp/hands-net/2400005479555/'),
('by hand',['tape'],1,'clear double-sided tape for the back of the skin (transfer tape without a carrier)','3M','467MP or 468MP',NO,'',''),
]
with open(os.path.join(OUT,'bom.csv'),'w',newline='',encoding='utf-8') as f: q=csv.writer(f,lineterminator='\n'); q.writerow('board,refs,count,use,maker,part,stock and price as read,shop and day,link'.split(',')); q.writerows([w,' '.join(r),n,u,m,p,s,d,l] for w,r,n,u,m,p,s,d,l in B)
LED={r['led'] for r in csv.DictReader(open(os.path.join(OUT,'leds.csv')))}
want={r['part'] for r in csv.DictReader(open(os.path.join(OUT,'connections.csv'))) if r['board']!='skin' and not r['part'].startswith(('FINGER','TP','DJP','DES','DBR','DNZ'))}-LED
E=[b for b in B if b[5] not in('NB01000300311','cut to length','clear ball box 120 mm','467MP or 468MP')]; have=[x for b in E[1:] for x in b[1]]; led=len(LED)
bad=(want^set(have)) or len(have)!=len(set(have)) or led!=B[0][2] or any(len(b[1])!=b[2] for b in E[1:])
print('lines',len(B),'| parts on boards',len(have)+led,'| missing or extra',sorted(want^set(have)),'| WRONG' if bad else '| parts match the wiring'); sys.exit(bool(bad))
