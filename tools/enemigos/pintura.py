"""Los pintores de los enemigos (parte 13b): cada material texel a texel, sabiendo donde cae cada texel en el cuerpo (asi las
manchas, el oxido y la suciedad siguen de una pieza a otra) y con el detalle a la escala de los bloques del mod (8 texeles por
pixel del modelo): la cota de malla anillo a anillo, la tela con su trama, el cuero con sus rozaduras y costuras, la piel seca
de los huecos, el acero con sus abolladuras y su oxido.

Cada pintor es `f(pieza, pos, nor, den) -> h x w x 4` (pos y nor: el punto y la normal de cada texel, en reposo, pixeles).
"""
import math

import numpy as np


# ------------------------------------------------------------------ ruido en el espacio (sigue de una pieza a otra)

def _hash3(ix, iy, iz, sem):
    h = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (iz.astype(np.int64) * 83492791) \
        ^ (np.int64(sem) * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return (h & 0xFFFFFF).astype(np.float64) / float(0xFFFFFF)


def ruido3(p, escala, sem=0, octavas=3, persistencia=0.5):
    """Ruido de valor en 3D (0..1) en los puntos p (... x 3), con el tamano de lo mas grande `escala` (pixeles)."""
    p = np.asarray(p, float)
    total = np.zeros(p.shape[:-1])
    amp, suma, esc = 1.0, 0.0, escala
    for o in range(octavas):
        q = p / esc
        i = np.floor(q)
        f = q - i
        f = f * f * (3 - 2 * f)
        ix, iy, iz = i[..., 0], i[..., 1], i[..., 2]
        acc = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) \
                        * (f[..., 2] if dz else 1 - f[..., 2])
                    acc = acc + w * _hash3(ix + dx, iy + dy, iz + dz, sem + o * 101)
        total += amp * acc
        suma += amp
        amp *= persistencia
        esc /= 2.0
    return total / suma


def ruido2(h, w, escala, sem=0, octavas=3, persistencia=0.5, periodo_x=None):
    """Ruido de valor en 2D sobre la textura (h x w texeles), que se repite de lado a lado si `periodo_x` (las costuras)."""
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    total = np.zeros((h, w))
    amp, suma, esc = 1.0, 0.0, float(escala)
    for o in range(octavas):
        qx, qy = X / esc, Y / esc
        if periodo_x:
            per = max(1, int(round(periodo_x / esc)))
            qx = X / periodo_x * per
        else:
            per = None
        ix, iy = np.floor(qx), np.floor(qy)
        fx, fy = qx - ix, qy - iy
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        acc = 0
        for dx in (0, 1):
            for dy in (0, 1):
                xx = ix + dx
                if per:
                    xx = np.mod(xx, per)
                w_ = (fx if dx else 1 - fx) * (fy if dy else 1 - fy)
                acc = acc + w_ * _hash3(xx, iy + dy, np.zeros_like(xx), sem + o * 57)
        total += amp * acc
        suma += amp
        amp *= persistencia
        esc /= 2.0
    return total / suma


def azar(h, w, sem):
    """Un numero al azar por texel (0..1), siempre el mismo."""
    Y, X = np.mgrid[0:h, 0:w]
    return _hash3(X, Y, np.zeros_like(X), sem)


def col(hexa):
    hexa = hexa.lstrip("#")
    return np.array([int(hexa[i:i + 2], 16) for i in (0, 2, 4)], float)


def rampa(t, colores):
    """De t (0..1) al color de una rampa de colores repartidos."""
    t = np.clip(np.asarray(t, float), 0, 1)
    c = np.array([col(x) if isinstance(x, str) else np.asarray(x, float) for x in colores])
    k = t * (len(c) - 1)
    i = np.clip(np.floor(k).astype(int), 0, len(c) - 2)
    f = (k - i)[..., None]
    return c[i] * (1 - f) + c[i + 1] * f


def rgba(rgb, a=None):
    h, w = rgb.shape[:2]
    out = np.zeros((h, w, 4))
    out[..., :3] = np.clip(rgb, 0, 255)
    out[..., 3] = 255 if a is None else a
    return out


def luz_arriba(nor, fuerza=0.12):
    """Un poco de luz por arriba (lo que mira hacia el cielo, algo mas claro; lo de abajo, algo mas oscuro)."""
    return 1 + fuerza * nor[..., 1]


# ------------------------------------------------------------------ la cota de malla

def malla_anillos(pz, pos, nor, den, sem=1, base="#626366", oxido=0.18, roto=0.015, paso=3.2, fila=2.3, debajo="#2a231d"):
    """La cota de malla: filas de anillos pequenos que se montan (cada fila corrida medio anillo; la de abajo tapa el borde de
    abajo de la de arriba), cada anillo con su brillo arriba a la izquierda y su sombra abajo; por los huecos, lo de debajo (el
    gambeson, oscuro). Anillos mas oscuros u oxidados por manchas (el oxido, pardo, mas abajo y en los huecos) y alguno que
    falta. El paso cabe un numero entero de veces de lado a lado (asi la costura no se nota). Se pinta a 4 x 4 por texel y se
    junta (los anillos, de 3 texeles, salen limpios)."""
    h, w = pos.shape[:2]
    ss = 4
    Y, X = np.mgrid[0:h * ss, 0:w * ss].astype(float)
    X = (X + 0.5) / ss
    Y = (Y + 0.5) / ss
    n = max(1, int(round(w / paso)))
    px = w / n
    R = px * 0.4
    grueso = px * 0.17
    metal = np.zeros(X.shape)
    luz = np.zeros(X.shape)
    ident = np.zeros(X.shape, np.int64)
    # cada texel: el anillo de su fila y los de las dos filas de alrededor (el de abajo, encima)
    f0 = np.floor(Y / fila)
    for df in (-1, 0, 1):
        f = f0 + df
        off = (np.mod(f, 2)) * px / 2
        cx = np.floor((X - off) / px) * px + px / 2 + off
        for dc in (-1, 0, 1):
            ccx = cx + dc * px
            cy = f * fila + fila / 2
            dx, dy = X - ccx, (Y - cy) * 1.15
            d = np.hypot(dx, dy)
            m = np.clip(1 - np.abs(d - R) / grueso, 0, 1)
            m = np.where(m > 0.35, 1.0, 0.0)
            # el de mas abajo tapa (se pinta despues)
            l = 0.5 + 0.5 * np.clip((-dx * 0.6 - dy) / (R + 1e-6), -1, 1)
            k = (np.floor((X - off) / px) + dc + 1).astype(np.int64) * 7919 + f.astype(np.int64)
            tapa = m > 0
            metal = np.where(tapa, 1.0, metal)
            luz = np.where(tapa, l, luz)
            ident = np.where(tapa, k, ident)
    rnd = _hash3(ident, ident // 7, np.zeros_like(ident), sem)
    # a la resolucion de la textura
    def junta(a):
        return a.reshape(h, ss, w, ss).mean(axis=(1, 3))
    metal_t = junta(metal)
    luz_t = junta(luz * metal) / np.maximum(metal_t, 1e-6)
    rnd_t = junta(rnd * metal) / np.maximum(metal_t, 1e-6)
    manchas = ruido3(pos, 3.5, sem + 3)
    tono = 0.82 + 0.22 * rnd_t + 0.22 * (manchas - 0.5)
    m_col = rampa(np.clip(0.25 + 0.75 * luz_t * tono, 0, 1.0), ["#232427", "#45474b", base, "#8f9196", "#b8babe"])
    fondo = col(debajo) * (0.8 + 0.3 * ruido3(pos, 1.0, sem + 9, 2))[..., None]
    rgb = m_col * metal_t[..., None] + fondo * (1 - metal_t[..., None])
    # el oxido: pardo, por manchas, mas abajo y en los huecos
    alto = np.clip((pos[..., 1] - 10) / 16, 0, 1)
    ox = np.clip((ruido3(pos, 2.2, sem + 7, 4) - 0.55 + oxido * (1.2 - alto)) * 2.0, 0, 1) * (0.6 + 0.4 * (1 - metal_t))
    ox_col = rampa(ruido3(pos, 0.6, sem + 8, 2), ["#3a2418", "#563321", "#6e4428"])
    rgb = rgb * (1 - 0.7 * ox[..., None]) + ox_col * 0.7 * ox[..., None]
    # anillos que faltan (por donde se ve lo de debajo)
    falta = (rnd_t > 1 - roto) & (manchas > 0.5)
    rgb[falta] = fondo[falta] * 0.7
    return rgba(rgb * luz_arriba(nor, 0.07)[..., None])


# ------------------------------------------------------------------ la tela

def tela(pz, pos, nor, den, sem=2, base="#2c4068", trama=0.06, sucio=0.5, pliegues=None):
    """Lana tejida: la trama (en diagonal, fina), manchas, la suciedad que sube del borde de abajo y, si se pide, pliegues
    (bandas de luz y sombra a lo largo de v: la tela que cuelga)."""
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    b = col(base)
    tr = ((np.floor(X) + np.floor(Y)) % 4 < 2).astype(float) * 2 - 1
    hilo = (azar(h, w, sem) - 0.5)
    t = 1 + trama * tr * 0.6 + 0.08 * hilo
    man = ruido3(pos, 3.0, sem + 1, 4)
    t *= 0.9 + 0.22 * man
    if pliegues is not None:
        t *= pliegues
    rgb = b * t[..., None]
    # la suciedad de abajo (de barro y sangre seca)
    abajo = np.clip((12.5 - pos[..., 1]) / 6.0, 0, 1) * sucio
    barro = col("#3d3026")
    m2 = np.clip(abajo * (0.6 + 0.8 * ruido3(pos, 1.6, sem + 4, 3)), 0, 1)
    rgb = rgb * (1 - m2[..., None]) + barro * m2[..., None] * t[..., None]
    return rgba(rgb * luz_arriba(nor, 0.06)[..., None])


def borde_roto(h, w, sem, donde="abajo", hondo=10.0, flecos=True, desde=0.0):
    """El alfa de un borde de tela roto (abajo: v alto): un corte irregular con jirones y flecos de un texel. `hondo`: lo que
    se mete (texeles)."""
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    r1 = ruido2(1, w, 14, sem, 3)[0]
    r2 = ruido2(1, w, 4, sem + 1, 2)[0]
    corte = h - desde - hondo * (0.25 + 0.75 * r1) - 3 * (r2 - 0.5)
    # jirones: picos que bajan
    a = np.where(Y < corte[None, :], 255.0, 0.0)
    if flecos:
        fl = azar(1, w, sem + 2)[0]
        largo = (fl > 0.72) * (2 + 6 * azar(1, w, sem + 3)[0])
        a = np.where((Y >= corte[None, :]) & (Y < (corte + largo)[None, :]), 255.0, a)
    return a, corte


# ------------------------------------------------------------------ el cuero

def cuero(pz, pos, nor, den, sem=3, base="#4b3324", gastado=0.4, costuras=None):
    h, w = pos.shape[:2]
    b = col(base)
    g = ruido3(pos, 1.2, sem, 4)
    gr = azar(h, w, sem + 1)
    t = 0.85 + 0.25 * g + 0.06 * (gr - 0.5)
    rgb = b * t[..., None]
    # rozaduras claras y arrugas oscuras
    roz = np.clip((ruido3(pos, 0.7, sem + 2, 3) - 0.62) * 4 * gastado, 0, 1)
    rgb = rgb * (1 - roz[..., None]) + col("#7a5a3e") * roz[..., None]
    arr = np.clip((0.42 - ruido3(pos * np.array([1, 3.0, 1]), 1.0, sem + 5, 2)) * 5, 0, 1)
    rgb *= (1 - 0.35 * arr)[..., None]
    return rgba(rgb * luz_arriba(nor, 0.1)[..., None])


# ------------------------------------------------------------------ el acero

def acero(pz, pos, nor, den, sem=4, base="#56585c", oxido=0.45, golpes=0.5):
    h, w = pos.shape[:2]
    b = col(base)
    martillo = ruido3(pos, 0.45, sem, 2)
    t = 0.86 + 0.22 * martillo + 0.18 * (ruido3(pos, 2.5, sem + 1, 3) - 0.5)
    # abolladuras: manchas oscuras con su labio claro
    ab = ruido3(pos, 0.9, sem + 2, 2)
    t *= 1 - golpes * 0.35 * np.clip((ab - 0.7) * 5, 0, 1) + golpes * 0.2 * np.clip((ab - 0.62) * 6, 0, 1) * \
        np.clip((0.7 - ab) * 8, 0, 1)
    rgb = b * t[..., None]
    # el oxido baja en regueros
    reg = ruido3(pos * np.array([1.0, 0.18, 1.0]), 0.6, sem + 3, 3)
    ox = np.clip((reg - 0.62 + oxido * 0.3) * 3.5, 0, 1) * (0.5 + 0.5 * ruido3(pos, 1.5, sem + 4, 2))
    rgb = rgb * (1 - 0.8 * ox[..., None]) + col("#6b3a1f") * 0.8 * ox[..., None]
    # brillo en lo que mira arriba
    rgb *= (1 + 0.25 * np.clip(nor[..., 1], 0, 1) ** 2)[..., None]
    return rgba(rgb)


# ------------------------------------------------------------------ la piel seca de los huecos

def piel(pz, pos, nor, den, sem=5, base="#6e6152", cavidades=None, claro=0.0):
    """Piel seca y gris de los huecos: manchas, arrugas, venas y lo hundido mas oscuro (`cavidades`: una funcion de pos que da
    lo hundido, 0..1)."""
    h, w = pos.shape[:2]
    m = ruido3(pos, 0.8, sem, 4)
    t = 0.82 + 0.3 * m + 0.05 * (azar(h, w, sem + 1) - 0.5) + claro
    rgb = rampa(np.clip(t - 0.35, 0, 1), ["#2f2620", "#4a3d33", base, "#8a7b69", "#a39380"])
    # manchas violaceas y grietas finas
    vio = np.clip((ruido3(pos, 1.2, sem + 2, 3) - 0.6) * 3, 0, 1)
    rgb = rgb * (1 - 0.35 * vio[..., None]) + col("#4f4048") * 0.35 * vio[..., None]
    gr = np.abs(ruido3(pos, 0.5, sem + 3, 2) - 0.5) < 0.018
    rgb[gr] *= 0.6
    if cavidades is not None:
        c = np.clip(cavidades(pos), 0, 1)
        rgb *= (1 - 0.7 * c)[..., None]
    return rgba(rgb * luz_arriba(nor, 0.1)[..., None])
