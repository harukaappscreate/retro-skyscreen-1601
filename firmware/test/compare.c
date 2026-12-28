// Plays the tapes that compare.mjs wrote and compares every light of every step, bit by bit
#include "../src/core.h"
#include <stdio.h>
#include <string.h>
int main(int n,char**v){ if(n<2)return 1; FILE*f=fopen(v[1],"rb"); static Core c; int32_t h[3]; long steps=0,bad=0,ends=0,runs=0;
    while(fread(h,4,3,f)==3){ core_init(&c,h[0],(uint32_t)h[1]); runs++; int was=0; for(int k=0;k<h[2];k++){ uint8_t m[4]; double o[25]; if(fread(m,1,4,f)!=4||fread(o,8,25,f)!=25)return 2; core_tick(&c,m[0]); steps++; if(c.state==END&&was!=END)ends++; was=c.state; if(memcmp(o,c.out,sizeof o)||c.state!=m[1]||c.score!=m[2]){ if(bad++<3)printf("game %d seed %d step %d: state %d %d score %d %d\n",(int)h[0],(int)h[1],k,c.state,m[1],c.score,m[2]); if(k+1<h[2])fseek(f,204L*(h[2]-k-1),SEEK_CUR); break; } } }
    printf("%ld runs, %ld steps, %ld games ended, different %ld\n%s\n",runs,steps,ends,bad,bad?"WRONG":"ALL THE SAME"); return bad>0; }
