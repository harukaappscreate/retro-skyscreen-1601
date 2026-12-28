// node compare.mjs <file>: long tapes for all four games (good players, bad players, nonsense), with the light that the page shows
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url'; const rq=createRequire(import.meta.url),S=path.join(path.dirname(fileURLToPath(import.meta.url)),'../../web/src'); const Core=rq(S+'/core.js'),Bot=rq(S+'/bots.js');
const out=[],T=6000; let r=12345; const rnd=n=>{r=(Math.imul(r,1103515245)+12345)>>>0;return (r>>>8)%n;};
for(let g=0;g<4;g++) for(let kind=0;kind<30;kind++){ const seed=(g*1000+kind)*7919+1,c=new Core(g,seed),fam=[0,2,4,3][kind&3],b=new Bot(c,fam,kind%4); const h=Buffer.alloc(12); h.writeInt32LE(g,0); h.writeInt32LE(seed|0,4); h.writeInt32LE(T,8); out.push(h); let m=0;
 for(let k=0;k<T;k++){ if(kind<14) m=b.step(); else if(kind<20){ m=b.step(); if(rnd(97)===0) m^=1<<rnd(4); } else if(rnd(kind<25?8:40)===0) m=rnd(3)?0:rnd(16); c.tick(m); const q=Buffer.alloc(204); q[0]=m; q[1]=c.state; q[2]=c.score; for(let i=0;i<25;i++) q.writeDoubleLE(c.out[i],4+8*i); out.push(q); } }
fs.writeFileSync(process.argv[2],Buffer.concat(out));
