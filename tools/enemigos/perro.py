"""El perro de guerra (parte 13g1; el formulario de los enemigos de la Ciudad Portuaria: "bestias: perros de guerra", "los perros
envenenan"): los mastines de la guarnicion, huecos como sus amos. Grande (la cruz a unos 0,85 bloques), el pecho hondo y la
tripa recogida, las costillas que se marcan, el pelo atigrado y sarnoso con calvas de piel muerta, cicatrices, la cara negra
de mastin con los belfos colgando, las orejas caidas y rotas, los ojos que brillan amarillo verdoso (el veneno) y la baba del
mismo color, sangre en el morro y barro en las patas; el collar de cuero con pinchos de hierro y, a algunos, el jaco (la
cota de cuero con placas de hierro sobre el lomo, `jaco`) y un trozo de cadena colgando del collar (`cadena`).

La malla, como la de los demas enemigos (`malla3d.py`: secciones a lo largo de un camino, cada punto con sus dos huesos y el
peso del primero; la textura texel a texel, `pintura.py`). El esqueleto es de cuatro patas: la columna (cadera, lomo, pecho),
el cuello, la cabeza con la mandibula y las orejas, las patas de delante (hombro, codo, carpo y la mano) y las de atras
(muslo, pierna, corvejon y el pie) y la cola.

Ejes (los del cuerpo, en pixeles del modelo, 16 por bloque): x a la izquierda del perro, y arriba (0 en las patas), z hacia
delante (hacia donde mira).

    python3 tools/enemigos/perro.py                  (escribe el cuerpo y las texturas)
    python3 tools/enemigos/perro.py --vistas DIR     (dibujos sin el juego)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import cuerpo as C  # noqa: E402
import malla3d as M  # noqa: E402
import pintura as T  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")
D = M.DENS
NOMBRE = "perro_guerra"

# ------------------------------------------------------------------ el esqueleto

# los pivotes de las patas (lado izquierdo, x > 0; el derecho, x < 0)
ESCAPULA = (2.3, 13.4, 4.6)        # lo alto de la escapula (gira con la pata: la mano va mas lejos)
HOMBRO = (2.65, 9.9, 7.1)          # la articulacion del hombro (la punta del hombro; de aqui sale el humero)
CODO = (2.75, 7.5, 4.5)
CARPO = (2.55, 2.45, 4.8)
MANO = (2.5, 1.0, 5.3)             # el menudillo (de aqui sale la mano)
CADERA_P = (2.6, 11.6, -7.0)       # la articulacion de la cadera (el femur)
RODILLA = (2.85, 7.4, -4.9)
CORVEJON = (2.7, 4.0, -8.6)
PIE = (2.6, 1.0, -7.85)
MANDIBULA = (0.0, 16.3, 11.3)
OREJA = (1.8, 19.35, 10.9)
COLA = [(0.0, 12.9, -9.4), (0.0, 12.0, -10.9), (0.0, 10.2, -11.8), (0.0, 8.1, -12.25)]


def _x(p, s):
    return (s * p[0], p[1], p[2])


def esqueleto():
    """Los huesos del perro (pixeles del modelo; x a su izquierda, y arriba, z delante)."""
    hs = [
        C.Hueso("raiz", None, (0, 0, 0)),
        C.Hueso("cadera", "raiz", (0, 12.6, -6.6)),
        C.Hueso("lomo", "cadera", (0, 13.2, -1.5)),
        C.Hueso("pecho", "lomo", (0, 13.0, 4.0)),
        C.Hueso("cuello", "pecho", (0, 13.4, 7.4)),
        C.Hueso("cabeza", "cuello", (0, 17.2, 10.4)),
        C.Hueso("mandibula", "cabeza", MANDIBULA),
        C.Hueso("oreja_d", "cabeza", _x(OREJA, -1)),
        C.Hueso("oreja_i", "cabeza", _x(OREJA, 1)),
    ]
    for lado, s in (("d", -1), ("i", 1)):
        hs += [C.Hueso("escapula_" + lado, "pecho", _x(ESCAPULA, s)),
               C.Hueso("hombro_" + lado, "escapula_" + lado, _x(HOMBRO, s)),
               C.Hueso("codo_" + lado, "hombro_" + lado, _x(CODO, s)),
               C.Hueso("carpo_" + lado, "codo_" + lado, _x(CARPO, s)),
               C.Hueso("mano_" + lado, "carpo_" + lado, _x(MANO, s))]
    for lado, s in (("d", -1), ("i", 1)):
        hs += [C.Hueso("muslo_" + lado, "cadera", _x(CADERA_P, s)),
               C.Hueso("pierna_" + lado, "muslo_" + lado, _x(RODILLA, s)),
               C.Hueso("corvejon_" + lado, "pierna_" + lado, _x(CORVEJON, s)),
               C.Hueso("pie_" + lado, "corvejon_" + lado, _x(PIE, s))]
    padre = "cadera"
    for k, p in enumerate(COLA):
        hs.append(C.Hueso("cola%d" % (k + 1), padre, p))
        padre = "cola%d" % (k + 1)
    return C.Esqueleto(hs)


# ------------------------------------------------------------------ ayudas de la malla

def _interp(tabla, v, k):
    vs = [f[0] for f in tabla]
    xs = [f[k] for f in tabla]
    if vs[0] > vs[-1]:
        vs, xs = vs[::-1], xs[::-1]
    return float(np.interp(v, vs, xs))


def _fila(tabla, v):
    return tuple(_interp(tabla, v, k) for k in range(1, len(tabla[0])))


def _remuestrear(puntos, n):
    """n puntos repartidos por lo que mide la linea quebrada (con sus tangentes, de los vecinos)."""
    P = np.asarray(puntos, float)
    seg = np.linalg.norm(P[1:] - P[:-1], axis=1)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    out = []
    for t in np.linspace(0.0, s[-1], n):
        k = min(len(seg) - 1, int(np.searchsorted(s, t, side="right") - 1))
        f = (t - s[k]) / max(seg[k], 1e-9)
        out.append(P[k] + (P[k + 1] - P[k]) * f)
    return np.array(out), np.linspace(0.0, 1.0, n), s[-1]


def _tangentes(P):
    T_ = np.zeros_like(P)
    T_[1:-1] = P[2:] - P[:-2]
    T_[0] = P[1] - P[0]
    T_[-1] = P[-1] - P[-2]
    return T_ / np.linalg.norm(T_, axis=1, keepdims=True)


def tubo_camino(pz, P, radios, huesos, lados=12, arriba=(0.0, 1.0, 0.0), tapa_ini=False, tapa_fin=False, u0=0.0, u1=1.0,
                v0=0.0, v1=1.0, th0=None, desp=None):
    """Un tubo a lo largo de los puntos P (n x 3): `radios(k)` -> (izquierda, derecha, arriba, abajo, cuadrada) de la seccion k
    (en los ejes de la seccion: e1 hacia la izquierda del perro —o lo mas parecido— y e2 hacia `arriba`); `huesos(p, k)`; `desp(k,
    th, p)`, para mover puntos (bultos)."""
    P = np.asarray(P, float)
    Tg = _tangentes(P)
    secs = []
    for k in range(len(P)):
        e1, e2 = M.marco(Tg[k], arriba(k) if callable(arriba) else arriba)
        a_pos, a_neg, b_pos, b_neg, e = radios(k)
        sec = (P[k], e1, e2, M.superelipse(a_pos, a_neg, b_pos, b_neg, e))
        if desp is not None:
            sec = sec + ((lambda th, p, kk=k: desp(kk, th, p)),)
        secs.append(sec)
    return M.tubo(pz, secs, lados, lambda p, k: huesos(p, k), th0=-math.pi / 2 if th0 is None else th0, u0=u0, u1=u1, v0=v0,
                  v1=v1, tapa_ini=tapa_ini, tapa_fin=tapa_fin)


# ------------------------------------------------------------------ el cuerpo (de la grupa al pecho)

# z, el centro en y, medio ancho, arriba, abajo, lo cuadrada que es
TRONCO = [(-10.7, 11.2, 1.1, 0.85, 1.05, 2.0), (-10.35, 11.3, 2.4, 1.75, 2.3, 2.1), (-9.6, 11.5, 3.1, 2.25, 2.95, 2.2),
          (-8.4, 11.65, 3.35, 2.4, 3.25, 2.3), (-7.0, 11.8, 3.3, 2.35, 3.05, 2.3), (-5.5, 12.05, 3.05, 2.1, 2.6, 2.25),
          (-4.0, 12.2, 2.85, 2.0, 2.3, 2.2), (-2.5, 12.05, 3.0, 2.2, 2.75, 2.2), (-1.0, 11.75, 3.35, 2.55, 3.3, 2.25),
          (0.5, 11.5, 3.6, 2.85, 3.75, 2.3), (2.0, 11.35, 3.72, 3.1, 3.95, 2.3), (3.5, 11.3, 3.68, 3.25, 4.0, 2.3),
          (5.0, 11.2, 3.45, 3.1, 3.8, 2.3), (6.3, 11.05, 3.1, 2.65, 3.45, 2.25), (7.4, 10.85, 2.6, 2.05, 2.85, 2.2),
          (8.2, 10.65, 1.9, 1.4, 2.1, 2.1), (8.65, 10.5, 0.85, 0.6, 1.0, 2.0)]


def tronco(z):
    return _fila(TRONCO, z)


def superficie_tronco(z, th):
    """El punto de la piel del cuerpo en z, a un angulo th alrededor (0 a la izquierda del perro, 90 arriba)."""
    cy, rx, up, dn, e = tronco(z)
    a, b = M.superelipse(rx, rx, up, dn, e)(th)
    return np.array([a, cy + b, z])


def pesos_tronco(p, k=None):
    z = p[2]
    if z > 2.6:
        return ("pecho", "pecho", 1.0)
    if z > -0.6:
        return ("pecho", "lomo", M.suave((z + 0.6) / 3.2))
    if z > -3.3:
        return ("lomo", "lomo", 1.0)
    if z > -6.1:
        return ("lomo", "cadera", M.suave((z + 6.1) / 2.8))
    return ("cadera", "cadera", 1.0)


def pieza_tronco():
    zs = np.concatenate([np.linspace(-10.7, -9.6, 4), np.linspace(-9.2, 7.8, 32), np.linspace(8.15, 8.65, 3)])
    pz = M.Pieza("tronco", 2 * math.pi * 3.2 * D, 21 * D, pintor=pintar_tronco, parte="cuerpo")
    secs = []
    for z in zs:
        cy, rx, up, dn, e = tronco(z)
        secs.append((np.array([0.0, cy, z]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), M.superelipse(rx, rx, up, dn, e)))
    M.tubo(pz, secs, 28, lambda p, k: pesos_tronco(p), th0=-math.pi / 2, tapa_ini=True, tapa_fin=True)
    return pz


# ------------------------------------------------------------------ el cuello y la cabeza

CUELLO = [(0.0, 12.0, 5.0), (0.0, 13.5, 7.4), (0.0, 15.4, 9.2), (0.0, 17.0, 10.3)]


def pesos_cuello(p, k=None):
    s = (p[1] - 12.0) / 5.0
    if s < 0.18:
        return ("pecho", "cuello", 1 - M.suave(s / 0.18) * 0.7)
    if s < 0.75:
        return ("cuello", "cuello", 1.0) if s > 0.32 else ("pecho", "cuello", 0.3 * (1 - M.suave((s - 0.18) / 0.14)))
    return ("cuello", "cabeza", 1 - M.suave((s - 0.75) / 0.25))


def pieza_cuello():
    P, f, L = _remuestrear(CUELLO, 14)
    rad = [(2.8, 2.8, 2.45, 2.95, 2.2), (2.6, 2.6, 2.15, 2.7, 2.2), (2.35, 2.35, 1.95, 2.45, 2.2), (2.1, 2.1, 1.85, 2.0, 2.1)]
    pz = M.Pieza("cuello", 2 * math.pi * 2.4 * D, L * D, pintor=pintar_cuello, parte="cuerpo")

    def radios(k):
        t = f[k] * 3
        i = min(2, int(t))
        a = t - i
        return tuple(rad[i][j] * (1 - a) + rad[i + 1][j] * a for j in range(5))
    tubo_camino(pz, P, radios, lambda p, k: pesos_cuello(p), lados=22, arriba=(0.0, 1.0, 0.0))
    return pz


# la cabeza (el craneo y el morro de arriba, un tubo de la nuca a la trufa): z, el centro en y, medio ancho, arriba, abajo, e
CABEZA = [(9.35, 17.45, 1.008, 0.856, 0.856, 2), (9.7, 17.5, 1.96, 1.659, 1.712, 2.1),
          (10.3, 17.6, 2.464, 2.087, 2.087, 2.2), (11.2, 17.6, 2.744, 2.247, 2.193, 2.3),
          (12.1, 17.5, 2.632, 2.14, 2.087, 2.3), (12.9, 17.3, 2.296, 1.766, 1.926, 2.3),
          (13.6, 17.05, 2.016, 1.391, 1.712, 2.9), (14.6, 16.95, 1.882, 1.263, 1.605, 2.9),
          (15.6, 16.95, 1.747, 1.177, 1.519, 2.9), (16.3, 17, 1.546, 1.049, 1.338, 2.9),
          (16.75, 17.1, 1.176, 0.856, 1.016, 2.9), (17, 17.15, 0.616, 0.482, 0.535, 2.9)]
# la mandibula
MANDIBULA_T = [(10.9, 16.05, 1.736, 0.63, 0.945, 2.2), (11.8, 15.75, 1.68, 0.546, 0.924, 2.3), (13, 15.5, 1.546, 0.483, 0.819, 2.4),
               (14.3, 15.42, 1.4, 0.452, 0.714, 2.4), (15.4, 15.48, 1.21, 0.42, 0.63, 2.3), (16, 15.55, 0.896, 0.347, 0.473, 2.2),
               (16.3, 15.6, 0.448, 0.21, 0.263, 2)]


def pieza_cabeza():
    zs = np.concatenate([np.linspace(9.35, 9.7, 3), np.linspace(10.0, 16.3, 22), np.linspace(16.55, 17.0, 3)])
    pz = M.Pieza("cabeza", 2 * math.pi * 2.0 * D, 8.5 * D, pintor=pintar_cabeza, parte="cuerpo")
    secs = []
    for z in zs:
        cy, rx, up, dn, e = _fila(CABEZA, z)
        secs.append((np.array([0.0, cy, z]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), M.superelipse(rx, rx, up, dn, e),
                     _bultos_cabeza))
    M.tubo(pz, secs, 26, lambda p, k: ("cabeza", "cabeza", 1.0), th0=-math.pi / 2, tapa_ini=True, tapa_fin=True)
    return pz


def _bultos_cabeza(th, p):
    """El entrecejo hundido, las cejas que salen, los belfos que cuelgan por los lados del morro."""
    x, y, z = p
    q = np.array(p, float)
    # las cejas (encima de los ojos) y la arruga del entrecejo
    for s in (-1, 1):
        d = math.hypot((x - s * 1.45) / 0.9, (z - 12.55) / 0.7)
        if y > 18.0 and d < 1.0:
            q[1] += 0.25 * (1 - d * d)
    if y > 18.6 and 12.0 < z < 13.4 and abs(x) < 0.5:
        q[1] -= 0.2 * (1 - abs(x) / 0.5)
    # los belfos: lo de abajo de los lados del morro baja (cuelga por delante de la mandibula)
    if z > 13.3 and y < 16.6 and abs(x) > 0.55:
        k = min(1.0, (z - 13.3) / 1.2) * min(1.0, (16.6 - y) / 0.9)
        q[1] -= 0.45 * k
        q[0] += math.copysign(0.12 * k, x)
    return q


def pieza_mandibula():
    zs = np.linspace(10.9, 16.3, 16)
    pz = M.Pieza("mandibula", 2 * math.pi * 1.2 * D, 6 * D, pintor=pintar_mandibula, parte="cuerpo")
    secs = []
    for z in zs:
        cy, rx, up, dn, e = _fila(MANDIBULA_T, z)
        secs.append((np.array([0.0, cy, z]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), M.superelipse(rx, rx, up, dn, e)))
    M.tubo(pz, secs, 18, lambda p, k: ("mandibula", "mandibula", 1.0), th0=-math.pi / 2, tapa_ini=True, tapa_fin=True)
    return pz


def pieza_boca():
    """Lo de dentro de la boca (se ve al abrirla): el paladar bajo el morro y la lengua sobre la mandibula."""
    pz = M.Pieza("boca", 3.2 * D, 6.4 * D, pintor=pintar_boca, parte="cuerpo")
    # el paladar (mirando hacia abajo)
    zs = np.linspace(11.6, 16.3, 8)
    rej = np.array([[[x * _fila(CABEZA, z)[1] * 0.78, _fila(CABEZA, z)[0] - _fila(CABEZA, z)[3] * 0.62 - 0.02 * x * x, z]
                     for x in (-1, -0.5, 0, 0.5, 1)] for z in zs])
    # (mirando hacia abajo: las filas hacia delante, las columnas de la derecha a la izquierda... al reves)
    M.lamina(pz, rej[:, ::-1], lambda p, f, c: ("cabeza", "cabeza", 1.0), u0=0.0, u1=0.5)
    # la lengua (mirando hacia arriba)
    zs = np.linspace(11.4, 16.0, 8)
    rej = np.array([[[x * _fila(MANDIBULA_T, z)[1] * 0.74, _fila(MANDIBULA_T, z)[0] + _fila(MANDIBULA_T, z)[2] * 0.7
                      - 0.08 * (1 - x * x), z] for x in (1, 0.5, 0, -0.5, -1)] for z in zs])
    M.lamina(pz, rej[:, ::-1], lambda p, f, c: ("mandibula", "mandibula", 1.0), u0=0.5, u1=1.0)
    return pz


def _cono(pz, base, punta, r, huesos, lados=5, u0=0.0, u1=1.0):
    """Un cono (un colmillo, un pincho) de la base a la punta."""
    base, punta = np.asarray(base, float), np.asarray(punta, float)
    t = punta - base
    e1, e2 = M.marco(t, (0.0, 0.0, 1.0) if abs(t[2]) < 0.9 * np.linalg.norm(t) else (0.0, 1.0, 0.0))
    ids = []
    for j in range(lados + 1):
        th = 2 * math.pi * j / lados
        p = base + (e1 * math.cos(th) + e2 * math.sin(th)) * r
        ids.append(pz.punto(p, ((u0 + (u1 - u0) * j / lados) * pz.w, pz.h * 0.95), huesos))
    ip = pz.punto(punta, (((u0 + u1) / 2) * pz.w, pz.h * 0.05), huesos)
    for j in range(lados):
        pz.cara(ids[j], ids[j + 1], ip)


def pieza_dientes():
    """Los colmillos (los de arriba bajan por fuera de la mandibula; los de abajo asoman por los belfos) y los incisivos."""
    pz = M.Pieza("dientes", 2.0 * D, 1.4 * D, pintor=pintar_dientes, parte="cuerpo")
    arriba = ("cabeza", "cabeza", 1.0)
    abajo = ("mandibula", "mandibula", 1.0)
    for s in (-1, 1):
        _cono(pz, (s * 1.05, 15.9, 15.75), (s * 1.0, 14.75, 15.85), 0.25, arriba, u0=0.0 if s < 0 else 0.25, u1=0.25 if s < 0
              else 0.5)
        _cono(pz, (s * 0.88, 15.7, 15.45), (s * 0.92, 16.55, 15.5), 0.22, abajo, u0=0.5, u1=0.75)
        for k in range(2):
            x = s * (0.25 + 0.3 * k)
            _cono(pz, (x, 15.95, 16.2 - 0.12 * k), (x, 15.45, 16.25 - 0.12 * k), 0.12, arriba, lados=4, u0=0.75, u1=1.0)
    return pz


def _sup_cabeza(z, grados):
    """El punto de la piel de la cabeza (sin los bultos) en z, a un angulo alrededor (0 a la izquierda, 90 arriba)."""
    cy, rx, up, dn, e = _fila(CABEZA, z)
    a, b = M.superelipse(rx, rx, up, dn, e)(math.radians(grados))
    return np.array([a, cy + b, z])


def _normal_cabeza(z, grados):
    a = _sup_cabeza(z, grados - 4) - _sup_cabeza(z, grados + 4)
    b = _sup_cabeza(z + 0.2, grados) - _sup_cabeza(z - 0.2, grados)
    n = np.cross(b, a)
    return n / np.linalg.norm(n)


OJO_Z, OJO_ANG = 13.05, 31.0


def ojo(lado):
    p = _sup_cabeza(OJO_Z, OJO_ANG) + _normal_cabeza(OJO_Z, OJO_ANG) * 0.04
    return np.array([lado * p[0], p[1], p[2]])


def normal_ojo(lado):
    n = _normal_cabeza(OJO_Z, OJO_ANG) + np.array([0.0, 0.0, 0.45])
    n = n / np.linalg.norm(n)
    return np.array([lado * n[0], n[1], n[2]])


def pieza_ojos():
    """Los ojos (a plena luz, amarillo verdoso) y su halo."""
    ojos = M.Pieza("ojos", 2.0 * D, 1.0 * D, pintor=pintar_ojos, parte="ojos", modo="brilla")
    halo = M.Pieza("halo", 2.0 * D, 1.0 * D, pintor=pintar_halo, parte="halo", modo="suma")
    for pz, an, al, sale in ((ojos, 0.3, 0.17, 0.02), (halo, 0.75, 0.5, 0.25)):
        for k, lado in enumerate((-1, 1)):
            c = ojo(lado)
            # mira hacia delante y algo hacia fuera
            n = normal_ojo(lado)
            e1 = np.cross(np.array([0.0, 1.0, 0.0]), n)
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(n, e1)
            c = c + n * sale
            inc = -0.25 * lado if pz is ojos else 0.0
            pts = [c + e1 * dx + e2 * (dy + inc * dx) for (dx, dy) in ((-an, -al), (an, -al), (an, al), (-an, al))]
            u0 = 0.0 if k == 0 else 0.5
            ids = [pz.punto(pts[i], ((u0 + (0.0, 0.5, 0.5, 0.0)[i]) * pz.w, (1.0, 1.0, 0.0, 0.0)[i] * pz.h),
                            ("cabeza", "cabeza", 1.0)) for i in range(4)]
            pz.cara(*ids)
    return [ojos, halo]


def pieza_oreja(lado):
    """La oreja caida (doblada por arriba, cuelga junto a la mejilla), con su grueso; rota por el borde (en la textura)."""
    s = 1 if lado == "i" else -1
    pz = M.Pieza("oreja_" + lado, 2.4 * D, 2.6 * D, pintor=pintar_oreja, parte="cuerpo")
    filas = []
    for f, (xx, yy) in enumerate(((1.75, 19.45), (2.32, 19.25), (2.64, 18.7), (2.87, 17.95), (2.8, 17.2))):
        fila = []
        for c, dz in enumerate((-0.95, -0.32, 0.32, 0.95)):
            ancho = (0.9, 1.0, 0.95, 0.82, 0.55)[f]
            z = OREJA[2] + 0.3 + dz * ancho + 0.12 * f
            x = xx + 0.14 * (1 - (dz / 0.95) ** 2) * (f > 0)
            fila.append([s * x, yy, z])
        filas.append(fila if s > 0 else fila[::-1])
    rej = np.array(filas)

    def h(p, f, c):
        return ("oreja_" + lado, "cabeza", 1.0 if f > 0 else 0.6)
    # (de fuera: las filas bajan y las columnas van de delante a detras en la izquierda)
    M.placa(pz, rej[:, ::-1] if s > 0 else rej, 0.16, h, fuera=(0.0, 1.0, 0.0, 0.8), dentro=(0.0, 1.0, 0.0, 0.8),
            canto=(0.0, 1.0, 0.82, 1.0))
    return pz


# ------------------------------------------------------------------ las patas

GORDO = 1.12          # lo gordas que son las patas (las claves, de un perro mas flaco)


def _cadena_puntos(claves, n_por_tramo):
    """Puntos por tramos rectos entre las claves (cada clave: punto, radios); los radios, de clave a clave."""
    P, R = [], []
    for k in range(len(claves) - 1):
        a, ra = np.asarray(claves[k][0], float), np.asarray(claves[k][1], float)
        b, rb = np.asarray(claves[k + 1][0], float), np.asarray(claves[k + 1][1], float)
        n = n_por_tramo[k] if isinstance(n_por_tramo, (list, tuple)) else n_por_tramo
        for j in range(n):
            f = j / n
            P.append(a + (b - a) * f)
            R.append(ra + (rb - ra) * f)
    P.append(np.asarray(claves[-1][0], float))
    R.append(np.asarray(claves[-1][1], float))
    return np.array(P), np.array(R)


def pesos_delante(lado):
    """Los huesos de la pata de delante por la altura (del pecho al menudillo)."""
    def f(p, k=None):
        y = p[1]
        if y > 11.6:
            return ("pecho", "escapula_" + lado, 0.6 * M.suave((y - 11.6) / 1.4))
        if y > HOMBRO[1] + 0.5:
            return ("escapula_" + lado, "escapula_" + lado, 1.0)
        if y > HOMBRO[1] - 0.5:
            return ("escapula_" + lado, "hombro_" + lado, M.suave((y - HOMBRO[1] + 0.5) / 1.0))
        if y > CODO[1] + 0.7:
            return ("hombro_" + lado, "hombro_" + lado, 1.0)
        if y > CODO[1] - 0.7:
            return ("hombro_" + lado, "codo_" + lado, M.suave((y - CODO[1] + 0.7) / 1.4))
        if y > CARPO[1] + 0.45:
            return ("codo_" + lado, "codo_" + lado, 1.0)
        if y > CARPO[1] - 0.45:
            return ("codo_" + lado, "carpo_" + lado, M.suave((y - CARPO[1] + 0.45) / 0.9))
        if y > MANO[1] + 0.25:
            return ("carpo_" + lado, "carpo_" + lado, 1.0)
        return ("carpo_" + lado, "mano_" + lado, M.suave((y - MANO[1] + 0.35) / 0.6))
    return f


def pieza_pata_delante(lado):
    s = 1 if lado == "i" else -1
    claves = [((s * 2.35, 12.6, 5.2), (1.85, 1.9, 2.0, 2.0, 2.2)),       # (la escapula, dentro del cuerpo)
              ((s * 2.55, 10.8, 6.3), (1.75, 1.8, 2.0, 1.95, 2.2)),
              ((s * 2.68, 9.3, 6.1), (1.6, 1.65, 1.6, 1.95, 2.2)),       # el brazo (el triceps, detras)
              ((s * 2.76, 8.2, 4.95), (1.3, 1.3, 1.4, 1.6, 2.2)),
              ((s * 2.75, 7.45, 4.6), (1.15, 1.15, 1.3, 1.55, 2.2)),     # el codo (el olecranon, detras)
              ((s * 2.7, 6.2, 4.62), (1.05, 1.05, 1.15, 1.1, 2.2)),
              ((s * 2.62, 4.2, 4.7), (0.82, 0.82, 0.86, 0.84, 2.2)),
              ((s * 2.55, 2.5, 4.8), (0.74, 0.74, 0.8, 0.8, 2.2)),       # el carpo
              ((s * 2.52, 1.75, 5.0), (0.7, 0.7, 0.76, 0.72, 2.2)),
              ((s * 2.5, 1.05, 5.27), (0.74, 0.74, 0.8, 0.74, 2.2)),
              ((s * 2.5, 0.5, 5.37), (0.62, 0.62, 0.66, 0.6, 2.2))]          # (dentro de la mano)
    P, R = _cadena_puntos(claves, [3, 3, 2, 2, 3, 4, 3, 2, 2, 1])
    R[:, :4] *= GORDO
    pz = M.Pieza("pata_" + lado, 2 * math.pi * 1.3 * D, 12.5 * D, pintor=pintar_pata, parte="cuerpo")
    hues = pesos_delante(lado)
    # (e1 hacia la izquierda del perro: con la pata hacia abajo, e2 hacia delante)
    tubo_camino(pz, P, lambda k: (R[k][0], R[k][1], R[k][2], R[k][3], R[k][4]) if s > 0 else
                (R[k][1], R[k][0], R[k][2], R[k][3], R[k][4]), lambda p, k: hues(p), lados=14, arriba=(0.0, 0.0, 1.0),
                tapa_ini=True, tapa_fin=True)
    return pz


def pesos_detras(lado):
    """Los huesos de la pata de atras por los tramos (de la cadera al pie)."""
    def f(p, k=None):
        y, z = p[1], p[2]
        if y > RODILLA[1] + 0.8:
            # (lo de arriba del muslo va con la cadera: si no, al echar la pata adelante salia por detras de la grupa)
            if y > 9.0:
                return ("cadera", "muslo_" + lado, 0.92 * M.suave((y - 9.0) / 3.6))
            return ("muslo_" + lado, "muslo_" + lado, 1.0)
        if y > RODILLA[1] - 0.6 and z > -6.2:
            return ("muslo_" + lado, "pierna_" + lado, M.suave((y - RODILLA[1] + 0.6) / 1.4))
        if y > CORVEJON[1] + 0.5:
            return ("pierna_" + lado, "pierna_" + lado, 1.0)
        if y > CORVEJON[1] - 0.5:
            return ("pierna_" + lado, "corvejon_" + lado, M.suave((y - CORVEJON[1] + 0.5) / 1.0))
        if y > PIE[1] + 0.3:
            return ("corvejon_" + lado, "corvejon_" + lado, 1.0)
        return ("corvejon_" + lado, "pie_" + lado, M.suave((y - PIE[1] + 0.4) / 0.7))
    return f


def pieza_pata_detras(lado):
    s = 1 if lado == "i" else -1
    claves = [((s * 2.3, 13.2, -7.6), (2.3, 2.4, 2.9, 3.1, 2.2)),
              ((s * 2.55, 11.3, -6.7), (2.35, 2.25, 2.7, 3.0, 2.2)),      # el muslo
              ((s * 2.75, 9.2, -5.7), (1.9, 1.85, 2.0, 2.4, 2.2)),
              ((s * 2.85, 7.45, -4.95), (1.35, 1.35, 1.45, 1.6, 2.2)),     # la rodilla
              ((s * 2.82, 6.4, -6.0), (1.25, 1.25, 1.25, 1.75, 2.2)),     # la pierna (la pantorrilla, detras)
              ((s * 2.76, 5.0, -7.55), (0.88, 0.88, 0.95, 1.15, 2.2)),
              ((s * 2.7, 4.0, -8.6), (0.72, 0.72, 0.78, 0.98, 2.2)),      # el corvejon (la punta, detras)
              ((s * 2.66, 2.6, -8.25), (0.66, 0.66, 0.7, 0.72, 2.2)),
              ((s * 2.6, 1.05, -7.85), (0.68, 0.68, 0.74, 0.7, 2.2)),
              ((s * 2.58, 0.5, -7.72), (0.58, 0.58, 0.62, 0.58, 2.2))]       # (dentro del pie)
    P, R = _cadena_puntos(claves, [3, 3, 3, 2, 3, 2, 3, 3, 1])
    R[:, :4] *= GORDO
    pz = M.Pieza("pata_" + lado + "2", 2 * math.pi * 1.7 * D, 15.5 * D, pintor=pintar_pata, parte="cuerpo")
    hues = pesos_detras(lado)
    tubo_camino(pz, P, lambda k: (R[k][0], R[k][1], R[k][2], R[k][3], R[k][4]) if s > 0 else
                (R[k][1], R[k][0], R[k][2], R[k][3], R[k][4]), lambda p, k: hues(p), lados=14, arriba=(0.0, 0.0, 1.0),
                tapa_ini=True, tapa_fin=True)
    return pz


def pieza_mano(lado, detras=False):
    """La mano (o el pie): los dedos juntos, la almohadilla abajo y las unas delante."""
    s = 1 if lado == "i" else -1
    hueso = ("pie_" if detras else "mano_") + lado
    base = PIE if detras else MANO
    pz = M.Pieza(("pie_" if detras else "mano_") + lado, 2 * math.pi * 1.0 * D, 2.8 * D, pintor=pintar_mano, parte="cuerpo")
    z0 = base[2] - (0.55 if detras else 0.5)
    tabla = [(0.0, 0.7, 0.55, 0.25, 0.8, 0.35), (0.25, 0.88, 0.8, 0.18, 0.95, 0.62), (0.55, 1.03, 1.0, 0.12, 1.02, 0.7),
             (0.8, 1.1, 1.05, 0.1, 1.08, 0.6), (0.95, 1.08, 1.0, 0.1, 1.0, 0.45), (1.0, 0.88, 0.7, 0.12, 0.78, 0.3)]
    largo = 1.85 if detras else 2.0
    zs = np.linspace(0.0, 1.0, 9)
    secs = []
    for f in zs:
        _, rx, up, dn_, h, zc = [f] + [float(np.interp(f, [t[0] for t in tabla], [t[i] for t in tabla])) for i in range(1, 6)]
        cy = 0.12 + h * 0.5
        secs.append((np.array([s * base[0], cy, z0 + largo * f]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]),
                     M.superelipse(rx * 0.95, rx * 0.95, h * 0.5 + up * 0.0, h * 0.5, 2.6), _dedos(s * base[0])))
    M.tubo(pz, secs, 14, lambda p, k: (hueso, hueso, 1.0), th0=-math.pi / 2, tapa_ini=True, tapa_fin=True)
    return pz


def _dedos(cx):
    def f(th, p):
        q = np.array(p, float)
        # los surcos entre los dedos (por arriba, delante)
        dx = q[0] - cx
        if q[1] > 0.4:
            surco = 0.5 + 0.5 * math.cos(dx / 0.48 * math.pi)
            q[1] -= 0.08 * surco
        q[1] = max(q[1], 0.02)
        return q
    return f


def pieza_cola():
    puntos = [(0.0, 13.2, -9.0)] + COLA + [(0.0, 6.0, -12.35)]
    P, f, L = _remuestrear(puntos, 16)
    pz = M.Pieza("cola", 2 * math.pi * 0.8 * D, L * D, pintor=pintar_cola, parte="cuerpo")
    nombres = ["cadera"] + ["cola%d" % (k + 1) for k in range(4)]

    def h(p, k):
        # (por la altura: de la grupa a la punta)
        y = p[1]
        cortes = [12.75, 11.4, 9.3, 7.2]
        for i, c in enumerate(cortes):
            if y > c:
                ha, hb = nombres[i], nombres[min(i + 1, 4)]
                return (ha, hb, 1.0 - 0.5 * M.suave((c + 0.6 - y) / 0.6)) if y < c + 0.6 else (ha, ha, 1.0)
        return ("cola4", "cola4", 1.0)

    def radios(k):
        r = 0.95 - 0.55 * f[k]
        return (r, r, r * 1.05, r * 0.95, 2.1)
    tubo_camino(pz, P, radios, h, lados=10, arriba=(0.0, 0.0, -1.0), tapa_fin=True)
    return pz


# ------------------------------------------------------------------ el collar y el jaco

COLLAR_C = np.array([0.0, 13.75, 7.55])
COLLAR_EJE = np.array([0.0, 0.62, 0.79])


def pieza_collar():
    """El collar de cuero, ancho, con su borde, y los pinchos de hierro (ocho)."""
    eje = COLLAR_EJE / np.linalg.norm(COLLAR_EJE)
    e1, e2 = M.marco(eje, (0.0, 1.0, 0.0))
    banda = M.Pieza("collar", 2 * math.pi * 2.6 * D, 1.6 * D, pintor=pintar_collar, parte="cuerpo")
    n = 28
    # el aro: secciones a lo largo de una elipse alrededor del cuello (un rectangulo: lo ancho a lo largo del cuello)
    ids = []
    for j in range(n + 1):
        th = 2 * math.pi * j / n
        radial = e1 * math.cos(th) * 2.62 + e2 * math.sin(th) * (2.5 if math.sin(th) > 0 else 2.78)
        r = radial / np.linalg.norm(radial)
        fila = []
        for (da, dr, v) in ((-0.5, 0.0, 0.0), (-0.5, 0.3, 0.2), (0.5, 0.3, 0.8), (0.5, 0.0, 1.0)):
            p = COLLAR_C + radial + r * dr + eje * da
            fila.append(banda.punto(p, (j / n * banda.w, v * banda.h), ("cuello", "cuello", 1.0)))
        ids.append(fila)
    for j in range(n):
        a, b = ids[j], ids[j + 1]
        for k in range(3):
            banda.cara(a[k], a[k + 1], b[k + 1], b[k])
    pinchos = M.Pieza("pinchos", 4.0 * D, 1.6 * D, pintor=pintar_pinchos, parte="cuerpo")
    for j in range(8):
        th = 2 * math.pi * (j + 0.5) / 8
        radial = e1 * math.cos(th) * 2.62 + e2 * math.sin(th) * (2.5 if math.sin(th) > 0 else 2.78)
        r = radial / np.linalg.norm(radial)
        base = COLLAR_C + radial + r * 0.28
        _cono(pinchos, base, base + r * 1.05, 0.26, ("cuello", "cuello", 1.0), lados=6, u0=j / 8, u1=(j + 1) / 8)
    return [banda, pinchos]


def pieza_cadena():
    """Un trozo de cadena que cuelga del collar (de la argolla de delante, por el pecho): eslabones de hierro."""
    pz = M.Pieza("cadena", 3.0 * D, 2.0 * D, pintor=pintar_pinchos, parte="cuerpo", grupo="cadena")
    eje = COLLAR_EJE / np.linalg.norm(COLLAR_EJE)
    e1, e2 = M.marco(eje, (0.0, 1.0, 0.0))
    p = COLLAR_C - e2 * 3.05
    for k in range(5):
        c = p + np.array([0.0, -0.62 * k - 0.1, 0.18 * k])
        hueso = ("cuello", "pecho", 0.7 - 0.13 * k)
        plano = (np.array([1.0, 0.0, 0.0]) if k % 2 == 0 else np.array([0.0, 0.0, 1.0]))
        _eslabon(pz, c, plano, hueso, u0=k / 5, u1=(k + 1) / 5)
    return pz


def _eslabon(pz, c, plano, huesos, u0, u1):
    """Un eslabon: un anillo alargado (en vertical) en el plano de `plano` y y."""
    n = 10
    a, b = 0.26, 0.42          # medio ancho, medio alto
    r = 0.075
    ids = []
    for j in range(n + 1):
        th = 2 * math.pi * j / n
        centro = c + plano * a * math.cos(th) + np.array([0.0, b * math.sin(th), 0.0])
        rad = plano * math.cos(th) + np.array([0.0, math.sin(th), 0.0])
        rad /= np.linalg.norm(rad)
        perp = np.cross(plano, np.array([0.0, 1.0, 0.0]))
        fila = []
        for q in range(4):
            ph = 2 * math.pi * q / 4
            p = centro + (rad * math.cos(ph) + perp * math.sin(ph)) * r
            fila.append(pz.punto(p, ((u0 + (u1 - u0) * j / n) * pz.w, q / 4 * pz.h), huesos))
        ids.append(fila)
    for j in range(n):
        for q in range(4):
            pz.cara(ids[j][q], ids[j][(q + 1) % 4], ids[j + 1][(q + 1) % 4], ids[j + 1][q])


def pieza_jaco():
    """El jaco: la cota de cuero con placas de hierro sobre el lomo, de la cruz a la grupa y hasta media barriga por los lados
    (con su grueso; el borde de abajo, roto, en la textura)."""
    zs = np.linspace(-7.6, 5.6, 16)
    ths = np.linspace(math.radians(-38), math.radians(218), 15)
    rej = np.zeros((len(ths), len(zs), 3))
    for i, th in enumerate(ths):
        for j, z in enumerate(zs):
            p = superficie_tronco(z, th)
            cy = tronco(z)[0]
            n = p - np.array([0.0, cy, z])
            n[2] = 0.0
            n /= max(np.linalg.norm(n), 1e-9)
            rej[i, j] = p + n * 0.32
    # (las filas, de lo alto del lado izquierdo... asi: las filas son los angulos de la izquierda abajo a la derecha abajo y las
    # columnas de delante a detras: mira hacia fuera)
    pz = M.Pieza("jaco", 2 * 13.5 * D, 16 * D, pintor=pintar_jaco, parte="jaco", grupo="jaco")
    M.placa(pz, rej, 0.22, lambda p, f, c: pesos_tronco(p), fuera=(0.0, 0.48, 0.0, 1.0), dentro=(0.5, 0.98, 0.0, 1.0),
            canto=(0.0, 0.98, 0.0, 0.02))
    return pz


# ------------------------------------------------------------------ todas

def piezas(con=("jaco", "cadena")):
    ps = [pieza_tronco(), pieza_cuello(), pieza_cabeza(), pieza_mandibula(), pieza_boca(), pieza_dientes()] + pieza_ojos()
    for lado in ("d", "i"):
        ps += [pieza_oreja(lado), pieza_pata_delante(lado), pieza_pata_detras(lado), pieza_mano(lado), pieza_mano(lado, True)]
    ps += [pieza_cola()] + pieza_collar()
    if "cadena" in con:
        ps.append(pieza_cadena())
    if "jaco" in con:
        ps.append(pieza_jaco())
    return ps


# ------------------------------------------------------------------ los pintores

PALETAS = {
    # el atigrado pardo (de siempre), el gris ceniza y el negro
    "pardo": {"fondo": ["#21180f", "#3c2e20", "#5a4632", "#776046", "#917a5c"], "rayas": "#0f0a07", "careta": "#0e0b09",
              "piel": "#76655c"},
    "gris": {"fondo": ["#1c1b18", "#33312c", "#4b4740", "#635e55", "#7a746a"], "rayas": "#121110", "careta": "#0e0d0c",
             "piel": "#7a6e68"},
    "negro": {"fondo": ["#141110", "#221d1a", "#342c27", "#463c34", "#5a4d42"], "rayas": "#0d0b0a", "careta": "#0b0908",
              "piel": "#6e625c"},
}
PALETA = dict(PALETAS["pardo"])


def _dir_pelo(pos):
    """Hacia donde va el pelo en cada sitio (en reposo): hacia atras por el cuerpo y el cuello, hacia abajo por las patas y los
    lados, desde la trufa hacia la nuca en la cabeza."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    d = np.zeros(pos.shape)
    d[..., 2] = -1.0
    d[..., 1] = -0.35 - 0.5 * np.clip((10.5 - y) / 3.0, 0, 1)
    pata = (np.abs(x) > 1.6) & (y < 9.0)
    d[pata] = [0.0, -1.0, 0.05]
    n = np.linalg.norm(d, axis=-1, keepdims=True)
    return d / n


def _pelo(pos, nor, sem, base_t=0.55, contraste=1.0, largo=4.0):
    """La luz del pelo de cada texel (0..1): mechones finos a lo largo de hacia donde va el pelo, con lo de debajo mas oscuro."""
    d = _dir_pelo(pos)
    along = np.sum(pos * d, axis=-1, keepdims=True)
    p2 = pos - (1 - 1.0 / largo) * d * along
    fino = T.ruido3(p2, 0.22, sem, 2)
    medio = T.ruido3(p2, 0.55, sem + 1, 2)
    grueso = T.ruido3(pos, 1.6, sem + 2, 3)
    t = base_t + contraste * (0.42 * (fino - 0.5) + 0.3 * (medio - 0.5) + 0.35 * (grueso - 0.5))
    return np.clip(t, 0, 1)


def _atigrado(pos, sem):
    """Las rayas oscuras del atigrado (por los lados, casi de arriba abajo, algo inclinadas hacia atras)."""
    q = pos * np.array([1.0, 0.32, 1.0]) + np.array([0.0, 0.0, 1.0]) * pos[..., 1:2] * 0.25
    r = T.ruido3(q, 0.75, sem, 3)
    return np.clip((r - 0.53) * 6.0, 0, 1)


def _calvas(pos, sem, cuanto=1.0):
    """Las calvas de la sarna (0..1: 1, sin pelo)."""
    m = T.ruido3(pos, 1.5, sem, 4)
    return np.clip((m - (0.7 - 0.05 * cuanto)) * 7, 0, 1)


def _piel_muerta(pos, nor, sem):
    rgb = T.col(PALETA["piel"]) * (0.8 + 0.35 * T.ruido3(pos, 0.6, sem, 3))[..., None]
    costra = np.clip((T.ruido3(pos, 0.35, sem + 1, 2) - 0.66) * 5, 0, 1)
    rgb = rgb * (1 - costra[..., None]) + T.col("#4a201a") * costra[..., None]
    vena = np.abs(T.ruido3(pos, 0.9, sem + 2, 2) - 0.5) < 0.02
    rgb[vena] = rgb[vena] * 0.7 + T.col("#3b2e44") * 0.3
    return rgb


def pelaje(pz, pos, nor, den, sem, calvas=1.0, careta=None, costillas=False, sangre=None, barro=False, baba=None, cicatrices=1.0,
           luz=0.1):
    """El pelo del perro: el fondo atigrado con sus mechones, la careta negra, las calvas de piel muerta, las costillas que se
    marcan, cicatrices, sangre, barro y la baba."""
    h, w = pos.shape[:2]
    t = _pelo(pos, nor, sem)
    rgb = T.rampa(t, PALETA["fondo"])
    # lo de abajo (la tripa, el pecho, por dentro de las patas), algo mas claro
    claro = np.clip((10.5 - pos[..., 1]) / 3.0, 0, 1) * np.clip(-nor[..., 1], 0, 1)
    rgb = rgb * (1 + 0.15 * claro[..., None])
    # el atigrado
    at = _atigrado(pos, sem + 10) * np.clip(t * 1.6, 0.4, 1.0)
    rgb = rgb * (1 - 0.82 * at[..., None]) + T.col(PALETA["rayas"]) * 0.82 * at[..., None]
    if careta is not None:
        c = np.clip(careta(pos), 0, 1)
        rgb = rgb * (1 - 0.72 * c[..., None]) + T.col(PALETA["careta"]) * 0.72 * c[..., None] * (0.8 + 0.6 * t[..., None])
    if costillas:
        x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
        fase = (z + 0.32 * (13.5 - y)) / 1.25
        surco = np.clip((np.cos(fase * 2 * math.pi) - 0.55) * 2.2, 0, 1)
        donde = np.clip((np.abs(x) - 1.7) / 0.8, 0, 1) * np.clip((13.6 - y) / 1.2, 0, 1) * np.clip((y - 8.6) / 1.2, 0, 1) \
            * np.clip((z + 1.8) / 1.5, 0, 1) * np.clip((6.0 - z) / 1.5, 0, 1)
        rgb *= (1 - 0.45 * surco * donde)[..., None]
        lomo = np.clip((np.cos(fase * 2 * math.pi + 1.4) - 0.7) * 3, 0, 1) * donde
        rgb *= (1 + 0.18 * lomo)[..., None]
    # las calvas (piel muerta, con el borde del pelo mas oscuro)
    if calvas > 0:
        cv = _calvas(pos, sem + 20, calvas)
        borde = np.clip(1 - np.abs(cv - 0.5) * 2, 0, 1) * (cv > 0.05)
        rgb = rgb * (1 - 0.3 * borde[..., None])
        rgb = rgb * (1 - cv[..., None]) + _piel_muerta(pos, nor, sem + 21) * cv[..., None]
    # cicatrices: rayas claras y finas, sin pelo
    q = pos * np.array([1.0, 0.25, 0.6])
    ci = (np.abs(T.ruido3(q, 1.1, sem + 30, 2) - 0.5) < 0.007 * cicatrices) & (T.ruido3(pos, 2.0, sem + 31, 2) > 0.62)
    rgb[ci] = rgb[ci] * 0.55 + T.col("#8a6f66") * 0.45
    if sangre is not None:
        s = np.clip(sangre(pos), 0, 1)
        gotas = T.ruido3(pos * np.array([1.0, 0.3, 1.0]), 0.4, sem + 40, 3)
        s = np.clip(s * (0.6 + gotas), 0, 1)
        rgb = rgb * (1 - 0.8 * s[..., None]) + T.col("#3d0b08") * 0.8 * s[..., None]
    if baba is not None:
        b = np.clip(baba(pos), 0, 1) * np.clip((T.ruido3(pos * np.array([1.0, 0.25, 1.0]), 0.3, sem + 50, 2) - 0.35) * 2.5, 0, 1)
        rgb = rgb * (1 - 0.7 * b[..., None]) + T.col("#8fa63a") * 0.7 * b[..., None]
    if barro:
        b = np.clip((3.2 - pos[..., 1]) / 2.2, 0, 1) * (0.55 + 0.6 * T.ruido3(pos, 0.5, sem + 60, 3))
        b = np.clip(b, 0, 1)
        rgb = rgb * (1 - 0.6 * b[..., None]) + T.col("#2e261d") * 0.6 * b[..., None]
    return T.rgba(rgb * T.luz_arriba(nor, luz)[..., None])


def _sangre_pecho(pos):
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    return np.clip((z - 6.0) / 2.0, 0, 1) * np.clip((11.0 - y) / 1.5, 0, 1) * np.clip(1 - np.abs(x) / 2.0, 0, 1) * 0.8


def pintar_tronco(pz, pos, nor, den):
    return pelaje(pz, pos, nor, den, 101, costillas=True, sangre=_sangre_pecho)


def pintar_cuello(pz, pos, nor, den):
    def sangre(p):
        return np.clip((12.6 - p[..., 1]) / 2.0, 0, 1) * np.clip(-0.2 - (p[..., 1] - 15.5) / 3, 0, 1) * 0.0 + \
            np.clip((15.6 - p[..., 1]) / 2.5, 0, 1) * np.clip(p[..., 2] - 7.5, 0, 1) * 0.6
    return pelaje(pz, pos, nor, den, 102, calvas=0.6, sangre=sangre)


def _careta(pos):
    """La careta negra del mastin: el morro entero y alrededor de los ojos."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    morro = np.clip((z - 12.4) / 0.9, 0, 1)
    ojos = np.clip(1 - np.hypot((np.abs(x) - 1.5) / 1.1, (z - 12.8) / 0.9), 0, 1) * np.clip((y - 17.0) / 0.6, 0, 1)
    return np.clip(morro + ojos, 0, 1)


def _boca_cerca(pos):
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    return np.clip((z - 13.6) / 1.2, 0, 1) * np.clip((16.1 - y) / 0.7, 0, 1)


def _baba(pos):
    """La baba verdosa: hilos que cuelgan del borde de los belfos (a lo largo de y)."""
    hilos = np.clip((T.ruido3(pos * np.array([1.0, 0.15, 1.0]), 0.28, 151, 2) - 0.6) * 4, 0, 1)
    return _boca_cerca(pos) * hilos


def pintar_cabeza(pz, pos, nor, den):
    img = pelaje(pz, pos, nor, den, 103, calvas=0.45, careta=_careta, sangre=lambda p: _boca_cerca(p) * 0.7, baba=_baba,
                 cicatrices=0.5, luz=0.22)
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    rgb = img[..., :3]
    # las arrugas del morro (de lado a lado por encima, entre los ojos y la trufa) y las del entrecejo
    arr = (z > 12.9) & (z < 14.6) & (y > 17.4)
    fase = np.cos((z + 0.25 * np.abs(x)) / 0.42 * 2 * math.pi + 3 * T.ruido3(pos, 0.6, 131, 2))
    rgb[arr] *= (1 - 0.3 * np.clip(fase[arr] - 0.4, 0, 1))[:, None]
    # la raya de la boca: el borde de abajo de los belfos, oscuro y humedo
    labio = (z > 13.4) & (y < 15.75) & (y > 15.25)
    rgb[labio] = rgb[labio] * 0.35 + T.col("#24100d") * 0.65
    # la trufa: negra, humeda y con su brillo
    trufa = (z > 16.55) & (y > 16.8) & (np.abs(x) < 1.05)
    if trufa.any():
        t = T.ruido3(pos, 0.12, 104, 2)
        c = T.rampa(np.clip(t * 0.5 + 0.45 * np.clip(nor[..., 1] + 0.2, 0, 1), 0, 1), ["#080707", "#1a1616", "#4a4342"])
        rgb[trufa] = c[trufa]
        fosa = trufa & (z > 16.8) & (np.abs(np.abs(x) - 0.42) < 0.2) & (y < 17.25)
        rgb[fosa] = [8, 6, 6]
    img[..., :3] = rgb
    return img


def pintar_mandibula(pz, pos, nor, den):
    img = pelaje(pz, pos, nor, den, 105, calvas=0.3, careta=lambda p: np.full(p.shape[:-1], 0.85),
                 sangre=lambda p: np.clip((p[..., 2] - 12.5) / 2.5, 0, 1) * 0.6, baba=lambda p: _baba(p + np.array([0, 0.5, 0])),
                 cicatrices=0.3, luz=0.2)
    # el borde de la boca (arriba), oscuro
    y = pos[..., 1]
    borde = (nor[..., 1] > 0.55)
    img[borde, :3] = img[borde, :3] * 0.4 + T.col("#2a100d") * 0.6
    return img


def pintar_boca(pz, pos, nor, den):
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    r = T.ruido3(pos, 0.3, 106, 3)
    rgb = T.rampa(r, ["#2a0d0c", "#4e1a17", "#6b2a24"])
    # las rugosidades del paladar (de lado a lado) y la raya de la lengua
    pal = X < w / 2
    rug = (np.cos(pos[..., 2] / 0.55 * 2 * math.pi) > 0.6) & pal
    rgb[rug] *= 0.7
    leng = (~pal) & (np.abs(pos[..., 0]) < 0.08)
    rgb[leng] *= 0.6
    # la baba verdosa por la lengua
    baba = (~pal) & (T.ruido3(pos, 0.25, 107, 2) > 0.62)
    rgb[baba] = rgb[baba] * 0.5 + T.col("#7d9230") * 0.5
    return T.rgba(rgb)


def pintar_dientes(pz, pos, nor, den):
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    t = 1 - Y / h
    rgb = T.rampa(np.clip(0.25 + 0.75 * (1 - t) * 0.9 + 0.1 * T.ruido3(pos, 0.15, 108, 2), 0, 1),
                  ["#4a3626", "#9b8a62", "#cdbf98", "#e6dcc0"])
    # la encia (la base, oscura) y la sangre de las puntas
    rgb[Y > h * 0.82] = T.col("#3a1714")
    sang = (Y < h * 0.3) & (T.ruido3(pos, 0.2, 109, 2) > 0.55)
    rgb[sang] = rgb[sang] * 0.4 + T.col("#5a0f0c") * 0.6
    return T.rgba(rgb)


def pintar_ojos(pz, pos, nor, den):
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    img = np.zeros((h, w, 4))
    for k in (0, 1):
        cx = w * (0.25 + 0.5 * k)
        dx = (X - cx) / (w * 0.25)
        dy = (Y - h / 2) / (h / 2)
        d = np.sqrt(dx ** 2 + dy ** 2)
        m = d < 1.0
        c = T.rampa(1 - d, ["#2f4a08", "#7fa01c", "#d6e650", "#fbffd0"])
        # la pupila, una raya negra
        pu = m & (np.abs(dx) < 0.16) & (np.abs(dy) < 0.75)
        c[pu] = T.col("#141a06")
        img[m, :3] = c[m]
        img[m, 3] = 255
    return img


def pintar_halo(pz, pos, nor, den):
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    img = np.zeros((h, w, 4))
    for k in (0, 1):
        cx = w * (0.25 + 0.5 * k)
        dx = (X - cx) / (w * 0.25)
        dy = (Y - h / 2) / (h / 2)
        g = np.exp(-(dx ** 2 + dy ** 2) * 3.2) * (np.abs(dx) < 1) * (np.abs(dy) < 1)
        lado = (X < w / 2) if k == 0 else (X >= w / 2)
        img[lado, 0] += 110 * g[lado]
        img[lado, 1] += 175 * g[lado]
        img[lado, 2] += 22 * g[lado]
    img[..., 3] = 255
    return img


def pintar_oreja(pz, pos, nor, den):
    h, w = pos.shape[:2]
    img = pelaje(pz, pos, nor, den, 110, calvas=0.8, careta=lambda p: np.full(p.shape[:-1], 0.55))
    # por dentro (la parte de la textura de dentro es la misma: mas oscura y con poco pelo) y el borde roto (la punta, abajo)
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    a, corte = T.borde_roto(h, w, 111, hondo=0.16 * h, flecos=False, desde=0.2 * h)
    muesca = (np.abs(X - w * 0.35) < w * 0.07) & (Y > h * 0.45) & (Y < h * 0.8)
    a = np.where(muesca, 0.0, a)
    img[..., 3] = np.where(Y > 0.82 * h, 255, a)
    return img


def pintar_pata(pz, pos, nor, den):
    return pelaje(pz, pos, nor, den, 112 + (1 if pz.nombre.endswith("2") else 0), calvas=0.7, barro=True)


def pintar_mano(pz, pos, nor, den):
    img = pelaje(pz, pos, nor, den, 114, calvas=0.0, barro=True)
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    # la almohadilla (abajo, negra y gastada) y las unas (delante, abajo)
    alm = y < 0.22
    img[alm, :3] = T.rampa(T.ruido3(pos[alm], 0.2, 115, 2), ["#100d0c", "#2a2421"])
    zmax = np.max(z[den]) if den.any() else 0
    una = (z > zmax - 0.32) & (y < 0.55)
    img[una, :3] = T.rampa(T.ruido3(pos[una], 0.15, 116, 2), ["#1a1512", "#3d342b", "#5e5241"])
    return img


def pintar_cola(pz, pos, nor, den):
    return pelaje(pz, pos, nor, den, 117, calvas=1.4)


def pintar_collar(pz, pos, nor, den):
    h, w = pos.shape[:2]
    img = T.cuero(pz, pos, nor, den, sem=118, base="#2e2018", gastado=0.8)
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    # el canto (los bordes, mas claros y gastados) y una fila de tachuelas
    borde = (Y < h * 0.22) | (Y > h * 0.78)
    img[borde, :3] *= 1.25
    paso = w / 28.0
    tx = np.abs(((X / paso) % 1.0) - 0.5) * paso
    tach = (tx < 2.2) & (np.abs(Y - h / 2) < 2.2)
    img[tach, :3] = T.rampa(np.clip(0.5 + 0.5 * (h / 2 - Y[tach]) / 2.2, 0, 1), ["#3a3330", "#7c766e", "#a59f95"])
    return img


def pintar_pinchos(pz, pos, nor, den):
    return T.acero(pz, pos, nor, den, sem=119, base="#4c4c4f", oxido=0.8, golpes=0.4)


def pintar_jaco(pz, pos, nor, den):
    """El jaco: por fuera, filas de placas de hierro pequenas remachadas sobre el cuero (cada fila tapa el borde de arriba de la
    de debajo, como escamas que bajan del lomo; corridas media placa una fila si y otra no), con oxido y golpes; por dentro, el
    cuero. El borde de abajo de los dos lados, roto."""
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    img = T.cuero(pz, pos, nor, den, sem=120, base="#2c1f16", gastado=0.7)
    fuera = X < w * 0.5
    u = X / (w * 0.48)
    v = Y / h
    cols, filas = 13, 12
    fv = v * filas
    fu = u * cols + 0.5 * (np.floor(fv) % 2)
    du = (fu % 1.0) - 0.5
    dv = (fv % 1.0) - 0.5
    # hacia el lomo (+): las filas de la izquierda suben con v y las de la derecha bajan
    lomo = np.where(v < 0.5, dv, -dv)
    placa = fuera & (np.abs(du) < 0.45) & (lomo > -0.5) & (lomo < 0.47) & (v > 0.03) & (v < 0.97)
    esq = (np.abs(du) > 0.33) & (lomo < -0.3) & (np.hypot(np.abs(du) - 0.33, lomo + 0.3) > 0.12)
    placa &= ~esq
    ac = T.acero(pz, pos, nor, den, sem=121, base="#3a3a3b", oxido=0.4, golpes=0.7)[..., :3]
    # la luz de cada placa: el borde de abajo (el que tapa a la de debajo) con su filo de luz; arriba, la sombra de la de encima
    luz = 1.0 + 0.28 * np.clip((-lomo - 0.36) * 8, 0, 1) - 0.45 * np.clip((lomo - 0.3) * 6, 0, 1)
    luz -= 0.25 * np.clip((np.abs(du) - 0.38) * 12, 0, 1)
    img[placa, :3] = (ac * luz[..., None])[placa]
    # la sombra que echa cada placa sobre el cuero de debajo
    sombra = fuera & ~placa & (lomo > 0.25)
    img[sombra, :3] *= 0.55
    # el remache (arriba de cada placa)
    rem = placa & (np.hypot(du * 1.0, (lomo - 0.28) * 1.25) < 0.085)
    img[rem, :3] = T.rampa(np.clip(0.5 - (lomo[rem] - 0.28) * 4, 0, 1), ["#3d3934", "#8e887d", "#b5afa2"])
    # el borde de abajo (los dos lados: las filas de arriba y de abajo de la rejilla), roto
    a1, _ = T.borde_roto(h, w, 122, hondo=0.05 * h, flecos=True)
    a2, _ = T.borde_roto(h, w, 123, hondo=0.05 * h, flecos=True)
    a = np.minimum(a1, a2[::-1])
    img[..., 3] = np.where((Y > h * 0.05) & (Y < h * 0.95), 255, a)
    return img


# ------------------------------------------------------------------ todo junto

def hacer(con=("jaco", "cadena"), paleta="pardo"):
    PALETA.clear()
    PALETA.update(PALETAS[paleta])
    ps = piezas(con)
    for p in ps:
        p.normales()
    alto = M.empaquetar(ps, 512)
    tex = M.pintar_atlas(ps, 512, alto)
    return ps, tex


def guardar():
    esq = esqueleto()
    nombres = [h.nombre for h in esq.huesos]
    texturas = {}
    ps = None
    for paleta in PALETAS:
        ps, tex = hacer(paleta=paleta)
        texturas[paleta] = tex
    var = {"huesos": [{"n": h.nombre, "padre": esq.i[h.padre] if h.padre else -1, "pivote": [round(float(v), 4) for v in h.pivote]}
                      for h in esq.huesos],
           "partes": M.a_json(ps, nombres, 512, texturas["pardo"].shape[0])}
    d = {"formato": 2, "textura": [512, texturas["pardo"].shape[0]], "escala": 1 / 16.0, "variantes": {"base": var}}
    ruta = os.path.join(ASSETS, "cuerpos", NOMBRE + ".json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    for paleta, tex in texturas.items():
        nombre = NOMBRE if paleta == "pardo" else NOMBRE + "_" + paleta
        Image.fromarray(tex, "RGBA").save(os.path.join(ASSETS, "textures", "entity", nombre + ".png"), optimize=True)
    n = sum(len(p.P) for p in ps)
    print("perro de guerra: %d piezas, %d puntos, %d caras, textura %dx%d -> %s" % (
        len(ps), n, sum(len(p.caras) for p in ps), 512, texturas["pardo"].shape[0], os.path.relpath(ruta, RAIZ)))


CAMARAS = {"lado": ((-3.2, 0.85, 0.15), (0, 0.6, 0.0), 34), "frente": ((-0.5, 1.0, 3.0), (0, 0.75, 0.2), 34),
           "tres_cuartos": ((-2.3, 1.25, 2.2), (0, 0.6, 0.1), 34), "detras": ((1.2, 1.2, -2.8), (0, 0.6, -0.1), 34),
           "cara": ((-0.55, 1.15, 1.75), (0, 1.05, 0.75), 22), "arriba": ((0.05, 3.4, 0.2), (0, 0.5, 0.0), 34)}


def vistas(carpeta, pose=None, nombre="perro", con=("jaco", "cadena"), paleta="pardo", noche=False, camaras=None):
    import vista_malla as V
    os.makedirs(carpeta, exist_ok=True)
    esq = esqueleto()
    ps, tex = hacer(con, paleta)
    defo = M.deformar(ps, esq, pose or {})
    tris = V.triangulos(defo, tex.shape[1], tex.shape[0], extra=V.suelo())
    for k in (camaras or CAMARAS):
        cam, mira, fov = CAMARAS[k]
        img = V.dibujar(tris, tex, cam, mira, ancho=560, alto=420, fov=fov, noche=noche)
        img.save(os.path.join(carpeta, "%s_%s%s.png" % (nombre, k, "_noche" if noche else "")))
    Image.fromarray(tex, "RGBA").save(os.path.join(carpeta, nombre + "_textura.png"))


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        paleta = sys.argv[sys.argv.index("--paleta") + 1] if "--paleta" in sys.argv else "pardo"
        con = tuple(sys.argv[sys.argv.index("--con") + 1].split(",")) if "--con" in sys.argv else ("jaco", "cadena")
        camaras = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else None
        vistas(carpeta, paleta=paleta, con=con, camaras=camaras, noche="--noche" in sys.argv)
    else:
        guardar()
