// The rules of the four games.  No screen, no clock, no browser in here: the firmware does the same, step by step.
// One call of tick(mask) = 20 ms.  mask = which sides are touched: bit 0..3 = side 0..3, counted to the left around the globe when you look from above.
// out[u*5+v] = brightness 0..1 on the CEILING: u grows towards side 3, v towards side 0.  LED (i,j) shows out[(4-i)*5+(4-j)], because a pinhole turns the picture round.
(function(root){'use strict';
const DT=.02, D4=[[0,1],[1,0],[0,-1],[-1,0]];                 // picture directions by "rel": near=down, right, far=up, left   (col,row; row 0 is on top)
const SKY=0,GATHER=1,PLAY=2,END=3;
class Core{
 constructor(game,seed){ this.game=game; this.s=(seed>>>0)||1; this.level=1; this.lv=new Float64Array(25); this.out=new Float64Array(25); this.tgt=new Float64Array(25); this.limit=1; this.bright=0; this.last=0; this.t=0; this.idle=0; this.sky(); }
 rnd(n){ let x=this.s; x^=x<<13; x>>>=0; x^=x>>>17; x^=x<<5; x>>>=0; this.s=x; return x%n; }
 sky(){ this.state=SKY; this.st=0; this.free=0; this.near=2; this.family=false; this.players=0; this.score=0; this.win=false; this.dark=false; this.tau=.35; }
 // ---- hands
 rel(side){ return (side-this.near)&3; }
 dir(side){ const r=this.rel(side); if(!this.family) return D4[r]; return r===0?[0,-1]:r===2?[0,1]:D4[r]; }   // family: the star comes to the side that is touched
 tick(mask){
  const down=mask&~this.last; this.t+=DT; this.st+=DT; this.idle=mask?0:this.idle+DT; this.mask=mask;
  if(this.state===SKY){ this.free=mask?0:this.free+DT; if(this.free>=.3) this.armed=true; if(this.armed&&down&&this.st>1){ this.armed=false; this.state=GATHER; this.st=0; this.players=mask; this.first=[0,1,2,3].find(i=>down>>i&1); } }
  else if(this.state===GATHER){ this.players|=mask; if(this.st>=.6){ let n=0; for(let i=0;i<4;i++) n+=this.players>>i&1; this.family=n>1; this.near=this.family?2:this.first; this.state=PLAY; this.st=0; this.tau=.09; this.hold=[9,9,9,9]; this.begin(); } }
  else if(this.state===PLAY){ this.play(down,mask); if(this.idle>60) this.sky(); }
  else if(this.st>=(this.win?7:4.5)){ this.sky(); }
  this.last=mask; this.show(); }
 finish(score,win){ this.state=END; this.st=0; this.score=score; this.win=!!win; this.tau=.3; }
 begin(){ this.tm=0; [this.b0,this.b1,this.b2,this.b3][this.game].call(this); }
 play(down,mask){ [this.p0,this.p1,this.p2,this.p3][this.game].call(this,down,mask); }
 presses(down,mask,again){ const o=[]; for(let i=0;i<4;i++){ if(down>>i&1){o.push(i);this.hold[i]=0;} else if(mask>>i&1){ this.hold[i]+=DT; if(again&&this.hold[i]>=.42){this.hold[i]=.42-again;o.push(i);} } } return o; }
 // ---- 0 Japan: snake.  The edges are joined, as on a globe.  Nobody dies of a wall; a snake that would bite itself waits
 b0(){ this.body=[[2,2]]; this.go=null; this.food=this.place(); this.wait=0; }
 place(){ const f=[]; for(let r=0;r<5;r++)for(let c=0;c<5;c++) if(!this.body.some(b=>b[0]===c&&b[1]===r)) f.push([c,r]); return f.length?f[this.rnd(f.length)]:null; }
 p0(down,mask){ for(const i of this.presses(down,mask,0)){ const d=this.dir(i); if(this.body.length>1){ const h=this.body[0],n=this.body[1]; if((h[0]+d[0]+5)%5===n[0]&&(h[1]+d[1]+5)%5===n[1]) continue; } if(!this.go) this.tm=9; this.go=d; }
  if(!this.go) return; this.tm+=DT; const step=Math.max(.45,.78-.015*this.body.length); if(this.tm<step) return;
  const h=this.body[0],n=[(h[0]+this.go[0]+5)%5,(h[1]+this.go[1]+5)%5],eat=this.food&&n[0]===this.food[0]&&n[1]===this.food[1],L=this.body.length;
  if(this.body.some((b,k)=>b[0]===n[0]&&b[1]===n[1]&&(eat||k<L-1))){ this.wait+=DT; if(this.wait>=4) this.finish(L,false); return; }
  this.wait=0; this.tm=0; this.body.unshift(n); if(eat){ if(this.body.length===25) return this.finish(25,true); this.food=this.place(); } else this.body.pop(); }
 // ---- 1 New Zealand: dodge the falling stars
 b1(){ this.me=this.family?[2,2]:[2,4]; this.waves=[]; this.n=0; this.lead=1; }
 p1(down,mask){ for(const i of this.presses(down,mask,.24)){ const d=this.dir(i); if(!this.family&&d[1]) continue; this.me=[Math.min(4,Math.max(0,this.me[0]+d[0])),Math.min(4,Math.max(0,this.me[1]+d[1]))]; }
  this.lead-=DT; if(this.lead<=0&&this.waves.length<1){ this.wave(); }
  this.tm+=DT; const step=Math.max(this.family?.42:.34,(this.family?.78:.62)-.012*this.n); if(this.tm<step) return; this.tm=0;
  for(const w of this.waves) w.d++;                             // d = how far it has come, 0..4
  for(const w of this.waves) if(w.d<5&&this.hit(w)) return this.finish(this.n,false);
  while(this.waves.length&&this.waves[0].d>=5){ this.waves.shift(); this.n++; if(this.n>=25) return this.finish(25,true); }
  const l=this.waves[this.waves.length-1]; if(!l||(!this.family&&l.d>=3)) this.wave(); }
 wave(){ const w={from:this.family?this.rnd(4):2,d:-1,c:[]}, k=1+this.rnd(this.n<5?2:3), at=(w.from&1)?this.me[1]:this.me[0], ok=[at+[-1,1,0][this.rnd(3)]].map(x=>Math.min(4,Math.max(0,x)))[0]; while(w.c.length<k){ const c=this.rnd(5); if(c!==ok&&!w.c.includes(c)) w.c.push(c); } this.waves.push(w); }
 cell(w,c){ return w.from===2?[c,w.d]:w.from===0?[c,4-w.d]:w.from===3?[w.d,c]:[4-w.d,c]; }       // from: 2 = top of the picture, 0 = bottom, 3 = left, 1 = right
 hit(w){ return w.c.some(c=>{const p=this.cell(w,c);return p[0]===this.me[0]&&p[1]===this.me[1];}); }
 // ---- 2 Brazil: ping-pong
 b2(){ this.n=0; this.pad=1; if(this.family){ this.ball=[2,2]; const g=[0,1,2,3].filter(i=>this.players>>i&1); this.serve(g[this.rnd(g.length)],0); this.tm=-.6; this.at=-1; this.press=[-9,-9,-9,-9]; } else { this.ball=[2,0]; this.v=[this.rnd(2)?1:-1,1]; this.tm=-.6; } }
 out4(side){ const r=this.rel(side); return r===0?[0,-1]:r===2?[0,1]:D4[r]; }                     // family: the edge of the picture that is nearest to a side
 serve(side,sidew){ const o=this.out4(side); this.v=o[0]?[o[0],sidew]:[sidew,o[1]]; }
 p2(down,mask){ this.tm+=DT; if(this.family) return this.p2f(down);
  for(const i of this.presses(down,mask,.2)){ const d=this.dir(i); if(d[0]) this.pad=Math.min(3,Math.max(0,this.pad+d[0])); }
  if(this.tm<Math.max(.27,.46-.008*this.n)) return; this.tm=0; let c=this.ball[0]+this.v[0],r=this.ball[1]+this.v[1]; if(c<0||c>4){ this.v[0]=-this.v[0]; c=this.ball[0]+this.v[0]; } if(r<0){ this.v[1]=1; r=1; }
  if(r===4){ if(c===this.pad||c===this.pad+1){ this.n++; if(this.n>=25) return this.finish(25,true); this.v=[c===this.pad?-1:1,-1]; if(this.rnd(4)===0) this.v[0]=0; r=2; } else { this.ball=[c,4]; return this.finish(this.n,false); } }
  this.ball=[c,r]; }
 p2f(down){ for(let i=0;i<4;i++) if(down>>i&1) this.press[i]=this.t; const step=Math.max(.5,.82-.012*this.n);
  if(this.at>=0){ if(this.t-this.press[this.at]<.55+(this.tm)){ this.n++; if(this.n>=25) return this.finish(25,true); const g=[0,1,2,3].filter(i=>this.players>>i&1&&i!==this.at), to=g[this.rnd(g.length)], a=this.out4(this.at), b=this.out4(to); this.press[this.at]=-9;
     if(a[0]===-b[0]&&a[1]===-b[1]) this.v=[b[0]||this.rnd(3)-1,b[1]||this.rnd(3)-1]; else this.v=[-a[0]+b[0],-a[1]+b[1]]; this.at=-1; this.tm=step*.5; } else if(this.tm>=step*1.5) return this.finish(this.n,false); return; }
  if(this.tm<step) return; this.tm=0; let c=this.ball[0]+this.v[0],r=this.ball[1]+this.v[1]; if(c<0||c>4){ this.v[0]=-this.v[0]; c=this.ball[0]+this.v[0]; } if(r<0||r>4){ this.v[1]=-this.v[1]; r=this.ball[1]+this.v[1]; } this.ball=[c,r];
  for(let i=0;i<4;i++) if(this.players>>i&1){ const o=this.out4(i); if((o[0]&&c===2+2*o[0]&&this.v[0]===o[0])||(o[1]&&r===2+2*o[1]&&this.v[1]===o[1])){ this.at=i; break; } } }
 // ---- 3 Spain: put the stars out.  Two hands on opposite sides turn over the cell and its neighbours
 b3(){ this.lit=0; this.key=[]; const k=Math.min(9,this.level+2); while(this.key.length<k){ const c=this.rnd(25); if(!this.key.includes(c)){ this.key.push(c); this.flip(c%5,c/5|0); } } if(!this.lit) return this.b3(); this.cur=[2,2]; this.pend=-1; this.pt=0; }
 flip(c,r){ for(const [x,y] of [[c,r],[c-1,r],[c+1,r],[c,r-1],[c,r+1]]) if(x>=0&&x<5&&y>=0&&y<5) this.lit^=1<<(y*5+x); }
 p3(down,mask){ for(let i=0;i<4;i++) if(down>>i&1){ if(mask>>((i+2)&3)&1){ this.pend=-1; this.flip(this.cur[0],this.cur[1]); if(!this.lit){ this.level++; this.dark=true; return this.finish(0,true); } return; } this.move(); this.pend=i; this.pt=0; }
  if(this.pend>=0){ this.pt+=DT; if(this.pt>=.18) this.move(); } }
 move(){ if(this.pend<0) return; const d=this.dir(this.pend); this.cur=[(this.cur[0]+d[0]+5)%5,(this.cur[1]+d[1]+5)%5]; this.pend=-1; }
 // ---- picture
 pic(c,r,b){ // picture cell -> ceiling cell
  const N=[[0,1],[-1,0],[0,-1],[1,0]][this.near], R=[[0,1],[-1,0],[0,-1],[1,0]][(this.near+1)&3]; const u=2+R[0]*(c-2)+N[0]*(2-r), v=2+R[1]*(c-2)+N[1]*(2-r); const k=u*5+v; if(b>this.tgt[k]) this.tgt[k]=b; }
 show(){ const g=this.tgt; g.fill(0); const P=(p,b)=>this.pic(p[0],p[1],b);
  if(this.state===SKY||this.state===GATHER){ g[12]=1; }
  else if(this.state===END){ if(!this.dark) for(let k=0;k<this.score;k++) this.pic(k%5,4-(k/5|0),1); }
  else if(this.game===0){ if(this.food) P(this.food,.35); this.body.forEach((b,k)=>P(b,k?.75:1)); }
  else if(this.game===1){ for(const w of this.waves) if(w.d>=0&&w.d<5) for(const c of w.c) P(this.cell(w,c),.42); P(this.me,1); }
  else if(this.game===2){ if(this.family){ for(let i=0;i<4;i++) if(this.players>>i&1){ const o=this.out4(i),b=(this.at===i||(o[0]&&this.v[0]===o[0])||(o[1]&&this.v[1]===o[1]))?.4:.14; for(let k=1;k<4;k++) P(o[0]?[2+2*o[0],k]:[k,2+2*o[1]],b); } } else { P([this.pad,4],.45); P([this.pad+1,4],.45); } P(this.ball,1); }
  else { for(let k=0;k<25;k++) if(this.lit>>k&1) P([k%5,k/5|0],.55); const on=this.lit>>(this.cur[1]*5+this.cur[0])&1; P(this.cur,on?1:.2); }
  const a=1-Math.exp(-DT/this.tau); let sum=0; for(let k=0;k<25;k++){ this.lv[k]+=(g[k]-this.lv[k])*a; sum+=this.lv[k]; }
  this.bright=sum>15?this.bright+DT:0; const to=this.bright>4?.6:1; this.limit+=(to-this.limit)*DT/1.5; for(let k=0;k<25;k++) this.out[k]=this.lv[k]*this.limit; }
}
Core.SKY=SKY;Core.GATHER=GATHER;Core.PLAY=PLAY;Core.END=END;Core.DT=DT; root.Core=Core; if(typeof module!=='undefined') module.exports=Core;
})(typeof window!=='undefined'?window:globalThis);
