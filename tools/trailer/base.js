// gravador do trailer: jogo quadro a quadro (tempo controlado), captura do canvas
const {chromium}=require('playwright');
const URL='http://localhost:8765/prototipos/2026-11-26/Cenario%20Parallax%20-%20Barra%20que%20Respira.html';
async function abre(dpr=1.5){
  const b=await chromium.launch({args:['--autoplay-policy=no-user-gesture-required']});
  const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:dpr});
  await p.addInitScript(()=>{
    window.requestAnimationFrame=()=>0;
    const cs={v:1,nivel:25,xp:0,pontos:0,moedas:99999,nome:'JEF',tut:1,dicas:{},
      sk:{motor:5,folego:5,recup:5,escalada:5,sprint:5},inv:{banana:9,gel:9,iso:9,azul:3}};
    try{localStorage.setItem('tt_poly_v1',JSON.stringify(cs))}catch(e){}
  });
  p.on('pageerror',e=>console.log('ERRO',e.message));
  await p.goto(URL);
  await p.addStyleTag({content:'body>*:not(#cv){display:none!important}'});
  await p.waitForFunction(()=>typeof SPR!=='undefined'&&SPR.complete&&document.fonts.status==='loaded',null,{timeout:60000});
  await p.waitForTimeout(3000);
  return {b,p};
}
module.exports={abre};
