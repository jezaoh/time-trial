window.TR={pup:null,alvo:null};
hud=()=>{};falar=()=>{};
desenhaChegada=eval('('+desenhaChegada.toString().replace("'CHEGADA'","'FINISH'")+')');
TR.base=function(perfil,x){novaDemo(false);INTRO.t=INTRO.dur;INTRO.espera=false;
  comecarJa('rachao',{km:30,aposta:100});fimCorrida=()=>{};quebrou=()=>{};
  if(perfil){terrenoPerfil(perfil);S.x=x||0;S.x0=0}
  teclado=true;atualizaHold();TR.pup=null;TR.alvo=null;S.logoA=0;P.tremor=.3;P.zoom=1;S.zoom=1/P.zoom};
TR.passo=function(h){passo(h);cqTick(h);const A=TR.alvo;
  if(A){if(A.v!=null)S.v+=(A.v/3.6-S.v)*Math.min(1,h*(A.k||3));if(A.w!=null)S.pw=A.w;if(A.empe!=null)S.empe=A.empe;S.teto=100;S.mord=0;S.ms=0}
  if(TR.pup)TR.pup(h)};
TR.tick=function(g){if(TR.z!=null){P.zoom=TR.z;S.zoom=(1+P.zoomV*clamp((S.v*3.6-15)/45,0,1))/P.zoom}const sub=Math.max(1,Math.ceil(g/(1/120)));for(let i=0;i<sub;i++)TR.passo(g/sub);if(TR.z!=null)S.zoom=(1+P.zoomV*clamp((S.v*3.6-15)/45,0,1))/P.zoom;desenha(g)};
TR.run=function(seg,g){const n=Math.round(seg/g);for(let i=0;i<n;i++)TR.tick(g)};
TR.boneco=function(n,off,empe,h){n.x=S.x+off;n.v=S.v;n.fim=null;n.quebrou=false;n.fora=false;n.a=1;n.quadro=(n.quadro+(empe?2.0:1.5)*NQ*h)%NQ;n.empeT=empe?1:0;n.empeA=clamp((n.empeA||0)+(empe?h:-h)/.2,0,1)};
TR.cenas={
 abertura(){novaDemo(true);INTRO.espera=false;INTRO.t=.6;S.logoA=0;P.zoom=1},
 pelotao(){TR.base([{len:200,g:0},{len:8000,g:1.2}],50);TR.alvo={v:45,w:330,empe:false};
   const L=LB();NPCS.forEach((n,i)=>{n.lane=.06+((i*7)%6)*.07;n.x=S.x+((i%5)-.8)*L*.9+(Math.floor(i/5)-.2)*L*1.2;n.v=S.v=45/3.6});P.zoom=1.9;S.zoom=1/1.9;TR.run(.4,1/60)},
 muro(){TR.base([{len:300,g:1},{len:3000,g:15},{len:2000,g:0}],330);S.v=24/3.6;TR.alvo={v:17,w:640,empe:true,k:1.5};
   NPCS.length=3;const L=LB();NPCS.forEach((n,i)=>{n.x=S.x-L*(1.3+i*1.2);n.v=S.v;n.lane=.1+i*.12});
   TR.pup=h=>{NPCS.slice(0,3).forEach((n,i)=>TR.boneco(n,-LB()*(1.25+i*1.15),i<1,h))};P.zoom=1.4;S.zoom=1/1.4;TR.run(.4,1/60)},
 caminhao(){TR.base([{len:200,g:0},{len:20000,g:.5}],50);NPCS.length=0;S.v=38/3.6;TR.alvo={v:38,w:300,empe:false};
   P.zoom=1.7;S.zoom=1/1.7;TR.run(.3,1/60);veiculoNovo('caminhao');let t=0;while(EV.cam.fase==='passa'&&t<8){TR.tick(1/60);t+=1/60}
   TR.run(.3,1/60);EV.cam.cheio=.92},
 descida(){TR.base([{len:300,g:-2},{len:9000,g:-9}],400);NPCS.length=0;S.v=66/3.6;TR.alvo={v:76,w:0,empe:false,k:1};P.tremor=1.2;P.zoom=1.25;S.zoom=1/1.25;TR.run(.3,1/60)},
 sprint(){TR.base([{len:200,g:0},{len:8000,g:-.4}],100);S.v=60/3.6;TR.alvo={v:61,w:1150,empe:true};
   NPCS.length=2;const A=NPCS[0],B=NPCS[1];A.lane=.5;B.lane=.03;A.cores={roupa:'#d8323c',pele:'#e2ad7e',quadro:'#15181d'};B.cores={roupa:'#1f6fe0',pele:'#c68642',quadro:'#eef1f4'};
   P.zoom=1.6;S.zoom=1/1.6;TR.run(.25,1/60);TR.linha=S.x+1150;PROVA.km=(TR.linha-S.x0)/1000;
   const lerp=(a,b,u)=>a+(b-a)*clamp(u,0,1);
   TR.pup=h=>{const d=TR.linha-S.x;   // distância do jogador até a linha
     TR.boneco(A,d>450?60:lerp(-24,60,(d+30)/480),true,h);
     TR.boneco(B,d>450?32:lerp(-9,32,(d+15)/465),true,h)}},
};
