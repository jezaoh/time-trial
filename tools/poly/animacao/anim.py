import numpy as np, cv2, math, os, subprocess
from PIL import Image
import rig, compor
from compor import over, crank, ARML, BG, BGa, ESC
from rig import perna, th0, C, H, H_, W_, xx, yy
compor.ESC[:]=[.58,.58,.66]
import corpo
_ba=BGa*(1-corpo.MCORPO)
BGL=np.dstack([BG*_ba[...,None],_ba]).astype(np.float32)
# barriga/quadril na sombra: fecha o vão preto entre a camisa e a coxa (vira dobra escura, não furo)
VAO=[(730,415),(742,395),(750,391),(835,365),(848,392),(858,470),(815,482),(772,451)]
_mv=cv2.GaussianBlur(rig.poly(VAO).astype(np.float32),(5,5),0);_t=np.clip((yy-365)/110,0,1)
_cv=np.stack([150-70*_t,152-70*_t,168-66*_t],-1).astype(np.float32)
BARRIGA=np.dstack([_cv*_mv[...,None],_mv]).astype(np.float32)
GLUVA=np.zeros_like(ARML)
ZVAO=cv2.dilate(rig.poly(VAO).astype(np.uint8),np.ones((41,41),np.uint8)).astype(bool)
def quadro(th):
    img=np.zeros((H_,W_,4),np.float32)
    fl,jf=perna(th+math.pi,tras=True)
    lay=np.zeros((H_,W_,4),np.float32);crank(lay,jf[3],(18,19,25,1),13);lay[...,:3]*=lay[...,3:4];over(img,lay)
    fl[...,:3]*=compor.ESC;over(img,fl)
    beta=math.radians(1.0)*math.sin(2*th-.6);CO,BR=corpo.corpo(beta,-.7*beta)
    over(img,BGL);over(img,CO)
    nl,jn=perna(th)
    lay=np.zeros((H_,W_,4),np.float32);crank(lay,jn[3],(36,38,50,1),13);crank(lay,jn[3],(92,96,112,1),3)
    Hh,Kn,An,P=jn;d=P-An;ang=math.atan2(d[1],d[0])-math.radians(45);u=np.array([math.cos(ang),math.sin(ang)]);c=P+u*6
    cv2.line(lay,tuple(np.round((c-u*15)*4).astype(int)),tuple(np.round((c+u*15)*4).astype(int)),(34,36,46,1),9,cv2.LINE_AA,shift=2)
    lay[...,:3]*=lay[...,3:4];over(img,lay)
    over(img,nl);over(img,GLUVA);over(img,BR)
    cv2.circle(img,tuple(C.astype(int)),7,(70,72,85,1),-1,cv2.LINE_AA)
    # buracos FECHADOS dentro do ciclista (ex.: vão barriga-coxa quando o joelho sobe) = dobra na sombra
    x0,y0,x1,y1=560,150,1060,900;a=img[y0:y1,x0:x1,3]
    vaz=(a<.5).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(vaz,8)
    borda=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
    for k in range(1,n):
        if k in borda or st[k,4]>2500:continue
        m=lab==k
        if (m&ZVAO[y0:y1,x0:x1]).sum()<.6*m.sum():continue
        sub=img[y0:y1,x0:x1]
        yc=st[k,1]+st[k,3]/2;sh=np.array([92,94,110],np.float32)
        mm=cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32),(3,3),0)[...,None]*(1-sub[...,3:4])
        sub[...,:3]+=sh*mm;sub[...,3:4]+=mm
    return img[...,:3]
N=24;os.makedirs('q',exist_ok=True)
X0,Y0,X1,Y1=380,100,1160,920
orig=np.array(Image.open('a.webp').convert('RGB'))[Y0:Y1,X0:X1]
for i in range(N):
    th=th0+2*math.pi*i/N            # pé da frente desce = pedalando para a frente
    f=quadro(th)[Y0:Y1,X0:X1].clip(0,255).astype(np.uint8)
    Image.fromarray(f).save(f'q/{i:02d}.png')
    Image.fromarray(np.hstack([orig,np.zeros((Y1-Y0,20,3),np.uint8),f])).save(f'q/lado_{i:02d}.png')
print('ok')
