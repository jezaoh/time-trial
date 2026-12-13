# camada de fundo: imagem A sem as duas pernas, buracos preenchidos (B, tubos, coroa)
import numpy as np, cv2
from PIL import Image
A=np.array(Image.open('a.webp').convert('RGB')).astype(np.float32)
B=np.array(Image.open('b.webp').convert('RGB')).astype(np.float32)
H_,W_=A.shape[:2]
def poly(pts):
    m=np.zeros((H_,W_),np.uint8);cv2.fillPoly(m,[np.round(np.array(pts)*4).astype(np.int32)],1,cv2.LINE_8,shift=2);return m.astype(bool)
LEG=[(605,420),(617,405),(690,400),(767,450),(812,478),(817,480),(832,492),(840,510),(850,522),(860,540),(857,565),(844,597),(822,632),(809,671),(799,697),(786,702),(782,701),(776,724),(770,750),(772,777),(800,800),(825,810),(830,820),(815,831),(750,801),(717,788),(717,760),(731,756),(749,689),(757,665),(765,630),(775,605),(790,582),(802,560),(817,552),(762,530),(680,500),(633,470),(613,437)]
FAR=[(680,500),(762,530),(817,552),(802,560),(790,582),(775,605),(765,630),(757,665),(749,689),(742,706),(700,714),(660,672),(652,645),(660,630),(690,600),(700,560)]
C=np.array([727.,790.]);L=75.
if __name__=='__main__':
    hole=poly(LEG)|poly(FAR)
    hole=cv2.dilate(hole.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    out=A.copy();ok=~hole
    # 1) B onde B não tem perna
    hsv=cv2.cvtColor(B.astype(np.uint8),cv2.COLOR_RGB2HSV)
    pele=(hsv[...,0]>=3)&(hsv[...,0]<=22)&(hsv[...,1]>70)&(hsv[...,2]>90)
    pele=cv2.dilate(pele.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
    BLEG=[(733,690),(770,690),(782,701),(776,724),(770,750),(772,777),(800,800),(825,810),(832,822),(815,832),(812,842),(765,842),(750,802),(715,788),(715,758),(731,750)]
    BFAR=[(700,575),(735,585),(740,705),(700,716),(658,674),(650,640),(670,600)]
    bmask=pele|poly(BLEG)|poly(BFAR)
    yy,xx=np.mgrid[:H_,:W_]
    usaB=hole&~bmask&(yy>466)
    out[usaB]=B[usaB];ok|=usaB
    np.save('ok.npy',ok);Image.fromarray(out.clip(0,255).astype(np.uint8)).save('fundo1.png')
    vis=out.copy();vis[~ok]=[255,0,255];Image.fromarray(vis.astype(np.uint8)).crop((560,380,900,860)).save('fundo1_vis.png')
