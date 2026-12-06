// grava uma cena: node grava.js <cena> <seg> ; velocidade e zoom por quadro em roteiro.js
const {abre}=require('./base.js');const fs=require('fs');const R=require('./roteiro.js');
(async()=>{const nome=process.argv[2],C=R[nome],dir='q/'+nome;fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
 const {b,p}=await abre(+(process.env.DPR||1.5));await p.evaluate(fs.readFileSync('cenas.js','utf8'));
 await p.evaluate(n=>TR.cenas[n](),nome);const t0=Date.now();const log=[];
 for(let i=0;;i++){const t=i/60;const info=await p.evaluate(()=>({d:TR.linha?TR.linha-S.x:null,kmh:S.v*3.6}));
  const st=C.passo(t,info);if(!st)break;
  await p.evaluate(([g,z])=>{TR.z=z==null?null:z;TR.tick(g)},[st.g,st.z]);
  await p.screenshot({path:`${dir}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:93});const pos=await p.evaluate(()=>({bx:CAMV.bx,yc:CAMV.yc,tx:EV&&EV.cam?CAMV.bx+(EV.cam.d-S.x)*CAMV.sk:null,pulo:!!(EV&&EV.pulo),lx:TR.linha?CAMV.bx+(TR.linha-S.x)*CAMV.sk:null}));log.push({i,t,...st,...info,...pos})}
 fs.writeFileSync(dir+'/log.json',JSON.stringify(log));console.log(nome,log.length,'quadros',(Date.now()-t0)/1000,'s');await b.close()})();
