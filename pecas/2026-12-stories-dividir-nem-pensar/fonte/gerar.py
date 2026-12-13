"""Stories Kouto's "Dividir? Nem pensar" — BRANDING OFICIAL (aprovado em 13/12/2026).
Fluxo: retocar_copos.py -> recortar_burgers.py -> ampliar_burgers.py -> gerar.py
- foto-composta.png: foto com manchas dos copos retocadas e burgers ampliados (sempre grandes, pra dar fome).
- Área segura do Instagram Stories: texto entre 250 e 1580 px (1920 - 340); só o K pode subir até 160 px.
Rodar com um Python que tenha pillow, opencv-python-headless, numpy e playwright (Chrome instalado).
"""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
SEGURO_TOPO, SEGURO_BASE = 250, 1920 - 340
SEGURO_LOGO = 160   # o K (só símbolo, centralizado) pode subir um pouco mais que o texto

# enquadramento: foto inteira da foto original (1254), reduzida para 1080 de largura
JX0, JX1 = 0, 1254
escala = 1080 / (JX1 - JX0)
foto = Image.open(AQUI / "foto-composta.png").convert("RGB")  # burgers ampliados por ampliar_burgers.py
janela = foto.crop((JX0, 0, JX1, 1254))
alt = round(1254 * escala)
janela.resize((1080, alt), Image.LANCZOS).save(AQUI / "foto.png")

FOTO_Y = 438   # copos começam ~817, tábua termina ~1463
HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Oswald:wght@600&display=block" rel="stylesheet">
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1080px; height:1920px; background:#000; overflow:hidden; position:relative; }}
.foto {{ position:absolute; left:0; top:{FOTO_Y}px; width:1080px; height:{alt}px; }}
.luz {{ position:absolute; left:0; right:0; top:360px; height:500px;
  background:radial-gradient(ellipse 55% 50% at 50% 60%, rgba(247,123,18,.10), transparent 70%); }}
.logo {{ position:absolute; left:50%; transform:translateX(-50%); top:168px; width:112px; }}
.t {{ position:absolute; left:0; right:0; text-align:center; font-family:'Anton'; text-transform:uppercase; line-height:1; }}
.t1 {{ top:436px; font-size:106px; color:#fff; letter-spacing:2px; -webkit-text-stroke:2px #fff; }}
.t2 {{ top:544px; font-size:176px; color:#F77B12; letter-spacing:1px; -webkit-text-stroke:3px #F77B12; }}
.arroba {{ position:absolute; left:0; right:0; top:1528px; text-align:center; font-family:'Oswald'; font-weight:600;
  font-size:50px; line-height:1; letter-spacing:5px; color:#fff; }}
.grao {{ position:absolute; inset:0; opacity:.05; }}
</style></head><body>
<img class="foto" src="foto.png">
<div class="luz"></div>
<img class="logo" src="logo-k.png">
<div class="t t1">Dividir?</div>
<div class="t t2">Nem pensar</div>
<div class="arroba">@KOUTOSHAMBURGUERIA</div>
<svg class="grao" width="1080" height="1920"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2"/>
<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .9 0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>
</body></html>"""

arq = AQUI / "stories.html"
arq.write_text(HTML, encoding="utf-8")
with sync_playwright() as p:
    nav = p.chromium.launch(channel="chrome")
    pg = nav.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(arq.as_uri())
    pg.evaluate("Promise.all([document.fonts.load('100px Anton'), document.fonts.load('600 38px Oswald')])")
    assert pg.evaluate("document.fonts.check('100px Anton') && document.fonts.check('600 50px Oswald')")
    pg.wait_for_timeout(300)
    # confere a área segura: todo texto e o logo entre 250 e 1580 px
    caixas = pg.evaluate("""[...document.querySelectorAll('.logo,.t,.arroba')].map(e => {
        const r = e.getBoundingClientRect(); return [e.className, Math.round(r.top), Math.round(r.bottom)]; })""")
    for nome, topo, base in caixas:
        print(f"{nome:10s} {topo}-{base}")
        assert topo >= (SEGURO_LOGO if nome == 'logo' else SEGURO_TOPO) and base <= SEGURO_BASE, f"{nome} fora da área segura"
    pg.screenshot(path=str(AQUI.parent / "stories-1080x1920.png"))
    nav.close()
print("ok")
