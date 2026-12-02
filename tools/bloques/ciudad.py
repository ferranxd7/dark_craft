"""El pintor de los bloques de la Ciudad Portuaria (parte 10p; respuestas 25 y 29 del formulario de 50: "el puerto y el mercado,
casas de entramado, la ciudad alta de piedra", "los colores como la imagen: piedra clara, pizarra azul"; y "con un nivel de
detalle extremo"). Con color continuo, como la piedra de Carcava (`gotico.py`): el sillar claro de la ciudad, las losas del
muelle, el adoquinado de las calles y la pizarra azul de los tejados.

Variantes que casan: lo que cruza el borde (el sillar, la losa, el adoquin o la pizarra que pasa de un bloque al otro) sale de
la semilla comun (`b`) y lo de dentro de la de cada variante (`s`).
"""
import numpy as np

from pintor import N, ruido
import gotico as G

# ------------------------------------------------------------------------------------------------ la piedra de la ciudad
CLARA = np.array([206.0, 199.0, 183.0])     # el sillar de la ciudad (la caliza clara de los acantilados, labrada)
LOSA = np.array([188.0, 184.0, 174.0])
ADOQUIN = np.array([164.0, 160.0, 150.0])


def sillar(s, b, n=N):
    """El sillar claro de la ciudad: hiladas de sillares de caliza clara, gastados, con poca mugre."""
    return G.sillares(s, b, n, tono=CLARA, sucio=0.18, rayas=0.25, liquen=0.35, gastado=0.45)


def sillar_musgoso(s, b, n=N):
    """El sillar claro de los muros que dan al mar y de las partes bajas: con musgo en las juntas y mas sucio abajo."""
    rgb = G.sillares(s, b, n, tono=CLARA * 0.97, sucio=0.45, rayas=0.6, liquen=0.8, gastado=0.6)
    return G.musgo(rgb, s, b, n, cuanto=0.26, juntas=G.juntas_de(rgb))


def losas(s, b, n=N):
    """Las losas del muelle y de las plazas: grandes, de dos por bloque, gastadas por el paso."""
    return G.sillares(s, b, n, hiladas=(64, 64), anchos=(52, 84), junta=2, tono=LOSA, sucio=0.3, rayas=0.0, liquen=0.25,
                      gastado=0.7)


JUNTA_ARENA = np.array([98.0, 90.0, 76.0])
GRANITO_OSCURO = np.array([70.0, 70.0, 72.0])
GRANITO_CLARO = np.array([214.0, 210.0, 202.0])


def _hileras(s, b, n, altos, anchos, junta):
    """El reparto de piezas en hileras (como los sillares): la que cruza el borde de lado, comun; las demas, de la variante.
    Devuelve el numero de pieza de cada pixel (-1 en las juntas), la posicion dentro de la pieza (x, y), su tamano y la lista
    de piezas (comun, generador)."""
    rb = np.random.default_rng(b + 3)
    rs = np.random.default_rng(s * 7919 + 3)
    pid = np.full((n, n), -1, int)
    lx = np.zeros((n, n))
    ly = np.zeros((n, n))
    an = np.ones((n, n))
    al = np.ones((n, n))
    piezas = []
    y0 = 0
    for h in altos:
        w0 = int(rb.integers(anchos[0], anchos[1] + 1))
        a0 = -int(rb.integers(junta + 3, w0 - 3))
        lista = [(a0, w0, True, rb)]
        x = a0 + w0
        fin = a0 + n
        while x < fin:
            w = int(rs.integers(anchos[0], anchos[1] + 1))
            if fin - x - w < anchos[0]:
                w = fin - x
            lista.append((x, w, False, rs))
            x += w
        for (x, w, comun, r) in lista:
            k = len(piezas)
            piezas.append((comun, np.random.default_rng(int(r.integers(0, 1 << 30)))))
            for dy in range(junta, h):
                yy = y0 + dy
                for dx in range(junta, w):
                    xx = (x + dx) % n
                    pid[yy, xx] = k
                    lx[yy, xx] = dx - junta
                    ly[yy, xx] = dy - junta
                    an[yy, xx] = w - junta
                    al[yy, xx] = h - junta
        y0 += h
    return pid, lx, ly, an, al, piezas


def adoquin(s, b, n=N):
    """El adoquinado de las calles y del muelle: hileras de adoquines de granito gris, redondeados y pulidos por el paso (la
    luz arriba a la izquierda), cada uno con su tono y sus motas de mica y feldespato, con las juntas de arena oscura y
    alguna brizna de musgo en ellas."""
    altos = (16,) * 8
    pid, lx, ly, an, al, piezas = _hileras(s, b, n, altos, (14, 24), 2)
    w = G._peso(n)
    dentro = pid >= 0
    k = np.maximum(pid, 0)
    tono = np.array([p[1].normal(0, 0.07) for p in piezas])[k]
    mezcla = np.array([p[1].uniform(0, 1) for p in piezas])[k]
    # el abombado: alto en el centro, cae en los bordes (esquinas redondeadas)
    u = (lx + 0.5) / an * 2 - 1
    v = (ly + 0.5) / al * 2 - 1
    ex = np.clip(np.abs(u) * an / 2 - (an / 2 - 3), 0, None) / 3
    ey = np.clip(np.abs(v) * al / 2 - (al / 2 - 3), 0, None) / 3
    r = np.sqrt(ex * ex + ey * ey)
    esquina = dentro & (r > 1.0)
    h = np.where(dentro, np.sqrt(np.clip(1 - r * r, 0, 1)) * 2.0 + 0.8 * (1 - u * u) * (1 - v * v), 0)
    gx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    gy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    luz = np.array([-0.55, -0.62, 0.56])
    luz = luz / np.linalg.norm(luz)
    lam = (-gx * luz[0] - gy * luz[1] + luz[2]) / np.sqrt(gx * gx + gy * gy + 1) / luz[2]
    base = ADOQUIN * (1 - 0.35 * mezcla[..., None]) + np.array([150.0, 152.0, 156.0]) * 0.35 * mezcla[..., None]
    rgb = base * ((1 + tono) * np.clip(lam, 0.62, 1.22))[..., None]
    # lo pulido de arriba: algo mas claro en el centro
    rgb = rgb * (1 + 0.06 * np.clip(1 - np.abs(u), 0, 1) * np.clip(1 - np.abs(v), 0, 1))[..., None]
    # las motas del granito (de la variante dentro, comunes cerca del borde)
    rng = np.random.default_rng(s + 5)
    rngc = np.random.default_rng(b + 5)
    a = G._mezcla(rngc.random((n, n)), rng.random((n, n)), w)
    rgb = np.where((dentro & (a < 0.025))[..., None], rgb * 0.45 + GRANITO_OSCURO * 0.55, rgb)
    rgb = np.where((dentro & (a > 0.975))[..., None], rgb * 0.5 + GRANITO_CLARO * 0.5, rgb)
    grano = G._mezcla(ruido(b + 7, base=40, octavas=2, n=n), ruido(s + 7, base=40, octavas=2, n=n), w)
    rgb = rgb * (1 + 0.08 * (grano - 0.5))[..., None]
    # las juntas de arena, con la sombra de la piedra de encima y alguna brizna
    arena = JUNTA_ARENA * (0.8 + 0.4 * ruido(b + 9, base=32, octavas=2, n=n))[..., None]
    hueco = ~dentro | esquina
    rgb = np.where(hueco[..., None], arena, rgb)
    sombra = np.roll(dentro & ~esquina, 1, axis=0) & hueco
    rgb = np.where(sombra[..., None], rgb * 0.7, rgb)
    musgo = hueco & (G._mezcla(ruido(b + 11, base=10, octavas=3, n=n), ruido(s + 11, base=10, octavas=3, n=n), w) > 0.72)
    rgb = np.where(musgo[..., None], G.MUSGO * (0.8 + 0.5 * grano[..., None]), rgb)
    return np.clip(rgb, 0, 255)


# ------------------------------------------------------------------------------------------------ la pizarra azul
AZUL = np.array([62.0, 74.0, 104.0])
AZUL_FRIO = np.array([54.0, 64.0, 92.0])
AZUL_GRIS = np.array([82.0, 88.0, 102.0])
AZUL_HONDO = np.array([24.0, 28.0, 40.0])


def pizarra_azul(s, b, n=N, alto=16, anchos=(20, 34), colores=None):
    """Las pizarras azules de los tejados (como las de la imagen): hiladas de piezas rectangulares; cada una tapa la parte de
    arriba de las de debajo, asi se ve su mitad de abajo, con el canto de abajo que coge la luz y la sombra que echa sobre la
    hilada siguiente; cada pieza con su tono (de azul a gris), la exfoliacion fina, alguna esquina rota y algo de liquen."""
    azul, azul_frio, azul_gris, azul_hondo = colores or (AZUL, AZUL_FRIO, AZUL_GRIS, AZUL_HONDO)
    rb = np.random.default_rng(b + 7)
    rs = np.random.default_rng(s * 7919 + 7)
    pid = np.full((n, n), -1, int)
    ly = np.zeros((n, n))
    lx = np.zeros((n, n))
    an = np.ones((n, n))
    piezas = []   # (comun, tono, mezcla, semilla, rota)
    for fila in range(n // alto):
        y0 = fila * alto
        w0 = int(rb.integers(anchos[0], anchos[1] + 1))
        a0 = -int(rb.integers(3, w0 - 3))       # la pieza que cruza el borde de lado (comun; cada hilada, otra junta)
        lista = [(a0, w0, True, rb)]
        x = a0 + w0
        fin = a0 + n
        while x < fin:
            w = int(rs.integers(anchos[0], anchos[1] + 1))
            if fin - x - w < anchos[0]:
                w = fin - x
            lista.append((x, w, False, rs))
            x += w
        for (x, w, comun, r) in lista:
            k = len(piezas)
            piezas.append((comun, float(r.normal(0, 0.07)), float(r.uniform(0, 1)), int(r.integers(0, 1 << 30)),
                           float(r.uniform(0, 1))))
            caida = int(r.integers(0, 3))
            for i in range(w - 2):
                xx = (x + i) % n
                for j in range(alto - 2 - caida * (i > w - 9)):
                    yy = y0 + j
                    pid[yy, xx] = k
                    ly[yy, xx] = j
                    lx[yy, xx] = i
                    an[yy, xx] = w - 2
    w = G._peso(n)
    es_comun = np.array([p[0] for p in piezas])
    comun = np.where(pid >= 0, es_comun[np.maximum(pid, 0)], True)
    # el tono de cada pieza: entre el azul y el gris azulado, algo mas claro u oscuro
    dt = np.array([p[1] for p in piezas])[np.maximum(pid, 0)]
    mz = np.array([p[2] for p in piezas])[np.maximum(pid, 0)][..., None]
    base = azul * (1 - mz) + np.where(mz > 0.7, azul_gris, azul_frio) * mz
    # la exfoliacion: rayas finas de lado, y el grano
    fino_c = ruido(b + 11, base=48, octavas=2, n=n)
    fino_v = ruido(s + 11, base=48, octavas=2, n=n)
    fino = np.where(comun, fino_c, fino_v)
    capas = np.sin((np.arange(n)[:, None] + 3 * fino) * 2.2) * 0.5 + 0.5
    k = 1 + dt + 0.05 * (fino - 0.5) + 0.03 * (capas - 0.5)
    # lo de arriba de cada pieza queda bajo la de encima: mas oscuro; el canto de abajo coge la luz
    fy = ly / (alto - 2)
    k = k * (0.86 + 0.18 * fy)
    canto = (pid >= 0) & (np.roll(pid, -1, axis=0) != pid)
    k = np.where(canto, k * 1.22, k)
    lado = (pid >= 0) & (np.roll(pid, 1, axis=1) != pid)       # el canto de la izquierda, con algo de luz
    k = np.where(lado, k * 1.08, k)
    rgb = base * k[..., None]
    # entre pieza y pieza: el hondo, y la sombra que echa cada pieza sobre la de debajo
    hueco = pid < 0
    rgb = np.where(hueco[..., None], azul_hondo, rgb)
    sombra = np.zeros((n, n))
    for d in range(1, 4):
        sombra = np.maximum(sombra, (np.roll(canto, d, axis=0) & (pid >= 0)) * (1 - 0.28 * d))
    rgb = rgb * (1 - 0.38 * sombra[..., None])
    # alguna esquina rota (de las de dentro) y liquen gris y amarillo (poco)
    rotas = np.array([p[4] for p in piezas])[np.maximum(pid, 0)]
    esquina = (pid >= 0) & (rotas > 0.82) & (lx > an - 7) & (ly > alto - 2 - 7) & ((lx - (an - 7)) + (ly - (alto - 9)) > 6)
    rgb = np.where((esquina & (w > 0.99))[..., None], azul_hondo * 1.3, rgb)
    lc = G._manchas(b + 21, n, cuantas=3, radio=(0.8, 2.0)) * (w < 0.5)
    lv = G._manchas(s + 21, n, cuantas=6, radio=(0.8, 2.2)) * w
    lq = np.maximum(lc, lv) * (pid >= 0)
    tipo = ruido(b + 23, base=4, octavas=1, n=n)
    col = np.where((tipo > 0.55)[..., None], G.LIQUEN_AMARILLO * 0.9, G.LIQUEN_GRIS * 0.85)
    rgb = rgb * (1 - 0.7 * lq[..., None]) + col * (0.7 * lq[..., None])
    return np.clip(rgb, 0, 255)


# ------------------------------------------------------------------------------------------------ el entramado
CAL = np.array([228.0, 222.0, 206.0])        # el enlucido de cal de las casas
CAL_SUCIA = np.array([196.0, 186.0, 164.0])
CAL_FRIA = np.array([214.0, 214.0, 208.0])
ROBLE = np.array([84.0, 58.0, 38.0])          # el roble oscuro de las vigas
ROBLE_CLARO = np.array([118.0, 86.0, 56.0])
ROBLE_HONDO = np.array([40.0, 27.0, 18.0])


def enlucido(s, b, n=N, sucio=0.5):
    """El enlucido de cal de las casas: blanco calido, con el grano de la llana, manchas de humedad y polvo (mas abajo),
    alguna grieta fina y algun desconchon con la piedra de debajo."""
    w = G._peso(n)
    grano = G._mezcla(ruido(b + 31, base=40, octavas=2, n=n), ruido(s + 31, base=40, octavas=2, n=n), w)
    llana = G._mezcla(ruido(b + 32, base=9, octavas=3, n=n), ruido(s + 32, base=9, octavas=3, n=n), w)
    tono = G._mezcla(ruido(b + 33, base=2, octavas=2, n=n), ruido(s + 33, base=2, octavas=2, n=n), w)[..., None]
    base = CAL * (1 - 0.3 * tono) + CAL_FRIA * 0.3 * tono
    rgb = base * (1 + 0.035 * (grano - 0.5) + 0.05 * (llana - 0.5))[..., None]
    # manchas de humedad y de polvo
    m = G._mezcla(ruido(b + 34, base=4, octavas=4, n=n), ruido(s + 34, base=4, octavas=4, n=n), w)
    k = (np.clip((m - 0.58) / 0.3, 0, 1) * sucio)[..., None]
    rgb = rgb * (1 - 0.5 * k) + CAL_SUCIA * 0.5 * k
    ry = G._rayas(b + 35, n, cuantas=5, largo=(40, 110), ancho=(2, 6))
    rgb = rgb * (1 - 0.12 * sucio * ry[..., None]) + G.PATINA * 0.12 * sucio * ry[..., None]
    # grietas finas (de la variante, dentro)
    rng = np.random.default_rng(s + 37)
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    for _ in range(2):
        x0, y0 = rng.uniform(20, n - 20), rng.uniform(20, n - 40)
        largo = rng.uniform(14, 34)
        tt = np.clip((Y - y0) / largo, 0, 1)
        cx = x0 + (Y - y0) * rng.uniform(-0.4, 0.4) + 1.6 * np.sin((Y - y0) * 0.35 + x0)
        g = (Y >= y0) & (Y <= y0 + largo) & (np.abs(X - cx) < 0.6 * (1 - 0.6 * tt)) & (w > 0.99)
        rgb[g] *= 0.86
    return np.clip(rgb, 0, 255)


def _veta(sem, n, a_lo_largo):
    """La veta de la madera: rayas finas a lo largo (x si `a_lo_largo` es 'x', y si es 'y') que ondean, y el grano."""
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    u, v = (X, Y) if a_lo_largo == "x" else (Y, X)
    r = ruido(sem, base=3, octavas=3, n=n)
    onda = 3.0 * np.sin(u / n * 2 * np.pi * 2 + 6 * r) + 2.0 * r
    rayas = np.sin((v + onda) * 1.6) * 0.5 + 0.5
    fino = ruido(sem + 1, base=48, octavas=2, n=n)
    return 0.6 * rayas + 0.4 * fino


def _viga(rgb, mascara, sem, n, a_lo_largo, alto):
    """Pinta la madera de una viga donde `mascara` (con su veta y su bisel: luz arriba e izquierda, sombra abajo y derecha;
    `alto` da la distancia al borde de la viga para el bisel)."""
    v = _veta(sem, n, a_lo_largo)
    col = ROBLE * (0.78 + 0.4 * v[..., None])
    col = np.where((v > 0.86)[..., None], ROBLE_CLARO, col)
    col = np.where((v < 0.12)[..., None], ROBLE_HONDO * 1.4, col)
    return np.where(mascara[..., None], col, rgb)


def entramado(s, b, n=N, figura="marco"):
    """Un panel de entramado: el enlucido de cal con las vigas de roble oscuro en los cuatro bordes (de 12: con las del bloque
    de al lado hacen una de 24) y la figura en medio: `marco` (nada), `cruz` (la cruz de San Andres), `diagonal` (una
    tornapunta; `contra`, al otro lado), `poste` (un pie derecho) o `travesano` (una riostra de lado). Las vigas, hundidas un poco en la cal (la sombra
    que echan), con su veta y su bisel."""
    w = G._peso(n)
    rgb = _mezclar_enlucido(s, b, n)
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    d_borde = np.minimum(np.minimum(X, n - X), np.minimum(Y, n - Y))
    ancho = 12.0
    lado = np.minimum(X, n - X) < ancho          # las vigas de los lados (de pie)
    arriba = np.minimum(Y, n - Y) < ancho        # las de arriba y abajo (tumbadas)
    figura_m = np.zeros((n, n), bool)
    dir_fig = "x"
    if figura == "cruz":
        figura_m = (np.abs(X - Y) < 8.0) | (np.abs(X - (n - Y)) < 8.0)
    elif figura == "diagonal":
        figura_m = np.abs(X - (n - Y)) < 8.0
    elif figura == "contra":
        figura_m = np.abs(X - Y) < 8.0              # la tornapunta al otro lado (parte 10q: fachadas simetricas)
    elif figura == "poste":
        figura_m = np.abs(X - n / 2) < 9.0
        dir_fig = "y"
    elif figura == "travesano":
        figura_m = np.abs(Y - n / 2) < 9.0
    figura_m &= d_borde > ancho - 1
    # la sombra de las vigas sobre la cal (abajo y a la derecha de cada una)
    vigas = lado | arriba | figura_m
    sombra = np.zeros((n, n))
    for d in (1, 2, 3):
        sombra = np.maximum(sombra, (np.roll(np.roll(vigas, d, axis=0), d, axis=1) & ~vigas) * (1 - 0.3 * d))
    rgb = rgb * (1 - 0.35 * sombra[..., None])
    rgb = _viga(rgb, lado & ~arriba, b + 41, n, "y", ancho)
    rgb = _viga(rgb, arriba, b + 42, n, "x", ancho)
    if figura in ("cruz", "diagonal", "contra"):
        # la veta a lo largo de la diagonal: se gira el campo
        v = _veta(s + 43, n, "x")
        u = np.clip(((X + Y) / 2) % n, 0, n - 1).astype(int)
        vv = np.clip(((X - Y) / 2) % n, 0, n - 1).astype(int)
        vd = v[vv, u]
        col = ROBLE * (0.78 + 0.4 * vd[..., None])
        col = np.where((vd > 0.86)[..., None], ROBLE_CLARO, col)
        rgb = np.where(figura_m[..., None], col, rgb)
    elif figura in ("poste", "travesano"):
        rgb = _viga(rgb, figura_m, s + 43, n, dir_fig, 9.0)
    # los biseles: luz en el canto de arriba e izquierda de cada viga, sombra abajo y derecha
    arriba_luz = vigas & ~np.roll(vigas, 1, axis=0)
    izq_luz = vigas & ~np.roll(vigas, 1, axis=1)
    abajo_s = vigas & ~np.roll(vigas, -1, axis=0)
    der_s = vigas & ~np.roll(vigas, -1, axis=1)
    rgb = np.where(arriba_luz[..., None], rgb * 1.25, rgb)
    rgb = np.where(izq_luz[..., None], rgb * 1.12, rgb)
    rgb = np.where(abajo_s[..., None], rgb * 0.7, rgb)
    rgb = np.where(der_s[..., None], rgb * 0.8, rgb)
    # las clavijas de madera en los ensambles (las esquinas de dentro)
    for cx, cy in ((ancho * 0.5, ancho * 0.5), (n - ancho * 0.5, ancho * 0.5), (ancho * 0.5, n - ancho * 0.5),
                   (n - ancho * 0.5, n - ancho * 0.5)):
        for ddx in (-n, 0, n):
            for ddy in (-n, 0, n):
                dd = np.hypot(X - cx - ddx, Y - cy - ddy)
                rgb = np.where((dd < 1.6)[..., None], ROBLE_HONDO * 1.2, rgb)
    return np.clip(rgb, 0, 255)


def _mezclar_enlucido(s, b, n):
    return enlucido(s, b, n)


# ------------------------------------------------------------------------------------------------ las telas y lo del muelle
CREMA_LONA = np.array([226.0, 214.0, 186.0])
LONAS = {"rojo": np.array([168.0, 44.0, 36.0]), "azul": np.array([40.0, 72.0, 140.0]),
         "verde": np.array([58.0, 112.0, 70.0]), "ocre": np.array([196.0, 140.0, 52.0])}


def lona(sem, color, raya=CREMA_LONA, n=N, ancho=16, rayas=True):
    """La lona de los toldos: franjas de `color` y `raya` (o lisa), el tejido (un damero fino de hilos), pliegues suaves de lado
    a lado y algo de sucio en los bordes. Se repite de lado a lado (las franjas caben enteras)."""
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    if rayas:
        franja = (np.floor(X / ancho) % 2 == 0)[..., None]
        base = np.where(franja, color, raya)
    else:
        base = np.broadcast_to(color, (n, n, 3)).copy()
    tejido = 1 + 0.035 * ((X.astype(int) + Y.astype(int)) % 2 * 2 - 1)
    fino = ruido(sem + 1, base=48, octavas=2, n=n)
    pliegue = 1 + 0.05 * np.sin(X / n * 2 * np.pi * 2 + 0.7) + 0.03 * np.sin(Y / n * 2 * np.pi + 1.3)
    sucio = np.clip((ruido(sem + 2, base=4, octavas=3, n=n) - 0.62) / 0.3, 0, 1) * 0.10
    rgb = base * (tejido * pliegue * (1 + 0.05 * (fino - 0.5)) * (1 - sucio))[..., None]
    return np.clip(rgb, 0, 255)


def lona_borde(sem, color, raya=CREMA_LONA, n=N, ancho=16, rayas=True):
    """El faldon de delante de un toldo (RGBA): la lona hasta unos 40 pixeles y abajo las ondas (medio circulo por franja), con
    un ribete mas oscuro; lo de debajo, transparente."""
    rgb = lona(sem, color, raya, n, ancho, rayas)
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    u = (X % ancho) - ancho / 2 + 0.5
    onda = 34 + np.sqrt(np.clip((ancho / 2) ** 2 - u * u, 0, None))
    dentro = Y < onda
    ribete = dentro & (Y > onda - 2.5)
    rgb = np.where(ribete[..., None], rgb * 0.72, rgb)
    sombra = np.clip(1 - Y / 8, 0, 1) * 0.25
    rgb = rgb * (1 - sombra[..., None])
    a = np.where(dentro, 255, 0)[..., None]
    return np.concatenate([np.clip(rgb, 0, 255), a], axis=2)


CANAMO = np.array([176.0, 148.0, 100.0])
CANAMO_HONDO = np.array([92.0, 72.0, 44.0])


def cuerda(sem, n=N, grueso=10.0):
    """La cuerda de canamo: tres cabos que se retuercen en diagonal (cada uno con su luz y su sombra), fibras sueltas."""
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    fase = (X + Y * 0.9) / grueso * 2 * np.pi
    cabo = 0.5 + 0.5 * np.cos(fase)
    hondo = np.clip(1 - np.abs(np.sin(fase / 2)) * 3.2, 0, 1)
    fibra = ruido(sem + 1, base=64, octavas=2, n=n)
    v = np.clip(0.55 + 0.4 * cabo - 0.5 * hondo + 0.18 * (fibra - 0.5), 0, 1)[..., None]
    rgb = CANAMO_HONDO + (CANAMO - CANAMO_HONDO) * v * 1.12
    return np.clip(rgb, 0, 255)


def cuerda_rollo(sem, n=N):
    """Un rollo de cuerda visto desde arriba: la espiral de la cuerda (cada vuelta con su luz), el hueco de en medio y
    transparente fuera (RGBA)."""
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    cx = cy = n / 2
    r = np.hypot(X - cx, Y - cy)
    ang = np.arctan2(Y - cy, X - cx)
    paso = 9.0
    t_ = (r - ang / (2 * np.pi) * paso) / paso
    vuelta = t_ - np.floor(t_)
    perfil = np.sin(vuelta * np.pi)
    torsion = 0.5 + 0.5 * np.cos(ang * 18 + r * 0.9)
    fibra = ruido(sem + 2, base=64, octavas=2, n=n)
    v = np.clip(0.25 + 0.6 * perfil + 0.12 * torsion + 0.15 * (fibra - 0.5), 0, 1)
    luz = np.clip(0.9 + 0.2 * np.cos(ang + 2.4) * perfil, 0.7, 1.15)
    rgb = (CANAMO_HONDO + (CANAMO - CANAMO_HONDO) * v[..., None]) * luz[..., None]
    dentro = (r < n / 2 - 3) & (r > 14)
    rgb = np.where((r <= 14)[..., None], CANAMO_HONDO * 0.55, rgb)
    a = np.where(dentro | (r <= 14), 255, 0)[..., None]
    return np.concatenate([np.clip(rgb, 0, 255), a], axis=2)


def red(sem, n=N, malla=14.0):
    """La red de pesca (RGBA): la malla en rombos de cordel pardo con sus nudos, que cuelga algo floja (las lineas ondean un
    poco), y transparente entre los hilos."""
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    r = ruido(sem + 1, base=3, octavas=2, n=n)
    X2 = X + 2.0 * (r - 0.5)
    Y2 = Y + 1.5 * np.sin(X / n * 2 * np.pi * 2)
    u = (X2 + Y2) / malla
    v = (X2 - Y2) / malla
    du = np.abs(u - np.round(u)) * malla
    dv = np.abs(v - np.round(v)) * malla
    hilo = (du < 0.9) | (dv < 0.9)
    nudo = (du < 1.8) & (dv < 1.8)
    col = np.array([104.0, 92.0, 70.0]) * (0.85 + 0.3 * ruido(sem + 2, base=32, octavas=2, n=n))[..., None]
    col = np.where(nudo[..., None], col * 0.7, col)
    a = np.where(hilo | nudo, 255, 0)[..., None]
    return np.concatenate([np.clip(col, 0, 255), a], axis=2)


def pescado(sem, n=N):
    """Pescado fresco visto desde arriba (lo de dentro de una caja): sardinas y caballas en filas, plateadas con el lomo
    azul oscuro, el ojo y la cola; entre ellos, hielo picado y algo de sal."""
    rng = np.random.default_rng(sem)
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    hielo = 205 + 30 * ruido(sem + 1, base=24, octavas=2, n=n)
    rgb = np.stack([hielo * 0.92, hielo * 0.97, hielo], axis=2)
    for fila in range(7):
        y0 = 10 + fila * 17 + rng.uniform(-2, 2)
        x = rng.uniform(-30, -10)
        while x < n + 10:
            largo = rng.uniform(34, 50)
            alto = largo * rng.uniform(0.2, 0.26)
            sentido = rng.choice([-1, 1])
            cx = x + largo / 2
            cy = y0 + rng.uniform(-1.5, 1.5)
            for desp in (-n, 0, n):
                u = (X - cx - desp) * sentido / (largo / 2)
                w = (Y - cy) / (alto / 2)
                cuerpo = (np.abs(u) < 1) & ((u * u + w * w * np.clip(1 + 0.6 * u, 0.4, 1.6)) < 1)
                cola = (u < -0.95) & (u > -1.35) & (np.abs(w) < (-0.95 - u) * 3.2)
                pez = cuerpo | cola
                lomo = np.clip(-w * 1.3 + 0.2, 0, 1)
                plata = np.array([196.0, 204.0, 210.0])
                azul = np.array([46.0, 66.0, 92.0])
                col = plata * (1 - lomo[..., None]) + azul * lomo[..., None]
                col = col * (0.92 + 0.16 * np.clip(1 - np.abs(w), 0, 1))[..., None]
                rayas = (np.sin((u * 9 + w * 3)) > 0.7) & (w < -0.1)
                col = np.where(rayas[..., None], col * 0.75, col)
                ojo = np.hypot((u - 0.72) * largo / 2, w * alto / 2) < 1.3
                col = np.where(ojo[..., None], np.array([20.0, 20.0, 24.0]), col)
                rgb = np.where(pez[..., None], col, rgb)
                borde = pez & ~np.roll(pez, -1, axis=0)
                rgb = np.where(borde[..., None], rgb * 0.8, rgb)
            x += largo * rng.uniform(0.85, 1.0)
    return np.clip(rgb, 0, 255)


# ------------------------------------------------------------------------------------------------ el estandarte y el gallardete
AZUL_PANO = np.array([34.0, 62.0, 138.0])
ORO_PANO = np.array([214.0, 168.0, 64.0])
ORO_HONDO = np.array([140.0, 96.0, 30.0])
FOTOGRAMAS = 16


def _arbol_emblema(X, Y, cx, cy, s):
    """El arbol aureo del escudo de la ciudad: el tronco con dos raices y la copa redonda en tres bultos (mascara)."""
    tronco = (np.abs(X - cx) < 1.6 * s) & (Y > cy - 2 * s) & (Y < cy + 9 * s)
    raices = ((np.abs((X - cx) - (Y - cy - 9 * s) * 1.2) < 1.2 * s) | (np.abs((X - cx) + (Y - cy - 9 * s) * 1.2) < 1.2 * s)) \
        & (Y > cy + 6.5 * s) & (Y < cy + 11 * s)
    copa = (np.hypot(X - cx, Y - (cy - 7 * s)) < 7.5 * s) | (np.hypot(X - cx - 5.5 * s, Y - (cy - 3.5 * s)) < 5 * s) \
        | (np.hypot(X - cx + 5.5 * s, Y - (cy - 3.5 * s)) < 5 * s)
    return tronco | raices | copa


def estandarte(sem, n=N, fotogramas=FOTOGRAMAS):
    """El estandarte de la ciudad (dos bloques de alto: la mitad de arriba y la de abajo, cada una una tira de `fotogramas`
    dibujos que se repiten): azul hondo con la cenefa de oro y el arbol aureo en medio, y la cola de golondrina abajo. Ondea:
    los pliegues (la luz y la sombra de la tela) corren de lado y el borde de abajo se mece, mas cuanto mas abajo."""
    H = 2 * n
    Y, X = np.mgrid[0:H, 0:n].astype(float) + 0.5
    fino = np.concatenate([ruido(sem + 1, base=40, octavas=2, n=n)] * 2, axis=0)
    emblema = _arbol_emblema(X, Y, n / 2, H * 0.44, 3.3)
    hueco_tronco = emblema & (np.abs(X - n / 2) < 0.6) & (Y > H * 0.44 + 2) & (Y < H * 0.44 + 25)
    arriba, abajo = [], []
    for f in range(fotogramas):
        t = f / fotogramas
        k = (Y / H) ** 1.3                       # cuanto se mueve (nada arriba, en la barra)
        onda = np.sin(2 * np.pi * (X / n * 1.5 - t) + Y / H * 2.2)
        desp = 3.0 * k * np.sin(2 * np.pi * (t + Y / H * 0.6))
        Xd = X - desp
        corte = H - 22 * (1 - np.abs(Xd - n / 2) / (n / 2))
        dentro = (Xd > 1) & (Xd < n - 1) & (Y < corte)
        borde = dentro & ((Xd < 7) | (Xd > n - 7) | (Y > corte - 7) | ((Y > 10) & (Y < 15)))
        base = np.where(borde[..., None], ORO_PANO, AZUL_PANO)
        base = np.where((emblema & ~borde)[..., None], ORO_PANO, base)
        base = np.where(hueco_tronco[..., None], ORO_HONDO, base)
        luz = 1 + 0.16 * onda * (0.3 + 0.7 * k) + 0.05 * (fino - 0.5)
        luz = luz * (1 - 0.18 * np.clip(1 - Y / 14, 0, 1))
        rgb = np.clip(base * luz[..., None], 0, 255)
        a = np.where(dentro, 255, 0)[..., None]
        img = np.concatenate([rgb, a], axis=2)
        arriba.append(img[:n])
        abajo.append(img[n:])
    return np.concatenate(arriba, axis=0), np.concatenate(abajo, axis=0)


def gallardete(sem, n=N, fotogramas=FOTOGRAMAS):
    """El gallardete (RGBA, `fotogramas` dibujos): una banda larga y estrecha que sale del asta (a la izquierda) y acaba en
    punta, azul con una franja de oro, que ondea al viento: la onda corre hacia la punta y crece hacia ella."""
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    out = []
    for f in range(fotogramas):
        t = f / fotogramas
        k = X / n
        dy = 9.0 * k * np.sin(2 * np.pi * (X / n * 1.6 - t))
        yc = n / 2 + dy
        ancho = 26 * (1 - 0.82 * k)
        dentro = np.abs(Y - yc) < ancho / 2
        franja = np.abs(Y - yc) < ancho / 7
        base = np.where(franja[..., None], ORO_PANO, AZUL_PANO)
        pend = 2 * np.pi * 1.6 / n * 9.0 * k * np.cos(2 * np.pi * (X / n * 1.6 - t))
        luz = 1 - 0.25 * pend
        rgb = np.clip(base * luz[..., None], 0, 255)
        a = np.where(dentro, 255, 0)[..., None]
        out.append(np.concatenate([rgb, a], axis=2))
    return np.concatenate(out, axis=0)


# ------------------------------------------------------------------------------------------------ las texturas sueltas
COLORES_TOLDO = ("rojo", "azul", "verde", "ocre")


def sueltas():
    """Las texturas que comparten los adornos de la ciudad: las lonas de los toldos (con su faldon), la cuerda, el rollo de
    cuerda, la red, el pescado, el estandarte (las dos mitades) y el gallardete; {nombre: rgb o rgba} y los nombres de las que
    son tiras de fotogramas (animadas)."""
    out, anim = {}, {}
    for i, c in enumerate(COLORES_TOLDO):
        out[f"lona_{c}"] = lona(1981 + i, LONAS[c])
        out[f"lona_{c}_borde"] = lona_borde(1981 + i, LONAS[c])
    out["cuerda_trenzada"] = cuerda(1985)
    out["cuerda_rollo"] = cuerda_rollo(1986)[..., :3] * 1.0
    out["red_pesca"] = red(1987)
    out["pescado"] = pescado(1988)
    arriba, abajo = estandarte(1989)
    out["estandarte_puerto_arriba"], out["estandarte_puerto_abajo"] = arriba, abajo
    out["gallardete_puerto"] = gallardete(1990)
    for k in ("estandarte_puerto_arriba", "estandarte_puerto_abajo", "gallardete_puerto"):
        anim[k] = 3
    return out, anim


# ------------------------------------------------------------------------------------------------ los modelos
def modelos(H):
    """Los adornos de la ciudad (como los de `adornos.modelos`: texturas, elementos mirando al norte, la forma en cajas de 0
    a 16 y las opciones: g mira a quien lo pone, p de pared, n sin choque; render: el tipo de dibujo)."""
    c = H.caja
    M = {}
    for col in COLORES_TOLDO:
        # el toldo de un puesto: la lona tendida abajo del todo del bloque (asi descansa en lo alto de los postes de debajo)
        # y el faldon de ondas delante, que cuelga por debajo (hasta y = -4,9: dentro del bloque de abajo)
        tt = {"lona": f"lona_{col}", "borde": f"lona_{col}_borde", "particle": f"lona_{col}"}
        els = [c((0, 0.05, 0), (16, 0.65, 16), "#lona", caras=("up", "down", "east", "west", "south")),
               {"from": [0, -4.85, -0.05], "to": [16, 0.65, -0.05], "shade": True,
                "faces": {"north": {"uv": [0, 0, 16, 5.5], "texture": "#borde"},
                          "south": {"uv": [16, 0, 0, 5.5], "texture": "#borde"}}}]
        M[f"toldo_{col}"] = dict(t=tt, els=els, cajas=[(0, 0, 0, 16, 0.65, 16)], opc="gn", render="minecraft:cutout")
        # el toldo de pared: la lona inclinada desde la pared (al sur) hasta delante, el faldon y dos varillas de hierro
        tt = {"lona": f"lona_{col}", "borde": f"lona_{col}_borde", "hierro": "hierro_forjado", "particle": f"lona_{col}"}
        rot = {"origin": [8, 15.5, 16], "axis": "x", "angle": -22.5}
        els = [c((0, 15.2, 0), (16, 15.8, 16), "#lona", caras=("up", "down", "east", "west"), rot=rot),
               {"from": [0, 4.2, 1.2], "to": [16, 9.4, 1.2], "shade": True,
                "faces": {"north": {"uv": [0, 0, 16, 5.2], "texture": "#borde"},
                          "south": {"uv": [16, 0, 0, 5.2], "texture": "#borde"}}},
               c((0.4, 9.0, 1.4), (1.0, 9.6, 16), "#hierro"), c((15.0, 9.0, 1.4), (15.6, 9.6, 16), "#hierro")]
        M[f"toldo_pared_{col}"] = dict(t=tt, els=els, cajas=[(0, 9, 1, 16, 16, 16)], opc="pn", render="minecraft:cutout")
    # el noray: el bolardo de hierro del muelle, con una vuelta de cuerda
    tt = {"h": "hierro_forjado", "cuerda": "cuerda_trenzada", "particle": "hierro_forjado"}
    els = [c((4, 0, 4), (12, 1, 12), "#h"), c((5, 1, 5), (11, 8.5, 11), "#h"), c((4.3, 8.5, 4.3), (11.7, 10.5, 11.7), "#h"),
           c((5.6, 10.5, 5.6), (10.4, 11, 10.4), "#h"), c((4.6, 5.5, 4.6), (11.4, 6.8, 11.4), "#cuerda")]
    M["noray"] = dict(t=tt, els=els, cajas=[(4, 0, 4, 12, 11, 12)], opc="")
    # el rollo de cuerda en el suelo (ocho lados: dos cajas en cruz)
    tt = {"arriba": "cuerda_rollo", "lado": "cuerda_trenzada", "particle": "cuerda_trenzada"}
    els = []
    for (a, b) in (((3.2, 0, 1.5), (12.8, 2.8, 14.5)), ((1.5, 0, 3.2), (14.5, 2.8, 12.8))):
        e = c(a, b, "#lado", caras=("north", "south", "east", "west", "down"))
        e["faces"]["up"] = {"texture": "#arriba", "uv": [a[0], a[2], b[0], b[2]]}
        els.append(e)
    M["rollo_cuerda"] = dict(t=tt, els=els, cajas=[(1.5, 0, 1.5, 14.5, 2.8, 14.5)], opc="g")
    # la red colgada de una pared: el palo y la malla
    tt = {"red": "red_pesca", "palo": "madera_gris", "particle": "red_pesca"}
    els = [c((0, 14.4, 14.6), (16, 15.6, 15.8), "#palo"),
           {"from": [0.5, 0.5, 15.2], "to": [15.5, 14.4, 15.2], "shade": True,
            "faces": {"north": {"uv": [0, 0, 15, 13.9], "texture": "#red"}, "south": {"uv": [15, 0, 0, 13.9], "texture": "#red"}}},
           {"from": [2, 3, 14.4], "to": [14, 13.5, 14.4], "shade": True,
            "rotation": {"origin": [8, 13.5, 14.4], "axis": "x", "angle": 22.5},
            "faces": {"north": {"uv": [2, 3, 14, 13.5], "texture": "#red"}, "south": {"uv": [14, 3, 2, 13.5], "texture": "#red"}}}]
    M["red_colgada"] = dict(t=tt, els=els, cajas=[(0, 0.5, 13, 16, 15.6, 16)], opc="pn", render="minecraft:cutout")
    # la caja de pescado: abierta, con el pescado en hielo
    tt = {"m": "caja", "pez": "pescado", "particle": "caja"}
    els = [c((1.5, 0, 2.5), (14.5, 6, 3.3), "#m"), c((1.5, 0, 12.7), (14.5, 6, 13.5), "#m"),
           c((1.5, 0, 3.3), (2.3, 6, 12.7), "#m"), c((13.7, 0, 3.3), (14.5, 6, 12.7), "#m"),
           c((2.3, 0, 3.3), (13.7, 0.6, 12.7), "#m"),
           c((2.3, 5.0, 3.3), (13.7, 5.0, 12.7), "#pez", caras=("up",), uv=[0, 0, 16, 16])]
    M["caja_pescado"] = dict(t=tt, els=els, cajas=[(1.5, 0, 2.5, 14.5, 6, 13.5)], opc="g")
    # el gallardete en su asta: la banda que ondea sale hacia el este (hasta 32: bloque y medio)
    tt = {"asta": "madera_negra", "oro": "oro_liso", "g": "gallardete_puerto", "particle": "gallardete_puerto"}
    els = [c((7.4, 0, 7.4), (8.6, 16, 8.6), "#asta"), c((7.1, 15.6, 7.1), (8.9, 16.6, 8.9), "#oro"),
           {"from": [8.6, 9.5, 8], "to": [32, 15.5, 8], "shade": False,
            "faces": {"north": {"uv": [16, 5, 0, 11], "texture": "#g"}, "south": {"uv": [0, 5, 16, 11], "texture": "#g"}}}]
    M["gallardete"] = dict(t=tt, els=els, cajas=[(7, 0, 7, 9, 16, 9)], opc="g", render="minecraft:cutout")
    return M


# ------------------------------------------------------------------------------------------------ las recetas
def t_sillar_puerto(s, b):
    return sillar(s, b)


def t_sillar_puerto_liso(s, b):
    """La piedra labrada de la ciudad (parte 10t): la caliza clara sin juntas, con el grano, las marcas finas del trinchante y
    algo de patina; la de las tallas de la catedral (tracerias, molduras, pinaculos)."""
    return G.lisa(s, b, tono=CLARA * 1.02, marcas=0.5, sucio=0.15, liquen=0.12)


def t_sillar_puerto_musgoso(s, b):
    return sillar_musgoso(s, b)


def t_losas_puerto(s, b):
    return losas(s, b)


def t_adoquin_puerto(s, b):
    return adoquin(s, b)


def t_pizarra_azul(s, b):
    return pizarra_azul(s, b)


def t_enlucido_puerto(s, b):
    return enlucido(s, b)


def t_entramado_puerto(figura):
    def f(s, b):
        return entramado(s, b, figura=figura)
    return f
