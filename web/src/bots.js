// Players made of rules, for the tests and for the "watch" button.  Each returns the sides to touch in this tick.
(function(root){'use strict';
const Core=root.Core||require('./core.js');
class Bot{ constructor(core,family,near){ this.c=core; this.family=family; this.near=near; this.t=0; this.until=0; this.mask=0; this.q=[]; }
 side(d){ const c=this.c; for(let i=0;i<4;i++){ const e=c.dir(i); if(e[0]===d[0]&&e[1]===d[1]) return i; } return 0; }
 tap(m,on,off){ this.q.push([m,on||.1],[0,off||.08]); }
 step(){ const c=this.c; this.t+=Core.DT; if(this.q.length){ const a=this.q[0]; a[1]-=Core.DT; const m=a[0]; if(a[1]<=0) this.q.shift(); return m; } if(this.t<this.until) return 0;
  if(c.state===Core.SKY){ if(c.armed&&c.st>1.6) this.tap(this.family?(this.family===2?5:15):1<<this.near,.5,.4); return 0; }
  if(c.state!==Core.PLAY) return 0; return [this.b0,this.b1,this.b2,this.b3][c.game].call(this)||0; }
 b0(){ const c=this.c,h=c.body[0],f=c.food; if(!f) return 0; const key=c.body.length+':'+h; if(key===this.k0) return 0; this.k0=key;
  // walk a loop that visits all 25 cells (4 to the right, 1 down, ...); short cuts only while the snake is short
  const loop=p=>((p[1]*5)+((p[0]+p[1])%5+5)%5)%25, hi=loop(h), fi=loop(f), tail=loop(c.body[c.body.length-1]); const occ=p=>c.body.some((b,k)=>k<c.body.length-1&&b[0]===p[0]&&b[1]===p[1]); let best=null,bd=1e9;
  for(const d of [[1,0],[0,1],[-1,0],[0,-1]]){ const n=[(h[0]+d[0]+5)%5,(h[1]+d[1]+5)%5]; if(occ(n)) continue; const ni=loop(n),adv=(ni-hi+25)%25,toF=(fi-ni+25)%25,room=(tail-hi+25)%25; if(c.body.length>1&&adv>room&&room) continue; if(adv>1&&(c.body.length>9||adv>(fi-hi+25)%25)) continue; if(toF<bd){bd=toF;best=d;} }
  if(!best) best=[[1,0],[0,1]].find(d=>!occ([(h[0]+d[0])%5,(h[1]+d[1])%5])); if(best&&(!c.go||best[0]!==c.go[0]||best[1]!==c.go[1])) this.tap(1<<this.side(best)); return 0; }
 b1(){ const c=this.c,w=c.waves[0]; if(!w||w.d<0&&w.c.length<1) return 0; const ax=(w.from&1)?1:0,me=c.me[ax]; if(!w.c.includes(me)) return 0; const free=[0,1,2,3,4].filter(x=>!w.c.includes(x)).sort((a,b)=>Math.abs(a-me)-Math.abs(b-me))[0], s=Math.sign(free-me); this.tap(1<<this.side(ax?[0,s]:[s,0]),.08,.06); return 0; }
 b2(){ const c=this.c; if(c.family){ if(c.at>=0){ this.tap(1<<c.at,.12,.1); } return 0; }
  let [x,y]=c.ball,[vx,vy]=c.v; for(let g=0;g<20&&!(y===4);g++){ let nx=x+vx,ny=y+vy; if(nx<0||nx>4){vx=-vx;nx=x+vx;} if(ny<0){vy=1;ny=1;} x=nx;y=ny; } if(x===c.pad||x===c.pad+1) return 0; this.tap(1<<this.side([x<c.pad?-1:1,0]),.07,.05); return 0; }
 b3(){ const c=this.c; if(!this.plan||this.lv!==c.level||this.st0!==c.key){ this.plan=c.key.slice(); this.lv=c.level; this.st0=c.key; } if(!this.plan.length) return 0; const [x,y]=c.cur; const g=this.plan.map(k=>[k%5,k/5|0,k]).sort((a,b)=>Math.abs(a[0]-x)+Math.abs(a[1]-y)-Math.abs(b[0]-x)-Math.abs(b[1]-y))[0];
  if(g[0]===x&&g[1]===y){ this.plan=this.plan.filter(k=>k!==g[2]); this.tap(5,.35,.35); return 0; } const d=g[0]!==x?[Math.sign(g[0]-x),0]:[0,Math.sign(g[1]-y)]; this.tap(1<<this.side(d),.22,.2); return 0; }
}
root.Bot=Bot; if(typeof module!=='undefined') module.exports=Bot;
})(typeof window!=='undefined'?window:globalThis);
