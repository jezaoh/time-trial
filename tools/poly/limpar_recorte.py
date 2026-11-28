"""Limpa o recorte das folhas do ciclista branco (28/11, pedidos do dono: "o recorte não está legal", "esses cinzas
saíram?", "ficou parecendo varinha mágica do Photoshop, conseguimos profissionalizar?").
A arte (vídeo gerado, fundo cinza ~161) veio com milhares de pixels semitransparentes por quadro, cinza do fundo
grudado no triângulo do quadro e rodas tremidas com halo.
  1. máscara: alfa >= 90; cinza do fundo do vídeo (ilhas grandes no tom ~161 e cinza neutro ligado ao fundo) sai;
     ilhas soltas < 40 px saem.
  2. rodas: o pneu e o aro da arte saem e são REDESENHADOS (círculos com antisserrilhado, centro fixo por folha,
     cores medidas na arte), atrás do ciclista. Na roda de trás, o setor do pedivela/corrente/sapato fica com a arte.
  3. borda: suavizada (desfoque leve + curva), e a cor da beirada vem do pixel sólido mais perto (sem franja cinza).
Rode SEMPRE sobre as folhas originais (git 94a1d59~1; este script as lê de lá). Depois: tools/poly/mascaras_npc.py.
Rodar da raiz:  python3 tools/poly/limpar_recorte.py"""
import os, io, math, subprocess, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CB = 'prototipos/2026-11-26/ciclista branco'
ORIGEM = '94a1d59~1'
#        arquivo                                    quadro W, H   desvio da bike (em pé = −4,5; +31)
FOLHAS = [('sprite pedalando/pedalando_sheet.webp', 320, 292, 0, 0),
          ('sprite em pe/em_pe_sheet.webp', 314, 326, -4.5, 31),
          ('sprite levantando/levantando_sheet.webp', 314, 326, -4.5, 31)]
LIM, ILHA, FUNDO = 90, 40, (146, 176)
PNEU = (17, 16, 26); ARO = (146, 144, 153); ARO_LUZ = (177, 176, 189)
def ajusta_roda(f, cx, cy):   # círculo pelos pixels escuros do pneu
    lum = f[..., :3].mean(2); H, W = lum.shape; yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(xx - cx, yy - cy)
    m = (f[..., 3] > 200) & (lum < 70) & (r > 48) & (r < 64); x = xx[m].astype(float); y = yy[m].astype(float)
    c = np.linalg.lstsq(np.c_[2 * x, 2 * y, np.ones_like(x)], x * x + y * y, rcond=None)[0]
    return c[0], c[1], math.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)
def roda_img(W, H, rodas, SS=4):   # pneu + aro desenhados em 4× e reduzidos (antisserrilhado)
    im = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def disco(cx, cy, r, cor):
        d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=cor)
    for cx, cy, R in rodas:   # de fora para dentro: pneu, luz do aro, aro, miolo vazio
        cx += .5; cy += .5
        disco(cx, cy, R + 2.4, PNEU + (255,)); disco(cx, cy, R - 3.1, ARO_LUZ + (255,)); disco(cx, cy, R - 4, ARO + (255,))
        disco(cx, cy, R - 7.5, (0, 0, 0, 0))
    return np.array(im.resize((W, H), Image.LANCZOS)).astype(float)
def mascara(f):
    rgb = f[..., :3]; al = f[..., 3]; sat = rgb.max(2) - rgb.min(2); lum = rgb.mean(2)
    fundo = al < LIM
    liso = (sat < 9) & (lum > FUNDO[0]) & (lum < FUNDO[1]) & ~fundo
    lab, k = ndi.label(liso); ar = ndi.sum(liso, lab, range(1, k + 1)); fundo |= np.isin(lab, np.nonzero(ar >= 60)[0] + 1)
    cinza = (sat < 13) & (lum > 140) & (lum < 185)
    for _ in range(2):
        lab, k = ndi.label(cinza | fundo); ids = np.unique(lab[fundo]); fundo |= np.isin(lab, ids[ids > 0]) & cinza
    return ~fundo
def limpa(f, rodas):
    f = f.astype(float); rgb = f[..., :3]; sat = rgb.max(2) - rgb.min(2); lum = rgb.mean(2); H, W = lum.shape
    m = mascara(f); yy, xx = np.mgrid[0:H, 0:W]
    for i, (cx, cy, R) in enumerate(rodas):
        r = np.hypot(xx - cx, yy - cy); ang = np.degrees(np.arctan2(yy - cy, xx - cx))
        guarda = (lum > 228) | (sat > 35)                       # tubos/sapato brancos e pele ficam
        if i == 0: guarda |= (ang > -45) & (ang < 65)           # roda de trás: pedivela, corrente e sapato
        m &= ~((r > R - 10) & (r < R + 4.5) & ~guarda)          # pneu e aro da arte saem
        dentro = (r <= R - 10) & m & (sat < 20) & (lum > 100) & (lum < 228)   # halo/pontinhos dentro da roda
        lab, k = ndi.label(dentro); ar = ndi.sum(dentro, lab, range(1, k + 1)); m &= ~np.isin(lab, np.nonzero(ar < 30)[0] + 1)
    lab, k = ndi.label(m); ar = ndi.sum(m, lab, range(1, k + 1)); m &= np.isin(lab, np.nonzero(ar >= ILHA)[0] + 1)
    # cor da beirada = pixel sólido mais perto (tira a franja cinza misturada com o fundo)
    solido = ndi.binary_erosion(m) & (f[..., 3] > 240)
    _, (iy, ix) = ndi.distance_transform_edt(~solido, return_indices=True)
    cor = np.where((m & ~solido)[..., None], rgb[iy, ix], rgb)
    # contorno: nas partes grossas (corpo, roupa) arredonda os degraus (desfoque 1,6 px + limiar 0,5 com 1 px de
    # transição); nas finas (corrente, cabos, raios) só antisserrilha leve, para não sumirem
    st = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
    leve = st((ndi.gaussian_filter(m.astype(float), .75) - .3) / .4)
    forte = st((ndi.gaussian_filter(m.astype(float), 1.6) - .4) / .2)
    grosso = ndi.gaussian_filter(ndi.binary_dilation(ndi.distance_transform_edt(m) >= 3, iterations=4).astype(float), 1)
    a = forte * grosso + leve * (1 - grosso)
    sprite = np.dstack([cor, a * 255])
    fundo_roda = roda_img(W, H, rodas)                          # rodas atrás do ciclista
    A = sprite[..., 3:] / 255; B = fundo_roda[..., 3:] / 255; Ao = A + B * (1 - A)
    C = (sprite[..., :3] * A + fundo_roda[..., :3] * B * (1 - A)) / np.maximum(Ao, 1e-6)
    return np.dstack([C, Ao * 255]).clip(0, 255).astype(np.uint8)
for rel, FW, FH, ox, oy in FOLHAS:
    git = subprocess.run(['git', 'show', f'{ORIGEM}:{CB}/{rel}'], cwd=RAIZ, capture_output=True, check=True).stdout
    a = np.array(Image.open(io.BytesIO(git)).convert('RGBA')); n = a.shape[1] // FW
    fits = np.array([[ajusta_roda(a[:, q * FW:(q + 1) * FW].astype(float), 72 + ox, 228 + oy),
                      ajusta_roda(a[:, q * FW:(q + 1) * FW].astype(float), 252 + ox, 228 + oy)] for q in range(n)])
    rodas = [tuple(np.median(fits[:, j], 0)) for j in range(2)]
    out = np.concatenate([limpa(a[:, q * FW:(q + 1) * FW], rodas) for q in range(n)], 1)
    Image.fromarray(out).save(os.path.join(RAIZ, CB, rel), quality=92, method=6)
    print(rel, 'rodas', [tuple(round(v, 1) for v in r) for r in rodas])
