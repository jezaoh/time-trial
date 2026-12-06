// uso: node cap.js <modo> <segundos> <fps> <pasta|-> [seed]
const {chromium}=require('playwright');const fs=require('fs');
const [,,modo,seg,fps,saida,seed]=process.argv;const DIR='/home/user/time-trial/prototipos/2026-11-26';
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:960,height:540},deviceScaleFactor:2,locale:'en-US'});
 await c.addInitScript(s=>{window.__vt=0;performance.now=()=>window.__vt;window.requestAnimationFrame=()=>1;
  let x=+s||1;Math.random=()=>{x=(x*16807)%2147483647;return (x-1)/2147483646};
  localStorage.setItem('tt_poly_lang','en');localStorage.setItem('tt_poly_cfg',JSON.stringify({som:0,musica:0,efeitos:0,vib:0}))},seed||7);
 const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://localhost:8766/Cenario%20Parallax%20-%20Barra%20que%20Respira.html');
 await p.addStyleTag({content:'#toque,#carga,#dica,#cqToast,#inicio,#veu,#tut,#fim,#bolsoDlg,#nomeDlg,#idioma,.idioma{display:none!important}'});
 // deixa as imagens chegarem avançando o relógio virtual devagar
 for(let i=0;i<60;i++){await p.evaluate(()=>{window.__vt+=1000/30;loop(window.__vt)});await p.waitForTimeout(30)}
 await p.evaluate(()=>{INTRO.espera=false;INTRO.t=INTRO.dur;DESCE=false});
 for(let i=0;i<90;i++){await p.evaluate(()=>{window.__vt+=1000/30;loop(window.__vt)})}
 await p.evaluate(m=>{cqToastDom=()=>{};CS.tut=1;CS.nome='JEF';CS.moedas=9999;CS.nivel=Math.max(CS.nivel,8);CS.dicas=CS.dicas||{};
   ['rachao','livre','caminhao','furgao','subida','torcedor','vacuo'].forEach(k=>CS.dicas[k]=1);
   comecarJa(m,{aposta:100,bolso:bolsoPadrao(m)});
   if(EV&&m==='livre'){EV.proxCam=S.x+400}},modo);
 const PULA=+process.env.PULA||0;for(let i=0;i<PULA;i++)await p.evaluate(()=>{const F=FTPv();CQ_TOAST=null;S.hold=S.pw<F*1.2;window.__vt+=1000/30;loop(window.__vt)});
 const N=Math.round(seg*fps),dtm=1000/fps;
 if(saida!=='-')fs.mkdirSync(saida,{recursive:true});
 const log=[];
 for(let f=0;f<N;f++){
  const st=await p.evaluate(dtm=>{const F=FTPv();const T=S.t-S.t0;const alvo=(T>9&&T<11.5)||(T>58&&T<61)?9999:T<20?F*1.2:F*1.05;
    // polegar: segura enquanto a força está abaixo do alvo
    CQ_TOAST=null;S.hold=!S.fim&&(S.pw<alvo);window.__vt+=dtm;loop(window.__vt);
    const perto=NPCS.filter(n=>Math.abs(n.x-S.x)<60).length;
    return {t:+S.t.toFixed(2),km:+((S.x-S.x0)/1000).toFixed(2),kmh:+(S.v*3.6).toFixed(1),pw:Math.round(S.pw),g:+(rampa(S.x)*100).toFixed(1),
      bar:Math.round(barra()),teto:Math.round(S.teto),perto,cam:!!(EV&&EV.cam),fim:!!S.fim,spr:!!S.spr}},dtm);
  log.push(st);
  if(saida!=='-')await p.screenshot({path:`${saida}/f${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});
  if(st.fim&&f>N*0.2&&saida==='-')break;
 }
 fs.writeFileSync((saida==='-'?'.':saida)+`/log_${modo}.json`,JSON.stringify(log));
 for(let i=0;i<log.length;i+=fps*3)console.log(JSON.stringify(log[i]));
 await b.close()})();
