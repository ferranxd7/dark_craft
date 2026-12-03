"""La ciudad gotica: el motor de los barrios de la Ciudad Portuaria rehecha (parte 11d; el formulario de 40 del 2-12-2026,
respuestas 10, 11, 14 y 18: "estilo mas juego, con mas verde, mas cosas en las calles principales, no tan simetrico sino con
sentido", "la mitad de casas", "abandonada y en ruinas", "calles anchas y con curvas, plazas y rincones, patios y jardines,
pasadizos y arcos").

Un barrio (`Urbe`) es una obra sobre el terreno del puerto (`alto_terreno.npz`) con:

- **calles en curva** (`calle`: unos puntos que se suavizan —Catmull-Rom— y se rasterizan con su ancho; el suelo de la calle
  sigue el terreno suavizado a lo largo de ella o va a una altura fija), de adoquines con trozos de otras piedras, musgo y
  hierba entre las juntas (abandonada) y bordillos;
- **plazas** (`plaza`: un circulo o un poligono allanado, enlosado);
- **parcelas** a lo largo de cada lado de cada calle (`parcelas`): cada casa mira a su calle (la direccion de las cuatro mas
  cercana a la de la calle) y se mete hacia dentro lo que haga falta para no pisarla: en las curvas las fachadas quedan en
  escalones, con un rincon delante. Las casas son las de `gotica.py`; si una casa tiene a un lado otra pegada, ese lado es
  ciego (sin ventanas) y su tejado no vuela por ahi;
- **pasadizos** (`pasadizos`): donde entre dos casas de la misma calle queda un hueco estrecho que lleva a un patio de detras,
  el hueco se cierra por arriba (un cuerpo de piedra entre las dos casas) y abajo queda un paso con su arco a cada lado;
- **patios y jardines** (`jardines`): lo que queda dentro de las manzanas, de hierba con arboles, flores, un pozo o un banco;
- **lo de las calles** (`mobiliario`): farolas, bancos, barriles, cajas, carros, puestos con toldo, pozos y cruces, mas en las
  calles principales y puestos sin simetria;
- **lo roto** (`gotica.arruinar` y montones de escombros en la calle junto a las casas hundidas).

Las casas se hacen todas con la misma familia de tallas (`talla_casas`): los barrios se generan juntos (`ciudad_gotica.py`).
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from obra import Obra  # noqa: E402
import talla as T  # noqa: E402
import gotica as G  # noqa: E402

DIRS4 = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
LIBRE, CALLE, PLAZA, CASA, JARDIN, PROHIBIDO, COSA, BORDE = 0, 1, 2, 3, 4, 5, 6, 7


def catmull(pts, paso=0.5):
    """Una curva suave por los puntos (Catmull-Rom centripeta), muestreada cada `paso` bloques: lista de (x, z)."""
    P = [np.array(p, float) for p in pts]
    if len(P) < 2:
        return [tuple(P[0])]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]

        def tj(ti, a, b):
            return ti + max(1e-6, np.linalg.norm(b - a)) ** 0.5
        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        largo = np.linalg.norm(p2 - p1)
        n = max(2, int(largo / paso))
        for k in range(n):
            t = t1 + (t2 - t1) * k / n
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            c = (t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2
            out.append((float(c[0]), float(c[1])))
    out.append((float(P[-2][0]), float(P[-2][1])))
    return out


def cardinal(vx, vz):
    """La direccion de las cuatro mas cercana a (vx, vz)."""
    if abs(vx) >= abs(vz):
        return "east" if vx > 0 else "west"
    return "south" if vz > 0 else "north"


class Calle:
    def __init__(self, nombre, pts, ancho, material, principal, altura):
        self.nombre = nombre
        self.pts = pts                          # muestreada cada 0,5
        self.ancho = ancho
        self.material = material
        self.principal = principal
        self.altura = altura                    # una funcion (i de la muestra) -> y del suelo de la calle (el bloque de arriba)
        # el largo acumulado y las tangentes
        self.s = [0.0]
        for i in range(1, len(pts)):
            self.s.append(self.s[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        self.tan = []
        for i in range(len(pts)):
            a = pts[max(0, i - 2)]
            b = pts[min(len(pts) - 1, i + 2)]
            dx, dz = b[0] - a[0], b[1] - a[1]
            n = math.hypot(dx, dz) or 1.0
            self.tan.append((dx / n, dz / n))

    def en(self, s):
        """El indice de la muestra a una distancia s del principio."""
        i = int(np.searchsorted(self.s, s))
        return max(0, min(len(self.pts) - 1, i))


class Urbe:
    """Un barrio (ver el principio del fichero). `t`: el terreno; la caja de la obra en el mundo; `fam`: la familia de tallas
    (la misma para todos los barrios); `ajenas`: las obras que no se pisan (sus columnas con algo, con un margen)."""

    def __init__(self, t, nombre, x0, z0, x1, z1, y0, y1, fam, semilla, ajenas=(), margen_ajenas=2):
        self.t = t
        self.nombre = nombre
        self.X0, self.Z0, self.X1, self.Z1 = x0, z0, x1, z1
        self.Y0, self.Y1 = y0, y1
        self.o = Obra(nombre, x0, y0, z0, x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1)
        self.fam = fam
        self.mv = T.MundoVox(self.o, fam)
        self.r = np.random.default_rng(semilla)
        self.semilla = semilla
        w, h = x1 - x0 + 1, z1 - z0 + 1
        self.w, self.h = w, h
        self.uso = np.zeros((w, h), np.uint8)
        self.ysuelo = np.full((w, h), -999, np.int32)     # el bloque de arriba de lo andable (calles, plazas, patios)
        self.dist = np.full((w, h), 1e9, np.float32)       # a la linea de la calle mas cercana
        self.cid = np.full((w, h), -1, np.int32)           # esa calle
        self.mid = np.full((w, h), -1, np.int32)           # su muestra
        self.calles = []
        self.plazas = []
        self.casas = []
        self.lotes = []
        self.dueno = np.full((w, h), -1, np.int32)          # la casa de cada celda
        self.techo = np.full((w, h), -1, np.int32)          # la casa cuyo alero vuela sobre cada celda (fuera de su solar)
        self.base = np.ones((w, h), bool)                   # donde se puede hacer algo (lo pone el barrio)
        self.ajeno = np.zeros((w, h), bool)
        for nombre_aj in ajenas:
            self.marcar_ajena(nombre_aj, margen_ajenas)

    # ------------------------------------------------------------------ ayudas
    def dentro(self, x, z):
        return self.X0 <= x <= self.X1 and self.Z0 <= z <= self.Z1

    def i(self, x, z):
        return x - self.X0, z - self.Z0

    def ter(self, x, z):
        """La cima del terreno."""
        return self.t.cima(x, z) if self.t.dentro(x, z) else self.Y0

    def suelo(self, x, z):
        """Lo andable (calle, plaza o patio) o el terreno."""
        if self.dentro(x, z):
            y = self.ysuelo[x - self.X0, z - self.Z0]
            if y > -999:
                return int(y)
        return self.ter(x, z)

    def pon(self, x, y, z, b, **p):
        self.o.poner(x, y, z, b, **p)

    def que(self, x, y, z):
        return self.o.que(x, y, z)

    def libre(self, x, y, z):
        return self.o.que(x, y, z) in ("#nada", "minecraft:air")

    def marcar_obra(self, ob, margen=1):
        """Las columnas de una obra que ya esta en memoria (lo que pone, sin la nada): no se tocan."""
        hay = (ob.v > 1).any(axis=1)
        xs, zs = np.nonzero(hay)
        X = xs + ob.x0 - self.X0
        Z = zs + ob.z0 - self.Z0
        ok = (X >= 0) & (X < self.w) & (Z >= 0) & (Z < self.h)
        m = np.zeros((self.w, self.h), bool)
        m[X[ok], Z[ok]] = True
        for _ in range(margen):
            o_ = m.copy()
            o_[1:, :] |= m[:-1, :]
            o_[:-1, :] |= m[1:, :]
            o_[:, 1:] |= m[:, :-1]
            o_[:, :-1] |= m[:, 1:]
            m = o_
        self.ajeno |= m

    def marcar_ajena(self, nombre, margen):
        """Las columnas de otra obra (lo que pone por encima del terreno), crecidas `margen`: no se tocan."""
        from murallas import leer_obra
        (ox, oy, oz), v = leer_obra(nombre)
        hay = (v > 1).any(axis=1)
        xs, zs = np.nonzero(hay)
        X = xs + ox - self.X0
        Z = zs + oz - self.Z0
        ok = (X >= 0) & (X < self.w) & (Z >= 0) & (Z < self.h)
        m = np.zeros((self.w, self.h), bool)
        m[X[ok], Z[ok]] = True
        for _ in range(margen):
            o_ = m.copy()
            o_[1:, :] |= m[:-1, :]
            o_[:-1, :] |= m[1:, :]
            o_[:, 1:] |= m[:, :-1]
            o_[:, :-1] |= m[:, 1:]
            m = o_
        self.ajeno |= m

    def ruido(self, x, z, f=0.1, s=0.0):
        return G._ruido3(x * f + self.semilla * 0.37 + s, s * 1.7, z * f)

    # ------------------------------------------------------------------ las calles y las plazas
    def calle(self, nombre, pts, ancho, material="adoquin_puerto", principal=False, altura=None, suave=24, pintar=True):
        """Una calle por los puntos (x, z) de `pts`, de `ancho` bloques. `altura`: None (el terreno suavizado a lo largo de la
        calle: `suave` muestras a cada lado) o un numero (fija) o una funcion (x, z) -> y."""
        m = catmull(pts, 0.5)
        if altura is None:
            ys = np.array([self.ter(int(round(x)), int(round(z))) for x, z in m], float)
            k = max(1, suave)
            ker = np.ones(2 * k + 1) / (2 * k + 1)
            pad = np.pad(ys, k, mode="edge")
            ys = np.convolve(pad, ker, mode="valid")
            alt = lambda i, ys=ys: int(round(ys[i]))  # noqa: E731
        elif callable(altura):
            alt = lambda i, m=m, f=altura: int(f(m[i][0], m[i][1]))  # noqa: E731
        else:
            alt = lambda i, a=altura: int(a)  # noqa: E731
        c = Calle(nombre, m, ancho, material, principal, alt)
        ci = len(self.calles)
        self.calles.append(c)
        rr = ancho / 2.0
        R = int(math.ceil(rr)) + 1
        for k, (x, z) in enumerate(m if pintar else []):
            xi, zi = int(math.floor(x)), int(math.floor(z))
            for dx in range(-R, R + 1):
                for dz in range(-R, R + 1):
                    cx, cz = xi + dx, zi + dz
                    if not self.dentro(cx, cz):
                        continue
                    d = math.hypot(cx + 0.5 - x, cz + 0.5 - z)
                    i, j = cx - self.X0, cz - self.Z0
                    if d < self.dist[i, j]:
                        self.dist[i, j] = d
                        if pintar and d <= rr and self.uso[i, j] in (LIBRE, CALLE, BORDE) and not self.ajeno[i, j] \
                                and getattr(self, "base_calle", self.base)[i, j]:
                            self.uso[i, j] = CALLE
                            self.cid[i, j] = ci
                            self.mid[i, j] = k
                            self.ysuelo[i, j] = alt(k)
        return c

    def plaza(self, nombre, cx, cz, rx, rz=None, y=None, material="losas_puerto", borde=0.35):
        """Una plaza: una elipse (con el borde algo irregular), allanada a `y` (o a la mediana del terreno)."""
        rz = rz or rx
        cel = []
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            for z in range(int(cz - rz - 2), int(cz + rz + 3)):
                if not self.dentro(x, z):
                    continue
                d = math.hypot((x + 0.5 - cx) / rx, (z + 0.5 - cz) / rz) + borde * (self.ruido(x, z, 0.21, 3) - 0.5)
                i, j = self.i(x, z)
                if d <= 1.0 and getattr(self, "base_calle", self.base)[i, j] and not self.ajeno[i, j] and \
                        self.uso[i, j] in (LIBRE, CALLE, BORDE):
                    cel.append((x, z))
        if not cel:
            return None
        if y is None:
            y = int(np.median([self.ter(x, z) for x, z in cel]))
        for x, z in cel:
            i, j = self.i(x, z)
            self.uso[i, j] = PLAZA
            self.ysuelo[i, j] = y
        p = dict(nombre=nombre, cx=cx, cz=cz, rx=rx, rz=rz, y=y, celdas=cel, material=material)
        self.plazas.append(p)
        return p

    def pavimentar(self):
        """El suelo de las calles y plazas: el relleno de piedra hasta el terreno (o lo que sobra del terreno, fuera), los
        adoquines con trozos de otras piedras, el musgo y la hierba en las juntas y junto a las casas (abandonada), y un
        escalon (rampas de piedra) donde la calle sube."""
        r = self.r
        for i in range(self.w):
            for j in range(self.h):
                u = self.uso[i, j]
                if u not in (CALLE, PLAZA):
                    continue
                x, z = i + self.X0, j + self.Z0
                y = int(self.ysuelo[i, j])
                tt = self.ter(x, z)
                for yy in range(min(tt, y - 1), y):
                    self.pon(x, yy, z, "piedra_rio" if yy < y - 1 else "grava")
                for yy in range(y + 1, max(tt, y) + 3):
                    if yy <= self.Y1:
                        self.pon(x, yy, z, "minecraft:air")
                if u == CALLE:
                    c = self.calles[self.cid[i, j]]
                    mat = c.material
                    borde = self.dist[i, j] > c.ancho / 2.0 - 1.0
                else:
                    mat = "losas_puerto"
                    borde = False
                    for p in self.plazas:
                        if math.hypot((x + 0.5 - p["cx"]) / p["rx"], (z + 0.5 - p["cz"]) / p["rz"]) <= 1.2:
                            mat = p["material"]
                            break
                n = self.ruido(x, z, 0.17, 5)
                b = mat
                if n > 0.78:
                    b = "piedra_rio"
                elif n < 0.12:
                    b = "adoquin"
                if r.random() < (0.10 if borde else 0.025):
                    b = "musgo" if r.random() < 0.6 else "hierba_verde"
                self.pon(x, y, z, b)

    # ------------------------------------------------------------------ las parcelas
    def parcelas(self, calle, lado, tipos, anchos=(8, 10, 12), fondos=(12, 14), hueco=(0.55, 0.25, 0.2),
                 retranqueo_max=3, ini=4.0, fin=4.0, plantas=(2, 3), extra=None):
        """Las casas de un lado (+1 o -1: a la derecha o a la izquierda de la calle segun avanza) de la calle: se va por ella
        y en cada sitio se prueba una casa de ancho y fondo al azar mirando a la calle; entre casa y casa, a veces un hueco
        (`hueco`: probabilidad de 0, 1 o 2-3). `tipos`: {tipo: peso}."""
        r = self.r
        s = ini
        largo = calle.s[-1]
        self.n_grupos = getattr(self, "n_grupos", 0) + 1
        grupo = self.n_grupos
        nombres = list(tipos)
        pesos = np.array([tipos[k] for k in nombres], float)
        pesos /= pesos.sum()
        while s < largo - fin:
            tipo = nombres[int(r.choice(len(nombres), p=pesos))]
            W = int(r.choice(anchos)) if tipo != "mansion" else int(r.choice((12, 14)))
            F = int(r.choice(fondos)) if tipo != "mansion" else int(r.choice((14, 16)))
            k = calle.en(s + W / 2.0)
            px, pz = calle.pts[k]
            tx, tz = calle.tan[k]
            nx, nz = -tz * lado, tx * lado            # hacia el lado de la casa
            cara = cardinal(-nx, -nz)                  # la casa mira a la calle
            hecho = False
            for ret in range(0, retranqueo_max + 1):
                d = calle.ancho / 2.0 + 0.5 + ret
                qx, qz = px + nx * d, pz + nz * d
                lote = self._lote(qx, qz, cara, W, F)
                if lote and self._lote_libre(lote):
                    self.lotes.append(dict(lote, tipo=tipo, calle=calle, k=k, ret=ret, grupo=grupo,
                                           plantas=int(r.choice(plantas)) if tipo != "mansion" else 3, **(extra or {})))
                    self._ocupar_lote(lote, len(self.lotes) - 1)
                    hecho = True
                    break
            if hecho:
                u = r.random()
                gap = 0 if u < hueco[0] else (1 if u < hueco[0] + hueco[1] else int(r.integers(2, 4)))
                s += W + gap
            else:
                s += 2

    def _lote(self, qx, qz, cara, W, F):
        """El lote de una casa con el medio de la fachada en (qx, qz) mirando a `cara`: ox, oz (el bloque de a = 0, v = 0),
        su marco y sus celdas."""
        m0 = G.Marco(0, 0, cara)
        # el medio de la fachada: a = (W - 1) / 2, v = 0
        ax, az = m0.ea
        ox = int(round(qx - 0.5 - (W - 1) / 2.0 * ax))
        oz = int(round(qz - 0.5 - (W - 1) / 2.0 * az))
        m = G.Marco(ox, oz, cara)
        cel = [m.xz(a, v) for a in range(W) for v in range(F)]
        delante = [m.xz(a, -1) for a in range(W)]
        return dict(ox=ox, oz=oz, cara=cara, W=W, F=F, marco=m, celdas=cel, delante=delante)

    def _lote_libre(self, lote):
        for (x, z) in lote["celdas"]:
            if not self.dentro(x, z):
                return False
            i, j = self.i(x, z)
            if self.uso[i, j] != LIBRE or not self.base[i, j] or self.ajeno[i, j]:
                return False
        # delante: que se pueda salir a la calle (lo de delante no es otra casa)
        for (x, z) in lote["delante"]:
            if not self.dentro(x, z):
                return False
            i, j = self.i(x, z)
            if self.uso[i, j] == CASA:
                return False
        return True

    def _ocupar_lote(self, lote, n):
        for (x, z) in lote["celdas"]:
            i, j = self.i(x, z)
            self.uso[i, j] = CASA
            self.dueno[i, j] = n

    def lado_pegado(self, lote, n):
        """Para cada lado de la casa (izquierda, derecha, atras): si da a otra casa (pegada: sin ventanas)."""
        m, W, F = lote["marco"], lote["W"], lote["F"]
        out = []
        for cols in ([(-1, v) for v in range(F)], [(W, v) for v in range(F)], [(a, F) for a in range(W)]):
            otra = 0
            for (a, v) in cols:
                x, z = m.xz(a, v)
                if self.dentro(x, z):
                    i, j = self.i(x, z)
                    if self.uso[i, j] == CASA and self.dueno[i, j] != n:
                        otra += 1
            out.append(otra >= len(cols) * 0.3)
        return out

    # ------------------------------------------------------------------ las casas
    def construir(self, estilos):
        """Hace las casas de los lotes. `estilos(lote, r)`: los argumentos de `gotica.Casa` para cada una (la piedra, el
        tejado...). Los lados pegados a otra casa, ciegos y sin alero."""
        for n, lote in enumerate(self.lotes):
            peg = self.lado_pegado(lote, n)
            libres = (not peg[0], not peg[1], not peg[2])
            # el suelo de la casa: el de la calle delante de la puerta
            xs = [self.suelo(x, z) for (x, z) in lote["delante"]]
            S = int(np.median(xs)) if xs else self.ter(*lote["celdas"][0])
            kw = estilos(lote, self.r)
            if kw.get("torrecilla") == "izq" and not libres[0]:
                kw["torrecilla"] = "der" if libres[1] else None
            if kw.get("torrecilla") == "der" and not libres[1]:
                kw["torrecilla"] = None
            def ajeno(x, z, n=n):
                if not self.dentro(x, z):
                    return True
                i, j = self.i(x, z)
                return ((self.uso[i, j] == CASA and self.dueno[i, j] != n) or self.techo[i, j] not in (-1, n)
                        or self.ajeno[i, j])

            def reclamar(x, z, n=n):
                if self.dentro(x, z):
                    i, j = self.i(x, z)
                    self.techo[i, j] = n
            c = G.Casa(self.o, self.mv, lote["ox"], lote["oz"], lote["cara"], lote["W"], lote["F"], S, lote["tipo"], self.r,
                       plantas=lote["plantas"], libres=libres, suelo=self.ter, ajeno=ajeno, reclamar=reclamar, **kw)
            c.hacer()
            c.lote = lote
            self.casas.append(c)
            # lo de delante: el rincon entre la fachada y la calle (en las curvas), del suelo de la calle
            for (x, z) in lote["delante"]:
                if self.dentro(x, z):
                    i, j = self.i(x, z)
                    if self.uso[i, j] == LIBRE:
                        self.uso[i, j] = PLAZA
                        self.ysuelo[i, j] = S
        return self.casas

    # ------------------------------------------------------------------ los jardines y los patios
    def jardines(self):
        """Lo que queda dentro de las manzanas (libre, no pegado a la calle): patios de hierba con arboles (robles, fresnos,
        frutales), flores y alguna planta, y en los grandes un pozo o un banco."""
        r = self.r
        libre = (self.uso == LIBRE) & self.base & ~self.ajeno
        # (las componentes conexas)
        vistos = np.zeros_like(libre)
        comps = []
        for i0 in range(self.w):
            for j0 in range(self.h):
                if not libre[i0, j0] or vistos[i0, j0]:
                    continue
                pila = [(i0, j0)]
                vistos[i0, j0] = True
                comp = []
                while pila:
                    i, j = pila.pop()
                    comp.append((i, j))
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        a, b = i + di, j + dj
                        if 0 <= a < self.w and 0 <= b < self.h and libre[a, b] and not vistos[a, b]:
                            vistos[a, b] = True
                            pila.append((a, b))
                comps.append(comp)
        self.patios = []
        for comp in comps:
            if len(comp) < 6:
                for (i, j) in comp:
                    self.uso[i, j] = JARDIN
                    x, z = i + self.X0, j + self.Z0
                    y = self.ter(x, z)
                    self.ysuelo[i, j] = y
                    self.pon(x, y, z, "hierba_verde" if r.random() < 0.6 else "musgo")
                continue
            self.patios.append(comp)
            for (i, j) in comp:
                self.uso[i, j] = JARDIN
                x, z = i + self.X0, j + self.Z0
                y = self.ter(x, z)
                self.ysuelo[i, j] = y
                self.pon(x, y, z, "hierba_verde" if self.ruido(x, z, 0.3, 9) > 0.25 else "tierra")
                for yy in range(y + 1, y + 4):
                    self.pon(x, yy, z, "minecraft:air")
            # los arboles: uno cada ~40 celdas, lejos de las casas
            n_arb = max(0, int(len(comp) / 45 + r.random()))
            celdas = list(comp)
            for _ in range(n_arb):
                for _intento in range(12):
                    i, j = celdas[int(r.integers(0, len(celdas)))]
                    x, z = i + self.X0, j + self.Z0
                    if self._lejos_de_casas(x, z, 3):
                        self.arbol(x, z, self._azar(("roble", "roble", "fresno", "frutal", "frutal", "cipres")))
                        break
            # las plantas y las flores
            for (i, j) in comp:
                x, z = i + self.X0, j + self.Z0
                y = self.ysuelo[i, j]
                if self.libre(x, y + 1, z) and r.random() < 0.22:
                    b = self._azar(("hierba_alta_verde", "hierba_alta_verde", "helecho", "flores_prado", "trebol",
                                    "hierba_alta_palida"))
                    self.pon(x, y + 1, z, b, pisada="false")
            if len(comp) > 80 and r.random() < 0.5:
                i, j = celdas[int(r.integers(0, len(celdas)))]
                x, z = i + self.X0, j + self.Z0
                if self._lejos_de_casas(x, z, 2):
                    self.pozo(x, z)

    def _lejos_de_casas(self, x, z, d):
        for dx in range(-d, d + 1):
            for dz in range(-d, d + 1):
                if self.dentro(x + dx, z + dz):
                    if self.uso[x + dx - self.X0, z + dz - self.Z0] in (CASA, CALLE, COSA):
                        return False
                else:
                    return False
        return True

    def _azar(self, seq):
        return seq[int(self.r.integers(0, len(seq)))]

    # ------------------------------------------------------------------ los arboles y las cosas
    def arbol(self, x, z, especie="roble"):
        """Un arbol de patio o de plaza (de 6 a 10 de alto): el tronco, unas ramas y la copa redonda e irregular con racimos
        en el borde; el frutal, bajo y redondo; el cipres, alto y estrecho."""
        r = self.r
        g = self.suelo(x, z)
        tronco, hojas, racimo = {"roble": ("tronco_roble", "hojas_roble", "racimo_roble"),
                                 "fresno": ("tronco_ceniza", "hojas_ceniza", "racimo_ceniza"),
                                 "frutal": ("tronco_roble", "hojas_roble", "racimo_roble"),
                                 "cipres": ("tronco_pantano", "hojas_pantano", "racimo_pantano")}[especie]
        if especie == "cipres":
            alto = int(r.integers(8, 12))
            self.pon(x, g + 1, z, tronco, axis="y")
            for yy in range(g + 2, g + alto + 1):
                f = (yy - g) / alto
                self.pon(x, yy, z, hojas)
                if 0.15 < f < 0.8:
                    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        if (f < 0.65 or (dx + dz + yy) % 2 == 0) and self.libre(x + dx, yy, z + dz):
                            self.pon(x + dx, yy, z + dz, hojas)
            self._marcar(x, z, 1)
            return
        alto = int(r.integers(2, 4)) if especie == "frutal" else int(r.integers(4, 7))
        for yy in range(g + 1, g + 1 + alto):
            self.pon(x, yy, z, tronco, axis="y")
        yc = g + alto + (1 if especie == "frutal" else 0)
        rad = 2.4 if especie == "frutal" else 3.6
        s = r.random() * 9
        R_ = int(rad) + 2
        puestas, racimos = set(), set()
        for dx in range(-R_, R_ + 1):
            for dy in range(-2, 4):
                for dz in range(-R_, R_ + 1):
                    d = math.sqrt(dx * dx + (dy * 1.5) ** 2 + dz * dz) + 0.9 * (self.ruido(x + dx, z + dz, 0.9, dy + s) - 0.5)
                    xx, yy, zz = x + dx, yc + dy, z + dz
                    if not self.dentro(xx, zz) or not self.libre(xx, yy, zz):
                        continue
                    if d <= rad:
                        self.pon(xx, yy, zz, hojas)
                        puestas.add((xx, yy, zz))
                    elif d <= rad + 0.8 and dy >= -1 and r.random() < 0.35:
                        self.pon(xx, yy, zz, racimo)
                        racimos.add((xx, yy, zz))
        # (parte 12b) lo de la copa que no se toca con el resto (el ruido deja alguna isla de hojas o un racimo suelto) fuera:
        # las hojas unidas por las caras desde lo que toca el tronco, los racimos por una arista o un pico
        unidas = set()
        pila = [p_ for p_ in puestas if abs(p_[0] - x) + abs(p_[2] - z) <= 1 and p_[1] <= g + alto + 1]
        while pila:
            p_ = pila.pop()
            if p_ in unidas:
                continue
            unidas.add(p_)
            for (ex, ey, ez) in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                q_ = (p_[0] + ex, p_[1] + ey, p_[2] + ez)
                if q_ in puestas and q_ not in unidas:
                    pila.append(q_)
        for p_ in puestas - unidas:
            self.pon(*p_, "minecraft:air")
        for p_ in racimos:
            if not any((p_[0] + ex, p_[1] + ey, p_[2] + ez) in unidas for ex in (-1, 0, 1) for ey in (-1, 0, 1)
                       for ez in (-1, 0, 1)):
                self.pon(*p_, "minecraft:air")
        if especie != "frutal":
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if r.random() < 0.7:
                    self.pon(x + dx, yc, z + dz, tronco, axis="x" if dx else "z")
        self._marcar(x, z, 1)

    def _marcar(self, x, z, r_):
        for dx in range(-r_, r_ + 1):
            for dz in range(-r_, r_ + 1):
                if self.dentro(x + dx, z + dz):
                    i, j = self.i(x + dx, z + dz)
                    if self.uso[i, j] in (LIBRE, JARDIN, PLAZA, CALLE):
                        self.uso[i, j] = COSA if (dx, dz) == (0, 0) else self.uso[i, j]

    def pozo(self, x, z):
        """Un pozo: el brocal de piedra, el agua al fondo, los postes con la viga y el cubo, y el tejadillo."""
        g = self.suelo(x, z)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (dx, dz) == (0, 0):
                    for yy in range(g - 5, g + 1):
                        self.pon(x, yy, z, "minecraft:water" if yy < g - 1 else "minecraft:air")
                    self.pon(x, g - 6, z, "piedra_rio")
                else:
                    self.pon(x + dx, g, z + dz, "sillar_puerto")
                    self.pon(x + dx, g + 1, z + dz, "sillar_puerto_muro")
        for dz in (-1, 1):
            for yy in (g + 2, g + 3):
                self.pon(x, yy, z + dz, "viga_roble", axis="y")
        for dz in (-1, 0, 1):
            self.pon(x, g + 4, z + dz, "viga_roble", axis="z")
        self.pon(x, g + 3, z, "cuerda_tendida", axis="y")
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                self.pon(x + dx, g + 5, z + dz, "pizarra_negra_losa", type="bottom", waterlogged="false")
        self._marcar(x, z, 1)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if self.dentro(x + dx, z + dz):
                    self.uso[x + dx - self.X0, z + dz - self.Z0] = COSA

    def fuente(self, x, z, r_=3.3):
        """La fuente de una plaza: el pilon redondo con el agua a ras del borde, el pie y la taza con su surtidor."""
        g = self.suelo(x, z)
        R_ = int(r_) + 1
        for dx in range(-R_, R_ + 1):
            for dz in range(-R_, R_ + 1):
                d = math.hypot(dx, dz)
                if d > r_:
                    continue
                xx, zz = x + dx, z + dz
                self.pon(xx, g - 1, zz, "piedra_rio")
                if d > r_ - 1.0:
                    self.pon(xx, g, zz, "sillar_puerto_liso")
                    self.pon(xx, g + 1, zz, "sillar_puerto_liso_losa", type="bottom", waterlogged="false")
                elif d < 0.5:
                    self.pon(xx, g, zz, "sillar_puerto_liso")
                    self.pon(xx, g + 1, zz, "sillar_puerto_liso_muro")
                    self.pon(xx, g + 2, zz, "fuente")
                else:
                    self.pon(xx, g, zz, "minecraft:water")
                    self.pon(xx, g + 1, zz, "minecraft:air")
                if self.dentro(xx, zz):
                    self.uso[xx - self.X0, zz - self.Z0] = COSA

    def farola(self, x, z):
        g = self.suelo(x, z)
        if self.libre(x, g + 1, z) and self.libre(x, g + 2, z):
            self.pon(x, g + 1, z, "farola")
            self._marcar(x, z, 0)
            if self.dentro(x, z):
                self.uso[x - self.X0, z - self.Z0] = COSA
            return True
        return False

    def poner_en_calle(self, x, z, b, **p):
        g = self.suelo(x, z)
        if self.libre(x, g + 1, z):
            self.pon(x, g + 1, z, b, **p)
            if self.dentro(x, z):
                self.uso[x - self.X0, z - self.Z0] = COSA
            return True
        return False


# ------------------------------------------------------------------------------------------------ lo de las calles
def _puertas(urbe):
    """Las celdas de delante de las puertas de las casas (y la de mas alla): no se pone nada."""
    out = set()
    for c in urbe.casas:
        for i in range(c.ancho_puerta):
            for v in (-1, -2, -3):
                out.add(c.xz(c.a_puerta + i, v))
    return out


def mobiliario(u, farolas_cada=(15, 26), mercado=None):
    """Lo de las calles y las plazas (respuesta 10: "mas cosas en las calles principales, las cosas puestas en sitios
    diferentes, no todo tan simetrico"): farolas a lo largo de las calles (de un lado y del otro, no a distancias iguales),
    bancos, barriles y cajas junto a las casas, carros parados, la fuente y los puestos del mercado, pozos, cruces y arboles
    en las plazuelas."""
    r = u.r
    puertas = _puertas(u)

    def ok(x, z, margen_calle=True):
        if not u.dentro(x, z) or (x, z) in puertas:
            return False
        i, j = u.i(x, z)
        if u.uso[i, j] not in (CALLE, PLAZA):
            return False
        g = u.suelo(x, z)
        return u.libre(x, g + 1, z) and u.libre(x, g + 2, z)

    # las farolas y lo que se deja junto a las casas, por los bordes de las calles
    for c in u.calles:
        if c.nombre == "paseo" or not c.pts:
            continue
        s = float(r.uniform(3, 9))
        lado = 1
        cada = farolas_cada[0] if c.principal else farolas_cada[1]
        while s < c.s[-1] - 2:
            k = c.en(s)
            px, pz = c.pts[k]
            tx, tz = c.tan[k]
            nx, nz = -tz * lado, tx * lado
            d = c.ancho / 2.0 - 0.6
            x, z = int(math.floor(px + nx * d)), int(math.floor(pz + nz * d))
            if ok(x, z):
                u.farola(x, z)
            # entre farola y farola, a veces un monton de barriles y cajas o un banco junto a la pared
            if c.principal and r.random() < 0.55:
                s2 = s + cada * float(r.uniform(0.3, 0.7))
                k2 = c.en(s2)
                px, pz = c.pts[k2]
                tx, tz = c.tan[k2]
                ld = -lado if r.random() < 0.6 else lado
                nx, nz = -tz * ld, tx * ld
                x, z = int(math.floor(px + nx * d)), int(math.floor(pz + nz * d))
                tipo = r.random()
                if tipo < 0.45:
                    for (dx, dz) in ((0, 0), (int(round(tx)), int(round(tz))), (int(round(-tx)), int(round(-tz)))):
                        if r.random() < 0.7 and ok(x + dx, z + dz):
                            b = u._azar(("barril", "barril", "caja", "caja_vieja", "sacos", "cesta"))
                            pr = {"axis": "y"} if b == "barril" else ({} if b.startswith("caja") else
                                                                     {"facing": cardinal(-nx, -nz)})
                            u.poner_en_calle(x + dx, z + dz, b, **pr)
                elif tipo < 0.7:
                    if ok(x, z):
                        u.poner_en_calle(x, z, "banco_roble", facing=cardinal(-nx, -nz))
                elif tipo < 0.85:
                    # un carro parado a lo largo de la calle (los pies y, delante, la cabecera)
                    f = cardinal(tx, tz)
                    fx, fz = DIRS4[f]
                    if ok(x, z) and ok(x + fx, z + fz):
                        g = u.suelo(x, z)
                        u.pon(x, g + 1, z, "carro", facing=f, part="foot")
                        u.pon(x + fx, g + 1, z + fz, "carro", facing=f, part="head")
                        for (a_, b_) in ((x, z), (x + fx, z + fz)):
                            u.uso[a_ - u.X0, b_ - u.Z0] = COSA
                else:
                    if ok(x, z):
                        u.poner_en_calle(x, z, "fardo_paja" if r.random() < 0.5 else "lena", axis="y")
            s += cada * float(r.uniform(0.75, 1.3))
            lado = -lado if r.random() < 0.8 else lado
    # las plazas: la del mercado con su fuente y los puestos; las pequenas con un pozo, una cruz, una estatua o un arbol
    for p in u.plazas:
        cx, cz = int(math.floor(p["cx"])), int(math.floor(p["cz"]))
        if p["nombre"] == "mercado":
            u.fuente(cx, cz)
            colores = ["rojo", "azul", "verde", "ocre"]
            k = 0
            for _ in range(60):
                if k >= 9:
                    break
                ang = r.uniform(0, 2 * math.pi)
                rr = r.uniform(0.45, 0.85)
                x = int(cx + math.cos(ang) * p["rx"] * rr)
                z = int(cz + math.sin(ang) * p["rz"] * rr)
                if puesto(u, x, z, colores[k % 4], ok):
                    k += 1
            for _ in range(8):
                ang = r.uniform(0, 2 * math.pi)
                x = int(cx + math.cos(ang) * 6.5)
                z = int(cz + math.sin(ang) * 6.5)
                if ok(x, z):
                    u.poner_en_calle(x, z, "banco_roble", facing=cardinal(cx - x, cz - z))
            continue
        u_ = r.random()
        if u_ < 0.35:
            if all(ok(cx + dx, cz + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
                u.pozo(cx, cz)
        elif u_ < 0.55:
            if ok(cx, cz):
                g = u.suelo(cx, cz)
                u.pon(cx, g + 1, cz, "sillar_puerto_liso")
                u.pon(cx, g + 2, cz, "cruz_piedra", facing=u._azar(tuple(DIRS4)))
                u.uso[cx - u.X0, cz - u.Z0] = COSA
        elif u_ < 0.75:
            if ok(cx, cz) and ok(cx, cz + 1):
                g = u.suelo(cx, cz)
                u.pon(cx, g + 1, cz, "sillar_puerto_liso")
                u.pon(cx, g + 2, cz, u._azar(("estatua_caballero", "estatua_orante", "estatua_doliente")),
                      facing=u._azar(tuple(DIRS4)))
                u.uso[cx - u.X0, cz - u.Z0] = COSA
        else:
            if all(ok(cx + dx, cz + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
                g = u.suelo(cx, cz)
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        u.pon(cx + dx, g, cz + dz, "hierba_verde")
                u.arbol(cx, cz, u._azar(("roble", "fresno", "frutal")))
        for _ in range(3):
            ang = r.uniform(0, 2 * math.pi)
            x = int(cx + math.cos(ang) * p["rx"] * 0.75)
            z = int(cz + math.sin(ang) * p["rz"] * 0.75)
            if ok(x, z):
                u.poner_en_calle(x, z, "banco_roble", facing=cardinal(cx - x, cz - z))
        if r.random() < 0.6:
            ang = r.uniform(0, 2 * math.pi)
            x = int(cx + math.cos(ang) * p["rx"] * 0.6)
            z = int(cz + math.sin(ang) * p["rz"] * 0.6)
            if ok(x, z):
                u.farola(x, z)


def puesto(u, x, z, color, ok):
    """Un puesto del mercado (3 x 2 con el mostrador de mesas y el genero encima, los cuatro palos y el toldo de 4 x 3), si
    cabe; mirando al azar."""
    r = u.r
    f = u._azar(tuple(DIRS4))
    fx, fz = DIRS4[f]
    lx, lz = -fz, fx                      # a lo largo del mostrador
    cel = [(x + lx * i + fx * j, z + lz * i + fz * j) for i in (-1, 0, 1) for j in (0, -1)]
    techo = [(x + lx * i + fx * j, z + lz * i + fz * j) for i in (-2, -1, 0, 1, 2) for j in (1, 0, -1)]
    if not all(ok(a, b) for (a, b) in techo):
        return False
    g = u.suelo(x, z)
    genero = u._azar((("cesta", "sacos", "cesta"), ("frascos", "cesta", "caja_pescado"), ("sacos", "sacos", "cesta"),
                      ("caja_pescado", "caja_pescado", "frascos"), ("monedas", "frascos", "velas_derretidas")))
    for i in (-1, 0, 1):
        a, b = x + lx * i, z + lz * i
        u.pon(a, g + 1, b, "mesa_roble")
        it = genero[i + 1]
        u.pon(a, g + 2, b, it, **({"facing": f} if it in ("cesta", "sacos", "frascos", "caja_pescado") else {}))
        if i != 0 and r.random() < 0.7:
            bb = u._azar(("caja", "barril", "caja_vieja"))
            u.pon(a - fx, g + 1, b - fz, bb, **({"axis": "y"} if bb == "barril" else {}))
    for i in (-2, 2):
        for j in (1, -1):
            a, b = x + lx * i + fx * j, z + lz * i + fz * j
            for y in (g + 1, g + 2, g + 3):
                u.pon(a, y, b, "madera_negra_valla")
    for (a, b) in techo:
        u.pon(a, g + 4, b, f"toldo_{color}", facing=f)
        u.uso[a - u.X0, b - u.Z0] = COSA
    return True


def escombros_calle(u):
    """Junto a las casas hundidas, lo que se ha caido a la calle: un monton pequeno de sillares y losas delante."""
    r = u.r
    for c in u.casas:
        if c.ruina < 3:
            continue
        a = int(r.integers(1, c.W - 1))
        # (parte 12c) no delante de la puerta
        puertas = range(c.a_puerta - 2, c.a_puerta + c.ancho_puerta + 2)
        if a in puertas:
            libres_ = [aa for aa in range(1, c.W - 1) if aa not in puertas]
            if not libres_:
                continue
            a = libres_[int(r.integers(0, len(libres_)))]
        x, z = c.xz(a, -2)
        if not u.dentro(x, z):
            continue
        i, j = u.i(x, z)
        if u.uso[i, j] not in (CALLE, PLAZA):
            continue
        g = u.suelo(x, z)
        piedras = [b for b, _ in c.pd["muro"]]
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                xx, zz = x + dx, z + dz
                if not u.dentro(xx, zz) or u.uso[xx - u.X0, zz - u.Z0] not in (CALLE, PLAZA):
                    continue
                if not u.libre(xx, g + 1, zz):
                    continue
                if (dx, dz) == (0, 0) and r.random() < 0.8:
                    u.pon(xx, g + 1, zz, piedras[int(r.integers(0, len(piedras)))])
                elif r.random() < 0.55:
                    u.pon(xx, g + 1, zz, piedras[int(r.integers(0, len(piedras)))] + "_losa", type="bottom",
                          waterlogged="false")


def arco_paso(mv, esquina, facing, ancho, filas, fondo, r_piedra, r_moldura):
    """Un paso abovedado de `ancho` bloques (1 a 3) y `fondo` de largo: la boveda apuntada que arranca abajo del lienzo (`filas`
    de alto) y, en las dos bocas, la moldura del arco (una banda de piedra labrada que sale 2 pixeles de la cara). El lienzo
    mira al norte (su frente, z = 0) y se gira a `facing`; `esquina`: la de abajo (la x, y, z mas pequenas, ya girado)."""
    R = T.R
    L = T.Lienzo(ancho, filas, fondo, fondo=0)
    X, Y, Z = L.rejilla()
    span = ancho * R
    radio = span * 0.92
    ca, cb = span - radio, radio
    dentro = ((X - ca) ** 2 + Y ** 2 <= radio ** 2) & ((X - cb) ** 2 + Y ** 2 <= radio ** 2) & (X > 0) & (X < span)
    L.v[~dentro] = r_piedra
    # la moldura de las bocas: lo de cerca del borde del arco, en los 3 pixeles de delante y de detras, y lo demas de la
    # cara metido 2
    from scipy import ndimage
    plano = dentro[:, :, 0]
    dist = ndimage.distance_transform_edt(~plano)
    banda = (dist > 0) & (dist <= 3.2)
    for zz in list(range(0, 3)) + list(range(fondo * R - 3, fondo * R)):
        capa = L.v[:, :, zz]
        cara = zz < 2 or zz >= fondo * R - 2
        capa[banda] = r_moldura
        if cara:
            capa[~plano & ~banda] = 0
        L.v[:, :, zz] = capa
    mv.pieza(L, esquina, facing=facing)


def pasadizos(u, prob=0.6):
    """Los pasadizos (respuesta 18: "pasadizos y arcos"): entre dos casas seguidas de la misma calle, con las fachadas en la
    misma linea y un hueco de 1 a 3 entre ellas que lleva a lo de detras, el hueco se cubre con una boveda apuntada (las bocas
    con su arco y su moldura) y por encima un cuerpo de piedra hasta el alero de la mas baja, con una ventana."""
    r = u.r
    hechos = 0
    lotes = u.lotes
    for n in range(len(lotes) - 1):
        A, B = lotes[n], lotes[n + 1]
        if A.get("grupo") != B.get("grupo") or A["cara"] != B["cara"] or r.random() > prob:
            continue
        ca, cb = u.casas[n], u.casas[n + 1]
        if ca.S != cb.S or ca.ruina >= 3 or cb.ruina >= 3:
            continue
        mA = A["marco"]
        # el hueco: entre la columna de la derecha de A y la a = 0 de B (si B va a la derecha) o entre la a = 0 de A y la de
        # la derecha de B (si va a la izquierda), con las dos fachadas en la misma fila (v = 0 de A)
        a0, v0 = mA.local(*B["marco"].xz(0, 0))
        a1, v1 = mA.local(*B["marco"].xz(B["W"] - 1, 0))
        if v0 != 0 or v1 != 0:
            continue
        if a0 > A["W"] - 1:
            cols = list(range(A["W"], a0))
        elif a1 < 0:
            cols = list(range(a1 + 1, 0))
        else:
            continue
        if not 1 <= len(cols) <= 3:
            continue
        gap = [mA.xz(a, 0) for a in cols]
        fondo = min(A["F"], B["F"]) - 2
        if fondo < 4:
            continue
        # todo el hueco libre (no casa) y lo de detras, patio o calle
        celdas = [mA.xz(a, v) for a in cols for v in range(0, fondo)]
        if any(not u.dentro(x, z) or u.uso[x - u.X0, z - u.Z0] in (CASA, COSA) for (x, z) in celdas):
            continue
        S = ca.S
        filas = 2 if len(gap) <= 2 else 3
        tope = min(ca.cima_muro, cb.cima_muro)
        piedras = [b for b, _ in ca.pd["muro"]]
        # el suelo enlosado y el aire del paso
        for (x, z) in celdas:
            u.pon(x, S, z, "losas_puerto")
            for y in range(S + 1, S + 4):
                u.pon(x, y, z, "minecraft:air")
            for y in range(S + 4 + filas, tope + 1):
                if "_tejado[" in u.que(x, y, z) or "_chapitel[" in u.que(x, y, z):
                    continue       # (parte 12b: el alero que vuela sobre el paso se queda entero)
                u.pon(x, y, z, piedras[int(r.integers(0, len(piedras)))] if y < tope else ca.pd["labrada"])
            i, j = u.i(x, z)
            u.uso[i, j] = PLAZA
            u.ysuelo[i, j] = S
        # la boveda: el lienzo de ancho x filas x fondo con su frente a la calle
        xs = [x for (x, z) in celdas]
        zs = [z for (x, z) in celdas]
        arco_paso(u.mv, (min(xs), S + 4, min(zs)), ca.lienzo_facing(), len(gap), filas, fondo, ca.pd["r_muro"],
                  ca.pd["r_labrada"])
        # una ventana en el cuerpo de arriba, a la calle
        yv = S + 4 + filas + 2
        if yv < tope - 1:
            x, z = mA.xz(cols[len(cols) // 2], 0)
            u.pon(x, yv, z, "ventana_rombos", facing=ca.d("fuera"), encendida="false")
        hechos += 1
        u.pasos = getattr(u, "pasos", []) + [(mA.xz(cols[len(cols) // 2], 0), ca.d("fuera"), S)]
    return hechos


def cercas(u, prob=0.7):
    """Las vallas de troncos torcidos (respuestas 24 y 25) por el borde de los patios que da a una calle o a una plaza, con un
    hueco de entrada."""
    r = u.r
    n = 0
    for comp in getattr(u, "patios", []):
        if r.random() > prob:
            continue
        borde = []
        for (i, j) in comp:
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = i + di, j + dj
                if 0 <= a < u.w and 0 <= b < u.h and u.uso[a, b] in (CALLE, PLAZA):
                    borde.append((i, j))
                    break
        if len(borde) < 3:
            continue
        hueco = borde[int(r.integers(0, len(borde)))]
        for (i, j) in borde:
            if abs(i - hueco[0]) + abs(j - hueco[1]) <= 1:
                continue
            x, z = i + u.X0, j + u.Z0
            g = u.suelo(x, z)
            if u.libre(x, g + 1, z):
                u.pon(x, g + 1, z, "valla_troncos" if r.random() < 0.85 else "valla_troncos_muerta")
                n += 1
    return n
