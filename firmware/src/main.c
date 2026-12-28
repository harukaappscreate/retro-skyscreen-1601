// RETRO SKYSCREEN 1601: 50 times a second read the hands, think, show the picture
#include "board.h"
#include "core.h"
static Core c;
static const uint8_t PLAYS[4]={ [JP]=SNAKE,[ES]=STARSOUT,[BR]=PINGPONG,[NZ]=DODGE };
int main(void){
    int face=board_start(); core_init(&c,PLAYS[face],R(0x1FFFF7AC)^R(0x1FFFF7B0)<<7^R(0x1FFFF7B4)<<13); uint32_t old=beat,calm=0;       // every chip has its own number
    for(;;){
        board_wait(old); old=beat;
        int m=touch_mask(face,touch_read()); if(c.state==SKY&&!m){ c.s=c.s*1664525u+1013904223u; if(!c.s)c.s=1; calm++; if(calm==500)touch_quiet(); } else if(m)calm=0;                                  // how long somebody waits decides what comes
        core_tick(&c,m); lamp_show(face,c.out); board_alive();
    }
}
