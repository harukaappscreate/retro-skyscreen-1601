// python3 ../export.py ; ../build.sh  ->  ../docs/index.html, one file
import fs from 'fs';import path from 'path';import{createRequire}from'module';import{fileURLToPath}from'url';
const H=path.dirname(fileURLToPath(import.meta.url)),N=process.env.MODULES||path.join(H,'../node_modules');const{build}=createRequire(N+'/x.js')('esbuild');
const r=await build({entryPoints:[path.join(H,'app.js')],bundle:true,minify:true,write:false,format:'iife',target:'es2020',nodePaths:[N],legalComments:'none',charset:'utf8',loader:{'.json':'json'}});
const v=JSON.parse(fs.readFileSync(N+'/three/package.json')).version,js=r.outputFiles[0].text.replace(/<\/script/gi,'<\\/script'),out=path.join(H,'../../docs/index.html'),title=JSON.parse(fs.readFileSync(path.join(H,'data.json'))).title;
fs.writeFileSync(out,fs.readFileSync(path.join(H,'page.html'),'utf8').replace('@@TITLE@@',()=>title).replace('@@APP@@',()=>`/* RETRO SKYSCREEN 1601, MIT, (c) 2026 haruka_apps. three.js ${v}, MIT, (c) three.js authors. Stars: d3-celestial, BSD 3-Clause, (c) 2015 Olaf Frohn. Land: Natural Earth, public domain. */\n`+js));console.log('docs/index.html',(fs.statSync(out).size/1e6).toFixed(2),'MB');
