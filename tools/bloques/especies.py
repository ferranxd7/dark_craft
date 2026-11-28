"""El pintor de los arboles nuevos (parte 8n), a N x N (los tamanos, en pixeles de diseno de 64 por `E`): lo que no tenian
`arboles.py` ni `terreno.py`.

- lloron(): las ramas que cuelgan del sauce (lo que cuelga, forma G): ramitas finas con hojas estrechas a los lados.
- agata() y testa_petrificada(): la madera petrificada (la veta hecha piedra, de bandas de agata; el corte con sus anillos
  de colores y un hueco con cristales de cuarzo).
- vena(): las venas que relucen en los surcos de una corteza (el arbol aureo, la penumbra).
- seta_sombrero(), seta_motas(), seta_laminas(), seta_laminas_luz(), seta_pie_lado() y seta_pie_tapa(): las setas
  gigantes de las Simas de Umbria.
"""
import math

import numpy as np

import pintor as P
import arboles as A
from madera import ruido_estirado
from pintor import E, Lienzo, N, ruido


def _color(rampa, v, a=255):
    return np.concatenate([rampa.pintar(np.array([[float(np.clip(v, 0, 1))]]), 0)[0, 0], [a]])


def lloron(semilla, rama, hoja, punta=False, n=N):
    """Las ramas que cuelgan del sauce: ramitas finas que bajan casi rectas con hojas estrechas que cuelgan a los dos lados
    (mas claras las de fuera). Las del de en medio siguen de arriba abajo (las hojas que salen por abajo entran por
    arriba); en la punta, cada ramita acaba a su largo. Las ramitas son las mismas en los dos (sus datos se sacan antes)."""
    rng = np.random.default_rng(semilla)
    img = np.zeros((n, n, 4))
    cuantas = 9
    datos = [((k + rng.uniform(0.15, 0.85)) * n / cuantas, rng.uniform(0.5, 1.5) * E, rng.uniform(0, 2 * math.pi),
              rng.uniform(16 * E, n - 6 * E), rng.uniform(-0.06, 0.06)) for k in range(cuantas)]
    for k, (x0, amp, fase, hasta, tono) in enumerate(datos):
        largo = n if not punta else hasta
        rk = np.random.default_rng(semilla * 31 + k)

        def xx(y):
            return x0 + amp * math.sin(2 * math.pi * y / n + fase)
        for y in range(int(largo)):
            img[y, int(xx(y)) % n] = _color(rama, 0.32 + tono + 0.08 * math.sin(y * 0.7))
        y, lado = rk.uniform(0, 3 * E), 1
        while y < largo:
            ang = math.pi / 2 - lado * rk.uniform(0.25, 0.65)
            cx, cy = xx(y) + lado * 1.2 * E, y + 2.0 * E
            if not (punta and cy > largo - 1.5 * E):
                A._hoja(img, cx, cy, ang, rk.uniform(2.6, 4.0), rk.uniform(0.7, 1.0), hoja,
                        0.42 + tono + rk.uniform(-0.12, 0.16) + 0.06 * lado, n, nervio=False)
            y += rk.uniform(1.4, 2.6) * E
            lado = -lado
    return img


def agata(semilla, borde=None, n=N):
    """Madera petrificada pulida: la veta hecha piedra (bandas de agata a lo largo que se ondulan; de la semilla comun:
    siguen de un bloque al otro), puntitos de cuarzo (de la variante, dentro) y una raya de brillo del pulido."""
    comun = semilla if borde is None else borde
    L = Lienzo(n)
    L.piedra[:] = 0
    vet = ruido_estirado(comun + 1, 8, 1, octavas=3)
    w = ruido(comun + 2, base=4, octavas=2)
    onda = np.sin(2 * np.pi * (vet * 6 + 0.8 * w))
    # bandas finas de borde neto (agata), con una linea fina de cuarzo donde cambia de banda
    L.v = 0.5 + 0.24 * np.sign(onda) * np.abs(onda) ** 0.6 + 0.10 * (vet - 0.5) + 0.05 * (ruido(comun + 3, base=16, octavas=2) - 0.5)
    L.v = np.where(np.abs(onda) < 0.06, 0.92, L.v)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    raya = np.abs(((xs + 2 * ys) / (24 * E)) % 1.0 - 0.5) < 0.03
    L.v = np.where(raya, L.v + 0.10, L.v)
    rng = np.random.default_rng(semilla + 7)
    for _ in range(22 * E):
        x, y = int(rng.integers(3 * E, n - 3 * E)), int(rng.integers(3 * E, n - 3 * E))
        L.v[y, x] = 0.97
    return L


def testa_petrificada(semilla, n=N):
    """El corte de un tronco de piedra: los anillos de colores (de `arboles.testa`), el aro de corteza de piedra y, en el
    centro, un hueco con cristales de cuarzo. Devuelve el lienzo (con `L.corteza`) y la mascara de los cristales con su
    luz."""
    L = A.testa(semilla, base=0.55, n=n)
    rng = np.random.default_rng(semilla + 11)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    cx, cy = n / 2, n / 2
    d = np.hypot(xs - cx, ys - cy)
    hueco = d < 5.0 * E
    L.v = np.where(hueco & (d >= 4.0 * E), 0.12, L.v)
    cris = np.zeros((n, n), dtype=bool)
    luz = np.zeros((n, n))
    for _ in range(9):
        a = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(1.5, 3.6) * E
        px, py = cx + r0 * math.cos(a), cy + r0 * math.sin(a)
        # un cristalito: un rombo que apunta hacia el centro
        dx, dy = xs - px, ys - py
        u = (dx * math.cos(a) + dy * math.sin(a))
        v = (-dx * math.sin(a) + dy * math.cos(a))
        rombo = (np.abs(u) / (1.6 * E) + np.abs(v) / (0.9 * E)) < 1
        cris |= rombo & hueco
        luz = np.where(rombo, 0.55 + 0.4 * (v < 0) - 0.2 * (u > 0), luz)
    L.v = np.where(hueco & ~cris & (d < 4.0 * E), 0.08, L.v)
    return L, cris, luz


def vena(L, semilla, cuanto=0.3, n=N):
    """Las venas que relucen: trozos de los surcos de una corteza (`L.surco`), a manchas largas (mascara)."""
    trozos = ruido_estirado(semilla + 51, 8, 2, octavas=2) > (1.0 - cuanto)
    return L.surco & trozos


# ------------------------------------------------------------------ las setas gigantes de las Simas

def seta_sombrero(semilla, n=N):
    """El sombrero de una seta gigante por fuera: liso, con una red de celdas apenas marcada y el color que va y viene."""
    rng = np.random.default_rng(semilla)
    pts = rng.uniform(0, n, (22, 2))
    d1, d2, idx = P._voronoi(pts, n)
    L = Lienzo(n)
    L.v = 0.42 + 0.10 * (ruido(semilla + 1, base=4, octavas=3) - 0.5) + 0.06 * np.clip((d2 - d1) / (6 * E), 0, 1)
    L.v = np.where((d2 - d1) < 0.8 * E, L.v - 0.08, L.v)
    L.piedra = idx
    return L


def seta_motas(semilla, rampa, n=N):
    """Lo que reluce del sombrero (rgba; lo demas transparente): motas redondas que brillan, mas claras en medio, y algun
    puntito suelto. Se repiten por los cuatro lados."""
    rng = np.random.default_rng(semilla + 5)
    img = np.zeros((n, n, 4))
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    for _ in range(11):
        cx, cy = rng.uniform(0, n, 2)
        r = rng.uniform(2.0, 4.6) * E
        dx = (xs - cx + n / 2) % n - n / 2
        dy = (ys - cy + n / 2) % n - n / 2
        d = np.hypot(dx * (1 + 0.15 * math.sin(cx)), dy)
        m = d < r
        v = 0.95 - 0.4 * (d / r) ** 2 - 0.1 * (dx + dy) / (2 * r)
        rgb = rampa.pintar(v, 0.4)
        img[m, :3] = rgb[m]
        img[m, 3] = 255
    for _ in range(30 * E):
        x, y = int(rng.integers(0, n)), int(rng.integers(0, n))
        img[y, x, :3] = rampa.c[-1]
        img[y, x, 3] = 255
    return img


def seta_laminas(semilla, n=N):
    """Las laminas de debajo del sombrero: laminas finas paralelas (cada 3 pixeles de diseno) que ondulan un poco, la
    cara de cada una con su luz y el hueco entre ellas oscuro (`L.hueco`)."""
    L = Lienzo(n)
    L.piedra[:] = 0
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    w = ruido(semilla + 1, base=2, octavas=2)
    fase = (xs / (3.0 * E) + 1.5 * (w - 0.5)) % 1.0
    L.v = 0.55 + 0.18 * np.cos(2 * np.pi * fase) + 0.05 * (ruido(semilla + 2, base=16, octavas=2) - 0.5)
    L.hueco = (fase > 0.42) & (fase < 0.62)
    L.v = np.where(L.hueco, 0.12, L.v)
    return L


def seta_laminas_luz(semilla, rampa, n=N):
    """Lo que reluce entre las laminas (rgba): el fondo de cada hueco, a trozos."""
    L = seta_laminas(semilla, n)
    img = np.zeros((n, n, 4))
    trozos = ruido_estirado(semilla + 9, 2, 8, octavas=2) > 0.45
    m = L.hueco & trozos
    rgb = rampa.pintar(0.55 + 0.4 * ruido(semilla + 10, base=8, octavas=2), 0.4)
    img[m, :3] = rgb[m]
    img[m, 3] = 255
    return img


def seta_pie_lado(semilla, n=N):
    """El pie de una seta gigante: fibras a lo largo, palido, con escamas que se levantan y algun anillo."""
    rng = np.random.default_rng(semilla)
    L = Lienzo(n)
    L.piedra[:] = 0
    fib = ruido_estirado(semilla + 1, 16, 1, octavas=3)
    L.v = 0.58 + 0.10 * (fib - 0.5) + 0.05 * (ruido(semilla + 2, base=8, octavas=2) - 0.5)
    for _ in range(12):
        x, y = int(rng.integers(2 * E, n - 4 * E)), int(rng.integers(2 * E, n - 4 * E))
        ancho = int(rng.integers(2, 4)) * E
        L.v[y:y + E, x:x + ancho] += 0.07
        L.v[y + E:y + 2 * E, x:x + ancho] -= 0.06
    ys = np.mgrid[0:n, 0:n][0] + 0.5
    anillo = np.abs((ys / n * 2) % 1.0 - 0.3) < 0.02
    L.v = np.where(anillo, L.v - 0.12, L.v)
    return L


def seta_pie_tapa(semilla, n=N):
    """El corte del pie: la carne palida con fibras que salen del centro y el aro de la piel por fuera."""
    L = Lienzo(n)
    L.piedra[:] = 0
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    a = np.arctan2(ys - n / 2, xs - n / 2)
    d = np.hypot(xs - n / 2, ys - n / 2)
    L.v = 0.64 + 0.04 * np.sin(a * 40) * np.clip(d / (20 * E), 0, 1) + 0.05 * (ruido(semilla + 1, base=8, octavas=2) - 0.5)
    borde = np.minimum(np.minimum(xs, n - xs), np.minimum(ys, n - ys))
    L.v = np.where(borde < 3 * E, 0.42 + 0.1 * ruido(semilla + 2, base=16, octavas=2), L.v)
    L.v = np.where((borde >= 3 * E) & (borde < 4 * E), L.v - 0.1, L.v)
    return L
