// The rules of the four games and the picture. The same steps in the same order as web/src/core.js, with the same numbers (double), so the answers are the same to the last bit
#pragma once
#include <stdint.h>
enum{ SKY,GATHER,PLAY,END };
enum{ SNAKE,DODGE,PINGPONG,STARSOUT };
typedef struct{ int from,d,n; int8_t c[3]; } Wave;
typedef struct{
    uint32_t s; int game,level,state,near,family,players,first,armed,score,win,dark,last;
    double limit,bright,t,st,idle,freed,fade,hold[4],tm; double lv[25],out[25],tgt[25];
    int8_t body[26][2]; int len,go,gx,gy,fx,fy; double wait;                                        // snake: the food is at fx -1 when there is none
    int8_t mx,my; Wave w[4]; int nw,n; double lead;                                                 // dodge
    int pad,bx,by,vx,vy,at; double press[4];                                                        // ping-pong
    uint32_t lit; int cx,cy,pend; double pt;                                                        // stars out
} Core;
void core_init(Core*,int game,uint32_t seed);
void core_tick(Core*,int mask);                          // 20 ms. mask: bit n = side n is touched. The light is in out[25], 0 to 1
