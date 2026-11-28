"""Vistas en perspectiva del continente (para ver la escala antes de hacer el terreno): el relieve del mapa con su color, la
niebla de la distancia, el cielo y el arbol aureo. Es un boceto del relieve, no el juego.

    python3 tools/mapa/vista.py --salida vistas.png
"""
import argparse
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import continente as C  # noqa: E402

# (titulo, camara (x, z), a donde mira (x, z), altura de los ojos sobre el suelo, cuanto mira hacia abajo)
VISTAS = [
    ("Desde los Prados de Velmora, cerca de la prisión", (-6300, 6500), (600, -1800), 90, 0.47),
    ("Desde la orilla del Lago de Aurelia", (-9300, 1500), (-1500, -2600), 60, 0.47),
    ("Desde el Altiplano de Orvanne, a los pies del árbol", (-2800, -500), (600, -2600), 30, 0.55),
    ("El continente entero, desde el cielo del sur", (-1500, 12500), (0, -3000), 3000, 0.0),
]


def _muestra(a, x, z, c, orden=1):
    fil = (z + C.LADO / 2) / c.esc - 0.5
    col = (x + C.LADO / 2) / c.esc - 0.5
    return nd.map_coordinates(a, [fil, col], order=orden, mode="nearest")


def _sprite_arbol():
    e = 2.5
    w, h = int(800 * e), int(540 * e)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cx, cy = w / 2, int(450 * e)
    C._arbol_aureo(im, cx, cy, e)
    alto_px = cy - (cy - 130 * e - 55 * e - 98 * e)       # de la base del tronco a lo alto de la copa
    return im, (cx, cy), alto_px


def vista(c, cam, mira, ojo, abajo, W=1600, H=760, fov=64.0, niebla=15000.0, dmax=30000.0):
    cx, cz = cam
    if ojo < 0:
        # en la cima mas alta de por alli
        i0, j0 = c._en(cx, cz)
        r = int(1500 / c.esc)
        trozo = c.altura[max(0, i0 - r):i0 + r, max(0, j0 - r):j0 + r]
        a, b = np.unravel_index(np.argmax(trozo), trozo.shape)
        cz = (max(0, i0 - r) + a + 0.5) * c.esc - C.LADO / 2
        cx = (max(0, j0 - r) + b + 0.5) * c.esc - C.LADO / 2
        ojo = 40
    if ojo > 1000:                     # una altura de verdad (desde el cielo), no sobre el suelo
        h_cam = float(ojo)
    else:
        h_cam = float(_muestra(c.superficie, np.array([cx]), np.array([cz]), c)[0]) + ojo
    yaw = math.atan2(mira[1] - cz, mira[0] - cx)
    dx, dz = math.cos(yaw), math.sin(yaw)
    rx, rz = -dz, dx
    t = math.tan(math.radians(fov / 2))
    f = (W / 2) / t
    horizonte = H * abajo
    # las distancias: pasos cada vez mas largos
    ds = []
    d = 15.0
    while d < dmax:
        ds.append(d)
        d += max(4.0, d * 0.0035)
    ds = np.array(ds, np.float32)
    u = np.linspace(-1, 1, W, dtype=np.float32)
    X = cx + ds[:, None] * (dx + u[None, :] * t * rx)
    Z = cz + ds[:, None] * (dz + u[None, :] * t * rz)
    alt = _muestra(c.superficie, X, Z, c)
    Y = horizonte - (alt - h_cam) / ds[:, None] * f
    paso = np.diff(ds, prepend=ds[0] - 1)[:, None]
    empinado = (alt - np.vstack([alt[:1], alt[:-1]])) / paso      # lo que sube de un paso al siguiente
    col = np.stack([_muestra(c.base_rgb[..., k], X, Z, c) for k in range(3)], -1)
    grano = _muestra(c.N["fino2"], X, Z, c)
    # la niebla: lejos todo se va al color del aire
    aire = np.array([214, 206, 186], np.float32)
    nb = (1 - np.exp(-ds / niebla)).astype(np.float32)
    # lo que se ve en cada pixel: el primer paso (el mas cercano) cuya cima queda por encima
    cm = np.minimum.accumulate(Y, axis=0)
    img = np.zeros((H, W, 3), np.float32)
    prof = np.full((H, W), np.inf, np.float32)
    filas = np.arange(H, dtype=np.float32) + 0.5
    cy_ = np.linspace(0, 1, H)[:, None] ** 0.6
    cielo = np.array([116, 138, 166]) * (1 - cy_) + np.array([234, 222, 194]) * cy_
    for j in range(W):
        s_ = np.searchsorted(-cm[:, j], -filas, side="left")
        ok = s_ < len(ds)
        si = s_[ok]
        rgb = col[si, j]
        # las paredes (lo que queda por debajo de la cima de su paso): roca con estratos, mas oscura
        pared = (filas[ok] - Y[si, j] > 1.0) & (empinado[si, j] > 0.8)
        if pared.any():
            yw = h_cam + (horizonte - filas[ok][pared]) * ds[si[pared]] / f
            fase = grano[si[pared], j] * 9
            lejos = np.clip(1 - ds[si[pared]] / 5000, 0, 1)
            k = 0.76 + lejos * (0.09 * np.sin(yw * 0.3 + fase)) + 0.05 * np.sin(yw * 0.071 + fase * 0.5)
            roca = np.array([150, 142, 130], np.float32)
            nieve = np.clip((yw - 1050) / 250, 0, 1)[:, None]
            base = rgb[pared] * 0.45 + roca * 0.55
            base = base * (1 - nieve) + np.array([226, 230, 236], np.float32) * nieve
            rgb[pared] = base * k[:, None]
        n_ = nb[si][:, None]
        img[ok, j] = rgb * (1 - n_) + aire * n_
        prof[ok, j] = ds[si]
        img[~ok, j] = cielo[~ok, 0] if cielo.ndim == 3 else cielo[np.nonzero(~ok)[0]]
    # el arbol aureo: un dibujo puesto a su distancia y su tamano, detras de lo que este mas cerca
    ax, az = C.ARBOL
    vx, vz = ax - cx, az - cz
    d_arbol = vx * dx + vz * dz
    if d_arbol > 50:
        lado = vx * rx + vz * rz
        sx = W / 2 + lado / d_arbol * f
        base_h = float(_muestra(c.superficie, np.array([ax]), np.array([az]), c)[0])
        sy = horizonte - (base_h - h_cam) / d_arbol * f
        alto = (1500.0) / d_arbol * f
        spr, (bx, by), alto_px = _sprite_arbol()
        k = alto / alto_px
        spr = spr.resize((max(1, int(spr.width * k)), max(1, int(spr.height * k))), Image.LANCZOS)
        a = np.asarray(spr).astype(np.float32)
        ox, oy = int(sx - bx * k), int(sy - by * k)
        x0, y0 = max(0, ox), max(0, oy)
        x1, y1 = min(W, ox + spr.width), min(H, oy + spr.height)
        if x1 > x0 and y1 > y0:
            trozo = a[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
            al = trozo[..., 3:4] / 255.0 * (prof[y0:y1, x0:x1, None] > d_arbol)
            nb_a = 1 - math.exp(-d_arbol / (niebla * 1.6))
            rgb = trozo[..., :3] * (1 - nb_a) + aire * nb_a
            img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + rgb * al
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    return out


def hoja(c, salida, ancho=1600):
    vistas = []
    for (titulo, cam, mira, ojo, abajo) in VISTAS:
        im = vista(c, cam, mira, ojo, abajo, W=ancho, H=int(ancho * 0.45), niebla=42000.0 if ojo > 1000 else 15000.0)
        d = ImageDraw.Draw(im, "RGBA")
        f = C._it(34)
        d.rectangle([0, 0, ancho, 52], fill=(30, 24, 18, 120))
        d.text((18, 26), titulo, font=f, fill=(246, 236, 210), anchor="lm")
        d.text((ancho - 18, 26), "boceto del relieve (no es el juego)", font=C._it(26), fill=(230, 220, 196), anchor="rm")
        vistas.append(im)
    H = sum(v.height for v in vistas) + 8 * (len(vistas) - 1)
    out = Image.new("RGB", (ancho, H), (30, 24, 18))
    y = 0
    for v in vistas:
        out.paste(v, (0, y))
        y += v.height + 8
    if salida.endswith(".jpg"):
        out.save(salida, quality=90)
    else:
        out.save(salida)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default="/tmp/vistas.jpg")
    ap.add_argument("--n", type=int, default=2400)
    ap.add_argument("--mapa", default="")
    a = ap.parse_args()
    c = C.Continente(a.n)
    C.dibujar(c, a.mapa or "/tmp/_mapa_para_vista.png")
    hoja(c, a.salida)
