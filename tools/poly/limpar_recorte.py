"""Limpa o recorte das folhas do ciclista branco (28/11, pedido do dono: "o recorte não está legal").
A arte veio com ~4 mil pixels semitransparentes por quadro: pontinhos soltos em volta, halo nas rodas e a perna de
dentro "vazada" (dava para ver o fundo através dela; na Garagem virava uma mancha cor de pele).
Aqui: alfa >= 90 vira sólido, abaixo some; o cinza do fundo do vídeo que grudou (triângulo do quadro, entre as pernas)
some; ilhas < 40 px somem; só a beirada de fora fica com 1 px suave. Rodar SEMPRE sobre as folhas originais (git 94a1d59~1).
Depois rode tools/poly/mascaras_npc.py (as máscaras de cor saem da folha limpa).
Rodar da raiz:  python3 tools/poly/limpar_recorte.py"""
import os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CB = os.path.join(RAIZ, 'prototipos/2026-11-26/ciclista branco')
FOLHAS = ['sprite pedalando/pedalando_sheet.webp', 'sprite em pe/em_pe_sheet.webp', 'sprite levantando/levantando_sheet.webp']
LIM, ILHA = 90, 40
FUNDO = (146, 176)   # tom do cinza do vídeo (~161): ilhas grandes nesse tom são fundo, mesmo cercadas pelo quadro
def limpa(f, L0=140, L1=185, SAT=13, AREA=60):
    f = f.astype(int); rgb = f[..., :3]; al = f[..., 3]; sat = rgb.max(2) - rgb.min(2); lum = rgb.mean(2)
    fundo = al < LIM
    liso = (sat < 9) & (lum > FUNDO[0]) & (lum < FUNDO[1]) & ~fundo
    lab, k = ndi.label(liso); ar = ndi.sum(liso, lab, range(1, k + 1))
    fundo |= np.isin(lab, np.nonzero(ar >= AREA)[0] + 1)
    # 28/11 (dono: "esses cinzas saíram?"): cinza neutro ligado ao fundo também é fundo que grudou
    cinza = (sat < SAT) & (lum > L0) & (lum < L1)
    for _ in range(2):
        lab, k = ndi.label(cinza | fundo); ids = np.unique(lab[fundo]); ids = ids[ids > 0]
        fundo |= np.isin(lab, ids) & cinza
    m = ~fundo
    lab, k = ndi.label(m); ar = ndi.sum(m, lab, range(1, k + 1)); m &= np.isin(lab, np.nonzero(ar >= ILHA)[0] + 1)
    out = f.copy(); out[..., 3] = np.where(m, 255, 0)
    beira = m & (ndi.uniform_filter(m.astype(float), 3) < 1)
    out[..., 3] = np.where(beira, np.maximum(al, 170), out[..., 3]).clip(0, 255)
    return out
for rel in FOLHAS:
    p = os.path.join(CB, rel); a = np.array(Image.open(p).convert('RGBA'))
    antes = int(((a[..., 3] > 20) & (a[..., 3] < 235)).sum())
    b = limpa(a).astype(np.uint8); Image.fromarray(b).save(p, quality=92, method=6)
    print(rel, 'semitransparentes:', antes, '->', int(((b[..., 3] > 20) & (b[..., 3] < 235)).sum()))
