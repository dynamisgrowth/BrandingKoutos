"""Remove as manchas claras das faixas verde e amarela dos copos (foto-original.webp -> foto-retocada.png).
Em cada faixa: calcula a cor "lisa" da própria faixa (mediana grande) e troca só os pixels que fogem dela
(mais claros ou menos saturados), com borda suave. O resto da foto não é tocado."""
from pathlib import Path
import cv2
import numpy as np

AQUI = Path(__file__).resolve().parent
img = cv2.imread(str(AQUI / "foto-original.webp"))
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.int16)

# área dos copos (acima dos burgers): só aqui mexemos
zona = np.zeros(img.shape[:2], np.uint8)
cv2.rectangle(zona, (45, 440), (226, 945), 255, -1)    # copo da esquerda
cv2.rectangle(zona, (300, 440), (455, 650), 255, -1)   # copo de trás, acima do burger

H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
faixas = {
    "verde": (H >= 45) & (H <= 90) & (S > 60),
    "amarelo": (H >= 12) & (H <= 32) & (S > 70),
}

saida = img.astype(np.float32)
mascara_total = np.zeros(img.shape[:2], np.float32)
for nome, m in faixas.items():
    m = (m & (zona > 0)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))  # inclui as manchas dentro da faixa
    miolo = cv2.erode(m, np.ones((11, 11), np.uint8))                    # longe das bordas da faixa
    # cor lisa da faixa: preenche fora da faixa com a média dela e tira a mediana grande
    media = cv2.mean(img, mask=miolo)[:3]
    base = img.copy()
    base[miolo == 0] = media
    base = cv2.medianBlur(base, 45)
    hb = cv2.cvtColor(base, cv2.COLOR_BGR2HSV).astype(np.int16)
    mancha = ((V - hb[..., 2] > 12) | (hb[..., 1] - S > 24)) & (miolo > 0)
    mancha = cv2.dilate(mancha.astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
    mancha[miolo == 0] = 0
    print(nome, "pixels de mancha:", int((mancha > 0).sum()))
    pintado = cv2.inpaint(np.clip(saida, 0, 255).astype(np.uint8), mancha, 9, cv2.INPAINT_TELEA).astype(np.float32)
    a = (cv2.GaussianBlur(mancha.astype(np.float32) / 255, (7, 7), 0) * (miolo > 0))[..., None]
    saida = saida * (1 - a) + pintado * a
    mascara_total = np.maximum(mascara_total, a[..., 0])

cv2.imwrite(str(AQUI / "foto-retocada.png"), np.clip(saida, 0, 255).astype(np.uint8))
cv2.imwrite(str(AQUI / "mascara-manchas.png"), (mascara_total * 255).astype(np.uint8))
