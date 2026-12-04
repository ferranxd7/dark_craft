"""El castillo de la Ciudad Portuaria, rehecho (parte 12h; respuestas 29 a 51 del formulario de 60, ver `PLAN.md`, "El
castillo nuevo: el plano"): **gigante, a los dos lados de la garganta del Rio de Hiel, con puentes**, mezcla de Stormveil,
Leyndell y Anor Londo, entero pero abandonado, con los tejados en azoteas con almenas y muchos estandartes.

Lo de la parte 12h1 (por fuera; lo de dentro va en las partes que vienen):

- **el cerro** (llano a 297): **la muralla de dentro** por el borde de lo alto (14 tramos rectos con una torre en cada
  esquina, redondas y cuadradas una si y otra no; el adarve a 318), **la puerta del oeste** (la de la escalinata) y **la del
  sur** (la de la cuesta de la ciudad), **el cuerpo principal** (61 x 81, nueve pisos de 8 alrededor del claustro, hasta la
  azotea a 369, con contrafuertes, ventanas goticas de tres luces, impostas y una torre redonda en cada esquina) y **la gran
  torre** (21 x 21 delante de su fachada del oeste, en cuatro cuerpos que se van estrechando, hasta 517: 220 sobre el cerro);
- **la muralla de fuera**, al pie del cerro, por el borde de la garganta (el foso con agua es el rio) y por el norte con **el
  foso seco** delante; sus torres, **la puerta del oeste** (la del Puente Mayor) y **la del sur** (la del puente de la ciudad);
- **el anejo del oeste**, en la otra orilla: su muralla con ocho torres, **la Gran Puerta** al oeste (la del camino de los
  molinos) con su puente sobre **el foso con agua**, que lo rodea, y la puerta del este;
- **el Puente Mayor** (del anejo al pie del cerro, a 256, tres arcos sobre pilas que salen del fondo de la garganta y otros
  tres mas abajo), **la escalinata** (a lo Leyndell: del Puente Mayor a la puerta de la muralla de dentro, con rellanos,
  estatuas y braseros) y **el Puente Cubierto** (de una torre del anejo a una de la muralla de dentro, a 306: una galeria con
  sus ventanas y su azotea almenada sobre arcos).

    python3 tools/estructuras/castillo.py [--vistas carpeta [--solo 1,2]] [--guardar]

Escribe `darkcraft/estructuras/puerto_castillo.bin` (sin tallas: la familia `talla_puerto` no cambia). El terreno, de
`castillo_terreno.npz` (de `ProbarTerreno puerto ... 10200 11300 -4700 -3700`, recortado).
"""
import math
import os
import sys
import time

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from obra import Obra  # noqa: E402
from puerto import Terreno  # noqa: E402
from torres import OPUESTO, hacia  # noqa: E402

TERRENO = os.path.join(AQUI, "castillo_terreno.npz")
X0, Z0, SX, SZ = 10384, -4372, 532, 412
Y0, SY = 168, 362
S = 297                      # la cima del cerro (lo de encima, 298, es lo primero que es aire)
P = "sillar_puerto"
L = "sillar_puerto_liso"
CENTRO = (10790.0, -4183.0)  # un sitio del cerro (para saber hacia donde es fuera)
ANEJO_C = (10520.0, -4215.0)

# la muralla de dentro: un poligono por el borde de lo alto (una torre en cada esquina)
DENTRO = [(10712, -4258), (10745, -4280), (10790, -4287), (10835, -4277), (10868, -4262), (10856, -4222),
          (10852, -4180), (10850, -4140), (10855, -4095), (10830, -4080), (10770, -4084), (10726, -4100),
          (10703, -4140), (10717, -4165), (10717, -4205), (10702, -4228)]
YA_DENTRO = 322              # el adarve de dentro (se anda a 322; las losas, a 321: los pisos de las torres casan con los
                             # del cuerpo, cada 8 desde 297)
# la muralla de fuera: de la torre del nordeste de la de dentro, por el norte (con el foso seco), el borde de la garganta y
# el sur, hasta la torre del sureste de la de dentro
FUERA = [(10868, -4262), (10893, -4316), (10845, -4336), (10760, -4338), (10680, -4336), (10619, -4330),
         (10619, -4290), (10625, -4255), (10633, -4225), (10646, -4185), (10657, -4155), (10668, -4125),
         (10679, -4095), (10699, -4062), (10722, -4036), (10745, -4015), (10770, -3998), (10790, -3989),
         (10816, -3980), (10845, -3971), (10858, -4010), (10858, -4060), (10855, -4095)]
ALTO_FUERA = 13
# el anejo del oeste
ANEJO = [(10446, -4342), (10565, -4342), (10566, -4300), (10571, -4262), (10579, -4225), (10592, -4185),
         (10606, -4150), (10619, -4112), (10626, -4088), (10446, -4088)]
ALTO_ANEJO = 13
GRAN_PUERTA_Z = -4217        # la Gran Puerta del anejo (al oeste: el camino de los molinos, entre los campos)
# el Puente Mayor y la escalinata
PM_Z = -4185                 # el eje del Puente Mayor (de oeste a este)
DECK = 256                   # donde se anda en el Puente Mayor (el tablero, a 255)
PM_X0, PM_X1 = 10597, 10645  # de la puerta del este del anejo a la del oeste de la muralla de fuera
# el Puente Cubierto
PC_Z = -4260
PC_Y = 306                   # donde se anda en la galeria (el suelo, a 305)
# el cuerpo principal y la gran torre
CUERPO = (10782, 10842, -4268, -4188)          # x0, x1, z0, z1
CLAUSTRO = (10797, 10827, -4253, -4203)
Y_AZOTEA = 369                                 # el suelo de la azotea del cuerpo
TORRE = (10766, 10786, -4238, -4218)           # la gran torre (21 x 21)
PUERTA_SUR_X = 10802                           # la puerta del sur de las dos murallas (la del puente de la ciudad)


def ruido(x, y, z):
    h = ((int(x) * 73856093) ^ (int(y) * 19349663) ^ (int(z) * 83492791)) & 0xFFFFFF
    return ((h * 2654435761) & 0xFFFFFF) / float(0xFFFFFF)


class Linea:
    """Un tramo de muralla a lo largo de una linea quebrada (cerrada o no): para cada columna de alrededor, lo lejos a lo
    largo (`s`), el desvio hacia fuera (`o`, + fuera: lejos de `dentro`) y el tramo; el adarve (`ya`: donde se anda) en
    cada s, fijo o siguiendo el terreno (lo mas alto de la seccion + `alto`) en escalones de 1."""

    def __init__(self, c, pts, dentro, cerrada=False, alto=13, ya_fijo=None, margen=20):
        self.c = c
        pts = [np.array(p, float) + 0.5 for p in pts]
        if cerrada:
            pts = pts + [pts[0]]
        self.cerrada = cerrada
        segs, s0 = [], 0.0
        for a, b in zip(pts[:-1], pts[1:]):
            d = b - a
            ln = float(np.hypot(*d))
            u = d / ln
            n = np.array([u[1], -u[0]])
            if np.dot((a + b) / 2 - np.array(dentro), n) < 0:
                n = -n
            segs.append((a, u, n, ln, s0))
            s0 += ln
        self.segs, self.largo = segs, s0
        xs, zs = [p[0] for p in pts], [p[1] for p in pts]
        self.x0, self.x1 = int(min(xs)) - margen, int(max(xs)) + margen
        self.z0, self.z1 = int(min(zs)) - margen, int(max(zs)) + margen
        gx, gz = np.meshgrid(np.arange(self.x0, self.x1 + 1) + 0.5, np.arange(self.z0, self.z1 + 1) + 0.5, indexing="ij")
        best = np.full(gx.shape, 1e9)
        Sg, O, K, T = np.zeros(gx.shape), np.zeros(gx.shape), np.zeros(gx.shape, int), np.zeros(gx.shape)
        for k, (a, u, n, ln, s0) in enumerate(segs):
            rx, rz = gx - a[0], gz - a[1]
            tt = np.clip(rx * u[0] + rz * u[1], 0, ln)
            qx, qz = a[0] + u[0] * tt, a[1] + u[1] * tt
            dist = np.hypot(gx - qx, gz - qz)
            o = (gx - qx) * n[0] + (gz - qz) * n[1]
            mejor = dist < best - 1e-9
            best = np.where(mejor, dist, best)
            Sg = np.where(mejor, s0 + tt, Sg)
            O = np.where(mejor, o, O)
            K = np.where(mejor, k, K)
            T = np.where(mejor, tt, T)
        self.dist, self.S, self.O, self.K, self.T = best, Sg, O, K, T
        ns = int(math.ceil(self.largo)) + 2
        if ya_fijo is not None:
            self.ya = np.full(ns, ya_fijo)
        else:
            g = np.full(ns, -1)
            for i in range(gx.shape[0]):
                for j in range(gx.shape[1]):
                    if -5.5 <= O[i, j] <= 1.0 and best[i, j] <= 5.6:
                        si = int(Sg[i, j])
                        g[si] = max(g[si], c.cima(self.x0 + i, self.z0 + j))
            for i in range(ns):
                if g[i] < 0:
                    g[i] = g[i - 1] if i else max(g)
            ya = np.array([max(g[max(0, i - 4):i + 5]) for i in range(ns)]) + alto
            for i in range(1, ns):
                ya[i] = max(ya[i], ya[i - 1] - 1)
            for i in range(ns - 2, -1, -1):
                ya[i] = max(ya[i], ya[i + 1] - 1)
            self.ya = ya

    def columnas(self, omin, omax):
        """(x, z, s, o, k) de las columnas de la seccion (sin abanicos en las puntas de una linea abierta)."""
        for i in range(self.S.shape[0]):
            for j in range(self.S.shape[1]):
                o = self.O[i, j]
                if omin < o <= omax and self.dist[i, j] <= max(abs(omin), abs(omax)) + 0.01:
                    k = self.K[i, j]
                    a, u, n, ln, s0 = self.segs[k]
                    t = self.T[i, j]
                    if not self.cerrada and ((t <= 0.01 and k == 0) or (t >= ln - 0.01 and k == len(self.segs) - 1)):
                        continue
                    yield self.x0 + i, self.z0 + j, self.S[i, j], o, k

    def y(self, s):
        return int(self.ya[int(min(max(s, 0), len(self.ya) - 1))])

    def fuera(self, k):
        n = self.segs[k][2]
        return hacia(n[0], n[1])

    def punto(self, s, o=0.0):
        """(x, z, fuera, a lo largo) en s y o."""
        for a, u, n, ln, s0 in self.segs:
            if s <= s0 + ln:
                p = a + u * (s - s0) + n * o
                return float(p[0]), float(p[1]), hacia(n[0], n[1]), hacia(u[0], u[1])
        a, u, n, ln, s0 = self.segs[-1]
        p = a + u * (s - s0) + n * o
        return float(p[0]), float(p[1]), hacia(n[0], n[1]), hacia(u[0], u[1])

    def s_de(self, p):
        best, sb = 1e9, 0.0
        for a, u, n, ln, s0 in self.segs:
            q = np.array(p, float) + 0.5 - a
            t = float(np.clip(np.dot(q, u), 0, ln))
            d = float(np.hypot(*(q - u * t)))
            if d < best:
                best, sb = d, s0 + t
        return sb

    def esquinas(self):
        """Lo lejos de cada esquina (las de en medio; en una cerrada, todas)."""
        out = [s0 for (_, _, _, _, s0) in self.segs]
        return out if self.cerrada else out[1:]


class Castillo:
    def __init__(self, t):
        self.t = t
        self.o = Obra("puerto_castillo", X0, Y0, Z0, SX, SY, SZ)
        self.rng = np.random.default_rng(1212)
        self.mod = {}          # (x, z) -> la cima nueva (los fosos, lo que se corta)
        self.huecos = []       # (x0, z0, x1, z1): donde las murallas no van (las puertas)
        self.torres = []       # (cx, cz, radio): para no poner contrafuertes ni estandartes encima
        self.sitios = {}
        import murallas as MU
        self.gradas = MU.leer_obra("puerto_gradas")

    # ------------------------------------------------------------------------------------------- ayudas
    def cima0(self, x, z):
        i, k = x - self.t.x0, z - self.t.z0
        if 0 <= i < self.t.y.shape[0] and 0 <= k < self.t.y.shape[1]:
            return int(self.t.y[i, k])
        return 250

    def cima(self, x, z):
        m = self.mod.get((x, z))
        return m if m is not None else self.cima0(x, z)

    def tipo(self, x, z):
        i, k = x - self.t.x0, z - self.t.z0
        if 0 <= i < self.t.p.shape[0] and 0 <= k < self.t.p.shape[1]:
            return int(self.t.p[i, k])
        return 0

    def agua(self, x, z):
        i, k = x - self.t.x0, z - self.t.z0
        if 0 <= i < self.t.y.shape[0] and 0 <= k < self.t.y.shape[1]:
            return int(self.t.agua[i, k])
        return -64

    def ajeno(self, x, y, z):
        (x0, y0, z0), v = self.gradas
        i, j, k = x - x0, y - y0, z - z0
        return 0 <= i < v.shape[0] and 0 <= j < v.shape[1] and 0 <= k < v.shape[2] and v[i, j, k] != 0

    def pon(self, x, y, z, b, **p):
        if self.ajeno(x, y, z):
            return
        if b == P and not p:
            b = self.tono(x, y, z)
        self.o.poner(x, y, z, b, **p)

    def ilusoria(self, x, y, z, b=P):
        """Una pared ilusoria (parte 12h4: los pasadizos secretos) de la piedra que `pon` pondria ahi (con su tono)."""
        if self.ajeno(x, y, z):
            return
        if b == P:
            b = self.tono(x, y, z)
        self.o.poner(x, y, z, "pared_ilusoria_" + b)

    def get(self, x, y, z):
        return self.o.que(x, y, z) if self.o.dentro(x, y, z) else "#nada"

    def vacio(self, x, y, z):
        return self.get(x, y, z) in ("#nada", "minecraft:air")

    def caja(self, x0, y0, z0, x1, y1, z1, b, **p):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                for y in range(min(y0, y1), max(y0, y1) + 1):
                    self.pon(x, y, z, b, **p)

    def aire(self, x0, y0, z0, x1, y1, z1):
        self.caja(x0, y0, z0, x1, y1, z1, "minecraft:air")

    def cimiento(self, x, z, hasta, b=P):
        for y in range(self.cima(x, z) + 1, hasta + 1):
            self.pon(x, y, z, b)

    def tono(self, x, y, z):
        """La piedra del castillo: el sillar claro de la ciudad, a manchas grandes con el sucio, el gris, el de Carcava y el
        musgoso (piedras repuestas y lo que ha ensuciado el tiempo: viejo y abandonado), con pocas piedras sueltas de otro tono
        (con muchas, de lejos parecia un tablero de ajedrez) y mas musgo abajo."""
        import gotica as G
        n = G._ruido3(x * 0.045 + 7.3, y * 0.06, z * 0.045)
        m = G._ruido3(x * 0.11 + 1.7, y * 0.13 + 4.1, z * 0.11)
        u = ruido(x, y, z)
        if n < 0.28:
            base = "sillar_puerto_musgoso" if m < 0.45 else "sillar_puerto"
        elif n < 0.62:
            base = "sillar_puerto"
        elif n < 0.8:
            base = "carcava" if m < 0.5 else "sillar_puerto"
        else:
            base = "sillar_gris" if m < 0.55 else "carcava_sucia"
        if u < 0.06:
            return ("carcava_sucia", "sillar_gris", "sillar_puerto_musgoso", "carcava")[int(u * 66) % 4]
        return base

    def en_hueco(self, x, z):
        return any(a <= x <= c and b <= z <= d for (a, b, c, d) in self.huecos)

    def cerca_torre(self, x, z, d):
        return any((x - tx) ** 2 + (z - tz) ** 2 < (d + r) ** 2 for (tx, tz, r) in self.torres)

    # ------------------------------------------------------------------------------------------- la muralla
    def muralla(self, m, grueso=5, foso=None):
        """El lienzo: el cuerpo (de `grueso`), el adarve de losas con el murete de dentro, por fuera la cornisa con el pretil y
        las almenas, saeteras con barrotes, el talud de tres escalones, contrafuertes cada 12 que acaban en talud,
        estandartes cada 30 y la hiedra que cuelga. `foso`: (o0, o1, fondo) la zanja de fuera (el foso seco)."""
        for x, z, s, o, k in m.columnas(-3.0, 7.0):
            if self.en_hueco(x, z):
                continue
            g = self.cima(x, z)
            ya = m.y(s)
            fuera = m.fuera(k)
            dentro = OPUESTO[fuera]
            a, u, n, ln, s0 = m.segs[k]
            recto = abs(u[0]) < 0.08 or abs(u[1]) < 0.08
            si = int(math.floor(s))
            if o <= 2.0:
                for y in range(g + 1, ya - 1):
                    self.pon(x, y, z, P)
                self.pon(x, ya - 1, z, "losas_puerto")
                if o <= -2.0:
                    self.pon(x, ya, z, f"{P}_muro")
                    self.pon(x, ya + 1, z, "minecraft:air")
                else:
                    sube = m.y(s + 1) > ya or m.y(s - 1) > ya
                    if sube:
                        ds = 1 if m.y(s + 1) > ya else -1
                        uu = u * ds
                        self.pon(x, ya, z, "losas_puerto_escalera", facing=hacia(uu[0], uu[1]), half="bottom",
                                 shape="straight")
                    else:
                        self.pon(x, ya, z, "minecraft:air")
                    for y in range(ya + 1, ya + 4):
                        self.pon(x, y, z, "minecraft:air")
                # las saeteras: en la cara de fuera (la fila de o 0), cada 7, dos de alto con barrotes
                if 1.0 < o <= 2.0 and si % 7 == 3 and recto and ya - g > 9 and not self.cerca_torre(x, z, 3):
                    for y in (ya - 6, ya - 5):
                        self.pon(x, y, z, "barrotes")
            elif o <= 3.0:
                # la cornisa que sale, el pretil y las almenas (dos de alto con su albardilla: merlon, hueco, merlon)
                for y in range(g + 1, ya - 1):
                    self.pon(x, y, z, P)
                self.pon(x, ya - 1, z, f"{L}_cornisa", facing=fuera)
                self.pon(x, ya, z, P)
                if si % 3 != 2:
                    self.pon(x, ya + 1, z, P)
                    self.pon(x, ya + 2, z, f"{L}_losa", type="bottom")
                else:
                    self.pon(x, ya + 1, z, "minecraft:air")
            else:
                # contrafuertes (cada 12, de 2, que salen 3 y acaban en talud) y el talud de abajo (tres escalones)
                cf = recto and si % 12 < 2 and not self.cerca_torre(x, z, 6.0) and o <= 6.0
                if cf:
                    tope = ya - 4 if o <= 4.0 else (ya - 7 if o <= 5.0 else ya - 10)
                    if tope > g + 1:
                        for y in range(g + 1, tope):
                            self.pon(x, y, z, P)
                        self.pon(x, tope, z, f"{P}_escalera", facing=dentro, half="bottom", shape="straight")
                    continue
                h = 6 if o <= 4.0 else (4 if o <= 5.0 else (2 if o <= 6.0 else 0))
                if not recto:
                    h = max(0, h - 2)
                if h > 0:
                    for y in range(g + 1, g + h):
                        self.pon(x, y, z, P)
                    self.pon(x, g + h, z, f"{P}_escalera", facing=dentro, half="bottom", shape="straight")
                # en la cara: estandartes y hiedra (la fila de junto a la muralla)
                if o <= 4.0 and recto and ya - g > 10:
                    if si % 30 == 15 and not self.cerca_torre(x, z, 7.0):
                        self.pon(x, ya - 4, z, "estandarte_puerto", facing=fuera)
                    elif ruido(x, 7, z) < 0.06 and si % 30 not in (14, 15, 16):
                        largo = int(3 + ruido(x, 8, z) * 9)
                        for y in range(ya - 2, max(g + h, ya - 2 - largo), -1):
                            if self.vacio(x, y, z):
                                self.pon(x, y, z, "hiedra", **{dentro: "true"})

    # ------------------------------------------------------------------------------------------- las torres
    def pisos_de(self, base, top, nivel):
        """Los suelos de una torre: cada 8 desde `nivel` (el suelo del adarve que la cruza), entre base y top."""
        out = []
        y = nivel
        while y > base + 4:
            out.append(y)
            y -= 8
        y = nivel + 8
        while y < top - 4:
            out.append(y)
            y += 8
        return sorted(out)

    def torre_redonda(self, cx, cz, R, top, base=None, nivel=None, pasos=(), banderas=2, matacanes=True, escala=True):
        """Una torre redonda: el zocalo en talud hasta el terreno, el cilindro (dos de grueso), una imposta de piedra labrada en
        cada suelo, saeteras y ventanas altas, los suelos de losas cada 8 (con su hueco y la escalera de mano), los pasos del
        adarve (`pasos`: (y, direccion a lo largo)), los matacanes (la cornisa que sale bajo el pretil), el pretil almenado
        de la azotea, estandartes y el asta con el gallardete."""
        fx, fz = cx + 0.5, cz + 0.5
        base = base if base is not None else min(self.cima(int(fx + dx), int(fz + dz)) for dx in (-R, 0, R) for dz in (-R, 0, R))
        nivel = nivel if nivel is not None else base + 8
        pisos = self.pisos_de(base, top, nivel)
        self.torres.append((cx, cz, R))
        Ri = int(math.ceil(R)) + 4
        for dx in range(-Ri, Ri + 1):
            for dz in range(-Ri, Ri + 1):
                x, z = cx + dx, cz + dz
                r = math.hypot(x + 0.5 - fx, z + 0.5 - fz)
                g = self.cima(x, z)
                ang = math.atan2(z + 0.5 - fz, x + 0.5 - fx)
                cara = hacia(math.cos(ang), math.sin(ang))
                if r < R + 0.5:
                    for y in range(g + 1, base + 1):
                        self.pon(x, y, z, P)
                    if r >= R - 1.5:
                        for y in range(base + 1, top):
                            self.pon(x, y, z, L if (y - nivel) % 8 == 0 or y == base + 1 else P)
                    else:
                        # (por dentro, nada por debajo del terreno: si la torre baja por la ladera, lo de dentro se llena)
                        if g <= base:
                            self.pon(x, base, z, "losas_puerto")
                        for y in range(base + 1, top):
                            if y <= g:
                                self.pon(x, y, z, P)
                            else:
                                self.pon(x, y, z, "losas_puerto" if y in pisos else "minecraft:air")
                    self.pon(x, top, z, "losas_puerto" if r < R - 0.5 else P)
                    for y in range(top + 1, top + 4):
                        if r < R - 0.5:
                            self.pon(x, y, z, "minecraft:air")
                elif r < R + 2.4:
                    # el zocalo en talud (que sale 2: escalones) y, arriba, los matacanes y el pretil que vuela 1
                    h = 4 if r < R + 1.5 else 2
                    if base - g < 1 and r >= R + 1.5:
                        h = 1
                    for y in range(g + 1, max(g + 1, base - 6 + h)):
                        self.pon(x, y, z, P)
                    if base - 6 + h > g:
                        self.pon(x, base - 6 + h, z, f"{P}_escalera", facing=OPUESTO[cara], half="bottom", shape="straight")
                    else:
                        for y in range(g + 1, g + h):
                            self.pon(x, y, z, P)
                        self.pon(x, g + h, z, f"{P}_escalera", facing=OPUESTO[cara], half="bottom", shape="straight")
                    if matacanes and r < R + 1.5:
                        self.pon(x, top - 1, z, f"{L}_cornisa", facing=cara)
                        self.pon(x, top, z, P)
                        if int((ang + math.pi) / (2 * math.pi) * max(10, int(R * 5))) % 2 == 0:
                            self.pon(x, top + 1, z, P)
                            self.pon(x, top + 2, z, f"{L}_losa", type="bottom")
                if not matacanes and R - 1.5 <= r < R + 0.5:
                    if int((ang + math.pi) / (2 * math.pi) * max(10, int(R * 5))) % 2 == 0:
                        self.pon(x, top + 1, z, P)
                        self.pon(x, top + 2, z, f"{L}_losa", type="bottom")
        # la escalera de mano por los huecos de los suelos y su hueco en cada suelo: pegada a la pared por dentro, al sureste
        # (lejos de las ventanas de los cuatro vientos y de los pasos del adarve); `escala` False: ninguna (las que llevan una
        # escalera de caracol); un numero: solo de esa altura a la azotea
        if escala is not False:
            ze = cz + int(R) // 2
            xe = cx
            while math.hypot(xe + 1.5 - fx, ze + 0.5 - fz) < R - 1.5:
                xe += 1
            gl = self.cima(xe, ze)
            desde = max(base, gl) + 1 if escala is True else escala + 1
            for y in range(desde, top + 1):
                self.pon(xe, y, ze, "escalera_mano_roble", facing="west")
        # los pasos del adarve: dos de ancho y tres de alto de lado a lado, con el suelo
        for (yp, d) in pasos:
            ux, uz = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[d]
            for t in range(0, Ri + 1):
                for w in (0, 1):
                    x = cx + ux * t + (0 if ux else w)
                    z = cz + uz * t + (w if ux else 0)
                    if math.hypot(x + 0.5 - fx, z + 0.5 - fz) < R + 0.5:
                        self.pon(x, yp - 1, z, "losas_puerto")
                        for y in range(yp, yp + 3):
                            self.pon(x, y, z, "minecraft:air")
        # ventanas: saeteras con barrotes abajo y ventanas altas arriba, a los cuatro vientos, un piso si y otro no
        for j, y in enumerate([p + 3 for p in pisos] + [base + 3]):
            if y + 1 >= top - 1:
                continue
            for (ux, uz) in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                if (j + (1 if ux else 0)) % 2:
                    continue
                cara = hacia(ux, uz)
                x = int(math.floor(fx + ux * (R - 0.5)))
                z = int(math.floor(fz + uz * (R - 0.5)))
                if any(abs(y - yp) < 4 and d == cara for (yp, d) in pasos):
                    continue
                if y > nivel + 4:
                    self.pon(x, y, z, "ventana_alta_abajo", facing=cara, encendida="false")
                    self.pon(x, y + 1, z, "ventana_alta_arriba", facing=cara, encendida="false")
                    self.pon(x - ux, y, z - uz, "minecraft:air")
                    self.pon(x - ux, y + 1, z - uz, "minecraft:air")
                else:
                    self.pon(x, y, z, "barrotes")
                    self.pon(x, y + 1, z, "barrotes")
        # estandartes en la cara de fuera, bajo los matacanes
        if banderas:
            dx, dz = fx - CENTRO[0], fz - CENTRO[1]
            ang = math.atan2(dz, dx)
            for k in range(banderas):
                a = ang + (k - (banderas - 1) / 2) * 0.9
                bx = int(math.floor(fx + math.cos(a) * (R + 0.5)))
                bz = int(math.floor(fz + math.sin(a) * (R + 0.5)))
                if self.vacio(bx, top - 4, bz):
                    self.pon(bx, top - 4, bz, "estandarte_puerto", facing=hacia(math.cos(a), math.sin(a)))
        # el asta con el gallardete
        for y in range(top + 1, top + 4):
            self.pon(cx, y, cz, "madera_negra_valla")
        self.pon(cx, top + 4, cz, "gallardete", facing="north")
        return pisos

    def torre_cuadrada(self, xa, za, W, top, base=None, nivel=None, pasos=(), banderas=True, garitas=True):
        """Una torre cuadrada de lado W: el zocalo en talud, los muros (dos de grueso) con pilastras en las esquinas, una
        imposta de piedra labrada en cada suelo, ventanas, los suelos cada 8, los matacanes y el pretil almenado de la azotea,
        las garitas redondas voladas en las esquinas, los estandartes y el asta."""
        xb, zb = xa + W - 1, za + W - 1
        cx, cz = xa + W // 2, za + W // 2
        base = base if base is not None else min(self.cima(x, z) for x in (xa, cx, xb) for z in (za, cz, zb))
        nivel = nivel if nivel is not None else base + 8
        pisos = self.pisos_de(base, top, nivel)
        self.torres.append((cx, cz, W / 2.0 + 0.7))
        for x in range(xa - 3, xb + 4):
            for z in range(za - 3, zb + 4):
                g = self.cima(x, z)
                dentro_t = xa <= x <= xb and za <= z <= zb
                if dentro_t:
                    for y in range(g + 1, base + 1):
                        self.pon(x, y, z, P)
                    muro = x in (xa, xa + 1, xb - 1, xb) or z in (za, za + 1, zb - 1, zb)
                    esquina = (x in (xa, xb) and z in (za, zb))
                    if not muro and g <= base:
                        self.pon(x, base, z, "losas_puerto")
                    for y in range(base + 1, top):
                        if muro or y <= g:
                            self.pon(x, y, z, L if muro and ((y - nivel) % 8 == 0 or esquina or y == base + 1) else P)
                        else:
                            self.pon(x, y, z, "losas_puerto" if y in pisos else "minecraft:air")
                    self.pon(x, top, z, "losas_puerto" if not (x in (xa, xb) or z in (za, zb)) else P)
                    if not (x in (xa, xb) or z in (za, zb)):
                        for y in range(top + 1, top + 4):
                            self.pon(x, y, z, "minecraft:air")
                    continue
                # fuera: el zocalo en talud y, arriba, los matacanes con el pretil que vuela 1
                ex = 0 if xa <= x <= xb else (xa - x if x < xa else x - xb)
                ez = 0 if za <= z <= zb else (za - z if z < za else z - zb)
                e = max(ex, ez)
                cara = hacia((1 if x > xb else (-1 if x < xa else 0)), (1 if z > zb else (-1 if z < za else 0))) \
                    if (ex == 0 or ez == 0) else None
                if e <= 2 and cara:
                    h = 5 if e == 1 else 3
                    for y in range(g + 1, max(g + 1, base - 5 + h)):
                        self.pon(x, y, z, P)
                    yy = max(g + 1, base - 5 + h)
                    self.pon(x, yy, z, f"{P}_escalera", facing=OPUESTO[cara], half="bottom", shape="straight")
                if e == 1 and cara:
                    self.pon(x, top - 1, z, f"{L}_cornisa", facing=cara)
                    self.pon(x, top, z, P)
                    t = x if ez else z
                    if t % 2 == 0:
                        self.pon(x, top + 1, z, P)
                        self.pon(x, top + 2, z, f"{L}_losa", type="bottom")
        # las garitas: torrecillas redondas voladas en las cuatro esquinas, con su pretil
        if garitas:
            for (gx, gz) in ((xa, za), (xb, za), (xa, zb), (xb, zb)):
                for dx in range(-2, 3):
                    for dz in range(-2, 3):
                        r = math.hypot(dx, dz)
                        if r > 2.3:
                            continue
                        x, z = gx + dx, gz + dz
                        ang = math.atan2(dz, dx)
                        cara = hacia(math.cos(ang), math.sin(ang))
                        self.pon(x, top - 2, z, f"{L}_cornisa", facing=cara) if r > 1.2 else self.pon(x, top - 2, z, L)
                        self.pon(x, top - 1, z, P if r > 1.2 else L)
                        self.pon(x, top, z, P if r > 1.2 else "losas_puerto")
                        for y in range(top + 1, top + 4):
                            self.pon(x, y, z, (P if r > 1.2 else "minecraft:air"))
                        if r > 1.2:
                            self.pon(x, top + 4, z, f"{L}_losa", type="bottom")
                        if r <= 1.2:
                            self.pon(x, top + 1, z, "minecraft:air")
                # la mirilla de la garita y el paso desde la azotea
                ix, iz = (1 if gx == xa else -1), (1 if gz == za else -1)
                self.pon(gx - ix * 2, top + 2, gz, "barrotes")
                self.pon(gx, top + 2, gz - iz * 2, "barrotes")
                for y in (top + 1, top + 2):
                    self.pon(gx + ix, y, gz + iz, "minecraft:air")
                    self.pon(gx + ix, y, gz, "minecraft:air")
                    self.pon(gx, y, gz + iz, "minecraft:air")
        # la escalera de mano por los huecos de los suelos
        xe, ze = xb - 2, cz
        for y in range(max(base, self.cima(xe, ze)) + 1, top + 1):
            self.pon(xe, y, ze, "escalera_mano_roble", facing="west")
        # los pasos del adarve
        for (yp, d) in pasos:
            ux, uz = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[d]
            for t in range(0, W // 2 + 2):
                for w in (0, 1):
                    x = cx + ux * t + (0 if ux else w)
                    z = cz + uz * t + (w if ux else 0)
                    self.pon(x, yp - 1, z, "losas_puerto")
                    for y in range(yp, yp + 3):
                        self.pon(x, y, z, "minecraft:air")
        # ventanas en las cuatro caras: una o dos por piso (altas arriba, saeteras abajo)
        for j, y in enumerate([p + 3 for p in pisos] + [base + 3]):
            if y + 1 >= top - 1:
                continue
            for cara in ("north", "south", "east", "west"):
                cols = [cx - 2, cx + 2] if W >= 11 else [cx]
                for c in cols:
                    if cara in ("north", "south"):
                        x, z = c, (za if cara == "north" else zb)
                        xi, zi = x, z + (1 if cara == "north" else -1)
                    else:
                        x, z = (xa if cara == "west" else xb), c
                        xi, zi = x + (1 if cara == "west" else -1), z
                    if any(abs(y - yp) < 4 and d == cara for (yp, d) in pasos):
                        continue
                    if (x, z) == (xe, ze) or (xi, zi) == (xe, ze):
                        continue
                    if y > nivel + 4:
                        self.pon(x, y, z, "ventana_alta_abajo", facing=cara, encendida="false")
                        self.pon(x, y + 1, z, "ventana_alta_arriba", facing=cara, encendida="false")
                    else:
                        self.pon(x, y, z, "barrotes")
                        self.pon(x, y + 1, z, "barrotes")
                    self.pon(xi, y, zi, "minecraft:air")
                    self.pon(xi, y + 1, zi, "minecraft:air")
        # estandartes en las caras de fuera y el asta
        if banderas:
            for cara in ("north", "south", "east", "west"):
                if cara in ("north", "south"):
                    x, z = cx, (za - 1 if cara == "north" else zb + 1)
                    vx, vz = 0, (-1 if cara == "north" else 1)
                else:
                    x, z = (xa - 1 if cara == "west" else xb + 1), cz
                    vx, vz = (-1 if cara == "west" else 1), 0
                if (x + 0.5 - CENTRO[0]) * vx + (z + 0.5 - CENTRO[1]) * vz > 0 and self.vacio(x, top - 4, z):
                    self.pon(x, top - 4, z, "estandarte_puerto", facing=cara)
        for y in range(top + 1, top + 4):
            self.pon(cx, y, cz, "madera_negra_valla")
        self.pon(cx, top + 4, cz, "gallardete", facing="north")
        return pisos

    # ------------------------------------------------------------------------------------------- las puertas
    def puerta(self, cx, cz, fuera, piso, top, ancho=7, alto=10, prof=13, W=15, torres=5):
        """Una puerta de muralla: el cuerpo (W a lo largo de la muralla y `prof` a lo largo del paso, del terreno a `top`),
        el paso de `ancho` x `alto` (el suelo, el bloque `piso`) con su arco apuntado de escalones y las caras de piedra
        labrada, las hojas abiertas contra las caras, el rastrillo levantado, el escudo y los estandartes por fuera, los
        faroles por dentro, saeteras, los matacanes y el pretil almenado de la azotea; y `torres` (el radio) dos torres
        redondas a los lados por fuera."""
        fx, fz = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[fuera]
        lx, lz = -fz, fx
        hw, hb, ha = W // 2, prof // 2, ancho // 2
        dentro = OPUESTO[fuera]
        izq, der = hacia(-lx, -lz), hacia(lx, lz)

        def w(a, b):
            return cx + lx * a + fx * b, cz + lz * a + fz * b

        xs = [w(a, b)[0] for a in (-hw, hw) for b in (-hb, hb)]
        zs = [w(a, b)[1] for a in (-hw, hw) for b in (-hb, hb)]
        self.huecos.append((min(xs), min(zs), max(xs), max(zs)))

        def abierto(a, y):
            """Si (a, y) cae en el hueco del paso (el arco apuntado: las tres filas de arriba se estrechan)."""
            k = y - piso
            if k < 1 or abs(a) > ha:
                return False
            if k <= alto - 3:
                return True
            return abs(a) <= ha - (k - (alto - 3))

        for a in range(-hw, hw + 1):
            for b in range(-hb, hb + 1):
                x, z = w(a, b)
                g = self.cima(x, z)
                for y in range(g + 1, piso + 1):
                    self.pon(x, y, z, P)
                self.pon(x, piso, z, "losas_puerto" if abs(a) <= ha else P)
                for y in range(piso + 1, top):
                    if abierto(a, y):
                        self.pon(x, y, z, "minecraft:air")
                    elif abierto(a + 1, y) or abierto(a - 1, y):
                        # el borde del hueco: en las filas del arco, el escalon del reves; en las de abajo, labrada
                        k = y - piso
                        if k > alto - 3:
                            lado = izq if a < 0 else der
                            self.pon(x, y, z, f"{L}_escalera", facing=lado, half="top", shape="straight")
                        else:
                            self.pon(x, y, z, L)
                    elif abierto(a, y - 1):
                        self.pon(x, y, z, L)
                    else:
                        self.pon(x, y, z, L if (b in (-hb, hb) and (abs(a) == hw or y == top - 1)) else P)
                self.pon(x, top, z, "losas_puerto" if abs(a) < hw and abs(b) < hb else P)
                for y in range(top + 1, top + 4):
                    if abs(a) < hw and abs(b) < hb:
                        self.pon(x, y, z, "minecraft:air")
        # el pretil volado de la azotea con sus matacanes
        for a in range(-hw - 1, hw + 2):
            for b in range(-hb - 1, hb + 2):
                if abs(a) <= hw and abs(b) <= hb:
                    continue
                x, z = w(a, b)
                cara = hacia(lx * (a if abs(a) > hw else 0) + fx * (b if abs(b) > hb else 0),
                             lz * (a if abs(a) > hw else 0) + fz * (b if abs(b) > hb else 0))
                self.pon(x, top - 1, z, f"{L}_cornisa", facing=cara)
                self.pon(x, top, z, P)
                if (a + b) % 2 == 0:
                    self.pon(x, top + 1, z, P)
                    self.pon(x, top + 2, z, f"{L}_losa", type="bottom")
        # el rastrillo levantado (asoma por arriba del hueco, junto a la cara de fuera) y las hojas abiertas (por dentro)
        for a in range(-ha, ha + 1):
            x, z = w(a, hb - 2)
            for y in range(piso + alto - 1, piso + alto + 2):
                if abierto(a, y):
                    self.pon(x, y, z, "reja_forjada")
        for lado in (-1, 1):
            for b in range(-hb + 1, -hb + 4):
                x, z = w(lado * ha, b)
                for y in range(piso + 1, piso + alto - 3):
                    if (y - piso) % 4 == 2:
                        self.pon(x, y, z, "viga_negra", axis="x" if fx else "z")
                    else:
                        self.pon(x, y, z, "madera_negra")
        # por fuera: el escudo encima del arco, dos estandartes y saeteras; por dentro: faroles
        x, z = w(0, hb + 1)
        self.pon(x, piso + alto + 3, z, "escudo_pared", facing=fuera)
        for lado in (-1, 1):
            x, z = w(lado * (ha + 3), hb + 1)
            self.pon(x, piso + alto + 1, z, "estandarte_puerto", facing=fuera)
            x, z = w(lado * (ha + 3), hb)
            for y in (piso + alto + 6, piso + alto + 7):
                if y < top - 2:
                    self.pon(x, y, z, "barrotes")
            x, z = w(lado * (ha + 2), -hb - 1)
            self.pon(x, piso + 4, z, "farol_pared", facing=dentro)
        # las torres de los lados
        if torres:
            for lado in (-1, 1):
                tx, tz = w(lado * (hw + torres - 1), hb - torres + 2)
                self.torre_redonda(tx, tz, torres, top + 6, base=None, nivel=piso + 8, banderas=1)
        return w

    # ------------------------------------------------------------------------------------------- la escalinata
    def escalinata(self, x0, z0, d, ancho, y0, y1, tramo=7, rellano=3, abajo=2, arriba=3, estatuas=True):
        """Una escalinata recta a lo Leyndell: de (x0, z0) —la primera celda, en medio— hacia `d`, de `ancho`, de y0 (donde se
        anda) a y1; tramos de `tramo` peldanos y rellanos de `rellano`, el relleno de piedra hasta el terreno y lo de encima
        cortado; a los lados el murete con su pretil (o el muro de contencion donde corta la ladera); en cada rellano dos
        estatuas de cara a la escalera y braseros en los pretiles."""
        ux, uz = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[d]
        lx, lz = -uz, ux
        celdas, t, y = [], 0, y0
        for _ in range(abajo):
            celdas.append((t, y, "r", 0)); t += 1
        nr = 0
        while y < y1:
            for _ in range(min(tramo, y1 - y)):
                y += 1
                celdas.append((t, y, "s", 0)); t += 1
            if y < y1:
                nr += 1
                for j in range(rellano):
                    celdas.append((t, y, "r", nr if j == rellano // 2 else -1)); t += 1
        for _ in range(arriba):
            celdas.append((t, y1, "r", 0)); t += 1
        hw = ancho // 2
        for (t, y, kind, marca) in celdas:
            for l in range(-hw - 1, hw + 2):
                x, z = x0 + ux * t + lx * l, z0 + uz * t + lz * l
                g = self.cima(x, z)
                if abs(l) <= hw:
                    for yy in range(g + 1, y - 1):
                        self.pon(x, yy, z, P)
                    if kind == "s":
                        self.pon(x, y - 1, z, "losas_puerto_escalera", facing=d, half="bottom", shape="straight")
                    else:
                        self.pon(x, y - 1, z, "losas_puerto")
                    for yy in range(y, max(y + 4, g + 1) + 1):
                        self.pon(x, yy, z, "minecraft:air")
                    if marca > 0 and estatuas and abs(l) == hw:
                        self.pon(x, y, z, "estatua_caballero", facing=hacia(-lx * l, -lz * l))
                else:
                    tope = max(g, y - 1)
                    for yy in range(min(g + 1, y - 1), tope + 1):
                        self.pon(x, yy, z, P)
                    if kind == "s":
                        self.pon(x, tope + 1, z, f"{L}_muro")
                    else:
                        self.pon(x, tope + 1, z, L)
                        if marca == -1 and t % 2 == 0:
                            self.pon(x, tope + 2, z, "brasero")
                    for yy in range(tope + 2 + (1 if marca == -1 and t % 2 == 0 and kind == "r" else 0), tope + 4):
                        if self.get(x, yy, z) == "#nada":
                            self.pon(x, yy, z, "minecraft:air")
        return t

    # ------------------------------------------------------------------------------------------- los arcos
    @staticmethod
    def arco(x, a, b, clave, k=0.9):
        """La y del intrados de un arco apuntado de a a b (celdas abiertas) con la clave a `clave`: lo que esta por debajo
        es hueco (por debajo de los arranques, todo)."""
        w = b - a + 1
        hw = w / 2.0
        c = (a + b + 1) / 2.0
        R = k * w
        ys = clave - math.sqrt(max(0.0, R * R - (R - hw) ** 2))
        dx = abs(x + 0.5 - c)
        dist = (R - hw) + dx
        if dist >= R:
            return ys
        return ys + math.sqrt(R * R - dist * dist)

    def puente_mayor(self):
        """El Puente Mayor: de la puerta del este del anejo a la del oeste de la muralla de fuera, a DECK, de 13 entre
        pretiles: tres arcos apuntados (la clave a 251) sobre dos pilas que salen del fondo de la garganta con sus
        tajamares, otros tres arcos mas abajo que las atan, la rosca de piedra labrada, la cornisa, el pretil con braseros y
        estandartes en las caras."""
        z0 = PM_Z
        vanos = ((10600, 10607), (10612, 10628), (10633, 10639))
        bajos = ((10600, 10607), (10612, 10628), (10633, 10639))
        for x in range(PM_X0, PM_X1 + 1):
            vano = next((v for v in vanos if v[0] <= x <= v[1]), None)
            for dz in range(-7, 8):
                z = z0 + dz
                g = self.cima(x, z)
                if vano:
                    yi = int(math.ceil(self.arco(x, vano[0], vano[1], 251.0)))
                else:
                    yi = g + 1
                for y in range(max(yi, g + 1), DECK - 1):
                    cara = abs(dz) == 7
                    self.pon(x, y, z, L if (cara and vano and y <= yi + 1) else P)
                if abs(dz) <= 6:
                    self.pon(x, DECK - 1, z, "losas_puerto")
                    for y in range(DECK, DECK + 4):
                        self.pon(x, y, z, "minecraft:air")
                else:
                    self.pon(x, DECK - 1, z, P)
                    brasero = (x - PM_X0) % 8 == 4
                    self.pon(x, DECK, z, P)
                    if brasero:
                        self.pon(x, DECK + 1, z, L)
                        self.pon(x, DECK + 2, z, "brasero")
                    else:
                        self.pon(x, DECK + 1, z, f"{L}_losa", type="bottom")
                # el arco de abajo (las ata entre si y con las paredes de la garganta)
                vb = next((v for v in bajos if v[0] <= x <= v[1]), None)
                if vb and abs(dz) <= 5:
                    yb = int(math.ceil(self.arco(x, vb[0], vb[1], 214.0)))
                    for y in range(max(yb, g + 1), yb + 4):
                        self.pon(x, y, z, L if y == yb else P)
            for lado in (-1, 1):
                z = z0 + lado * 8
                self.pon(x, DECK - 2, z, f"{L}_cornisa", facing="north" if lado < 0 else "south")
                if (x - PM_X0) % 12 == 6:
                    self.pon(x, DECK - 5, z, "estandarte_puerto", facing="north" if lado < 0 else "south")
        # los tajamares de las pilas (aguas arriba y abajo), con su sombrerete
        for (xa, xb) in ((10608, 10611), (10629, 10632)):
            for lado in (-1, 1):
                for k in (8, 9, 10):
                    for x in range(xa + (k - 8), xb - (k - 8) + 1):
                        z = z0 + lado * k
                        g = self.cima(x, z)
                        for y in range(g + 1, 196):
                            self.pon(x, y, z, P)
                        self.pon(x, 196, z, f"{P}_escalera", facing="south" if lado < 0 else "north", half="bottom",
                                 shape="straight")
        self.sitios["puente_mayor"] = ((PM_X0 + PM_X1) // 2, DECK, PM_Z)

    def puente_cubierto(self):
        """El Puente Cubierto: de la torre del anejo a la de la esquina del noroeste de la muralla de dentro, a PC_Y: una
        galeria de 5 por dentro con sus ventanas altas, la azotea almenada con sus matacanes y estandartes, sobre cuatro arcos
        apuntados y tres pilas (la de la garganta, desde el agua, atada a las paredes con otro arco)."""
        z0, fl = PC_Z, PC_Y - 1
        xa, xb = 10579, 10705
        pilas = ((10596, 10599), (10638, 10641), (10668, 10671))
        vanos = ((10579, 10595), (10600, 10637), (10642, 10667), (10672, 10705))
        for x in range(xa, xb + 1):
            vano = next((v for v in vanos if v[0] <= x <= v[1]), None)
            for dz in range(-4, 5):
                z = z0 + dz
                g = self.cima(x, z)
                if abs(dz) <= 3:
                    if vano:
                        yi = int(math.ceil(self.arco(x, vano[0], vano[1], fl - 4.0, k=0.85)))
                    else:
                        yi = g + 1
                    for y in range(max(yi, g + 1), fl):
                        self.pon(x, y, z, L if (abs(dz) == 3 and vano and y <= yi + 1) else P)
                    self.pon(x, fl, z, "losas_puerto" if abs(dz) <= 2 else P)
                    for y in range(fl + 1, fl + 7):
                        if abs(dz) <= 2:
                            self.pon(x, y, z, "minecraft:air")
                        else:
                            self.pon(x, y, z, L if y == fl + 1 or y == fl + 6 else P)
                    self.pon(x, fl + 7, z, "losas_puerto" if abs(dz) <= 2 else P)
                    if abs(dz) <= 2:
                        for y in range(fl + 8, fl + 11):
                            self.pon(x, y, z, "minecraft:air")
                else:
                    # el pretil volado de la azotea, con sus matacanes y almenas
                    cara = "north" if dz < 0 else "south"
                    self.pon(x, fl + 6, z, f"{L}_cornisa", facing=cara)
                    self.pon(x, fl + 7, z, P)
                    if x % 3 != 2:
                        self.pon(x, fl + 8, z, P)
                        self.pon(x, fl + 9, z, f"{L}_losa", type="bottom")
                    else:
                        self.pon(x, fl + 8, z, "minecraft:air")
                    # bajo la galeria, la cornisa de la imposta
                    self.pon(x, fl, z, f"{L}_cornisa", facing=cara)
            # las ventanas, cada 4, a los dos lados (y un estandarte entre cada dos)
            if (x - xa) % 4 == 2 and xa + 2 <= x <= xb - 2:
                for lado, cara in ((-3, "north"), (3, "south")):
                    self.pon(x, fl + 2, z0 + lado, "ventana_alta_abajo", facing=cara, encendida="false")
                    self.pon(x, fl + 3, z0 + lado, "ventana_alta_arriba", facing=cara, encendida="false")
            elif (x - xa) % 16 == 8:
                for lado, cara in ((-4, "north"), (4, "south")):
                    self.pon(x, fl + 4, z0 + lado, "estandarte_puerto", facing=cara)
        # las pilas, mas anchas abajo, y el arco que ata la de la garganta a sus paredes
        for (pa, pb) in pilas:
            for x in range(pa - 1, pb + 2):
                for dz in range(-5, 6):
                    z = z0 + dz
                    g = self.cima(x, z)
                    if pa <= x <= pb and abs(dz) <= 3:
                        continue
                    alto = 270 if (abs(dz) <= 4 and pa - 1 <= x <= pb + 1) else 0
                    if abs(dz) == 5 or x in (pa - 1, pb + 1):
                        alto = min(alto, 262) if alto else 0
                    for y in range(g + 1, alto):
                        self.pon(x, y, z, P)
                    if alto > g + 1:
                        f = hacia(x - (pa + pb) / 2.0 if x in (pa - 1, pb + 1) else 0, dz if abs(dz) >= 4 else 0)
                        self.pon(x, alto, z, f"{P}_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
        for (va, vb) in ((10579, 10595), (10600, 10619)):
            for x in range(va, vb + 1):
                for dz in range(-3, 4):
                    z = z0 + dz
                    g = self.cima(x, z)
                    yb = int(math.ceil(self.arco(x, va, vb, 232.0)))
                    for y in range(max(yb, g + 1), yb + 4):
                        self.pon(x, y, z, L if y == yb else P)
        # las puertas de las torres de los dos extremos: la del anejo, abierta; la de la muralla de dentro, la puerta del atajo
        # (parte 12h4: solo se abre desde la torre; quien cruza el puente desde el anejo se la encuentra cerrada)
        for x in (10576, 10577, 10578, 10706, 10707):
            for dz in (-1, 0, 1):
                self.pon(x, fl, z0 + dz, "losas_puerto")
                for y in range(fl + 1, fl + 4):
                    self.pon(x, y, z0 + dz, "minecraft:air" if x < 10700 or (dz == 0 and y < fl + 3) else P)
        for (y, h) in ((fl + 1, "lower"), (fl + 2, "upper")):
            self.pon(10707, y, z0, "puerta_atajo_negra", facing="west", half=h, hinge="left", open="false")
        self.sitios["puente_cubierto"] = (10620, PC_Y, PC_Z)

    # ------------------------------------------------------------------------------------------- los fosos
    def fosos(self):
        """El foso seco al norte de la muralla de fuera (10 de ancho y 8 de hondo, con la escarpa y la contraescarpa de
        piedra) y el foso con agua alrededor del anejo (al oeste, al norte y al sur: lo del este es la garganta)."""
        from scipy import ndimage
        # lo lejos de la garganta (lo que esta por debajo de 240)
        w, h = self.t.y.shape
        garg = self.t.y < 240
        lejos_g = ndimage.distance_transform_edt(~garg)

        def lejos(x, z):
            i, k = x - self.t.x0, z - self.t.z0
            return float(lejos_g[i, k]) if 0 <= i < w and 0 <= k < h else 99.0

        def hacer(m, segs, o0, o1, hondo, agua):
            celdas = {}
            for x, z, s, o, k in m.columnas(o0, o1):
                if k in segs and lejos(x, z) >= 9:
                    celdas[(x, z)] = self.cima0(x, z)
            if not celdas:
                return
            fondo = min(celdas.values()) - hondo
            nivel = fondo + hondo - 2 if agua else None
            borde = set()
            for (x, z) in celdas:
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        q = (x + dx, z + dz)
                        if q not in celdas:
                            borde.add(q)
            for (x, z), g in celdas.items():
                self.pon(x, fondo, z, "grava" if agua else ("tierra" if ruido(x, 1, z) < 0.7 else "grava"))
                for y in range(fondo + 1, g + 1):
                    if agua and y <= nivel:
                        self.pon(x, y, z, "minecraft:water")
                    else:
                        self.pon(x, y, z, "minecraft:air")
                self.mod[(x, z)] = fondo
            for (x, z) in borde:
                g = self.cima0(x, z)
                for y in range(fondo - 1, g + 1):
                    self.pon(x, y, z, P)
                if agua:
                    for y in range(g + 1, nivel + 2):
                        self.pon(x, y, z, P)
            return fondo, nivel

        mf = Linea(self, FUERA, CENTRO, alto=ALTO_FUERA)
        self.foso_seco = hacer(mf, {1, 2, 3, 4}, 6.0, 16.0, 8, False)
        ma = Linea(self, ANEJO, ANEJO_C, cerrada=True, alto=ALTO_ANEJO)
        self.foso_agua = hacer(ma, {0, 8, 9}, 6.0, 15.0, 5, True)

    # ------------------------------------------------------------------------------------------- lo de arriba
    def garita(self, gx, gz, top, ix, iz):
        """Una garita redonda volada en una esquina (gx, gz) de una azotea a `top` (hacia dentro: ix, iz)."""
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                r = math.hypot(dx, dz)
                if r > 2.3:
                    continue
                x, z = gx + dx, gz + dz
                ang = math.atan2(dz, dx)
                cara = hacia(math.cos(ang), math.sin(ang))
                if r > 1.2:
                    self.pon(x, top - 2, z, f"{L}_cornisa", facing=cara)
                    for y in range(top - 1, top + 4):
                        self.pon(x, y, z, P)
                    self.pon(x, top + 4, z, f"{L}_losa", type="bottom")
                else:
                    self.pon(x, top - 2, z, L)
                    self.pon(x, top - 1, z, L)
                    self.pon(x, top, z, "losas_puerto")
                    for y in range(top + 1, top + 4):
                        self.pon(x, y, z, "minecraft:air")
        self.pon(gx - ix * 2, top + 2, gz, "barrotes")
        self.pon(gx, top + 2, gz - iz * 2, "barrotes")
        for y in (top + 1, top + 2):
            for (dx, dz) in ((ix, iz), (ix, 0), (0, iz)):
                self.pon(gx + dx, y, gz + dz, "minecraft:air")

    def azotea(self, xa, xb, za, zb, top, saltar=lambda x, z: False):
        """El pretil volado de una azotea rectangular (xa..xb, za..zb: lo de dentro del muro) a `top`: los matacanes (la
        cornisa) debajo, el pretil y las almenas encima."""
        for x in range(xa - 1, xb + 2):
            for z in range(za - 1, zb + 2):
                if xa <= x <= xb and za <= z <= zb:
                    continue
                if saltar(x, z):
                    continue
                vx = -1 if x < xa else (1 if x > xb else 0)
                vz = -1 if z < za else (1 if z > zb else 0)
                cara = hacia(vx, vz) if (vx == 0 or vz == 0) else hacia(vx, 0)
                self.pon(x, top - 1, z, f"{L}_cornisa", facing=cara)
                self.pon(x, top, z, P)
                if (x + z) % 2 == 0:
                    self.pon(x, top + 1, z, P)
                    self.pon(x, top + 2, z, f"{L}_losa", type="bottom")

    def ventanas(self, cara, fila, desde, hasta, pisos, centros, alto=4, grueso=3, triple=True):
        """Ventanas goticas en una cara (cara: hacia donde mira; fila: la x o la z de la cara de fuera; desde..hasta: a lo
        largo) en cada piso (el bloque del suelo): de tres luces (dos lancetas con su arco y el parteluz) o de una, con el
        derrame por dentro."""
        ux, uz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[cara]
        for f in pisos:
            for c in centros:
                cols = (c - 1, c, c + 1) if triple else (c,)
                for a in cols:
                    if not desde <= a <= hasta:
                        continue
                    for y in range(f + 2, f + 3 + alto):
                        if ux:
                            x0_, z_ = fila, a
                            pos = lambda d: (x0_ - ux * d, z_)
                        else:
                            x_, z0_ = a, fila
                            pos = lambda d: (x_, z0_ - uz * d)
                        x, z = pos(0)
                        luz = (a != c) or not triple
                        if y == f + 2 + alto:
                            self.pon(x, y, z, f"{L}_arco" if luz else L, **({"facing": cara} if luz else {}))
                        else:
                            self.pon(x, y, z, "vidrio_emplomado_panel" if luz else L)
                        for d in range(1, grueso):
                            xx, zz = pos(d)
                            self.pon(xx, y, zz, "minecraft:air")
                    x, z = (fila, a) if ux else (a, fila)
                    self.pon(x, f + 1, z, L)

    def cuerpo(self):
        """El cuerpo principal: nueve pisos de 8 (del suelo, a S, a la azotea, a Y_AZOTEA) alrededor del claustro, los muros
        de fuera y los del claustro de tres de grueso, una imposta de piedra labrada en cada suelo, contrafuertes cada 8 con
        su remate, las ventanas de tres luces entre ellos, los matacanes y el pretil almenado de la azotea, estandartes y una
        torre redonda en cada esquina."""
        x0, x1, z0, z1 = CUERPO
        c0, c1, d0, d1 = CLAUSTRO
        t0, t1, u0, u1 = TORRE
        pisos = [S + 8 * k for k in range(1, 9)]
        Ya = Y_AZOTEA
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if c0 <= x <= c1 and d0 <= z <= d1:
                    continue
                if t0 <= x <= t1 and u0 <= z <= u1:
                    continue
                ext = x <= x0 + 2 or x >= x1 - 2 or z <= z0 + 2 or z >= z1 - 2
                inn = c0 - 3 <= x <= c1 + 3 and d0 - 3 <= z <= d1 + 3
                g = self.cima(x, z)
                for y in range(g + 1, S):
                    self.pon(x, y, z, P)
                self.pon(x, S, z, "losas_puerto")
                esquina = (x in (x0, x1) and z in (z0, z1))
                for y in range(S + 1, Ya):
                    if ext or inn:
                        self.pon(x, y, z, L if (y in pisos or esquina) else P)
                    else:
                        self.pon(x, y, z, "losas_puerto" if y in pisos else "minecraft:air")
                self.pon(x, Ya, z, "losas_puerto")
                for y in range(Ya + 1, Ya + 4):
                    self.pon(x, y, z, "minecraft:air")
        # el claustro: hierba con sus caminos en cruz y el pozo en medio (el jardin, en la parte 12h3)
        for x in range(c0, c1 + 1):
            for z in range(d0, d1 + 1):
                cxm, czm = (c0 + c1) // 2, (d0 + d1) // 2
                if abs(x - cxm) <= 1 or abs(z - czm) <= 1 or x in (c0, c1) or z in (d0, d1):
                    self.pon(x, S, z, "losas_puerto")
        # las caras de fuera: contrafuertes, ventanas e impostas (y las del claustro, sin contrafuertes)
        fl = [S] + pisos
        caras = (("north", z0, x0, x1), ("south", z1, x0, x1), ("west", x0, z0, z1), ("east", x1, z0, z1))
        for cara, fila, a0, a1 in caras:
            ux, uz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[cara]
            centros = []
            for a in range(a0 + 9, a1 - 8):
                if (a - a0) % 8 == 4:
                    centros.append(a)
                if (a - a0) % 8 in (0, 1):
                    # el contrafuerte: dos de ancho, sale 2 hasta el quinto piso y 1 hasta arriba, con remates en talud
                    for d in (1, 2):
                        x, z = (fila + ux * d, a) if ux else (a, fila + uz * d)
                        if cara == "west" and u0 - 1 <= z <= u1 + 1:
                            continue
                        tope = S + 40 if d == 2 else Ya - 2
                        for y in range(self.cima(x, z) + 1, tope):
                            self.pon(x, y, z, P if (y - S) % 8 else L)
                        self.pon(x, tope, z, f"{L}_escalera", facing=OPUESTO[cara], half="bottom", shape="straight")
            if cara == "west":
                centros = [c for c in centros if not u0 - 2 <= c <= u1 + 2]
            self.ventanas(cara, fila, a0 + 8, a1 - 8, fl, centros)
            # estandartes: en la cara, entre las ventanas, en el piso de arriba y en el quinto
            for c in centros[1::2]:
                for y in (Ya - 6, S + 38):
                    x, z = (fila + ux, c + 4) if ux else (c + 4, fila + uz)
                    if self.vacio(x, y, z) and self.vacio(x, y - 1, z):
                        self.pon(x, y, z, "estandarte_puerto", facing=cara)
        # las del claustro (miran hacia dentro del claustro)
        for cara, fila, a0, a1 in (("south", d0 - 1, c0, c1), ("north", d1 + 1, c0, c1), ("east", c0 - 1, d0, d1),
                                   ("west", c1 + 1, d0, d1)):
            cent = [a for a in range(a0 + 3, a1 - 2) if (a - a0) % 6 == 3]
            self.ventanas(cara, fila, a0, a1, fl, cent, alto=3)
        # la azotea (sin el pretil donde estan la gran torre y las torres de las esquinas)
        self.azotea(x0, x1, z0, z1, Ya, saltar=lambda x, z: (t0 - 1 <= x <= t1 + 1 and u0 - 1 <= z <= u1 + 1)
                    or any(math.hypot(x - a, z - b) < 8 for (a, b) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1))))
        for (cx, cz, ix, iz) in ((c0 - 1, d0 - 1, 1, 1), (c1 + 1, d0 - 1, -1, 1), (c0 - 1, d1 + 1, 1, -1),
                                 (c1 + 1, d1 + 1, -1, -1)):
            pass
        # el pretil del claustro (por dentro: un murete)
        for x in range(c0, c1 + 1):
            for z in (d0, d1):
                self.pon(x, Ya + 1, z - (1 if z == d0 else -1), f"{L}_muro")
        for z in range(d0, d1 + 1):
            for x in (c0, c1):
                self.pon(x - (1 if x == c0 else -1), Ya + 1, z, f"{L}_muro")
        # las torres de las esquinas
        for (cx, cz, d1_, d2_) in ((x0, z0, "east", "south"), (x1, z0, "west", "south"), (x0, z1, "east", "north"),
                                   (x1, z1, "west", "north")):
            self.torre_redonda(cx, cz, 7, Ya + 28, base=S, nivel=Ya, pasos=((Ya + 1, d1_), (Ya + 1, d2_)), banderas=2,
                               escala=Ya + 24)

    def gran_torre(self):
        """La gran torre (21 x 21 delante de la fachada del oeste del cuerpo): cuatro cuerpos que se estrechan (a 369, 425,
        473 y 505), cada uno con su azotea almenada, las garitas de sus esquinas, gargolas, ventanas de tres luces y de una,
        contrafuertes en las esquinas del primero, estandartes en todas las caras, la portada grande del oeste con su puerta
        y, arriba del todo, la linterna con el asta: hasta 517, 220 sobre el cerro."""
        x0, x1, z0, z1 = TORRE
        etapas = [(S, Y_AZOTEA, 0, 3), (Y_AZOTEA, 425, 1, 2), (425, 473, 2, 2), (473, 505, 4, 2)]
        cz = (z0 + z1) // 2
        cx = (x0 + x1) // 2
        for n, (ya, yb, e, gr) in enumerate(etapas):
            xa, xb, za, zb = x0 + e, x1 - e, z0 + e, z1 - e
            for x in range(xa, xb + 1):
                for z in range(za, zb + 1):
                    muro = x < xa + gr or x > xb - gr or z < za + gr or z > zb - gr
                    esquina = x in (xa, xb) and z in (za, zb)
                    if n == 0:
                        for y in range(self.cima(x, z) + 1, S):
                            self.pon(x, y, z, P)
                        self.pon(x, S, z, "losas_puerto")
                    for y in range(ya + 1, yb):
                        if muro:
                            self.pon(x, y, z, L if ((y - S) % 8 == 0 or esquina) else P)
                        else:
                            self.pon(x, y, z, "losas_puerto" if (y - S) % 8 == 0 else "minecraft:air")
                    self.pon(x, yb, z, "losas_puerto" if not muro else P)
                    for y in range(yb + 1, yb + 4):
                        self.pon(x, y, z, "minecraft:air")
            # las ventanas de cada cara
            pisos = [y for y in range(ya + (0 if n == 0 else 8) - (ya - S) % 8, yb - 6, 8) if y >= ya]
            W = xb - xa + 1
            off = [0, -6, 6] if W >= 17 else [0]
            for cara, fila, a0, a1, mid in (("north", za, xa, xb, cx), ("south", zb, xa, xb, cx), ("west", xa, za, zb, cz),
                                             ("east", xb, za, zb, cz)):
                if cara == "east" and n == 0:
                    continue
                for o in off:
                    pz = pisos if not (cara == "west" and n == 0 and o == 0) else [p for p in pisos if p >= S + 16]
                    self.ventanas(cara, fila, a0 + 2, a1 - 2, pz, [mid + o], alto=4 if n < 2 else 3, grueso=gr,
                                  triple=(o == 0 and W >= 13))
                # estandartes: dos en cada cara, bajo la azotea de cada cuerpo
                ux, uz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[cara]
                for o in (-3, 3):
                    x, z = (fila + ux, mid + o) if ux else (mid + o, fila + uz)
                    if self.vacio(x, yb - 5, z) and self.vacio(x, yb - 6, z):
                        self.pon(x, yb - 5, z, "estandarte_puerto", facing=cara)
            # la azotea de cada cuerpo con sus garitas y gargolas
            self.azotea(xa, xb, za, zb, yb)
            for (gx, gz, ix, iz) in ((xa, za, 1, 1), (xb, za, -1, 1), (xa, zb, 1, -1), (xb, zb, -1, -1)):
                self.garita(gx, gz, yb, ix, iz)
                # (las gargolas, en las dos caras junto a la esquina, mirando hacia fuera)
                self.pon(gx + ix * 4, yb - 4, gz - iz, "gargola_piedra", facing=hacia(0, -iz))
                self.pon(gx - ix, yb - 4, gz + iz * 4, "gargola_piedra", facing=hacia(-ix, 0))
            # contrafuertes en las esquinas del primer cuerpo (salen 2, con remates en talud)
            if n == 0:
                for (gx, gz, ix, iz) in ((xa, za, -1, -1), (xb, za, 1, -1), (xa, zb, -1, 1), (xb, zb, 1, 1)):
                    for d in (1, 2):
                        for (x, z) in ((gx + ix * d, gz), (gx, gz + iz * d), (gx + ix * d, gz + iz * d)):
                            if ix > 0 and x > x1:     # (la cara del este es la del cuerpo)
                                continue
                            tope = yb - 6 - (8 if d == 2 else 0)
                            for y in range(self.cima(x, z) + 1, tope):
                                self.pon(x, y, z, P if (y - S) % 8 else L)
                            f = hacia(ix if x != gx else 0, iz if z != gz else 0)
                            self.pon(x, tope, z, f"{L}_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
        # la linterna de arriba: 5 x 5 con su pretil y el asta
        top = etapas[-1][1]
        for x in range(cx - 2, cx + 3):
            for z in range(cz - 2, cz + 3):
                borde = x in (cx - 2, cx + 2) or z in (cz - 2, cz + 2)
                for y in range(top + 1, top + 8):
                    self.pon(x, y, z, (L if (x in (cx - 2, cx + 2) and z in (cz - 2, cz + 2)) else P) if borde else "minecraft:air")
                self.pon(x, top + 8, z, "losas_puerto" if not borde else P)
        for (dx, dz, cara) in ((0, -2, "north"), (0, 2, "south"), (-2, 0, "west"), (2, 0, "east")):
            self.pon(cx + dx, top + 4, cz + dz, "ventana_alta_abajo", facing=cara, encendida="false")
            self.pon(cx + dx, top + 5, cz + dz, "ventana_alta_arriba", facing=cara, encendida="false")
        self.pon(cx, top + 1, cz + 2, "minecraft:air")
        self.pon(cx, top + 2, cz + 2, "minecraft:air")
        self.azotea(cx - 2, cx + 2, cz - 2, cz + 2, top + 8)
        for y in range(top + 9, top + 12):
            self.pon(cx, y, cz, "madera_negra_valla")
        self.pon(cx, top + 12, cz, "gallardete", facing="north")
        for y in range(top + 1, top + 9):
            self.pon(cx + 1, y, cz + 1, "escalera_mano_roble", facing="north")
        # la portada grande del oeste: el arco apuntado de 7 x 12 en tres arquivoltas, la puerta de madera con su postigo
        fila = x0
        for k, (an, al) in enumerate(((9, 14), (7, 13), (5, 12))):
            x = fila + k
            ha = an // 2
            for dz in range(-ha - 1, ha + 2):
                for y in range(S + 1, S + al + 3):
                    dentro_h = abs(dz) <= ha and (y - S <= al - 3 or abs(dz) <= ha - (y - S - (al - 3)))
                    if dentro_h:
                        if k < 2:
                            self.pon(x, y, cz + dz, "minecraft:air")
                        elif (y - S) % 4 == 2:
                            self.pon(x, y, cz + dz, "viga_negra", axis="z")
                        else:
                            self.pon(x, y, cz + dz, "madera_negra")
                    elif abs(dz) <= ha + 1:
                        self.pon(x, y, cz + dz, L)
        for dy, mitad in ((1, "lower"), (2, "upper")):
            self.pon(fila + 2, S + dy, cz, "puerta_iglesia", facing="east", half=mitad, hinge="left", open="false",
                     powered="false")
        self.pon(fila - 1, S + 16, cz, "escudo_pared", facing="west")
        for dz in (-6, 6):
            self.pon(fila - 1, S + 13, cz + dz, "estandarte_puerto", facing="west")
            self.pon(fila - 1, S + 5, cz + dz, "farol_pared", facing="west")
        self.sitios["gran_torre"] = (cx, top + 9, cz)

    # ------------------------------------------------------------------------------------------- todo
    def puente_garganta(self, bx):
        """Donde llega el puente de la ciudad (el de murallas.py, parte 10v): los dos bordes de la garganta en esa x y el
        bloque del tablero (las mismas cuentas)."""
        zs = [z for z in range(-4100, -3800) if self.tipo(bx, z) == 8]
        za, zb = min(zs), max(zs)
        zn = max(z for z in range(za - 30, za) if self.tipo(bx, z) == 4)
        zs_ = min(z for z in range(zb + 1, zb + 30) if self.tipo(bx, z) == 4)
        yd = max(self.cima0(x, z) for x in range(bx - 4, bx + 5) for z in (zn, zs_))
        return zn, zs_, yd

    def camino(self, pts, ancho, y=None, material="adoquin_puerto", pretil=False):
        """Un camino enlosado sobre el terreno (o a la altura `y`, con relleno o cortando), de `ancho`."""
        hw = ancho / 2.0
        for a, b in zip(pts[:-1], pts[1:]):
            a, b = np.array(a, float), np.array(b, float)
            d = b - a
            ln = float(np.hypot(*d))
            u = d / ln
            for i in range(int(min(a[0], b[0]) - hw - 2), int(max(a[0], b[0]) + hw + 3)):
                for k in range(int(min(a[1], b[1]) - hw - 2), int(max(a[1], b[1]) + hw + 3)):
                    q = np.array([i + 0.5, k + 0.5]) - a
                    t = float(np.clip(np.dot(q, u), 0, ln))
                    dd = float(np.hypot(*(q - u * t)))
                    if dd > hw + 1.0:
                        continue
                    g = self.cima(i, k)
                    yy = g if y is None else y - 1
                    if dd <= hw:
                        for h in range(g + 1, yy):
                            self.pon(i, h, k, P)
                        self.pon(i, yy, k, material)
                        for h in range(yy + 1, max(yy + 4, g + 1) + 1):
                            self.pon(i, h, k, "minecraft:air")
                    elif pretil and y is not None:
                        for h in range(min(g + 1, yy), yy + 1):
                            self.pon(i, h, k, P)
                        self.pon(i, yy + 1, k, f"{L}_muro")

    def hacer(self):
        t0 = time.time()
        self.fosos()
        print("fosos", self.foso_seco, self.foso_agua, "%.1f s" % (time.time() - t0))
        mi = Linea(self, DENTRO, CENTRO, cerrada=True, ya_fijo=YA_DENTRO)
        mf = Linea(self, FUERA, CENTRO, alto=ALTO_FUERA)
        ma = Linea(self, ANEJO, ANEJO_C, cerrada=True, alto=ALTO_ANEJO)
        zn, zs_, yd = self.puente_garganta(PUERTA_SUR_X)
        z_gs = zn - 7                                        # la puerta del sur de fuera: su cara del sur, a zn - 1
        z_gi = int(round(mi.punto(mi.s_de((PUERTA_SUR_X, -4082)))[1]))     # la del sur de dentro, en la linea
        gx_ae = 10590                                        # la puerta del este del anejo
        y_gp = max(self.cima0(10446 + dx, GRAN_PUERTA_Z + dz) for dx in range(-6, 7) for dz in range(-7, 8))
        PUERTAS = [  # (cx, cz, fuera, piso, top, torres)
            (10717, PM_Z, "west", S, 338, 0),
            (PUERTA_SUR_X, z_gi, "south", S, 338, 5),
            (10647, PM_Z, "west", DECK - 1, DECK + 22, 5),
            (PUERTA_SUR_X, z_gs, "south", yd, yd + 23, 5),
            (10446, GRAN_PUERTA_Z, "west", y_gp, y_gp + 24, 6),
            (gx_ae, PM_Z, "east", DECK - 1, DECK + 22, 4),
        ]
        for (cx, cz, fuera, piso, top, tr) in PUERTAS:
            fx, fz = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[fuera]
            lx, lz = -fz, fx
            xs = [cx + lx * a + fx * b for a in (-7, 7) for b in (-6, 6)]
            zs = [cz + lz * a + fz * b for a in (-7, 7) for b in (-6, 6)]
            self.huecos.append((min(xs), min(zs), max(xs), max(zs)))
        # las torres (las de las esquinas de las murallas y algunas en medio): primero el plan (para los contrafuertes)
        plan = []
        for i, (x, z) in enumerate(DENTRO):
            prev, nxt = DENTRO[i - 1], DENTRO[(i + 1) % len(DENTRO)]
            redonda = i % 2 == 1 or i in (13, 14)
            top = 354 if i in (13, 14) else (344 if redonda else 348)
            plan.append(("dentro", x, z, redonda, top, [prev, nxt], mi))
        for (x, z) in ((10893, -4316), (10760, -4338), (10619, -4330), (10633, -4225), (10699, -4062), (10845, -3971),
                       (10858, -4060)):
            i = FUERA.index((x, z)) if (x, z) in FUERA else None
            vec = [FUERA[i - 1], FUERA[i + 1]]
            plan.append(("fuera", x, z, (x, z) not in ((10619, -4330), (10845, -3971)), None, vec, mf))
        for (x, z, red, vec) in ((10446, -4342, False, [(10446, -4300), (10500, -4342)]),
                                 (10505, -4342, True, [(10446, -4342), (10565, -4342)]),
                                 (10565, -4342, True, [(10505, -4342), (10566, -4300)]),
                                 (10571, -4262, True, [(10566, -4300), (10579, -4225)]),
                                 (10606, -4150, True, [(10592, -4185), (10619, -4112)]),
                                 (10626, -4088, False, [(10619, -4112), (10536, -4088)]),
                                 (10536, -4088, True, [(10626, -4088), (10446, -4088)]),
                                 (10446, -4088, True, [(10536, -4088), (10446, -4150)]),
                                 (10446, -4150, True, [(10446, -4088), (10446, -4210)]),
                                 (10446, -4290, True, [(10446, -4230), (10446, -4342)])):
            plan.append(("anejo", x, z, red, None, vec, ma))
        for (q, x, z, red, top, vec, m) in plan:
            self.torres.append((x, z, 7.0 if q == "dentro" else 6.0))
        # las murallas
        self.muralla(mi)
        self.muralla(mf)
        self.muralla(ma)
        print("murallas", "%.1f s" % (time.time() - t0))
        # las torres
        for (q, x, z, red, top, vec, m) in plan:
            s = m.s_de((x, z))
            ya = m.y(s)
            pasos = [(ya, hacia(v[0] - x, v[1] - z)) for v in vec]
            if q == "dentro":
                if red:
                    self.torre_redonda(x, z, 7, top, base=S, nivel=ya - 1, pasos=pasos)
                else:
                    self.torre_cuadrada(x - 6, z - 6, 13, top, base=S, nivel=ya - 1, pasos=pasos)
            else:
                puente = (x, z) == (10571, -4262)
                top = PC_Y + 14 if puente else ya + 12
                nivel = PC_Y - 1 if puente else ya - 1
                if red:
                    self.torre_redonda(x, z, 7 if puente else 6, top, nivel=nivel, pasos=pasos)
                else:
                    self.torre_cuadrada(x - 5, z - 5, 11, top, nivel=nivel, pasos=pasos)
        print("torres", len(self.torres), "%.1f s" % (time.time() - t0))
        # las puertas
        for (cx, cz, fuera, piso, top, tr) in PUERTAS:
            self.puerta(cx, cz, fuera, piso, top, torres=tr)
        # por dentro del anejo, de las dos puertas (mas altas que el suelo) bajan unos peldanos al patio
        for (xf, d, sx_) in ((gx_ae - 7, "east", -1), (10446 + 7, "west", 1)):
            yp = (DECK if d == "east" else y_gp + 1)
            zc = PM_Z if d == "east" else GRAN_PUERTA_Z
            g = min(self.cima(xf + sx_ * k, zc + dz) for k in range(0, 8) for dz in range(-3, 4))
            n = yp - (g + 1)
            if n > 0:
                self.escalinata(xf + sx_ * n, zc, d, 7, g + 1, yp, tramo=9, rellano=2, abajo=1, arriba=0,
                                estatuas=False)
        # los puentes y las escalinatas
        self.puente_mayor()
        self.puente_cubierto()
        self.escalinata(10654, PM_Z, "east", 15, DECK, S + 1, tramo=7, rellano=3, abajo=0, arriba=0)
        n = (S + 1) - (yd + 1)
        largo = n + 3 * ((n - 1) // 8)
        z_pie = z_gi + 7 + largo - 1                       # el primer peldano de la del sur
        self.camino([(PUERTA_SUR_X + 0.5, z_gs - 6.5), (PUERTA_SUR_X + 0.5, z_pie + 1.5)], 11, y=yd + 1)
        self.escalinata(PUERTA_SUR_X, z_pie, "north", 11, yd + 1, S + 1, tramo=8, rellano=3, abajo=0, arriba=0)
        # la Gran Puerta del anejo: el puente sobre el foso con su tramo levadizo de madera, y el camino de los molinos
        yp = y_gp + 1
        x_fuera = 10446 - 6
        for x in range(x_fuera - 20, x_fuera):
            for dz in range(-3, 4):
                z = GRAN_PUERTA_Z + dz
                g = self.cima(x, z)
                madera = x_fuera - 12 <= x <= x_fuera - 6 and abs(dz) <= 2
                for y in range(g + 1, yp - 1):
                    if not madera:
                        self.pon(x, y, z, P)
                self.pon(x, yp - 1, z, ("madera_negra" if madera else ("losas_puerto" if abs(dz) <= 2 else P)))
                if abs(dz) == 3:
                    self.pon(x, yp, z, f"{L}_muro" if not madera else "cadena_hierro")
                for y in range(yp + (1 if abs(dz) == 3 else 0), yp + 4):
                    self.pon(x, y, z, "minecraft:air")
        self.camino([(x_fuera - 20.5, GRAN_PUERTA_Z + 0.5), (10404.5, GRAN_PUERTA_Z + 0.5)], 5, material="adoquin_puerto")
        # el cuerpo principal y la gran torre
        self.cuerpo()
        print("cuerpo", "%.1f s" % (time.time() - t0))
        self.gran_torre()
        print("gran torre", "%.1f s" % (time.time() - t0))
        # por dentro (parte 12h2)
        import castillo_dentro
        castillo_dentro.dentro(self)
        print("por dentro", "%.1f s" % (time.time() - t0))
        # el patio de armas, la capilla, el coliseo y el anejo por dentro (parte 12h3)
        import castillo_patio
        castillo_patio.patio(self)
        print("patio y anejo", "%.1f s" % (time.time() - t0))
        # los sotanos, las mazmorras, la cripta y las catacumbas (parte 12h4)
        import castillo_sotanos
        castillo_sotanos.sotanos(self)
        print("sotanos", "%.1f s" % (time.time() - t0))
        # lo de cada sala: los muebles, la luz y lo abandonado (parte 12h5)
        import castillo_salas
        castillo_salas.salas(self)
        print("salas", "%.1f s" % (time.time() - t0))
        self.sitios.update({"puerta_oeste_dentro": (10717, S + 1, PM_Z), "puerta_sur_fuera": (PUERTA_SUR_X, yd + 1, z_gs),
                            "puerta_sur_dentro": (PUERTA_SUR_X, S + 1, z_gi), "gran_puerta": (10446, y_gp + 1, GRAN_PUERTA_Z)})
        self.o.unir()
        return self.o


def main():
    args = sys.argv[1:]
    t0 = time.time()
    t = Terreno(TERRENO)
    c = Castillo(t)
    o = c.hacer()
    import flotantes as Fl
    import entradas as En
    aps = [Fl.obra_de_bin(n) for n in ("puerto_gradas", "puerto_alta", "puerto_catedral")]
    cim = Fl.cimas_de(t, o)
    En.suavizar(o, cim, apoyos=aps)
    En.arreglar(o, Fl.cimas_de(t, o), apoyos=aps)
    Fl.asentar(o, Fl.cimas_de(t, o), apoyos=aps)
    print("castillo: bloques", o.cuantos(), "estados", len(o.paleta), "torres", len(c.torres), "%.1f s" % (time.time() - t0))
    for k, v in c.sitios.items():
        print("  sitio", k, v)
    if "--guardar" in args:
        # (antes de las vistas: les pone la capa de arriba del terreno)
        print(o.guardar())
    if "--vistas" in args:
        from vista import Vista
        d = args[args.index("--vistas") + 1]
        os.makedirs(d, exist_ok=True)
        for x in range(o.x0, o.x0 + o.sx):
            i = x - t.x0
            if not 0 <= i < t.y.shape[0]:
                continue
            for z in range(o.z0, o.z0 + o.sz):
                k = z - t.z0
                if not 0 <= k < t.y.shape[1]:
                    continue
                yt = c.cima(x, z)
                for y in range(yt - 2, yt + 1):
                    if o.dentro(x, y, z) and o.get(x, y, z) == 0:
                        o.poner(x, y, z, "hierba_verde" if y == yt else "caliza_acantilado")
                ya = int(t.agua[i, k])
                for y in range(yt + 1, ya):
                    if o.dentro(x, y, z) and o.get(x, y, z) == 0:
                        o.poner(x, y, z, "minecraft:water")
        v = Vista(o, {})
        q = v.quads()
        print("caras:", len(q), "%.1f s" % (time.time() - t0))
        vistas = {
            "1_sur": ((10790, 330, -3880), (10790, 340, -4150)),
            "2_oeste": ((10450, 300, -4060), (10700, 300, -4230)),
            "3_puente_mayor": ((10590, 268, -4135), (10622, 236, -4185)),
            "4_escalinata": ((10672, 304, -4222), (10686, 276, -4186)),
            "5_gran_torre": ((10690, 320, -4300), (10776, 420, -4228)),
            "6_norte": ((10760, 300, -4440), (10760, 280, -4250)),
            "7_cubierto": ((10620, 290, -4200), (10640, 310, -4260)),
            "8_anejo": ((10380, 300, -4380), (10520, 260, -4210)),
            "9_desde_arriba": ((10600, 600, -4000), (10720, 300, -4190)),
            "10_foso": ((10560, 262, -4366), (10480, 250, -4342)),
            "11_puerta_sur": ((10790, 258, -3955), (10802, 270, -4000)),
            "12_cuerpo": ((10740, 310, -4300), (10800, 340, -4250)),
            "13_trono": ((10798.5, 307.8, -4241.5), (10826, 309.6, -4241.5)),
            "14_trono_estrado": ((10822.5, 311.5, -4241.5), (10798, 309, -4244)),
            "15_pasillo": ((10800, 323.6, -4258), (10830, 323, -4258)),
            "16_salon": ((10797, 311, -4262), (10829, 309, -4259)),
            "17_escalera": ((10792, 300.6, -4226), (10788, 303, -4238)),
            "18_coliseo": ((10507, 272, -4236), (10507, 258, -4268)),
            "19_coliseo_fuera": ((10470, 262, -4205), (10507, 268, -4245)),
            "20_capilla": ((10718, 302, -4152), (10745, 305, -4132)),
            "21_patio": ((10724, 302, -4140), (10760, 330, -4228)),
            "22_aljibe": ((10798.5, 292, -4225.5), (10820, 291, -4210)),
            "23_mazmorras": ((10793.5, 284, -4260.5), (10830, 283, -4260.5)),
            "24_cripta": ((10735.5, 292, -4132), (10766, 291, -4132)),
            "25_catacumbas": ((10734, 276, -4160), (10734, 276, -4198)),
            "26_aljibe_ilusoria": ((10822.5, 291.6, -4224), (10822.5, 291, -4229)),
            "27_tesoro": ((10825.5, 292, -4238), (10819, 290, -4244)),
            "28_celda_olvidada": ((10828.5, 283.5, -4270), (10827, 282.5, -4278)),
            "29_tumba": ((10727.5, 292, -4130), (10722, 290.5, -4133)),
            "30_cubierto_puerta": ((10700.5, 307.6, -4260.5), (10707.5, 307, -4260.5)),
            "31_postigo": ((10774.5, 299.6, -4246), (10782.5, 299, -4248.5)),
            "32_biblioteca": ((10796.5, 324.1, -4197.5), (10826, 322.5, -4193)),
            "33_biblioteca_galeria": ((10828, 331.6, -4192), (10800, 323, -4196)),
            "34_patio_restos": ((10726.5, 300.4, -4166.5), (10750, 298.5, -4196)),
            "60_caracol": ((10787.5, 315.6, -4267.5), (10782.5, 318, -4267.5)),
        }
        # las salas amuebladas (12h5): desde la puerta de cada cuarto, mirando dentro
        di = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
        op = {"north": "south", "south": "north", "west": "east", "east": "west"}
        n = 35
        for k in ("cocina_castillo", "cuartel", "consejo", "capilla", "estudio", "dormitorio_noble", "dormitorio_pobre",
                  "armeria", "guardia", "almacen"):
            st = c.sitios.get("cuarto_" + k)
            if not st:
                continue
            mx, y, mz, (px, pz, f) = st
            dx, dz = di[op[f]]
            vistas["%d_cuarto_%s" % (n, k)] = ((px + 0.5 + dx * 0.8, y + 1.7, pz + 0.5 + dz * 0.8),
                                              (mx + 0.5 + dx * 3, y + 0.2, mz + 0.5 + dz * 3))
            n += 1
        if "claustro" in c.sitios:
            x, y, z = c.sitios["claustro"]
            vistas["%d_claustro" % n] = ((x - 6.5, y + 4, z + 20.5), (x + 9, y, z + 3))
            n += 1
        if "pasillo_noble" in c.sitios:
            x, y, z = c.sitios["pasillo_noble"]
            vistas["%d_pasillo_noble" % n] = ((x + 0.5, y + 1.6, z + 0.5), (x + 0.5, y + 0.8, z - 30))
            n += 1
        for F in (321, 353, 441):
            if "gran_torre_%d" % F in c.sitios:
                x, y, z = c.sitios["gran_torre_%d" % F]
                vistas["%d_gran_torre_%d" % (n, F)] = ((x + 6.5, y + 1.7, z - 5.5), (x - 4, y + 0.2, z + 5))
                n += 1
        if "torre_cuarto" in c.sitios:
            x, y, z, r = c.sitios["torre_cuarto"]
            e = max(1.0, (r - 2) * 0.7)
            vistas["%d_torre_cuarto" % n] = ((x + 0.5 - e, y + 1.7, z + 0.5 - e), (x + 0.5 + e * 2, y + 0.2, z + 0.5 + e * 2))
            n += 1
        solo = args[args.index("--solo") + 1].split(",") if "--solo" in args else None
        for nombre, (cam, mira) in vistas.items():
            if solo and nombre.split("_")[0] not in solo:
                continue
            v.dibujar(os.path.join(d, nombre + ".png"), cam=cam, mira=mira, quads=q, fov=70, ancho=1280, alto=720,
                      sol=(-0.45, 0.62, -0.62), niebla=1200)
            print(nombre, "%.1f s" % (time.time() - t0))
    return c


if __name__ == "__main__":
    main()
