"""Los dibujos del cielo de las Tierras Veladas (fase 2, parte 9e): el sol, la luna (sus ocho fases), el resplandor (para
el halo del sol y del arbol aureo) y el remolino del Paramo Carmesi. Los usa `client/mapa/Cielo.java` (el cielo pintado sin
shaders). La silueta del arbol aureo de lejos la saca `ProbarTerreno silueta` (sale de la geometria del arbol).

    python3 tools/mapa/cielo.py
"""
import os

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
DESTINO = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft", "textures", "environment")


def _ruido(rng, n, base, octavas=4):
    total = np.zeros((n, n))
    amp, suma = 1.0, 0.0
    for o in range(octavas):
        f = base * 2 ** o
        g = rng.random((f + 1, f + 1))
        g[-1, :] = g[0, :]
        g[:, -1] = g[:, 0]
        t = np.linspace(0, f, n, endpoint=False)
        i0 = np.floor(t).astype(int)
        fr = t - i0
        fr = fr * fr * (3 - 2 * fr)
        a = g[np.ix_(i0, i0)]
        b = g[np.ix_(i0, i0 + 1)]
        c = g[np.ix_(i0 + 1, i0)]
        d = g[np.ix_(i0 + 1, i0 + 1)]
        total += amp * ((a * (1 - fr[None, :]) + b * fr[None, :]) * (1 - fr[:, None])
                        + (c * (1 - fr[None, :]) + d * fr[None, :]) * fr[:, None])
        suma += amp
        amp *= 0.5
    return total / suma


def guardar(nombre, rgba):
    os.makedirs(DESTINO, exist_ok=True)
    Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(DESTINO, nombre + ".png"))


def sol(n=128):
    """El disco blanco y caliente con su corona (se dibuja sumando luz: lo transparente no suma nada)."""
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    d = np.hypot(xs - n / 2, ys - n / 2) / (n / 2)
    disco = np.clip((0.30 - d) / 0.02, 0, 1)
    corona = np.clip(1 - d, 0, 1) ** 3.2
    a = np.clip(disco + 0.55 * corona, 0, 1)
    rgb = np.dstack([np.full((n, n), 255.0), 244 - 30 * (1 - disco), 214 - 70 * (1 - disco)])
    return np.dstack([rgb, 255 * a])


def resplandor(n=64):
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    d = np.hypot(xs - n / 2, ys - n / 2) / (n / 2)
    a = np.clip(1 - d, 0, 1) ** 2.2
    return np.dstack([np.full((n, n), 255.0)] * 3 + [255 * a])


def luna(n=64):
    """Las ocho fases (4 x 2, como las del juego): el disco con mares y crateres, y la sombra de cada fase."""
    rng = np.random.default_rng(9301)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    u, v = (xs - n / 2) / (n * 0.36), (ys - n / 2) / (n * 0.36)
    r2 = u * u + v * v
    dentro = r2 < 1
    w = np.sqrt(np.clip(1 - r2, 0, 1))
    mares = _ruido(rng, n, 3, 4)
    luz = 0.78 + 0.18 * w - 0.32 * np.clip((mares - 0.5) * 3, 0, 1)
    for _ in range(14):
        cx, cy, rr = rng.uniform(-0.75, 0.75), rng.uniform(-0.75, 0.75), rng.uniform(0.05, 0.16)
        dd = np.hypot(u - cx, v - cy) / rr
        luz -= 0.12 * np.clip(1 - dd, 0, 1) * (dd > 0.55)
        luz += 0.08 * np.clip(1 - np.abs(dd - 1) * 6, 0, 1) * ((u - cx) + (v - cy) < 0)
    hoja = np.zeros((n * 2, n * 4, 4))
    for f in range(8):
        # la parte iluminada: de llena (0) a nueva (4) y vuelta; el terminador es una elipse
        ang = f / 8 * 2 * np.pi
        x_term = np.cos(ang) * np.sqrt(np.clip(1 - v * v, 0, 1))
        # menguante (1-3): la luz a la izquierda; creciente (5-7): a la derecha
        lit = u <= x_term if f <= 4 else u >= -x_term
        brillo = np.where(lit, luz, 0.10 + 0.04 * luz)
        a = np.where(dentro, 255, 0) * np.clip((1 - r2) * 12, 0, 1)
        rgb = np.dstack([235 * brillo, 238 * brillo, 245 * brillo])
        fila, col = f // 4, f % 4
        hoja[fila * n:(fila + 1) * n, col * n:(col + 1) * n] = np.dstack([rgb, a])
    return hoja


def remolino(n=256):
    """Las nubes del Paramo Carmesi que giran sobre la cabeza: brazos en espiral deshilachados, y el ojo en medio."""
    rng = np.random.default_rng(9311)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    x, y = (xs - n / 2) / (n / 2), (ys - n / 2) / (n / 2)
    r = np.hypot(x, y)
    th = np.arctan2(y, x)
    ruido = _ruido(rng, n, 4, 5)
    fino = _ruido(rng, n, 16, 3)
    brazos = 0.5 + 0.5 * np.cos(3 * (th + 2.8 * np.log(r + 0.05)) + 3.0 * (ruido - 0.5))
    nube = np.clip((brazos - 0.35) * 1.8, 0, 1) * (0.6 + 0.6 * fino)
    borde = np.clip((1 - r) / 0.35, 0, 1) * np.clip((r - 0.06) / 0.1, 0, 1)
    a = np.clip(nube * borde, 0, 1)
    rojo = 0.55 + 0.45 * fino
    rgb = np.dstack([200 * rojo + 40, 46 * rojo + 10, 38 * rojo + 12])
    return np.dstack([rgb, 210 * a])


if __name__ == "__main__":
    guardar("sol", sol())
    guardar("resplandor", resplandor())
    guardar("luna", luna())
    guardar("remolino", remolino())
    print("cielo: sol, resplandor, luna, remolino")
