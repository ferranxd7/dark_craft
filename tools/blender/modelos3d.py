"""Lo comun de los objetos hechos en Blender (parte 12g, 3-12-2026; el formulario de 60, respuesta 60: "quiero que gastes
Blender para hacer las vallas y demas cosas"; el estilo de siempre: "basandose en el Minecraft, no ultra realista").

Cada objeto es una geometria pura (`BASE` y la de cada modulo, como `vallas3d.CODIGO_GEOMETRIA`: solo math, random y
Vector / Matrix): en el Blender del usuario se arma con los de `mathutils` (para revisarlo con vistas: `BLENDER`, la escena,
un objeto `dc_<modelo>` por modelo y un material por hueco de textura, con las texturas del repositorio de un commit) y aqui
con `_Vector` / `_Matrix` (`guardar`: las caras de cada modelo en un JSON, las mismas que se ven en Blender). Todo en pixeles
del juego (1/16 de bloque; x este, y arriba, z sur), las uv 1:1 con las texturas (16 = la textura entera; siempre de 0 a 16:
en el juego cada textura es un trozo del atlas). `bloques.py` pone esas caras en modelos del cargador `darkcraft:poligonos`.

Las ayudas: `Pieza` (las caras: puntos, uv y hueco), `cara_hacia`, `tubo` (troncos, varas, asas, brazos), `caja`, `torno`
(lo redondo: un perfil que da la vuelta —jarras, copas, vasijas, barriles, velas, platos—, entero o con un trozo cortado),
`esfera` (manzanas, bultos), `llama` (dos planos cruzados con la llamita: los huecos de `SIN_SOMBRA` van sin sombra, como la
llama de las velas del mod), `prisma` (un perfil de x e y alargado en z: lo de los soportes) y `girada` / `rot`.
"""
import json
import math
import os

# los huecos que van sin sombra (como las llamas de los modelos de caja: "shade": false) y los que van a plena luz ("l": 1; las
# llamas de las antorchas de la parte 13d1: relucen tambien a oscuras)
SIN_SOMBRA = {"llama", "cuerno"}
A_PLENA_LUZ = {"llama", "cuerno"}

BASE = r'''
# ---------------------------------------------------------------- lo que se arma: caras con su hueco y sus uv
class Pieza:
    """Las caras de un modelo, en pixeles del juego (x este, y arriba, z sur): cada una con sus puntos (en el orden que da la
    normal hacia fuera), sus uv (en pixeles de la textura, v hacia abajo, como en el juego) y su hueco."""
    def __init__(self):
        self.caras = []

    def cara(self, pts, uvs, hueco):
        self.caras.append(([Vector(p) for p in pts], [tuple(u) for u in uvs], hueco))

    def extender(self, otra, m=None):
        for pts, uvs, h in otra.caras:
            self.caras.append(([m @ p if m is not None else p.copy() for p in pts], list(uvs), h))

def _normal(pts):
    n = Vector((0, 0, 0))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n.normalized() if n.length > 1e-9 else n

def cara_hacia(P, pts, uvs, hueco, fuera):
    """Una cara con su normal hacia `fuera` (si no, al reves)."""
    if _normal([Vector(p) for p in pts]).dot(Vector(fuera)) < 0:
        pts = list(reversed(pts))
        uvs = list(reversed(uvs))
    P.cara(pts, uvs, hueco)

def ruido1(sem, t):
    """Un ruido suave de una variable (suma de senos con fases de la semilla), de -1 a 1."""
    r = random.Random(sem)
    s = 0.0
    for k in (1.0, 2.3, 4.1):
        s += math.sin(t * k * 0.55 + r.uniform(0, 6.283)) / k
    return s / 1.6

# ---------------------------------------------------------------- un tubo (troncos, varas)
def tubo(P, eje, radios, lados, giro0, giros, hueco, u0=0.0, v_de=None, tapa_ini=None, tapa_fin=None, dir_eje=None,
         uv_tapa=None, mover=None, transporte=False):
    """Un tubo de `lados` caras a lo largo de `eje` (puntos), con `radios[i]` y el giro `giros[i]` (radianes) en cada uno;
    las caras van dando la vuelta con el giro (la corteza se tuerce). `v_de(i)`: la v de cada anillo (en pixeles); la u, la
    vuelta (de u0 en adelante, el ancho de cada cara el de su lado). `tapa_ini` / `tapa_fin`: el hueco de las tapas (o None:
    abierto). Los anillos van en el plano perpendicular a `dir_eje` (si no, al tramo). `mover(i, j, p)`: el punto j del anillo
    i, cambiado (la testa en bisel). La u de la vuelta entera, como mucho de u0 a 16 (el juego no deja salir de la textura).
    `transporte`: los anillos siguen al anterior (el marco que menos gira: para las asas y los brazos que se doblan de lo
    tumbado a lo vertical; si no, el marco salta y las caras se cruzan). Devuelve los anillos."""
    anillos = []
    n = len(eje)
    previo = None
    for i in range(n):
        if dir_eje is not None:
            d = Vector(dir_eje).normalized()
        else:
            a = eje[max(0, i - 1)]
            b = eje[min(n - 1, i + 1)]
            d = (Vector(b) - Vector(a)).normalized()
        if transporte and previo is not None:
            e1 = (previo - d * previo.dot(d)).normalized()
        else:
            ref = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
            e1 = ref.cross(d).normalized()
        previo = e1
        e2 = d.cross(e1).normalized()
        c = Vector(eje[i])
        an = []
        for j in range(lados):
            ang = giro0 + giros[i] + 2 * math.pi * j / lados
            q = c + (e1 * math.cos(ang) + e2 * math.sin(ang)) * radios[i]
            an.append(mover(i, j, q) if mover else q)
        anillos.append(an)
    # las caras de los lados: la u de cada lado (el ancho del lado, en el radio de en medio)
    rm = sum(radios) / len(radios)
    w = min(2 * math.pi * rm / lados, (16.0 - u0) / lados)
    for i in range(n - 1):
        va = v_de(i) if v_de else 0.0
        vb = v_de(i + 1) if v_de else 0.0
        for j in range(lados):
            j2 = (j + 1) % lados
            ua, ub = u0 + j * w, u0 + (j + 1) * w
            pts = [anillos[i][j], anillos[i][j2], anillos[i + 1][j2], anillos[i + 1][j]]
            uvs = [(ua, va), (ub, va), (ub, vb), (ua, vb)]
            centro = (Vector(eje[i]) + Vector(eje[i + 1])) / 2
            fuera = (pts[0] + pts[1] + pts[2] + pts[3]) / 4 - centro
            cara_hacia(P, pts, uvs, hueco, fuera)
    for tapa, i, signo in ((tapa_ini, 0, -1), (tapa_fin, n - 1, 1)):
        if tapa is None:
            continue
        c = Vector(eje[i])
        d = (Vector(eje[min(n - 1, i + 1)]) - Vector(eje[max(0, i - 1)])).normalized() * signo
        pts = anillos[i]
        if uv_tapa is not None:
            uvs = [uv_tapa(p, c) for p in pts]
        else:
            uvs = [(8 + (p - c).x, 8 + (p - c).z) for p in pts]
        cara_hacia(P, pts, uvs, tapa, d)
    return anillos

def caja(P, a, b, hueco, caras="nsewud", uvs=None):
    """Una caja de a a b (pixeles) con sus uv como las del juego (las de cada cara, de su sitio en el bloque)."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    if "n" in caras:
        cara_hacia(P, [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)],
                   [(16 - x1, 16 - y0), (16 - x0, 16 - y0), (16 - x0, 16 - y1), (16 - x1, 16 - y1)], hueco, (0, 0, -1))
    if "s" in caras:
        cara_hacia(P, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
                   [(x0, 16 - y0), (x1, 16 - y0), (x1, 16 - y1), (x0, 16 - y1)], hueco, (0, 0, 1))
    if "w" in caras:
        cara_hacia(P, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
                   [(z0, 16 - y0), (z1, 16 - y0), (z1, 16 - y1), (z0, 16 - y1)], hueco, (-1, 0, 0))
    if "e" in caras:
        cara_hacia(P, [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)],
                   [(16 - z1, 16 - y0), (16 - z0, 16 - y0), (16 - z0, 16 - y1), (16 - z1, 16 - y1)], hueco, (1, 0, 0))
    if "u" in caras:
        cara_hacia(P, [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)],
                   [(x0, z1), (x1, z1), (x1, z0), (x0, z0)], hueco, (0, 1, 0))
    if "d" in caras:
        cara_hacia(P, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
                   [(x0, 16 - z0), (x1, 16 - z0), (x1, 16 - z1), (x0, 16 - z1)], hueco, (0, -1, 0))

def girada(P, m):
    Q = Pieza()
    Q.extender(P, m)
    return Q

def rot(eje, grados, centro):
    c = Vector(centro)
    return Matrix.Translation(c) @ Matrix.Rotation(math.radians(grados), 4, eje) @ Matrix.Translation(-c)

# ---------------------------------------------------------------- lo redondo
def _reparto_u(lados, circ, u0=0.0):
    """Como repartir la u de una vuelta de `lados` caras con `circ` pixeles de largo: k veces la textura (la que mas se acerca a
    la vuelta de verdad, que divida a `lados`), cada cara su ancho; la u de la cara j, (ua, ub) siempre dentro de 0..16."""
    mejor = 1
    for k in range(1, lados + 1):
        if lados % k == 0 and abs(k * 16.0 - circ) < abs(mejor * 16.0 - circ):
            mejor = k
    por = lados // mejor
    w = (16.0 - u0) / por
    return lambda j: (u0 + (j % por) * w, u0 + (j % por + 1) * w)

def torno(P, perfil, lados, hueco, cx=8.0, cz=8.0, giro0=0.0, a0=0.0, a1=None, dentro=False, tapa_abajo=None,
          tapa_arriba=None, v0=0.0, cortes=None, uv_tapa=None):
    """Lo redondo: el perfil [(r, y), ...] (de abajo arriba; r el radio en esa y) dando la vuelta alrededor del eje vertical
    por (cx, cz), en `lados` caras. `a0`..`a1`: solo ese trozo de la vuelta (radianes; `cortes`: el hueco de las dos caras del
    corte, del eje al perfil). `dentro`: las caras miran hacia el eje (lo de dentro de una copa). La u da la vuelta (las veces de
    la textura que mas se acercan a lo que mide: `_reparto_u`); la v, a lo largo del perfil desde `v0` (si pasa de 16, se
    aprieta). `tapa_abajo` / `tapa_arriba`: el hueco de las tapas (el disco de abajo y el de arriba)."""
    entera = a1 is None
    if entera:
        a1 = a0 + 2 * math.pi
    pasos = lados if entera else max(1, lados)
    angs = [giro0 + a0 + (a1 - a0) * j / pasos for j in range(pasos + 1)]
    # las v del perfil (el largo de cada tramo)
    vs = [0.0]
    for i in range(1, len(perfil)):
        (ra, ya), (rb, yb) = perfil[i - 1][:2], perfil[i][:2]
        vs.append(vs[-1] + math.hypot(rb - ra, yb - ya))
    k = min(1.0, (16.0 - v0) / vs[-1]) if vs[-1] > 0 else 1.0
    vs = [v0 + v * k for v in vs]
    rm = max(max(p[0] for p in perfil), 0.3)
    reparto = _reparto_u(pasos, 2 * math.pi * rm * (a1 - a0) / (2 * math.pi))
    def punto(r, y, a):
        return Vector((cx + r * math.cos(a), y, cz + r * math.sin(a)))
    for i in range(len(perfil) - 1):
        (ra, ya), (rb, yb) = perfil[i][:2], perfil[i + 1][:2]
        h = perfil[i][2] if len(perfil[i]) > 2 else hueco
        if ra < 1e-6 and rb < 1e-6:
            continue
        for j in range(pasos):
            aa, ab = angs[j], angs[j + 1]
            ua, ub = reparto(j)
            pts = [punto(ra, ya, aa), punto(ra, ya, ab), punto(rb, yb, ab), punto(rb, yb, aa)]
            uvs = [(ua, vs[i]), (ub, vs[i]), (ub, vs[i + 1]), (ua, vs[i + 1])]
            if ra < 1e-6:
                pts, uvs = pts[1:], uvs[1:]
            elif rb < 1e-6:
                pts, uvs = pts[:3], uvs[:3]
            am = (aa + ab) / 2
            # hacia fuera: la normal del perfil en ese tramo (hacia el exterior), girada al angulo
            dr, dy = rb - ra, yb - ya
            nr, ny = dy, -dr
            fuera = (nr * math.cos(am), ny, nr * math.sin(am))
            if dentro:
                fuera = (-fuera[0], -fuera[1], -fuera[2])
            cara_hacia(P, pts, uvs, h, fuera)
    for tapa, (r, y), signo in ((tapa_abajo, perfil[0][:2], -1), (tapa_arriba, perfil[-1][:2], 1)):
        if tapa is None or r < 1e-6:
            continue
        pts = [punto(r, y, a) for a in angs[:pasos]] if entera else [Vector((cx, y, cz))] + [punto(r, y, a) for a in angs]
        uvs = [uv_tapa(p) if uv_tapa else (8 + (p.x - cx), 8 + (p.z - cz)) for p in pts]
        cara_hacia(P, pts, uvs, tapa, (0, signo * (-1 if dentro else 1), 0))
    if cortes is not None and not entera:
        for a, signo in ((angs[0], -1), (angs[-1], 1)):
            pts = [Vector((cx, perfil[0][1], cz))] + [punto(p[0], p[1], a) for p in perfil] + [Vector((cx, perfil[-1][1], cz))]
            fuera = (-math.sin(a) * signo, 0, math.cos(a) * signo)
            uvs = [(8 + (q.x - cx) * math.cos(a) + (q.z - cz) * math.sin(a), 16 - q.y) for q in pts]
            # (en triangulos desde el eje: el perfil puede no ser convexo)
            for t in range(1, len(pts) - 1):
                cara_hacia(P, [pts[0], pts[t], pts[t + 1]], [uvs[0], uvs[t], uvs[t + 1]], cortes, fuera)

def esfera(P, c, r, hueco, lados=8, pisos=5, escala=(1.0, 1.0, 1.0), u0=0.0, v0=0.0, tam=16.0):
    """Una esfera (o un bulto: `escala` en x, y, z) de `lados` caras por vuelta y `pisos` de arriba abajo; la uv, la vuelta
    en u y de arriba abajo en v (del trozo `tam` de la textura que empieza en u0, v0)."""
    cx, cy, cz = c
    an = []
    for i in range(pisos + 1):
        th = math.pi * i / pisos
        fila = []
        for j in range(lados):
            ph = 2 * math.pi * j / lados
            fila.append(Vector((cx + r * escala[0] * math.sin(th) * math.cos(ph), cy + r * escala[1] * math.cos(th),
                                cz + r * escala[2] * math.sin(th) * math.sin(ph))))
        an.append(fila)
    for i in range(pisos):
        for j in range(lados):
            j2 = (j + 1) % lados
            ua, ub = u0 + tam * j / lados, u0 + tam * (j + 1) / lados
            va, vb = v0 + tam * i / pisos, v0 + tam * (i + 1) / pisos
            pts = [an[i][j], an[i][j2], an[i + 1][j2], an[i + 1][j]]
            uvs = [(ua, va), (ub, va), (ub, vb), (ua, vb)]
            if i == 0:
                pts, uvs = [pts[0], pts[2], pts[3]], [uvs[0], uvs[2], uvs[3]]
            elif i == pisos - 1:
                pts, uvs = pts[:3], uvs[:3]
            m = (pts[0] + pts[1] + pts[2]) / 3
            cara_hacia(P, pts, uvs, hueco, m - Vector(c))

def llama(P, x, y, z, ancho, alto, hueco="llama"):
    """Una llama: dos planos que se cruzan en diagonal con la textura entera, por las dos caras (sin sombra)."""
    w = ancho / 2
    for ang in (45, -45):
        a = math.radians(ang)
        dx, dz = w * math.cos(a), w * math.sin(a)
        pts = [(x - dx, y, z - dz), (x + dx, y, z + dz), (x + dx, y + alto, z + dz), (x - dx, y + alto, z - dz)]
        uvs = [(0, 16), (16, 16), (16, 0), (0, 0)]
        n = (-math.sin(a), 0, math.cos(a))
        cara_hacia(P, pts, uvs, hueco, n)
        cara_hacia(P, list(reversed(pts)), list(reversed(uvs)), hueco, (-n[0], 0, -n[2]))

def prisma(P, perfil, z0, z1, hueco, hueco_cara=None):
    """Un perfil [(x, y), ...] (en orden; convexo o no) alargado de z0 a z1: los lados (cada tramo del perfil) con la veta a lo
    largo de z, y las dos caras (en triangulos desde el primer punto si es convexo; si no, por tiras verticales:
    `hueco_cara`)."""
    n = len(perfil)
    cxm = sum(p[0] for p in perfil) / n
    cym = sum(p[1] for p in perfil) / n
    u = 0.0
    for i in range(n):
        (xa, ya), (xb, yb) = perfil[i], perfil[(i + 1) % n]
        w = math.hypot(xb - xa, yb - ya)
        fuera = (yb - ya, -(xb - xa), 0)
        # (el sentido del perfil: si va al reves, la normal tambien)
        if (xa + xb) / 2 - cxm != 0 or (ya + yb) / 2 - cym != 0:
            fx, fy = (xa + xb) / 2 - cxm, (ya + yb) / 2 - cym
            if fx * fuera[0] + fy * fuera[1] < 0:
                fuera = (-fuera[0], -fuera[1], 0)
        uu = u % 16.0
        if uu + w > 16.0:
            uu = max(0.0, 16.0 - w)
        cara_hacia(P, [(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)],
                   [(uu, z0), (uu + w, z0), (uu + w, z1), (uu, z1)], hueco, fuera)
        u += w
    hc = hueco_cara or hueco
    for z, s in ((z0, -1), (z1, 1)):
        pts = [(x, y, z) for x, y in perfil]
        uvs = [(x, 16 - y) for x, y in perfil]
        for t in range(1, n - 1):
            cara_hacia(P, [pts[0], pts[t], pts[t + 1]], [uvs[0], uvs[t], uvs[t + 1]], hc, (0, 0, s))
'''


# ------------------------------------------------------------------ fuera de Blender: la misma geometria
class _Vector:
    """Lo de `mathutils.Vector` que usa la geometria (para hacer fuera de Blender las mismas caras que se ven en el)."""
    __slots__ = ("x", "y", "z")

    def __init__(self, v=(0.0, 0.0, 0.0)):
        self.x, self.y, self.z = float(v[0]), float(v[1]), float(v[2])

    def __iter__(self):
        return iter((self.x, self.y, self.z))

    def __getitem__(self, i):
        return (self.x, self.y, self.z)[i]

    def __len__(self):
        return 3

    def __add__(self, o):
        return _Vector((self.x + o[0], self.y + o[1], self.z + o[2]))

    def __sub__(self, o):
        return _Vector((self.x - o[0], self.y - o[1], self.z - o[2]))

    def __mul__(self, k):
        return _Vector((self.x * k, self.y * k, self.z * k))

    __rmul__ = __mul__

    def __truediv__(self, k):
        return _Vector((self.x / k, self.y / k, self.z / k))

    def __neg__(self):
        return _Vector((-self.x, -self.y, -self.z))

    def dot(self, o):
        return self.x * o[0] + self.y * o[1] + self.z * o[2]

    def cross(self, o):
        return _Vector((self.y * o[2] - self.z * o[1], self.z * o[0] - self.x * o[2], self.x * o[1] - self.y * o[0]))

    @property
    def length(self):
        return (self.x * self.x + self.y * self.y + self.z * self.z) ** 0.5

    def normalized(self):
        n = self.length
        return _Vector((self.x / n, self.y / n, self.z / n)) if n > 0 else _Vector((0, 0, 0))

    def lerp(self, o, t):
        return _Vector((self.x + (o[0] - self.x) * t, self.y + (o[1] - self.y) * t, self.z + (o[2] - self.z) * t))

    def copy(self):
        return _Vector((self.x, self.y, self.z))


class _Matrix:
    """Lo de `mathutils.Matrix` que usa la geometria: 4 x 4, traslacion, giro por un eje, @ (con otra o con un punto)."""

    def __init__(self, m):
        self.m = m

    @staticmethod
    def Translation(v):
        return _Matrix([[1, 0, 0, v[0]], [0, 1, 0, v[1]], [0, 0, 1, v[2]], [0, 0, 0, 1]])

    @staticmethod
    def Rotation(ang, n, eje):
        c, s = math.cos(ang), math.sin(ang)
        if eje == "X":
            r = [[1, 0, 0], [0, c, -s], [0, s, c]]
        elif eje == "Y":
            r = [[c, 0, s], [0, 1, 0], [-s, 0, c]]
        else:
            r = [[c, -s, 0], [s, c, 0], [0, 0, 1]]
        return _Matrix([r[0] + [0], r[1] + [0], r[2] + [0], [0, 0, 0, 1]])

    def __matmul__(self, o):
        a = self.m
        if isinstance(o, _Matrix):
            b = o.m
            return _Matrix([[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)])
        x, y, z = o[0], o[1], o[2]
        return _Vector([a[i][0] * x + a[i][1] * y + a[i][2] * z + a[i][3] for i in range(3)])


def geometria(codigo):
    """Lo que define `codigo` (con `BASE` delante) hecho fuera de Blender."""
    ns = {"Vector": _Vector, "Matrix": _Matrix}
    exec("import math, random\n" + BASE + codigo, ns)
    return ns


def cara_de_corte(c):
    """Si la cara esta en una cara del bloque (todos sus puntos en ella) y mira hacia fuera: su nombre (el juego la quita si
    el vecino la tapa)."""
    p, n = c["p"], c["n"]
    for eje, val, nom, sig in ((0, 0, "west", -1), (0, 16, "east", 1), (1, 0, "down", -1), (1, 16, "up", 1),
                               (2, 0, "north", -1), (2, 16, "south", 1)):
        if all(abs(q[eje] - val) < 1e-3 for q in p) and n[eje] * sig > 0.99:
            return nom
    return None


def _uv_dentro(uvs):
    """Las uv de una cara metidas en 0..16 (el juego no deja salir de la textura): si se salen, se corren un numero entero de
    texturas (asi no cambia el dibujo) y, si aun asi miden mas de 16 (una caja de mas de un bloque), se aprietan. Las que ya
    estan dentro no se tocan."""
    out = [list(q) for q in uvs]
    for i in (0, 1):
        lo, hi = min(q[i] for q in out), max(q[i] for q in out)
        if lo >= -1e-6 and hi <= 16 + 1e-6:
            continue
        d = -16.0 * math.floor((lo + 1e-6) / 16.0)
        lo, hi = lo + d, hi + d
        k = 16.0 / (hi - lo) if hi - lo > 16.0 else 1.0
        for q in out:
            q[i] = min(16.0, max(0.0, (q[i] + d - lo) * k + (lo if k == 1.0 else 0.0)))
    return [tuple(q) for q in out]


def caras_de(P, ns):
    """Las caras de una pieza como las exporta Blender: los puntos redondeados a 4 decimales (como los vertices de la malla),
    las uv, la normal (la de los puntos) y lo de mas de 4 puntos en triangulos; sin las que no tienen 3 puntos distintos. Las
    de los huecos de `SIN_SOMBRA`, con "s": 0."""
    out = []
    for pts, uvs, h in P.caras:
        uvs = _uv_dentro(uvs)
        q = [(round(p.x, 4), round(p.y, 4), round(p.z, 4)) for p in pts]
        if len(set(q)) < 3:
            continue
        n = ns["_normal"]([_Vector(v) for v in q])
        idx = list(range(len(q)))
        trozos = [idx] if len(q) <= 4 else [[0, i, i + 1] for i in range(1, len(q) - 1)]
        for t in trozos:
            c = {"t": h, "p": [list(q[i]) for i in t], "uv": [[round(uvs[i][0], 4), round(uvs[i][1], 4)] for i in t],
                 "n": [round(n.x, 4), round(n.y, 4), round(n.z, 4)]}
            corte = cara_de_corte(c)
            if corte:
                c["c"] = corte
            if h in SIN_SOMBRA:
                c["s"] = 0
            if h in A_PLENA_LUZ:
                c["l"] = 1
            out.append(c)
    return out


def guardar(codigo, carpeta, nombres=None):
    """Escribe `<carpeta>/<modelo>.json` de cada modelo de `MODELOS` (o de los de `nombres`), con la misma geometria que se ve
    en Blender."""
    ns = geometria(codigo)
    os.makedirs(carpeta, exist_ok=True)
    for nombre, fn in ns["MODELOS"].items():
        if nombres and nombre not in nombres:
            continue
        caras = caras_de(fn(), ns)
        with open(os.path.join(carpeta, nombre + ".json"), "w") as f:
            json.dump({"modelo": nombre, "caras": caras}, f, separators=(",", ":"))
        print(nombre, len(caras), "caras")


# ------------------------------------------------------------------ en Blender: armar los modelos para verlos
BLENDER = r"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
__GEOMETRIA__

if ESCENA not in bpy.data.scenes:
    bpy.data.scenes.new(ESCENA)
esc = bpy.data.scenes[ESCENA]
bpy.context.window.scene = esc

def _png(data):
    # un PNG (de 8 bits, sin entrelazar: los del mod) a pixeles RGBA de 0 a 1, de abajo arriba como los quiere Blender; de las
    # tiras de fotogramas (las animadas), solo el primero (todo en memoria: nada se escribe en el ordenador)
    import zlib, struct
    pos, idat, plte, trns = 8, b"", None, None
    while pos < len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        t, c = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if t == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", c[:10])
        elif t == b"PLTE":
            plte = c
        elif t == b"tRNS":
            trns = c
        elif t == b"IDAT":
            idat += c
        elif t == b"IEND":
            break
    bpp = {6: 4, 2: 3, 0: 1, 4: 2, 3: 1}[ct]
    st = w * bpp
    raw = zlib.decompress(idat)
    filas, prev, i = [], bytearray(st), 0
    for y in range(h):
        f = raw[i]
        ln = bytearray(raw[i + 1:i + 1 + st])
        i += 1 + st
        for x in range(st):
            a = ln[x - bpp] if x >= bpp else 0
            b, cc = prev[x], (prev[x - bpp] if x >= bpp else 0)
            if f == 1:
                ln[x] = (ln[x] + a) & 255
            elif f == 2:
                ln[x] = (ln[x] + b) & 255
            elif f == 3:
                ln[x] = (ln[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - cc
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - cc)
                ln[x] = (ln[x] + (a if pa <= pb and pa <= pc else (b if pb <= pc else cc))) & 255
        filas.append(ln)
        prev = ln
    if h > w and h % w == 0:
        filas, h = filas[:w], w
    px = []
    for ln in reversed(filas):
        for x in range(w):
            if ct == 6:
                r, g, b, a = ln[4 * x:4 * x + 4]
            elif ct == 2:
                (r, g, b), a = ln[3 * x:3 * x + 3], 255
            elif ct == 4:
                r = g = b = ln[2 * x]
                a = ln[2 * x + 1]
            elif ct == 3:
                k = ln[x]
                r, g, b = plte[3 * k:3 * k + 3]
                a = trns[k] if trns and k < len(trns) else 255
            else:
                r = g = b = ln[x]
                a = 255
            px.extend((r / 255.0, g / 255.0, b / 255.0, a / 255.0))
    return w, h, px

def _imagen(tex):
    nom_img = "dc_tex_" + tex
    img = bpy.data.images.get(nom_img)
    if img is None and URL:
        try:
            import urllib.request
            w, h, px = _png(urllib.request.urlopen(URL + tex + ".png", timeout=30).read())
            img = bpy.data.images.new(nom_img, w, h, alpha=True)
            img.pixels = px
            img.pack()
        except Exception as ex:
            print("sin textura", tex, ex)
            img = None
    return img

def material(tex, alfa=False, sin_sombra=False):
    # (uno por textura: dc_tex_<textura>; por el tipo del nodo: con Blender en espanol se llama "BSDF Principista")
    nombre = "dc_" + tex
    m = bpy.data.materials.get(nombre)
    if m is not None:
        return m
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next((nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED"), None)
    salida = next((nd for nd in nt.nodes if nd.type == "OUTPUT_MATERIAL"), None) or nt.nodes.new("ShaderNodeOutputMaterial")
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], salida.inputs["Surface"])
    img = _imagen(tex)
    if img is not None:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = img
        tx.interpolation = "Closest"
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(tx.outputs["Alpha"], bsdf.inputs["Alpha"])
        if sin_sombra:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 1.5
    bsdf.inputs["Roughness"].default_value = 0.9
    if alfa:
        try:
            m.surface_render_method = "DITHERED"
        except Exception:
            pass
    return m

def objeto(nombre, P, texturas, donde=(0, 0, 0)):
    # el objeto dc_<nombre> con las caras de P: una malla con sus uv y un material por textura (texturas: hueco -> textura)
    on = "dc_" + nombre
    viejo = bpy.data.objects.get(on)
    if viejo is not None:
        bpy.data.objects.remove(viejo, do_unlink=True)
    me = bpy.data.meshes.new(on)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    huecos = sorted({h for _, _, h in P.caras})
    idx = {h: i for i, h in enumerate(huecos)}
    cache = {}
    for pts, uvs, h in P.caras:
        vs = []
        for p in pts:
            key = (round(p.x, 4), round(p.y, 4), round(p.z, 4))
            v = cache.get(key)
            if v is None:
                v = bm.verts.new(key)
                cache[key] = v
            vs.append(v)
        if len(set(vs)) < 3:
            continue
        try:
            f = bm.faces.new(vs)
        except ValueError:
            vs2 = [bm.verts.new(v.co) for v in vs]
            f = bm.faces.new(vs2)
        f.material_index = idx[h]
        for lp, (u, v) in zip(f.loops, uvs):
            lp[uvl].uv = (u / 16.0, 1.0 - v / 16.0)
    bm.to_mesh(me)
    bm.free()
    for h in huecos:
        me.materials.append(material(texturas.get(h, h), alfa=h in SIN_SOMBRA, sin_sombra=h in SIN_SOMBRA))
    ob = bpy.data.objects.new(on, me)
    esc.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = donde
    ob["dc_modelo"] = nombre
    return ob

def armar(nombres=None, paso=24.0, por_fila=6):
    hechos = []
    for i, (nombre, fn) in enumerate(MODELOS.items()):
        if nombres and nombre not in nombres:
            continue
        P = fn()
        col, fila = i % por_fila, i // por_fila
        tx = TEXTURAS.get(nombre, TEXTURAS) if isinstance(next(iter(TEXTURAS.values()), None), dict) else TEXTURAS
        objeto(nombre, P, tx, donde=(col * paso, fila * paso, 0))
        hechos.append((nombre, len(P.caras)))
    return hechos

hechos = armar(NOMBRES)
print("armados", hechos)
"""


def codigo_blender(geometria, escena, url_base, texturas, nombres=None):
    """El codigo para el Blender del usuario: arma los modelos de `geometria` en la escena `escena` (las texturas de
    `url_base` + nombre + .png; `texturas`: hueco -> textura, o modelo -> {hueco: textura})."""
    return ("ESCENA = " + repr(escena) + "\nURL = " + repr(url_base) + "\nTEXTURAS = " + repr(texturas) + "\nNOMBRES = "
            + repr(nombres) + "\nSIN_SOMBRA = " + repr(sorted(SIN_SOMBRA)) + "\n"
            + BLENDER.replace("__GEOMETRIA__", BASE + geometria))
