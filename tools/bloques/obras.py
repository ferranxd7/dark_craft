"""Lo que faltaba de los bloques (parte 8l), a N x N (tamanos de diseno de 64 por `E`; la pantalla del arcon, 256 x 256):

- arcon_*(): las caras de un arcon (lado, frente con la cerradura, tapa y el fondo de dentro) de madera con bandas de
  hierro, de planchas de hierro o de madera oscura con bandas y esquinas de oro.
- pantalla_arcon(): la pantalla de dentro de los arcones (piedra oscura, marco de hierro con un filo de oro y las casillas
  hundidas), en el sitio de las casillas del ChestMenu de tres filas.
- escalera_mano(): escaleras de mano de madera, de hierro y de cuerda (con transparencia).
- puerta_reja() y porton(): las dos mitades (abajo, arriba) de la reja que se abre y del porton de hierro.
- piedra_lisa(): la piedra de las estatuas (caliza, marmol, basalto): lisa, con grano fino, manchas suaves y chorretones.
"""
import math

import numpy as np

import madera as W
import metal as Me
import pintor as P
from pintor import E, N, ruido


def _luz_hierro(mascara, s, base=0.42):
    """La luz de unas piezas de hierro (una mascara): filo claro arriba a la izquierda, sombra abajo, algo de ruido."""
    h = mascara.astype(float)
    return base + 0.30 * np.clip(P.relieve(h), -1, 1) + 0.10 * (ruido(s, base=16, octavas=2) - 0.5)


def _remaches_en(mascara, puntos):
    """Los remaches (de E x E) en los puntos dados (en pixeles de verdad)."""
    r = np.zeros_like(mascara)
    for (y, x) in puntos:
        if 0 <= y < mascara.shape[0] and 0 <= x < mascara.shape[1]:
            r[y:y + E, x:x + E] = True
    return r


def _pintar_herraje(rgb, hierro, metal, s, remaches=None, sombra=True):
    """Pinta el herraje (hierro u oro) encima de la madera: su luz, los remaches claros con su sombra y la sombra que echa
    debajo."""
    luz = _luz_hierro(hierro, s)
    if remaches is not None:
        luz = np.where(remaches, 0.97, luz)
        sr = (np.roll(remaches, 1, axis=0) | np.roll(remaches, 1, axis=1)) & ~remaches
        luz = np.where(sr & hierro, np.maximum(luz - 0.22, 0.05), luz)
    met = metal.pintar(np.clip(luz, 0, 1), 0.5)
    if sombra:
        bajo = (~hierro) & np.roll(hierro, E, axis=0)
        rgb = np.where(bajo[..., None], rgb * 0.7, rgb)
    return np.where(hierro[..., None], met, rgb)


# ------------------------------------------------------------------ los arcones

# filas de la textura de los lados: la tapa ocupa las filas 8-24 (el bloque de y 14 a 10) y el cofre las 24-64 (y 10 a 0);
# de ancho, las columnas 4-60 (x de 1 a 15)
TAPA0, LINEA, FONDO = 8 * E, 24 * E, 64 * E
X0, X1 = 4 * E, 60 * E


def _madera_arcon(s, rampa, base=0.5, oscura=0.0):
    L = W.tablones(s, ancho=8, largos=(64, 64), base=base, nudos=0.25, clavos=False)
    return rampa.pintar(np.clip(L.v - oscura, 0, 1), 0.6)


def _planchas_arcon(s, rampa):
    L = Me.planchas(s, cols=2, filas=3, base=0.42, remaches=False, abollado=0.8, rayas=0.6)
    return rampa.pintar(L.v, 0.5)


def _bandas_lado(con_esquinas=True):
    """El herraje de un lado del arcon: el borde de arriba de la tapa, las dos bandas de la linea de la tapa, la del pie y
    las dos esquineras."""
    n = N
    m = np.zeros((n, n), dtype=bool)
    m[TAPA0:TAPA0 + 3 * E, X0:X1] = True
    m[LINEA - 4 * E:LINEA - E, X0:X1] = True
    m[LINEA + E:LINEA + 4 * E, X0:X1] = True
    m[FONDO - 4 * E:FONDO, X0:X1] = True
    if con_esquinas:
        m[TAPA0:FONDO, X0:X0 + 5 * E] = True
        m[TAPA0:FONDO, X1 - 5 * E:X1] = True
    rem = []
    for y in (TAPA0 + E, LINEA - 3 * E, LINEA + 2 * E, FONDO - 3 * E):
        for x in range(X0 + 9 * E, X1 - 8 * E, 8 * E):
            rem.append((y, x))
    for x in (X0 + 2 * E, X1 - 3 * E):
        for y in range(TAPA0 + 6 * E, FONDO - 4 * E, 8 * E):
            rem.append((y, x))
    return m, _remaches_en(m, rem)


def arcon_lado(s, tipo, rampas):
    """Un lado del arcon (tambien la parte de atras)."""
    if tipo == "hierro":
        rgb = _planchas_arcon(s, rampas["cuerpo"])
    else:
        rgb = _madera_arcon(s, rampas["cuerpo"], base=0.5 if tipo == "roble" else 0.42)
    m, rem = _bandas_lado()
    if tipo == "oro":
        # esquinas labradas: un triangulo de oro en cada esquina de la tapa y del cofre
        ys, xs = np.mgrid[0:N, 0:N]
        for (cy, cx, dy, dx) in ((TAPA0, X0, 1, 1), (TAPA0, X1 - 1, 1, -1), (FONDO - 1, X0, -1, 1), (FONDO - 1, X1 - 1, -1, -1)):
            m |= ((ys - cy) * dy >= 0) & ((xs - cx) * dx >= 0) & ((ys - cy) * dy + (xs - cx) * dx < 11 * E)
    return _pintar_herraje(rgb, m, rampas["herraje"], s + 3, rem)


def arcon_frente(s, tipo, rampas):
    """El frente: un lado y, en medio, la cerradura (una placa que cruza la linea de la tapa, el ojo de la llave y la
    lengueta que baja de la tapa)."""
    rgb = arcon_lado(s, tipo, rampas).astype(float)
    ys, xs = np.mgrid[0:N, 0:N]
    c = N // 2
    placa = (np.abs(xs - c + 0.5) < 8 * E) & (ys >= LINEA - 2 * E) & (ys < LINEA + 16 * E)
    placa &= ~((ys > LINEA + 12 * E) & (np.abs(xs - c + 0.5) > 8 * E - (ys - LINEA - 12 * E)))
    lengueta = (np.abs(xs - c + 0.5) < 3 * E) & (ys >= LINEA - 8 * E) & (ys < LINEA + 4 * E)
    m = placa | lengueta
    rem = _remaches_en(m, [(LINEA + E, c - 6 * E), (LINEA + E, c + 5 * E), (LINEA + 11 * E, c - 6 * E), (LINEA + 11 * E, c + 5 * E)])
    rgb = _pintar_herraje(rgb, m, rampas["herraje"], s + 9, rem)
    # el ojo de la llave: un circulo y su ranura, hundidos
    ojo = (((xs - c + 0.5) / E) ** 2 + ((ys - LINEA) / E - 6) ** 2 < 3.2) | ((np.abs(xs - c + 0.5) < E) & (ys >= LINEA + 6 * E) & (ys < LINEA + 11 * E))
    rgb = np.where(ojo[..., None], rgb * 0.18, rgb)
    return rgb


def arcon_tapa(s, tipo, rampas):
    """La cara de arriba de la tapa: tablas (o planchas) con su marco de hierro y dos bandas que la cruzan."""
    if tipo == "hierro":
        rgb = _planchas_arcon(s + 5, rampas["cuerpo"])
    else:
        rgb = _madera_arcon(s + 5, rampas["cuerpo"], base=0.52 if tipo == "roble" else 0.44)
    m = np.zeros((N, N), dtype=bool)
    m[X0:X0 + 4 * E, X0:X1] = True
    m[X1 - 4 * E:X1, X0:X1] = True
    m[X0:X1, X0:X0 + 4 * E] = True
    m[X0:X1, X1 - 4 * E:X1] = True
    m[X0:X1, 18 * E:23 * E] = True
    m[X0:X1, 41 * E:46 * E] = True
    rem = [(y, x) for y in range(X0 + 7 * E, X1 - 4 * E, 8 * E) for x in (20 * E, 43 * E)]
    rem += [(X0 + E, x) for x in range(X0 + 6 * E, X1 - 4 * E, 8 * E)] + [(X1 - 2 * E, x) for x in range(X0 + 6 * E, X1 - 4 * E, 8 * E)]
    if tipo == "oro":
        ys, xs = (np.mgrid[0:N, 0:N] + 0.5) / E
        rombo = np.abs(xs - 32) + np.abs(ys - 32) < 9
        m |= rombo & ~(np.abs(xs - 32) + np.abs(ys - 32) < 5)
    return _pintar_herraje(rgb, m, rampas["herraje"], s + 11, _remaches_en(m, rem))


def arcon_dentro(s, rampa):
    """El fondo de dentro: tablas oscuras con la sombra de las paredes."""
    rgb = _madera_arcon(s, rampa, base=0.32).astype(float)
    ys, xs = np.mgrid[0:N, 0:N]
    d = np.minimum.reduce([xs - X0, X1 - 1 - xs, ys - X0, X1 - 1 - ys]).astype(float)
    sombra = np.clip(1 - d / (10 * E), 0, 1)
    return rgb * (1 - 0.55 * sombra[..., None])


# ------------------------------------------------------------------ la pantalla de los arcones

def pantalla_arcon(semilla=4242, filas=3):
    """La pantalla de un arcon de `filas` filas (como el ChestMenu: casillas del arcon desde (7, 17), las del jugador desde
    y = 84 + (filas - 3) * 18 y la barra 4 mas abajo): piedra oscura, marco de hierro con un filo de oro, las casillas
    hundidas con su bisel y, entre el arcon y el jugador, una cenefa. RGBA de 256 x 256 (lo de fuera, transparente)."""
    ancho, alto = 176, 114 + filas * 18
    img = np.zeros((256, 256, 4))
    piedra = P.Rampa(["#0d0c0f", "#131217", "#1a181f", "#211f27", "#29262f", "#312e38"])
    hierro = P.Rampa(["#08090b", "#121418", "#1d2026", "#2a2e36", "#3a3f48", "#4c525c", "#646b76"])
    oro = P.Rampa(["#3a2608", "#5a3c0e", "#7d5616", "#a3721f", "#c8942c", "#e8bb4a", "#f8db74"])
    ys, xs = np.mgrid[0:256, 0:256]
    dentro = (xs < ancho) & (ys < alto)
    # la piedra: sillares grandes y bajos, muy oscuros
    L = P.sillares(semilla, hiladas=(16 // E,) * (4 * E), anchos=(30 // E, 60 // E), desconchones=0.1, grietas=0.1)
    v = np.tile(L.v, (256 // N + 1, 256 // N + 1))[:256, :256]
    base = piedra.pintar(np.clip(0.5 + 0.6 * (v - 0.5), 0, 1), 0.5).astype(float)
    # el marco: 4 de hierro con un filo de oro dentro y las esquinas redondeadas
    borde = np.minimum.reduce([xs, ancho - 1 - xs, ys, alto - 1 - ys])
    marco = dentro & (borde < 4)
    filo = dentro & (borde == 4)
    luz_m = 0.35 + 0.35 * (borde == 0) * 0 + 0.25 * ((xs < 2) | (ys < 2)) - 0.15 * ((xs > ancho - 3) | (ys > alto - 3))
    luz_m = luz_m + 0.08 * (ruido(semilla + 1, base=32, octavas=2, n=64).repeat(4, 0).repeat(4, 1)[:256, :256] - 0.5)
    rgb = np.where(marco[..., None], hierro.pintar(np.clip(luz_m, 0, 1), 0.4), base)
    rgb = np.where(filo[..., None], oro.pintar(np.full((256, 256), 0.55), 0.3), rgb)
    # remaches del marco
    for x in list(range(10, ancho - 6, 16)):
        for y in (1, alto - 3):
            rgb[y:y + 2, x:x + 2] = oro.pintar(np.array([[0.85, 0.7], [0.6, 0.45]]), 0.0)
    for y in list(range(10, alto - 6, 16)):
        for x in (1, ancho - 3):
            rgb[y:y + 2, x:x + 2] = oro.pintar(np.array([[0.85, 0.7], [0.6, 0.45]]), 0.0)
    # esquinas fuera del redondeo: transparentes
    alfa = np.where(dentro, 255, 0).astype(float)
    for (cx, cy) in ((0, 0), (ancho - 1, 0), (0, alto - 1), (ancho - 1, alto - 1)):
        alfa[cy, cx] = 0

    def casilla(x, y):
        # 18 x 18: fondo hundido, sombra arriba y a la izquierda, filo claro abajo y a la derecha
        nonlocal rgb
        rgb[y:y + 18, x:x + 18] = piedra.pintar(np.full((18, 18), 0.08), 0.0)
        rgb[y:y + 1, x:x + 17] = hierro.pintar(np.full((1, 17), 0.05), 0.0)
        rgb[y:y + 17, x:x + 1] = hierro.pintar(np.full((17, 1), 0.05), 0.0)
        rgb[y + 17:y + 18, x + 1:x + 18] = hierro.pintar(np.full((1, 17), 0.62), 0.0)
        rgb[y + 1:y + 18, x + 17:x + 18] = hierro.pintar(np.full((17, 1), 0.62), 0.0)
        rgb[y + 1:y + 17, x + 1:x + 17] = rgb[y + 1:y + 17, x + 1:x + 17] * 0.9 + piedra.pintar(
            np.full((16, 16), 0.18), 0.0) * 0.1

    for f in range(filas):
        for c in range(9):
            casilla(7 + c * 18, 17 + f * 18)
    yj = 84 + (filas - 3) * 18
    for f in range(3):
        for c in range(9):
            casilla(7 + c * 18, yj + f * 18)
    for c in range(9):
        casilla(7 + c * 18, yj + 58)
    # la cenefa entre el arcon y el jugador (en el hueco donde el juego pondria "Inventario": no se escribe)
    yc = 17 + filas * 18 + 5
    rgb[yc + 1:yc + 2, 12:ancho - 12] = oro.pintar(np.full((1, ancho - 24), 0.45), 0.0)
    for k in range(5):
        rgb[yc + 1 - k:yc + 2 + k, ancho // 2 - (4 - k):ancho // 2 + (4 - k)] = oro.pintar(np.full((1 + 2 * k, 8 - 2 * k), 0.6 - 0.06 * k), 0.0)
    img[..., :3] = rgb
    img[..., 3] = alfa
    return img


# ------------------------------------------------------------------ escaleras de mano

def escalera_mano(semilla, tipo, rampas):
    """Una escalera de mano (RGBA): dos largueros y cuatro peldanos por bloque. `madera`: todo de madera con clavos;
    `hierro`: largueros de pletina remachada y peldanos redondos; `cuerda`: largueros de cuerda trenzada y peldanos de
    madera atados."""
    img = np.zeros((N, N, 4))
    ys, xs = np.mgrid[0:N, 0:N] // E      # en pixeles de diseno
    larg = ((xs >= 6) & (xs < 14)) | ((xs >= 50) & (xs < 58))
    peld = np.zeros((N, N), dtype=bool)
    for y0 in (5, 21, 37, 53):
        peld |= (ys >= y0) & (ys < y0 + 6) & (xs >= 10) & (xs < 54)
    if tipo == "cuerda":
        larg = ((xs >= 8) & (xs < 13)) | ((xs >= 51) & (xs < 56))
    veta_v = W.ruido_estirado(semilla + 1, 32, 2, octavas=2)
    veta_h = W.ruido_estirado(semilla + 2, 2, 32, octavas=2)
    if tipo == "hierro":
        # largueros: pletina con filo claro a la izquierda y remaches; peldanos: barras redondas
        lx = np.where(xs < 32, xs - 6, xs - 50)
        luz_l = 0.42 + 0.25 * (lx == 0) - 0.2 * (lx == 7) + 0.06 * (veta_v - 0.5)
        lp = ys.copy()
        for y0 in (5, 21, 37, 53):
            lp = np.where((ys >= y0) & (ys < y0 + 6), ys - y0, lp)
        luz_p = 0.55 + 0.35 * np.cos((lp + 0.5) / 6 * math.pi) * -1 * 0 + 0.3 * (1 - np.abs(lp - 1.5) / 3) - 0.2 * (lp >= 5)
        rgb = np.where(larg[..., None], rampas["hierro"].pintar(np.clip(luz_l, 0, 1), 0.4),
                       rampas["hierro"].pintar(np.clip(luz_p, 0, 1), 0.4))
        rem = np.zeros((N, N), dtype=bool)
        for y0 in (5, 21, 37, 53):
            for xr in (9, 10, 53, 54):
                rem[(y0 + 2) * E:(y0 + 4) * E, xr * E:(xr + 1) * E] = True
        rgb = np.where(rem[..., None], rampas["hierro"].pintar(np.full((N, N), 0.95), 0.0), rgb)
        forma = larg | peld
    else:
        madera = rampas["madera"]
        lx = np.where(xs < 32, xs - 6, xs - 50)
        luz_l = 0.5 + 0.12 * (veta_v - 0.5) + 0.15 * (lx <= 1) - 0.2 * (lx >= 6)
        lp = np.zeros((N, N))
        for y0 in (5, 21, 37, 53):
            lp = np.where((ys >= y0) & (ys < y0 + 6), ys - y0, lp)
        luz_p = 0.48 + 0.12 * (veta_h - 0.5) + 0.16 * (lp <= 1) - 0.22 * (lp >= 5)
        rgb_l = madera.pintar(np.clip(luz_l, 0, 1), 0.6)
        rgb_p = madera.pintar(np.clip(luz_p, 0, 1), 0.6)
        if tipo == "cuerda":
            # la cuerda: hebras en diagonal que se repiten cada 4 pixeles, con su luz
            hebra = ((ys + np.where(xs < 32, xs - 8, xs - 51) * 1) % 4)
            luz_c = 0.35 + 0.18 * (hebra == 0) + 0.1 * (hebra == 1) - 0.12 * (hebra == 3)
            rgb_l = rampas["cuerda"].pintar(np.clip(luz_c + 0.05 * (veta_v - 0.5), 0, 1), 0.3)
        rgb = np.where(larg[..., None], rgb_l, rgb_p)
        # la sombra del larguero sobre el peldano y los clavos (o las ataduras de cuerda)
        som = peld & ~larg & (((xs >= 14) & (xs < 15)) | ((xs >= 58) & (xs < 59)))
        rgb = np.where(som[..., None], rgb * 0.7, rgb)
        forma = larg | peld
        for y0 in (5, 21, 37, 53):
            if tipo == "cuerda":
                at = ((ys >= y0 - 1) & (ys < y0 + 7) & (((xs >= 7) & (xs < 14)) | ((xs >= 50) & (xs < 57))))
                luz_a = 0.3 + 0.2 * (((ys - y0) % 2) == 0)
                rgb = np.where(at[..., None], rampas["cuerda"].pintar(np.clip(luz_a, 0, 1), 0.0), rgb)
                forma |= at
            else:
                for xc in (9, 53):
                    clavo = rampas["hierro"].pintar(np.array([[0.8, 0.6], [0.5, 0.3]]), 0.0)
                    rgb[(y0 + 2) * E:(y0 + 4) * E, xc * E:(xc + 2) * E] = clavo.repeat(E, 0).repeat(E, 1)
    img[..., :3] = rgb
    img[..., 3] = np.where(forma, 255, 0)
    return img


# ------------------------------------------------------------------ puertas especiales

def _marco_puerta(mitad, grueso=4):
    """El marco de una mitad de puerta: los dos lados y, abajo (mitad 0) o arriba (mitad 1), el travesano."""
    grueso *= E
    m = np.zeros((N, N), dtype=bool)
    m[:, :grueso] = True
    m[:, N - grueso:] = True
    if mitad == 0:
        m[N - grueso:, :] = True
    else:
        m[:grueso, :] = True
    return m


def puerta_reja(semilla, rampa):
    """La reja que se abre: marco de hierro, barrotes redondos cada 8 pixeles con lo de en medio transparente, dos
    travesanos por mitad, puntas de lanza arriba y la cerradura. Devuelve [(rgb, alfa) de abajo, de arriba]."""
    out = []
    ys, xs = np.mgrid[0:N, 0:N] // E      # en pixeles de diseno
    ysf, xsf = (np.mgrid[0:N, 0:N] + 0.5) / E
    for mitad in (0, 1):
        hierro = _marco_puerta(mitad)
        barra = np.zeros((N, N), dtype=bool)
        for bx in range(10, 64 - 6, 8):
            barra |= (xs >= bx) & (xs < bx + 3)
        hierro |= barra
        for ty in ((20, 44) if mitad == 0 else (18, 44)):
            hierro[ty * E:(ty + 3) * E, :] = True
        if mitad == 1:
            # puntas de lanza sobre el travesano de arriba de la reja (por dentro del marco)
            for bx in range(10, 64 - 6, 8):
                cx = bx + 1
                punta = (ys >= 6) & (ys < 12) & (np.abs(xs - cx) <= (ys - 6) // 2)
                hierro |= punta
        else:
            # la cerradura: una caja con su ojo en el travesano de arriba de la mitad de abajo
            caja = (xs >= 44) & (xs < 56) & (ys >= 4) & (ys < 16)
            hierro |= caja
        luz = _luz_hierro(hierro, semilla + 7 * mitad, base=0.45)
        # los barrotes, redondos: claro a la izquierda, oscuro a la derecha
        rel = np.where(barra, ((xs - 10) % 8), -1)
        luz = np.where(barra & (rel == 0), luz + 0.18, luz)
        luz = np.where(barra & (rel == 2), luz - 0.18, luz)
        rgb = rampa.pintar(np.clip(luz, 0, 1), 0.45).astype(float)
        if mitad == 0:
            ojo = ((xsf - 50.5) ** 2 + (ysf - 9.5) ** 2 < 2.5) | ((np.abs(xsf - 50.5) < 1) & (ysf >= 9.5) & (ysf < 13.5))
            rgb = np.where(ojo[..., None], rgb * 0.2, rgb)
        alfa = np.where(hierro, 255, 0)
        out.append((rgb, alfa))
    return out


def porton(semilla, rampa, oxido=None):
    """El porton de hierro: planchas remachadas, clavos en rejilla, un ventanuco con rejas en la mitad de arriba y una
    argolla en la de abajo. Devuelve [(rgb, alfa) de abajo, de arriba]."""
    out = []
    ys, xs = np.mgrid[0:N, 0:N] // E      # en pixeles de diseno
    ysf, xsf = (np.mgrid[0:N, 0:N] + 0.5) / E
    for mitad in (0, 1):
        L = Me.planchas(semilla + mitad, cols=2, filas=2, base=0.4, remaches=True, abollado=1.2, rayas=0.8)
        v = L.v.copy()
        if oxido is not None:
            ox = Me.oxido(L, semilla + 3 + mitad, 0.35)
        clavos = ((xs % 16 == 8) & (ys % 16 == 8))
        v = np.where(clavos, 0.95, v)
        v = np.where(np.roll(clavos, E, 0) | np.roll(clavos, E, 1), np.maximum(v - 0.2, 0.05), v)
        rgb = rampa.pintar(np.clip(v, 0, 1), 0.45).astype(float)
        if oxido is not None:
            rgb = P.mezclar(rgb, oxido.pintar(np.clip(0.3 + 0.5 * ruido(semilla + 9, base=8, octavas=3), 0, 1), 0.6), ox * 0.85)
        alfa = np.full((N, N), 255)
        if mitad == 1:
            # el ventanuco: un hueco con marco y tres barrotes
            hueco = (xs >= 20) & (xs < 44) & (ys >= 22) & (ys < 40)
            marco = (xs >= 17) & (xs < 47) & (ys >= 19) & (ys < 43) & ~hueco
            barras = hueco & (((xs - 25) % 7) < 2)
            luz_b = _luz_hierro(marco | barras, semilla + 21, base=0.5)
            rgb = np.where((marco | barras)[..., None], rampa.pintar(np.clip(luz_b, 0, 1), 0.4), rgb)
            alfa = np.where(hueco & ~barras, 0, 255)
        else:
            rr = np.sqrt((xsf - 44.5) ** 2 + (ysf - 24.5) ** 2)
            argolla = (rr > 3.2) & (rr < 5.4)
            placa = (np.abs(xsf - 44.5) < 3) & (np.abs(ysf - 18.5) < 3)
            rgb = np.where((argolla | placa)[..., None], rampa.pintar(np.clip(_luz_hierro(argolla | placa, semilla, 0.6), 0, 1), 0.3), rgb)
        out.append((rgb, alfa))
    return out


# ------------------------------------------------------------------ la piedra de las estatuas

def piedra_lisa(semilla, rampa, vetas=None, chorretones=0.5):
    """Piedra lisa para estatuas: tono parejo con manchas grandes y suaves, grano fino y, si se piden, vetas (marmol);
    chorretones finos que bajan (la lluvia de anos)."""
    ys, xs = np.mgrid[0:N, 0:N]
    v = 0.56 + 0.10 * (ruido(semilla, base=4, octavas=3) - 0.5) + 0.05 * (ruido(semilla + 1, base=32, octavas=2) - 0.5)
    if vetas is not None:
        L = P.marmol(semilla + 2, vetas=1, base=0.6)
        v = 0.7 * v + 0.3 * L.v
    lluvia = W.ruido_estirado(semilla + 3, 2, 64, octavas=2)
    v = v - chorretones * 0.12 * np.clip((lluvia - 0.62) / 0.2, 0, 1)
    return rampa.pintar(np.clip(v, 0, 1), 0.5)
