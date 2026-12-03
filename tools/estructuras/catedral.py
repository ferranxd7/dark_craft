"""La Prision de Carcava (fase 3; ver `PLAN.md`, "El cielo cubierto y la Prision de Carcava"): una catedral gotica vieja pero
entera convertida en prision, sobre una loma de 24 bloques en el islote de la prision (-8250, 8250), como la imagen del
usuario (`zona-inicial.webp`): la fachada al norte con su hastial y el roseton de piedra (sin vidrio) entre dos torrecillas
coronadas de pinaculos (sin agujas), las portadas, la nave de ocho tramos con sus naves laterales, contrafuertes con
pinaculos y algunos arbotantes, el crucero con la torre del campanario (~70) y la cabecera; delante, la escalinata recta de
3 de ancho con descansillos y estatuas que baja a la explanada; alrededor, la isla con su hierba seca y algun cipres.

Uso (desde la raiz): `python3 tools/estructuras/catedral.py [--vistas carpeta] [--guardar]`. Las alturas de la isla salen
de `islas.txt` (las escribe tools/mapa/java/ProbarTerreno `zona`: la cima de cada columna; asi la loma y la explanada casan
con el terreno de verdad).

Ejes: x de oeste a este, z de norte a sur (la fachada mira al norte, -z), y hacia arriba. Las medidas, desde el eje
(dx = x - EJE), la cara de la fachada (dz = z - ZF) y el suelo de dentro (dy = y - F).
"""
import math
import os
import sys
import zlib

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import elementos as E  # noqa: E402
import talla as T  # noqa: E402
from obra import Obra  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))

# ---------------------------------------------------------------------------------------------------- el sitio
CENTRO = (-8250, 8250)      # el islote de la prision (tools/mapa/continente.py, PRISION)
EJE = -8250                 # el eje de la catedral (x)
ZF = 8215                   # la cara de fuera de la fachada (z)
F = 173                     # el suelo de dentro (lo primero que es aire): la loma, 24 por encima de lo alto de la isla
P = F - 1                   # el enlosado
ISLA_X0, ISLA_Z0 = -8430, 8070   # la esquina de `islas.txt` (una cima por bloque, 361 x 361)

# la planta (dz): la fachada, ocho tramos de nave, el crucero, tres tramos de coro y la cabecera
MAR = 63                    # el nivel del mar
TRAMO = 7
NAVE_TRAMOS = 8
NAVE = (3, 3 + TRAMO * NAVE_TRAMOS - 1)          # 3..58
CRUCERO = (NAVE[1] + 1, NAVE[1] + 13)             # 59..71
CORO_TRAMOS = 3
CORO = (CRUCERO[1] + 1, CRUCERO[1] + TRAMO * CORO_TRAMOS)   # 72..92
CABECERA = (CORO[1] + 1, CORO[1] + 3)             # 93..95: el muro del testero
# el ancho (dx)
NAVE_X = 6                  # la nave central por dentro: -6..6
ARCADA = (7, 8)             # los muros de la arcada y el claristorio
LATERAL = (9, 14)           # las naves laterales por dentro
MURO_X = (15, 16)           # los muros de fuera
CONTRA = (17, 19)           # los contrafuertes
BRAZO = 29                  # el crucero llega hasta aqui (la cara de fuera de sus testeros)
# las alturas (dy)
H_LATERAL = 13              # lo ultimo del muro de las naves laterales (la cornisa en 14)
H_NAVE = 29                 # lo ultimo del muro del claristorio (la cornisa en 30)
H_TORRE = 60                # lo ultimo del muro de la torre (la cornisa en 61)
# parte 10f (30-11-2026, el formulario de 40 preguntas): la prision abandonada, "medio en ruinas" y "todo igual de roto"
RUINAS = True


def X(dx):
    return EJE + dx


def Z(dz):
    return ZF + dz


def Y(dy):
    return F + dy


class Catedral:
    def __init__(self):
        self.o = Obra("prision_carcava", -8430, 58, 8070, 361, 222, 361)
        self.fam = T.Familia("talla_carcava")
        self.m = T.MundoVox(self.o, self.fam)
        self.rng = np.random.default_rng(1234)
        self.h, self.agua = self._alturas()
        self._cortes = {}

    # ------------------------------------------------------------------------------------------- el terreno
    def _alturas(self):
        f = os.path.join(AQUI, "islas.txt")
        filas = [linea.split() for linea in open(f)]
        h = np.array([[int(v.rstrip("a")) for v in r] for r in filas])
        agua = np.array([[v.endswith("a") for v in r] for r in filas])
        return h, agua   # [z, x]

    def cima(self, x, z):
        i, k = z - ISLA_Z0, x - ISLA_X0
        if 0 <= i < self.h.shape[0] and 0 <= k < self.h.shape[1]:
            return int(self.h[i, k]), bool(self.agua[i, k])
        return 63, True

    # ------------------------------------------------------------------------------------------- ayudas
    def piedra(self, x, y, z):
        """La piedra de un muro: sillar de Carcava; con musgo abajo y alguno suelto, sucia en las vetas de los chorretones."""
        r = self.rng.random()
        dy = y - F
        if dy < 3 and r < 0.35 - dy * 0.08:
            return "carcava_musgosa"
        # vetas sucias: columnas fijas
        if (x * 7 + z * 13) % 11 == 0 and r < 0.6:
            return "carcava_sucia"
        if r < 0.05:
            return "carcava_musgosa"
        if r < 0.09:
            return "carcava_sucia"
        return "carcava"

    def muro(self, dx0, dy0, dz0, dx1, dy1, dz1):
        """Un muro de sillares (en medidas de la catedral)."""
        xa, xb = sorted((X(dx0), X(dx1)))
        ya, yb = sorted((Y(dy0), Y(dy1)))
        za, zb = sorted((Z(dz0), Z(dz1)))
        for x in range(xa, xb + 1):
            for y in range(ya, yb + 1):
                for z in range(za, zb + 1):
                    self.m.bloque(x, y, z, self.piedra(x, y, z))

    def aire(self, dx0, dy0, dz0, dx1, dy1, dz1):
        self.m.caja(X(dx0), Y(dy0), Z(dz0), X(dx1), Y(dy1), Z(dz1), "minecraft:air")

    def lleno(self, dx0, dy0, dz0, dx1, dy1, dz1, b):
        self.m.caja(X(dx0), Y(dy0), Z(dz0), X(dx1), Y(dy1), Z(dz1), b)

    # cuanto musgo le crece encima a cada pieza (lo que mira hacia arriba: alfeizares, cornisas, taludes...)
    MUSGO = {"v3": 0.5, "contrafuerte": 0.6, "cornisa": 0.45, "imposta": 0.55, "hastial": 0.35, "pin_contra": 0.3,
             "torrecilla": 0.4, "torre_esquina": 0.45, "torre_esquina_b": 0.45, "torre_esquina_t": 0.4, "corona": 0.35,
             "portada": 0.5, "portada_l": 0.5, "roseton": 0.4, "hornacina": 0.5, "floron": 0.3}

    def corte(self, clave, hacer):
        """Un lienzo hecho una vez (las piezas que se repiten), con su musgo."""
        if clave not in self._cortes:
            L = hacer()
            nombre = clave[0] if isinstance(clave, tuple) else clave
            if nombre in self.MUSGO:
                E.musgo_encima(L, prob=self.MUSGO[nombre], semilla=zlib.crc32(str(clave).encode()) % 1000, de=(E.LISA,))
            self._cortes[clave] = L
        return self._cortes[clave]

    def en_muro(self, lienzo, cara, fuera, desde, dy0, delante=1):
        """Pone un lienzo en un muro que mira hacia `cara`: `fuera` es la x (este y oeste) o la z (norte y sur) de la cara de
        fuera del muro (dz o dx de la catedral), `desde` lo primero a lo largo del muro (la x o la z mas pequenas, en
        medidas de la catedral), `dy0` la fila de abajo y `delante` cuantas celdas del lienzo (desde el frente) quedan fuera
        del muro."""
        W, H, D = (s // T.R for s in lienzo.v.shape)
        if cara == "east":
            x0 = X(fuera) + delante - D + 1
            esquina = (x0, Y(dy0), Z(desde))
        elif cara == "west":
            esquina = (X(fuera) - delante, Y(dy0), Z(desde))
        elif cara == "north":
            esquina = (X(desde), Y(dy0), Z(fuera) - delante)
        else:
            esquina = (X(desde), Y(dy0), Z(fuera) + delante - D + 1)
        self.m.pieza(lienzo, esquina, cara)

    def libre(self, dx0, dy0, dz0, lienzo, facing="north"):
        """Pone un lienzo con su esquina (ya girado) en dx0, dy0, dz0."""
        self.m.pieza(lienzo, (X(dx0), Y(dy0), Z(dz0)), facing)

    # ------------------------------------------------------------------------------------------- todo
    def hacer(self):
        self.isla()
        self.loma()
        self.cuerpo()
        self.ventanas()
        self.contrafuertes()
        self.fachada()
        self.cabecera()
        self.crucero()
        self.torre()
        self.remates()
        self.tejados()
        self.bovedas()
        self.cripta()
        self.mobiliario()
        self.campanario()
        self.escalinata()
        self.muralla()
        self.explanada()
        self.senda()
        n = self.m.volcar()
        self.hiedra()
        self.cipreses()
        print("tallas puestas:", n, "piezas distintas:", len(self.fam.piezas), "ajenos:", self.m.ajenos)
        return self.o

    # ------------------------------------------------------------------------------------------- la isla y la loma
    def isla(self):
        """La cima de la isla: hierba seca (marchita y dorada) y matas de hierba alta, espigas; los arboles los quita el
        generador alrededor de la obra."""
        cx, cz = CENTRO
        o = self.o
        for x in range(cx - 175, cx + 176):
            for z in range(cz - 175, cz + 176):
                h, agua = self.cima(x, z)
                if agua or h < 100 or not o.dentro(x, h, z):
                    continue
                n = math.sin(x * 0.11) * math.cos(z * 0.13) + 0.6 * math.sin((x + z) * 0.07)
                o.poner(x, h, z, "hierba_marchita" if n > -0.3 else "hierba_dorada")
                r = self.rng.random()
                if r < 0.34:
                    o.poner(x, h + 1, z, "hierba_alta_marchita" if r < 0.24 else "hierba_alta_dorada")
                elif r < 0.37:
                    o.poner(x, h + 1, z, "espigas")
                elif r < 0.375:
                    o.poner(x, h + 1, z, "cardo")

    def h_escalinata(self, dz):
        """El nivel de la escalinata (dy donde se pisa) a la altura dz (None fuera de ella)."""
        return self._esc.get(dz)

    def loma(self):
        """La loma: el alto llano de la catedral y una ladera natural alrededor (suave arriba, empinada en medio y suave al
        pie, con ruido), de tierra con hierba seca, rampas de hierba en los escalones y peñascos donde es mas empinada. La
        escalinata baja por el norte siguiendo la ladera (escalones donde cae, descansillos donde no) y el suelo de sus lados
        la acompana."""
        o = self.o
        fx0, fx1 = X(-BRAZO - 1), X(BRAZO + 1)
        fz0, fz1 = Z(-10), Z(CABECERA[1] + 4)
        L = 46.0

        def ruido(x, z, k=1.0):
            return k * (2.2 * math.sin(x * 0.083 + z * 0.031) + 1.7 * math.cos(z * 0.071 - x * 0.047)
                        + 1.1 * math.sin((x - z) * 0.13) + 0.6 * math.cos((x + 2 * z) * 0.29))

        def natural(x, z):
            """La altura de la ladera (sin la escalinata): None si es agua o si no sube por encima de la isla."""
            h, agua = self.cima(x, z)
            if agua:
                return None, h
            dxt = max(fx0 - x, 0, x - fx1)
            dzt = max(fz0 - z, 0, z - fz1)
            d = math.hypot(dxt, dzt)
            m = 3.0 + 2.0 * (1 + math.sin(x * 0.05 + z * 0.09))
            t = min(1.0, max(0.0, (d - m) / (L + 6 * math.sin(z * 0.03 + x * 0.02))))
            g = (P - h) * (3 * t * t - 2 * t * t * t)
            return P - g + (ruido(x, z, min(0.7, t * 2)) if t > 0 else 0), h
        # la escalinata: baja siguiendo la ladera por el eje (un escalon cuando el suelo queda por debajo; tramos de 6 como
        # mucho y descansillos de 3 como poco)
        self._esc = {}
        y, z = 0, -10
        seguidos, llano = 0, 3
        while True:
            alto, h = natural(EJE, Z(z))
            objetivo = (alto if alto is not None else h) - F
            fin = alto is None or alto <= h + 0.5
            if (y - 1 > objetivo - 0.2 and seguidos < 6 and llano >= 3) or (seguidos and seguidos < 3):
                y -= 1
                seguidos += 1
                llano = 0
            else:
                if seguidos >= 3 or llano:
                    seguidos = 0
                llano += 1
            self._esc[z] = y
            z -= 1
            if fin and llano >= 2:
                break
            if z < -80:
                break
        self.pie = (y, z)
        self.alto_loma = {}
        for x in range(fx0 - 60, fx1 + 61):
            for z in range(fz0 - 80, fz1 + 61):
                alto, h = natural(x, z)
                if alto is None:
                    continue
                dzc = z - ZF
                ye = self._esc.get(dzc)
                if ye is None and self.pie[1] - 4 <= dzc < self.pie[1] + 1:
                    ye = self.pie[0]
                if ye is not None:
                    # junto a la escalinata el suelo la acompana (un escalon por debajo) y se va juntando con la ladera
                    dxc = abs(x - EJE)
                    w = min(1.0, max(0.0, (dxc - 5) / 16.0))
                    w = w * w * (3 - 2 * w)
                    alto = (F + ye - 1) * (1 - w) + alto * w
                alto = int(math.floor(min(alto, P)))
                if alto < h and ye is not None:
                    # (la escalinata baja mas que la isla: se cava)
                    for yy in range(alto + 1, h + 3):
                        o.poner(x, yy, z, "minecraft:air")
                    self.alto_loma[(x, z)] = alto
                    continue
                if alto <= h:
                    continue
                self.alto_loma[(x, z)] = alto
                for yy in range(h, alto):
                    o.poner(x, yy, z, "tierra")
                for yy in range(alto + 1, alto + 3):
                    o.poner(x, yy, z, "minecraft:air")
        # la cara de arriba: hierba (o roca donde es empinado)
        for (x, z), alto in self.alto_loma.items():
            sube = max(alto - self.alto_loma.get((x + dx, z + dz), alto) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            n = math.sin(x * 0.19) * math.cos(z * 0.23) + 0.5 * math.sin((x + z) * 0.11)
            if sube >= 3 or (sube >= 2 and n > 0.35):
                o.poner(x, alto, z, "roca_gris")
                if sube >= 3:
                    o.poner(x, alto - 1, z, "roca_gris")
            else:
                o.poner(x, alto, z, "hierba_marchita" if n > -0.62 else "hierba_dorada")
                r = self.rng.random()
                if r < 0.30:
                    o.poner(x, alto + 1, z, "hierba_alta_marchita" if r < 0.22 else "hierba_alta_dorada")
                elif r < 0.33:
                    o.poner(x, alto + 1, z, "espigas")
        self._rampas_ladera()

    def _rampas_ladera(self):
        """Encima de cada escalon de la ladera (una columna con un vecino un bloque mas alto), una rampa que sube hacia el;
        en las esquinas, la de dentro o la de fuera."""
        o = self.o
        alto = self.alto_loma
        dirs = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
        derecha = {"north": "east", "east": "south", "south": "west", "west": "north"}
        for (x, z), y in alto.items():
            s = o.que(x, y, z)
            if not (s.startswith("darkcraft:hierba") or s.startswith("darkcraft:roca")):
                continue
            mat = s.split(":")[1].split("[")[0]
            arriba = [d for d, (dx, dz) in dirs.items() if alto.get((x + dx, z + dz), -999) == y + 1]
            vecinos_altos = [d for d, (dx, dz) in dirs.items() if alto.get((x + dx, z + dz), -999) > y + 1]
            if vecinos_altos:
                continue
            forma, mira = None, None
            if len(arriba) == 1:
                forma, mira = "straight", arriba[0]
            elif len(arriba) == 2 and derecha[arriba[0]] in arriba or (len(arriba) == 2 and derecha[arriba[1]] in arriba):
                a, b = arriba
                mira = a if derecha[a] == b else b
                forma = "inner_right"
            elif not arriba:
                for (a, b) in (("north", "east"), ("east", "south"), ("south", "west"), ("west", "north")):
                    da, db = dirs[a], dirs[b]
                    if alto.get((x + da[0] + db[0], z + da[1] + db[1]), -999) == y + 1:
                        forma, mira = "outer_right", a
                        break
            if forma:
                o.poner(x, y + 1, z, mat + "_rampa", facing=mira, half="bottom", shape=forma, waterlogged="false")

    # ------------------------------------------------------------------------------------------- el cuerpo
    def cuerpo(self):
        """Los muros, el enlosado y lo de dentro (aire)."""
        largo = CABECERA[1]
        # los cimientos y el enlosado de dentro; lo de dentro, aire
        self.lleno(-MURO_X[1], -9, 0, MURO_X[1], -2, largo, "carcava")
        self.lleno(-BRAZO, -9, CRUCERO[0] - 2, BRAZO, -2, CRUCERO[1] + 2, "carcava")
        self.lleno(-MURO_X[1], -1, 0, MURO_X[1], -1, largo, "enlosado")
        self.lleno(-BRAZO, -1, CRUCERO[0] - 2, BRAZO, -1, CRUCERO[1] + 2, "enlosado")
        self.aire(-MURO_X[1], 0, 0, MURO_X[1], H_NAVE + 18, largo)
        self.aire(-BRAZO, 0, CRUCERO[0] - 2, BRAZO, H_NAVE + 18, CRUCERO[1] + 2)
        # los muros de las naves laterales (nave y coro)
        for s in (-1, 1):
            self.muro(s * MURO_X[0], 0, NAVE[0], s * MURO_X[1], H_LATERAL, NAVE[1])
            self.muro(s * MURO_X[0], 0, CORO[0], s * MURO_X[1], H_LATERAL, CORO[1])
            # el muro de la arcada y el claristorio (nave y coro); los huecos de la arcada se tallan luego
            self.muro(s * ARCADA[0], 0, NAVE[0], s * ARCADA[1], H_NAVE, NAVE[1])
            self.muro(s * ARCADA[0], 0, CORO[0], s * ARCADA[1], H_NAVE, CORO[1])
            # el techo de las naves laterales
            self.lleno(s * LATERAL[0], H_LATERAL, NAVE[0], s * LATERAL[1], H_LATERAL, NAVE[1], "carcava")
            self.lleno(s * LATERAL[0], H_LATERAL, CORO[0], s * LATERAL[1], H_LATERAL, CORO[1], "carcava")
        # los huecos de la arcada: un arco apuntado de 5 en cada tramo, de dos de grueso, sin traceria
        arcada = self.corte("arcada", lambda: E.ventana(5, 11, grosor=2, luces=1, alfeizar=0, frente=0,
                                                         perfil=lambda zz, g: 2 + abs(zz - 15.5) * 0.12 if 4 < zz < 28 else 5))
        for s, cara in ((-1, "west"), (1, "east")):
            for t in range(NAVE_TRAMOS):
                z0 = NAVE[0] + TRAMO * t + 1 - 1
                self.en_muro(arcada, cara, s * ARCADA[1], z0, -1, delante=0)
            for t in range(CORO_TRAMOS):
                z0 = CORO[0] + TRAMO * t + 1 - 1
                self.en_muro(arcada, cara, s * ARCADA[1], z0, -1, delante=0)

    def ventanas(self):
        """Las ventanas de las naves laterales y del claristorio: una por tramo."""
        baja = self.corte(("v3", 8), lambda: E.ventana(3, 8, grosor=2, luces=2))
        alta = baja
        for s, cara in ((-1, "west"), (1, "east")):
            tramos = [NAVE[0] + TRAMO * t for t in range(NAVE_TRAMOS)] + [CORO[0] + TRAMO * t for t in range(CORO_TRAMOS)]
            for z0 in tramos:
                # la ventana de 3 centrada en el tramo (de 7): z0 + 2 .. z0 + 4; el lienzo, uno mas a cada lado
                self.en_muro(baja, cara, s * MURO_X[1], z0 + 1, 2)
                self.en_muro(alta, cara, s * ARCADA[1], z0 + 1, 19)

    # ------------------------------------------------------------------------------------------- contrafuertes
    def contrafuertes(self):
        """Los contrafuertes entre los tramos (con su pinaculo) y los arbotantes de algunos."""
        cf = self.corte("contrafuerte", lambda: E.contrafuerte(H_LATERAL + 10, fondo=3, ancho=2, retallos=((6, 2.5), (13, 2)),
                                                                impostas=(5,)))
        pin = self.corte("pin_contra", lambda: E.pinaculo(1, fuste=1.4, aguja=2.8, base=0))
        arbo = self.corte("arbotante", lambda: arbotante())
        for s, cara in ((-1, "west"), (1, "east")):
            bordes = [NAVE[0] + TRAMO * t - 1 for t in range(1, NAVE_TRAMOS)] + \
                     [CORO[0] + TRAMO * t - 1 for t in range(1, CORO_TRAMOS)] + [CORO[1]]
            for i, z0 in enumerate(bordes):
                self.en_muro(cf, cara, s * MURO_X[1], z0, 0, delante=3)
                # el pinaculo: encima del contrafuerte, centrado en su fondo de arriba (2 bloques: el de fuera)
                xpin = s * (MURO_X[1] + 2)
                for k in range(2):
                    self.libre(xpin, H_LATERAL + 10, z0 + k, pin)
                # los arbotantes: en los contrafuertes pares, del claristorio al pilar (por encima del tejado lateral)
                if i % 2 == 0:
                    largo_a = arbo.v.shape[2] // T.R
                    if cara == "east":
                        self.libre(ARCADA[1] + 1, H_LATERAL + 4, z0, arbo, "west")
                    else:
                        self.libre(-(ARCADA[1] + 1) - largo_a + 1, H_LATERAL + 4, z0, arbo, "east")
            # el muro de la arcada por encima del tejado de las laterales: contrafuertes finos (lesenas) en cada borde
        # el cuerpo de la nave por encima: los muros del claristorio ya estan

    # ------------------------------------------------------------------------------------------- fachada
    def fachada(self):
        """La fachada: el muro de tres, las torrecillas con su corona de pinaculos, las torres de las esquinas, las
        portadas, el roseton y el hastial."""
        # el muro
        self.muro(-MURO_X[1], 0, 0, MURO_X[1], H_LATERAL, 1)
        self.muro(-ARCADA[1], H_LATERAL + 1, 0, ARCADA[1], H_NAVE, 1)
        # el hastial de la nave (17 de ancho: de cara a cara del claristorio)
        hast = self.corte("hastial", lambda: E.hastial(2 * ARCADA[1] + 1, pendiente=2.0, grosor=2))
        self.en_muro(hast, "north", 0, -ARCADA[1], H_NAVE + 1, delante=1)
        # el roseton (11 de diametro, lienzo de 13) centrado en el eje, de dy 16 a 28
        ros = self.corte("roseton", lambda: E.roseton(11, grosor=2, marco=1))
        self.en_muro(ros, "north", 0, -6, 16, delante=1)
        # la portada central (5 de hueco) y las de los lados (3)
        pc = self.corte("portada", lambda: portada(5, 9))
        self.en_muro(pc, "north", 0, -4, -1, delante=1)
        pl = self.corte("portada_l", lambda: portada(3, 7))
        for s in (-1, 1):
            self.en_muro(pl, "north", 0, s * 12 - 3, -1, delante=1)
            # la ventana encima de las portadas de los lados
            vl = self.corte(("v3", 6), lambda: E.ventana(3, 6, grosor=2, luces=2))
            self.en_muro(vl, "north", 0, s * 12 - 2, 7, delante=1)
        # ventanas altas del muro de la nave, a los lados del roseton? (no: el roseton llena)
        # las torrecillas (3 x 3) a los lados del hastial y las torres de las esquinas
        tor = self.corte("torrecilla", lambda: torrecilla(3, H_NAVE + 20, bandas=(H_LATERAL + 1, H_NAVE + 1)))
        cor = self.corte("corona", lambda: corona(3))
        esq = self.corte("torre_esquina", lambda: torrecilla(3, H_LATERAL + 9, bandas=(H_LATERAL + 1,)))
        cor_e = self.corte("corona", lambda: corona(3))
        for s in (-1, 1):
            dx0 = ARCADA[0] if s > 0 else -ARCADA[1] - 1
            self.libre(dx0, 0, -1, tor)
            self.libre(dx0, H_NAVE + 20, -1, cor)
            dx1 = CONTRA[0] if s > 0 else -CONTRA[1]
            self.libre(dx1, 0, -1, esq)
            self.libre(dx1, H_LATERAL + 9, -1, cor_e)
        # los tejadillos de una agua de los lados de la fachada (lo de encima de las naves laterales, de fuera a dentro)
        # (los pone tejados())
        # la cornisa de los lados de la fachada, encima de las portadas de los lados
        cp = self.corte("cornisa", lambda: E.cornisa_parapeto())
        for dx in list(range(-MURO_X[1], -ARCADA[1] - 2)) + list(range(ARCADA[1] + 3, MURO_X[1] + 1)):
            self.en_muro(cp, "north", 0, dx, H_LATERAL + 1, delante=1)
        # la imposta encima de la portada central, debajo del roseton, y otra debajo de la galeria
        im = self.corte("imposta", lambda: E.imposta())
        for dx in range(-6, 7):
            self.en_muro(im, "north", 0, dx, 15, delante=1)
            self.en_muro(im, "north", 0, dx, 10, delante=1)
        # la galeria: cinco hornacinas con su arquillo, con estatuas (como las de la escalinata)
        arq = self.corte("hornacina", lambda: hornacina())
        figuras = [self.corte("estatua_orante", lambda: estatua("orante")),
                   self.corte("estatua_doliente", lambda: estatua("doliente"))]
        for k, dx in enumerate((-4, -2, 0, 2, 4)):
            self.aire(dx, 11, 0, dx, 13, 0)
            self.libre(dx, 14, 0, arq)
            self.libre(dx, 11, 0, figuras[k % 2], "north")
        # el hastial: cinco arquillos ciegos que suben con la cuesta y el florón de arriba
        for dx, alto in ((-4, 3), (-2, 6), (0, 9), (2, 6), (4, 3)):
            ln = self.corte(("lanceta", alto), lambda alto=alto: solo_talla(E.ventana(1, alto, grosor=1, luces=1, alfeizar=4,
                                                                                   frente=0, perfil=lambda zz, g: 0 if zz < 5 else -99)))
            self.en_muro(ln, "north", 0, dx - 1, H_NAVE + 1, delante=0)
        fl = self.corte("floron", lambda: E.pinaculo(1, fuste=0.5, aguja=1.6, remate=0.8))
        self.libre(0, H_NAVE + 18, -1, fl)

    def cabecera(self):
        """El testero de la cabecera (al sur): muro de tres, una gran ventana de cinco luces y su hastial, y los contrafuertes
        de las esquinas."""
        z1 = CABECERA[1]
        self.muro(-MURO_X[1], 0, z1 - 1, MURO_X[1], H_LATERAL, z1)
        self.muro(-ARCADA[1], H_LATERAL + 1, z1 - 1, ARCADA[1], H_NAVE, z1)
        hast = self.corte("hastial", lambda: E.hastial(2 * ARCADA[1] + 1, pendiente=2.0, grosor=2))
        self.en_muro(hast, "south", z1, -ARCADA[1], H_NAVE + 1, delante=1)
        # tres ventanas altas (la de en medio mas alta) y una en cada nave lateral
        for d0, alto in ((-6, 15), (-2, 18), (2, 15)):
            v = self.corte(("v3", alto), lambda alto=alto: E.ventana(3, alto, grosor=2, luces=2))
            self.en_muro(v, "south", z1, d0, 3, delante=1)
        vl = self.corte(("v3", 8), lambda: E.ventana(3, 8, grosor=2, luces=2))
        for s in (-1, 1):
            self.en_muro(vl, "south", z1, s * 12 - 2, 2, delante=1)
        tor = self.corte("torrecilla", lambda: torrecilla(3, H_NAVE + 20, bandas=(H_LATERAL + 1, H_NAVE + 1)))
        cor = self.corte("corona", lambda: corona(3))
        esq = self.corte("torre_esquina", lambda: torrecilla(3, H_LATERAL + 9, bandas=(H_LATERAL + 1,)))
        cor_e = self.corte("corona", lambda: corona(3))
        for s in (-1, 1):
            dx0 = ARCADA[0] if s > 0 else -ARCADA[1] - 1
            self.libre(dx0, 0, z1 - 1, tor)
            self.libre(dx0, H_NAVE + 20, z1 - 1, cor)
            dx1 = CONTRA[0] if s > 0 else -CONTRA[1]
            self.libre(dx1, 0, z1 - 1, esq)
            self.libre(dx1, H_LATERAL + 9, z1 - 1, cor_e)
        cp = self.corte("cornisa", lambda: E.cornisa_parapeto())
        for dx in list(range(-MURO_X[1], -ARCADA[1] - 2)) + list(range(ARCADA[1] + 3, MURO_X[1] + 1)):
            self.en_muro(cp, "south", z1, dx, H_LATERAL + 1, delante=1)

    def crucero(self):
        """Los brazos del crucero: muros de dos, los testeros de tres con un roseton menor y su hastial, contrafuertes en las
        esquinas."""
        za, zb = CRUCERO[0] - 2, CRUCERO[1] + 2     # los muros de los brazos: 57..58 y 72..73
        for s in (-1, 1):
            xa, xb = sorted((s * (MURO_X[1] + 1), s * (BRAZO - 3)))
            self.muro(xa, 0, za, xb, H_NAVE, za + 1)
            self.muro(xa, 0, zb - 1, xb, H_NAVE, zb)
            # el testero (3 de grueso)
            xt = sorted((s * (BRAZO - 1), s * BRAZO))
            self.muro(xt[0], 0, za, xt[1], H_NAVE, zb)
            # las ventanas de los muros de los brazos (norte y sur): una alta en cada uno
            vb = self.corte(("v3", 9), lambda: E.ventana(3, 9, grosor=2, luces=2))
            cx = s * ((MURO_X[1] + 1 + BRAZO - 3) // 2)
            self.en_muro(vb, "north", za, cx - 2, 14, delante=1)
            self.en_muro(vb, "south", zb, cx - 2, 14, delante=1)
            vb2 = self.corte(("v3", 8), lambda: E.ventana(3, 8, grosor=2, luces=2))
            self.en_muro(vb2, "north", za, cx - 2, 2, delante=1)
            self.en_muro(vb2, "south", zb, cx - 2, 2, delante=1)
            # el testero: dos ventanas altas y dos bajas
            cara = "east" if s > 0 else "west"
            zc = (za + zb) // 2
            vt = self.corte(("v3", 9), lambda: E.ventana(3, 9, grosor=2, luces=2))
            vt2 = self.corte(("v3", 11), lambda: E.ventana(3, 11, grosor=2, luces=2))
            for d0 in (-5, 1):
                self.en_muro(vt, cara, s * BRAZO, zc + d0, 2, delante=1)
                self.en_muro(vt2, cara, s * BRAZO, zc + d0, 15, delante=1)
            # el hastial del testero
            hast = self.corte("hastial", lambda: E.hastial(zb - za + 1, pendiente=2.0, grosor=2))
            self.en_muro(hast, cara, s * BRAZO, za, H_NAVE + 1, delante=1)
            # las torres de las esquinas de los testeros
            esq = self.corte("torre_esquina_b", lambda: torrecilla(3, H_NAVE + 4, bandas=(H_LATERAL + 1, H_NAVE - 2)))
            cor_e = self.corte("corona", lambda: corona(3))
            xe = BRAZO - 1 if s > 0 else -BRAZO - 1
            for ze in (za - 1, zb - 1):
                self.libre(xe, 0, ze, esq)
                self.libre(xe, H_NAVE + 4, ze, cor_e)
            # cornisas de los muros de los brazos
            cp = self.corte("cornisa", lambda: E.cornisa_parapeto())
            for dx in range(xa, xb + 1):
                self.en_muro(cp, "north", za, dx, H_NAVE + 1, delante=1)
                self.en_muro(cp, "south", zb, dx, H_NAVE + 1, delante=1)

    def torre(self):
        """La torre del crucero (el campanario): de 17 x 17, hueca (una linterna sobre el crucero), con dos ventanas altas
        pareadas en cada cara, contrafuertes en las esquinas, la cornisa con su parapeto y cuatro pinaculos grandes."""
        za, zb = CRUCERO[0] - 2, CRUCERO[1] + 2
        xa, xb = -ARCADA[1], ARCADA[1]
        y0 = H_NAVE + 1
        self.muro(xa, y0, za, xb, H_TORRE, za + 1)
        self.muro(xa, y0, zb - 1, xb, H_TORRE, zb)
        self.muro(xa, y0, za, xa + 1, H_TORRE, zb)
        self.muro(xb - 1, y0, za, xb, H_TORRE, zb)
        # las ventanas del campanario: dos por cara, de 3 x 11
        vt = self.corte(("v3", 11), lambda: E.ventana(3, 11, grosor=2, luces=2))
        for d0 in (-6, 2):
            self.en_muro(vt, "north", za, d0, H_TORRE - 13, delante=1)
            self.en_muro(vt, "south", zb, d0, H_TORRE - 13, delante=1)
            self.en_muro(vt, "east", xb, (za + zb) // 2 + d0 + 1 - 1, H_TORRE - 13, delante=1)
            self.en_muro(vt, "west", xa, (za + zb) // 2 + d0 + 1 - 1, H_TORRE - 13, delante=1)
        # cornisa y parapeto
        cp = self.corte("cornisa", lambda: E.cornisa_parapeto())
        for d in range(xa + 2, xb - 1):
            self.en_muro(cp, "north", za, d, H_TORRE + 1, delante=1)
            self.en_muro(cp, "south", zb, d, H_TORRE + 1, delante=1)
        for d in range(za + 2, zb - 1):
            self.en_muro(cp, "east", xb, d, H_TORRE + 1, delante=1)
            self.en_muro(cp, "west", xa, d, H_TORRE + 1, delante=1)
        # contrafuertes de las esquinas (torrecillas de 3) y los pinaculos grandes
        esq = self.corte("torre_esquina_t", lambda: torrecilla(3, H_TORRE - H_NAVE + 2, bandas=(14,)))
        cor = self.corte("corona", lambda: corona(3))
        for ex in (xa - 1, xb - 1):
            for ez in (za - 1, zb - 1):
                self.libre(ex, H_NAVE + 1, ez, esq)
                self.libre(ex, H_TORRE + 3, ez, cor)
        # el suelo del campanario (con un hueco en medio)
        self.lleno(xa + 2, H_TORRE - 14, za + 2, xb - 2, H_TORRE - 14, zb - 2, "carcava")
        self.aire(-2, H_TORRE - 14, (za + zb) // 2 - 2, 2, H_TORRE - 14, (za + zb) // 2 + 2)

    def remates(self):
        """Las cornisas con su parapeto en lo alto de los muros: las naves laterales y el claristorio."""
        cp = self.corte("cornisa", lambda: E.cornisa_parapeto())
        for s, cara in ((-1, "west"), (1, "east")):
            for (a, b) in (NAVE, CORO):
                for z in range(a, b + 1):
                    self.en_muro(cp, cara, s * MURO_X[1], z, H_LATERAL + 1, delante=1)
                    self.en_muro(cp, cara, s * ARCADA[1], z, H_NAVE + 1, delante=1)

    # ------------------------------------------------------------------------------------------- las ruinas (parte 10f)
    def ruinas(self):
        """La prision abandonada (30-11-2026, el formulario de 40 preguntas, 1 a 10: "medio en ruinas", "todo igual de
        roto"): los tejados de la nave, del coro y de las naves laterales hundidos en parte (con la boveda de debajo y los
        escombros en el suelo de dentro), la torre del campanario medio caida (la campana del este en el suelo del crucero),
        brechas en los muros, bancos rotos, la muralla con tramos caidos y torres rotas, la fuente rota y seca, estatuas
        caidas, casi todas las luces apagadas y raices que cuelgan de los bordes rotos."""
        import ruinas as RU
        o = self.o
        ru = RU.Ruina(o, self.fam, 1010)
        self.ru = ru
        rng = np.random.default_rng(1011)
        dentro = lambda x, z: F

        def fuera(x, z, desde=None):
            """Lo primero libre por encima del suelo de fuera (la loma, la isla o lo que haya construido)."""
            if not (o.x0 <= x < o.x0 + o.sx and o.z0 <= z < o.z0 + o.sz):
                return None
            col = o.v[x - o.x0, :, z - o.z0]
            y0 = (desde if desde is not None else o.y0 + o.sy - 1) - o.y0
            for j in range(min(y0, o.sy - 1), -1, -1):
                if col[j] > 1 and not ru.libre_para(x, o.y0 + j, z):
                    return o.y0 + j + 1
            return None

        tejas = {"carcava": 5, "carcava_musgosa": 2, "carcava_sucia": 2, "tejado_pizarra": 3}
        # 1) los tejados hundidos en parte (y la boveda): agujeros en la nave y el coro, entre los muros del claristorio
        for i, (hx, hz, rx, rz) in enumerate(((0, 13, 6.5, 4.5), (-1, 34, 5.5, 5.5), (1, 49, 6.5, 3.8), (0, 80, 6.0, 4.2))):
            cx, cz = X(hx), Z(hz)

            def hueco(Xg, Yg, Zg, cx=cx, cz=cz, rx=rx, rz=rz, i=i):
                d = ((Xg - cx) / rx) ** 2 + ((Zg - cz) / rz) ** 2 + 0.8 * (RU.ruido2(Xg, Zg, 2.3, 40 + i) - 0.5)
                ax = np.abs(Xg - EJE)
                return (d < 1) & (((ax <= NAVE_X) & (Yg >= Y(H_NAVE - 3))) | ((ax <= ARCADA[1]) & (Yg >= Y(H_NAVE + 1))))
            ru.vaciar((int(cx - rx - 3), Y(H_NAVE - 3), int(cz - rz - 3), int(cx + rx + 3), Y(H_NAVE + 24), int(cz + rz + 3)), hueco)
            ru.escombros(cx + 0.5, cz + 0.5, rx * 0.75, rz * 0.8, 2.7, dentro, tejas, vigas=1.5)
        # los de las naves laterales (de una agua): tres agujeros
        for i, (s_, hz, rz) in enumerate(((-1, 27, 3.5), (1, 15, 3.0), (1, 85, 3.2))):
            xa, xb = sorted((X(s_ * (LATERAL[0] - 1)), X(s_ * (MURO_X[1] + 1))))
            cz = Z(hz)

            def hueco_l(Xg, Yg, Zg, cz=cz, rz=rz, i=i):
                d = np.abs(Zg - cz) / rz + 0.7 * (RU.ruido2(Xg, Zg, 2.0, 60 + i) - 0.5)
                return (d < 1) & (Yg >= Y(H_LATERAL + 1))
            ru.vaciar((xa, Y(H_LATERAL + 1), int(cz - rz - 2), xb, Y(H_NAVE), int(cz + rz + 2)), hueco_l)
            ru.escombros((xa + xb) / 2 + 0.5, cz + 0.5, 2.6, rz * 0.8, 1.8, dentro, tejas)
        # 2) la torre del campanario medio caida: lo de encima de una superficie rota, alta al oeste (una esquina en pie) y
        # baja al este; la campana del este, en el suelo del crucero (por el hueco del suelo del campanario)
        za, zb = CRUCERO[0] - 2, CRUCERO[1] + 2

        def techo(Xg, Zg):
            w = np.clip(0.55 - (Xg - EJE) / 17.0 + 0.12 * (Zg - Z((za + zb) / 2)) / 8.0, 0, 1)
            return Y(48) + 16 * w + 3.5 * (RU.ruido2(Xg, Zg, 2.2, 70) - 0.5)
        ru.derrumbe((X(-ARCADA[1] - 3), Y(H_TORRE - 16), Z(za - 3), X(ARCADA[1] + 3), Y(H_TORRE + 30), Z(zb + 3)), techo)
        ru.vaciar((X(1), Y(H_TORRE - 9), Z(59), X(6), Y(H_TORRE), Z(64)), lambda Xg, Yg, Zg: np.ones(Xg.shape, bool))
        cmp_ = self.corte("campana", lambda: campana_talla())
        T.colocar(o, cmp_.cortar(self.fam), (X(-1), Y(0), Z(63)), "north")
        ru.escombros(X(0) + 0.5, Z(65) + 0.5, 4.5, 4.5, 2.2, dentro, {"carcava": 5, "carcava_lisa": 2, "carcava_sucia": 2},
                     vigas=2)
        # 3) brechas en los muros (de arriba abajo, en U): dos en las naves laterales y una en el claristorio
        for i, (s_, x_in, x_out, hz, ancho, ybot) in enumerate(((-1, MURO_X[0], CONTRA[0] - 1, 19.5, 3.0, 3),
                                                                (1, MURO_X[0], CONTRA[0] - 1, 40.5, 3.2, 4),
                                                                (-1, ARCADA[0], LATERAL[0], 46.5, 2.6, 17))):
            xa, xb = sorted((X(s_ * x_in), X(s_ * x_out)))
            cz = Z(hz)

            def brecha(Xg, Yg, Zg, cz=cz, ancho=ancho, ybot=ybot, i=i):
                d = (Zg - cz) / ancho
                fondo = Y(ybot) + 7 * d * d + 3 * (RU.ruido2(Zg, Yg, 2.0, 80 + i) - 0.5)
                return (np.abs(d) < 1 + 0.35 * (RU.ruido2(Zg, Yg, 1.7, 90 + i) - 0.5)) & (Yg > fondo)
            ru.vaciar((xa - 1, Y(ybot - 2), int(cz - ancho - 3), xb + 1, Y(H_NAVE + 6), int(cz + ancho + 3)), brecha)
            if ybot < 10:
                ru.escombros(X(s_ * (MURO_X[1] + 3)) + 0.5, cz + 0.5, 2.8, ancho + 1.2, 2.4, lambda x, z: fuera(x, z, Y(4)))
                ru.escombros(X(s_ * (LATERAL[1] - 1)) + 0.5, cz + 0.5, 2.2, ancho + 0.8, 1.8, dentro)
            else:
                ru.escombros(X(s_ * ((LATERAL[0] + LATERAL[1]) // 2)) + 0.5, cz + 0.5, 2.8, ancho + 1, 2.2, dentro)
        # 4) dentro: los bancos, la mitad fuera y otros rotos (tablones sueltos)
        caja = (X(-BRAZO), Y(0), Z(0), X(BRAZO), Y(2), Z(CABECERA[1]))
        bancos = [i for i, st in enumerate(o.paleta) if st.split("[")[0].startswith("darkcraft:banco")]
        r = ru._sub(caja)
        if bancos and r is not None:
            v = o.v[r[3]]
            for p in np.argwhere(np.isin(v, bancos)):
                u = rng.random()
                if u < 0.45:
                    v[tuple(p)] = 1
                elif u < 0.65:
                    v[tuple(p)] = o.estado("madera_gris_losa", type="bottom", waterlogged="false")
        # 5) la muralla: tramos caidos (cinco) y torres rotas (seis), y almenas sueltas
        pts = sorted(self.muro_pts, key=lambda t: math.atan2(t[0] - CENTRO[0], t[1] - CENTRO[1]))
        for k in range(5):
            x, z, g, top = pts[int((k + 0.37) * len(pts) / 5) % len(pts)]
            if abs(x - EJE) < 16 and z < CENTRO[1]:
                continue        # (la puerta, no)

            def tramo(Xg, Yg, Zg, x=x, z=z, g=g, top=top, k=k):
                d = np.hypot(Xg - x, Zg - z) / (4.5 + 1.5 * (k % 2))
                fondo = g + 1 + 4 * d * d + 3 * (RU.ruido3(Xg, Yg, Zg, 2.0, 100 + k) - 0.5)
                return (d < 1) & (Yg > fondo)
            ru.vaciar((x - 8, g - 1, z - 8, x + 8, top + 4, z + 8), tramo)
            for (ex, ez) in ((x + (CENTRO[0] - x) * 0.04, z + (CENTRO[1] - z) * 0.04), (x - (CENTRO[0] - x) * 0.04, z - (CENTRO[1] - z) * 0.04)):
                ru.escombros(ex + 0.5, ez + 0.5, 3.5, 3.5, 2.2, lambda xx, zz, g=g: fuera(xx, zz, g + 10))
        torres = sorted(self.torres_m, key=lambda t: math.atan2(t[0] - CENTRO[0], t[1] - CENTRO[1]))
        for k, (tx, tz, g, top) in enumerate(torres):
            if k % 2 == 1 or (abs(tx - EJE) < 10 and tz < CENTRO[1]):
                continue
            ang = rng.random() * math.tau

            def techo_t(Xg, Zg, tx=tx, tz=tz, top=top, ang=ang, k=k):
                w = 0.5 + 0.5 * (((Xg - tx) * math.cos(ang) + (Zg - tz) * math.sin(ang)) / 4.0)
                return top - 3 - 7 * np.clip(w, 0, 1) + 2.5 * (RU.ruido2(Xg, Zg, 1.6, 120 + k) - 0.5)
            ru.derrumbe((tx - 4, g + 2, tz - 4, tx + 4, top + 4, tz + 4), techo_t)
            ru.escombros(tx + 0.5, tz + 0.5, 2.2, 2.2, 1.6, lambda xx, zz, g=g: fuera(xx, zz, g + 4))
        for (x, z, g, top) in self.muro_pts:
            if (x + z) % 2 == 0 and rng.random() < 0.3:
                for yy in (top + 2, top + 3):
                    ru.vaciar((x, yy, z, x, yy, z), lambda Xg, Yg, Zg: np.ones(Xg.shape, bool))
        # 6) la fuente rota y seca: sin agua (barro y hojarasca en el fondo), el chorro fuera, la cabeza de la estatua rota y
        # unos bordes caidos
        xc, ypie, zc = self.fuente_pos
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                if (dx, dz) != (0, 0):
                    o.poner(xc + dx, ypie - 1, zc + dz, "barro")
                    o.poner(xc + dx, ypie, zc + dz, "hojarasca_roble" if rng.random() < 0.5 else "minecraft:air")
        ru.quitar_ranura((xc - 1, ypie, zc - 2, xc + 1, ypie + 4, zc + 1), 9)
        ru.descabezar((xc, ypie + 3, zc - 1))
        for (dx, dz) in ((2, -1), (2, 0), (-2, 1), (1, 2)):
            ru.vaciar((xc + dx, ypie, zc + dz, xc + dx, ypie + 1, zc + dz), lambda Xg, Yg, Zg: np.ones(Xg.shape, bool))
        ru.escombros(xc + 3.5, zc + 0.5, 1.6, 2.0, 1.2, lambda xx, zz: fuera(xx, zz, ypie + 3))
        # 7) las estatuas caidas (cuatro): fuera de su pedestal y tumbadas a su lado, hacia fuera de la escalera, boca arriba
        figuras = [self.corte("estatua_orante", lambda: estatua("orante")), self.corte("estatua_doliente", lambda: estatua("doliente"))]
        self.caidas = [e[:5] for e in self.estatuas if e[5] in (1, 4, 7, 10)]
        for (x, y, z, lado, tipo) in self.caidas:
            ru.vaciar((x, y, z, x, y + 2, z), lambda Xg, Yg, Zg: np.ones(Xg.shape, bool))
            L = T.Lienzo(3, 1, 1, fondo=0)
            v = np.transpose(figuras[tipo].v, (1, 2, 0))[:, ::-1, :]
            L.v = np.ascontiguousarray(v if lado > 0 else v[::-1, :, :])
            xs = [x + lado * k for k in (1, 2, 3)]
            ys = [fuera(xx, z, y + 2) for xx in xs]
            if any(yy is None for yy in ys):
                continue
            T.colocar(o, L.cortar(self.fam), (min(xs), max(ys), z), "north")
            ru.escombros(x + lado * 1.5 + 0.5, z + 0.5, 1.4, 1.2, 0.9, lambda xx, zz, y=y: fuera(xx, zz, y + 2))
        # 8) casi todas las luces apagadas, los bordes rotos y las raices que cuelgan
        quitadas, quedan = ru.apagar(0.18)
        rotas = ru.bordes(0.6)
        raices = ru.raices(0.12)
        colgante = ru.hiedra_colgante(0.07)
        print("hiedra que cuelga:", colgante)
        print("ruinas: quitados", int(ru.vaciado.sum()), "escombros", ru.n_escombros, "bordes rotos", rotas,
              "luces apagadas", quitadas, "encendidas", quedan, "raices", raices, "estatuas caidas", len(self.caidas))

    # ------------------------------------------------------------------------------------------- hiedra y musgo
    def hiedra(self):
        """La hiedra que sube por los muros desde el suelo (y algo que cuelga de las cornisas) y el musgo de lo de arriba de
        las cornisas: matas que crecen a saltos hacia arriba, mas en los rincones y en el lado del norte."""
        o = self.o
        rng = np.random.default_rng(77)
        caras = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
        x0, x1 = X(-BRAZO - 3), X(BRAZO + 3)
        z0, z1 = Z(-3), Z(CABECERA[1] + 4)
        piedras = ("darkcraft:carcava", "darkcraft:carcava_musgosa", "darkcraft:carcava_sucia")
        n = 0
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                y = F
                if o.get(x, y, z) != 1:      # tiene que ser aire junto al muro
                    continue
                # (solo por fuera)
                ddx, ddz = x - EJE, z - ZF
                if (abs(ddx) <= MURO_X[1] and 0 <= ddz <= CABECERA[1]) or (abs(ddx) <= BRAZO and CRUCERO[0] - 2 <= ddz <= CRUCERO[1] + 2):
                    continue
                for cara, (dx, dz) in caras.items():
                    if not o.que(x + dx, y, z + dz).split("[")[0] in piedras:
                        continue
                    p_mata = (0.2 + (0.25 if cara == "north" else 0)) if RUINAS else (0.12 + (0.22 if cara == "north" else 0))
                    if rng.random() > p_mata:
                        continue
                    # una mata: sube hasta una altura al azar; se ensancha un poco
                    alto = int(rng.integers(4, (34 if cara == "north" else 26) if RUINAS else (30 if cara == "north" else 20)))
                    for k in range(alto):
                        yy = y + k
                        for dl in (-1, 0, 1):
                            if dl and rng.random() > 0.55 - k * 0.02:
                                continue
                            xx, zz = (x + dl * (dz != 0), z + dl * (dx != 0))
                            if o.get(xx, yy, zz) != 1:
                                continue
                            if not o.que(xx + dx, yy, zz + dz).split("[")[0] in piedras:
                                continue
                            props = {"north": "false", "south": "false", "east": "false", "west": "false", "up": "false"}
                            props[cara] = "true"
                            o.poner(xx, yy, zz, "hiedra", **props)
                            n += 1
        print("hiedra:", n)

    def cipres(self, x, z, alto, rng):
        """Un cipres (como el de la imagen): un huso estrecho y oscuro, el tronco hasta cerca de arriba, hojas de cipres y
        racimos en el borde (para que no se vea cuadrado)."""
        o = self.o
        h = self.alto_loma.get((x, z), self.cima(x, z)[0])
        y0 = h + 1
        for y in range(y0, y0 + int(alto * 0.8)):
            o.poner(x, y, z, "tronco_pantano", axis="y")
        rmax = 1.5 + rng.uniform(-0.2, 0.4)
        for k in range(int(alto * 0.12), alto + 1):
            t = k / alto
            r = rmax * (math.sin(math.pi * min(1.0, t * 1.15)) ** 0.75) * (1.0 - 0.15 * t)
            if t > 0.86:
                r = min(r, (1 - t) * 4)
            y = y0 + k
            ri = int(math.ceil(r + 0.5))
            for dx in range(-ri, ri + 1):
                for dz in range(-ri, ri + 1):
                    d = math.hypot(dx, dz)
                    if d > r + 0.35:
                        continue
                    if (dx or dz) and o.get(x + dx, y, z + dz) > 1:
                        continue
                    if dx == 0 and dz == 0 and o.que(x, y, z).startswith("darkcraft:tronco"):
                        continue
                    borde = d > r - 0.75
                    o.poner(x + dx, y, z + dz, "racimo_pantano" if borde and rng.random() < 0.7 else "hojas_pantano")
        o.poner(x, y0 + alto + 1, z, "racimo_pantano")

    def cipreses(self):
        """Algunos cipreses en la isla: uno solo cerca del pie de la escalinata (como en la imagen) y unos pocos por la loma y
        el borde del farallon."""
        rng = np.random.default_rng(91)
        sitios = [(X(-11), Z(-82), 17), (X(-41), Z(-30), 15), (X(44), Z(-18), 16), (X(52), Z(40), 14), (X(-56), Z(70), 15),
                  (X(-38), Z(118), 13), (X(30), Z(128), 16), (X(-78), Z(-60), 12)]
        for x, z, alto in sitios:
            h, agua = self.cima(x, z)
            if agua:
                continue
            self.cipres(x, z, alto, rng)

    # ------------------------------------------------------------------------------------------- tejados
    def tejados(self):
        """El tejado de pizarra de la nave y el coro (2:1, de cara a cara del claristorio), el del crucero (este-oeste) y los
        de una agua de las naves laterales."""
        ancho = 2 * ARCADA[1] + 1
        tj = self.corte("tejado", lambda: E.tejado(ancho, pendiente=2.0, grosor=1.0, largo=1))
        for z in list(range(NAVE[0] - 1, CRUCERO[0] - 2)) + list(range(CRUCERO[1] + 3, CABECERA[1] - 1)):
            self.libre(-ARCADA[1], H_NAVE + 1, z, tj)
        # el del crucero: de testero a testero, girado
        tc = self.corte("tejado_c", lambda: E.tejado(CRUCERO[1] - CRUCERO[0] + 5, pendiente=2.0, grosor=1.0, largo=1))
        for x in list(range(-BRAZO + 1, -ARCADA[1])) + list(range(ARCADA[1] + 1, BRAZO)):
            self.libre(x, H_NAVE + 1, CRUCERO[0] - 2, tc, "east")
        # los de las naves laterales: de una agua, de la cornisa (fuera) al muro del claristorio
        tl = self.corte("tejado_l", lambda: E.tejado_una_agua(LATERAL[1] - LATERAL[0] + 3, 5.0, grosor=1.0, largo=1))
        w = LATERAL[1] - LATERAL[0] + 3
        for (a, b) in (NAVE, CORO):
            for z in range(a, b + 1):
                # este: lo bajo fuera (x grande): el lienzo girado al oeste? lo bajo esta en x = 0 del lienzo
                self.libre(ARCADA[1] + 1, H_LATERAL + 1, z, tl, "south")
                self.libre(-ARCADA[1] - w, H_LATERAL + 1, z, tl, "north")

    # ------------------------------------------------------------------------------------------- la muralla
    def muralla(self):
        """La muralla del islote (respuesta 13: "una muralla con una puerta"): sigue el borde del farallon unos pasos hacia
        dentro, de dos de grueso y 8 de alto sobre el suelo de cada sitio, con el adarve por dentro y el parapeto almenado por
        fuera; torres cuadradas cada 25 grados (huecas, con su almenado) y, al norte, la puerta: dos torres y la misma portada
        que la de la catedral; de la puerta al pie de la escalinata, un camino enlosado."""
        from scipy import ndimage
        o = self.o
        h, agua = self.h, self.agua
        llano = (h >= 118) & ~agua
        dentro = ndimage.binary_erosion(llano, iterations=5)
        anillo1 = dentro & ~ndimage.binary_erosion(dentro)                         # la cara de fuera
        dentro2 = ndimage.binary_erosion(dentro)
        anillo2 = dentro2 & ~ndimage.binary_erosion(dentro2)                       # la de dentro (el adarve)
        cx, cz = CENTRO
        # la puerta: el punto del anillo mas al norte en el eje
        zs = [ISLA_Z0 + i for i in range(anillo1.shape[0]) if anillo1[i, EJE - ISLA_X0]]
        zp = min(zs)
        self.puerta = (EJE, zp)
        rng = np.random.default_rng(31)
        torres = []
        n_torres = 14
        for k in range(n_torres):
            ang = math.pi + 2 * math.pi * (k + 0.5) / n_torres       # (la puerta, al norte, entre dos)
            # el punto del anillo de fuera en esa direccion
            mejor, md = None, 1e9
            for d in range(60, 200):
                x = int(round(cx + d * math.sin(ang)))
                z = int(round(cz + d * math.cos(ang)))
                i, kk = z - ISLA_Z0, x - ISLA_X0
                if 0 <= i < anillo1.shape[0] and 0 <= kk < anillo1.shape[1] and anillo1[i, kk]:
                    mejor = (x, z)
                    break
            if mejor:
                torres.append(mejor)

        def suelo(x, z):
            a = self.alto_loma.get((x, z))
            return a if a is not None else self.cima(x, z)[0]

        def piedra(x, y, z):
            r = rng.random()
            return "carcava_musgosa" if r < 0.18 else ("carcava_sucia" if r < 0.26 else "carcava")
        hueco = lambda x, z: abs(x - EJE) <= 2 and abs(z - zp) <= 4
        self.muro_pts = []
        self.torres_m = []
        for (anillo, fuera) in ((anillo1, True), (anillo2, False)):
            for i, kk in zip(*np.nonzero(anillo)):
                x, z = ISLA_X0 + kk, ISLA_Z0 + i
                if hueco(x, z):
                    continue
                g = suelo(x, z)
                top = g + 8
                if fuera:
                    self.muro_pts.append((x, z, g, top))
                for y in range(g - 2, top + 1):
                    o.poner(x, y, z, piedra(x, y, z))
                for y in range(top + 1, top + 4):
                    o.poner(x, y, z, "minecraft:air")
                if fuera:
                    o.poner(x, top + 1, z, "carcava")
                    if (x + z) % 2 == 0:
                        o.poner(x, top + 2, z, "carcava")
                        o.poner(x, top + 3, z, "carcava_losa", type="bottom", waterlogged="false")
                else:
                    o.poner(x, top, z, "enlosado")
        # las torres: cuadradas de 7, huecas, de 15 de alto con almenas
        for (tx, tz) in torres:
            if abs(tx - EJE) < 14 and tz < cz:
                continue      # (las de la puerta van aparte)
            self._torre_muralla(tx, tz, suelo, piedra)
        # la puerta: dos torres y la portada de la catedral en medio (la misma: las mismas piezas)
        for dx in (-6, 6):
            self._torre_muralla(EJE + dx, zp + 1, suelo, piedra, alto=17)
        g = suelo(EJE, zp)
        for x in range(EJE - 3, EJE + 4):
            for z in range(zp - 1, zp + 3):
                for y in range(g - 2, g + 13):
                    o.poner(x, y, z, piedra(x, y, z))
        pc = self.corte("portada", lambda: portada(5, 9))
        W, H, D = (q // T.R for q in pc.v.shape)
        self.m.pieza(pc, (EJE - 3, g - 1, zp - 2), "north")
        # el paso de la puerta: vacio y enlosado
        for x in range(EJE - 2, EJE + 3):
            for z in range(zp - 2, zp + 4):
                o.poner(x, g - 1, z, "enlosado")
                for y in range(g, g + 8):
                    if z > zp - 1:
                        o.poner(x, y, z, "minecraft:air")
        # el camino enlosado de la puerta al pie de la escalinata (sigue el suelo)
        ypie, zpie = self.pie
        for z in range(zp + 3, Z(zpie) - 3):
            for x in range(EJE - 2, EJE + 3):
                gg = suelo(x, z)
                o.poner(x, gg, z, "enlosado" if abs(x - EJE) < 2 else "adoquin")
                for y in range(gg + 1, gg + 3):
                    o.poner(x, y, z, "minecraft:air")

    def explanada(self):
        """La explanada al pie de la escalinata (respuesta 39: "bajan a una explanada, y de ahi al puente"): un llano enlosado
        de 21 x 13 a la altura del pie (se pisa a 143), con su bordillo de piedra labrada, un pretil bajo alrededor (abierto al
        sur, a la escalinata, y al norte, al camino de la puerta, que baja con dos escalones), bancos a los lados, una cruz de
        piedra y en medio la fuente (30-11-2026, el formulario: "una estatua que echa agua al pilon", de 3 x 3 y mas grande):
        un pilon de 3 x 3 de agua con su borde de piedra labrada y su albardilla, y en medio, sobre un pedestal, la estatua
        tallada de una figura con un cantaro de bronce del que cae el chorro al pilon. Sin farolas (las luces, solo en el
        puente)."""
        o = self.o
        ypie = Y(self.pie[0]) - 1          # el enlosado (se pisa encima)
        z1 = Z(self.pie[1]) - 1            # lo ultimo antes del pie de la escalinata
        z0 = z1 - 12
        x0, x1 = EJE - 10, EJE + 10

        def suelo(x, z):
            a = self.alto_loma.get((x, z))
            return a if a is not None else self.cima(x, z)[0]
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                g = suelo(x, z)
                for y in range(min(g, ypie) - 1, ypie):
                    o.poner(x, y, z, "tierra" if y < ypie - 1 else "carcava")
                borde = x in (x0, x1) or z in (z0, z1)
                o.poner(x, ypie, z, "carcava_lisa" if borde else ("adoquin" if (x + z) % 7 == 0 else "enlosado"))
                for y in range(ypie + 1, max(g, ypie) + 3):
                    o.poner(x, y, z, "minecraft:air")
        # el pretil (no por el sur ni por el paso del norte)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (x in (x0, x1) or z == z0):
                    continue
                if z == z0 and abs(x - EJE) <= 2:
                    continue
                o.poner(x, ypie + 1, z, "carcava_muro", up="true", north="low" if x in (x0, x1) else "none",
                        south="low" if x in (x0, x1) and z < z1 else "none", east="low" if z == z0 and x < x1 else "none",
                        west="low" if z == z0 and x > x0 else "none", waterlogged="false")
        # los escalones del paso del norte, hasta el camino
        for k, y in enumerate((ypie, ypie - 1)):
            z = z0 - 1 - k
            for x in range(EJE - 2, EJE + 3):
                g = suelo(x, z)
                for yy in range(min(g, y) - 1, y):
                    o.poner(x, yy, z, "carcava")
                o.poner(x, y, z, "carcava_escalera", facing="south", half="bottom", shape="straight", waterlogged="false")
                for yy in range(y + 1, y + 4):
                    o.poner(x, yy, z, "minecraft:air")
        # la fuente, la cruz y los bancos
        zc = (z0 + z1) // 2
        self.fuente(EJE, ypie, zc)
        o.poner(EJE + 7, ypie + 1, zc - 4, "cruz_piedra", facing="north")
        for z in (zc - 3, zc + 2):
            o.poner(x0 + 1, ypie + 1, z, "banco_roble", facing="east")
            o.poner(x1 - 1, ypie + 1, z, "banco_roble", facing="west")

    def fuente(self, xc, ypie, zc):
        """La fuente de la explanada (30-11-2026): un pilon de 3 x 3 hundido en el enlosado (el agua, de un bloque de hondo, a
        ras del suelo) con su borde de piedra labrada y un bordillo bajo de losas (5 x 5 en total), y en medio un pedestal con
        la estatua del cantaro (`estatua_aguadora`), mirando al norte: el chorro cae al agua delante de ella."""
        o = self.o
        self.fuente_pos = (xc, ypie, zc)
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                x, z = xc + dx, zc + dz
                o.poner(x, ypie - 1, z, "carcava_lisa")
                if max(abs(dx), abs(dz)) == 2:
                    o.poner(x, ypie, z, "carcava_lisa")
                    o.poner(x, ypie + 1, z, "carcava_lisa_losa", type="bottom", waterlogged="false")
                elif dx == 0 and dz == 0:
                    o.poner(x, ypie, z, "carcava_lisa")
                else:
                    o.poner(x, ypie, z, "minecraft:water")
                    o.poner(x, ypie + 1, z, "minecraft:air")
        # la estatua (con su plinto y el chorro): la celda de delante, la del chorro, al norte del pedestal; el chorro llega al
        # agua (a ras del enlosado)
        self.m.pieza(self.corte("estatua_aguadora", estatua_aguadora), (xc, ypie + 1, zc - 1), "north")
        print("fuente en", xc, ypie, zc)

    def senda(self):
        """El camino por el farallon hasta el mar (respuesta 16): por una poterna en la muralla del este se sale a lo alto del
        acantilado y se baja en una sola cuesta de escalones a lo largo de la pared, de 2 de ancho y siempre pegada a la roca
        (donde la roca sobresale se talla y donde se mete se levanta sobre su muro), con un pretil por fuera, hasta un
        embarcadero de piedra a ras del agua con su noray, una cadena y unos barriles."""
        o = self.o
        z0 = 8222
        # la poterna en la muralla (z0 - 1 y z0) y el rellano hasta el borde del acantilado
        h0, _ = self.cima(-8103, z0)
        g0 = h0 + 1
        for z in (z0 - 1, z0):
            for x in range(-8106, -8094):
                h, _ = self.cima(x, z)
                for y in range(h - 1, g0 - 1):
                    o.poner(x, y, z, "carcava")
                o.poner(x, g0 - 1, z, "enlosado")
                for y in range(g0, g0 + 3):
                    o.poner(x, y, z, "minecraft:air")
        # la cuesta: un escalon por bloque hacia el sur; el carril se va hacia fuera siguiendo la pared
        xs_prev = None
        k = 0
        y_ini = g0 - 1
        while True:
            z = z0 + 1 + k
            y = y_ini - 1 - k
            if y < MAR + 2:
                break
            # donde la roca cae por debajo del escalon
            xk = None
            for x in range(-8100, -8080):
                h, agua = self.cima(x, z)
                if agua or h < y:
                    xk = x
                    break
            if xk is None:
                break
            if xs_prev is not None:
                xk = max(xs_prev, min(xk, xs_prev + 1))
            xs_prev = xk
            for x in (xk - 1, xk):
                h, agua = self.cima(x, z)
                base = 63 if agua else h
                for yy in range(base - 1, y):
                    o.poner(x, yy, z, self.piedra(x, yy, z))
                o.poner(x, y, z, "carcava_escalera", facing="north", half="bottom", shape="straight", waterlogged="false")
                for yy in range(y + 1, y + 5):
                    o.poner(x, yy, z, "minecraft:air")
            # el pretil de fuera
            x = xk + 1
            h, agua = self.cima(x, z)
            if h < y + 1:
                base = 63 if agua else h
                for yy in range(base - 1, y + 1):
                    o.poner(x, yy, z, self.piedra(x, yy, z))
                o.poner(x, y + 1, z, "carcava_muro", north="low", south="low", east="none", west="none", up="true",
                        waterlogged="false")
            k += 1
        self.senda_fin = (xs_prev, z0 + k)
        # el embarcadero: una plataforma a ras del agua delante del ultimo escalon
        zf = z0 + k
        for z in range(zf, zf + 7):
            for x in range(xs_prev - 1, xs_prev + 6):
                h, agua = self.cima(x, z)
                for yy in range(min(h, 60), MAR + 2):
                    o.poner(x, yy, z, self.piedra(x, yy, z) if yy < MAR + 1 else "enlosado")
                for yy in range(MAR + 2, MAR + 5):
                    o.poner(x, yy, z, "minecraft:air")
        o.poner(xs_prev + 5, MAR + 2, zf + 3, "carcava_muro", up="true", north="none", south="none", east="none",
                west="none", waterlogged="false")
        o.poner(xs_prev + 5, MAR + 3, zf + 3, "cadena_hierro", axis="y")
        o.poner(xs_prev, MAR + 2, zf + 5, "barril_viejo", axis="y")
        o.poner(xs_prev + 1, MAR + 2, zf + 5, "barril_viejo", axis="x")
        o.poner(xs_prev, MAR + 2, zf + 4, "caja_vieja")
        # (sin farola: las luces, solo en el puente)
        print("senda: escalones", k, "embarcadero en", xs_prev, zf)

    def _torre_muralla(self, tx, tz, suelo, piedra, alto=15):
        o = self.o
        g = min(suelo(x, z) for x in range(tx - 3, tx + 4) for z in range(tz - 3, tz + 4))
        top = g + alto
        if hasattr(self, "torres_m"):
            self.torres_m.append((tx, tz, g, top))
        for x in range(tx - 3, tx + 4):
            for z in range(tz - 3, tz + 4):
                borde = abs(x - tx) == 3 or abs(z - tz) == 3
                for y in range(g - 3, top + 1):
                    if borde or y < g or y == top:
                        o.poner(x, y, z, piedra(x, y, z))
                    else:
                        o.poner(x, y, z, "minecraft:air")
                if borde:
                    if (x + z) % 2 == 0:
                        o.poner(x, top + 1, z, "carcava")
                        o.poner(x, top + 2, z, "carcava_losa", type="bottom", waterlogged="false")
                else:
                    o.poner(x, top + 1, z, "minecraft:air")
        # saeteras: rendijas en cada cara a media altura
        for y in (g + 5, g + 10):
            for (dx, dz) in ((3, 0), (-3, 0), (0, 3), (0, -3)):
                o.poner(tx + dx, y, tz + dz, "minecraft:air")
                o.poner(tx + dx, y + 1, tz + dz, "minecraft:air")

    # ------------------------------------------------------------------------------------------- dentro
    def bovedas(self):
        """Las bovedas de la nave, del coro y de los brazos del crucero: un canon apuntado de 13 de luz y 10 de flecha que
        arranca por encima de las ventanas altas (en dy 28), con un arco fajon en cada pilar y el espinazo; y los
        baquetones que suben por los pilares hasta el arranque."""
        y0 = H_NAVE - 1
        lisa = self.corte("boveda", lambda: E.boveda(2 * NAVE_X + 1, 10))
        fajon_s = self.corte("boveda_fajon_s", lambda: E.boveda(2 * NAVE_X + 1, 10, nervio="sur"))
        fajon_n = self.corte("boveda_fajon_n", lambda: E.boveda(2 * NAVE_X + 1, 10, nervio="norte"))
        pilares = set()
        for (a, b), tramos in ((NAVE, NAVE_TRAMOS), (CORO, CORO_TRAMOS)):
            for t in range(tramos + 1):
                pilares.add(a + TRAMO * t - 1)
        for (a, b) in (NAVE, CORO):
            for z in range(a, b + 1):
                # el fajon va entre los dos bloques de cada pilar: media en cada uno
                self.libre(-NAVE_X, y0, z, fajon_s if z in pilares else fajon_n if z - 1 in pilares else lisa)
        # los brazos del crucero (de este a oeste: girada; un fajon cada 7)
        for x in list(range(-BRAZO + 2, -NAVE_X - 1)) + list(range(NAVE_X + 2, BRAZO - 1)):
            self.libre(x, y0, CRUCERO[0], lisa, "east")
        # los baquetones: en cada pilar, por las dos caras de la nave
        bq = self.corte("baqueton", lambda: E.baqueton(H_NAVE - 1))
        for z in sorted(pilares):
            if not (NAVE[0] <= z <= CORO[1]) or CRUCERO[0] - 2 <= z <= CRUCERO[1] + 2:
                continue
            self.libre(-NAVE_X, 0, z, bq, "east")
            self.libre(NAVE_X, 0, z, bq, "west")

    def b(self, dx, dy, dz, bloque, **props):
        """Un bloque en medidas de la catedral."""
        self.m.bloque(X(dx), Y(dy), Z(dz), bloque, **props)

    def mobiliario(self):
        """Lo de dentro de la iglesia: el altar mayor en su tarima, la alfombra raida del pasillo, bancos (algunos que
        faltan), antorchas en los pilares, braseros en el crucero, aranas colgadas de cadenas, las capillas de los brazos del
        crucero y lo de una prision: jaulas colgadas, cadenas, huesos, calaveras y telaranas."""
        rng = np.random.default_rng(55)
        # la tarima del altar mayor (dos escalones) y el altar, con candelabros y velas
        z_alt = CORO[1] - 1
        for dz in range(CORO[1] - 6, CORO[1] + 1):
            for dx in range(-NAVE_X, NAVE_X + 1):
                if dz == CORO[1] - 6:
                    self.b(dx, 0, dz, "carcava_lisa_escalera", facing="south", half="bottom", shape="straight", waterlogged="false")
                else:
                    self.b(dx, 0, dz, "carcava_lisa")
        self.b(0, 1, z_alt, "altar_piedra", facing="north")
        for dx in (-2, 2):
            self.b(dx, 1, z_alt, "candelabro", facing="north")
        for dx in (-5, 5):
            self.b(dx, 1, z_alt - 1, "brasero")
        # la alfombra del pasillo
        for dz in range(NAVE[0], CORO[1] - 6):
            if CRUCERO[0] <= dz <= CRUCERO[1] and rng.random() < 0.15:
                continue
            if rng.random() < 0.93:
                self.b(0, 0, dz, "alfombra_raida")
        # bancos a los dos lados del pasillo (mirando al altar), algunos que faltan
        for dz in range(NAVE[0] + 5, NAVE[1] - 3, 2):
            for dx in list(range(-NAVE_X + 1, -1)) + list(range(2, NAVE_X)):
                if rng.random() < 0.82:
                    self.b(dx, 0, dz, "banco_roble", facing="south")
        # antorchas en los pilares (por la cara de la nave), en el bloque de al lado del baqueton
        for (a, b_), tramos in ((NAVE, NAVE_TRAMOS), (CORO, CORO_TRAMOS)):
            for t in range(1, tramos):
                z = a + TRAMO * t
                self.b(-NAVE_X, 5, z, "antorcha_pared", facing="east")
                self.b(NAVE_X, 5, z, "antorcha_pared", facing="west")
                # y por la cara de las naves laterales
                self.b(-LATERAL[1], 4, z, "antorcha_pared", facing="east")
                self.b(LATERAL[1], 4, z, "antorcha_pared", facing="west")
        # braseros en las esquinas del crucero y una arana grande colgada de la torre
        for dx in (-5, 5):
            for dz in (CRUCERO[0] + 1, CRUCERO[1] - 1):
                self.b(dx, 0, dz, "brasero")
        zc = (CRUCERO[0] + CRUCERO[1]) // 2
        for dy in range(18, H_TORRE - 14):
            self.b(0, dy, zc, "cadena_hierro", axis="y")
        self.b(0, 17, zc, "arana")
        # aranas en la nave, colgadas de la clave de la boveda
        for dz in (NAVE[0] + 17, NAVE[0] + 38, CORO[0] + 10):
            for dy in range(20, H_NAVE + 9):
                self.b(0, dy, dz, "cadena_hierro", axis="y")
            self.b(0, 19, dz, "arana")
        # las capillas de los brazos del crucero: un altar con velas contra el testero, un tapiz encima
        for s_, mira in ((-1, "east"), (1, "west")):
            x = s_ * (BRAZO - 2)
            self.b(x, 0, zc, "altar_piedra", facing=mira)
            for dz in (-2, 2):
                self.b(x, 0, zc + dz, "vela_blanca", velas="3")
            self.b(x, 4, zc, "tapiz_rojo" if s_ < 0 else "tapiz_negro", facing=mira)
            for dz in (-4, 4):
                self.b(x, 0, zc + dz, "candelabro", facing=mira)
        # la prision: jaulas colgadas en las naves laterales, cadenas, huesos, calaveras, telaranas
        for s_ in (-1, 1):
            for dz in (NAVE[0] + 10, NAVE[0] + 31, CORO[0] + 4):
                x = s_ * 12
                for dy in range(8, H_LATERAL):
                    self.b(x, dy, dz, "cadena_hierro", axis="y")
                self.b(x, 7, dz, "jaula")
            for dz in range(NAVE[0] + 2, CORO[1], 9):
                x = s_ * LATERAL[1]
                if rng.random() < 0.6:
                    self.b(x, 0, dz + 2, "monton_huesos")
                if rng.random() < 0.5:
                    self.b(x, 0, dz + 4, "calavera", facing="east" if s_ > 0 else "west")
        for dz in range(NAVE[0], CORO[1], 5):
            for s_ in (-1, 1):
                if rng.random() < 0.4:
                    self.b(s_ * LATERAL[1], H_LATERAL - 1, dz, "telarana")
                if rng.random() < 0.3:
                    self.b(s_ * NAVE_X, 0, dz, "telarana")

    def cripta(self):
        """La cripta, que es la prision: debajo de la nave, una galeria de 5 de ancho con su boveda, ocho celdas (cuatro a cada
        lado, con rejas y una puerta de reja), una capilla pequena al fondo y la escalera que sube a la nave lateral del
        oeste. Antorchas entre las celdas y braseros."""
        y0 = -10                       # el suelo de la cripta (lo que se pisa, y0 + 1)
        za, zb = NAVE[0] + 6, NAVE[0] + 44
        # el hueco: de -8 a 8 y de za a zb, de y0 + 1 a -3; el suelo
        self.lleno(-9, y0 - 2, za - 1, 9, -2, zb + 1, "carcava")
        self.aire(-8, y0 + 1, za, 8, -3, zb)
        self.lleno(-8, y0, za, 8, y0, zb, "enlosado")
        # la galeria: boveda de canon apuntado de 5 (de -3 a -2... encima de la galeria y de las celdas, techo de sillares)
        bv = self.corte("boveda_cripta", lambda: E.boveda(5, 3))
        for z in range(za, zb + 1):
            self.libre(-2, -6, z, bv)
        # las celdas: cuatro a cada lado, de 4 de ancho y 5 de fondo, con muros de 1 entre ellas
        celdas = [(za + 1 + 5 * k, za + 4 + 5 * k) for k in range(4)]
        for s_ in (-1, 1):
            for (c0, c1) in celdas:
                # los muros entre celdas
                self.muro(s_ * 3, y0 + 1, c0 - 1, s_ * 8, -3, c0 - 1)
                self.muro(s_ * 3, y0 + 1, c1 + 1, s_ * 8, -3, c1 + 1)
                # el frente: rejas y la puerta en medio
                x = s_ * 3
                for dz in range(c0, c1 + 1):
                    for dy in range(y0 + 1, -3):
                        self.b(x, dy, dz, "barrotes", north="true" if dz > c0 else "false", south="true" if dz < c1 else "false",
                               east="false", west="false", waterlogged="false")
                dz_p = c0 + 1
                mira = "east" if s_ < 0 else "west"
                self.b(x, y0 + 1, dz_p, "puerta_reja", facing=mira, half="lower", hinge="left", open="false")
                self.b(x, y0 + 2, dz_p, "puerta_reja", facing=mira, half="upper", hinge="left", open="false")
                # lo de dentro: un jergon, cadenas en el muro del fondo, huesos o una calavera
                xf = s_ * 7
                self.b(xf, y0 + 1, c0, "jergon", facing="north")
                self.b(s_ * 8, y0 + 3, c0 + 2, "cadena_hierro", axis="y")
                self.b(s_ * 8, y0 + 2, c0 + 2, "cadena_hierro", axis="y")
                self.b(s_ * 6, y0 + 1, c1, "monton_huesos" if (c0 + s_) % 2 else "calavera", **({} if (c0 + s_) % 2 else {"facing": "north"}))
                # una antorcha en el muro entre celdas, mirando a la galeria
                self.b(s_ * 2, y0 + 3, c0 - 1, "antorcha_pared", facing="east" if s_ < 0 else "west") if False else None
            # antorchas en la galeria: en los muros de entre celdas, por la cara de la galeria (x = +-3 es la reja: en los
            # pilares de entre celdas, que salen a la galeria)
            for (c0, c1) in celdas:
                self.b(s_ * 3, y0 + 1, c0 - 1, "carcava")
                self.b(s_ * 3, y0 + 2, c0 - 1, "carcava")
                self.b(s_ * 2, y0 + 3, c0 - 1, "antorcha_pared", facing="east" if s_ < 0 else "west")
        # la capilla del fondo: altar, velas, bancos
        zc0 = celdas[-1][1] + 2
        self.aire(-6, y0 + 1, zc0, 6, -3, zb)
        self.b(0, y0 + 1, zb, "altar_piedra", facing="north")
        for dx in (-2, 2):
            self.b(dx, y0 + 1, zb, "vela_roja", velas="4")
            self.b(dx * 2, y0 + 1, zb - 1, "brasero")
        for dz in range(zc0 + 1, zb - 2, 2):
            for dx in (-3, -2, 2, 3):
                self.b(dx, y0 + 1, dz, "banco_negra", facing="south")
        self.b(0, y0 + 3, zb, "cruz_piedra", facing="north") if False else None
        # la escalera: un pasillo al norte de las celdas y, al oeste, una escalera recta de 2 de ancho que sube hasta el
        # suelo de la nave lateral del oeste (sale por un hueco del enlosado)
        dz = za - 3
        self.aire(-3, y0 + 1, dz, 2, -3, dz + 1)
        self.aire(-2, y0 + 1, dz, 2, -3, za - 1)
        self.lleno(-3, y0, dz, 2, y0, za - 1, "enlosado")
        for k in range(9):
            xx, y = -4 - k, y0 + 1 + k
            for z in (dz, dz + 1):
                self.b(xx, y, z, "carcava_escalera", facing="west", half="bottom", shape="straight", waterlogged="false")
                self.b(xx, y - 1, z, "carcava")
                for dy in range(1, 4):
                    self.b(xx, y + dy, z, "minecraft:air")
        # el pretil alrededor del hueco de arriba (en la nave lateral) y una antorcha
        for xx in range(-12, -8):
            self.b(xx, 0, dz - 1, "carcava_muro", east="low" if xx < -9 else "none", west="low" if xx > -12 else "none",
                   north="none", south="none", up="true", waterlogged="false")
        self.b(-13, y0 + 3, dz, "antorcha_pared", facing="east")

    # ------------------------------------------------------------------------------------------- la escalinata
    def campanario(self):
        """La escalera de caracol (respuesta 25: "de caracol al campanario y a los tejados") en el rincon del sureste del
        crucero: un machon redondo en medio y los peldanos de losas de piedra labrada alrededor (ocho por vuelta, de medio
        bloque: cuatro de alto por vuelta), sin barandilla, por dentro de la linterna hasta el suelo del campanario y hasta una
        azotea nueva en lo alto de la torre (dentro de la cornisa y el parapeto de antes). En el campanario, dos campanas de
        bronce colgadas de un yugo de vigas; y una puerta al caballete del tejado de la nave y otra al del coro."""
        cx, cz = 4, 68
        arriba = H_TORRE + 1               # se pisa la azotea a esta altura
        # la azotea (con el agujero de la escalera)
        self.lleno(-6, H_TORRE, CRUCERO[0], 6, H_TORRE, CRUCERO[1], "carcava")
        # lo de la escalera: vacio de abajo arriba
        for dx in range(cx - 2, cx + 3):
            for dz in range(cz - 2, cz + 3):
                if (dx, dz) != (cx, cz):
                    self.aire(dx, 0, dz, dx, arriba + 2, dz)
        # el machon: una columna redonda (una pieza que se repite)
        fuste = self.corte("machon", lambda: machon())
        for dy in range(0, arriba + 1):
            self.libre(cx, dy, cz, fuste)
        # los peldanos: ocho sectores por vuelta, cada uno medio bloque mas alto
        celdas = {}
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if dx == 0 and dz == 0:
                    continue
                ang = (math.degrees(math.atan2(dz, dx)) + 22.5) % 360.0
                celdas.setdefault(int(ang // 45), []).append((dx, dz))
        k = 0
        while True:
            k += 1
            hs = k * 0.5
            if hs > arriba:
                break
            for (dx, dz) in celdas[(k - 1) % 8]:
                if hs == int(hs):
                    self.b(cx + dx, int(hs) - 1, cz + dz, "carcava_lisa_losa", type="top")
                else:
                    self.b(cx + dx, int(hs), cz + dz, "carcava_lisa_losa", type="bottom")
        # las campanas y su yugo
        for dx in range(-6, 7):
            self.b(dx, H_TORRE - 2, 62, "viga_negra", axis="x")
        cmp_ = self.corte("campana", lambda: campana_talla())
        for x0 in (-4, 2):
            self.libre(x0, H_TORRE - 7, 61, cmp_)
        # las puertas a los caballetes (norte: la nave; sur: el coro)
        for dz in (CRUCERO[0] - 2, CRUCERO[0] - 1, CRUCERO[1] + 1, CRUCERO[1] + 2):
            self.aire(0, H_TORRE - 13, dz, 0, H_TORRE - 12, dz)

    def escalinata(self):
        """La terraza de delante de la fachada y la escalinata recta de 3 de ancho que baja de la loma a la explanada: cinco
        tramos de cinco escalones con cuatro descansillos de 3, pretiles bajos y estatuas en pedestales a los lados de cada
        descansillo y al pie y arriba."""
        # la terraza (atrio): enlosado con un pretil bajo alrededor (abierto a la escalinata)
        self.lleno(-14, -9, -9, 14, -2, -1, "carcava")
        self.lleno(-14, -1, -9, 14, -1, -1, "enlosado")
        muro = dict(east="low", west="low", north="none", south="none", up="true", waterlogged="false")
        for dx in range(-14, 15):
            if abs(dx) > 1:
                self.m.bloque(X(dx), Y(0), Z(-9), "carcava_muro", **dict(muro, east="low" if dx < 14 else "none",
                                                                         west="low" if dx > -14 else "none"))
        for dz in range(-8, -1):
            for s_ in (-14, 14):
                self.m.bloque(X(s_), Y(0), Z(dz), "carcava_muro", north="low", south="low", east="none", west="none",
                              up="true", waterlogged="false")
        figuras = [self.corte("estatua_orante", lambda: estatua("orante")),
                   self.corte("estatua_doliente", lambda: estatua("doliente"))]
        k = 0
        # parte 10f: algunas estatuas caidas (las quita `ruinas` despues y las tumba al lado de su pedestal, hacia fuera de la
        # escalera; aqui se ponen todas igual que antes, para que las piezas de la familia no cambien de numero)
        self.estatuas = []

        def estatua_en(dx, dy, dz, mira):
            nonlocal k
            # el pedestal (desde el suelo de la loma), su cornisa y la estatua (de tres de alto, tallada)
            x, z = X(dx), Z(dz)
            suelo = self.alto_loma.get((x, z), F + dy - 1)
            for yy in range(min(suelo, F + dy - 1), F + dy):
                self.m.bloque(x, yy, z, "carcava_lisa")
            self.m.bloque(x, F + dy, z, "carcava_cornisa", facing=mira)
            self.libre(dx, dy + 1, dz, figuras[k % 2], mira)
            self.estatuas.append((x, F + dy + 1, z, 1 if dx > 0 else -1, k % 2, k))
            k += 1
        # arriba, a los lados de la entrada de la escalinata
        estatua_en(-3, 1, -10, "north")
        estatua_en(3, 1, -10, "north")
        for dz, y in sorted(self._esc.items(), reverse=True):
            escalon = self._esc.get(dz + 1, 0) != y
            for dx in (-1, 0, 1):
                if escalon:
                    self.m.bloque(X(dx), Y(y), Z(dz), "carcava_escalera", facing="south", half="bottom", shape="straight",
                                  waterlogged="false")
                else:
                    self.m.bloque(X(dx), Y(y - 1), Z(dz), "enlosado")
                    self.m.bloque(X(dx), Y(y), Z(dz), "minecraft:air")
                for yy in range(y - 1 if escalon else y - 2, y - 14, -1):
                    if self.o.que(X(dx), Y(yy), Z(dz)) in ("#nada", "minecraft:air") or yy >= y - 3:
                        self.m.bloque(X(dx), Y(yy), Z(dz), "carcava")
                for yy in range(y + 1, y + 4):
                    self.m.bloque(X(dx), Y(yy), Z(dz), "minecraft:air")
            # los pretiles: un muro de un bloque por encima del escalon
            for s_ in (-1, 1):
                x = X(2 * s_)
                for yy in range(y - 12, y + 1):
                    self.m.bloque(x, Y(yy), Z(dz), "carcava")
                self.m.bloque(x, Y(y + 1), Z(dz), "carcava_losa", type="bottom", waterlogged="false")
        # las estatuas de los descansillos (en medio de cada uno) y al pie
        llanos = {}
        for dz, y in self._esc.items():
            if self._esc.get(dz + 1) == y or self._esc.get(dz - 1) == y:
                llanos.setdefault(y, []).append(dz)
        for y, zs in llanos.items():
            if len(zs) < 3:
                continue
            dz = sorted(zs)[len(zs) // 2]
            estatua_en(-3, y + 1, dz, "east")
            estatua_en(3, y + 1, dz, "west")
        ypie, zpie = self.pie
        estatua_en(-3, ypie + 1, zpie + 1, "north")
        estatua_en(3, ypie + 1, zpie + 1, "north")
        # el rellano del pie
        self.lleno(-4, ypie - 1, zpie - 4, 4, ypie - 1, zpie, "enlosado")
        self.lleno(-4, ypie - 8, zpie - 4, 4, ypie - 2, zpie, "carcava")
        self.aire(-4, ypie, zpie - 4, 4, ypie + 3, zpie)


# ---------------------------------------------------------------------------------------------------- piezas propias
def machon():
    """El machon de la escalera de caracol: una columna redonda de piedra labrada (una celda; se repite)."""
    L = T.Lienzo(1, 1, 1, fondo=T.GUARDA)
    X_, Y_, Z_ = L.rejilla()
    d = np.hypot(X_ - 8, Z_ - 8)
    L.v[:] = 0
    L.v[d < 6.5] = E.LISA
    return L


def campana_talla():
    """Una campana grande de bronce (3 x 5 x 3 celdas): el perfil de una campana de verdad —el labio que se abre con el
    medio bocel, la cintura, el hombro redondo— hueca por dentro, con dos baquetones, la corona con su asa y el badajo de
    hierro colgando dentro."""
    L = T.Lienzo(3, 5, 3, fondo=T.GUARDA)
    X_, Y_, Z_ = L.rejilla()
    v = L.v
    v[:] = 0
    cx = cz = 24.0
    rr = np.hypot(X_ - cx, Z_ - cz)
    y0, alto = 6.0, 58.0
    t = (Y_ - y0) / alto
    tt = np.clip(t, 0, 1)
    r_ext = 11.5 + 11.0 * (1 - tt) ** 2.6 + 1.6 * np.exp(-((tt - 0.035) / 0.03) ** 2)
    hombro = np.clip((tt - 0.84) / 0.16, 0, 1)
    r_ext = r_ext * np.sqrt(np.maximum(0.0, 1 - hombro ** 2))
    grueso = 2.4 + 3.2 * (1 - tt) ** 4
    r_int = r_ext - grueso
    cuerpo = (t >= 0) & (t <= 1) & (rr < r_ext) & ((rr >= r_int) | (tt > 0.9))
    bandas = (t >= 0) & ((np.abs(tt - 0.16) < 0.012) | (np.abs(tt - 0.74) < 0.012)) & (rr < r_ext + 0.9) & (rr >= r_int)
    v[cuerpo | bandas] = E.BRONCE
    # el badajo: la varilla y la bola
    var = (rr < 1.3) & (tt > 0.14) & (tt <= 0.92) & (t <= 1)
    bola = np.hypot(rr, Y_ - (y0 + alto * 0.13)) < 3.6
    v[var | bola] = E.HIERRO
    # la corona: un asa en arco encima del hombro
    asa = (np.abs(Z_ - cz) < 2.2) & (np.abs(np.hypot(X_ - cx, Y_ - (y0 + alto)) - 5.5) < 1.8) & (Y_ >= y0 + alto - 1)
    v[asa] = E.HIERRO
    return L


def torrecilla(ancho, alto, bandas=()):
    """Una torrecilla (o contrafuerte de esquina) de `ancho` bloques: ochavada (los cantos cortados a 45 grados, las caras
    rectas en el borde de las celdas: asi las del medio son bloques enteros), con un bocel en cada canto, impostas cada 8
    bloques (y en `bandas`, redondeadas a la de 8 mas cercana) y un arquillo ciego alto en cada cara por cada 8 bloques. Todo
    se repite cada 8 filas: pocas piezas distintas."""
    L = T.Lienzo(ancho, alto, ancho, fondo=T.GUARDA)
    Xg, Yg, Zg = L.rejilla()
    n = ancho * T.R
    c = n / 2
    ax, az = np.abs(Xg - c), np.abs(Zg - c)
    ocho = (ax < c) & (az < c) & (ax + az < c * 1.42)
    L.v[ocho] = E.SILLAR
    # el bocel de cada chaflan: un cilindro en medio de la cara de 45 grados
    for sx_ in (-1, 1):
        for sz_ in (-1, 1):
            px = c + sx_ * c * 0.71 * 0.98
            pz = c + sz_ * c * 0.71 * 0.98
            L.v[((Xg - px) ** 2 + (Zg - pz) ** 2 <= 2.4 ** 2) & ocho] = E.LISA
    fila = (Yg // T.R).astype(int)
    en_fila = Yg - fila * T.R
    # arquillos ciegos en las caras rectas (las celdas del medio): de 9 de ancho, hondos 2, de la fila 8k+1 a la 8k+6
    p8 = fila % 8
    lat_x, lat_z = Xg - c, Zg - c
    for lat, fondo in ((lat_x, az), (lat_z, ax)):
        u = lat + 4.5
        vv = (p8 - 1) * T.R + en_fila
        alto_a = 5.6 * T.R
        hueco = T.arco_apuntado(u, vv, 0, 9, alto_a - T.alto_arco(9)) & (vv >= 0) & (p8 >= 1) & (p8 <= 6)
        L.v[hueco & (fondo > c - 2.0) & ocho] = 0
    # impostas: cada 8 filas (en la fila 8k), una banda de piedra labrada con una garganta encima y debajo
    banda = (p8 == 0) & (fila > 0)
    L.v[banda & (en_fila >= 5) & (en_fila < 11) & ocho] = E.LISA
    garg = banda & ((en_fila == 4) | (en_fila == 11)) & (np.maximum(ax, az) > c - 1) & ocho
    L.v[garg] = 0
    # el zocalo: la primera fila de piedra labrada
    L.v[(fila == 0) & ocho] = E.LISA
    return L


def estatua(tipo="orante"):
    """Una estatua de piedra (tres bloques de alto) tallada voxel a voxel, mirando al norte: una figura con habito y
    capucha, los pliegues del habito, los hombros, las manos juntas (orante) o cruzadas y la cabeza baja (doliente)."""
    L = T.Lienzo(1, 3, 1, fondo=0)
    Xg, Yg, Zg = L.rejilla()
    c = 8.0
    x, y, z = Xg - c, Yg, Zg - c
    ang = np.arctan2(x, z)
    pliegues = 0.55 * np.sin(ang * 9 + y * 0.05) + 0.25 * np.sin(ang * 17)
    # el habito: de abajo (ancho) a la cintura
    t = np.clip(y / 26.0, 0, 1)
    rx = 6.3 - 1.4 * t + pliegues * (1 - t * 0.6)
    rz = 5.2 - 1.2 * t + pliegues * 0.6 * (1 - t * 0.6)
    habito = (y < 26) & ((x / rx) ** 2 + (z / rz) ** 2 <= 1)
    # el pecho y los hombros
    t2 = np.clip((y - 26) / 10.0, 0, 1)
    rx2 = 4.9 + 1.3 * np.sin(t2 * math.pi * 0.85)
    rz2 = 4.0 + 0.3 * t2
    torso = (y >= 26) & (y < 37) & ((x / rx2) ** 2 + (z / rz2) ** 2 <= 1)
    v = habito | torso
    baja = 2.0 if tipo == "doliente" else 0.0
    # la cabeza con su capucha
    hy, hz = 41.0 - baja * 0.5, -0.3 - baja * 0.5
    cabeza = (x ** 2 + ((y - hy) / 1.15) ** 2 + (z - hz) ** 2) <= 3.0 ** 2
    capucha = ((x ** 2 + ((y - hy - 0.5) / 1.1) ** 2 + (z - hz + 0.4) ** 2) <= 3.9 ** 2) & ~(
        (z - hz < -1.6) & (np.abs(x) < 2.6) & (y - hy < 2.4) & (y - hy > -3.2))
    cuello = (y >= 36) & (y < 39) & (x ** 2 + z ** 2 <= 2.5 ** 2)
    v |= cabeza | capucha | cuello
    # las manos y los brazos (las mangas): juntas delante del pecho o cruzadas
    if tipo == "orante":
        manos = (np.abs(x) < 1.6) & (y >= 30) & (y < 36.5) & (z < -3.0) & (z > -6.0)
        mangas = (((x - 2.2) ** 2 + ((y - 30) / 1.6) ** 2 + (z + 2.8) ** 2 <= 2.4 ** 2) |
                  ((x + 2.2) ** 2 + ((y - 30) / 1.6) ** 2 + (z + 2.8) ** 2 <= 2.4 ** 2))
    else:
        manos = (np.abs(x) < 3.2) & (y >= 27) & (y < 30) & (z < -3.0) & (z > -5.2)
        mangas = (((x - 3.4) ** 2 + ((y - 29) / 1.8) ** 2 + (z + 2.4) ** 2 <= 2.5 ** 2) |
                  ((x + 3.4) ** 2 + ((y - 29) / 1.8) ** 2 + (z + 2.4) ** 2 <= 2.5 ** 2))
    v |= manos | mangas
    L.v[v] = E.ESTATUA
    # la cara (un poco mas hundida: la sombra de la capucha) y el musgo de los hombros y la capucha
    E.musgo_encima(L, prob=0.35, semilla=11 if tipo == "orante" else 12, de=(E.ESTATUA,))
    return L


def estatua_aguadora():
    """La estatua de la fuente de la explanada (30-11-2026: "una estatua que echa agua al pilon"): una figura con habito y
    capucha como las de la escalinata, sobre un plinto redondo, que sostiene con los dos brazos un cantaro de bronce
    inclinado delante del pecho; del cuello del cantaro cae el chorro (tallado con la textura del agua que corre: la ranura
    CHORRO) hasta el pilon. Lienzo de 1 x 4 x 2 mirando al norte: la celda de atras (k = 1) es la de la figura y la de
    delante (k = 0) la del cantaro y el chorro; la fila de abajo, la del plinto (sobre el pedestal, en medio del pilon)."""
    L = T.Lienzo(1, 4, 2, fondo=0)
    Xg, Yg, Zg = L.rejilla()
    v = L.v
    cx, cz, y0 = 8.0, 24.0, 11.0
    x, y, z = Xg - cx, Yg - y0, Zg - cz
    # el plinto: redondo, con una moldura
    r_pl = np.where(Yg < 3, 6.8, np.where(Yg < 9, 6.0, 6.6))
    plinto = (Yg < y0) & (x ** 2 + z ** 2 <= r_pl ** 2)
    v[plinto] = E.LISA
    ang = np.arctan2(x, z)
    pliegues = 0.55 * np.sin(ang * 9 + y * 0.05) + 0.25 * np.sin(ang * 17)
    t = np.clip(y / 26.0, 0, 1)
    rx = 6.0 - 1.3 * t + pliegues * (1 - t * 0.6)
    rz = 5.0 - 1.1 * t + pliegues * 0.6 * (1 - t * 0.6)
    habito = (y >= 0) & (y < 26) & ((x / rx) ** 2 + (z / rz) ** 2 <= 1)
    t2 = np.clip((y - 26) / 10.0, 0, 1)
    rx2 = 4.8 + 1.3 * np.sin(t2 * math.pi * 0.85)
    rz2 = 3.9 + 0.3 * t2
    torso = (y >= 26) & (y < 37) & ((x / rx2) ** 2 + (z / rz2) ** 2 <= 1)
    hy, hz = 40.5, -0.8
    cabeza = (x ** 2 + ((y - hy) / 1.15) ** 2 + (z - hz) ** 2) <= 3.0 ** 2
    capucha = ((x ** 2 + ((y - hy - 0.5) / 1.1) ** 2 + (z - hz + 0.4) ** 2) <= 3.9 ** 2) & ~(
        (z - hz < -1.6) & (np.abs(x) < 2.6) & (y - hy < 2.4) & (y - hy > -3.2))
    cuello = (y >= 36) & (y < 39) & (x ** 2 + z ** 2 <= 2.5 ** 2)
    figura = habito | torso | cabeza | capucha | cuello
    # el cantaro: un huevo inclinado hacia delante y abajo (el cuello apunta al pilon), delante del pecho
    bx, by, bz = 0.0, 29.0, -8.5            # el centro del cuerpo del cantaro (respecto de la figura)
    a = math.radians(52)                    # lo inclinado: el eje va hacia delante (-z) y abajo
    ex, ey = -math.cos(a), -math.sin(a)     # el eje en el plano z-y: (dz, dy)
    pz_, py_ = z - bz, y - by
    largo = pz_ * ex + py_ * ey             # a lo largo del eje (+ hacia el cuello)
    lado = np.sqrt(x ** 2 + (pz_ * (-ey) + py_ * ex) ** 2)
    cuerpo = (largo / 5.2) ** 2 + (lado / 3.6) ** 2 <= 1
    gollete = (largo >= 3.5) & (largo < 8.0) & (lado <= 1.5 + 0.35 * np.clip(largo - 6.8, 0, 2))
    asa = (np.abs(x) - 3.4) ** 2 + (largo + 0.5) ** 2 <= 1.3 ** 2
    cantaro = cuerpo | gollete | (asa & (lado < 4.8))
    # los brazos (las mangas) de los hombros al cantaro
    brazos = np.zeros_like(cantaro)
    for s_ in (-1, 1):
        for k in range(12):
            f = k / 11.0
            px, py, pz = s_ * (4.6 - 1.4 * f), 34.0 - 4.5 * f, -1.0 - 6.0 * f
            brazos |= ((x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2) <= (2.1 - 0.4 * f) ** 2
    v[figura | brazos] = E.ESTATUA
    v[cantaro] = E.BRONCE
    # la boca del cantaro y el chorro: de la boca hasta abajo del todo (cae al agua del pilon, en la celda de debajo)
    boca_z = bz + 8.0 * ex + cz
    boca_y = by + 8.0 * ey + y0
    ch = (np.abs(Xg - cx) < 1.3) & (np.abs(Zg - boca_z) < 1.3 + np.clip((boca_y - Yg) / 30.0, 0, 0.6)) & (Yg < boca_y)
    v[ch & (v == 0)] = E.CHORRO
    # el musgo de lo que mira hacia arriba (la figura y el plinto), poco
    E.musgo_encima(L, prob=0.25, semilla=13, de=(E.ESTATUA, E.LISA))
    return L


def corona(ancho=3):
    """La corona de una torrecilla (sin aguja: respuesta 20): un parapeto ochavado calado, un pinaculo corto en medio y
    cuatro pinaculillos en los cantos."""
    L = T.Lienzo(ancho, 4, ancho, fondo=T.GUARDA)
    Xg, Yg, Zg = L.rejilla()
    n = ancho * T.R
    c = n / 2
    ax, az = np.abs(Xg - c), np.abs(Zg - c)
    s = c - 0.5
    ocho = (ax < s) & (az < s) & (ax + az < s * 1.45)
    # la cornisa que sale un poco y el parapeto calado (arquillos)
    corn = (ax < c) & (az < c) & (ax + az < c * 1.5) & (Yg < 4)
    L.v[corn] = E.LISA
    par = ocho & ~((ax < s - 3) & (az < s - 3) & (ax + az < (s - 3) * 1.45)) & (Yg >= 4) & (Yg < 14)
    # arquillos calados en el parapeto: huecos de 4 de ancho cada 8
    lat = np.where(ax > az, Zg, Xg)
    hueco = (np.abs((lat % 8) - 4) < 2) & (Yg >= 5) & (Yg < 11)
    L.v[par & ~hueco] = E.LISA
    L.v[ocho & (Yg >= 14) & (Yg < 16) & ~((ax < s - 3) & (az < s - 3) & (ax + az < (s - 3) * 1.45))] = E.LISA
    # el pinaculo de en medio (de 12 voxeles de lado), corto
    p = E.pinaculo(1, fuste=0.9, aguja=1.6, remate=0.6)
    h = p.v.shape[1]
    o = int(c - 8)
    sub = L.v[o:o + 16, 4:4 + h, o:o + 16]
    m = p.v[:, :sub.shape[1], :] != 0
    sub[m[:sub.shape[0], :, :sub.shape[2]]] = p.v[:sub.shape[0], :sub.shape[1], :sub.shape[2]][m[:sub.shape[0], :, :sub.shape[2]]]
    # los pinaculillos de los cantos: piramides de 6 de lado sobre el parapeto
    for sx_ in (-1, 1):
        for sz_ in (-1, 1):
            px, pz = c + sx_ * (s - 6), c + sz_ * (s - 6)
            lado = 3.2 * np.clip(1 - (Yg - 16) / 22, 0, 1)
            m = (np.abs(Xg - px) < lado) & (np.abs(Zg - pz) < lado) & (Yg >= 16) & (Yg < 38)
            L.v[m] = E.LISA
            L.v[((Xg - px) ** 2 + (Yg - 39) ** 2 + (Zg - pz) ** 2) <= 1.8 ** 2] = E.LISA
    return L


def portada(ancho, alto, grosor=2):
    """Una portada: el hueco apuntado hasta el suelo (sin traceria) con arquivoltas hondas (varias roscas que bajan hacia
    dentro, con boceles), el guardapolvo y un gablete encima con cardinas y su florón."""
    def perfil(zz, g):
        # roscas: cada 6 voxeles de hondo, 5 voxeles mas estrecho, con un bocel
        orden = min(int(zz // 6), 5)
        base = 26 - orden * 5
        f = zz - orden * 6
        bocel = math.sqrt(max(0.0, 4 - (f - 3) ** 2))
        return max(0.0, base - bocel) if zz < 36 else 0.0
    L = E.ventana(ancho, alto, grosor=grosor, luces=1, alfeizar=0, frente=1, perfil=perfil)
    # mas alto para que quepa el gablete encima
    W, H, D = (s // T.R for s in L.v.shape)
    extra = int(math.ceil((ancho + 2) * 0.9)) + 2
    nuevo = np.full((W * T.R, (H + extra) * T.R, D * T.R), T.GUARDA, np.uint8)
    nuevo[:, :H * T.R, :] = L.v
    L.v = nuevo
    L.H = H + extra
    # el gablete, en la celda de delante: de lado a lado del lienzo, con la base a la altura del arranque del arco; lo que cae
    # delante de las arquivoltas se quita (el arco queda dentro del triangulo)
    a, b = T.R, (ancho + 1) * T.R
    w = b - a
    arr = (alto + 1) * T.R - T.alto_arco(w, w)
    U, V = T.plano(W * T.R, L.v.shape[1])
    hueco = T.arco_apuntado(U, V, a, b, arr, w) & (V >= T.R)
    fuera = T.sdf(hueco) < 30
    y0 = int(arr)
    alto_g = int((W * T.R / 2) * 1.8)
    m = gablete(W * T.R, alto_g)
    sub = L.v[:, y0:y0 + m.shape[1], T.R - 8:T.R]
    mm = m[:, :sub.shape[1], :8] & ~fuera[:, y0:y0 + m.shape[1], None][:, :sub.shape[1], :]
    sub[mm & ((sub == T.GUARDA) | (sub == E.SILLAR))] = E.LISA
    return L


def arbotante(largo=8, alto=9):
    """Un arbotante: el medio arco que va del muro del claristorio (el frente, k = 0, contra el muro) al pilar del
    contrafuerte (detras, k = largo), por encima del tejado de la nave lateral: el lomo en cuesta (alto contra el muro, mas
    bajo en el pilar) con su albardilla, y por debajo un cuarto de circulo con el centro abajo contra el muro (alto junto al
    muro, cayendo en vertical junto al pilar). De un bloque de grueso, en medio de un lienzo de 2 de ancho."""
    W, H, D = 2, alto, largo
    L = T.Lienzo(W, H, D, fondo=T.GUARDA)
    Xg, Yg, Zg = L.rejilla()
    R_ = T.R
    top = (alto - 0.5) * R_ - Zg * (3.6 * R_ / (D * R_))
    r = (alto - 1.9) * R_
    intr = np.sqrt(np.maximum(0.0, r * r - Zg ** 2))
    medio = np.abs(Xg - W * R_ / 2)
    cuerpo = (Yg < top) & (Yg > intr) & (medio < 7)
    L.v[cuerpo] = E.LISA
    # la albardilla: un poco mas ancha, encima del lomo
    alb = (Yg >= top) & (Yg < top + 3) & (medio < 8.5)
    L.v[alb] = E.LISA
    # el resalte del intrados (una moldura por debajo, algo mas estrecha)
    mold = (Yg <= intr) & (Yg > intr - 2.5) & (medio < 4.5) & (Zg < r - 2)
    L.v[mold] = E.LISA
    E.musgo_encima(L, prob=0.45, semilla=21)
    return L


def solo_talla(L):
    """El lienzo sin su muro de alrededor (lo de sillar pasa a "no tocar"): solo lo tallado (los huecos y la piedra labrada)."""
    L.v[L.v == E.SILLAR] = T.GUARDA
    return L


def hornacina():
    """El arquillo de una hornacina (la celda de encima del hueco): un arco apuntado de todo el ancho de la celda que arranca
    abajo, con su rosca de piedra labrada."""
    L = T.Lienzo(1, 1, 1, fondo=E.SILLAR)
    U, V = T.plano(T.R, T.R)
    hueco = T.arco_apuntado(U, V, 0, 16, 0, 16)
    rosca = T.arco_apuntado(U, V, -2, 18, 0, 20) & ~hueco
    for z in range(T.R):
        L.v[:, :, z][hueco] = 0
        if z < 6:
            L.v[:, :, z][rosca] = E.LISA
    return L


def gablete(ancho_vox, alto_vox, salida=4):
    """Un gablete (el triangulo sobre una portada, en el plano del muro): de 2:1, con su albardilla, cardinas en los bordes, el
    remate de arriba y un trebol ciego dentro. Devuelve una mascara 3D para un lienzo de ancho_vox x (alto_vox + 24) x
    (salida + 4), con la cara de atras en z = salida + 4."""
    W, H, D = ancho_vox, alto_vox + 24, salida + 4
    Xg = np.arange(W)[:, None, None] + 0.5
    Yg = np.arange(H)[None, :, None] + 0.5
    Zg = np.arange(D)[None, None, :] + 0.5
    c = W / 2
    sup = (c - np.abs(Xg - c)) * (alto_vox / c)
    tri = (Yg < sup) & (Zg >= 4) & (Zg < D)
    borde = (Yg < sup + 3) & (Yg >= sup - 3) & (Zg >= 2)
    m = tri | borde
    # el trebol ciego dentro (hundido 2)
    tv = T.lobulado(Xg[:, :, 0], Yg[:, :, 0], c, alto_vox * 0.42, alto_vox * 0.22, 3, alto_vox * 0.11, giro=0)
    m &= ~(tv[:, :, None] & (Zg < 6))
    # cardinas a lo largo de los bordes y el remate
    for t in np.arange(0.14, 0.95, 0.16):
        for lado in (-1, 1):
            px = c + lado * (c * (1 - t))
            py = alto_vox * t + 3.5
            m |= ((Xg - px) ** 2 + (Yg - py) ** 2 + ((Zg - 3) / 1.3) ** 2) <= 2.2 ** 2
    m |= ((Xg - c) ** 2 + (Yg - alto_vox - 6) ** 2 + (Zg - 4) ** 2) <= 3.0 ** 2
    m |= (np.abs(Xg - c) < 1.4) & (Yg >= alto_vox) & (Yg < alto_vox + 12) & (Zg >= 3) & (Zg < 6)
    m |= (((np.abs(Xg - c) < 4.5) & (np.abs(Yg - alto_vox - 7) < 1.3)) & (Zg >= 3) & (Zg < 6))
    return m


def main():
    args = sys.argv[1:]
    import time
    t = time.time()
    c = Catedral()
    T.colocar.familias = {"talla_carcava": c.fam}
    o = c.hacer()
    print("bloques:", o.cuantos(), "estados:", len(o.paleta), "piezas:", len(c.fam.piezas), "%.1f s" % (time.time() - t))
    import puente as PU
    pu = PU.Puente(c)
    po = pu.hacer()
    if RUINAS:
        # (despues de las dos obras: las piezas nuevas van al final de la familia y las de antes no cambian de numero; si
        # cambiaran, los bloques tallados de los mundos ya hechos se verian con otra pieza)
        c.ruinas()
        pu.ruinas()
    # (parte 12b) lo que las ruinas han dejado sin nada debajo se cae: nada flotando
    import flotantes as Fl
    Fl.asentar(o, Fl.cimas_rejilla(c.h, ISLA_X0, ISLA_Z0, o, fuera=50))
    Fl.asentar(po, Fl.cimas_rejilla(pu.h, PU.FONDO_X0, PU.FONDO_Z0, po, fuera=50), apoyos=[o])
    print("puente: bloques:", po.cuantos(), "estados:", len(po.paleta), "piezas:", len(c.fam.piezas),
          "%.1f s" % (time.time() - t))
    if "--vistas" in args:
        from vista import Vista
        d = args[args.index("--vistas") + 1]
        os.makedirs(d, exist_ok=True)
        v = Vista(o, {"talla_carcava": c.fam})
        solo = args[args.index("--solo") + 1].split(",") if "--solo" in args else None
        q = []
        DEL_PUENTE = {"8", "9", "10", "11", "12", "19", "20"}
        if not solo or any(n not in DEL_PUENTE for n in solo):
            caja = (X(-180), F - 60, Z(-200), X(180), F + 80, Z(CABECERA[1] + 100))
            q += v.quads(caja)
        if not solo or any(n in DEL_PUENTE for n in solo):
            q += Vista(po, {"talla_carcava": c.fam}).quads()
            if "--terreno" in args:
                q += Vista(PU.terreno_vista(pu), {}).quads()
        print("caras:", len(q), "%.1f s" % (time.time() - t))
        vistas = {
            "1_frente": ((X(-40), Y(10), Z(-95)), (X(0), Y(28), Z(20))),
            "2_lado": ((X(85), Y(25), Z(40)), (X(0), Y(25), Z(48))),
            "3_tres_cuartos": ((X(-70), Y(6), Z(-55)), (X(0), Y(30), Z(30))),
            "4_escalinata": ((X(-5), Y(-26), Z(-88)), (X(0), Y(6), Z(0))),
            "5_detras": ((X(60), Y(40), Z(150)), (X(0), Y(20), Z(60))),
            "6_isla": ((X(-60), Y(70), Z(-260)), (X(0), Y(-10), Z(40))),
            "7_puerta": ((X(-25), Y(-35), Z(-150)), (X(0), Y(-30), Z(-115))),
            "8_puente": ((-8150, 90, 7830), (-8250, 100, 7960)),
            "9_puente_lejos": ((-8050, 120, 7700), (-8250, 110, 7950)),
            "10_torre": ((-8251, 129.6, 7890), (-8250, 133, 7920)),
            "11_puerta_prados": ((-8215, 132, 7600), (-8250, 125, 7680)),
            "12_arcos": ((-8262, 66, 7850), (-8250, 90, 7880)),
            "13_caracol": ((X(-3), Y(1.6), Z(61)), (X(4), Y(16), Z(68))),
            "14_campanas": ((X(-4.5), Y(48.6), Z(69.5)), (X(0), Y(54), Z(62))),
            "15_azotea": ((X(-5), Y(63), Z(70)), (X(0), Y(55), Z(20))),
            "16_senda": ((-8045, 76, 8212), (-8092, 98, 8258)),
            "17_explanada": ((X(-14), Y(-26), Z(-96)), (X(0), Y(-30), Z(-80))),
            # 30-11-2026: la fuente nueva, el tablero con un brasero y una hornacina y la escalera de los Prados de lado
            "18_fuente": ((c.fuente_pos[0] - 6, c.fuente_pos[1] + 4.0, c.fuente_pos[2] - 7),
                          (c.fuente_pos[0], c.fuente_pos[1] + 2.0, c.fuente_pos[2])),
            "19_tablero": ((-8249, 129.6, 7978), (-8251.5, 129.6, 7993)),
            "20_escalera": ((-8226, 114, 7642), (-8250, 115, 7656)),
        }
        for nombre, (cam, mira) in vistas.items():
            if solo and nombre.split("_")[0] not in solo:
                continue
            v.dibujar(os.path.join(d, nombre + ".png"), cam=cam, mira=mira, quads=q, fov=60, ancho=1280, alto=720,
                      sol=(-0.45, 0.62, -0.62), niebla=420)
            print(nombre, "%.1f s" % (time.time() - t))
    if "--guardar" in args:
        print(o.guardar())
        print(po.guardar())
        print(c.fam.guardar())


if __name__ == "__main__":
    main()
