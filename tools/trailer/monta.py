# edição do trailer de 15 s: corta as cenas gravadas, zoom/enquadramento seguindo o ciclista, letreiros, flash, tremor
import json,math,random,subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
FPS=60;OW,OH=1920,1080;K=1.5   # quadros gravados em 2880x1620 (css ×1.5)
BEAT=0.48
FONTE='/home/user/time-trial/src/assets/fontes/Exo2-BlackItalic.ttf'
LOGO=Image.open('/home/user/time-trial/prototipos/2026-11-26/elementos/logo.webp').convert('RGBA')
def lg(c):return json.load(open(f'q/{c}/log.json'))
LOG={c:lg(c) for c in ['abertura','pelotao','muro','caminhao','descida','sprint']}
lerp=lambda a,b,u:a+(b-a)*max(0,min(1,u))
ease=lambda u:u*u*(3-2*u)
# duração de cada plano em batidas (125 bpm)
PLANOS=[('abertura',4),('pelotao',4),('muro',4),('caminhao',4),('descida',3),('sprint',9),('fim',0)]
t0=0;INI={}
for n,b in PLANOS:INI[n]=t0;t0+=b*BEAT
INI['fim_dur']=15.0-INI['fim']
# quadros de origem por plano
def src_lin(c,a,n):return [a+i for i in range(n)]
def src_sprint(n):
    L=[];s=30.0
    while s<140:L.append(s);s+=2
    while s<350:L.append(s);s+=1.35
    while len(L)<n:L.append(min(s,402));s+=1
    return [int(round(x)) for x in L[:n]]
NF={n:int(round(b*BEAT*FPS)) for n,b in PLANOS}
SRC={'abertura':src_lin('abertura',8,NF['abertura']),'pelotao':src_lin('pelotao',12,NF['pelotao']),'muro':src_lin('muro',12,NF['muro']),
     'caminhao':src_lin('caminhao',0,NF['caminhao']),'descida':src_lin('descida',8,NF['descida']),'sprint':src_sprint(NF['sprint'])}
# momento do cruzamento da linha (d<=0) no plano do sprint
cruza=next(i for i,s in enumerate(SRC['sprint']) if LOG['sprint'][s]['d']<=0)
lento_ini=next(i for i,s in enumerate(SRC['sprint']) if s>=140)
lento_fim=next(i for i,s in enumerate(SRC['sprint']) if s>=350)
T_CRUZA=INI['sprint']+cruza/FPS;T_LENTO=INI['sprint']+lento_ini/FPS;T_VOLTA=INI['sprint']+lento_fim/FPS
# câmera da edição: zoom Z (1 = quadro inteiro) e centro (css) por plano, u = 0..1 no plano
def cam(c,u,e,i):
    bx,yc=e['bx'],e['yc']
    if c=='abertura':return lerp(1.0,1.04,u),960,560
    if c=='pelotao':return lerp(1.3,1.15,ease(u)),bx+330,yc-130
    if c=='muro':return lerp(1.15,1.5,ease(u)),bx+260,yc-170
    if c=='caminhao':return 1.4,(bx+e['tx'])/2+90,yc-150
    if c=='descida':return lerp(1.6,1.2,ease(u)),bx+260,yc-90
    if c=='sprint':
        if i<lento_ini:z=lerp(1.25,1.35,i/lento_ini)
        elif i<lento_fim:z=lerp(1.35,1.8,ease((i-lento_ini)/(cruza+20-lento_ini)))
        else:z=lerp(1.8,1.3,(i-lento_fim)/12)
        return z,bx+200,yc-110
LET={'pelotao':'ONE ROAD.','muro':'CLIMB THE WALLS.','caminhao':'DRAFT. EAT. SURVIVE.','descida':'PURE SPEED.'}
def fonte(px):return ImageFont.truetype(FONTE,px)
def letreiro(img,txt,idade,px=150,y=0.2,cor=(255,255,255)):
    if idade<0:return
    k=1+0.45*max(0,1-idade/0.12)**2;a=min(1,idade/0.07)
    f=fonte(int(px*k));d=ImageDraw.Draw(img)
    l=Image.new('RGBA',img.size,(0,0,0,0));dl=ImageDraw.Draw(l)
    w=dl.textlength(txt,font=f);x=(OW-w)/2;yy=OH*y-px*k/2
    dl.text((x+8,yy+10),txt,font=f,fill=(10,16,26,int(150*a)))
    dl.text((x,yy),txt,font=f,fill=cor+(int(255*a),),stroke_width=int(7*k),stroke_fill=(20,30,44,int(255*a)))
    img.alpha_composite(l)
TREMOR=[(INI['pelotao'],14),(T_CRUZA,22),(INI['fim'],16)]
FLASH=[(INI['pelotao'],.55),(INI['muro'],.25),(INI['caminhao'],.25),(INI['descida'],.25),(INI['sprint'],.3),(T_CRUZA,.7),(INI['fim'],.6)]
random.seed(3)
def quadro_plano(c,j,smooth):
    s=SRC[c][j];e=LOG[c][s];im=Image.open(f'q/{c}/{s:04d}.jpg')
    u=j/max(1,NF[c]-1);z,cx,cy=cam(c,u,e,j)
    if smooth.get(c) is None:smooth[c]=[cx,cy]
    sm=smooth[c];a=.12;sm[0]+=(cx-sm[0])*a;sm[1]+=(cy-sm[1])*a;cx,cy=sm
    return im,z,cx,cy
def recorta(im,z,cx,cy,t):
    sx=sy=0
    for tt,amp in TREMOR:
        if 0<=t-tt<.35:f=amp*(1-(t-tt)/.35)**2;sx+=random.uniform(-f,f);sy+=random.uniform(-f,f)
    W,H=im.size;w,h=W/z,H/z;x=cx*K-w/2+sx*K;y=cy*K-h/2+sy*K
    x=max(0,min(W-w,x));y=max(0,min(H-h,y))
    return im.crop((int(x),int(y),int(x+w),int(y+h))).resize((OW,OH),Image.LANCZOS)
def fim_quadro(t,bg):
    u=(t-INI['fim'])
    img=bg.copy()
    # logo com mola
    k=1+0.35*math.exp(-u*7)*math.cos(u*22) if u>0 else 1.6
    lw=int(1150*k);lh=int(lw*LOGO.height/LOGO.width);L=LOGO.resize((lw,lh),Image.LANCZOS)
    sh=Image.new('RGBA',L.size,(0,0,0,0));sh.putalpha(L.split()[3].point(lambda v:v*.35));sh=sh.filter(ImageFilter.GaussianBlur(12))
    # logo preto sobre fundo escurecido: contorno branco
    halo=Image.new('RGBA',L.size,(255,255,255,0));halo.putalpha(L.split()[3].filter(ImageFilter.MaxFilter(15)))
    x=(OW-lw)//2;y=int(OH*.40-lh/2)
    img.alpha_composite(halo,(x,y));img.alpha_composite(L,(x,y))
    letreiro(img,'PLAY FREE',u-.38,px=120,y=.66,cor=(245,197,24))
    return img
def main():
    out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','video.mp4'],stdin=subprocess.PIPE)
    smooth={};ultimo=None;N=int(15*FPS);bg=None
    for f in range(N):
        t=f/FPS
        if t>=INI['fim']:
            if bg is None:
                b=ultimo.filter(ImageFilter.GaussianBlur(14));b=ImageEnhance.Brightness(b).enhance(.55);bg=b.convert('RGBA')
            img=fim_quadro(t,bg)
            img=recorta(img.convert('RGB'),1,960/K,540/K,t).convert('RGBA') if False else img
        else:
            c=max((n for n,_ in PLANOS if n!='fim' and INI[n]<=t+1e-9),key=lambda n:INI[n])
            j=min(NF[c]-1,f-int(round(INI[c]*FPS)))
            im,z,cx,cy=quadro_plano(c,j,smooth)
            rgb=recorta(im,z,cx,cy,t);ultimo=rgb;img=rgb.convert('RGBA')
            if c in LET:letreiro(img,LET[c],t-INI[c]-.06)
            if c=='sprint':letreiro(img,'PHOTO FINISH.',t-T_CRUZA,px=160,y=.2)
        # flash
        for tt,a0 in FLASH:
            if 0<=t-tt<.18:
                a=a0*(1-(t-tt)/.18);img=Image.blend(img,Image.new('RGBA',img.size,(255,255,255,255)),a)
        # fade out final
        if t>14.6:img=Image.blend(img,Image.new('RGBA',img.size,(0,0,0,255)),(t-14.6)/.4)
        out.stdin.write(img.convert('RGB').tobytes())
        if f%100==0:print(f,file=sys.stderr)
    out.stdin.close();out.wait()
    json.dump({'INI':INI,'T_CRUZA':T_CRUZA,'T_LENTO':T_LENTO,'T_VOLTA':T_VOLTA,'PULO':INI['caminhao']+next(i for i,s in enumerate(SRC['caminhao']) if LOG['caminhao'][s]['pulo'])/FPS},open('tempos.json','w'),indent=1)
if __name__=='__main__':main()
