import numpy as np, cv2, math
from PIL import Image
from fundo import A, poly, LEG, H_, W_
C=np.array([727.,790.]);LC=75.
H=np.array([640.,440.]);K=np.array([835.,545.]);AN=np.array([752.,768.]);PD=np.array([788.,833.])
Lt=np.linalg.norm(K-H);Ls=np.linalg.norm(AN-K);Lf=np.linalg.norm(PD-AN)
th0=math.atan2(*(PD-C)[::-1]);af0=math.atan2(*(PD-AN)[::-1])
yy,xx=np.mgrid[:H_,:W_].astype(np.float32)
STRIP=[(598,366),(772,366),(772,446),(690,398),(617,403),(600,420)]
hsvA=cv2.cvtColor(A.astype(np.uint8),cv2.COLOR_RGB2HSV)
peleA=(hsvA[...,0]>=3)&(hsvA[...,0]<=22)&(hsvA[...,1]>45)&(hsvA[...,2]>50)
_u=np.array([905-640,553.3-583.0]);_u/=np.linalg.norm(_u);_o=-(xx-640)*_u[1]+(yy-583.0)*_u[0]
# zona da pele (entre a barra do short e o topo da meia): só conta o que é pele laranja (sem lascas de tubo)
ZPELE=[(763,537),(810,482),(817,480),(832,492),(840,510),(850,522),(860,540),(857,565),(844,597),(822,632),(809,671),(799,697),(786,702),(749,689),(757,665),(765,630),(775,605),(790,582),(802,560),(817,552)]
zp=poly(ZPELE)
peleD=cv2.dilate(peleA.astype(np.uint8),np.ones((3,3),np.uint8))
peleD=cv2.morphologyEx(peleD,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype(bool)
_m={(782,701):(780,701),(776,724):(774,724),(770,750):(768,750)}
LEG_S=[_m.get(p,p) for p in LEG]
msrc=((poly(LEG_S)&~(zp&~peleD))|poly(STRIP)).astype(np.float32)
msrc=cv2.GaussianBlur(cv2.dilate(msrc,np.ones((3,3))),(3,3),0)
alpha=np.clip((A.max(2)-5)/22,0,1)*msrc
_viz=(zp&~peleA).astype(np.uint8)
_d,_lab=cv2.distanceTransformWithLabels((~peleA).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
_ys,_xs=np.nonzero(peleA);_cor=np.zeros((_lab.max()+1,3),np.float32);_cor[_lab[_ys,_xs]]=A[_ys,_xs]
A_L=A.copy();_m=_viz.astype(bool)&(_d<6);A_L[_m]=_cor[_lab[_m]]
RGBA=np.dstack([A_L*alpha[...,None],alpha]).astype(np.float32)   # pré-multiplicado
def dseg(P0,P1):
    d=P1-P0;t=np.clip(((xx-P0[0])*d[0]+(yy-P0[1])*d[1])/(d@d),0,1)
    return np.hypot(xx-P0[0]-t*d[0],yy-P0[1]-t*d[1]),t
dT,tT=dseg(H,K);dS,tS=dseg(K,AN);dF,_=dseg(AN,PD)
WBRAW=None
raw=np.stack([1/(d+3)**4 for d in (dT,dS,dF)]);WB=raw/raw.sum(0)
seam=poly(STRIP)&~poly(LEG)
dist=cv2.distanceTransform((~seam).astype(np.uint8),cv2.DIST_L2,5)
wbody=np.clip(1-dist/48,0,1).astype(np.float32)
quad=np.clip(1-np.hypot(xx-H[0],yy-H[1])/42,0,1)*poly(LEG)
wbody=np.maximum(wbody,cv2.GaussianBlur(quad.astype(np.float32),(0,0),3))
# músculos (em coordenadas da imagem parada): centro, direção para fora, sigma ao longo/através
def musc(P0,P1,frac,lado,off,sa,sc):
    d=(P1-P0)/np.linalg.norm(P1-P0);n=np.array([-d[1],d[0]])*lado;c=P0+(P1-P0)*frac+n*off
    al=(xx-c[0])*d[0]+(yy-c[1])*d[1];ac=(xx-c[0])*n[0]+(yy-c[1])*n[1]
    g=np.exp(-(al/sa)**2-(ac/sc)**2)*msrc
    return g,n
gQ,nQ=musc(H,K,.62,-1,14,45,26)     # quadríceps (frente/cima da coxa)
gP,nP=musc(K,AN,.30,-1,-14,40,18)   # panturrilha (atrás da canela)
def rot(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s],[s,c]])
def bone(P0,P1,Q0,Q1):   # rotação + estica só no comprimento do osso
    a=math.atan2(*(Q1-Q0)[::-1])-math.atan2(*(P1-P0)[::-1]);R=rot(a)
    k=np.linalg.norm(Q1-Q0)/np.linalg.norm(P1-P0);u=(P1-P0)/np.linalg.norm(P1-P0)
    M=R@(np.eye(2)+(k-1)*np.outer(u,u));return M,Q0-M@P0
ESTICA=.08;D0=np.linalg.norm(AN-H)
def ik(th,dh=np.zeros(2)):
    Hh=H+dh;P=C+LC*np.array([math.cos(th),math.sin(th)])
    af=af0+math.radians(9)*math.sin(th-th0)          # tornozelo: ponta desce atrás/embaixo, calcanhar cai na frente
    An=P-Lf*np.array([math.cos(af),math.sin(af)])
    d=An-Hh;D=np.linalg.norm(d)
    k=1+ESTICA*np.clip((D-D0)/45,0,1);lt,ls=Lt*k,Ls*k;D=min(D,lt+ls-1e-3)
    a=(lt**2-ls**2+D**2)/(2*D);h=math.sqrt(max(lt**2-a**2,0));u=d/np.linalg.norm(d);perp=np.array([u[1],-u[0]])
    Kn=Hh+u*a+perp*h
    if (Kn-Hh)@np.array([1,-.3])<(Hh+u*a-perp*h-Hh)@np.array([1,-.3]):Kn=Hh+u*a-perp*h
    return Hh,Kn,An,P
def F(qx,qy,T,wb3,wbd,mq,mp,muscq,muscp,dh):
    ox=np.zeros_like(qx);oy=np.zeros_like(qy)
    for i,(R,t) in enumerate(T):
        ox+=wb3[i]*(R[0,0]*qx+R[0,1]*qy+t[0]);oy+=wb3[i]*(R[1,0]*qx+R[1,1]*qy+t[1])
    bx=qx+dh[0];by=qy+dh[1]
    ox=wbd*bx+(1-wbd)*ox;oy=wbd*by+(1-wbd)*oy
    ox+=muscq*mq*nQ[0]+muscp*mp*nP[0];oy+=muscq*mq*nQ[1]+muscp*mp*nP[1]   # (aprox.: normal do repouso)
    return ox,oy
def amostra(m,qx,qy):return cv2.remap(m,qx,qy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
ROI=(540,340,960,900)
RGBA_TRAS=RGBA*(1-(poly(STRIP)&~poly(LEG)).astype(np.float32))[...,None]
def perna(th,dh=np.zeros(2),forca=1.,tras=False):
    SRC=RGBA_TRAS if tras else RGBA
    Hh,Kn,An,P=ik(th,dh)
    T=[bone(H,K,Hh,Kn),bone(K,AN,Kn,An),bone(AN,PD,An,P)]
    x0,y0,x1,y1=ROI;px=xx[y0:y1,x0:x1];py=yy[y0:y1,x0:x1]
    muscq=forca*2.6*max(0,math.cos(th-math.radians(5)))**1.5
    muscp=forca*2.2*max(0,math.cos(th-math.radians(45)))**1.5
    best=None
    for (R,t) in T+[(np.eye(2),dh)]:
        Ri=np.linalg.inv(R);qx=(Ri[0,0]*(px-t[0])+Ri[0,1]*(py-t[1])).astype(np.float32);qy=(Ri[1,0]*(px-t[0])+Ri[1,1]*(py-t[1])).astype(np.float32)
        for it in range(14):
            wb3=np.stack([amostra(WB[i],qx,qy) for i in range(3)]);wbd=amostra(wbody,qx,qy)
            fx,fy=F(qx,qy,T,wb3,wbd,amostra(gQ,qx,qy),amostra(gP,qx,qy),muscq,muscp,dh)
            ex=fx-px;ey=fy-py;qx=(qx-ex).astype(np.float32);qy=(qy-ey).astype(np.float32)
        res=np.hypot(ex,ey);al=amostra(np.ascontiguousarray(SRC[...,3]),qx,qy)
        sc=np.where(res<.6,al,np.where(res<3,al*.5,0))
        if best is None:best=(sc,qx,qy)
        else:
            m=sc>best[0];best=(np.where(m,sc,best[0]),np.where(m,qx,best[1]),np.where(m,qy,best[2]))
    sc,qx,qy=best
    out=amostra(SRC,qx,qy);out[sc<=0]=0
    full=np.zeros((H_,W_,4),np.float32);full[y0:y1,x0:x1]=out
    return full,(Hh,Kn,An,P)
if __name__=='__main__':
    for th in [th0, th0+math.pi/2, th0+math.pi, th0+1.5*math.pi]:
        f,j=perna(th);print(math.degrees(th)%360,[tuple(np.round(v)) for v in j])
