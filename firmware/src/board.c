// The pins, the four LED drivers (LP5036, TI SNVSB43) and the question which country is up
#include "board.h"
#include "tables.h"
void touch_start(void);
volatile uint32_t beat;
void SysTick_Handler(void){ beat++; }
void board_wait(uint32_t old){ while(beat==old){ __asm volatile("cpsid i"); if(beat==old)__asm volatile("wfi"); __asm volatile("cpsie i"); } }                 // sleeps until the next beat; none can slip through
void board_alive(void){ R(IWDG)=0xAAAA; }
// ---- I2C, 400 kHz. A chip that does not answer costs 1 ms at most, and the bus starts again
static int wait(uint32_t bit){ for(int i=0;i<3000;i++){ uint32_t s=R(I2C1+0x18); if(s&(1u<<4|1u<<8|1u<<9))break; if(s&bit)return 1; } R(I2C1+0x1C)=0x3F38; R(I2C1)=0; (void)R(I2C1); (void)R(I2C1); (void)R(I2C1); R(I2C1)=1; return 0; }
static int put(int face,int reg,const uint8_t*w,int n){                                                                                 // registers from reg on
    R(I2C1+4)=(uint32_t)(0x30+face)<<1|(uint32_t)(n+1)<<16|1u<<13|1u<<25; if(!wait(2))return 0; R(I2C1+0x28)=(uint32_t)reg;
    for(int i=0;i<n;i++){ if(!wait(2))return 0; R(I2C1+0x28)=w[i]; } if(!wait(1u<<5))return 0; R(I2C1+0x1C)=1u<<5; return 1;
}
static int lit;
void lamp_show(int face,const double out[25]){
    uint8_t b[25]; for(int i=0;i<25;i++)b[i]=(uint8_t)(out[LIGHT[i]]*255+.5);
    if(!lit){ static const uint8_t WAKE[2]={0x40,0x1C},FULL[12]={255,255,255,255,255,255,255,255,255,255,255,255}; if(!put(face,0,WAKE,2)||!put(face,0x08,FULL,12))return; lit=1; }                      // awake; straight brightness curve; full current
    if(!put(face,0x19,b,25))lit=0;                       // OUT5 to OUT29. No answer: wake it again next time
}
int board_start(void){
    R(RCC+0x14)|=1u<<17|1u<<18|1u<<22; R(RCC+0x1C)|=1u<<21; R(RCC+0x30)|=1u<<4;                                                         // ports A, B, F; I2C1 from 48 MHz
    R(GPIOB+OTYPER)|=3u<<6; R(GPIOB+AFRL)=(R(GPIOB+AFRL)&~0xFF000000u)|0x11000000; R(GPIOB+MODER)=(R(GPIOB+MODER)&~(0xFu<<12))|0xAu<<12; R(I2C1+0x10)=0x50330309; R(I2C1)=1;
    R(GPIOF+BSRR)=1; R(GPIOF+MODER)=(R(GPIOF+MODER)&~3u)|1; // LED_EN: the four drivers wake up and wait
    touch_start(); R(IWDG)=0xCCCC; R(IWDG)=0x5555; R(IWDG+4)=3; R(IWDG+8)=2000; board_alive(); R(STK+4)=960000-1; R(STK+8)=0; R(STK)=7;
    int same=0,old=-1; for(;;){                          // the 5 V came in on the lower face: one of four lines is high. Five times the same, 20 ms apart
        board_wait(beat); board_alive(); int down=(int)((R(GPIOB+IDR)>>ON_JP_B&1)|(R(GPIOA+IDR)>>ON_ES_A&1)<<1|(R(GPIOA+IDR)>>ON_BR_A&1)<<2|(R(GPIOA+IDR)>>ON_NZ_A&1)<<3);
        same=down==old?same+1:1; old=down; if(same>=5)for(int f=0;f<4;f++)if(down==1<<f)return (f+2)&3;                                 // the face opposite looks up
    }
}
