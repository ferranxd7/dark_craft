"""Las mallas de los enemigos (parte 13b): piezas de cuerpo y de armadura hechas con secciones (como se modela en Blender: una
seccion detras de otra a lo largo de un camino, con su forma en cada sitio), cada punto con sus dos huesos y el peso del primero
(como el cuerpo del caballero, `tools/combate/cuerpo.py`), normales suaves (la luz no se ve a caras) y su sitio en la textura:
cada pieza tiene su rectangulo en el atlas, del tamano de lo que mide (`DENS` texeles por pixel del modelo: los mismos que los
bloques, 128 por bloque) y su pintor, que pinta texel a texel sabiendo donde cae cada uno en el cuerpo (`Pieza.mapa`).

Ejes (los del cuerpo, en pixeles del modelo, 16 por bloque): x a la izquierda del personaje, y arriba (0 en los pies), z hacia
delante. Las caras, en el orden contrario a las agujas del reloj vistas desde fuera (el juego quita las de atras).
"""
import math

import numpy as np

DENS = 8                 # texeles por pixel del modelo
MARGEN = 3               # texeles alrededor de cada pieza en el atlas (de lejos, con los mipmaps, no se mezclan)


# ------------------------------------------------------------------ las piezas

class Pieza:
    """Puntos (en reposo), sus uv (texeles dentro del rectangulo de la pieza), sus huesos (a, b, peso de a) y caras de 3 o 4
    puntos. `parte`: la parte de la malla en el juego (se dibujan juntas; las de `grupo`, solo si el enemigo lleva eso);
    `modo`: "solido" o "brilla" (los ojos: a plena luz)."""

    def __init__(self, nombre, w, h, pintor=None, parte=None, grupo=None, modo="solido", **op):
        self.nombre = nombre
        self.parte = parte or nombre
        self.grupo = grupo
        self.modo = modo
        self.w = max(4, int(math.ceil(w)))
        self.h = max(4, int(math.ceil(h)))
        self.pintor = pintor
        self.op = op
        self.P, self.uv, self.H, self.caras = [], [], [], []
        self.N = None
        self.x0 = self.y0 = None

    def punto(self, p, uv, huesos):
        self.P.append(np.asarray(p, float))
        self.uv.append((float(uv[0]), float(uv[1])))
        self.H.append(huesos)
        return len(self.P) - 1

    def cara(self, *ids):
        self.caras.append(tuple(ids))

    # ---------------------------------------------------------------- las normales
    def normales(self, juntar=1e-4):
        """La normal de cada punto: la media de las de sus caras (por el area), juntando los puntos del mismo sitio (las costuras
        de la textura no se ven en la luz)."""
        P = np.array(self.P)
        clave = {}
        grupo = np.zeros(len(P), int)
        for i, p in enumerate(P):
            k = tuple(np.round(p / juntar).astype(np.int64))
            grupo[i] = clave.setdefault(k, len(clave))
        acc = np.zeros((len(clave), 3))
        for c in self.caras:
            pts = P[list(c)]
            if len(c) == 4:
                n = np.cross(pts[2] - pts[0], pts[3] - pts[1]) * 0.5
            else:
                n = np.cross(pts[1] - pts[0], pts[2] - pts[0]) * 0.5
            for i in c:
                acc[grupo[i]] += n
        N = acc[grupo]
        l = np.linalg.norm(N, axis=1, keepdims=True)
        l[l < 1e-12] = 1.0
        self.N = N / l
        return self.N

    # ---------------------------------------------------------------- donde cae cada texel
    def mapa(self):
        """Para cada texel del rectangulo: el punto del cuerpo (en reposo) y su normal y si es de la pieza (h x w): pinta los
        triangulos en el espacio de la textura. Lo de fuera de los triangulos coge lo del texel mas cercano (el margen)."""
        if self.N is None:
            self.normales()
        P, N = np.array(self.P), self.N
        UV = np.array(self.uv)
        pos = np.zeros((self.h, self.w, 3))
        nor = np.zeros((self.h, self.w, 3))
        den = np.zeros((self.h, self.w), bool)
        for c in self.caras:
            tris = [(c[0], c[1], c[2])] if len(c) == 3 else [(c[0], c[1], c[2]), (c[0], c[2], c[3])]
            for t in tris:
                a, b, cc = UV[list(t)]
                x0, x1 = int(max(0, math.floor(min(a[0], b[0], cc[0])))), int(min(self.w - 1, math.ceil(max(a[0], b[0], cc[0]))))
                y0, y1 = int(max(0, math.floor(min(a[1], b[1], cc[1])))), int(min(self.h - 1, math.ceil(max(a[1], b[1], cc[1]))))
                if x1 < x0 or y1 < y0:
                    continue
                xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                d = (b[1] - cc[1]) * (a[0] - cc[0]) + (cc[0] - b[0]) * (a[1] - cc[1])
                if abs(d) < 1e-12:
                    continue
                l1 = ((b[1] - cc[1]) * (xs - cc[0]) + (cc[0] - b[0]) * (ys - cc[1])) / d
                l2 = ((cc[1] - a[1]) * (xs - cc[0]) + (a[0] - cc[0]) * (ys - cc[1])) / d
                l3 = 1 - l1 - l2
                m = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
                if not m.any():
                    continue
                pp = l1[..., None] * P[t[0]] + l2[..., None] * P[t[1]] + l3[..., None] * P[t[2]]
                nn = l1[..., None] * N[t[0]] + l2[..., None] * N[t[1]] + l3[..., None] * N[t[2]]
                sub = (slice(y0, y1 + 1), slice(x0, x1 + 1))
                pos[sub][m] = pp[m]
                nor[sub][m] = nn[m]
                den[sub][m] = True
        # lo de fuera: lo del texel de dentro mas cercano (por capas)
        if not den.all() and den.any():
            from scipy import ndimage
            _, (iy, ix) = ndimage.distance_transform_edt(~den, return_indices=True)
            pos = pos[iy, ix]
            nor = nor[iy, ix]
        l = np.linalg.norm(nor, axis=2, keepdims=True)
        l[l < 1e-9] = 1
        return pos, nor / l, den


# ------------------------------------------------------------------ secciones a lo largo de un camino

def marco(t, arriba=(0.0, 0.0, 1.0)):
    """Dos ejes perpendiculares a t (e1, e2) con e1 x e2 = t; e2 lo mas parecido a `arriba`."""
    t = np.asarray(t, float)
    t = t / np.linalg.norm(t)
    a = np.asarray(arriba, float)
    e2 = a - t * np.dot(a, t)
    if np.linalg.norm(e2) < 1e-6:
        e2 = np.array([1.0, 0.0, 0.0]) - t * t[0]
    e2 = e2 / np.linalg.norm(e2)
    e1 = np.cross(e2, t)
    return e1, e2


def superelipse(a_pos, a_neg, b_pos, b_neg, e=2.0):
    """La forma de una seccion: para cada angulo th (0 hacia +e1, 90 hacia +e2), el punto (a, b) en los ejes de la seccion:
    medio ancho hacia +e1 / -e1 y hacia +e2 / -e2, y lo cuadrada que es (2: elipse; mas, mas cuadrada)."""
    def f(th):
        c, s = math.cos(th), math.sin(th)
        a = (a_pos if c >= 0 else a_neg) * math.copysign(abs(c) ** (2.0 / e), c)
        b = (b_pos if s >= 0 else b_neg) * math.copysign(abs(s) ** (2.0 / e), s)
        return a, b
    return f


def tubo(pz, secciones, lados, huesos, th0=0.0, cerrado=True, u0=0.0, u1=1.0, v0=0.0, v1=1.0, tapa_ini=False, tapa_fin=False,
         invertir=False):
    """Un tubo de secciones: cada una (centro, e1, e2, forma(th) -> (a, b), [desplazamiento(th, p) -> p]) en orden a lo largo
    del camino (t = e1 x e2 hacia la siguiente). `lados`: puntos de cada seccion; `huesos(p, k)` -> (a, b, peso) (k: la seccion);
    `th0`: el angulo de la costura. La textura: u de u0 a u1 alrededor (fraccion del rectangulo), v de v0 a v1 a lo largo (por
    lo que mide). Con `cerrado=False`, de th0 a th0 + 2 pi sin cerrar (lo mismo; la costura es un borde). `invertir`: las caras
    hacia dentro (el forro de un casco)."""
    n = len(secciones)
    pts = np.zeros((n, lados, 3))
    for k, s in enumerate(secciones):
        c, e1, e2, forma = s[0], np.asarray(s[1], float), np.asarray(s[2], float), s[3]
        desp = s[4] if len(s) > 4 else None
        for j in range(lados):
            th = th0 + 2 * math.pi * j / lados
            a, b = forma(th)
            p = np.asarray(c, float) + e1 * a + e2 * b
            if desp is not None:
                p = desp(th, p)
            pts[k, j] = p
    # v por lo que mide a lo largo (la media de la seccion)
    largo = [0.0]
    for k in range(1, n):
        largo.append(largo[-1] + float(np.mean(np.linalg.norm(pts[k] - pts[k - 1], axis=1))))
    L = largo[-1] if largo[-1] > 0 else 1.0
    ids = np.zeros((n, lados + 1), int)
    for k in range(n):
        v = (v0 + (v1 - v0) * largo[k] / L) * pz.h
        for j in range(lados + 1):
            u = (u0 + (u1 - u0) * j / lados) * pz.w
            p = pts[k, j % lados]
            ids[k, j] = pz.punto(p, (u, v), huesos(p, k))
    for k in range(n - 1):
        for j in range(lados):
            a, b, c, d = ids[k, j], ids[k, j + 1], ids[k + 1, j + 1], ids[k + 1, j]
            pz.cara(*(d, c, b, a) if invertir else (a, b, c, d))
    for cual, k in ((tapa_ini, 0), (tapa_fin, n - 1)):
        if not cual:
            continue
        centro = pts[k].mean(axis=0)
        uc = ((u0 + u1) / 2) * pz.w
        vc = (v0 if k == 0 else v1) * pz.h
        ic = pz.punto(centro, (uc, vc), huesos(centro, k))
        for j in range(lados):
            a, b = ids[k, j], ids[k, j + 1]
            if (k == 0) != invertir:
                pz.cara(ic, b, a)
            else:
                pz.cara(ic, a, b)
    return ids, pts


def lamina(pz, rejilla, huesos, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    """Una lamina (una tela, la cara): una rejilla (filas x columnas x 3) de puntos; la cara que se ve es la que mira hacia
    (lo que baja por las filas) x (lo que va por las columnas): una tela de delante, con las filas hacia abajo y las columnas de
    la derecha del personaje a su izquierda, mira hacia delante. La otra cara se hace con otra lamina (las columnas al reves).
    `huesos(p, fila, columna)`."""
    nf, nc = rejilla.shape[:2]
    ids = np.zeros((nf, nc), int)
    for f in range(nf):
        for c in range(nc):
            p = rejilla[f, c]
            ids[f, c] = pz.punto(p, ((u0 + (u1 - u0) * c / (nc - 1)) * pz.w, (v0 + (v1 - v0) * f / (nf - 1)) * pz.h),
                                 huesos(p, f, c))
    for f in range(nf - 1):
        for c in range(nc - 1):
            pz.cara(ids[f, c], ids[f + 1, c], ids[f + 1, c + 1], ids[f, c + 1])
    return ids


def normales_rejilla(rejilla):
    """La normal de cada punto de una rejilla (filas x columnas x 3): la de la cara que se ve de `lamina` (lo que baja por las
    filas x lo que va por las columnas), por diferencias."""
    R = np.asarray(rejilla, float)
    nf, nc = R.shape[:2]
    df = np.zeros_like(R)
    dc = np.zeros_like(R)
    df[1:-1] = R[2:] - R[:-2]
    df[0] = R[1] - R[0]
    df[-1] = R[-1] - R[-2]
    dc[:, 1:-1] = R[:, 2:] - R[:, :-2]
    dc[:, 0] = R[:, 1] - R[:, 0]
    dc[:, -1] = R[:, -1] - R[:, -2]
    n = np.cross(df, dc)
    l = np.linalg.norm(n, axis=-1, keepdims=True)
    l[l < 1e-12] = 1.0
    return n / l


def placa(pz, rejilla, grosor, huesos, fuera=(0.0, 1.0, 0.0, 1.0), dentro=None, canto=None, cantos=(True, True, True, True)):
    """Una placa (una pieza de armadura con su grueso): la rejilla (filas x columnas x 3) es la cara de fuera (la que se ve de
    `lamina`); la de dentro queda a `grosor` hacia dentro (por las normales) y los cantos la cierran por los bordes que se piden
    (`cantos`: arriba —la primera fila—, la derecha —la ultima columna—, abajo y la izquierda). Las uv, en fracciones del
    rectangulo de la pieza: la cara de fuera en `fuera` (u0, u1, v0, v1), la de dentro en `dentro` (si no, la misma) y los
    cantos, una tira en `canto` (u a lo largo del borde, v de fuera a dentro; si no, en la de fuera). `huesos(p, fila, col)`."""
    R = np.asarray(rejilla, float)
    nf, nc = R.shape[:2]
    N = normales_rejilla(R)
    D = R - N * grosor
    u0, u1, v0, v1 = fuera
    di = dentro or fuera
    ext = np.zeros((nf, nc), int)
    inn = np.zeros((nf, nc), int)
    for f in range(nf):
        for c in range(nc):
            h = huesos(R[f, c], f, c)
            ext[f, c] = pz.punto(R[f, c], ((u0 + (u1 - u0) * c / (nc - 1)) * pz.w, (v0 + (v1 - v0) * f / (nf - 1)) * pz.h), h)
            inn[f, c] = pz.punto(D[f, c], ((di[0] + (di[1] - di[0]) * c / (nc - 1)) * pz.w,
                                           (di[2] + (di[3] - di[2]) * f / (nf - 1)) * pz.h), h)
    for f in range(nf - 1):
        for c in range(nc - 1):
            pz.cara(ext[f, c], ext[f + 1, c], ext[f + 1, c + 1], ext[f, c + 1])
            pz.cara(inn[f, c + 1], inn[f + 1, c + 1], inn[f + 1, c], inn[f, c])
    # los cantos: por los bordes, de fuera a dentro (cada uno mirando hacia fuera de la placa)
    bordes = []          # (los puntos del borde, hacia donde esta lo de dentro de la placa)
    if cantos[0]:
        bordes.append(([(0, c) for c in range(nc)], (1, 0)))
    if cantos[1]:
        bordes.append(([(f, nc - 1) for f in range(nf)], (0, -1)))
    if cantos[2]:
        bordes.append(([(nf - 1, c) for c in range(nc - 1, -1, -1)], (-1, 0)))
    if cantos[3]:
        bordes.append(([(f, 0) for f in range(nf - 1, -1, -1)], (0, 1)))
    cu0, cu1, cv0, cv1 = canto or fuera
    total = sum(sum(float(np.linalg.norm(R[b[k + 1]] - R[b[k]])) for k in range(len(b) - 1)) for b, _ in bordes) or 1.0
    s = 0.0
    for b, haciaDentro in bordes:
        for k in range(len(b) - 1):
            pa, pb = b[k], b[k + 1]
            l = float(np.linalg.norm(R[pb] - R[pa]))
            ua = (cu0 + (cu1 - cu0) * s / total) * pz.w
            ub = (cu0 + (cu1 - cu0) * (s + l) / total) * pz.w
            s += l
            ha, hb = huesos(R[pa], *pa), huesos(R[pb], *pb)
            a1 = pz.punto(R[pa], (ua, cv0 * pz.h), ha)
            b1 = pz.punto(R[pb], (ub, cv0 * pz.h), hb)
            b2 = pz.punto(D[pb], (ub, cv1 * pz.h), hb)
            a2 = pz.punto(D[pa], (ua, cv1 * pz.h), ha)
            # hacia fuera: de lo de dentro de la placa al borde; la normal de una cara de cuatro, de sus diagonales (como la saca
            # el juego)
            dentro_a = (pa[0] + haciaDentro[0], pa[1] + haciaDentro[1])
            fuera_dir = R[pa] - R[dentro_a]
            nn = np.cross(D[pb] - R[pa], R[pb] - D[pa])          # la de (a1, a2, b2, b1)
            if np.dot(nn, fuera_dir) >= 0:
                pz.cara(a1, a2, b2, b1)
            else:
                pz.cara(a1, b1, b2, a2)
    return ext, inn


# ------------------------------------------------------------------ los pesos

def suave(s):
    s = min(1.0, max(0.0, s))
    return s * s * (3 - 2 * s)


def pesos_cadena(juntas):
    """Los huesos de un punto a lo largo de algo (una coordenada s): juntas [(s, ancho, hueso antes, hueso despues)] en orden;
    pasa del de antes al de despues en `ancho` alrededor de s."""
    def f(s):
        for (sj, an, ha, hb) in juntas:
            if s < sj - an / 2:
                return (ha, ha, 1.0)
            if s <= sj + an / 2:
                w = 1 - suave((s - (sj - an / 2)) / an)
                return (ha, hb, w)
        return (juntas[-1][3], juntas[-1][3], 1.0)
    return f


# ------------------------------------------------------------------ el atlas

def empaquetar(piezas, ancho=512):
    """Pone las piezas en el atlas (por filas, de la mas alta a la mas baja) y pasa sus uv a texeles del atlas. Devuelve el alto
    (potencia de dos)."""
    orden = sorted(piezas, key=lambda p: (-p.h, -p.w))
    x = y = fila = 0
    for p in orden:
        w, h = p.w + 2 * MARGEN, p.h + 2 * MARGEN
        if w > ancho:
            raise ValueError("la pieza %s no cabe (%d)" % (p.nombre, p.w))
        if x + w > ancho:
            x = 0
            y += fila
            fila = 0
        p.x0, p.y0 = x + MARGEN, y + MARGEN
        x += w
        fila = max(fila, h)
    alto = y + fila
    al = 64
    while al < alto:
        al *= 2
    return al


def pintar_atlas(piezas, ancho, alto):
    """Pinta cada pieza en su sitio (con su margen: lo del borde se alarga)."""
    tex = np.zeros((alto, ancho, 4), np.uint8)
    for p in piezas:
        if p.pintor is None:
            continue
        pos, nor, den = p.mapa()
        img = p.pintor(p, pos, nor, den)          # h x w x 4 (0..255)
        img = np.clip(img, 0, 255).astype(np.uint8)
        # el margen: las filas y columnas del borde, alargadas
        m = MARGEN
        grande = np.pad(img, ((m, m), (m, m), (0, 0)), mode="edge")
        tex[p.y0 - m:p.y0 + p.h + m, p.x0 - m:p.x0 + p.w + m] = grande
    return tex


# ------------------------------------------------------------------ guardar

def a_json(piezas, huesos_orden, tex_w, tex_h):
    """Las partes (juntando las piezas de cada parte) en el formato de `DatosCuerpo` (formato 2: con normales y triangulos)."""
    partes = {}
    for p in piezas:
        if p.N is None:
            p.normales()
        clave = (p.parte, p.grupo, p.modo)
        d = partes.setdefault(clave, {"nombre": p.parte, "capa": 0, "v": [], "n": [], "q": [], "t": []})
        if p.grupo:
            d["grupo"] = p.grupo
        if p.modo != "solido":
            d["modo"] = p.modo
        base = len(d["v"]) // 8
        for k, pt in enumerate(p.P):
            a, b, w = p.H[k]
            u, v = p.uv[k]
            d["v"] += [round(float(pt[0]), 4), round(float(pt[1]), 4), round(float(pt[2]), 4),
                       round(p.x0 + u, 3), round(p.y0 + v, 3), huesos_orden.index(a), huesos_orden.index(b), round(float(w), 4)]
            d["n"] += [round(float(x), 4) for x in p.N[k]]
        for c in p.caras:
            if len(c) == 4:
                d["q"] += [int(base + i) for i in c]
            else:
                d["t"] += [int(base + i) for i in c]
    out = []
    for d in partes.values():
        if not d["t"]:
            del d["t"]
        out.append(d)
    return out


def deformar(piezas, esq, pose):
    """Las piezas con la pose (como hace el juego): [(pieza, puntos n x 3, normales n x 3)]."""
    mundo = esq.mundo(pose)
    out = []
    for p in piezas:
        if p.N is None:
            p.normales()
        P = np.array(p.P)
        Q = np.zeros_like(P)
        N = np.zeros_like(P)
        for k in range(len(P)):
            a, b, w = p.H[k]
            ma, mb = mundo[a], mundo[b]
            x = np.array([*P[k], 1.0])
            q = w * (ma @ x) + (1 - w) * (mb @ x)
            Q[k] = q[:3]
            n = w * (ma[:3, :3] @ p.N[k]) + (1 - w) * (mb[:3, :3] @ p.N[k])
            N[k] = n / max(np.linalg.norm(n), 1e-9)
        out.append((p, Q, N))
    return out
