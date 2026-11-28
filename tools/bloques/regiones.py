"""El pintor de las regiones (parte 8m): lo que pide el terreno de cada region de las Tierras Veladas y no habia, a N x N
(los tamanos, en pixeles de diseno de 64 por `E`, como en `pintor.py`).

Como en `terreno.py`: en el terreno hay muchos bloques iguales seguidos, asi que nada de formas grandes dentro de un
bloque, y lo que cae cerca del borde sale de la semilla comun `borde` (casa con el bloque de al lado aunque sea otra
variante); lo de la variante, solo dentro (`_repartir`).

- estratos(): roca en capas (las paredes de las Gargantas de Hiel): bandas de la semilla comun con su canto de luz, laminas,
  estratificacion cruzada y picaduras.
- costra() y bellotas(): la sal y las bellotas de mar de la roca de la costa (Agujas de Cefiro).
- escoria(), obsidiana(), costra_lava() y vetas_lava(): lo del volcan (Monte Fragua).
- nodulos(), vetas_mena() y liquenes(): pedernal, menas y liquenes.
- glaciar(): hielo azul de glaciar, opaco (Cumbres de Nevermar).
- arcilla(), conchas(), burbujas(), neviza(), cristalitos() e hifas(): lo de los suelos.
- plantas (rgba): brezo(), trebol(), espigas(), cardo(), eneas(), prado(), flores_en_matorral(); del agua, nenufares() y
  lenteja(); lo que cuelga, conos() (carambanos y estalactitas).
"""
import math

import numpy as np

import pintor as P
import terreno as T
from pintor import E, Lienzo, N, ruido


# ------------------------------------------------------------------ ayudas

def _repartir(semilla, comun, cuantos, margen, n=N):
    """`cuantos` puntos: los que caen a menos de `margen` del borde salen de la semilla comun (iguales en todas las
    variantes); los de dentro, de la variante (y siempre dentro)."""
    rb = np.random.default_rng(comun)
    rng = np.random.default_rng(semilla * 7919 + 17)
    pts, de_comun = [], []
    for p in rb.uniform(0, n, (cuantos, 2)):
        if min(p[0], n - p[0], p[1], n - p[1]) < margen:
            pts.append(p)
            de_comun.append(True)
        else:
            pts.append(rng.uniform(margen, n - margen, 2))
            de_comun.append(False)
    return np.array(pts), np.array(de_comun)


def _elegir(de_comun, comun, semilla, fn):
    """Un dato por punto: el de la semilla comun para los del borde y el de la variante para los de dentro."""
    a = fn(np.random.default_rng(comun + 101), len(de_comun))
    b = fn(np.random.default_rng(semilla * 31 + 7), len(de_comun))
    return np.where(de_comun, a, b)


_MALLA = {}


def _xy(n=N):
    if n not in _MALLA:
        ys, xs = np.mgrid[0:n, 0:n] + 0.5
        _MALLA[n] = (xs, ys)
    return _MALLA[n]


def _dxy(cx, cy, n=N):
    """Lo que hay de cada pixel a (cx, cy) sobre el toro (lo que sale por un lado entra por el otro)."""
    xs, ys = _xy(n)
    return (xs - cx + n / 2) % n - n / 2, (ys - cy + n / 2) % n - n / 2


def _color(rampa, v, a=255):
    return np.concatenate([rampa.pintar(np.array([[float(np.clip(v, 0, 1))]]), 0)[0, 0], [a]])


def _en(pts, t):
    """El punto a una fraccion t de una linea quebrada."""
    k = min(len(pts) - 2, int(t * (len(pts) - 1)))
    f = t * (len(pts) - 1) - k
    (x0, y0), (x1, y1) = pts[k], pts[k + 1]
    return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f


def _disco(img, cx, cy, r, color, n=N):
    """Un disco de pixeles (rgba) con su luz: color(luz) con luz de 0 a 1 (arriba a la izquierda, mas)."""
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            if 0 <= x < n and 0 <= y < n:
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                if dx * dx + dy * dy <= r * r:
                    img[y, x] = color(0.5 - 0.5 * (dx + dy) / (2 * max(r, 0.5)))


# ------------------------------------------------------------------ rocas

def estratos(semilla, borde=None, base=0.55, n=N):
    """Roca en capas (las gargantas): bandas de 3 a 12 pixeles de diseno de la semilla comun (siguen de un bloque al otro
    y se repiten de arriba abajo), cada una con su tono; el canto de arriba con luz (la capa sale un poco) y el de abajo
    con su sombra; dentro, grano, laminas finas y, en algunas capas gruesas, estratificacion cruzada (lineas inclinadas
    que dan una vuelta entera de un lado al otro del bloque); y picaduras de la variante."""
    comun = semilla if borde is None else borde
    rb = np.random.default_rng(comun)
    L = Lienzo(n)
    xs, ys = _xy(n)
    w = ruido(comun + 1, base=2, octavas=3)
    yy = (ys + 4 * E * (w - 0.5)) % n
    cortes = [0]
    while cortes[-1] < n:
        cortes.append(cortes[-1] + int(rb.integers(3, 13)) * E)
    if len(cortes) > 2 and n - cortes[-2] < 3 * E:
        cortes.pop(-2)
    cortes[-1] = n
    cortes = np.array(cortes)
    capa = np.clip(np.searchsorted(cortes[1:], yy, side="right"), 0, len(cortes) - 2)
    altos = np.diff(cortes)
    inicio = cortes[:-1]
    k = len(altos)
    tonos = base + rb.normal(0, 0.075, k)
    sale = rb.random(k)
    pos = yy - inicio[capa]
    alto = altos[capa]
    L.v = tonos[capa] + 0.06 * (ruido(comun + 2, base=16, octavas=2) - 0.5) + 0.05 * (ruido(comun + 3, base=4, octavas=3) - 0.5)
    L.v = np.where(pos < E, L.v + 0.08 + 0.07 * sale[capa], L.v)
    L.v = np.where(pos > alto - E, L.v - 0.10 - 0.07 * sale[capa], L.v)
    lam = (np.floor(pos / E).astype(int) % 3 == 1) & (alto >= 6 * E) & (pos > E) & (pos < alto - E)
    L.v = np.where(lam, L.v - 0.025, L.v)
    cruz = rb.random(k) < 0.4
    vueltas = rb.integers(6, 15, k) * np.where(rb.random(k) < 0.5, -1, 1)
    pend = vueltas * 3.0 * E / n
    fase = ((xs * pend[capa] + pos) / (3.0 * E)) % 1.0
    linea = cruz[capa] & (alto >= 8 * E) & (fase < 0.22) & (pos > E) & (pos < alto - E)
    L.v = np.where(linea, L.v - 0.045, L.v)
    rng = np.random.default_rng(semilla + 5)
    g = rng.random((n, n))
    L.v = np.where(g < 0.04, L.v + 0.07, L.v)
    L.v = np.where(g > 0.965, L.v - 0.07, L.v)
    for _ in range(9):
        r = rng.uniform(0.8, 1.9) * E
        cx, cy = rng.uniform(4 * E, n - 4 * E, 2)
        dx, dy = xs - cx, ys - cy
        dentro = np.hypot(dx, dy) < r
        L.v = np.where(dentro, 0.12 + 0.12 * np.clip((dx + dy) / (2 * r) + 0.5, 0, 1), L.v)
    L.piedra = capa
    return L


def costra(semilla, borde=None, cuanto=0.4, n=N):
    """Mascara (0-1) de una costra a manchas (la sal de la roca del mar): manchas grandes de la comun y borde fino."""
    comun = semilla if borde is None else borde
    m = 0.78 * ruido(comun + 41, base=4, octavas=3) + 0.22 * ruido(semilla + 42, base=16, octavas=2)
    return np.clip((m - (1.0 - cuanto)) * 6 + 0.5, 0, 1)


def bellotas(L, semilla, borde=None, grupos=4, n=N):
    """Bellotas de mar en grupos: un cono con su luz y el agujero oscuro en medio (pinta en L.v; devuelve la mascara)."""
    comun = semilla if borde is None else borde
    pts, dc = _repartir(semilla, comun + 3, grupos, 10 * E, n)
    m = np.zeros((n, n), dtype=bool)
    for (gx, gy), c in zip(pts, dc):
        r2 = np.random.default_rng((comun if c else semilla) + int(gx * 7 + gy * 13))
        for _ in range(int(r2.integers(4, 9))):
            r = r2.uniform(1.2, 2.4) * E
            cx, cy = gx + r2.normal(0, 4 * E), gy + r2.normal(0, 4 * E)
            if not c:
                cx, cy = np.clip(cx, r + E, n - r - E), np.clip(cy, r + E, n - r - E)
            dx, dy = _dxy(cx, cy, n)
            d = np.hypot(dx, dy)
            cono = d < r
            L.v = np.where(cono, 0.64 - 0.24 * (dx + dy) / (2 * r) - 0.10 * d / r, L.v)
            L.v = np.where(d < r * 0.38, 0.10, L.v)
            m |= cono
    return m


def escoria(semilla, borde=None, n=N):
    """Escoria volcanica: roca oscura llena de burbujas de gas (cada agujero, con la pared de abajo a la derecha alumbrada
    y la de arriba en sombra) y manchas rojizas de oxido (`L.roja`)."""
    comun = semilla if borde is None else borde
    L = T.roca(semilla, borde=borde, celdas=30, base=0.46, varia=0.06, grietas=0.12)
    pts, dc = _repartir(semilla, comun + 5, 70, 4 * E, n)
    radios = _elegir(dc, comun, semilla, lambda r, k: r.uniform(0.6, 2.4, k) * E)
    for (cx, cy), r in zip(pts, radios):
        dx, dy = _dxy(cx, cy, n)
        d = np.hypot(dx, dy)
        dentro = d < r
        L.v = np.where(dentro, 0.05 + 0.16 * np.clip((dx + dy) / (2 * r) + 0.5, 0, 1) * (d / r), L.v)
        L.v = np.where((d >= r) & (d < r + E) & (dx + dy > 0), L.v + 0.05, L.v)
    L.roja = np.clip((ruido(comun + 7, base=4, octavas=3) - 0.64) * 5, 0, 1)
    return L


def obsidiana(semilla, borde=None, n=N):
    """Obsidiana: vidrio volcanico negro en facetas planas (cada una mas clara hacia donde mira), las ondas de la fractura
    concoidea alrededor de cada golpe, los filos claros y algun brillo de espejo."""
    comun = semilla if borde is None else borde
    pts, dc = _repartir(semilla, comun + 9, 11, 10 * E, n)
    d1, d2, idx = P._voronoi(pts, n)
    tono = _elegir(dc, comun, semilla, lambda r, q: r.normal(0, 0.05, q)) + 0.22
    ang = _elegir(dc, comun, semilla, lambda r, q: r.uniform(0, 2 * np.pi, q))
    xs, ys = _xy(n)
    dx = (xs - pts[:, 0][idx] + n / 2) % n - n / 2
    dy = (ys - pts[:, 1][idx] + n / 2) % n - n / 2
    plano = (np.cos(ang)[idx] * dx + np.sin(ang)[idx] * dy) / (16 * E)
    L = Lienzo(n)
    L.v = tono[idx] + 0.10 * plano + 0.03 * (ruido(comun + 2, base=8, octavas=2) - 0.5)
    r = np.hypot(dx, dy)
    L.v += 0.035 * np.sin(r / (2.4 * E) * 2 * np.pi) * np.clip(1 - r / (18 * E), 0, 1)
    # rayas de brillo de espejo en lo que mira a la luz (en diagonal, como el reflejo en un vidrio)
    raya = (np.abs(((xs + ys) / (9 * E) + 0.6 * (ruido(comun + 5, base=4, octavas=2) - 0.5)) % 1.0 - 0.5) < 0.05)
    L.v = np.where(raya & (plano > 0.2), L.v + 0.30, L.v)
    brillo = (plano > 0.55) & (ruido(semilla + 3, base=16, octavas=1) > 0.78)
    L.v = np.where(brillo, 0.88, L.v)
    filo = (d2 - d1) < 0.8 * E
    L.v = np.where(filo, np.where(plano > 0, 0.62, 0.10), L.v)
    L.piedra = idx
    return L


def costra_lava(semilla, n=N):
    """Lava enfriada: placas de costra negra (cada una con su bulto y arrugas de cuerda) y, entre ellas, las grietas por
    donde se ve la lava. Devuelve el lienzo y el ancho de cada pixel hasta el filo de su placa (las grietas: < 1,6 E)."""
    rng = np.random.default_rng(semilla)
    pts = rng.uniform(0, n, (16, 2))
    d1, d2, idx = P._voronoi(pts, n)
    g = d2 - d1
    h = np.clip(g / (7 * E), 0, 1) ** 0.5
    L = Lienzo(n)
    L.v = 0.42 + 0.18 * np.clip(P.luz_de(h) * 3, -1, 1) + 0.08 * h
    L.v += 0.04 * np.sin(d1 / (1.6 * E) * 2 * np.pi) + 0.06 * (ruido(semilla + 1, base=8, octavas=3) - 0.5)
    L.v = np.where(g < 1.6 * E, 0.04, L.v)
    L.v = np.where((g >= 1.6 * E) & (g < 2.4 * E), L.v - 0.10, L.v)
    L.piedra = idx
    return L, g


def vetas_lava(semilla, rampa, n=N):
    """Lo que brilla de la lava enfriada (rgba; lo demas, transparente): las grietas entre las placas, el centro casi
    blanco y los filos rojos, y algun poro encendido."""
    _, g = costra_lava(semilla, n)
    img = np.zeros((n, n, 4))
    v = 0.98 - 0.45 * np.clip(g / (1.6 * E), 0, 1) + 0.06 * (ruido(semilla + 4, base=8, octavas=2) - 0.5)
    rgb = rampa.pintar(v, 0.5)
    dentro = g < 1.6 * E
    img[dentro, :3] = rgb[dentro]
    img[dentro, 3] = 255
    rng = np.random.default_rng(semilla + 9)
    for _ in range(14):
        cx, cy = rng.uniform(0, n, 2)
        if g[int(cy) % n, int(cx) % n] < 4 * E:
            continue
        _disco(img, cx, cy, rng.uniform(0.5, 1.0) * E, lambda l: _color(rampa, 0.55 + 0.2 * l), n)
    return img


def nodulos(semilla, cuantos=5, radio=(2.0, 4.0), n=N):
    """Nodulos redondeados de contorno irregular (pedernal, menas), solo dentro (de la variante): la mascara y su luz (un
    bulto con su luz de arriba a la izquierda)."""
    rng = np.random.default_rng(semilla + 71)
    xs, ys = _xy(n)
    m = np.zeros((n, n), dtype=bool)
    luz = np.zeros((n, n))
    for _ in range(cuantos):
        r = rng.uniform(*radio) * E
        cx, cy = rng.uniform(r * 1.4 + 2 * E, n - r * 1.4 - 2 * E, 2)
        dx, dy = xs - cx, ys - cy
        a = np.arctan2(dy, dx)
        rr = r * (1 + 0.18 * np.sin(3 * a + rng.uniform(0, 6)) + 0.10 * np.sin(5 * a + rng.uniform(0, 6)))
        d = np.hypot(dx, dy)
        dentro = d < rr
        luz = np.where(dentro, 0.55 - 0.35 * (dx + dy) / (2 * rr) + 0.1 * np.clip(1 - d / rr, 0, 1), luz)
        m |= dentro
    return m, luz


def vetas_mena(semilla, cuantas=3, n=N):
    """Vetas finas que se ramifican (el oro en la roca), solo dentro: la mascara."""
    rng = np.random.default_rng(semilla + 73)
    m = np.zeros((n, n), dtype=bool)

    def veta(x, y, ang, largo, grueso, nivel):
        for _ in range(int(largo)):
            xi, yi = int(x), int(y)
            if 3 * E <= xi < n - 3 * E and 3 * E <= yi < n - 3 * E:
                m[yi:yi + grueso, xi:xi + grueso] = True
            ang += rng.normal(0, 0.35)
            x += math.cos(ang)
            y += math.sin(ang)
            if nivel < 2 and rng.random() < 0.03:
                veta(x, y, ang + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), largo * 0.4, max(1, grueso - 1), nivel + 1)

    for _ in range(cuantas):
        veta(rng.uniform(10 * E, n - 10 * E), rng.uniform(10 * E, n - 10 * E), rng.uniform(0, 2 * math.pi),
             rng.uniform(14, 26) * E, E, 0)
    return m


def liquenes(semilla, borde=None, cuantos=26, n=N):
    """Rosetas de liquen de tres colores: lobuladas, el borde vivo y claro y el centro viejo y mas oscuro. Devuelve que
    color hay en cada pixel (-1 nada) y su luz."""
    comun = semilla if borde is None else borde
    pts, dc = _repartir(semilla, comun + 13, cuantos, 8 * E, n)
    color = _elegir(dc, comun, semilla, lambda r, q: r.integers(0, 3, q))
    radio = _elegir(dc, comun, semilla, lambda r, q: r.uniform(0.9, 3.0, q) * E)
    fase = _elegir(dc, comun, semilla, lambda r, q: r.uniform(0, 6.28, q))
    lob = _elegir(dc, comun, semilla, lambda r, q: r.integers(5, 9, q))
    cual = -np.ones((n, n), dtype=int)
    luz = np.zeros((n, n))
    for (cx, cy), c, r, f, k in zip(pts, color, radio, fase, lob):
        dx, dy = _dxy(cx, cy, n)
        a = np.arctan2(dy, dx)
        d = np.hypot(dx, dy)
        rr = r * (1 + 0.10 * np.sin(k * a + f) + 0.14 * np.sin(2 * a + 1.7 * f) + 0.08 * np.sin(3 * a - f))
        dentro = d < rr
        cual = np.where(dentro, c, cual)
        luz = np.where(dentro, 0.42 + 0.38 * (d / rr) ** 2 - 0.12 * (dx + dy) / (2 * rr), luz)
    return cual, luz


def glaciar(semilla, borde=None, base=0.5, n=N):
    """Hielo de glaciar (opaco): bandas de hielo apretado (de la comun) de azul hondo a casi blanco, burbujas de aire
    redondas y estiradas, y alguna grieta blanca con su sombra azul."""
    comun = semilla if borde is None else borde
    xs, ys = _xy(n)
    w = ruido(comun + 1, base=2, octavas=3)
    L = Lienzo(n)
    L.v = (base + 0.12 * np.sin(2 * np.pi * (3 * ys / n + 1.2 * (w - 0.5))) + 0.08 * (ruido(comun + 3, base=4, octavas=3) - 0.5)
           + 0.04 * (ruido(comun + 4, base=16, octavas=2) - 0.5))
    rng = np.random.default_rng(semilla + 21)
    for _ in range(36):
        cx, cy = rng.uniform(3 * E, n - 3 * E, 2)
        r = rng.uniform(0.4, 1.2) * E
        ex = rng.uniform(1.0, 2.6) if rng.random() < 0.4 else 1.0
        dx, dy = (xs - cx) / ex, ys - cy
        d = np.hypot(dx, dy)
        L.v = np.where(d < r, 0.92 - 0.2 * (dx + dy) / (2 * r + 1e-6), L.v)
        L.v = np.where((d >= r) & (d < r + 0.7 * E) & (dx + dy > 0), L.v - 0.08, L.v)
    for _ in range(2):
        x, y = rng.uniform(8 * E, n - 8 * E, 2)
        ang = rng.uniform(0, 2 * math.pi)
        for _ in range(int(rng.integers(10, 24)) * E):
            xi, yi = int(x), int(y)
            if 1 <= xi < n - 1 and 1 <= yi < n - 2:
                L.v[yi, xi] = 0.96
                L.v[yi + 1, xi] = min(L.v[yi + 1, xi], 0.22)
            ang += rng.normal(0, 0.3)
            x += math.cos(ang)
            y += math.sin(ang)
    return L


# ------------------------------------------------------------------ suelos

def arcilla(semilla, base=0.55, n=N):
    """Arcilla: lisa, con barridos (el agua la alisa), algun terron, piedrecitas y grietas finas de secarse."""
    from madera import ruido_estirado
    rng = np.random.default_rng(semilla)
    L = Lienzo(n)
    L.piedra[:] = 0
    L.v = base + 0.08 * (ruido(semilla + 1, base=8, octavas=3) - 0.5) + 0.05 * (ruido(semilla + 2, base=16, octavas=2) - 0.5)
    L.v += 0.05 * (ruido_estirado(semilla + 3, 4, 32, octavas=2) - 0.5)
    T._lumpy(L, rng, 18, 0.04)
    T._piedrecitas(L, rng, 6, tono=(0.62, 0.76), radio=(0.6, 1.2))
    for _ in range(4):
        x, y = rng.uniform(4 * E, n - 4 * E, 2)
        ang = rng.uniform(0, 2 * math.pi)
        for _ in range(int(rng.integers(5, 12)) * E):
            xi, yi = int(x), int(y)
            if 0 <= xi < n and 0 <= yi < n - 1:
                L.v[yi, xi] = 0.2
                L.v[yi + 1, xi] += 0.04
            ang += rng.normal(0, 0.5)
            x += math.cos(ang)
            y += math.sin(ang)
    return L


def conchas(semilla, cuantas=10, n=N):
    """Trocitos de concha sueltos en la arena (solo dentro): arcos claros de 2-4 pixeles. La mascara y su luz."""
    rng = np.random.default_rng(semilla + 31)
    m = np.zeros((n, n), dtype=bool)
    luz = np.zeros((n, n))
    for _ in range(cuantas):
        cx, cy = rng.uniform(3 * E, n - 3 * E, 2)
        r = rng.uniform(1.2, 2.4) * E
        a0, arco = rng.uniform(0, 2 * math.pi), rng.uniform(1.5, 3.0)
        for k in range(14 * E):
            t = k / (14 * E - 1)
            a = a0 + arco * t
            for g in range(E):
                x, y = int(cx + (r - g) * math.cos(a)), int(cy + (r - g) * math.sin(a))
                if 0 <= x < n and 0 <= y < n:
                    m[y, x] = True
                    luz[y, x] = 0.85 - 0.35 * t - 0.15 * g / E
    return m, luz


def burbujas(L, semilla, cuantas=12, n=N):
    """Burbujas en el lodo: anillos claros con el centro hundido (solo dentro)."""
    rng = np.random.default_rng(semilla + 37)
    xs, ys = _xy(n)
    for _ in range(cuantas):
        cx, cy = rng.uniform(3 * E, n - 3 * E, 2)
        r = rng.uniform(0.8, 1.8) * E
        d = np.hypot(xs - cx, ys - cy)
        L.v = np.where(d < r * 0.55, L.v - 0.10, L.v)
        L.v = np.where((d >= r * 0.55) & (d < r) & ((xs - cx) + (ys - cy) < 0), L.v + 0.20, L.v)
        L.v = np.where((d >= r * 0.55) & (d < r) & ((xs - cx) + (ys - cy) >= 0), L.v + 0.08, L.v)


def neviza(semilla, borde=None, n=N):
    """Nieve dura de las cumbres: el viento la deja en surcos (sastrugi) en diagonal, de la comun (siguen de un bloque al
    otro), con el filo de cada cresta mas claro."""
    comun = semilla if borde is None else borde
    L = T.nieve(semilla, base=0.72)
    xs, ys = _xy(n)
    w = ruido(comun + 2, base=4, octavas=3)
    fase = 2 * np.pi * (2 * xs / n + 3 * ys / n) + 3.0 * (w - 0.5)
    L.v += 0.07 * np.sin(fase) + 0.05 * np.clip(np.cos(fase) * 3, -1, 1) * (np.sin(fase) > 0)
    return L


def cristalitos(semilla, cuantos=26, n=N):
    """Cristales de escarcha sueltos: estrellitas de tres trazos (mascara)."""
    rng = np.random.default_rng(semilla + 43)
    m = np.zeros((n, n), dtype=bool)
    for _ in range(cuantos):
        cx, cy = rng.uniform(2 * E, n - 2 * E, 2)
        largo = rng.uniform(0.6, 1.5) * E
        a0 = rng.uniform(0, math.pi)
        for k in range(3):
            a = a0 + k * math.pi / 3
            for t in np.linspace(-largo, largo, int(4 * largo) + 1):
                x, y = int(cx + t * math.cos(a)), int(cy + t * math.sin(a))
                if 0 <= x < n and 0 <= y < n:
                    m[y, x] = True
    return m


def hifas(semilla, cuantas=10, n=N):
    """Hilos de hongo que serpentean por la tierra (mascara; se repiten sobre el toro)."""
    rng = np.random.default_rng(semilla + 47)
    m = np.zeros((n, n), dtype=bool)
    for _ in range(cuantas):
        x, y = rng.uniform(0, n, 2)
        ang = rng.uniform(0, 2 * math.pi)
        for _ in range(int(rng.integers(10, 28)) * E):
            m[int(y) % n, int(x) % n] = True
            ang += rng.normal(0, 0.4)
            x += math.cos(ang)
            y += math.sin(ang)
            if rng.random() < 0.01:
                ang += rng.choice([-1, 1]) * 1.2
    return m


# ------------------------------------------------------------------ plantas (rgba)

def brezo(semilla, tallo, hoja, flor, n=N):
    """Brezo: tallitos lenosos que se abren desde abajo, con hojitas en aguja y, en lo alto, racimos de florecillas de
    campana (cada una con su luz y la boca oscura)."""
    rng = np.random.default_rng(semilla)
    img = np.zeros((n, n, 4))
    for _ in range(13):
        x0 = rng.uniform(8 * E, n - 8 * E)
        h = rng.uniform(20, 50) * E
        lean, curva = rng.normal(0, 7) * E, rng.normal(0, 4) * E
        pts = [(x0 + lean * t + curva * t * t, n - 1 - h * t) for t in np.linspace(0, 1, 8)]
        tono = rng.uniform(0.3, 0.6)
        T._trazo(img, pts, lambda t, y, tono=tono: _color(tallo, tono + 0.15 * t), ancho=E)
        for _ in range(int(rng.integers(10, 18))):
            t = rng.uniform(0.2, 1.0)
            px, py = _en(pts, t)
            lado = rng.choice([-1, 1])
            q = [(px, py), (px + lado * rng.uniform(1.5, 3.0) * E, py - rng.uniform(0.5, 2.0) * E)]
            T._trazo(img, q, lambda tt, y: _color(hoja, 0.35 + 0.4 * tt))
        for _ in range(int(rng.integers(14, 22))):
            t = rng.uniform(0.5, 1.0)
            px, py = _en(pts, t)
            px += rng.normal(0, 1.5) * E
            for yy in range(2 * E):
                for xx in range(2 * E):
                    x, y = int(px) + xx, int(py) + yy
                    if 0 <= x < n and 0 <= y < n:
                        luz = 0.85 - 0.25 * (xx + yy) / (4 * E) - (0.35 if yy == 2 * E - 1 and xx == E else 0)
                        img[y, x] = _color(flor, luz)
    return img


def trebol(semilla, hoja, flor, n=N):
    """Trebol: hojas de tres foliolos redondos (con su mancha clara en medio) a poca altura, cada una en su rabito, y unas
    cabezuelas de flor de florecillas sueltas."""
    rng = np.random.default_rng(semilla)
    img = np.zeros((n, n, 4))
    for _ in range(13):
        cx = rng.uniform(8 * E, n - 8 * E)
        cy = n - 1 - rng.uniform(4, 26) * E
        T._trazo(img, [(cx + rng.normal(0, 2) * E, n - 1), (cx, cy)], lambda t, y: _color(hoja, 0.25 + 0.2 * t))
        for k in range(3):
            a = -math.pi / 2 + (k - 1) * 2.1 + rng.normal(0, 0.15)
            lx, ly = cx + math.cos(a) * 2.2 * E, cy + math.sin(a) * 1.6 * E
            tono = rng.uniform(-0.06, 0.06)
            _disco(img, lx, ly, 1.9 * E, lambda l, tono=tono: _color(hoja, 0.32 + 0.45 * l + tono), n)
            mx, my = int(lx), int(ly)
            if 0 <= mx < n and 0 <= my < n:
                img[my, mx] = _color(hoja, 0.95)
    for _ in range(3):
        cx = rng.uniform(12 * E, n - 12 * E)
        cy = n - 1 - rng.uniform(26, 40) * E
        T._trazo(img, [(cx + rng.normal(0, 3) * E, n - 1), (cx, cy)], lambda t, y: _color(hoja, 0.3 + 0.25 * t), ancho=E)
        for _ in range(30 * E):
            a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0, 3.0) * E
            x, y = int(cx + r * math.cos(a)), int(cy + r * math.sin(a) * 0.9)
            if 0 <= x < n and 0 <= y < n:
                img[y, x] = _color(flor, 0.9 - 0.4 * (r / (3.0 * E)) * (0.5 + 0.5 * math.sin(a)))
    return img


def espigas(semilla, tallo, grano, n=N):
    """Espigas silvestres: tallos casi rectos con su espiga de granos en zigzag y las barbas largas que salen hacia arriba."""
    rng = np.random.default_rng(semilla)
    img = T.hierba_alta(semilla + 1, tallo, briznas=10, alto=(12, 30))
    for _ in range(6):
        x0 = rng.uniform(10 * E, n - 10 * E)
        h = rng.uniform(40, 58) * E
        lean = rng.normal(0, 5) * E
        pts = [(x0 + lean * t + 0.3 * lean * t * t, n - 1 - h * t) for t in np.linspace(0, 1, 7)]
        T._trazo(img, pts, lambda t, y: _color(tallo, 0.4 + 0.3 * t), ancho=E)
        cx, cy = pts[-1]
        largo = rng.uniform(8, 12) * E
        for k in range(int(largo / E)):
            y = cy + k * E
            for lado in (-1, 1):
                gx = cx + lado * 0.9 * E + (lean / h) * (k * E)
                for yy in range(E):
                    for xx in range(E):
                        x, yi = int(gx) + xx, int(y) + yy
                        if 0 <= x < n and 0 <= yi < n:
                            img[yi, x] = _color(grano, 0.82 - 0.3 * (lado > 0) - 0.15 * k * E / largo)
                if k % 2 == 0:
                    q = [(gx, y), (gx + lado * rng.uniform(1, 3) * E, y - rng.uniform(5, 9) * E)]
                    T._trazo(img, q, lambda t, yy: _color(grano, 0.6 + 0.3 * t))
    return img


def cardo(semilla, hoja, flor, n=N):
    """Cardos: hojas de abajo dentadas y con espinas, dos o tres tallos y, en lo alto de cada uno, la cabeza: el bulbo verde
    de escamas con espinas y el penacho de flor."""
    rng = np.random.default_rng(semilla)
    img = np.zeros((n, n, 4))
    for _ in range(5):
        x0 = rng.uniform(16 * E, n - 16 * E)
        a = rng.uniform(-2.6, -0.5)
        largo = rng.uniform(16, 26) * E
        for k in range(int(largo)):
            t = k / largo
            x = x0 + math.cos(a) * k
            y = n - 1 + math.sin(a) * k * 0.5 + 6 * E * t * t
            ancho = (1 - t) * 3 * E * (0.7 + 0.3 * abs(math.sin(t * 14)))
            for g in range(-int(ancho), int(ancho) + 1):
                xi, yi = int(x), int(y + g)
                if 0 <= xi < n and 0 <= yi < n:
                    img[yi, xi] = _color(hoja, 0.35 + 0.25 * (g < 0) + 0.1 * t)
            if k % (3 * E) == 0:
                T._trazo(img, [(x, y - ancho), (x + E, y - ancho - 2 * E)], lambda tt, yy: _color(hoja, 0.85))
    for _ in range(int(rng.integers(2, 4))):
        x0 = rng.uniform(16 * E, n - 16 * E)
        h = rng.uniform(34, 52) * E
        lean = rng.normal(0, 5) * E
        pts = [(x0 + lean * t, n - 1 - h * t) for t in np.linspace(0, 1, 6)]
        T._trazo(img, pts, lambda t, y: _color(hoja, 0.4 + 0.2 * t), ancho=E)
        cx, cy = pts[-1]
        _disco(img, cx, cy + 1.5 * E, 2.6 * E, lambda l: _color(hoja, 0.3 + 0.45 * l), n)
        for k in range(10):
            a = math.pi * (0.1 + 0.8 * k / 9)
            T._trazo(img, [(cx, cy + 1.5 * E), (cx + math.cos(a) * 3.6 * E, cy + 1.5 * E + math.sin(a) * 3.0 * E)],
                     lambda t, y: _color(hoja, 0.85))
        for k in range(16):
            a = -math.pi * (0.1 + 0.8 * k / 15)
            r = rng.uniform(3.0, 4.6) * E
            T._trazo(img, [(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r)],
                     lambda t, y, k=k: _color(flor, 0.45 + 0.45 * t - 0.1 * (k % 3)))
    return img


def eneas(semilla, hoja, espiga, n=N):
    """Eneas (aneas): hojas largas y planas y tallos con la mazorca parda de terciopelo, y la punta fina de encima."""
    rng = np.random.default_rng(semilla)
    img = T.hierba_alta(semilla + 1, hoja, briznas=16, alto=(36, 62))
    for _ in range(4):
        x0 = rng.uniform(12 * E, n - 12 * E)
        h = rng.uniform(46, 60) * E
        lean = rng.normal(0, 2.5) * E
        pts = [(x0 + lean * t, n - 1 - h * t) for t in np.linspace(0, 1, 6)]
        T._trazo(img, pts, lambda t, y: _color(hoja, 0.4 + 0.25 * t), ancho=E)
        cx, cy = pts[-1]
        x_ = int(cx)
        largo = int(rng.uniform(12, 16) * E)
        for y in range(int(cy) + 4 * E, int(cy) + 4 * E + largo):
            for x in range(x_ - E, x_ + 2 * E):
                if 0 <= x < n and 0 <= y < n:
                    img[y, x] = _color(espiga, 0.32 + 0.3 * (x < x_) + 0.1 * math.sin(y * 1.7))
        T._trazo(img, [(cx, cy + 4 * E), (cx, cy)], lambda t, y: _color(espiga, 0.25))
    return img


def prado(semilla, tallo, petalos, centro, n=N):
    """Flores de prado de varios colores (blancas, amarillas, azules) entre la hierba."""
    img = T.hierba_alta(semilla + 1, tallo, briznas=14, alto=(10, 30))
    for i, pet in enumerate(petalos):
        f = T.flores(semilla + 7 * i + 3, tallo, pet, centro, cuantas=2)
        m = f[..., 3] > 0
        img[m] = f[m]
    return img


def flores_en_matorral(semilla, img, flor, centro=None, cuantas=40, alto=0.75, n=N):
    """Florecillas sobre un matorral ya pintado (espino, aulaga): grupitos en lo alto de sus ramas."""
    rng = np.random.default_rng(semilla + 51)
    ys, xs = np.nonzero(img[..., 3] > 0)
    altas = ys < n * alto
    ys, xs = ys[altas], xs[altas]
    if not len(ys):
        return img
    for _ in range(cuantas):
        k = int(rng.integers(0, len(ys)))
        cx, cy = xs[k] + rng.normal(0, E), ys[k] + rng.normal(0, E)
        _disco(img, cx, cy, rng.uniform(0.9, 1.5) * E, lambda l: _color(flor, 0.55 + 0.4 * l), n)
        if centro is not None and 0 <= int(cx) < n and 0 <= int(cy) < n:
            img[int(cy), int(cx)] = _color(centro, 0.7)
    return img


# ------------------------------------------------------------------ lo del agua (rgba, vistas desde arriba)

def nenufares(semilla, hoja, flor=None, centro=None, n=N):
    """Hojas de nenufar sobre el agua: redondas con su muesca, los nervios que salen del rabillo, el borde un poco
    levantado (claro arriba a la izquierda, oscuro abajo a la derecha) y alguna con flor (petalos en punta en dos
    vueltas y el centro amarillo). Siempre dentro del bloque; entre hoja y hoja se ve el agua."""
    rng = np.random.default_rng(semilla)
    xs, ys = _xy(n)
    img = np.zeros((n, n, 4))
    hojas = []
    for _ in range(40):
        if len(hojas) == 4:
            break
        r = rng.uniform(11, 21) * E
        cx, cy = rng.uniform(r + 2 * E, n - r - 2 * E, 2)
        if all(math.hypot(cx - a, cy - b) > (r + c) * 0.75 for a, b, c in hojas):
            hojas.append((cx, cy, r))
    for (cx, cy, r) in hojas:
        a0 = rng.uniform(-math.pi, math.pi)
        dx, dy = xs - cx, ys - cy
        d = np.hypot(dx, dy)
        a = np.arctan2(dy, dx)
        da = (a - a0 + np.pi) % (2 * np.pi) - np.pi
        dentro = (d < r) & ~((np.abs(da) < 0.2) & (d > 0.12 * r))
        # la sombra que echa sobre lo que tiene debajo (otra hoja)
        sombra = (np.hypot(dx - E, dy - E) < r) & ~dentro & (img[..., 3] > 0)
        img[sombra, :3] *= 0.72
        vena = (np.abs(((da + np.pi) / (2 * np.pi) * 14) % 1 - 0.5) > 0.44) & (d > 0.15 * r) & (d < r - 1.5 * E)
        luz = 0.52 + 0.10 * (ruido(semilla + int(cx), base=8, octavas=2) - 0.5) - 0.10 * (d / r) ** 2
        luz = np.where(vena, luz - 0.12, luz)
        filo = d > r - 1.4 * E
        luz = np.where(filo & (dx + dy < 0), luz + 0.18, luz)
        luz = np.where(filo & (dx + dy >= 0), luz - 0.16, luz)
        brillo = (ruido(semilla + int(cy) + 5, base=16, octavas=1) > 0.86) & (d < r - 2 * E)
        luz = np.where(brillo, 0.9, luz)
        rgb = hoja.pintar(np.clip(luz, 0, 1), 0.5)
        img[dentro, :3] = rgb[dentro]
        img[dentro, 3] = 255
    if flor is not None and hojas:
        cx, cy, r = hojas[int(rng.integers(0, len(hojas)))]
        cx, cy = cx + rng.normal(0, r * 0.15), cy + rng.normal(0, r * 0.15)
        for vuelta, (largo, ancho, k) in enumerate(((7.5 * E, 2.0 * E, 10), (5.0 * E, 1.6 * E, 8))):
            for i in range(k):
                a = 2 * math.pi * (i + 0.5 * vuelta) / k + rng.normal(0, 0.06)
                dx, dy = xs - cx, ys - cy
                along = dx * math.cos(a) + dy * math.sin(a)
                side = -dx * math.sin(a) + dy * math.cos(a)
                petalo = (along > 0) & (along < largo) & (np.abs(side) < ancho * np.sin(np.clip(along / largo, 0, 1) * np.pi) ** 0.7)
                luz = 0.92 - 0.25 * along / largo - (0.2 if math.sin(a) + math.cos(a) > 0.6 else 0) - 0.08 * vuelta * 0
                rgb = flor.pintar(np.full((n, n), luz) + 0.06 * np.sign(side) * -1, 0.3)
                img[petalo, :3] = rgb[petalo]
                img[petalo, 3] = 255
        _disco(img, cx, cy, 1.8 * E, lambda l: _color(centro, 0.4 + 0.55 * l), n)
    return img


def lenteja(semilla, hoja, n=N):
    """Lenteja de agua: muchas hojitas redondas (a manchas: mas juntas en unos sitios que en otros), cada una con su luz y
    su sombra sobre el agua; se repite por los cuatro lados."""
    rng = np.random.default_rng(semilla)
    img = np.zeros((n, n, 4))
    dens = ruido(semilla + 1, base=4, octavas=2)
    puestas = 0
    for _ in range(4000):
        if puestas >= 330:
            break
        cx, cy = rng.uniform(0, n, 2)
        if rng.random() > 0.15 + 1.1 * dens[int(cy), int(cx)]:
            continue
        r = rng.uniform(1.0, 2.3) * E
        tono = rng.uniform(-0.08, 0.08)
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                if dx * dx + dy * dy <= r * r:
                    img[y % n, x % n] = _color(hoja, 0.55 + tono - 0.3 * (dx + dy) / (2 * r))
        puestas += 1
    return img


# ------------------------------------------------------------------ lo que cuelga (rgba)

def conos(semilla, rampa, punta=False, anillos=False, n=N):
    """Carambanos o estalactitas: columnas que bajan (el de en medio se repite de arriba abajo: siguen) y, en la punta,
    se afilan hasta acabar en punta a distintos largos y gotean; la cara de la izquierda con luz y la de la derecha en
    sombra, una raya de brillo y, en las estalactitas, anillos."""
    rng = np.random.default_rng(semilla)
    img = np.zeros((n, n, 4))
    cuantos = int(rng.integers(5, 8))
    xs0 = np.sort(rng.uniform(6 * E, n - 6 * E, cuantos))
    for k, x0 in enumerate(xs0):
        # (lo mismo en el de en medio y en la punta, en el mismo orden: las columnas siguen de uno al otro)
        w0 = rng.uniform(2.2, 5.6) * E
        hasta = rng.uniform(14 * E, n - 6 * E)
        fase = rng.uniform(0, 2 * math.pi)
        tono = rng.uniform(-0.06, 0.06)
        gota = int(rng.integers(1, 3))
        largo = n if not punta else hasta
        for y in range(int(largo)):
            t = y / largo
            w = w0 if not punta else w0 * (1 - t) ** 0.8
            cx = x0 + 0.8 * E * math.sin(2 * math.pi * y / n + fase)
            if w < 0.5:
                continue
            for x in range(int(cx - w), int(cx + w) + 1):
                if 0 <= x < n:
                    u = (x + 0.5 - cx) / max(w, 0.5)
                    if abs(u) > 1:
                        continue
                    luz = 0.62 + tono - 0.32 * u - 0.12 * u * u
                    if -0.55 < u < -0.35:
                        luz += 0.22
                    if anillos and int(y / (3 * E) + fase) % 2 == 0:
                        luz -= 0.06
                    img[y, x] = _color(rampa, luz)
        if punta:
            # una gota en la punta
            gy = int(largo) + gota * E
            if gy < n - E:
                _disco(img, x0 + 0.8 * E * math.sin(2 * math.pi * largo / n + fase), gy, 0.7 * E,
                       lambda l: _color(rampa, 0.6 + 0.35 * l), n)
    return img
