# -*- coding: utf-8 -*-
"""Bordas das camadas do fundo do poly (02-05): tira o halo claro e a escadinha.

28/11/2026 (dono: "a paisagem de fundo parece mal recortada nas bordas").
- Halo: a faixa de ~2 px da borda trazia cor clara do recorte do magenta -> a cor da borda
  passa a ser a do pixel de dentro mais perto (a arte é low poly, cor chapada).
- Escadinha: o alfa é refeito a partir da silhueta (alfa >= 128), suavizado (gaussiana) e
  reapertado -> borda antisserrilhada de ~1,5 px. Na horizontal o filtro dá a volta (a camada
  é repetida lado a lado, então a emenda continua sem corte).

Rode SEMPRE sobre as camadas originais (commit f21e5d6), não sobre o resultado:
  git show f21e5d6:"prototipos/2026-11-26/cenario-parallax/02-montanhas-distantes.png" > ...
Uso: python3 tools/poly/limpar_cenario.py <entrada.png> <saida.png> [sigma]
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ent, sai = sys.argv[1], sys.argv[2]
SIG = float(sys.argv[3]) if len(sys.argv) > 3 else 1.1
a = np.array(Image.open(ent).convert('RGBA')).astype(np.float32)
A = a[..., 3]
m = A >= 128                                    # silhueta

# cor: tudo a menos de 2,5 px do transparente pega a cor do pixel de dentro mais perto
dent = nd.distance_transform_edt(m)
nucleo = dent >= 2.5
_, (iy, ix) = nd.distance_transform_edt(~nucleo, return_indices=True)
rgb = a[..., :3].copy()
troca = ~nucleo
rgb[troca] = a[..., :3][iy[troca], ix[troca]]

# alfa: silhueta suavizada e reapertada (borda de ~1,5 px), dando a volta na horizontal
s = nd.gaussian_filter(m.astype(np.float32), SIG, mode=('nearest', 'wrap'))
al = np.clip((s - .5) * 1.7 + .5, 0, 1)
out = np.dstack([rgb, al * 255]).round().clip(0, 255).astype(np.uint8)
Image.fromarray(out, 'RGBA').save(sai, optimize=True)
print(sai, 'ok')
