"""Recorta os dois burgers de foto-retocada.png (GrabCut) e salva burgers-mascara.png (tamanho da foto)."""
from pathlib import Path
import cv2
import numpy as np

AQUI = Path(__file__).resolve().parent
img = cv2.imread(str(AQUI / "foto-retocada.png"))
h, w = img.shape[:2]

mask = np.full((h, w), cv2.GC_BGD, np.uint8)
# região provável dos burgers
mask[630:1010, 240:1185] = cv2.GC_PR_BGD
cv2.ellipse(mask, (485, 830), (205, 150), 0, 0, 360, cv2.GC_PR_FGD, -1)
cv2.ellipse(mask, (905, 830), (205, 150), 0, 0, 360, cv2.GC_PR_FGD, -1)
# miolo certo (recheio e pão) de cada burger
cv2.rectangle(mask, (360, 720), (620, 960), cv2.GC_FGD, -1)
cv2.rectangle(mask, (780, 720), (1040, 960), cv2.GC_FGD, -1)
# acima dos pães e à esquerda do burger da esquerda (copos) é fundo; a cúpula do pão é provável burger
mask[:652, :] = cv2.GC_BGD
mask[640:770, 240:720][mask[640:770, 240:720] != cv2.GC_FGD] = cv2.GC_BGD
mask[:870, :300] = cv2.GC_BGD
cv2.ellipse(mask, (493, 758), (186, 100), 0, 180, 360, cv2.GC_PR_FGD, -1)
cv2.ellipse(mask, (905, 762), (184, 98), 0, 180, 360, cv2.GC_PR_FGD, -1)
mask[740:1000, 300:700][mask[740:1000, 300:700] == cv2.GC_BGD] = cv2.GC_PR_BGD
# tábua abaixo dos pães é fundo
mask[1000:, :] = cv2.GC_BGD

bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(img, mask, None, bgd, fgd, 8, cv2.GC_INIT_WITH_MASK)
fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
# limpa: maior componente por burger, fecha buracos, borda suave
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
n, lab, stats, _ = cv2.connectedComponentsWithStats(fg)
keep = np.zeros_like(fg)
for i in np.argsort(-stats[1:, cv2.CC_STAT_AREA])[:2] + 1:
    keep[lab == i] = 255
cont, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cheio = np.zeros_like(keep)
cv2.drawContours(cheio, cont, -1, 255, -1)
cv2.imwrite(str(AQUI / "burgers-mascara.png"), cheio)

prev = img.copy()
prev[cheio == 0] = (prev[cheio == 0] * 0.25).astype(np.uint8)
cv2.imwrite(str(AQUI / "burgers-mascara-previa.png"), prev[600:1060, 200:1220])
print("ok", (cheio > 0).sum())
