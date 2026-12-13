import numpy as np, cv2, math, os, subprocess
from PIL import Image
import rig, compor
from compor import over, crank, ARML, BG, BGa, ESC
from rig import perna, th0, C, H, H_, W_, xx, yy
compor.ESC[:]=[.40,.40,.48]
# tronco + cabeça = bloco rígido; só cintura e braço (até a mão presa no guidão) se deformam
SH=np.array([875.,395.]);WR=np.array([985.,492.]);NECK=np.array([905.,268.])
_a=WR-SH;_s=((xx-SH[0])*_a[0]+(yy-SH[1])*_a[1])/(_a@_a);_dx=xx-SH[0]-np.clip(_s,0,1)*_a[0];_dy=yy-SH[1]-np.clip(_s,0,1)*_a[1]
braco=(np.hypot(_dx,_dy)<38)&(_s>0)
w=np.where(braco,1-np.clip(_s,0,1),np.clip((425-yy)/50,0,1))*np.clip((470-yy)/20,0,1)
w=cv2.GaussianBlur(w.astype(np.float32),(0,0),4)
hd=np.clip(1-(np.hypot(xx-945,yy-222)-72)/25,0,1).astype(np.float32)
def balanco(layer,th):
    beta=math.radians(.7)*math.sin(2*th-.6);bob=1.3*max(0,math.sin(2*th-.3))
    c,s_=math.cos(beta),math.sin(beta);rx=xx-H[0];ry=yy-H[1]
    tx=(c*rx-s_*ry)-rx;ty=(s_*rx+c*ry)-ry+bob
    nx=(c*(NECK[0]-H[0])-s_*(NECK[1]-H[1]))-(NECK[0]-H[0]);ny=(s_*(NECK[0]-H[0])+c*(NECK[1]-H[1]))-(NECK[1]-H[1])+bob
    Dx=(1-hd)*w*tx+hd*.45*nx;Dy=(1-hd)*w*ty+hd*.45*ny     # cabeça: só translada, 45% do ombro (fica mais firme)
    return cv2.remap(layer,(xx-Dx).astype(np.float32),(yy-Dy).astype(np.float32),cv2.INTER_LINEAR)
BGL=np.dstack([BG*BGa[...,None],BGa]).astype(np.float32)
def quadro(th):
    img=np.zeros((H_,W_,3),np.float32)
    fl,jf=perna(th+math.pi,tras=True)
    lay=np.zeros((H_,W_,4),np.float32);crank(lay,jf[3],(18,19,25,1),13);lay[...,:3]*=lay[...,3:4];over(img,lay)
    fl[...,:3]*=compor.ESC;over(img,fl)
    over(img,balanco(BGL,th))
    nl,jn=perna(th)
    lay=np.zeros((H_,W_,4),np.float32);crank(lay,jn[3],(36,38,50,1),13);crank(lay,jn[3],(92,96,112,1),3)
    Hh,Kn,An,P=jn;d=P-An;ang=math.atan2(d[1],d[0])-math.radians(45);u=np.array([math.cos(ang),math.sin(ang)]);c=P+u*6
    cv2.line(lay,tuple(np.round((c-u*15)*4).astype(int)),tuple(np.round((c+u*15)*4).astype(int)),(34,36,46,1),9,cv2.LINE_AA,shift=2)
    lay[...,:3]*=lay[...,3:4];over(img,lay)
    over(img,nl);over(img,balanco(ARML,th))
    cv2.circle(img,tuple(C.astype(int)),7,(70,72,85),-1,cv2.LINE_AA)
    return img
N=24;os.makedirs('q',exist_ok=True)
X0,Y0,X1,Y1=380,100,1160,920
orig=np.array(Image.open('a.webp').convert('RGB'))[Y0:Y1,X0:X1]
for i in range(N):
    th=th0+2*math.pi*i/N            # pé da frente desce = pedalando para a frente
    f=quadro(th)[Y0:Y1,X0:X1].clip(0,255).astype(np.uint8)
    Image.fromarray(f).save(f'q/{i:02d}.png')
    Image.fromarray(np.hstack([orig,np.zeros((Y1-Y0,20,3),np.uint8),f])).save(f'q/lado_{i:02d}.png')
print('ok')
