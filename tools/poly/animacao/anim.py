import numpy as np, cv2, math, os, subprocess
from PIL import Image
import rig, compor
from compor import over, crank, ARML, BG, BGa, ESC
from rig import perna, th0, C, H, H_, W_, xx, yy
compor.ESC[:]=[.44,.46,.55]
# peso do tronco: 1 no tronco/cabeça, 0 no quadril, nas mãos e na bike
wt=np.clip((440-yy)/110,0,1)*np.clip((1000-xx)/90,0,1)
def balanco(layer,th):
    beta=math.radians(.7)*math.sin(2*th-.6);bob=1.3*max(0,math.sin(2*th-.3))
    c,s=math.cos(beta),math.sin(beta);rx=xx-H[0];ry=yy-H[1]
    Dx=wt*((c*rx-s*ry)-rx);Dy=wt*((s*rx+c*ry)-ry+bob)
    return cv2.remap(layer,(xx-Dx).astype(np.float32),(yy-Dy).astype(np.float32),cv2.INTER_LINEAR)
BGL=np.dstack([BG*BGa[...,None],BGa]).astype(np.float32)
def quadro(th):
    img=np.zeros((H_,W_,3),np.float32)
    fl,jf=perna(th+math.pi)
    lay=np.zeros((H_,W_,4),np.float32);crank(lay,jf[3],(18,19,25,1),13);lay[...,:3]*=lay[...,3:4];over(img,lay)
    fl*=(1-rig.wbody)[...,None];fl[...,:3]*=compor.ESC;over(img,fl)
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
