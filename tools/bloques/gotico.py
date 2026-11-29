"""El pintor de la piedra de Carcava (fase 3: la Prision de Carcava; respuestas 22-25 del formulario de la prision: piedra gris
clara gastada, mucha hiedra y musgo, "lo mas realista posible, pixel a pixel"). A diferencia de las otras piedras del mod (una
rampa de colores con tramado de Bayer), estas se pintan con color continuo: cada sillar con su tono, el grano, las manchas,
los cantos gastados con su luz y su sombra, las juntas hundidas, los chorretones de la lluvia, liquenes y musgo.

Variantes que casan: lo que cruza el borde del bloque (la piedra de cada hilada que pasa de un bloque al otro, las juntas, los
chorretones) sale de la semilla comun (`b`) y lo de dentro de la de cada variante (`s`).
"""
import numpy as np

from pintor import N, ruido

# los colores (sRGB, 0-255)
PIEDRA = np.array([168.0, 165.0, 157.0])      # caliza gris clara
CALIDA = np.array([176.0, 168.0, 152.0])
FRIA = np.array([158.0, 161.0, 162.0])
JUNTA = np.array([112.0, 108.0, 100.0])
PATINA = np.array([96.0, 94.0, 88.0])          # lo sucio
COSTRA = np.array([52.0, 51.0, 49.0])          # la costra negra de lo resguardado
LIQUEN_VERDE = np.array([142.0, 148.0, 118.0])
LIQUEN_AMARILLO = np.array([178.0, 168.0, 112.0])
LIQUEN_GRIS = np.array([196.0, 196.0, 186.0])
MUSGO_OSCURO = np.array([34.0, 42.0, 22.0])
MUSGO = np.array([62.0, 76.0, 36.0])
MUSGO_CLARO = np.array([104.0, 116.0, 56.0])


def _peso(n=N, fuera=2, dentro=9):
    """0 en los `fuera` pixeles de cada borde y 1 desde `dentro` hacia el centro (lo de la variante solo dentro)."""
    i = np.arange(n)
    d = np.minimum(i, n - 1 - i).astype(float)
    w = np.clip((d - fuera) / (dentro - fuera), 0, 1)
    return np.minimum(w[:, None], w[None, :])


def _mezcla(comun, propio, w):
    return comun * (1 - w[..., None]) + propio * w[..., None] if comun.ndim == 3 else comun * (1 - w) + propio * w


def _rayas(semilla, n=N, cuantas=10, largo=(30, 110), ancho=(1, 3)):
    """Chorretones de la lluvia: rayas verticales finas, mas oscuras arriba, que se deshacen hacia abajo (siguen de un bloque
    al de debajo: se repiten de arriba abajo)."""
    rng = np.random.default_rng(semilla)
    out = np.zeros((n, n))
    y = np.arange(n)
    for _ in range(cuantas):
        x0 = rng.uniform(0, n)
        y0 = rng.uniform(0, n)
        L = rng.uniform(*largo)
        w = rng.uniform(*ancho)
        k = rng.uniform(0.3, 1.0)
        dy = (y - y0) % n
        f = np.where(dy < L, np.clip(1 - dy / L, 0, 1) ** 1.5, 0.0) * k
        xs = np.arange(n)
        dx = np.minimum(np.abs(xs - x0), n - np.abs(xs - x0))
        meneo = np.sin(y * rng.uniform(0.05, 0.12) + rng.uniform(0, 6)) * rng.uniform(0, 1.2)
        g = np.clip(1 - np.abs(dx[None, :] - meneo[:, None]) / w, 0, 1)
        out = np.maximum(out, g * f[:, None])
    return out


def _manchas(semilla, n=N, cuantas=12, radio=(1.5, 4.5)):
    """Liquenes: rosetas pequenas (la mascara, de 0 a 1)."""
    rng = np.random.default_rng(semilla)
    out = np.zeros((n, n))
    Y, X = np.mgrid[0:n, 0:n]
    for _ in range(cuantas):
        cx, cy, r = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(*radio)
        dx = np.minimum(np.abs(X - cx), n - np.abs(X - cx))
        dy = np.minimum(np.abs(Y - cy), n - np.abs(Y - cy))
        d = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)
        borde = r * (1 + 0.25 * np.sin(ang * rng.integers(4, 8) + rng.uniform(0, 6)))
        out = np.maximum(out, np.clip((borde - d) / 1.2, 0, 1))
    return out


def piedra(semilla, n=N, tono=None):
    """La superficie de la piedra (sin juntas): el tono con manchas grandes, el grano y los poros. Devuelve rgb (n, n, 3)."""
    tono = PIEDRA if tono is None else tono
    gr = ruido(semilla + 1, base=3, octavas=3, n=n)        # manchas grandes
    md = ruido(semilla + 2, base=10, octavas=3, n=n)       # moteado
    fn = ruido(semilla + 3, base=48, octavas=2, n=n)       # grano
    rng = np.random.default_rng(semilla + 4)
    k = 1 + 0.10 * (gr - 0.5) + 0.07 * (md - 0.5) + 0.06 * (fn - 0.5)
    # el tono tira a calido o a frio por manchas
    t = ruido(semilla + 5, base=2, octavas=2, n=n)[..., None]
    base = tono * (1 - 0.35 * t) + (CALIDA * 0.5 + FRIA * 0.5) * 0.35 * t
    rgb = base * k[..., None]
    # poros: puntitos oscuros con un pixel de luz encima
    poros = (rng.random((n, n)) < 0.006) | ((rng.random((n, n)) < 0.03) & (md > 0.72))
    rgb[poros] *= 0.78
    luz = np.roll(poros, -1, axis=0) & ~poros
    rgb[luz] *= 1.06
    # cristalitos de calcita: algun punto claro
    rgb[rng.random((n, n)) < 0.006] *= 1.12
    return rgb


def sillares(s, b, n=N, hiladas=(42, 43, 43), anchos=(46, 100), junta=2, tono=None, sucio=0.35, rayas=0.35, liquen=0.5,
             gastado=0.5):
    """Hiladas de sillares: cada sillar con su tono, sus cantos gastados (luz arriba, sombra abajo, desconchones), la junta
    hundida con su sombra, chorretones y liquenes. Devuelve rgb (n, n, 3) en 0-255."""
    tono = PIEDRA if tono is None else tono
    rb = np.random.default_rng(b)
    rs = np.random.default_rng(s * 7919 + 13)
    sid = np.full((n, n), -1, int)
    loc_x = np.zeros((n, n))
    loc_y = np.zeros((n, n))
    ancho = np.ones((n, n))
    alto = np.ones((n, n))
    piedras = []   # (comun, tono, semilla)
    y0 = 0
    for h in hiladas:
        w0 = int(rb.integers(anchos[0], anchos[1] + 1))
        a0 = -int(rb.integers(junta + 6, w0 - 6))
        filas = [(a0, w0, True, rb)]
        x = a0 + w0
        fin = a0 + n
        while x < fin:
            w = int(rs.integers(anchos[0], anchos[1] + 1))
            if fin - x - w < anchos[0]:
                w = fin - x
            filas.append((x, w, False, rs))
            x += w
        for (x, w, comun, r) in filas:
            k = len(piedras)
            piedras.append((comun, float(r.normal(0, 0.06)), int(r.integers(0, 1 << 30)), r.uniform(-1, 1)))
            for dy in range(junta, h):
                yy = y0 + dy
                for dx in range(junta, w):
                    xx = (x + dx) % n
                    sid[yy, xx] = k
                    loc_x[yy, xx] = dx - junta
                    loc_y[yy, xx] = dy - junta
                    ancho[yy, xx] = w - junta
                    alto[yy, xx] = h - junta
        y0 += h
    # la superficie: la comun y la de la variante (por piedras)
    sup_c = piedra(b, n, tono)
    sup_v = piedra(s + 17, n, tono)
    es_comun = np.array([p[0] for p in piedras])
    comun = np.where(sid >= 0, es_comun[np.maximum(sid, 0)], True)
    rgb = np.where(comun[..., None], sup_c, sup_v)
    # el tono de cada sillar
    dt = np.array([p[1] for p in piedras])
    rgb *= np.where(sid >= 0, 1 + dt[np.maximum(sid, 0)], 1.0)[..., None]
    # el matiz de cada sillar: unos tiran a ocre y otros a gris azulado
    hue = np.array([p[3] for p in piedras])
    hv = np.where(sid >= 0, hue[np.maximum(sid, 0)], 0.0)[..., None]
    rgb = rgb + np.where(hv > 0, hv * (CALIDA - PIEDRA) * 0.8, -hv * (FRIA - PIEDRA) * 0.8)
    # lavado arriba por la lluvia y mas oscuro abajo
    fy = np.clip(loc_y / np.maximum(alto, 1), 0, 1)
    rgb *= np.where(sid >= 0, 1.03 - 0.07 * fy, 1.0)[..., None]
    # los cantos: luz arriba e izquierda, sombra abajo y derecha; gastados con ruido
    ruido_c = ruido(b + 31, base=24, octavas=2, n=n)
    ruido_v = ruido(s + 31, base=24, octavas=2, n=n)
    rc = np.where(comun, ruido_c, ruido_v)
    d_arriba, d_abajo = loc_y, alto - 1 - loc_y
    d_izq, d_der = loc_x, ancho - 1 - loc_x
    canto = 1 + 3.2 * gastado * rc     # lo hondo que esta gastado cada canto
    piedra_px = sid >= 0
    k = np.ones((n, n))
    k += np.where(piedra_px & (d_arriba < canto), 0.10 * (1 - d_arriba / canto), 0)
    k += np.where(piedra_px & (d_izq < canto * 0.7), 0.04 * (1 - d_izq / (canto * 0.7)), 0)
    k -= np.where(piedra_px & (d_abajo < canto), 0.16 * (1 - d_abajo / canto), 0)
    k -= np.where(piedra_px & (d_der < canto * 0.7), 0.07 * (1 - d_der / (canto * 0.7)), 0)
    # desconchones en los cantos: hoyos con sombra arriba y luz abajo
    desc_c = ruido(b + 41, base=16, octavas=3, n=n)
    desc_v = ruido(s + 41, base=16, octavas=3, n=n)
    desc = np.where(comun, desc_c, desc_v)
    cerca = np.minimum(np.minimum(d_arriba, d_abajo), np.minimum(d_izq, d_der))
    hoyo = piedra_px & (desc > 0.74 - 0.10 * gastado) & (cerca < 1.5 + 5 * (desc - 0.6))
    k = np.where(hoyo, k * 0.80, k)
    sombra_hoyo = hoyo & ~np.roll(hoyo, 1, axis=0)        # la parte de arriba del hoyo, en sombra
    k = np.where(sombra_hoyo, k * 0.85, k)
    borde_hoyo = np.roll(hoyo, 1, axis=0) & ~hoyo & piedra_px
    k = np.where(borde_hoyo, k * 1.10, k)
    rgb *= k[..., None]
    # la junta: mortero hundido, con la sombra de la piedra de encima
    j = ~piedra_px
    mort = JUNTA * (0.9 + 0.2 * ruido(b + 51, base=32, octavas=2, n=n))[..., None]
    rgb = np.where(j[..., None], mort, rgb)
    sombra = np.roll(piedra_px, 1, axis=0) & j      # la fila de junta justo debajo de una piedra
    rgb = np.where(sombra[..., None], rgb * 0.62, rgb)
    # lo sucio: mas abajo de cada sillar (el polvo que se queda) y manchas
    sucio_m = ruido(b + 61, base=5, octavas=3, n=n) * 0.6 + 0.4 * np.clip(loc_y / np.maximum(alto, 1), 0, 1)
    rgb = rgb * (1 - sucio * 0.25 * sucio_m[..., None]) + PATINA * (sucio * 0.25 * sucio_m[..., None])
    # chorretones (comunes: siguen de un bloque al de debajo)
    if rayas:
        ry = _rayas(b + 71, n, cuantas=int(6 + 10 * rayas))
        rgb = rgb * (1 - 0.32 * rayas * ry[..., None]) + PATINA * 0.6 * (0.32 * rayas * ry[..., None])
    # liquenes
    if liquen:
        lc = _manchas(b + 81, n, cuantas=int(4 + 10 * liquen)) * (_peso(n) < 0.5)
        lv = _manchas(s + 81, n, cuantas=int(4 + 10 * liquen)) * _peso(n)
        lq = np.maximum(lc, lv) * piedra_px
        tipo = ruido(b + 91, base=4, octavas=1, n=n)
        col = np.where((tipo > 0.6)[..., None], LIQUEN_AMARILLO, np.where((tipo < 0.3)[..., None], LIQUEN_GRIS, LIQUEN_VERDE))
        rgb = rgb * (1 - 0.8 * lq[..., None]) + col * (0.8 * lq[..., None])
    return np.clip(rgb, 0, 255)


def lisa(s, b, n=N, tono=None, marcas=0.6, sucio=0.25, liquen=0.35):
    """La piedra labrada sin juntas (las tallas: tracerias, molduras, pinaculos): el grano, las marcas finas del trinchante en
    diagonal y algo de pátina. Las variantes casan (lo de cerca del borde es comun)."""
    tono = PIEDRA * 1.03 if tono is None else tono

    def una(sem):
        rgb = piedra(sem, n, tono)
        # las marcas del trinchante: rayitas en diagonal, por tramos
        Y, X = np.mgrid[0:n, 0:n]
        fase = (X + Y) % 6
        tramo = ruido(sem + 7, base=6, octavas=2, n=n)
        m = (fase == 0) & (tramo > 0.55)
        rgb[m] *= 1 - 0.05 * marcas
        sucio_m = ruido(sem + 9, base=4, octavas=3, n=n)
        rgb = rgb * (1 - sucio * 0.3 * sucio_m[..., None]) + PATINA * (sucio * 0.3 * sucio_m[..., None])
        if liquen:
            lq = _manchas(sem + 11, n, cuantas=int(3 + 8 * liquen), radio=(1.2, 3.2))
            rgb = rgb * (1 - 0.7 * lq[..., None]) + LIQUEN_VERDE * (0.7 * lq[..., None])
        return rgb
    return np.clip(_mezcla(una(b), una(s + 101), _peso(n)), 0, 255)


def musgo(rgb, s, b, n=N, cuanto=0.5, juntas=None, arriba=0.0):
    """Musgo encima: matas mullidas (oscuras dentro, con puntas claras), mas en las juntas (`juntas`: la mascara) y arriba
    (`arriba`: cuanto sube la probabilidad hacia la parte de arriba del bloque)."""
    w = _peso(n)
    c = ruido(b + 201, base=6, octavas=4, n=n)
    v = ruido(s + 201, base=6, octavas=4, n=n)
    campo = _mezcla(c, v, w)
    Y = np.arange(n)[:, None] / n
    campo = campo + arriba * (1 - Y) - arriba * 0.5
    if juntas is not None:
        from scipy import ndimage
        cerca = ndimage.distance_transform_edt(~juntas)
        campo = campo * 0.75 + 0.45 * np.exp(-cerca / 2.0)
    m = campo > 1 - cuanto
    # dentro del musgo: oscuro abajo, claro en las puntas (fibras)
    fibra_c = ruido(b + 211, base=40, octavas=2, n=n)
    fibra_v = ruido(s + 211, base=40, octavas=2, n=n)
    fibra = _mezcla(fibra_c, fibra_v, w)
    hondo = np.clip((campo - (1 - cuanto)) / 0.25, 0, 1)
    col = MUSGO_OSCURO * (1 - hondo[..., None]) + MUSGO * hondo[..., None]
    col = np.where((fibra > 0.62)[..., None], MUSGO_CLARO * (0.85 + 0.3 * fibra[..., None]), col)
    col = np.where((fibra < 0.25)[..., None], col * 0.75, col)
    # el borde del musgo: sombra sobre la piedra debajo
    borde = np.roll(m, 1, axis=0) & ~m
    out = np.where(m[..., None], col, rgb)
    out = np.where(borde[..., None], out * 0.75, out)
    return np.clip(out, 0, 255)


def juntas_de(rgb):
    """La mascara de las juntas de unos sillares (lo mas oscuro y gris)."""
    lum = rgb.mean(axis=2)
    return lum < JUNTA.mean() * 0.98


# ------------------------------------------------------------------------------------------------ las recetas
def t_carcava(s, b):
    """Sillar de Carcava: la piedra de los muros."""
    return sillares(s, b)


def t_carcava_lisa(s, b):
    """Piedra labrada de Carcava: la de las tallas."""
    return lisa(s, b)


def t_carcava_musgosa(s, b):
    """Sillar de Carcava con musgo en las juntas y por abajo de cada sillar."""
    rgb = sillares(s, b, liquen=0.8, sucio=0.5)
    return musgo(rgb, s, b, cuanto=0.30, juntas=juntas_de(rgb))


def t_carcava_sucia(s, b):
    """Sillar de Carcava sucio: la costra oscura de lo resguardado y chorretones fuertes."""
    rgb = sillares(s, b, sucio=1.0, rayas=1.0, liquen=0.3, gastado=0.7)
    ry = np.maximum(_rayas(b + 301, N, cuantas=26, largo=(60, 128), ancho=(2, 6)), _rayas(b + 302, N, cuantas=14, ancho=(1, 2)))
    m = ruido(b + 303, base=8, octavas=3, n=N)
    k = np.clip(ry * (0.5 + 0.6 * m), 0, 1)[..., None] * 0.6
    rgb = rgb * 0.88
    return np.clip(rgb * (1 - k) + COSTRA * k, 0, 255)


def t_carcava_musgo(s, b):
    """La piedra labrada cubierta de musgo (lo de arriba de las cornisas y los salientes)."""
    return musgo(lisa(s, b), s, b, cuanto=0.62)


def t_estatua_carcava(s, b):
    """La piedra de las estatuas de Carcava: lisa, algo mas clara, con chorretones."""
    rgb = lisa(s, b, tono=PIEDRA * 1.06, marcas=0.2, liquen=0.5)
    ry = _rayas(b + 401, N, cuantas=8)
    return np.clip(rgb * (1 - 0.25 * ry[..., None]) + PATINA * 0.25 * ry[..., None], 0, 255)
