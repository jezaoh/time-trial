# Tronco/cabeça/braço como ESQUELETO: coluna gira no quadril (pivô lombar), cabeça presa no pescoço,
# braço com ombro-cotovelo-punho (cinemática inversa: a mão fica no guidão, o cotovelo dobra de verdade).
import numpy as np, cv2, math
from rig import A, poly, LEG, STRIP, xx, yy, amostra, rot, bone, H_, W_
LOMB=np.array([655.,398.]);NECK=np.array([905.,290.]);HEAD=np.array([935.,225.])
SH=np.array([865.,322.]);EL=np.array([871.,447.]);WR=np.array([968.,497.])
Lu=np.linalg.norm(EL-SH);Lf=np.linalg.norm(WR-EL)
SELIM=[(585,455),(700,455),(700,510),(585,510)]
LUVA=[(955,476),(1042,478),(1050,536),(1026,558),(984,550),(956,516)]
ARMF=[(838,382),(897,382),(897,418),(984,476),(1042,478),(1050,536),(1026,558),(984,550),(958,514),(878,470),(843,463),(836,430)]
corte=((yy<474)|poly(ARMF)).astype(np.float32)
LEGD=cv2.dilate(poly(LEG).astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
m=((~LEGD)&(~poly(STRIP))&(~poly(SELIM))&(xx>560)).astype(np.float32)*corte
MCORPO=m.astype(np.float32)
al=np.clip((A.max(2)-5)/22,0,1)*MCORPO
SRC=np.dstack([A*al[...,None],al]).astype(np.float32)
def dseg(P0,P1):
    d=P1-P0;t=np.clip(((xx-P0[0])*d[0]+(yy-P0[1])*d[1])/(d@d),0,1)
    return np.hypot(xx-P0[0]-t*d[0],yy-P0[1]-t*d[1])
# ossos: 0 tronco (lombar→pescoço, e um segundo segmento do pescoço ao ombro), 1 cabeça, 2 braço, 3 antebraço
dT=np.minimum(dseg(LOMB,NECK),dseg(NECK,SH));dT=np.minimum(dT,dseg(LOMB,SH))
dH=dseg(NECK,HEAD);dU=dseg(SH,EL);dF=dseg(EL,WR)
raw=np.stack([1/(d+4)**4 for d in (dT,dH,dU,dF)]);WB=(raw/raw.sum(0)).astype(np.float32)
# âncoras fixas: perto do short (pelve) e da mão
dist=cv2.distanceTransform((~poly(STRIP)).astype(np.uint8),cv2.DIST_L2,5)
wfix=np.maximum(np.clip(1-dist/40,0,1),np.clip(1-np.hypot(xx-WR[0],yy-WR[1])/35,0,1))
wfix=np.maximum(wfix,cv2.GaussianBlur(poly(LUVA).astype(np.float32),(0,0),4)).astype(np.float32)
def ossos(beta,gama):
    R=rot(beta);T_t=(R,LOMB-R@LOMB)
    N2=R@NECK+T_t[1];Rh=rot(beta+gama);T_h=(Rh,N2-Rh@NECK)
    S2=R@SH+T_t[1];d=WR-S2;D=np.linalg.norm(d);D=min(D,Lu+Lf-1e-3)
    a=(Lu**2-Lf**2+D**2)/(2*D);h=math.sqrt(max(Lu**2-a**2,0));u=d/np.linalg.norm(d);p=np.array([u[1],-u[0]])
    E1=S2+u*a+p*h;E2=S2+u*a-p*h;Eg=R@EL+T_t[1];E2_=E1 if np.linalg.norm(E1-Eg)<np.linalg.norm(E2-Eg) else E2
    return [T_t,T_h,bone(SH,EL,S2,E2_),bone(EL,WR,E2_,WR)]
ARM=[(843,386),(897,382),(908,394),(985,476),(1003,482),(1038,487),(1044,532),(1022,551),(988,543),(962,503),(942,492),(868,422),(848,410)]
ARMC=ARMF;_x=[(838,382),(897,382),(897,418),(984,476),(992,506),(958,514),(878,470),(843,463),(836,430)]
MBRACO=poly(ARMC).astype(np.float32)
ROI=(560,150,1060,570)
def corpo(beta,gama):
    T=ossos(beta,gama);x0,y0,x1,y1=ROI;px=xx[y0:y1,x0:x1];py=yy[y0:y1,x0:x1]
    def F(qx,qy):
        wb=[amostra(WB[i],qx,qy) for i in range(4)];wf=amostra(wfix,qx,qy)
        ox=sum(wb[i]*(T[i][0][0,0]*qx+T[i][0][0,1]*qy+T[i][1][0]) for i in range(4))
        oy=sum(wb[i]*(T[i][0][1,0]*qx+T[i][0][1,1]*qy+T[i][1][1]) for i in range(4))
        return wf*qx+(1-wf)*ox,wf*qy+(1-wf)*oy
    qx=px.copy();qy=py.copy()
    for it in range(12):
        fx,fy=F(qx,qy);qx=(qx-(fx-px)).astype(np.float32);qy=(qy-(fy-py)).astype(np.float32)
    out=amostra(SRC,qx,qy);ma=amostra(MBRACO,qx,qy)[...,None]
    full=np.zeros((H_,W_,4),np.float32);full[y0:y1,x0:x1]=out*(1-ma)
    arm=np.zeros((H_,W_,4),np.float32);arm[y0:y1,x0:x1]=out*ma
    return full,arm
