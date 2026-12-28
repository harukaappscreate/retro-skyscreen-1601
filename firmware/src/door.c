// THE DOOR: the first 4 KB of the flash. It starts first and stays awake beside the game.
// For one second after power-on it does nothing but listen to USB. Then it starts the game. When a computer asks for new firmware (dfu-util does), it goes into ST's own program, which writes the flash.
// So a new game can be written while the globe stands in its stand, even when the old game hangs. The door itself is not touched: only write from 0x08001000 on.
// USB: one device, one interface "DFU, running", control transfers only. Checked with a calculated USB host (test/run_emulator.py), never with a real computer.
#include "regs.h"
#define VID 0x1209                                       // pid.codes' number for private tests. Get your own before you give this to others
#define PID 0x0001
void Reset_Handler(void);
static volatile uint32_t*const EP0=(volatile uint32_t*)USB;
typedef struct{ const uint8_t*p; uint16_t n; uint8_t address,go,last; } Talk;      // what is being sent, new address, "into the ROM after this answer"
static Talk t;
static uint8_t few[8];

static const uint8_t DEVICE[18]={18,1,0,2,0,0,0,64,VID&255,VID>>8,PID&255,PID>>8,0x10,0,1,2,0,1};
static const uint8_t CONFIG[27]={9,2,27,0,1,1,0,0x80,250, 9,4,0,0,0,0xFE,1,1,2, 9,0x21,0x09,0xE8,3,0,4,0x1A,1};                       // 500 mA; DFU 1.1a, running, detaches by itself
static const char*const TEXT[2]={"haruka_apps","RETRO SKYSCREEN 1601"};
static uint8_t words[2+2*20];

static void reset(void){ __asm volatile("dsb"); R(AIRCR)=0x05FA0004; __asm volatile("dsb"); for(;;); }
static void stat(uint32_t rx,uint32_t tx){ uint32_t v=EP0[0]; EP0[0]=(v&0x070F)|0x8080|((v^(rx<<12|tx<<4))&0x3030); }                  // 1 stall, 2 wait, 3 ready. These bits change where a 1 is written
static void send(void){ uint32_t n=t.n>64?64:t.n; volatile uint16_t*m=(volatile uint16_t*)(USB_PMA+64); for(uint32_t i=0;i<n;i+=2)*m++=(uint16_t)(t.p[i]|(i+1<n?t.p[i+1]:0)<<8); H(USB_PMA+2)=(uint16_t)n; t.p+=n; t.n=(uint16_t)(t.n-n); stat(3,3); }
static void answer(const uint8_t*p,uint32_t n,uint32_t want){ t.last=n<want&&n%64==0&&n; t.p=p; t.n=(uint16_t)(n<want?n:want); send(); }
static void setup(const volatile uint16_t*q){
    uint32_t type=q[0]&255,req=q[0]>>8,val=q[1],len=q[3]; for(int i=0;i<8;i++)few[i]=0; t.n=0; t.last=0;
    if(type==0x80&&req==6){
        if(val>>8==1){ answer(DEVICE,18,len); return; } if(val>>8==2&&!(val&255)){ answer(CONFIG,27,len); return; }
        if(val==0x300){ few[0]=4; few[1]=3; few[2]=9; few[3]=4; answer(few,4,len); return; }
        if(val>>8==3&&(val&255)<=2){ const char*s=TEXT[(val&255)-1]; uint32_t n=0; while(s[n]){ words[2+2*n]=(uint8_t)s[n]; words[3+2*n]=0; n++; } words[0]=(uint8_t)(2+2*n); words[1]=3; answer(words,2+2*n,len); return; }
    }
    else if((type&0xE0)==0x80&&req==0){ answer(few,2,len); return; }                                                                    // status
    else if(type==0x80&&req==8){ few[0]=1; answer(few,1,len); return; } else if(type==0x81&&req==10){ answer(few,1,len); return; }
    else if(type==0xA1&&req==3){ answer(few,6,len); return; } else if(type==0xA1&&req==5){ answer(few,1,len); return; }                 // DFU: "all is well, the application runs"
    else if(type==0x21&&req==0){ t.go=1; answer(few,0,0); return; }                                                                      // DFU: detach
    else if(!(type&0x80)&&len==0&&type<3){ if(type==0&&req==5)t.address=(uint8_t)(val|0x80); answer(few,0,0); return; }                 // address, configuration, interface, features
    stat(1,1);
}
void usb_handler(void){
    uint32_t s=R(USB+0x44);
    if(s&1u<<10){ R(USB+0x44)=0xFFFF&~(1u<<10); H(USB_PMA)=64; H(USB_PMA+2)=0; H(USB_PMA+4)=128; H(USB_PMA+6)=0x8400; R(USB+0x50)=0; EP0[0]=0x0200; stat(3,2); R(USB+0x4C)=0x80; t.address=0; t.go=0; return; }
    if(!(s&1u<<15)||s&15)return;
    uint32_t v=EP0[0];
    if(v&0x8000){                                        // something came
        uint16_t q[4]; const volatile uint16_t*m=(const volatile uint16_t*)(USB_PMA+128); for(int i=0;i<4;i++)q[i]=m[i];
        EP0[0]=v&0x070F; if(v&0x0800)setup(q); else stat(3,2);
    } else if(v&0x80){                                   // an answer has arrived
        EP0[0]=(v&0x070F)|0x8000; if(t.address){ R(USB+0x4C)=t.address; t.address=0; }
        if(t.go){ OPENED=0; TO_ROM=ROM_KEY; R(USB+0x58)=0; for(volatile int i=0;i<60000;i++); reset(); }                                 // unplug, 5 ms, start again
        if(t.n)send(); else if(t.last){ t.last=0; send(); }
    }
}
static void fault(void){ reset(); }
__attribute__((naked)) static void pass(void){ __asm volatile(".syntax unified\n mrs r0,ipsr\n lsls r0,r0,#2\n ldr r1,=0x08001000\n ldr r0,[r1,r0]\n bx r0\n .ltorg"); }        // everything else belongs to the game: its own table is asked
__attribute__((section(".vectors"),used)) void(*const vectors[48])(void)={ (void(*)(void))0x20001800,Reset_Handler,pass,fault,[11]=pass,[14]=pass,[15]=pass,[16 ... 46]=pass,[47]=usb_handler };

__attribute__((noreturn)) static void jump(uint32_t table){ uint32_t sp=R(table),pc=R(table+4); __asm volatile("msr msp,%0\n cpsie i\n bx %1"::"r"(sp),"r"(pc)); __builtin_unreachable(); }
__attribute__((noreturn)) void Reset_Handler(void){
    __asm volatile("cpsid i");
    if(TO_ROM==ROM_KEY){                                 // F042: ST's program looks at BOOT0 again, so the pin is held high (as candleLight_fw does)
        TO_ROM=0; R(RCC+0x14)|=1u<<22; R(GPIOF+BSRR)=1u<<11; R(GPIOF+MODER)|=1u<<22; R(RCC+0x18)|=1; R(SYSCFG)=1; jump(0x1FFFC400);
    }
    TO_ROM=0; OPENED=0; for(uint32_t i=0;i<sizeof t;i++)((volatile uint8_t*)&t)[i]=0;
    R(NVIC+0x80)=0xFFFFFFFF; R(STK)=0; R(RCC+0x10)=0xFFFFFFFF; R(RCC+0x10)=0; R(NVIC+0x180)=0xFFFFFFFF;                                  // perhaps ST's program was here before
    R(RCC+0x18)|=1; R(SYSCFG)&=~3u;                      // after ST's program the vector table would still be that of the ROM
    R(FLASH)=0x11; R(RCC+0x34)|=1u<<16; while(!(R(RCC+0x34)>>17&1)); R(RCC+4)=(R(RCC+4)&~0x7F3u)|3; while((R(RCC+4)>>2&3)!=3);           // 48 MHz from the clock inside the chip
    R(RCC+0x30)&=~(1u<<7); R(RCC+0x1C)|=1u<<23|1u<<27; R(CRS)|=3u<<5;                                                                    // USB from the same clock; the ticks of the computer keep it right
    R(USB+0x40)=1; for(volatile int i=0;i<20;i++); R(USB+0x40)=0; R(USB+0x44)=0; R(USB+0x40)=0x8400; R(USB+0x58)=0x8000; R(NVIC)=1u<<31; __asm volatile("cpsie i");
    R(STK+4)=48000-1; R(STK+8)=0; R(STK)=5; for(int ms=0;ms<1000;)if(R(STK)>>16&1)ms++; R(STK)=0;                                        // one second for USB alone
    if(R(GAME)>>16!=0x2000)for(;;)__asm volatile("wfi"); // no game: only the door
    __asm volatile("cpsid i"); OPENED=DOOR_KEY; jump(GAME);
}
