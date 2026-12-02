// ROBÔ DO POLY (02/12/2026): joga o jogo de verdade no Chromium (Playwright), chamando passo() sem desenhar, e mede
// média, potência, subida, fadiga final, vácuo, itens usados e (Rachão) colocação.
// Uso (na raiz do repositório):
//   python3 -m http.server 8765 &
//   node tools/poly/robo.js '[{"modo":"livre","alvo":0.9,"rep":3,"P":{"ftp":250,"nvFolego":3}}]'
// Campos de cada caso: modo (livre | rachao | crono), km (crono: 50/100), op (ex.: {"km":30} no Rachão), alvo (fração do FTP),
// sobe/desce (alvo diferente em subida/descida), ate (km máx., padrão 100), rep (repetições), P (ajustes por cima do PADRAO; LAB ligado).
// O robô segura quando os watts estão abaixo do alvo e usa itens pela fadiga (água > 8, iso > 10, banana > 25, gel > 40, gel azul > 80) e o vácuo carregado com a barra abaixo de 50%.
const {chromium}=require('playwright');
const URL='http://localhost:8765/prototipos/2026-11-26/Cenario%20Parallax%20-%20Barra%20que%20Respira.html?gm=1';
const casos=JSON.parse(process.argv[2]||'[]');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1280,height:720}});
 await pg.addInitScript(()=>{window.requestAnimationFrame=()=>0;try{localStorage.clear()}catch(e){}});
 await pg.goto(URL);await pg.waitForTimeout(800);
 for(const c of casos){const r=await pg.evaluate(c=>{
  Object.assign(P,PADRAO,c.P||{});P.lab=1;
  const res=[];
  for(let rep=0;rep<(c.rep||3);rep++){
   novaDemo(false);desenha(0);
   if(c.modo==='crono'){comecarJa('crono',{km:c.km||100})}else comecarJa(c.modo||'livre',c.op||{});
   desenha(0);
   const dt=1/60,F=FTPv();let n=0,maxT=60*60*20,soma=0,usados=0,vmax=0,td=0,xd=0;
   while(!S.fim&&n<maxT&&(S.x-S.x0)<(c.ate||100)*1000){n++;
    const fad=100-S.teto;
    // alvo em % do FTP, com mais força na subida se pedido
    const g=rampa(S.x);let alvo=c.alvo*(g>2&&c.sobe?c.sobe:1);if(c.desce!=null&&g<-2)alvo=c.desce;
    S.hold=S.pw<alvo*F;dedos&&dedos.clear&&0;
    // itens
    if(n%30===0){const tenta=id=>{if(S.it[id]>0){const a=S.it[id];usar(id);if(S.it[id]<a)usados++}};
     if(fad>8)tenta('agua');if(fad>10)tenta('iso');if(fad>25)tenta('banana');if(fad>40)tenta('gel');if(fad>80)tenta('azul');if(S.vacPronto&&barra()<50)usarVac()}
    passo(dt);vmax=Math.max(vmax,S.v*3.6);if(rampa(S.x)<-3){td+=dt;xd+=S.v*dt}if(n%600===0)desenha(0)}
   const km=(S.x-S.x0)/1000,tp=(S.t-S.t0)*P.ts;
   res.push({km:+km.toFixed(1),h:+(tp/3600).toFixed(2),kmh:+(km/(tp/3600)).toFixed(1),W:Math.round(S.soma/(S.t-S.t0)),sobe:Math.round(S.ganho),fad:Math.round(100-S.teto),vac:+(S.vacKm||0).toFixed(1),quebrou:S.teto<=.5,usados,vmax:Math.round(vmax),pos:(MODO==="rachao"||MODO==="corrida")?posAtual():0,ven:(()=>{const f=NPCS.filter(n=>n.fim!=null).map(n=>n.fim);return f.length?+((PROVA.km)/(Math.min(...f)*P.ts/3600)).toFixed(1):0})(),quebNpc:NPCS.filter(n=>n.quebrou).length,vDesce:Math.round(xd/Math.max(td,1e-6)*3.6)})}
  return res},c);console.log(JSON.stringify(c),'\n  ',r.map(x=>JSON.stringify(x)).join('\n   '))}
 await b.close()})();
