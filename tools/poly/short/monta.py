#!/usr/bin/env python3
"""Monta o Short 9:16 (1080x1920, 30 fps) a partir dos quadros 1920x1080 do jogo.
Cenas em CENAS (tempo de saída em segundos). Uso: python3 monta.py saida.mp4 [--previa N]"""
import sys, subprocess, math, json
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

FPS = 30
W, H = 1080, 1920
SRC = 'rach/f{:05d}.jpg'
GAME = '/home/user/time-trial/prototipos/2026-11-26'
F_BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'
F_BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBoldItalic.otf'
F_MED = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
AMA = (245, 197, 24)
BR = (255, 255, 255)
ESC = (22, 32, 46)

CENAS = json.load(open('cenas.json'))
LOGO = Image.open(f'{GAME}/elementos/logo.webp').convert('RGBA')
_fc = {}
def fonte(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]

_cache = {}
def quadro(i):
    i = max(0, min(i, ULT))
    if i not in _cache:
        if len(_cache) > 40: _cache.clear()
        _cache[i] = Image.open(SRC.format(i)).convert('RGB')
    return _cache[i]

def fundo(img):
    # o próprio jogo, ampliado para cobrir a tela, borrado e escurecido
    s = img.resize((192, 108), Image.BILINEAR)
    s = s.crop((96 - 30, 0, 96 + 31, 108)).resize((122, 216), Image.BILINEAR)
    s = s.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)
    return ImageEnhance.Brightness(s).enhance(0.45)

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def recorte(img, r0, r1, k, larg):
    # r = [cx, cy, w] com altura pela proporção da cena; interpola de r0 para r1
    cx = r0[0] + (r1[0] - r0[0]) * k; cy = r0[1] + (r1[1] - r0[1]) * k; w = r0[2] + (r1[2] - r0[2]) * k
    return cx, cy, w

def painel(img, cx, cy, w, prop, larg):
    h = w / prop
    x0 = max(0, min(1920 - w, cx - w / 2)); y0 = max(0, min(1080 - h, cy - h / 2))
    p = img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((larg, int(larg / prop)), Image.LANCZOS)
    return p

def cola(base, p, y, raio=0, borda=0):
    x = (W - p.width) // 2
    if borda:
        d = ImageDraw.Draw(base)
        d.rounded_rectangle((x - borda, y - borda, x + p.width + borda - 1, y + p.height + borda - 1), raio + borda, fill=BR)
    m = Image.new('L', p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, p.width - 1, p.height - 1), raio, fill=255)
    base.paste(p, (x, y), m)

def texto(base, s, y, tam, cor=BR, fonte_p=F_BLACK, a=1.0, sc=1.0, sombra=True, x=None):
    if a <= 0: return
    f = fonte(fonte_p, max(8, int(tam * sc)))
    camada = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(camada)
    bb = d.textbbox((0, 0), s, font=f); tw = bb[2] - bb[0]
    xx = (W - tw) / 2 - bb[0] if x is None else x
    yy = y - (bb[3] - bb[1]) / 2 - bb[1]
    if sombra:
        sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xx + 6, yy + 8), s, font=f, fill=(0, 0, 0, int(150 * a)))
        sh = sh.filter(ImageFilter.GaussianBlur(7)); base.alpha_composite(sh)
    d.text((xx, yy), s, font=f, fill=cor + (int(255 * a),))
    base.alpha_composite(camada)

def faixa(base, s, y, tam, a=1.0, sc=1.0, cor_fundo=AMA, cor_txt=ESC):
    # etiqueta com fundo (pílula inclinada)
    if a <= 0: return
    f = fonte(F_BLACK, int(tam * sc)); d0 = ImageDraw.Draw(base)
    bb = d0.textbbox((0, 0), s, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + 56, th + 40
    c = Image.new('RGBA', (pw + 40, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.polygon([(20 + 10, 0), (pw + 40 - 10, 0), (pw + 20 - 10, ph), (10, ph)], fill=cor_fundo + (int(255 * a),))
    d.text(((pw + 40 - tw) / 2 - bb[0], (ph - th) / 2 - bb[1]), s, font=f, fill=cor_txt + (int(255 * a),))
    base.alpha_composite(c, (int((W - c.width) / 2), int(y - ph / 2)))

def entra(t, t0, dur=.35):
    k = ease((t - t0) / dur); return k, 1.18 - .18 * k

def render(t):
    for c in CENAS:
        if c['t0'] <= t < c['t1']: break
    else:
        c = CENAS[-1]
    lt = t - c['t0']; dur = c['t1'] - c['t0']; k = lt / dur
    fi = int(c.get('f0', 0) + lt * FPS * c.get('vel', 1))
    tipo = c['tipo']
    if tipo == 'fim':
        img = quadro(fi)
        base = fundo(img).convert('RGBA')
        base = Image.alpha_composite(base, Image.new('RGBA', (W, H), (10, 16, 26, 110)))
        p = painel(img, 960, 540, 1920, 16 / 9, 1000); cola(base, p, 760, 28)
        a, sc = entra(lt, 0.1)
        lw = int(960 * sc); lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
        lg2 = Image.new('RGBA', base.size, (0, 0, 0, 0)); lg2.alpha_composite(lg, ((W - lw) // 2, 330 - lg.height // 2))
        if a < 1: lg2.putalpha(lg2.getchannel('A').point(lambda v: int(v * a)))
        sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); sh.paste((255, 255, 255, 255), (0, 0), lg2.getchannel('A').filter(ImageFilter.MaxFilter(15)))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8))); base.alpha_composite(lg2)
        a2, s2 = entra(lt, .5); texto(base, 'FREE ON ITCH.IO', 560, 92, AMA, a=a2, sc=s2)
        a3, s3 = entra(lt, .9); faixa(base, 'PLAY IN YOUR BROWSER', 1440, 46, a=a3, sc=s3, cor_fundo=BR)
        a4, _ = entra(lt, 1.3); texto(base, 'jezao.itch.io/time-trial', 1560, 50, BR, F_BOLD, a=a4)
        texto(base, 'a game by Jefferson Pires', 1760, 34, (200, 208, 220), F_MED, a=a4 * .9)
        return base.convert('RGB')
    img = quadro(fi)
    base = fundo(img).convert('RGBA')
    if tipo == 'tri':
        ys = [70, 673, 1276]
        for j, sub in enumerate(c['subs']):
            aj, sj = entra(lt, j * .22, .3)
            if aj <= 0: continue
            im = quadro(int(sub['f0'] + lt * FPS))
            p = painel(im, *sub['r'], 16 / 9, int(1020 * (0.92 + .08 * aj)))
            camada = Image.new('RGBA', base.size, (0, 0, 0, 0)); cola(camada, p.convert('RGBA'), ys[j] + (574 - p.height) // 2 + int((1 - aj) * 60), 26, 6)
            if aj < 1: camada.putalpha(camada.getchannel('A').point(lambda v: int(v * aj)))
            base.alpha_composite(camada)
            faixa(base, sub['txt'], ys[j] + 534, 44, a=aj, sc=sj)
    else:
        prop = c.get('prop', 16 / 9); larg = c.get('larg', 1080)
        cx, cy, w = recorte(img, c['r0'], c.get('r1', c['r0']), ease(k), larg)
        p = painel(img, cx, cy, w, prop, larg)
        y = c.get('y', (H - p.height) // 2)
        cola(base, p.convert('RGBA'), y, c.get('raio', 0), c.get('borda', 0))
    for tx in c.get('textos', []):
        a, sc = entra(lt, tx.get('em', 0))
        if 'ate' in tx: a *= 1 - ease((lt - tx['ate']) / .25)
        if tx.get('faixa'): faixa(base, tx['s'], tx['y'], tx['tam'], a=a, sc=sc, cor_fundo=tuple(tx.get('fundo', AMA)))
        else: texto(base, tx['s'], tx['y'], tx['tam'], tuple(tx.get('cor', BR)), a=a, sc=sc)
    # transição: piscada branca curta na entrada da cena
    if lt < .12 and c is not CENAS[0]:
        base = Image.alpha_composite(base, Image.new('RGBA', (W, H), (255, 255, 255, int(150 * (1 - lt / .12)))))
    return base.convert('RGB')

if __name__ == '__main__':
    import glob
    ULT = len(glob.glob('rach/f*.jpg')) - 1
    saida = sys.argv[1]
    if '--previa' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--previa') + 1].split(',')]
        for t in ts: render(t).save(f'previa_{t:05.2f}.jpg', quality=88)
        sys.exit()
    total = CENAS[-1]['t1']; n = int(total * FPS)
    musica = f'{GAME}/sons/menu.mp3'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-ss', '0', '-i', musica, '-filter_complex', f'[1:a]atrim=0:{total},afade=t=in:d=0.2,afade=t=out:st={total - 1.6}:d=1.6[a]',
                           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', saida], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(render(i / FPS).tobytes())
        if i % 60 == 0: print(f'{i}/{n}', flush=True)
    ff.stdin.close(); ff.wait()
    print('ok', saida)
