"""La piedra tallada pixel a pixel (fase 3): las piezas de las obras (ventanas, tracerias, el roseton, pinaculos, molduras...)
se disenan en un lienzo de alta resolucion —16 voxeles por bloque, como los pixeles de una textura— y se cortan en bloques:
lo que queda lleno es un bloque entero, lo vacio aire y lo demas una **talla**: un bloque del mod (`talla_<familia>`, forma
`*` de `bloques.py`) con la propiedad `pieza` y `facing`, cuyo modelo saca el juego de los voxeles
(`client/bloques/ModeloTalla`, el cargador `darkcraft:talla`) y su forma tambien (`bloques/Talla`).

Los voxeles de cada familia van en `src/main/resources/darkcraft/tallas/<familia>.bin` (gzip): "DCT1", cuantas piezas y cada
una como tramos (largo en 2 bytes y material en 1) de sus 4096 voxeles en orden x, y, z (indice = (x * 16 + y) * 16 + z). Los
materiales son las ranuras de textura de la familia (`FAMILIAS`): 0 vacio, 1.. su textura.

Las piezas se disenan mirando al norte (el frente hacia -z) y `colocar` las gira hacia donde se ponen.
"""
import gzip
import hashlib
import math
import os
import struct

import numpy as np
from scipy import ndimage

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SALIDA = os.path.join(RAIZ, "src", "main", "resources", "darkcraft", "tallas")
R = 16

# las familias: las texturas de cada ranura (y el bloque entero que es una celda llena de esa ranura)
FAMILIAS = {
    "talla_carcava": {
        "texturas": {1: "carcava_lisa", 2: "carcava", 3: "carcava_musgo", 4: "tejado_pizarra", 5: "planchas_hierro",
                     6: "carcava_sucia", 7: "estatua_carcava", 8: "bronce", 9: "chorro_agua"},
        "llenos": {1: "carcava_lisa", 2: "carcava", 3: "carcava_musgosa", 4: "tejado_pizarra", 6: "carcava_sucia"},
        # en la lejania, las ranuras cuya textura no es la de un bloque (el chorro de la fuente)
        "lejos": {9: "carcava_lisa"},
        "particula": "carcava_lisa",
    },
    # la catedral de la Ciudad Portuaria (parte 10t: tools/estructuras/catedral_puerto.py): las ranuras de siempre (1 la piedra
    # labrada, 2 el sillar, 3 el musgoso, 4 la pizarra azul, 5 el hierro, 7 las estatuas, 8 el bronce), 6 el oro y de 10 a 14
    # las vidrieras (translucidas: el bloque entero de cada una es su vidriera)
    "talla_puerto": {
        "texturas": {1: "sillar_puerto_liso", 2: "sillar_puerto", 3: "sillar_puerto_musgoso", 4: "pizarra_azul",
                     5: "planchas_hierro", 6: "oro_gastado", 7: "estatua_marmol", 8: "bronce", 10: "vidriera_azul",
                     11: "vidriera_roja", 12: "vidriera_ambar", 13: "vidriera_violeta", 14: "vidriera_verde"},
        "llenos": {1: "sillar_puerto_liso", 2: "sillar_puerto", 3: "sillar_puerto_musgoso", 4: "pizarra_azul",
                   6: "oro_gastado", 10: "vidriera_azul", 11: "vidriera_roja", 12: "vidriera_ambar", 13: "vidriera_violeta",
                   14: "vidriera_verde"},
        "particula": "sillar_puerto_liso",
    },
    # las casas goticas de la Ciudad Portuaria rehecha (parte 11c: tools/estructuras/gotica.py): los arcos de las puertas y lo
    # que se talla en las fachadas, en las piedras de sus muros (1 y 4 las labradas; las demas, las de los muros)
    "talla_casas": {
        "texturas": {1: "carcava_lisa", 2: "carcava", 3: "carcava_musgosa", 4: "sillar_puerto_liso", 5: "sillar_puerto",
                     6: "sillar_puerto_musgoso", 7: "sillar_oscuro", 8: "carcava_sucia", 9: "madera_negra",
                     10: "sillar_gris"},
        "llenos": {1: "carcava_lisa", 2: "carcava", 3: "carcava_musgosa", 4: "sillar_puerto_liso", 5: "sillar_puerto",
                   6: "sillar_puerto_musgoso", 7: "sillar_oscuro", 8: "carcava_sucia", 9: "madera_negra",
                   10: "sillar_gris"},
        "particula": "carcava_lisa",
    },
    # las piedras del Paramo Carmesi (parte 10k: tools/estructuras/rocas.py): roca carmesi y arenisca
    "talla_roca": {
        "texturas": {1: "roca_carmesi", 2: "roca_arenisca"},
        "llenos": {1: "roca_carmesi", 2: "roca_arenisca"},
        "particula": "roca_carmesi",
    },
}
GUARDA = 255   # en el lienzo: "no tocar" (lo que haya en el mundo se queda)


# ------------------------------------------------------------------------------------------------ las piezas
class Familia:
    """Las piezas de una familia: cada lienzo de 16 x 16 x 16 distinto es una pieza (las iguales se reutilizan)."""

    def __init__(self, id):
        self.id = id
        self.f = FAMILIAS[id]
        self.piezas = []
        self.indice = {}

    def pieza(self, vox):
        vox = np.ascontiguousarray(vox, np.uint8)
        k = hashlib.sha1(vox.tobytes()).digest()
        i = self.indice.get(k)
        if i is None:
            i = len(self.piezas)
            self.piezas.append(vox.copy())
            self.indice[k] = i
        return i

    def guardar(self):
        os.makedirs(SALIDA, exist_ok=True)
        partes = [b"DCT1", struct.pack(">i", len(self.piezas))]
        for p in self.piezas:
            plano = p.reshape(-1)   # (x * 16 + y) * 16 + z
            cambios = np.flatnonzero(np.diff(plano)) + 1
            inicios = np.concatenate(([0], cambios))
            fines = np.concatenate((cambios, [plano.size]))
            partes.append(struct.pack(">H", len(inicios)))
            partes.append(b"".join(struct.pack(">HB", int(b - a), int(plano[a])) for a, b in zip(inicios, fines)))
        ruta = os.path.join(SALIDA, self.id + ".bin")
        with open(ruta, "wb") as fh:
            fh.write(gzip.compress(b"".join(partes), 9))
        # el bloque entero de cada ranura (para la lejania: de que esta hecha cada pieza)
        with open(os.path.join(SALIDA, self.id + ".ranuras"), "w") as fh:
            for k, t in sorted(self.f["texturas"].items()):
                fh.write(f"{k} {self.f.get('lejos', {}).get(k, t)}\n")
        return ruta


def leer_familia(id):
    """Las piezas guardadas de una familia (lista de arrays 16 x 16 x 16)."""
    ruta = os.path.join(SALIDA, id + ".bin")
    with open(ruta, "rb") as fh:
        d = gzip.decompress(fh.read())
    assert d[:4] == b"DCT1"
    n = struct.unpack(">i", d[4:8])[0]
    p = 8
    out = []
    for _ in range(n):
        t = struct.unpack(">H", d[p:p + 2])[0]
        p += 2
        plano = np.zeros(4096, np.uint8)
        i = 0
        for _ in range(t):
            largo, m = struct.unpack(">HB", d[p:p + 3])
            p += 3
            plano[i:i + largo] = m
            i += largo
        out.append(plano.reshape(16, 16, 16))
    return out


# ------------------------------------------------------------------------------------------------ mallas
CARAS = {   # direccion: (eje, signo)
    "east": (0, 1), "west": (0, -1), "up": (1, 1), "down": (1, -1), "south": (2, 1), "north": (2, -1)}


def malla(vox):
    """Las caras de una pieza (en coordenadas del modelo, 0..16): lista de (cara, material, desde, hasta, al_borde). Cada
    cara junta los voxeles vecinos del mismo material en rectangulos (mallado voraz); `al_borde`: la cara esta en el borde
    del bloque (el juego la quita si el vecino es un bloque entero)."""
    out = []
    lleno = vox > 0
    for cara, (eje, s) in CARAS.items():
        # la capa de voxeles que tiene la cara libre hacia esa direccion
        vecino = np.zeros_like(lleno)
        if s > 0:
            sl_a = [slice(None)] * 3
            sl_b = [slice(None)] * 3
            sl_a[eje] = slice(0, 15)
            sl_b[eje] = slice(1, 16)
            vecino[tuple(sl_a)] = lleno[tuple(sl_b)]
        else:
            sl_a = [slice(None)] * 3
            sl_b = [slice(None)] * 3
            sl_a[eje] = slice(1, 16)
            sl_b[eje] = slice(0, 15)
            vecino[tuple(sl_a)] = lleno[tuple(sl_b)]
        libre = lleno & ~vecino
        for capa in range(16):
            sl = [slice(None)] * 3
            sl[eje] = capa
            m2 = np.where(libre[tuple(sl)], vox[tuple(sl)], 0)   # 2D: los otros dos ejes en orden
            if not m2.any():
                continue
            otros = [e for e in range(3) if e != eje]
            usado = np.zeros_like(m2, bool)
            for a in range(16):
                for b in range(16):
                    mat = m2[a, b]
                    if mat == 0 or usado[a, b]:
                        continue
                    # crecer en b
                    bb = b
                    while bb + 1 < 16 and m2[a, bb + 1] == mat and not usado[a, bb + 1]:
                        bb += 1
                    # crecer en a
                    aa = a
                    while aa + 1 < 16 and (m2[aa + 1, b:bb + 1] == mat).all() and not usado[aa + 1, b:bb + 1].any():
                        aa += 1
                    usado[a:aa + 1, b:bb + 1] = True
                    desde = [0, 0, 0]
                    hasta = [0, 0, 0]
                    desde[otros[0]], hasta[otros[0]] = a, aa + 1
                    desde[otros[1]], hasta[otros[1]] = b, bb + 1
                    plano = capa + 1 if s > 0 else capa
                    desde[eje] = hasta[eje] = plano
                    al_borde = plano in (0, 16)
                    out.append((cara, int(mat), tuple(desde), tuple(hasta), al_borde))
    return out


# ------------------------------------------------------------------------------------------------ el lienzo
class Lienzo:
    """Un lienzo de W x H x D bloques a 16 voxeles por bloque, mirando al norte: x hacia el este, y hacia arriba y z hacia
    dentro (el sur). Empieza lleno de `fondo` (0: aire)."""

    def __init__(self, W, H, D, fondo=0):
        self.W, self.H, self.D = W, H, D
        self.v = np.full((W * R, H * R, D * R), fondo, np.uint8)

    @property
    def forma(self):
        return self.v.shape

    def rejilla(self):
        """Los centros de los voxeles (x, y, z), cada uno del tamano del lienzo."""
        X = np.arange(self.v.shape[0])[:, None, None] + 0.5
        Y = np.arange(self.v.shape[1])[None, :, None] + 0.5
        Z = np.arange(self.v.shape[2])[None, None, :] + 0.5
        return tuple(np.broadcast_to(a, self.v.shape) for a in (X, Y, Z))

    def caja(self, x0, y0, z0, x1, y1, z1, m):
        """Una caja de voxeles [x0, x1) ... (en voxeles; se recorta al lienzo)."""
        a = [max(0, int(round(c))) for c in (x0, y0, z0)]
        b = [min(s, int(round(c))) for c, s in zip((x1, y1, z1), self.v.shape)]
        if a[0] < b[0] and a[1] < b[1] and a[2] < b[2]:
            self.v[a[0]:b[0], a[1]:b[1], a[2]:b[2]] = m

    def donde(self, mascara, m):
        self.v[mascara] = m

    def cortar(self, familia, llenos=None, vacio="minecraft:air"):
        """Las celdas: {(i, j, k): (bloque, props)}; las tallas como (familia, {"vox": voxeles}) —`colocar` las gira y les da
        su pieza—; `llenos` = {material: bloque} para las celdas llenas de un solo material (si no esta, es una talla)."""
        llenos = FAMILIAS[familia.id]["llenos"] if llenos is None else llenos
        out = {}
        for i in range(self.W):
            for j in range(self.H):
                for k in range(self.D):
                    sub = self.v[i * R:(i + 1) * R, j * R:(j + 1) * R, k * R:(k + 1) * R]
                    if (sub == GUARDA).all():
                        continue
                    sub = np.where(sub == GUARDA, 0, sub)
                    if not sub.any():
                        out[(i, j, k)] = (vacio, {})
                        continue
                    u = np.unique(sub)
                    if len(u) == 1 and int(u[0]) in llenos:
                        out[(i, j, k)] = (llenos[int(u[0])], {})
                        continue
                    out[(i, j, k)] = (familia.id, {"vox": np.ascontiguousarray(sub)})
        return out


def girar(vox, facing):
    """Los voxeles de una pieza girados como el `y` de un estado (norte 0, este 90, sur 180, oeste 270): el punto (x, z) del
    bloque va a (16 - z, x) por cada 90."""
    veces = {"north": 0, "east": 1, "south": 2, "west": 3}[facing]
    for _ in range(veces):
        # r[15 - z, y, x] = v[x, y, z]
        vox = np.transpose(vox, (2, 1, 0))[::-1, :, :]
    return np.ascontiguousarray(vox)


def colocar(obra, celdas, origen, facing="north", familias=None):
    """Pone las celdas de un lienzo cortado en la obra: la celda (0, 0, 0) en `origen` y girado hacia `facing` (el frente del
    lienzo mira hacia ahi). Las tallas se giran y se apuntan en su familia (`familias`: {id: Familia}; por defecto la de
    `colocar.familias`)."""
    familias = familias or colocar.familias
    ox, oy, oz = origen
    for (i, j, k), (b, props) in celdas.items():
        if facing == "north":
            x, z = ox + i, oz + k
        elif facing == "east":
            x, z = ox - k, oz + i
        elif facing == "south":
            x, z = ox - i, oz - k
        else:
            x, z = ox + k, oz - i
        p = dict(props)
        if "vox" in p:
            fam = familias[b]
            clave = (id(p["vox"]), facing)
            pz = colocar._cache.get(clave)
            if pz is None:
                pz = fam.pieza(girar(p["vox"], facing))
                colocar._cache[clave] = pz
                colocar._vivos.append(p["vox"])
            p = {"pieza": pz}
        obra.poner(x, oy + j, z, b, **p)


colocar.familias = {}
colocar._cache = {}
colocar._vivos = []   # (para que los id() de la cache no se reutilicen)


# ------------------------------------------------------------------------------------------------ dibujos en el plano
def sdf(mascara):
    """La distancia con signo a una mascara 2D (negativa dentro), en voxeles."""
    fuera = ndimage.distance_transform_edt(~mascara)
    dentro = ndimage.distance_transform_edt(mascara)
    return np.where(mascara, -dentro + 0.5, fuera - 0.5)


def plano(ancho, alto):
    """Las coordenadas (u, v) de los centros de un plano de ancho x alto voxeles."""
    U = np.arange(ancho)[:, None] + 0.5
    V = np.arange(alto)[None, :] + 0.5
    return U, V


def arco_apuntado(U, V, a, b, arranque, radio=None, alto_max=None):
    """El hueco de un arco apuntado de a a b (u) que arranca en v = arranque: lo de debajo del arranque entre a y b y, encima,
    la interseccion de los dos circulos de `radio` (por defecto el ancho: arco equilatero) con los centros en el arranque."""
    w = b - a
    r = w if radio is None else radio
    ca = (b - r, arranque)
    cb = (a + r, arranque)
    abajo = (U >= a) & (U <= b) & (V <= arranque)
    arriba = (V > arranque) & ((U - ca[0]) ** 2 + (V - ca[1]) ** 2 <= r * r) & ((U - cb[0]) ** 2 + (V - cb[1]) ** 2 <= r * r)
    m = abajo | arriba
    if alto_max is not None:
        m &= V <= alto_max
    return m


def alto_arco(w, r=None):
    """Lo que sube un arco apuntado de ancho w y radio r por encima de su arranque."""
    r = w if r is None else r
    return math.sqrt(max(0.0, r * r - (r - w / 2) ** 2))


def circulo(U, V, cu, cv, r):
    return (U - cu) ** 2 + (V - cv) ** 2 <= r * r


def lobulado(U, V, cu, cv, r, lobulos, r_lobulo, giro=0.0):
    """Un circulo de lobulos (trebol, cuadrifolio...): la union de `lobulos` circulos de radio r_lobulo alrededor de (cu, cv)
    a distancia r - r_lobulo."""
    m = np.zeros(np.broadcast(U, V).shape, bool)
    d = r - r_lobulo
    for i in range(lobulos):
        a = giro + 2 * math.pi * i / lobulos
        m |= circulo(U, V, cu + d * math.sin(a), cv + d * math.cos(a), r_lobulo)
    return m


def extruir(lienzo, mascara_de_z, m, x0=0, y0=0, z0=0, z1=None):
    """Llena con el material m, en cada z de [z0, z1), lo que `mascara_de_z(z)` (una mascara 2D del plano x, y del lienzo, o
    de un trozo que empieza en x0, y0) marca."""
    z1 = lienzo.v.shape[2] if z1 is None else z1
    for z in range(z0, z1):
        mk = mascara_de_z(z)
        if mk is None:
            continue
        sx, sy = mk.shape
        sub = lienzo.v[x0:x0 + sx, y0:y0 + sy, z]
        sub[mk[:sub.shape[0], :sub.shape[1]]] = m


def vaciar(lienzo, mascara_de_z, x0=0, y0=0, z0=0, z1=None):
    extruir(lienzo, mascara_de_z, 0, x0, y0, z0, z1)


# ------------------------------------------------------------------------------------------------ el mundo en voxeles
def girar_lienzo(v, facing):
    """Un lienzo entero (voxeles) girado como `girar` (el frente del lienzo, que mira al norte, pasa a mirar a `facing`)."""
    veces = {"north": 0, "east": 1, "south": 2, "west": 3}[facing]
    for _ in range(veces):
        v = np.transpose(v, (2, 1, 0))[::-1, :, :]
    return v


class MundoVox:
    """Donde se juntan las piezas de una obra: cada celda es un bloque entero (en la obra) o, si alguna pieza la toca, sus
    voxeles (las piezas se mezclan: lo GUARDA de una deja lo que habia). Al final, `volcar` pasa cada celda a su bloque: lo
    lleno de un solo material a su bloque entero, lo vacio a aire y lo demas a una talla de la familia."""

    def __init__(self, obra, familia):
        self.o = obra
        self.fam = familia
        self.llenos = FAMILIAS[familia.id]["llenos"]
        self.bloque_de = {"darkcraft:" + b: m for m, b in self.llenos.items()}
        self.celdas = {}
        self.ajenos = 0

    def bloque(self, x, y, z, b, **props):
        """Un bloque normal (quita los voxeles que hubiera en la celda)."""
        self.celdas.pop((x, y, z), None)
        self.o.poner(x, y, z, b, **props)

    def caja(self, x0, y0, z0, x1, y1, z1, b, **props):
        xa, xb = sorted((x0, x1))
        ya, yb = sorted((y0, y1))
        za, zb = sorted((z0, z1))
        if self.celdas:
            for k in [k for k in self.celdas if xa <= k[0] <= xb and ya <= k[1] <= yb and za <= k[2] <= zb]:
                del self.celdas[k]
        self.o.caja(xa, ya, za, xb, yb, zb, b, **props)

    def _voxeles_de(self, x, y, z):
        """Los voxeles de una celda (los suyos o los del bloque que haya, si es uno de los llenos de la familia)."""
        c = self.celdas.get((x, y, z))
        if c is not None:
            return c
        s = self.o.que(x, y, z)
        if s in ("#nada", "minecraft:air"):
            return np.zeros((R, R, R), np.uint8)
        b = s.split("[")[0]
        m = self.bloque_de.get(b)
        if m is not None:
            return np.full((R, R, R), m, np.uint8)
        return None

    def pieza(self, lienzo, esquina, facing="north"):
        """Pone un lienzo girado hacia `facing` con su esquina de abajo (la x, y, z mas pequenas, ya girado) en `esquina`."""
        v = girar_lienzo(lienzo.v if isinstance(lienzo, Lienzo) else lienzo, facing)
        X0, Y0, Z0 = esquina
        nx, ny, nz = (s // R for s in v.shape)
        for i in range(nx):
            for j in range(ny):
                for k in range(nz):
                    sub = v[i * R:(i + 1) * R, j * R:(j + 1) * R, k * R:(k + 1) * R]
                    g = sub == GUARDA
                    if g.all():
                        continue
                    pos = (X0 + i, Y0 + j, Z0 + k)
                    if not self.o.dentro(*pos):
                        continue
                    if g.any():
                        antes = self._voxeles_de(*pos)
                        if antes is None:
                            self.ajenos += 1
                            antes = np.zeros((R, R, R), np.uint8)
                        nuevo = np.where(g, antes, sub)
                    else:
                        nuevo = sub.copy()
                    self.celdas[pos] = nuevo.astype(np.uint8)

    def volcar(self):
        """Pasa las celdas de voxeles a bloques (y vacia la lista)."""
        n_t = 0
        for (x, y, z), v in self.celdas.items():
            u = np.unique(v)
            if len(u) == 1:
                m = int(u[0])
                if m == 0:
                    self.o.poner(x, y, z, "minecraft:air")
                    continue
                if m in self.llenos:
                    self.o.poner(x, y, z, self.llenos[m])
                    continue
            self.o.poner(x, y, z, self.fam.id, pieza=self.fam.pieza(v))
            n_t += 1
        self.celdas = {}
        return n_t
