"""Limpa o recorte das folhas do ciclista branco (28/11, pedido do dono: "o recorte não está legal").
A arte veio com ~4 mil pixels semitransparentes por quadro: pontinhos soltos em volta, halo nas rodas e a perna de
dentro "vazada" (dava para ver o fundo através dela; na Garagem virava uma mancha cor de pele).
Aqui: alfa >= 90 vira sólido, abaixo some; ilhas < 40 px somem; só a beirada de fora fica com 1 px suave.
Depois rode tools/poly/mascaras_npc.py (as máscaras de cor saem da folha limpa).
Rodar da raiz:  python3 tools/poly/limpar_recorte.py"""
import os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CB = os.path.join(RAIZ, 'prototipos/2026-11-26/ciclista branco')
FOLHAS = ['sprite pedalando/pedalando_sheet.webp', 'sprite em pe/em_pe_sheet.webp', 'sprite levantando/levantando_sheet.webp']
LIM, ILHA = 90, 40
def limpa(f):
    al = f[..., 3].astype(float); m = al >= LIM
    lab, k = ndi.label(m); ar = ndi.sum(m, lab, range(1, k + 1))
    for i in range(k):
        if ar[i] < ILHA: m[lab == i + 1] = False
    out = f.copy(); out[..., 3] = np.where(m, 255, 0)
    beira = m & (ndi.uniform_filter(m.astype(float), 3) < 1)
    out[..., 3] = np.where(beira, np.maximum(al, 170), out[..., 3]).clip(0, 255)
    return out
for rel in FOLHAS:
    p = os.path.join(CB, rel); a = np.array(Image.open(p).convert('RGBA'))
    antes = int(((a[..., 3] > 20) & (a[..., 3] < 235)).sum())
    b = limpa(a).astype(np.uint8); Image.fromarray(b).save(p, quality=92, method=6)
    print(rel, 'semitransparentes:', antes, '->', int(((b[..., 3] > 20) & (b[..., 3] < 235)).sum()))
