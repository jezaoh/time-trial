import numpy as np, cv2, math, sys
from PIL import Image
import rig
from rig import perna, th0, C, LC, H_, W_
BG=np.array(Image.open('fundo2.png').convert('RGB')).astype(np.float32)
BGa=np.clip((BG.max(2)-5)/22,0,1)
ARM=[(843,386),(897,382),(908,394),(985,476),(1003,482),(1038,487),(1044,532),(1022,551),(988,543),(962,503),(942,492),(868,422),(848,410)]
ma=rig.poly(ARM).astype(np.float32);ma=cv2.GaussianBlur(ma,(3,3),0)
Aa=np.clip((rig.A.max(2)-5)/22,0,1)*ma
ARML=np.dstack([rig.A*Aa[...,None],Aa]).astype(np.float32)
ESC=np.array([.50,.53,.62],np.float32)
def crank(img,P,cor,w):
    p0=tuple(np.round(C*4).astype(int));p1=tuple(np.round(P*4).astype(int))
    cv2.line(img,p0,p1,cor,w,cv2.LINE_AA,shift=2)
def over(dst,src):   # src pré-multiplicado RGBA (dst RGB ou RGBA)
    k=src[...,3:4];dst[...,:3]=src[...,:3]+dst[...,:3]*(1-k)
    if dst.shape[-1]==4:dst[...,3:4]=k+dst[...,3:4]*(1-k)
    return dst
def quadro(th,fundo=None):
    img=np.zeros((H_,W_,3),np.float32) if fundo is None else fundo.copy()
    fl,jf=perna(th+math.pi,tras=True)
    lay=np.zeros((H_,W_,4),np.float32);crank(lay,jf[3],(30*.6,32*.6,42*.6,1),13)
    lay[...,:3]*=lay[...,3:4];over(img,lay)
    fl*=(1-rig.wbody)[...,None];fl[...,:3]*=ESC;over(img,fl)
    bg=np.dstack([BG*BGa[...,None],BGa]);over(img,bg)
    nl,jn=perna(th)
    lay=np.zeros((H_,W_,4),np.float32);crank(lay,jn[3],(36,38,50,1),13);crank(lay,jn[3],(92,96,112,1),3)
    lay[...,:3]*=lay[...,3:4];over(img,lay)
    # pedal (desenhado): placa escura sob a sola, alinhada ao pé
    Hh,Kn,An,P=jn;d=(P-An);ang=math.atan2(d[1],d[0])-math.radians(45)
    u=np.array([math.cos(ang),math.sin(ang)])
    lay=np.zeros((H_,W_,4),np.float32);c=P+u*6
    cv2.line(lay,tuple(np.round((c-u*15)*4).astype(int)),tuple(np.round((c+u*15)*4).astype(int)),(34,36,46,1),9,cv2.LINE_AA,shift=2)
    lay[...,:3]*=lay[...,3:4];over(img,lay)
    over(img,nl)
    over(img,ARML)
    cv2.circle(img,tuple(C.astype(int)),7,(70,72,85),-1,cv2.LINE_AA)
    return img
if __name__=='__main__':
    ims=[quadro(th0+k*math.pi/2)[340:900,520:960] for k in range(4)]
    Image.fromarray(np.hstack(ims).clip(0,255).astype(np.uint8)).save('teste4.png')
