#!/usr/bin/env python3
"""Monta o ZIP do itch.io a partir do poly (06/12/2026).

- index.html = o poly (prototipos/2026-11-26/Cenario Parallax - Barra que Respira.html)
  com a TRAVA DE SITE injetada no começo do <head> (só no ZIP; o GitHub Pages continua livre).
- Os outros arquivos são os que o jogo carrega (lista ARQS abaixo, lidos da pasta do poly).

Trava: o jogo só roda se estiver no servidor do itch (html-classic.itch.zone e afins) e, quando
dá para saber quem embute a página (location.ancestorOrigins / document.referrer), se for o itch.io.
Fora disso para de carregar e mostra "jogue o original" com o link da página do itch.

Uso:  python3 tools/poly/montar_itch.py [--saida itch/time-trial-itch.zip]
"""
import argparse, pathlib, zipfile

RAIZ = pathlib.Path(__file__).resolve().parents[2]
PASTA = RAIZ / 'prototipos' / '2026-11-26'
POLY = PASTA / 'Cenario Parallax - Barra que Respira.html'
LINK = 'https://jezao.itch.io/time-trial'

# o que o jogo carrega (mesma lista do ZIP de 06/12/2026)
ARQS = [
    'itens/agua.webp',
    'itens/banana.webp',
    'itens/gel.webp',
    'itens/iso.webp',
    'elementos/agua_0.webp',
    'elementos/agua_1.webp',
    'elementos/agua_2.webp',
    'elementos/agua_3.webp',
    'elementos/agua_4.webp',
    'elementos/agua_5.webp',
    'elementos/azul.webp',
    'elementos/banana.webp',
    'elementos/caminhao.webp',
    'elementos/furgao.webp',
    'elementos/gel.webp',
    'elementos/iso_0.webp',
    'elementos/iso_1.webp',
    'elementos/iso_2.webp',
    'elementos/iso_3.webp',
    'elementos/iso_4.webp',
    'elementos/iso_5.webp',
    'elementos/logo.webp',
    'elementos/macaco.webp',
    'elementos/moeda.webp',
    'elementos/torcedor.webp',
    'ciclista branco/sprite pedalando/m_pele.webp',
    'ciclista branco/sprite pedalando/m_quadro.webp',
    'ciclista branco/sprite pedalando/m_roupa.webp',
    'ciclista branco/sprite pedalando/pedalando_sheet.webp',
    'ciclista branco/sprite em pe/em_pe_sheet.webp',
    'ciclista branco/sprite em pe/m_pele.webp',
    'ciclista branco/sprite em pe/m_quadro.webp',
    'ciclista branco/sprite em pe/m_roupa.webp',
    'ciclista branco/sprite levantando/levantando_sheet.webp',
    'ciclista branco/sprite levantando/m_pele.webp',
    'ciclista branco/sprite levantando/m_quadro.webp',
    'ciclista branco/sprite levantando/m_roupa.webp',
    'cenario-parallax/02-montanhas-distantes.png',
    'cenario-parallax/03-montanhas-intermediarias.png',
    'cenario-parallax/04-colinas-distantes.png',
    'cenario-parallax/05-campo-e-arvores.png',
    'cenario-parallax/06-estrada.png',
    'cenario-parallax/07-acostamento-gramado.png',
    'cenario-parallax/08-vegetacao-desfocada.png',
    'sons/bonus.mp3',
    'sons/buzina.mp3',
    'sons/caminhao.mp3',
    'sons/freewheel.mp3',
    'sons/game.mp3',
    'sons/macaco.mp3',
    'sons/menu.mp3',
    'sons/moeda.mp3',
    'sons/pedal.mp3',
]

TRAVA = r"""<script>
/* TRAVA DE SITE (só no ZIP do itch.io): fora do itch, para o jogo e manda para a página original. */
(function(){
 var ok=function(h){h=String(h||'').toLowerCase();return /(^|\.)itch\.zone$/.test(h)||/(^|\.)itch\.io$/.test(h)||h==='v6p9d9t4.ssl.hwcdn.net'};
 var host=function(u){try{return new URL(u).hostname}catch(e){return''}};
 var bom=ok(location.hostname);
 if(bom){
  var pais=location.ancestorOrigins;
  if(pais&&pais.length){for(var i=0;i<pais.length;i++)if(!ok(host(pais[i]))){bom=false;break}}
  else if(document.referrer&&!ok(host(document.referrer)))bom=false;
 }
 if(bom)return;
 window.__ttBloq=true;
 try{window.stop()}catch(e){}
 var pt=/^pt/i.test(navigator.language||'');
 document.documentElement.innerHTML='<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Time Trial</title></head>'+
 '<body style="margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#16202e;color:#fff;font:16px system-ui,-apple-system,Segoe UI,Roboto,sans-serif;text-align:center;padding:24px;box-sizing:border-box">'+
 '<div><div style="font:900 italic 40px system-ui,sans-serif;letter-spacing:-1px">TIME TRIAL</div>'+
 '<p style="opacity:.8;margin:14px 0 22px">'+(pt?'Este jogo só roda na página oficial.':'This game only runs on its official page.')+'</p>'+
 '<a href="LINK" target="_top" rel="noopener" style="display:inline-block;background:#f5c518;color:#16202e;font-weight:700;padding:14px 26px;border-radius:10px;text-decoration:none">'+(pt?'JOGAR NO ITCH.IO':'PLAY ON ITCH.IO')+'</a>'+
 '<p style="opacity:.5;font-size:12px;margin-top:22px;letter-spacing:.12em">JEFFERSON PIRES</p></div></body>';
 throw new Error('Time Trial: site nao autorizado');
})();
</script>""".replace('LINK', LINK)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--saida', default=str(RAIZ / 'itch' / 'time-trial-itch.zip'))
    a = ap.parse_args()
    html = POLY.read_text(encoding='utf-8')
    marca = '<meta charset="utf-8">'
    assert html.count(marca) >= 1, 'não achei o <meta charset> do poly'
    html = html.replace(marca, marca + TRAVA, 1)
    # COMPARTILHAR: no itch o link do texto e da imagem é a página do itch (o GitHub Pages continua com o dele)
    url_gh = "const JOGO_URL='https://jezaoh.github.io/time-trial/';"
    assert html.count(url_gh) == 1, 'não achei o JOGO_URL do poly'
    html = html.replace(url_gh, f"const JOGO_URL='{LINK}';")
    lista = ARQS
    saida = pathlib.Path(a.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(saida, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('index.html', html)
        for rel in lista:
            z.write(PASTA / rel, rel)
    print(f'{saida}  ({len(lista) + 1} arquivos, {saida.stat().st_size / 1e6:.1f} MB)')


if __name__ == '__main__':
    main()
