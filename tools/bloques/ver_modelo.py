"""Ver bloques del mod sin abrir el juego: un dibujante por software de los modelos de bloque (JSON de Minecraft) con sus
texturas, en una escena de bloques puestos con sus propiedades (lee los estados: `variants` y `multipart`).

Uso desde Python:
    import ver_modelo as V
    esc = V.Escena()
    esc.poner((0, 0, 0), "darkcraft:rama_roble", {"up": "true", "north": "true", ...})
    esc.dibujar("salida.png", ancho=900, alto=700)

Los modelos de Minecraft (padres como `block/cube_all`, `block/cross`, `block/stairs`...) se leen de
/tmp/cp/cpjars/client-extra.jar (solo para dibujar: no se copia nada). La primera variante de cada estado (sin azar).
"""
import json
import math
import os
import zipfile

import numpy as np
from PIL import Image

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets")
JAR = "/tmp/cp/cpjars/client-extra.jar"
_jar = None


def _leer(ns, ruta):
    """Un fichero de assets: del mod (si es darkcraft) o del jar de Minecraft."""
    global _jar
    if ns == "darkcraft":
        with open(os.path.join(ASSETS, ns, ruta), "rb") as f:
            return f.read()
    if _jar is None:
        _jar = zipfile.ZipFile(JAR)
    return _jar.read(f"assets/{ns}/{ruta}")


def _ref(r):
    return r.split(":", 1) if ":" in r else ("minecraft", r)


_modelos = {}
_texturas = {}
_crudos = {}
_estados = {}


def _crudo(ref):
    """El JSON del modelo tal cual (sin los padres)."""
    if ref not in _crudos:
        ns, ruta = _ref(ref)
        _crudos[ref] = json.loads(_leer(ns, f"models/{ruta}.json"))
    return _crudos[ref]


def modelo(ref):
    """El modelo con sus padres resueltos: (elementos, texturas)."""
    if ref in _modelos:
        return _modelos[ref]
    ns, ruta = _ref(ref)
    m = json.loads(_leer(ns, f"models/{ruta}.json"))
    elementos, texturas = None, {}
    if "parent" in m and not m["parent"].endswith("builtin/generated"):
        elementos, texturas = modelo(m["parent"])
        texturas = dict(texturas)
    texturas.update(m.get("textures", {}))
    if "elements" in m:
        elementos = m["elements"]
    _modelos[ref] = (elementos or [], texturas)
    return _modelos[ref]


def textura(ref, texs):
    while ref.startswith("#"):
        ref = texs.get(ref[1:], "minecraft:missingno")
    if ref in _texturas:
        return _texturas[ref]
    ns, ruta = _ref(ref)
    try:
        im = Image.open(__import__("io").BytesIO(_leer(ns, f"textures/{ruta}.png"))).convert("RGBA")
        a = np.asarray(im, dtype=float) / 255.0
        if a.shape[0] > a.shape[1]:   # animada: el primer fotograma
            a = a[:a.shape[1]]
    except Exception:
        a = np.zeros((16, 16, 4))
        a[..., 0] = a[..., 2] = 1
        a[..., 3] = 1
    _texturas[ref] = a
    return a


def estado(ref_bloque, props):
    """Los modelos (ref, x, y, uvlock) de un bloque con esas propiedades."""
    ns, nombre = _ref(ref_bloque)
    if ref_bloque not in _estados:
        _estados[ref_bloque] = json.loads(_leer(ns, f"blockstates/{nombre}.json"))
    bs = _estados[ref_bloque]
    out = []

    def toma(v):
        v = v[0] if isinstance(v, list) else v
        out.append((v["model"], v.get("x", 0), v.get("y", 0), v.get("uvlock", False)))

    def cumple(cond):
        if "OR" in cond:
            return any(cumple(c) for c in cond["OR"])
        for k, val in cond.items():
            if str(props.get(k, "")) not in str(val).split("|"):
                return False
        return True
    if "variants" in bs:
        for clave, v in bs["variants"].items():
            if clave == "" or all(props.get(p.split("=")[0]) == p.split("=")[1] for p in clave.split(",")):
                toma(v)
                break
    else:
        for parte in bs["multipart"]:
            if "when" not in parte or cumple(parte["when"]):
                toma(parte["apply"])
    return out


# ------------------------------------------------------------------ geometria

_CARAS = {
    # cara: (esquinas en funcion de (x0,y0,z0,x1,y1,z1), en el orden de los uv: arriba-izq, arriba-der, abajo-der, abajo-izq)
    "down": lambda a, b: [(a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2])],
    "up": lambda a, b: [(a[0], b[1], a[2]), (b[0], b[1], a[2]), (b[0], b[1], b[2]), (a[0], b[1], b[2])],
    "north": lambda a, b: [(b[0], b[1], a[2]), (a[0], b[1], a[2]), (a[0], a[1], a[2]), (b[0], a[1], a[2])],
    "south": lambda a, b: [(a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], a[1], b[2]), (a[0], a[1], b[2])],
    "west": lambda a, b: [(a[0], b[1], a[2]), (a[0], b[1], b[2]), (a[0], a[1], b[2]), (a[0], a[1], a[2])],
    "east": lambda a, b: [(b[0], b[1], b[2]), (b[0], b[1], a[2]), (b[0], a[1], a[2]), (b[0], a[1], b[2])],
}
_LUZ = {"up": 1.0, "down": 0.5, "north": 0.8, "south": 0.8, "east": 0.6, "west": 0.6}


def _uv_defecto(cara, a, b):
    if cara == "down":
        return [a[0], 16 - b[2], b[0], 16 - a[2]]
    if cara == "up":
        return [a[0], a[2], b[0], b[2]]
    if cara == "north":
        return [16 - b[0], 16 - b[1], 16 - a[0], 16 - a[1]]
    if cara == "south":
        return [a[0], 16 - b[1], b[0], 16 - a[1]]
    if cara == "west":
        return [a[2], 16 - b[1], b[2], 16 - a[1]]
    return [16 - b[2], 16 - b[1], 16 - a[2], 16 - a[1]]


def _rot(p, eje, ang, centro):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    x, y, z = p[0] - centro[0], p[1] - centro[1], p[2] - centro[2]
    if eje == "x":
        y, z = y * c - z * s, y * s + z * c
    elif eje == "y":
        x, z = x * c + z * s, -x * s + z * c
    else:
        x, y = x * c - y * s, x * s + y * c
    return (x + centro[0], y + centro[1], z + centro[2])


_NORMALES = {"up": (0, 1, 0), "down": (0, -1, 0), "north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0)}


class Escena:
    def __init__(self):
        self.quads = []   # (puntos 3D en bloques, uvs, textura, luz)
        self.ocultas = set()   # (las obras: las caras del cubo que tapa el vecino, en el mundo: no se dibujan)

    def poner(self, pos, bloque, props=None):
        for (ref, rx, ry, uvlock) in estado(bloque, props or {}):
            self.modelo(pos, ref, rx, ry)

    def modelo(self, pos, ref, rx=0, ry=0):
        crudo = _crudo(ref)
        if crudo.get("loader") == "darkcraft:rampa":
            return self._rampa(pos, crudo.get("forma", "recta"), modelo(ref)[1], rx, ry)
        if crudo.get("loader") == "darkcraft:poligonos":
            return self._poligonos(pos, crudo, modelo(ref)[1], rx, ry)
        elementos, texs = modelo(ref)
        for el in elementos:
            a, b = el["from"], el["to"]
            entero = a == [0, 0, 0] and b == [16, 16, 16]
            for cara, f in el.get("faces", {}).items():
                if self.ocultas and entero:
                    # hacia donde queda la cara en el mundo (con el giro del estado)
                    n = _NORMALES[cara]
                    q = _rot((8 + n[0] * 8, 8 + n[1] * 8, 8 + n[2] * 8), "x", -rx, (8, 8, 8))
                    q = _rot(q, "y", -ry, (8, 8, 8))
                    d = (round((q[0] - 8) / 8), round((q[1] - 8) / 8), round((q[2] - 8) / 8))
                    if any(_NORMALES[o] == d for o in self.ocultas):
                        continue
                pts = _CARAS[cara](a, b)
                uv = f.get("uv", _uv_defecto(cara, a, b))
                esquinas_uv = [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]
                r = f.get("rotation", 0) // 90
                if r:
                    # el giro de la textura en la cara (en el sentido de las agujas del reloj)
                    esquinas_uv = esquinas_uv[-r:] + esquinas_uv[:-r]
                if "rotation" in el:
                    ro = el["rotation"]
                    pts = [_rot(p, ro["axis"], ro["angle"], ro["origin"]) for p in pts]
                # el giro del estado (primero x, luego y, alrededor del centro del bloque; y gira al reves)
                pts = [_rot(p, "x", -rx, (8, 8, 8)) for p in pts]
                pts = [_rot(p, "y", -ry, (8, 8, 8)) for p in pts]
                pts = [(pos[0] + p[0] / 16, pos[1] + p[1] / 16, pos[2] + p[2] / 16) for p in pts]
                self.quads.append((pts, esquinas_uv, textura(f["texture"], texs), _LUZ[cara] if el.get("shade", True) else 1.0))

    def _poligonos(self, pos, crudo, texs, rx=0, ry=0):
        """Un modelo de caras sueltas (parte 11b: los tejados lisos; cargador darkcraft:poligonos, como ModeloPoligonos.java):
        cada cara con sus puntos (1/16), sus uv, su textura y su normal; la luz, como la de la rampa (la de arriba a la
        izquierda en lo inclinado). Con el giro del estado (parte 12g: los lados de las vallas) y los triangulos con el ultimo
        punto repetido (como en el juego)."""
        L = np.array([-0.45, 1.0, -0.55])
        L = L / np.linalg.norm(L)
        for c in crudo["caras"]:
            if self.ocultas and c.get("c") in self.ocultas:
                continue
            qs = [tuple(q) for q in c["p"]]
            nn = tuple(c["n"])
            if rx or ry:
                qs = [_rot(_rot(q, "x", -rx, (8, 8, 8)), "y", -ry, (8, 8, 8)) for q in qs]
                nn = _rot(_rot(nn, "x", -rx, (0, 0, 0)), "y", -ry, (0, 0, 0))
            uvs = [tuple(u) for u in c["uv"]]
            if len(qs) == 3:
                qs.append(qs[2])
                uvs.append(uvs[2])
            P = [(pos[0] + q[0] / 16, pos[1] + q[1] / 16, pos[2] + q[2] / 16) for q in qs]
            nn = np.array(nn, float)
            if abs(nn[1]) >= 0.3 and abs(nn[1]) < 0.99:
                luz = float(np.clip(0.35 + 0.75 * np.dot(nn, L), 0.45, 1.0)) if nn[1] > 0 else _LUZ["down"]
            elif abs(nn[1]) >= 0.99:
                luz = _LUZ["up"] if nn[1] > 0 else _LUZ["down"]
            else:
                luz = _LUZ["east"] if abs(nn[0]) > abs(nn[2]) else _LUZ["north"]
            if c.get("s", 1) == 0:
                luz = 1.0
            self.quads.append((P, uvs, textura("#" + c["t"], texs), luz))

    def _rampa(self, pos, forma, texs, rx, ry):
        """Una rampa (parte 10a), como la hace ModeloRampa.java en el juego: las caras con sus esquinas de verdad (la cuesta, la
        base y los lados en cuadrado o triangulo), giradas como el estado y con las uv de donde queda cada punto."""
        alt = {"recta": lambda x, z: x, "interior": max, "exterior": min}[forma]
        h00, h10, h11, h01 = (float(alt(x, z)) for x, z in ((0, 0), (1, 0), (1, 1), (0, 1)))
        caras = []
        if forma == "recta":
            caras.append(([(0, h00, 0), (0, h01, 1), (1, h11, 1), (1, h10, 0)], (0, 1, 0)))
        else:
            caras.append(([(0, h00, 0), (1, h11, 1), (1, h10, 0)], (0, 1, 0)))
            caras.append(([(0, h00, 0), (0, h01, 1), (1, h11, 1)], (0, 1, 0)))
        caras.append(([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], (0, -1, 0)))

        def lado(a, b, ha, hb, n):
            if ha <= 0 and hb <= 0:
                return
            if ha > 0 and hb > 0:
                caras.append(([a, b, (b[0], hb, b[2]), (a[0], ha, a[2])], n))
            elif ha > 0:
                caras.append(([a, b, (a[0], ha, a[2])], n))
            else:
                caras.append(([a, b, (b[0], hb, b[2])], n))
        lado((0, 0, 0), (1, 0, 0), h00, h10, (0, 0, -1))
        lado((1, 0, 0), (1, 0, 1), h10, h11, (1, 0, 0))
        lado((1, 0, 1), (0, 0, 1), h11, h01, (0, 0, 1))
        lado((0, 0, 1), (0, 0, 0), h01, h00, (-1, 0, 0))

        def girar(p):
            q = (p[0] * 16, p[1] * 16, p[2] * 16)
            q = _rot(q, "x", -rx, (8, 8, 8))
            q = _rot(q, "y", -ry, (8, 8, 8))
            return tuple(round(c / 16, 5) for c in q)
        for pts, n in caras:
            P = [girar(p) for p in pts]
            # la normal de verdad, girada (con el punto de enfrente: asi no importa el orden)
            a, b, c = np.array(P[0]), np.array(P[1]), np.array(P[2])
            nn = np.cross(b - a, c - a)
            nn = nn / (np.linalg.norm(nn) + 1e-9)
            centro = np.mean(np.array(P), axis=0)
            fuera = np.array(girar((0.5 + n[0], 0.5 + n[1], 0.5 + n[2]))) - np.array(girar((0.5, 0.5, 0.5)))
            if np.dot(nn, fuera) < 0:
                nn = -nn
            uvs = []
            if abs(nn[1]) >= 0.3:
                tex_k = "arriba" if nn[1] > 0 else "abajo"
                for q in P:
                    uvs.append((q[0] * 16, (q[2] if nn[1] > 0 else 1 - q[2]) * 16))
                # la cuesta, con la luz de arriba a la izquierda segun hacia donde mira (si no, no se ve que es una cuesta)
                L = np.array([-0.45, 1.0, -0.55])
                L = L / np.linalg.norm(L)
                luz = float(np.clip(0.35 + 0.75 * np.dot(nn, L), 0.45, 1.0)) if nn[1] > 0 else _LUZ["down"]
            else:
                en_x = abs(nn[0]) > abs(nn[2])
                for q in P:
                    u = (1 - q[2] if nn[0] > 0 else q[2]) if en_x else (q[0] if nn[2] > 0 else 1 - q[0])
                    uvs.append((u * 16, (1 - q[1]) * 16))
                tex_k = "lado"
                if len(P) == 3:
                    arriba = [i for i, q in enumerate(P) if q[1] > 0.999]
                    if len(arriba) == 1:
                        tex_k = "diagonal"
                        if uvs[arriba[0]][0] > 8:
                            uvs = [(16 - u, v) for u, v in uvs]
                luz = _LUZ["east"] if en_x else _LUZ["north"]
            if len(P) == 3:
                P = P + [P[2]]
                uvs = uvs + [uvs[2]]
            mundo = [(pos[0] + q[0], pos[1] + q[1], pos[2] + q[2]) for q in P]
            self.quads.append((mundo, uvs, textura(texs.get(tex_k, texs.get("lado")), texs), luz))

    def dibujar(self, salida, ancho=900, alto=700, giro=35, inclina=30, fondo=(70, 92, 120), escala=None):
        """Proyeccion ortografica: mirando desde el sureste (`giro` grados desde el sur hacia el este) y desde arriba."""
        g, t = math.radians(giro), math.radians(inclina)

        def proy(p):
            x, y, z = p
            u = x * math.cos(g) - z * math.sin(g)
            w = x * math.sin(g) + z * math.cos(g)
            v = -y * math.cos(t) + w * math.sin(t)
            d = w * math.cos(t) + y * math.sin(t)
            return u, v, d
        todos = [proy(p) for q in self.quads for p in q[0]]
        us = [a[0] for a in todos]
        vs = [a[1] for a in todos]
        if escala is None:
            escala = min((ancho - 40) / (max(us) - min(us) + 1e-6), (alto - 40) / (max(vs) - min(vs) + 1e-6))
        u0 = (ancho - escala * (max(us) - min(us))) / 2 - escala * min(us)
        v0 = (alto - escala * (max(vs) - min(vs))) / 2 - escala * min(vs)
        img = np.zeros((alto, ancho, 3))
        img[:] = np.array(fondo) / 255.0
        zb = np.full((alto, ancho), -1e9)
        for pts, uvs, tex, luz in self.quads:
            P = [proy(p) for p in pts]
            S = [(u0 + escala * a[0], v0 + escala * a[1], a[2]) for a in P]
            for tri in ((0, 1, 2), (0, 2, 3)):
                self._tri(img, zb, [S[i] for i in tri], [uvs[i] for i in tri], tex, luz)
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(salida)

    def dibujar_perspectiva(self, salida, cam, mira, fov=60.0, ancho=1280, alto=720, cielo=((84, 78, 104), (150, 144, 162)),
                            niebla=(150, 144, 162), lejos=260.0, sol=(-0.45, 0.75, -0.5)):
        """En perspectiva: la camara en `cam` mirando hacia `mira` (en bloques), con un cielo en degradado (arriba, abajo), la
        niebla segun la distancia (`lejos`: donde ya es casi todo niebla) y la luz de cada cara (la del juego por un sol)."""
        C = np.array(cam, float)
        f = np.array(mira, float) - C
        f /= np.linalg.norm(f)
        r = np.cross(f, (0, 1, 0))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        F = (alto / 2) / math.tan(math.radians(fov) / 2)
        img = np.zeros((alto, ancho, 3))
        t = np.linspace(0, 1, alto)[:, None]
        img[:] = ((np.array(cielo[0]) * (1 - t) + np.array(cielo[1]) * t) / 255.0)[:, None, :]
        zb = np.full((alto, ancho), -1e9)
        nb = np.array(niebla) / 255.0
        L = np.array(sol, float)
        L /= np.linalg.norm(L)
        for pts, uvs, tex, luz in self.quads:
            P = np.array(pts) - C
            z = P @ f
            if (z < 0.2).any():
                continue
            x = P @ r
            y = P @ u
            sx = ancho / 2 + x / z * F
            sy = alto / 2 - y / z * F
            if sx.max() < 0 or sx.min() > ancho or sy.max() < 0 or sy.min() > alto:
                continue
            # la luz por el sol (la normal de la cara) ademas de la del juego
            a, b, c = np.array(pts[0]), np.array(pts[1]), np.array(pts[2])
            nn = np.cross(b - a, c - a)
            ln = np.linalg.norm(nn)
            luz2 = luz
            if ln > 1e-9:
                nn /= ln
                # la cara mira hacia la camara (si no, la normal va al reves)
                if np.dot(nn, C - a) < 0:
                    nn = -nn
                luz2 = luz * (0.72 + 0.38 * max(0.0, float(np.dot(nn, L))))
            S = [(sx[i], sy[i], -z[i]) for i in range(len(pts))]
            for tri in ((0, 1, 2), (0, 2, 3)):
                self._tri(img, zb, [S[i] for i in tri], [uvs[i] for i in tri], tex, luz2)
        # la niebla, por la distancia de cada pixel (lo que no se ha pintado es cielo)
        d = -zb
        pintado = zb > -1e8
        k = np.clip(1 - np.exp(-np.maximum(d, 0) / lejos * 2.3), 0, 1) * pintado
        img = img * (1 - k[..., None]) + nb * k[..., None]
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(salida)

    @staticmethod
    def _tri(img, zb, S, UV, tex, luz):
        (x0, y0, d0), (x1, y1, d1), (x2, y2, d2) = S
        minx, maxx = int(max(0, math.floor(min(x0, x1, x2)))), int(min(img.shape[1] - 1, math.ceil(max(x0, x1, x2))))
        miny, maxy = int(max(0, math.floor(min(y0, y1, y2)))), int(min(img.shape[0] - 1, math.ceil(max(y0, y1, y2))))
        if minx > maxx or miny > maxy:
            return
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            return
        ys, xs = np.mgrid[miny:maxy + 1, minx:maxx + 1] + 0.5
        a = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / den
        b = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / den
        c = 1 - a - b
        dentro = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
        if not dentro.any():
            return
        d = a * d0 + b * d1 + c * d2
        u = a * UV[0][0] + b * UV[1][0] + c * UV[2][0]
        v = a * UV[0][1] + b * UV[1][1] + c * UV[2][1]
        h, w = tex.shape[:2]
        ti = np.clip((v / 16 * h).astype(int), 0, h - 1)
        tj = np.clip((u / 16 * w).astype(int), 0, w - 1)
        col = tex[ti, tj]
        # (a igual hondura gana lo que se dibuja despues: los dibujos de encima de un modelo, como en el juego)
        ver = dentro & (col[..., 3] > 0.1) & (d >= zb[miny:maxy + 1, minx:maxx + 1] - 1e-4)
        zona = img[miny:maxy + 1, minx:maxx + 1]
        zona[ver] = col[ver][:, :3] * luz
        zb[miny:maxy + 1, minx:maxx + 1][ver] = d[ver]
