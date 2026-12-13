import numpy as np, cv2
from PIL import Image
from fundo import *
yy,xx=np.mgrid[:H_,:W_].astype(np.float32)
Hh=np.array([640.,440.]);Kk=np.array([835.,545.]);dd=Kk-Hh
tt=((xx-Hh[0])*dd[0]+(yy-Hh[1])*dd[1])/(dd@dd)
KEEP=np.zeros_like(tt,bool)
STRIP=[(598,366),(772,366),(772,446),(690,398),(617,403),(600,420)]
SAPATO=[(772,752),(806,772),(842,812),(842,834),(818,846),(758,846),(744,806),(762,800)]
np.save('keep.npy',KEEP)
hole=poly(LEG)|cv2.erode(poly(STRIP).astype(np.uint8),np.ones((15,15),np.uint8)).astype(bool)|poly(FAR)|poly(SAPATO);hole=cv2.dilate(hole.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)|(cv2.dilate(poly(LEG).astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)&(yy<522)&(xx<800))
out=A.copy();ok=~hole
hsv=cv2.cvtColor(B.astype(np.uint8),cv2.COLOR_RGB2HSV)
pele=(hsv[...,0]>=3)&(hsv[...,0]<=22)&(hsv[...,1]>70)&(hsv[...,2]>90)
pele=cv2.dilate(pele.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
BLEG=[(733,690),(770,690),(782,701),(776,724),(770,750),(772,777),(800,800),(825,810),(832,822),(815,832),(812,842),(765,842),(750,802),(715,788),(715,758),(731,750)]
BFAR=[(700,575),(735,585),(740,705),(700,716),(658,674),(650,640),(670,600)]
SELIM=[(585,455),(686,455),(686,510),(585,510)]
bm=cv2.dilate((pele|poly(BLEG)|poly(BFAR)).astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)
usaB=hole&~bm&(poly(SELIM)|(yy>590))&~poly(SAPATO)
out[usaB]=B[usaB];ok|=usaB
fonte=out.copy();fok=ok.copy()
def tubo(P0,P1,hw,ta,tb,t0=0,t1=1):
    P0=np.array(P0,float);P1=np.array(P1,float);d=P1-P0;Ln=np.linalg.norm(d);u=d/Ln;n=np.array([-u[1],u[0]])
    os_=np.arange(-hw-3,hw+3.01,.5);prof=[]
    for o in os_:
        ts=np.arange(ta,tb,1/Ln);pts=P0+np.outer(ts*Ln,u)+o*n
        xi=np.round(pts[:,0]).astype(int);yi=np.round(pts[:,1]).astype(int);m=fok[yi,xi]
        prof.append(fonte[yi[m],xi[m]].mean(0) if m.sum()>3 else np.zeros(3))
    prof=np.array(prof)
    rx=xx-P0[0];ry=yy-P0[1];t=(rx*u[0]+ry*u[1])/Ln;o=rx*n[0]+ry*n[1]
    sel=(~ok)&(t>=t0)&(t<=t1)&(np.abs(o)<=hw+1)
    oi=np.clip((o[sel]+hw+3)/.5,0,len(os_)-1)
    i0=np.floor(oi).astype(int);i1=np.minimum(i0+1,len(os_)-1);f=(oi-i0)[:,None]
    col=prof[i0]*(1-f)+prof[i1]*f
    a=np.clip(hw+1-np.abs(o[sel]),0,1)[:,None]
    out[sel]=out[sel]*(1-a)+col*a if False else col*a   # buraco = preto atrás
    ok[sel]=True
# coroa: preenche por rotação de 72°
r=np.hypot(xx-C[0],yy-C[1]);fal=(~ok)&(r<=47)
for k in [1,2,3,4]:
    ang=np.deg2rad(72*k);ca,sa=np.cos(ang),np.sin(ang)
    sx=C[0]+(xx-C[0])*ca-(yy-C[1])*sa;sy=C[1]+(xx-C[0])*sa+(yy-C[1])*ca
    si=np.round(sx).astype(int).clip(0,W_-1);sj=np.round(sy).astype(int).clip(0,H_-1)
    pode=fal&fok[sj,si]
    out[pode]=fonte[sj[pode],si[pode]];fal&=~pode;ok|=pode
# anel externo da coroa: perfil médio por raio (onde a coroa original aparece)
rb=np.round(r*2).astype(int);orig_ok=fok&(r<=47)
prof={k:fonte[orig_ok&(rb==k)].mean(0) for k in range(60,95) if (orig_ok&(rb==k)).sum()>20}
for k,v in prof.items():
    m=hole&(rb==k)&(r>=33)&(r<=45.5)
    out[m]=v;ok|=m
# tubo de baixo: y = 607.5 - 1.067(x-900)
tubo((930,575.5),(731,787.8),9.3,0.05,0.22,0,1)
tubo((671.5-0.295*25,580),(727,790),7.2,0.06,0.17,0.05,0.95)
tubo((640,583.0),(905,553.3),7.9,0.75,0.85,0,1)
out[~ok]=0
np.save('ok2.npy',ok)
Image.fromarray(out.clip(0,255).astype(np.uint8)).save('fundo2.png')
vis=out.copy();vis[hole]=vis[hole]*.85+np.array([40,0,40]);Image.fromarray(vis.clip(0,255).astype(np.uint8)).crop((560,380,940,860)).resize((760,960),Image.NEAREST).save('fundo2_vis.png')
