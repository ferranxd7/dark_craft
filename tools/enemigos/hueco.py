"""El soldado hueco (parte 13b1): el primer enemigo, un soldado del castillo de la Ciudad Portuaria que se ha quedado hueco (un
muerto que sigue de guardia). Proporciones de verdad (unos 1,95 bloques: la cabeza, una septima parte; los hombros, los
brazos que cuelgan junto al cuerpo y las manos a medio muslo), la cota de malla hasta medio muslo (abierta delante y detras,
como las de montar: se abre al andar), las mangas de malla hasta el codo y el gambeson acolchado hasta la muneca con un brazal
de cuero, la sobreveste azul de la ciudad con el arbol aureo bordado y la cenefa de oro (gastada, rota y sucia por abajo) con
sus faldones que cuelgan delante y detras (los mueve el juego, como una tela), el cinturon con su hebilla y su bolsa, las calzas
de lana y las botas, la cofia de malla con su esclavina sobre los hombros (el borde, de anillos de laton) y la cara seca y
hundida de los huecos con los ojos que brillan en el fondo de las cuencas; y el capacete (el casco de ala ancha) o el yelmo
de nasal. Las armas y el escudo son los de Dark Craft.

El esqueleto es como el del caballero (los mismos nombres: valen las mismas herramientas de las animaciones) con el cuello y
los pies, y los huesos de los faldones (`faldon_d1..3` delante y `faldon_a1..3` detras), que mueve el juego como una tela.

    python3 tools/enemigos/hueco.py                  # assets/darkcraft/cuerpos/soldado_hueco.json y su textura
    python3 tools/enemigos/hueco.py --vistas DIR     # dibujos sin el juego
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

import cuerpo as C  # noqa: E402
import malla3d as M  # noqa: E402
import pintura as T  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")
D = M.DENS

# el agarre (el centro del puno, donde va el arma) desde la muneca, en los ejes de la mano
AGARRE = (0.0, -1.35, 0.0)
HOMBRO = (3.05, 25.0, -0.3)
CODO = (3.75, 19.35, -0.35)
MUNECA = (3.95, 14.85, -0.2)


# ------------------------------------------------------------------ el esqueleto

def esqueleto():
    """Los huesos del soldado (pixeles del modelo, 16 por bloque; x a su izquierda, y arriba, z delante)."""
    hs = [
        C.Hueso("raiz", None, (0, 0, 0)),
        C.Hueso("cadera", "raiz", (0, 15.8, 0)),
        C.Hueso("cintura", "cadera", (0, 17.8, -0.1)),
        C.Hueso("pecho", "cintura", (0, 21.2, -0.2)),
        C.Hueso("cuello", "pecho", (0, 25.9, -0.35)),
        C.Hueso("cabeza", "cuello", (0, 27.4, -0.1)),
    ]
    for lado, s in (("d", -1), ("i", 1)):
        hs += [C.Hueso("brazo_" + lado, "pecho", (s * HOMBRO[0], HOMBRO[1], HOMBRO[2])),
               C.Hueso("antebrazo_" + lado, "brazo_" + lado, (s * CODO[0], CODO[1], CODO[2])),
               C.Hueso("mano_" + lado, "antebrazo_" + lado, (s * MUNECA[0], MUNECA[1], MUNECA[2]))]
    for lado, s in (("d", -1), ("i", 1)):
        hs += [C.Hueso("muslo_" + lado, "cadera", (s * 1.75, 15.8, 0.15)),
               C.Hueso("pierna_" + lado, "muslo_" + lado, (s * 1.8, 8.3, 0.2)),
               C.Hueso("pie_" + lado, "pierna_" + lado, (s * 1.8, 1.35, -0.25))]
    hs += [C.Hueso("faldon_d1", "cadera", (0, 18.2, 2.3)),
           C.Hueso("faldon_d2", "faldon_d1", (0, 14.8, 2.45)),
           C.Hueso("faldon_d3", "faldon_d2", (0, 11.6, 2.5)),
           C.Hueso("faldon_a1", "cadera", (0, 18.2, -2.25)),
           C.Hueso("faldon_a2", "faldon_a1", (0, 14.8, -2.45)),
           C.Hueso("faldon_a3", "faldon_a2", (0, 11.6, -2.5))]
    e = C.Esqueleto(hs)
    e.agarre = AGARRE
    return e


# ------------------------------------------------------------------ las formas

def _interp(tabla, y, k):
    ys = [f[0] for f in tabla]
    vs = [f[k] for f in tabla]
    if ys[0] > ys[-1]:
        ys, vs = ys[::-1], vs[::-1]
    return float(np.interp(y, ys, vs))


# el tronco (la cota): y, medio ancho, delante, detras, lo cuadrada que es, el centro en z
TRONCO = [(25.5, 2.5, 1.15, 1.5, 2.3, -0.3), (25.0, 3.62, 1.48, 1.82, 2.5, -0.28), (24.2, 3.78, 1.88, 2.04, 2.6, -0.24),
          (23.3, 3.48, 2.1, 2.14, 2.45, -0.18), (22.2, 3.3, 2.15, 2.12, 2.4, -0.12), (21.0, 3.16, 2.05, 2.05, 2.3, -0.08),
          (19.8, 2.95, 1.86, 1.85, 2.25, -0.04), (18.8, 2.85, 1.76, 1.75, 2.25, 0.0), (17.6, 2.95, 1.8, 1.8, 2.25, 0.0),
          (16.6, 3.15, 1.9, 1.98, 2.3, -0.02), (15.6, 3.25, 1.95, 2.08, 2.3, -0.04)]


def tronco(y):
    return tuple(_interp(TRONCO, y, k) for k in range(1, 6))


def frente_tronco(x, y, lado=1):
    """La z de la superficie del tronco en (x, y), delante (lado 1) o detras (-1)."""
    rx, zf, zb, e, zc = tronco(y)
    r = zf if lado > 0 else zb
    a = min(1.0, abs(x) / rx)
    return zc + lado * r * max(0.0, 1 - a ** e) ** (1.0 / e)


# la falda de la cota (de las caderas a medio muslo, algo mas ancha abajo)
FALDA = [(16.5, 3.32, 2.02, 2.16, -0.04), (15.4, 3.4, 2.08, 2.24, -0.04), (14.2, 3.48, 2.14, 2.3, -0.04),
         (12.8, 3.58, 2.22, 2.36, -0.04), (11.2, 3.7, 2.3, 2.44, -0.04)]

# la cofia y su esclavina: y, medio ancho, delante, detras, centro en z, lo cuadrada
COFIA = [(31.12, 0.22, 0.28, 0.28, 0.2, 2.0), (30.88, 1.15, 1.3, 1.55, 0.2, 2.2), (30.45, 1.62, 1.82, 2.02, 0.2, 2.3),
         (29.75, 1.87, 2.12, 2.28, 0.18, 2.35), (28.95, 1.92, 2.18, 2.3, 0.15, 2.4), (28.05, 1.86, 2.14, 2.24, 0.12, 2.4),
         (27.45, 1.66, 2.08, 2.1, 0.06, 2.3), (27.05, 1.52, 1.92, 1.92, 0.0, 2.2), (26.72, 1.46, 1.58, 1.86, -0.08, 2.2),
         (26.42, 1.66, 1.62, 1.96, -0.15, 2.3), (25.92, 2.5, 1.98, 2.2, -0.2, 2.45), (25.42, 3.5, 2.3, 2.42, -0.25, 2.6),
         (24.72, 4.22, 2.52, 2.6, -0.25, 2.7), (24.02, 4.42, 2.64, 2.7, -0.25, 2.7), (23.5, 4.5, 2.68, 2.74, -0.25, 2.7)]

# el hueco de la cara en la cofia: una elipse (de la frente a debajo del labio)
HUECO_C, HUECO_X, HUECO_Y = (0.0, 28.48), 1.04, 1.22


def suave01(s):
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3 - 2 * s)


def _g(x, s):
    return np.exp(-(np.asarray(x, float) / s) ** 2)


def cara_base(x, y):
    """La cara sin nada (la de una cabeza ovalada; z)."""
    u = np.abs(x) / 1.62
    v = (np.asarray(y, float) - 28.5) / 1.95
    q = 1 - u ** 2.4 - np.abs(v) ** 2.6
    return 0.12 + 2.0 * np.maximum(0.0, q) ** (1 / 2.6) - 0.9 * np.maximum(0.0, -q)


def cara_z(x, y):
    """La superficie de la cara (z) en (x, y): seca, hundida, con los ojos en el fondo de las cuencas; lo que queda bajo la
    cofia se mete hacia dentro."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    ax = np.abs(x)
    f = 0.14 * _g(y - 29.3, 0.2) * (1 - suave01((ax - 0.95) / 0.4))              # la frente sobre los ojos
    f = f - 0.46 * _g(ax - 0.58, 0.32) * _g(y - 28.84, 0.27)                       # las cuencas
    f = f + 0.1 * _g(ax - 0.98, 0.35) * _g(y - 28.38, 0.25)                        # los pomulos
    f = f - 0.3 * _g(ax - 0.88, 0.35) * _g(y - 27.8, 0.33)                         # las mejillas hundidas
    t = np.where(y > 28.06, np.clip((29.1 - y) / 1.04, 0, 1), np.clip(1 - (28.06 - y) / 0.16, 0, 1))
    f = f + 0.24 * _g(x, 0.15 + 0.06 * t) * t                                      # la nariz (seca, pegada)
    f = f - 0.09 * _g(y - 27.62, 0.1) * (1 - suave01((ax - 0.48) / 0.15))         # la boca (los labios retirados)
    f = f + 0.1 * _g(x, 0.5) * _g(y - 27.12, 0.22)                                 # la barbilla
    re = np.sqrt((x / HUECO_X) ** 2 + ((y - HUECO_C[1]) / HUECO_Y) ** 2)
    dentro = 1.3 * np.maximum(0.0, re - 1.02)
    return cara_base(x, y) + f - dentro


def ojo(lado):
    """Donde estan los ojos (en el fondo de las cuencas, un poco por delante de la piel)."""
    x = lado * 0.58
    return np.array([x, 28.86, float(cara_z(x, 28.86)) + 0.05])


# ------------------------------------------------------------------ los pesos

def pesos_tronco(p, k=None):
    x, y, z = p
    if y > 21.2 + 1.0:
        a, b, w = "pecho", "pecho", 1.0
    elif y > 21.2 - 1.0:
        w = M.suave((y - 20.2) / 2.0)
        a, b = "pecho", "cintura"
    elif y > 17.8 + 0.8:
        a, b, w = "cintura", "cintura", 1.0
    elif y > 17.8 - 0.8:
        w = M.suave((y - 17.0) / 1.6)
        a, b = "cintura", "cadera"
    else:
        a, b, w = "cadera", "cadera", 1.0
    # los hombros: un poco con el brazo (al subirlo, sube)
    if y > 23.3 and abs(x) > 2.7 and a == "pecho":
        wb = M.suave((abs(x) - 2.7) / 1.0) * M.suave((y - 23.3) / 1.2) * 0.5
        return ("pecho", "brazo_" + ("i" if x > 0 else "d"), 1 - wb)
    return (a, b, w)


def pesos_brazo(lado):
    def f(p, k=None):
        y = p[1]
        if y > 24.4:
            # (arriba, medio con el pecho)
            return ("pecho", "brazo_" + lado, 0.5 * (1 - M.suave((25.3 - y) / 0.9)))
        if y > CODO[1] + 0.65:
            return ("brazo_" + lado, "brazo_" + lado, 1.0)
        if y > CODO[1] - 0.65:
            return ("brazo_" + lado, "antebrazo_" + lado, M.suave((y - CODO[1] + 0.65) / 1.3))
        if y > 15.05:
            return ("antebrazo_" + lado, "antebrazo_" + lado, 1.0)
        return ("antebrazo_" + lado, "mano_" + lado, M.suave((y - 14.75) / 0.3))
    return f


def pesos_pierna(lado):
    def f(p, k=None):
        y = p[1]
        if y > 15.4:
            return ("cadera", "muslo_" + lado, 0.5 * M.suave((y - 15.4) / 1.0))
        if y > 8.3 + 0.8:
            return ("muslo_" + lado, "muslo_" + lado, 1.0)
        if y > 8.3 - 0.8:
            return ("muslo_" + lado, "pierna_" + lado, M.suave((y - 7.5) / 1.6))
        if y > 2.3:
            return ("pierna_" + lado, "pierna_" + lado, 1.0)
        return ("pierna_" + lado, "pie_" + lado, 0.5 + 0.5 * M.suave((y - 1.4) / 0.9))
    return f


def pesos_cabeza(p, k=None):
    y = p[1]
    if y > 27.7:
        return ("cabeza", "cabeza", 1.0)
    if y > 26.9:
        return ("cabeza", "cuello", M.suave((y - 26.9) / 0.8))
    if y > 26.2:
        return ("cuello", "pecho", M.suave((y - 26.2) / 0.7))
    x = p[0]
    if abs(x) > 3.2 and y < 25.2:
        wb = M.suave((abs(x) - 3.2) / 1.0) * 0.35
        return ("pecho", "brazo_" + ("i" if x > 0 else "d"), 1 - wb)
    return ("pecho", "pecho", 1.0)


def pesos_faldon(prefijo):
    """Los faldones: el de arriba con la cadera al principio (lo de encima del cinturon no se mueve)."""
    def f(p, fila, col):
        y = p[1]
        if y > 17.4:
            return ("cadera", prefijo + "1", M.suave((y - 17.4) / 0.7))
        if y > 15.3:
            return (prefijo + "1", prefijo + "1", 1.0)
        if y > 14.3:
            return (prefijo + "1", prefijo + "2", M.suave((y - 14.3) / 1.0))
        if y > 12.1:
            return (prefijo + "2", prefijo + "2", 1.0)
        if y > 11.1:
            return (prefijo + "2", prefijo + "3", M.suave((y - 11.1) / 1.0))
        return (prefijo + "3", prefijo + "3", 1.0)
    return f


# ------------------------------------------------------------------ las piezas

def _seccion_y(y, rx_pos, rx_neg, rz_pos, rz_neg, e=2.0, cx=0.0, cz=0.0):
    """Una seccion horizontal (para lo que baja: t = -y): e1 = +x, e2 = +z."""
    return ((cx, y, cz), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), M.superelipse(rx_pos, rx_neg, rz_pos, rz_neg, e))


def pieza_tronco():
    pz = M.Pieza("cota", 16.6 * D, 10.2 * D, pintor=pintar_cota, parte="cuerpo")
    secs = []
    for y in np.arange(25.5, 15.55, -0.45):
        rx, zf, zb, e, zc = tronco(y)
        secs.append(_seccion_y(y, rx, rx, zf, zb, e, cz=zc))
    M.tubo(pz, secs, 28, pesos_tronco, th0=0.0)
    return pz


def pieza_falda(lado):
    """Media falda de la cota (la derecha: de atras, por la derecha, a delante; la izquierda al reves)."""
    pz = M.Pieza("falda_" + lado, 9.4 * D, 5.6 * D, pintor=pintar_cota, parte="cuerpo", falda=True)
    filas = []
    ys = np.linspace(16.5, 11.2, 12)
    if lado == "d":
        fis = np.linspace(math.radians(270), math.radians(90), 13)
    else:
        fis = np.linspace(math.radians(90), math.radians(-90), 13)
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
        w = M.suave((15.8 - y) / 4.2)          # cuanto sigue al muslo
        x = abs(p[0])
        w *= 0.45 + 0.55 * M.suave(x / 1.6)     # en la raja, menos
        return ("cadera", "muslo_" + lado, 1 - 0.72 * w)
    M.lamina(pz, rej, pesos)
    return pz


def _brazo_x(y):
    return float(np.interp(y, [CODO[1], 21.5, 23.0, 24.6, 25.35], [CODO[0], 3.6, 3.4, 3.17, 3.02]))


def pieza_manga(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("manga_" + lado, 6.4 * D, 5.8 * D, pintor=pintar_cota, parte="cuerpo")
    tabla = [(25.35, 0.94, 0.98), (24.4, 1.0, 1.02), (23.0, 0.93, 0.95), (21.5, 0.86, 0.9), (20.3, 0.85, 0.89),
             (19.85, 0.94, 0.97)]
    secs = []
    for y in np.linspace(25.35, 19.85, 12):
        rx = _interp(tabla, y, 1)
        rz = _interp(tabla, y, 2)
        cz = float(np.interp(y, [19.85, 25.35], [-0.35, -0.3]))
        secs.append(_seccion_y(y, rx, rx, rz, rz, 2.0, cx=s * _brazo_x(y), cz=cz))
    M.tubo(pz, secs, 14, pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def _antebrazo(y):
    """El centro del antebrazo (x sin signo, z) a la altura y."""
    return (float(np.interp(y, [MUNECA[1], CODO[1], 20.8], [MUNECA[0], CODO[0], 3.72])),
            float(np.interp(y, [MUNECA[1], CODO[1], 20.8], [MUNECA[2], CODO[2], -0.35])))


def pieza_gambeson(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("gambeson_" + lado, 5.4 * D, 6.0 * D, pintor=pintar_gambeson, parte="cuerpo")
    tabla = [(20.75, 0.8), (19.9, 0.82), (19.35, 0.8), (18.6, 0.84), (17.4, 0.78), (16.2, 0.68), (15.4, 0.6),
             (15.2, 0.66), (14.98, 0.66), (14.9, 0.5)]
    secs = []
    for y in [20.75, 20.3, 19.9, 19.6, 19.35, 19.0, 18.6, 18.0, 17.4, 16.8, 16.2, 15.8, 15.4, 15.2, 14.98, 14.9]:
        r = _interp(tabla, y, 1)
        cx, cz = _antebrazo(y)
        secs.append(_seccion_y(y, r, r, r * 1.04, r * 1.04, 2.0, cx=s * cx, cz=cz))
    M.tubo(pz, secs, 12, pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_brazal(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("brazal_" + lado, 5.8 * D, 2.9 * D, pintor=pintar_brazal, parte="cuerpo")
    secs = []
    for y, r in ((18.45, 0.94), (18.15, 0.97), (17.2, 0.91), (16.4, 0.83), (15.75, 0.77), (15.55, 0.75)):
        cx, cz = _antebrazo(y)
        secs.append(_seccion_y(y, r, r, r * 1.04, r * 1.04, 2.0, cx=s * cx, cz=cz))
    M.tubo(pz, secs, 12, pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_mano(lado):
    """El puno (cerrado sobre el puno del arma, que va a lo largo de z por el agarre) y el pulgar."""
    s = -1 if lado == "d" else 1
    cx, cz = s * MUNECA[0], MUNECA[2]
    pz = M.Pieza("mano_" + lado, 4.2 * D, 2.4 * D, pintor=pintar_mano, parte="cuerpo")
    tabla = [(14.98, 0.4, 0.5, 0.0), (14.6, 0.45, 0.6, 0.0), (14.1, 0.5, 0.67, -0.02), (13.6, 0.56, 0.7, -0.06),
             (13.15, 0.53, 0.68, -0.05), (12.9, 0.42, 0.6, -0.02), (12.76, 0.22, 0.42, 0.0)]
    secs = []
    for y in [14.98, 14.6, 14.1, 13.6, 13.15, 12.9, 12.76]:
        rx = _interp(tabla, y, 1)
        rz = _interp(tabla, y, 2)
        dx = _interp(tabla, y, 3) * (-s)      # el dorso hacia fuera
        secs.append(_seccion_y(y, rx, rx, rz, rz, 2.6, cx=cx + dx, cz=cz))
    M.tubo(pz, secs, 12, lambda p, k: ("mano_" + lado, "mano_" + lado, 1.0) if p[1] < 14.7
           else ("mano_" + lado, "antebrazo_" + lado, 0.7), th0=0.0, tapa_fin=True)
    return pz


def pieza_pulgar(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("pulgar_" + lado, 1.6 * D, 1.2 * D, pintor=pintar_mano, parte="cuerpo")
    a = np.array([s * MUNECA[0] - s * 0.42, 14.25, 0.2 + MUNECA[2] + 0.2])
    b = np.array([s * MUNECA[0] - s * 0.5, 13.62, 0.62 + MUNECA[2] + 0.2])
    secs = []
    for f in np.linspace(0, 1, 6):
        c = a + (b - a) * f
        t = (b - a) / np.linalg.norm(b - a)
        e1, e2 = M.marco(t, (s, 0, 0))
        r = 0.24 - 0.06 * f
        secs.append((c, e1, e2, M.superelipse(r, r, r, r)))
    M.tubo(pz, secs, 8, lambda p, k: ("mano_" + lado, "mano_" + lado, 1.0), tapa_fin=True)
    return pz


def pieza_pierna(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("calza_" + lado, 8.4 * D, 10.6 * D, pintor=pintar_calza, parte="cuerpo")
    tabla = [(16.3, 1.5, 1.6, 0.15), (15.0, 1.48, 1.58, 0.15), (13.0, 1.35, 1.45, 0.17), (11.0, 1.18, 1.25, 0.18),
             (9.5, 1.0, 1.08, 0.2), (8.6, 0.93, 1.0, 0.22), (7.8, 0.96, 1.06, 0.12), (6.4, 0.98, 1.1, 0.1),
             (5.6, 0.92, 1.02, 0.12)]
    secs = []
    for y in np.linspace(16.3, 5.6, 16):
        rx, rz, cz = _interp(tabla, y, 1), _interp(tabla, y, 2), _interp(tabla, y, 3)
        cx = s * float(np.interp(y, [8.3, 15.8], [1.8, 1.75]))
        zb = rz * (1.08 if y < 8.0 else 1.0)
        secs.append(_seccion_y(y, rx, rx, rz, zb, 2.0, cx=cx, cz=cz))
    M.tubo(pz, secs, 14, pesos_pierna(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_bota(lado):
    s = -1 if lado == "d" else 1
    cx = s * 1.8
    pz = M.Pieza("bota_" + lado, 7.0 * D, 5.4 * D, pintor=pintar_bota, parte="cuerpo")
    tabla = [(6.55, 1.08, 1.14), (6.4, 1.16, 1.22), (6.0, 1.12, 1.18), (5.6, 1.04, 1.1), (4.3, 0.93, 1.0), (3.0, 0.82, 0.9),
             (2.1, 0.77, 0.84), (1.45, 0.74, 0.86)]
    secs = []
    for y in [6.55, 6.4, 6.2, 6.0, 5.6, 5.0, 4.3, 3.6, 3.0, 2.5, 2.1, 1.75, 1.45]:
        rx, rz = _interp(tabla, y, 1), _interp(tabla, y, 2)
        cz = float(np.interp(y, [1.45, 6.5], [-0.25, 0.1]))
        secs.append(_seccion_y(y, rx, rx, rz, rz * 1.04, 2.0, cx=cx, cz=cz))
    M.tubo(pz, secs, 14, pesos_pierna(lado), th0=0.0 if lado == "d" else math.pi)
    # el pie: del talon a la punta (secciones en x-y, la suela plana abajo)
    pie = M.Pieza("pie_" + lado, 6.2 * D, 4.8 * D, pintor=pintar_bota, parte="cuerpo", pie=True)
    tabla_pie = [(-1.42, 0.38, 1.05), (-1.25, 0.58, 1.5), (-0.9, 0.68, 1.78), (-0.3, 0.72, 1.8), (0.3, 0.75, 1.55),
                 (1.1, 0.8, 1.18), (1.9, 0.82, 0.92), (2.5, 0.75, 0.75), (2.95, 0.56, 0.58), (3.15, 0.3, 0.38)]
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


def pieza_cofia():
    pz = M.Pieza("cofia", 22.0 * D, 8.0 * D, pintor=pintar_cofia, parte="cuerpo")
    secs = []
    ys = [31.12, 30.95, 30.7, 30.4, 30.0, 29.55, 29.05, 28.5, 28.0, 27.6, 27.25, 26.95, 26.72, 26.48, 26.2, 25.92, 25.6,
          25.25, 24.85, 24.42, 24.02, 23.5]
    for y in ys:
        rx, zf, zb, zc, e = (_interp(COFIA, y, k) for k in (1, 2, 3, 4, 5))
        secs.append(_seccion_y(y, rx, rx, zf, zb, e, cz=zc))
    M.tubo(pz, secs, 26, pesos_cabeza, th0=-math.pi / 2)
    return pz


CASCO_CAPACETE = [(0.05, 31.78), (0.45, 31.66), (0.95, 31.42), (1.42, 31.04), (1.8, 30.52), (2.04, 29.96), (2.14, 29.55),
                  (2.16, 29.36), (2.2, 29.26), (2.58, 29.12), (3.0, 28.92), (3.28, 28.76), (3.36, 28.68), (3.32, 28.6),
                  (2.94, 28.74), (2.44, 28.96), (2.15, 29.12)]


def pieza_casco(perfil=CASCO_CAPACETE, grupo="capacete", nombre="capacete", ez=1.1):
    pz = M.Pieza(nombre, 22.5 * D, 7.0 * D, pintor=pintar_casco, parte=nombre, grupo=grupo, perfil=perfil)
    secs = []
    zc = 0.16
    for r, y in perfil:
        secs.append(((0.0, y, zc), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), M.superelipse(r, r, r * ez, r * ez)))
    M.tubo(pz, secs, 24, lambda p, k: ("cabeza", "cabeza", 1.0), th0=-math.pi / 2)
    return pz


CASCO_NASAL = [(0.04, 32.35), (0.4, 32.05), (0.85, 31.6), (1.32, 31.02), (1.72, 30.4), (2.0, 29.88), (2.14, 29.5),
               (2.2, 29.42), (2.22, 29.2), (2.17, 29.12), (2.08, 29.2)]


def pieza_nasal():
    pz = pieza_casco(CASCO_NASAL, grupo="nasal", nombre="nasal", ez=1.12)
    # la nasal: una tira de acero delante de la nariz
    nas = M.Pieza("nasal_tira", 1.2 * D, 2.0 * D, pintor=pintar_casco, parte="nasal", grupo="nasal")
    secs = []
    for y in np.linspace(29.4, 27.95, 6):
        z = max(float(cara_z(0.0, y)) + 0.32, 2.38 if y > 29.0 else 0.0)
        a = 0.2 - 0.03 * (29.4 - y)
        secs.append(((0.0, y, z), (1.0, 0, 0), (0, 0, 1), M.superelipse(a, a, 0.09, 0.09, 3.0)))
    M.tubo(nas, secs, 8, lambda p, k: ("cabeza", "cabeza", 1.0), tapa_fin=True)
    return [pz, nas]


def dentro_cofia(rej, k=0.97, mas=0.0):
    """Mete los puntos de la cara que se salen de la cofia (o de la capucha: `mas`, lo que es mas holgada) dentro de ella (a `k`
    de su seccion a esa altura): lo de alrededor del hueco se mete hacia atras (`cara_z`) y, abajo, en el cuello, las esquinas
    salian por los lados de la nuca (una punta negra detras del cuello: parte 13e1)."""
    out = np.array(rej, float)
    for f in range(out.shape[0]):
        for c in range(out.shape[1]):
            x, y, z = out[f, c]
            rx, zf, zb, zc, e = (_interp(COFIA, y, i) for i in (1, 2, 3, 4, 5))
            rz = (zf if z >= zc else zb) + mas
            s = (abs(x) / ((rx + mas) * k)) ** e + (abs(z - zc) / (rz * k)) ** e
            s = s ** (1.0 / e)
            if s > 1.0:
                out[f, c] = (x / s, y, zc + (z - zc) / s)
    return out


def pieza_forro(mas=0.0):
    """El forro de la cofia (o de la capucha) alrededor de la cara, por dentro y oscuro: mirando de lado por el hueco de la cara se
    veia el cielo a traves de la cabeza (la cofia solo tiene la cara de fuera; parte 13e1). Desde delante no se ve (mira hacia
    dentro)."""
    pz = M.Pieza("forro", 6.0 * D, 2.0 * D, pintor=pintar_forro, parte="cuerpo")
    secs = []
    for y in (30.62, 30.3, 29.9, 29.4, 28.9, 28.4, 27.9, 27.45, 27.05, 26.72, 26.45):
        rx, zf, zb, zc, e = (_interp(COFIA, y, i) for i in (1, 2, 3, 4, 5))
        k = 0.975
        secs.append(_seccion_y(y, (rx + mas) * k, (rx + mas) * k, (zf + mas) * k, (zb + mas) * k, e, cz=zc))
    M.tubo(pz, secs, 22, pesos_cabeza, th0=-math.pi / 2, invertir=True)
    return pz


def pieza_cara():
    pz = M.Pieza("cara", 3.0 * D * 2, 3.5 * D * 2, pintor=pintar_cara, parte="cuerpo")
    nf, nc = 22, 18
    ys = np.linspace(30.15, 26.8, nf)
    xs = np.linspace(-1.46, 1.46, nc)
    rej = dentro_cofia(np.array([[(x, y, float(cara_z(x, y))) for x in xs] for y in ys]))
    M.lamina(pz, rej, lambda p, f, c: ("cabeza", "cabeza", 1.0))
    return pz


def pieza_ojos():
    """Los ojos (a plena luz) y su halo (se suma: de noche se ven de lejos)."""
    ojos = M.Pieza("ojos", 2.0 * D, 1.0 * D, pintor=pintar_ojos, parte="ojos", modo="brilla")
    halo = M.Pieza("halo", 2.0 * D, 1.0 * D, pintor=pintar_halo, parte="halo", modo="suma")
    for pz, an, al, dz in ((ojos, 0.24, 0.12, 0.0), (halo, 0.62, 0.42, 0.3)):
        for k, lado in enumerate((-1, 1)):
            c = ojo(lado) + np.array([0.0, 0.0, dz])
            inc = 0.2 * lado if pz is ojos else 0.0
            pts = [c + np.array([dx, dy + inc * dx, 0.0]) for (dx, dy) in ((-an, -al), (an, -al), (an, al), (-an, al))]
            u0 = 0.0 if k == 0 else 0.5
            ids = [pz.punto(pts[i], ((u0 + (0.0, 0.5, 0.5, 0.0)[i]) * pz.w, (1.0, 1.0, 0.0, 0.0)[i] * pz.h),
                            ("cabeza", "cabeza", 1.0)) for i in range(4)]
            pz.cara(*ids)
    return [ojos, halo]


def _ancho_sobreveste(y):
    return 2.62 + 0.12 * (y - 18.25) / 6.6


def pieza_sobreveste():
    """La sobreveste sobre el pecho y la espalda (hasta el cinturon); lo de arriba queda bajo la esclavina."""
    out = []
    for nombre, lado in (("sobreveste_d", 1), ("sobreveste_a", -1)):
        pz = M.Pieza(nombre, 6.0 * D, 6.8 * D, pintor=pintar_sobreveste, parte="cuerpo", delante=lado > 0)
        nf, nc = 16, 13
        ys = np.linspace(24.9, 18.25, nf)
        rej = []
        for y in ys:
            ancho = _ancho_sobreveste(y)
            xs = np.linspace(-ancho, ancho, nc) * (1 if lado > 0 else -1)
            rej.append([(x, y, frente_tronco(x, y, lado) + lado * 0.14) for x in xs])
        M.lamina(pz, np.array(rej), lambda p, f, c: pesos_tronco(p))
        out.append(pz)
    return out


def _ancho_faldon(y):
    return 2.62 + 0.3 * (18.4 - y) / 9.7


def pieza_faldon(prefijo, lado):
    """Un faldon de la sobreveste (las dos caras: la de fuera y el forro), con sus pliegues."""
    out = []
    nf, nc = 14, 11
    ys = np.linspace(18.4, 8.7, nf)
    sem = 3 if lado > 0 else 7
    for cara, sentido in (("fuera", 1), ("dentro", -1)):
        pz = M.Pieza("faldon_%s_%s" % (prefijo[-1], cara), 6.0 * D, 9.9 * D, pintor=pintar_faldon, parte="cuerpo",
                     delante=lado > 0, forro=sentido < 0)
        rej = []
        for y in ys:
            ancho = _ancho_faldon(y)
            xs = np.linspace(-ancho, ancho, nc) * (lado * sentido)
            if y > 16.4:
                zb = max(frente_tronco(0.0, y, lado) * lado, _interp(FALDA, 16.5, 2 if lado > 0 else 3) - 0.04)
            else:
                zb = _interp(FALDA, max(y, 11.2), 2 if lado > 0 else 3) - 0.04 * lado
            zb = max(zb, 2.2 if lado > 0 else 2.3)
            z = lado * (zb + 0.16) - 0.04 * lado * (1 if sentido < 0 else 0)
            pl = 0.075 * M.suave((16.5 - y) / 5.0)         # los pliegues: mas abajo, mas
            fila = []
            for x in xs:
                zz = z - lado * 0.2 * (abs(x) / ancho) ** 2
                zz += lado * pl * math.sin(2 * math.pi * x / 1.32 + sem)
                fila.append((x, y, zz))
            rej.append(fila)
        M.lamina(pz, np.array(rej), pesos_faldon(prefijo))
        out.append(pz)
    return out


def pieza_cinturon():
    pz = M.Pieza("cinturon", 18.5 * D, 1.0 * D, pintor=pintar_cinturon, parte="cuerpo")
    secs = []
    for y, g in ((19.08, 0.27), (18.98, 0.33), (18.42, 0.33), (18.32, 0.27)):
        rx, zf, zb, e, zc = tronco(y)
        secs.append(_seccion_y(y, rx + g, rx + g, zf + g + 0.04, zb + g + 0.04, e, cz=zc))
    M.tubo(pz, secs, 32, pesos_tronco, th0=0.0)
    heb = M.Pieza("hebilla", 1.6 * D, 1.2 * D, pintor=pintar_hebilla, parte="cuerpo")
    z0 = frente_tronco(0.45, 18.7, 1) + 0.4
    secs = []
    for y in (19.15, 19.05, 18.35, 18.25):
        a = 0.36 if 18.3 < y < 19.1 else 0.3
        secs.append(((0.45, y, z0), (1.0, 0, 0), (0, 0, 1), M.superelipse(a, a, 0.07, 0.07, 4.0)))
    M.tubo(heb, secs, 12, pesos_tronco, tapa_ini=True, tapa_fin=True)
    # la bolsa: en la cadera derecha, colgada del cinturon
    bol = M.Pieza("bolsa", 4.4 * D, 1.6 * D, pintor=pintar_bolsa, parte="cuerpo")
    secs = []
    bx, bz = -2.55, 0.9
    for y, a, b in ((18.45, 0.42, 0.2), (18.2, 0.5, 0.28), (17.6, 0.55, 0.33), (17.1, 0.52, 0.3), (16.95, 0.35, 0.18)):
        secs.append(((bx, y, bz), (0.74, 0, 0.67), (-0.67, 0, 0.74), M.superelipse(a, a, b, b, 2.6)))
    M.tubo(bol, secs, 12, lambda p, k: ("cadera", "cadera", 1.0), tapa_fin=True)
    return [pz, heb, bol]


def piezas(con=("capacete", "nasal")):
    ps = [pieza_tronco(), pieza_falda("d"), pieza_falda("i")]
    for lado in ("d", "i"):
        ps += [pieza_manga(lado), pieza_gambeson(lado), pieza_brazal(lado), pieza_mano(lado), pieza_pulgar(lado),
               pieza_pierna(lado)]
        ps += pieza_bota(lado)
    ps += [pieza_cofia(), pieza_forro(), pieza_cara()]
    ps += pieza_ojos()
    ps += pieza_sobreveste()
    ps += pieza_faldon("faldon_d", 1) + pieza_faldon("faldon_a", -1)
    ps += pieza_cinturon()
    if "capacete" in con:
        ps.append(pieza_casco())
    if "nasal" in con:
        ps += pieza_nasal()
    return ps


# ------------------------------------------------------------------ los pintores

def pintar_cota(pz, pos, nor, den):
    img = T.malla_anillos(pz, pos, nor, den, sem=11)
    if pz.op.get("falda"):
        # el borde de abajo: una fila de anillos de laton
        y = pos[..., 1]
        borde = y < 11.42
        img[borde, :3] = img[borde, :3] * 0.55 + T.col("#8a6a32") * 0.45 * (img[borde, :3].mean(axis=1, keepdims=True) / 90.0)
    return img


def pintar_gambeson(pz, pos, nor, den):
    """El gambeson de lino acolchado: costuras a lo largo del brazo cada medio pixel (el surco oscuro, el bulto con su luz)."""
    h, w = pos.shape[:2]
    X = (np.mgrid[0:h, 0:w][1] + 0.5) / w
    n = max(4, int(round(w / (0.55 * D))))
    f = (X * n) % 1.0
    bulto = np.sin(f * math.pi)
    tono = 0.72 + 0.32 * bulto + 0.1 * (T.ruido3(pos, 1.0, 121, 3) - 0.5)
    rgb = T.rampa(np.clip(tono - 0.5, 0, 1), ["#241e17", "#3d3428", "#594d3b", "#73654c", "#8a7a5e"])
    # la costura y sus puntadas
    cost = f < 0.09
    rgb[cost] *= 0.55
    # manchas y sangre seca
    man = np.clip((T.ruido3(pos, 1.3, 123, 3) - 0.6) * 3, 0, 1)
    rgb = rgb * (1 - 0.45 * man[..., None]) + T.col("#3b2a1e") * 0.45 * man[..., None]
    return T.rgba(rgb * T.luz_arriba(nor, 0.08)[..., None])


def pintar_brazal(pz, pos, nor, den):
    img = T.cuero(pz, pos, nor, den, sem=21, base="#433022")
    h, w = pos.shape[:2]
    Y = np.mgrid[0:h, 0:w][0] + 0.5
    # los bordes cosidos y el cordon de delante
    borde = (Y < 3) | (Y > h - 4)
    img[borde, :3] *= 0.72
    pun = borde & ((np.mgrid[0:h, 0:w][1] % 4) == 0) & ((Y < 2) | (Y > h - 3))
    img[pun, :3] = T.col("#9a8a6a")
    fr = np.abs(pos[..., 2] - (pos[..., 2].max())) < 0.12
    cr = fr & ((Y.astype(int) % 6) < 2)
    img[cr, :3] = T.col("#2a1d14")
    return img


def pintar_mano(pz, pos, nor, den):
    """La mano seca del hueco (cerrada en un puno): la piel gris pegada a los huesos, los dedos (separados por lineas a lo
    largo del puno) con los nudillos marcados y las unas negras."""
    img = T.piel(pz, pos, nor, den, sem=31, base="#4d4237", claro=-0.12)
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    zc = H_MUNECA_Z = MUNECA[2]
    abajo = y < 13.95
    dedos = abajo & (np.abs(((z - zc) / 0.34 + 0.5) % 1.0 - 0.5) < 0.09) & (np.abs(z - zc) < 0.6)
    img[dedos, :3] *= 0.55
    nud = (np.abs(y - 13.62) < 0.07) | (np.abs(y - 13.18) < 0.05)
    img[nud & abajo, :3] *= 0.7
    una = (y < 12.98)
    img[una, :3] = img[una, :3] * 0.45 + T.col("#1d1713") * 0.55
    return img


def pintar_calza(pz, pos, nor, den):
    """Calzas de lana: el punto en filas, rodilleras gastadas y barro abajo."""
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w]
    punto = ((Yg % 3 == 0) * 0.6 + (((Xg + (Yg // 3)) % 2) == 0) * 0.4)
    tono = 0.82 + 0.08 * punto + 0.22 * (T.ruido3(pos, 1.6, 131, 3) - 0.5)
    rgb = T.col("#3c342d") * tono[..., None]
    rod = np.exp(-((pos[..., 1] - 8.4) / 0.9) ** 2) * (pos[..., 2] > 0.3)
    rgb = rgb * (1 + 0.25 * rod[..., None])
    barro = np.clip((7.5 - pos[..., 1]) / 3.0, 0, 1) * (0.5 + 0.5 * T.ruido3(pos, 0.9, 133, 3))
    rgb = rgb * (1 - 0.5 * barro[..., None]) + T.col("#3a2e22") * 0.5 * barro[..., None]
    return T.rgba(rgb * T.luz_arriba(nor, 0.08)[..., None])


def pintar_bota(pz, pos, nor, den):
    img = T.cuero(pz, pos, nor, den, sem=41, base="#352519", gastado=0.5)
    y = pos[..., 1]
    if pz.op.get("pie"):
        suela = y < 0.24
        img[suela, :3] = T.col("#16110d") * (0.8 + 0.4 * T.ruido3(pos[suela], 0.3, 45, 2))[..., None]
        cos = (np.abs(y - 0.33) < 0.04)
        img[cos, :3] *= 0.6
    else:
        # la vuelta de arriba (el cuero del reves, mas claro y aspero)
        vuelta = y > 5.95
        img[vuelta, :3] = img[vuelta, :3] * 0.6 + T.col("#5a4330") * 0.4
        img[np.abs(y - 5.95) < 0.05, :3] *= 0.5
    barro = np.clip((2.2 - y) / 2.0, 0, 1) * T.ruido3(pos, 0.7, 47, 3)
    img[..., :3] = img[..., :3] * (1 - 0.5 * barro[..., None]) + T.col("#3b3024") * 0.5 * barro[..., None]
    return img


def pintar_cofia(pz, pos, nor, den):
    img = T.malla_anillos(pz, pos, nor, den, sem=51)
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    re = np.sqrt((x / HUECO_X) ** 2 + ((y - HUECO_C[1]) / HUECO_Y) ** 2)
    delante = nor[..., 2] > 0.25
    hueco = (re < 1.0) & delante
    img[hueco, 3] = 0
    # el ribete de cuero alrededor de la cara
    rib = (re >= 1.0) & (re < 1.11) & delante
    img[rib, :3] = T.col("#2b2018") * (0.8 + 0.4 * T.ruido3(pos[rib], 0.4, 53, 2))[..., None]
    # el borde de abajo de la esclavina: anillos de laton
    lat = y < 23.68
    img[lat, :3] = img[lat, :3] * 0.5 + T.col("#8c6a2e") * 0.5 * (img[lat, :3].mean(axis=1, keepdims=True) / 80.0)
    return img


def pintar_forro(pz, pos, nor, den):
    """El forro: tela basta en la sombra (casi negra, con algo de su trama)."""
    rgb = T.col("#211a14") * (0.7 + 0.45 * T.ruido3(pos, 0.35, 57, 3))[..., None]
    return T.rgba(rgb)


def pintar_casco(pz, pos, nor, den):
    img = T.acero(pz, pos, nor, den, sem=61, base="#4b4d51", oxido=0.32, golpes=0.6)
    y = pos[..., 1]
    if pz.op.get("perfil") is CASCO_CAPACETE:
        # la banda remachada (donde se une el ala) y el canto del ala, mas claro
        banda = (y > 29.18) & (y < 29.42) & (nor[..., 1] < 0.6)
        img[banda, :3] *= 0.8
        ang = np.arctan2(pos[..., 2] - 0.16, pos[..., 0])
        rem = banda & (np.abs(((ang / (2 * math.pi) * 22) % 1.0) - 0.5) < 0.12) & (np.abs(y - 29.3) < 0.07)
        img[rem, :3] = T.col("#8e9196")
        canto = (y < 28.78) & (np.hypot(pos[..., 0], (pos[..., 2] - 0.16) / 1.1) > 3.2)
        img[canto, :3] = np.minimum(255, img[canto, :3] * 1.3)
        cr = (np.abs(pos[..., 0]) < 0.07) & (y > 30.0)
        img[cr, :3] = np.minimum(255, img[cr, :3] * 1.25)
    return img


def pintar_cara(pz, pos, nor, den):
    """La cara de un hueco: la piel seca, gris y pegada al hueso; las cuencas negras; los labios retirados con los dientes;
    la nariz seca con sus agujeros; arrugas, manchas y lo hundido mas oscuro (sale de la forma de la cara)."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    ax = np.abs(x)
    rel = z - cara_base(x, y)
    rel = np.clip(rel, -0.6, 0.4)
    n = T.ruido3(pos, 0.35, 71, 4)
    t = 0.56 + 1.05 * rel + 0.2 * (n - 0.5)
    rgb = T.rampa(np.clip(t, 0, 1), ["#0d0907", "#271e18", "#43382f", "#605246", "#7b6b5c", "#968571"])
    d = np.sqrt(((ax - 0.58) / 0.33) ** 2 + ((y - 28.86) / 0.25) ** 2)
    hondo = np.clip(1.25 - d, 0, 1)
    rgb *= (1 - 0.9 * hondo)[..., None]
    boca = (ax < 0.44) & (np.abs(y - 27.62) < 0.085)
    dientes = boca & (np.abs(y - 27.62) < 0.06)
    sep = ((x + 0.44) / 0.115) % 1.0
    rgb[boca] = T.col("#2a1614")
    dc = dientes & (sep > 0.18)
    rgb[dc] = T.col("#9a8e74") * (0.75 + 0.3 * n[dc])[..., None]
    labio = (ax < 0.5) & (np.abs(np.abs(y - 27.62) - 0.12) < 0.04)
    rgb[labio] *= 0.62
    agu = (np.abs(ax - 0.1) < 0.05) & (np.abs(y - 28.02) < 0.04)
    rgb[agu] = T.col("#120c09")
    fr = (y > 29.3) & (y < 29.7) & (np.abs(((y - 29.3) / 0.11) % 1.0 - 0.5) < 0.09) & (ax < 0.9)
    rgb[fr] *= 0.72
    surco = (np.abs((ax - 0.28) - (28.0 - y) * 0.42) < 0.035) & (y < 28.0) & (y > 27.55)
    rgb[surco] *= 0.6
    vio = np.clip((T.ruido3(pos, 0.7, 75, 3) - 0.6) * 3, 0, 1)
    rgb = rgb * (1 - 0.3 * vio[..., None]) + T.col("#4a3c42") * 0.3 * vio[..., None]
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
        c = T.rampa(1 - d, ["#7a2c06", "#d86a10", "#ffb83c", "#fff4c8"])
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
        img[lado, 0] += 200 * g[lado]
        img[lado, 1] += 95 * g[lado]
        img[lado, 2] += 18 * g[lado]
    img[..., 3] = 255
    return img


ORO = "#b38a3e"


def _emblema(pos, centro, alto):
    """El arbol aureo (de los estandartes y el escudo de la ciudad) en la tela: una mascara."""
    import ciudad
    k = 16.0
    s = alto * k / 25.5
    X = pos[..., 0] * k
    Y = -pos[..., 1] * k
    return ciudad._arbol_emblema(X, Y, centro[0] * k, -centro[1] * k + 1.75 * s, s)


def pintar_sobreveste(pz, pos, nor, den):
    delante = pz.op.get("delante")
    x, y = pos[..., 0], pos[..., 1]
    img = T.tela(pz, pos, nor, den, sem=81 if delante else 83, base="#28395c", sucio=0.0)
    rgb = img[..., :3]
    anc = np.vectorize(_ancho_sobreveste)(y)
    cen = np.abs(x) > anc - 0.3
    oro = T.col(ORO) * (0.75 + 0.35 * T.ruido3(pos, 0.5, 85, 3))[..., None]
    rgb[cen] = oro[cen]
    linea = (np.abs(np.abs(x) - (anc - 0.3)) < 0.04)
    rgb[linea] *= 0.6
    if delante:
        em = _emblema(pos, (0.0, 22.15), 2.9)
        rgb[em] = oro[em] * 0.95
        from scipy import ndimage
        bord = ndimage.binary_dilation(em, iterations=1) & ~em
        rgb[bord] *= 0.55
    gast = np.clip((T.ruido3(pos, 1.6, 87, 3) - 0.55) * 2.5, 0, 1)
    rgb[:] = rgb * (1 + 0.22 * gast[..., None])
    san = np.clip((T.ruido3(pos, 0.9, 89, 4) - 0.68) * 4, 0, 1)
    rgb[:] = rgb * (1 - 0.55 * san[..., None]) + T.col("#3a1512") * 0.55 * san[..., None]
    img[..., :3] = rgb
    agu = (T.ruido3(pos, 0.45, 91, 2) > 0.83) & ~cen
    img[agu, 3] = 0
    return img


def pintar_faldon(pz, pos, nor, den):
    forro = pz.op.get("forro")
    delante = pz.op.get("delante")
    h, w = pos.shape[:2]
    x, y = pos[..., 0], pos[..., 1]
    img = T.tela(pz, pos, nor, den, sem=91 if delante else 95, base="#1d2333" if forro else "#28395c", sucio=0.9)
    rgb = img[..., :3]
    pl = 1 + 0.12 * np.sin(2 * math.pi * x / 1.32 + (3 if delante else 7) + 1.2) * np.clip((16.5 - y) / 5.0, 0, 1)
    rgb[:] = rgb * pl[..., None]
    a, corte = T.borde_roto(h, w, 93 if delante else 97, hondo=14.0)
    if forro:
        # el forro: el mismo borde que la cara de fuera (las columnas al reves)
        a = a[:, ::-1]
        corte = corte[::-1]
    else:
        anc = np.vectorize(_ancho_faldon)(y)
        Yg = np.mgrid[0:h, 0:w][0] + 0.5
        cen = (np.abs(x) > anc - 0.3) | ((Yg > corte[None, :] - 7) & (Yg < corte[None, :] - 2))
        oro = T.col(ORO) * (0.7 + 0.35 * T.ruido3(pos, 0.5, 99, 3))[..., None]
        sucio = np.clip((12.5 - y) / 5.0, 0, 1)[..., None]
        oro = oro * (1 - 0.55 * sucio) + T.col("#3d3026") * 0.55 * sucio
        rgb[cen] = oro[cen]
    img[..., :3] = rgb
    img[..., 3] = a
    return img


def pintar_cinturon(pz, pos, nor, den):
    img = T.cuero(pz, pos, nor, den, sem=101, base="#3a2618")
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w]
    cos = ((Yg == 1) | (Yg == h - 2)) & (Xg % 3 == 0)
    img[cos, :3] = T.col("#8a7a5c")
    return img


def pintar_hebilla(pz, pos, nor, den):
    return T.acero(pz, pos, nor, den, sem=111, base="#6a6458", oxido=0.2, golpes=0.2)


def pintar_bolsa(pz, pos, nor, den):
    return T.cuero(pz, pos, nor, den, sem=113, base="#4a3324", gastado=0.6)


# ------------------------------------------------------------------ todo junto

def hacer(con=("capacete", "nasal")):
    ps = piezas(con)
    for p in ps:
        p.normales()
    alto = M.empaquetar(ps, 512)
    tex = M.pintar_atlas(ps, 512, alto)
    return ps, tex


def guardar():
    esq = esqueleto()
    ps, tex = hacer()
    nombres = [h.nombre for h in esq.huesos]
    var = {"huesos": [{"n": h.nombre, "padre": esq.i[h.padre] if h.padre else -1, "pivote": [round(float(v), 4) for v in h.pivote]}
                      for h in esq.huesos],
           "partes": M.a_json(ps, nombres, tex.shape[1], tex.shape[0]),
           "manos": {"d": [-MUNECA[0], 13.5, MUNECA[2]], "i": [MUNECA[0], 13.5, MUNECA[2]]},
           "agarres": {"d": [-MUNECA[0], MUNECA[1] + AGARRE[1], MUNECA[2]], "i": [MUNECA[0], MUNECA[1] + AGARRE[1], MUNECA[2]]}}
    d = {"formato": 2, "textura": [tex.shape[1], tex.shape[0]], "escala": 1 / 16.0, "variantes": {"base": var}}
    ruta = os.path.join(ASSETS, "cuerpos", "soldado_hueco.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    Image.fromarray(tex, "RGBA").save(os.path.join(ASSETS, "textures", "entity", "soldado_hueco.png"), optimize=True)
    n = sum(len(p.P) for p in ps)
    print("soldado hueco: %d piezas, %d puntos, %d caras, textura %dx%d -> %s" % (
        len(ps), n, sum(len(p.caras) for p in ps), tex.shape[1], tex.shape[0], os.path.relpath(ruta, RAIZ)))


CAMARAS = {"frente": ((0.25, 1.35, 2.9), (0, 1.0, 0), 36), "lado": ((-3.0, 1.3, 0.2), (0, 1.0, 0), 36),
           "tres_cuartos": ((-2.0, 1.55, 2.3), (0, 1.05, 0), 36), "espalda": ((0.9, 1.5, -2.8), (0, 1.0, 0), 36),
           "cara": ((0.25, 1.83, 1.25), (0, 1.77, 0.05), 20)}


def vistas(carpeta, pose=None, nombre="hueco", con=("capacete",), noche=False, camaras=None):
    import vista_malla as V
    os.makedirs(carpeta, exist_ok=True)
    esq = esqueleto()
    ps, tex = hacer(con)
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
        vistas(sys.argv[sys.argv.index("--vistas") + 1])
    else:
        guardar()
