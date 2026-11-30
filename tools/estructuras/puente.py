"""El puente de la Prision de Carcava (fase 3; respuestas 36-45 del formulario de la prision, ver `PLAN.md`): del islote a la
costa de los Prados de Velmora, al norte, por el eje de la catedral (x = -8250). Un acueducto de piedra de Carcava de tres
pisos de arcos apuntados (como los de Segovia o el Pont du Gard, pero gotico): abajo pilas en el mar con tajamares a los dos
lados, en medio otra arcada de la misma luz y arriba una galeria de arquillos; cada piso un bloque mas estrecho que el de
debajo, con su retallo moldurado. Encima, el tablero de 7 de ancho al nivel de la puerta de la muralla (se pisa a 128), con
la cornisa y el parapeto calado de la catedral. En medio, una torre de puerta y alrededor los restos de una batalla
(barricadas quemadas, armas clavadas, escudos rotos, huesos, sangre, el parapeto roto). En tierra, la puerta de los Prados
(dos torres) y una escalera de piedra ancha con rellanos que baja hasta el suelo (30-11-2026: antes un terraplen de tierra con
rampas). Las luces (30-11-2026, sin farolas): braseros de hierro sobre pedestales de piedra y velas en hornacinas de piedra.

Lo hace `catedral.py` despues de la catedral (comparten la familia de tallas `talla_carcava`: las mismas piezas valen para
las dos obras); la obra es `puente_carcava`. Las alturas del terreno salen de `puente_fondo.txt` (el suelo de cada columna
—tambien bajo el agua— y una "a" si hay agua encima; lo escribe una prueba de `Terreno` como `islas.txt`).

Ejes: x de oeste a este, z de norte a sur, y hacia arriba; dx = x - EJE.
"""
import math
import os
import zlib

import numpy as np

import elementos as E
import talla as T
from obra import Obra
from talla import R, Lienzo, alto_arco, arco_apuntado, sdf

# parte 10f (30-11-2026, el formulario de 40 preguntas): el puente abandonado, roto pero que se puede pasar
RUINAS = True

G = T.GUARDA

AQUI = os.path.dirname(os.path.abspath(__file__))

EJE = -8250
SUELO = 127            # el enlosado del tablero (se pisa a 128): el de la puerta de la muralla
Z_ISLA = 8096          # lo ultimo del tablero por el sur (la puerta de la muralla empieza en 8097)
Z_SUR = 8080           # el final de la arcada por el sur (el estribo de la isla, de 8081 a 8096)
PERIODO, LUZ = 18, 14  # los vanos de los dos pisos de abajo (pilas de 4)
VANOS = 22
Z_NORTE = Z_SUR - PERIODO * VANOS + 1     # 7685: lo ultimo de la arcada por el norte
MAR = 63
# los pisos: (medio ancho, arranque de los arcos, ultima fila del muro); el retallo de encima en la fila siguiente
PISO1 = (5, 79, 94)
PISO2 = (4, 102, 117)
PISO3 = (3, 120, 126)  # la galeria: arquillos de 4 cada 6
TORRE = (7913, 7924)   # la torre de puerta (sobre la pila 9; en el sitio de dos arquillos de la galeria)
PUERTA = (7675, 7683)  # la puerta de los Prados (sus portadas: la del sur en 7682-7684 y la del norte en 7674-7676)
FONDO_X0, FONDO_Z0 = -8300, 7590


# ---------------------------------------------------------------------------------------------------- las piezas
def _ensanche(d, orden, chaflan, hondo):
    """Lo que se abre el hueco a la hondura d (voxeles desde la cara): la rosca de fuera (`orden`, hasta `hondo`) con su
    chaflan en la arista y un chaflan pequeno en la arista de la de dentro."""
    if d < chaflan:
        return orden + (chaflan - d)
    if d < hondo:
        return float(orden)
    if d < hondo + 2:
        return float(hondo + 2 - d)
    return 0.0


def arco_vano(W, periodo, luz, orden=5, chaflan=3, hondo=6, anillo=20, guardapolvo=True, dovela=19.0, solo_jamba=False):
    """El arco de un vano (todos los de una luz son el mismo lienzo): W celdas de ancho (x; la 0 y la W - 1 son las de delante
    de cada cara: solo el guardapolvo), desde una fila por debajo del arranque hasta lo alto del guardapolvo (y) y un periodo
    de largo (z: media pila a cada lado y el vano en medio). En las caras: dos roscas (la de fuera mas ancha, con chaflan), las
    dovelas de piedra labrada con sus juntas y el trasdos marcados, y el guardapolvo que sale encima. Lo que no toca el arco
    queda GUARDA (los sillares que haya). Con `solo_jamba`, la fila de debajo del arranque sola (las jambas, que se repiten
    hasta abajo)."""
    pila = (periodo - luz) / 2.0
    a, b = pila * R, (pila + luz) * R
    w = b - a
    r = w
    sube = alto_arco(w, r)
    e_cara = orden + chaflan
    ext = e_cara + anillo
    g0 = ext + 2
    if solo_jamba:
        H = 1
    else:
        H = 1 + int(math.ceil((sube + g0 + 6) / R))
    L = Lienzo(W, H, periodo, fondo=G)
    U = np.arange(periodo * R)[:, None] + 0.5            # z
    V = np.arange(H * R)[None, :] + 0.5 - R              # y desde el arranque
    UU, VV = np.broadcast_arrays(U, V)
    hueco = arco_apuntado(UU, VV, a, b, 0.0, radio=r)
    dist = sdf(hueco)
    # las juntas de las dovelas: radiales desde el centro de cada mitad; la clave, media dovela a cada lado de lo alto
    medio = (a + b) / 2
    cx = np.where(UU < medio, a + r, b - r)
    th = np.arctan2(VV, np.abs(UU - cx))
    th_c = math.atan2(sube, r - w / 2)
    n = max(3, int(round(r * th_c / dovela)))
    paso = th_c / (n + 0.5)
    k = (th_c - th) / paso - 0.5
    rad = np.hypot(UU - cx, VV)
    junta = (np.abs(k - np.round(k)) * paso * rad < 0.75) & (k > 0) & (VV >= 0)
    prof = np.minimum(np.arange(W * R) + 0.5 - R, (W - 1) * R - (np.arange(W * R) + 0.5))
    toca = np.zeros((W, H, periodo), bool)
    for xi in range(W * R):
        d = prof[xi]
        if d >= 0:
            e = _ensanche(d, orden, chaflan, hondo)
            sl = np.full(UU.shape, E.SILLAR, np.uint8)
            marca = np.zeros(UU.shape, bool)
            if d < hondo + 2:
                rosca = (VV >= 0) & (dist >= e) & (dist < ext)
                sl[rosca] = E.LISA
                marca |= rosca
                if d < 1.5:
                    sl[rosca & junta] = 0
                    trasdos = (VV >= 0) & (np.abs(dist - ext) < 0.75)
                    sl[trasdos] = 0
                    marca |= trasdos
            h = dist < e
            sl[h] = 0
            marca |= h
        else:
            sl = np.zeros(UU.shape, np.uint8)
            marca = np.zeros(UU.shape, bool)
            if guardapolvo and not solo_jamba:
                fuera = -d
                gp = (dist >= g0) & (dist < g0 + 5) & (VV >= -4) & (fuera <= 3.5 - np.clip(dist - (g0 + 2.5), 0, None) * 0.9)
                sl[gp] = E.LISA
                marca = gp
        L.v[xi] = sl.T
        if marca.any():
            zz, yy = np.nonzero(marca)
            toca[xi // R, yy // R, zz // R] = True
    for i, j, kk in zip(*np.nonzero(~toca)):
        L.v[i * R:(i + 1) * R, j * R:(j + 1) * R, kk * R:(kk + 1) * R] = G
    return L


def musgo_arriba(L, prob, semilla, de=(E.LISA,)):
    """El musgo de lo que mira hacia arriba con aire encima (no lo que da con lo GUARDA: dentro del muro no se ve), con el
    ruido de cada celda igual (no hace mas piezas)."""
    v = L.v
    arriba = np.zeros_like(v, bool)
    arriba[:, :-1, :] = v[:, 1:, :] == 0
    from scipy import ndimage
    rng = np.random.default_rng(semilla)
    g = rng.random((4, 4, 4))
    celda = ndimage.zoom(np.tile(g, (3, 3, 3)), 4, order=1)[16:32, 16:32, 16:32]
    reps = [int(np.ceil(s / 16)) for s in v.shape]
    campo = np.tile(celda, reps)[:v.shape[0], :v.shape[1], :v.shape[2]]
    v[arriba & np.isin(v, de) & (campo < prob)] = E.MUSGO
    return L


def retallo():
    """El retallo de un piso al de encima (un bloque de largo; la celda de delante, k = 0, y la del muro): el muro acaba en un
    talud que cae hacia fuera (para que escurra el agua) y en el borde una moldura que sale 4 voxeles con su goterón."""
    L = Lienzo(1, 1, 2, fondo=G)
    X, Y, Z = L.rejilla()
    v = L.v
    tope = 9 + (Z - R) * 7.0 / R
    v[(Z >= R)] = 0
    v[(Z >= R) & (Y < tope)] = E.LISA
    v[Z < R] = 0
    sal = 4.0
    cuerpo = (Z >= R - sal) & (Z < R) & (Y >= 3) & (Y < 9 - (R - Z) * 0.55)
    goteron = (Z >= R - sal) & (Z < R - sal + 1.5) & (Y >= 2) & (Y < 4)
    v[cuerpo | goteron] = E.LISA
    return L


def tajamar(filas_tapa=3):
    """Un tajamar (la proa de una pila, del lado del este; el del oeste es el mismo girado): un triangulo de 4 de salida y 4
    de base en planta; la fila de abajo es el cuerpo (se repite hacia abajo) y encima el sombrerete en talud hacia la punta y
    los lados, de piedra labrada."""
    L = Lienzo(4, 1 + filas_tapa, 4, fondo=G)
    X, Y, Z = L.rejilla()
    zc = 2 * R
    w = 2 * R * (1 - X / (4 * R))
    dentro = np.abs(Z - zc) < w
    dist = (w - np.abs(Z - zc)) * (4 * R) / math.hypot(4 * R, 2 * R)
    L.v[:] = 0
    L.v[dentro & (Y < R)] = E.SILLAR
    tapa = dentro & (Y >= R) & (Y - R < dist * 1.15 + 2)
    L.v[tapa] = E.LISA
    # el borde del sombrerete sale un poco (un baquetón donde arranca)
    borde = (np.abs(Z - zc) < w + 1.2) & (Y >= R) & (Y < R + 3) & (X < 4 * R - 2)
    L.v[borde & ~dentro] = E.LISA
    return L


def matacan():
    """Una mensula de matacan (un bloque de largo; la celda de delante, k = 0, y la del muro): un canecillo de tres escalones
    redondeados cada bloque y la cara de delante del parapeto encima; entre canecillos, el hueco. Lienzo 1 x 2 x 2."""
    L = Lienzo(1, 2, 2, fondo=G)
    X, Y, Z = L.rejilla()
    v = L.v
    v[:, :, :] = G
    v[:, :R, :R] = 0
    can = (np.abs(X - 8) < 4.5) & (Y < R) & (Z >= R - np.clip((Y - 1) * 1.1, 0, 16)) & (Z < R)
    v[can] = E.LISA
    v[:, R:, :R] = E.SILLAR
    v[:, :, R:] = E.SILLAR
    return L


# ---------------------------------------------------------------------------------------------------- el puente
class Puente:
    def __init__(self, cat):
        self.cat = cat
        self.fam = cat.fam
        self.o = Obra("puente_carcava", EJE - 46, 38, Z_NORTE - 70, 93, 124, Z_ISLA - (Z_NORTE - 70) + 1)
        self.m = T.MundoVox(self.o, self.fam)
        self.rng = np.random.default_rng(4321)
        filas = [linea.split() for linea in open(os.path.join(AQUI, "puente_fondo.txt"))]
        self.h = np.array([[int(v.rstrip("a")) for v in r] for r in filas])
        self.agua = np.array([[v.endswith("a") for v in r] for r in filas])
        self._cortes = {}

    # ------------------------------------------------------------------------------------------- ayudas
    def suelo(self, x, z):
        """El suelo (tambien bajo el agua) y si hay agua encima."""
        i, k = z - FONDO_Z0, x - FONDO_X0
        if 0 <= i < self.h.shape[0] and 0 <= k < self.h.shape[1]:
            return int(self.h[i, k]), bool(self.agua[i, k])
        return 50, True

    def piedra(self, x, y, z):
        r = self.rng.random()
        if y <= MAR + 6 and r < 0.45 - (y - MAR) * 0.05:
            return "carcava_musgosa"
        if (x * 7 + z * 13) % 11 == 0 and r < 0.5:
            return "carcava_sucia"
        if r < 0.05:
            return "carcava_musgosa"
        if r < 0.10:
            return "carcava_sucia"
        return "carcava"

    def muro(self, x0, y0, z0, x1, y1, z1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.m.bloque(x, y, z, self.piedra(x, y, z))

    def b(self, x, y, z, bloque, **props):
        self.m.bloque(x, y, z, bloque, **props)

    def corte(self, clave, hacer, musgo=None, semilla=None):
        if clave not in self._cortes:
            L = hacer()
            if musgo:
                musgo_arriba(L, musgo, zlib.crc32(str(clave).encode()) % 1000 if semilla is None else semilla)
            self._cortes[clave] = L
        return self._cortes[clave]

    def en_cara(self, lienzo, cara, xfuera, y, z):
        """Un lienzo de muro (la celda de delante, k = 0, y detras las del muro) en la cara este u oeste de un muro cuya cara
        de fuera es la x `xfuera`, en (y, z)."""
        D = lienzo.v.shape[2] // R
        if cara == "east":
            self.m.pieza(lienzo, (xfuera + 1 - D + 1, y, z), "east")
        else:
            self.m.pieza(lienzo, (xfuera - 1, y, z), "west")

    def en_frente(self, lienzo, cara, zfuera, y, x):
        """Lo mismo en una cara norte o sur (`zfuera`: la z de la cara de fuera)."""
        D = lienzo.v.shape[2] // R
        if cara == "north":
            self.m.pieza(lienzo, (x, y, zfuera - 1), "north")
        else:
            self.m.pieza(lienzo, (x, y, zfuera + 1 - D + 1), "south")

    def bahia(self, j):
        """La z de lo primero (al norte) del vano j (0, el de la isla)."""
        return Z_SUR - PERIODO * (j + 1) + 1

    def pila(self, p):
        """Las z de la pila p (0 la de la isla, VANOS la de tierra): 4 bloques."""
        z = Z_SUR - PERIODO * p + 1
        return z - 2, z + 1

    # ------------------------------------------------------------------------------------------- todo
    def hacer(self):
        self.estribo()
        self.arcada()
        self.tablero()
        self.torre()
        self.puerta()
        self.escalera()
        self.batalla()
        self.luces()
        n = self.m.volcar()
        self.enterrar()
        self.hiedra()
        self.plantas()
        print("puente: tallas puestas", n, "piezas de la familia", len(self.fam.piezas))
        return self.o

    # ------------------------------------------------------------------------------------------- el estribo de la isla
    def estribo(self):
        """De la arcada al borde del farallon (8081 a 8096): piedra maciza desde la roca, con los mismos pisos y retallos."""
        rets = [self.corte(("retallo", s), retallo, musgo=0.5) for s in range(3)]
        for z in range(Z_SUR + 1, Z_ISLA + 1):
            for (w, top) in ((PISO1[0], PISO1[2] + 1), (PISO2[0], PISO2[2] + 1), (PISO3[0], PISO3[2])):
                for dx in range(-w, w + 1):
                    x = EJE + dx
                    g, _ = self.suelo(x, z)
                    for y in range(g - 2, top + 1):
                        self.m.bloque(x, y, z, self.piedra(x, y, z))
            for (w, y) in ((PISO1[0], PISO1[2] + 1), (PISO2[0], PISO2[2] + 1)):
                if self.suelo(EJE + w + 1, z)[0] >= y:
                    continue
                ret = rets[int(self.rng.integers(3))]
                self.en_cara(ret, "east", EJE + w, y, z)
                self.en_cara(ret, "west", EJE - w, y, z)

    # ------------------------------------------------------------------------------------------- la arcada
    def arcada(self):
        # (el mismo musgo en los dos pisos: sus arcos son las mismas piezas)
        arco = self.corte(("arco_vano", 13), lambda: arco_vano(2 * PISO1[0] + 3, PERIODO, LUZ), musgo=0.4, semilla=11)
        arco2 = self.corte(("arco_vano", 11), lambda: arco_vano(2 * PISO2[0] + 3, PERIODO, LUZ), musgo=0.4, semilla=11)
        jamba = self.corte(("jamba", 13), lambda: arco_vano(2 * PISO1[0] + 3, PERIODO, LUZ, solo_jamba=True))
        jamba2 = self.corte(("jamba", 11), lambda: arco_vano(2 * PISO2[0] + 3, PERIODO, LUZ, solo_jamba=True))
        galeria = self.corte(("arquillo", 9), lambda: arco_vano(2 * PISO3[0] + 3, 6, 4, orden=3, chaflan=2, hondo=4,
                                                                 anillo=9, dovela=12.0), musgo=0.35)
        jamba3 = self.corte(("jamba3", 9), lambda: arco_vano(2 * PISO3[0] + 3, 6, 4, orden=3, chaflan=2, hondo=4, anillo=9,
                                                              solo_jamba=True))
        rets = [self.corte(("retallo", s), retallo, musgo=0.5) for s in range(3)]
        taj = self.corte("tajamar", lambda: tajamar(), musgo=0.45)
        cuerpo = Lienzo(4, 1, 4)
        cuerpo.v = taj.v[:, :R, :].copy()
        tapa = Lienzo(4, 3, 4)
        tapa.v = taj.v[:, R:, :].copy()
        for j in range(VANOS):
            z0 = self.bahia(j)
            # ---- piso 1: pilas desde el fondo (o el suelo); el vano, abierto por debajo del arranque
            w1, arr1, top1 = PISO1
            for dz in range(PERIODO):
                z = z0 + dz
                en_pila = dz < 2 or dz >= PERIODO - 2
                for dx in range(-w1, w1 + 1):
                    x = EJE + dx
                    g, agua = self.suelo(x, z)
                    y_ini = g - 2 if en_pila else max(arr1 - 1, g - 2)
                    for y in range(y_ini, top1 + 2):
                        self.m.bloque(x, y, z, self.piedra(x, y, z))
            self.m.pieza(arco, (EJE - w1 - 1, arr1 - 1, z0), "north")
            # las jambas: de lo que queda fuera del agua (y del suelo) hasta el arranque
            for y in range(MAR + 1, arr1 - 1):
                if any(self.suelo(EJE, z0 + dz)[0] >= y for dz in (2, PERIODO - 3)):
                    continue
                self.m.pieza(jamba, (EJE - w1 - 1, y, z0), "north")
            # ---- piso 2
            w2, arr2, top2 = PISO2
            for dz in range(PERIODO):
                z = z0 + dz
                en_pila = dz < 2 or dz >= PERIODO - 2
                for dx in range(-w2, w2 + 1):
                    x = EJE + dx
                    for y in range(top1 + 2 if en_pila else arr2 - 1, top2 + 2):
                        self.m.bloque(x, y, z, self.piedra(x, y, z))
            self.m.pieza(arco2, (EJE - w2 - 1, arr2 - 1, z0), "north")
            for y in range(top1 + 2, arr2 - 1):
                self.m.pieza(jamba2, (EJE - w2 - 1, y, z0), "north")
            # ---- piso 3: la galeria (tres arquillos por vano), salvo donde va la torre
            w3, arr3, top3 = PISO3
            for c in range(3):
                zc = z0 + 6 * c
                if zc <= TORRE[1] and zc + 5 >= TORRE[0]:
                    continue
                for dz in range(6):
                    z = zc + dz
                    en_pila = dz < 1 or dz >= 5
                    for dx in range(-w3, w3 + 1):
                        x = EJE + dx
                        for y in range(top2 + 2 if en_pila else arr3 - 1, top3 + 1):
                            self.m.bloque(x, y, z, self.piedra(x, y, z))
                self.m.pieza(galeria, (EJE - w3 - 1, arr3 - 1, zc), "north")
                for y in range(top2 + 2, arr3 - 1):
                    self.m.pieza(jamba3, (EJE - w3 - 1, y, zc), "north")
            # ---- los retallos (piso 1 al 2 y 2 al 3) a lo largo de todo el vano
            for dz in range(PERIODO):
                z = z0 + dz
                for (w, y) in ((w1, top1 + 1), (w2, top2 + 1)):
                    if y == top2 + 1 and TORRE[0] - 1 <= z <= TORRE[1] + 1:
                        continue
                    ret = rets[int(self.rng.integers(3))]
                    self.en_cara(ret, "east", EJE + w, y, z)
                    self.en_cara(ret, "west", EJE - w, y, z)
        # los tajamares de las pilas que estan en el agua (de la 1 a la que toca tierra)
        for p in range(1, VANOS + 1):
            za, zb = self.pila(p)
            g, agua = self.suelo(EJE + 7, za + 2)
            if not agua:
                continue
            for s in (1, -1):
                for dxo in range(4):
                    x = EJE + s * (PISO1[0] + 1 + dxo)
                    u = dxo + 0.5
                    wz = 2 * (1 - u / 4)
                    for dz in range(4):
                        if abs(dz + 0.5 - 2) >= wz:
                            continue
                        z = za + dz
                        gg, _ = self.suelo(x, z)
                        for y in range(gg - 2, MAR + 1):
                            self.m.bloque(x, y, z, self.piedra(x, y, z))
                facing = "north" if s > 0 else "south"
                x0 = EJE + PISO1[0] + 1 if s > 0 else EJE - PISO1[0] - 4
                for y in range(MAR + 1, MAR + 7):
                    self.m.pieza(cuerpo, (x0, y, za), facing)
                self.m.pieza(tapa, (x0, MAR + 7, za), facing)

    # ------------------------------------------------------------------------------------------- el tablero
    def tablero(self):
        """El enlosado (de 5 en medio; los bordes son el muro de la cornisa), la cornisa y el parapeto calado de la catedral a
        los dos lados (roto en dos sitios) y el aire de encima."""
        cp = self.cat.corte("cornisa", lambda: E.cornisa_parapeto())
        solo = self.corte("cornisa_sola", lambda: E.cornisa_parapeto(parapeto=False), musgo=0.3)
        self.rotos = {("east", z) for z in range(7896, 7901)} | {("west", z) for z in range(7940, 7946)} | \
                     {("east", z) for z in range(8010, 8013)}
        for z in range(Z_NORTE, Z_ISLA + 1):
            if TORRE[0] <= z <= TORRE[1]:
                continue
            for dx in range(-2, 3):
                r = self.rng.random()
                self.b(EJE + dx, SUELO, z, "adoquin" if r < 0.12 else ("carcava_lisa" if r < 0.17 else "enlosado"))
            for cara, s in (("east", 1), ("west", -1)):
                L = solo if (cara, z) in self.rotos else cp
                self.en_cara(L, cara, EJE + s * PISO3[0], SUELO, z)
            for dx in range(-3, 4):
                for y in range(SUELO + 1, SUELO + 6):
                    if abs(dx) == 3 and y == SUELO + 1:
                        continue
                    self.b(EJE + dx, y, z, "minecraft:air")

    # ------------------------------------------------------------------------------------------- la torre de puerta
    def torre(self):
        """La torre de en medio: de 11 x 12, sobre la pila 9 (en el sitio de dos arquillos de la galeria), con mensulas donde
        sale del piso de en medio, el paso de 7 de ancho con la portada de la catedral a cada lado, el rastrillo levantado,
        dos pisos con saeteras, una escala por dentro y arriba el adarve con matacanes y almenas."""
        za, zb = TORRE
        x0, x1 = EJE - 5, EJE + 5
        top = 152
        # mensulas (escaleras del reves) donde la torre sale del piso 2
        for z in range(za, zb + 1):
            for s, f in ((1, "west"), (-1, "east")):
                self.b(EJE + s * 5, PISO2[2] + 1, z, "carcava_escalera", facing=f, half="top", shape="straight",
                       waterlogged="false")
        for x in range(x0, x1 + 1):
            for s, f in ((za, "south"), (zb, "north")):
                if abs(x - EJE) <= 4:
                    pass
        # el cuerpo: macizo hasta el tablero, luego muros de 2
        for x in range(x0, x1 + 1):
            for z in range(za, zb + 1):
                dx = x - EJE
                for y in range(PISO2[2] + 2, top + 1):
                    muro = abs(dx) >= 4 or z <= za + 1 or z >= zb - 1
                    if y <= SUELO or muro:
                        self.b(x, y, z, self.piedra(x, y, z))
                    else:
                        self.b(x, y, z, "minecraft:air")
        # el paso: enlosado y aire, y los suelos de los pisos (con el hueco de la escala)
        for x in range(EJE - 3, EJE + 4):
            for z in range(za + 2, zb - 1):
                self.b(x, SUELO, z, "enlosado")
                for yf in (136, 144, top):
                    if not (x == EJE - 3 and z == zb - 2):
                        self.b(x, yf, z, "enlosado" if yf != top else "carcava")
        # las portadas (la misma de la catedral y de la muralla) al norte y al sur
        pc = self.cat.corte("portada", lambda: __import__("catedral").portada(5, 9))
        self.m.pieza(pc, (EJE - 3, SUELO, za - 1), "north")
        self.m.pieza(pc, (EJE - 3, SUELO, zb - 1), "south")
        for x in range(EJE - 2, EJE + 3):
            for z in (za - 1, za, za + 1, zb - 1, zb, zb + 1):
                self.b(x, SUELO, z, "enlosado")
        # el rastrillo, levantado (lo de abajo de sus barrotes a 132), detras de la portada del norte
        for x in range(EJE - 3, EJE + 4):
            for y in range(132, 136):
                self.b(x, y, za + 2, "barrotes", north="false", south="false", east="true" if x < EJE + 3 else "false",
                       west="true" if x > EJE - 3 else "false", waterlogged="false")
        # la escala (de hierro) en el rincon del suroeste, hasta arriba
        for y in range(SUELO + 1, top):
            self.b(EJE - 3, y, zb - 2, "escalera_mano_hierro", facing="north", waterlogged="false")
        # saeteras en el este y el oeste
        for y0 in (138, 146):
            for z in (za + 4, zb - 4):
                for y in range(y0, y0 + 3):
                    for dx in (4, 5, -4, -5):
                        self.b(EJE + dx, y, z, "minecraft:air")
        # arriba: matacanes en las cuatro caras y almenas
        mat = self.corte("matacan", matacan)
        for z in range(za, zb + 1):
            self.en_cara(mat, "east", x1, top - 1, z)
            self.en_cara(mat, "west", x0, top - 1, z)
        for x in range(x0, x1 + 1):
            self.en_frente(mat, "north", za, top - 1, x)
            self.en_frente(mat, "south", zb, top - 1, x)
        for x in (x0 - 1, x1 + 1):
            for z in (za - 1, zb + 1):
                self.b(x, top - 1, z, "carcava")
                self.b(x, top, z, "carcava")
        # el parapeto almenado sobre los matacanes (una fila mas fuera)
        for x in range(x0 - 1, x1 + 2):
            for z in range(za - 1, zb + 2):
                borde = x in (x0 - 1, x1 + 1) or z in (za - 1, zb + 1)
                if not borde:
                    continue
                self.b(x, top + 1, z, self.piedra(x, top + 1, z))
                if (x + z) % 2 == 0:
                    self.b(x, top + 2, z, "carcava")
                    self.b(x, top + 3, z, "carcava_losa", type="bottom", waterlogged="false")
        for x in range(x0, x1 + 1):
            for z in range(za, zb + 1):
                for y in range(top + 1, top + 4):
                    self.b(x, y, z, "minecraft:air")
        self.b(EJE - 3, top, zb - 2, "minecraft:air")
        # los braseros de arriba y los estandartes rotos a los lados
        for (x, z) in ((x0 + 1, za + 1), (x1 - 1, zb - 1), (x0 + 1, zb - 1), (x1 - 1, za + 1)):
            if (x, z) != (EJE - 3, zb - 2):
                self.b(x, top + 1, z, "brasero")
        for s, f in ((1, "east"), (-1, "west")):
            self.b(EJE + s * 6, 143, za + 6, "estandarte_roto", facing=f)

    # ------------------------------------------------------------------------------------------- la puerta de los Prados
    def puerta(self):
        """La puerta de tierra: un cuerpo de 21 x 9 con un paso abovedado de 7 (la portada de la catedral al sur y al norte),
        dos torres que suben hasta 152 con matacanes y almenas y el adarve de en medio a 141."""
        za, zb = PUERTA
        xa, xb = EJE - 10, EJE + 10
        for x in range(xa, xb + 1):
            for z in range(za, zb + 1):
                dx = x - EJE
                g, _ = self.suelo(x, z)
                torre = abs(dx) >= 4
                top = 152 if torre else 140
                for y in range(g - 2, top + 1):
                    hueco_torre = torre and 141 <= y and 5 <= abs(dx) <= 9 and za + 1 <= z <= zb - 1
                    if hueco_torre:
                        self.b(x, y, z, "minecraft:air")
                    else:
                        self.b(x, y, z, self.piedra(x, y, z))
        # el paso
        for x in range(EJE - 3, EJE + 4):
            for z in range(za + 2, zb - 1):
                self.b(x, SUELO, z, "enlosado")
                for y in range(SUELO + 1, SUELO + 9):
                    self.b(x, y, z, "minecraft:air")
        pc = self.cat.corte("portada", lambda: __import__("catedral").portada(5, 9))
        self.m.pieza(pc, (EJE - 3, SUELO, zb - 1), "south")
        self.m.pieza(pc, (EJE - 3, SUELO, za - 1), "north")
        for x in range(EJE - 2, EJE + 3):
            for z in (za - 1, za, za + 1, zb - 1, zb, zb + 1):
                self.b(x, SUELO, z, "enlosado")
        # la fila entre la puerta y la arcada (debajo del umbral de la portada del sur)
        for dx in range(-5, 6):
            x = EJE + dx
            g, _ = self.suelo(x, zb + 1)
            for y in range(g - 2, SUELO):
                self.b(x, y, zb + 1, self.piedra(x, y, zb + 1))
            if abs(dx) >= 3:
                self.b(x, SUELO, zb + 1, "carcava")
        # matacanes en las caras de fuera de las torres y almenas
        mat = self.corte("matacan", matacan)
        for z in range(za, zb + 1):
            self.en_cara(mat, "east", xb, 151, z)
            self.en_cara(mat, "west", xa, 151, z)
        for s in (1, -1):
            for dx in range(4, 11):
                x = EJE + s * dx
                self.en_frente(mat, "north", za, 151, x)
                self.en_frente(mat, "south", zb, 151, x)
        for s in (1, -1):
            for z in (za - 1, zb + 1):
                self.b(EJE + s * 11, 151, z, "carcava")
                self.b(EJE + s * 11, 152, z, "carcava")
        for s in (1, -1):
            for dx in range(4, 12):
                for z in range(za - 1, zb + 2):
                    x = EJE + s * dx
                    borde = dx in (4, 11) or z in (za - 1, zb + 1)
                    if not borde or (dx == 4 and za <= z <= zb):
                        continue
                    self.b(x, 153, z, self.piedra(x, 153, z))
                    if (x + z) % 2 == 0:
                        self.b(x, 154, z, "carcava")
                        self.b(x, 155, z, "carcava_losa", type="bottom", waterlogged="false")
            self.b(EJE + s * 7, 153, (za + zb) // 2, "brasero")
        # el adarve de en medio: almenas al norte y al sur
        for x in range(EJE - 3, EJE + 4):
            for z in (za, zb):
                self.b(x, 141, z, "carcava")
                if (x + z) % 2 == 0:
                    self.b(x, 142, z, "carcava_losa", type="bottom", waterlogged="false")
        # saeteras
        for s in (1, -1):
            for y0 in (132, 142):
                for z in (za + 3, zb - 3):
                    for y in range(y0, y0 + 3):
                        self.b(EJE + s * 10, y, z, "minecraft:air")
        # estandartes rotos hacia el puente
        for s in (1, -1):
            self.b(EJE + s * 7, 139, zb + 1, "estandarte_roto", facing="south")

    # ------------------------------------------------------------------------------------------- la escalera de los Prados
    def escalera(self):
        """La escalera de la puerta de los Prados (30-11-2026, el formulario: "una escalera de piedra ancha con rellanos"; antes
        un terraplen de tierra con rampas): de la portada del norte de la puerta (a la altura del tablero) baja hacia el norte
        hasta el suelo de los Prados. Nueve de ancho, tramos de seis escalones de piedra de Carcava y rellanos de tres (el de
        arriba, delante de la portada, de cuatro; el de abajo, en el suelo, de cuatro); maciza desde el suelo, con un pretil
        de un bloque a cada lado (con su albardilla en talud en los tramos) y un zocalo; en cada rellano, dos braseros de
        hierro sobre pedestales. Lo que tiene encima, aire."""
        za, _ = PUERTA
        o = self.o
        self.esc_tops = {}
        z = za - 2
        top = SUELO
        tramos = []                      # (z, top, tipo): "rellano" o "escalon"
        for _ in range(4):
            tramos.append((z, top, "rellano"))
            z -= 1
        while True:
            for k in range(6):
                if top <= self.suelo_esc(z):
                    break
                tramos.append((z, top, "escalon"))
                top -= 1
                z -= 1
            g = self.suelo_esc(z)
            if top <= g + 1:
                break
            for _ in range(3):
                tramos.append((z, top, "rellano"))
                z -= 1
        # el de abajo: en el suelo, de cuatro
        for _ in range(4):
            tramos.append((z, max(top, self.suelo_esc(z)), "abajo"))
            z -= 1
        self.esc_z = (tramos[-1][0], tramos[0][0])
        ancho = 4
        for (z, top, tipo) in tramos:
            self.esc_tops[z] = top
            for dx in range(-ancho - 1, ancho + 2):
                x = EJE + dx
                g, agua = self.suelo(x, z)
                pretil = abs(dx) == ancho + 1
                # lo macizo, desde el suelo (un poco por debajo: que no quede hueco); por fuera, abajo, una banda de piedra
                # labrada (el zocalo)
                for y in range(g - 2, top):
                    if pretil and y <= g + 1:
                        self.b(x, y, z, "carcava_lisa")
                    else:
                        self.b(x, y, z, self.piedra(x, y, z) if (pretil or y < top - 1) else "carcava")
                if pretil:
                    # el pretil: la piedra hasta el escalon y encima la albardilla (en talud en los tramos)
                    self.b(x, top, z, self.piedra(x, top, z))
                    if tipo == "escalon":
                        self.b(x, top + 1, z, "carcava_lisa_escalera", facing="south", half="bottom", shape="straight",
                               waterlogged="false")
                        arriba = top + 2
                    else:
                        self.b(x, top + 1, z, "carcava_lisa")
                        self.b(x, top + 2, z, "carcava_lisa_losa", type="bottom", waterlogged="false")
                        arriba = top + 3
                    for y in range(arriba, top + 6):
                        self.b(x, y, z, "minecraft:air")
                    continue
                if tipo == "escalon":
                    self.b(x, top, z, "carcava_escalera", facing="south", half="bottom", shape="straight",
                           waterlogged="false")
                else:
                    r = self.rng.random()
                    self.b(x, top, z, "carcava_lisa" if (dx in (-ancho, ancho) or r < 0.1) else "enlosado")
                for y in range(top + 1, top + 6):
                    self.b(x, y, z, "minecraft:air")
        # el umbral de fuera de la portada del norte
        for x in range(EJE - 2, EJE + 3):
            self.b(x, SUELO, za - 1, "enlosado")
        # los braseros: en cada rellano (la fila de en medio), a los dos lados, sobre un pedestal
        grupos, antes = [], None
        for (z, top, tipo) in tramos:
            if tipo == "escalon":
                antes = None
                continue
            if antes != tipo:
                grupos.append([])
                antes = tipo
            grupos[-1].append((z, top))
        for g_ in grupos:
            zm, top = g_[len(g_) // 2]
            for s_ in (1, -1):
                self.brasero_en(EJE + s_ * ancho, top + 1, zm)
                # el contrafuerte de fuera, bajo el brasero: del suelo hasta el rellano, rematado en talud
                x = EJE + s_ * (ancho + 2)
                g, agua = self.suelo(x, zm)
                if agua or top <= g + 2:
                    continue
                for y in range(g - 1, top):
                    self.b(x, y, zm, "carcava_lisa" if y <= g + 1 else self.piedra(x, y, zm))
                self.b(x, top, zm, "carcava_lisa_escalera", facing="west" if s_ > 0 else "east", half="bottom",
                       shape="straight", waterlogged="false")
        print("puente: escalera de", len(tramos), "filas, de", SUELO, "a", tramos[-1][1])

    def suelo_esc(self, z):
        """Lo mas alto del suelo en lo ancho de la escalera (para no meter escalones por debajo)."""
        return max(self.suelo(EJE + dx, z)[0] for dx in range(-5, 6))

    def brasero_en(self, x, y, z):
        """Un brasero de hierro sobre su pedestal de piedra labrada (30-11-2026: "braseros de hierro sobre pedestales de
        piedra"): el pedestal en (x, y, z) y el brasero encima."""
        self.b(x, y, z, "carcava_lisa")
        self.b(x, y + 1, z, "brasero")

    # ------------------------------------------------------------------------------------------- la batalla
    def batalla(self):
        """Los restos de una batalla delante y detras de la torre (y algo por el resto del puente): barricadas de cajas y
        barriles medio quemadas con ceniza, flechas y armas clavadas, escudos rotos, yelmos, calaveras y huesos, sangre; y los
        trozos del parapeto que se cayeron al tablero."""
        rng = np.random.default_rng(66)
        o = self.o
        za, zb = TORRE

        def libre(x, z):
            return o.que(x, SUELO + 1, z) == "minecraft:air" and o.que(x, SUELO, z).split("[")[0] in (
                "darkcraft:enlosado", "darkcraft:adoquin", "darkcraft:carcava_lisa")

        def pon(x, z, b, **p):
            if libre(x, z):
                self.b(x, SUELO + 1, z, b, **p)
                return True
            return False
        # las barricadas: una al norte de la torre y otra al sur, de lado a lado con un hueco
        for zb_, hueco in ((za - 9, 1), (zb + 8, -1)):
            for dx in range(-2, 3):
                if dx == hueco:
                    continue
                r = rng.random()
                x = EJE + dx
                if r < 0.35:
                    pon(x, zb_, "caja_vieja")
                    if rng.random() < 0.4:
                        self.b(x, SUELO + 2, zb_, "caja_vieja")
                elif r < 0.6:
                    pon(x, zb_, "barril_viejo", axis="y")
                elif r < 0.8:
                    pon(x, zb_, "madera_quemada_losa", type="bottom", waterlogged="false")
                else:
                    pon(x, zb_, "barril_viejo", axis="x")
                for dz in (-1, 1):
                    if rng.random() < 0.55:
                        pon(x, zb_ + dz, "ceniza_capa", layers=str(int(rng.integers(1, 3))))
        # lo que quedo por el tablero: mas cerca de la torre
        cosas = (["flechas_clavadas"] * 9 + ["espada_clavada"] * 3 + ["lanza_clavada"] * 3 + ["escudo_roto"] * 3 +
                 ["yelmo_suelo"] * 2 + ["calavera"] * 3 + ["monton_huesos"] * 3 + ["charco_sangre"] * 3)
        caras = ["north", "south", "east", "west"]
        for _ in range(110):
            lado = 1 if rng.random() < 0.5 else -1
            dzt = int(abs(rng.normal(0, 16))) + 1
            z = (za - dzt) if lado > 0 else (zb + dzt)
            x = EJE + int(rng.integers(-2, 3))
            b = cosas[int(rng.integers(len(cosas)))]
            if b in ("monton_huesos", "charco_sangre"):
                pon(x, z, b)
            else:
                pon(x, z, b, facing=caras[int(rng.integers(4))])
        # algo suelto por el resto del puente
        for _ in range(26):
            z = int(rng.integers(Z_NORTE + 4, Z_ISLA - 4))
            x = EJE + int(rng.integers(-2, 3))
            b = ["flechas_clavadas", "calavera", "monton_huesos", "escudo_roto", "charco_sangre"][int(rng.integers(5))]
            if b in ("monton_huesos", "charco_sangre"):
                pon(x, z, b)
            else:
                pon(x, z, b, facing=caras[int(rng.integers(4))])
        # los trozos del parapeto caidos al tablero donde se rompio
        for (cara, z) in sorted(self.rotos):
            s = 1 if cara == "east" else -1
            if rng.random() > 0.4:
                continue
            for _ in range(1):
                x = EJE + s * int(rng.integers(1, 3))
                zz = z + int(rng.integers(-1, 2))
                r = rng.random()
                if r < 0.5:
                    pon(x, zz, "carcava_losa", type="bottom", waterlogged="false")
                else:
                    pon(x, zz, "carcava_escalera", facing=caras[int(rng.integers(4))], half="bottom", shape="straight",
                        waterlogged="false")

    # ------------------------------------------------------------------------------------------- las luces
    def luces(self):
        """Las luces del puente (30-11-2026, el formulario: sin farolas; "braseros de hierro sobre pedestales de piedra" y
        "velas en hornacinas de piedra", en el puente): por el tablero, cada dos vanos, un brasero sobre su pedestal a un lado
        y, un vano despues, una hornacina con velas en el pretil del otro (un pilar de piedra que sale del pretil, con el
        hueco apuntado hacia el paso); y hornacinas con velas en los muros de los pasos de la torre y de la puerta."""
        rng = np.random.default_rng(91)
        for j in range(0, VANOS):
            z = self.pila(j)[0] + 2
            if TORRE[0] - 12 <= z <= TORRE[1] + 12 or z > Z_ISLA - 6 or z < Z_NORTE + 4:
                continue
            s = 1 if (j // 2) % 2 == 0 else -1
            if j % 2 == 0:
                self.brasero_en(EJE + s * 2, SUELO + 1, z)
            elif all((("east" if -s > 0 else "west"), zz) not in self.rotos for zz in (z - 1, z, z + 1)):
                self.hornacina_pretil(-s, z, rng)
        # las hornacinas de los pasos: en los muros de dentro, a la altura del pecho
        for (za, zb) in (TORRE, PUERTA):
            for z in (za + 3, zb - 3) if (za, zb) == TORRE else (za + 3, zb - 2):
                for s in (1, -1):
                    if (za, zb) == TORRE and s < 0 and z == zb - 2:
                        continue
                    self.hornacina_muro(EJE + s * 4, s, z, rng)

    def velas(self, x, y, z, rng):
        n = int(rng.integers(2, 5))
        self.b(x, y, z, "vela_blanca" if rng.random() < 0.75 else "vela_roja", velas=str(n), waterlogged="false")

    def hornacina_muro(self, x, s, z, rng):
        """Una hornacina en un muro grueso (la celda x es la cara de dentro, s hacia fuera): el hueco a la altura del pecho
        con sus velas y encima la cabeza apuntada (el arco de piedra labrada)."""
        cara = "west" if s > 0 else "east"          # hacia el paso
        self.b(x, SUELO + 2, z, "minecraft:air")
        self.velas(x, SUELO + 2, z, rng)
        self.b(x, SUELO + 1, z, "carcava_lisa")
        self.b(x, SUELO + 3, z, "carcava_lisa_arco", facing=cara)

    def hornacina_pretil(self, s, z0, rng):
        """Una hornacina en el pretil del tablero (lado s): un templete pequeno de piedra labrada en la linea del pretil (dos
        pilarcillos a los lados y el fondo, que sale un bloque por fuera sobre una mensula), con el hueco hacia el paso a la
        altura del pecho, sus velas y la cabeza apuntada; arriba, su albardilla de losas."""
        xi, xo = EJE + s * 3, EJE + s * 4
        cara = "west" if s > 0 else "east"
        # la mensula (una escalera del reves) bajo el fondo, que sale
        self.b(xo, SUELO - 1, z0, "carcava_lisa_escalera", facing=cara, half="top", shape="straight", waterlogged="false")
        for y in range(SUELO + 1, SUELO + 4):
            for z in (z0 - 1, z0 + 1):
                self.b(xi, y, z, "carcava_lisa")
            self.b(xo, y, z0, "carcava_lisa")
        for (x, z) in ((xi, z0 - 1), (xi, z0), (xi, z0 + 1), (xo, z0)):
            self.b(x, SUELO + 4, z, "carcava_lisa_losa", type="bottom", waterlogged="false")
        self.b(xi, SUELO + 1, z0, "carcava_lisa")
        self.b(xi, SUELO + 2, z0, "minecraft:air")
        self.velas(xi, SUELO + 2, z0, rng)
        self.b(xi, SUELO + 3, z0, "carcava_lisa_arco", facing=cara)

    # ------------------------------------------------------------------------------------------- las ruinas (parte 10f)
    def ruinas(self):
        """El puente abandonado (30-11-2026, el formulario de 40 preguntas, 1 a 10): roto pero que se pasa en supervivencia
        (saltos pequenos, tablones y vigas y escombros que hacen rampa), varios trozos caidos al mar, la torre de puerta y la
        puerta de los Prados con lo de arriba roto, la escalera de los Prados rota en parte y casi todas las luces apagadas."""
        import ruinas as RU
        o = self.o
        ru = RU.Ruina(o, self.fam, 2020)
        self.ru = ru
        rng = np.random.default_rng(2021)
        uno = lambda Xg, Yg, Zg: np.ones(Xg.shape, bool)
        tablero = lambda x, z: SUELO + 1

        def fondo(x, z):
            h, _ = self.suelo(x, z)
            return h + 1

        def encima(x, z, desde):
            """Lo primero libre por encima de lo que haya en la columna (desde `desde` hacia abajo)."""
            if not (o.x0 <= x < o.x0 + o.sx and o.z0 <= z < o.z0 + o.sz):
                return None
            for y in range(desde, o.y0, -1):
                st = o.que(x, y, z)
                if st not in ("#nada", "minecraft:air") and not ru.libre_para(x, y, z):
                    return y + 1
            return None
        mar = {"carcava": 5, "carcava_musgosa": 4, "carcava_sucia": 2}
        # 1) un vano entero caido al mar (el 13, del lado de tierra): las pilas rotas a los lados, los escombros en el agua y,
        # por encima del hueco, un paso de tablones sobre dos vigas (con algun tablon que falta en medio: se pasa por los lados)
        za, zb = self.pila(14)[1] - 1, self.pila(13)[0] + 1          # 7827 .. 7844
        zc, medio = (za + zb) / 2, (zb - za) / 2

        def vano(Xg, Yg, Zg):
            t = np.abs(Zg - zc) / (medio + 0.6 * (RU.ruido2(Xg, Yg, 2.0, 7) - 0.5))
            fondo_y = 70 + (SUELO + 1 - 70) * np.clip(t, 0, 1) ** 4 + 2.5 * (RU.ruido2(Zg, Xg, 2.4, 8) - 0.5)
            return (t < 1) & (Yg > fondo_y) & (Yg >= MAR + 2)
        ru.vaciar((EJE - 9, MAR + 2, za - 2, EJE + 9, SUELO + 8, zb + 2), vano)
        ru.escombros(EJE + 0.5, zc + 0.5, 7.0, medio + 1.0, 10.0, fondo, mar, agua=MAR)
        ru.escombros(EJE + 6.5, zc - 3.5, 3.0, 3.0, 5.0, fondo, mar, agua=MAR)
        for z in range(za - 2, zb + 3):
            for x in (EJE - 1, EJE + 1):
                if o.get(x, SUELO - 1, z) in (0, 1):
                    o.poner(x, SUELO - 1, z, "viga_gris", axis="z")
            for x in range(EJE - 1, EJE + 2):
                if o.get(x, SUELO, z) in (0, 1):
                    if x == EJE and z in (int(zc) - 3, int(zc) + 2):
                        continue
                    o.poner(x, SUELO, z, "madera_gris_losa", type="top", waterlogged="false")
        self.paso_tablones = (za, zb)
        # 2) medio vano caido (el 18): la mitad del este, del agua al tablero; se pasa por la del oeste
        za2, zb2 = self.pila(19)[1] + 2, self.pila(18)[0] - 2       # dentro del vano

        def medio_vano(Xg, Yg, Zg):
            borde = EJE + 0.5 + 1.2 * (RU.ruido2(Zg, Yg, 2.0, 9) - 0.5)
            t = np.abs(Zg - (za2 + zb2) / 2) / ((zb2 - za2) / 2 + 1.0)
            return (Xg > borde) & (t + 0.4 * (RU.ruido2(Yg, Zg, 2.2, 10) - 0.5) < 1) & (Yg >= MAR + 6)
        ru.vaciar((EJE + 1, MAR + 6, za2 - 2, EJE + 9, SUELO + 8, zb2 + 2), medio_vano)
        ru.escombros(EJE + 6.5, (za2 + zb2) / 2 + 0.5, 5.0, (zb2 - za2) / 2 + 1, 8.0, fondo, mar, agua=MAR)
        # 3) un hundimiento del tablero lleno de escombros (vano 5): se baja y se sube por ellos
        zc3 = (self.bahia(5) + self.bahia(5) + PERIODO - 1) / 2

        def hoyo(Xg, Yg, Zg):
            d = ((Xg - EJE) / 4.2) ** 2 + ((Zg - zc3) / 5.0) ** 2 + 0.6 * (RU.ruido2(Xg, Zg, 1.8, 11) - 0.5)
            return (d < 1) & (Yg >= SUELO - 3 + 2 * d)
        ru.vaciar((EJE - 6, SUELO - 4, int(zc3) - 7, EJE + 6, SUELO + 6, int(zc3) + 7), hoyo)
        ru.rellenar(EJE + 0.5, zc3 + 0.5, 4.2, 5.0, lambda x, z: encima(x, z, SUELO), lambda x, z, zc3=zc3: SUELO + 1 - 1.4 * max(
            0.0, 1 - ((z - zc3) / 5.0) ** 2), {"carcava": 4, "carcava_lisa": 2, "carcava_sucia": 2})
        # 4) saltos pequenos: tajos de dos en el tablero, de lado a lado
        for z0 in (8031, 7900, 7790, 7712):
            def tajo(Xg, Yg, Zg, z0=z0):
                n = RU.ruido2(Xg, Yg, 1.6, z0) - 0.5
                dentro = (Zg >= z0 + np.where(np.abs(Xg - EJE) <= 2, 0, np.round(n))) & (Zg <= z0 + 1 + np.where(np.abs(Xg - EJE) <= 2, 0, np.round(-n)))
                return dentro & (Yg >= SUELO - 3 + np.round(1.5 * (RU.ruido2(Xg, Zg, 1.3, z0 + 1)))) & (np.abs(Xg - EJE) <= 4)
            ru.vaciar((EJE - 5, SUELO - 4, z0 - 2, EJE + 5, SUELO + 6, z0 + 3), tajo)
        # 5) la torre de puerta y las torres de la puerta de los Prados: lo de arriba roto
        for (x0, x1, z0, z1, k) in ((EJE - 7, EJE + 7, TORRE[0] - 1, TORRE[1] + 1, 0), (EJE + 3, EJE + 10, PUERTA[0] - 3, PUERTA[1] + 3, 1)):
            r = ru._sub((x0, SUELO, z0, x1, o.y0 + o.sy - 1, z1))
            if r is None:
                continue
            col = (o.v[r[3]] > 1).any(axis=(0, 2))
            ys = np.nonzero(col)[0]
            if not len(ys):
                continue
            ytop = SUELO + int(ys.max())
            ang = 0.6 + 2.4 * k

            def techo(Xg, Zg, ytop=ytop, x0=x0, x1=x1, z0=z0, z1=z1, ang=ang, k=k):
                u = ((Xg - (x0 + x1) / 2) * math.cos(ang) + (Zg - (z0 + z1) / 2) * math.sin(ang)) / max(1.0, (x1 - x0) / 2)
                return ytop - 2 - 5 * np.clip(0.5 + 0.5 * u, 0, 1) + 2.0 * (RU.ruido2(Xg, Zg, 1.5, 30 + k) - 0.5)
            ru.derrumbe((x0, ytop - 10, z0, x1, ytop + 4, z1), techo)
            ru.escombros((x0 + x1) / 2 + 0.5, z1 + 2.5 if k == 0 else (z0 + z1) / 2 + 0.5, 2.5, 2.0, 1.4,
                         lambda x, z: encima(x, z, SUELO + 3))
        # 6) la escalera de los Prados: el pretil caido a trozos y una esquina de tres escalones hundida (se pasa por el
        # resto) con sus escombros
        if getattr(self, "esc_tops", None):
            zs = sorted(self.esc_tops)
            for k, zz in enumerate(zs[4:-4:7]):
                s_ = 1 if k % 2 == 0 else -1
                for z in range(zz, zz + 3):
                    top = self.esc_tops.get(z)
                    if top is not None:
                        ru.vaciar((EJE + s_ * 5, top + 1, z, EJE + s_ * 5, top + 2, z), uno)
            zm = zs[len(zs) // 2]
            for z in range(zm - 1, zm + 2):
                top = self.esc_tops.get(z)
                if top is not None:
                    ru.vaciar((EJE - 5, top - 1, z, EJE - 3, top + 1, z), uno)
            ru.escombros(EJE - 3.5, zm + 0.5, 1.8, 2.2, 1.6, lambda x, z: encima(x, z, SUELO))
        # 7) el pretil caido en seis tramos mas (queda la cornisa)
        for cara, z0, z1 in (("west", 8040, 8043), ("east", 8002, 8005), ("west", 7868, 7872), ("east", 7800, 7802),
                             ("west", 7772, 7776), ("east", 7704, 7707)):
            s_ = 1 if cara == "east" else -1
            xa, xb = sorted((EJE + s_ * 3, EJE + s_ * 4))
            ru.vaciar((xa, SUELO + 1, z0, xb, SUELO + 3, z1), uno)
            ru.escombros(EJE + s_ * 7 + 0.5, (z0 + z1) / 2 + 0.5, 2.0, 2.5, 3.0, fondo, mar, agua=MAR)
        # 8) casi todas las luces apagadas, los bordes rotos, las raices y la hiedra que cuelga de los bordes
        quitadas, quedan = ru.apagar(0.18)
        rotas = ru.bordes(0.6)
        raices = ru.raices(0.15)
        print("puente, hiedra que cuelga:", ru.hiedra_colgante(0.04))
        print("puente, ruinas: quitados", int(ru.vaciado.sum()), "escombros", ru.n_escombros, "bordes rotos", rotas,
              "luces apagadas", quitadas, "encendidas", quedan, "raices", raices)

    # ------------------------------------------------------------------------------------------- lo de debajo del suelo
    def enterrar(self):
        """Lo que queda por debajo del terreno (o en el agua) no se toca: el aire de ahi pasa a "#nada" (la tierra o el agua
        se quedan) y una talla a piedra entera."""
        o = self.o
        nada = 0
        aire = o.indice.get("minecraft:air")
        tallas = [i for i, s in enumerate(o.paleta) if s.startswith("darkcraft:talla_")]
        carcava = o.estado("carcava")
        for i in range(o.sx):
            x = o.x0 + i
            for k in range(o.sz):
                z = o.z0 + k
                g, agua = self.suelo(x, z)
                tope = max(g, MAR if agua else g)
                n = tope - o.y0 + 1
                if n <= 0:
                    continue
                col = o.v[i, :n, k]
                if aire is not None:
                    col[col == aire] = nada
                if tallas:
                    m = np.isin(col, tallas)
                    if agua:
                        # (en el agua: lo de por debajo del fondo, piedra; lo del agua se deja como esta)
                        mm = m.copy()
                        mm[g - o.y0 + 1:] = False
                        col[mm] = carcava
                    else:
                        col[m] = carcava

    # ------------------------------------------------------------------------------------------- hiedra y plantas
    def hiedra(self):
        """Hiedra en las caras de las pilas: matas de tallos que cuelgan de los retallos (cada tallo de su largo, con huecos) y
        otras que suben desde el agua."""
        o = self.o
        rng = np.random.default_rng(78)
        piedras = ("darkcraft:carcava", "darkcraft:carcava_musgosa", "darkcraft:carcava_sucia")
        n = 0

        def tallo(x, z, s, cara, y0, paso, largo):
            nonlocal n
            for k in range(largo):
                y = y0 + paso * k
                if o.get(x, y, z) not in (0, 1) or (x, y, z) in self.m.celdas:
                    return
                if o.que(x - s, y, z).split("[")[0] not in piedras:
                    return
                props = {"north": "false", "south": "false", "east": "false", "west": "false", "up": "false"}
                props[cara] = "true"
                o.poner(x, y, z, "hiedra", **props)
                n += 1
        for p in range(VANOS + 1):
            za, zb = self.pila(p)
            for s, cara in ((1, "west"), (-1, "east")):
                # las que cuelgan de los retallos
                for (w, ytop) in ((PISO1[0], PISO1[2]), (PISO2[0], PISO2[2])):
                    if rng.random() > (0.62 if RUINAS else 0.42):
                        continue
                    x = EJE + s * (w + 1)
                    zc = int(rng.integers(za, zb + 1))
                    for z in range(zc - int(rng.integers(0, 3)), zc + int(rng.integers(1, 3))):
                        if rng.random() < 0.2:
                            continue
                        tallo(x, z, s, cara, ytop, -1, min(16, int(rng.geometric(1 / 6.0)) + 1))
                # las que suben del agua (o del suelo)
                if rng.random() < 0.35:
                    x = EJE + s * (PISO1[0] + 1)
                    zc = int(rng.integers(za, zb + 1))
                    g, agua = self.suelo(x, zc)
                    y0 = MAR + 1 if agua else g + 1
                    for z in range(zc - 1, zc + 2):
                        if rng.random() < 0.3:
                            continue
                        tallo(x, z, s, cara, y0, 1, min(14, int(rng.geometric(1 / 5.0)) + 2))
        print("puente: hiedra", n)

    def plantas(self):
        """Hierba alta, flores y trebol en el suelo natural de alrededor de la puerta y de la escalera (en los chunks de las
        obras no pone nada la vegetacion del mapa)."""
        o = self.o
        rng = np.random.default_rng(79)
        za, zb = PUERTA
        z_lo, z_hi = self.esc_z[0] - 10, zb + 8
        n = 0
        for x in range(EJE - 22, EJE + 23):
            for z in range(z_lo, z_hi + 1):
                g, agua = self.suelo(x, z)
                if agua or o.get(x, g, z) not in (0,) or o.get(x, g + 1, z) not in (0, 1):
                    continue
                r = rng.random()
                if r < 0.2:
                    o.poner(x, g + 1, z, "hierba_alta_verde", pisada="false")
                elif r < 0.25:
                    o.poner(x, g + 1, z, "flores_prado")
                elif r < 0.28:
                    o.poner(x, g + 1, z, "trebol")
                else:
                    continue
                n += 1
        print("puente: plantas", n)


def terreno_vista(p):
    """Solo para las vistas sin el juego: la capa de arriba del terreno de alrededor del puente (hierba, y el mar como una
    lamina azul a 63)."""
    o = Obra("terreno_vista", FONDO_X0, 40, FONDO_Z0, p.h.shape[1], 80, p.h.shape[0])
    for i in range(p.h.shape[0]):
        for k in range(p.h.shape[1]):
            g, agua = int(p.h[i, k]), bool(p.agua[i, k])
            x, z = FONDO_X0 + k, FONDO_Z0 + i
            if agua:
                o.poner(x, MAR, z, "hielo_glaciar")
            else:
                o.poner(x, g, z, "hierba_verde" if g < 118 else "hierba_marchita")
                o.poner(x, g - 1, z, "tierra")
    return o
