// Touch: the chip fills a capacitor of 10 nF with small portions from a touch area and counts the portions. More area under a hand: fewer portions
#include "board.h"
#include "tables.h"
#define K 80000                                          // count = K / (tenths of a pF), if the chip sees "full" at 55 % of its supply. Data sheets give no better number
#define ON  120                                          // 12 pF more than untouched: touched
#define OFF 80                                           // less than 8 pF more: let go
#define SAVED R(0x08007C00)                              // last page of the flash: 8 values of 16 bits and their sum
static int base[8],run[8],now[8]; static uint8_t on; static uint32_t held[8]; static int saved,started;       // base: untouched, in 1/1024 of a tenth of a pF
static uint16_t kept(int e){ return H(0x08007C00+2*e); }

static void measure(int*v){
    for(int r=0;r<4;r++){
        R(TSC)=TSC_SET; for(volatile int i=0;i<400;i++); // everything to ground, also the areas that are not read
        R(TSC+0x28)=ROUND[r].channels; R(TSC+0x30)=ROUND[r].groups; R(TSC+8)=3; R(TSC)=TSC_SET|2; int wait=200000; while(!(R(TSC+0xC)&3)&&--wait);
        int late=R(TSC+0xC)&2||!wait; for(int g=0;g<3;g++){ int e=ROUND[r].area[g]; if(e<0)continue; uint32_t n=R(TSC+0x34+4*g)&0x3FFF; v[e]=late||n<8?K/1023:K/(int)n; } R(TSC)=TSC_SET;
    }
}
void touch_start(void){
    R(RCC+0x14)|=1u<<24; R(GPIOA+AFRL)=0x33333333; R(GPIOB+AFRL)=(R(GPIOB+AFRL)&~0xFFFu)|0x333; R(GPIOA+OTYPER)|=1u<<3|1u<<7; R(GPIOB+OTYPER)|=1u<<2;         // the three pins with a capacitor: open drain
    R(GPIOA+MODER)=(R(GPIOA+MODER)&~0xFFFFu)|0xAAAA; R(GPIOB+MODER)=(R(GPIOB+MODER)&~0x3Fu)|0x2A; R(TSC+0x10)=0; R(TSC+0x20)=TSC_CAPS; R(TSC)=TSC_SET;
    int sum=0; for(int e=0;e<8;e++)sum+=kept(e); saved=(sum&0xFFFF)==kept(8)&&sum&&sum<8*4000; started=0;
}
int touch_read(void){
    measure(now);
    if(!started){                                        // the hands that put the globe down are still on it: compare with the values of the last time
        int v[8]; measure(v); started=1; for(int e=0;e<8;e++){ int a=(now[e]+v[e])/2; if(saved&&a>=kept(e)+200){ base[e]=kept(e)*1024; on|=1u<<e; } else base[e]=a*1024; }
    }
    int any=0; for(int e=0;e<8;e++)any|=now[e]*1024-base[e]>=OFF*1024; any|=on;
    for(int e=0;e<8;e++){
        int d=now[e]*1024-base[e],is=on>>e&1,want=d>=(is?OFF:ON)*1024; if(want!=is){ if(++run[e]>=2){ on^=1u<<e; run[e]=0; held[e]=0; } } else run[e]=0;
        if(d<0)base[e]+=d; else if(!any)base[e]+=(d+1499)/1500;                                                                         // lower: at once. Higher: slowly, in 30 s, and only while nobody touches
        if(on>>e&1&&++held[e]>=3000){ base[e]=now[e]*1024; on&=(uint8_t)~(1u<<e); held[e]=0; }                                          // 60 s without a movement is no hand
    }
    return on;
}
void touch_quiet(void){                                  // at most once after each start, and only when something has changed
    int far=!saved,sum=0; for(int e=0;e<8;e++){ int d=base[e]/1024-kept(e); far|=d>30||d<-30; } if(!far)return; saved=1;
    R(FLASH+4)=0x45670123; R(FLASH+4)=0xCDEF89AB; R(FLASH+0x10)=2; R(FLASH+0x14)=0x08007C00; R(FLASH+0x10)=2|1u<<6; while(R(FLASH+0xC)&1); R(FLASH+0x10)=1;
    for(int e=0;e<9;e++){ int v=e<8?base[e]/1024:sum&0xFFFF; sum+=v; H(0x08007C00+2*e)=(uint16_t)v; while(R(FLASH+0xC)&1); } R(FLASH+0x10)=1u<<7;
}
int touch_mask(int face,int areas){ int m=0; for(int e=0;e<8;e++)if(areas>>e&1&&SIDE[face][e]>=0)m|=1<<SIDE[face][e]; return m; }
