const lerp=(a,b,u)=>a+(b-a)*Math.min(1,Math.max(0,u)),ease=u=>u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;
module.exports={
 abertura:{passo:(t)=>t>2.3?null:{g:lerp(3.0,1.0,ease(t/2.3))/60}},
 pelotao:{passo:(t)=>t>2.3?null:{g:1/60,z:lerp(2.3,1.6,ease(t/2.3))}},
 muro:{passo:(t)=>t>2.3?null:{g:1/60,z:lerp(1.6,2.4,ease(t/2.3))}},
 caminhao:{passo:(t)=>t>2.3?null:{g:1/60,z:lerp(2.3,2.5,t/2.3)}},
 descida:{passo:(t)=>t>1.8?null:{g:1/60,z:lerp(1.9,1.25,ease(t/1.8))}},
 // sprint: velocidade pela distância até a linha; câmera lenta no cruzamento
 sprint:{passo:(t,info)=>{const d=info.d;if(t>7)return null;
   if(sprint.depois==null&&d<-70)sprint.depois=t;
   if(sprint.depois!=null&&t>sprint.depois+0.9)return null;
   let s=d>420?1:d>90?lerp(.07,1,(d-90)/330):.07;
   if(sprint.depois!=null)s=lerp(.07,1,(t-sprint.depois)/.35);
   const z=d>420?1.9:lerp(3.0,1.9,(d)/420);return {g:s/60,z}}},
};
const sprint=module.exports.sprint;
