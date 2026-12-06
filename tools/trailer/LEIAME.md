# Trailer (gravado do próprio jogo poly)

Rodar de dentro de uma pasta de trabalho (os quadros vão para `q/<cena>/`):

```bash
cd /home/user/time-trial && python3 -m http.server 8765 &      # o gravador abre o poly por aqui
cd <pasta de trabalho>; cp /home/user/time-trial/tools/trailer/* .
S=/home/user/time-trial/prototipos/2026-11-26/sons
ffmpeg -i $S/menu.mp3 -ac 2 -ar 44100 menu.wav
for f in macaco bonus; do ffmpeg -i $S/$f.mp3 -ac 2 -ar 44100 sfx_$f.wav; done
for c in abertura pelotao muro caminhao descida sprint; do DPR=1.5 node grava.js $c; done
python3 monta.py && python3 som.py
ffmpeg -i video.mp4 -i trilha.wav -c:v copy -c:a aac -b:a 192k -shortest trailer_15s.mp4
```

- `cenas.js`: monta cada cena dentro da página (terreno, rivais "bonecos", caminhão, linha FINISH). Não altera o jogo.
- `roteiro.js`: velocidade do tempo (câmera lenta) e zoom do jogo por quadro.
- `monta.py`: cortes na batida (125 bpm), zoom da edição seguindo o ciclista, letreiros, flash, tremor, tela final.
- `som.py`: música do menu + efeitos sintetizados (boom, whoosh, subida, coração, tape stop) e sons do jogo.
