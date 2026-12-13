"""Amplia os dois burgers (mesma foto, só escala) até quase a altura dos copos e recoloca na tábua.
Entrada: foto-retocada.png + burgers-mascara.png. Saída: foto-composta.png (1254x1254)."""
from pathlib import Path
import cv2
import numpy as np

AQUI = Path(__file__).resolve().parent
ESCALA = 1.33          # burgers ~93% da altura do copo
BASE_Y = 995           # onde o pão de baixo encosta na tábua
CENTRO_X = 627         # centro do quadro

img = cv2.imread(str(AQUI / "foto-retocada.png"))
m = cv2.imread(str(AQUI / "burgers-mascara.png"), 0)
h, w = img.shape[:2]

# 1) fundo sem os burgers antigos (fica quase todo coberto pelos novos)
tira = cv2.dilate(m, np.ones((15, 15), np.uint8))
fundo = cv2.inpaint(img, tira, 15, cv2.INPAINT_TELEA)

# 2) camada dos burgers ampliada, ancorada no pé
ys, xs = np.where(m > 0)
x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
corte = img[y0:y1, x0:x1]
alfa = cv2.GaussianBlur(m[y0:y1, x0:x1], (5, 5), 0)
nw, nh = round((x1 - x0) * ESCALA), round((y1 - y0) * ESCALA)
corte = cv2.resize(corte, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
alfa = cv2.resize(alfa, (nw, nh), interpolation=cv2.INTER_LINEAR)
nx0, ny0 = CENTRO_X - nw // 2, BASE_Y + round((y1 - BASE_Y) * ESCALA) - nh
print("burgers:", nw, "x", nh, "em", nx0, ny0)

# 3) sombra de contato na tábua, sob cada pão
sombra = np.zeros((h, w), np.float32)
base_burger = alfa[-int(nh * 0.08):, :]                  # faixa do pé de cada pão
cols = np.where(base_burger.max(0) > 128)[0]
grupos = np.split(cols, np.where(np.diff(cols) > 5)[0] + 1)
for g in grupos:
    if len(g) < 50:
        continue
    cx = nx0 + (g[0] + g[-1]) // 2
    cv2.ellipse(sombra, (cx, BASE_Y + 4), ((g[-1] - g[0]) // 2 + 10, 16), 0, 0, 360, 1.0, -1)
sombra = cv2.GaussianBlur(sombra, (0, 0), 14)
fundo = (fundo.astype(np.float32) * (1 - 0.6 * sombra[..., None])).clip(0, 255)

# 4) cola os burgers
saida = fundo.copy()
sx0, sy0 = max(nx0, 0), max(ny0, 0)
sx1, sy1 = min(nx0 + nw, w), min(ny0 + nh, h)
c = corte[sy0 - ny0:sy1 - ny0, sx0 - nx0:sx1 - nx0].astype(np.float32)
a = (alfa[sy0 - ny0:sy1 - ny0, sx0 - nx0:sx1 - nx0].astype(np.float32) / 255)[..., None]
saida[sy0:sy1, sx0:sx1] = saida[sy0:sy1, sx0:sx1] * (1 - a) + c * a
cv2.imwrite(str(AQUI / "foto-composta.png"), saida.astype(np.uint8))
print("ok")
