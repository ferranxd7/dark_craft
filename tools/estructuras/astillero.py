"""El astillero de la Ciudad Portuaria (parte 10x; respuestas 25 y 26 del formulario de 50: "el puerto ... el astillero" y
"con un nivel de detalle extremo, que cuadre todo bien"): en la tira llana de al pie de los acantilados del norte
(`mapa/Puerto`, el tramo del astillero), de la ciudad hacia el noroeste. Una obra (`obra.py`) encima del terreno, que se
lee de `astillero_terreno.npz` (de `ProbarTerreno puerto ... 10500 11300 -5200 -4400` y `Terreno(...).guardar()`):

- **las atarazanas**: cinco naves de piedra en bateria escalonada (cada una 20 mas al este que la de su norte, siguiendo la
  costa), de 80 de largo y 17 de ancho por dentro, con contrafuertes, ventanas, la cornisa y el tejado a dos aguas de pizarra
  azul con el entablado por dentro y las cerchas; la portada del mar (el arco grande por donde sale el barco, el oculo y el
  escudo) y la de tierra (con su puerta); dentro, un barco en cada una, en un punto de la obra: la quilla puesta, las
  cuadernas, el forro a medias, el casco forrado con las cubiertas y el galeon acabado, a falta de arbolar; con los
  picaderos, los puntales, los andamios, las anguilas, la madera, los bancos y los faroles;
- **las gradas**: de cada nave, una rampa de piedra con sus anguilas de madera que baja al agua, en una darsena de muelles
  rectos (la costa en dientes de sierra: cada nave llega al agua);
- **las gruas de rueda** de los muelles de las darsenas;
- y alrededor, el patio del astillero (tierra, grava y serrin) con el paseo de adoquines del puerto por la orilla.

    python3 tools/estructuras/astillero.py [--vistas carpeta [--solo 1,2]] [--guardar]

Escribe `src/main/resources/darkcraft/estructuras/puerto_astillero.bin` (lo pone el generador: `mapa/Estructuras`).
"""
import math
import os
import random
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from obra import Obra  # noqa: E402
from puerto import Terreno, P_TIRA, P_MAR, POZA  # noqa: E402
import barcos  # noqa: E402

TERRENO = os.path.join(AQUI, "astillero_terreno.npz")

# la caja de la obra
X0, Z0, SX, SZ = 10540, -5080, 680, 620
Y0, SY = 40, 72
MAR = 64            # el agua llega hasta 63
SUELO = 66          # el bloque de arriba de la tira (se anda a 67)
# las naves: la primera banda empieza en ZA; cada banda, PASO de ancho (7 de calle al norte y la nave de 19)
ZA, PASO, NAVES = -4930, 26, 5
LARGO, ALTO = 80, 15          # el largo de dentro de las naves y el alto de los muros (de 67 a 81)
CALLE = 7
# lo que se construye en cada nave: (el barco, la etapa: 0 la quilla, 1 las cuadernas, 2 el forro a medias, 3 forrado, 4 acabado)
ETAPAS = (("galeon", 0), ("carabela", 1), ("galeon", 2), ("carabela", 3), ("galeon", 4))
PIEDRA, MUSGO, LISA = "sillar_puerto", "sillar_puerto_musgoso", "sillar_puerto_liso"
OPUESTO = {"east": "west", "west": "east", "north": "south", "south": "north"}
DIRS = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}


def fx(z):
    """La x del frente (la costa del diseno) en la z: recto en todo el tramo."""
    return 1.0998 * z + 16138.0


class Banda:
    """Una banda de la bateria: la calle (z de za a za + 6), la nave (muros en zn y zs, dentro de zn + 1 a zs - 1) y hasta
    donde llega la tierra (xe: el muro del mar de la nave, en el borde del muelle)."""

    def __init__(self, k, za, xe):
        self.k = k
        self.za = za
        self.zn = za + CALLE
        self.zs = za + PASO - 1
        self.zc = (self.zn + self.zs) // 2
        self.xe = xe
        self.xw = xe - LARGO - 1


class Astillero:
    def __init__(self, t, semilla=4040):
        self.t = t
        self.o = Obra("puerto_astillero", X0, Y0, Z0, SX, SY, SZ)
        self.rng = random.Random(semilla)
        self.ocupado = set()          # (x, z) con algo encima del suelo
        # lo del puerto (parte 10p, que va antes): no se pisa nada suyo
        from murallas import leer_obra
        (self.aj0, self.ajv) = leer_obra("puerto_muelles")
        self.bandas = []
        z = ZA
        for k in range(NAVES):
            # hasta donde llega la tierra: lo mas al este de la costa en la banda (asi toda la banda es tierra hasta ahi)
            xe = max(self.x_costa(zz) for zz in range(z, z + PASO))
            self.bandas.append(Banda(k, z, xe))
            z += PASO

    # ------------------------------------------------------------------ ayudas
    def ajeno(self, x, y, z):
        """Si en (x, y, z) hay algo de la obra del puerto (parte 10p)."""
        (ax, ay, az), v = self.aj0, self.ajv
        i, j, k = x - ax, y - ay, z - az
        return 0 <= i < v.shape[0] and 0 <= j < v.shape[1] and 0 <= k < v.shape[2] and v[i, j, k] != 0

    def pon(self, x, y, z, b, **p):
        if self.ajeno(x, y, z):
            return
        self.o.poner(x, y, z, b, **p)

    def get(self, x, y, z):
        return self.o.que(x, y, z)

    def caja(self, x0, y0, z0, x1, y1, z1, b, **p):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.pon(x, y, z, b, **p)

    def i(self, x, z):
        return x - self.t.x0, z - self.t.z0

    def dentro_t(self, x, z):
        i, k = self.i(x, z)
        return 0 <= i < self.t.w and 0 <= k < self.t.h

    def cima(self, x, z):
        i, k = self.i(x, z)
        return int(self.t.y[i, k])

    def tipo(self, x, z):
        i, k = self.i(x, z)
        return int(self.t.p[i, k]) if self.dentro_t(x, z) else 0

    def es_tira(self, x, z):
        return self.dentro_t(x, z) and self.tipo(x, z) == P_TIRA and self.cima(x, z) == SUELO

    def es_mar(self, x, z):
        if not self.dentro_t(x, z):
            return False
        i, k = self.i(x, z)
        return self.t.p[i, k] == P_MAR and self.t.agua[i, k] >= MAR

    def poza(self, x, z):
        i, k = self.i(x, z)
        return self.dentro_t(x, z) and (self.t.fl[i, k] & POZA) != 0

    def x_costa(self, z):
        """La x de la tira mas al este en la fila z (el borde del muelle)."""
        k = z - self.t.z0
        xs = np.nonzero((self.t.p[:, k] == P_TIRA) & (self.t.y[:, k] == SUELO))[0]
        return int(xs.max() + self.t.x0)

    def x_pie(self, z):
        """La x de la tira mas al oeste en la fila z (el pie del acantilado)."""
        k = z - self.t.z0
        xs = np.nonzero((self.t.p[:, k] == P_TIRA) & (self.t.y[:, k] == SUELO))[0]
        return int(xs.min() + self.t.x0)

    def banda_de(self, z):
        for b in self.bandas:
            if b.za <= z < b.za + PASO:
                return b
        return None

    def ruido(self, x, z, f=0.07, s=0):
        return (math.sin(x * f * 1.3 + s) + math.sin(z * f * 1.1 + 2.1 * s) + math.sin((x + z) * f * 0.7 + 4.3 + s)) / 3.0

    # ------------------------------------------------------------------ el suelo, los muelles y las darsenas
    def rellenar_bandas(self):
        """Cada banda, tierra hasta su xe (lo que era mar, de piedra desde el fondo: el paramento del muelle)."""
        for b in self.bandas:
            for z in range(b.za, b.za + PASO):
                for x in range(self.x_pie(z) - 2, b.xe + 1):
                    if self.es_mar(x, z):
                        fondo = self.cima(x, z)
                        for y in range(fondo, SUELO):
                            self.pon(x, y, z, MUSGO if y < MAR else PIEDRA)
                        self.pon(x, SUELO, z, "losas_puerto")

    def agua_final(self, x, z):
        """Si en (x, z) queda agua (mar que no rellena ninguna banda)."""
        if not self.es_mar(x, z):
            return False
        b = self.banda_de(z)
        return not (b and x <= b.xe)

    def suelo(self):
        """El suelo del astillero: el borde del muelle (losas), el paseo de adoquines junto al agua, las calles de entre las
        naves y el patio de tierra, grava y arena; junto al pie del acantilado se deja la hierba."""
        z0, z1 = ZA - 130, ZA + NAVES * PASO + 250
        for z in range(z0, z1):
            if not (Z0 <= z < Z0 + SZ):
                continue
            b = self.banda_de(z)
            try:
                xa, xb = self.x_pie(z), (b.xe if b else self.x_costa(z))
            except ValueError:
                continue          # (sin tira en esa fila)
            for x in range(xa, xb + 1):
                if x >= 10950 and z >= -4640:
                    continue      # lo del puerto (parte 10p)
                if not (self.es_tira(x, z) or (b and x <= b.xe)):
                    continue
                if self.poza(x, z):
                    continue
                borde = any(self.agua_final(x + dx, z + dz) for dx, dz in DIRS.values())
                i, k = self.i(x, z)
                pie = x - xa
                if borde:
                    self.pon(x, SUELO, z, "losas_puerto")
                    fondo = min(self.cima(x + dx, z + dz) for dx, dz in DIRS.values() if self.dentro_t(x + dx, z + dz))
                    for y in range(fondo, SUELO):
                        self.pon(x, y, z, MUSGO if y < MAR else PIEDRA)
                elif b and z < b.zn and x > b.xw - 14:
                    self.pon(x, SUELO, z, "adoquin_puerto")       # la calle de entre las naves
                elif not b and self.t.d[i, k] < 15:
                    self.pon(x, SUELO, z, "adoquin_puerto")       # el paseo de la orilla
                elif pie < 5 + 3 * (self.ruido(x, z, 0.11) + 1):
                    continue      # la hierba del pie
                else:
                    r = self.ruido(x, z, 0.09, 1.7) + 0.35 * self.ruido(x, z, 0.31, 3.1)
                    m = "grava" if r > 0.42 else ("arena_palida" if r < -0.55 else "tierra")
                    self.pon(x, SUELO, z, m)

    # ------------------------------------------------------------------ las naves
    def nave(self, b):
        """Una nave de las atarazanas: los muros con su zocalo, contrafuertes, ventanas, la imposta y la cornisa; los
        hastiales (el del mar con el arco grande, el oculo y el escudo; el de tierra con la puerta); el tejado y su entablado;
        las cerchas, el suelo y los faroles."""
        S = SUELO
        top = S + ALTO
        xw, xe, zn, zs, zc = b.xw, b.xe, b.zn, b.zs, b.zc
        for x in range(xw - 1, xe + 1):
            for z in range(zn - 1, zs + 2):
                self.ocupado.add((x, z))
        # el suelo de dentro: tierra con serrin, losas junto a los muros
        for x in range(xw + 1, xe):
            for z in range(zn + 1, zs):
                junto = min(z - zn, zs - z, x - xw) <= 2
                r = self.ruido(x, z, 0.21, b.k)
                self.pon(x, S, z, "losas_puerto" if junto else ("tierra" if r < 0.25 else "grava"))
                for y in range(S + 1, top + 12):
                    self.pon(x, y, z, "minecraft:air")
        # los muros
        for x in range(xw, xe + 1):
            for z in (zn, zs):
                for y in range(S, top + 1):
                    self.pon(x, y, z, MUSGO if y == S + 1 else PIEDRA)
        for z in range(zn, zs + 1):
            for x in (xw, xe):
                for y in range(S, top + 1):
                    self.pon(x, y, z, MUSGO if y == S + 1 else PIEDRA)
        # los contrafuertes de los lados largos (cada 8) y entre ellos las ventanas altas
        for x in range(xw + 4, xe - 3, 8):
            for z, f in ((zn - 1, "north"), (zs + 1, "south")):
                for y in range(S + 1, top - 2):
                    self.pon(x, y, z, MUSGO if y == S + 1 else PIEDRA)
                self.pon(x, top - 2, z, PIEDRA + "_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
                self.pon(x, S, z, PIEDRA)
                self.ocupado.add((x, z))
        for x in range(xw + 8, xe - 3, 8):
            for z, f in ((zn, "north"), (zs, "south")):
                for y in range(S + 6, S + 11):
                    self.pon(x, y, z, "barrotes")
                self.pon(x, S + 11, z, PIEDRA + "_arco", facing=f)
                self.pon(x, S + 5, z, PIEDRA + "_losa", type="top")
        # la imposta (a media altura) y la cornisa de arriba
        for x in range(xw - 1, xe + 2):
            for z, f in ((zn - 1, "north"), (zs + 1, "south")):
                if self.get(x, top, z).endswith(":air") or self.get(x, top, z) == "#nada":
                    self.pon(x, top, z, PIEDRA + "_cornisa", facing=f)
        for z in range(zn - 1, zs + 2):
            for x, f in ((xw - 1, "west"), (xe + 1, "east")):
                if x == xe + 1 and abs(z - zc) <= 7:
                    continue
                if self.get(x, top, z) in ("#nada", "minecraft:air"):
                    self.pon(x, top, z, PIEDRA + "_cornisa", facing=f)
        # el tejado a dos aguas (el caballete a lo largo, en x) con su entablado por dentro, y los hastiales
        self.tejado(xw - 1, xe + 1, zn - 1, zs + 1, top + 1, xw, xe)
        # las cerchas: tirantes de lado a lado cada 8 (sobre los contrafuertes), el pendolon y los pares
        for x in range(xw + 4, xe - 3, 8):
            for z in range(zn + 1, zs):
                self.pon(x, top, z, "viga_roble", axis="z")
            for y in range(top + 1, top + 9):
                self.pon(x, y, zc, "viga_roble", axis="y")
            for s in (-1, 1):
                for j in range(1, 8):
                    z = zc + s * j
                    y = top + 9 - j
                    if self.get(x, y, z) == "minecraft:air":
                        self.pon(x, y, z, "madera_roble_escalera", facing="north" if s > 0 else "south", half="top",
                                 shape="straight")
            # un farol colgado de cada tirante, a los lados del barco
            if (x - xw) % 16 == 12:
                for z in (zn + 3, zs - 3):
                    self.pon(x, top - 1, z, "cadena_hierro", axis="y")
                    self.pon(x, top - 2, z, "farol", hanging="true", waterlogged="false")
        # el hastial del mar: el arco grande por donde sale el barco
        self.portada_mar(b, top)
        # el hastial de tierra: el porton (por donde entra la madera) y el oculo
        self.puerta_tierra(b, top)
        # la imposta: una banda de piedra labrada a la altura del alfeizar de las ventanas, todo alrededor
        for x in range(xw, xe + 1):
            for z in (zn, zs):
                if self.get(x, S + 5, z).startswith("darkcraft:sillar_puerto") and "losa" not in self.get(x, S + 5, z):
                    self.pon(x, S + 5, z, LISA)
        for z in range(zn, zs + 1):
            for x in (xw, xe):
                if self.get(x, S + 5, z) == "darkcraft:" + PIEDRA:
                    self.pon(x, S + 5, z, LISA)
        self.dentro_nave(b)

    def puerta_tierra(self, b, top):
        """El hastial de tierra: el porton de dos hojas de madera negra (5 de ancho y 6 de alto, con el arco de medio punto de
        piedra labrada encima) con el postigo para la gente, dos faroles, el escudo y el oculo."""
        S = SUELO
        xw, zc = b.xw, b.zc
        for dz in range(-3, 4):
            for y in range(S + 1, S + 10):
                a = abs(dz)
                hueco = (a <= 2 and y <= S + 6) or (a <= 1 and y == S + 7) or (a == 0 and y == S + 8)
                rosca = not hueco and ((a <= 3 and y <= S + 7) or (a <= 2 and y == S + 8) or (a <= 1 and y == S + 9))
                if hueco:
                    self.pon(xw, y, zc + dz, "madera_negra")
                elif rosca and (a == 3 or y >= S + 7):
                    self.pon(xw, y, zc + dz, LISA)
        # las bandas de hierro del porton y el postigo
        for dz in range(-2, 3):
            for y in (S + 2, S + 5):
                self.pon(xw, y, zc + dz, "planchas_hierro")
        for dy, mitad in ((1, "lower"), (2, "upper")):
            self.pon(xw, S + dy, zc + 1, "madera_negra_puerta", facing="west", half=mitad, hinge="left", open="false",
                     powered="false")
        for dz in (-4, 4):
            self.pon(xw - 1, S + 4, zc + dz, "farol_pared", facing="west")
        self.pon(xw - 1, S + 11, zc, "escudo_pared", facing="west")
        self.oculo(xw, top + 5, zc, "x", r=2.2)

    def tejado(self, x0, x1, z0, z1, y0, xw, xe):
        """Un tejado a dos aguas de 1 por 1 sobre z0..z1 (el caballete en x), con el entablado de madera por debajo y los
        hastiales de piedra en xw y xe."""
        mid = (z0 + z1) / 2.0
        for z in range(z0, z1 + 1):
            e = abs(z - mid)
            h = int(round((z1 - z0) / 2.0 - e))
            y = y0 + h
            for x in range(x0, x1 + 1):
                if abs(z - mid) < 0.6:
                    self.pon(x, y, z, "pizarra_azul_losa", type="bottom")
                    self.pon(x, y - 1, z, "madera_roble")
                else:
                    f = "south" if z < mid else "north"
                    self.pon(x, y, z, "pizarra_azul_escalera", facing=f, half="bottom", shape="straight")
                    if xw < x < xe and z0 < z < z1:
                        self.pon(x, y - 1, z, "madera_roble_escalera", facing=OPUESTO[f], half="top", shape="straight")
                if x in (xw, xe) and z0 < z < z1:
                    for yy in range(y0, y):
                        self.pon(x, yy, z, PIEDRA)

    def oculo(self, x, yc, zc, eje, r=1.6):
        """Un oculo (una ventana redonda con su rosca) en el muro de x (eje "x") o de z."""
        for a in range(-3, 4):
            for dy in range(-3, 4):
                d = math.hypot(a, dy)
                pos = (x, yc + dy, zc + a) if eje == "x" else (zc + a, yc + dy, x)
                if d <= r:
                    self.pon(*pos, "barrotes")
                elif d <= r + 1.2:
                    self.pon(*pos, LISA)

    def portada_mar(self, b, top):
        """El hastial del mar: el arco apuntado grande (15 de luz, por donde sale el barco con sus castillos) con su rosca de
        piedra labrada y el escudo de la ciudad encima; por debajo del arco, la rampa."""
        S = SUELO
        xe, zc = b.xe, b.zc
        luz, r, yb = 7.5, 15.0, S + 8

        def hueco(z, y):
            a = abs(z - zc)
            if a >= luz:
                return False
            if y <= yb:
                return True
            hy = math.sqrt(max(r * r - (a - (luz - r)) ** 2, 0))
            return y - yb <= hy

        for z in range(zc - 9, zc + 10):
            for y in range(S - 4, top + 10):
                if hueco(z, y):
                    if y > S - 4:
                        self.pon(xe, y, z, "minecraft:air")
                elif y >= S and self.get(xe, y, z) not in ("#nada", "minecraft:air") and any(
                        hueco(z + a, y + c) for a, c in ((1, 0), (-1, 0), (0, -1), (1, -1), (-1, -1))):
                    self.pon(xe, y, z, LISA)
        ya = int(yb + math.sqrt(r * r - (luz - r) ** 2)) + 2
        self.pon(xe + 1, ya, zc, "escudo_pared", facing="east")
        for s in (-1, 1):
            self.pon(xe + 1, S + 9, zc + s * 9, "farol_pared", facing="east")
        self.pon(xe, top + 11, zc, PIEDRA)
        self.pon(xe, top + 12, zc, "gallardete", facing="east")

    # ------------------------------------------------------------------ las gradas
    def grada(self, b):
        """La rampa de la nave: de 8 dentro de la nave a 25 fuera, bajando 1 cada 3 hasta 55; de losas de piedra con las dos
        anguilas de madera (por donde se desliza la cuna del barco); maciza hasta el fondo del mar."""
        x0 = b.xe - 8
        for x in range(x0, b.xe + 27):
            n = (x - x0) // 3
            yt = SUELO - n
            ultima = (x - x0) % 3 == 2
            for z in range(b.zc - 5, b.zc + 6):
                anguila = abs(z - b.zc) == 3
                m = "madera_roble" if anguila else "losas_puerto"
                fondo = self.cima(x, z) if self.es_mar(x, z) else yt - 3
                for y in range(min(fondo, yt), yt):
                    self.pon(x, y, z, MUSGO if y < MAR else PIEDRA)
                agua = yt < MAR and self.es_mar(x, z)
                if ultima and yt > 55:
                    self.pon(x, yt, z, m + "_escalera", facing="west", half="bottom", shape="straight",
                             waterlogged="true" if agua else "false")
                else:
                    self.pon(x, yt, z, m)
                for y in range(yt + 1, SUELO + 1):
                    if x <= b.xe:
                        self.pon(x, y, z, "minecraft:air")
                    elif y < MAR and self.es_mar(x, z):
                        self.pon(x, y, z, "minecraft:water")
                    elif self.es_mar(x, z):
                        self.pon(x, y, z, "minecraft:air")
                if x > b.xe and abs(z - b.zc) == 5 and yt >= MAR - 1:
                    pass
        # los bordes de la rampa dentro de la nave: un escalon de losas
        for x in range(x0, b.xe):
            for z in (b.zc - 6, b.zc + 6):
                self.pon(x, SUELO, z, "losas_puerto")

    # ------------------------------------------------------------------ los barcos en obra
    def barco(self, b, nombre, etapa):
        """El barco de la nave, con la popa hacia el mar (la proa al oeste) y la quilla sobre los picaderos."""
        if nombre == "galeon":
            c = barcos.Casco(manga=5.7, proa=-14.5, popa=16.5, agua=-3.1, quilla=-7.0, lanzamiento=4.5, recoge=0.085)
            popa = 17
        else:
            c = barcos.Casco(manga=4.1, proa=-10.5, popa=12.0, agua=-3.1, quilla=-6.0, lanzamiento=3.0)
            popa = 12
        yq = SUELO + 2                     # la quilla (el bloque de abajo del casco)
        ay = yq - int(c.quilla)            # la cubierta (y = 0 del diseno)
        ax = b.xe - 11 - popa              # la x del ancla (z = 0 del diseno)
        az = b.zc

        def W(dx, dy, dz):                 # del diseno (x de babor a estribor, y, z de proa a popa) al mundo: proa al oeste
            return ax + dz, ay + dy, az - dx

        if etapa == 4:
            self.galeon_acabado(b, ax, ay, az)
        else:
            self.casco_en_obra(c, W, etapa, ay)
        # los picaderos bajo la quilla (cada 2) y las anguilas
        zs = [z for z in range(-25, 25) if c.hw(int(c.quilla) + 0.5, z + 0.5) > 0]
        for dz in zs:
            x, _, z = W(0, 0, dz)
            if dz % 2 == 0:
                self.pon(x, SUELO + 1, z, "viga_roble", axis="z")
            for s in (-3, 3):
                self.pon(x, SUELO, z + s, "madera_roble")
        # la cuna: las anguilas siguen hasta la rampa
        x_ini = W(0, 0, max(zs))[0]
        for x in range(x_ini, b.xe - 8):
            for s in (-3, 3):
                self.pon(x, SUELO, b.zc + s, "madera_roble")
        # los puntales: postes de la tierra a la panza, cada 3
        for dz in range(min(zs) + 2, max(zs) - 1, 3):
            for s in (-1, 1):
                for dx in range(2, 8):
                    # la celda mas baja del casco en esa columna
                    ys = [dy for dy in range(int(c.quilla), 2) if c.dentro(s * dx, dy, dz)]
                    if not ys:
                        continue
                    yb = min(ys)
                    x, y, z = W(s * dx, yb, dz)
                    if y - 1 > SUELO and (dx >= 3):
                        for yy in range(SUELO + 1, y):
                            self.pon(x, yy, z, "madera_roble_valla")
                        break
        if etapa >= 2:
            self.andamios(c, W, ay)
        return c

    def casco_en_obra(self, c, W, etapa, ay):
        """El casco a medio hacer: la quilla, la roda y el codaste; las cuadernas (cada 2) y las vagras; el forro (hasta la
        linea del agua o hasta la borda) y los baos de la cubierta."""
        q = int(c.quilla)
        top = 1 if etapa >= 3 else 0
        zmin = int(math.floor(c.z_proa(top) - 1))
        zmax = int(math.ceil(c.popa + 1))
        dentro = set()
        for dz in range(zmin, zmax + 1):
            for dy in range(q, top + 1):
                for dx in range(-8, 9):
                    if c.dentro(dx, dy, dz):
                        dentro.add((dx, dy, dz))

        def borde(dx, dy, dz):
            # (parte 12b: con las diagonales, el borde de la seccion queda unido por las caras: las cuadernas y el forro en
            # los pantoques y bajo la regala eran escalones que solo se tocaban por una arista; lo de encima de la cubierta
            # no cuenta)
            return dy == top or any((dx + a, dy + bb, dz) not in dentro
                                    for a in (-1, 0, 1) for bb in (-1, 0, 1) if (a or bb) and dy + bb <= top)

        def borde3(dx, dy, dz):
            return borde(dx, dy, dz) or (dx, dy, dz - 1) not in dentro or (dx, dy, dz + 1) not in dentro

        cuadernas = set(range(zmin, zmax + 1, 2)) if etapa >= 1 else set(range(-3, 6, 3))
        for (dx, dy, dz) in dentro:
            if not borde3(dx, dy, dz):
                continue
            x, y, z = W(dx, dy, dz)
            quilla = dx == 0 and dy == q
            roda = dx == 0 and ((dx, dy, dz - 1) not in dentro or (dx, dy, dz + 1) not in dentro)
            forro = (etapa == 2 and dy <= -3) or etapa == 3
            if quilla:
                self.pon(x, y, z, "viga_roble", axis="x")
            elif roda:
                self.pon(x, y, z, "viga_roble", axis="y")
            elif forro and borde(dx, dy, dz):
                self.pon(x, y, z, "madera_roble")
            elif dz in cuadernas and borde(dx, dy, dz):
                vertical = (dx + 1, dy, dz) not in dentro or (dx - 1, dy, dz) not in dentro
                self.pon(x, y, z, "viga_roble", axis="y" if vertical and dy > q + 1 else "z")
            elif etapa >= 1 and borde(dx, dy, dz) and dy in (top, -2) and abs(dx) > 1:
                # las vagras: listones a lo largo que atan las cuadernas
                self.pon(x, y, z, "madera_roble_losa", type="top")
        # los baos de la cubierta y parte de la tablazon (en el casco forrado)
        if etapa >= 3:
            for (dx, dy, dz) in dentro:
                if dy != 0 or borde3(dx, dy, dz):
                    continue
                x, y, z = W(dx, dy, dz)
                if dz % 3 == 0:
                    self.pon(x, y, z, "viga_roble", axis="z")
                elif dz < 4:
                    self.pon(x, y, z, "madera_roble_losa", type="top")

    def galeon_acabado(self, b, ax, ay, az):
        """El galeon acabado, a falta de arbolar (parte 11a: el diseno `galeon_obra` de barcos3d.py, el casco sin palos):
        su ancla, quieta, y el casco invisible para subirse (sin aire dentro: esta en tierra)."""
        barcos.poner_barco(self.o, "galeon_obra", ax, ay, az, "west", quieto=True, en_tierra=True)

    def andamios(self, c, W, ay):
        """Los andamios a los dos costados: postes cada 4, tablones a dos alturas hasta el casco y una escala de mano por
        banda (en un poste de viga)."""
        q = int(c.quilla)
        lado = int(math.ceil(c.manga)) + 2
        zs = [z for z in range(-20, 20) if c.hw(0.5, z + 0.5) > 1.5]
        niveles = (q + 4, q + 8)
        for s in (-1, 1):
            z_escala = min(zs) + 4
            for dz in range(min(zs), max(zs) + 1):
                poste = (dz - min(zs)) % 4 == 0
                for nv in niveles:
                    for dx in range(lado, 0, -1):
                        if c.dentro(s * dx, nv, dz):
                            break
                        x, y, z = W(s * dx, nv, dz)
                        if self.get(x, y, z) in ("#nada", "minecraft:air"):
                            self.pon(x, y, z, "madera_roble_losa", type="bottom")
                if poste:
                    x, _, z = W(s * lado, 0, dz)
                    for yy in range(SUELO + 1, ay + q + 10):
                        if dz == z_escala:
                            self.pon(x, yy, z, "viga_roble", axis="y")
                        elif self.get(x, yy, z) in ("#nada", "minecraft:air") or "losa" in self.get(x, yy, z):
                            self.pon(x, yy, z, "madera_roble_valla")
            x, _, z = W(s * (lado + 1), 0, z_escala)
            for yy in range(SUELO + 1, ay + q + 9):
                self.pon(x, yy, z, "escalera_mano_roble", facing="north" if s > 0 else "south")

    # ------------------------------------------------------------------ las gruas
    def grua(self, cx, cz, hacia, alto=14, brazo=9, carga="caja", cuerda=7):
        """Una grua de rueda: la plataforma, la rueda de pisar (un tambor de 7 de alto y 3 de ancho, de lado al brazo, con
        sus radios) y su eje en un caballete y el mastil, el mastil delante, el brazo hacia `hacia` con su tornapunta, la
        polea y la cuerda con la carga."""
        S = SUELO
        dx, dz = DIRS[hacia]
        px, pz = (1, 0) if dx == 0 else (0, 1)        # el plano de la rueda: (px, pz) y la vertical
        # la plataforma
        for u in range(-4, 5):
            for w in range(-2, 3):
                x, z = cx + px * u + dx * w, cz + pz * u + dz * w
                self.pon(x, S + 1, z, "madera_roble_losa", type="bottom")
                self.ocupado.add((x, z))
        yc = S + 5
        # (parte 12b) la llanta, un anillo unido por las caras (con 2,6 a 3,6 quedaban trozos tocandose solo por una arista,
        # sueltos en el aire)
        llanta = anillo(2.6, 3.6)
        for u in range(-4, 5):
            for v in range(-4, 5):
                rr = math.hypot(u, v)
                for w in (-1, 0, 1):
                    x, y, z = cx + px * u + dx * w, yc + v, cz + pz * u + dz * w
                    if (u, v) in llanta:
                        self.pon(x, y, z, "madera_roble")
                    elif w != 0 and 0.5 < rr < 2.6 and (u == 0 or v == 0):
                        self.pon(x, y, z, "viga_roble", axis="y" if u == 0 else ("x" if px else "z"))
        # el eje (a lo largo del brazo) y el caballete de atras
        for w in range(-2, 3):
            self.pon(cx + dx * w, yc, cz + dz * w, "viga_roble", axis="x" if dx else "z")
        for y in range(S + 2, yc):
            self.pon(cx - dx * 2, y, cz - dz * 2, "viga_roble", axis="y")
        # el mastil, delante de la rueda
        mx, mz = cx + dx * 2, cz + dz * 2
        for y in range(S + 2, S + alto + 1):
            self.pon(mx, y, mz, "viga_roble", axis="y")
        yb = S + alto
        for k in range(1, brazo + 1):
            self.pon(mx + dx * k, yb, mz + dz * k, "viga_roble", axis="x" if dx else "z")
        for k in range(1, 5):
            self.pon(mx + dx * k, yb - 5 + k, mz + dz * k, "madera_roble_escalera", facing=OPUESTO[hacia], half="top",
                     shape="straight")
            if k >= 2:
                # (parte 12b) la tornapunta en escalera: cada peldano con su viga al lado (en diagonal de uno en uno, cada
                # trozo quedaba suelto en el aire)
                self.pon(mx + dx * (k - 1), yb - 5 + k, mz + dz * (k - 1), "viga_roble", axis="x" if dx else "z")
        ex, ez = mx + dx * brazo, mz + dz * brazo
        self.pon(ex, yb + 1, ez, "madera_roble_losa", type="bottom")
        self.pon(mx, yb + 1, mz, "madera_roble_losa", type="bottom")
        for y in range(yb - cuerda, yb):
            self.pon(ex, y, ez, "cuerda_tendida", axis="y")
        props = {"barril": {"axis": "y"}, "tablones": {"axis": "x" if px else "z"}}.get(carga, {})
        self.pon(ex, yb - cuerda - 1, ez, carga, **props)

    # ------------------------------------------------------------------ lo de dentro de las naves y de las calles
    def libre(self, x, y, z):
        return self.get(x, y, z) in ("#nada", "minecraft:air")

    def suelo_libre(self, x, z):
        """Si en (x, z) se puede poner algo en el suelo de la nave (sin nada en 67 ni 68)."""
        return self.libre(x, SUELO + 1, z) and self.libre(x, SUELO + 2, z)

    def dentro_nave(self, b):
        """Lo de dentro de una nave (antes del barco): la madera en la parte de tierra (troncos y tablones contra los muros, un
        tronco sobre dos caballetes, la plantilla de una cuaderna en el suelo, bancos de trabajo) y serrin por el suelo."""
        S = SUELO
        xw, xe, zn, zs, zc = b.xw, b.xe, b.zn, b.zs, b.zc
        rng = random.Random(b.k * 97 + 5)
        # troncos apilados contra el muro del norte y tablones contra el del sur (la parte de tierra)
        for x in range(xw + 2, xw + 14):
            for dz, alto in ((1, 3), (2, 2)):
                for y in range(S + 1, S + 1 + alto):
                    self.pon(x, y, zn + dz, "tronco_roble", axis="x")
        for x in range(xw + 2, xw + 11):
            for dz, alto in ((1, 2), (2, 2)):
                for y in range(S + 1, S + 1 + alto):
                    self.pon(x, y, zs - dz, "tablones", axis="x")
        # vigas labradas en otra pila
        for x in range(xw + 15, xw + 24):
            for y in (S + 1, S + 2):
                self.pon(x, y, zn + 1, "viga_roble", axis="x")
        # un tronco sobre dos caballetes y la sierra (un banco y la cuerda)
        x0 = xw + 6
        for dx in (0, 4):
            self.pon(x0 + dx, S + 1, zc - 4, "madera_roble_valla")
        for dx in range(-1, 6):
            self.pon(x0 + dx, S + 2, zc - 4, "tronco_roble", axis="x")
        # la plantilla de una cuaderna, trazada en el suelo con listones
        c = barcos.Casco(manga=5.7, proa=-14.5, popa=16.5, agua=-3.1, quilla=-7.0, lanzamiento=4.5, recoge=0.085)
        xm = xw + 18
        for dy in range(-7, 1):
            hw = c.hw(dy + 0.5, 0.5)
            for sgn in (-1, 1):
                z = zc + sgn * int(round(hw))
                x = xm + (dy + 7)
                if xw < x < xe and zn < z < zs:
                    self.pon(x, S + 1, z, "madera_roble_losa", type="bottom")
        # bancos de trabajo con cosas encima
        for x in range(xw + 3, xw + 20, 8):
            if self.suelo_libre(x, zc + 5):
                self.pon(x, S + 1, zc + 5, "mesa_roble")
                self.pon(x + 1, S + 1, zc + 5, "mesa_roble")
                cosa = rng.choice(["rollo_cuerda", "farol", "caja"])
                props = {"rollo_cuerda": {"facing": "north"}, "farol": {"hanging": "false", "waterlogged": "false"}}[cosa] \
                    if cosa != "caja" else {}
                self.pon(x, S + 2, zc + 5, cosa, **props)
        # barriles, cajas y el caldero de la brea junto al barco
        for (dx, dz, cosa) in ((-6, 6, "barril"), (-5, 6, "barril"), (-6, 5, "caja"), (8, -7, "caldero"), (9, -7, "barril"),
                               (8, 7, "sacos"), (9, 7, "caja_vieja")):
            x, z = xe - 20 + dx, zc + dz
            if zn < z < zs and self.suelo_libre(x, z):
                if cosa == "barril":
                    self.pon(x, S + 1, z, "barril", axis="y")
                elif cosa == "sacos":
                    self.pon(x, S + 1, z, "sacos", facing="north")
                elif cosa == "caldero":
                    self.pon(x, S, z, "ladrillo_cocido")
                    self.pon(x, S + 1, z, "caldero")
                else:
                    self.pon(x, S + 1, z, cosa)

    def serrin_nave(self, b):
        """Serrin por el suelo de la nave (despues del barco: donde no hay nada)."""
        S = SUELO
        for x in range(b.xw + 1, b.xe - 8):
            for z in range(b.zn + 1, b.zs):
                r = self.ruido(x, z, 0.23, 7 + b.k) + 0.3 * self.ruido(x, z, 0.61, 3)
                if r > 0.18 and self.suelo_libre(x, z) and "losas" not in self.get(x, S, z):
                    self.pon(x, S + 1, z, "serrin")

    def calle(self, b):
        """La calle del norte de la nave: faroles en el muro, barriles, cajas, rollos de cuerda y madera contra la pared."""
        S = SUELO
        rng = random.Random(b.k * 13 + 1)
        z = b.zn - 1
        for x in range(b.xw + 2, b.xe - 2):
            if (x - b.xw) % 8 == 0:
                if self.libre(x, S + 4, z):
                    self.pon(x, S + 4, z, "farol_pared", facing="north")
            elif (x - b.xw) % 8 in (2, 5) and rng.random() < 0.5:
                zz = z - 1 if not self.libre(x, S + 1, z) else z
                if self.libre(x, S + 1, zz) and (x, zz) not in self.ocupado:
                    cosa = rng.choice(["barril", "barril", "caja", "rollo_cuerda", "tablones", "sacos"])
                    if cosa == "barril":
                        self.pon(x, S + 1, zz, "barril", axis="y")
                    elif cosa == "tablones":
                        self.pon(x, S + 1, zz, "tablones", axis="x")
                    elif cosa in ("rollo_cuerda", "sacos"):
                        self.pon(x, S + 1, zz, cosa, facing="north")
                    else:
                        self.pon(x, S + 1, zz, cosa)
                    self.ocupado.add((x, zz))

    # ------------------------------------------------------------------ las ruedas de agua
    def rueda(self, cx, cy, cz, eje, r=4, paletas=True, gruesa=2):
        """Una rueda vertical de madera: la llanta (de `gruesa` de ancho), los radios en cruz y en aspa, el cubo y, si
        `paletas`, las paletas de una rueda de agua (trampillas abiertas que salen de la llanta). `eje`: "x" o "z"."""
        llanta = anillo(r - 0.6, r + 0.5)
        for u in range(-r - 2, r + 3):
            for v in range(-r - 2, r + 3):
                d = math.hypot(u, v)
                for w in range(gruesa):
                    if eje == "x":
                        x, z = cx + w, cz + u
                    else:
                        x, z = cx + u, cz + w
                    y = cy + v
                    if (u, v) in llanta:
                        self.pon(x, y, z, "madera_roble")
                    elif d < r - 0.6 and d > 0.5 and (u == 0 or v == 0 or abs(abs(u) - abs(v)) < 0.5):
                        if u == 0:
                            self.pon(x, y, z, "viga_roble", axis="y")
                        elif v == 0:
                            self.pon(x, y, z, "viga_roble", axis="z" if eje == "x" else "x")
                        else:
                            self.pon(x, y, z, "madera_roble_valla")
                    elif paletas and r + 0.5 < d <= r + 1.5:
                        ang = math.atan2(v, u)
                        if (round(ang / (math.pi / 6)) * (math.pi / 6) - ang) ** 2 < 0.02:
                            self.pon(x, y, z, "madera_roble")
                if d <= 0.5:
                    for w in range(-2, gruesa + 2):
                        x, z = (cx + w, cz) if eje == "x" else (cx, cz + w)
                        self.pon(x, cy, z, "viga_roble", axis=eje)

    # ------------------------------------------------------------------ los edificios del astillero
    def tejado_z(self, x0, x1, z0, z1, y0, za, zb, techo="pizarra_azul"):
        """Un tejado a dos aguas de 1 por 1 sobre x0..x1 (el caballete a lo largo de z), con el entablado por debajo y los
        hastiales de piedra en za y zb."""
        mid = (x0 + x1) / 2.0
        for x in range(x0, x1 + 1):
            e = abs(x - mid)
            h = int(round((x1 - x0) / 2.0 - e))
            y = y0 + h
            for z in range(z0, z1 + 1):
                if e < 0.6:
                    self.pon(x, y, z, techo + "_losa", type="bottom")
                    self.pon(x, y - 1, z, "madera_roble")
                else:
                    f = "east" if x < mid else "west"
                    self.pon(x, y, z, techo + "_escalera", facing=f, half="bottom", shape="straight")
                    if za < z < zb and x0 < x < x1:
                        self.pon(x, y - 1, z, "madera_roble_escalera", facing=OPUESTO[f], half="top", shape="straight")
                if z in (za, zb) and x0 < x < x1:
                    for yy in range(y0, y):
                        self.pon(x, yy, z, PIEDRA)

    def edificio(self, x0, z0, x1, z1, pisos=1, alto=5, techo="pizarra_azul", alto_techo=None, ventanas=True, eje=None):
        """Un edificio de piedra (x0..x1, z0..z1): los muros con su zocalo, pisos de tablas cada `alto`, ventanas emplomadas
        cada 4 en los lados largos (a la altura de cada piso), la cornisa y el tejado a dos aguas (el caballete a lo largo del
        lado largo, o `eje`). Devuelve (suelo, lo de arriba del muro)."""
        S = SUELO
        top = S + pisos * alto
        largo_x = (x1 - x0 >= z1 - z0) if eje is None else (eje == "x")
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.ocupado.add((x, z))
                borde = x in (x0, x1) or z in (z0, z1)
                self.pon(x, S, z, PIEDRA if borde else "losas_puerto")
                for y in range(S + 1, top + 1):
                    if borde:
                        self.pon(x, y, z, MUSGO if y == S + 1 else PIEDRA)
                    elif (y - S) % alto == 0:
                        self.pon(x, y, z, "madera_roble")
                    else:
                        self.pon(x, y, z, "minecraft:air")
        if ventanas:
            if largo_x:
                lados = [((x, z0), "north") for x in range(x0 + 2, x1 - 1, 4)] + [((x, z1), "south") for x in range(x0 + 2, x1 - 1, 4)]
            else:
                lados = [((x0, z), "west") for z in range(z0 + 2, z1 - 1, 4)] + [((x1, z), "east") for z in range(z0 + 2, z1 - 1, 4)]
            for (x, z), f in lados:
                for k in range(pisos):
                    yb = S + k * alto + 2
                    for y in (yb, yb + 1):
                        self.pon(x, y, z, "ventana_puerto", facing=f, encendida="false")
        # la cornisa
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if (x in (x0 - 1, x1 + 1)) != (z in (z0 - 1, z1 + 1)) or (x in (x0 - 1, x1 + 1) and z in (z0 - 1, z1 + 1)):
                    if x0 - 1 < x < x1 + 1 or z0 - 1 < z < z1 + 1:
                        f = "west" if x == x0 - 1 else "east" if x == x1 + 1 else "north" if z == z0 - 1 else "south"
                        self.pon(x, top, z, PIEDRA + "_cornisa", facing=f)
        if largo_x:
            self.tejado(x0 - 1, x1 + 1, z0 - 1, z1 + 1, top + 1, x0, x1)
        else:
            self.tejado_z(x0 - 1, x1 + 1, z0 - 1, z1 + 1, top + 1, z0, z1, techo)
        return S, top

    def puerta(self, x, z, f, ancha=False):
        """Una puerta de madera negra en el muro (x, z), que da hacia f, con el dintel de piedra labrada y un farol al lado."""
        S = SUELO
        dx, dz = DIRS[f]
        ex, ez = (0, 1) if dx else (1, 0)
        anchos = (0, 1) if ancha else (0,)
        for i, w in enumerate(anchos):
            for dy, mitad in ((1, "lower"), (2, "upper")):
                self.pon(x + ex * w, S + dy, z + ez * w, "madera_negra_puerta", facing=f, half=mitad,
                         hinge="left" if i == 0 else "right", open="false", powered="false")
            self.pon(x + ex * w, S + 3, z + ez * w, LISA)
        self.pon(x - ex + dx, S + 3, z - ez + dz, "farol_pared", facing=f)
        self.pon(x + dx, S, z + dz, "losas_puerto")

    # ------------------------------------------------------------------ el dique de armamento y el galeon
    def dique(self):
        """El dique de armamento: un muelle de piedra que sale al mar al sur de la ultima nave (9 de ancho y 68 de largo), con
        su borde de losas, norays, escaleras al agua y farolas; amarrado a su lado del sur, el galeon que se esta aparejando
        (el cliente lo dibuja meciendose, con los palos y la jarcia pero sin velas), y la grua grande de arbolar."""
        b = self.bandas[-1]
        z0, z1 = b.za + PASO, b.za + PASO + 8
        xa, xb = b.xe - 4, b.xe + 68
        self.dique_caja = (xa, z0, xb, z1)
        for x in range(xa, xb + 1):
            for z in range(z0, z1 + 1):
                if self.es_mar(x, z) or x > self.x_costa(z):
                    fondo = self.cima(x, z) if self.es_mar(x, z) else SUELO - 1
                    for y in range(fondo, SUELO):
                        self.pon(x, y, z, MUSGO if y < MAR else PIEDRA)
                borde = z in (z0, z1) or x == xb
                self.pon(x, SUELO, z, "losas_puerto" if borde else "adoquin_puerto")
                for y in range(SUELO + 1, SUELO + 4):
                    self.pon(x, y, z, "minecraft:air")
                self.ocupado.add((x, z))
        for x in range(xa + 6, xb, 9):
            for z, f in ((z0, "north"), (z1, "south")):
                self.pon(x, SUELO + 1, z, "noray")
        for x in (xa + 20, xa + 52):
            for y in range(MAR - 6, SUELO):
                self.pon(x, y, z1 + 1, "escalera_mano_hierro", facing="south", waterlogged="true" if y < MAR else "false")
        for x in range(xa + 2, xb, 16):
            self.pon(x, SUELO + 1, z0 + 4, "farola")
        # el galeon: la proa al mar (al este), el costado a 2 del dique
        # (parte 12a: la linea de flotacion en la superficie del mar; antes, a SUELO, un bloque mas hundido)
        # (y uno mas lejos del muro del dique: la panza del casco tocaba la escala de hierro del muro)
        self.galeon_ancla = (b.xe + 45, barcos.altura_ancla("galeon_armando"), z1 + 8)
        barcos.poner_barco(self.o, "galeon_armando", *self.galeon_ancla, "east")
        # la pasarela: tablones del dique a la borda (sin escalones de un bloque: `barcos.pasarela`)
        ax, ay, az = self.galeon_ancla
        _, info = barcos.casco("galeon_armando")
        zs = [z for z in range(z1 + 1, az - 3) if all(self.libre(x, SUELO + 1, z) for x in (ax - 4, ax - 3))]
        if ay + info["borda"] >= barcos.PIE + 1:
            zs = [z1] + zs          # (parte 12b: por encima del muelle, empieza encima de su orilla)
        barcos.pasarela(self.pon, (ax - 4, ax - 3), zs, ay + info["borda"], hacia="south")
        # la grua grande de arbolar, en el dique entre el palo mayor y el trinquete
        self.grua(ax + 6, z0 + 4, "south", alto=26, brazo=7, carga="barril", cuerda=14)
        # lo del dique: barriles, cajas, rollos de cuerda, un ancla
        cosas = ((xa + 10, z0 + 2, "barril"), (xa + 11, z0 + 2, "barril"), (xa + 10, z0 + 1, "caja"),
                 (xa + 30, z0 + 1, "rollo_cuerda"), (xa + 31, z0 + 1, "rollo_cuerda"), (xa + 33, z0 + 2, "ancla"),
                 (xb - 6, z0 + 2, "caja"), (xb - 5, z0 + 2, "caja"), (xb - 6, z0 + 3, "barril"))
        for (x, z, cosa) in cosas:
            if self.libre(x, SUELO + 1, z):
                if cosa == "barril":
                    self.pon(x, SUELO + 1, z, "barril", axis="y")
                elif cosa in ("rollo_cuerda", "ancla"):
                    self.pon(x, SUELO + 1, z, cosa, facing="south")
                else:
                    self.pon(x, SUELO + 1, z, cosa)

    # ------------------------------------------------------------------ la cordeleria
    def cordeleria(self, z0=-4771, xa=10770, xb=10862):
        """La cordeleria: una nave larga y estrecha (7 de ancho y 92 de largo) abierta por los lados, con pilares de piedra
        cada 4 y el tejado; dentro, la rueda del cordelero en la cabeza, los caballetes (postes con su travesano cada 8) y las
        cuerdas tendidas de punta a punta, y en la otra punta el carro con su torno."""
        S = SUELO
        z1 = z0 + 6
        for x in range(xa, xb + 1):
            for z in range(z0, z1 + 1):
                self.ocupado.add((x, z))
                self.pon(x, S, z, "losas_puerto" if z in (z0, z1) else "tierra")
                for y in range(S + 1, S + 6):
                    self.pon(x, y, z, "minecraft:air")
        for x in range(xa, xb + 1, 4):
            for z in (z0, z1):
                for y in range(S + 1, S + 5):
                    self.pon(x, y, z, PIEDRA)
                self.pon(x, S + 1, z, MUSGO)
        for x in range(xa, xb + 1):
            for z in (z0, z1):
                self.pon(x, S + 5, z, "viga_roble", axis="x")
        for z in range(z0, z1 + 1):
            for x in (xa, xb):
                self.pon(x, S + 5, z, "viga_roble", axis="z")
        self.tejado(xa - 1, xb + 1, z0 - 1, z1 + 1, S + 6, xa, xb)
        # los caballetes y las cuerdas
        for x in range(xa + 6, xb - 3, 8):
            for z in (z0 + 1, z1 - 1):
                self.pon(x, S + 1, z, "madera_roble_valla")
                self.pon(x, S + 2, z, "madera_roble_valla")
            for z in range(z0 + 1, z1):
                self.pon(x, S + 3, z, "viga_roble", axis="z")
        for z in (z0 + 2, z0 + 3, z0 + 4):
            for x in range(xa + 4, xb - 3):
                if self.libre(x, S + 2, z):
                    self.pon(x, S + 2, z, "cuerda_tendida", axis="x")
        # la rueda del cordelero (en la cabeza del oeste) y el carro con su torno (al este)
        self.rueda(xa + 2, S + 4, z0 + 3, "x", r=2, paletas=False, gruesa=1)
        for z in (z0 + 1, z1 - 1):
            for y in range(S + 1, S + 4):
                self.pon(xa + 2, y, z, "viga_roble", axis="y")
        for z in range(z0 + 1, z1):
            self.pon(xb - 3, S + 1, z, "madera_roble_losa", type="top")
            self.pon(xb - 2, S + 1, z, "madera_roble_losa", type="top")
        self.pon(xb - 3, S + 2, z0 + 3, "rollo_cuerda", facing="west")
        for z in (z0 + 1, z1 - 1):
            self.pon(xb - 2, S + 2, z, "madera_roble_valla")
        for x in range(xa + 8, xb, 24):
            self.pon(x, S + 4, z0 + 3, "farol", hanging="true", waterlogged="false")

    # ------------------------------------------------------------------ la veleria
    def veleria(self, x0=10778, z0=-4790, x1=10840, z1=-4778):
        """La veleria: dos pisos; abajo los fardos de lona, los rollos y las mesas de los veleros; arriba el desvan diafano con
        las velas extendidas por el suelo para cortarlas y coserlas."""
        S, top = self.edificio(x0, z0, x1, z1, pisos=2, alto=6)
        rng = random.Random(77)
        # abajo
        for x in range(x0 + 2, x1 - 1, 6):
            self.pon(x, S + 1, z0 + 2, "mesa_roble")
            self.pon(x + 1, S + 1, z0 + 2, "mesa_roble")
            self.pon(x, S + 2, z0 + 2, "rollo_cuerda", facing="south")
            self.pon(x + 2, S + 1, z1 - 2, "fardo_paja", axis="x")
            self.pon(x + 3, S + 1, z1 - 2, "sacos", facing="north")
        # arriba: las velas extendidas
        y2 = S + 6
        for x in range(x0 + 2, x1 - 1):
            for z in range(z0 + 2, z1 - 1):
                if self.ruido(x, z, 0.13, 5) > -0.35 and (x - x0) % 14 not in (0, 1):
                    self.pon(x, y2 + 1, z, "lona")
        # la escalera de mano entre los pisos
        for y in range(S + 1, y2 + 1):
            self.pon(x1 - 1, y, z0 + 1, "escalera_mano_roble", facing="west")
        self.pon(x1 - 1, y2, z0 + 1, "minecraft:air")
        self.pon(x1 - 1, y2 + 1, z0 + 1, "escalera_mano_roble", facing="west")
        for x in range(x0 + 6, x1, 12):
            self.pon(x, top - 1, (z0 + z1) // 2, "farol", hanging="true", waterlogged="false")
            self.pon(x, y2 - 1, (z0 + z1) // 2, "farol", hanging="true", waterlogged="false")
        self.puerta(x0 + 8, z1, "south", ancha=True)
        self.puerta(x1, (z0 + z1) // 2, "east")

    # ------------------------------------------------------------------ el aserradero (en la poza del norte)
    def serreria(self):
        """El aserradero de agua, junto a la poza de la cascada del norte: la rueda (con sus paletas) en un canal que sale de
        la poza, y la nave del aserradero con la sierra (el bastidor con las hojas), el carro con el tronco y el serrin."""
        S = SUELO
        px, pz = 10696, -4822
        # el canal: de la poza al este, 5 de ancho y 2 de hondo, con sus muros de piedra
        for x in range(px + 3, px + 13):
            for z in range(pz - 3, pz + 4):
                if abs(z - pz) == 3:
                    for y in range(S - 2, S + 1):
                        self.pon(x, y, z, PIEDRA)
                else:
                    self.pon(x, S - 2, z, PIEDRA)
                    for y in (S - 1, S):
                        self.pon(x, y, z, "minecraft:water")
                    self.pon(x, S + 1, z, "minecraft:air")
                self.ocupado.add((x, z))
        for z in range(pz - 3, pz + 4):
            for y in range(S - 2, S + 1):
                self.pon(px + 13, y, z, PIEDRA)
        # la rueda: en el canal, de lado (eje a lo largo de z), el cubo a 3 sobre el agua
        self.rueda(px + 8, S + 3, pz - 2, "z", r=4, paletas=True, gruesa=2)
        # la nave del aserradero, al norte del canal (al sur esta el acantilado)
        x0, z0, x1, z1 = px + 2, pz - 17, px + 22, pz - 5
        S, top = self.edificio(x0, z0, x1, z1, pisos=1, alto=7, eje="x")
        # el eje de la rueda entra en la nave
        for z in range(z1 - 2, pz - 2):
            self.pon(px + 8, S + 3, z, "viga_roble", axis="z")
        # la sierra: el bastidor (dos postes, el travesano y las hojas de hierro) y el carro con el tronco
        xs = x0 + 8
        zc = (z0 + z1) // 2
        for z in (zc - 2, zc + 2):
            for y in range(S + 1, S + 6):
                self.pon(xs, y, z, "viga_roble", axis="y")
        for z in range(zc - 2, zc + 3):
            self.pon(xs, S + 6, z, "viga_roble", axis="z")
        for z in range(zc - 1, zc + 2):
            for y in (S + 3, S + 4):
                self.pon(xs, y, z, "barrotes")
        for x in range(x0 + 2, x1 - 1):
            self.pon(x, S + 1, zc, "madera_roble_losa", type="bottom")
        for x in range(xs + 1, xs + 8):
            self.pon(x, S + 2, zc, "tronco_roble", axis="x")
        for x in range(x0 + 2, xs - 1):
            self.pon(x, S + 2, zc, "tablones", axis="x")
        for x in range(x0 + 1, x1):
            for z in range(z0 + 1, z1):
                if self.suelo_libre(x, z) and self.ruido(x, z, 0.4, 9) > 0.0:
                    self.pon(x, S + 1, z, "serrin")
        self.puerta(x1, zc + 3, "east", ancha=True)
        self.pon((x0 + x1) // 2, top - 1, zc + 3, "farol", hanging="true", waterlogged="false")

    # ------------------------------------------------------------------ la herreria de anclas (en la poza del sur)
    def herreria(self):
        """La herreria de las anclas, junto a la poza de la cascada del sur: el martinete (el mazo que mueve la rueda de agua:
        la rueda en un canal y el mazo de hierro sobre el yunque grande), la fragua con su chimenea, yunques, anclas hechas,
        barriles y la leña."""
        S = SUELO
        px, pz = 10912, -4619
        for x in range(px + 3, px + 12):
            for z in range(pz - 3, pz + 4):
                if abs(z - pz) == 3:
                    for y in range(S - 2, S + 1):
                        self.pon(x, y, z, PIEDRA)
                else:
                    self.pon(x, S - 2, z, PIEDRA)
                    for y in (S - 1, S):
                        self.pon(x, y, z, "minecraft:water")
                    self.pon(x, S + 1, z, "minecraft:air")
                self.ocupado.add((x, z))
        for z in range(pz - 3, pz + 4):
            for y in range(S - 2, S + 1):
                self.pon(px + 12, y, z, PIEDRA)
        self.rueda(px + 7, S + 3, pz - 2, "z", r=4, paletas=True, gruesa=2)
        x0, z0, x1, z1 = px + 2, pz - 17, px + 26, pz - 5
        S, top = self.edificio(x0, z0, x1, z1, pisos=1, alto=7, eje="x")
        for z in range(z1 - 3, pz - 2):
            self.pon(px + 7, S + 3, z, "viga_roble", axis="z")
        # el martinete: el arbol de levas (el eje) y el mazo sobre el yunque grande
        xm = px + 7
        zm = z1 - 3
        self.pon(xm + 1, S + 3, zm, "viga_roble", axis="x")
        for x in range(xm + 1, xm + 6):
            self.pon(x, S + 4, zm, "viga_roble", axis="x")
        self.pon(xm + 5, S + 3, zm, "planchas_hierro")
        self.pon(xm + 5, S + 1, zm, "yunque", facing="east")
        self.pon(xm + 3, S + 1, zm, "madera_roble")
        self.pon(xm + 3, S + 2, zm, "madera_roble_valla")
        # la fragua (de ladrillo) con su chimenea por el tejado
        fx0, fz0 = x1 - 5, z0 + 1
        for x in range(fx0, fx0 + 4):
            for z in range(fz0, fz0 + 3):
                self.pon(x, S + 1, z, "ladrillo_cocido")
        self.pon(fx0 + 1, S + 2, fz0 + 1, "brasero")
        self.pon(fx0 + 2, S + 2, fz0 + 1, "brasero")
        for y in range(S + 4, top + 12):
            for x in range(fx0 + 1, fx0 + 3):
                for z in range(fz0 + 1, fz0 + 3):
                    borde = True
                    self.pon(x, y, z, "ladrillo_cocido")
        self.pon(fx0 + 1, top + 12, fz0 + 1, "remate_chimenea")
        self.pon(fx0 + 2, top + 12, fz0 + 2, "remate_chimenea")
        # yunques, anclas hechas, barriles y leña
        for (dx, dz, cosa, f) in ((10, 5, "yunque", "south"), (14, 5, "yunque", "south"), (12, 9, "ancla", "north"),
                                  (14, 9, "ancla", "north"), (16, 9, "ancla", "north"), (2, 2, "barril", None),
                                  (3, 2, "barril", None), (2, 3, "lena", None), (3, 3, "lena", None), (4, 3, "lena", None)):
            x, z = x0 + dx, z0 + dz
            if self.suelo_libre(x, z):
                if cosa == "barril":
                    self.pon(x, S + 1, z, "barril", axis="y")
                elif cosa == "lena":
                    self.pon(x, S + 1, z, "lena", axis="x")
                    self.pon(x, S + 2, z, "lena", axis="x")
                else:
                    self.pon(x, S + 1, z, cosa, facing=f)
        self.puerta(x1, z0 + 6, "east", ancha=True)
        self.pon(x0 + 12, top - 1, z0 + 6, "farol", hanging="true", waterlogged="false")
        # anclas grandes en el patio, delante de la puerta
        for dz in (-2, 2):
            self.pon(x1 + 3, S + 1, z0 + 6 + dz, "ancla", facing="east")

    # ------------------------------------------------------------------ los almacenes y la casa del maestro
    def almacenes(self):
        """Los almacenes de pertrechos (dos naves de dos pisos) y la casa del maestro de obras (tres pisos, con su torre)."""
        lista = ((10840, -4752, 10890, -4740), (10872, -4712, 10922, -4700))
        for (x0, z0, x1, z1) in lista:
            S, top = self.edificio(x0, z0, x1, z1, pisos=2, alto=5)
            for x in range(x0 + 2, x1 - 1, 3):
                for z in (z0 + 1, z1 - 1):
                    for y in (S + 1, S + 6):
                        cosa = ("barril", "caja", "sacos", "rollo_cuerda")[(x + z + y) % 4]
                        if cosa == "barril":
                            self.pon(x, y, z, "barril", axis="y")
                            self.pon(x, y + 1, z, "barril", axis="y")
                        elif cosa in ("sacos", "rollo_cuerda"):
                            self.pon(x, y, z, cosa, facing="north")
                        else:
                            self.pon(x, y, z, "caja")
                            self.pon(x, y + 1, z, "caja_vieja")
            for y in range(S + 1, S + 6):
                self.pon(x1 - 1, y, (z0 + z1) // 2, "escalera_mano_roble", facing="west")
            self.pon(x1 - 1, S + 5, (z0 + z1) // 2, "escalera_mano_roble", facing="west")
            self.puerta((x0 + x1) // 2, z1, "south", ancha=True)
            self.puerta(x0 + 6, z0, "north")
            for x in range(x0 + 8, x1, 16):
                self.pon(x, S + 4, (z0 + z1) // 2, "farol", hanging="true", waterlogged="false")
        # la casa del maestro de obras
        x0, z0, x1, z1 = 10960, -4664, 10978, -4652
        S, top = self.edificio(x0, z0, x1, z1, pisos=3, alto=5)
        self.puerta((x0 + x1) // 2, z1, "south", ancha=True)
        for y in range(S + 1, top):
            self.pon(x1 - 1, y, z0 + 1, "escalera_mano_roble", facing="west")
        for k in range(3):
            y = S + 5 * k + 1
            self.pon(x0 + 3, y, z0 + 3, "mesa_roble")
            self.pon(x0 + 4, y, z0 + 3, "mesa_roble")
            self.pon(x0 + 3, y + 1, z0 + 3, "vela_blanca", velas="2")
            self.pon(x0 + 2, y, z0 + 3, "silla_roble", facing="east")
            self.pon(x0 + 6, y, z0 + 1, "estanteria_roble")
            self.pon(x0 + 7, y, z0 + 1, "estanteria_roble")
            self.pon((x0 + x1) // 2, y + 3, (z0 + z1) // 2, "farol", hanging="true", waterlogged="false")
        self.pon(x0 + 3, S + 7, z0 + 3, "libros", cuantos="3")
        self.pon(x0 + 4, S + 12, z0 + 3, "atril", facing="south")
        self.pon((x0 + x1) // 2, top + 2, z1 + 1, "escudo_pared", facing="south")
        self.pon((x0 + x1) // 2, S + 4, z1 + 1, "estandarte_puerto", facing="south")

    # ------------------------------------------------------------------ el patio de la madera
    def patio_madera(self):
        """El patio de la madera: pilas de troncos (en piramide, con calzos), de vigas labradas y de tablones con sus
        rastreles, los fosos de aserrar (un tronco sobre el foso) y cuadernas sueltas apoyadas."""
        S = SUELO
        rng = random.Random(4141)
        sitios = []
        for z in range(-4758, -4716, 9):
            for x in range(self.x_pie(z) + 14, self.x_costa(z) - 22, 14):
                if all((xx, zz) not in self.ocupado for xx in range(x - 1, x + 11) for zz in range(z - 1, z + 6)):
                    sitios.append((x, z))
        for i, (x, z) in enumerate(sitios):
            tipo = i % 4
            if tipo == 0:          # troncos en piramide
                for fila, (a, b) in enumerate(((0, 5), (0, 4), (1, 3))):
                    for dz in range(a, b + 1):
                        for dx in range(0, 10):
                            self.pon(x + dx, S + 1 + fila, z + dz, "tronco_roble", axis="x")
                for dx in (1, 8):
                    for dz in (-1, 6):
                        self.pon(x + dx, S + 1, z + dz, "madera_roble_losa", type="bottom")
            elif tipo == 1:        # tablones
                for dx in range(0, 9):
                    for dz in range(0, 4):
                        for y in range(S + 1, S + 3 + (dz % 2)):
                            self.pon(x + dx, y, z + dz, "tablones", axis="x")
            elif tipo == 2:        # vigas labradas
                for dx in range(0, 10):
                    for dz in (0, 1, 2, 4, 5):
                        for y in range(S + 1, S + 1 + (2 if dz != 2 else 1)):
                            self.pon(x + dx, y, z + dz, "viga_roble", axis="x")
            else:                  # el foso de aserrar
                for dx in range(0, 8):
                    for dz in range(1, 4):
                        for y in (S - 1, S):
                            self.pon(x + dx, y, z + dz, "minecraft:air")
                        self.pon(x + dx, S - 2, z + dz, "serrin" if False else "tierra")
                        self.pon(x + dx, S - 1, z + dz, "serrin")
                for dx in range(0, 8):
                    for dz in (0, 4):
                        self.pon(x + dx, S, z + dz, "viga_roble", axis="x")
                for dx in range(-1, 9):
                    self.pon(x + dx, S + 1, z + 2, "tronco_roble", axis="x")
                for dx in (0, 7):
                    self.pon(x + dx, S + 1, z + 1, "madera_roble_valla")
                    self.pon(x + dx, S + 1, z + 3, "madera_roble_valla")
            for xx in range(x - 1, x + 11):
                for zz in range(z - 1, z + 6):
                    self.ocupado.add((xx, zz))

    # ------------------------------------------------------------------ la puerta del astillero
    def puerta_astillero(self, z=-4556):
        """La puerta del astillero, al sur (donde llega el muelle del cabo): una muralla de piedra de 9 de alto con almenas del
        pie del acantilado al agua, el paso del muelle por un arco entre dos torres, el escudo y los estandartes."""
        S = SUELO
        xa, xb = self.x_pie(z) - 1, self.x_costa(z)
        xc = xb - 9
        for x in range(xa, xb + 1):
            for zz in (z, z + 1, z + 2):
                cima = self.cima(x, zz) if self.dentro_t(x, zz) else S
                base = min(cima, S) if self.es_tira(x, zz) or self.es_mar(x, zz) else S
                for y in range(base, S + 9):
                    self.pon(x, y, zz, MUSGO if y <= S + 1 else PIEDRA)
                self.ocupado.add((x, zz))
            self.pon(x, S + 9, z, PIEDRA + "_cornisa", facing="north")
            self.pon(x, S + 9, z + 2, PIEDRA + "_cornisa", facing="south")
            self.pon(x, S + 9, z + 1, "losas_puerto")
            if x % 3 != 0:
                self.pon(x, S + 10, z, PIEDRA)
                self.pon(x, S + 10, z + 2, PIEDRA)
                self.pon(x, S + 11, z, PIEDRA + "_losa", type="bottom")
                self.pon(x, S + 11, z + 2, PIEDRA + "_losa", type="bottom")
        # el paso del muelle: 7 de ancho y 7 de alto con el arco
        for x in range(xc - 3, xc + 4):
            a = abs(x - xc)
            for zz in (z, z + 1, z + 2):
                for y in range(S + 1, S + 9):
                    hueco = y <= S + 5 or (y == S + 6 and a <= 2) or (y == S + 7 and a <= 1)
                    if hueco:
                        self.pon(x, y, zz, "minecraft:air")
                    elif zz != z + 1:
                        self.pon(x, y, zz, LISA)
                self.pon(x, S, zz, "adoquin_puerto")
        # las torres a los lados del paso, mas altas, con su tejado
        from torres import Torre
        for xt in (xc - 7, xc + 7):
            if xt > xb - 1:
                xt = xb - 2
            Torre(_Mascara(self), xt, z + 1, S, 3.6, 16, self.rng, techo="cono", piedra=PIEDRA, bandera=True,
                  cimiento=lambda x, zz: (self.cima(x, zz) - 1) if self.dentro_t(x, zz) else S).hacer()
        self.pon(xc, S + 8, z - 1, "escudo_pared", facing="north")
        self.pon(xc, S + 8, z + 3, "escudo_pared", facing="south")
        for dx in (-2, 2):
            self.pon(xc + dx, S + 7, z - 1, "estandarte_puerto", facing="north")
        for dx in (-4, 4):
            self.pon(xc + dx, S + 4, z + 3, "farol_pared", facing="south")
            self.pon(xc + dx, S + 4, z - 1, "farol_pared", facing="north")

    # ------------------------------------------------------------------ las farolas
    def farolas(self):
        """Farolas por las calles de entre las naves y el patio (cada 16, en sitios libres)."""
        S = SUELO
        for b in self.bandas:
            for x in range(b.xw - 10, b.xe - 2, 16):
                z = b.za + 1
                if (x, z) not in self.ocupado and self.libre(x, S + 1, z):
                    self.pon(x, S + 1, z, "farola")
                    self.ocupado.add((x, z))
        for z in range(ZA, -4560, 20):
            for x in range(self.x_pie(z) + 12, self.x_costa(z) - 8, 24):
                if (x, z) in self.ocupado or not self.es_tira(x, z) or x >= 10950 and z >= -4640:
                    continue
                if any((x + a, z + c) in self.ocupado for a in (-2, 0, 2) for c in (-2, 0, 2)):
                    continue
                if self.libre(x, S + 1, z):
                    self.pon(x, S + 1, z, "farola")
                    self.ocupado.add((x, z))

    # ------------------------------------------------------------------ todo
    def hacer(self):
        self.rellenar_bandas()
        self.suelo()
        # el barrio de los pescadores, en la punta del noroeste
        from pescadores import Pescadores
        self.pescadores = Pescadores(self)
        self.pescadores.hacer()
        for b in self.bandas:
            self.nave(b)
            self.grada(b)
            nombre, etapa = ETAPAS[b.k]
            self.barco(b, nombre, etapa)
            self.serrin_nave(b)
        # las gruas de los muelles de las darsenas: en la calle de cada banda, junto al agua, con el brazo sobre la darsena
        for b in self.bandas[1:]:
            self.grua(b.xe - 7, b.za + 3, "north", carga=("caja", "barril", "tablones", "caja")[b.k % 4])
        for b in self.bandas:
            self.calle(b)
        self.dique()
        self.cordeleria()
        self.veleria()
        self.serreria()
        self.herreria()
        self.almacenes()
        self.patio_madera()
        self.puerta_astillero()
        self.farolas()
        self.o.unir()
        # (parte 12b) nada flotando: lo que cuelga sin techo sube con su cadena y lo suelto se quita
        import flotantes as Fl
        import entradas as En
        En.arreglar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])     # (parte 12c)
        Fl.asentar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])
        return self.o


class _Mascara:
    """La obra vista a traves de `Astillero.pon` (sin pisar lo del puerto), para lo que pone bloques por su cuenta."""

    def __init__(self, a):
        self.a = a

    def poner(self, x, y, z, b, **p):
        self.a.pon(x, y, z, b, **p)

    def que(self, x, y, z):
        return self.a.o.que(x, y, z)

    def get(self, x, y, z):
        return self.a.o.get(x, y, z)


def anillo(r0, r1, n=None):
    """Las celdas (u, v) de un anillo de radios r0 a r1 unido por las caras: donde dos celdas solo se tocan por una arista, la
    de fuera de las dos que faltan."""
    n = n or int(math.ceil(r1)) + 1
    c = {(u, v) for u in range(-n, n + 1) for v in range(-n, n + 1) if r0 <= math.hypot(u, v) <= r1}
    for (u, v) in sorted(c):
        for (du, dv) in ((1, 1), (1, -1)):
            if (u + du, v + dv) in c and (u + du, v) not in c and (u, v + dv) not in c:
                a, b = (u + du, v), (u, v + dv)
                c.add(a if math.hypot(*a) >= math.hypot(*b) else b)
    return c


def _dir(a, b):
    return {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[(a, b)]


def main():
    args = sys.argv[1:]
    import time
    t0 = time.time()
    t = Terreno(TERRENO)
    a = Astillero(t)
    o = a.hacer()
    print("astillero: bloques", o.cuantos(), "estados", len(o.paleta), "%.1f s" % (time.time() - t0))
    for b in a.bandas:
        print("nave", b.k, "z", b.za, b.zn, b.zs, "x", b.xw, b.xe)
    if "--vistas" in args:
        from vista import Vista
        d = args[args.index("--vistas") + 1]
        os.makedirs(d, exist_ok=True)
        # el terreno de alrededor (la capa de arriba) y el agua, para ver la obra en su sitio
        for x in range(o.x0, o.x0 + o.sx):
            for z in range(o.z0, o.z0 + o.sz):
                if not a.dentro_t(x, z):
                    continue
                yt = a.cima(x, z)
                if a.es_mar(x, z):
                    if o.get(x, 63, z) == 0:
                        o.poner(x, 63, z, "hielo")
                    continue
                for y in range(yt - 2, yt + 1):
                    if o.dentro(x, y, z) and o.get(x, y, z) == 0:
                        o.poner(x, y, z, "hierba_verde" if y == yt and a.tipo(x, z) == P_TIRA else "caliza_acantilado")
        for x in range(o.x0, o.x0 + o.sx):
            for z in range(o.z0, o.z0 + o.sz):
                for y in range(o.y0, o.y0 + o.sy):
                    if o.paleta[o.get(x, y, z)].startswith("minecraft:water"):
                        o.poner(x, y, z, "hielo" if y == 63 else "minecraft:air")
        v = Vista(o, {})
        cajas = {
            "1_bateria": ((10960, 112, -4930), (10800, 80, -4850)),
            "2_mar": ((10930, 78, -4880), (10830, 74, -4870)),
            "3_nave_dentro": ((10736, 73.6, -4867), (10790, 73, -4860)),
            "4_alto": ((10930, 150, -4760), (10790, 70, -4870)),
            "5_grua": ((10835, 72, -4900), (10790, 78, -4880)),
            "6_tierra": ((10650, 100, -4800), (10760, 75, -4870)),
            "7_nave4": ((10800, 73.6, -4806), (10850, 76, -4812)),
            "8_nave0": ((10690, 73.6, -4910), (10735, 70, -4915)),
            "9_nave1": ((10715, 73.6, -4884), (10760, 72, -4890)),
            "11_sur": ((10980, 130, -4690), (10850, 70, -4760)),
            "12_serreria": ((10735, 80, -4805), (10705, 70, -4826)),
            "13_herreria": ((10955, 80, -4605), (10925, 70, -4625)),
            "14_puerta": ((11075, 75, -4525), (11105, 72, -4556)),
            "15_dique": ((10945, 78, -4815), (10905, 75, -4795)),
            "16_cordeleria": ((10760, 70.6, -4768), (10850, 69, -4768)),
            "17_veleria": ((10790, 74.6, -4785), (10830, 73, -4782)),
        }
        solo = args[args.index("--solo") + 1].split(",") if "--solo" in args else None
        q = v.quads()
        print("caras:", len(q), "%.1f s" % (time.time() - t0))
        for nombre, (cam, mira) in cajas.items():
            if solo and nombre.split("_")[0] not in solo:
                continue
            v.dibujar(os.path.join(d, nombre + ".png"), cam=cam, mira=mira, quads=q, fov=70, ancho=1280, alto=720,
                      sol=(-0.45, 0.62, -0.62), niebla=700)
            print(nombre, "%.1f s" % (time.time() - t0))
    if "--guardar" in args:
        print(o.guardar())
    return a


if __name__ == "__main__":
    main()
