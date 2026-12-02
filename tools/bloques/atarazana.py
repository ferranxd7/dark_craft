"""El pintor de los bloques del astillero de la Ciudad Portuaria (parte 10x; respuesta 26 del formulario de 50: "el astillero",
y "con un nivel de detalle extremo"): la cuerda tendida (la cordeleria, las gruas y los andamios), el serrin del suelo de las
naves y del aserradero, la lona extendida de la veleria y las pilas de tablones del patio de la madera.

- cuerda_tendida() / cuerda_tendida_objeto(): la cuerda en el reparto de la cadena del juego (su modelo coge las columnas
  0-11 de diseno para un plano y las 12-23 para el otro, de arriba abajo), con sus tres cabos que se retuercen.
- serrin(): manchas de serrin con virutas rizadas (con transparencia: se ve el suelo entre las manchas).
- lona(): la lona de las velas, de paños cosidos (una costura doble cada medio bloque) y la trama.
- tablones_lado() / tablones_tapa(): una pila de tablones con sus rastreles (los listones de entre capa y capa) y las
  testas de los tablones.
"""
import math

import numpy as np

from pintor import N, E, ruido
from madera import ruido_estirado

CANAMO = np.array([176.0, 148.0, 100.0])
CANAMO_HONDO = np.array([92.0, 72.0, 44.0])


# ------------------------------------------------------------------------------------------------ la cuerda tendida
def _cuerda(img, xc, grueso, sem, n, fase0=0.0):
    """Una cuerda de arriba abajo centrada en la columna de diseno xc: el cilindro con la luz a la izquierda, los tres cabos
    en diagonal (con el surco hondo entre cabo y cabo) y alguna fibra suelta."""
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    xd, yd = X / E, Y / E
    u = (xd - xc) / grueso
    dentro = np.abs(u) <= 1.0
    paso = 64.0 / 9          # 9 vueltas de cabo por bloque (se repite de arriba abajo)
    fase = (yd + u * grueso * 1.35) / paso * 2 * np.pi + fase0
    cabo = 0.5 + 0.5 * np.cos(fase)
    hondo = np.clip(1 - np.abs(np.sin(fase / 2)) * 3.0, 0, 1)
    fibra = ruido(sem + 1, base=64, octavas=2, n=n)
    v = 0.52 + 0.26 * cabo - 0.42 * hondo + 0.16 * (fibra - 0.5) - 0.32 * u - 0.25 * u * u
    v = np.clip(v, 0, 1)[..., None]
    rgb = CANAMO_HONDO + (CANAMO - CANAMO_HONDO) * v * 1.15
    img[dentro] = np.concatenate([np.clip(rgb, 0, 255), np.full(rgb.shape[:2] + (1,), 255)], axis=2)[dentro]
    # fibras sueltas que salen del borde
    rng = np.random.default_rng(sem + 7)
    for _ in range(10):
        y = int(rng.uniform(0, n))
        lado = rng.choice((-1, 1))
        x = int((xc + lado * (grueso + 0.4)) * E)
        for k in range(int(rng.integers(2, 5))):
            xx, yy = x + lado * (k // 2), (y + k) % n
            if 0 <= xx < n:
                img[yy, xx] = (*(CANAMO * 0.9), 255)


def cuerda_tendida(sem, n=N):
    img = np.zeros((n, n, 4))
    _cuerda(img, 6.0, 1.9, sem, n)
    _cuerda(img, 18.0, 1.9, sem + 3, n, fase0=1.1)
    return img


def cuerda_tendida_objeto(sem, n=N):
    """El dibujo del inventario: un trozo de cuerda en diagonal con una gaza (un ojo) en la punta."""
    img = np.zeros((n, n, 4))
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    xd, yd = X / E, Y / E
    # la cuerda: de abajo a la izquierda a arriba a la derecha
    t = ((xd - 12) + (52 - yd)) / math.sqrt(2)
    s = ((xd - 12) - (52 - yd)) / math.sqrt(2)
    cuerpo = (np.abs(s) < 3.0) & (t > 0) & (t < 44)
    gaza_r = np.hypot(xd - 47, yd - 17)
    gaza = (gaza_r > 4.5) & (gaza_r < 8.5)
    fase = (t * 1.4 + s * 1.2) / 6.0 * 2 * np.pi
    v = 0.5 + 0.3 * np.cos(fase) - 0.25 * (s / 3.0) - 0.3 * np.clip(1 - np.abs(np.sin(fase / 2)) * 3, 0, 1)
    fase2 = np.arctan2(yd - 17, xd - 47) * 9
    v2 = 0.5 + 0.3 * np.cos(fase2) - 0.25 * (gaza_r - 6.5) / 2.0
    for m, vv in ((cuerpo, v), (gaza, v2)):
        rgb = CANAMO_HONDO + (CANAMO - CANAMO_HONDO) * np.clip(vv, 0, 1)[..., None] * 1.15
        img[m] = np.concatenate([np.clip(rgb, 0, 255), np.full(rgb.shape[:2] + (1,), 255)], axis=2)[m]
    return img


# ------------------------------------------------------------------------------------------------ el serrin
SERRIN = np.array([214.0, 186.0, 136.0])
SERRIN_OSCURO = np.array([150.0, 116.0, 74.0])


def serrin(sem, b, n=N):
    """Serrin en el suelo: manchas de bordes deshilachados (el ruido grande, que se repite: casan de un bloque al otro) con el
    grano fino, montoncitos algo mas claros y virutas rizadas (arcos claros con su canto oscuro); entre mancha y mancha,
    transparente (se ve el suelo)."""
    rng = np.random.default_rng(sem * 31 + 5)
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    mancha = ruido(b + 11, base=3, octavas=3, n=n) * 0.75 + ruido(sem + 12, base=8, octavas=2, n=n) * 0.25
    grano = ruido(sem + 13, base=64, octavas=2, n=n)
    monton = ruido(sem + 14, base=6, octavas=2, n=n)
    dentro = mancha + 0.18 * (grano - 0.5) > 0.47
    v = 0.55 + 0.35 * (monton - 0.5) + 0.35 * (grano - 0.5) + 0.25 * np.clip((mancha - 0.47) * 4, 0, 1)
    rgb = SERRIN_OSCURO + (SERRIN - SERRIN_OSCURO) * np.clip(v, 0, 1)[..., None]
    img = np.zeros((n, n, 4))
    img[..., :3] = np.clip(rgb, 0, 255)
    img[..., 3] = np.where(dentro, 255, 0)
    # las virutas: rizos finos (un trozo de espiral que se abre, de media vuelta a vuelta y cuarto), claros por fuera con el
    # canto de dentro oscuro, y astillas rectas
    for _ in range(int(rng.integers(7, 12))):
        cx, cy = rng.uniform(0, n), rng.uniform(0, n)
        r0 = rng.uniform(1.6, 3.2) * E
        a0 = rng.uniform(0, 2 * math.pi)
        largo = rng.uniform(0.7, 1.4) * math.pi
        aplana = rng.uniform(0.55, 1.0)
        giro = rng.uniform(0, math.pi)
        for k in range(int(largo * r0 * 3)):
            a = a0 + k / (r0 * 3)
            r = r0 * (1 + 0.5 * (a - a0) / largo)
            px, py = r * math.cos(a), r * math.sin(a) * aplana
            qx = px * math.cos(giro) - py * math.sin(giro)
            qy = px * math.sin(giro) + py * math.cos(giro)
            xx, yy = int(cx + qx) % n, int(cy + qy) % n
            luz = 0.88 + 0.14 * math.cos(a + giro + 2.3)
            img[yy, xx] = (*np.clip(SERRIN * 1.1 * luz, 0, 255), 255)
            x2, y2 = int(cx + qx * 0.86) % n, int(cy + qy * 0.86) % n
            if img[y2, x2, 3] == 0 or (x2, y2) != (xx, yy):
                img[y2, x2] = (*np.clip(SERRIN_OSCURO * 0.9, 0, 255), 255)
    for _ in range(int(rng.integers(4, 8))):
        x, y = rng.uniform(0, n), rng.uniform(0, n)
        a = rng.uniform(0, math.pi)
        for k in range(int(rng.uniform(3, 7) * E)):
            xx, yy = int(x + k * math.cos(a)) % n, int(y + k * math.sin(a)) % n
            img[yy, xx] = (*np.clip(SERRIN * 0.92, 0, 255), 255)
    return img


# ------------------------------------------------------------------------------------------------ la lona
LONA = np.array([228.0, 220.0, 198.0])
LONA_SOMBRA = np.array([176.0, 166.0, 140.0])


def lona(sem, b, n=N):
    """La lona de las velas extendida en el suelo de la veleria: paños de medio bloque cosidos (la costura doble, con las
    puntadas, en las columnas 0 y 64: casa con la de al lado), la trama de hilos (cruzada, de un pixel), algun pliegue suave
    y alguna mancha de brea."""
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    trama = ((X % 2) * 0.5 + (Y % 2) * 0.5) - 0.5
    hilo = ruido(sem + 1, base=64, octavas=1, n=n)
    pliegue = ruido(b + 2, base=2, octavas=2, n=n)
    mugre = ruido(sem + 3, base=6, octavas=3, n=n)
    v = 0.78 + 0.07 * trama + 0.11 * (hilo - 0.5) + 0.18 * (pliegue - 0.5) - 0.12 * np.clip(mugre - 0.6, 0, 1)
    # las costuras: dos lineas de puntadas a 1 y 3 de diseno de la junta del paño, y la junta un poco hundida
    xd = (X / E) % 32
    junta = np.minimum(xd, 32 - xd)
    v = np.where(junta < 0.6, v - 0.22, v)
    puntada = (((Y / E) % 3) < 1.6)
    for d in (2.0, 4.0):
        en = np.abs(junta - d) < 0.5
        v = np.where(en & puntada, v - 0.16, v)
    v = np.where((junta > 0.6) & (junta < 5.0), v + 0.04, v)
    # manchas de brea
    rng = np.random.default_rng(sem + 9)
    for _ in range(int(rng.integers(0, 3))):
        cx, cy, r = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(1.5, 3.5) * E
        d = np.hypot((X - cx + n / 2) % n - n / 2, (Y - cy + n / 2) % n - n / 2)
        v = np.where(d < r, v * 0.45, v)
    rgb = LONA_SOMBRA + (LONA - LONA_SOMBRA) * np.clip(v, 0, 1.1)[..., None] / 0.85
    return np.clip(rgb, 0, 255)


# ------------------------------------------------------------------------------------------------ la pila de tablones
def tablones_lado(sem, n=N):
    """Una pila de tablones vista de lado (el campo de luz): ocho capas por bloque, cada tablon de 6 de grueso con su veta a
    lo largo, la arista de arriba con luz y la de abajo en sombra; entre capa y capa, el hueco oscuro y los rastreles (los
    listones que las separan, cada medio bloque, de canto)."""
    rng = np.random.default_rng(sem)
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    yd = Y / E
    capa = np.floor(yd / 8)
    f = yd - capa * 8
    veta = ruido_estirado(sem + 1, 2, 32, octavas=2, n=n)
    veta2 = ruido_estirado(sem + 2, 1, 16, octavas=3, n=n)
    tono = np.zeros((n, n))
    for c in range(8):
        tono = np.where(capa == c, rng.normal(0, 0.05), tono)
    v = 0.55 + tono + 0.14 * (veta - 0.5) + 0.07 * (veta2 - 0.5)
    v = np.where(f < 1.0, v + 0.1, v)
    v = np.where((f >= 5.0) & (f < 6.0), v - 0.14, v)
    hueco = f >= 6.0
    xr = (X / E) % 32
    rastrel = hueco & (xr >= 13) & (xr < 19)
    v = np.where(hueco, 0.05, v)
    v = np.where(rastrel, 0.46 + 0.08 * (veta2 - 0.5) + np.where(xr < 14, 0.08, 0) - np.where(xr >= 18, 0.1, 0), v)
    # testas: algun tablon empalmado (una linea vertical oscura en su capa)
    for c in range(8):
        if rng.random() < 0.45:
            x = int(rng.uniform(4, 60) * E)
            m = (capa == c) & (np.abs(X - x) < 1) & (f < 6)
            v = np.where(m, 0.12, v)
    return v


def tablones_tapa(sem, n=N):
    """La pila de tablones vista de frente (las testas): en cada capa los cortes de los tablones, de anchos distintos, con
    los anillos del corte en arcos y la grieta de alguno; entre capa y capa el hueco oscuro con el rastrel de frente."""
    rng = np.random.default_rng(sem + 101)
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    yd = Y / E
    xd = X / E
    capa = np.floor(yd / 8)
    f = yd - capa * 8
    v = np.full((n, n), 0.05)
    for c in range(8):
        x = rng.uniform(0, 6)
        while x < 64 + 6:
            w = rng.uniform(9, 18)
            a, b = x, x + w - 0.8
            cx = rng.uniform(a - 8, b + 8)
            cy = c * 8 + rng.uniform(-12, 20)
            for xx in (xd, xd + 64, xd - 64):
                m = (capa == c) & (f < 6) & (xx >= a) & (xx < b)
                d = np.hypot(xx - cx, yd - cy)
                anillo = 0.5 + 0.06 * np.sin(d * 2.2) + rng.normal(0, 0.03)
                borde = np.minimum(np.minimum(xx - a, b - xx), np.minimum(f, 6 - f))
                vv = anillo + np.where(borde < 0.7, -0.1, 0) + np.where(f < 0.8, 0.06, 0)
                v = np.where(m, vv, v)
            x += w
    xr = xd % 32
    rastrel = (f >= 6) & (xr >= 13) & (xr < 19)
    v = np.where(rastrel, 0.4 + 0.05 * np.sin(xd * 3), v)
    return v
