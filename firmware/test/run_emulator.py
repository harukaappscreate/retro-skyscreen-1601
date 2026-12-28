"""The finished file (dist/retro-skyscreen-1601.bin), byte for byte, runs in an emulated Cortex-M0 (Unicorn). Round it: models of the registers that it uses, of the four LED drivers (LP5036), of the
eight touch areas with their capacity, and a small USB host. Nobody has tried it on the real board.   python3 run_emulator.py [runs of data/test_vectors.json, 8 = all]"""
import sys,os,struct,json,math
from unicorn import *; from unicorn.arm_const import *
H=os.path.dirname(os.path.abspath(__file__))+'/'; FW=open(H+'../dist/retro-skyscreen-1601.bin','rb').read(); VEC=json.load(open(H+'../../data/test_vectors.json'))['runs']
GPR=[*range(UC_ARM_REG_R0,UC_ARM_REG_R0+13),UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_XPSR]; FACE=['JP','ES','BR','NZ']; AREA=['P0','P1','P2','P3','M0','M1','M2','M3']
GROUP={(1,1):'M3',(1,2):'M0',(1,3):'M1',(2,1):'M2',(2,2):'P2',(2,3):'P1',(3,2):'P0',(3,3):'P3'}                                          # data/pins.csv
SIDES={'JP':['P3','M3','M1','P1'],'ES':['P0','M0','M2','P2'],'BR':['P1','M1','M3','P3'],'NZ':['P2','M2','M0','P0']}                                  # table of the design: far, left, near, right
import csv; LED={(r['face'],int(r['output'][3:])):(int(r['i']),int(r['j'])) for r in csv.DictReader(open(H+'../../data/leds.csv'))}
class Chip:
    def __init__(s,up=None,flash=None,idle=31.,vih=.55,cs=10000.,from_rom=False,patch=None,timing=False):
        s.flash=bytearray((flash or FW).ljust(0x8000,b'\xff')); s.patch=patch; s.up=up; s.idle={a:idle+(i%3)*2 for i,a in enumerate(AREA)}; s.hand={a:0. for a in AREA}; s.vih=vih; s.cs=cs; s.bad=[]; s.t=0; s.rom=False; s.saves=0; s.erased=0; s.resets=0; s.nak=False; s.drv={0x30+i:bytearray(256) for i in range(4)}
        u=s.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS,UC_CPU_ARM_CORTEX_M0); u.mem_map(0x08000000,0x8000); u.mem_map(0x20000000,0x2000); u.mem_map(0x40000000,0x30000); u.mem_map(0x48000000,0x2000); u.mem_map(0xE000E000,0x1000); u.mem_map(0x1FFFC000,0x4000)
        u.mem_write(0x1FFFC400,struct.pack('<II',0x20001000,0x1FFFC501)); u.mem_write(0x1FFFC500,b'\x00\xbe'*4); u.mem_write(0x1FFFF7AC,b'\x31\x00\x2a\x00\x0e\x43\x4e\x33\x31\x31\x38\x20'); s.load()
        for r,f in((UC_HOOK_MEM_READ,s.read),(UC_HOOK_MEM_WRITE,s.write)): u.hook_add(r,f,begin=0x40000000,end=0x48001FFF); u.hook_add(r,f,begin=0xE000E000,end=0xE000EFFF)
        u.hook_add(UC_HOOK_MEM_WRITE,s.flashwrite,begin=0x08000000,end=0x08007FFF); u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,s.beyond,begin=0x20001800,end=0x20001FFF); u.hook_add(UC_HOOK_INTR,s.intr); timing and u.hook_add(UC_HOOK_BLOCK,s.block)
        u.hook_add(UC_HOOK_MEM_READ_UNMAPPED|UC_HOOK_MEM_WRITE_UNMAPPED|UC_HOOK_MEM_FETCH_UNMAPPED,s.lost); s.power(); s.most=s.ins=0
        if from_rom: s.put(0x40010000,1); s.nvic=0x80000080; s.pend=0x80000000                                                            # ST's program jumps here: the ROM is still in front, an interrupt waits
    def load(s):
        c=bytearray(s.flash); n=0                                                                                                              # "sleep" becomes "stop here", so that the emulator can go on with the time
        for i in range(0,0x7C00,2):
            if c[i:i+2]==b'\x30\xbf': c[i:i+2]=b'\x00\xbe'; n+=1
        if s.patch: s.patch(c)
        s.u.mem_write(0x08000000,bytes(c)); s.sleeps=n
    def power(s):
        for a,n in((0x40000000,0x30000),(0x48000000,0x2000),(0xE000E000,0x1000)): s.u.mem_write(a,bytes(n))
        s.reset()
    def reset(s):
        s.ep=0; s.usbreset=False; s.nvic=s.pend=0; s.flag=0; s.i2c=('idle',0,0,[]); s.dog=None; s.fed=0; s.key=0; s.nextbeat=None; s.out={0x48000000:0,0x48000400:0,0x48001400:0}; s.put(0x40010000,0)
        for a,n in((0x40000000,0x10000),(0x40021000,0x4000),(0x48000000,0x2000),(0xE000E000,0x400)): s.u.mem_write(a,bytes(n))
        sp,pc=struct.unpack('<II',s.u.mem_read(0x08000000,8)); s.u.reg_write(UC_ARM_REG_SP,sp); s.u.reg_write(UC_ARM_REG_PRIMASK,0); s.pc=pc|1; s.again=False
        for a in s.drv: s.drv[a][:]=bytes(256); s.drv[a][1]=0x3C; s.drv[a][8:20]=b'\xff'*12
    def lost(s,u,k,a,n,v,x): s.bad.append('access to %08x at %08x'%(a,u.reg_read(UC_ARM_REG_PC))); return False
    def beyond(s,u,k,a,n,v,x): s.bad.append('memory behind the end %08x'%a)
    def block(s,u,a,n,x): s.ins+=n//2
    def intr(s,u,n,x): s.halt=1; u.emu_stop()
    def put(s,a,v): s.u.mem_write(a,struct.pack('<I',v&0xFFFFFFFF))
    def get(s,a): return struct.unpack('<I',s.u.mem_read(a,4))[0]
    def half(s,a): return struct.unpack('<H',s.u.mem_read(a,2))[0]
    def flashwrite(s,u,k,a,n,v,x):
        if not s.get(0x40022010)&1 or n!=2 or s.u.mem_read(a,2)!=b'\xff\xff' or a<0x08007C00: s.bad.append('writes into the flash at %08x'%a)
        s.flash[a&0x7FFF:(a&0x7FFF)+2]=struct.pack('<H',v&0xFFFF); s.saves+=1
    # ---- registers with a life of their own
    def read(s,u,k,a,n,v,x):
        b=a&~3; r=None
        if b==0x40021034: c=s.get(b); r=(c&~(1<<17))|(c>>16&1)<<17
        elif b==0x40021004: c=s.get(b); r=(c&~12)|(c&3)<<2
        elif b==0x4002200C: r=0
        elif b==0xE000E010: r=(s.get(b)&~(1<<16))|s.flag<<16; s.flag or u.emu_stop(); s.flag=0        # it waits for the next millisecond
        elif b==0x40005C00: r=s.ep
        elif b==0x40005C44: r=(1<<10 if s.usbreset else 0)|(1<<15 if s.ep&0x8080 else 0)|(16 if s.ep&0x8000 else 0)
        elif b==0x40005418: st,_,n_,_=s.i2c; r={'idle':1,'nack':1<<4|1<<5,'wr':3 if n_ else 1<<5}[st]
        elif b in(0x48000010,0x48000410):
            f=s.up and FACE[(FACE.index(s.up)+2)&3]; r=({'BR':1<<9,'NZ':1<<10,'ES':1<<15}.get(f,0) if b==0x48000010 else 1<<3 if f=='JP' else 0)
        if r is not None: s.put(b,r)
    def write(s,u,k,a,n,v,x):
        b=a&~3; v&=0xFFFFFFFF
        if b in(0x48000018,0x48000418,0x48001418): s.out[b-0x18]=(s.out[b-0x18]|v&0xFFFF)&~(v>>16)
        elif b==0x40005C00: t=s.ep; s.ep=(t&0x7070&~0x3030)|((t^v)&0x3030)|(v&0x070F)|(t&v&0x8080)|(t&0x0800)
        elif b==0x40005C44 and not v&1<<10: s.usbreset=False
        elif b==0xE000E100: s.nvic|=v
        elif b==0xE000E180: s.nvic&=~v
        elif b==0xE000E280: s.pend&=~v
        elif b==0xE000ED0C and v==0x05FA0004: s.again=True; u.emu_stop()
        elif b==0xE000E010: s.nextbeat=s.t+(s.get(0xE000E014)+1)//48000 if v&2 else None
        elif b==0x40024000 and v&2: s.touch(v)
        elif b==0x40024008: s.put(0x4002400C,s.get(0x4002400C)&~v)
        elif b==0x40005404 and v&1<<13:
            dev=v>>1&0x7F; ok=dev in s.drv and s.out[0x48001400]&1 and not s.nak; s.i2c=('wr' if ok else 'nack',dev,v>>16&255,[])
        elif b==0x40005428:
            st,dev,n_,buf=s.i2c; buf.append(v&255); s.i2c=(st,dev,n_-1,buf)
            if len(buf)>1: s.drv[dev][(buf[0]+len(buf)-2)&255]=v&255
        elif b==0x4000541C and v&1<<5: s.i2c=('idle',0,0,[])
        elif b==0x40005400 and not v&1: s.i2c=('idle',0,0,[])
        elif b==0x40003000: s.dog=2.0 if v==0xCCCC else s.dog; s.fed=s.t
        elif b==0x40022004: s.key=1 if v==0x45670123 else 2 if v==0xCDEF89AB and s.key==1 else 0
        elif b==0x40022010 and v==0x42:
            if s.key!=2 or s.get(0x40022014)!=0x08007C00: s.bad.append('erases the wrong page')
            s.flash[0x7C00:0x8000]=b'\xff'*0x400; s.u.mem_write(0x08007C00,b'\xff'*0x400); s.erased+=1
    def touch(s,cr):
        ch,gr=s.get(0x40024028),s.get(0x40024030)&7; caps=s.get(0x40024020)
        if cr&16 or s.get(0x40024010) or caps!=0x888 or s.get(0x48000020)!=0x33333333 or s.get(0x48000000)&0xFFFF!=0xAAAA: s.bad.append('touch is set up wrongly %x'%cr)
        flags=1; most=(256<<(cr>>5&7))-1
        for g in(1,2,3):
            c=[i for i in(1,2,3,4) if ch>>(4*(g-1)+i-1)&1]
            if not gr>>(g-1)&1: continue
            if len(c)!=1: s.bad.append('two areas in one group'); continue
            a=GROUP[g,c[0]]; n=int(math.log(1/(1-s.vih))*s.cs/(s.idle[a]+s.hand[a])); 
            if n>most: n=most; flags|=2
            s.put(0x40024034+4*(g-1),n)
        s.put(0x4002400C,flags); s.put(0x40024000,cr&~2)
    # ---- time: one millisecond at a time, or until the program waits
    def call(s,vector):
        if s.u.reg_read(UC_ARM_REG_PRIMASK)&1:                                  # asleep with the interrupts shut: the interrupt wakes it and is served right after "cpsie i"
            if s.u.mem_read(s.pc&~1,2)!=b'\x62\xb6': return False
            s.u.reg_write(UC_ARM_REG_PRIMASK,0); s.pc+=2
        base=0x1FFFC400 if s.get(0x40010000)&3==1 else 0x08000000; pc=s.get(base+4*vector); keep=[s.u.reg_read(r) for r in GPR]; sp=keep[13]-32&~7; s.u.reg_write(UC_ARM_REG_SP,sp); s.u.reg_write(UC_ARM_REG_LR,0x080003F1); s.u.reg_write(UC_ARM_REG_IPSR,vector)
        s.halt=0; s.go(pc|1,0x080003F0,0)
        if not s.again: [s.u.reg_write(r,v) for r,v in zip(GPR,keep)]
        s.u.reg_write(UC_ARM_REG_IPSR,0); return True
    def go(s,pc,until,n):
        try: s.u.emu_start(pc,until,count=n)
        except UcError as e: s.bad.append(f'{e} at %08x'%s.u.reg_read(UC_ARM_REG_PC))
    def irq(s):
        k=0
        while (s.usbreset or s.ep&0x8080) and s.nvic>>31&1 and s.get(0x40005C40)&0x8400 and not s.again and k<4: k+=1; s.call(47)
    def ms(s):
        if s.rom or s.bad: return
        s.t+=1; c=s.get(0xE000E010)
        if c&1 and s.get(0xE000E014)==47999: s.flag=1
        s.irq(); beat=False
        if s.nextbeat and s.t>=s.nextbeat and c&1: beat=s.call(15); s.nextbeat+=(s.get(0xE000E014)+1)//48000 if beat else 0
        if beat: s.ins=0
        if not s.again: s.halt=0; s.go(s.pc,0,3000 if s.patch and s.t>1000 else 0); s.pc=(s.u.reg_read(UC_ARM_REG_PC)+(2 if s.halt else 0))|1; s.most=max(s.most,s.ins)
        if s.dog and s.t-s.fed>1000*s.dog: s.again=True; s.dogged=True
        if s.again: s.resets+=1; s.reset()
        elif 0x1FFFC500<=(s.pc&~1)<0x1FFFC600: s.rom=True
    def run(s,ms):
        for _ in range(ms): s.ms()
        return s
    # ---- a computer at the other end of the cable
    def plug(s):
        for _ in range(1500):
            if s.get(0x40005C58)&0x8000 and s.nvic>>31&1: break
            s.ms()
        s.usbreset=True; s.ep=0; s.addr=0; s.run(3)
    def there(s): d=s.get(0x40005C4C); return d&0x80 and d&0x7F==s.addr
    def stage(s,bit,shift):
        for _ in range(60):
            q=s.ep>>shift&3
            if q==1: return False
            if q==3 and s.there(): return True
            s.ms()
        raise RuntimeError('USB: no answer')
    def control(s,typ,req,val,idx,n):
        assert s.there(),'does not listen to its address'; tx,rx=s.half(0x40006000),s.half(0x40006004); s.u.mem_write(0x40006000+rx,struct.pack('<BBHHH',typ,req,val,idx,n)); s.ep=(s.ep&~0x3030)|0x8000|0x0800|0x2020|0x4040; s.irq(); s.ep&=~0x0800 if not s.ep&0x8000 else 0xFFFF; got=b''
        if typ&0x80 and n:
            while True:
                if not s.stage(1,4): return None
                c=s.half(0x40006002)&0x3FF; got+=bytes(s.u.mem_read(0x40006000+tx,c)); s.ep=(s.ep&~0x30)|0x20|0x80; s.irq()
                if c<64 or len(got)>=n: break
            assert s.stage(1,12); s.ep=(s.ep&~0x3000)|0x2000|0x8000; s.irq()
        else:
            if not s.stage(1,4): return None
            assert s.half(0x40006002)&0x3FF==0; s.ep=(s.ep&~0x30)|0x20|0x80; s.irq()
        return got
    def enumerate(s):
        s.plug(); a=s.control(0x80,6,0x100,0,64); s.usbreset=True; s.ep=0; s.run(3); assert s.control(0,5,17,0,0)==b''; s.addr=17; s.run(2)
        d=s.control(0x80,6,0x100,0,18); c=s.control(0x80,6,0x200,0,9); c=s.control(0x80,6,0x200,0,c[2]|c[3]<<8); w=[s.control(0x80,6,0x300+i,0x409,255) for i in(1,2)]; assert a==d; ok=s.control(0,9,1,0,0)==b'' and s.control(0x80,8,0,0,1)==b'\x01'; return d,c,[x[2:].decode('utf-16le') for x in w],ok
    # ---- what you would see
    def ceiling(s):
        """light of the 25 cells on the ceiling, from the registers of the driver whose face looks up, and how many other drivers are awake"""
        on=[a for a in s.drv if s.drv[a][0]&0x40 and s.out[0x48001400]&1]; o=[0.]*25
        for a in on:
            if a!=0x30+FACE.index(s.up): continue
            for q in range(5,30): i,j=LED[s.up,q]; o[(4-i)*5+4-j]=s.drv[a][0x14+q]/255*(s.drv[a][8+q//3]/255)
        return o,len(on)
    def hands(s,mask,pf=100.):
        for a in AREA: s.hand[a]=0.
        for k in range(4):
            if mask>>k&1: s.hand[SIDES[s.up][k]]=pf
fails=0
def ok(n,c,x=''):
    global fails; fails+=not c; print('OK ' if c else 'NG ',n,x,flush=True)
if __name__=='__main__':
    many=int(sys.argv[1]) if len(sys.argv)>1 else 8; import subprocess; sym={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(['arm-none-eabi-nm',H+'../build/game.elf'],capture_output=True,text=True).stdout.splitlines() if len(l.split())==3}; C=sym['c']
    # 1. every country: the right driver, one light in the middle, in about a second
    r=[]
    for up in FACE:
        c=Chip(up); t=0
        while c.ceiling()[0][12]<.5 and t<3000 and not c.bad: c.ms(); t+=1
        c.run(3000); o,n=c.ceiling(); r.append((up,t/1000,n,round(o[12],2),round(sum(o)-o[12],2),c.get(C+4),c.bad))
    ok('plugged in: one star light, only on the face that looks up, after about 1.3 s',all(q[2]==1 and q[3]>.98 and q[4]==0 and q[1]<1.6 and not q[6] for q in r),r); ok('country -> game: Japan 0, Spain 3, Brazil 2, New Zealand 1',[q[5] for q in r]==[0,3,2,1])
    # 2. the test vectors, from the hand to the light: capacity -> count -> touch -> game -> driver
    for v in VEC[:many]:
        up=['JP','NZ','BR','ES'][v['game']]; c=Chip(up,idle=27+v['game']*3,vih=.5+.04*v['game']); c.run(1200); lag=1; tape=dict(map(tuple,v['touches'])); pics={p['tick']:p for p in v['pictures']}; worst=0; n=0
        while c.get(c_beat:=sym['beat'])<20: c.ms()
        keep=v["seed"]; c.put(C,keep); tick=0
        while tick<1500+lag and not c.bad:
            b=c.get(c_beat)
            if tick+1 in tape: c.hands(tape[tick+1],35. if v['people']==1 else 100.)
            while c.get(c_beat)==b and not c.bad: c.ms()
            tick+=1; keep=c.get(C) if c.get(C+12) else keep; c.put(C,keep)      # the night sky stirs the seed (how long somebody waits); here it has to stay the one of the vector
            if tick-lag in pics: p=pics[tick-lag]; c.run(15); o,_=c.ceiling(); worst=max(worst,max(abs(a-b_) for a,b_ in zip(o,p['light']))); n+=c.get(C+8+4)==p['state']
        ok(f"{v['name']}, {v['people']} at the globe, {len(tape)} changes of the hands: the same light as on the page",worst<.0045 and n==10 and not c.bad,('largest difference %.4f'%worst,n,c.bad))
    # 3. hands
    c=Chip('JP'); c.run(1200); c.run(11500); ok('10 s of calm: the values of the untouched globe are kept, once',c.erased==1 and c.saves==9 and not c.bad,[struct.unpack('<9H',c.flash[0x7C00:0x7C12])]); c.run(12000); ok('and not again',c.erased==1)
    f=bytes(c.flash); c=Chip('JP',flash=f); c.hands(5); c.run(6000); a=c.get(C+12); c.hands(0); c.run(1000); c.hands(1); c.run(700); ok('put down with both hands: waits until they are gone, then starts',a==0 and c.get(C+12) in(1,2) and not c.bad,(a,c.get(C+12)))
    c=Chip('JP'); c.run(3000); c.hands(1,9.); c.run(1500); a=c.get(C+12); c.hands(0); c.run(500); c.hands(1,14.); c.run(300); ok('9 pF is no hand, 14 pF is one',a==0 and c.get(C+12)==1,(a,c.get(C+12)))
    # 4. trouble
    c=Chip('BR'); c.run(2500); c.nak=True; c.run(300); c.nak=False; [c.drv[a].__setitem__(slice(0,256),bytes(256)) for a in c.drv]; c.run(300); ok('a driver loses its settings: it is woken up again',c.ceiling()[0][12]>.9 and not c.bad)
    c=Chip(None); c.run(4000); ok('nothing on the four lines: stays dark, does not fall over',sum(sum(c.drv[a][0x14:0x38]) for a in c.drv)==0 and c.resets==0 and not c.bad)
    # 5. USB
    c=Chip('JP',from_rom=True); d,cf,w,k=c.enumerate(); t=c.t; ok('a computer finds the door in the first second, also right after ST\'s program',k and struct.unpack('<HH',d[8:12])==(0x1209,1) and len(cf)==27 and cf[14:17]==b'\xfe\x01\x01' and t<1000 and not c.bad,(w,f'{t} ms'))
    ok('asks nonsense: says no and goes on',c.control(0x80,6,0x600,0,10) is None and c.control(0x21,1,0,0,0) is not False and c.control(0xA1,3,0,0,6)==bytes(6)); c.run(3000); ok('the game runs beside it',c.ceiling()[0][12]>.98 and c.control(0xA1,5,0,0,1)==b'\0')
    a=c.control(0x21,0,1000,0,0); c.run(60); ok('dfu-util says "detach" in the middle of the game: unplugs, starts again, goes into ST\'s program',a==b'' and c.rom and c.resets==1 and c.get(0x40010000)&3==1 and c.out[0x48001400]>>11&1 and c.get(0x48001400)>>22&3==1 and not c.bad,('stack %08x'%c.u.reg_read(UC_ARM_REG_SP)))
    def hang(code):
        m=sym['main']&~1; code[m-0x08000000:m-0x08000000+2]=b'\xfe\xe7'
    c=Chip('JP',patch=hang); c.enumerate(); c.run(4000); a=c.control(0x21,0,1000,0,0); c.run(60); ok('a new game that hangs at once: the door still opens',c.rom and not c.bad,c.bad)
    def deaf(code):
        m=sym['main']&~1; code[m-0x08000000:m-0x08000000+4]=b'\x72\xb6\xfe\xe7'
    c=Chip('JP',patch=deaf); c.run(3000); c=Chip('JP',patch=deaf); c.enumerate(); a=c.control(0x21,0,1000,0,0); c.run(60); ok('a new game that shuts out everything: the first second after plugging in is enough',c.rom and not c.bad and a==b'')
    c=Chip('JP',flash=FW[:4096]); c.run(2500); c.enumerate(); ok('no game in the flash: the door waits',not c.bad and c.resets==0); a=c.control(0x21,0,1000,0,0); c.run(60); ok('and opens',c.rom)
    c=Chip('JP'); c.run(1500); c.u.reg_write(UC_ARM_REG_SP,0x08001000); u=c.u; c.pc=(sym['Fault_Handler']|1); c.run(3000); ok('a crash: starts again by itself',c.resets==1 and c.ceiling()[0][12]>.98 and not c.bad,(c.resets,c.bad))
    c=Chip('JP',timing=True); c.run(1500); c.hands(15); c.run(2000); c.hands(0); c.run(500); [ (c.hands(1<<(k&3)),c.run(200),c.hands(0),c.run(300)) for k in range(20)]; ok('the slowest beat: %d instructions. There are 960,000 clocks for it'%c.most,c.most<500000)
    print('ALL OK' if not fails else f'{fails} WRONG'); sys.exit(fails>0)
