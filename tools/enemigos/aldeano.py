"""El aldeano enloquecido (parte 13d1; el formulario de los enemigos de la Ciudad Portuaria: "gente del pueblo enloquecida", "los
del pueblo queman"): la gente de la ciudad y de las aldeas que ha perdido la cabeza y sale con antorchas, horcas, cuchillas de
carnicero, hoces y garrotes. Con el mismo esqueleto que el soldado (asi valen sus herramientas, la muerte y lo que le pasa) y
proporciones de verdad, pero sin armadura: el sayo de lana hasta debajo de la rodilla (gastado, remendado, chamuscado y con
manchas; abierto delante y detras, se abre al andar), las mangas hasta la muneca con el puno deshilachado, la cuerda de
esparto por cinturon con su bolsa, los calzones de lana con las espinillas vendadas con trapos, los zapatos de cuero gastado,
la capucha de lana con su esclavina rota sobre los hombros y la cara: viva pero palida y consumida, los ojos muy abiertos con
la locura (brillan amarillos, como una llama), las ojeras, las cejas levantadas, la boca abierta gritando con los dientes, la
barba de dias, una quemadura y sangre; y, segun quien sea, el sombrero de fieltro de ala ancha por encima de la capucha y el
mandil de cuero del carnicero (con sangre). Tres colores de ropa (tres texturas: parda, gris y roja).

Las armas (de `tools/combate/armas3d.py`): la cuchilla de carnicero, la hoz, el garrote y la antorcha (en la otra mano) y la
horca, a dos manos.

    python3 tools/enemigos/aldeano.py               # cuerpos/aldeano_enloquecido.json y sus tres texturas
    python3 tools/enemigos/aldeano.py --vistas DIR  # dibujos sin el juego
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))
sys.path.insert(0, os.path.join(AQUI, "..", "bloques"))

import hueco as H  # noqa: E402
import malla3d as M  # noqa: E402
import pintura as T  # noqa: E402

RAIZ = H.RAIZ
ASSETS = H.ASSETS
D = M.DENS
NOMBRE = "aldeano_enloquecido"
ATLAS = 512

# lo que puede llevar (grupos de las partes de la malla): el sombrero y el mandil
GRUPOS = ("sombrero", "mandil")

# los colores de la ropa de cada textura: el sayo, la capucha, los calzones, el sombrero y el mandil
PALETAS = {
    "pardo": {"sayo": "#4b3b2b", "capucha": "#5b2b22", "calzon": "#3b362f", "sombrero": "#2c241f", "mandil": "#4a3020"},
    "gris": {"sayo": "#3c4449", "capucha": "#4b3d2f", "calzon": "#36332e", "sombrero": "#23211f", "mandil": "#463024"},
    "rojo": {"sayo": "#5a2626", "capucha": "#3f3f3a", "calzon": "#332f2b", "sombrero": "#302620", "mandil": "#4c3324"},
}
PAL = PALETAS["pardo"]          # (la pone `hacer`)


def esqueleto():
    """El del soldado (los mismos huesos y en el mismo orden: el mandil cuelga de los de sus faldones)."""
    return H.esqueleto()


def suave(s):
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3 - 2 * s)


def _g(x, s):
    return np.exp(-(np.asarray(x, float) / s) ** 2)


_interp = H._interp
_seccion_y = H._seccion_y


# ------------------------------------------------------------------ la cara

# el hueco de la cara en la capucha (algo mas grande que el de la cofia del soldado: asoman la boca abierta y la barbilla)
HUECO_C, HUECO_X, HUECO_Y = (0.0, 28.32), 1.12, 1.36
BOCA_Y, BOCA_X, BOCA_H = 27.46, 0.36, 0.21
OJO_X, OJO_Y = 0.58, 28.86


def _ceja_y(ax):
    """La altura de las cejas (levantadas: suben hacia fuera)."""
    return 29.27 + 0.14 * np.clip(ax - 0.25, 0, 1)


def cara_z(x, y):
    """La superficie de la cara (z) en (x, y): consumida (las mejillas hundidas, los pomulos marcados), los ojos muy abiertos
    (el globo un poco fuera y las ojeras), las cejas levantadas con el ceno, la nariz, la boca abierta gritando (un hueco con
    los labios alrededor) y la mandibula caida; lo que queda bajo la capucha se mete hacia dentro."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    ax = np.abs(x)
    f = 0.16 * _g(y - _ceja_y(ax), 0.12) * (1 - suave((ax - 1.0) / 0.35)) * suave((ax - 0.1) / 0.18)     # las cejas
    f = f - 0.05 * _g(ax - 0.1, 0.06) * _g(y - 29.15, 0.22)                                               # el ceno
    f = f + 0.07 * _g(ax - OJO_X, 0.22) * _g(y - OJO_Y, 0.15)                                             # el globo
    f = f - 0.15 * _g(ax - 0.6, 0.3) * _g(y - 28.55, 0.13)                                                # las ojeras
    f = f + 0.11 * _g(ax - 1.0, 0.3) * _g(y - 28.32, 0.22)                                                # los pomulos
    f = f - 0.27 * _g(ax - 0.9, 0.33) * _g(y - 27.78, 0.33)                                               # las mejillas
    t = np.where(y > 28.0, np.clip((29.15 - y) / 1.15, 0, 1), np.clip(1 - (28.0 - y) / 0.2, 0, 1))
    f = f + 0.34 * _g(x, 0.13 + 0.09 * t) * t                                                            # la nariz
    f = f + 0.07 * _g(ax - 0.17, 0.08) * _g(y - 28.04, 0.08)                                              # las aletas
    m = np.sqrt((x / BOCA_X) ** 2 + ((y - BOCA_Y) / BOCA_H) ** 2)
    f = f - 0.5 * np.clip(1 - m, 0, 1) ** 0.6 + 0.05 * _g(m - 1.05, 0.14)                                 # la boca abierta
    f = f + 0.12 * _g(x, 0.5) * _g(y - 26.92, 0.24)                                                       # la barbilla
    re = np.sqrt((x / HUECO_X) ** 2 + ((y - HUECO_C[1]) / HUECO_Y) ** 2)
    dentro = 1.3 * np.maximum(0.0, re - 1.02)
    return H.cara_base(x, y) + f - dentro


def ojo(lado):
    x = lado * OJO_X
    return np.array([x, OJO_Y, float(cara_z(x, OJO_Y)) + 0.04])


# ------------------------------------------------------------------ las piezas

def pieza_sayo():
    """El cuerpo del sayo (de los hombros a la cadera; lo de arriba queda bajo la esclavina)."""
    pz = M.Pieza("sayo", 16.6 * D, 10.2 * D, pintor=pintar_sayo, parte="cuerpo")
    secs = []
    for y in np.arange(25.5, 15.55, -0.45):
        rx, zf, zb, e, zc = H.tronco(y)
        secs.append(_seccion_y(y, rx - 0.08, rx - 0.08, zf - 0.08, zb - 0.06, e, cz=zc))
    M.tubo(pz, secs, 28, H.pesos_tronco, th0=0.0)
    return pz


# la falda del sayo (de las caderas a debajo de la rodilla, mas ancha abajo): y, medio ancho, delante, detras, centro en z
FALDA = [(16.5, 3.26, 1.96, 2.1, -0.04), (15.4, 3.36, 2.04, 2.2, -0.04), (14.2, 3.46, 2.12, 2.28, -0.04),
         (12.8, 3.6, 2.22, 2.38, -0.04), (11.2, 3.76, 2.34, 2.5, -0.04), (9.6, 3.92, 2.46, 2.62, -0.04),
         (8.6, 4.0, 2.52, 2.68, -0.04)]
FALDA_ABAJO = 8.6


def pieza_falda(lado):
    """Media falda del sayo (la derecha: de atras, por la derecha, a delante; la izquierda al reves): abierta delante y detras,
    cada mitad sigue a su muslo (se abre al andar); el bajo, roto (en la textura)."""
    pz = M.Pieza("falda_" + lado, 10.0 * D, 8.2 * D, pintor=pintar_sayo, parte="cuerpo", falda=True, lado=lado)
    filas = []
    ys = np.linspace(16.5, FALDA_ABAJO, 15)
    if lado == "d":
        fis = np.linspace(math.radians(270), math.radians(90), 15)
    else:
        fis = np.linspace(math.radians(90), math.radians(-90), 15)
    for y in ys:
        rx, zf, zb, zc = (_interp(FALDA, y, k) for k in (1, 2, 3, 4))
        fila = []
        for fi in fis:
            c, s = math.cos(fi), math.sin(fi)
            e = 2.3
            a = rx * math.copysign(abs(c) ** (2 / e), c)
            b = (zf if s >= 0 else zb) * math.copysign(abs(s) ** (2 / e), s)
            fila.append((a, y, zc + b))
        filas.append(fila)
    rej = np.array(filas)

    def pesos(p, f, c):
        y = p[1]
        w = M.suave((15.8 - y) / 4.2)
        x = abs(p[0])
        w *= 0.45 + 0.55 * M.suave(x / 1.6)
        return ("cadera", "muslo_" + lado, 1 - 0.74 * w)
    M.lamina(pz, rej, pesos)
    return pz


def pieza_manga(lado):
    """La manga del sayo hasta el codo (holgada)."""
    s = -1 if lado == "d" else 1
    pz = M.Pieza("manga_" + lado, 6.2 * D, 5.8 * D, pintor=pintar_sayo, parte="cuerpo", manga=True)
    tabla = [(25.35, 0.9, 0.94), (24.4, 0.96, 0.98), (23.0, 0.9, 0.93), (21.5, 0.86, 0.9), (20.3, 0.84, 0.88),
             (19.85, 0.86, 0.9)]
    secs = []
    for y in np.linspace(25.35, 19.85, 12):
        rx = _interp(tabla, y, 1)
        rz = _interp(tabla, y, 2)
        cz = float(np.interp(y, [19.85, 25.35], [-0.35, -0.3]))
        secs.append(_seccion_y(y, rx, rx, rz, rz, 2.0, cx=s * H._brazo_x(y), cz=cz))
    M.tubo(pz, secs, 14, H.pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


PUNO_Y = 15.75          # donde acaba la manga (el puno deshilachado); por debajo, la muneca


def pieza_antebrazo(lado):
    """El antebrazo: la manga del sayo hasta el puno (mas ancha en el codo) y, por debajo, la muneca (piel)."""
    s = -1 if lado == "d" else 1
    pz = M.Pieza("antebrazo_" + lado, 5.0 * D, 6.0 * D, pintor=pintar_antebrazo, parte="cuerpo")
    tabla = [(20.75, 0.8), (19.9, 0.82), (19.35, 0.8), (18.6, 0.78), (17.4, 0.72), (16.4, 0.68), (15.95, 0.7),
             (15.8, 0.72), (15.7, 0.55), (15.3, 0.5), (14.98, 0.48), (14.9, 0.42)]
    secs = []
    for y in [20.75, 20.3, 19.9, 19.6, 19.35, 19.0, 18.6, 18.0, 17.4, 16.8, 16.4, 15.95, 15.8, 15.7, 15.5, 15.3, 14.98, 14.9]:
        r = _interp(tabla, y, 1)
        cx, cz = H._antebrazo(y)
        secs.append(_seccion_y(y, r, r, r * 1.04, r * 1.04, 2.0, cx=s * cx, cz=cz))
    M.tubo(pz, secs, 12, H.pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_mano(lado):
    """El puno (como el del soldado: cerrado sobre lo que lleva), de piel."""
    s = -1 if lado == "d" else 1
    cx, cz = s * H.MUNECA[0], H.MUNECA[2]
    pz = M.Pieza("mano_" + lado, 4.2 * D, 2.4 * D, pintor=pintar_mano, parte="cuerpo")
    tabla = [(14.98, 0.42, 0.5, 0.0), (14.6, 0.45, 0.58, 0.0), (14.1, 0.5, 0.65, -0.02), (13.6, 0.55, 0.68, -0.06),
             (13.15, 0.52, 0.66, -0.05), (12.9, 0.42, 0.58, -0.02), (12.76, 0.22, 0.4, 0.0)]
    secs = []
    for y in [14.98, 14.6, 14.1, 13.6, 13.15, 12.9, 12.76]:
        rx = _interp(tabla, y, 1)
        rz = _interp(tabla, y, 2)
        dx = _interp(tabla, y, 3) * (-s)
        secs.append(_seccion_y(y, rx, rx, rz, rz, 2.6, cx=cx + dx, cz=cz))
    M.tubo(pz, secs, 12, lambda p, k: ("mano_" + lado, "mano_" + lado, 1.0) if p[1] < 14.7
           else ("mano_" + lado, "antebrazo_" + lado, 0.7), th0=0.0, tapa_fin=True)
    pu = M.Pieza("pulgar_" + lado, 1.6 * D, 1.2 * D, pintor=pintar_mano, parte="cuerpo")
    a = np.array([s * H.MUNECA[0] - s * 0.42, 14.25, 0.2 + H.MUNECA[2] + 0.2])
    b = np.array([s * H.MUNECA[0] - s * 0.5, 13.62, 0.62 + H.MUNECA[2] + 0.2])
    secs = []
    for f in np.linspace(0, 1, 6):
        c = a + (b - a) * f
        t = (b - a) / np.linalg.norm(b - a)
        e1, e2 = M.marco(t, (s, 0, 0))
        r = 0.23 - 0.06 * f
        secs.append((c, e1, e2, M.superelipse(r, r, r, r)))
    M.tubo(pu, secs, 8, lambda p, k: ("mano_" + lado, "mano_" + lado, 1.0), tapa_fin=True)
    return [pz, pu]


def pieza_pierna(lado):
    """La pierna: los calzones de lana hasta debajo de la rodilla (atados con un cordon) y las espinillas vendadas con trapos
    hasta el tobillo (los zapatos, aparte)."""
    s = -1 if lado == "d" else 1
    pz = M.Pieza("pierna_" + lado, 8.0 * D, 13.6 * D, pintor=pintar_pierna, parte="cuerpo")
    tabla = [(16.3, 1.46, 1.56, 0.15), (15.0, 1.44, 1.54, 0.15), (13.0, 1.32, 1.42, 0.17), (11.0, 1.15, 1.22, 0.18),
             (9.5, 0.98, 1.05, 0.2), (8.6, 0.92, 0.98, 0.22), (7.9, 0.95, 1.02, 0.14), (7.6, 0.86, 0.95, 0.12),
             (6.4, 0.86, 0.98, 0.1), (5.0, 0.8, 0.9, 0.08), (3.8, 0.74, 0.82, 0.02), (2.9, 0.72, 0.8, -0.02)]
    secs = []
    for y in list(np.linspace(16.3, 8.2, 11)) + [7.95, 7.78, 7.6, 7.2, 6.4, 5.6, 5.0, 4.3, 3.8, 3.3, 2.9]:
        rx, rz, cz = _interp(tabla, y, 1), _interp(tabla, y, 2), _interp(tabla, y, 3)
        cx = s * float(np.interp(y, [8.3, 15.8], [1.8, 1.75]))
        zb = rz * (1.08 if y < 8.0 else 1.0)
        secs.append(_seccion_y(y, rx, rx, rz, zb, 2.0, cx=cx, cz=cz))
    M.tubo(pz, secs, 14, H.pesos_pierna(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_zapato(lado):
    """El zapato de cuero gastado (por encima del tobillo) y el pie."""
    s = -1 if lado == "d" else 1
    cx = s * 1.8
    pz = M.Pieza("zapato_" + lado, 6.6 * D, 3.0 * D, pintor=pintar_zapato, parte="cuerpo")
    tabla = [(3.45, 0.83, 0.9), (3.3, 0.88, 0.96), (3.0, 0.86, 0.94), (2.5, 0.8, 0.88), (2.1, 0.78, 0.86), (1.45, 0.75, 0.86)]
    secs = []
    for y in [3.45, 3.3, 3.0, 2.75, 2.5, 2.1, 1.75, 1.45]:
        rx, rz = _interp(tabla, y, 1), _interp(tabla, y, 2)
        cz = float(np.interp(y, [1.45, 3.45], [-0.25, -0.05]))
        secs.append(_seccion_y(y, rx, rx, rz, rz * 1.04, 2.0, cx=cx, cz=cz))
    M.tubo(pz, secs, 14, H.pesos_pierna(lado), th0=0.0 if lado == "d" else math.pi)
    pie = M.Pieza("pie_" + lado, 6.2 * D, 4.8 * D, pintor=pintar_zapato, parte="cuerpo", pie=True)
    tabla_pie = [(-1.42, 0.38, 1.0), (-1.25, 0.58, 1.42), (-0.9, 0.68, 1.7), (-0.3, 0.72, 1.72), (0.3, 0.74, 1.45),
                 (1.1, 0.78, 1.08), (1.9, 0.8, 0.86), (2.5, 0.74, 0.72), (2.95, 0.56, 0.56), (3.15, 0.3, 0.36)]
    secs = []
    for z in [-1.42, -1.25, -0.9, -0.45, 0.1, 0.7, 1.3, 1.9, 2.35, 2.7, 2.95, 3.15]:
        hw, top = _interp(tabla_pie, z, 1), _interp(tabla_pie, z, 2)
        c = (cx + s * 0.04 * max(0.0, z), top / 2, z - 0.25)
        secs.append((c, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), M.superelipse(hw, hw, top / 2, top / 2, 3.2)))

    def pesos_pie(p, k):
        if p[1] > 1.25 and p[2] < 0.2:
            return ("pie_" + lado, "pierna_" + lado, 0.55)
        return ("pie_" + lado, "pie_" + lado, 1.0)
    M.tubo(pie, secs, 12, pesos_pie, th0=-math.pi / 2, tapa_ini=True, tapa_fin=True)
    return [pz, pie]


def pieza_capucha():
    """La capucha de lana con su esclavina sobre los hombros (la forma de la cofia del soldado; el hueco de la cara, mas grande,
    y el borde de abajo roto, en la textura)."""
    pz = M.Pieza("capucha", 22.0 * D, 8.0 * D, pintor=pintar_capucha, parte="cuerpo")
    secs = []
    ys = [31.12, 30.95, 30.7, 30.4, 30.0, 29.55, 29.05, 28.5, 28.0, 27.6, 27.25, 26.95, 26.72, 26.48, 26.2, 25.92, 25.6,
          25.25, 24.85, 24.42, 24.02, 23.5]
    for y in ys:
        rx, zf, zb, zc, e = (_interp(H.COFIA, y, k) for k in (1, 2, 3, 4, 5))
        # (la lana, algo mas holgada que la malla; la punta de la capucha cae un poco por detras)
        zb2 = zb + 0.12 * suave((y - 29.2) / 1.6)
        secs.append(_seccion_y(y, rx + 0.04, rx + 0.04, zf + 0.04, zb2 + 0.04, e, cz=zc))
    M.tubo(pz, secs, 26, H.pesos_cabeza, th0=-math.pi / 2)
    return pz


def pieza_cara():
    pz = M.Pieza("cara", 3.0 * D * 2, 3.6 * D * 2, pintor=pintar_cara, parte="cuerpo")
    nf, nc = 24, 18
    ys = np.linspace(30.15, 26.6, nf)
    xs = np.linspace(-1.5, 1.5, nc)
    rej = H.dentro_cofia(np.array([[(x, y, float(cara_z(x, y))) for x in xs] for y in ys]), mas=0.04)
    M.lamina(pz, rej, lambda p, f, c: ("cabeza", "cabeza", 1.0))
    return pz


def pieza_ojos():
    """Los ojos (la locura: brillan amarillos, a plena luz) y su halo (se suma)."""
    ojos = M.Pieza("ojos", 2.0 * D, 1.0 * D, pintor=pintar_ojos, parte="ojos", modo="brilla")
    halo = M.Pieza("halo", 2.0 * D, 1.0 * D, pintor=pintar_halo, parte="halo", modo="suma")
    for pz, an, al, dz in ((ojos, 0.16, 0.11, 0.0), (halo, 0.48, 0.34, 0.26)):
        for k, lado in enumerate((-1, 1)):
            c = ojo(lado) + np.array([0.0, 0.0, dz])
            pts = [c + np.array([dx, dy, 0.0]) for (dx, dy) in ((-an, -al), (an, -al), (an, al), (-an, al))]
            u0 = 0.0 if k == 0 else 0.5
            ids = [pz.punto(pts[i], ((u0 + (0.0, 0.5, 0.5, 0.0)[i]) * pz.w, (1.0, 1.0, 0.0, 0.0)[i] * pz.h),
                            ("cabeza", "cabeza", 1.0)) for i in range(4)]
            pz.cara(*ids)
    return [ojos, halo]


# el sombrero de fieltro de ala ancha (por encima de la capucha): (radio, y), de lo alto de la copa al canto del ala y por
# debajo del ala hasta la copa
SOMBRERO = [(0.05, 32.42), (0.7, 32.5), (1.3, 32.6), (1.72, 32.52), (1.96, 32.2), (2.05, 31.6), (2.12, 30.8),
            (2.18, 30.0), (2.22, 29.55), (2.36, 29.42), (2.95, 29.3), (3.55, 29.12), (4.05, 28.86), (4.3, 28.66),
            (4.24, 28.58), (3.62, 28.9), (2.8, 29.14), (2.26, 29.32)]


def pieza_sombrero():
    pz = M.Pieza("sombrero", 24.0 * D, 7.6 * D, pintor=pintar_sombrero, parte="sombrero", grupo="sombrero")
    secs = []
    zc = 0.18
    for k, (r, y) in enumerate(SOMBRERO):
        # el ala cae un poco mas por delante y por detras (el fieltro blando)
        def forma(th, r=r):
            c, s = math.cos(th), math.sin(th)
            return r * c, r * 1.1 * s

        def desp(th, p, r=r):
            caida = 0.22 * max(0.0, r - 2.4) / 1.6 * abs(math.sin(th)) ** 1.5
            return np.array([p[0], p[1] - caida, p[2]])
        secs.append(((0.0, y, zc), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), forma, desp))
    M.tubo(pz, secs, 28, lambda p, k: ("cabeza", "cabeza", 1.0), th0=-math.pi / 2)
    return pz


def _ancho_peto(y):
    return 1.95 + 0.4 * (24.2 - y) / 5.3


def pieza_mandil():
    """El mandil de cuero del carnicero: el peto sobre el pecho (sigue al tronco) y la falda hasta la rodilla (cuelga de los
    huesos de los faldones del soldado: la mueve el juego como una tela), por las dos caras."""
    out = []
    pz = M.Pieza("mandil_peto", 5.4 * D, 5.6 * D, pintor=pintar_mandil, parte="mandil", grupo="mandil", peto=True)
    rej = []
    for y in np.linspace(24.2, 18.9, 12):
        a = _ancho_peto(y)
        xs = np.linspace(-a, a, 11)
        rej.append([(x, y, H.frente_tronco(x, y, 1) + 0.16) for x in xs])
    M.lamina(pz, np.array(rej), lambda p, f, c: H.pesos_tronco(p))
    out.append(pz)
    nf, nc = 14, 11
    ys = np.linspace(18.9, 9.4, nf)
    for cara, sentido in (("fuera", 1), ("dentro", -1)):
        pz = M.Pieza("mandil_" + cara, 6.4 * D, 9.6 * D, pintor=pintar_mandil, parte="mandil", grupo="mandil",
                     forro=sentido < 0)
        rej = []
        for y in ys:
            ancho = 2.45 + 0.45 * (18.9 - y) / 9.5
            xs = np.linspace(-ancho, ancho, nc) * sentido
            if y > 16.4:
                zb = max(H.frente_tronco(0.0, y, 1), _interp(FALDA, 16.5, 2) - 0.04)
            else:
                zb = _interp(FALDA, max(y, FALDA_ABAJO), 2) - 0.04
            z = zb + 0.2 - 0.03 * (1 if sentido < 0 else 0)
            fila = []
            for x in xs:
                zz = z - 0.22 * (abs(x) / ancho) ** 2
                fila.append((x, y, zz))
            rej.append(fila)
        M.lamina(pz, np.array(rej), H.pesos_faldon("faldon_d"))
        out.append(pz)
    return out


def pieza_cuerda():
    """La cuerda de esparto por cinturon (dos vueltas) y la bolsa de cuero colgada a la derecha."""
    pz = M.Pieza("cuerda", 18.5 * D, 1.0 * D, pintor=pintar_cuerda, parte="cuerpo")
    secs = []
    for y, g in ((18.98, 0.12), (18.92, 0.2), (18.52, 0.2), (18.46, 0.12)):
        rx, zf, zb, e, zc = H.tronco(y)
        secs.append(_seccion_y(y, rx - 0.08 + g, rx - 0.08 + g, zf - 0.04 + g, zb - 0.02 + g, e, cz=zc))
    M.tubo(pz, secs, 32, H.pesos_tronco, th0=0.0)
    bol = M.Pieza("bolsa", 4.4 * D, 1.6 * D, pintor=pintar_bolsa, parte="cuerpo")
    secs = []
    bx, bz = -2.5, 0.8
    for y, a, b in ((18.55, 0.4, 0.2), (18.3, 0.48, 0.27), (17.7, 0.53, 0.32), (17.2, 0.5, 0.29), (17.05, 0.34, 0.17)):
        secs.append(((bx, y, bz), (0.74, 0, 0.67), (-0.67, 0, 0.74), M.superelipse(a, a, b, b, 2.6)))
    M.tubo(bol, secs, 12, lambda p, k: ("cadera", "cadera", 1.0), tapa_fin=True)
    return [pz, bol]


def piezas(con=GRUPOS):
    ps = [pieza_sayo(), pieza_falda("d"), pieza_falda("i")]
    for lado in ("d", "i"):
        ps += [pieza_manga(lado), pieza_antebrazo(lado), pieza_pierna(lado)]
        ps += pieza_mano(lado)
        ps += pieza_zapato(lado)
    ps += [pieza_capucha(), H.pieza_forro(0.04), pieza_cara()]
    ps += pieza_ojos()
    ps += pieza_cuerda()
    if "sombrero" in con:
        ps.append(pieza_sombrero())
    if "mandil" in con:
        ps += pieza_mandil()
    return ps


# ------------------------------------------------------------------ los pintores

def _remiendos(pos, nor, sem, prob=0.07, tam=(0.5, 0.85)):
    """Los remiendos de la ropa: rectangulos (en el plano de lo que mira cada texel: de frente x-y, de lado z-y) con su tono,
    su borde y las puntadas. Devuelve (mascara, tono, borde, puntadas)."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    lado = np.abs(nor[..., 0]) > np.abs(nor[..., 2])
    u = np.where(lado, z, x)
    cara = np.where(lado, np.sign(x) * 2, np.sign(z))
    paso = 2.3
    iu, iy = np.floor(u / paso), np.floor(y / paso)
    h1 = T._hash3(iu, iy, cara, sem)
    h2 = T._hash3(iu, iy, cara, sem + 1)
    h3 = T._hash3(iu, iy, cara, sem + 2)
    cu = (iu + 0.3 + 0.4 * h2) * paso
    cy = (iy + 0.3 + 0.4 * h3) * paso
    hu = tam[0] + (tam[1] - tam[0]) * h2
    hy = tam[0] + (tam[1] - tam[0]) * h3
    du, dy = np.abs(u - cu) / hu, np.abs(y - cy) / hy
    d = np.maximum(du, dy)
    mask = (h1 < prob) & (d < 1.0)
    borde = mask & (d > 0.86)
    pun = borde & (np.abs(((np.where(du > dy, y, u) - 0.0) / 0.16) % 1.0 - 0.5) < 0.22)
    return mask, h1 / max(prob, 1e-6), borde, pun


def _quemaduras(pos, sem, cuanto, cerca_y=None):
    """Lo chamuscado: manchas negras con su orla parda (mas cerca de `cerca_y`). Devuelve (negro, orla) de 0 a 1."""
    q = T.ruido3(pos, 1.1, sem, 3)
    if cerca_y is not None:
        q = q + 0.12 * np.clip((cerca_y - pos[..., 1]) / 4.0, -1, 1)
    negro = np.clip((q - (0.78 - 0.1 * cuanto)) * 7, 0, 1)
    orla = np.clip((q - (0.7 - 0.1 * cuanto)) * 7, 0, 1) * (1 - negro)
    return negro, orla


def pintar_sayo(pz, pos, nor, den):
    """El sayo de lana: la trama, gastado (mas claro en los roces), remendado, con las costuras de los lados, chamuscado (cerca
    del bajo y de los punos), con manchas de sangre y de barro, algun agujero y el bajo roto."""
    h, w = pos.shape[:2]
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    img = T.tela(pz, pos, nor, den, sem=301, base=PAL["sayo"], trama=0.1, sucio=1.0)
    rgb = img[..., :3]
    # los roces (mas claro: codos, hombros, el pecho)
    roce = np.clip((T.ruido3(pos, 1.4, 303, 3) - 0.6) * 3, 0, 1)
    rgb[:] = rgb * (1 + 0.25 * roce[..., None])
    # los remiendos
    rm, tono, borde, pun = _remiendos(pos, nor, 305)
    otra = np.where(tono[..., None] > 0.5, T.col("#5e5040"), T.col("#3a3530"))
    rgb[rm] = (rgb[rm] * 0.55 + otra[rm] * 0.45) * (0.85 + 0.3 * T.ruido3(pos[rm], 0.4, 307, 2))[..., None]
    rgb[borde] *= 0.78
    rgb[pun] = rgb[pun] * 0.5 + T.col("#6a5c44") * 0.3
    # las costuras de los lados y la de la espalda
    cost = (np.abs(np.abs(x) - 3.0) < 0.05) & (np.abs(z) < 0.6)
    cost |= (np.abs(x) < 0.04) & (z < -1.0)
    rgb[cost] *= 0.62
    # los alamares de delante (el sayo cerrado con presillas de cuerda y botones de madera)
    if not pz.op.get("falda") and not pz.op.get("manga"):
        cierre = (np.abs(x) < 0.05) & (z > 1.0) & (y > 18.8)
        rgb[cierre] *= 0.55
        bot = (np.abs(x) < 0.16) & (np.abs(((y - 19.4) / 1.15) % 1.0 - 0.5) < 0.09) & (z > 1.0) & (y > 19.2) & (y < 23.6)
        rgb[bot] = T.col("#5a4128") * (0.9 + 0.2 * T.ruido3(pos[bot], 0.2, 309, 2))[..., None]
    # chamuscado
    negro, orla = _quemaduras(pos, 311, 1.0, cerca_y=12.0 if pz.op.get("falda") else 17.0)
    rgb[:] = rgb * (1 - orla[..., None] * 0.55) + T.col("#5a3a20") * orla[..., None] * 0.55
    rgb[:] = rgb * (1 - negro[..., None]) + T.col("#120d0a") * negro[..., None]
    # sangre seca
    san = np.clip((T.ruido3(pos, 0.8, 313, 4) - 0.69) * 4, 0, 1)
    rgb[:] = rgb * (1 - 0.6 * san[..., None]) + T.col("#3a0f0c") * 0.6 * san[..., None]
    img[..., :3] = rgb
    # los agujeros (lo quemado del todo) y el bajo roto
    a = np.where((negro > 0.9) & (T.ruido3(pos, 0.3, 315, 2) > 0.62), 0.0, 255.0)
    if pz.op.get("falda"):
        b, corte = T.borde_roto(h, w, 317 if pz.op.get("lado") == "d" else 319, hondo=12.0)
        a = np.minimum(a, b)
    img[..., 3] = a
    return img


def pintar_antebrazo(pz, pos, nor, den):
    """La manga hasta el puno deshilachado y, por debajo, la muneca."""
    y = pos[..., 1]
    tela = pintar_sayo(pz, pos, nor, den)
    piel = pintar_mano(pz, pos, nor, den)
    corte = PUNO_Y + 0.12 * (T.ruido3(pos, 0.35, 321, 2) - 0.5)
    es_piel = y < corte
    out = tela.copy()
    out[es_piel] = piel[es_piel]
    out[..., 3] = 255
    # los hilos sueltos del puno
    hilo = (y >= corte) & (y < corte + 0.16) & (T.azar(*y.shape, 323) > 0.55)
    out[hilo, :3] = out[hilo, :3] * 0.6 + T.col("#8a7a5e") * 0.4
    return out


def pintar_mano(pz, pos, nor, den):
    """La piel viva pero palida y consumida: sucia, con costras en los nudillos, las lineas de los dedos y las unas negras."""
    img = T.piel(pz, pos, nor, den, sem=331, base="#7a6656", claro=-0.02)
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    rgb = img[..., :3]
    # un tinte enfermizo (amarillento) y la mugre
    rgb[:] = rgb * np.array([1.0, 0.97, 0.86])
    mug = np.clip((T.ruido3(pos, 0.6, 333, 3) - 0.5) * 2.2, 0, 1)
    rgb[:] = rgb * (1 - 0.45 * mug[..., None]) + T.col("#3a2c22") * 0.45 * mug[..., None]
    if y.min() < 15.0:
        zc = H.MUNECA[2]
        abajo = y < 13.95
        dedos = abajo & (np.abs(((z - zc) / 0.33 + 0.5) % 1.0 - 0.5) < 0.09) & (np.abs(z - zc) < 0.6)
        rgb[dedos] *= 0.55
        nud = (np.abs(y - 13.62) < 0.08) & abajo
        cos = nud & (T.ruido3(pos, 0.12, 335, 2) > 0.55)
        rgb[cos] = T.col("#5a2018")
        una = y < 12.98
        rgb[una] = rgb[una] * 0.45 + T.col("#20160f") * 0.55
    img[..., :3] = rgb
    return img


def pintar_pierna(pz, pos, nor, den):
    """Los calzones de lana (el punto, las rodillas gastadas y remendadas), el cordon de debajo de la rodilla y los trapos con
    que se venda las espinillas (en espiral, sucios, con sangre)."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w]
    punto = ((Yg % 3 == 0) * 0.6 + (((Xg + (Yg // 3)) % 2) == 0) * 0.4)
    tono = 0.82 + 0.08 * punto + 0.22 * (T.ruido3(pos, 1.6, 341, 3) - 0.5)
    rgb = T.col(PAL["calzon"]) * tono[..., None]
    rod = np.exp(-((y - 8.9) / 0.9) ** 2) * (z > 0.3)
    rgb = rgb * (1 + 0.3 * rod[..., None])
    rm, tn, borde, pun = _remiendos(pos, nor, 343, prob=0.14, tam=(0.4, 0.7))
    rgb[rm] = rgb[rm] * 0.55 + T.col("#544636") * 0.45
    rgb[borde] *= 0.78
    rgb[pun] = rgb[pun] * 0.5 + T.col("#6a5c44") * 0.3
    # el cordon
    cor = (y > 7.62) & (y < 7.9)
    rgb[cor] = T.col("#2e241a") * (0.8 + 0.4 * T.ruido3(pos[cor], 0.15, 345, 2))[..., None]
    # los trapos: vendas en espiral de abajo arriba
    ang = np.arctan2(z - 0.1, np.abs(x) - 1.8) / (2 * math.pi)
    t = (y / 0.62 + ang * 1.0) % 1.0
    venda = y < 7.62
    filo = np.abs(t - 0.06) < 0.06
    lino = T.col("#6e6450") * (0.78 + 0.3 * T.ruido3(pos, 0.5, 347, 3))[..., None]
    sombra_venda = 0.82 + 0.25 * np.sin(t * math.pi)
    v_rgb = lino * sombra_venda[..., None]
    v_rgb[filo] *= 0.55
    sucio = np.clip((7.5 - y) / 4.0, 0, 1) * (0.5 + 0.5 * T.ruido3(pos, 0.9, 349, 3))
    v_rgb = v_rgb * (1 - 0.6 * sucio[..., None]) + T.col("#3a2e22") * 0.6 * sucio[..., None]
    san = np.clip((T.ruido3(pos, 0.6, 351, 3) - 0.68) * 4, 0, 1)
    v_rgb = v_rgb * (1 - 0.7 * san[..., None]) + T.col("#4a120d") * 0.7 * san[..., None]
    rgb[venda] = v_rgb[venda]
    # barro arriba de las vendas, en los calzones
    barro = np.clip((10.0 - y) / 3.0, 0, 1) * (y >= 7.62) * T.ruido3(pos, 0.9, 353, 3)
    rgb = rgb * (1 - 0.4 * barro[..., None]) + T.col("#3a2e22") * 0.4 * barro[..., None]
    return T.rgba(rgb * T.luz_arriba(nor, 0.08)[..., None])


def pintar_zapato(pz, pos, nor, den):
    """El cuero gastado de los zapatos: rozado, agrietado, con un agujero en la punta, la suela y barro."""
    img = T.cuero(pz, pos, nor, den, sem=361, base="#3b2a1c", gastado=0.9)
    y, z = pos[..., 1], pos[..., 2]
    if pz.op.get("pie"):
        suela = y < 0.24
        img[suela, :3] = T.col("#15100c") * (0.8 + 0.4 * T.ruido3(pos[suela], 0.3, 363, 2))[..., None]
        agu = (z > 2.4) & (np.abs(y - 0.55) < 0.18) & (T.ruido3(pos, 0.25, 365, 2) > 0.62)
        img[agu, :3] = T.col("#1a120c")
    else:
        boca = y > 3.25
        img[boca, :3] *= 0.62
    barro = np.clip((2.0 - y) / 2.0, 0, 1) * T.ruido3(pos, 0.7, 367, 3)
    img[..., :3] = img[..., :3] * (1 - 0.55 * barro[..., None]) + T.col("#3b3024") * 0.55 * barro[..., None]
    return img


def pintar_capucha(pz, pos, nor, den):
    """La capucha de lana: el hueco de la cara (con el borde vuelto mas claro), sucia y chamuscada, y el borde de abajo de la
    esclavina roto."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    img = T.tela(pz, pos, nor, den, sem=371, base=PAL["capucha"], trama=0.1, sucio=0.0)
    rgb = img[..., :3]
    re = np.sqrt((x / HUECO_X) ** 2 + ((y - HUECO_C[1]) / HUECO_Y) ** 2)
    delante = nor[..., 2] > 0.25
    hueco = (re < 1.0) & delante
    # el borde vuelto: una banda mas clara con su sombra
    vuelta = (re >= 1.0) & (re < 1.16) & delante
    rgb[vuelta] = rgb[vuelta] * 1.28
    rgb[(re >= 1.16) & (re < 1.21) & delante] *= 0.62
    roce = np.clip((T.ruido3(pos, 1.2, 373, 3) - 0.58) * 3, 0, 1)
    rgb[:] = rgb * (1 + 0.22 * roce[..., None])
    rm, tn, borde, pun = _remiendos(pos, nor, 375, prob=0.06)
    rgb[rm] = rgb[rm] * 0.55 + T.col("#4a4034") * 0.45
    rgb[borde] *= 0.78
    rgb[pun] = rgb[pun] * 0.5 + T.col("#6a5c44") * 0.3
    negro, orla = _quemaduras(pos, 377, 0.6, cerca_y=24.5)
    rgb[:] = rgb * (1 - orla[..., None] * 0.5) + T.col("#5a3a20") * orla[..., None] * 0.5
    rgb[:] = rgb * (1 - negro[..., None]) + T.col("#120d0a") * negro[..., None]
    mug = np.clip((T.ruido3(pos, 1.5, 379, 3) - 0.55) * 2, 0, 1)
    rgb[:] = rgb * (1 - 0.35 * mug[..., None]) + T.col("#2e251c") * 0.35 * mug[..., None]
    img[..., :3] = rgb
    a = np.where(hueco, 0.0, 255.0)
    # el borde de abajo de la esclavina: roto, con jirones
    corte = 23.62 + 0.42 * T.ruido3(pos * np.array([1, 0, 1]), 0.55, 381, 3) + 0.15 * (T.ruido3(pos, 0.18, 383, 2) - 0.5)
    a[y < corte] = 0.0
    img[..., 3] = a
    return img


def pintar_cara(pz, pos, nor, den):
    """La cara: la piel palida y amarillenta (lo hundido mas oscuro: sale de la forma), las ojeras, los ojos inyectados en sangre
    alrededor de lo que brilla, las venas negras de la locura, las cejas, la barba de dias, la boca abierta (oscura, los dientes
    de arriba y algunos de abajo, amarillos y con huecos), la sangre que le cae de la boca, una quemadura en la mejilla
    izquierda y hollin."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    ax = np.abs(x)
    rel = np.clip(z - H.cara_base(x, y), -0.6, 0.4)
    n = T.ruido3(pos, 0.35, 391, 4)
    t = 0.5 + 1.35 * rel + 0.2 * (n - 0.5)
    rgb = T.rampa(np.clip(t, 0, 1), ["#120b08", "#2e2119", "#54412f", "#76604c", "#937a64", "#ab917a"])
    rgb = rgb * np.array([1.0, 0.97, 0.88])
    # las ojeras
    d = np.sqrt(((ax - OJO_X) / 0.3) ** 2 + ((y - OJO_Y) / 0.2) ** 2)
    anillo = np.clip(1.4 - d, 0, 1) * (d > 0.75)
    rgb *= (1 - 0.5 * anillo)[..., None]
    # el ojo (lo blanco, amarillento e inyectado en sangre; lo de dentro brilla aparte)
    blanco = d < 0.78
    rgb[blanco] = T.col("#b5a47c") * (0.78 + 0.3 * n[blanco])[..., None]
    vena = blanco & (np.abs(T.ruido3(pos, 0.09, 393, 2) - 0.5) < 0.05)
    rgb[vena] = T.col("#8a2418")
    parpado = (np.abs(d - 0.8) < 0.07)
    rgb[parpado] *= 0.4
    # las venas negras de la locura, alrededor de los ojos
    vv = (np.abs(T.ruido3(pos * np.array([1.0, 2.2, 1.0]), 0.3, 395, 2) - 0.5) < 0.022) & (d > 0.85) & (d < 2.1)
    rgb[vv] = rgb[vv] * 0.4 + T.col("#2a1a2a") * 0.6
    # las cejas
    cej = (np.abs(y - _ceja_y(ax)) < 0.065) & (ax > 0.14) & (ax < 1.02)
    rgb[cej] = T.col("#2a1c14") * (0.7 + 0.5 * T.azar(*y.shape, 397)[cej])[..., None]
    # la boca abierta
    m = np.sqrt((x / BOCA_X) ** 2 + ((y - BOCA_Y) / BOCA_H) ** 2)
    boca = m < 0.94
    rgb[boca] = T.col("#1c0806") * (0.7 + 0.4 * n[boca])[..., None]
    sep = ((x + 0.36) / 0.105) % 1.0
    arriba = boca & (y > BOCA_Y + 0.07) & (y < BOCA_Y + 0.17) & (sep > 0.2) & (T._hash3(np.floor((x + 0.36) / 0.105),
                                                                                         x * 0, x * 0, 399) > 0.18)
    rgb[arriba] = T.col("#b0a070") * (0.7 + 0.35 * n[arriba])[..., None]
    abajo = boca & (y < BOCA_Y - 0.1) & (y > BOCA_Y - 0.17) & (sep > 0.25) & (ax < 0.25)
    rgb[abajo] = T.col("#9a8a60") * (0.7 + 0.3 * n[abajo])[..., None]
    labio = (m >= 0.94) & (m < 1.12)
    rgb[labio] = rgb[labio] * 0.55 + T.col("#5a2a24") * 0.45
    # la barba de dias
    zona = np.clip((27.75 - y) / 0.5, 0, 1) * np.clip((ax - 0.15) / 0.3 + (27.3 - y) * 2, 0, 1)
    barba = ~boca & ~labio & (T.azar(*y.shape, 401) < 0.35 * zona)
    rgb[barba] *= 0.72
    # la sangre que le cae de la boca
    gota = (y < BOCA_Y - 0.12) & (np.abs(x - 0.12 - 0.04 * np.sin((y - 27.0) * 9)) < 0.05 + 0.03 * (BOCA_Y - y)) & ~boca
    rgb[gota] = T.col("#4a0c08") * (0.8 + 0.3 * n[gota])[..., None]
    san = np.clip((T.ruido3(pos, 0.35, 403, 3) - 0.66) * 4, 0, 1) * (y < 28.2)
    rgb = rgb * (1 - 0.6 * san[..., None]) + T.col("#3a0a08") * 0.6 * san[..., None]
    # la quemadura en la mejilla izquierda (x > 0: su izquierda)
    qm = np.clip(1.2 - np.sqrt(((x - 0.95) / 0.5) ** 2 + ((y - 28.1) / 0.75) ** 2), 0, 1)
    qr = T.ruido3(pos, 0.15, 405, 3)
    quem = qm * (0.6 + 0.6 * qr) > 0.55
    rgb[quem] = T.rampa(qr[quem], ["#4a2018", "#7a3a2c", "#a0584a", "#b87a68"])
    # el hollin
    hol = np.clip((T.ruido3(pos, 0.8, 407, 3) - 0.6) * 2.5, 0, 1)
    rgb = rgb * (1 - 0.4 * hol[..., None]) + T.col("#17110d") * 0.4 * hol[..., None]
    return T.rgba(rgb)


def pintar_ojos(pz, pos, nor, den):
    """Lo de dentro de los ojos: la llama amarilla de la locura (a plena luz), con la pupila pequena."""
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    img = np.zeros((h, w, 4))
    for k in (0, 1):
        cx = w * (0.25 + 0.5 * k)
        dx = (X - cx) / (w * 0.25)
        dy = (Y - h / 2) / (h / 2)
        d = np.sqrt(dx ** 2 + dy ** 2)
        m = d < 1.0
        c = T.rampa(1 - d, ["#6a3c04", "#d08a10", "#ffd23a", "#fff6c0"])
        pupila = d < 0.2
        c[pupila] = T.col("#2a1404")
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
        img[lado, 0] += 190 * g[lado]
        img[lado, 1] += 140 * g[lado]
        img[lado, 2] += 20 * g[lado]
    img[..., 3] = 255
    return img


def pintar_sombrero(pz, pos, nor, den):
    """El fieltro del sombrero: blando y polvoriento, con abolladuras, la cinta de cuero de la copa y el canto del ala roido."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    img = T.tela(pz, pos, nor, den, sem=411, base=PAL["sombrero"], trama=0.03, sucio=0.0)
    rgb = img[..., :3]
    ab = T.ruido3(pos, 0.8, 413, 3)
    rgb[:] = rgb * (0.86 + 0.3 * ab)[..., None]
    polvo = np.clip(nor[..., 1], 0, 1) ** 2 * (0.5 + 0.5 * T.ruido3(pos, 1.0, 415, 3))
    rgb[:] = rgb * (1 - 0.35 * polvo[..., None]) + T.col("#6a5e4e") * 0.35 * polvo[..., None]
    r = np.hypot(x, (z - 0.18) / 1.1)
    cinta = (y > 29.42) & (y < 29.78) & (r < 2.3)
    rgb[cinta] = T.col("#22160e") * (0.85 + 0.3 * T.ruido3(pos[cinta], 0.3, 417, 2))[..., None]
    rgb[cinta & (np.abs(y - 29.6) < 0.03)] *= 0.6
    canto = r > 3.75
    rgb[canto] *= 1.18
    img[..., :3] = rgb
    roido = canto & (T.ruido3(pos, 0.2, 419, 2) > 0.7)
    img[roido, 3] = 0
    return img


def pintar_mandil(pz, pos, nor, den):
    """El mandil de cuero del carnicero: grasiento, con cortes y mucha sangre (vieja, oscura, y fresca encima); los tirantes."""
    x, y = pos[..., 0], pos[..., 1]
    img = T.cuero(pz, pos, nor, den, sem=421, base=PAL["mandil"], gastado=0.7)
    rgb = img[..., :3]
    grasa = np.clip((T.ruido3(pos, 1.2, 423, 3) - 0.5) * 2, 0, 1)
    rgb[:] = rgb * (1 - 0.3 * grasa[..., None])
    vieja = np.clip((T.ruido3(pos, 0.9, 425, 4) - 0.5) * 3, 0, 1)
    rgb[:] = rgb * (1 - 0.65 * vieja[..., None]) + T.col("#2a0c09") * 0.65 * vieja[..., None]
    fresca = np.clip((T.ruido3(pos, 0.5, 427, 4) - 0.68) * 5, 0, 1)
    rgb[:] = rgb * (1 - 0.8 * fresca[..., None]) + T.col("#5a0e0a") * 0.8 * fresca[..., None]
    cortes = np.abs(T.ruido3(pos * np.array([3.0, 1.0, 1.0]), 0.6, 429, 2) - 0.5) < 0.012
    rgb[cortes] *= 0.45
    if pz.op.get("peto"):
        # los tirantes que suben al cuello y el ribete
        tir = (np.abs(np.abs(x) - (_ancho_peto(y) - 0.22)) < 0.12) & (y > 22.6)
        rgb[tir] *= 0.6
    if pz.op.get("forro"):
        rgb[:] = rgb * 0.7
    img[..., :3] = rgb
    if not pz.op.get("peto"):
        h, w = pos.shape[:2]
        a, corte = T.borde_roto(h, w, 431, hondo=5.0, flecos=False)
        if pz.op.get("forro"):
            a = a[:, ::-1]
        img[..., 3] = a
    return img


def pintar_cuerda(pz, pos, nor, den):
    """La cuerda de esparto: las fibras retorcidas en diagonal, deshilachada."""
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    t = ((X + Y * 1.6) / 6.0) % 1.0
    tono = 0.7 + 0.35 * np.sin(t * math.pi) + 0.12 * (T.azar(h, w, 441) - 0.5)
    rgb = T.col("#7a6a48") * tono[..., None]
    sucio = np.clip((T.ruido3(pos, 0.7, 443, 3) - 0.5) * 2, 0, 1)
    rgb = rgb * (1 - 0.45 * sucio[..., None]) + T.col("#3a2e22") * 0.45 * sucio[..., None]
    return T.rgba(rgb * T.luz_arriba(nor, 0.1)[..., None])


def pintar_bolsa(pz, pos, nor, den):
    return T.cuero(pz, pos, nor, den, sem=451, base="#4a3324", gastado=0.8)


# ------------------------------------------------------------------ hacer, guardar y ver

def hacer(con=GRUPOS, paleta="pardo"):
    global PAL
    PAL = PALETAS[paleta]
    ps = piezas(con)
    for p in ps:
        p.normales()
    alto = M.empaquetar(ps, ATLAS)
    tex = M.pintar_atlas(ps, ATLAS, alto)
    PAL = PALETAS["pardo"]
    return ps, tex


def guardar():
    esq = esqueleto()
    ps, tex = hacer()
    nombres = [h.nombre for h in esq.huesos]
    var = {"huesos": [{"n": h.nombre, "padre": esq.i[h.padre] if h.padre else -1, "pivote": [round(float(v), 4) for v in h.pivote]}
                      for h in esq.huesos],
           "partes": M.a_json(ps, nombres, tex.shape[1], tex.shape[0]),
           "manos": {"d": [-H.MUNECA[0], 13.5, H.MUNECA[2]], "i": [H.MUNECA[0], 13.5, H.MUNECA[2]]},
           "agarres": {"d": [-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]],
                       "i": [H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]]}}
    d = {"formato": 2, "textura": [tex.shape[1], tex.shape[0]], "escala": 1 / 16.0, "variantes": {"base": var}}
    ruta = os.path.join(ASSETS, "cuerpos", NOMBRE + ".json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    for paleta in PALETAS:
        _, t = (ps, tex) if paleta == "pardo" else hacer(paleta=paleta)
        sufijo = "" if paleta == "pardo" else "_" + paleta
        Image.fromarray(t, "RGBA").save(os.path.join(ASSETS, "textures", "entity", NOMBRE + sufijo + ".png"), optimize=True)
    n = sum(len(p.P) for p in ps)
    print("aldeano enloquecido: %d piezas, %d puntos, %d caras, textura %dx%d -> %s" % (
        len(ps), n, sum(len(p.caras) for p in ps), tex.shape[1], tex.shape[0], os.path.relpath(ruta, RAIZ)))


CAMARAS = {"frente": ((0.25, 1.35, 2.9), (0, 1.0, 0), 36), "lado": ((-3.0, 1.3, 0.2), (0, 1.0, 0), 36),
           "tres_cuartos": ((-2.0, 1.55, 2.3), (0, 1.05, 0), 36), "espalda": ((0.9, 1.5, -2.8), (0, 1.0, 0), 36),
           "cara": ((0.3, 1.8, 1.25), (0, 1.77, 0.05), 20)}


def vistas(carpeta, pose=None, nombre="aldeano", con=(), noche=False, camaras=None, paleta="pardo"):
    import vista_malla as V
    os.makedirs(carpeta, exist_ok=True)
    esq = esqueleto()
    ps, tex = hacer(GRUPOS, paleta=paleta)
    ps = [p for p in ps if p.grupo is None or p.grupo in con]
    defo = M.deformar(ps, esq, pose or {})
    tris = V.triangulos(defo, tex.shape[1], tex.shape[0], extra=V.suelo())
    for k in (camaras or CAMARAS):
        cam, mira, fov = CAMARAS[k]
        img = V.dibujar(tris, tex, cam, mira, ancho=480, alto=640, fov=fov, noche=noche)
        img.save(os.path.join(carpeta, "%s_%s%s.png" % (nombre, k, "_noche" if noche else "")))
    Image.fromarray(tex, "RGBA").save(os.path.join(carpeta, nombre + "_textura.png"))


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        vistas(carpeta)
        vistas(carpeta, nombre="mandil", con=("mandil",), camaras=("frente", "tres_cuartos"), paleta="gris")
        vistas(carpeta, nombre="sombrero", con=("sombrero",), camaras=("frente", "tres_cuartos", "cara"), paleta="rojo")
        vistas(carpeta, nombre="noche", camaras=("cara",), noche=True)
    else:
        guardar()
