"""El pintor de la roca de los acantilados de la Ciudad Portuaria (parte 10o; respuestas 24 y 29 del formulario de 50: "los
acantilados, de unos 200", "los colores como la imagen": piedra clara). Como la piedra de Carcava (`gotico.py`), con color
continuo: una caliza clara, entre gris y crema, de roca rota en facetas (como las paredes de un acantilado de verdad: cada
trozo con su inclinacion, que coge la luz o queda en sombra, sus grietas y lo hondo entre ellos), con el grano, manchas
grandes de tono, chorretones de la lluvia y algun liquen; la de las vetas de pedernal (una fila de nodulos oscuros), la gris
(la roca por donde baja el agua: mas oscura, con chorreras negras) y la verde (con musgo por las grietas y lo hondo y matas de
hierba que cuelgan: las manchas verdes del acantilado de la imagen).

Variantes que casan: lo que cruza el borde (las facetas de cerca del borde, los chorretones, el musgo de cerca del borde) sale de
la semilla comun (`b`) y lo de dentro de la de cada variante (`s`). Lo que toca el borde es igual en todos los bloques (y se
repite de un bloque al otro): por eso las facetas de cerca del borde tienen menos relieve que las de dentro.
"""
import numpy as np
from scipy import ndimage

from pintor import N, ruido
import gotico as G

CREMA = np.array([214.0, 207.0, 190.0])     # la caliza al sol
GRIS = np.array([196.0, 196.0, 191.0])      # la de los trozos frios
BLANCA = np.array([229.0, 227.0, 219.0])
OCRE = np.array([200.0, 180.0, 146.0])      # las manchas de hierro
HONDO = np.array([92.0, 90.0, 84.0])        # el fondo de las grietas
CHORRO = np.array([132.0, 132.0, 126.0])    # los chorretones grises de la lluvia
NEGRO = np.array([62.0, 62.0, 60.0])        # las chorreras de lo que siempre esta mojado
PEDERNAL = np.array([58.0, 60.0, 66.0])
PEDERNAL_CLARO = np.array([118.0, 122.0, 130.0])
CORTEZA = np.array([236.0, 234.0, 226.0])   # la costra blanca del nodulo
LUZ = np.array([-0.55, -0.62, 0.56])        # de arriba a la izquierda (y hacia abajo en la imagen)
LUZ = LUZ / np.linalg.norm(LUZ)


def _envolver(v, n):
    return (v + n / 2) % n - n / 2


def _facetas(s, b, n=N, comunes=9, propias=6, banda=14, aniso=1.3, salto=2.4, inclina=0.06, borde=0.75):
    """Las facetas de la roca rota: celdas de Voronoi sobre el toro (mas anchas que altas: los lechos), con el borde movido
    por ruido para que no sean rectas, cada una un plano con su altura y su inclinacion. Las de la banda de cerca del borde
    del bloque (pequenas y de poco relieve: son iguales en todos los bloques y se repiten de uno al otro) salen de la semilla
    comun; las grandes de dentro, de la variante. Devuelve la altura, la distancia al borde de la faceta (en pixeles) y el
    salto de altura con la de al lado."""
    rb = np.random.default_rng(b + 91)
    pc = []
    while len(pc) < comunes:
        q = rb.uniform(0, n, 2)
        if min(q[0], n - q[0], q[1], n - q[1]) < banda:
            pc.append(q)
    rv = np.random.default_rng(s * 7919 + 91)
    pts = np.concatenate([np.array(pc), rv.uniform(banda + 4, n - banda - 4, (propias, 2))])
    de_comun = np.arange(len(pts)) < comunes
    h0 = np.concatenate([rb.uniform(0, salto, comunes), rv.uniform(0, salto, propias)])
    gx = np.concatenate([rb.normal(0.0, inclina, comunes), rv.normal(0.0, inclina, propias)])
    gy = np.concatenate([rb.normal(0.06, inclina * 0.8, comunes), rv.normal(0.06, inclina * 0.8, propias)])
    k = np.where(de_comun, borde, 1.0)
    h0, gx, gy = h0 * k, gx * k, gy * k
    w = G._peso(n, 2, 12)
    ys, xs = np.mgrid[0:n, 0:n].astype(float)
    # el borde de las facetas, movido por ruido (comun cerca del borde del bloque)
    mx = G._mezcla(ruido(b + 7, base=6, octavas=3, n=n), ruido(s + 7, base=6, octavas=3, n=n), w) - 0.5
    my = G._mezcla(ruido(b + 8, base=6, octavas=3, n=n), ruido(s + 8, base=6, octavas=3, n=n), w) - 0.5
    X, Y = xs + 10.0 * mx, ys + 7.0 * my
    d1 = np.full((n, n), np.inf)
    d2 = np.full((n, n), np.inf)
    h1 = np.zeros((n, n))
    h2 = np.zeros((n, n))
    for i, (px, py) in enumerate(pts):
        dx = _envolver(X - px, n)
        dy = _envolver(Y - py, n)
        d = np.hypot(dx, dy * aniso)
        hi = h0[i] + gx[i] * _envolver(xs - px, n) + gy[i] * _envolver(ys - py, n)
        mejor = d < d1
        segundo = ~mejor & (d < d2)
        d2 = np.where(mejor, d1, np.where(segundo, d, d2))
        h2 = np.where(mejor, h1, np.where(segundo, hi, h2))
        d1 = np.where(mejor, d, d1)
        h1 = np.where(mejor, hi, h1)
    return h1, (d2 - d1) * 0.5, h1 - h2


def roca(s, b, n=N, tono=None, relieve=1.0, grietas=1.0):
    """La caliza rota del acantilado (rgb, n x n) y la mascara de sus grietas (para el musgo)."""
    w = G._peso(n)
    tono_c = GRIS if tono is None else tono
    h, dist, salto = _facetas(s, b, n)
    h = h * relieve
    salto = salto * relieve
    # el grano y los bultos pequenos (sobre el relieve)
    grano = G._mezcla(ruido(b + 21, base=24, octavas=3, n=n), ruido(s + 21, base=24, octavas=3, n=n), w)
    bultos = G._mezcla(ruido(b + 22, base=8, octavas=3, n=n), ruido(s + 22, base=8, octavas=3, n=n), w)
    H = h + 2.8 * bultos + 0.6 * grano
    Hs = ndimage.gaussian_filter(H, 0.7, mode="wrap")
    gx = (np.roll(Hs, -1, axis=1) - np.roll(Hs, 1, axis=1)) * 0.5
    gy = (np.roll(Hs, -1, axis=0) - np.roll(Hs, 1, axis=0)) * 0.5
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
    lam = (-gx * LUZ[0] - gy * LUZ[1] + LUZ[2]) * nz
    sombra = np.clip(lam / LUZ[2], 0.62, 1.28)
    # lo hondo: donde la roca queda por debajo de lo de alrededor
    hondo = np.clip(ndimage.gaussian_filter(H, 3.0, mode="wrap") - H, 0, None)
    ao = np.clip(1 - 0.07 * hondo, 0.75, 1)
    # el tono: manchas grandes entre gris y crema, alguna blanca y alguna de hierro
    wt = G._peso(n, 2, 26)
    t = G._mezcla(np.full((n, n), 0.5), ruido(s + 31, base=2, octavas=2, n=n), wt)[..., None]
    bl = (np.clip((ruido(s + 32, base=3, octavas=3, n=n) - 0.6) / 0.25, 0, 1) * wt)[..., None]
    oc = (np.clip((ruido(s + 33, base=4, octavas=3, n=n) - 0.68) / 0.2, 0, 1) * wt)[..., None]
    base = tono_c * (1 - t) + CREMA * t
    base = base * (1 - 0.3 * bl) + BLANCA * 0.3 * bl
    base = base * (1 - 0.35 * oc) + OCRE * 0.35 * oc
    mot = 1 + 0.06 * (grano - 0.5) + 0.05 * (bultos - 0.5)
    rgb = base * (sombra * ao * mot)[..., None] * 1.02
    # las grietas: donde dos facetas se juntan con salto, una raya oscura (mas ancha cuanto mas salto) con su labio de luz
    ancho = 0.3 + 0.5 * np.clip((np.abs(salto) - 1.0) / 2.0, 0, 1)
    grieta = np.clip(1 - dist / ancho, 0, 1) * np.clip((np.abs(salto) - 0.7) / 1.4, 0, 1) * grietas
    grieta = grieta * G._peso(n, 3, 12)     # sin grietas que crucen el borde: se verian en todos los bloques
    rgb = rgb * (1 - 0.42 * grieta[..., None]) + HONDO * (0.42 * grieta[..., None])
    labio = (np.roll(grieta, 1, axis=0) > 0.5) & (grieta < 0.2)
    rgb[labio] *= 1.06
    # poros
    rng = np.random.default_rng(s + 41)
    rngc = np.random.default_rng(b + 41)
    pr = G._mezcla(rngc.random((n, n)), rng.random((n, n)), w) < 0.004
    rgb[pr] *= 0.78
    rgb[np.roll(pr, -1, axis=0) & ~pr] *= 1.05
    return rgb, grieta > 0.3


def _liquen(rgb, sem, n=N, cuantas=6):
    lq = G._manchas(sem + 41, n, cuantas=cuantas, radio=(1.0, 2.6))
    tipo = ruido(sem + 43, base=3, octavas=1, n=n)
    col = np.where((tipo > 0.6)[..., None], G.LIQUEN_AMARILLO, np.where((tipo < 0.35)[..., None], G.LIQUEN_GRIS,
                                                                         G.LIQUEN_VERDE))
    return rgb * (1 - 0.7 * lq[..., None]) + col * (0.7 * lq[..., None])


def _chorretones(rgb, b, n=N, cuanto=0.35, color=CHORRO, cuantas=9, ancho=(1.5, 4.5)):
    """Los chorretones de la lluvia (siguen de un bloque al de debajo)."""
    ry = G._rayas(b + 51, n, cuantas=cuantas, largo=(50, 128), ancho=ancho)
    k = (cuanto * ry)[..., None]
    return rgb * (1 - 0.5 * k) + color * (0.5 * k)


def caliza(s, b, n=N, liquen=5, chorros=0.35, tono=None):
    """La caliza clara del acantilado."""
    w = G._peso(n)
    rgb, _ = roca(s, b, n, tono=tono)
    rgb = _chorretones(rgb, b, n, chorros)
    rgb = G._mezcla(_liquen(rgb.copy(), b, n, cuantas=1), _liquen(rgb.copy(), s + 3, n, cuantas=liquen), w)
    return np.clip(rgb, 0, 255)


def gris(s, b, n=N):
    """La caliza por donde baja el agua: mas gris y oscura, con chorreras negras y mas liquen."""
    w = G._peso(n)
    rgb, _ = roca(s, b, n, tono=np.array([168.0, 169.0, 166.0]))
    rgb = rgb * 0.86
    rgb = _chorretones(rgb, b, n, 1.5, NEGRO, cuantas=16, ancho=(1.5, 6.0))
    rgb = _chorretones(rgb, b + 5, n, 0.9, CHORRO * 0.75, cuantas=12, ancho=(3.0, 10.0))
    rgb = G._mezcla(_liquen(rgb.copy(), b, n, cuantas=2), _liquen(rgb.copy(), s + 3, n, cuantas=9), w)
    return np.clip(rgb, 0, 255)


def _nodulos(rgb, sem, n, y0, y1, cuantos, borde_comun):
    """Una fila de nodulos de pedernal entre y0 e y1 (los de cerca de los bordes de lado, de la semilla comun si
    `borde_comun`; si no, solo dentro): oscuros, con la costra blanca alrededor y un brillo."""
    rng = np.random.default_rng(sem + 51)
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    for _ in range(cuantos):
        if borde_comun:
            cx = rng.choice([rng.uniform(-6, 12), rng.uniform(n - 12, n + 6)])
        else:
            cx = rng.uniform(16, n - 16)
        cy = rng.uniform(y0, y1)
        rx, ry = rng.uniform(4, 9), rng.uniform(2.5, 4.8)
        for desp in (-n, 0, n):
            d = np.hypot((X - cx - desp) / rx, (Y - cy) / ry) + 0.18 * np.sin(np.arctan2(Y - cy, X - cx - desp) * 5 + cx)
            costra = (d < 1.22) & (d >= 1.0)
            dentro = d < 1.0
            rgb[costra] = rgb[costra] * 0.4 + CORTEZA * 0.6
            sh = np.clip(1 - d, 0, 1)[..., None]
            col = PEDERNAL * (0.85 + 0.3 * sh) + (PEDERNAL_CLARO - PEDERNAL) * np.clip((cy - Y) / ry, 0, 1)[..., None] * 0.6
            rgb[dentro] = col[dentro]
            brillo = dentro & (np.hypot(X - cx - desp + rx * 0.35, Y - cy + ry * 0.4) < 1.1)
            rgb[brillo] = PEDERNAL_CLARO * 1.25
    return rgb


def veta(s, b, n=N):
    """La caliza con una fila de nodulos de pedernal en medio (las capas finas del acantilado: siguen de un bloque al de al
    lado)."""
    w = G._peso(n)
    rgb = caliza(s, b, n, liquen=3)
    Y = np.arange(n)[:, None].astype(float)
    banda = np.clip(1 - np.abs(Y - 64) / 20, 0, 1) ** 1.5
    rgb = rgb * (1 - 0.06 * banda[..., None])
    comun = _nodulos(rgb.copy(), b, n, 56, 72, 3, True)
    propio = _nodulos(comun.copy(), s + 9, n, 56, 72, 4, False)
    return np.clip(G._mezcla(comun, propio, w), 0, 255)


def _cerca(m):
    """La distancia (en pixeles) a lo marcado en `m`, sobre el toro (la textura se repite)."""
    n = m.shape[0]
    d = ndimage.distance_transform_edt(~np.tile(m, (3, 3)))
    return d[n:2 * n, n:2 * n]


MUSGO_HONDO = np.array([50.0, 60.0, 32.0])
MUSGO_MEDIO = np.array([98.0, 116.0, 54.0])
MUSGO_LUZ = np.array([156.0, 168.0, 92.0])


def _musgo(rgb, s, b, n, grietas, cuanto=0.5, arriba=0.12):
    """Matas de musgo y hierba corta que salen de las grietas y de lo hondo: cojines redondeados (la luz de arriba a la
    izquierda, oscuros por debajo), con fibras finas y la sombra que echan sobre la roca de debajo."""
    w = G._peso(n)
    campo = G._mezcla(ruido(b + 301, base=5, octavas=4, n=n), ruido(s + 301, base=5, octavas=4, n=n), w)
    Y = np.arange(n)[:, None] / n
    fino = G._mezcla(ruido(b + 302, base=40, octavas=2, n=n), ruido(s + 302, base=40, octavas=2, n=n), w)
    campo = 0.72 * campo + 0.42 * np.exp(-_cerca(grietas) / 3.0) + arriba * (0.5 - Y) + 0.22 * (fino - 0.5)
    m = campo > 1 - cuanto
    # el cojin: la altura sube con la distancia al borde de la mata
    dentro = _cerca(~m)
    alto = np.sqrt(np.clip(dentro, 0, 9)) * 1.6
    alto = ndimage.gaussian_filter(alto, 0.8, mode="wrap")
    gx = (np.roll(alto, -1, axis=1) - np.roll(alto, 1, axis=1)) * 0.5
    gy = (np.roll(alto, -1, axis=0) - np.roll(alto, 1, axis=0)) * 0.5
    lam = (-gx * LUZ[0] - gy * LUZ[1] + LUZ[2]) / np.sqrt(gx * gx + gy * gy + 1.0) / LUZ[2]
    fibra = G._mezcla(ruido(b + 311, base=56, octavas=2, n=n), ruido(s + 311, base=56, octavas=2, n=n), w)
    tono = G._mezcla(ruido(b + 312, base=4, octavas=2, n=n), ruido(s + 312, base=4, octavas=2, n=n), w)
    v = np.clip(0.42 * lam + 0.42 * (fibra - 0.5) + 0.2 * (tono - 0.5) + 0.12 * np.clip(dentro / 6, 0, 1), 0, 1.2)[..., None]
    col = np.where(v < 0.5, MUSGO_HONDO + (MUSGO_MEDIO - MUSGO_HONDO) * (v / 0.5),
                   MUSGO_MEDIO + (MUSGO_LUZ - MUSGO_MEDIO) * np.clip((v - 0.5) / 0.6, 0, 1))
    # puntas claras sueltas
    col = np.where(((fibra > 0.78) & (dentro > 1.5))[..., None], col * 1.18, col)
    out = np.where(m[..., None], col, rgb)
    # la sombra sobre la roca de debajo de la mata
    debajo = np.zeros((n, n))
    for k in range(1, 4):
        debajo = np.maximum(debajo, np.roll(m, k, axis=0) * (1 - 0.25 * k))
    out = np.where((~m & (debajo > 0))[..., None], out * (1 - 0.3 * debajo[..., None]), out)
    return np.clip(out, 0, 255), m


def verde(s, b, n=N):
    """La caliza verde: matas de musgo y hierba corta por las grietas y lo hondo que se extienden por la roca (hasta el
    borde: varios bloques verdes juntos hacen una mancha) y briznas de hierba que cuelgan de ellas."""
    rgb, grietas = roca(s, b, n)
    rgb = _chorretones(rgb, b, n, 0.5)
    con, mus = _musgo(rgb, s, b, n, grietas, cuanto=0.58)
    w = G._peso(n)
    out = con.copy()
    # matas de hierba que cuelgan: briznas que bajan desde el borde de abajo del musgo (las de la variante, dentro)
    rng = np.random.default_rng(s + 61)
    for _ in range(60):
        x = int(rng.uniform(0, n))
        ys = np.nonzero(mus[:, x])[0]
        if len(ys) == 0:
            continue
        y = ys[rng.integers(0, len(ys))]
        while y + 1 < n and mus[y + 1, x]:
            y += 1
        if w[min(y, n - 1), x] < 1:
            continue
        largo = int(rng.uniform(3, 11))
        verde_ = MUSGO_LUZ * rng.uniform(0.7, 1.0)
        lado = rng.choice([-1, 1])
        for k in range(largo):
            yy = y + 1 + k
            xx = (x + int(round(0.3 * k * lado))) % n
            if yy >= n or w[yy, xx] < 1:
                break
            out[yy, xx] = verde_ * (1 - 0.4 * k / largo)
            if yy + 1 < n:
                out[yy + 1, xx] = out[yy + 1, xx] * 0.85
    return np.clip(out, 0, 255)


# ------------------------------------------------------------------------------------------------ las recetas
def _casar(f, s, b, n=N):
    """La textura de la variante con los 2 pixeles de fuera iguales a los de la comun (y mezclada con ella hasta los 9):
    lo de cerca del borde (lo hondo, el musgo de las grietas) sale de lo de alrededor, que en cada variante cambia un poco."""
    if s == b:
        return f(b, b, n)
    return np.clip(G._mezcla(f(b, b, n), f(s, b, n), G._peso(n)), 0, 255)


def t_caliza_acantilado(s, b):
    return _casar(caliza, s, b)


def t_caliza_acantilado_veta(s, b):
    return _casar(veta, s, b)


def t_caliza_acantilado_verde(s, b):
    return _casar(verde, s, b)


def t_caliza_acantilado_gris(s, b):
    return _casar(gris, s, b)
