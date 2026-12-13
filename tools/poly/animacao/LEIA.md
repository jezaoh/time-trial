# Ciclista animado a partir da arte (13/12/2026)

Prova de conceito: anima a imagem low poly do dono (fonte/a.webp, sentado) sem desenhar ciclista novo.
Rodar de dentro de uma pasta com a.webp e b.webp (as scripts leem do diretório atual):

    python3 fundo2.py   # fundo: tira as duas pernas e reconstrói o que estava atrás (selim/garrafa da b.webp, tubos por varredura, coroa por rotação)
    python3 anim.py     # 24 quadros por volta em q/ (e q/lado_*.png com a imagem original ao lado)

- rig.py: esqueleto da perna (quadril 640,440 · joelho 835,545 · tornozelo 752,768 · pedal 788,833 · movimento central 727,790,
  pedivela 75 px ≈ 172,5 mm), cinemática inversa, tornozelo ±9° (ankling), músculos (quadríceps e panturrilha estufam na fase de força),
  deformação por pele (linear blend skinning) com inversão iterativa.
- Perna de trás = a mesma perna, meia volta defasada, escurecida, atrás do quadro.
- anim.py: tronco balança ±0,7° e desce ~1 px a cada pisada; mãos presas no guidão.
Dependências: numpy, opencv-python-headless, pillow.
