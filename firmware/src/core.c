#include "core.h"
#define DT .02
static const int8_t D4[4][2]={{0,1},{1,0},{0,-1},{-1,0}},NEAR4[4][2]={{0,1},{-1,0},{0,-1},{1,0}};       // near = down, right, far = up, left
static int  min(int a,int b){ return a<b?a:b; }
static int  max(int a,int b){ return a>b?a:b; }
static double dmax(double a,double b){ return a>b?a:b; }
static int  clip(int v,int a,int b){ return min(b,max(a,v)); }
static int  rnd(Core*c,int n){ uint32_t x=c->s; x^=x<<13; x^=x>>17; x^=x<<5; c->s=x; return (int)(x%(uint32_t)n); }
static void sky(Core*c){ c->state=SKY; c->st=0; c->freed=0; c->near=2; c->family=0; c->players=0; c->score=0; c->win=0; c->dark=0; c->fade=0x1.c6fda1c65b580p-5; }                  // 1 - exp(-0.02 s / 0.35 s)
static void finish(Core*c,int score,int win){ c->state=END; c->st=0; c->score=score; c->win=win; c->fade=0x1.0829d3e1c1160p-4; }                                                          // 0.3 s
void core_init(Core*c,int game,uint32_t seed){ char*p=(char*)c; for(unsigned i=0;i<sizeof*c;i++)p[i]=0; c->game=game; c->s=seed?seed:1; c->level=1; c->limit=1; sky(c); }
// ---- hands
static int rel(const Core*c,int side){ return (side-c->near)&3; }
static void dir(const Core*c,int side,int*x,int*y){ int r=rel(c,side); *x=D4[r][0]; *y=D4[r][1]; if(c->family){ if(r==0)*y=-1; if(r==2)*y=1; } }      // family: the star comes to the side that is touched
static int presses(Core*c,int down,int mask,double again,int o[4]){
    int n=0; for(int i=0;i<4;i++){ if(down>>i&1){ o[n++]=i; c->hold[i]=0; } else if(mask>>i&1){ c->hold[i]+=DT; if(again!=0&&c->hold[i]>=.42){ c->hold[i]=.42-again; o[n++]=i; } } } return n;
}
// ---- 0 Japan: snake. The edges are joined, as on a globe. Nobody dies of a wall; a snake that would bite itself waits
static void food(Core*c){
    int8_t f[25][2]; int n=0; for(int r=0;r<5;r++)for(int q=0;q<5;q++){ int k=0; while(k<c->len&&!(c->body[k][0]==q&&c->body[k][1]==r))k++; if(k==c->len){ f[n][0]=(int8_t)q; f[n++][1]=(int8_t)r; } }
    if(!n){ c->fx=-1; return; } int k=rnd(c,n); c->fx=f[k][0]; c->fy=f[k][1];
}
static void b0(Core*c){ c->len=1; c->body[0][0]=c->body[0][1]=2; c->go=0; food(c); c->wait=0; }
static void p0(Core*c,int down,int mask){
    int o[4],n=presses(c,down,mask,0,o);
    for(int k=0;k<n;k++){ int x,y; dir(c,o[k],&x,&y); if(c->len>1&&(c->body[0][0]+x+5)%5==c->body[1][0]&&(c->body[0][1]+y+5)%5==c->body[1][1])continue; if(!c->go)c->tm=9; c->go=1; c->gx=x; c->gy=y; }
    if(!c->go)return; c->tm+=DT; int L=c->len; if(c->tm<dmax(.45,.78-.015*L))return;
    int x=(c->body[0][0]+c->gx+5)%5,y=(c->body[0][1]+c->gy+5)%5,eat=c->fx>=0&&x==c->fx&&y==c->fy;
    for(int k=0;k<L;k++)if(c->body[k][0]==x&&c->body[k][1]==y&&(eat||k<L-1)){ c->wait+=DT; if(c->wait>=4)finish(c,L,0); return; }
    c->wait=0; c->tm=0; for(int k=L;k>0;k--){ c->body[k][0]=c->body[k-1][0]; c->body[k][1]=c->body[k-1][1]; } c->body[0][0]=(int8_t)x; c->body[0][1]=(int8_t)y; if(eat){ c->len++; if(c->len==25){ finish(c,25,1); return; } food(c); }
}
// ---- 1 New Zealand: dodge the falling stars
static void b1(Core*c){ c->mx=2; c->my=c->family?2:4; c->nw=0; c->n=0; c->lead=1; }
static void wave(Core*c){
    static const int8_t J[3]={-1,1,0}; Wave*w=&c->w[c->nw++]; w->from=c->family?rnd(c,4):2; w->d=-1; w->n=0; int k=1+rnd(c,c->n<5?2:3),at=w->from&1?c->my:c->mx,ok=clip(at+J[rnd(c,3)],0,4);
    while(w->n<k){ int q=rnd(c,5),old=q==ok; for(int i=0;i<w->n;i++)old|=w->c[i]==q; if(!old)w->c[w->n++]=(int8_t)q; }
}
static void cell(const Wave*w,int q,int*x,int*y){ switch(w->from){ case 2:*x=q;*y=w->d;break; case 0:*x=q;*y=4-w->d;break; case 3:*x=w->d;*y=q;break; default:*x=4-w->d;*y=q; } }
static void p1(Core*c,int down,int mask){
    int o[4],n=presses(c,down,mask,.24,o); for(int k=0;k<n;k++){ int x,y; dir(c,o[k],&x,&y); if(!c->family&&y)continue; c->mx=(int8_t)clip(c->mx+x,0,4); c->my=(int8_t)clip(c->my+y,0,4); }
    c->lead-=DT; if(c->lead<=0&&c->nw<1)wave(c);
    c->tm+=DT; if(c->tm<dmax(c->family?.42:.34,(c->family?.78:.62)-.012*c->n))return; c->tm=0;
    for(int k=0;k<c->nw;k++)c->w[k].d++;
    for(int k=0;k<c->nw;k++)if(c->w[k].d<5)for(int i=0;i<c->w[k].n;i++){ int x,y; cell(&c->w[k],c->w[k].c[i],&x,&y); if(x==c->mx&&y==c->my){ finish(c,c->n,0); return; } }
    while(c->nw&&c->w[0].d>=5){ for(int k=1;k<c->nw;k++)c->w[k-1]=c->w[k]; c->nw--; c->n++; if(c->n>=25){ finish(c,25,1); return; } }
    if(!c->nw||(!c->family&&c->w[c->nw-1].d>=3))wave(c);
}
// ---- 2 Brazil: ping-pong
static void out4(const Core*c,int side,int o[2]){ int r=rel(c,side); o[0]=D4[r][0]; o[1]=r==0?-1:r==2?1:D4[r][1]; }                                        // family: the edge of the picture that is nearest to a side
static void b2(Core*c){
    c->n=0; c->pad=1; c->bx=2;
    if(c->family){ int g[4],k=0,o[2]; for(int i=0;i<4;i++)if(c->players>>i&1)g[k++]=i; c->by=2; out4(c,g[rnd(c,k)],o); c->vx=o[0]; c->vy=o[0]?0:o[1]; c->at=-1; for(int i=0;i<4;i++)c->press[i]=-9; }
    else{ c->by=0; c->vx=rnd(c,2)?1:-1; c->vy=1; } c->tm=-.6;
}
static void p2f(Core*c,int down){
    for(int i=0;i<4;i++)if(down>>i&1)c->press[i]=c->t; double step=dmax(.5,.82-.012*c->n);
    if(c->at>=0){
        if(c->t-c->press[c->at]<.55+c->tm){
            c->n++; if(c->n>=25){ finish(c,25,1); return; } int g[4],k=0,a[2],b[2]; for(int i=0;i<4;i++)if(c->players>>i&1&&i!=c->at)g[k++]=i; int to=g[rnd(c,k)]; out4(c,c->at,a); out4(c,to,b); c->press[c->at]=-9;
            if(a[0]==-b[0]&&a[1]==-b[1]){ c->vx=b[0]?b[0]:rnd(c,3)-1; c->vy=b[1]?b[1]:rnd(c,3)-1; } else{ c->vx=-a[0]+b[0]; c->vy=-a[1]+b[1]; } c->at=-1; c->tm=step*.5;
        } else if(c->tm>=step*1.5)finish(c,c->n,0);
        return;
    }
    if(c->tm<step)return; c->tm=0; int x=c->bx+c->vx,y=c->by+c->vy; if(x<0||x>4){ c->vx=-c->vx; x=c->bx+c->vx; } if(y<0||y>4){ c->vy=-c->vy; y=c->by+c->vy; } c->bx=x; c->by=y;
    for(int i=0;i<4;i++)if(c->players>>i&1){ int o[2]; out4(c,i,o); if((o[0]&&x==2+2*o[0]&&c->vx==o[0])||(o[1]&&y==2+2*o[1]&&c->vy==o[1])){ c->at=i; break; } }
}
static void p2(Core*c,int down,int mask){
    c->tm+=DT; if(c->family){ p2f(c,down); return; }
    int o[4],n=presses(c,down,mask,.2,o); for(int k=0;k<n;k++){ int x,y; dir(c,o[k],&x,&y); if(x)c->pad=clip(c->pad+x,0,3); }
    if(c->tm<dmax(.27,.46-.008*c->n))return; c->tm=0; int x=c->bx+c->vx,y=c->by+c->vy; if(x<0||x>4){ c->vx=-c->vx; x=c->bx+c->vx; } if(y<0){ c->vy=1; y=1; }
    if(y==4){ if(x!=c->pad&&x!=c->pad+1){ c->bx=x; c->by=4; finish(c,c->n,0); return; } c->n++; if(c->n>=25){ finish(c,25,1); return; } c->vx=x==c->pad?-1:1; c->vy=-1; if(rnd(c,4)==0)c->vx=0; y=2; }
    c->bx=x; c->by=y;
}
// ---- 3 Spain: put the stars out. Two hands on opposite sides turn over the cell and its neighbours
static void flip(Core*c,int x,int y){ static const int8_t N[5][2]={{0,0},{-1,0},{1,0},{0,-1},{0,1}}; for(int k=0;k<5;k++){ int a=x+N[k][0],b=y+N[k][1]; if(a>=0&&a<5&&b>=0&&b<5)c->lit^=1u<<(b*5+a); } }
static void b3(Core*c){ do{ uint32_t key=0; c->lit=0; int k=min(9,c->level+2),n=0; while(n<k){ int q=rnd(c,25); if(!(key>>q&1)){ key|=1u<<q; n++; flip(c,q%5,q/5); } } }while(!c->lit); c->cx=c->cy=2; c->pend=-1; c->pt=0; }
static void move(Core*c){ if(c->pend<0)return; int x,y; dir(c,c->pend,&x,&y); c->cx=(c->cx+x+5)%5; c->cy=(c->cy+y+5)%5; c->pend=-1; }
static void p3(Core*c,int down,int mask){
    for(int i=0;i<4;i++)if(down>>i&1){ if(mask>>((i+2)&3)&1){ c->pend=-1; flip(c,c->cx,c->cy); if(!c->lit){ c->level++; c->dark=1; finish(c,0,1); } return; } move(c); c->pend=i; c->pt=0; }
    if(c->pend>=0){ c->pt+=DT; if(c->pt>=.18)move(c); }
}
// ---- picture
static void pic(Core*c,int q,int r,double b){ const int8_t*N=NEAR4[c->near],*R=NEAR4[(c->near+1)&3]; int k=(2+R[0]*(q-2)+N[0]*(2-r))*5+2+R[1]*(q-2)+N[1]*(2-r); if(b>c->tgt[k])c->tgt[k]=b; }
static void show(Core*c){
    for(int k=0;k<25;k++)c->tgt[k]=0;
    if(c->state==SKY||c->state==GATHER)c->tgt[12]=1;
    else if(c->state==END){ if(!c->dark)for(int k=0;k<c->score;k++)pic(c,k%5,4-k/5,1); }
    else if(c->game==SNAKE){ if(c->fx>=0)pic(c,c->fx,c->fy,.35); for(int k=0;k<c->len;k++)pic(c,c->body[k][0],c->body[k][1],k?.75:1); }
    else if(c->game==DODGE){ for(int k=0;k<c->nw;k++)if(c->w[k].d>=0&&c->w[k].d<5)for(int i=0;i<c->w[k].n;i++){ int x,y; cell(&c->w[k],c->w[k].c[i],&x,&y); pic(c,x,y,.42); } pic(c,c->mx,c->my,1); }
    else if(c->game==PINGPONG){
        if(c->family){ for(int i=0;i<4;i++)if(c->players>>i&1){ int o[2]; out4(c,i,o); double b=c->at==i||(o[0]&&c->vx==o[0])||(o[1]&&c->vy==o[1])?.4:.14; for(int k=1;k<4;k++)pic(c,o[0]?2+2*o[0]:k,o[0]?k:2+2*o[1],b); } }
        else{ pic(c,c->pad,4,.45); pic(c,c->pad+1,4,.45); } pic(c,c->bx,c->by,1); }
    else{ for(int k=0;k<25;k++)if(c->lit>>k&1)pic(c,k%5,k/5,.55); pic(c,c->cx,c->cy,c->lit>>(c->cy*5+c->cx)&1?1:.2); }
    double sum=0; for(int k=0;k<25;k++){ c->lv[k]+=(c->tgt[k]-c->lv[k])*c->fade; sum+=c->lv[k]; }
    c->bright=sum>15?c->bright+DT:0; double to=c->bright>4?.6:1; c->limit+=(to-c->limit)*DT/1.5; for(int k=0;k<25;k++)c->out[k]=c->lv[k]*c->limit;        // much light for more than 4 s: slowly down to 60 %, because of the heat
}
void core_tick(Core*c,int mask){
    int down=mask&~c->last; c->t+=DT; c->st+=DT; c->idle=mask?0:c->idle+DT;
    if(c->state==SKY){ c->freed=mask?0:c->freed+DT; if(c->freed>=.3)c->armed=1; if(c->armed&&down&&c->st>1){ c->armed=0; c->state=GATHER; c->st=0; c->players=mask; for(c->first=0;!(down>>c->first&1);)c->first++; } }
    else if(c->state==GATHER){
        c->players|=mask;
        if(c->st>=.6){
            int n=0; for(int i=0;i<4;i++)n+=c->players>>i&1; c->family=n>1; c->near=c->family?2:c->first; c->state=PLAY; c->st=0; c->fade=0x1.9816fd0e4e824p-3; /* 0.09 s */ for(int i=0;i<4;i++)c->hold[i]=9; c->tm=0;
            switch(c->game){ case 0:b0(c);break; case 1:b1(c);break; case 2:b2(c);break; default:b3(c); }
        } }
    else if(c->state==PLAY){ switch(c->game){ case 0:p0(c,down,mask);break; case 1:p1(c,down,mask);break; case 2:p2(c,down,mask);break; default:p3(c,down,mask); } if(c->idle>60)sky(c); }
    else if(c->st>=(c->win?7:4.5))sky(c);
    c->last=mask; show(c);
}
