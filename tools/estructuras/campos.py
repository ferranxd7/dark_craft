"""Los campos y las aldeas de la Ciudad Portuaria (parte 10y; respuesta 23 del formulario de 50: "el resto de la region: campos
y aldeas", y la 25: "con un nivel de detalle extremo"): en lo alto, detras de la ciudad (de la puerta del oeste tierra
adentro), tres aldeas con sus campos unidas por un camino y una hilera de molinos de viento sobre la garganta. Tres obras
(`obra.py`) encima del terreno, que se lee de `campos_terreno.npz` (de `ProbarTerreno puerto ... 9700 10700 -5600 -2700` y
`Terreno(...).guardar()`: **si cambia el terreno, sacarlo otra vez y volver a hacer las obras**):

- `puerto_campos_oeste`: **el arrabal de la puerta** (el camino real que sale de la puerta del oeste de la muralla, la calle
  de las casas, la plaza con la iglesia —la nave con su portada de parteluz, el campanario con su chapitel y la campana, el
  cementerio con sus cipreses—, el pozo, el crucero, el meson, los huertos de detras) y **la granja del sur** (la casa, el
  pajar, el corral con su abrevadero, almiares, la lena y el pozo);
- `puerto_campos_molinos`: **los molinos de viento** en lo alto, sobre la garganta del rio (torres de cal sobre su zocalo de
  piedra con la caperuza de pizarra, las cuatro aspas de varas y el palo de gobierno; dentro la piedra del molino y los
  sacos) y **la aldea del molino** (la calle, la plazuela con la fuente, el crucero, la panaderia, la herreria y el meson);
- `puerto_campos_norte`: **el puente de la garganta** del Rio de Hiel (un arco de borde a borde, como los de la ciudad, con la
  rosca en relieve, la cornisa, el pretil, una cruz y farolas) y **la aldea del norte** (la calle, la ermita con su espadana,
  el pozo y el huerto de frutales).

Y alrededor de todo, los campos (cada uno cercado por un muro de piedra seca, un seto o una valla que siguen los caminos y lo
de alrededor, con su cancela de cara a la aldea): de trigo con amapolas, de cebada, en barbecho, arados, huertas, vinas en
espaldera, olivares, huertos de frutales y prados con almiares; robles sueltos y las plantas del prado donde no hay nada (en
los chunks de las obras la vegetacion del mundo no pone nada).

    python3 tools/estructuras/campos.py [--vistas carpeta [--solo 1,2]] [--guardar]
"""
import math
import os
import random
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from obra import Obra  # noqa: E402
from puerto import Terreno  # noqa: E402
from casas import Casa  # noqa: E402
from torres import Torre  # noqa: E402

TERRENO = os.path.join(AQUI, "campos_terreno.npz")
P_ALTO, P_GARGANTA = 4, 8
PINTURAS = ("azul", "verde", "roja")
PLANTAS = ("hierba_alta_verde", "hierba_alta_verde", "flores_prado", "trebol", "espigas", "flores_azules")
PIEDRA, LISA, MUSGO = "sillar_puerto", "sillar_puerto_liso", "sillar_puerto_musgoso"
CAL = "enlucido_puerto"
OPUESTO = {"east": "west", "west": "east", "north": "south", "south": "north"}
DIRS = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}
# el final del camino de la puerta del oeste de la muralla (obra puerto_murallas: llega hasta x = 10650)
PUERTA_OESTE = (10650, -3499.5)


def hacia(vx, vz):
    if abs(vx) >= abs(vz):
        return "east" if vx > 0 else "west"
    return "south" if vz > 0 else "north"


class Area:
    """Una obra de los campos: su caja, su terreno y las ayudas para ponerlo todo encima."""

    def __init__(self, t, nombre, x0, z0, x1, z1, y0, y1, semilla):
        self.t = t
        self.huertos = set()                  # (12c) las celdas de los huertos (no delante de una puerta)
        self.nombre = nombre
        self.X0, self.Z0, self.X1, self.Z1 = x0, z0, x1, z1
        self.o = Obra(nombre, x0, y0, z0, x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1)
        self.rng = random.Random(semilla)
        self.nrng = np.random.default_rng(semilla)
        n = (x1 - x0 + 1, z1 - z0 + 1)
        self.ocupado = np.zeros(n, bool)     # lo que ya tiene algo (caminos, casas, campos...)
        self.via = np.zeros(n, bool)         # los caminos (las plazas los allanan)
        # la cima de cada columna (las plazas la allanan: lo que se pone despues ya la ve allanada)
        self.Y = np.array(t.y[x0 - t.x0:x1 - t.x0 + 1, z0 - t.z0:z1 - t.z0 + 1], dtype=int)
        self.cercas = np.zeros(n, bool)      # los muros, setos y vallas de los campos (los comparten los de al lado)
        self.casas = []
        self.sitios = {}                     # nombre -> (x, y, z): para las vistas y las pruebas

    # ------------------------------------------------------------------ ayudas
    def dentro(self, x, z):
        return self.X0 <= x <= self.X1 and self.Z0 <= z <= self.Z1

    def y(self, x, z):
        if self.X0 <= x <= self.X1 and self.Z0 <= z <= self.Z1:
            return int(self.Y[x - self.X0, z - self.Z0])
        return int(self.t.y[x - self.t.x0, z - self.t.z0])

    def tipo(self, x, z):
        return int(self.t.p[x - self.t.x0, z - self.t.z0])

    def alto(self, x, z):
        """Si la columna es de lo alto (tierra firme y sin agua: ni la garganta ni el acantilado; tierra adentro, fuera de lo
        que mira `mapa/Puerto`, tambien, salvo el cauce y la orilla de los rios)."""
        if not self.dentro(x, z):
            return False
        i, j = x - self.t.x0, z - self.t.z0
        return (int(self.t.p[i, j]) in (P_ALTO, 0) and self.t.agua[i, j] <= self.t.y[i, j] + 1
                and not (int(self.t.fl[i, j]) & 33))

    def pon(self, x, y, z, b, **p):
        self.o.poner(x, y, z, b, **p)

    def get(self, x, y, z):
        return self.o.que(x, y, z)

    def libre(self, x, y, z):
        return self.get(x, y, z) in ("#nada", "minecraft:air")

    def ocup(self, x, z):
        return (not self.dentro(x, z)) or bool(self.ocupado[x - self.X0, z - self.Z0])

    def marcar(self, xa, za, xb, zb):
        xa, xb = max(min(xa, xb), self.X0), min(max(xa, xb), self.X1)
        za, zb = max(min(za, zb), self.Z0), min(max(za, zb), self.Z1)
        if xa <= xb and za <= zb:
            self.ocupado[xa - self.X0:xb - self.X0 + 1, za - self.Z0:zb - self.Z0 + 1] = True

    def libre_area(self, xa, za, xb, zb):
        return all(self.alto(x, z) and not self.ocup(x, z) for x in range(xa, xb + 1) for z in range(za, zb + 1))

    def ruido(self, x, z, f=0.07, s=0.0):
        return (math.sin(x * f * 1.3 + s) + math.sin(z * f * 1.1 + 2.1 * s) + math.sin((x + z) * f * 0.7 + 4.3 + s)) / 3.0

    def maximo(self, cols):
        return max(self.y(x, z) for x, z in cols if self.dentro(x, z))

    def colgar(self, x, z, y_techo, y_cosa, cosa, **p):
        """Algo colgado del techo (el bloque y_techo): la cadena hasta encima y la cosa en y_cosa."""
        for yy in range(y_cosa + 1, y_techo):
            self.pon(x, yy, z, "cadena_hierro", axis="y")
        self.pon(x, y_cosa, z, cosa, **p)

    def cimientos(self, cols, hasta, material=PIEDRA):
        for x, z in cols:
            for yy in range(self.y(x, z) + 1, hasta + 1):
                self.pon(x, yy, z, material)

    # ------------------------------------------------------------------ los caminos
    def camino(self, pts, ancho=3, centro="grava", orilla="tierra", poste=0, farolas=0):
        """Un camino por una linea quebrada que sigue el terreno: el centro de grava con piedras de rio a ratos y las orillas
        de tierra pisada, sin plantas encima; un poste del camino cada `poste` a un lado y una farola cada `farolas` al otro."""
        hechas = set()
        andado, ultimo, ultima = 0.0, 0.0, -1e9
        ks = np.arange(-ancho / 2.0 + 0.25, ancho / 2.0, 0.5)
        for a, b in zip(pts[:-1], pts[1:]):
            a, b = np.array(a, float), np.array(b, float)
            d = b - a
            ln = float(np.hypot(*d))
            if ln < 1e-6:
                continue
            u = d / ln
            n = np.array([-u[1], u[0]])
            t = 0.0
            while t <= ln + 1e-6:
                c = a + u * t
                for k in ks:
                    q = c + n * k
                    x, z = int(math.floor(q[0])), int(math.floor(q[1]))
                    if (x, z) in hechas or not self.alto(x, z):
                        continue
                    hechas.add((x, z))
                    g = self.y(x, z)
                    borde = abs(k) > ancho / 2.0 - 0.6
                    m = orilla if borde else centro
                    if centro == "grava" and not borde and self.ruido(x, z, 0.5, 3) > 0.55:
                        m = "piedra_rio"
                    self.pon(x, g, z, m)
                    self.ocupado[x - self.X0, z - self.Z0] = True
                    self.via[x - self.X0, z - self.Z0] = True
                if farolas and andado + t - ultima >= farolas:
                    q = c - n * (ancho / 2.0 + 1.0)
                    x, z = int(math.floor(q[0])), int(math.floor(q[1]))
                    if self.alto(x, z) and not self.ocup(x, z):
                        self.pon(x, self.y(x, z) + 1, z, "farola")
                        self.ocupado[x - self.X0, z - self.Z0] = True
                        ultima = andado + t
                if poste and andado + t - ultimo >= poste:
                    q = c + n * (ancho / 2.0 + 1.0)
                    x, z = int(math.floor(q[0])), int(math.floor(q[1]))
                    if self.alto(x, z) and not self.ocup(x, z):
                        self.pon(x, self.y(x, z) + 1, z, "poste_camino", facing=hacia(-n[0], -n[1]))
                        self.ocupado[x - self.X0, z - self.Z0] = True
                        ultimo = andado + t
                t += 0.5
            andado += ln
        return hechas

    def plaza(self, xa, za, xb, zb, material="piedra_rio"):
        """Una plaza empedrada y allanada (a la altura del medio: se rellena de piedra lo que queda por debajo y se quita lo que
        sobresale), tambien por donde pasan los caminos."""
        cols = [(x, z) for x in range(xa, xb + 1) for z in range(za, zb + 1)
                if self.alto(x, z) and (not self.ocup(x, z) or self.via[x - self.X0, z - self.Z0])]
        if not cols:
            return
        L = int(round(float(np.median([self.y(x, z) for x, z in cols]))))
        for x, z in cols:
            g = self.y(x, z)
            for yy in range(g + 1, L):
                self.pon(x, yy, z, PIEDRA)
            for yy in range(L + 1, g + 1):
                self.pon(x, yy, z, "minecraft:air")
            m = material if self.ruido(x, z, 0.6, 1.7) < 0.45 else "grava"
            self.pon(x, L, z, m)
            self.Y[x - self.X0, z - self.Z0] = L
        self.marcar(xa, za, xb, zb)
        return L

    # ------------------------------------------------------------------ las casas
    def factible(self, cara, xf, za, ancho, fondo):
        zs = range(za, za + ancho)
        xs = range(xf - fondo + 1, xf + 1) if cara == "east" else range(xf, xf + fondo)
        cols = [(x, z) for x in xs for z in zs]
        if not all(self.alto(x, z) and not self.ocup(x, z) for x, z in cols):
            return None
        # (parte 12c) delante de la fachada, dos de fondo sin huertos: el rellano de la puerta y sus peldanos (antes podia
        # caer delante el huerto de otra casa, con la valla pegada a la puerta)
        sg = 1 if cara == "east" else -1
        if any((xf + sg * k, z) in self.huertos for k in (1, 2, 3, 4) for z in zs):
            return None
        ys = [self.y(x, z) for x, z in cols]
        if max(ys) - min(ys) > 5:
            return None
        return max(ys)

    def casa(self, cara, xf, za, ancho, fondo=9, pisos=None, estilo=None, tienda=None, libres=(True, True)):
        """Una casa (`casas.Casa`) con su base en lo mas alto del terreno de debajo y cimientos de piedra hasta el terreno; un
        escalon delante de la puerta si la calle queda mas baja."""
        r = self.rng
        base = self.factible(cara, xf, za, ancho, fondo)
        if base is None:
            return None
        zs = range(za, za + ancho)
        # (parte 12c) el suelo de la casa, por lo menos a la altura de lo de delante (una plaza o una calle mas alta): si no,
        # la puerta quedaba hundida, con un escalon de dos delante
        sgf = 1 if cara == "east" else -1
        delante = [self.y(xf + sgf * k, z) for k in (1, 2) for z in zs if self.dentro(xf + sgf * k, z)]
        if delante and max(delante) > base and max(delante) - base <= 3:
            base = max(delante)
        xs = range(xf - fondo + 1, xf + 1) if cara == "east" else range(xf, xf + fondo)
        # (parte 12c) la puerta de atras, solo si detras (tres de fondo) el suelo queda a la altura del de la casa y libre: si
        # no, daba a un escalon de dos, a una cerca o al muro de un campo
        xat = xf + sgf * (-fondo)            # la primera columna de detras de la pared de atras
        atras = [(xat - sgf * k, z) for k in range(3) for z in zs[1:-1]]
        puerta_atras = all(self.dentro(x, z) and self.alto(x, z) and not self.ocup(x, z) and self.y(x, z) == base
                           for x, z in atras)
        self.cimientos([(x, z) for x in xs for z in zs], base)
        if pisos is None:
            pisos = r.choice([0, 1, 1, 1, 2])
        if estilo is None:
            q = r.random()
            estilo = "enlucido" if q < 0.55 else ("piedra" if q < 0.85 else "entramado")
        c = Casa(self.o, xf, za, ancho, fondo, cara, pisos, np.random.default_rng(r.randrange(1 << 30)), estilo=estilo,
                 tejado="frontal" if r.random() < 0.6 or ancho >= 9 else "lateral",
                 voladizo=1 if estilo == "entramado" else 0, pintura=r.choice(PINTURAS), tienda=tienda, libres=libres,
                 glicinia=r.random() < 0.18, bandera=False, gallardete=False, base=base, puerta_atras=puerta_atras)
        c.hacer()
        self.casas.append(c)
        sg = -1 if cara == "east" else 1
        self.marcar(xf + sg * (fondo - 1), za - (1 if libres[0] else 0), xf - sg, za + ancho - 1 + (1 if libres[1] else 0))
        if c.a_puerta_atras is not None:
            # (parte 12c) detras, la franja de la puerta de atras libre (sin la cerca de un campo): la del huerto, a 1
            self.marcar(xat, za, xat, za + ancho - 1)
        # (parte 12c) lo de delante de la fachada, reservado (sin huertos, vallas ni arboles); el rellano de la puerta y sus
        # peldanos los pone `entradas.arreglar` al final (antes, un peldano pegado a la puerta, sin rellano)
        self.marcar(xf - sg, za, xf - sg * 4, za + ancho - 1)
        return c

    def fila(self, cara, xf, z0, z1, fondo=9, pisos=None, huerto=True, tiendas=()):
        """Una fila de casas de cara a la calle (de z0 a z1), de 5 a 8 de ancho, pegadas o con un paso de 3 a 5 entre dos (sus
        lados libres llevan aleros y ventanas); detras de cada una, su huerto."""
        r = self.rng
        plan = []
        z = z0
        while z + 4 <= z1:
            ancho = min(r.choice([5, 6, 6, 7, 7, 8]), z1 - z + 1)
            if ancho < 5:
                break
            if self.factible(cara, xf, z, ancho, fondo) is None:
                z += 2
                continue
            hueco = 0 if r.random() < 0.6 else r.choice([3, 4, 5])
            plan.append((z, ancho))
            z += ancho + hueco
        tiendas = list(tiendas)
        for k, (z, ancho) in enumerate(plan):
            norte = k == 0 or plan[k - 1][0] + plan[k - 1][1] < z
            sur = k == len(plan) - 1 or z + ancho < plan[k + 1][0]
            tienda = tiendas.pop(0) if tiendas and ancho >= 6 else None
            c = self.casa(cara, xf, z, ancho, fondo, pisos=pisos, tienda=tienda, libres=(norte, sur))
            if c is None:
                continue
            atras = xf - fondo if cara == "east" else xf + fondo
            if not huerto:
                if c.a_puerta_atras is not None:
                    # (parte 12c) sin huerto, lo de detras de la puerta de atras libre (dos mas)
                    za_ = c.Z(c.a_puerta_atras)
                    self.marcar(atras - 1, za_ - 1, atras - 2, za_ + 1) if cara == "east" else \
                        self.marcar(atras + 1, za_ - 1, atras + 2, za_ + 1)
                continue
            largo = r.randint(8, 14)
            xa, xb = (atras - largo, atras - 1) if cara == "east" else (atras + 1, atras + largo)
            # (parte 12c) la cancela del huerto, delante de la puerta de atras
            cancela = None
            if c.a_puerta_atras is not None:
                cancela = (xb if cara == "east" else xa, c.Z(c.a_puerta_atras))
            puesto = self.huerto(xa, z, xb, z + ancho - 1, cancela=cancela)
            if not puesto and c.a_puerta_atras is not None:
                za_ = c.Z(c.a_puerta_atras)
                self.marcar(atras - 1, za_ - 1, atras - 2, za_ + 1) if cara == "east" else \
                    self.marcar(atras + 1, za_ - 1, atras + 2, za_ + 1)

    def huerto(self, xa, za, xb, zb, cancela=None):
        """El huerto de detras de una casa: la cerca de valla de roble con su cancela (en `cancela`, si se da: delante de la
        puerta de atras), bancales de berzas y helechos con su senda, a veces un frutal, una cesta o un barril para el agua.
        Devuelve si lo ha puesto."""
        if not self.libre_area(xa, za, xb, zb):
            return False
        r = self.rng
        self.huertos.update((x, z) for x in range(xa, xb + 1) for z in range(za, zb + 1))
        for x in range(xa, xb + 1):
            for z in range(za, zb + 1):
                g = self.y(x, z)
                if x in (xa, xb) or z in (za, zb):
                    self.pon(x, g + 1, z, "madera_roble_valla")
                    continue
                banco = (x - xa) % 3
                if banco == 0:
                    self.pon(x, g, z, "tierra_seca")
                else:
                    self.pon(x, g, z, "tierra")
                    if r.random() < 0.85:
                        self.pon(x, g + 1, z, "trebol" if ((x - xa) // 3) % 2 == 0 else "helecho")
        self.marcar(xa, za, xb, zb)
        # la cancela, en el lado que da a la casa (delante de la puerta de atras, si la hay)
        if cancela is not None:
            xc, zc = cancela
        else:
            zc = (za + zb) // 2
            xc = xb if self.ocup(xb + 1, zc) else xa
        self.pon(xc, self.y(xc, zc) + 1, zc, "madera_roble_cancela", facing="east", open="false", in_wall="false")
        if cancela is not None:
            # (y la senda de la cancela al primer bancal, sin plantas)
            xs_ = xc + (1 if xc == xa else -1)
            self.pon(xs_, self.y(xs_, zc), zc, "tierra")
            self.pon(xs_, self.y(xs_, zc) + 1, zc, "minecraft:air")
        if xb - xa >= 6 and zb - za >= 4 and r.random() < 0.6:
            self.frutal(xa + 2 + (xb - xa) // 2, za + 2 if r.random() < 0.5 else zb - 2, marcar=False)
        if r.random() < 0.4:
            x, z = (xa + 1, za + 1) if r.random() < 0.5 else (xb - 1, zb - 1)
            if cancela is not None and abs(z - cancela[1]) <= 1 and abs(x - cancela[0]) <= 2:
                return True             # (no en la senda de la cancela)
            if r.random() < 0.5:
                self.pon(x, self.y(x, z) + 1, z, "cesta", facing="east")
            else:
                self.pon(x, self.y(x, z) + 1, z, "barril", axis="y")
        return True

    # ------------------------------------------------------------------ los arboles
    def frutal(self, x, z, marcar=True):
        """Un manzano: el tronco corto, la copa redonda de hojas de roble y racimos alrededor."""
        r = self.rng
        g = self.y(x, z)
        alto = r.randint(2, 3)
        for yy in range(g + 1, g + 1 + alto):
            self.pon(x, yy, z, "tronco_roble", axis="y")
        yc = g + alto + 1
        for dx in range(-3, 4):
            for dy in range(-1, 3):
                for dz in range(-3, 4):
                    d = math.sqrt(dx * dx + (dy * 1.35) ** 2 + dz * dz) + 0.5 * self.ruido(x + dx, z + dz, 1.1, dy)
                    if d <= 2.3 and self.libre(x + dx, yc + dy, z + dz):
                        self.pon(x + dx, yc + dy, z + dz, "hojas_roble")
                    elif d <= 3.0 and dy >= 0 and r.random() < 0.4 and self.libre(x + dx, yc + dy, z + dz):
                        self.pon(x + dx, yc + dy, z + dz, "racimo_roble")
        if marcar:
            self.marcar(x - 1, z - 1, x + 1, z + 1)

    def olivo(self, x, z):
        """Un olivo: el tronco corto y torcido de fresno y la copa ancha, gris verdosa, de hojas de sauce (estrechas)."""
        r = self.rng
        g = self.y(x, z)
        self.pon(x, g + 1, z, "tronco_ceniza", axis="y")
        dx, dz = r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        self.pon(x + dx, g + 2, z + dz, "tronco_ceniza", axis="y")
        self.pon(x, g + 2, z, "tronco_ceniza", axis="y")
        cx, cz, yc = x + dx * 0.5, z + dz * 0.5, g + 3
        for ax in range(-3, 4):
            for ay in range(0, 3):
                for az in range(-3, 4):
                    xx, zz = x + ax, z + az
                    d = math.sqrt((xx - cx) ** 2 + ((ay - 0.6) * 1.7) ** 2 + (zz - cz) ** 2) + 0.6 * self.ruido(xx, zz, 1.3, ay)
                    if d <= 2.5 and self.libre(xx, yc + ay, zz):
                        self.pon(xx, yc + ay, zz, "hojas_sauce")
                    elif d <= 3.1 and r.random() < 0.35 and self.libre(xx, yc + ay, zz):
                        self.pon(xx, yc + ay, zz, "racimo_sauce")

    def roble(self, x, z):
        """Un roble de campo: el tronco de 5 a 7, cuatro ramas y la copa ancha e irregular."""
        r = self.rng
        g = self.y(x, z)
        alto = r.randint(5, 7)
        for yy in range(g + 1, g + 1 + alto):
            self.pon(x, yy, z, "tronco_roble", axis="y")
        yc = g + alto
        s = r.random() * 9
        for dx in range(-5, 6):
            for dy in range(-2, 4):
                for dz in range(-5, 6):
                    d = math.sqrt(dx * dx + (dy * 1.6) ** 2 + dz * dz) + 0.9 * self.ruido(x + dx, z + dz, 0.9, dy + s)
                    if d <= 4.2 and self.libre(x + dx, yc + dy, z + dz):
                        self.pon(x + dx, yc + dy, z + dz, "hojas_roble")
                    elif d <= 4.9 and dy >= -1 and r.random() < 0.3 and self.libre(x + dx, yc + dy, z + dz):
                        self.pon(x + dx, yc + dy, z + dz, "racimo_roble")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            self.pon(x + dx, yc, z + dz, "tronco_roble", axis="x" if dx else "z")
            self.pon(x + 2 * dx, yc + 1, z + 2 * dz, "tronco_roble", axis="x" if dx else "z")
        # hojarasca al pie
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if (dx or dz) and r.random() < 0.3 and self.alto(x + dx, z + dz) and not self.ocup(x + dx, z + dz):
                    gg = self.y(x + dx, z + dz)
                    if self.get(x + dx, gg + 1, z + dz) == "#nada":
                        self.pon(x + dx, gg + 1, z + dz, "hojarasca_roble")
        self.marcar(x - 4, z - 4, x + 4, z + 4)

    def robles(self, cada=60, prob=0.5):
        """Algun roble suelto en lo que queda libre (los de la vegetacion del mundo no salen en los chunks de las obras)."""
        r = self.rng
        for x in range(self.X0 + 10, self.X1 - 10, cada):
            for z in range(self.Z0 + 10, self.Z1 - 10, cada):
                xx, zz = x + r.randint(-20, 20), z + r.randint(-20, 20)
                if r.random() < prob and self.libre_area(xx - 5, zz - 5, xx + 5, zz + 5):
                    self.roble(xx, zz)

    def cipres(self, x, z, alto=None):
        """Un cipres de cementerio: alto y estrecho (una columna de hojas de cipres con la cruz de hojas en medio y la punta),
        el tronco solo abajo."""
        r = self.rng
        g = self.y(x, z)
        alto = alto or r.randint(8, 11)
        self.pon(x, g + 1, z, "tronco_pantano", axis="y")
        for yy in range(g + 2, g + alto + 1):
            f = (yy - g) / alto
            self.pon(x, yy, z, "hojas_pantano")
            if 0.2 < f < 0.75:
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (f < 0.62 or (dx + dz + yy) % 2 == 0) and self.libre(x + dx, yy, z + dz):
                        self.pon(x + dx, yy, z + dz, "hojas_pantano")

    # ------------------------------------------------------------------ los campos
    def campo(self, xa, za, xb, zb, tipo, cerca="muro", centro=None):
        """Un campo de xa..xb, za..zb (lo que este libre y en lo alto): cercado por `cerca` (`muro` de piedra seca, `seto` o
        `valla`) por el borde y por donde toca un camino, una casa u otra cosa (las cercas de los campos de al lado se
        comparten), con la cancela del lado que da a `centro`. Los tipos: `trigo` (espigas con alguna amapola), `cebada`
        (hierba dorada), `barbecho` (rastrojo y malas hierbas), `arado` (los surcos de la reja), `huerta` (bancales de
        berzas y helechos con sus sendas), `vina` (hileras en espaldera: postes, el alambre de cuerda y las cepas),
        `olivar` y `frutales` (en marco real), `lino` (en flor, azul), `flores` (doradas) y `prado` (hierba y flores, con
        almiares y a veces un chozo de pastor)."""
        celdas = [(x, z) for x in range(xa, xb + 1) for z in range(za, zb + 1) if self.alto(x, z) and not self.ocup(x, z)]
        if len(celdas) < 0.4 * (xb - xa + 1) * (zb - za + 1):
            return False
        return self.cultivar(celdas, xa, za, xb, zb, tipo, cerca, centro)

    def cultivar(self, celdas, xa, za, xb, zb, tipo, cerca, centro=None):
        """Lo de `campo` en unas celdas cualesquiera (xa..xb, za..zb: lo que ocupan; las hileras, a lo largo de su lado
        largo)."""
        r = self.rng
        dentro = set(celdas)

        def fuera(x, z):
            if (x, z) in dentro:
                return False
            return not (self.dentro(x, z) and self.cercas[x - self.X0, z - self.Z0])

        largo_x = (xb - xa) >= (zb - za)
        bordes = []
        for (x, z) in celdas:
            g = self.y(x, z)
            if any(fuera(x + dx, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                bordes.append((x, z))
                if cerca == "muro":
                    self.pon(x, g + 1, z, "piedra_rio_muro")
                elif cerca == "seto":
                    self.pon(x, g + 1, z, "hojas_roble")
                    if self.ruido(x, z, 0.5, 2.0) > 0.0:
                        self.pon(x, g + 2, z, "hojas_roble")
                else:
                    self.pon(x, g + 1, z, "madera_roble_valla")
                self.cercas[x - self.X0, z - self.Z0] = True
                continue
            i = (z - za) if largo_x else (x - xa)      # la hilera (de lado)
            j = (x - xa) if largo_x else (z - za)      # a lo largo de la hilera
            q = r.random()
            if tipo == "trigo":
                self.pon(x, g, z, "tierra")
                self.pon(x, g + 1, z, "espigas" if q < 0.93 else ("flores_sangre" if q < 0.965 else "flores_prado"))
            elif tipo == "cebada":
                self.pon(x, g, z, "tierra")
                if q < 0.92:
                    self.pon(x, g + 1, z, "hierba_alta_dorada")
            elif tipo == "barbecho":
                self.pon(x, g, z, "tierra_seca" if self.ruido(x, z, 0.9, 5) + 0.3 * (r.random() - 0.5) > -0.15 else "tierra")
                if q < 0.12:
                    self.pon(x, g + 1, z, r.choice(["hierba_alta_marchita", "cardo", "flores_prado"]))
            elif tipo == "arado":
                self.pon(x, g, z, "tierra" if i % 2 == 0 else "tierra_seca")
            elif tipo == "huerta":
                if i % 4 == 3:
                    self.pon(x, g, z, "tierra_seca")
                else:
                    self.pon(x, g, z, "tierra")
                    if q < 0.88:
                        self.pon(x, g + 1, z, ("trebol", "helecho", "espigas", "trebol")[(i // 4) % 4])
            elif tipo == "vina":
                if i % 3 == 1:
                    self.pon(x, g, z, "tierra")
                    if j % 5 == 0:
                        self.pon(x, g + 1, z, "madera_roble_valla")
                        self.pon(x, g + 2, z, "madera_roble_valla")
                    else:
                        self.pon(x, g + 1, z, "racimo_roble" if q < 0.75 else "hojas_roble")
                        self.pon(x, g + 2, z, "cuerda_tendida", axis="x" if largo_x else "z")
                else:
                    self.pon(x, g, z, "tierra_seca" if i % 3 == 0 else "tierra")
            elif tipo == "lino":
                self.pon(x, g, z, "tierra")
                if q < 0.9:
                    self.pon(x, g + 1, z, "flores_azules" if q < 0.84 else "hierba_alta_verde")
            elif tipo == "flores":
                self.pon(x, g, z, "tierra")
                if q < 0.9:
                    self.pon(x, g + 1, z, "flores_oro" if q < 0.8 else "hierba_alta_verde")
            elif tipo == "prado":
                if q < 0.4:
                    self.pon(x, g + 1, z, r.choice(PLANTAS))
            elif tipo in ("olivar", "frutales"):
                if q < 0.15:
                    self.pon(x, g + 1, z, r.choice(PLANTAS))
        for (x, z) in celdas:
            self.ocupado[x - self.X0, z - self.Z0] = True
        # los arboles del olivar y del huerto de frutales, en marco real (y lejos de la cerca)
        if tipo in ("olivar", "frutales"):
            paso = 7 if tipo == "olivar" else 6
            for x in range(xa + 3, xb - 2, paso):
                for z in range(za + 3, zb - 2, paso):
                    if all((xx, zz) in dentro and (xx, zz) not in bordes for xx in (x - 2, x, x + 2) for zz in (z - 2, z, z + 2)):
                        if tipo == "olivar":
                            self.olivo(x, z)
                        else:
                            self.frutal(x, z, marcar=False)
        if tipo == "prado" and xb - xa >= 8 and zb - za >= 8:
            for _ in range(max(1, len(celdas) // 900)):
                x, z = r.randint(xa + 4, xb - 4), r.randint(za + 4, zb - 4)
                if all((x + dx, z + dz) in dentro for dx in (-2, 2) for dz in (-2, 2)):
                    self.almiar(x, z)
            if len(celdas) > 3000 and r.random() < 0.6 and xb - xa >= 12 and zb - za >= 12:
                x, z = r.randint(xa + 6, xb - 6), r.randint(za + 6, zb - 6)
                if all((x + dx, z + dz) in dentro and (x + dx, z + dz) not in bordes
                       for dx in range(-3, 4) for dz in range(-3, 4)):
                    self.chozo(x, z, hacia(centro[0] - x, centro[1] - z) if centro else "south")
        # la cancela: en un tramo recto de la cerca, del lado que da a `centro`
        if centro and bordes:
            cand = []
            sb = set(bordes)
            for (x, z) in bordes:
                if (x - 1, z) in sb and (x + 1, z) in sb and (x, z - 1) not in sb and (x, z + 1) not in sb:
                    cand.append((math.hypot(x - centro[0], z - centro[1]), x, z, "north"))
                elif (x, z - 1) in sb and (x, z + 1) in sb and (x - 1, z) not in sb and (x + 1, z) not in sb:
                    cand.append((math.hypot(x - centro[0], z - centro[1]), x, z, "east"))
            if cand:
                _, x, z, f = min(cand)
                self.pon(x, self.y(x, z) + 1, z, "madera_roble_cancela", facing=f, open="false",
                         in_wall="true" if cerca == "muro" else "false")
                if cerca == "seto":
                    self.pon(x, self.y(x, z) + 2, z, "minecraft:air")
        return True

    def parcelas(self, paso=50, centro=None, tipos=None):
        """Los campos de todo lo que queda libre de la caja como un mosaico de parcelas (las celdas de Voronoi de unas semillas
        sobre una rejilla de `paso`, movidas al azar: como los campos de `mapa/Campos` de alrededor), cada una con su cultivo y
        su cerca (las de al lado comparten la cerca)."""
        r = self.rng
        tipos = tipos or ("trigo", "trigo", "trigo", "cebada", "barbecho", "arado", "prado", "prado", "prado", "olivar", "vina",
                          "huerta", "frutales", "lino", "flores")
        sem = []
        for i in range(self.X0 - paso, self.X1 + paso, paso):
            for j in range(self.Z0 - paso, self.Z1 + paso, paso):
                sem.append((i + paso * (0.1 + 0.8 * r.random()), j + paso * (0.1 + 0.8 * r.random())))
        sem = np.array(sem)
        xs = np.arange(self.X0, self.X1 + 1) + 0.5
        zs = np.arange(self.Z0, self.Z1 + 1) + 0.5
        X, Z = np.meshgrid(xs, zs, indexing="ij")
        best = np.full(X.shape, 1e18)
        dueno = np.zeros(X.shape, int)
        for k, (sx, sz) in enumerate(sem):
            d = (X - sx) ** 2 + (Z - sz) ** 2
            m = d < best
            best[m] = d[m]
            dueno[m] = k
        libres = {}
        for i in range(X.shape[0]):
            for j in range(X.shape[1]):
                x, z = self.X0 + i, self.Z0 + j
                if not self.ocupado[i, j] and self.alto(x, z):
                    libres.setdefault(int(dueno[i, j]), []).append((x, z))
        for k in sorted(libres, key=lambda k: (sem[k][0], sem[k][1])):
            celdas = libres[k]
            if len(celdas) < 120:
                continue
            xa, xb = min(c[0] for c in celdas), max(c[0] for c in celdas)
            za, zb = min(c[1] for c in celdas), max(c[1] for c in celdas)
            tipo = r.choice(tipos)
            cerca = "valla" if tipo in ("vina", "huerta") else r.choice(["muro", "muro", "seto"])
            self.cultivar(celdas, xa, za, xb, zb, tipo, cerca, centro)

    def almiar(self, x, z):
        """Un almiar: fardos de paja apilados en cono, con un palo en medio."""
        g = self.y(x, z)
        for dy, rad in ((1, 1.6), (2, 1.2), (3, 0.6)):
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if math.hypot(dx, dz) <= rad and self.alto(x + dx, z + dz):
                        # (parte 12b) en cuesta, los fardos de debajo hasta el suelo (antes quedaban en el aire)
                        yc = self.y(x + dx, z + dz)
                        for yy in range(yc + 1, max(g, yc) + dy + 1):
                            self.pon(x + dx, yy, z + dz, "fardo_paja", axis="y")
        self.pon(x, g + 4, z, "madera_roble_valla")

    def chozo(self, x, z, puerta="south"):
        """Un chozo de pastor: la choza redonda de piedra seca (radio 2,5, falsa cupula de hiladas que se cierran) con la
        puerta baja y una losa encima."""
        cols = [(x + dx, z + dz) for dx in range(-3, 4) for dz in range(-3, 4) if math.hypot(dx, dz) <= 2.6]
        g = self.maximo(cols)
        self.cimientos(cols, g, "piedra_rio")
        # (parte 12b) cada hilada: lo que cae dentro de su radio, y hueco lo que tiene sus ocho vecinos dentro (asi la pared
        # es un anillo unido por las caras y cada hilada se apoya en la de abajo; antes quedaban huecos en diagonal y la
        # cupula suelta)
        for k in range(1, 6):
            rad = 2.6 - 0.42 * max(0, k - 2)
            dentro = {(xx, zz) for (xx, zz) in cols if math.hypot(xx - x, zz - z) <= rad}
            for (xx, zz) in dentro:
                hueco = k < 5 and all((xx + ex, zz + ez) in dentro for ex in (-1, 0, 1) for ez in (-1, 0, 1))
                self.pon(xx, g + k, zz, "minecraft:air" if hueco else "piedra_rio")
        self.pon(x, g + 6, z, "losas_pizarra_losa", type="bottom")
        dx, dz = DIRS[puerta]
        for k in (1, 2):
            for yy in (g + 1, g + 2):
                self.pon(x + dx * k, yy, z + dz * k, "minecraft:air")
        self.pon(x - dx, g + 1, z - dz, "fardo_paja", axis="y")
        self.marcar(x - 3, z - 3, x + 3, z + 3)

    def plantas(self, densidad=0.12):
        """Las plantas del prado en lo que queda libre (en los chunks de las obras la vegetacion del mundo no pone nada)."""
        r = self.nrng
        for x in range(self.X0, self.X1 + 1):
            for z in range(self.Z0, self.Z1 + 1):
                if self.ocupado[x - self.X0, z - self.Z0] or not self.alto(x, z):
                    continue
                if r.random() < densidad:
                    g = self.y(x, z)
                    if self.get(x, g + 1, z) == "#nada" and self.get(x, g, z) == "#nada":
                        self.pon(x, g + 1, z, PLANTAS[int(r.integers(len(PLANTAS)))])

    # ------------------------------------------------------------------ lo de las aldeas
    def pozo(self, x, z):
        """Un pozo de piedra: el brocal, el agua al fondo, los dos postes con la viga, la cuerda con el cubo y el
        tejadillo de pizarra."""
        cols = [(x + dx, z + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
        g = self.maximo(cols)
        self.cimientos(cols, g)
        for xx, zz in cols:
            if (xx, zz) == (x, z):
                for yy in range(g - 6, g + 1):
                    self.pon(xx, yy, zz, "minecraft:water" if yy < g - 1 else "minecraft:air")
                self.pon(xx, g - 7, zz, PIEDRA)
            else:
                self.pon(xx, g, zz, PIEDRA)
                self.pon(xx, g + 1, zz, PIEDRA + "_muro")
        for dz in (-1, 1):
            for yy in (g + 2, g + 3):
                self.pon(x, yy, z + dz, "madera_roble_valla")
        for dz in (-1, 0, 1):
            self.pon(x, g + 4, z + dz, "viga_roble", axis="z")
        self.pon(x, g + 3, z, "cuerda_tendida", axis="y")
        self.pon(x, g + 2, z, "cuerda_tendida", axis="y")
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                self.pon(x + dx, g + 5, z + dz, "pizarra_azul_losa", type="bottom")
        self.marcar(x - 1, z - 1, x + 1, z + 1)
        self.sitios.setdefault("pozo", (x, g, z))

    def fuente(self, x, z):
        """La fuente de la aldea: el pilon redondo de piedra (radio 3) con el agua a ras del borde, el pie en medio y la taza
        de piedra encima."""
        cols = [(x + dx, z + dz) for dx in range(-3, 4) for dz in range(-3, 4) if math.hypot(dx, dz) <= 3.3]
        g = self.maximo(cols)
        self.cimientos(cols, g)
        for (xx, zz) in cols:
            d = math.hypot(xx - x, zz - z)
            self.pon(xx, g, zz, PIEDRA)
            if d > 2.3:
                self.pon(xx, g + 1, zz, PIEDRA)
            elif d < 0.5:
                self.pon(xx, g + 1, zz, LISA)
                self.pon(xx, g + 2, zz, LISA + "_muro")
                self.pon(xx, g + 3, zz, "fuente")
            else:
                self.pon(xx, g + 1, zz, "minecraft:water")
        self.marcar(x - 3, z - 3, x + 3, z + 3)
        self.sitios.setdefault("fuente", (x, g, z))

    def crucero(self, x, z, mira="east"):
        """Un crucero: la cruz de piedra sobre su pedestal y tres gradas (solo donde cabe)."""
        if not self.libre_area(x - 2, z - 2, x + 2, z + 2) and not all(
                self.alto(x + dx, z + dz) for dx in range(-2, 3) for dz in range(-2, 3)):
            return
        cols = [(x + dx, z + dz) for dx in range(-2, 3) for dz in range(-2, 3)]
        g = self.maximo(cols)
        self.cimientos(cols, g)
        for (xx, zz) in cols:
            if max(abs(xx - x), abs(zz - z)) == 2:
                self.pon(xx, g + 1, zz, PIEDRA + "_losa", type="bottom")
            else:
                self.pon(xx, g + 1, zz, PIEDRA)
                if (xx, zz) != (x, z):
                    self.pon(xx, g + 2, zz, PIEDRA + "_losa", type="bottom")
        self.pon(x, g + 2, z, LISA)
        self.pon(x, g + 3, z, "cruz_piedra", facing=mira)
        self.marcar(x - 2, z - 2, x + 2, z + 2)

    def banco(self, x, z, f):
        """Un banco (tambien en una plaza o junto a un camino: donde encima del suelo no hay nada)."""
        if self.alto(x, z) and self.get(x, self.y(x, z) + 1, z) in ("#nada", "minecraft:air"):
            self.pon(x, self.y(x, z) + 1, z, "banco_roble", facing=f)
            self.ocupado[x - self.X0, z - self.Z0] = True

    def farola(self, x, z):
        """Una farola (tambien en una plaza o junto a un camino: donde encima del suelo no hay nada)."""
        if self.alto(x, z) and self.get(x, self.y(x, z) + 1, z) in ("#nada", "minecraft:air"):
            self.pon(x, self.y(x, z) + 1, z, "farola")
            self.ocupado[x - self.X0, z - self.Z0] = True

    # ------------------------------------------------------------------ las naves (iglesias, pajares)
    def nave(self, xa, za, xb, zb, base, alto, techo="pizarra_azul", muro=PIEDRA, suelo="losas_puerto"):
        """Una nave de piedra (xa..xb, za..zb) sobre su base (los cimientos hasta el terreno): los muros de `alto` (las dos
        hiladas de abajo, musgosas), la cornisa y el tejado a dos aguas a 1 por 1 (el caballete a lo largo del lado largo)
        con su entablado por dentro y los hastiales. Devuelve lo alto del muro y, para cada columna de dentro, el bloque del
        techo (de donde colgar las aranas y los faroles)."""
        largo_x = (xb - xa) >= (zb - za)
        top = base + alto
        cols = [(x, z) for x in range(xa, xb + 1) for z in range(za, zb + 1)]
        self.cimientos(cols, base - 1)
        for x, z in cols:
            borde = x in (xa, xb) or z in (za, zb)
            self.pon(x, base, z, PIEDRA if borde else suelo)
            for yy in range(base + 1, top + 1):
                self.pon(x, yy, z, (muro if yy > base + 2 else MUSGO) if borde else "minecraft:air")
        self.marcar(xa - 1, za - 1, xb + 1, zb + 1)
        for x in range(xa - 1, xb + 2):
            for z in range(za - 1, zb + 2):
                fuera = x in (xa - 1, xb + 1) or z in (za - 1, zb + 1)
                if fuera and not (x in (xa - 1, xb + 1) and z in (za - 1, zb + 1)):
                    f = "west" if x == xa - 1 else "east" if x == xb + 1 else "north" if z == za - 1 else "south"
                    self.pon(x, top, z, PIEDRA + "_cornisa", facing=f)
        if largo_x:
            a0, a1, b0, b1 = za - 1, zb + 1, xa - 1, xb + 1
        else:
            a0, a1, b0, b1 = xa - 1, xb + 1, za - 1, zb + 1
        mid = (a0 + a1) / 2.0
        techos = {}
        for a in range(a0, a1 + 1):
            e = abs(a - mid)
            h = int(round((a1 - a0) / 2.0 - e))
            yr = top + 1 + h
            for bb in range(b0, b1 + 1):
                x, z = (bb, a) if largo_x else (a, bb)
                hastial = bb in (b0 + 1, b1 - 1)
                if e < 0.6:
                    self.pon(x, yr, z, techo + "_losa", type="bottom")
                    self.pon(x, yr - 1, z, "madera_roble")
                else:
                    if largo_x:
                        f = "south" if a < mid else "north"
                    else:
                        f = "east" if a < mid else "west"
                    self.pon(x, yr, z, techo + "_escalera", facing=f, half="bottom", shape="straight")
                    if a0 < a < a1 and b0 + 1 < bb < b1 - 1:
                        self.pon(x, yr - 1, z, "madera_roble_escalera", facing=OPUESTO[f], half="top", shape="straight")
                if hastial and a0 < a < a1:
                    for yy in range(top + 1, yr):
                        self.pon(x, yy, z, muro)
                if a0 < a < a1 and b0 + 1 < bb < b1 - 1:
                    techos[(x, z)] = yr - 1
        return top, techos

    def escalinata(self, x, z, f, S, ancho=(0,), rellano=1):
        """Escalones de piedra delante de una puerta en (x, z) que da hacia f, de la altura S hasta el terreno; delante de la
        puerta, el rellano (parte 12c: llano, a la altura del umbral, `rellano` de fondo)."""
        dx, dz = DIRS[f]
        ex, ez = (0, 1) if dx else (1, 0)
        for k in range(1, rellano + 1):
            for w in ancho:
                xx, zz = x + dx * k + ex * w, z + dz * k + ez * w
                if not self.dentro(xx, zz):
                    continue
                for yy in range(min(self.y(xx, zz), S) + 1, S):
                    self.pon(xx, yy, zz, PIEDRA)
                self.pon(xx, S, zz, LISA)
                for yy in (S + 1, S + 2):
                    self.pon(xx, yy, zz, "minecraft:air")
                self.ocupado[xx - self.X0, zz - self.Z0] = True
        for k in range(rellano + 1, rellano + 6):
            yk = S - (k - rellano - 1)
            hecho = False
            for w in ancho:
                xx, zz = x + dx * k + ex * w, z + dz * k + ez * w
                if not self.alto(xx, zz) or self.y(xx, zz) >= yk:
                    continue
                for yy in range(self.y(xx, zz) + 1, yk):
                    self.pon(xx, yy, zz, PIEDRA)
                self.pon(xx, yk, zz, PIEDRA + "_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
                self.ocupado[xx - self.X0, zz - self.Z0] = True
                hecho = True
            if not hecho:
                break

    def oculo(self, x, yc, z, eje, r=1.5):
        """Un oculo en el muro (de cara a x si eje es "x"): la reja dentro y el aro de piedra labrada."""
        for u in range(-3, 4):
            for dy in range(-3, 4):
                d = math.hypot(u, dy)
                xx, zz = (x, z + u) if eje == "x" else (x + u, z)
                if d <= r:
                    self.pon(xx, yc + dy, zz, "barrotes")
                elif d <= r + 1.1:
                    self.pon(xx, yc + dy, zz, LISA)

    def iglesia(self, xa, za, largo, ancho, mira="east", torre=True, cementerio=True):
        """La iglesia de la aldea, de cara a `mira` (al este o al oeste): la nave de piedra con contrafuertes, ventanas
        estrechas con su arco, la portada de dos puertas con el parteluz, el guardapolvo, el escudo y el oculo del hastial;
        el campanario a un lado de la fachada (o la espadana encima de ella, si no hay torre), el cementerio al otro lado con
        sus lapidas, su cruz y sus cipreses, y dentro el presbiterio con el altar, las velas y el tapiz, los bancos, la
        alfombra, la pila del agua bendita, los apliques y las aranas."""
        r = self.rng
        xb, zb = xa + largo - 1, za + ancho - 1
        zc = za + ancho // 2
        sg = 1 if mira == "east" else -1
        xp = xb if mira == "east" else xa          # la fachada
        xh = xa if mira == "east" else xb          # la cabecera (el altar)
        lado = 7
        tx0 = (xp - lado + 1) if mira == "east" else xp
        tz0 = za - lado
        cols = [(x, z) for x in range(xa - 1, xb + 2) for z in range(za - 1, zb + 2)]
        if torre:
            cols += [(x, z) for x in range(tx0, tx0 + lado) for z in range(tz0, tz0 + lado)]
        S = self.maximo(cols)
        alto = 9 if torre else 7
        top, techos = self.nave(xa, za, xb, zb, S, alto)
        # la portada: dos puertas (de madera tallada, la de las iglesias) con el parteluz en medio, las jambas, el dintel, el timpano y el guardapolvo
        for dz in (-2, 2):
            for dy in (1, 2, 3, 4):
                self.pon(xp, S + dy, zc + dz, LISA)
        for dz, bis in ((-1, "left"), (1, "right")):
            for dy, mitad in ((1, "lower"), (2, "upper")):
                self.pon(xp, S + dy, zc + dz, "puerta_iglesia", facing=mira, half=mitad, hinge=bis, open="false",
                         powered="false")
        self.pon(xp, S + 1, zc, LISA)
        self.pon(xp, S + 2, zc, LISA)              # el parteluz, entero (con un muro, a sus lados se veia la iglesia por dentro)
        for dz in (-1, 0, 1):
            self.pon(xp, S + 3, zc + dz, LISA)
            self.pon(xp, S + 4, zc + dz, LISA)
        for dz in range(-2, 3):
            self.pon(xp + sg, S + 5, zc + dz, LISA + "_cornisa", facing=mira)
        self.pon(xp + sg, S + 7, zc, "escudo_pared", facing=mira)
        for dz in (-3, 3):
            self.pon(xp + sg, S + 3, zc + dz, "farol_pared", facing=mira)
        self.oculo(xp, top + 1, zc, "x")
        self.oculo(xh, top + 1, zc, "x", r=1.0)
        self.escalinata(xp, zc, mira, S, ancho=(-2, -1, 0, 1, 2))
        self.sitios.setdefault("iglesia", (xp + sg * 6, S + 2, zc))
        # contrafuertes y ventanas en los lados largos (no donde esta la torre)
        tx = set(range(tx0 - 1, tx0 + lado + 1)) if torre else set()
        for x in range(xa + 3, xb - 2, 5):
            for z, f in ((za - 1, "north"), (zb + 1, "south")):
                if f == "north" and x in tx:
                    continue
                g = self.y(x, z) if self.alto(x, z) else S
                for yy in range(min(g + 1, S + 1), S + alto - 3):
                    self.pon(x, yy, z, PIEDRA)
                self.pon(x, S + alto - 3, z, PIEDRA + "_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
            for z, f in ((za, "north"), (zb, "south")):
                xv = x + 2
                if xv >= xb - 1 or (f == "north" and xv in tx):
                    continue
                for yy in range(S + 4, S + alto - 2):
                    self.pon(xv, yy, z, "barrotes")
                self.pon(xv, S + alto - 2, z, PIEDRA + "_arco", facing=f)
                self.pon(xv + 0, S + 3, z + (-1 if f == "north" else 1), PIEDRA + "_cornisa", facing=f)
                # el aplique de dentro, entre las ventanas
                self.pon(x, S + 4, z + (1 if f == "north" else -1), "aplique", facing="south" if f == "north" else "north")
        # el presbiterio: la tarima de piedra labrada con su escalon, el altar, las velas, el tapiz y el atril
        for k in range(1, 4):
            for z in range(za + 1, zb):
                self.pon(xh + sg * k, S + 1, z, LISA)
        for z in range(za + 1, zb):
            self.pon(xh + sg * 4, S + 1, z, LISA + "_escalera", facing=OPUESTO[mira], half="bottom", shape="straight")
        self.pon(xh + sg, S + 2, zc, "altar_piedra", facing=mira)
        for dz in (-2, 2):
            self.pon(xh + sg, S + 2, zc + dz, "candelabro", facing=mira)
        for dz in (-1, 1):
            self.pon(xh + sg * 2, S + 2, zc + dz, "vela_blanca", velas=str(r.randint(2, 4)))
        for dz in (-1, 0, 1):
            for dy in (4, 5, 6):
                self.pon(xh + sg, S + dy, zc + dz, "tapiz_dorado", facing=mira)
        self.pon(xh + sg * 3, S + 2, zc + 2, "atril", facing=mira)
        # los bancos a los dos lados del pasillo con la alfombra
        for x in range(xh + sg * 6, xp - sg * 2, sg * 2):
            for z in range(za + 1, zb):
                if abs(z - zc) >= 2:
                    self.pon(x, S + 1, z, "banco_roble", facing=OPUESTO[mira])
        for x in range(min(xh + sg * 5, xp - sg), max(xh + sg * 5, xp - sg) + 1):
            self.pon(x, S + 1, zc, "alfombra_roja")
        self.pon(xp - sg, S + 1, zc + 2, "pila_agua")
        self.pon(xp - sg, S + 1, zc - 2, "pila_agua")
        # las aranas colgadas del caballete
        for x in (xa + largo // 3, xa + 2 * largo // 3):
            yt = techos.get((x, zc))
            if yt:
                self.colgar(x, zc, yt, top - 1, "arana")
        if torre:
            # el campanario, al norte de la fachada, con su puerta desde la nave
            self.campanario(tx0, tz0, S)
            xpt = tx0 + lado // 2
            for yy in (S + 1, S + 2):
                self.pon(xpt, yy, za - 1, "minecraft:air")
                self.pon(xpt, yy, za, "minecraft:air")
            self.pon(xpt, S + 3, za, LISA)
        else:
            self.espadana(xp, zc, top, mira, ancho)
        if cementerio:
            self.cementerio(xa + 2, zb + 3, xb - 2, zb + 3 + min(10, ancho + 1), mira)
        return S

    def campanario(self, x0, z0, S, lado=7, alto=22):
        """El campanario: la torre cuadrada de piedra con la imposta, saeteras, el cuerpo de las campanas con tres arcos por
        lado, la campana colgada de su viga, la cornisa y el chapitel de pizarra azul a 2 por 1 con la cruz; dentro, los
        pisos de tablas y la escalera de mano."""
        x1, z1 = x0 + lado - 1, z0 + lado - 1
        top = S + alto
        fb = top - 7                      # el suelo del cuerpo de las campanas
        pisos = {S + 6, S + 12, fb}
        self.cimientos([(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)], S)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                borde = x in (x0, x1) or z in (z0, z1)
                for yy in range(S + 1, top + 1):
                    if borde:
                        self.pon(x, yy, z, MUSGO if yy <= S + 2 else PIEDRA)
                    elif yy in pisos:
                        self.pon(x, yy, z, "madera_roble")
                    else:
                        self.pon(x, yy, z, "minecraft:air")
        self.marcar(x0 - 1, z0 - 1, x1 + 1, z1 + 1)
        xm, zm = x0 + lado // 2, z0 + lado // 2
        caras = ((xm, z0, "north", (1, 0)), (xm, z1, "south", (1, 0)), (x0, zm, "west", (0, 1)), (x1, zm, "east", (0, 1)))
        # la imposta, a media altura, y el cuerpo de las campanas: tres arcos por lado
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                fuera = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
                if fuera and not (x in (x0 - 1, x1 + 1) and z in (z0 - 1, z1 + 1)):
                    f = "west" if x == x0 - 1 else "east" if x == x1 + 1 else "north" if z == z0 - 1 else "south"
                    self.pon(x, fb, z, PIEDRA + "_cornisa", facing=f)
                    self.pon(x, top, z, PIEDRA + "_cornisa", facing=f)
        for (x, z, f, (ex, ez)) in caras:
            for w in (-1, 0, 1):
                for yy in range(fb + 1, fb + 5):
                    self.pon(x + ex * w, yy, z + ez * w, "minecraft:air")
                self.pon(x + ex * w, fb + 5, z + ez * w, PIEDRA + "_arco", facing=f)
            # saeteras en el cuerpo de abajo
            for yy in (S + 8, S + 9):
                self.pon(x, yy, z, "barrotes")
        # la viga de la campana y la campana
        for z in range(z0 + 1, z1):
            self.pon(xm, top - 1, z, "viga_roble", axis="z")
        self.colgar(xm, zm, top - 1, top - 3, "campana", facing="north")
        # la escalera de mano, contra el muro del norte
        for yy in range(S + 1, fb + 1):
            self.pon(x0 + 1, yy, z0 + 1, "escalera_mano_roble", facing="south")
        # el chapitel
        cx, cz = (x0 + x1 + 1) / 2.0, (z0 + z1 + 1) / 2.0
        k = 0
        while True:
            rr = lado / 2.0 + 0.5 - k
            if rr < 0.4:
                break
            for dy in (0, 1):
                y = top + 1 + 2 * k + dy
                for x in range(x0 - 1, x1 + 2):
                    for z in range(z0 - 1, z1 + 2):
                        ax, az = x + 0.5 - cx, z + 0.5 - cz
                        m = max(abs(ax), abs(az))
                        # (parte 12b) cada escalon: abajo el anillo de bloques y encima el de escaleras que suben hacia
                        # dentro, todo macizo por dentro: el escalon de arriba se apoya en el de abajo (antes cada piso
                        # quedaba suelto y entre uno y otro se veia una ranura)
                        if rr - 1.0 < m <= rr:
                            f = ("east" if ax < 0 else "west") if abs(ax) >= abs(az) else ("south" if az < 0 else "north")
                            if dy == 1:
                                self.pon(x, y, z, "pizarra_azul_escalera", facing=f, half="bottom", shape="straight")
                            else:
                                self.pon(x, y, z, "pizarra_azul")
                        elif m <= rr - 1.0:
                            self.pon(x, y, z, "pizarra_azul")
            k += 1
        ya = top + 2 * k
        self.pon(xm, ya, zm, "pizarra_azul")
        self.pon(xm, ya + 1, zm, "cruz_piedra", facing="east")
        self.sitios.setdefault("campanario", (xm, top, zm))

    def espadana(self, xp, zc, top, mira, ancho):
        """La espadana de la ermita: el muro de la fachada sube por encima del tejado con un arco y la campana colgada dentro,
        un piñon de piedra y la cruz encima."""
        h = (ancho + 1) // 2 + 1
        yb = top + h                  # lo alto del hastial
        for dz in (-1, 0, 1):
            for yy in range(yb - 1, yb + 6):
                self.pon(xp, yy, zc + dz, PIEDRA)
        for yy in (yb + 1, yb + 2):
            self.pon(xp, yy, zc, "minecraft:air")
        self.pon(xp, yb + 3, zc, PIEDRA + "_arco", facing=mira)
        self.colgar(xp, zc, yb + 4, yb + 2, "campana", facing="east" if mira in ("east", "west") else "north")
        for dz, f in ((-1, "south"), (1, "north")):
            self.pon(xp, yb + 6, zc + dz, PIEDRA + "_escalera", facing=f, half="bottom", shape="straight")
        self.pon(xp, yb + 6, zc, PIEDRA)
        self.pon(xp, yb + 7, zc, "cruz_piedra", facing=mira)

    def cementerio(self, xa, za, xb, zb, mira):
        """El cementerio al lado de la iglesia: la tapia de piedra con su albardilla, la cancela, las lapidas en filas, la
        cruz grande, cipreses en las esquinas y flores."""
        r = self.rng
        if not self.libre_area(xa, za, xb, zb):
            return
        for x in range(xa, xb + 1):
            for z in range(za, zb + 1):
                g = self.y(x, z)
                if x in (xa, xb) or z in (za, zb):
                    self.pon(x, g + 1, z, PIEDRA)
                    self.pon(x, g + 2, z, PIEDRA + "_losa", type="bottom")
                else:
                    self.pon(x, g, z, "tierra" if r.random() < 0.3 else "hierba_verde")
        xg = xb if mira == "east" else xa
        zg = (za + zb) // 2
        g = self.y(xg, zg)
        self.pon(xg, g + 1, zg, "madera_negra_cancela", facing="east", open="false", in_wall="false")
        self.pon(xg, g + 2, zg, "minecraft:air")
        xc = xa + 2 if mira == "east" else xb - 2
        self.pon(xc, self.y(xc, zg) + 1, zg, LISA)
        self.pon(xc, self.y(xc, zg) + 2, zg, "cruz_piedra", facing=mira)
        for x in range(xa + 2, xb - 1, 2):
            if abs(x - xc) < 2:
                continue
            for z in range(za + 2, zb - 1, 2):
                if z == zg:
                    continue
                if r.random() < 0.8:
                    self.pon(x, self.y(x, z) + 1, z, "lapida" if r.random() < 0.8 else "cruz_piedra", facing=mira)
                    if r.random() < 0.4:
                        xf = x + (1 if mira == "east" else -1)
                        self.pon(xf, self.y(xf, z) + 1, z, r.choice(["flores_prado", "flores_azules", "flores_sangre"]))
        for (x, z) in ((xa + 1, za + 1), (xb - 1, za + 1), (xa + 1, zb - 1), (xb - 1, zb - 1)):
            self.cipres(x, z)
        self.marcar(xa, za, xb, zb)
        self.sitios.setdefault("cementerio", (xg, g, zg))

    # ------------------------------------------------------------------ la granja
    def granja(self, x0, z0):
        """Una granja (de cara al este): la casa (`casas.Casa`), el pajar (una nave de piedra con el porton abierto, los
        fardos y el farol), el corral de valla con su abrevadero, su cancela y el suelo de barro, almiares, la lena y el
        pozo."""
        r = self.rng
        c = self.casa("east", x0, z0, 8, 10, pisos=1, estilo=r.choice(["piedra", "enlucido"]))
        # el pajar, detras de la casa
        xa, za = x0 - 14, z0 + 11
        xb, zb = xa + 13, za + 9
        if self.libre_area(xa - 1, za - 1, xb + 1, zb + 1):
            cols = [(x, z) for x in range(xa - 1, xb + 2) for z in range(za - 1, zb + 2)]
            base = self.maximo(cols)
            top, techos = self.nave(xa, za, xb, zb, base, 6, techo="pizarra_azul", suelo="tierra")
            zm = (za + zb) // 2
            for dz in range(-1, 2):
                for dy in range(1, 5):
                    self.pon(xb, base + dy, zm + dz, "minecraft:air")
            for dz in (-2, 2):
                for dy in range(1, 5):
                    self.pon(xb, base + dy, zm + dz, "viga_roble", axis="y")
            for dz in range(-1, 2):
                self.pon(xb, base + 5, zm + dz, "viga_roble", axis="z")
            self.escalinata(xb, zm, "east", base, ancho=(-1, 0, 1))
            for x in range(xa + 1, xa + 6):
                for z in range(za + 1, zb):
                    for dy in range(1, 4 if x < xa + 4 else 2):
                        self.pon(x, base + dy, z, "fardo_paja", axis="z" if dy % 2 else "x")
            for k, x in enumerate(range(xa + 7, xb - 1)):
                self.pon(x, base + 1, zb - 1, ("sacos", "barril", "caja", "sacos", "lena", "barril")[k % 6],
                         **({"facing": "north"} if k % 6 in (0, 3) else {"axis": "y"} if k % 6 in (1, 4, 5) else {}))
            yt = techos.get(((xa + xb) // 2, zm))
            if yt:
                self.colgar((xa + xb) // 2, zm, yt, top - 1, "farol", hanging="true", waterlogged="false")
            self.sitios.setdefault("pajar", (xb + 6, base + 2, zm))
        # el corral, delante del pajar, con el abrevadero
        cx0, cz0, cx1, cz1 = x0 - 14, z0 - 12, x0 - 2, z0 - 2
        if self.libre_area(cx0, cz0, cx1, cz1):
            for x in range(cx0, cx1 + 1):
                for z in range(cz0, cz1 + 1):
                    g = self.y(x, z)
                    if x in (cx0, cx1) or z in (cz0, cz1):
                        self.pon(x, g + 1, z, "madera_roble_valla")
                    else:
                        self.pon(x, g, z, "tierra" if self.ruido(x, z, 0.4, 8) > -0.3 else "barro")
            self.pon(cx1, self.y(cx1, cz0 + 4) + 1, cz0 + 4, "madera_roble_cancela", facing="east", open="false",
                     in_wall="false")
            ga = max(self.y(x, z) for x in range(cx0 + 2, cx0 + 7) for z in range(cz0 + 1, cz0 + 4))
            for x in range(cx0 + 2, cx0 + 7):
                for z in (cz0 + 1, cz0 + 2, cz0 + 3):
                    self.cimientos([(x, z)], ga)
                    borde = x in (cx0 + 2, cx0 + 6) or z in (cz0 + 1, cz0 + 3)
                    self.pon(x, ga + 1, z, PIEDRA if borde else "minecraft:water")
            for x in (cx1 - 3, cx1 - 2):
                self.pon(x, self.y(x, cz1 - 2) + 1, cz1 - 2, "fardo_paja", axis="x")
            self.marcar(cx0, cz0, cx1, cz1)
        for (dx, dz) in ((-20, 4), (-22, -6), (-19, 14)):
            if self.libre_area(x0 + dx - 2, z0 + dz - 2, x0 + dx + 2, z0 + dz + 2):
                self.almiar(x0 + dx, z0 + dz)
                self.marcar(x0 + dx - 2, z0 + dz - 2, x0 + dx + 2, z0 + dz + 2)
        if self.libre_area(x0 + 2, z0 + 11, x0 + 4, z0 + 13):
            self.pozo(x0 + 3, z0 + 12)
        for k in range(5):
            x, z = x0 - 10 + k, z0 + 9
            if self.alto(x, z) and not self.ocup(x, z):
                g = self.y(x, z)
                for dy in (1, 2) if k < 4 else (1,):
                    self.pon(x, g + dy, z, "lena", axis="x")
                self.ocupado[x - self.X0, z - self.Z0] = True
        if c is not None:
            self.sitios.setdefault("granja", (x0 + 18, c.S + 4, z0 + 4))
        return c

    # ------------------------------------------------------------------ los molinos de viento
    def molino(self, x, z, aspas="west"):
        """Un molino de viento: la torre de cal (radio 3,2 y 13 de alto) sobre su zocalo de piedra, la caperuza conica de
        pizarra, la puerta al sur con su dintel, el eje que sale hacia `aspas` con el cubo y las cuatro aspas en cruz (el palo
        y el enrejado de varas, girando), el palo de gobierno que baja por detras hasta el suelo; dentro la piedra del molino,
        sacos y la escalera."""
        R, H = 3.2, 13
        anillo = [(x + dx, z + dz) for dx in range(-5, 6) for dz in range(-5, 6) if math.hypot(dx, dz) < R + 1.3]
        S = self.maximo(anillo)
        self.cimientos(anillo, S)
        Torre(self.o, x, z, S, R, H, None, techo="cono", piedra=CAL, bandera=False).hacer()
        self.marcar(x - 6, z - 6, x + 6, z + 6)
        # la puerta al sur, el dintel y el umbral
        for dy, mitad in ((1, "lower"), (2, "upper")):
            self.pon(x, S + dy, z + 3, "madera_negra_puerta", facing="south", half=mitad, hinge="left", open="false",
                     powered="false")
        self.pon(x, S + 3, z + 3, LISA)
        self.pon(x, S + 1, z + 4, "minecraft:air")
        self.pon(x, S, z + 4, PIEDRA)
        g = self.y(x, z + 5)
        if g < S:
            self.cimientos([(x, z + 5)], S - 1)
            self.pon(x, S, z + 5, PIEDRA + "_escalera", facing="north", half="bottom", shape="straight")
        # dentro: la piedra del molino, sacos, una caja
        self.pon(x, S + 1, z, "rueda_molino")
        self.pon(x - 1, S + 1, z - 1, "sacos", facing="south")
        self.pon(x + 1, S + 1, z - 1, "sacos", facing="south")
        self.pon(x - 1, S + 1, z + 1, "caja")
        # el eje y el cubo, por fuera, a lo alto
        dx, dz = DIRS[aspas]
        ex, ez = (0, 1) if dx else (1, 0)
        yh = S + H - 1
        for k in range(3, 6):
            self.pon(x + dx * k, yh, z + dz * k, "viga_roble", axis="x" if dx else "z")
        hx, hz = x + dx * 5, z + dz * 5
        self.pon(hx, yh, hz, "madera_roble")
        # las aspas: el palo y, a un lado, el enrejado de dos varas (seis de largo), girando en el mismo sentido
        L = 8
        for (u, v) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            for k in range(1, L + 1):
                if v:
                    xx, yy, zz = hx, yh + v * k, hz
                    self.pon(xx, yy, zz, "viga_roble", axis="y")
                    if k >= 3:
                        s = 1 if v > 0 else -1
                        for w in (1, 2):
                            self.pon(hx + ex * s * w, yy, hz + ez * s * w, "madera_roble_valla")
                else:
                    xx, yy, zz = hx + ex * u * k, yh, hz + ez * u * k
                    self.pon(xx, yy, zz, "viga_roble", axis="x" if ex else "z")
                    if k >= 3:
                        s = -1 if u > 0 else 1
                        for w in (1, 2):
                            self.pon(xx, yh + s * w, zz, "madera_roble_valla")
        # el palo de gobierno: baja por detras (al otro lado de las aspas) hasta el suelo
        for k in range(0, 14):
            xx, zz = x - dx * (4 + k), z - dz * (4 + k)
            yy = yh - 1 - k
            if not self.dentro(xx, zz) or yy <= self.y(xx, zz):
                if self.dentro(xx, zz):
                    self.pon(xx, self.y(xx, zz) + 1, zz, "madera_roble_valla")
                    # (12b) y hasta el palo que baja (asi el poste y el palo se tocan)
                    for y2 in range(self.y(xx, zz) + 2, yy + 2):
                        self.pon(xx, y2, zz, "viga_roble", axis="y")
                break
            # (parte 12b) el palo en escalera de dos de alto: cada trozo toca al siguiente por una cara (en diagonal de uno
            # en uno, cada viga quedaba suelta en el aire)
            self.pon(xx, yy, zz, "viga_roble", axis="x" if dx else "z")
            if k > 0:
                self.pon(xx, yy + 1, zz, "viga_roble", axis="x" if dx else "z")
        self.sitios.setdefault("molino", (x, S, z))
        return S

    # ------------------------------------------------------------------ el puente de la garganta
    def bordes_garganta(self, x, z0, z1):
        """Los dos bordes de la garganta en esa x: el ultimo z de lo llano antes de bajar y el primero despues."""
        zs = [z for z in range(z0, z1) if self.tipo(x, z) == P_GARGANTA]
        za, zb = min(zs), max(zs)
        h = max(self.y(x, za - 40), self.y(x, zb + 40))
        zn = max(z for z in range(za - 40, za) if self.y(x, z) >= h - 1)
        zs_ = min(z for z in range(zb + 1, zb + 40) if self.y(x, z) >= h - 1)
        return zn, zs_

    def puente(self, bx, z0, z1, w=3):
        """El puente de la garganta (como los de la ciudad, parte 10v): de 2w + 1 de ancho, el arco rebajado de borde a borde
        (nace en las laderas), la rosca de piedra labrada que sale un bloque de las caras, la cornisa, el tablero de grava con
        su pretil, una cruz en medio y farolas en las cuatro esquinas."""
        zn, zs = self.bordes_garganta(bx, z0, z1)
        yd = max(self.y(x, z) for x in range(bx - w, bx + w + 1) for z in (zn, zs))
        zc = (zn + zs + 1) / 2.0
        r = (zs - zn + 1) / 2.0 + 1.5
        ys = yd - 5 - r

        def intrados(z):
            dz = z + 0.5 - zc
            if abs(dz) >= r:
                return -1e9
            return ys + math.sqrt(r * r - dz * dz)

        for z in range(zn - 3, zs + 4):
            yi = intrados(z)
            for x in range(bx - w, bx + w + 1):
                g = self.y(x, z)
                cara = x in (bx - w, bx + w)
                y_bajo = g + 1
                if yi > -1e8 and g < yi:
                    yb = int(math.floor(yi))
                    if yi - yb < 0.5:
                        self.pon(x, yb, z, LISA if cara else PIEDRA)
                    else:
                        self.pon(x, yb, z, f"{LISA if cara else PIEDRA}_losa", type="top")
                    y_bajo = yb + 1
                for yy in range(y_bajo, yd):
                    rosca = yi > -1e8 and yy - yi < 2.6
                    self.pon(x, yy, z, LISA if (cara and rosca) else (MUSGO if yy < yd - 8 and cara else PIEDRA))
            if yi > -1e8:
                for x in (bx - w - 1, bx + w + 1):
                    g = self.y(x, z)
                    yb = int(math.floor(yi))
                    for yy in range(max(g + 1, yb + 1), int(math.floor(yi + 2.6)) + 1):
                        if yy < yd - 1:
                            self.pon(x, yy, z, LISA)
            for x in range(bx - w, bx + w + 1):
                if x in (bx - w, bx + w):
                    self.pon(x, yd, z, PIEDRA)
                    self.pon(x, yd + 1, z, PIEDRA + "_muro")
                else:
                    self.pon(x, yd, z, "grava" if abs(x - bx) < w - 1 else "piedra_rio")
                    self.pon(x, yd + 1, z, "minecraft:air")
                    self.pon(x, yd + 2, z, "minecraft:air")
                if self.dentro(x, z):
                    self.ocupado[x - self.X0, z - self.Z0] = True
            if zn - 1 <= z <= zs + 1:
                self.pon(bx - w - 1, yd, z, PIEDRA + "_cornisa", facing="west")
                self.pon(bx + w + 1, yd, z, PIEDRA + "_cornisa", facing="east")
        # los dos extremos: si el terreno queda por debajo del tablero, un escalon
        for zz, f in ((zn - 4, "north"), (zs + 4, "south")):
            for x in range(bx - w + 1, bx + w):
                if self.y(x, zz) < yd:
                    self.cimientos([(x, zz)], yd - 1)
                    self.pon(x, yd, zz, PIEDRA + "_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
                    self.ocupado[x - self.X0, zz - self.Z0] = True
        # farolas en las cuatro esquinas y la cruz en medio, sobre el pretil del oeste
        for z in (zn - 2, zs + 2):
            for x in (bx - w + 1, bx + w - 1):
                self.pon(x, yd + 1, z, "farola")
        zm = int(round(zc))
        self.pon(bx - w, yd + 1, zm, LISA)
        self.pon(bx - w, yd + 2, zm, "cruz_piedra", facing="east")
        self.marcar(bx - w - 1, zn - 4, bx + w + 1, zs + 4)
        self.sitios["puente"] = (bx, yd, zm)
        return zn, zs, yd

    def hacer(self):
        raise NotImplementedError


# ------------------------------------------------------------------------------------------------- las tres obras
class Oeste(Area):
    """El arrabal de la puerta del oeste (el camino real, la calle, la plaza con la iglesia y el cementerio) y la granja."""

    CALLE = 10503.5            # el eje de la calle (x 10501..10505)
    PLAZA = (10486, -3516, 10530, -3486)

    def __init__(self, t):
        super().__init__(t, "puerto_campos_oeste", 10150, -3740, 10649, -3120, 190, 300, 2301)

    def hacer(self):
        cx = self.CALLE
        # el camino real: de la puerta del oeste a la plaza (adoquines los primeros, como el de la ciudad)
        self.camino([PUERTA_OESTE, (10620, -3499.5)], ancho=5, centro="adoquin_puerto", orilla="adoquin_puerto", farolas=12)
        self.camino([(10620, -3499.5), (10531, -3499.5)], ancho=5, poste=80, farolas=24)
        # la calle del arrabal (de norte a sur), la plaza y la iglesia de cara a ella
        self.camino([(cx, -3660), (cx, -3340)], ancho=5, centro="piedra_rio", orilla="piedra_rio")
        self.plaza(*self.PLAZA)
        self.iglesia(10461, -3506, 24, 9, mira="east")
        self.pozo(10519, -3491)
        self.crucero(10519, -3510, mira="west")
        for (x, z, f) in ((10525, -3505, "north"), (10525, -3493, "north"), (10512, -3514, "east"), (10512, -3488, "east")):
            self.banco(x, z, f)
        for (x, z) in ((10498, -3514), (10498, -3488), (10529, -3514), (10529, -3488), (10500, -3504)):
            self.farola(x, z)
        self.sitios["plaza"] = (10528, self.y(10528, -3500) + 2, -3500)
        # las casas de la calle y las de la plaza (el meson, de cara a ella)
        self.fila("east", 10500, -3650, -3518)
        self.fila("east", 10500, -3484, -3350)
        self.fila("west", 10506, -3650, -3518, tiendas=("panaderia",))
        self.fila("west", 10506, -3484, -3350, tiendas=("herreria",))
        self.fila("west", 10531, -3516, -3503, tiendas=("taberna",), huerto=False)
        self.fila("west", 10531, -3496, -3486, huerto=False)
        # los caminos del sur (a la granja) y del norte (a los molinos: sigue en puerto_campos_molinos)
        self.camino([(cx, -3340), (10470, -3290), (10330, -3240), (10262, -3246)], ancho=3, poste=70)
        self.camino([(cx, -3660), (10496, -3740)], ancho=3)
        self.granja(10256, -3250)
        self.crucero(10512, -3334, mira="south")
        self.crucero(10632, -3510, mira="east")
        # los campos
        c = (10503, -3500)
        campos = (
            (10404, -3655, 10472, -3592, "trigo", "muro"), (10404, -3588, 10472, -3530, "cebada", "muro"),
            (10404, -3474, 10472, -3420, "vina", "valla"), (10404, -3416, 10472, -3360, "trigo", "muro"),
            (10324, -3655, 10398, -3560, "prado", "seto"), (10324, -3554, 10398, -3470, "olivar", "muro"),
            (10324, -3464, 10398, -3360, "arado", "muro"),
            (10540, -3655, 10620, -3570, "trigo", "muro"), (10540, -3566, 10620, -3506, "huerta", "valla"),
            (10540, -3493, 10620, -3440, "vina", "valla"), (10540, -3436, 10620, -3360, "barbecho", "muro"),
            (10540, -3340, 10640, -3250, "olivar", "muro"), (10540, -3244, 10640, -3140, "trigo", "muro"),
            (10400, -3330, 10490, -3300, "huerta", "valla"), (10380, -3220, 10500, -3140, "cebada", "muro"),
            (10196, -3330, 10300, -3270, "lino", "muro"), (10170, -3220, 10236, -3150, "prado", "seto"),
            (10290, -3220, 10372, -3150, "barbecho", "muro"), (10240, -3460, 10316, -3360, "frutales", "seto"),
            (10170, -3460, 10234, -3350, "flores", "seto"), (10170, -3700, 10316, -3600, "prado", "seto"),
            (10170, -3594, 10316, -3470, "trigo", "muro"),
        )
        for (xa, za, xb, zb, tipo, cerca) in campos:
            self.campo(xa, za, xb, zb, tipo, cerca, centro=c)
        self.robles(cada=50, prob=0.5)
        self.plantas()
        self.o.unir()
        return self.o


class Molinos(Area):
    """Los molinos de viento sobre la garganta y la aldea del molino."""

    CALLE = 10289.5            # el eje de la calle (x 10287..10291)
    PLAZA = (10272, -4322, 10306, -4298)

    def __init__(self, t):
        super().__init__(t, "puerto_campos_molinos", 10150, -4470, 10560, -3741, 190, 310, 2302)

    def hacer(self):
        cx = self.CALLE
        # (parte 12h) el anejo del castillo, en la otra orilla de la garganta (con su foso): nada de lo de aqui por ahi
        self.marcar(10424, -4380, 10660, -4062)
        # el camino: del arrabal por la loma a la aldea, y la calle de la aldea hasta el norte (sigue en puerto_campos_norte)
        self.camino([(10496, -3740), (10468, -3830), (10420, -3960), (10340, -4090), (cx, -4176)], ancho=3, poste=70)
        self.camino([(cx, -4176), (cx, -4446)], ancho=5, centro="piedra_rio", orilla="piedra_rio")
        self.camino([(cx, -4446), (cx, -4471)], ancho=3)
        self.plaza(*self.PLAZA)
        self.crucero(10298, -4166, mira="south")
        self.fuente(10299, -4310)
        self.crucero(10279, -4310, mira="east")
        for (x, z, f) in ((10295, -4319, "east"), (10303, -4319, "east"), (10295, -4301, "east"), (10303, -4301, "east")):
            self.banco(x, z, f)
        for (x, z) in ((10274, -4320), (10274, -4300), (10305, -4320), (10305, -4300)):
            self.farola(x, z)
        self.sitios["plaza"] = (10305, self.y(10305, -4310) + 3, -4310)
        self.fila("east", 10286, -4440, -4324)
        self.fila("east", 10286, -4296, -4182)
        self.fila("west", 10292, -4440, -4324)
        self.fila("west", 10292, -4296, -4182)
        self.fila("east", 10271, -4322, -4298, tiendas=("panaderia", "herreria"), huerto=True)
        self.fila("west", 10307, -4322, -4298, tiendas=("taberna",), huerto=True)
        # el camino de la Gran Puerta del anejo del castillo (parte 12h: sale de puerto_castillo) a la calle de la aldea,
        # entre la vina y el arado
        self.camino([(10405.5, -4216.5), (cx, -4216.5)], ancho=3, poste=70)
        # los molinos en lo alto, sobre la garganta, y sus sendas hasta el camino (desde la parte 12h, al sur del anejo del
        # castillo)
        sitios = self.cimas(10420, -4030, 10566, -3880, 4, 40)
        for (x, z) in sorted(sitios, key=lambda p: p[1]):
            S = self.molino(x, z, aspas="west")
            self.camino([(x + 0.5, z + 5.5), (x + 0.5, z + 12.5), (x - 14.5, z + 22.5)], ancho=2, centro="tierra")
        if sitios:
            x, z = min(sitios, key=lambda p: p[1])
            self.casa("east", x - 12, z - 3, 7, 9, pisos=0, estilo="enlucido")
        # los campos
        c = (cx, -4310)
        campos = (
            (10196, -4440, 10260, -4364, "trigo", "muro"), (10196, -4358, 10260, -4300, "cebada", "muro"),
            (10196, -4294, 10260, -4220, "huerta", "valla"), (10196, -4214, 10262, -4150, "frutales", "seto"),
            (10318, -4440, 10400, -4364, "trigo", "muro"), (10318, -4358, 10400, -4300, "prado", "seto"),
            (10318, -4294, 10400, -4220, "vina", "valla"), (10318, -4214, 10404, -4150, "arado", "muro"),
            (10160, -4140, 10250, -4060, "olivar", "muro"), (10260, -4084, 10330, -4010, "trigo", "muro"),
            (10160, -4050, 10250, -3970, "barbecho", "muro"), (10340, -4060, 10404, -3990, "flores", "muro"),
            (10160, -3960, 10250, -3870, "prado", "seto"), (10260, -3990, 10350, -3900, "olivar", "muro"),
            (10160, -3860, 10250, -3750, "trigo", "muro"), (10260, -3890, 10360, -3800, "vina", "valla"),
            (10260, -3790, 10380, -3750, "lino", "muro"), (10380, -3960, 10440, -3880, "trigo", "muro"),
            (10484, -3870, 10556, -3790, "prado", "seto"), (10404, -3830, 10460, -3750, "barbecho", "muro"),
        )
        for (xa, za, xb, zb, tipo, cerca) in campos:
            self.campo(xa, za, xb, zb, tipo, cerca, centro=c)
        self.robles(cada=55, prob=0.45)
        self.plantas()
        self.o.unir()
        return self.o

    def cimas(self, xa, za, xb, zb, n, sep):
        """Los n sitios mas altos y llanos de lo alto donde caben los molinos (separados `sep`)."""
        cand = []
        for x in range(xa, xb, 3):
            for z in range(za, zb, 3):
                if self.libre_area(x - 7, z - 7, x + 7, z + 7):
                    ys = [self.y(x + dx, z + dz) for dx in (-5, 0, 5) for dz in (-5, 0, 5)]
                    cand.append((self.y(x, z) - 0.5 * (max(ys) - min(ys)), x, z))
        cand.sort(reverse=True)
        out = []
        for (_, x, z) in cand:
            if all(math.hypot(x - a, z - b) >= sep for a, b in out):
                out.append((x, z))
            if len(out) >= n:
                break
        return out


class Norte(Area):
    """El puente de la garganta del rio y la aldea del norte con su ermita."""

    CALLE = 10075.5            # el eje de la calle (x 10073..10077)
    PLAZA = (10060, -5182, 10092, -5158)
    PUENTE = 10150

    def __init__(self, t):
        super().__init__(t, "puerto_campos_norte", 9940, -5340, 10360, -4471, 160, 300, 2303)

    def hacer(self):
        cx = self.CALLE
        zn, zs, yd = self.puente(self.PUENTE, -4950, -4760)
        b = self.PUENTE + 0.5
        # el camino: de la aldea del molino (sale de puerto_campos_molinos) al puente y a la aldea
        self.camino([(10289.5, -4471), (10262, -4560), (10205, -4700), (b, -4800), (b, zs + 4.5)], ancho=3, poste=70)
        self.camino([(b, zn - 4.5), (b, zn - 24), (10100, -4990), (cx, -5030), (cx, -5040)], ancho=3, poste=70)
        self.camino([(cx, -5040), (cx, -5306)], ancho=5, centro="piedra_rio", orilla="piedra_rio")
        self.crucero(10160, -4830, mira="south")
        self.plaza(*self.PLAZA)
        self.iglesia(10040, -5176, 18, 7, mira="east", torre=False)
        self.pozo(10085, -5170)
        for (x, z, f) in ((10066, -5180, "east"), (10066, -5160, "east"), (10090, -5162, "north")):
            self.banco(x, z, f)
        for (x, z) in ((10062, -5181), (10062, -5159), (10091, -5181), (10091, -5159)):
            self.farola(x, z)
        self.sitios["plaza"] = (10090, self.y(10090, -5170) + 3, -5170)
        self.fila("east", 10072, -5300, -5184)
        self.fila("east", 10072, -5156, -5046)
        self.fila("west", 10078, -5300, -5184, tiendas=("taberna",))
        self.fila("west", 10078, -5156, -5046, tiendas=("herreria",))
        # los campos (y el huerto de frutales junto a la aldea)
        c = (cx, -5170)
        campos = (
            (10104, -5300, 10170, -5226, "frutales", "seto"), (10104, -5220, 10170, -5150, "trigo", "muro"),
            (10104, -5144, 10170, -5060, "vina", "valla"), (9990, -5300, 10046, -5226, "trigo", "muro"),
            (9990, -5220, 10034, -5150, "barbecho", "muro"), (9990, -5144, 10050, -5060, "huerta", "valla"),
            (10180, -5300, 10260, -5200, "prado", "seto"), (10180, -5194, 10260, -5100, "cebada", "muro"),
            (10180, -5094, 10260, -5000, "olivar", "muro"), (10270, -5250, 10350, -5150, "trigo", "muro"),
            (10270, -5144, 10350, -5040, "lino", "muro"), (9960, -5040, 10050, -4990, "prado", "seto"),
            (10196, -4990, 10300, -4930, "cebada", "muro"),
            (10214, -4720, 10290, -4640, "trigo", "muro"), (10100, -4760, 10180, -4680, "barbecho", "muro"),
            (10300, -4620, 10356, -4520, "olivar", "muro"), (10180, -4630, 10250, -4560, "prado", "seto"),
            (9990, -4820, 10090, -4740, "flores", "muro"), (9990, -4730, 10090, -4640, "vina", "valla"),
        )
        for (xa, za, xb, zb, tipo, cerca) in campos:
            self.campo(xa, za, xb, zb, tipo, cerca, centro=c)
        self.robles(cada=55, prob=0.45)
        self.plantas()
        self.o.unir()
        return self.o


class Aldea(Area):
    """Una aldea de tierra adentro (parte 10z): la calle de norte a sur que cruza la caja, la plaza en medio con la fuente (o el
    pozo) y el crucero, la iglesia de cara a la plaza (con su campanario o su espadana y el cementerio), las dos filas de casas
    de la calle con sus huertos, la calle del este, dos granjas, los campos de alrededor, robles y las plantas del prado."""

    def __init__(self, t, nombre, cx, cz, semilla, torre=True, fuente=True, mira="east"):
        lado = (t.w - 1) // 2 - 2
        y0 = int(t.y.min()) - 12
        super().__init__(t, nombre, cx - lado, cz - lado, cx + lado, cz + lado, y0, int(t.y.max()) + 52, semilla)
        self.CX, self.CZ = cx, cz
        self.torre, self.con_fuente, self.mira = torre, fuente, mira

    def hacer(self):
        r = self.rng
        CX, CZ = self.CX, self.CZ
        c = CX + 0.5
        # la calle mayor (de norte a sur) y, por fuera de las casas, el camino que sigue hasta el borde de la caja; y el camino
        # del este (sale de la plaza)
        self.camino([(c, self.Z0 + 26), (c, self.Z1 - 26)], ancho=5, centro="piedra_rio", orilla="piedra_rio")
        self.camino([(c, self.Z0 + 1), (c, self.Z0 + 26)], ancho=3, poste=40)
        self.camino([(c, self.Z1 - 26), (c, self.Z1 - 1)], ancho=3, poste=40)
        self.camino([(CX + 17.5, CZ + 0.5), (self.X1 - 1, CZ + 0.5)], ancho=3, poste=60)
        self.plaza(CX - 16, CZ - 12, CX + 16, CZ + 12)
        # la iglesia al oeste de la plaza, de cara a ella
        largo, ancho = (24, 9) if self.torre else (18, 7)
        self.iglesia(CX - 18 - largo + 1, CZ - ancho // 2, largo, ancho, mira="east", torre=self.torre)
        if self.con_fuente:
            self.fuente(CX + 9, CZ + 6)
        else:
            self.pozo(CX + 9, CZ + 6)
        self.crucero(CX + 9, CZ - 7, mira="west")
        for (x, z, f) in ((CX + 14, CZ - 3, "north"), (CX + 14, CZ + 3, "north"), (CX - 13, CZ - 10, "east"), (CX - 13, CZ + 10, "east")):
            self.banco(x, z, f)
        for (x, z) in ((CX - 15, CZ - 11), (CX - 15, CZ + 11), (CX + 15, CZ - 11), (CX + 15, CZ + 11), (CX + 3, CZ)):
            self.farola(x, z)
        self.sitios["plaza"] = (CX + 14, self.y(CX + 14, CZ) + 2, CZ)
        # las casas de la calle mayor (con el meson, la herreria y la panaderia) y sus huertos
        self.fila("east", CX - 3, self.Z0 + 14, CZ - 14)
        self.fila("east", CX - 3, CZ + 14, self.Z1 - 14)
        self.fila("west", CX + 3, self.Z0 + 14, CZ - 14, tiendas=("taberna",))
        self.fila("west", CX + 3, CZ + 14, self.Z1 - 14, tiendas=("herreria", "panaderia"))
        # dos granjas, donde quepan
        hechas = 0
        for (gx, gz) in ((CX - 95, CZ + 70), (CX + 90, CZ - 75), (CX - 90, CZ - 80), (CX + 95, CZ + 65)):
            if hechas >= 2:
                break
            if self.granja(gx, gz) is not None:
                hechas += 1
        # los campos de alrededor: un mosaico de parcelas en todo lo que queda (como el de los campos de fuera de la caja)
        self.parcelas(paso=52, centro=(CX, CZ))
        self.robles(cada=45, prob=0.5)
        self.plantas()
        self.o.unir()
        return self.o


# las aldeas de tierra adentro (parte 10z): nombre, centro, semilla, campanario (o espadana), fuente (o pozo); el terreno de
# cada una, de `aldeas_terreno.npz` (de `ProbarTerreno puerto ...` en su caja de 340 x 340)
ALDEAS = (
    ("puerto_campos_aldea_vado", 8300, -4400, 2311, True, True),
    ("puerto_campos_aldea_oeste", 7000, -3400, 2312, False, False),
    ("puerto_campos_aldea_sur", 8200, -2100, 2313, True, False),
    ("puerto_campos_aldea_alta", 9600, -5650, 2314, False, True),
)
TERRENO_ALDEAS = os.path.join(AQUI, "aldeas_terreno.npz")


def terrenos_aldeas():
    """El terreno de cada aldea (de `aldeas_terreno.npz`: los cuatro trozos, uno detras de otro)."""
    a = np.load(TERRENO_ALDEAS)
    out = []
    for k in range(len(ALDEAS)):
        t = Terreno.__new__(Terreno)
        t.x0, t.z0 = int(a["origen%d" % k][0]), int(a["origen%d" % k][1])
        t.y = a["y%d" % k].astype(int)
        t.agua = a["agua%d" % k].astype(int)
        t.p = a["p%d" % k].astype(int)
        t.g = np.zeros_like(t.p)
        t.fl = a["fl%d" % k].astype(int)
        t.d = np.zeros(t.y.shape)
        t.zf = np.zeros(t.y.shape)
        t.w, t.h = t.y.shape
        out.append(t)
    return out


def guardar_terrenos_aldeas(rutas):
    """Junta los trozos de `ProbarTerreno puerto` de las aldeas (en el orden de ALDEAS) en `aldeas_terreno.npz`."""
    datos = {}
    for k, ruta in enumerate(rutas):
        t = Terreno(ruta)
        datos["origen%d" % k] = np.array([t.x0, t.z0])
        datos["y%d" % k] = t.y.astype(np.int16)
        datos["agua%d" % k] = t.agua.astype(np.int16)
        datos["p%d" % k] = t.p.astype(np.int8)
        datos["fl%d" % k] = t.fl.astype(np.uint8)
    np.savez_compressed(TERRENO_ALDEAS, **datos)


VISTAS = {
    # nombre: (obra, camara, a donde mira)
    "1_arrabal": (0, (10620, 292, -3590), (10500, 252, -3500)),
    "2_plaza": (0, (10527, 256, -3501), (10470, 258, -3503)),
    "3_iglesia": (0, (10522, 262, -3484), (10474, 264, -3506)),
    "4_granja": (0, (10300, 250, -3215), (10245, 238, -3245)),
    "5_molinos": (1, (10560, 282, -4070), (10480, 262, -4060)),
    "6_aldea_molino": (1, (10350, 290, -4250), (10289, 255, -4320)),
    "7_puente": (2, (10205, 236, -4866), (10150, 240, -4862)),
    "8_aldea_norte": (2, (10140, 290, -5110), (10070, 254, -5175)),
    "9_campos": (0, (10560, 330, -3300), (10420, 245, -3480)),
}


def main():
    import time
    args = sys.argv[1:]
    t0 = time.time()
    t = Terreno(TERRENO)
    areas = [Oeste(t), Molinos(t), Norte(t)]
    if os.path.exists(TERRENO_ALDEAS):
        for (nombre, cx, cz, semilla, torre, fuente), ta in zip(ALDEAS, terrenos_aldeas()):
            areas.append(Aldea(ta, nombre, cx, cz, semilla, torre=torre, fuente=fuente))
    if "--obras" in args:
        # (solo las obras que llevan en el nombre alguno de estos trozos: `--obras molinos,norte`)
        trozos = args[args.index("--obras") + 1].split(",")
        areas = [a for a in areas if any(tr in a.nombre for tr in trozos)]
    import flotantes as Fl
    import entradas as En
    for a in areas:
        a.hacer()
        En.suavizar(a.o, Fl.cimas_de(a.t, a.o))       # (parte 12c: los caminos sin escalones de un bloque)
        En.arreglar(a.o, Fl.cimas_de(a.t, a.o))       # (parte 12c: las entradas bien hechas)
        Fl.asentar(a.o, Fl.cimas_de(a.t, a.o))        # (parte 12b: nada flotando)
        print(a.nombre, "bloques", a.o.cuantos(), "estados", len(a.o.paleta), "casas", len(a.casas), "sitios", a.sitios,
              "%.1f s" % (time.time() - t0))
    if "--guardar" in args:
        for a in areas:
            print(a.o.guardar())
    if "--vistas" in args:
        d = args[args.index("--vistas") + 1]
        solo = args[args.index("--solo") + 1].split(",") if "--solo" in args else None
        dibujar(areas, d, {k: v for k, v in VISTAS.items() if not solo or k.split("_")[0] in solo})
    return areas


def dibujar(areas, d, vistas):
    """Dibuja las vistas (`vista.py`) de las obras con la capa de arriba del terreno alrededor (en una copia)."""
    import time
    from vista import Vista
    t0 = time.time()
    os.makedirs(d, exist_ok=True)
    for nombre, (k, cam, mira) in vistas.items():
        a = areas[k]
        t = a.t
        o = a.o
        v = Obra(o.nombre, o.x0, o.y0, o.z0, o.sx, o.sy, o.sz)
        v.paleta, v.indice, v.v = list(o.paleta), dict(o.indice), o.v.copy()
        caja = (int(min(cam[0], mira[0])) - 160, o.y0, int(min(cam[2], mira[2])) - 160,
                int(max(cam[0], mira[0])) + 160, o.y0 + o.sy - 1, int(max(cam[2], mira[2])) + 160)
        hi, ro, lo = v.estado("hierba_verde"), v.estado("caliza_acantilado"), v.estado("hielo")
        for x in range(max(caja[0], o.x0), min(caja[3], o.x0 + o.sx - 1) + 1):
            for z in range(max(caja[2], o.z0), min(caja[5], o.z0 + o.sz - 1) + 1):
                if not (t.x0 <= x < t.x0 + t.w and t.z0 <= z < t.z0 + t.h):
                    continue
                g = a.y(x, z)
                for yy in range(g - (14 if a.tipo(x, z) != P_ALTO else 2), g + 1):
                    if v.dentro(x, yy, z) and v.get(x, yy, z) == 0:
                        v.poner(x, yy, z, hi if (yy == g and a.tipo(x, z) in (P_ALTO, 0)) else ro)
                w = int(t.agua[x - t.x0, z - t.z0])
                if w > g + 1 and v.dentro(x, w - 1, z) and v.get(x, w - 1, z) == 0:
                    v.poner(x, w - 1, z, lo)
        for i, s_ in enumerate(v.paleta):
            if s_.startswith("minecraft:water"):
                v.v[v.v == i] = lo
        vi = Vista(v, {})
        q = vi.quads(caja)
        vi.dibujar(os.path.join(d, nombre + ".png"), cam=cam, mira=mira, quads=q, fov=70, ancho=1280, alto=720,
                   sol=(-0.45, 0.62, -0.62), niebla=700)
        print(nombre, "%.1f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
