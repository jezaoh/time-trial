# trilha do trailer: música do menu (125 bpm) + efeitos sintetizados e do jogo
import numpy as np,wave,json
SR=44100;D=15.0;N=int(SR*D)
T=json.load(open('tempos.json'));I=T['INI']
def ler(n):
    w=wave.open(n);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768;return a
mix=np.zeros((N,2),np.float32)
def put(sig,t,g=1.0):
    i=int(t*SR);
    if sig.ndim==1:sig=np.stack([sig,sig],1)
    n=min(len(sig),N-i)
    if n>0:mix[i:i+n]+=sig[:n]*g
tt=lambda d:np.arange(int(d*SR))/SR
rng=np.random.default_rng(1)
def lowpass(x,fc):
    a=np.exp(-2*np.pi*fc/SR);y=np.zeros_like(x);z=np.zeros(x.shape[1:],np.float32)
    for i in range(len(x)):z=(1-a)*x[i]+a*z;y[i]=z
    return y
def lp_rapido(x,fc,passes=2):
    # filtro de 1 polo vetorizado por blocos (aproximação via média móvel)
    k=max(1,int(SR/(fc*2.2)));ker=np.ones(k)/k;y=x.copy()
    for _ in range(passes):y=np.stack([np.convolve(y[:,c],ker,'same') for c in range(y.shape[1])],1)
    return y
# --- música
m=ler('menu.wav');ini=20.27;mus=m[int(ini*SR):int(ini*SR)+N].copy()
env=np.ones(N,np.float32)
abafa=np.zeros(N,np.float32)   # 0 = limpo, 1 = abafado
t=np.arange(N)/SR
# abertura: começa abafada e abre no BOOM
abafa[t<I['pelotao']]=np.clip(1-(t[t<I['pelotao']]/I['pelotao'])**3,0,1)*.9
env[t<I['pelotao']]=.55+.45*(t[t<I['pelotao']]/I['pelotao'])
# câmera lenta: abafa e baixa
sl=(t>=T['T_LENTO'])&(t<T['T_VOLTA'])
u=np.clip((t-T['T_LENTO'])/.25,0,1);abafa=np.where(sl,np.maximum(abafa,u),abafa);env=np.where(sl,1-.55*u,env)
v=(t>=T['T_VOLTA'])&(t<T['T_VOLTA']+.2);abafa=np.where(v,1-(t-T['T_VOLTA'])/.2,abafa)
# fim: some
env*=np.clip((D-t)/0.6,0,1)
muf=lp_rapido(mus,350,3)
mus=mus*(1-abafa[:,None])+muf*abafa[:,None]*1.6
mix+=mus*env[:,None]*.55
# --- efeitos
def boom(d=1.4,f0=95,f1=38,g=1.0):
    x=tt(d);f=f1+(f0-f1)*np.exp(-x*9);ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)*np.exp(-x*3.2);n=lp_rapido(rng.standard_normal((len(x),1)).astype(np.float32),900,2)[:,0]*np.exp(-x*14)*1.5
    return np.tanh((s+n)*1.6)*g
def whoosh(d=.45,up=True):
    x=tt(d);n=rng.standard_normal((len(x),2)).astype(np.float32)
    a=lp_rapido(n,1500,2)-lp_rapido(n,250,2);e=np.sin(np.pi*np.clip(x/d,0,1))**2
    return a*e[:,None]*2.2
def riser(d):
    x=tt(d);n=rng.standard_normal((len(x),2)).astype(np.float32);u=x/d
    hi=n-lp_rapido(n,2500,1);lo=lp_rapido(n,600,2)
    s=(hi*u[:,None]+lo*(1-u[:,None]))*(u**2)[:,None]*1.2
    f=200+900*u**2;s+=np.sin(2*np.pi*np.cumsum(f)/SR)[:,None]*.12*u[:,None]
    return s
def coracao():
    x=tt(.5);s=np.sin(2*np.pi*55*x)*np.exp(-x*18)+.7*np.concatenate([np.zeros(int(.17*SR)),(np.sin(2*np.pi*48*x)*np.exp(-x*20))[:len(x)-int(.17*SR)]])
    return np.tanh(s*1.4)
def tapestop(d=.5):
    x=tt(d);f=120*np.exp(-x*5);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*3)*.6
put(riser(I['pelotao']-.1),.1,.55)
put(boom(1.6,110,36),I['pelotao'],.9)
for k in ['muro','caminhao','descida','sprint']:put(whoosh(.42),I[k]-.21,.5)
put(boom(.9,80,40),I['muro'],.45)   # pancada da subida
put(ler('sfx_macaco.wav'),T['PULO'],.9)
put(ler('sfx_bonus.wav'),T['PULO']+.75,.7)
# vento da descida
dd=I['sprint']-I['descida'];x=tt(dd);n=rng.standard_normal((len(x),2)).astype(np.float32);ven=(lp_rapido(n,700,2))*np.clip(x/.3,0,1)[:,None]*np.clip((dd-x)/.15,0,1)[:,None]*3
put(ven,I['descida'],.35)
# câmera lenta
put(tapestop(.6),T['T_LENTO']-.05,.6);put(whoosh(.9),T['T_LENTO']-.2,.45)
b=T['T_LENTO']+.25
while b<T['T_VOLTA']-.2:put(coracao(),b,.75);b+=.62
put(boom(1.8,120,34),T['T_CRUZA'],1.0);put(whoosh(.5),T['T_CRUZA']-.25,.4)
put(riser(.45),T['T_VOLTA']-.45,.4)
put(boom(2.0,100,32),I['fim'],.95)
# master
mix=np.tanh(mix*1.1)*.92
pk=np.abs(mix).max();print('pico',pk)
w=wave.open('trilha.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close()
