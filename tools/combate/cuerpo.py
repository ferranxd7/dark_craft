"""El cuerpo del caballero (parte 13a2): el esqueleto con codos y rodillas y la malla de la piel del jugador que se dobla.

El juego dibuja al jugador con seis cajas rigidas (cabeza, cuerpo, brazos y piernas) que solo giran en el hombro y la cadera.
Aqui el cuerpo es un esqueleto (la cadera, la cintura, el pecho, la cabeza, los brazos con su antebrazo y las piernas con su
espinilla) y la malla son las mismas cajas de la piel (la plantilla de 64 x 64 del juego, con su capa de fuera), pero cortadas
en anillos alrededor de cada articulacion: cada anillo va con su hueso de arriba, con el de abajo o con los dos a medias
(pesos que pasan de uno al otro en 4 pixeles), asi el codo, la rodilla y la cintura se doblan sin agujeros. Lo dibuja
`client/cuerpo/DibujoCuerpo` (los mismos pesos: la posicion de cada punto es la mezcla de lo que hacen con el sus dos huesos).

Ejes (los del cuerpo, en pixeles del modelo): x a la izquierda del personaje, y arriba (0 en los pies), z hacia delante. Los
huesos giran alrededor de su pivote (como los ModelPart del juego): el punto x de la malla queda en
    W_padre · T(pivote + desplazamiento) · R(giro) · T(-pivote) · x.

    python3 tools/combate/cuerpo.py      # assets/darkcraft/cuerpos/jugador.json
"""
import json
import math
import os

import numpy as np

import animar as A

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")


# ------------------------------------------------------------------ el esqueleto

class Hueso:
    def __init__(self, nombre, padre, pivote):
        self.nombre = nombre
        self.padre = padre
        self.pivote = np.asarray(pivote, float)


class Esqueleto:
    def __init__(self, huesos):
        self.huesos = huesos
        self.i = {h.nombre: k for k, h in enumerate(huesos)}

    def __getitem__(self, n):
        return self.huesos[self.i[n]]

    def mundo(self, pose):
        """Las matrices 4 x 4 de cada hueso (de la malla en reposo a donde queda) para una pose {hueso: (q, p)} (lo que no esta,
        en reposo)."""
        out = {}
        for h in self.huesos:
            q, p = pose.get(h.nombre, (None, None))
            m = np.eye(4)
            if q is not None:
                m[:3, :3] = A.q_a_matriz(q)
            t = h.pivote + (np.zeros(3) if p is None else np.asarray(p, float))
            local = _traslacion(t) @ m @ _traslacion(-h.pivote)
            out[h.nombre] = (out[h.padre] if h.padre else np.eye(4)) @ local
        return out

    def giro_mundo(self, mundo, n):
        """El giro (cuaternion) del hueso en el cuerpo."""
        return A.q_matriz(mundo[n][:3, :3])

    def punto(self, mundo, n, x):
        """Donde queda el punto x (en reposo) del hueso n."""
        return (mundo[n] @ np.array([*x, 1.0]))[:3]


def _traslacion(t):
    m = np.eye(4)
    m[:3, 3] = t
    return m


def esqueleto_jugador(fino=False):
    """El del jugador (las medidas de la piel del juego). Con los brazos finos (Alex), el hombro medio pixel mas abajo."""
    bx = 5.5 if fino else 6.0        # el centro del brazo
    hy = 21.5 if fino else 22.0      # el hombro (su pivote, como el del juego)
    return Esqueleto([
        Hueso("raiz", None, (0, 0, 0)),
        Hueso("cadera", "raiz", (0, 12, 0)),
        Hueso("cintura", "cadera", (0, 12, 0)),
        Hueso("pecho", "cintura", (0, 18, 0)),
        Hueso("cabeza", "pecho", (0, 24, 0)),
        Hueso("brazo_d", "pecho", (-5, hy, 0)),
        Hueso("antebrazo_d", "brazo_d", (-bx, hy - 4, 0)),
        Hueso("mano_d", "antebrazo_d", (-bx, hy - 7, 0)),
        Hueso("brazo_i", "pecho", (5, hy, 0)),
        Hueso("antebrazo_i", "brazo_i", (bx, hy - 4, 0)),
        Hueso("mano_i", "antebrazo_i", (bx, hy - 7, 0)),
        Hueso("muslo_d", "cadera", (-1.9, 12, 0)),
        Hueso("pierna_d", "muslo_d", (-1.9, 6, 0)),
        Hueso("muslo_i", "cadera", (1.9, 12, 0)),
        Hueso("pierna_i", "muslo_i", (1.9, 6, 0)),
    ])


# las medidas que usan las animaciones (las del cuerpo ancho; el fino es casi igual): la mano (su hueso) gira en la muneca, 3
# pixeles por encima de la punta del brazo, y el arma se coge en el centro del puno (AGARRE: 1,5 por debajo de la muneca)
MUSLO, ESPINILLA = 6.0, 6.0
BRAZO, ANTEBRAZO = 4.0, 3.0
AGARRE = (0.0, -1.5, 0.0)


# ------------------------------------------------------------------ la malla

class Malla:
    """Puntos (posicion en reposo, uv en pixeles de la textura, dos huesos y el peso del primero) y caras de cuatro puntos (en
    orden contrario a las agujas del reloj vistas desde fuera), por partes (lo que se puede ocultar: la capa de fuera)."""

    def __init__(self):
        self.partes = []          # (nombre, capa, puntos, caras)

    def parte(self, nombre, capa):
        p = (nombre, capa, [], [])
        self.partes.append(p)
        return p


def _peso(y, j, ancho):
    """El peso del hueso de arriba a la altura y (la articulacion en j: pasa de 1 a 0 en 'ancho' pixeles)."""
    s = (y - (j - ancho / 2)) / ancho
    s = min(1.0, max(0.0, s))
    return s * s * (3 - 2 * s)


def caja(parte, x0, x1, y0, y1, z0, z1, uv, tam, arriba, abajo=None, junta=None, ancho=4.0, inflar=0.0, juntas=None):
    """Una caja de la piel (como las del juego: uv de su esquina y su tamano w x h x d) cortada en anillos alrededor de la
    articulacion (a la altura junta: arriba de ella el hueso 'arriba', abajo el 'abajo'); o de varias (`juntas`: [(altura, ancho,
    hueso de arriba, hueso de abajo)], de arriba abajo: el brazo, con el codo y la muneca). Con inflar, mas grande por todos los
    lados con la misma textura (la capa de fuera)."""
    _, _, puntos, caras = parte
    U, V = uv
    w, h, d = tam
    g = inflar
    X0, X1, Y0, Y1, Z0, Z1 = x0 - g, x1 + g, y0 - g, y1 + g, z0 - g, z1 + g
    if juntas is None and abajo is not None and junta is not None:
        juntas = [(junta, ancho, arriba, abajo)]
    juntas = juntas or []
    anillos = [Y1]
    for (jy, an, _, _) in juntas:
        anillos += [jy + k for k in (an / 2, an / 4, 0, -an / 4, -an / 2) if Y0 < jy + k < Y1]
    anillos = sorted(set(round(a, 4) for a in anillos + [Y0]), reverse=True)

    def hueso(y):
        if not juntas:
            return arriba, arriba, 1.0
        # el tramo: entre que articulaciones esta (la mas cercana decide la mezcla)
        mejor = min(juntas, key=lambda j: abs(y - j[0]))
        jy, an, ha, hb = mejor
        if abs(y - jy) <= an / 2:
            return ha, hb, _peso(y, jy, an)
        # fuera de toda mezcla: el hueso de ese tramo
        for (jy2, _, ha2, hb2) in juntas:
            if y > jy2:
                return ha2, ha2, 1.0
        return juntas[-1][3], juntas[-1][3], 1.0

    def v_lado(y):
        return V + d + (Y1 - y) * h / (Y1 - Y0)

    def u_x(x):
        return (x - X0) * w / (X1 - X0)

    def u_z(z):
        return (z - Z0) * d / (Z1 - Z0)

    def quad(ps):
        base = len(puntos)
        for (x, y, z, u, v) in ps:
            a, b, wa = hueso(y)
            puntos.append((x, y, z, u, v, a, b, wa))
        caras.append((base, base + 1, base + 2, base + 3))

    for k in range(len(anillos) - 1):
        ya, yb = anillos[k], anillos[k + 1]      # ya arriba, yb abajo
        # derecha (x = X0): u de atras (U) a delante (U + d)
        quad([(X0, ya, Z0, U + u_z(Z0), v_lado(ya)), (X0, yb, Z0, U + u_z(Z0), v_lado(yb)),
              (X0, yb, Z1, U + u_z(Z1), v_lado(yb)), (X0, ya, Z1, U + u_z(Z1), v_lado(ya))])
        # delante (z = Z1): u de la derecha (U + d) a la izquierda (U + d + w)
        quad([(X0, ya, Z1, U + d + u_x(X0), v_lado(ya)), (X0, yb, Z1, U + d + u_x(X0), v_lado(yb)),
              (X1, yb, Z1, U + d + u_x(X1), v_lado(yb)), (X1, ya, Z1, U + d + u_x(X1), v_lado(ya))])
        # izquierda (x = X1): u de delante (U + d + w) a atras (U + 2d + w)
        quad([(X1, ya, Z1, U + d + w + (d - u_z(Z1)), v_lado(ya)), (X1, yb, Z1, U + d + w + (d - u_z(Z1)), v_lado(yb)),
              (X1, yb, Z0, U + d + w + (d - u_z(Z0)), v_lado(yb)), (X1, ya, Z0, U + d + w + (d - u_z(Z0)), v_lado(ya))])
        # atras (z = Z0): u de la izquierda (U + 2d + w) a la derecha (U + 2d + 2w)
        quad([(X1, ya, Z0, U + 2 * d + w + (w - u_x(X1)), v_lado(ya)), (X1, yb, Z0, U + 2 * d + w + (w - u_x(X1)), v_lado(yb)),
              (X0, yb, Z0, U + 2 * d + w + (w - u_x(X0)), v_lado(yb)), (X0, ya, Z0, U + 2 * d + w + (w - u_x(X0)), v_lado(ya))])
    # arriba (y = Y1): u de la derecha a la izquierda, v de atras (V) a delante (V + d)
    quad([(X0, Y1, Z0, U + d + u_x(X0), V + u_z(Z0)), (X0, Y1, Z1, U + d + u_x(X0), V + u_z(Z1)),
          (X1, Y1, Z1, U + d + u_x(X1), V + u_z(Z1)), (X1, Y1, Z0, U + d + u_x(X1), V + u_z(Z0))])
    # abajo (y = Y0): u de la derecha (U + d + w) a la izquierda (U + d + 2w), v de atras a delante
    quad([(X0, Y0, Z1, U + d + w + u_x(X0), V + u_z(Z1)), (X0, Y0, Z0, U + d + w + u_x(X0), V + u_z(Z0)),
          (X1, Y0, Z0, U + d + w + u_x(X1), V + u_z(Z0)), (X1, Y0, Z1, U + d + w + u_x(X1), V + u_z(Z1))])


def malla_jugador(fino=False):
    """La piel del jugador: lo de dentro (capa 0) y lo de fuera (capa 1: el sombrero, la chaqueta, las mangas y los
    pantalones), con las medidas y los uv de la plantilla de 64 x 64 del juego."""
    m = Malla()
    aw = 3 if fino else 4               # el ancho del brazo
    ab = 23.5 if fino else 24.0         # lo alto del brazo
    # la cabeza y el sombrero
    caja(m.parte("cabeza", 0), -4, 4, 24, 32, -4, 4, (0, 0), (8, 8, 8), "cabeza")
    caja(m.parte("sombrero", 1), -4, 4, 24, 32, -4, 4, (32, 0), (8, 8, 8), "cabeza", inflar=0.5)
    # el cuerpo: se dobla en la cintura
    caja(m.parte("cuerpo", 0), -4, 4, 12, 24, -2, 2, (16, 16), (8, 12, 4), "pecho", "cintura", junta=18)
    caja(m.parte("chaqueta", 1), -4, 4, 12, 24, -2, 2, (16, 32), (8, 12, 4), "pecho", "cintura", junta=18, inflar=0.25)
    # los brazos: se doblan en el codo (4 pixeles por debajo del hombro)
    for lado, s, uv, uvf in (("d", -1, (40, 16), (40, 32)), ("i", 1, (32, 48), (48, 48))):
        xa, xb = (s * 4, s * (4 + aw)) if s > 0 else (s * (4 + aw), s * 4)
        codo, muneca = ab - 6, ab - 9
        js = [(codo, 4.0, "brazo_" + lado, "antebrazo_" + lado), (muneca, 1.5, "antebrazo_" + lado, "mano_" + lado)]
        caja(m.parte("brazo_" + lado, 0), xa, xb, ab - 12, ab, -2, 2, uv, (aw, 12, 4), "brazo_" + lado, juntas=js)
        caja(m.parte("manga_" + lado, 1), xa, xb, ab - 12, ab, -2, 2, uvf, (aw, 12, 4), "brazo_" + lado, juntas=js, inflar=0.25)
    # las piernas: se doblan en la rodilla
    for lado, x0, uv, uvf in (("d", -3.9, (0, 16), (0, 32)), ("i", -0.1, (16, 48), (0, 48))):
        caja(m.parte("pierna_" + lado, 0), x0, x0 + 4, 0, 12, -2, 2, uv, (4, 12, 4), "muslo_" + lado, "pierna_" + lado, junta=6)
        caja(m.parte("pantalon_" + lado, 1), x0, x0 + 4, 0, 12, -2, 2, uvf, (4, 12, 4), "muslo_" + lado, "pierna_" + lado,
             junta=6, inflar=0.25)
    return m


def manos_jugador(fino=False):
    """Donde estan las manos (en reposo): el punto de abajo del brazo, en su centro (ahi pone el juego las cosas que se llevan)."""
    bx = 5.5 if fino else 6.0
    ab = 23.5 if fino else 24.0
    return {"d": (-bx, ab - 12, 0.0), "i": (bx, ab - 12, 0.0)}


def agarres_jugador(fino=False):
    """Donde se cogen las armas (en reposo): el centro del puno, 1,5 por debajo de la muneca."""
    bx = 5.5 if fino else 6.0
    ab = 23.5 if fino else 24.0
    return {"d": (-bx, ab - 10.5, 0.0), "i": (bx, ab - 10.5, 0.0)}


# ------------------------------------------------------------------ deformar (para las vistas sin el juego)

def deformar(esq, malla, pose):
    """Los puntos de la malla donde quedan con la pose (como hace el juego): por partes, (nombre, capa, puntos (n x 3), uv
    (n x 2), caras)."""
    mundo = esq.mundo(pose)
    out = []
    for nombre, capa, puntos, caras in malla.partes:
        P = np.array([p[:3] for p in puntos])
        UV = np.array([p[3:5] for p in puntos])
        R = np.zeros_like(P)
        for k, p in enumerate(puntos):
            x = np.array([*p[:3], 1.0])
            ma, mb, wa = mundo[p[5]], mundo[p[6]], p[7]
            R[k] = (wa * (ma @ x) + (1 - wa) * (mb @ x))[:3]
        out.append((nombre, capa, R, UV, caras))
    return out


# ------------------------------------------------------------------ guardar

def _r(v, n=4):
    return [round(float(x), n) for x in v]


def guardar():
    d = {"formato": 1, "textura": [64, 64], "variantes": {}}
    for clave, fino in (("ancho", False), ("fino", True)):
        esq = esqueleto_jugador(fino)
        malla = malla_jugador(fino)
        huesos = [{"n": h.nombre, "padre": esq.i[h.padre] if h.padre else -1, "pivote": _r(h.pivote)} for h in esq.huesos]
        partes = []
        for nombre, capa, puntos, caras in malla.partes:
            v = []
            for (x, y, z, u, vv, a, b, wa) in puntos:
                v += [round(x, 4), round(y, 4), round(z, 4), round(u, 4), round(vv, 4), esq.i[a], esq.i[b], round(wa, 4)]
            q = [i for c in caras for i in c]
            partes.append({"nombre": nombre, "capa": capa, "v": v, "q": q})
        d["variantes"][clave] = {"huesos": huesos, "partes": partes,
                                 "manos": {k: _r(p) for k, p in manos_jugador(fino).items()},
                                 "agarres": {k: _r(p) for k, p in agarres_jugador(fino).items()}}
    ruta = os.path.join(ASSETS, "cuerpos", "jugador.json")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    print("cuerpo del jugador: %d partes, %d puntos (ancho) -> %s" % (
        len(d["variantes"]["ancho"]["partes"]), sum(len(p["v"]) // 8 for p in d["variantes"]["ancho"]["partes"]),
        os.path.relpath(ruta, RAIZ)))


if __name__ == "__main__":
    guardar()
