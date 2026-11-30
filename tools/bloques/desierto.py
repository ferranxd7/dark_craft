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
