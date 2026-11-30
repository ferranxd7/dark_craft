"""El pintor del desierto (parte 10h: el Yermo de Arena; respuestas 18 a 20 del formulario de 40 preguntas del 30-11-2026:
arena dorada, "detallada y realista", dunas grandes). Como la piedra de Carcava (`gotico.py`), con color continuo, sin rampa
ni tramado: cada grano con su color.

- `arena_rizada`: la cara de arriba de la arena del desierto. Las ondas del viento (unas siete por bloque, un poco sinuosas y
  con alguna que se parte en dos) salen de la semilla comun y con frecuencias enteras: siguen de un bloque al de al lado. Cada
  onda es asimetrica (sube suave por barlovento y cae corta por sotavento): la cresta, fina y clara; la cara de sotavento, en
  sombra (la luz viene de arriba a la izquierda); en el seno se juntan los granos gruesos y oscuros.
- `arena_lisa`: la arena sin ondas (los lados de los bloques y la cara de avalancha de las dunas): grano fino, algun grano
  claro de cuarzo y oscuro de hierro, y unas capas muy suaves de lado a lado.
- `arenisca`: la roca dorada de debajo, en capas de arena cementada con estratificacion cruzada, poros y algun desconchon.
"""
import math

import numpy as np

from pintor import N, ruido

ARENA = np.array([214.0, 178.0, 116.0])          # dorada
ARENA_CLARA = np.array([236.0, 208.0, 152.0])
ARENA_OSCURA = np.array([178.0, 138.0, 84.0])
GRANO_OSCURO = np.array([118.0, 86.0, 52.0])
GRANO_ROJO = np.array([170.0, 96.0, 58.0])
CUARZO = np.array([246.0, 238.0, 220.0])
HIERRO = np.array([62.0, 52.0, 44.0])


def _granos(rgb, rng, n, cuantos, color, peso=None, mezcla=0.7):
    """Granos sueltos de un pixel (o dos) de otro color; con `peso` (0-1), mas donde pesa mas."""
    m = rng.random((n, n))
    if peso is not None:
        m = m / (0.35 + 1.3 * peso)
    sitio = m < cuantos
    return np.where(sitio[..., None], rgb * (1 - mezcla) + color * mezcla, rgb)


def _ondas(b, n=N, cuantas=7, torcer=1.6):
    """La altura de las ondas del viento (0-1) y su luz, de la semilla comun: siguen de un bloque al otro."""
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    w = ruido(b + 11, base=2, octavas=3) - 0.5
    w2 = ruido(b + 12, base=4, octavas=2) - 0.5
    # las crestas, casi de lado a lado (una vuelta entera de lado y `cuantas` de arriba abajo): siguen en los cuatro bordes
    fase = 2 * math.pi * (1 * xs / n + cuantas * ys / n) + torcer * 2 * math.pi * w + 0.9 * math.pi * w2
    t = (fase / (2 * math.pi)) % 1.0
    # sube suave hasta 0,72 (barlovento) y cae corto (sotavento)
    sube = np.clip(t / 0.72, 0, 1)
    cae = np.clip((t - 0.72) / 0.28, 0, 1)
    h = np.where(t < 0.72, np.sin(sube * math.pi / 2) ** 1.4, np.cos(cae * math.pi / 2) ** 2.2)
    # alguna onda se parte (donde el ruido de la torsion cambia deprisa la onda se aplana)
    plano = np.clip((np.abs(w2) - 0.32) * 4, 0, 1)
    h = h * (1 - 0.6 * plano) + 0.5 * 0.6 * plano
    # la luz: de arriba a la izquierda (gradiente con vuelta)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    luz = -(gx * 0.55 + gy * 0.85) * 3.6
    return h, luz


def arena_rizada(s, b, n=N):
    """La arena dorada de arriba: las ondas del viento y el grano (ver arriba)."""
    rng = np.random.default_rng(s)
    h, luz = _ondas(b, n)
    tono = (ruido(s + 1, base=8, octavas=3) - 0.5) * 0.06 + (ruido(b + 3, base=2, octavas=1) - 0.5) * 0.03
    grano = (rng.random((n, n)) - 0.5) * 0.10
    # el color: el seno algo mas oscuro y pardo, la cresta clara; la cara de sotavento, en sombra
    base = ARENA_OSCURA + (ARENA - ARENA_OSCURA) * np.clip(0.58 + 0.55 * h, 0, 1.15)[..., None]
    rgb = base * (1 + tono + grano + np.clip(luz, -0.15, 0.13))[..., None]
    cresta = np.clip((h - 0.9) * 10, 0, 1) * np.clip(luz + 0.2, 0, 1)
    rgb = rgb * (1 - 0.25 * cresta[..., None]) + ARENA_CLARA * 0.25 * cresta[..., None]
    # los granos: los gruesos y oscuros en el seno; cuarzo y alguno rojizo por todas partes
    rgb = _granos(rgb, rng, n, 0.020, GRANO_OSCURO, peso=1 - h, mezcla=0.45)
    rgb = _granos(rgb, rng, n, 0.004, HIERRO, peso=1 - h, mezcla=0.5)
    rgb = _granos(rgb, rng, n, 0.018, CUARZO, mezcla=0.45)
    rgb = _granos(rgb, rng, n, 0.010, GRANO_ROJO, mezcla=0.4)
    return np.clip(rgb, 0, 255)


def arena_lisa(s, b, n=N, capas=0.04):
    """La arena sin ondas (lados y laderas empinadas): grano fino y capas muy suaves."""
    rng = np.random.default_rng(s)
    ys = np.mgrid[0:n, 0:n][0] + 0.5
    tono = (ruido(s + 1, base=8, octavas=3) - 0.5) * 0.07
    capa = capas * np.sin(2 * math.pi * (3 * ys / n) + 2.0 * (ruido(b + 5, base=2, octavas=2) - 0.5))
    grano = (rng.random((n, n)) - 0.5) * 0.11
    rgb = ARENA * (1 + tono + capa + grano)[..., None]
    rgb = _granos(rgb, rng, n, 0.022, GRANO_OSCURO, mezcla=0.5)
    rgb = _granos(rgb, rng, n, 0.005, HIERRO, mezcla=0.55)
    rgb = _granos(rgb, rng, n, 0.016, CUARZO, mezcla=0.45)
    rgb = _granos(rgb, rng, n, 0.009, GRANO_ROJO, mezcla=0.4)
    return np.clip(rgb, 0, 255)


def t_arena_dorada(s, b):
    """Arriba las ondas; por los lados, la arena lisa (con capas: la duna cortada)."""
    return {"arriba": arena_rizada(s, b), "lado": arena_lisa(s + 7, b, capas=0.05)}


def t_arena_dorada_lisa(s, b):
    return arena_lisa(s, b)


def arenisca(s, b, n=N):
    """Arenisca dorada: capas de arena cementada (de la semilla comun: siguen de un bloque al otro), con laminas inclinadas
    (estratificacion cruzada), poros, granos y algun desconchon con su sombra."""
    rng = np.random.default_rng(s)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    # las capas: de 10 a 30 pixeles, cada una con su tono (comunes)
    rc = np.random.default_rng(b + 21)
    bordes = [0.0]
    while bordes[-1] < n:
        bordes.append(bordes[-1] + rc.uniform(12, 30) * n / 128)
    bordes = np.array(bordes) * n / bordes[-1]          # que acaben justo en n (se repite de arriba abajo)
    ondula = 2.5 * (ruido(b + 22, base=2, octavas=2) - 0.5) * n / 128
    yy = (ys + ondula) % n
    k = np.searchsorted(bordes, yy) - 1
    k = np.clip(k, 0, len(bordes) - 2)
    tonos = rc.uniform(-0.09, 0.07, len(bordes))
    tono = tonos[k]
    # la junta de cada capa: una raya oscura fina
    d0 = np.abs(yy - bordes[k])
    junta = np.clip(1.4 - d0, 0, 1) * 0.22
    # las laminas inclinadas dentro de cada capa
    # (la inclinacion, de forma que de una vuelta entera de lado a lado: sigue en el bloque de al lado)
    inclin = rc.integers(-12, 13, len(bordes)) * 4.5 / 128
    lam = np.sin(2 * math.pi * (yy + xs * inclin[k]) / (4.5 * n / 128)) * 0.035
    poro = (ruido(s + 3, base=16, octavas=2) - 0.5) * 0.10
    grano = (rng.random((n, n)) - 0.5) * 0.08
    base = np.array([198.0, 158.0, 100.0])
    rgb = base * (1 + tono + lam + poro + grano - junta)[..., None]
    # picaduras de la erosion (huequitos irregulares con la sombra arriba), mas en las capas blandas
    pic = ruido(s + 9, base=16, octavas=2)
    hueco = np.clip((pic - 0.78) * 6, 0, 1) * (0.6 + 0.8 * (tono < 0))
    sombra = np.roll(hueco, 1, 0) - hueco
    rgb = rgb * (1 - 0.16 * hueco[..., None] - 0.14 * np.clip(sombra, 0, 1)[..., None])
    rgb = _granos(rgb, rng, n, 0.012, GRANO_OSCURO, mezcla=0.45)
    rgb = _granos(rgb, rng, n, 0.010, CUARZO, mezcla=0.35)
    return np.clip(rgb, 0, 255)


def t_arenisca_dorada(s, b):
    return arenisca(s, b)


# ------------------------------------------------------------------ parte 10i: los huesos gigantes y el oasis

HUESO = np.array([226.0, 214.0, 186.0])
HUESO_SOMBRA = np.array([168.0, 150.0, 118.0])
MANCHA = np.array([168.0, 132.0, 84.0])


def _suave1(v, r):
    """Media movil con vuelta (1D)."""
    k = np.ones(2 * r + 1) / (2 * r + 1)
    return np.convolve(np.concatenate([v[-r:], v, v[:r]]), k, mode="valid")


def hueso_lado(s, b, n=N):
    """La superficie de un hueso gigante, a lo largo (como un tronco: la veta de arriba abajo): marfil gastado por el sol y la
    arena, con fibras finas a lo largo, poros, alguna grieta larga y manchas pardas de tierra."""
    rng = np.random.default_rng(s)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    perfil = _suave1(rng.random(n), 1) - 0.5
    perfil2 = _suave1(rng.random(n), 4) - 0.5
    desplaza = (ruido(b + 3, base=2, octavas=2) - 0.5)[:, 0] * 5
    ix = (xs.astype(int) + desplaza[:, None].astype(int)) % n
    fibras = perfil[ix] * 0.07 + perfil2[ix] * 0.10
    tono = (ruido(s + 4, base=4, octavas=3) - 0.5) * 0.08
    grano = (rng.random((n, n)) - 0.5) * 0.05
    rgb = HUESO * (1 + fibras + tono + grano)[..., None]
    # manchas pardas (tierra y oxido): solo por dentro (en los bordes no hay: asi las variantes casan entre si)
    i = np.arange(n)
    dd = np.minimum(i, n - 1 - i).astype(float)
    w = np.clip((dd - 6) / 22, 0, 1)
    m = np.clip((ruido(s + 5, base=4, octavas=3) - 0.62) * 4, 0, 1) * 0.5 * np.minimum(w[:, None], w[None, :])
    rgb = rgb * (1 - m[..., None]) + MANCHA * m[..., None]
    # poros
    poros = rng.random((n, n)) < 0.006
    rgb = np.where(poros[..., None], rgb * 0.62, rgb)
    # una o dos grietas largas a lo largo (no cruzan el borde de arriba ni de abajo), con su labio de luz
    for _ in range(int(rng.integers(1, 3))):
        x = rng.uniform(10, n - 10)
        y0 = rng.uniform(4, n * 0.5)
        y1 = min(n - 4, y0 + rng.uniform(n * 0.3, n * 0.55))
        y = y0
        while y < y1:
            xi, yi = int(x) % n, int(y)
            rgb[yi, xi] = HUESO_SOMBRA * 0.6
            rgb[yi, (xi + 1) % n] = np.minimum(255, rgb[yi, (xi + 1) % n] * 1.08)
            x += rng.normal(0, 0.45)
            y += 1
    return np.clip(rgb, 0, 255)


def hueso_tapa(s, b, n=N):
    """Lo de dentro de un hueso (las puntas): hueso esponjoso, huecos redondos con su sombra (parejo: en un hueso de varios
    bloques de grueso, todas las caras casan)."""
    rng = np.random.default_rng(s)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    rgb = HUESO * (0.96 + (ruido(s + 6, base=8, octavas=3) - 0.5) * 0.10)[..., None]
    for _ in range(170):
        cx, cy, r = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(1.5, 4.5) * n / 128
        dx = np.minimum(np.abs(xs - cx), n - np.abs(xs - cx))
        dy = np.minimum(np.abs(ys - cy), n - np.abs(ys - cy))
        d = np.hypot(dx, dy)
        hueco = d < r
        borde = (d >= r) & (d < r + 1.2) & (ys < cy)
        rgb = np.where(hueco[..., None], HUESO_SOMBRA * rng.uniform(0.55, 0.8), rgb)
        rgb = np.where(borde[..., None], np.minimum(255, rgb * 1.06), rgb)
    return np.clip(rgb, 0, 255)


def t_hueso_gigante(s, b):
    return hueso_lado(s, b)


def t_hueso_tapa(s, b=None):
    return hueso_tapa(s, s if b is None else b)


PALMERA = np.array([122.0, 98.0, 72.0])
PALMERA_CLARA = np.array([168.0, 142.0, 104.0])
PALMERA_OSCURA = np.array([62.0, 48.0, 36.0])
FIBRA = np.array([140.0, 118.0, 86.0])


def palmera_lado(s, b, n=N):
    """El tronco de una palmera datilera: las bases de las hojas viejas que quedan pegadas al tronco, en filas que se cruzan
    en rombos (seis filas por bloque: siguen de un bloque al de arriba), cada una con su canto claro arriba, su sombra
    debajo y fibras entre ellas."""
    rng = np.random.default_rng(s)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    filas, por_fila = 6, 3
    alto = n / filas
    ancho = n / por_fila
    fila = np.floor(ys / alto)
    off = (fila % 2) * ancho / 2
    u = ((xs + off) % ancho) / ancho - 0.5          # -0.5..0.5 dentro de cada base
    v = (ys % alto) / alto                           # 0 arriba .. 1 abajo
    # cada base: una cuna (mas ancha arriba) que acaba en punta abajo
    # cada base con su tono y su tamano (de la semilla comun: siguen de un bloque al otro)
    col = np.floor((xs + off) / ancho) % por_fila
    rb = np.random.default_rng(b + 9)
    tonos = rb.uniform(-0.18, 0.12, (filas, por_fila))
    anchos = rb.uniform(0.36, 0.5, (filas, por_fila))
    fi = fila.astype(int) % filas
    co = col.astype(int)
    medio = anchos[fi, co] - 0.36 * v
    dentro = np.abs(u) < medio
    luz = np.where(dentro, tonos[fi, co] + 0.15 - 0.55 * v + 0.25 * (np.abs(u) < medio - 0.06) * (v < 0.25), -0.35)
    sombra = (~dentro) & (v > 0.55)
    fib = (np.sin(xs * 2.1 + ys * 0.35 + 3 * ruido(b + 7, base=8, octavas=2)) * 0.5 + 0.5) * 0.18
    rgb = np.where(dentro[..., None], PALMERA * (1 + luz)[..., None], FIBRA * (0.75 + fib)[..., None])
    rgb = np.where(sombra[..., None], rgb * 0.62, rgb)
    rgb = rgb * (1 + (rng.random((n, n)) - 0.5) * 0.08)[..., None] * (1 + (ruido(s + 8, base=4, octavas=2) - 0.5) * 0.12)[..., None]
    return np.clip(rgb, 0, 255)


def palmera_tapa(s, b, n=N):
    """La testa de la palmera: fibras apretadas (sin anillos: no es madera), algo mas clara en medio."""
    rng = np.random.default_rng(s)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    d = np.hypot(xs - n / 2, ys - n / 2) / (n / 2)
    puntos = rng.random((n, n))
    rgb = PALMERA_CLARA * (1.05 - 0.25 * d)[..., None] * (1 + (puntos - 0.5) * 0.18)[..., None]
    rgb = np.where((puntos < 0.08)[..., None], rgb * 0.75, rgb)
    rgb = np.where((d > 0.92)[..., None], PALMERA_OSCURA, rgb)
    return np.clip(rgb, 0, 255)


def t_corteza_palmera(s, b):
    return palmera_lado(s, b)


def t_palmera_tapa(s, b=None):
    return palmera_tapa(s, s if b is None else b)


HOJA_PALMERA = np.array([112.0, 140.0, 92.0])       # verde grisaceo (la datilera)
HOJA_PALMERA_CLARA = np.array([168.0, 188.0, 126.0])
HOJA_PALMERA_OSCURA = np.array([52.0, 72.0, 46.0])
RAQUIS = np.array([196.0, 186.0, 120.0])


def hojas_palmera(s, b, n=N):
    """Las hojas de la palmera (las frondas): con huecos. Tres o cuatro frondas que cruzan el bloque (y siguen en el de al
    lado: se pintan con vuelta), cada una con su nervio amarillento y sus foliolos largos y estrechos en V, claros por un
    lado y oscuros por el otro."""
    rng = np.random.default_rng(b + 11)
    img = np.zeros((n, n, 4))

    def punto(x, y, c):
        xi, yi = int(x) % n, int(y) % n
        img[yi, xi, :3] = c
        img[yi, xi, 3] = 255

    for k in range(4):
        ang = rng.uniform(0, math.pi)
        ux, uy = math.cos(ang), math.sin(ang)
        x0, y0 = rng.uniform(0, n), rng.uniform(0, n)
        largo = n * 1.4
        # los foliolos, cada 4 pixeles a lo largo, a los dos lados (en V hacia delante)
        t = 0.0
        while t < largo:
            px, py = x0 + ux * t, y0 + uy * t
            for lado in (-1, 1):
                a = ang + lado * rng.uniform(0.55, 0.85)
                lx, ly = math.cos(a), math.sin(a)
                L = rng.uniform(12, 22) * n / 128
                tono = rng.uniform(-0.12, 0.10)
                for j in range(int(L)):
                    f = j / L
                    c = (HOJA_PALMERA_CLARA if lado > 0 else HOJA_PALMERA) * (1 + tono - 0.25 * f)
                    punto(px + lx * j, py + ly * j, c)
                    if f < 0.6:
                        punto(px + lx * j - ly, py + ly * j + lx, (HOJA_PALMERA_OSCURA if lado > 0 else HOJA_PALMERA) * (1 + tono))
            t += 4 * n / 128
        # el nervio, encima
        t = 0.0
        while t < largo:
            punto(x0 + ux * t, y0 + uy * t, RAQUIS)
            punto(x0 + ux * t + uy, y0 + uy * t - ux, RAQUIS * 0.8)
            t += 0.5
    return img


def t_hojas_palmera(s, b):
    return hojas_palmera(s, b)


DATIL = np.array([176.0, 92.0, 36.0])
DATIL_CLARO = np.array([222.0, 150.0, 60.0])
TALLO = np.array([214.0, 176.0, 84.0])


def datiles(s, punta=False, n=N):
    """Los racimos de datiles que cuelgan de la copa: los tallos amarillos (el de en medio se repite de arriba abajo) y, en la
    punta, el racimo de datiles ovalados, naranjas y pardos."""
    rng = np.random.default_rng(s)
    img = np.zeros((n, n, 4))
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    tallos = 9
    for k in range(tallos):
        x0 = (k + rng.uniform(0.2, 0.8)) * n / tallos
        curva = rng.uniform(-6, 6) * n / 128
        fin = n if not punta else rng.uniform(0.35, 0.75) * n
        for y in range(int(fin)):
            x = x0 + curva * (y / n) ** 2
            img[y, int(x) % n, :3] = TALLO * (1 - 0.2 * y / n)
            img[y, int(x) % n, 3] = 255
        if punta:
            # los datiles a lo largo del tallo, en la mitad de abajo
            for _ in range(int(rng.integers(5, 9))):
                y = rng.uniform(0.25, 1.0) * fin
                x = x0 + curva * (y / n) ** 2 + rng.uniform(-3, 3) * n / 128
                rx, ry = rng.uniform(2.2, 3.2) * n / 128, rng.uniform(3.4, 4.6) * n / 128
                d = ((xs - x) / rx) ** 2 + ((ys - y) / ry) ** 2
                dentro = d < 1
                tono = rng.uniform(0.85, 1.1)
                luz = np.clip(1.15 - 0.5 * ((xs - x + rx * 0.4) / rx) ** 2 - 0.4 * ((ys - y + ry * 0.4) / ry) ** 2, 0.55, 1.25)
                c = DATIL[None, None, :] * (tono * luz)[..., None]
                c = np.where((luz > 1.12)[..., None], DATIL_CLARO, c)
                img[..., :3] = np.where(dentro[..., None], c, img[..., :3])
                img[..., 3] = np.where(dentro, 255, img[..., 3])
    return np.clip(img, 0, 255)


def t_datiles(s, b):
    return {"": datiles(s), "punta": datiles(s + 1, punta=True)}
