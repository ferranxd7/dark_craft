"""Los barcos de la Ciudad Portuaria, hechos de nuevo (parte 11a; respuestas 1 a 9 del formulario de 40 del 2-12-2026: "hechos
en Blender pero estilo Minecraft", "nada de ventanas levitando ni vallas sin sentido: cada cosa con su pieza", "meciendose y
alguno navegando", "se sube solo a la cubierta", "como ahora, unos 11", "maximo detalle").

Cada barco es un **modelo de voxeles de 1/8 de bloque** (`RES`) con las texturas de los bloques del mod (128 x 128): el casco
con su forma (la proa lanzada, la panza, el espejo de popa; a 1/4 de bloque), las cintas que sobresalen, la franja pintada con
las portas (unas abiertas, con su canon de bronce), la borda roja por dentro, los castillos con sus mamparos, puertas y
ventanucos metidos en la pared, la galeria de popa (ventanas emplomadas en el espejo, el balcon de balaustres, el escudo, los
faroles, las garitas), el espolon con su enjaretado y el mascaron, las mesas de guarnicion con sus vigotas, las cofas, las
vergas, las anclas, el bote, el cabrestante, la campana, la rueda... Lo que no es rigido va aparte, como en la parte 10w: los
palos inclinados (el baupres, las entenas), las cuerdas (los obenques con sus flechates, los estayes, las escotas) y las velas
(que se hinchan) y las banderas (que ondean: las texturas animadas de los bloques).

El mismo guion vale para dos cosas:
- `python3 tools/blender/barcos3d.py [--guardar] [--solo galeon,...]`: hace los modelos y escribe lo que lee el juego en
  `src/main/resources/darkcraft/barcos/`: `<nombre>.barco` (gzip, "DCB2": la paleta —textura, capa, si reluce, la veta— y, en
  tres detalles —1/8, 1/4 y 1/2 de bloque—, las caras ya juntadas: lado, material, esquina y tamano en voxeles), `<nombre>.txt`
  (el pivote, como se mece, la caja, los palos sueltos, las cuerdas —con su detalle— y las velas) y `<nombre>.casco` (el casco
  invisible: cada celda con choque, desde el ancla);
- en Blender (`tools/blender/ver_barco.py` lo baja de GitHub y lo ejecuta): arma el barco con sus texturas para verlo.

Ejes del modelo: x al este (estribor), y arriba, z al sur (la popa); la proa mira al norte (-z). El ancla es la celda (0, 0, 0),
la de encima de la cubierta principal; la linea de en medio del barco en x = 0,5. En Blender, (x, y, z) -> (x, -z, y).
"""
import gzip
import math
import os
import struct
import sys
import time

import numpy as np

RES = 8
try:
    AQUI = os.path.dirname(os.path.abspath(__file__))
except NameError:                 # dentro de Blender (exec): no hay __file__
    AQUI = os.getcwd()
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
BARCOS = os.path.join(RAIZ, "src", "main", "resources", "darkcraft", "barcos")
DISENOS = ("galeon", "carabela", "barca", "bote", "galeon_armando", "galeon_obra")   # el orden de Barcos.DISENOS
LADOS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))   # +x, -x, +y, -y, +z, -z
EJES = {0: (2, 1), 1: (2, 1), 2: (2, 0), 3: (2, 0), 4: (0, 1), 5: (0, 1)}       # los ejes (u, v) de la cara de cada lado

# los materiales: nombre -> (textura, capa —0 solido, 1 recorte, 2 translucido—, reluce, veta, veta de la textura)
# la veta: el eje del mundo que sigue la veta de la madera (o None); la de la textura: "u" (tablas tumbadas) o "v" (de pie)
MAT = {
    "casco": ("darkcraft:barco/tablas_negras", 0, 0, "z", "u"),
    "relleno": ("darkcraft:barco/tablas_negras", 0, 0, "z", "u"),
    "cinta": ("darkcraft:barco/tablas_cinta", 0, 0, "z", "u"),
    "cubierta": ("darkcraft:barco/tablas_cubierta", 0, 0, "z", "u"),
    "azul": ("darkcraft:barco/tablas_azules", 0, 0, "z", "u"),
    "rojo": ("darkcraft:barco/tablas_rojas", 0, 0, "z", "u"),
    "verde": ("darkcraft:barco/tablas_verdes", 0, 0, "z", "u"),
    "negro": ("darkcraft:barco/tablas_negras", 0, 0, "z", "u"),
    "negro_x": ("darkcraft:barco/tablas_negras", 0, 0, "x", "u"),
    "negro_y": ("darkcraft:barco/tablas_negras", 0, 0, "y", "u"),
    "negro_z": ("darkcraft:barco/tablas_negras", 0, 0, "z", "u"),
    "roble": ("darkcraft:block/madera_roble", 0, 0, "z", "u"),
    "roble_x": ("darkcraft:block/madera_roble", 0, 0, "x", "u"),
    "roble_y": ("darkcraft:block/madera_roble", 0, 0, "y", "u"),
    "roble_z": ("darkcraft:block/madera_roble", 0, 0, "z", "u"),
    "oro": ("darkcraft:block/oro_liso", 0, 0, None, "u"),
    "oro_tallado": ("darkcraft:barco/oro_viejo", 0, 0, None, "u"),
    "hierro": ("darkcraft:block/hierro_forjado", 0, 0, None, "u"),
    "bronce": ("darkcraft:block/bronce_liso", 0, 0, None, "u"),
    "vidrio": ("darkcraft:block/ventana_vidrio", 0, 0, None, "u"),
    "farol": ("darkcraft:block/ventana_vidrio_luz", 0, 1, None, "u"),
    "palo": ("darkcraft:block/viga_negra_lado", 0, 0, "y", "v"),
    "palo_x": ("darkcraft:block/viga_negra_lado", 0, 0, "x", "v"),
    "palo_z": ("darkcraft:block/viga_negra_lado", 0, 0, "z", "v"),
    "cuerda": ("darkcraft:block/cuerda_trenzada", 0, 0, None, "u"),
    "lona": ("darkcraft:block/lino", 0, 0, None, "u"),
    "red": ("darkcraft:block/cuerda_trenzada", 0, 0, None, "u"),
    "pescado": ("darkcraft:block/bronce_liso", 0, 0, None, "u"),
}
VIGA = "darkcraft:block/viga_negra_lado"
CUERDA = "darkcraft:block/cuerda_trenzada"
LONA = "darkcraft:block/lino"
GALLARDETE = "darkcraft:block/gallardete_puerto"
ESTANDARTE_ARRIBA = "darkcraft:block/estandarte_puerto_arriba"
ESTANDARTE_ABAJO = "darkcraft:block/estandarte_puerto_abajo"
T = 1 / RES


# ------------------------------------------------------------------------------------------------------------- el modelo
class Modelo:
    """Un barco: la rejilla de voxeles (de `x0` a `x1`, etc., en bloques desde el ancla), su paleta y lo que va aparte."""

    def __init__(self, nombre, x0, x1, y0, y1, z0, z1):
        self.nombre = nombre
        self.x0, self.y0, self.z0 = x0, y0, z0
        self.x1, self.y1, self.z1 = x1, y1, z1
        self.nx, self.ny, self.nz = (x1 - x0) * RES, (y1 - y0) * RES, (z1 - z0) * RES
        self.v = np.zeros((self.nx, self.ny, self.nz), np.uint8)
        self.pal = ["aire"]
        self.X = (x0 + (np.arange(self.nx) + 0.5) / RES)[:, None, None]
        self.Y = (y0 + (np.arange(self.ny) + 0.5) / RES)[None, :, None]
        self.Z = (z0 + (np.arange(self.nz) + 0.5) / RES)[None, None, :]
        self.palos, self.cuerdas, self.velas = [], [], []
        self.escaleras = []           # (x, y, z, hacia donde sube): las celdas de escalera del casco invisible
        self.luces = []               # las celdas de los faroles (la luz en el mundo)
        self.pivote = (0.5, -3.1, 0.5)
        self.mece = (1.5, 0.5, 0.06, 7.0)
        self.tope = 8                 # por encima, sin casco invisible
        self.borda = 1                # la y de lo de arriba de la borda junto a la pasarela
        self.costado = 5              # de la linea de en medio a lo de fuera de la borda, junto a la pasarela

    def m(self, nombre):
        if nombre is None:
            return 0
        if nombre not in self.pal:
            if nombre not in MAT:
                raise KeyError(nombre)
            self.pal.append(nombre)
        return self.pal.index(nombre)

    def _i(self, a, eje):
        o = (self.x0, self.y0, self.z0)[eje]
        n = (self.nx, self.ny, self.nz)[eje]
        return int(np.clip(round((a - o) * RES), 0, n))

    def _region(self, x0, x1, y0, y1, z0, z1):
        i0, i1 = sorted((self._i(x0, 0), self._i(x1, 0)))
        j0, j1 = sorted((self._i(y0, 1), self._i(y1, 1)))
        k0, k1 = sorted((self._i(z0, 2), self._i(z1, 2)))
        return (slice(i0, i1), slice(j0, j1), slice(k0, k1)), self.X[i0:i1], self.Y[:, j0:j1], self.Z[:, :, k0:k1]

    def caja(self, x0, y0, z0, x1, y1, z1, mat):
        """Una caja (en bloques; se ajusta a los voxeles)."""
        sl, _, _, _ = self._region(x0, x1, y0, y1, z0, z1)
        self.v[sl] = self.m(mat)

    def forma(self, caja, f, mat, solo_en=None):
        """Pone `mat` donde f(X, Y, Z) en la caja (x0, x1, y0, y1, z0, z1); con `solo_en`, solo sobre esos materiales."""
        sl, X, Y, Z = self._region(*caja)
        sub = self.v[sl]
        k = np.broadcast_to(f(X, Y, Z), sub.shape)
        if solo_en is not None:
            ids = [self.pal.index(d) for d in solo_en if d in self.pal]
            k = k & np.isin(sub, ids)
        sub[k] = self.m(mat)

    def pon(self, mask, mat):
        self.v[np.broadcast_to(mask, self.v.shape)] = self.m(mat)

    # formas
    def cilindro(self, cx, cz, y0, y1, r0, r1=None, mat="palo", octo=True):
        """Un cilindro de pie (ochavado si `octo`), de radio r0 abajo a r1 arriba."""
        r1 = r0 if r1 is None else r1
        rm = max(r0, r1)

        def f(X, Y, Z):
            t = np.clip((Y - y0) / max(y1 - y0, 1e-6), 0, 1)
            r = r0 + (r1 - r0) * t
            dx, dz = np.abs(X - cx), np.abs(Z - cz)
            if octo:
                return (dx <= r) & (dz <= r) & (dx + dz <= r * 1.42)
            return dx * dx + dz * dz <= r * r
        self.forma((cx - rm - T, cx + rm + T, y0, y1, cz - rm - T, cz + rm + T), f, mat)

    def cilindro_x(self, cy, cz, x0, x1, r, mat):
        self.forma((x0, x1, cy - r - T, cy + r + T, cz - r - T, cz + r + T),
                   lambda X, Y, Z: (Y - cy) ** 2 + (Z - cz) ** 2 <= r * r, mat)

    def cilindro_z(self, cx, cy, z0, z1, r, mat):
        self.forma((cx - r - T, cx + r + T, cy - r - T, cy + r + T, z0, z1),
                   lambda X, Y, Z: (X - cx) ** 2 + (Y - cy) ** 2 <= r * r, mat)

    def elipsoide(self, c, r, mat, solo_arriba=None):
        def f(X, Y, Z):
            k = ((X - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2 <= 1
            if solo_arriba is not None:
                k = k & (Y >= solo_arriba)
            return k
        self.forma((c[0] - r[0] - T, c[0] + r[0] + T, c[1] - r[1] - T, c[1] + r[1] + T, c[2] - r[2] - T, c[2] + r[2] + T),
                   f, mat)

    def barra(self, a, b, r, mat):
        """Una barra recta (de voxeles) de a a b, de radio r."""
        a, b = np.array(a, float), np.array(b, float)
        lo, hi = np.minimum(a, b) - r - T, np.maximum(a, b) + r + T
        d = b - a
        L2 = max(float(d @ d), 1e-9)

        def f(X, Y, Z):
            t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / L2, 0, 1)
            px, py, pz = a[0] + d[0] * t - X, a[1] + d[1] * t - Y, a[2] + d[2] * t - Z
            return px * px + py * py + pz * pz <= r * r
        self.forma((lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), f, mat)

    # lo que va aparte
    def palo(self, a, b, r, tex=VIGA):
        self.palos.append((a, b, r, tex))

    def cuerda(self, a, b, r=0.03, tex=CUERDA, detalle=0):
        """Una cuerda; `detalle`: 0 se ve siempre, 1 de cerca y a media distancia, 2 solo de cerca."""
        self.cuerdas.append((a, b, r, tex, detalle))

    def vela(self, c00, c10, c01, c11, comba, n, tex=LONA, modo=0, emblema=None):
        """Una vela (o una bandera): las cuatro esquinas (arriba a la izquierda, arriba a la derecha, abajo...), lo que se
        hincha hacia `n`; `modo` 0 la textura se repite cada bloque, 1 entera en toda la vela; `emblema`, otra textura entera
        encima (con transparencia)."""
        self.velas.append((c00, c10, c01, c11, comba, n, tex, modo, emblema))


# --------------------------------------------------------------------------------------------------------- la forma del casco
class Forma:
    """La forma del casco: la mitad del ancho `hw(y, z)` (vectorizada): la proa afilada y lanzada, la popa con su espejo, la
    panza redonda hasta la quilla y el recogimiento (poco) por encima del agua."""

    def __init__(self, manga, proa, popa, agua, quilla, lanzamiento=4.0, entrada=0.38, salida=0.72, espejo=0.68,
                 recoge=0.025, panza=0.55, popa_baja=1.3, escalones=None):
        self.manga, self.proa, self.popa, self.agua, self.quilla = manga, proa, popa, agua, quilla
        self.lanzamiento, self.entrada, self.salida, self.espejo = lanzamiento, entrada, salida, espejo
        self.recoge, self.panza, self.popa_baja = recoge, panza, popa_baja
        # (11a, build 114: el recogimiento seguido, a 1/4 de bloque, hacia escalones en cada fila: el costado se veia
        # roto. Con `escalones` —las alturas de las cintas y molduras— el costado es recto entre una y otra y se mete un
        # cuarto de bloque, en medio del barco, justo encima de cada una: la cinta tapa el escalon)
        self.escalones = sorted(escalones) if escalones else None

    def z_proa(self, y):
        t = np.clip((np.asarray(y, float) - self.quilla) / (2.0 - self.quilla), 0.0, 1.0)
        return self.proa - self.lanzamiento * t ** 1.6

    def z_popa(self, y):
        corte = self.quilla + 2.5
        y = np.asarray(y, float)
        return np.where(y > corte, self.popa, self.popa - (corte - y) * self.popa_baja)

    def hw(self, Y, Z):
        Y, Z = np.broadcast_arrays(np.asarray(Y, float), np.asarray(Z, float))
        zb, zs = self.z_proa(Y), self.z_popa(Y)
        u = (Z - zb) / np.maximum(zs - zb, 1e-6)
        f = np.where(u < self.entrada, 1 - np.clip(1 - u / self.entrada, 0, 1) ** 2.2,
                     np.where(u < self.salida, 1.0,
                              1 - (1 - self.espejo) * np.clip((u - self.salida) / (1 - self.salida), 0, 1) ** 2))
        if self.escalones:
            pasos = np.zeros_like(Y)
            for e in self.escalones:
                pasos = pasos + (Y >= e)
            arriba = 1 - (0.25 / self.manga) * pasos
        else:
            arriba = 1 - self.recoge * (Y - self.agua)
        g = np.where(Y < self.agua, np.clip((Y - self.quilla) / (self.agua - self.quilla), 0, 1) ** self.panza, arriba)
        out = self.manga * f * np.maximum(g, 0.0)
        return np.where((Z < zb) | (Z > zs) | (Y < self.quilla), 0.0, out)

    def ancho(self, y, z):
        return float(self.hw(np.array(y), np.array(z)))


def _ero_xz(a):
    e = a.copy()
    e[1:, :, :] &= a[:-1, :, :]
    e[:-1, :, :] &= a[1:, :, :]
    e[:, :, 1:] &= a[:, :, :-1]
    e[:, :, :-1] &= a[:, :, 1:]
    e[0, :, :] = e[-1, :, :] = False
    e[:, :, 0] = e[:, :, -1] = False
    return e


def _ero_3d(a):
    e = _ero_xz(a)
    e[:, 1:, :] &= a[:, :-1, :]
    e[:, :-1, :] &= a[:, 1:, :]
    e[:, 0, :] = e[:, -1, :] = False
    return e


def hacer_casco(M, F, cubierta, borda, franjas, interior="rojo", q=4):
    """El casco (la forma a 1/`q` de bloque): por debajo de la cubierta `cubierta(z)` macizo, la cubierta de tablas, la
    borda de dos voxeles por el borde de la forma hasta `borda(z)` (fuera la pintura, dentro `interior`, arriba la regala) y
    la piel de fuera con las franjas (lista de (y0, y1, material) de abajo arriba). Devuelve (dentro, forma)."""
    # por debajo del agua, a 1/2 de bloque (casi no se ve y son la mitad de las caras del casco)
    qq = np.where(M.Y < F.agua - 0.75, 2, q)
    Xq = (np.floor(M.X * qq) + 0.5) / qq
    Yq = (np.floor(M.Y * qq) + 0.5) / qq
    Zq = (np.floor(M.Z * qq) + 0.5) / qq
    hw = F.hw(Yq, Zq)
    forma = np.abs(Xq - 0.5) <= hw
    B = borda(Zq)
    D = cubierta(Zq)
    dentro = forma & (Yq < B)
    f1 = _ero_xz(forma)
    f2 = _ero_xz(f1)
    bajo = M.Y < D - 0.25
    expuesto = dentro & ~_ero_3d(dentro)
    M.pon(dentro & bajo, "relleno")
    M.pon(dentro & ~bajo & (M.Y < D) & f2, "cubierta")
    pared = dentro & ~bajo & ~f2
    M.pon(pared & f1, interior)
    piel = dentro & (~f1 | (expuesto & bajo))
    M.pon(piel, "casco")
    for (y0, y1, mat) in franjas:
        M.pon(piel & (M.Y >= y0) & (M.Y < y1), mat)
    M.pon(pared & (M.Y >= B - T), "negro")
    return dentro, forma


def sobresale(M, dentro, y0, y1, mat, zmin=-1e9, zmax=1e9):
    """Un voxel por fuera del casco (por todo el contorno, tambien en la proa y en la popa) entre y0 e y1 y solo donde hay
    casco a esa altura: las cintas y las molduras."""
    fuera = np.zeros_like(dentro)
    fuera[1:, :, :] |= dentro[:-1, :, :]
    fuera[:-1, :, :] |= dentro[1:, :, :]
    fuera[:, :, 1:] |= dentro[:, :, :-1]
    fuera[:, :, :-1] |= dentro[:, :, 1:]
    fuera &= ~dentro
    M.pon(fuera & (M.Y >= y0) & (M.Y < y1) & (M.Z >= zmin) & (M.Z < zmax) & (M.v == 0), mat)


def escalera(M, x, y, z, hacia, mat="cubierta"):
    """Una escalera de un bloque (la celda x, y, z) que sube hacia `hacia` ('north' -z, 'south' +z): la mitad de abajo entera,
    la de arriba en el lado alto y un canto oscuro en cada peldano. Apunta la celda para el casco invisible."""
    zlo, zhi = (z + 0.5, z + 1) if hacia == "south" else (z, z + 0.5)
    M.caja(x, y, z, x + 1, y + 0.5, z + 1, mat)
    M.caja(x, y + 0.5, zlo, x + 1, y + 1, zhi, mat)
    zc = z if hacia == "south" else z + 1 - T
    M.caja(x, y + 0.5 - T, zc, x + 1, y + 0.5, zc + T, "negro")
    zc2 = z + 0.5 if hacia == "south" else z + 0.5 - T
    M.caja(x, y + 1 - T, zc2, x + 1, y + 1, zc2 + T, "negro")
    M.escaleras.append((x, y, z, hacia))


# ------------------------------------------------------------------------------------------------------------- piezas
def farol(M, cx, y0, cz, alto=0.875, r=0.19):
    """Un farol: el pie, la jaula de oro con el vidrio que reluce y el sombrerete con su remate."""
    M.cilindro(cx, cz, y0, y0 + T, r + 0.04, mat="oro")
    M.cilindro(cx, cz, y0 + T, y0 + alto - 2 * T, r, mat="farol")
    for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        M.caja(cx + dx * r - T / 2, y0 + T, cz + dz * r - T / 2, cx + dx * r + T / 2, y0 + alto - 2 * T,
               cz + dz * r + T / 2, "oro")
    M.cilindro(cx, cz, y0 + alto - 2 * T, y0 + alto, r + 0.06, r * 0.4, mat="oro")
    M.cilindro(cx, cz, y0 + alto, y0 + alto + 2 * T, 0.05, mat="oro")
    M.luces.append((math.floor(cx), math.floor(y0), math.floor(cz)))


def barril(M, cx, y0, cz, alto=0.875, r=0.3):
    M.cilindro(cx, cz, y0, y0 + alto, r, mat="roble_y", octo=False)
    M.cilindro(cx, cz, y0 + alto * 0.3, y0 + alto * 0.7, r + 0.04, mat="roble_y", octo=False)
    M.cilindro(cx, cz, y0 + alto - T, y0 + alto, r - T, mat="roble", octo=False)
    for h in (0.12, alto - 0.2):
        M.cilindro(cx, cz, y0 + h, y0 + h + T, r + 0.045, mat="hierro", octo=False)


def rollo(M, cx, y0, cz, r=0.36):
    """Un rollo de cuerda en el suelo."""
    def f(X, Y, Z):
        d = np.sqrt((X - cx) ** 2 + (Z - cz) ** 2)
        return (d <= r) & (d >= r * 0.4) & (Y < y0 + 0.25 - (d > r * 0.75) * T)
    M.forma((cx - r - T, cx + r + T, y0, y0 + 0.25, cz - r - T, cz + r + T), f, "cuerda")


def ancla(M, cx, ytop, cz):
    """Un ancla colgada del costado (la cana, el cepo de madera, los brazos con sus unas y el arganeo), de hierro."""
    M.caja(cx - T, ytop - 2.4, cz - T, cx + T, ytop, cz + T, "hierro")
    M.caja(cx - T * 1.5, ytop - 0.32, cz - 0.62, cx + T * 1.5, ytop - 0.14, cz + 0.62, "roble_z")
    for s in (-1, 1):
        M.barra((cx, ytop - 2.35, cz), (cx, ytop - 2.0, cz + s * 0.62), 0.07, "hierro")
        M.barra((cx, ytop - 2.0, cz + s * 0.62), (cx, ytop - 1.7, cz + s * 0.66), 0.06, "hierro")
        M.elipsoide((cx, ytop - 1.9, cz + s * 0.66), (0.07, 0.16, 0.13), "hierro")
    M.cilindro(cx, cz, ytop - 0.05, ytop + 0.1, 0.12, mat="hierro")


def balaustrada(M, x0, x1, z0, z1, y0, alto=0.875, paso=3, barra="oro", balaustre="negro"):
    """Una barandilla de balaustres torneados (en la tira x0..x1, z0..z1): la solera, un balaustre cada `paso` voxeles (con su
    panza) y el pasamanos."""
    largo_x = abs(x1 - x0) >= abs(z1 - z0)
    a0, a1 = (min(x0, x1), max(x0, x1)) if largo_x else (min(z0, z1), max(z0, z1))
    b0, b1 = (min(z0, z1), max(z0, z1)) if largo_x else (min(x0, x1), max(x0, x1))
    bc = (b0 + b1) / 2
    n = int(round((a1 - a0) * RES))
    M.caja(x0, y0, z0, x1, y0 + T, z1, balaustre)
    M.caja(x0, y0 + alto - T, z0, x1, y0 + alto, z1, barra)
    for k in range(1, n - 1, paso):
        a = a0 + (k + 0.5) / RES
        for (h0, h1, rr) in ((T, alto * 0.35, 0.05), (alto * 0.35, alto * 0.6, 0.09), (alto * 0.6, alto - T, 0.05)):
            if largo_x:
                M.caja(a - rr, y0 + h0, bc - rr, a + rr, y0 + h1, bc + rr, balaustre)
            else:
                M.caja(bc - rr, y0 + h0, a - rr, bc + rr, y0 + h1, a + rr, balaustre)


def ventana_popa(M, cx, y0, z, ancho, alto, marco="oro"):
    """Una ventana de la galeria de popa en el espejo (z: la cara de fuera, que mira al sur): el marco de oro con su arco de
    medio punto, el vidrio emplomado metido un voxel, el parteluz y el travesano."""
    hw_ = ancho / 2

    def hueco(X, Y, Z):
        r = hw_
        yc = y0 + alto - r
        return (np.abs(X - cx) <= hw_) & (Y >= y0) & ((Y <= yc) | ((X - cx) ** 2 + (Y - yc) ** 2 <= r * r))

    def cerco(X, Y, Z):
        r = hw_ + T
        yc = y0 + alto - hw_
        return (np.abs(X - cx) <= r) & (Y >= y0 - T) & ((Y <= yc) | ((X - cx) ** 2 + (Y - yc) ** 2 <= r * r))
    caja = (cx - hw_ - 2 * T, cx + hw_ + 2 * T, y0 - 2 * T, y0 + alto + 2 * T, z - 3 * T, z + T)
    M.forma(caja, lambda X, Y, Z: cerco(X, Y, Z) & (Z >= z - T) & (Z < z + T), marco)
    M.forma(caja, lambda X, Y, Z: hueco(X, Y, Z) & (Z >= z - T), None)
    M.forma(caja, lambda X, Y, Z: hueco(X, Y, Z) & (Z >= z - 2 * T) & (Z < z - T), "vidrio")
    M.forma(caja, lambda X, Y, Z: hueco(X, Y, Z) & (Z >= z - T) & (Z < z) & (np.abs(X - cx) < T / 2 + 0.01), "negro_y")
    M.forma(caja, lambda X, Y, Z: hueco(X, Y, Z) & (Z >= z - T) & (Z < z) & (np.abs(Y - (y0 + alto * 0.45)) < T / 2 + 0.01),
            "negro_x")


def puerta(M, cx, y0, z, hacia, ancho=1.0, alto=1.75):
    """Una puerta en un mamparo que mira al sur (hacia=+1, la cara en z) o al norte (hacia=-1): el cerco con su arco, las
    tablas de pie metidas un voxel, dos bandas de hierro y la aldaba."""
    zi0, zi1 = (z - T, z) if hacia > 0 else (z, z + T)
    zp0, zp1 = (z - 2 * T, z - T) if hacia > 0 else (z + T, z + 2 * T)
    zc0, zc1 = (z, z + T) if hacia > 0 else (z - T, z)
    hw_ = ancho / 2

    def hueco(X, Y, Z, e=0.0):
        yc = y0 + alto - hw_
        return (np.abs(X - cx) <= hw_ + e) & (Y >= y0) & ((Y <= yc) | ((X - cx) ** 2 + (Y - yc) ** 2 <= (hw_ + e) ** 2))
    caja = (cx - hw_ - 2 * T, cx + hw_ + 2 * T, y0, y0 + alto + 2 * T, min(zp0, zc0), max(zp1, zc1))
    M.forma(caja, lambda X, Y, Z: hueco(X, Y, Z, T) & ~hueco(X, Y, Z) & (Z >= zc0) & (Z < zc1), "negro")
    M.forma(caja, lambda X, Y, Z: hueco(X, Y, Z) & (Z >= zi0) & (Z < zi1), None)
    M.forma(caja, lambda X, Y, Z: hueco(X, Y, Z) & (Z >= zp0) & (Z < zp1), "roble_y")
    for h in (0.3, alto - 0.6):
        M.caja(cx - hw_, y0 + h, zi0, cx + hw_, y0 + h + T, zi1, "hierro")
    M.caja(cx + hw_ - 3 * T, y0 + 0.85, zi0, cx + hw_ - 2 * T, y0 + 1.0, zi1, "oro")


def ventanuco(M, cx, y0, z, hacia, lado=0.5):
    """Un ventanuco en un mamparo: el cerco, el vidrio metido un voxel y la reja en cruz."""
    zi0, zi1 = (z - T, z) if hacia > 0 else (z, z + T)
    zv0, zv1 = (z - 2 * T, z - T) if hacia > 0 else (z + T, z + 2 * T)
    zc0, zc1 = (z, z + T) if hacia > 0 else (z - T, z)
    h = lado / 2
    M.caja(cx - h - T, y0 - T, zc0, cx + h + T, y0 + lado + T, zc1, "oro")
    M.caja(cx - h, y0, zc0, cx + h, y0 + lado, zc1, None)
    M.caja(cx - h, y0, zi0, cx + h, y0 + lado, zi1, None)
    M.caja(cx - h, y0, zv0, cx + h, y0 + lado, zv1, "vidrio")
    M.caja(cx - T / 2, y0, zi0, cx + T / 2, y0 + lado, zi1, "hierro")
    M.caja(cx - h, y0 + h - T / 2, zi0, cx + h, y0 + h + T / 2, zi1, "hierro")


def porta(M, F, z, y0, lado, abierta, x_lado=None):
    """Una porta en el costado (lado +1 estribor, -1 babor): cerrada, la tapa roja con su marco; abierta, el hueco negro, la
    tapa levantada (sale del casco como un tejadillo) y la boca de un canon de bronce."""
    hw_ = F.ancho(y0 + 0.4, z + 0.4)
    xs = 0.5 + lado * hw_
    a, b = (xs - 0.3, xs + 0.2) if lado > 0 else (xs - 0.2, xs + 0.3)
    piel = lambda X, Y, Z: (np.abs(X - 0.5) <= F.hw(Y, Z)) & (np.abs(X - 0.5) > F.hw(Y, Z) - 0.3)  # noqa: E731
    caja = (min(a, b), max(a, b), y0 - T, y0 + 0.75 + T, z - T, z + 0.75 + T)
    M.forma(caja, lambda X, Y, Z: piel(X, Y, Z), "negro")
    if abierta:
        M.forma((min(a, b), max(a, b), y0, y0 + 0.75, z, z + 0.75),
                lambda X, Y, Z: (np.abs(X - 0.5) <= F.hw(Y, Z)) & (np.abs(X - 0.5) > F.hw(Y, Z) - 0.25), None)
        M.forma((min(a, b) - 0.3, max(a, b) + 0.3, y0, y0 + 0.75, z, z + 0.75),
                lambda X, Y, Z: (np.abs(X - 0.5) <= F.hw(Y, Z) - 0.25) & (np.abs(X - 0.5) > F.hw(Y, Z) - 0.375), "negro")
        # la tapa, levantada: sale del casco por encima del hueco
        x_out = xs + lado * 0.55
        M.caja(min(xs, x_out), y0 + 0.75, z, max(xs, x_out), y0 + 0.75 + T, z + 0.75, "rojo")
        # la boca del canon
        M.cilindro_x(y0 + 0.37, z + 0.375, min(xs - lado * 0.3, xs + lado * 0.45), max(xs - lado * 0.3, xs + lado * 0.45),
                     0.17, "bronce")
        M.cilindro_x(y0 + 0.37, z + 0.375, min(xs + lado * 0.32, xs + lado * 0.45), max(xs + lado * 0.32, xs + lado * 0.45),
                     0.21, "bronce")
        M.cilindro_x(y0 + 0.37, z + 0.375, min(xs + lado * 0.38, xs + lado * 0.46), max(xs + lado * 0.38, xs + lado * 0.46),
                     0.09, "negro")
    else:
        M.forma((min(a, b), max(a, b), y0, y0 + 0.75, z, z + 0.75), lambda X, Y, Z: piel(X, Y, Z), "rojo")


def cofa(M, cx, cz, y, r=1.2):
    """La cofa: la plataforma redonda sobre sus baos, el borde y la barandilla de tablas."""
    def disco(rr):
        return lambda X, Y, Z: (X - cx) ** 2 + (Z - cz) ** 2 <= rr * rr
    M.forma((cx - r - T, cx + r + T, y - 0.25, y, cz - r - T, cz + r + T), disco(r), "roble")
    M.forma((cx - r - T, cx + r + T, y - 0.375, y - 0.25, cz - r - T, cz + r + T), disco(r * 0.7), "negro")

    def aro(X, Y, Z):
        d = np.sqrt((X - cx) ** 2 + (Z - cz) ** 2)
        return (d <= r) & (d >= r - 0.13)
    M.forma((cx - r - T, cx + r + T, y, y + 0.5, cz - r - T, cz + r + T), aro, "azul")
    M.forma((cx - r - T, cx + r + T, y + 0.5, y + 0.5 + T, cz - r - T, cz + r + T), aro, "oro")
    M.forma((cx - r - T, cx + r + T, y - 0.5, y - 0.25, cz - r - T, cz + r + T),
            lambda X, Y, Z: ((X - cx) ** 2 + (Z - cz) ** 2 <= (0.45 + (Y - y + 0.5) * 2.5) ** 2), "negro")


def verga(M, cx, y, cz, medio, r=0.14):
    """Una verga de babor a estribor (delante del palo), mas fina en los penoles, con la cruz donde se ata y los estribos."""
    def f(X, Y, Z):
        t = np.abs(X - cx) / medio
        rr = r * (1 - 0.45 * t * t)
        return ((Y - y) ** 2 + (Z - cz) ** 2 <= rr * rr) & (t <= 1)
    M.forma((cx - medio, cx + medio, y - r - T, y + r + T, cz - r - T, cz + r + T), f, "palo_x")
    M.caja(cx - 0.32, y - 0.2, cz - 0.2, cx + 0.32, y + 0.2, cz + 0.22, "negro")
    for s in (-1, 1):
        M.caja(cx + s * medio * 0.98 - T, y - r, cz - T, cx + s * medio * 0.98 + T, y + r, cz + T, "hierro")


LEON = (
    "......MMMM......",
    "....MMMMMMMM....",
    "...MMMMMMMMMM...",
    "..MMMHHHHHMMMM..",
    ".MMHHHHHHHHMMMM.",
    "NHHEHHHHHHHMMMMM",
    "NNHHHHHHHHHMMMMM",
    "NNHHHHHHHHMMMMMM",
    ".DHHHHHHHMMMMMM.",
    "..DDHHHHHBBBBBB.",
    "...DDHHBBBBBBBB.",
    ".....PBBBBBBBBB.",
    "....PPPBBBBBBBB.",
    "...PPPPBBBBBBB..",
    "..PPP..BBBBBBB..",
    ".......BBBBBB...",
)
GRUESO = {"M": (0.34, "oro_tallado"), "H": (0.22, "oro"), "N": (0.11, "oro"), "E": (0.23, "negro"), "D": (0.14, "oro"),
          "B": (0.25, "oro"), "P": (0.09, "oro")}


def mascaron(M, cx, y, z):
    """El mascaron: un leon de oro de perfil (pixel a pixel, `LEON`: la melena tallada, la cabeza, el hocico, los ojos, la
    boca, el pecho y las garras; cada parte con su grueso) mirando adelante (-z); (y, z): la esquina de abajo de atras."""
    filas = len(LEON)
    for r, fila in enumerate(LEON):
        for c, ch in enumerate(fila):
            if ch == ".":
                continue
            g, mat = GRUESO[ch]
            zz = z - (c + 1) * T + (len(fila) - 0) * 0 - (0 if True else 0)
            zz = z - len(fila) * T + c * T
            yy = y + (filas - 1 - r) * T
            if ch == "P":
                for s in (-1, 1):
                    M.caja(cx + s * 0.15 - g, yy, zz, cx + s * 0.15 + g, yy + T, zz + T, mat)
            else:
                M.caja(cx - g, yy, zz, cx + g, yy + T, zz + T, mat)
    # la corona
    M.cilindro(cx, z - len(LEON[0]) * T + 6 * T, y + filas * T, y + filas * T + 0.12, 0.17, mat="oro", octo=False)
    for ang in range(0, 360, 72):
        a = math.radians(ang)
        px, pz = cx + 0.15 * math.cos(a), z - len(LEON[0]) * T + 6 * T + 0.15 * math.sin(a)
        M.caja(px - T / 2, y + filas * T + 0.12, pz - T / 2, px + T / 2, y + filas * T + 0.26, pz + T / 2, "oro")


def escotilla(M, x0, z0, x1, z1, y=0.0):
    """Una escotilla: la brazola y el enjaretado (una reja de listones con los huecos oscuros)."""
    M.caja(x0, y, z0, x1, y + 0.25, z1, "negro")
    M.caja(x0 + T, y + T, z0 + T, x1 - T, y + 0.25, z1 - T, "roble")

    def huecos(X, Y, Z):
        a = np.floor((X - x0) * RES).astype(int) % 3
        b = np.floor((Z - z0) * RES).astype(int) % 3
        return (a == 2) & (b == 2)
    M.forma((x0 + T, x1 - T, y + T, y + 0.25, z0 + T, z1 - T), huecos, None)


def cabrestante(M, cx, cz, y=0.0):
    M.cilindro(cx, cz, y, y + 0.875, 0.42, 0.34, mat="roble_y", octo=False)
    M.cilindro(cx, cz, y + 0.875, y + 1.0, 0.5, mat="negro", octo=False)
    M.cilindro(cx, cz, y, y + 0.125, 0.55, mat="negro", octo=False)
    for ang in (0, 45, 90, 135):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        M.barra((cx - ca * 1.1, y + 0.8, cz - sa * 1.1), (cx + ca * 1.1, y + 0.8, cz + sa * 1.1), 0.05, "roble")


def campana(M, cx, y, cz):
    """La campana del barco bajo su yugo (dos pies y el travesano)."""
    for s in (-1, 1):
        M.caja(cx + s * 0.42 - T, y, cz - T, cx + s * 0.42 + T, y + 1.3, cz + T, "negro_y")
    M.caja(cx - 0.55, y + 1.3, cz - 1.5 * T, cx + 0.55, y + 1.3 + 2 * T, cz + 1.5 * T, "negro_x")
    M.cilindro(cx, cz, y + 0.72, y + 1.26, 0.23, 0.12, mat="bronce", octo=False)
    M.cilindro(cx, cz, y + 0.7, y + 0.78, 0.26, mat="bronce", octo=False)


def rueda(M, cx, y, z):
    """La rueda del timon (de cara a la proa) en su pedestal."""
    M.caja(cx - 0.12, y, z + 0.1, cx + 0.12, y + 0.95, z + 0.4, "roble_y")

    def f(X, Y, Z):
        rr = np.sqrt((X - cx) ** 2 + (Y - (y + 1.2)) ** 2)
        aro = (rr <= 0.62) & (rr >= 0.5)
        cubo = rr <= 0.13
        radios = np.zeros_like(aro)
        for ang in range(0, 180, 45):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            radios = radios | ((np.abs((X - cx) * sa - (Y - (y + 1.2)) * ca) <= 0.05) & (rr <= 0.78))
        return aro | cubo | radios
    M.forma((cx - 0.8, cx + 0.8, y + 0.4, y + 2.0, z - T, z + T), f, "roble")


def bitas(M, cx, cz, y=0.0, ancho=1.2):
    for s in (-1, 1):
        M.caja(cx + s * ancho / 2 - 0.15, y, cz - 0.15, cx + s * ancho / 2 + 0.15, y + 0.9, cz + 0.15, "negro_y")
    M.caja(cx - ancho / 2 - 0.15, y + 0.6, cz - 0.1, cx + ancho / 2 + 0.15, y + 0.75, cz + 0.1, "negro_x")


def bote_sobre_cubierta(M, cx, y, z0, largo=3.9, manga=0.8, pintura="verde"):
    """El bote del barco, boca arriba sobre sus calzos: el casco pintado, la tablazon de dentro y las bancadas."""
    F = Forma(manga=manga, proa=z0, popa=z0 + largo, agua=y + 0.45, quilla=y + 0.125, lanzamiento=0.45, entrada=0.36,
              salida=0.68, espejo=0.55, recoge=0.0, panza=0.7, popa_baja=0.5)
    caja = (cx - manga - T, cx + manga + T, y, y + 0.65, z0 - 0.6, z0 + largo + T)
    dentro = lambda X, Y, Z: (np.abs(X - cx) <= F.hw(Y, Z)) & (Y < y + 0.62)  # noqa: E731
    hueco = lambda X, Y, Z: (np.abs(X - cx) <= F.hw(Y, Z) - 0.13) & (Y >= y + 0.25)  # noqa: E731
    M.forma(caja, dentro, pintura)
    M.forma(caja, lambda X, Y, Z: dentro(X, Y, Z) & (Y >= y + 0.5), "negro")
    M.forma(caja, hueco, None)
    M.forma(caja, lambda X, Y, Z: hueco(X, Y, Z) & (Y < y + 0.25 + T), "roble")
    for f_ in (0.3, 0.55, 0.78):
        zz = z0 + largo * f_
        M.forma(caja, lambda X, Y, Z, zz=zz: (np.abs(X - cx) <= F.hw(Y, Z) - 0.1) & (Z >= zz) & (Z < zz + 0.25)
                & (Y >= y + 0.4) & (Y < y + 0.5), "roble_x")
    for zz in (z0 + 0.7, z0 + largo - 0.9):
        M.caja(cx - 0.65, y - 0.25, zz, cx + 0.65, y + 0.12, zz + 0.25, "negro_x")


def mesa_guarnicion(M, F, zc, yb, lado, n=5, sep=0.55, largo=None):
    """La mesa de guarnicion de un palo (una tabla que sale del costado a la altura de la borda) con sus vigotas; devuelve
    los puntos de abajo de los obenques."""
    hwm = F.ancho(yb, zc)
    xm = 0.5 + lado * (hwm + 0.42)
    za = zc - sep * (n - 1) / 2 - 0.4
    zb = zc + sep * (n - 1) / 2 + 0.4
    xa, xb = sorted((0.5 + lado * (hwm - 0.2), xm + lado * 0.2))
    M.caja(xa, yb - 0.125, za, xb, yb, zb, "negro_z")
    puntos = []
    for k in range(n):
        zz = zc - sep * (n - 1) / 2 + sep * k
        M.cilindro(xm, zz, yb, yb + 0.22, 0.09, mat="negro", octo=False)
        M.barra((xm, yb - 0.1, zz), (xm - lado * 0.05, yb - 1.1, zz), 0.035, "hierro")
        puntos.append((xm, yb + 0.22, zz))
    return puntos


def jarcia_palo(M, F, zc, yb, ytope_bajo, ytope, r_cofa, lado_n=5, cerca=True):
    """Los obenques de un palo a los dos lados (de las mesas de guarnicion a la cofa) con sus flechates, y los de los
    masteleros (del borde de la cofa al tope)."""
    for s in (-1, 1):
        pts = mesa_guarnicion(M, F, zc, yb, s, n=lado_n)
        arriba = (0.5 + s * 0.3, ytope_bajo - 0.5, zc)
        ob = []
        for p in pts:
            M.cuerda(p, arriba, 0.035, detalle=0)
            ob.append((p, arriba))
        for i in range(len(ob) - 1):
            (a1, b1), (a2, b2) = ob[i], ob[i + 1]
            for f in np.arange(0.07, 0.93, 0.055):
                p1 = tuple(a1[c] + (b1[c] - a1[c]) * f for c in range(3))
                p2 = tuple(a2[c] + (b2[c] - a2[c]) * f for c in range(3))
                if math.dist(p1, p2) > 0.06:
                    M.cuerda(p1, p2, 0.018, detalle=2)
        # los de los masteleros
        for k in (-1, 1):
            a = (0.5 + s * (r_cofa - 0.15), ytope_bajo + 0.1, zc + k * 0.45)
            M.cuerda(a, (0.5 + s * 0.12, ytope - 1.0, zc), 0.025, detalle=1)


# -------------------------------------------------------------------------------------------------------------- el galeon
def galeon(velas=True, palos=True):
    """El galeon (38 de largo, 11 de manga): el castillo de proa con el espolon y el mascaron, el combes con la escotilla de
    enjaretado y el bote, el cabrestante, la campana y las escaleras; el alcazar con la rueda y la toldilla con la galeria de
    popa (dos filas de ventanas con su arco, el balcon de balaustres, el escudo de la ciudad, los tres faroles y las dos
    garitas); la franja azul con las portas (unas abiertas, con su canon), las cintas, la borda roja por dentro; tres palos
    con sus cofas y vergas, el baupres, velas cuadras, la latina de la mesana y la cebadera, la jarcia, las anclas y las
    banderas. Sin `velas`, el que se apareja en el astillero; sin `palos`, el casco acabado en la grada (a falta de arbolar)."""
    M = Modelo("galeon" if velas else ("galeon_armando" if palos else "galeon_obra"), -9, 10, -8, 26, -29, 21)
    M.mece = (1.4, 0.45, 0.07, 8.0)
    M.pivote = (0.5, -3.1, 0.5)
    M.tope = 8
    agua, quilla = -3.1, -7.0
    F = Forma(manga=5.6, proa=-14.5, popa=16.5, agua=agua, quilla=quilla, lanzamiento=4.5, espejo=0.70,
              escalones=(-2.0, -0.5, 1.0, 3.0, 6.0))
    PROA, ALCAZAR, TOLDILLA = -11.0, 8.0, 12.0

    def cubierta(Z):
        return np.where(Z < PROA, 3.0, np.where(Z >= TOLDILLA, 6.0, np.where(Z >= ALCAZAR, 3.0, 0.0)))

    def borda(Z):
        return cubierta(Z) + 1.0

    franjas = [(-2.25, -2.0, "cinta"), (-2.0, -0.75, "azul"), (-0.75, -0.5, "cinta"), (-0.5, 30, "azul")]
    dentro, forma = hacer_casco(M, F, cubierta, borda, franjas)
    sobresale(M, dentro, -2.25, -2.0, "cinta")
    sobresale(M, dentro, -0.75, -0.5, "cinta")
    sobresale(M, dentro, 0.875, 1.0, "oro", zmax=ALCAZAR)
    sobresale(M, dentro, 2.875, 3.0, "oro")
    sobresale(M, dentro, 5.875, 6.0, "oro", zmin=TOLDILLA - 1)
    # la quilla, la roda y el codaste
    M.forma((0.3, 0.7, quilla - 0.375, 4.0, -21, F.popa + 0.3),
            lambda X, Y, Z: (np.abs(X - 0.5) <= 0.125) & (
                ((Y < quilla + 0.25) & (Z >= F.proa) & (Z < F.popa))
                | ((Z >= F.z_proa(Y) - 0.25) & (Z < F.z_proa(Y) + 0.25) & (Y >= quilla))
                | ((Z >= F.popa) & (Z < F.popa + 0.25) & (Y >= quilla) & (Y < 1.0))), "casco")
    # el timon, detras del codaste, con sus herrajes
    M.caja(0.375, quilla + 0.2, F.popa + 0.25, 0.625, 1.5, F.popa + 1.1, "negro")
    for yy in np.arange(quilla + 0.8, 1.4, 1.3):
        M.caja(0.3, yy, F.popa, 0.7, yy + T, F.popa + 1.15, "hierro")
    # las portas: siete por banda en la franja azul; la mitad abiertas con su canon
    for i, zz in enumerate((-9.5, -6.5, -3.5, -0.5, 2.5, 5.5, 8.5)):
        for s in (-1, 1):
            porta(M, F, zz, -1.75, s, abierta=(i + (s > 0)) % 2 == 0)
    # --- los mamparos de los castillos (azul con la moldura de oro), sus puertas y ventanucos
    for zf, y0, y1, hacia in ((PROA, 0.0, 3.0, 1), (ALCAZAR, 0.0, 3.0, -1), (TOLDILLA, 3.0, 6.0, -1)):
        z0_, z1_ = (zf - 2 * T, zf) if hacia > 0 else (zf, zf + 2 * T)
        M.forma((-6, 7, y0, y1 - 0.25, z0_, z1_), lambda X, Y, Z: np.ones_like(X * Y * Z, bool), "azul",
                solo_en=("relleno", "casco", "azul", "cinta"))
        M.forma((-6, 7, y1 - 0.375, y1 - 0.25, z0_, z1_), lambda X, Y, Z: np.ones_like(X * Y * Z, bool), "oro",
                solo_en=("azul",))
        puerta(M, 0.5, y0, zf, hacia)
        for xx in (-1.6, 2.6):
            ventanuco(M, xx, y0 + 1.0, zf, hacia)
        # las pilastras de oro a los lados de la puerta
        for xx in (-0.35, 1.35):
            zz0, zz1 = (zf, zf + T) if hacia > 0 else (zf - T, zf)
            M.caja(xx - T, y0, zz0, xx + T, y1 - 0.375, zz1, "oro")
    # las barandillas del frente de los castillos (balaustres), con el hueco de las escaleras
    for zf, yb, hacia in ((PROA, 3.0, 1), (ALCAZAR, 3.0, -1), (TOLDILLA, 6.0, -1)):
        za, zb_ = (zf - 2 * T, zf) if hacia > 0 else (zf, zf + 2 * T)
        hwz = F.ancho(yb + 0.5, zf - 0.2 * hacia)
        for x0_, x1_ in ((0.5 - hwz + 0.25, -3.0), (-2.0, 3.0), (4.0, 0.5 + hwz - 0.25)):
            if x1_ - x0_ > 0.2:
                balaustrada(M, x0_, x1_, za, zb_, yb)
    # las escaleras: al castillo de proa (suben al norte), al alcazar y a la toldilla (al sur), con su zanca
    for x in (-3, 3):
        for k in range(3):
            escalera(M, x, k, -9 - k, "north")
            escalera(M, x, k, 5 + k, "south")
            escalera(M, x, 3 + k, 9 + k, "south")
        M.caja(x, 0, -11, x + 1, 2, -9.5, "negro")
        M.caja(x, 0, 6.5, x + 1, 2, 8, "negro")
        M.caja(x, 3, 10.5, x + 1, 5, 12, "negro")
    # --- la popa: el espejo con la galeria, las ventanas, el balcon, el escudo y los faroles
    zp = F.popa
    for fila, (y0, alto, n) in enumerate(((0.75, 1.3, 4), (3.5, 1.55, 5))):
        hwp = F.ancho(y0 + 0.5, zp - 0.01)
        paso = (2 * hwp - 1.0) / n
        for k_ in range(n):
            cx = 0.5 - hwp + 0.5 + paso * (k_ + 0.5)
            if fila == 1 and k_ == n // 2:
                continue
            ventana_popa(M, cx, y0, zp, paso * 0.6, alto)
    # el escudo de la ciudad en medio de la fila de arriba: el campo azul hundido, la orla de oro que sale, el arbol aureo
    # de oro en relieve y la corona encima
    def escudo(X, Y, Z, e=0.0):
        dx, dy = np.abs(X - 0.5), Y - 3.45
        w = 0.66 - e
        return (dx <= w) & (dy >= e) & (dy <= 1.95 - e) & ((dy >= 0.62) | (dx * dx / (w * w) + (dy - 0.62) ** 2 / 0.38 <= 1))
    M.forma((-0.4, 1.4, 3.3, 5.5, zp, zp + 3 * T), lambda X, Y, Z: escudo(X, Y, Z), "oro")
    M.forma((-0.4, 1.4, 3.3, 5.5, zp + T, zp + 3 * T), lambda X, Y, Z: escudo(X, Y, Z, 2 * T), "azul")
    M.forma((-0.4, 1.4, 3.3, 5.5, zp + 2 * T, zp + 3 * T), lambda X, Y, Z: escudo(X, Y, Z, 2 * T), None)

    def arbol(X, Y, Z):
        tronco = (np.abs(X - 0.5) <= T * (1.0 + (Y < 3.9) * 0.6)) & (Y >= 3.72) & (Y < 4.55)
        raiz = (np.abs(Y - 3.75) < T * 0.6) & (np.abs(X - 0.5) <= 0.32)
        copa = np.zeros_like(tronco)
        for (bx, by, br) in ((0.5, 4.78, 0.3), (0.28, 4.6, 0.19), (0.72, 4.6, 0.19), (0.38, 4.95, 0.17), (0.62, 4.95, 0.17)):
            copa = copa | ((X - bx) ** 2 + (Y - by) ** 2 <= br * br)
        return tronco | raiz | copa
    M.forma((-0.2, 1.2, 3.6, 5.3, zp + T, zp + 3 * T), arbol, "oro")
    M.forma((-0.2, 1.2, 4.6, 5.3, zp + 2 * T, zp + 3 * T),
            lambda X, Y, Z: arbol(X, Y, Z) & ((np.floor(X * RES) + np.floor(Y * RES)) % 3 == 0), "oro_tallado")
    M.forma((-0.1, 1.1, 5.35, 5.85, zp, zp + 2 * T),
            lambda X, Y, Z: (np.abs(X - 0.5) <= 0.42) & (Y < 5.42 + 0.36 * (np.abs(np.sin((X - 0.5) * 9.0)) > 0.55)), "oro")
    # el balcon de la galeria (a la altura del alcazar): el suelo, las mensulas de oro y los balaustres
    hwb = F.ancho(3.5, zp - 0.01)
    M.caja(0.5 - hwb, 2.75, zp, 0.5 + hwb, 3.0, zp + 0.625, "negro_x")
    balaustrada(M, 0.5 - hwb, 0.5 + hwb, zp + 0.5, zp + 0.625, 3.0, alto=0.875)
    for s in (-1, 1):
        x_ = 0.5 + s * hwb
        balaustrada(M, x_ - (T if s > 0 else 0), x_ + (0 if s > 0 else T), zp, zp + 0.625, 3.0, alto=0.875)
    for xx in np.linspace(0.5 - hwb + 0.3, 0.5 + hwb - 0.3, 6):
        M.forma((xx - T, xx + T, 2.0, 2.75, zp, zp + 0.6),
                lambda X, Y, Z: (Z - zp) <= (Y - 2.0) * 0.8 + 0.05, "oro")
    # la cornisa de la galeria y lo de arriba
    M.caja(0.5 - hwb - 0.1, 5.75, zp, 0.5 + hwb + 0.1, 6.0, zp + 0.5, "oro")
    M.caja(0.5 - hwb, 5.5, zp, 0.5 + hwb, 5.75, zp + 0.375, "azul")
    # los faroles de popa, en la regala
    hwt = F.ancho(6.5, zp - 0.2)
    for xx, alto in ((0.5 - hwt + 0.4, 0.875), (0.5, 1.25), (0.5 + hwt - 0.4, 0.875)):
        farol(M, xx, 7.0, zp - 0.125, alto=alto, r=0.19 if alto < 1 else 0.25)
    # las garitas de los lados: cerradas, con sus ventanas, la cupula de oro y el remate
    for s in (-1, 1):
        zc = 14.4
        hwg = F.ancho(4.5, zc)
        xa, xb = sorted((0.5 + s * (hwg - 0.1), 0.5 + s * (hwg + 0.6)))
        xc = (xa + xb) / 2
        M.caja(xa, 3.25, zc - 1.0, xb, 5.75, zc + 1.0, "azul")
        M.caja(xa - T, 3.0, zc - 1.1, xb + T, 3.25, zc + 1.1, "oro")
        M.caja(xa - T, 5.75, zc - 1.1, xb + T, 6.0, zc + 1.1, "oro")
        M.forma((xa - T, xb + T, 2.0, 3.0, zc - 1.0, zc + 1.0),
                lambda X, Y, Z, xc=xc: ((X - xc) / 0.4) ** 2 + ((Y - 3.0) / 1.0) ** 2 + ((Z - zc) / 1.0) ** 2 <= 1, "oro")
        xv = xb - T if s > 0 else xa
        for zz in (zc - 0.65, zc + 0.15):
            M.caja(xv, 3.6, zz, xv + T, 5.3, zz + 0.5, "vidrio")
            M.caja(xv - (T if s < 0 else -T) * 0, 4.4, zz, xv + T, 4.4 + T, zz + 0.5, "oro")
        M.elipsoide((xc, 6.0, zc), (0.4, 0.7, 1.0), "oro", solo_arriba=6.0)
        M.cilindro(xc, zc, 6.6, 7.2, 0.08, mat="oro")
    # --- la proa: el tajamar, el espolon con su enjaretado y sus barandas, el mascaron; las serviolas con las anclas
    zs_ = float(F.z_proa(np.array(3.0)))          # la roda arriba (-19)
    LARGO = 4.4
    zt = zs_ - LARGO                                # la punta del espolon

    def y_taja(Z):                                  # el canto de abajo del tajamar: de la flotacion a la punta
        return -2.8 + 4.3 * np.clip((zs_ - Z) / LARGO, 0, 1) ** 1.6
    M.forma((0.3, 0.7, -3.2, 2.0, zt - 0.2, zs_ + 0.6),
            lambda X, Y, Z: (np.abs(X - 0.5) <= 0.125) & (Z <= zs_ + 0.5) & (Z >= zt)
            & (Y >= y_taja(Z)) & (Y < np.minimum(y_taja(Z) + 0.75, 2.0)), "negro")
    M.forma((0.3, 0.7, -3.2, 2.0, zt - 0.2, zs_ + 0.6),
            lambda X, Y, Z: (np.abs(X - 0.5) <= 0.125) & (Z <= zs_ + 0.5) & (Z >= zt)
            & (np.abs(Y - (y_taja(Z) + 0.06)) < 0.07), "oro")
    # las curvas que sujetan el espolon (dos a cada lado del tajamar)
    for f_ in (0.35, 0.7):
        zz = zs_ - LARGO * f_
        M.forma((0.2, 0.8, -3.0, 2.0, zz - 0.15, zz + 0.15),
                lambda X, Y, Z, zz=zz: (np.abs(X - 0.5) <= 0.19) & (Y >= y_taja(zz) + 0.4) & (Y < 1.75), "negro")

    def espolon(X, Y, Z):
        t = np.clip((zs_ - Z) / LARGO, 0, 1)
        return (np.abs(X - 0.5) <= 1.05 * (1 - t) + 0.2) & (Z >= zt + 0.25) & (Z <= zs_ + 0.4)
    M.forma((-1.0, 2.0, 1.75, 2.0, zt, zs_ + 0.5), espolon, "negro_x")
    M.forma((-1.0, 2.0, 2.0, 2.125, zt, zs_ + 0.5),
            lambda X, Y, Z: espolon(X, Y, Z) & (np.floor(Z * RES).astype(int) % 2 == 0), "roble_x")
    # las barandas del espolon (lisas: dos palos a cada lado, el de arriba dorado) y sus candeleros
    for s in (-1, 1):
        a_ = (0.5 + s * 1.2, 3.55, zs_ + 0.3)
        b_ = (0.5 + s * 0.28, 2.6, zt + 0.35)
        M.palo(a_, b_, 0.06, "darkcraft:block/oro_liso")
        M.palo((0.5 + s * 1.2, 2.85, zs_ + 0.3), (0.5 + s * 0.28, 2.3, zt + 0.35), 0.05, "darkcraft:barco/tablas_negras")
        for f_ in (0.33, 0.66):
            p_ = tuple(a_[c] + (b_[c] - a_[c]) * f_ for c in range(3))
            M.caja(p_[0] - T / 2 - 0.04, 2.125, p_[2] - T / 2 - 0.04, p_[0] + T / 2 + 0.04, p_[1], p_[2] + T / 2 + 0.04,
                   "negro_y")
    # el mascaron: un leon de oro en la punta, sobre el tajamar, mirando adelante
    mascaron(M, 0.5, 1.2, zt + 0.15)
    for s in (-1, 1):
        hwc = F.ancho(3.5, -15.0)
        xc = 0.5 + s * (hwc + 0.7)
        M.caja(min(0.5 + s * hwc, xc + s * 0.2), 3.2, -15.25, max(0.5 + s * hwc, xc + s * 0.2), 3.45, -14.75, "negro_x")
        ancla(M, xc, 3.2, -15.0)
    # --- los palos (con sus zunchos de cuerda), las cofas y las vergas
    PALOS = ((-8.0, 0.0, 13.0, 20.0, 0.36, 1.1), (1.5, 0.0, 15.0, 23.0, 0.42, 1.3), (10.0, 3.0, 13.5, 18.0, 0.28, 0.9))
    if not palos:
        # el casco en la grada: las fogonaduras tapadas con su encerado, sin palos ni jarcia; lo de la cubierta igual
        for (zc, ypie, ycofa, ytope, r, rc) in PALOS:
            M.cilindro(0.5, zc, ypie, ypie + 0.25, r + 0.2, mat="lona")
        escotilla(M, -0.75, -5.75, 1.75, -2.25)
        escotilla(M, -0.5, 3.0, 1.5, 4.25)
        cabrestante(M, 0.5, 5.6)
        bitas(M, 0.5, -9.7)
        campana(M, 0.5, 3.0, -12.4)
        rueda(M, 0.5, 3.0, 8.8)
        M.borda, M.costado = 1, 5
        return M
    for (zc, ypie, ycofa, ytope, r, rc) in PALOS:
        M.cilindro(0.5, zc, ypie - 0.25, ycofa + 0.6, r, r * 0.78)
        M.cilindro(0.5, zc, ycofa - 0.4, ytope, r * 0.6, r * 0.32)
        M.cilindro(0.5, zc, ypie, ypie + 0.3, r + 0.18, r + 0.1, mat="negro")
        for yy in np.arange(ypie + 1.5, ycofa - 1.0, 1.6):
            M.cilindro(0.5, zc, yy, yy + T, r * (1 - 0.22 * (yy - ypie) / (ycofa - ypie)) + 0.04, mat="cuerda")
        cofa(M, 0.5, zc, ycofa, r=rc)
        M.cilindro(0.5, zc, ytope, ytope + 0.25, r * 0.45, 0.08, mat="oro")
        rollo(M, 0.5 - 1.0, ypie, zc + 0.3)
        rollo(M, 0.5 + 1.0, ypie, zc - 0.3)
    VERGAS = [(-8.0, 11.8, 6.6), (-8.0, 18.0, 4.6), (1.5, 13.8, 7.6), (1.5, 21.0, 5.4)]
    for (zc, yv, mv) in VERGAS:
        verga(M, 0.5, yv, zc - 0.42, mv)
    # el baupres (inclinado: aparte) con la verga de la cebadera
    M.palo((0.5, 3.4, -13.0), (0.5, 9.6, -27.5), 0.27)
    M.palo((0.5 - 3.0, 7.4, -23.4), (0.5 + 3.0, 7.4, -23.4), 0.12)
    # la entena de la mesana (latina, inclinada)
    M.palo((0.5, 6.4, 4.8), (0.5, 17.8, 15.6), 0.14)
    # --- las cosas del combes
    escotilla(M, -0.75, -5.75, 1.75, -2.25)
    bote_sobre_cubierta(M, 0.5, 0.375, -6.3, largo=4.0, manga=0.85)
    escotilla(M, -0.5, 3.0, 1.5, 4.25)
    cabrestante(M, 0.5, 5.6)
    bitas(M, 0.5, -9.7)
    campana(M, 0.5, 3.0, -12.4)
    for (xx, zz) in ((-2.4, -10.3), (-1.7, -10.4), (-2.05, -9.75), (3.0, 7.3), (2.3, 7.4), (-1.6, 7.4)):
        barril(M, xx, 0.0, zz)
    rollo(M, 2.6, 0.0, -1.2)
    rollo(M, -1.6, 0.0, 0.8)
    # la rueda del timon, en el alcazar delante de la mesana
    rueda(M, 0.5, 3.0, 8.8)
    # --- la jarcia: las mesas de guarnicion con sus vigotas, los obenques con sus flechates y los de los masteleros
    for (zc, ypie, ycofa, ytope, r, rc) in PALOS:
        yb = ypie + 1.0 if ypie < 1 else ypie + 1.0
        jarcia_palo(M, F, zc, yb - 0.1, ycofa, ytope, rc, lado_n=5 if ypie < 1 else 3)
    # los estayes y contraestayes
    M.cuerda((0.5, 15.0, 1.1), (0.5, 0.4, -7.4), 0.04)
    M.cuerda((0.5, 13.0, -8.4), (0.5, 5.0, -16.0), 0.04)
    M.cuerda((0.5, 19.8, -8.2), (0.5, 9.2, -26.8), 0.03)
    M.cuerda((0.5, 22.6, 1.3), (0.5, 19.6, -7.8), 0.03)
    M.cuerda((0.5, 13.6, 9.8), (0.5, 15.0, 1.9), 0.035)
    M.cuerda((0.5, 17.6, 10.0), (0.5, 21.4, 1.9), 0.025, detalle=1)
    # los amantillos (del penol al tope) y las brazas (del penol hacia popa)
    for (zc, yv, mv) in VERGAS:
        for s in (-1, 1):
            pen = (0.5 + s * mv * 0.97, yv, zc - 0.42)
            ytop = [p for p in PALOS if p[0] == zc][0][3]
            M.cuerda(pen, (0.5 + s * 0.15, ytop - 0.6, zc), 0.025, detalle=1)
            M.cuerda(pen, (0.5 + s * 3.8, 3.0 if zc > 0 else 1.0, zc + 6.0), 0.022, detalle=1)
    # --- las velas: cuadras del trinquete y del mayor (la mayor con el escudo), la latina de la mesana y la cebadera
    if velas:
        for (zc, yv, mv), yb_, emb in zip(VERGAS, (5.4, 13.6, 5.4, 15.6), (None, None, "darkcraft:barco/vela_escudo", None)):
            zv = zc - 0.62
            c00 = (0.5 - mv + 0.25, yv - 0.12, zv)
            c10 = (0.5 + mv - 0.25, yv - 0.12, zv)
            c01 = (0.5 - mv + 0.1, yb_, zv - 0.2)
            c11 = (0.5 + mv - 0.1, yb_, zv - 0.2)
            M.vela(c00, c10, c01, c11, 1.5, (0, 0, -1), emblema=emb)
            M.cuerda(c01, (0.5 - 4.4, 1.0, zc + 3.5), 0.025, detalle=1)
            M.cuerda(c11, (0.5 + 4.4, 1.0, zc + 3.5), 0.025, detalle=1)
        M.vela((0.5, 6.8, 5.3), (0.5, 17.4, 15.2), (0.5, 6.6, 5.5), (0.5, 7.4, 15.9), 0.9, (1, 0, 0))
        M.vela((0.5 - 2.8, 7.3, -23.5), (0.5 + 2.8, 7.3, -23.5), (0.5 - 2.6, 4.4, -23.0), (0.5 + 2.6, 4.4, -23.0), 0.7,
               (0, 0, -1))
    else:
        # sin velas: aferradas en las vergas (un rollo de lona encima de cada una)
        for (zc, yv, mv) in VERGAS:
            M.forma((0.5 - mv, 0.5 + mv, yv, yv + 0.4, zc - 0.85, zc - 0.25),
                    lambda X, Y, Z, yv=yv, zc=zc, mv=mv: ((Y - (yv + 0.15)) ** 2 / 0.04 + (Z - (zc - 0.55)) ** 2 / 0.06 <= 1)
                    & (np.abs(X - 0.5) <= mv * 0.9), "lona")
    # --- las banderas: los gallardetes en los topes y el estandarte de popa en su asta
    for (zc, ypie, ycofa, ytope, r, rc) in PALOS:
        M.vela((0.5, ytope + 0.2, zc), (0.5, ytope + 0.1, zc + 3.2), (0.5, ytope - 0.35, zc), (0.5, ytope - 0.1, zc + 3.2),
               0.0, (1, 0, 0), GALLARDETE, modo=1)
    M.palo((0.5, 6.2, 16.0), (0.5, 13.0, 18.6), 0.06)
    M.palo((-0.35, 12.75, 18.5), (1.35, 12.75, 18.5), 0.04)
    M.vela((-0.3, 12.7, 18.5), (1.3, 12.7, 18.5), (-0.3, 11.1, 18.5), (1.3, 11.1, 18.5), 0.0, (0, 0, 1), ESTANDARTE_ARRIBA,
           modo=1)
    M.vela((-0.3, 11.1, 18.5), (1.3, 11.1, 18.5), (-0.3, 9.5, 18.5), (1.3, 9.5, 18.5), 0.0, (0, 0, 1), ESTANDARTE_ABAJO,
           modo=1)
    M.borda, M.costado = 1, 5
    return M


# -------------------------------------------------------------------------------------------------------------- la carabela
def carabela(velas=True):
    """La carabela (26 de largo): roja con las cintas de caoba, la cubierta corrida con la toldilla a popa (su camara con la
    puerta y los ventanucos, el espejo con tres ventanas y el farol), el baupres, tres palos —el trinquete con su vela
    cuadra y la gavia, el mayor y la mesana con sus latinas—, la jarcia, las anclas y los gallardetes."""
    M = Modelo("carabela", -7, 8, -7, 20, -19, 15)
    M.mece = (1.7, 0.55, 0.08, 7.0)
    M.pivote = (0.5, -2.6, 0.5)
    M.tope = 6
    agua, quilla = -2.6, -5.5
    F = Forma(manga=4.0, proa=-10.5, popa=11.0, agua=agua, quilla=quilla, lanzamiento=3.2, entrada=0.40, salida=0.70,
              espejo=0.62, panza=0.6, escalones=(-1.5, -0.25, 1.0, 3.0))
    TOLDILLA = 6.0

    def cubierta(Z):
        return np.where(Z >= TOLDILLA, 3.0, 0.0)

    def borda(Z):
        return cubierta(Z) + 1.0 - np.where(Z < -7.0, 0.0, 0.0)

    franjas = [(-1.75, -1.5, "cinta"), (-1.5, -0.5, "rojo"), (-0.5, -0.25, "cinta"), (-0.25, 30, "rojo")]
    dentro, forma = hacer_casco(M, F, cubierta, borda, franjas, interior="negro")
    sobresale(M, dentro, -1.75, -1.5, "cinta")
    sobresale(M, dentro, -0.5, -0.25, "cinta")
    sobresale(M, dentro, 0.75, 1.0, "cinta", zmax=TOLDILLA)
    sobresale(M, dentro, 2.75, 3.0, "oro", zmin=TOLDILLA - 1)
    M.forma((0.3, 0.7, quilla - 0.375, 3.0, -15, F.popa + 0.3),
            lambda X, Y, Z: (np.abs(X - 0.5) <= 0.125) & (
                ((Y < quilla + 0.25) & (Z >= F.proa) & (Z < F.popa))
                | ((Z >= F.z_proa(Y) - 0.25) & (Z < F.z_proa(Y) + 0.25) & (Y >= quilla))
                | ((Z >= F.popa) & (Z < F.popa + 0.25) & (Y >= quilla) & (Y < 0.5))), "casco")
    M.caja(0.375, quilla + 0.2, F.popa + 0.25, 0.625, 0.75, F.popa + 0.9, "negro")
    for yy in (quilla + 0.8, -2.0):
        M.caja(0.3, yy, F.popa, 0.7, yy + T, F.popa + 0.95, "hierro")
    for i, zz in enumerate((-5.0, -1.5, 2.0)):
        for s in (-1, 1):
            porta(M, F, zz, -1.35, s, abierta=False)
    # la camara de la toldilla: el mamparo con la puerta y dos ventanucos
    zf = TOLDILLA
    M.forma((-5, 6, 0.0, 2.75, zf, zf + 2 * T), lambda X, Y, Z: np.ones_like(X * Y * Z, bool), "rojo",
            solo_en=("relleno", "casco", "rojo", "cinta"))
    M.forma((-5, 6, 2.625, 2.75, zf, zf + 2 * T), lambda X, Y, Z: np.ones_like(X * Y * Z, bool), "oro", solo_en=("rojo",))
    puerta(M, 0.5, 0.0, zf, -1)
    for xx in (-1.3, 2.3):
        ventanuco(M, xx, 1.0, zf, -1)
    hwz = F.ancho(3.5, zf + 0.2)
    for x0_, x1_ in ((0.5 - hwz + 0.25, -2.0), (-1.0, 2.0), (3.0, 0.5 + hwz - 0.25)):
        if x1_ - x0_ > 0.2:
            balaustrada(M, x0_, x1_, zf, zf + 2 * T, 3.0, barra="negro")
    for x in (-2, 2):
        for k in range(3):
            escalera(M, x, k, 3 + k, "south")
        M.caja(x, 0, 4.5, x + 1, 2, 6, "negro")
    # el espejo: tres ventanas, el farol y el escudo pequeno
    zp = F.popa
    hwp = F.ancho(1.0, zp - 0.01)
    for k_ in range(3):
        cx = 0.5 - hwp + 0.6 + (2 * hwp - 1.2) * (k_ + 0.5) / 3
        ventana_popa(M, cx, 0.6, zp, 0.55, 1.2)
    M.caja(0.5 - hwp, 2.25, zp, 0.5 + hwp, 2.5, zp + 0.25, "oro")
    farol(M, 0.5, 4.0, zp - 0.125, alto=1.1, r=0.22)
    # la proa: el baupres y las anclas
    M.palo((0.5, 2.0, -9.0), (0.5, 6.2, -18.5), 0.2)
    for s in (-1, 1):
        hwc = F.ancho(1.5, -9.0)
        xc = 0.5 + s * (hwc + 0.55)
        M.caja(min(0.5 + s * hwc, xc + s * 0.18), 0.6, -9.2, max(0.5 + s * hwc, xc + s * 0.18), 0.85, -8.8, "negro_x")
        ancla(M, xc, 0.6, -9.0)
    # los palos, las cofas y la verga del trinquete
    PALOS = ((-5.5, 0.0, 9.5, 14.5, 0.27, 0.85), (0.5, 0.0, 11.0, 16.5, 0.31, 0.9), (7.5, 3.0, 9.0, 12.5, 0.22, 0.0))
    for (zc, ypie, ycofa, ytope, r, rc) in PALOS:
        M.cilindro(0.5, zc, ypie - 0.25, ytope, r, r * 0.45)
        M.cilindro(0.5, zc, ypie, ypie + 0.3, r + 0.16, mat="negro")
        for yy in np.arange(ypie + 1.5, ycofa - 1.0, 1.6):
            M.cilindro(0.5, zc, yy, yy + T, r * (1 - 0.35 * (yy - ypie) / (ytope - ypie)) + 0.04, mat="cuerda")
        if rc:
            cofa(M, 0.5, zc, ycofa, r=rc)
        M.cilindro(0.5, zc, ytope, ytope + 0.2, r * 0.45, 0.06, mat="oro")
        rollo(M, 0.5 - 0.85, ypie, zc + 0.3)
    VERGAS = [(-5.5, 8.6, 4.4), (-5.5, 13.4, 3.0)]
    for (zc, yv, mv) in VERGAS:
        verga(M, 0.5, yv, zc - 0.36, mv, r=0.11)
    ENTENAS = [((0.5, 3.0, -4.4), (0.5, 15.8, 6.6), 0.12), ((0.5, 6.0, 4.4), (0.5, 13.6, 11.8), 0.1)]
    for a, b, r in ENTENAS:
        M.palo(a, b, r)
    escotilla(M, -0.5, -3.75, 1.5, -1.5)
    cabrestante(M, 0.5, 3.0)
    for (xx, zz) in ((-1.5, -7.6), (2.4, -7.4), (-1.6, 4.9), (2.5, 4.9)):
        barril(M, xx, 0.0, zz)
    rollo(M, 2.1, 0.0, -0.2)
    for (zc, ypie, ycofa, ytope, r, rc) in PALOS:
        if rc:
            jarcia_palo(M, F, zc, ypie + 0.9, ycofa, ytope, rc, lado_n=4)
        else:
            for s in (-1, 1):
                pts = mesa_guarnicion(M, F, zc, ypie + 0.9, s, n=3)
                for p in pts:
                    M.cuerda(p, (0.5 + s * 0.2, ytope - 1.5, zc), 0.03)
    M.cuerda((0.5, 10.6, 0.3), (0.5, 0.4, -5.0), 0.035)
    M.cuerda((0.5, 9.4, -5.8), (0.5, 4.8, -15.0), 0.035)
    M.cuerda((0.5, 14.2, -5.6), (0.5, 6.0, -18.2), 0.025)
    M.cuerda((0.5, 12.0, 7.5), (0.5, 15.8, 0.7), 0.025, detalle=1)
    if velas:
        for (zc, yv, mv), yb_ in zip(VERGAS, (2.4, 9.4)):
            zv = zc - 0.52
            c00, c10 = (0.5 - mv + 0.2, yv - 0.1, zv), (0.5 + mv - 0.2, yv - 0.1, zv)
            c01, c11 = (0.5 - mv + 0.05, yb_, zv - 0.2), (0.5 + mv - 0.05, yb_, zv - 0.2)
            M.vela(c00, c10, c01, c11, 1.2, (0, 0, -1))
            M.cuerda(c01, (0.5 - 3.3, 0.9, zc + 3.0), 0.022, detalle=1)
            M.cuerda(c11, (0.5 + 3.3, 0.9, zc + 3.0), 0.022, detalle=1)
        # las latinas (rojas con la cruz: la de siempre de las carabelas)
        (a, b, _), (a2, b2, _) = ENTENAS
        M.vela((0.5, a[1] + 0.4, a[2] + 0.4), (0.5, b[1] - 0.3, b[2] - 0.2), (0.5, a[1] + 0.2, a[2] + 0.6),
               (0.5, 1.4, b[2] - 0.4), 1.0, (1, 0, 0), emblema="darkcraft:barco/vela_cruz")
        M.vela((0.5, a2[1] + 0.3, a2[2] + 0.3), (0.5, b2[1] - 0.2, b2[2] - 0.1), (0.5, a2[1] + 0.2, a2[2] + 0.5),
               (0.5, 4.4, b2[2] - 0.2), 0.8, (1, 0, 0), emblema="darkcraft:barco/vela_cruz")
    for (zc, ypie, ycofa, ytope, r, rc) in PALOS:
        M.vela((0.5, ytope + 0.15, zc), (0.5, ytope + 0.05, zc + 2.6), (0.5, ytope - 0.3, zc),
               (0.5, ytope - 0.1, zc + 2.6), 0.0, (1, 0, 0), GALLARDETE, modo=1)
    M.borda, M.costado = 1, 4
    return M


# ---------------------------------------------------------------------------------------------------------------- la barca
def barca():
    """La barca de pesca (11 de largo): verde con la cinta y la borda de caoba, medio puente a proa y a popa, el banco del
    medio, la vela latina, el timon de cana, cajas de pescado, redes amontonadas, un rollo, los remos, el farol en su
    pertiga y la boya."""
    M = Modelo("barca", -4, 5, -4, 12, -8, 8)
    M.mece = (2.4, 0.8, 0.1, 5.5)
    M.pivote = (0.5, -1.2, 0.5)
    M.tope = 2
    agua, quilla = -1.2, -2.7
    F = Forma(manga=2.1, proa=-4.8, popa=5.0, agua=agua, quilla=quilla, lanzamiento=1.4, entrada=0.42, salida=0.64,
              espejo=0.52, recoge=0.0, panza=0.72, popa_baja=0.8)

    def cubierta(Z):
        return np.where((Z < -2.5) | (Z >= 3.0), 0.5, 0.0)

    def borda(Z):
        return np.full_like(Z, 1.0)

    franjas = [(-0.6, -0.4, "cinta"), (-0.4, 30, "verde")]
    dentro, forma = hacer_casco(M, F, cubierta, borda, franjas, interior="roble")
    sobresale(M, dentro, -0.6, -0.4, "cinta")
    sobresale(M, dentro, 0.75, 1.0, "cinta")
    M.forma((0.3, 0.7, quilla - 0.25, 1.6, -7, F.popa + 0.3),
            lambda X, Y, Z: (np.abs(X - 0.5) <= 0.1) & (
                ((Y < quilla + 0.2) & (Z >= F.proa) & (Z < F.popa))
                | ((Z >= F.z_proa(Y) - 0.2) & (Z < F.z_proa(Y) + 0.2) & (Y >= quilla) & (Y < 1.55))), "casco")
    # el timon de cana
    M.caja(0.4, quilla + 0.3, F.popa + 0.1, 0.6, 0.8, F.popa + 0.7, "negro")
    M.barra((0.5, 0.9, F.popa + 0.35), (0.5, 0.95, F.popa - 1.6), 0.05, "roble")
    # el banco del medio (para el palo) y las bancadas
    M.caja(0.5 - 1.7, 0.375, -0.9, 0.5 + 1.7, 0.5, -0.4, "roble_x")
    M.caja(0.5 - 1.7, 0.375, 1.3, 0.5 + 1.7, 0.5, 1.7, "roble_x")
    # el palo con la entena y la vela latina
    M.cilindro(0.5, -0.65, -0.25, 7.5, 0.16, 0.1)
    M.cilindro(0.5, -0.65, 0.5, 0.75, 0.26, mat="negro")
    M.palo((0.5, 1.6, -3.6), (0.5, 9.0, 3.4), 0.08)
    M.vela((0.5, 2.0, -3.2), (0.5, 8.7, 3.1), (0.5, 1.9, -3.0), (0.5, 1.4, 3.9), 0.8, (1, 0, 0),
           emblema="darkcraft:barco/vela_remiendo")
    for s in (-1, 1):
        M.cuerda((0.5 + s * 1.6, 0.9, -0.65), (0.5 + s * 0.1, 6.8, -0.65), 0.025)
    M.cuerda((0.5, 7.2, -0.65), (0.5, 1.0, -4.5), 0.025)
    M.cuerda((0.5, 1.4, 3.9), (0.5 + 1.4, 0.9, 3.4), 0.02, detalle=1)
    # cajas de pescado (con el pescado), redes amontonadas, rollo, remos, boya y el farol en su pertiga
    for (xx, zz) in ((-0.6, 0.4), (1.0, 0.4), (-0.6, 2.4)):
        M.caja(xx, 0.0, zz, xx + 0.75, 0.375, zz + 0.5, "roble_x")
        M.caja(xx + T, T, zz + T, xx + 0.75 - T, 0.375, zz + 0.5 - T, None)
        M.caja(xx + T, T, zz + T, xx + 0.75 - T, 0.25, zz + 0.5 - T, "pescado")
    M.elipsoide((1.3, 0.1, 2.5), (0.55, 0.25, 0.7), "red")
    M.elipsoide((1.1, 0.55, -3.5), (0.5, 0.15, 0.6), "red")
    rollo(M, -0.2, 0.5, -3.4, r=0.3)
    for s in (-1, 1):
        M.barra((0.5 + s * 1.35, 0.6, -2.0), (0.5 + s * 1.3, 0.62, 3.2), 0.05, "roble_z")
        M.caja(0.5 + s * 1.3 - 0.08, 0.55, 2.8, 0.5 + s * 1.3 + 0.08, 0.7, 3.4, "roble_z")
    M.cilindro(-0.9, 3.6, 0.5, 2.3, 0.04, mat="negro")
    farol(M, -0.9, 2.3, 3.6, alto=0.6, r=0.14)
    M.elipsoide((1.9, 0.75, -2.2), (0.18, 0.18, 0.18), "rojo")
    M.vela((0.5, 7.6, -0.65), (0.5, 7.55, 1.6), (0.5, 7.25, -0.65), (0.5, 7.4, 1.6), 0.0, (1, 0, 0), GALLARDETE, modo=1)
    M.borda, M.costado = 1, 2
    return M


# ----------------------------------------------------------------------------------------------------------------- el bote
def bote():
    """El bote de remos (7 de largo): rojo con la cinta, tres bancadas, los remos en los toletes, un achicador y una cuerda."""
    M = Modelo("bote", -3, 4, -3, 4, -5, 6)
    M.mece = (3.0, 1.0, 0.12, 4.5)
    M.pivote = (0.5, -0.8, 0.5)
    M.tope = 1
    agua, quilla = -0.8, -1.7
    F = Forma(manga=1.35, proa=-3.2, popa=3.4, agua=agua, quilla=quilla, lanzamiento=0.9, entrada=0.45, salida=0.6,
              espejo=0.55, recoge=0.0, panza=0.75, popa_baja=0.6)

    def cubierta(Z):
        return np.full_like(Z, -0.25)

    def borda(Z):
        return np.full_like(Z, 0.5)

    franjas = [(-0.5, -0.375, "cinta"), (-0.375, 30, "rojo")]
    dentro, forma = hacer_casco(M, F, cubierta, borda, franjas, interior="roble")
    sobresale(M, dentro, 0.25, 0.5, "cinta")
    M.forma((0.35, 0.65, quilla - 0.2, 0.9, -5, F.popa + 0.2),
            lambda X, Y, Z: (np.abs(X - 0.5) <= 0.08) & (
                ((Y < quilla + 0.15) & (Z >= F.proa) & (Z < F.popa))
                | ((Z >= F.z_proa(Y) - 0.15) & (Z < F.z_proa(Y) + 0.15) & (Y >= quilla) & (Y < 0.85))), "casco")
    for zz in (-1.6, 0.2, 2.0):
        M.forma((-1.2, 2.2, 0.0, 0.25, zz, zz + 0.4),
                lambda X, Y, Z: np.abs(X - 0.5) <= F.hw(np.full_like(Y, 0.1), Z) - 0.1, "roble_x")
    for s in (-1, 1):
        M.barra((0.5 + s * 1.0, 0.55, -2.4), (0.5 + s * 0.95, 0.55, 2.9), 0.05, "roble_z")
        M.caja(0.5 + s * 0.95 - 0.09, 0.5, 2.4, 0.5 + s * 0.95 + 0.09, 0.62, 3.0, "roble_z")
        M.cilindro(0.5 + s * 1.15, 0.9, 0.45, 0.7, 0.04, mat="hierro")
    rollo(M, 0.5, -0.25, 2.9, r=0.25)
    M.cilindro(-0.1, -1.0, -0.25, -0.05, 0.14, mat="roble_y", octo=False)
    M.borda, M.costado = 0, 1
    return M


HACER = {"galeon": galeon, "carabela": carabela, "barca": barca, "bote": bote, "galeon_armando": lambda: galeon(False),
         "galeon_obra": lambda: galeon(False, False)}


# ------------------------------------------------------------------------------------------------------------- las texturas
def texturas():
    """Las texturas propias de las velas (`textures/barco/`): el escudo de la mayor del galeon (el arbol aureo de oro en un
    circulo azul con su orla), la cruz roja de las latinas de la carabela y los remiendos de la barca; 128 x 128, con
    transparencia: van encima del lino."""
    from PIL import Image
    carpeta = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft", "textures", "barco")
    os.makedirs(carpeta, exist_ok=True)
    N = 128
    rng = np.random.default_rng(11)
    yy, xx = np.mgrid[0:N, 0:N] + 0.5
    # el escudo: un circulo azul con la orla de oro y el arbol (tronco, ramas y la copa redonda con hojas)
    img = np.zeros((N, N, 4), np.uint8)
    cx, cy = N / 2, N * 0.5
    d = np.hypot(xx - cx, yy - cy)
    oro = np.array([214, 168, 62])
    oro_osc = np.array([150, 105, 30])
    azul = np.array([38, 62, 120])
    ruido = rng.normal(0, 1, (N, N))
    def pinta(mask, color, var=10):
        c = np.clip(color[None, None, :] + ruido[..., None] * var, 0, 255)
        img[mask, :3] = c[mask]
        img[mask, 3] = 235
    pinta(d <= 40, azul, 6)
    pinta((d <= 44) & (d > 39), oro, 12)
    pinta((d <= 45) & (d > 43.5), oro_osc, 8)
    tronco = (np.abs(xx - cx) <= 3.5 + (yy - 70) * 0.12 * (yy > 70)) & (yy >= 52) & (yy <= 84)
    pinta(tronco, oro_osc, 10)
    copa = np.zeros((N, N), bool)
    for (bx, by, br) in ((64, 46, 17), (50, 52, 11), (78, 52, 11), (56, 38, 10), (72, 38, 10), (64, 32, 9)):
        copa |= np.hypot(xx - bx, yy - by) <= br
    pinta(copa, oro, 14)
    hojas = copa & (rng.random((N, N)) < 0.18)
    pinta(hojas, oro + 30, 8)
    for (ax, ay, bx2, by2) in ((64, 66, 48, 56), (64, 64, 80, 56), (64, 60, 58, 46), (64, 60, 70, 46)):
        t = np.clip(((xx - ax) * (bx2 - ax) + (yy - ay) * (by2 - ay)) / ((bx2 - ax) ** 2 + (by2 - ay) ** 2), 0, 1)
        dd = np.hypot(ax + (bx2 - ax) * t - xx, ay + (by2 - ay) * t - yy)
        pinta(dd <= 1.6, oro_osc, 6)
    raiz = (np.abs(yy - 84) <= 1.5) & (np.abs(xx - cx) <= 14)
    pinta(raiz, oro_osc, 6)
    Image.fromarray(img, "RGBA").save(os.path.join(carpeta, "vela_escudo.png"))
    # la cruz roja (de brazos anchos que se abren en los extremos)
    img = np.zeros((N, N, 4), np.uint8)
    rojo = np.array([150, 28, 24])
    ax_, ay_ = np.abs(xx - 64), np.abs(yy - 64)
    cruz = ((ax_ <= 7 + ay_ * 0.22) & (ay_ <= 46)) | ((ay_ <= 7 + ax_ * 0.22) & (ax_ <= 46))
    cruz &= ~((ax_ > 6) & (ay_ > 6) & (ax_ + ay_ < 18))
    c = np.clip(rojo[None, None, :] + ruido[..., None] * 9, 0, 255)
    img[cruz, :3] = c[cruz]
    img[cruz, 3] = 230
    Image.fromarray(img, "RGBA").save(os.path.join(carpeta, "vela_cruz.png"))
    # los remiendos (parches de lona mas oscura con sus puntadas)
    img = np.zeros((N, N, 4), np.uint8)
    for (px, py, pw, ph, col) in ((22, 70, 26, 20, (170, 150, 110)), (80, 30, 18, 24, (150, 140, 120)),
                                  (60, 96, 30, 14, (185, 165, 120))):
        m = (xx >= px) & (xx < px + pw) & (yy >= py) & (yy < py + ph)
        c = np.clip(np.array(col)[None, None, :] + ruido[..., None] * 8, 0, 255)
        img[m, :3] = c[m]
        img[m, 3] = 225
        borde = m & ((xx < px + 2) | (xx >= px + pw - 2) | (yy < py + 2) | (yy >= py + ph - 2))
        puntada = borde & ((np.floor(xx + yy).astype(int) % 4) < 2)
        img[puntada, :3] = (80, 66, 50)
    Image.fromarray(img, "RGBA").save(os.path.join(carpeta, "vela_remiendo.png"))
    tablas(carpeta)
    oro_viejo(carpeta)
    return carpeta


def _ruido(rng, n, escalas=((8, 0.5), (16, 0.3), (32, 0.2))):
    """Ruido suave que se repite (la suma de unas octavas de valor al azar, interpoladas en el toro)."""
    out = np.zeros((n, n))
    for (k, peso) in escalas:
        g = rng.random((k, k))
        yy, xx = np.mgrid[0:n, 0:n] * (k / n)
        x0, y0 = np.floor(xx).astype(int), np.floor(yy).astype(int)
        fx, fy = xx - x0, yy - y0
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a, b = g[y0 % k, x0 % k], g[y0 % k, (x0 + 1) % k]
        c, d = g[(y0 + 1) % k, x0 % k], g[(y0 + 1) % k, (x0 + 1) % k]
        out += peso * (a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy)
    return out


TABLAS = {
    # nombre: (color, color de la madera bajo la pintura o None, tablas por bloque, juntas por tabla, desgaste)
    "tablas_negras": ((46, 38, 33), None, 4, 1, 0.0),
    "tablas_cinta": ((70, 48, 34), None, 2, 1, 0.0),
    "tablas_cubierta": ((116, 104, 90), None, 4, 1, 0.0),
    "tablas_azules": ((52, 84, 140), (96, 74, 52), 4, 1, 0.10),
    "tablas_rojas": ((132, 40, 34), (96, 70, 50), 4, 1, 0.08),
    "tablas_verdes": ((46, 96, 66), (96, 74, 52), 4, 1, 0.12),
}


def oro_viejo(carpeta):
    """El oro viejo de las tallas (la melena del leon, el arbol del escudo): el oro liso del mod, mas oscuro y pardo."""
    from PIL import Image
    im = np.asarray(Image.open(os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft", "textures", "block",
                                            "oro_liso.png")).convert("RGB"), float)
    im = im[:im.shape[1]]
    out = im * np.array([0.74, 0.62, 0.44])
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").save(os.path.join(carpeta, "oro_viejo.png"))


def tablas(carpeta):
    """Las tablas de los barcos (128 x 128, `textures/barco/`): tracas largas a lo largo del barco —pocas juntas, en sitios
    distintos en cada fila—, la veta, las costuras calafateadas entre tablas con su canto de luz, los clavos de madera junto
    a las juntas y, en las pintadas, la pintura gastada por donde asoma la madera."""
    from PIL import Image
    N = 128
    for nombre, (color, madera, filas, juntas, desgaste) in TABLAS.items():
        rng = np.random.default_rng(abs(hash(nombre)) % (2 ** 32))
        alto = N // filas
        yy, xx = np.mgrid[0:N, 0:N]
        fila = yy // alto
        dentro_y = yy % alto
        veta = _ruido(rng, N, ((4, 0.4), (32, 0.3), (64, 0.3)))
        veta_fina = rng.random((N, N))
        # la veta tumbada: vetas largas a lo largo de x (cada fila de pixeles con su valor, que cambia despacio)
        k = N // 16
        g = rng.random((N, k))
        xs = np.arange(N) / 16
        i0 = np.floor(xs).astype(int) % k
        f = xs - np.floor(xs)
        lineas = g[:, i0] * (1 - f) + g[:, (i0 + 1) % k] * f
        lineas = 0.6 * lineas + 0.4 * np.roll(lineas, 1, axis=0)
        tono = np.ones((N, N))
        for r in range(filas):
            tono[fila == r] = 1 + rng.uniform(-0.07, 0.07)
        luz = tono * (0.84 + 0.10 * veta + 0.10 * lineas + 0.03 * (veta_fina - 0.5))
        col = np.zeros((N, N, 3))
        for c in range(3):
            col[..., c] = color[c] * luz
        if madera is not None:
            gasto = _ruido(rng, N, ((8, 0.6), (32, 0.4)))
            borde = (dentro_y < 3) | (dentro_y > alto - 4)
            asoma = (gasto > 0.74 - desgaste * (1.5 * borde)) & (veta_fina > 0.25)
            for c in range(3):
                col[..., c] = np.where(asoma, madera[c] * (0.9 + 0.15 * veta), col[..., c])
        # la costura de arriba de cada tabla (oscura) y el canto de luz de debajo
        costura = dentro_y == 0
        canto = dentro_y == 1
        col[costura] *= 0.42
        col[canto] *= 1.12
        sombra = dentro_y == alto - 1
        col[sombra] *= 0.85
        # las juntas: una (o mas) por tabla y fila, en sitios distintos; con dos clavos de madera a cada lado
        for r in range(filas):
            for j in range(juntas):
                x0 = int((rng.random() * N + j * N / juntas)) % N
                m = (fila == r) & (xx == x0)
                col[m] *= 0.45
                m2 = (fila == r) & (xx == (x0 + 1) % N)
                col[m2] *= 1.08
                for dx in (-3, 4):
                    for fy in (0.3, 0.7):
                        cy = r * alto + int(alto * fy)
                        cx = (x0 + dx) % N
                        col[cy:cy + 2, cx:cx + 2] *= 0.6
        img = np.clip(col, 0, 255).astype(np.uint8)
        Image.fromarray(img, "RGB").save(os.path.join(carpeta, nombre + ".png"))


# ---------------------------------------------------------------------------------------------------------------- los detalles
def reducir(v, f, relleno=0):
    """La rejilla a 1/f: cada celda nueva, el material que mas hay en las f^3 de dentro si la mitad o mas estan llenas (el
    relleno de dentro del casco solo si no hay otro: si no, saldria en la piel)."""
    nx, ny, nz = (s // f for s in v.shape)
    b = v[:nx * f, :ny * f, :nz * f].reshape(nx, f, ny, f, nz, f).transpose(0, 2, 4, 1, 3, 5).reshape(nx, ny, nz, f ** 3)
    llenos = (b > 0).sum(axis=3)
    mejor = np.zeros((nx, ny, nz), np.uint8)
    cuenta_mejor = np.zeros((nx, ny, nz), np.int32)
    for m in np.unique(b):
        if m == 0:
            continue
        c = (b == m).sum(axis=3) * (1 if m != relleno else 0) + (b == m).any(axis=3) * (m == relleno)
        k = c > cuenta_mejor
        mejor[k] = m
        cuenta_mejor[k] = c[k]
    mejor[llenos * 2 < f ** 3] = 0
    return mejor


def caras(v, capa_de, max_bloques=4, res=RES):
    """Las caras de fuera de la rejilla `v` (un voxel lleno con el de al lado vacio —o con el de al lado translucido, si el no
    lo es—) juntadas en rectangulos del mismo material de como mucho `max_bloques` de largo. Devuelve una lista de (lado,
    material, i, j, k, du, dv): el voxel de la esquina menor y el tamano a lo largo de los ejes (u, v) de la cara (`EJES`)."""
    lleno = v > 0
    trans = lleno & (capa_de[v] == 2)
    opaco = lleno & ~trans
    tope = max_bloques * res
    out = []
    for lado, (dx, dy, dz) in enumerate(LADOS):
        eje = 0 if dx else (1 if dy else 2)
        s = dx + dy + dz
        vecino_lleno = np.zeros_like(lleno)
        vecino_trans = np.zeros_like(lleno)
        a = [slice(None)] * 3
        b = [slice(None)] * 3
        a[eje], b[eje] = (slice(0, -1), slice(1, None)) if s > 0 else (slice(1, None), slice(0, -1))
        vecino_lleno[tuple(a)] = lleno[tuple(b)]
        vecino_trans[tuple(a)] = trans[tuple(b)]
        cara = lleno & (~vecino_lleno | (opaco & vecino_trans))
        mat = np.where(cara, v, 0)
        eu, ev = EJES[lado]
        for c in range(mat.shape[eje]):
            plano = np.take(mat, c, axis=eje)
            if not plano.any():
                continue
            resto = [x for x in range(3) if x != eje]
            P = plano if resto == [eu, ev] else plano.T
            rect = _tiras(P, tope)
            rect2 = _tiras(P.T, tope)
            if len(rect2) < len(rect):
                rect = [(v0, u0, dv_, du_, m_) for (u0, v0, du_, dv_, m_) in rect2]
            for (u0, v0, du_, dv_, m_) in rect:
                ijk = [0, 0, 0]
                ijk[eje] = c
                ijk[eu] = u0
                ijk[ev] = v0
                out.append((lado, int(m_), ijk[0], ijk[1], ijk[2], du_, dv_))
    return out


def _tiras(P, tope):
    """Rectangulos del mismo material en el plano P (u, v): tiras a lo largo de u (de como mucho `tope`) que se juntan a lo
    largo de v mientras sigan iguales."""
    out = []
    nu, nv = P.shape
    abiertos = {}
    for vv in range(nv):
        col = P[:, vv]
        filas = set()
        if col.any():
            cambia = np.flatnonzero(np.diff(col) != 0) + 1
            ini = np.concatenate(([0], cambia))
            fin = np.concatenate((cambia, [nu]))
            for s0, e0, m_ in zip(ini.tolist(), fin.tolist(), col[ini].tolist()):
                if not m_:
                    continue
                while s0 < e0:
                    e1 = min(e0, s0 + tope)
                    filas.add((s0, e1, m_))
                    s0 = e1
        for key in list(abiertos):
            v0 = abiertos[key]
            if key not in filas or vv - v0 >= tope:
                abiertos.pop(key)
                out.append((key[0], v0, key[1] - key[0], vv - v0, key[2]))
        for key in filas:
            if key not in abiertos:
                abiertos[key] = vv
    for key, v0 in abiertos.items():
        out.append((key[0], v0, key[1] - key[0], nv - v0, key[2]))
    return out


def detalles(M):
    """Los tres detalles del modelo: (res, rejilla) a 1/8, 1/4 y 1/2 de bloque."""
    r = M.pal.index("relleno") if "relleno" in M.pal else -1
    return [(RES, M.v), (RES // 2, reducir(M.v, 2, r)), (RES // 4, reducir(M.v, 4, r))]


def capas(M):
    c = np.zeros(256, np.uint8)
    for i, n in enumerate(M.pal):
        if i:
            c[i] = MAT[n][1]
    return c


# ---------------------------------------------------------------------------------------------------------- el casco invisible
def casco_invisible(M):
    """Las celdas (en bloques, desde el ancla) con choque para pisar el barco: ('casco',) entero, ('losa', 'bottom'|'top'),
    ('escalera', hacia), ('luz',) un farol (la luz en el mundo) o ('aire',) lo de dentro del casco por debajo del agua que
    no tiene choque (asi no se llena de agua). Por encima de `tope`, nada; el ancla, nada."""
    v = M.v
    nbx, nby, nbz = M.nx // RES, M.ny // RES, M.nz // RES
    cuenta = np.zeros(256, bool)
    for i, n in enumerate(M.pal):
        if i:
            cuenta[i] = n not in ("cuerda", "red")
    B = cuenta[v].reshape(nbx, RES, nby, RES, nbz, RES)
    ocup = B.mean(axis=(1, 3, 5))
    abajo = B[:, :, :, :RES // 2, :, :].mean(axis=(1, 3, 5))
    arriba = B[:, :, :, RES // 2:, :, :].mean(axis=(1, 3, 5))
    col_llena = B.all(axis=3).any(axis=(1, 4))                       # alguna columna llena de arriba abajo
    alto = np.zeros((nbx, nby, nbz), int)                            # la capa mas alta con algo
    capa = B.any(axis=(1, 5))                                        # (x, by, ly, z)
    for ly in range(RES):
        alto[capa[:, :, ly, :]] = ly + 1
    planta = B.any(axis=3)                                           # (bx, lx, by, bz, lz)
    fila_x = planta.all(axis=1).any(axis=3)                          # alguna fila de x llena
    fila_z = planta.all(axis=4).any(axis=1)
    out = {}
    esc = {(x, y, z): h for (x, y, z, h) in M.escaleras}
    luces = set(M.luces)
    for bi in range(nbx):
        for bj in range(nby):
            y = M.y0 + bj
            if y > M.tope:
                continue
            for bk in range(nbz):
                x, z = M.x0 + bi, M.z0 + bk
                if (x, y, z) in esc:
                    out[(x, y, z)] = ("escalera", esc[(x, y, z)])
                elif ocup[bi, bj, bk] >= 0.5 or col_llena[bi, bj, bk]:
                    out[(x, y, z)] = ("casco",)
                elif alto[bi, bj, bk] >= 6 and (fila_x[bi, bj, bk] or fila_z[bi, bj, bk]):
                    out[(x, y, z)] = ("casco",)
                elif abajo[bi, bj, bk] >= 0.8 and arriba[bi, bj, bk] <= 0.2:
                    out[(x, y, z)] = ("losa", "bottom")
                elif arriba[bi, bj, bk] >= 0.8 and abajo[bi, bj, bk] <= 0.2:
                    out[(x, y, z)] = ("losa", "top")
                elif (x, y, z) in luces:
                    out[(x, y, z)] = ("luz",)
    yw = math.floor(M.pivote[1] - 0.1)
    columnas = {}
    for (x, y, z) in out:
        columnas.setdefault((x, z), []).append(y)
    for (x, z), ys in columnas.items():
        for y in range(min(ys), max(ys)):
            if (x, y, z) not in out and y <= yw:
                out[(x, y, z)] = ("aire",)
    out.pop((0, 0, 0), None)
    return out


# ----------------------------------------------------------------------------------------------------------------- guardar
def _utf(s):
    e = s.encode("utf-8")
    return struct.pack(">H", len(e)) + e


def guardar(M):
    os.makedirs(BARCOS, exist_ok=True)
    cap = capas(M)
    b = bytearray(b"DCB2")
    b += struct.pack(">iiiiii", M.x0, M.x1, M.y0, M.y1, M.z0, M.z1)
    b += struct.pack(">H", len(M.pal) - 1)
    VETA = {None: 0, "x": 1, "y": 2, "z": 3}
    for n in M.pal[1:]:
        tex, capa_, luz, veta, vt = MAT[n]
        b += _utf(n) + _utf(tex) + struct.pack(">BBBB", capa_, luz, VETA[veta], 0 if vt == "u" else 1)
    lods = detalles(M)
    b += struct.pack(">B", len(lods))
    cuentas = []
    for (res, v) in lods:
        q = caras(v, cap, res=res)
        cuentas.append(len(q))
        b += struct.pack(">ii", res, len(q))
        arr = np.array(q, dtype=np.int32).reshape(-1, 7)
        rec = np.zeros(len(q), dtype=[("l", "u1"), ("m", "u1"), ("i", ">i2"), ("j", ">i2"), ("k", ">i2"), ("du", ">u2"),
                                      ("dv", ">u2")])
        if len(q):
            rec["l"], rec["m"] = arr[:, 0], arr[:, 1] - 1
            rec["i"], rec["j"], rec["k"] = arr[:, 2], arr[:, 3], arr[:, 4]
            rec["du"], rec["dv"] = arr[:, 5], arr[:, 6]
        b += rec.tobytes()
    with open(os.path.join(BARCOS, M.nombre + ".barco"), "wb") as f:
        f.write(gzip.compress(bytes(b), mtime=0))
    f_ = lambda v: " ".join("%.3f" % c for c in v)  # noqa: E731
    lin = [f"# {M.nombre}: lo que el cliente dibuja aparte de los voxeles (tools/blender/barcos3d.py)",
           "pivote " + f_(M.pivote), "mece " + f_(M.mece)]
    for a, b_, r, tex in M.palos:
        lin.append(f"palo {f_(a)} {f_(b_)} {r:.3f} {tex}")
    for a, b_, r, tex, det in M.cuerdas:
        lin.append(f"cuerda {f_(a)} {f_(b_)} {r:.3f} {tex} {det}")
    for c00, c10, c01, c11, comba, n, tex, modo, emb in M.velas:
        lin.append(f"vela {f_(c00)} {f_(c10)} {f_(c01)} {f_(c11)} {comba:.3f} {f_(n)} {tex} {modo} {emb or '-'}")
    with open(os.path.join(BARCOS, M.nombre + ".txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lin) + "\n")
    ci = casco_invisible(M)
    lin = [f"# {M.nombre}: el casco invisible (celdas desde el ancla); borda {M.borda} costado {M.costado}"]
    for (x, y, z), c in sorted(ci.items(), key=lambda t: (t[0][1], t[0][2], t[0][0])):
        lin.append(f"{x} {y} {z} {' '.join(c)}")
    with open(os.path.join(BARCOS, M.nombre + ".casco"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lin) + "\n")
    return cuentas, len(ci)


# --------------------------------------------------------------------------------------------------------------- en Blender
def uv_de(lado, p, veta, vt):
    """La uv de un punto (en bloques) en una cara del lado `lado`: x -> (z, -y), y -> (z, x), z -> (x, -y); girada si la
    veta del material lo pide (la misma cuenta que RenderBarco)."""
    x, y, z = p
    if lado < 2:
        u, v, eu, ev = z, -y, "z", "y"
    elif lado < 4:
        u, v, eu, ev = z, x, "z", "x"
    else:
        u, v, eu, ev = x, -y, "x", "y"
    if veta is not None and ((veta == eu and vt == "v") or (veta == ev and vt == "u")):
        u, v = v, u
    return u, v


def esquinas(lado, i, j, k, du, dv, res, ox, oy, oz):
    """Las cuatro esquinas (en bloques) de una cara, en el orden de las agujas del reloj al reves vista desde fuera."""
    p = [i, j, k]
    eje = lado // 2
    if lado % 2 == 0:
        p[eje] += 1
    eu, ev = EJES[lado]
    pts = []
    for (a, b) in ((0, 0), (1, 0), (1, 1), (0, 1)):
        q = list(p)
        q[eu] += a * du
        q[ev] += b * dv
        pts.append(((ox * res + q[0]) / res, (oy * res + q[1]) / res, (oz * res + q[2]) / res))
    # el orden: (u, v) en sentido contrario a las agujas visto desde fuera si u x v = normal; si no, al reves
    n = [0, 0, 0]
    n[eje] = 1 if lado % 2 == 0 else -1
    cu = [0, 0, 0]
    cu[eu] = 1
    cv = [0, 0, 0]
    cv[ev] = 1
    cruz = (cu[1] * cv[2] - cu[2] * cv[1], cu[2] * cv[0] - cu[0] * cv[2], cu[0] * cv[1] - cu[1] * cv[0])
    if sum(cruz[t] * n[t] for t in range(3)) < 0:
        pts = [pts[0], pts[3], pts[2], pts[1]]
    return pts


def a_blender(M, base_url, detalle=0, coleccion=None, dx=0.0):
    """Arma el barco en Blender (los voxeles del detalle pedido con sus texturas, los palos, las cuerdas, las velas y las
    banderas). Las texturas se bajan de `base_url` (la carpeta textures del mod en GitHub). Ejes: (x, y, z) -> (x, -z, y)."""
    import bpy
    import tempfile
    import urllib.request
    cache = os.path.join(tempfile.gettempdir(), "dark_craft_tex")
    os.makedirs(cache, exist_ok=True)

    def imagen(tex):
        ns, path = tex.split(":")
        url = f"{base_url}/{path}.png"
        import hashlib
        local = os.path.join(cache, hashlib.md5(url.encode()).hexdigest()[:10] + "_" + path.replace("/", "__") + ".png")
        if not os.path.exists(local):
            with urllib.request.urlopen(url) as r, open(local, "wb") as f:
                f.write(r.read())
        im = bpy.data.images.load(local, check_existing=True)
        return im

    mats = {}

    def material(nombre, tex, recorte=False, reluce=False):
        if nombre in mats:
            return mats[nombre]
        mt = bpy.data.materials.get("dc_" + nombre) or bpy.data.materials.new("dc_" + nombre)
        mt.use_nodes = True
        nt = mt.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = imagen(tex)
        ti.interpolation = "Closest"
        im = ti.image
        if im.size[1] > im.size[0]:          # animada: solo el primer fotograma
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (1.0, im.size[0] / im.size[1], 1.0)
            mp.inputs["Location"].default_value = (0.0, 1 - im.size[0] / im.size[1], 0.0)
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
            nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.85
        if recorte:
            nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
            try:
                mt.blend_method = "CLIP"
            except Exception:
                pass
        if reluce:
            nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 3.0
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[nombre] = mt
        return mt

    col = coleccion or bpy.data.collections.new("barco_" + M.nombre)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)

    def b(p):
        return (p[0] + dx, -p[2], p[1])

    # los voxeles
    res, v = detalles(M)[detalle]
    q = caras(v, capas(M), res=res)
    ox, oy, oz = M.x0, M.y0, M.z0
    verts, caras_, uvs, mids = [], [], [], []
    for (lado, m_, i, j, k, du, dv) in q:
        nombre = M.pal[m_]
        tex, capa_, luz, veta, vt = MAT[nombre]
        pts = esquinas(lado, i, j, k, du, dv, res, ox, oy, oz)
        base = len(verts)
        for p in pts:
            verts.append(b(p))
            uvs.append(uv_de(lado, p, veta, vt))
        caras_.append((base, base + 1, base + 2, base + 3))
        mids.append(m_)
    me = bpy.data.meshes.new(M.nombre + "_voxeles")
    me.from_pydata(verts, [], caras_)
    uvl = me.uv_layers.new(name="UV")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            u, vv = uvs[vi]
            uvl.data[li].uv = (u, -vv)
    usados = sorted(set(mids))
    for m_ in usados:
        n = M.pal[m_]
        me.materials.append(material(n, MAT[n][0], recorte=MAT[n][1] == 1, reluce=MAT[n][2] == 1))
    idx = {m_: i for i, m_ in enumerate(usados)}
    for poly, m_ in zip(me.polygons, mids):
        poly.material_index = idx[m_]
    me.validate()
    ob = bpy.data.objects.new(M.nombre + "_voxeles", me)
    col.objects.link(ob)

    # los palos y las cuerdas: cilindros de 8 lados (las cuerdas, 4)
    def tubo(nombre, piezas, lados, mat):
        vs, fs, us = [], [], []
        for (a, c, r) in piezas:
            a, c = np.array(a, float), np.array(c, float)
            d = c - a
            L = float(np.linalg.norm(d))
            if L < 1e-6:
                continue
            w = d / L
            t = np.array([0.0, 1.0, 0.0]) if abs(w[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
            e1 = np.cross(w, t)
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(w, e1)
            base = len(vs)
            for s, pnt in enumerate((a, c)):
                for kk in range(lados):
                    ang = 2 * math.pi * kk / lados
                    p = pnt + r * (math.cos(ang) * e1 + math.sin(ang) * e2)
                    vs.append(b(p))
                    us.append((kk / lados, s * L))
            for kk in range(lados):
                k2 = (kk + 1) % lados
                fs.append((base + kk, base + k2, base + lados + k2, base + lados + kk))
        me2 = bpy.data.meshes.new(nombre)
        me2.from_pydata(vs, [], fs)
        uvl2 = me2.uv_layers.new(name="UV")
        for poly in me2.polygons:
            for li in poly.loop_indices:
                uvl2.data[li].uv = us[me2.loops[li].vertex_index]
        me2.materials.append(mat)
        ob2 = bpy.data.objects.new(nombre, me2)
        col.objects.link(ob2)
        return ob2

    for tex in sorted({p[3] for p in M.palos}):
        tubo(M.nombre + "_palos_" + tex.split("/")[-1], [(a, c, r) for (a, c, r, tx) in M.palos if tx == tex], 8,
             material("palo_" + tex.split("/")[-1], tex))
    det_max = 2 if detalle == 0 else (1 if detalle == 1 else 0)
    tubo(M.nombre + "_cuerdas", [(a, c, r) for (a, c, r, tex, d) in M.cuerdas if d <= det_max], 4,
         material("cuerda", CUERDA))

    # las velas: una rejilla que se hincha
    for iv, (c00, c10, c01, c11, comba, n, tex, modo, emb) in enumerate(M.velas):
        c00, c10, c01, c11, n = (np.array(t, float) for t in (c00, c10, c01, c11, n))
        nu_, nv_ = (12, 10) if comba > 0 else (8, 2)
        ancho_ = float(np.linalg.norm(c10 - c00))
        alto_ = float(np.linalg.norm(c01 - c00))
        for capa_i, (tx, md, off) in enumerate(((tex, modo, 0.0), (emb, 1, 0.02)) if emb and emb != "-" else
                                               ((tex, modo, 0.0),)):
            vs, fs, us = [], [], []
            for jj in range(nv_ + 1):
                for ii in range(nu_ + 1):
                    s, r_ = ii / nu_, jj / nv_
                    arr = c00 + (c10 - c00) * s
                    aba = c01 + (c11 - c01) * s
                    p = arr + (aba - arr) * r_
                    h = comba * math.sin(math.pi * s) * (1 - (1 - r_) ** 2) + off
                    p = p + h * n
                    vs.append(b(p))
                    us.append((s, 1 - r_) if md == 1 else (s * ancho_, -r_ * alto_))
            for jj in range(nv_):
                for ii in range(nu_):
                    a0 = jj * (nu_ + 1) + ii
                    fs.append((a0, a0 + 1, a0 + nu_ + 2, a0 + nu_ + 1))
            me3 = bpy.data.meshes.new(f"{M.nombre}_vela{iv}_{capa_i}")
            me3.from_pydata(vs, [], fs)
            uvl3 = me3.uv_layers.new(name="UV")
            for poly in me3.polygons:
                for li in poly.loop_indices:
                    uvl3.data[li].uv = us[me3.loops[li].vertex_index]
            me3.materials.append(material(tx.split("/")[-1], tx, recorte=True))
            ob3 = bpy.data.objects.new(me3.name, me3)
            col.objects.link(ob3)
    return col


def main():
    args = sys.argv[1:]
    solo = args[args.index("--solo") + 1].split(",") if "--solo" in args else list(DISENOS)
    if "--texturas" in args:
        print("texturas en", texturas())
    for n in solo:
        t = time.time()
        M = HACER[n]()
        cap = capas(M)
        cuentas = [len(caras(v, cap, res=r)) for (r, v) in detalles(M)] if "--guardar" not in args else None
        if "--guardar" in args:
            cuentas, nci = guardar(M)
            print(n, "guardado; caso invisible", nci)
        print(n, "voxeles", int((M.v > 0).sum()), "caras por detalle", cuentas, "palos", len(M.palos), "cuerdas",
              len(M.cuerdas), "velas", len(M.velas), "materiales", len(M.pal) - 1, "en", round(time.time() - t, 1), "s")


if __name__ == "__main__":
    main()
