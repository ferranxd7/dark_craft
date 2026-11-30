"""El logo de Saeta (el motor de dibujo de Dark Craft): un escudo de piedra oscura con filo de oro y dentro una saeta
dorada que sube en diagonal, con tres rayas de velocidad detras."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw

N, S = 512, 4
W = N * S


def escudo(m):
    """Un escudo de tipo frances: arriba casi recto, los lados que bajan y se curvan hasta la punta."""
    x0, x1, y0 = W * 0.13 + m, W * 0.87 - m, W * 0.10 + m
    cx = W / 2
    pts = []
    for k in range(41):  # arriba, un poco curvado hacia arriba en medio
        t = k / 40
        x = x0 + (x1 - x0) * t
        pts.append((x, y0 - W * 0.025 * math.sin(math.pi * t)))
    ymed = W * 0.52
    for k in range(1, 61):  # lado derecho: recto y luego curva hasta la punta
        t = k / 60
        if t < 0.35:
            pts.append((x1, y0 + (ymed - y0) * t / 0.35))
        else:
            u = (t - 0.35) / 0.65
            x = x1 - (x1 - cx) * (1 - math.cos(u * math.pi / 2))
            y = ymed + (W * 0.94 - m * 1.6 - ymed) * math.sin(u * math.pi / 2)
            pts.append((x, y))
    izq = [(2 * cx - x, y) for (x, y) in reversed(pts[41:])]
    return pts + izq


oro = (214, 168, 64, 255)
oro_claro = (248, 218, 128, 255)
piedra = (40, 37, 50, 255)
img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.polygon(escudo(0), fill=oro)
d.polygon(escudo(W * 0.028), fill=piedra)
# sillares tenues dentro del escudo
capa = Image.new("RGBA", (W, W), (0, 0, 0, 0))
dc = ImageDraw.Draw(capa)
rng = np.random.default_rng(7)
fila = W // 10
for r in range(11):
    off = (r % 2) * fila
    for c in range(-1, 7):
        x0, y0 = c * 2 * fila + off, r * fila
        t = int(rng.integers(-6, 10))
        dc.rectangle([x0 + 5 * S, y0 + 5 * S, x0 + 2 * fila - 5 * S, y0 + fila - 5 * S], fill=(58 + t, 54 + t, 70 + t, 255))
mask = Image.new("L", (W, W), 0)
ImageDraw.Draw(mask).polygon(escudo(W * 0.045), fill=255)
img.paste(capa, (0, 0), mask)
# la saeta
d = ImageDraw.Draw(img)
ang = math.radians(-40)
ux, uy = math.cos(ang), math.sin(ang)
px, py = -uy, ux
cx, cy = W * 0.49, W * 0.53


def p(a, b=0.0):
    return (cx + ux * W * a + px * W * b, cy + uy * W * a + py * W * b)


for off, (a0, a1) in zip((-0.07, 0.0, 0.07), ((-0.40, -0.30), (-0.43, -0.30), (-0.40, -0.30))):
    d.line([p(a0, off), p(a1, off)], fill=(248, 218, 128, 140), width=int(W * 0.016))
d.line([p(-0.27), p(0.20)], fill=oro, width=int(W * 0.028))
d.polygon([p(0.33), p(0.18, 0.07), p(0.215), p(0.18, -0.07)], fill=oro_claro)
for s in (1, -1):
    for k in range(3):
        f = -0.27 + k * 0.045
        d.line([p(f), p(f - 0.065, s * 0.065)], fill=oro, width=int(W * 0.014))
img = img.resize((N, N), Image.LANCZOS)
img.save(sys.argv[1])
