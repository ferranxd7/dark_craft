#!/usr/bin/env python3
"""Lo que cae del cielo en cada region (parte 9g): las texturas de la lluvia, la llovizna, la lluvia roja del Paramo, la
nieve, la ventisca de las cumbres, el polvo de las tormentas secas y la ceniza de Fragua.

Cada textura es la tira que el juego pone en cada columna de lluvia (un bloque de ancho y cuatro de alto, como la de
Minecraft pero a 128 pixeles por bloque: 128 x 512) y se repite de arriba abajo y de lado a lado (la lluvia baja por la
textura y el polvo la cruza de lado). Las escribe en assets/darkcraft/textures/environment/.

    python3 tools/mapa/tiempo.py [--vista hoja.png]
"""
import argparse
import os

import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SALIDA = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft", "textures", "environment")
AN, AL = 128, 512   # 128 por bloque: un bloque de ancho y cuatro de alto


class Lienzo:
    """Color y alfa en una tira que se repite por los cuatro lados; lo que se pinta encima tapa con su alfa."""

    def __init__(self):
        self.rgb = np.zeros((AL, AN, 3))
        self.a = np.zeros((AL, AN))

    def poner(self, ys, xs, color, alfa):
        """Pinta en esos pixeles (sin repetir: ya vienen con el modulo) un color con ese alfa (encima de lo que hay)."""
        ys = np.asarray(ys) % AL
        xs = np.asarray(xs) % AN
        alfa = np.clip(np.asarray(alfa, dtype=float), 0, 1)
        for y, x, al in zip(ys.ravel(), xs.ravel(), np.broadcast_to(alfa, ys.shape).ravel()):
            if al <= 0:
                continue
            viejo = self.a[y, x]
            nuevo = al + viejo * (1 - al)
            if nuevo > 0:
                self.rgb[y, x] = (np.asarray(color) * al + self.rgb[y, x] * viejo * (1 - al)) / nuevo
            self.a[y, x] = nuevo

    def gota(self, x, y, largo, ancho, color, alfa, punta=0.9):
        """Un trazo que cae: la cabeza abajo (y) y la cola que se apaga hacia arriba."""
        for k in range(largo):
            t = 1 - k / max(1, largo - 1)         # 1 en la cabeza, 0 al final de la cola
            al = alfa * (t ** 1.6) * (punta if k == 0 else 1)
            for w in range(ancho):
                lado = 1.0 if ancho == 1 or w == 0 else 0.45
                self.poner([y - k], [x + w], color, al * lado)

    def mota(self, x, y, rx, ry, color, alfa, duro=2.0):
        """Una mota redonda (o alargada) de borde suave."""
        ex, ey = int(np.ceil(rx)) + 1, int(np.ceil(ry)) + 1
        for dy in range(-ey, ey + 1):
            for dx in range(-ex, ex + 1):
                d = (dx / max(rx, 0.3)) ** 2 + (dy / max(ry, 0.3)) ** 2
                if d >= 1:
                    continue
                al = alfa * (1 - d) ** (1 / duro)
                self.poner([y + dy], [x + dx], color, al)

    def imagen(self):
        im = np.zeros((AL, AN, 4), dtype=np.uint8)
        im[..., :3] = np.clip(self.rgb, 0, 255).astype(np.uint8)
        im[..., 3] = np.clip(self.a * 255, 0, 255).astype(np.uint8)
        return Image.fromarray(im, "RGBA")


def lluvia(semilla, color, n, largos, alfa, anchos=(1, 1, 1, 2)):
    r = np.random.default_rng(semilla)
    L = Lienzo()
    for _ in range(n):
        x, y = r.integers(AN), r.integers(AL)
        largo = int(r.integers(*largos))
        c = np.asarray(color) * (0.9 + 0.2 * r.random())
        L.gota(x, y, largo, int(r.choice(anchos)), c, alfa * (0.6 + 0.4 * r.random()))
    return L.imagen()


def nieve(semilla, n, radios, alfa, trazos=0):
    r = np.random.default_rng(semilla)
    L = Lienzo()
    for _ in range(trazos):
        x, y = r.integers(AN), r.integers(AL)
        L.gota(x, y, int(r.integers(14, 32)), 1, (235, 240, 250), 0.45 * alfa)
    for _ in range(n):
        x, y = r.integers(AN), r.integers(AL)
        rr = r.uniform(*radios)
        L.mota(x, y, rr, rr * r.uniform(0.8, 1.1), (246, 249, 255), alfa * r.uniform(0.6, 1.0), duro=1.6)
    return L.imagen()


def polvo(semilla):
    """Polvo que cruza de lado: velos alargados y granitos."""
    r = np.random.default_rng(semilla)
    L = Lienzo()
    for _ in range(70):
        x, y = r.integers(AN), r.integers(AL)
        L.mota(x, y, r.uniform(10, 30), r.uniform(2.5, 7), (178, 160, 130), r.uniform(0.10, 0.22), duro=1.2)
    for _ in range(380):
        x, y = r.integers(AN), r.integers(AL)
        largo = int(r.integers(2, 7))
        c = (150 + 40 * r.random(), 135 + 30 * r.random(), 110 + 25 * r.random())
        for k in range(largo):
            L.poner([y], [x - k], c, 0.55 * (1 - k / largo))
    return L.imagen()


def ceniza(semilla):
    """Copos de ceniza gris (irregulares) y alguna brasa."""
    r = np.random.default_rng(semilla)
    L = Lienzo()
    for _ in range(150):
        x, y = r.integers(AN), r.integers(AL)
        g = 70 + 40 * r.random()
        L.mota(x, y, r.uniform(1.0, 2.8), r.uniform(0.7, 2.0), (g, g * 0.97, g * 0.93), r.uniform(0.55, 0.95), duro=3.0)
    for _ in range(14):
        x, y = r.integers(AN), r.integers(AL)
        L.mota(x, y, r.uniform(0.8, 1.5), r.uniform(0.8, 1.5), (255, 150 + 60 * r.random(), 60), 1.0, duro=4.0)
    return L.imagen()


# 30-11-2026 (parte 10e, el formulario de 40 preguntas: "menos gotas, mas fina"): la lluvia, la llovizna y la lluvia roja con
# la mitad de gotas, todas de un pixel de ancho (antes una de cada cuatro era de dos) y algo mas claras y cortas
TEXTURAS = {
    "lluvia": lambda: lluvia(11, (178, 198, 218), 48, (34, 80), 0.72, anchos=(1,)),
    "llovizna": lambda: lluvia(12, (190, 200, 210), 95, (8, 20), 0.45, anchos=(1,)),
    "lluvia_roja": lambda: lluvia(13, (184, 40, 36), 48, (34, 80), 0.8, anchos=(1,)),
    "nieve": lambda: nieve(14, 125, (1.2, 3.0), 0.95),
    "ventisca": lambda: nieve(15, 230, (0.8, 2.0), 0.9, trazos=40),
    "polvo": lambda: polvo(16),
    "ceniza": lambda: ceniza(17),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vista", help="una hoja con todas sobre fondo oscuro y claro")
    a = ap.parse_args()
    os.makedirs(SALIDA, exist_ok=True)
    hechas = {}
    for nombre, f in TEXTURAS.items():
        im = f()
        im.save(os.path.join(SALIDA, nombre + ".png"), optimize=True)
        hechas[nombre] = im
    print("tiempo:", ", ".join(hechas), "->", os.path.relpath(SALIDA, RAIZ))
    if a.vista:
        hoja = Image.new("RGB", (len(hechas) * (AN + 8) * 2, AL), (0, 0, 0))
        for i, (nombre, im) in enumerate(hechas.items()):
            for k, fondo in enumerate(((40, 48, 60), (150, 160, 170))):
                f = Image.new("RGBA", (AN, AL), fondo + (255,))
                f.alpha_composite(im)
                hoja.paste(f.convert("RGB"), ((i * 2 + k) * (AN + 8), 0))
        hoja.save(a.vista)


if __name__ == "__main__":
    main()
