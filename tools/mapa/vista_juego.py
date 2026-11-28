"""Vistas en perspectiva del terreno DEL JUEGO (fase 2), sin abrir el juego: lee las alturas y los colores que saca
`ProbarTerreno alturas` (las mismas clases que el generador) y dibuja lo que veria una camara.

    java -cp /tmp/pt ProbarTerreno alturas /tmp/a.bin X0 Z0 LADO [PASO]
    python3 tools/mapa/vista_juego.py /tmp/a.bin --cam X Z ALTO --mira X Z --salida vista.png [--abajo 0.5]

ALTO: sobre el suelo (si es < 1000) o una altura de verdad (si es mayor).
"""
import argparse
import math
import struct

import numpy as np
from PIL import Image
from scipy import ndimage as nd


def leer(ruta):
    with open(ruta, "rb") as f:
        n, x0, z0, paso = struct.unpack(">iiii", f.read(16))
        d = np.frombuffer(f.read(), dtype=[("h", ">f4"), ("c", ">i4")])
    h = d["h"].astype(np.float32).reshape(n, n)
    c = d["c"].astype(np.int64).reshape(n, n)
    rgb = np.stack([(c >> 16) & 255, (c >> 8) & 255, c & 255], -1).astype(np.float32)
    return h, rgb, x0, z0, paso


def vista(h, rgb, x0, z0, paso, cam, mira, ojo, abajo=0.5, W=1280, H=720, fov=70.0, niebla=4000.0):
    n = h.shape[0]

    def muestra(a, X, Z, orden=1):
        return nd.map_coordinates(a, [(Z - z0) / paso, (X - x0) / paso], order=orden, mode="nearest")

    cx, cz = cam
    h_cam = float(ojo) if ojo > 1000 else float(muestra(h, np.array([cx]), np.array([cz]))[0]) + ojo
    yaw = math.atan2(mira[1] - cz, mira[0] - cx)
    dx, dz = math.cos(yaw), math.sin(yaw)
    rx, rz = -dz, dx
    t = math.tan(math.radians(fov / 2))
    f = (W / 2) / t
    horizonte = H * abajo
    dmax = n * paso * 1.5
    ds = []
    d = 2.0
    while d < dmax:
        ds.append(d)
        d += max(paso * 0.5, d * 0.003)
    ds = np.array(ds, np.float32)
    u = np.linspace(-1, 1, W, dtype=np.float32)
    X = cx + ds[:, None] * (dx + u[None, :] * t * rx)
    Z = cz + ds[:, None] * (dz + u[None, :] * t * rz)
    fuera = ((X - x0) / paso < 0) | ((X - x0) / paso > n - 1) | ((Z - z0) / paso < 0) | ((Z - z0) / paso > n - 1)
    alt = muestra(h, X, Z, 0)
    alt[fuera] = -1e4
    Y = horizonte - (alt - h_cam) / ds[:, None] * f
    col = np.stack([muestra(rgb[..., k], X, Z, 0) for k in range(3)], -1)
    # la luz: la pendiente hacia el sol (noroeste)
    gx = muestra(np.gradient(h, axis=1), X, Z, 1)
    gz = muestra(np.gradient(h, axis=0), X, Z, 1)
    luz = np.clip(1 + (-gx - gz) * 0.35 / paso, 0.55, 1.3)
    col = col * luz[..., None]
    aire = np.array([200, 212, 226], np.float32)
    nb = (1 - np.exp(-ds / niebla)).astype(np.float32)
    cm = np.minimum.accumulate(Y, axis=0)
    img = np.zeros((H, W, 3), np.float32)
    filas = np.arange(H, dtype=np.float32) + 0.5
    cy_ = (np.linspace(0, 1, H)[:, None] ** 0.7)
    cielo = (np.array([96, 138, 196]) * (1 - cy_) + np.array([214, 226, 238]) * cy_).astype(np.float32)
    for j in range(W):
        s_ = np.searchsorted(-cm[:, j], -filas, side="left")
        ok = s_ < len(ds)
        si = s_[ok]
        c_ = col[si, j].copy()
        # las paredes (lo que queda por debajo de la cima de su paso): mas oscuras
        pared = filas[ok] - Y[si, j] > 1.0
        c_[pared] *= 0.72
        n_ = nb[si][:, None]
        img[ok, j] = c_ * (1 - n_) + aire * n_
        img[~ok, j] = cielo[~ok, 0] if cielo.ndim == 3 else cielo[np.nonzero(~ok)[0]]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("datos")
    ap.add_argument("--cam", nargs=3, type=float, required=True)
    ap.add_argument("--mira", nargs=2, type=float, required=True)
    ap.add_argument("--abajo", type=float, default=0.5)
    ap.add_argument("--niebla", type=float, default=4000.0)
    ap.add_argument("--ancho", type=int, default=1280)
    ap.add_argument("--salida", default="/tmp/vista_juego.png")
    a = ap.parse_args()
    h, rgb, x0, z0, paso = leer(a.datos)
    im = vista(h, rgb, x0, z0, paso, (a.cam[0], a.cam[1]), tuple(a.mira), a.cam[2], a.abajo, W=a.ancho,
               H=int(a.ancho * 0.5625), niebla=a.niebla)
    im.save(a.salida)
    print(a.salida, im.size)
