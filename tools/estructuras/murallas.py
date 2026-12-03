"""Las murallas, las puertas y los puentes de la Ciudad Portuaria (parte 10v; respuestas 26 y 47 del formulario de 50: "las
murallas y las puertas", "el rio cruza la ciudad con puentes"; y "con un nivel de detalle extremo, que cuadre todo bien").

Todo en lo alto (el terreno de `alto_terreno.npz`, el de las gradas, la ciudad alta y el castillo):

- **La muralla del norte**: de la torre del noreste del castillo baja por la ladera del cerro (el adarve en escalones) y sigue
  hacia el este por lo alto (z = -4290) hasta el borde del acantilado del norte.
- **La muralla del sur**: del borde de la garganta, al oeste de la ciudad alta, al sur por x = 10668 (al oeste de la
  catedral) y al este por z = -3382 hasta el borde del acantilado del sur.
- **La muralla** (`Lienzo`): el cuerpo de sillar de 5 de ancho con el adarve de losas a 11 del suelo; por fuera, la cornisa
  que sale y encima el pretil con sus almenas (merlones con su albardilla); por dentro, un murete; el talud de abajo por
  fuera; el adarve sube y baja con el terreno, en escalones; escaleras por dentro para subir al adarve.
- **Torres redondas** cada ~48 (la mitad por fuera de la muralla): el adarve las cruza por dos puertas, dos pisos con
  ventanas emplomadas, la escalera de mano y el tejado conico de pizarra azul con su gallardete (o almenas).
- **Las puertas del oeste y del sur**: dos torres gordas a los lados, el cuerpo de encima con sus almenas, el paso
  abovedado con las caras de piedra labrada, las puertas abiertas, el rastrillo levantado, el escudo de la ciudad y dos
  estandartes; los caminos enlosados hasta las calles de la ciudad alta y hacia fuera.
- **Los puentes de la garganta del rio** (`Puente`): el del castillo (de la cuesta del castillo a la ciudad alta, por x =
  10802) y el del este (por x = 10958): un arco de medio punto que nace de las paredes de la garganta, la rosca de piedra
  labrada, un ojo en cada timpano, la cornisa, el pretil, farolas y estandartes; los caminos de los dos lados y el paseo del
  borde de la garganta (con su pretil, bancos y farolas) de uno a otro.

No pisa nada de las otras obras (`ajenas`: lo que ponen las gradas, la ciudad alta, la catedral y el castillo se deja: el
juego pone las obras en orden y esta va despues).

    python3 tools/estructuras/murallas.py [--vistas carpeta [--solo 1,2]] [--guardar]
"""
import gzip
import math
import os
import struct
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from obra import Obra, SALIDA  # noqa: E402
from puerto import Terreno  # noqa: E402
from torres import Torre, OPUESTO, hacia  # noqa: E402

TERRENO = os.path.join(AQUI, "alto_terreno.npz")
X0, Z0, SX, SZ = 10650, -4312, 600, 948
Y0, SY = 165, 172
P = "sillar_puerto"
L = "sillar_puerto_liso"
ALTO = 11                     # el adarve (el bloque de losas) a ALTO - 1 del suelo; se anda a ALTO
CENTRO = (10950.0, -3800.0)   # un sitio de dentro de la ciudad (para saber hacia donde es fuera)
# (desde la parte 12h, de la torre del nordeste de la muralla de fuera del castillo nuevo)
NORTE = [(10893.5, -4316.5), (10920.5, -4291.5), (11222.5, -4290.5)]
SUR = [(10668.5, -4030.5), (10668.5, -3420.5), (10690.5, -3382.5), (11096.5, -3382.5)]
PUERTA_OESTE = (10668, -3500)       # en la muralla del sur, el tramo del oeste (el paso, de este a oeste)
PUERTA_SUR = (10950, -3382)         # el paso, de norte a sur
PUENTES = (10802, 10958)            # la x de en medio de cada puente (de norte a sur)
RAMPA_CASTILLO = (10802, -4032)     # donde acaba la cuesta de la puerta del sur del castillo
AJENAS = ("puerto_gradas", "puerto_alta", "puerto_catedral", "puerto_castillo")


def leer_obra(nombre):
    """Una obra guardada (`obra.py`): el origen y sus celdas (0 = nada)."""
    with open(os.path.join(SALIDA, nombre + ".bin"), "rb") as f:
        d = gzip.decompress(f.read())
    p = 4
    n = struct.unpack(">H", d[p:p + 2])[0]
    p += 2 + n
    x0, y0, z0, sx, sy, sz = struct.unpack(">6i", d[p:p + 24])
    p += 24
    k = struct.unpack(">i", d[p:p + 4])[0]
    p += 4
    for _ in range(k):
        n = struct.unpack(">H", d[p:p + 2])[0]
        p += 2 + n
    v = np.zeros((sx, sy, sz), np.uint16)
    for x in range(sx):
        for z in range(sz):
            nt = struct.unpack(">H", d[p:p + 2])[0]
            p += 2
            y = 0
            for _ in range(nt):
                ln, s = struct.unpack(">HH", d[p:p + 4])
                p += 4
                if s:
                    v[x, y:y + ln, z] = s
                y += ln
    return (x0, y0, z0), v


def cardinal(vx, vz):
    return hacia(vx, vz)


class Lienzo:
    """Un tramo de muralla a lo largo de una linea quebrada: para cada columna de alrededor, lo lejos a lo largo (`s`), el
    desvio hacia fuera (`o`, + fuera) y la direccion de fuera del tramo mas cercano; el adarve (`ya`, el bloque de losas + 1:
    donde se anda) en cada s, siguiendo el terreno en escalones de 1."""

    def __init__(self, m, pts, margen=9):
        self.m = m
        self.pts = [np.array(p, float) for p in pts]
        segs = []
        s0 = 0.0
        for a, b in zip(self.pts[:-1], self.pts[1:]):
            d = b - a
            ln = float(np.hypot(*d))
            u = d / ln
            n = np.array([u[1], -u[0]])
            mid = (a + b) / 2
            if np.dot(np.array(CENTRO) - mid, n) > 0:
                n = -n
            segs.append((a, u, n, ln, s0))
            s0 += ln
        self.segs = segs
        self.largo = s0
        xs = [p[0] for p in self.pts]
        zs = [p[1] for p in self.pts]
        self.x0, self.x1 = int(min(xs)) - margen, int(max(xs)) + margen
        self.z0, self.z1 = int(min(zs)) - margen, int(max(zs)) + margen
        gx, gz = np.meshgrid(np.arange(self.x0, self.x1 + 1) + 0.5, np.arange(self.z0, self.z1 + 1) + 0.5, indexing="ij")
        best = np.full(gx.shape, 1e9)
        S = np.zeros(gx.shape)
        O = np.zeros(gx.shape)
        K = np.zeros(gx.shape, int)
        for k, (a, u, n, ln, s0) in enumerate(segs):
            rx, rz = gx - a[0], gz - a[1]
            tt = np.clip(rx * u[0] + rz * u[1], 0, ln)
            qx, qz = a[0] + u[0] * tt, a[1] + u[1] * tt
            dist = np.hypot(gx - qx, gz - qz)
            o = (gx - qx) * n[0] + (gz - qz) * n[1]
            # (en los extremos de los tramos de en medio, el desvio es la distancia con su signo)
            mejor = dist < best - 1e-9
            best = np.where(mejor, dist, best)
            S = np.where(mejor, s0 + tt, S)
            O = np.where(mejor, o, O)
            K = np.where(mejor, k, K)
        self.dist, self.S, self.O, self.K = best, S, O, K
        # el adarve en cada s: lo mas alto del terreno de la seccion (|o| <= 3,5) + ALTO, con escalones de 1
        ns = int(math.ceil(self.largo)) + 2
        g = np.full(ns, -1)
        for i in range(gx.shape[0]):
            for j in range(gx.shape[1]):
                if abs(O[i, j]) <= 3.5 and best[i, j] <= 3.6:
                    si = int(S[i, j])
                    g[si] = max(g[si], m.cima(self.x0 + i, self.z0 + j))
        for i in range(ns):
            if g[i] < 0:
                g[i] = g[i - 1] if i else max(g)
        ya = np.array([max(g[max(0, i - 3):i + 4]) for i in range(ns)]) + ALTO
        for i in range(1, ns):
            ya[i] = max(ya[i], ya[i - 1] - 1)
        for i in range(ns - 2, -1, -1):
            ya[i] = max(ya[i], ya[i + 1] - 1)
        self.ya = ya

    def columnas(self, omin=-3.0, omax=4.6):
        """(x, z, s, o, k) de las columnas de la seccion (del murete de dentro al talud de fuera)."""
        for i in range(self.S.shape[0]):
            for j in range(self.S.shape[1]):
                o = self.O[i, j]
                if omin < o <= omax and self.dist[i, j] <= max(abs(omin), omax) + 0.01:
                    # (que el punto mas cercano no sea un extremo: si no, en las puntas sale un abanico)
                    k = self.K[i, j]
                    a, u, n, ln, s0 = self.segs[k]
                    t = self.S[i, j] - s0
                    if (t <= 0 and k > 0) or (t >= ln and k < len(self.segs) - 1):
                        pass
                    elif (t <= 0.01 and k == 0) or (t >= ln - 0.01 and k == len(self.segs) - 1):
                        continue
                    yield self.x0 + i, self.z0 + j, self.S[i, j], o, k

    def y_adarve(self, s):
        return int(self.ya[int(min(max(s, 0), len(self.ya) - 1))])

    def fuera(self, k):
        n = self.segs[k][2]
        return cardinal(n[0], n[1])

    def punto(self, s, o=0.0):
        """El punto (x, z) a lo largo s y o hacia fuera."""
        for a, u, n, ln, s0 in self.segs:
            if s <= s0 + ln or (a is self.segs[-1][0]):
                t = s - s0
                p = a + u * t + n * o
                return float(p[0]), float(p[1]), cardinal(n[0], n[1]), cardinal(u[0], u[1])
        a, u, n, ln, s0 = self.segs[-1]
        p = a + u * (s - s0) + n * o
        return float(p[0]), float(p[1]), cardinal(n[0], n[1]), cardinal(u[0], u[1])


class Murallas:
    def __init__(self, t):
        self.t = t
        self.o = Obra("puerto_murallas", X0, Y0, Z0, SX, SY, SZ)
        self.rng = np.random.default_rng(1066)
        self.ajenas = [leer_obra(n) for n in AJENAS]
        self.huecos = []          # (x0, z0, x1, z1): donde la muralla no va (las puertas)
        self.torres = []

    # ------------------------------------------------------------------ ayudas
    def cima(self, x, z):
        i, k = x - self.t.x0, z - self.t.z0
        if 0 <= i < self.t.y.shape[0] and 0 <= k < self.t.y.shape[1]:
            return int(self.t.y[i, k])
        return 250

    def tipo(self, x, z):
        i, k = x - self.t.x0, z - self.t.z0
        if 0 <= i < self.t.p.shape[0] and 0 <= k < self.t.p.shape[1]:
            return int(self.t.p[i, k])
        return 0

    def ajeno(self, x, y, z):
        for (x0, y0, z0), v in self.ajenas:
            i, j, k = x - x0, y - y0, z - z0
            if 0 <= i < v.shape[0] and 0 <= j < v.shape[1] and 0 <= k < v.shape[2] and v[i, j, k]:
                return True
        return False

    def ajeno_col(self, x, z):
        for (x0, y0, z0), v in self.ajenas:
            i, k = x - x0, z - z0
            if 0 <= i < v.shape[0] and 0 <= k < v.shape[2] and v[i, :, k].any():
                return True
        return False

    def pon(self, x, y, z, b, **p):
        if not self.ajeno(x, y, z):
            if b == P and not p:
                b = self.tono(x, y, z)
            self.o.poner(x, y, z, b, **p)

    def tono(self, x, y, z):
        """La piedra de varios tonos (respuesta 28): a manchas (un ruido suave), el sillar claro, el sucio, el gris y el de
        Carcava, y mas musgo abajo."""
        import gotica as G
        # (una mancha suave decide que tonos hay por ahi; cada bloque, uno de ellos: piedras repuestas, no manchas lisas)
        n = G._ruido3(x * 0.11 + 3.1, y * 0.15, z * 0.11)
        h = ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) & 0xFFFF
        u = ((h * 2654435761) & 0xFFFF) / 65535.0
        if n < 0.3:
            pesos = (("sillar_puerto", 0.45), ("sillar_puerto_musgoso", 0.3), ("carcava", 0.15), ("carcava_sucia", 0.1))
        elif n < 0.7:
            pesos = (("sillar_puerto", 0.72), ("carcava", 0.1), ("sillar_gris", 0.08), ("sillar_puerto_liso", 0.06),
                     ("carcava_sucia", 0.04))
        else:
            pesos = (("sillar_puerto", 0.5), ("sillar_gris", 0.25), ("carcava", 0.15), ("carcava_sucia", 0.1))
        acc = 0.0
        for b, w in pesos:
            acc += w
            if u <= acc:
                return b
        return P

    def get(self, x, y, z):
        return self.o.que(x, y, z)

    def en_hueco(self, x, z):
        return any(a <= x <= c and b <= z <= d for (a, b, c, d) in self.huecos)

    def piedra(self, y, suelo):
        """El sillar (de varios tonos al ponerlo: `tono`), con mas musgo abajo."""
        if y - suelo <= 3 and self.rng.random() < 0.3 - (y - suelo) * 0.06:
            return "sillar_puerto_musgoso"
        return P

    # ------------------------------------------------------------------ la muralla
    def lienzo(self, pts):
        m = Lienzo(self, pts)
        for x, z, s, o, k in m.columnas(omax=5.8):
            if self.en_hueco(x, z):
                continue
            g = self.cima(x, z)
            ya = m.y_adarve(s)
            fuera = m.fuera(k)
            dentro = OPUESTO[fuera]
            recto = abs(m.segs[k][1][0]) < 0.05 or abs(m.segs[k][1][1]) < 0.05
            if -3.0 < o <= 2.0:
                # el cuerpo, el adarve de losas y el murete de dentro
                for y in range(g + 1, ya - 1):
                    self.pon(x, y, z, self.piedra(y, g))
                self.pon(x, ya - 1, z, "losas_puerto")
                if o <= -2.0:
                    self.pon(x, ya, z, f"{P}_muro")
                    self.pon(x, ya + 1, z, "minecraft:air")
                else:
                    sube = m.y_adarve(s + 1) > ya or m.y_adarve(s - 1) > ya
                    if sube:
                        # el escalon del adarve: la escalera mirando hacia donde sube
                        ds = 1 if m.y_adarve(s + 1) > ya else -1
                        u = m.segs[k][1] * ds
                        self.pon(x, ya, z, f"{P}_escalera", facing=cardinal(u[0], u[1]), half="bottom",
                                 shape="straight")
                    else:
                        self.pon(x, ya, z, "minecraft:air")
                    for y in range(ya + 1, ya + 3):
                        self.pon(x, y, z, "minecraft:air")
            elif 2.0 < o <= 3.0:
                # la cornisa que sale, el pretil y las almenas
                self.pon(x, ya - 1, z, f"{P}_cornisa", facing=fuera)
                self.pon(x, ya, z, P)
                if int(math.floor(s)) % 3 != 2:
                    self.pon(x, ya + 1, z, P)
                    self.pon(x, ya + 2, z, f"{P}_losa", type="bottom")
                else:
                    self.pon(x, ya + 1, z, "minecraft:air")
                # el talud de abajo (y el muro entre el talud y la cornisa)
                for y in range(g + 1, ya - 1):
                    self.pon(x, y, z, self.piedra(y, g))
                if recto:
                    self.pon(x, ya - 2, z, P)
            elif 3.0 < o <= 5.8:
                # los contrafuertes (respuesta 28): cada 9, de 2 de ancho, que salen 2 y acaban en talud; y el talud de
                # abajo (tres escalones que salen: el alto del de dentro, 5)
                cf = recto and int(math.floor(s)) % 9 < 2 and not self.cerca_torre(x, z, 9.0) and o <= 5.0
                if cf:
                    tope = ya - 5 if o <= 4.0 else ya - 8
                    for y in range(g + 1, tope):
                        self.pon(x, y, z, self.piedra(y, g))
                    self.pon(x, tope, z, f"{P}_escalera", facing=dentro, half="bottom", shape="straight")
                    continue
                h = 5 if o <= 4.0 else (3 if o <= 5.0 else 1)
                if not recto:
                    h = max(1, h - 2)
                for y in range(g + 1, g + h):
                    self.pon(x, y, z, self.piedra(y, g))
                self.pon(x, g + h, z, f"{P}_escalera", facing=dentro, half="bottom", shape="straight")
                # en la cara de la muralla (la fila de junto): los estandartes y la hiedra que cuelga
                if o <= 4.0 and recto:
                    si = int(math.floor(s))
                    if si % 27 == 13 and not self.cerca_torre(x, z, 10.0):
                        self.pon(x, ya - 3, z, "estandarte_puerto", facing=fuera)
                    elif self.rng.random() < 0.05 and si % 27 not in (12, 13, 14):
                        largo = int(self.rng.integers(3, 10))
                        for y in range(ya - 2, max(g + h, ya - 2 - largo), -1):
                            if self.get(x, y, z) in ("#nada", "minecraft:air"):
                                self.pon(x, y, z, "hiedra", **{dentro: "true"})
        return m

    def cerca_torre(self, x, z, d):
        return any((x - tx) ** 2 + (z - tz) ** 2 < (d + R) ** 2 for (tx, tz, _, R) in self.torres)

    def escalera_subida(self, m, s_arriba, sentido=1):
        """Una escalera de piedra por dentro de la muralla (pegada al murete, de 2 de ancho), que sube a lo largo hacia s_arriba
        (`sentido` +1: sube hacia +s) hasta el adarve; el murete se abre arriba."""
        ya = m.y_adarve(s_arriba)
        x_a, z_a, fuera, _ = m.punto(s_arriba, -3.5)
        k = int(np.searchsorted([sg[4] for sg in m.segs], s_arriba, side="right")) - 1
        u = m.segs[k][1] * sentido
        n = m.segs[k][2]
        g0 = self.cima(int(math.floor(x_a)), int(math.floor(z_a)))
        alto = ya - 1 - g0
        if alto < 2:
            return
        for i in range(alto + 1):
            s = s_arriba - sentido * (alto - i)
            for oo in (-3.5, -4.5):
                p = m.punto(s, oo)
                x, z = int(math.floor(p[0])), int(math.floor(p[1]))
                g = self.cima(x, z)
                y_esc = g0 + 1 + i if i < alto else ya - 1
                for y in range(g + 1, y_esc):
                    self.pon(x, y, z, P)
                if i < alto:
                    self.pon(x, y_esc, z, f"{P}_escalera", facing=cardinal(u[0], u[1]), half="bottom", shape="straight")
                else:
                    self.pon(x, y_esc, z, "losas_puerto")
                for y in range(y_esc + 1, y_esc + 4):
                    self.pon(x, y, z, "minecraft:air")
            if i == 0:
                # el pretil de fuera de la escalera (el lado de la ciudad)
                pass
        # la entrada: el murete de dentro, abierto en lo alto de la escalera
        for ds in range(-1, 2):
            p = m.punto(s_arriba + ds * sentido, -2.5)
            x, z = int(math.floor(p[0])), int(math.floor(p[1]))
            self.pon(x, ya, z, "minecraft:air")
        # el pretil por el lado de la ciudad
        for i in range(alto + 1):
            s = s_arriba - sentido * (alto - i)
            p = m.punto(s, -5.5)
            x, z = int(math.floor(p[0])), int(math.floor(p[1]))
            g = self.cima(x, z)
            y_esc = g0 + 1 + i if i < alto else ya - 1
            for y in range(g + 1, y_esc + 1):
                self.pon(x, y, z, P)
            self.pon(x, y_esc + 1, z, f"{P}_muro")

    def torre(self, m, s, radio=4.6, alto=10, techo="cono"):
        """Una torre redonda en la muralla, con el centro en la cara de fuera (la mitad sale): maciza hasta el adarve, dos
        pisos (el de abajo al nivel del adarve, que la cruza por dos puertas), ventanas, la escalera de mano y el tejado."""
        cx, cz, fuera, a_lo_largo = m.punto(s, 2.0)
        ix, iz = int(math.floor(cx)), int(math.floor(cz))
        ya = m.y_adarve(s)
        S = ya - 1
        tw = Torre(self.o, ix, iz, S, radio, alto, np.random.default_rng(int(self.rng.integers(1 << 30))), techo=techo,
                   bandera=True)
        tw.o = self.o
        tw.pon = self.pon
        R = radio
        top = S + alto
        for x, z, r in tw.celdas(R + 1.6):
            if r < R + 0.5:
                g = self.cima(x, z)
                for y in range(g + 1, S):
                    self.pon(x, y, z, self.piedra(y, g))
                self.pon(x, S, z, P if r > R - 0.8 else "madera_roble")
            if R - 0.9 <= r < R + 0.5:
                for y in range(S + 1, top + 1):
                    self.pon(x, y, z, P)
            elif r < R - 0.9:
                for y in range(S + 1, top + 1):
                    self.pon(x, y, z, "madera_roble" if y == S + 5 else "minecraft:air")
            # el talud de abajo y, arriba, los matacanes: la cornisa que sale (canecillos) y encima la losa
            if R + 0.5 <= r < R + 1.5:
                g = self.cima(x, z)
                fuera_t = hacia(x + 0.5 - tw.cx, z + 0.5 - tw.cz)
                if g < S - 3:
                    for y in range(g + 1, g + 3):
                        self.pon(x, y, z, self.piedra(y, g))
                    self.pon(x, g + 3, z, f"{P}_escalera", facing=OPUESTO[fuera_t], half="bottom", shape="straight")
                self.pon(x, top - 1, z, f"{P}_cornisa", facing=fuera_t)
                self.pon(x, top, z, f"{P}_losa", type="top")
        # el paso del adarve por la torre (2 de ancho y 2 de alto): las dos puertas y el suelo de losas de una a otra
        for x, z, r in tw.celdas(R + 0.6):
            i, k = x - m.x0, z - m.z0
            if not (0 <= i < m.O.shape[0] and 0 <= k < m.O.shape[1]) or r >= R + 0.5:
                continue
            if -1.6 < m.O[i, k] <= 0.4:
                for y in (S + 1, S + 2):
                    self.pon(x, y, z, "minecraft:air")
                self.pon(x, S, z, "losas_puerto")
        # la escalera de mano al piso de arriba (contra la pared de fuera)
        ex, ez, _, _ = m.punto(s, 2.0 + R - 1.4)
        ex, ez = int(math.floor(ex)), int(math.floor(ez))
        for y in range(S + 1, S + 9):
            self.pon(ex, y, ez, "escalera_mano_roble", facing=OPUESTO[fuera])
        # ventanas: en el piso de arriba a los tres lados de fuera; saeteras (de barrotes) abajo
        u = np.array(m.segs[min(len(m.segs) - 1, int(np.searchsorted([sg[4] for sg in m.segs], s, side="right")) - 1)][1])
        n = np.array(m.segs[min(len(m.segs) - 1, int(np.searchsorted([sg[4] for sg in m.segs], s, side="right")) - 1)][2])
        for vec, y0, b in ((n, S + 6, "ventana"), (u, S + 6, "ventana"), (-u, S + 6, "ventana"), (n, S + 2, "saetera")):
            x = int(math.floor(tw.cx + vec[0] * (R - 0.4)))
            z = int(math.floor(tw.cz + vec[1] * (R - 0.4)))
            cara = cardinal(vec[0], vec[1])
            if (x, z) == (ex, ez):
                continue
            if b == "ventana":
                for y in (y0, y0 + 1):
                    self.pon(x, y, z, "ventana_rombos", facing=cara, encendida="false")
            else:
                self.pon(x, y0, z, "barrotes")
                self.pon(x, y0 + 1, z, "barrotes")
        # un farol colgado del techo del piso de abajo; y el estandarte de la ciudad por fuera, bajo los matacanes
        self.pon(ix, S + 4, iz, "farol", hanging="true")
        bx = int(math.floor(tw.cx + n[0] * (R + 0.6)))
        bz = int(math.floor(tw.cz + n[1] * (R + 0.6)))
        if self.get(bx, top - 3, bz) in ("#nada", "minecraft:air"):
            self.pon(bx, top - 3, bz, "estandarte_puerto", facing=cardinal(n[0], n[1]))
        if techo == "cono":
            tw.cono(top)
        else:
            tw.almenas(top)
        self.torres.append((ix, iz, S, R))
        return tw

    def torres_de(self, m, cada=48, saltar=(), plan=False):
        """Torres cada `cada` (y en las dos puntas), menos cerca de lo que hay en `saltar` (s); mas grandes que antes
        (respuesta 27: "las torres pequenas"): de radio 6 y 15 de alto, las de las puntas de 7 y 19."""
        n = max(1, int(round(m.largo / cada)))
        out = []
        for i in range(n + 1):
            s = m.largo * i / n
            if any(abs(s - q) < 16 for q in saltar):
                continue
            s = min(max(s, 2.0), m.largo - 2.0)
            techo = "cono" if self.rng.random() < 0.7 else "almenas"
            out.append((m, s, 6.0 if 0 < i < n else 7.0, 15 if 0 < i < n else 19, techo))
        if plan:
            return out
        for t in out:
            self.torre(t[0], t[1], radio=t[2], alto=t[3], techo=t[4])
        return out

    def braseros(self, m, cada=22, saltar=()):
        """Los braseros del adarve (respuesta 28): de trecho en trecho, por el lado de dentro del paso (junto al murete), no
        cerca de las torres ni de las puertas."""
        s = 9.0
        while s < m.largo - 5:
            if not any(abs(s - q) < 14 for q in saltar):
                x, z, fuera, _ = m.punto(s, -1.5)
                xi, zi = int(math.floor(x)), int(math.floor(z))
                if not self.cerca_torre(xi, zi, 3.0):
                    ya = m.y_adarve(s)
                    if self.get(xi, ya, zi) in ("#nada", "minecraft:air") and self.get(xi, ya - 1, zi).startswith("darkcraft:losas"):
                        self.pon(xi, ya, zi, "brasero")
            s += cada

    # ------------------------------------------------------------------ las puertas
    def puerta(self, cx, cz, eje, m, s):
        """La puerta: el paso a lo largo de `eje` ("x" o "z"); dos torres gordas por fuera a los lados, el cuerpo (13 a lo
        largo de la muralla, 12 de fondo) mas alto que el adarve, el paso abovedado de 5 x 8, las caras de piedra labrada,
        las puertas de madera abiertas, el rastrillo levantado, el escudo y los estandartes por fuera, faroles por dentro."""
        ya = m.y_adarve(s)
        _, _, fuera, _ = m.punto(s)
        # (u: a lo largo del paso, hacia fuera; w: a lo largo de la muralla)
        if eje == "x":
            u = (-1, 0) if fuera == "west" else (1, 0)
            w = (0, 1)
        else:
            u = (0, 1) if fuera == "south" else (0, -1)
            w = (1, 0)

        def W(a, b):    # a: a lo largo de la muralla (-6..6), b: a lo largo del paso (+ fuera)
            return cx + w[0] * a + u[0] * b, cz + w[1] * a + u[1] * b
        g = max(self.cima(*W(a, b)) for a in range(-6, 7) for b in range(-6, 7))
        S = g                                  # el suelo del paso (se anda a S + 1)
        top = max(ya + 5, S + 17)              # el suelo del cuerpo de arriba
        self.huecos.append((min(W(-7, -7)[0], W(7, 7)[0]), min(W(-7, -7)[1], W(7, 7)[1]),
                            max(W(-7, -7)[0], W(7, 7)[0]), max(W(-7, -7)[1], W(7, 7)[1])))
        cara_fuera = fuera
        cara_dentro = OPUESTO[fuera]
        # el cuerpo: de a -6 a 6 y de b -6 a 6
        for a in range(-6, 7):
            for b in range(-6, 7):
                x, z = W(a, b)
                gg = self.cima(x, z)
                for y in range(gg + 1, top + 4):
                    borde = abs(a) == 6 or abs(b) == 6
                    if y <= S:
                        self.pon(x, y, z, P)
                    elif y <= S + 10 and abs(a) >= 3:
                        # (parte 12b) los lados del paso, macizos hasta la sala de encima: la boveda se apoya en ellos (antes
                        # el cuerpo era hueco y la boveda del paso quedaba en el aire, con dos cuartos oscuros a los lados)
                        self.pon(x, y, z, P)
                    elif y < top:
                        self.pon(x, y, z, P if borde else "minecraft:air")
                    elif y == top:
                        self.pon(x, y, z, "losas_puerto" if not borde else P)
                    elif y == top + 1:
                        if borde:
                            self.pon(x, y, z, P)
                        else:
                            self.pon(x, y, z, "minecraft:air")
                    elif y == top + 2:
                        if borde and (a + b) % 2 == 0:
                            self.pon(x, y, z, P)
                            self.pon(x, y + 1, z, f"{P}_losa", type="bottom")
                        else:
                            self.pon(x, y, z, "minecraft:air")
                # la cornisa de debajo de las almenas, por fuera
                if abs(a) == 6 or abs(b) == 6:
                    pass
        for a in range(-7, 8):
            for b in range(-7, 8):
                if abs(a) == 7 or abs(b) == 7:
                    if abs(a) == 7 and abs(b) == 7:
                        continue
                    x, z = W(a, b)
                    f = cardinal(w[0] * np.sign(a) if abs(a) == 7 else u[0] * np.sign(b),
                                 w[1] * np.sign(a) if abs(a) == 7 else u[1] * np.sign(b))
                    self.pon(x, top, z, f"{P}_cornisa", facing=f)
        # el paso abovedado: 5 de ancho (a -2..2) y 8 de alto, de b -6 a 6
        for b in range(-6, 7):
            for a in range(-2, 3):
                x, z = W(a, b)
                self.pon(x, S, z, "adoquin_puerto")
                for y in range(S + 1, S + 9):
                    self.pon(x, y, z, "minecraft:air")
            # la boveda: escaleras del reves
            for a, f in ((-2, -1), (2, 1)):
                x, z = W(a, b)
                fw = cardinal(w[0] * f, w[1] * f)
                self.pon(x, S + 8, z, f"{P}_escalera", facing=fw, half="top", shape="straight")
            for a, f in ((-1, -1), (1, 1)):
                x, z = W(a, b)
                fw = cardinal(w[0] * f, w[1] * f)
                self.pon(x, S + 9, z, f"{P}_escalera", facing=fw, half="top", shape="straight")
            x, z = W(0, b)
            self.pon(x, S + 9, z, "minecraft:air")
            self.pon(x, S + 10, z, P)
            # (12b) el relleno de encima de la boveda, hasta la sala
            for a in (-2, -1, 1, 2):
                x2, z2 = W(a, b)
                self.pon(x2, S + 10, z2, P)
            for a in (-2, 2):
                x2, z2 = W(a, b)
                self.pon(x2, S + 9, z2, P)
            # la sala de encima del paso: el suelo a S + 11
            for a in range(-5, 6):
                x, z = W(a, b)
                if abs(b) < 6:
                    self.pon(x, S + 11, z, "madera_negra")
        # las caras del paso: el arco de piedra labrada (fuera y dentro)
        for b in (-6, 6):
            for a in range(-3, 4):
                for y in range(S + 1, S + 12):
                    if abs(a) == 3 or y >= S + 10:
                        x, z = W(a, b)
                        self.pon(x, y, z, L)
            for a, f in ((-2, -1), (2, 1)):
                x, z = W(a, b)
                fw = cardinal(w[0] * f, w[1] * f)
                self.pon(x, S + 9, z, f"{L}_escalera", facing=fw, half="top", shape="straight")
                self.pon(x, S + 8, z, "minecraft:air")
            for a, f in ((-1, -1), (1, 1)):
                x, z = W(a, b)
                fw = cardinal(w[0] * f, w[1] * f)
                self.pon(x, S + 10, z, f"{L}_escalera", facing=fw, half="top", shape="straight")
            for a in (-1, 0, 1):
                x, z = W(a, b)
                self.pon(x, S + 9, z, "minecraft:air")
        # el rastrillo levantado (en la ranura de b = 3) y las puertas abiertas (en b = -1)
        for a in range(-2, 3):
            x, z = W(a, 3)
            self.pon(x, S + 8 if abs(a) < 2 else S + 7, z, "barrotes")
        for a, bis in ((-2, "left"), (2, "right")):
            x, z = W(a, -1)
            for dy, mitad in ((1, "lower"), (2, "upper")):
                self.pon(x, S + dy, z, "madera_negra_puerta", facing=cara_fuera, half=mitad, hinge=bis, open="true",
                         powered="false")
        # el escudo y dos estandartes encima del arco de fuera; faroles a los lados por dentro
        x, z = W(0, 7)
        self.pon(x, S + 13, z, "escudo_pared", facing=cara_fuera)
        for a in (-2, 2):
            x, z = W(a, 7)
            self.pon(x, S + 16, z, "estandarte_puerto", facing=cara_fuera)
        for a in (-3, 3):
            x, z = W(a, -7)
            self.pon(x, S + 5, z, "farol_pared", facing=cara_dentro)
        # la sala de arriba: puertas al adarve de los dos lados (a = +-6, al nivel del adarve) y ventanas
        for a in (-6, 6):
            for b in (-1, 0):
                x, z = W(a, b)
                for y in (ya, ya + 1):
                    self.pon(x, y, z, "minecraft:air")
                self.pon(x, ya - 1, z, "losas_puerto")
                # (parte 12c) si el suelo de la sala queda uno por encima del adarve, en la puerta una losa (de medio en
                # medio) y el hueco uno mas alto; antes habia que saltar un bloque para entrar
                if S + 12 - ya == 1:
                    self.pon(x, ya, z, "losas_puerto_losa", type="bottom", waterlogged="false")
                    self.pon(x, ya + 2, z, "minecraft:air")
        # (el suelo de la sala, a la altura del adarve si queda por encima del paso)
        for b in (-6, 6):
            for a in (-3, 3):
                x, z = W(a, b)
                y = S + 13 if S + 13 < top - 1 else top - 2
                cara = cara_fuera if b > 0 else cara_dentro
                self.pon(x, y, z, "ventana_rombos", facing=cara, encendida="false")
                self.pon(x, y + 1, z, "ventana_rombos", facing=cara, encendida="false")
        # la escalera de mano de la sala al tejado
        x, z = W(5, -4)
        for y in range(S + 12, top + 1):
            self.pon(x, y, z, "escalera_mano_roble", facing=cardinal(-w[0], -w[1]))
        self.pon(x, top, z, "madera_roble_trampilla", facing=cardinal(-w[0], -w[1]), half="top", open="false",
                 powered="false")
        # las dos torres gordas, por fuera a los lados
        for a in (-12, 12):
            x, z = W(a, 4)
            self.torre_puerta(x, z, S, top + 8, radio=6.0)
        # los braseros de la puerta, por fuera a los dos lados del paso, sobre su pedestal
        for a in (-4, 4):
            x, z = W(a, 8)
            g = self.cima(x, z)
            for y in range(g + 1, S + 1):
                self.pon(x, y, z, P)
            self.pon(x, S + 1, z, L)
            self.pon(x, S + 2, z, "brasero")
        # el camino: de dentro a fuera, enlosado
        return S, W

    def torre_puerta(self, cx, cz, S, top, radio=5.5):
        tw = Torre(self.o, cx, cz, S, radio, top - S, np.random.default_rng(int(self.rng.integers(1 << 30))), techo="cono")
        tw.pon = self.pon
        R = radio
        for x, z, r in tw.celdas(R + 1.6):
            if r < R + 0.5:
                g = self.cima(x, z)
                for y in range(g + 1, S + 1):
                    self.pon(x, y, z, P)
            if R - 0.9 <= r < R + 0.5:
                for y in range(S + 1, top + 1):
                    self.pon(x, y, z, P)
            elif r < R - 0.9:
                for y in range(S + 1, top + 1):
                    self.pon(x, y, z, "madera_roble" if (y - S) % 6 == 0 else "minecraft:air")
            if R + 0.5 <= r < R + 1.5:
                g = self.cima(x, z)
                self.pon(x, g + 1, z, f"{P}_escalera", facing=OPUESTO[hacia(x + 0.5 - tw.cx, z + 0.5 - tw.cz)],
                         half="bottom", shape="straight")
                self.pon(x, top, z, f"{P}_losa", type="top")
        for k, y in enumerate(range(S + 4, top - 2, 6)):
            for (ux, uz, cara) in ((0, -1, "north"), (0, 1, "south"), (-1, 0, "west"), (1, 0, "east")):
                if (k + (1 if ux else 0)) % 2:
                    continue
                x = int(math.floor(tw.cx + ux * (R - 0.4)))
                z = int(math.floor(tw.cz + uz * (R - 0.4)))
                for yy in (y, y + 1):
                    self.pon(x, yy, z, "ventana_rombos", facing=cara, encendida="false")
        tw.cono(top)
        self.torres.append((cx, cz, S, R))

    # ------------------------------------------------------------------ los caminos
    def camino(self, pts, ancho=5, material="adoquin_puerto", pretil=None, farolas=0, bancos=False):
        """Un camino enlosado por una linea quebrada (sobre el terreno, siguiendo su altura); `pretil` "izq"/"der": un pretil
        de muro por ese lado (mirando a lo largo); farolas cada `farolas`."""
        pts = [np.array(p, float) for p in pts]
        hechas = set()
        s_tot = 0.0
        ultima = -100.0
        for a, b in zip(pts[:-1], pts[1:]):
            d = b - a
            ln = float(np.hypot(*d))
            u = d / ln
            n = np.array([-u[1], u[0]])
            t = 0.0
            while t <= ln:
                c = a + u * t
                for k in np.arange(-(ancho - 1) / 2, (ancho - 1) / 2 + 0.01, 0.5):
                    q = c + n * k
                    x, z = int(math.floor(q[0])), int(math.floor(q[1]))
                    if (x, z) in hechas or self.en_hueco(x, z) or self.ajeno_col(x, z):
                        continue
                    hechas.add((x, z))
                    g = self.cima(x, z)
                    if self.tipo(x, z) not in (4, 0):
                        continue
                    self.pon(x, g, z, material)
                    for y in range(g + 1, g + 4):
                        if self.get(x, y, z) == "#nada":
                            self.pon(x, y, z, "minecraft:air")
                for lado, nombre in ((-1, "izq"), (1, "der")):
                    if pretil != nombre:
                        continue
                    q = c + n * lado * ((ancho + 1) / 2)
                    x, z = int(math.floor(q[0])), int(math.floor(q[1]))
                    if (x, z) in hechas or self.ajeno_col(x, z) or self.tipo(x, z) not in (4, 0):
                        continue
                    hechas.add((x, z))
                    g = self.cima(x, z)
                    self.pon(x, g, z, P)
                    self.pon(x, g + 1, z, f"{P}_muro")
                if farolas and s_tot + t - ultima >= farolas:
                    q = c + n * (-(ancho - 1) / 2 if pretil != "izq" else (ancho - 1) / 2)
                    x, z = int(math.floor(q[0])), int(math.floor(q[1]))
                    if not self.ajeno_col(x, z) and self.tipo(x, z) in (4, 0):
                        g = self.cima(x, z)
                        self.pon(x, g + 1, z, "farola")
                        self.pon(x, g + 2, z, "minecraft:air")
                        ultima = s_tot + t
                t += 0.5
            s_tot += ln
        return hechas

    # ------------------------------------------------------------------ los puentes
    def bordes_garganta(self, x):
        """Los dos bordes de la garganta en esa x (las z del ultimo de lo alto antes y del primero despues)."""
        zs = [z for z in range(-4100, -3800) if self.tipo(x, z) == 8]
        za, zb = min(zs), max(zs)
        zn = max(z for z in range(za - 30, za) if self.tipo(x, z) == 4)
        zs_ = min(z for z in range(zb + 1, zb + 30) if self.tipo(x, z) == 4)
        return zn, zs_

    def puente(self, bx):
        """El puente: 9 de ancho (bx - 4 .. bx + 4), el arco de medio punto de borde a borde de la garganta, la rosca de
        piedra labrada, un ojo en cada timpano, la cornisa por fuera, el pretil, farolas y estandartes."""
        zn, zs = self.bordes_garganta(bx)
        yd = max(self.cima(x, z) for x in range(bx - 4, bx + 5) for z in (zn, zs))     # el bloque del tablero
        zc = (zn + zs + 1) / 2.0
        r = (zs - zn + 1) / 2.0 + 1.5
        ys = yd - 5 - r                         # (la clave, 5 por debajo del tablero)

        def intrados(z):
            dz = z + 0.5 - zc
            if abs(dz) >= r:
                return -1e9
            return ys + math.sqrt(r * r - dz * dz)

        for z in range(int(zn - 2), int(zs + 3)):
            yi = intrados(z)
            for x in range(bx - 4, bx + 5):
                g = self.cima(x, z)
                cara = x in (bx - 4, bx + 4)
                y_bajo = g + 1
                if yi > -1e8 and g < yi:
                    # la parte de abajo del arco: losa de arriba si la curva pasa por la mitad de abajo del bloque
                    yb = int(math.floor(yi))
                    if yi - yb < 0.5:
                        self.pon(x, yb, z, L if cara else P)
                    else:
                        self.pon(x, yb, z, f"{L if cara else P}_losa", type="top")
                    y_bajo = yb + 1
                for y in range(y_bajo, yd):
                    rosca = yi > -1e8 and y - yi < 2.6
                    self.pon(x, y, z, L if (cara and rosca) else P)
            # la rosca en relieve: las dovelas de las caras salen un bloque (de la curva hasta 2,6 por encima)
            if yi > -1e8:
                for x, f in ((bx - 5, "west"), (bx + 5, "east")):
                    g = self.cima(x, z)
                    yb = int(math.floor(yi))
                    for y in range(max(g + 1, yb + 1), int(math.floor(yi + 2.6)) + 1):
                        if y < yd - 1:
                            self.pon(x, y, z, L)
            # el tablero y el pretil
            for x in range(bx - 4, bx + 5):
                if x in (bx - 4, bx + 4):
                    self.pon(x, yd, z, P)
                    self.pon(x, yd + 1, z, f"{P}_muro")
                else:
                    self.pon(x, yd, z, "adoquin_puerto")
                    for y in range(yd + 1, yd + 4):
                        self.pon(x, y, z, "minecraft:air")
            # la cornisa por fuera, debajo del pretil
            if zn <= z <= zs:
                self.pon(bx - 5, yd, z, f"{P}_cornisa", facing="west")
                self.pon(bx + 5, yd, z, f"{P}_cornisa", facing="east")
        # farolas en las cuatro esquinas y en medio; estandartes colgados en medio de las caras
        for z in (zn, int(round(zc)), zs):
            for x in (bx - 3, bx + 3):
                self.pon(x, yd + 1, z, "farola")
                self.pon(x, yd + 2, z, "minecraft:air")
        for zz in (int(round(zc - 0.72 * r)), int(round(zc + 0.72 * r))):
            self.pon(bx - 5, yd - 2, zz, "estandarte_puerto", facing="west")
            self.pon(bx + 5, yd - 2, zz, "estandarte_puerto", facing="east")
        return zn, zs, yd

    # ------------------------------------------------------------------ todo
    def hacer(self):
        # las puertas primero (la muralla deja su hueco)
        mn = Lienzo(self, NORTE)
        ms = Lienzo(self, SUR)
        s_oeste = self.s_de(ms, PUERTA_OESTE)
        s_sur = self.s_de(ms, PUERTA_SUR)
        S_o, W_o = self.puerta(PUERTA_OESTE[0], PUERTA_OESTE[1], "x", ms, s_oeste)
        S_s, W_s = self.puerta(PUERTA_SUR[0], PUERTA_SUR[1], "z", ms, s_sur)
        plan = self.torres_de(mn, saltar=(0.0,), plan=True) + self.torres_de(ms, saltar=(s_oeste, s_sur), plan=True)
        for (m_, s_, radio, alto, techo) in plan:
            cx, cz, _, _ = m_.punto(s_, 2.0)
            self.torres.append((int(math.floor(cx)), int(math.floor(cz)), 0, radio))
        self.lienzo(NORTE)
        self.lienzo(SUR)
        self.torres = [t for t in self.torres if t[2] != 0]
        for (m_, s_, radio, alto, techo) in plan:
            self.torre(m_, s_, radio=radio, alto=alto, techo=techo)
        self.braseros(mn)
        self.braseros(ms, saltar=(s_oeste, s_sur))
        # escaleras para subir al adarve (junto a las puertas, por dentro, y alguna mas)
        for s in (s_oeste - 16, s_oeste + 16, s_sur - 16, s_sur + 16, ms.largo * 0.18, ms.largo * 0.62):
            self.escalera_subida(ms, s, sentido=1 if s < (s_oeste + s_sur) / 2 else 1)
        for s in (mn.largo * 0.45, mn.largo * 0.8):
            self.escalera_subida(mn, s)
        # los puentes y sus caminos
        zn1, zs1, yd1 = self.puente(PUENTES[0])
        zn2, zs2, yd2 = self.puente(PUENTES[1])
        bx1, bx2 = PUENTES
        # (desde la parte 12h, del puente del castillo se entra derecho a la puerta del sur de su muralla de fuera)
        self.camino([(bx1 + 0.5, zs1 + 2.5), (bx1 + 0.5, -3856.5)], ancho=7, farolas=16)
        self.camino([(bx2 + 0.5, zs2 + 2.5), (bx2 + 0.5, -3856.5)], ancho=7, farolas=16)
        # el paseo del borde de la garganta: del camino del castillo al puente del este, a 7 del borde
        paseo = self.paseo(10868, bx2 - 4)       # (parte 12h: desde la esquina del sureste de la muralla del castillo)
        self.camino(paseo, ancho=5, pretil="der", farolas=18)
        self.camino([(bx2 + 0.5, paseo[-1][1]), (bx2 + 0.5, zn2 - 2.5)], ancho=7)
        self.bancos_paseo(paseo)
        # los caminos de las puertas: hacia dentro hasta las calles de la ciudad alta y hacia fuera
        zo = PUERTA_OESTE[1] + 0.5
        self.camino([(PUERTA_OESTE[0] + 7.5, zo), (10812.5, zo)], ancho=5, farolas=20)
        self.camino([(PUERTA_OESTE[0] - 7.5, zo), (PUERTA_OESTE[0] - 40.5, zo)], ancho=5)
        xs_ = PUERTA_SUR[0] + 0.5
        self.camino([(xs_, PUERTA_SUR[1] - 7.5), (xs_, -3396.5)], ancho=5)
        self.camino([(xs_, PUERTA_SUR[1] + 7.5), (xs_, PUERTA_SUR[1] + 15.5)], ancho=5)
        self.o.unir()
        return self.o

    def s_de(self, m, p):
        best, sb = 1e9, 0.0
        for a, u, n, ln, s0 in m.segs:
            q = np.array(p, float) + 0.5 - a
            t = float(np.clip(np.dot(q, u), 0, ln))
            d = float(np.hypot(*(q - u * t)))
            if d < best:
                best, sb = d, s0 + t
        return sb

    def paseo(self, xa, xb):
        """La linea del paseo: a 8 del borde de la garganta (por el lado de la ciudad), de xa a xb."""
        pts = []
        for x in range(xa, xb + 1, 6):
            zs = [z for z in range(-4060, -3860) if self.tipo(x, z) == 8]
            if not zs:
                continue
            za = min(zs)
            zn = max(z for z in range(za - 40, za) if self.tipo(x, z) == 4)
            pts.append((x + 0.5, zn - 7.5))
        return pts

    def bancos_paseo(self, pts):
        """Bancos de cara a la garganta, junto al pretil, cada 14."""
        ultimo = -100.0
        s = 0.0
        for a, b in zip(pts[:-1], pts[1:]):
            a, b = np.array(a), np.array(b)
            ln = float(np.hypot(*(b - a)))
            u = (b - a) / ln
            n = np.array([-u[1], u[0]])
            t = 0.0
            while t <= ln:
                if s + t - ultimo >= 14:
                    q = a + u * t + n * 1.0
                    x, z = int(math.floor(q[0])), int(math.floor(q[1]))
                    if not self.ajeno_col(x, z):
                        g = self.cima(x, z)
                        self.pon(x, g + 1, z, "banco_roble", facing=cardinal(u[0], u[1]))
                        ultimo = s + t
                t += 1.0
            s += ln


def main():
    args = sys.argv[1:]
    import time
    t0 = time.time()
    t = Terreno(TERRENO)
    mu = Murallas(t)
    o = mu.hacer()
    import flotantes as Fl
    import entradas as En
    aps = [Fl.obra_de_bin(n) for n in ("puerto_gradas", "puerto_alta", "puerto_catedral", "puerto_castillo")]
    En.suavizar(o, Fl.cimas_de(t, o), apoyos=aps)        # (parte 12c: los caminos sin escalones de un bloque)
    En.arreglar(o, Fl.cimas_de(t, o), apoyos=aps)        # (parte 12c)
    Fl.asentar(o, Fl.cimas_de(t, o), apoyos=aps)         # (parte 12b)
    print("murallas: bloques", o.cuantos(), "estados", len(o.paleta), "torres", len(mu.torres), "%.1f s" % (time.time() - t0))
    if "--vistas" in args:
        from vista import Vista
        d = args[args.index("--vistas") + 1]
        os.makedirs(d, exist_ok=True)
        # el terreno de alrededor (la capa de arriba), para ver la obra en su sitio
        for x in range(o.x0, o.x0 + o.sx):
            i = x - t.x0
            if not 0 <= i < t.y.shape[0]:
                continue
            for z in range(o.z0, o.z0 + o.sz):
                k = z - t.z0
                if not 0 <= k < t.y.shape[1]:
                    continue
                yt = int(t.y[i, k])
                for y in range(yt - 2, yt + 1):
                    if o.dentro(x, y, z) and o.get(x, y, z) == 0:
                        o.poner(x, y, z, "hierba_verde" if y == yt else "caliza_acantilado")
        v = Vista(o, {})
        q = v.quads()
        print("caras:", len(q), "%.1f s" % (time.time() - t0))
        vistas = {
            "1_norte": ((11060, 285, -4240), (10990, 265, -4300)),
            "2_puerta_oeste": ((10630, 255, -3520), (10668, 262, -3500)),
            "3_puerta_sur": ((10965, 256, -3350), (10950, 262, -3382)),
            "4_puente_castillo": ((10760, 240, -3990), (10802, 240, -3955)),
            "5_puente_este": ((10995, 235, -3955), (10958, 240, -3910)),
            "6_adarve": ((10669, 262.6, -3440), (10668, 262, -3600)),
            "7_subida": ((10930, 300, -4230), (10885, 280, -4275)),
        }
        solo = args[args.index("--solo") + 1].split(",") if "--solo" in args else None
        for nombre, (cam, mira) in vistas.items():
            if solo and nombre.split("_")[0] not in solo:
                continue
            v.dibujar(os.path.join(d, nombre + ".png"), cam=cam, mira=mira, quads=q, fov=70, ancho=1280, alto=720,
                      sol=(-0.45, 0.62, -0.62), niebla=700)
            print(nombre, "%.1f s" % (time.time() - t0))
    if "--guardar" in args:
        print(o.guardar())
    return mu


if __name__ == "__main__":
    main()
