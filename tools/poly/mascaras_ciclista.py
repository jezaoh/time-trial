# -*- coding: utf-8 -*-
"""13/12/2026 (dono: "recorte de varinha mágica"): refaz as máscaras de cor (quadro e roupa) do ciclista branco
e limpa a franja clara do recorte do sprite (perna, joelho, braço).

Por que: as máscaras antigas tinham buracos (tubo de cima e de baixo ficavam brancos), vazavam na pedivela/sapato
e tinham borda dura. O sprite tinha uma franja clara (sobra do fundo do vídeo) em volta da pele.

Como:
- QUADRO (folha pedalando): a bike fica parada nos 17 quadros → um MOLDE dos tubos (linhas ajustadas aos pixels
  que a máscara antiga acertava em vários quadros, prolongadas pelos buracos), desenhado com antisserrilhado.
  Em cada quadro: molde × "quanto o pixel é branco" (borda suave) − bolhas brancas grossas perto da pedivela
  e da caramanhola (sapato e garrafa não são tubo).
- Folhas em pé / levantando (a bike balança): máscara antiga só onde o pixel é branco, suavizada, sem bolhas.
- ROUPA: máscara antiga alargada 2 px, só onde é branco, suave, sem o quadro.
- FRANJA: pixel da borda claro e sem cor, colado em pele/escuro → ganha a cor de dentro.

Uso: python3 tools/poly/mascaras_ciclista.py  (lê os originais de _antes_2026-12-13 e grava por cima dos atuais)
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

BASE = os.path.join(os.path.dirname(__file__), '..', '..', 'prototipos', '2026-11-26', 'ciclista branco')
ORIG = '_antes_2026-12-13'

def carrega(pasta, nome):
    return np.array(Image.open(os.path.join(BASE, pasta, ORIG, nome)).convert('RGBA')).astype(np.float32)

def grava(pasta, nome, rgba, q=92):
    Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(BASE, pasta, nome), 'WEBP', quality=q, method=6, exact=True)

def branco_suave(f):
    """0..1: quanto o pixel é 'tinta branca' (claro e sem cor). Borda suave = antisserrilhado de graça."""
    rgb = f[..., :3]; mx = rgb.max(-1); mn = rgb.min(-1); a = f[..., 3] / 255
    claro = np.clip((mx - 95) / 35, 0, 1)
    cinza = np.clip((44 - (mx - mn)) / 14, 0, 1)
    return claro * cinza * a

def bolhas(b, raio):
    """Regiões brancas GROSSAS (sapato, garrafa, roupa): abertura morfológica com disco."""
    y, x = np.ogrid[-raio:raio + 1, -raio:raio + 1]
    disco = (x * x + y * y) <= raio * raio
    ab = nd.binary_opening(b > .5, structure=disco)
    return nd.binary_dilation(ab, iterations=1)

def limpa_franja(f):
    """Franja clara na borda colada em pele/escuro → cor do pixel de dentro mais perto."""
    a = f[..., 3]
    dentro = nd.binary_erosion(a > 200, iterations=3)
    _, (iy, ix) = nd.distance_transform_edt(~dentro, return_indices=True)
    ref = f[iy, ix, :3]
    rgb = f[..., :3]
    mx = rgb.max(-1); mn = rgb.min(-1); sat = (mx - mn) / np.maximum(mx, 1)
    rmx = ref.max(-1); rmn = ref.min(-1); rsat = (rmx - rmn) / np.maximum(rmx, 1)
    lum = rgb.mean(-1); rlum = ref.mean(-1)
    borda = (a > 0) & ~dentro & (nd.distance_transform_edt(a > 128) <= 2)
    perto = nd.distance_transform_edt(~dentro) <= 4
    franja = borda & perto & (sat < .22) & (rsat > .3) & (lum > rlum + 18) & (lum < 215)
    g = f.copy()
    g[franja, :3] = ref[franja]
    return g, int(franja.sum())

# --------------------------------------------------------------------------------------------
# molde dos tubos (folha pedalando, quadro de 320×292). Pontas aproximadas, lidas da soma das máscaras antigas;
# a reta é ajustada aos pixels e prolongada até as pontas.
TUBOS = [  # (x0,y0,x1,y1, meia-largura mínima)
    (124, 157, 223, 148, 2.6),   # tubo de cima
    (124, 157, 73, 226, 1.8),    # tirante (seat stay)
    (73, 226, 130, 238, 2.2),    # chainstay de fora
    (86, 223, 118, 224, 1.2),    # chainstay de dentro
    (222, 163, 133, 234, 3.2),   # tubo de baixo
    (125, 160, 134, 232, 2.6),   # tubo do selim
    (223, 146, 255, 227, 2.4),   # caixa de direção + garfo
    (193, 155, 216, 155, 2.2),   # face de baixo do tubo de cima (cinza)
]

RODAS_X, RODA_Y, RODA_R = (73.3, 250.9), 228, 50   # centros das rodas no quadro (os mesmos do jogo)
GARRAFA = (163, 170, 199, 207)   # x0,y0,x1,y1 da caramanhola no quadro

def molde_tubos(Q, S, N, W, H):
    soma = np.zeros((H, W))
    for i in range(N):
        f = S[:, i * W:(i + 1) * W]
        soma += (Q[:, i * W:(i + 1) * W] > 80) * (branco_suave(f) > .5)
    certo = soma >= 3
    yy, xx = np.nonzero(certo)
    SS = 4
    img = Image.new('L', (W * SS, H * SS), 0); d = ImageDraw.Draw(img)
    for (x0, y0, x1, y1, mw) in TUBOS:
        p0 = np.array([x0, y0], float); p1 = np.array([x1, y1], float); v = p1 - p0; L = np.linalg.norm(v); u = v / L; nrm = np.array([-u[1], u[0]])
        P = np.stack([xx, yy], 1).astype(float) - p0
        t = P @ u; s = P @ nrm
        sel = (t > -4) & (t < L + 4) & (np.abs(s) < 7)
        if sel.sum() > 20:
            # reta ajustada: desvio s como função de t (o tubo pode estar 1–2 px fora da ponta lida)
            A = np.stack([t[sel], np.ones(sel.sum())], 1)
            k, c = np.linalg.lstsq(A, s[sel], rcond=None)[0]
            res = s[sel] - (k * t[sel] + c)
            larg = max(mw, np.percentile(np.abs(res), 92) + .6)
        else:
            k, c, larg = 0, 0, mw
        q0 = p0 + nrm * c; q1 = p0 + u * L + nrm * (k * L + c)
        d.line([tuple(q0 * SS), tuple(q1 * SS)], fill=255, width=int(round(2 * larg * SS)))
        for q in (q0, q1):
            r = larg * SS; d.ellipse([q[0] * SS - r, q[1] * SS - r, q[0] * SS + r, q[1] * SS + r], fill=255)
    m = np.clip(np.array(img.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255 * 1.15, 0, 1)
    # + o que é branco/cinza e fica PARADO em quase todos os quadros, colado nos tubos (face de baixo do tubo de cima,
    #   junção da caixa de direção, coroa do garfo). A caramanhola também é parada: fica de fora pela caixa dela.
    fixo = np.zeros((H, W))
    for i in range(N):
        fixo += branco_suave(S[:, i * W:(i + 1) * W]) > .5
    fixo = (fixo >= N // 2 + 1) & (nd.distance_transform_edt(m < .5) <= 7)
    yy2, xx2 = np.mgrid[0:H, 0:W]
    for cx in RODAS_X:   # aro das rodas (também é cinza e parado): fora
        d = np.hypot(xx2 - cx, yy2 - RODA_Y); fixo &= ~((d > RODA_R - 11) & (d < RODA_R + 4))
    fixo[GARRAFA[1]:GARRAFA[3], GARRAFA[0]:GARRAFA[2]] = False
    return np.maximum(m, nd.gaussian_filter(fixo.astype(np.float32), .5) * 1.2).clip(0, 1)

def faz(pasta, folha, n, w, h, com_molde):
    S = carrega(pasta, folha)
    Q = carrega(pasta, 'm_quadro.webp')[..., 3]
    R = carrega(pasta, 'm_roupa.webp')[..., 3]
    Hh, Ww = S.shape[:2]
    if com_molde:
        molde = molde_tubos(Q, S, n, w, h)
    novoS = S.copy(); mq = np.zeros((Hh, Ww)); mr = np.zeros((Hh, Ww)); fr_tot = 0
    # cor de sempre de cada pixel (mediana dos quadros): o tubo é parado; sapato/meia passando na frente destoa
    LUM = np.stack([S[:, i * w:(i + 1) * w, :3].mean(-1) for i in range(n)])
    BR = np.stack([branco_suave(S[:, i * w:(i + 1) * w]) > .5 for i in range(n)])
    import warnings; warnings.simplefilter('ignore')
    LMED = np.nanmedian(np.where(BR, LUM, np.nan), 0); LMED[BR.sum(0) < 5] = 0   # só nos quadros em que o pixel aparece branco
    for i in range(n):
        sl = slice(i * w, (i + 1) * w)
        f, nf = limpa_franja(S[:, sl]); fr_tot += nf; novoS[:, sl] = f
        b = branco_suave(f); duro = b > .5
        Rf = R[:, sl] > 128; Qf = Q[:, sl] > 128
        tubo = (molde > .35) if com_molde else nd.binary_dilation(Qf, iterations=1)
        ZONA_SAPATO = np.zeros((h, w), bool); ZONA_SAPATO[int(h * .58):, :int(w * .66)] = True
        # manchas brancas fora dos tubos: roupa (bermuda/camisa, a máscara antiga cobre boa parte) ou outra coisa (meia, sapato, garrafa, capacete)
        lab, n_ = nd.label(duro & ~tubo)
        roupa = np.zeros((h, w), bool); outra = np.zeros((h, w), bool)
        if n_:
            tam = nd.sum(np.ones_like(lab), lab, index=np.arange(1, n_ + 1)); sob = nd.sum(Rf, lab, index=np.arange(1, n_ + 1))
            eh_r = (sob >= np.maximum(.3 * tam, 12)); eh_o = ~eh_r & (tam >= 15)
            roupa = eh_r[lab - 1] & (lab > 0); outra = eh_o[lab - 1] & (lab > 0)
            outra &= ZONA_SAPATO   # sapato/meia/garrafa só andam embaixo, perto da pedivela
        # nos tubos: onde uma bolha grossa (sapato/meia/garrafa) passa NA FRENTE do tubo, não pinta
        gross = bolhas(b, 5)
        perto = nd.distance_transform_edt(~outra) <= 5 if outra.any() else np.zeros((h, w), bool)
        fora = nd.binary_dilation(gross & perto & tubo, iterations=1) & ~nd.binary_dilation(roupa, iterations=1)
        perto8 = nd.distance_transform_edt(~outra) <= 8 if outra.any() else np.zeros((h, w), bool)
        if com_molde: fora |= tubo & (np.abs(LUM[i] - LMED) > 26) & (LMED > 135) & ZONA_SAPATO & nd.binary_erosion(tubo, iterations=1)
        if com_molde:
            q = molde * b
        else:
            q = nd.grey_dilation(Q[:, sl], size=(3, 3)) / 255 * b
        q[fora] = 0
        q = nd.gaussian_filter(q, .45)
        r = nd.binary_dilation(roupa, iterations=1) * b * (1 - np.clip(q * 2, 0, 1))
        r = nd.gaussian_filter(r, .45)
        mq[:, sl] = q; mr[:, sl] = r
    def rgba(m):
        o = np.zeros((Hh, Ww, 4), np.float32); o[..., :3] = 255; o[..., 3] = np.clip(m, 0, 1) * 255; return o
    grava(pasta, folha, novoS, q=95)
    grava(pasta, 'm_quadro.webp', rgba(mq))
    grava(pasta, 'm_roupa.webp', rgba(mr))
    print(pasta, 'ok · franja corrigida em', fr_tot, 'px')

if __name__ == '__main__':
    faz('sprite pedalando', 'pedalando_sheet.webp', 17, 320, 292, True)
    faz('sprite em pe', 'em_pe_sheet.webp', 18, 314, 326, False)   # a bike balança: sem molde, só limpa a máscara antiga
    faz('sprite levantando', 'levantando_sheet.webp', 12, 314, 326, False)
