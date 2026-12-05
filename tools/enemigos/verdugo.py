"""El verdugo (parte 13f1; el formulario de los enemigos de la Ciudad Portuaria: "verdugos y carceleros", "los verdugos hacen
sangrar"): el de las mazmorras del castillo, la sala del verdugo con su picota. Hueco como los soldados (los ojos que arden en la
sombra), pero grande y pesado: el pecho y los brazos desnudos (fuertes y con tripa, la piel muerta y gris, con cicatrices,
heridas cosidas y sangre), la capucha de verdugo en punta que le tapa la cabeza (dos agujeros para los ojos, por donde se ven
arder) con su esclavina rota sobre los hombros, las correas de cuero cruzadas en aspa por el pecho y la espalda con su argolla,
el cinturon ancho con la hebilla de hierro y la soga enrollada a la espalda, el mandil de cuero hasta debajo de la rodilla (lleno
de sangre: lo mueve el juego como los faldones del soldado), los brazales de cuero tachonados, los calzones y las botas.

El esqueleto es el del soldado (los mismos huesos y en el mismo orden: valen sus herramientas, lo que le pasa, su muerte en ceniza
y los criticos que recibe). Dos texturas: la capucha negra (`verdugo`) y la roja (`verdugo_rojo`). Sus armas (de
`tools/combate/armas3d.py`): el hacha de verdugo y la espada de verdugo, a dos manos.

    python3 tools/enemigos/verdugo.py               # cuerpos/verdugo.json y sus dos texturas
    python3 tools/enemigos/verdugo.py --vistas DIR  # dibujos sin el juego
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
NOMBRE = "verdugo"
ATLAS = 512
_interp, _seccion_y = H._interp, H._seccion_y

# los colores de cada textura: la capucha, los calzones, el cuero
PALETAS = {
    "negro": {"capucha": "#1f1c1c", "calzon": "#2e2823", "cuero": "#3c2a1c", "sufijo": ""},
    "rojo": {"capucha": "#4a1414", "calzon": "#2b2622", "cuero": "#3a281b", "sufijo": "_rojo"},
}
PAL = PALETAS["negro"]          # (la pone `hacer`)


def esqueleto():
    """El del soldado (el mandil cuelga de los huesos de sus faldones de delante)."""
    return H.esqueleto()


def suave(s):
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3 - 2 * s)


def _g(x, s):
    return np.exp(-(np.asarray(x, float) / s) ** 2)


# ------------------------------------------------------------------ el tronco (grande, fuerte y con tripa)

# y, medio ancho, delante, detras, lo cuadrada que es, el centro en z
TRONCO = [(25.5, 2.6, 1.25, 1.6, 2.3, -0.3), (25.0, 3.8, 1.62, 1.98, 2.5, -0.28), (24.3, 4.0, 2.1, 2.25, 2.6, -0.24),
          (23.4, 3.78, 2.42, 2.3, 2.45, -0.18), (22.5, 3.58, 2.5, 2.24, 2.4, -0.12), (21.6, 3.42, 2.45, 2.14, 2.3, -0.06),
          (20.6, 3.32, 2.62, 2.04, 2.25, -0.02), (19.6, 3.28, 2.84, 1.98, 2.25, 0.02), (18.8, 3.26, 2.88, 1.98, 2.25, 0.04),
          (17.8, 3.28, 2.66, 2.02, 2.25, 0.04), (16.8, 3.32, 2.3, 2.1, 2.3, 0.0), (15.6, 3.36, 2.12, 2.16, 2.3, -0.04)]


def tronco(y):
    return tuple(_interp(TRONCO, y, k) for k in range(1, 6))


def anatomia(x, y, lado):
    """Lo que sale (+) o se mete (-) la piel del tronco desde su forma (pixeles): delante, los pectorales con su pliegue de abajo,
    el canal del esternon, el ombligo y los michelines de los lados; detras, el canal de la columna y los omoplatos."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    ax = np.abs(x)
    if lado > 0:
        pec = 0.3 * _g(ax - 1.5, 1.0) * suave((y - 21.75) / 0.6) * _g(np.maximum(y - 23.1, 0.0), 1.0)
        pec = pec - 0.07 * _g(y - 21.55, 0.22) * _g(ax - 1.5, 1.1)          # el pliegue de debajo
        est = -0.12 * _g(x, 0.3) * suave((y - 21.6) / 0.5) * suave((24.6 - y) / 0.5)
        omb = -0.16 * _g(x, 0.13) * _g(y - 19.55, 0.13)
        mic = 0.1 * _g(ax - 3.0, 0.6) * _g(y - 18.3, 0.7)
        return pec + est + omb + mic
    col = -0.13 * _g(x, 0.3) * suave((24.8 - y) / 0.8)
    omo = 0.17 * _g(ax - 1.9, 0.85) * _g(y - 22.9, 0.95)
    lum = 0.06 * _g(ax - 0.9, 0.45) * _g(y - 18.0, 1.2)
    return col + omo + lum


def frente(x, y, lado=1):
    """La z de la piel del tronco en (x, y), delante (lado 1) o detras (-1), con la anatomia."""
    rx, zf, zb, e, zc = tronco(y)
    r = zf if lado > 0 else zb
    a = min(1.0, abs(x) / rx)
    z = zc + lado * r * max(0.0, 1 - a ** e) ** (1.0 / e)
    return z + lado * float(anatomia(x, y, lado)) * min(1.0, (1 - a) * 4)


def pesos_tronco(p, k=None):
    return H.pesos_tronco(p, k)


def pieza_tronco():
    """El tronco desnudo: los hombros (bajo la esclavina de la capucha), el pecho, la tripa y la espalda con su anatomia."""
    pz = M.Pieza("tronco", 18.0 * D, 9.0 * D, pintor=pintar_piel, parte="cuerpo", piel="tronco")
    secs = []
    for y in np.arange(25.5, 17.65, -0.3):
        rx, zf, zb, e, zc = tronco(y)

        def desp(th, p, y=y, zc=zc, zf=zf, zb=zb):
            lado = 1 if p[2] >= zc else -1
            r = zf if lado > 0 else zb
            a = float(np.clip(abs(p[2] - zc) / r, 0, 1))
            d = float(anatomia(p[0], y, lado)) * min(1.0, a * 1.6)
            q = np.array([p[0], 0.0, p[2] - zc])
            n = np.linalg.norm(q)
            if n < 1e-6:
                return p
            return p + q / n * d
        secs.append(((0.0, y, zc), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), M.superelipse(rx, rx, zf, zb, e), desp))
    M.tubo(pz, secs, 36, pesos_tronco, th0=0.0)
    return pz


# ------------------------------------------------------------------ los brazos desnudos (fuertes)

BRAZO = [(25.35, 1.1, 1.12, 1.08), (24.6, 1.3, 1.24, 1.2), (23.6, 1.24, 1.24, 1.16), (22.4, 1.14, 1.32, 1.12),
         (21.2, 1.08, 1.16, 1.06), (20.2, 1.03, 1.04, 1.02), (19.6, 1.0, 1.0, 1.0)]      # y, medio ancho, delante, detras


def pieza_brazo(lado):
    """El brazo del hombro al codo: el deltoides arriba y el biceps (delante)."""
    s = -1 if lado == "d" else 1
    pz = M.Pieza("brazo_" + lado, 8.0 * D, 6.0 * D, pintor=pintar_piel, parte="cuerpo", piel="brazo")
    secs = []
    for y in np.linspace(25.35, 19.6, 14):
        rx, rzf, rzb = (_interp(BRAZO, y, k) for k in (1, 2, 3))
        cz = float(np.interp(y, [19.6, 25.35], [-0.35, -0.3]))
        secs.append(_seccion_y(y, rx, rx, rzf, rzb, 2.0, cx=s * H._brazo_x(y), cz=cz))
    M.tubo(pz, secs, 16, H.pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


ANTEBRAZO = [(20.75, 1.02), (19.9, 1.04), (19.35, 1.0), (18.6, 1.04), (17.4, 0.96), (16.2, 0.82), (15.4, 0.72), (15.2, 0.74),
             (14.98, 0.7), (14.9, 0.55)]


def pieza_antebrazo(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("antebrazo_" + lado, 6.6 * D, 6.2 * D, pintor=pintar_piel, parte="cuerpo", piel="antebrazo")
    secs = []
    for y in [20.75, 20.3, 19.9, 19.6, 19.35, 19.0, 18.6, 18.0, 17.4, 16.8, 16.2, 15.8, 15.4, 15.2, 14.98, 14.9]:
        r = _interp(ANTEBRAZO, y, 1)
        cx, cz = H._antebrazo(y)
        secs.append(_seccion_y(y, r, r, r * 1.05, r * 1.05, 2.0, cx=s * cx, cz=cz))
    M.tubo(pz, secs, 14, H.pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_brazal(lado):
    """El brazal de cuero tachonado (del medio del antebrazo a la muneca)."""
    s = -1 if lado == "d" else 1
    pz = M.Pieza("brazal_" + lado, 7.0 * D, 3.2 * D, pintor=pintar_brazal, parte="cuerpo")
    secs = []
    for y in (18.4, 18.2, 17.4, 16.6, 15.8, 15.45, 15.3):
        r = _interp(ANTEBRAZO, y, 1) + (0.13 if 15.4 < y < 18.3 else 0.08)
        cx, cz = H._antebrazo(y)
        secs.append(_seccion_y(y, r, r, r * 1.05, r * 1.05, 2.0, cx=s * cx, cz=cz))
    M.tubo(pz, secs, 14, H.pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_mano(lado, piel="mano"):
    """El puno (como el del soldado, algo mas grande: cerrado sobre lo que lleva) y el pulgar, de piel."""
    s = -1 if lado == "d" else 1
    cx, cz = s * H.MUNECA[0], H.MUNECA[2]
    pz = M.Pieza("mano_" + lado, 4.6 * D, 2.6 * D, pintor=pintar_piel, parte="cuerpo", piel=piel)
    tabla = [(14.98, 0.48, 0.56, 0.0), (14.6, 0.52, 0.66, 0.0), (14.1, 0.56, 0.72, -0.02), (13.6, 0.62, 0.76, -0.06),
             (13.15, 0.58, 0.73, -0.05), (12.9, 0.46, 0.64, -0.02), (12.72, 0.24, 0.44, 0.0)]
    secs = []
    for y in [14.98, 14.6, 14.1, 13.6, 13.15, 12.9, 12.72]:
        rx, rz = _interp(tabla, y, 1), _interp(tabla, y, 2)
        dx = _interp(tabla, y, 3) * (-s)
        secs.append(_seccion_y(y, rx, rx, rz, rz, 2.6, cx=cx + dx, cz=cz))
    M.tubo(pz, secs, 12, lambda p, k: ("mano_" + lado, "mano_" + lado, 1.0) if p[1] < 14.7
           else ("mano_" + lado, "antebrazo_" + lado, 0.7), th0=0.0, tapa_fin=True)
    pu = M.Pieza("pulgar_" + lado, 1.8 * D, 1.3 * D, pintor=pintar_piel, parte="cuerpo", piel=piel)
    a = np.array([s * H.MUNECA[0] - s * 0.46, 14.25, 0.2 + H.MUNECA[2] + 0.24])
    b = np.array([s * H.MUNECA[0] - s * 0.55, 13.58, 0.66 + H.MUNECA[2] + 0.24])
    secs = []
    for f in np.linspace(0, 1, 6):
        c = a + (b - a) * f
        t = (b - a) / np.linalg.norm(b - a)
        e1, e2 = M.marco(t, (s, 0, 0))
        r = 0.26 - 0.06 * f
        secs.append((c, e1, e2, M.superelipse(r, r, r, r)))
    M.tubo(pu, secs, 8, lambda p, k: ("mano_" + lado, "mano_" + lado, 1.0), tapa_fin=True)
    return [pz, pu]


# ------------------------------------------------------------------ los calzones y las botas

def pieza_asiento():
    """Lo de arriba de los calzones (de la cintura a la entrepierna, cerrado por abajo): tapa donde se juntan las piernas."""
    pz = M.Pieza("asiento", 18.0 * D, 4.4 * D, pintor=pintar_calzon, parte="cuerpo", asiento=True)
    secs = []
    tabla = [(19.3, 0.12), (18.8, 0.1), (17.8, 0.1), (16.8, 0.1), (16.0, 0.12)]
    for y in (19.3, 18.8, 18.3, 17.8, 17.3, 16.8, 16.3, 15.8, 15.4, 15.0, 14.75):
        if y >= 15.6:
            rx, zf, zb, e, zc = tronco(y)
            g = _interp(tabla, max(y, 16.0), 1)
            rx, zf, zb = rx + g, zf + g, zb + g
        else:
            f = (15.6 - y) / 0.85
            rx = 3.48 - 1.0 * f ** 1.4
            zf = 2.24 - 0.75 * f ** 1.4
            zb = 2.36 - 0.6 * f ** 1.4
            e, zc = 2.3, -0.06
        secs.append(_seccion_y(y, rx, rx, zf, zb, e, cz=zc))

    def pesos(p, k):
        if p[1] > 16.0:
            return H.pesos_tronco(p)
        lado = "i" if p[0] > 0 else "d"
        return ("cadera", "muslo_" + lado, 0.75 + 0.25 * M.suave((p[1] - 14.8) / 1.2))
    M.tubo(pz, secs, 32, pesos, th0=0.0, tapa_fin=True)
    return pz


PIERNA = [(16.3, 1.62, 1.7, 0.15), (15.0, 1.6, 1.68, 0.15), (13.0, 1.46, 1.54, 0.17), (11.0, 1.28, 1.34, 0.18),
          (9.5, 1.1, 1.16, 0.2), (8.6, 1.02, 1.08, 0.22), (7.8, 1.04, 1.12, 0.12), (6.4, 1.04, 1.12, 0.1), (5.6, 0.98, 1.06, 0.12)]


def pieza_pierna(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("calzon_" + lado, 9.6 * D, 10.8 * D, pintor=pintar_calzon, parte="cuerpo")
    secs = []
    for y in np.linspace(16.3, 5.6, 16):
        rx, rz, cz = _interp(PIERNA, y, 1), _interp(PIERNA, y, 2), _interp(PIERNA, y, 3)
        cx = s * float(np.interp(y, [8.3, 15.8], [1.8, 1.78]))
        zb = rz * (1.1 if y < 8.0 else 1.0)
        secs.append(_seccion_y(y, rx, rx, rz, zb, 2.0, cx=cx, cz=cz))
    M.tubo(pz, secs, 16, H.pesos_pierna(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_bota(lado):
    out = H.pieza_bota(lado)
    for p in out:
        p.pintor = pintar_bota
    return out


# ------------------------------------------------------------------ la capucha de verdugo

# (y, medio ancho, delante, detras, centro en z, lo cuadrada): de la punta (algo echada atras) a la esclavina sobre los hombros
CAPUCHA = [(33.05, 0.04, 0.04, 0.04, -0.95, 2.0), (32.7, 0.42, 0.42, 0.46, -0.74, 2.0), (32.2, 0.92, 0.95, 1.0, -0.45, 2.0),
           (31.6, 1.42, 1.5, 1.6, -0.15, 2.1), (31.0, 1.78, 1.96, 2.04, 0.08, 2.2), (30.4, 1.98, 2.2, 2.3, 0.16, 2.3),
           (29.6, 2.05, 2.3, 2.38, 0.18, 2.35), (28.8, 2.06, 2.32, 2.38, 0.15, 2.4), (28.0, 2.0, 2.28, 2.3, 0.12, 2.4),
           (27.4, 1.84, 2.2, 2.16, 0.06, 2.3), (26.95, 1.7, 2.02, 1.98, 0.0, 2.2), (26.6, 1.74, 1.86, 2.0, -0.08, 2.2),
           (26.2, 2.1, 1.92, 2.14, -0.15, 2.3), (25.85, 2.9, 2.2, 2.34, -0.2, 2.45), (25.4, 3.8, 2.5, 2.56, -0.25, 2.6),
           (24.75, 4.42, 2.72, 2.74, -0.25, 2.7), (24.05, 4.66, 2.84, 2.84, -0.25, 2.7), (23.4, 4.76, 2.9, 2.9, -0.25, 2.7),
           (22.9, 4.8, 2.94, 2.94, -0.25, 2.7)]
OJO_X, OJO_Y = 0.6, 28.88          # los agujeros de los ojos (y los ojos que arden detras)
ESCLAVINA_Y = 23.3                  # mas o menos donde se acaba (el borde roto, en la textura)


def _capucha(y, i):
    return _interp(CAPUCHA, y, i)


def nariz(x, y):
    """Lo que abulta la nariz bajo la tela (delante)."""
    t = np.clip((29.0 - np.asarray(y, float)) / 1.0, 0, 1)
    return 0.16 * _g(x, 0.22 + 0.12 * t) * t * suave((np.asarray(y, float) - 27.85) / 0.25)


def frente_capucha(x, y):
    rx, zf, zb, zc, e = (_capucha(y, i) for i in (1, 2, 3, 4, 5))
    a = min(1.0, abs(x) / rx)
    return zc + zf * max(0.0, 1 - a ** e) ** (1.0 / e) + float(nariz(x, y))


def pesos_capucha(p, k=None):
    return H.pesos_cabeza(p, k)


YS_CAPUCHA = [33.05, 32.9, 32.7, 32.45, 32.2, 31.9, 31.6, 31.3, 31.0, 30.7, 30.4, 30.0, 29.6, 29.2, 28.8, 28.4, 28.0, 27.7,
              27.4, 27.15, 26.95, 26.75, 26.6, 26.4, 26.2, 26.0, 25.85, 25.6, 25.4, 25.1, 24.75, 24.4, 24.05, 23.7, 23.4,
              23.15, 22.9]


def pieza_capucha():
    pz = M.Pieza("capucha", 24.0 * D, 11.0 * D, pintor=pintar_capucha, parte="cuerpo")
    secs = []
    for y in YS_CAPUCHA:
        rx, zf, zb, zc, e = (_capucha(y, i) for i in (1, 2, 3, 4, 5))

        def desp(th, p, y=y, zc=zc):
            if p[2] <= zc:
                return p
            return p + np.array([0.0, 0.0, float(nariz(p[0], y))])
        secs.append(((0.0, y, zc), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), M.superelipse(rx, rx, zf, zb, e), desp))
    M.tubo(pz, secs, 30, pesos_capucha, th0=-math.pi / 2)
    return pz


def pieza_forro():
    """El forro de la capucha (por dentro, oscuro: lo que se ve por los agujeros de los ojos)."""
    pz = M.Pieza("forro", 7.0 * D, 2.4 * D, pintor=pintar_forro, parte="cuerpo")
    secs = []
    for y in (31.6, 31.0, 30.4, 29.6, 28.8, 28.0, 27.4, 26.95, 26.6):
        rx, zf, zb, zc, e = (_capucha(y, i) for i in (1, 2, 3, 4, 5))
        g = 0.08
        secs.append(_seccion_y(y, rx - g, rx - g, zf - g, zb - g, e, cz=zc))
    M.tubo(pz, secs, 22, pesos_capucha, th0=-math.pi / 2, invertir=True, tapa_ini=True)
    return pz


def ojo(lado):
    x = lado * OJO_X
    return np.array([x, OJO_Y, frente_capucha(x, OJO_Y)])


def pieza_ojos():
    """Los ojos que arden detras de los agujeros (a plena luz, un poco por dentro) y su halo por fuera, sobre la tela (se suma:
    de noche se ve el resplandor alrededor de los agujeros)."""
    ojos = M.Pieza("ojos", 2.0 * D, 1.0 * D, pintor=pintar_ojos, parte="ojos", modo="brilla")
    halo = M.Pieza("halo", 2.0 * D, 1.0 * D, pintor=pintar_halo, parte="halo", modo="suma")
    for pz, an, al, dz in ((ojos, 0.2, 0.11, -0.12), (halo, 0.5, 0.34, 0.14)):
        for k, lado in enumerate((-1, 1)):
            c = ojo(lado) + np.array([0.0, 0.0, dz])
            inc = 0.18 * lado if pz is ojos else 0.0
            pts = [c + np.array([dx, dy + inc * dx, 0.0]) for (dx, dy) in ((-an, -al), (an, -al), (an, al), (-an, al))]
            u0 = 0.0 if k == 0 else 0.5
            ids = [pz.punto(pts[i], ((u0 + (0.0, 0.5, 0.5, 0.0)[i]) * pz.w, (1.0, 1.0, 0.0, 0.0)[i] * pz.h),
                            ("cabeza", "cabeza", 1.0)) for i in range(4)]
            pz.cara(*ids)
    return [ojos, halo]


# ------------------------------------------------------------------ el mandil, las correas, el cinturon y la soga

MANDIL_ARRIBA, MANDIL_ABAJO = 19.05, 7.3


def _ancho_mandil(y):
    return 2.95 + 0.5 * (MANDIL_ARRIBA - y) / (MANDIL_ARRIBA - MANDIL_ABAJO)


def pieza_mandil():
    """El mandil de cuero (del cinturon a debajo de la rodilla, por las dos caras): cada columna cuelga a plomo de donde la ata el
    cinturon, sobre la tripa (los de los lados, mas atras), y se va un poco hacia fuera abajo; lo mueven los huesos de los
    faldones de delante del soldado (como una tela)."""
    out = []
    nf, nc = 16, 13
    ys = np.linspace(MANDIL_ARRIBA, MANDIL_ABAJO, nf)
    for cara, sentido in (("fuera", 1), ("dentro", -1)):
        pz = M.Pieza("mandil_" + cara, 7.2 * D, 11.8 * D, pintor=pintar_mandil, parte="cuerpo", forro=sentido < 0)
        rej = []
        for y in ys:
            ancho = _ancho_mandil(y)
            xs = np.linspace(-ancho, ancho, nc) * sentido
            fila = []
            for x in xs:
                x_arriba = x * _ancho_mandil(MANDIL_ARRIBA) / ancho
                z_arriba = max(frente(x_arriba, MANDIL_ARRIBA, 1), frente(x_arriba, 18.6, 1)) + 0.3
                # (baja a plomo; lo de abajo se aparta algo de las piernas y se mete un poco por los lados)
                f = (MANDIL_ARRIBA - y) / (MANDIL_ARRIBA - MANDIL_ABAJO)
                z = z_arriba - 0.18 * f - 0.08 * (abs(x) / ancho) ** 2 * f
                z = max(z, 1.9 + 0.5 * (1 - (abs(x) / ancho) ** 2))
                fila.append((x, y, z - (0.03 if sentido < 0 else 0.0)))
            rej.append(fila)
        M.lamina(pz, np.array(rej), H.pesos_faldon("faldon_d"))
        out.append(pz)
    return out


def pieza_cinturon():
    """El cinturon ancho de cuero (con la hebilla grande de hierro), las dos argollas de los lados donde se atan las correas y la
    soga del verdugo enrollada a la espalda."""
    pz = M.Pieza("cinturon", 20.0 * D, 1.4 * D, pintor=pintar_cinturon, parte="cuerpo")
    secs = []
    for y, g in ((19.48, 0.3), (19.38, 0.38), (18.32, 0.38), (18.22, 0.3)):
        rx, zf, zb, e, zc = tronco(y)
        secs.append(_seccion_y(y, rx + g + 0.12, rx + g + 0.12, zf + g + 0.12, zb + g + 0.1, e, cz=zc))
    M.tubo(pz, secs, 36, pesos_tronco, th0=0.0)
    heb = M.Pieza("hebilla", 2.2 * D, 1.6 * D, pintor=pintar_hierro, parte="cuerpo")
    z0 = frente(0.0, 18.85, 1) + 0.62
    secs = []
    for y in (19.62, 19.5, 18.2, 18.08):
        a = 0.62 if 18.15 < y < 19.55 else 0.52
        secs.append(((0.0, y, z0), (1.0, 0, 0), (0, 0, 1), M.superelipse(a, a, 0.1, 0.1, 4.0)))
    M.tubo(heb, secs, 12, pesos_tronco, tapa_ini=True, tapa_fin=True)
    argollas = M.Pieza("argollas", 4.0 * D, 1.0 * D, pintor=pintar_hierro, parte="cuerpo")
    for c in ARGOLLAS:
        _aro(argollas, c, 0.34, 0.07, pesos_tronco, plano="xy")
    soga = M.Pieza("soga", 10.0 * D, 1.0 * D, pintor=pintar_soga, parte="cuerpo")
    for k in range(4):
        c = np.array([-1.55 + 0.1 * k, 16.95 - 0.08 * k, frente(-1.6, 17.3, -1) - 0.42 - 0.14 * k])
        _aro(soga, c, 1.02 - 0.03 * k, 0.19, lambda p, kk: ("cadera", "cadera", 1.0), plano="xy", u0=k / 4, u1=(k + 1) / 4)
    return [pz, heb, argollas, soga]


def _aro(pz, c, r, grueso, huesos, plano="xz", n=20, lados=6, u0=0.0, u1=1.0):
    """Un aro (de `grueso` de radio) de radio r alrededor de c, en el plano `plano` (de frente: "xy"; tumbado: "xz")."""
    c = np.asarray(c, float)
    i, j = {"x": 0, "y": 1, "z": 2}[plano[0]], {"x": 0, "y": 1, "z": 2}[plano[1]]
    eje = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        p = c.copy()
        p[i] += r * math.cos(a)
        p[j] += r * math.sin(a)
        eje.append(p)
    normal = np.zeros(3)
    normal[3 - i - j] = 1.0
    secs = []
    for k in range(n + 1):
        t = eje[(k + 1) % n] - eje[(k - 1) % n]
        e1, e2 = M.marco(t, normal)
        secs.append((eje[k], e1, e2, M.superelipse(grueso, grueso, grueso, grueso)))
    M.tubo(pz, secs, lados, huesos, u0=u0, u1=u1)


# las argollas de las correas: la del pecho (donde se cruzan), la de la espalda y las dos del cinturon (delante, a los lados)
CRUCE_Y = 22.15
ARGOLLAS = []


def _correa(nombre, tramos, ancho=0.32):
    """Una correa sobre la piel (o sobre algo: `+ encima`) por los puntos (x, y, lado) de `tramos`: una tira que sigue el tronco."""
    pz = M.Pieza(nombre, 1.4 * D, 14.0 * D, pintor=pintar_correa, parte="cuerpo")
    puntos = []
    for (xa, ya, la), (xb, yb, lb) in zip(tramos, tramos[1:]):
        for f in np.linspace(0.0, 1.0, 10, endpoint=False):
            puntos.append((xa + (xb - xa) * f, ya + (yb - ya) * f, la))
    puntos.append(tramos[-1])
    filas = []
    for k, (x, y, lado) in enumerate(puntos):
        # la direccion de la correa (en x-y) y su lado
        a = puntos[max(0, k - 1)]
        b = puntos[min(len(puntos) - 1, k + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1.0
        px, py = -dy / l, dx / l
        fila = []
        for o in (-ancho, ancho):
            xx, yy = x + o * px, y + o * py
            z = frente(xx, yy, lado) + lado * 0.07
            fila.append((xx, yy, z))
        filas.append(fila if lado > 0 else fila[::-1])
    M.lamina(pz, np.array(filas), lambda p, f, c: pesos_tronco(p))
    return pz


def piezas_correas():
    """Las correas cruzadas en aspa por el pecho y por la espalda (de los hombros a los lados del cinturon) con su argolla en el
    cruce."""
    ARGOLLAS.clear()
    out = []
    for nombre, (x0, x1) in (("correa_a", (-2.55, 2.2)), ("correa_b", (2.55, -2.2))):
        delante = [(x0, 19.55, 1), (x0 * 0.62, 20.8, 1), (0.0, CRUCE_Y, 1), (x1 * 0.6, 23.6, 1), (x1, 25.05, 1)]
        detras = [(x1, 25.05, -1), (x1 * 0.6, 23.6, -1), (0.0, CRUCE_Y + 0.3, -1), (x0 * 0.62, 20.8, -1), (x0, 19.55, -1)]
        out.append(_correa(nombre + "_d", delante))
        out.append(_correa(nombre + "_t", detras))
    ARGOLLAS.append((0.0, CRUCE_Y, frente(0.0, CRUCE_Y, 1) + 0.15))
    ARGOLLAS.append((0.0, CRUCE_Y + 0.3, frente(0.0, CRUCE_Y + 0.3, -1) - 0.15))
    return out


# ------------------------------------------------------------------ todo junto

def piezas():
    ps = [pieza_tronco(), pieza_asiento()]
    for lado in ("d", "i"):
        ps += [pieza_brazo(lado), pieza_antebrazo(lado), pieza_brazal(lado), pieza_pierna(lado)]
        ps += pieza_mano(lado)
        ps += pieza_bota(lado)
    ps += [pieza_capucha(), pieza_forro()]
    ps += pieza_ojos()
    ps += piezas_correas()
    ps += pieza_cinturon()
    ps += pieza_mandil()
    # (las argollas: las del cruce, en el plano del pecho)
    return ps


# ------------------------------------------------------------------ los pintores

def _cicatrices(pos, nor, sem, cuantas=0.5):
    """Las cicatrices (rayas claras con su borde rosado) y las heridas cosidas (la raya oscura con las puntadas de traves) en el
    plano de lo que mira cada texel. Devuelve (cicatriz, borde, herida, puntadas)."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    lado = np.abs(nor[..., 0]) > np.abs(nor[..., 2])
    u = np.where(lado, z, x)
    v = y
    cic = np.zeros(x.shape, bool)
    bor = np.zeros(x.shape, bool)
    her = np.zeros(x.shape, bool)
    pun = np.zeros(x.shape, bool)
    rng = np.random.default_rng(sem)
    for k in range(int(14 * cuantas) + 1):
        cu, cv = rng.uniform(-3.5, 3.5), rng.uniform(13.0, 25.0)
        ang = rng.uniform(-1.2, 1.2)
        largo = rng.uniform(0.6, 1.6)
        ca, sa = math.cos(ang), math.sin(ang)
        du, dv = u - cu, v - cv
        a = du * ca + dv * sa
        b = -du * sa + dv * ca
        b = b - 0.06 * np.sin(a * 5.0 + k)
        dentro = np.abs(a) < largo
        cosida = k % 3 == 0
        if cosida:
            her |= dentro & (np.abs(b) < 0.035)
            pun |= dentro & (np.abs(b) < 0.12) & (np.abs(((a / 0.16) % 1.0) - 0.5) < 0.12)
        else:
            cic |= dentro & (np.abs(b) < 0.045 * (1 - (a / largo) ** 2) + 0.012)
            bor |= dentro & (np.abs(b) < 0.1 * (1 - (a / largo) ** 2) + 0.02)
    return cic, bor & ~cic, her, pun & ~her


def pintar_piel(pz, pos, nor, den):
    """La piel muerta del verdugo: gris y amarillenta, a manchas grandes y suaves (con algo de rojo en los nudillos, los codos y
    los hombros y frio en lo hundido), lo hundido de la anatomia mas oscuro y lo que sale mas claro, venas azuladas, vello
    oscuro en el pecho, la tripa y los antebrazos, cicatrices y heridas cosidas, mugre, hollin y mucha sangre (en las manos, los
    antebrazos, el pecho y la tripa: salpicaduras y regueros)."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    h, w = pos.shape[:2]
    cual = pz.op.get("piel")
    sem = 601 + len(pz.nombre)
    b1 = T.ruido3(pos, 2.6, 591, 3)
    b2 = T.ruido3(pos, 0.7, 593, 2)
    poro = T.azar(h, w, sem)
    t = 0.56 + 0.3 * (b1 - 0.5) + 0.12 * (b2 - 0.5) + 0.035 * (poro - 0.5)
    rgb = T.rampa(np.clip(t, 0, 1), ["#2a241f", "#463c34", "#615447", "#786a5b", "#8e806f", "#a29482"])
    # el tono: frio (gris azulado) en lo palido, calido en las manchas rojizas
    rojo = np.clip((T.ruido3(pos, 1.4, 595, 3) - 0.52) * 2.2, 0, 1) * 0.35
    if cual == "mano":
        rojo = np.maximum(rojo, 0.45 * suave((13.9 - y) / 0.6))
    rgb = rgb * (1 - rojo[..., None]) + rgb * np.array([1.12, 0.86, 0.8]) * rojo[..., None]
    frio = np.clip((0.45 - b1) * 2.5, 0, 1) * 0.4
    rgb = rgb * (1 - frio[..., None]) + rgb.mean(axis=-1, keepdims=True) * np.array([0.92, 0.97, 1.06]) * frio[..., None]
    if cual == "tronco":
        lado = np.where(z >= 0.0, 1, -1)
        an = np.where(lado > 0, anatomia(x, y, 1), anatomia(x, y, -1))
        rgb *= (1 + 1.2 * np.clip(an, -0.2, 0.3))[..., None]
        # los pezones y el ombligo
        for s in (-1, 1):
            d = np.hypot(x - s * 1.58, (y - 22.75) * 1.1)
            pez = (lado > 0) & (d < 0.16)
            rgb[pez] = rgb[pez] * (0.6 + 0.25 * (d[pez] / 0.16))[..., None] + T.col("#4a2c28") * 0.3
        omb = (lado > 0) & (np.hypot(x, y - 19.55) < 0.1)
        rgb[omb] *= 0.35
        # el vello: del pecho a la tripa (la linea del medio) y en los pectorales
        zona = (lado > 0) * (_g(x, 0.75) * suave((24.0 - y) / 1.0) * suave((y - 18.6) / 0.8)
                             + _g(np.abs(x) - 1.3, 0.6) * _g(y - 23.2, 0.6) * 0.5)
        pelo = (T.azar(h, w, 611) < 0.3 * zona) & (T.azar(h, w, 613) > 0.25)
        rgb[pelo] = rgb[pelo] * 0.5 + T.col("#1e1712") * 0.5
    elif cual == "antebrazo":
        pelo = (T.azar(h, w, 617) < 0.08) & (nor[..., 2] > -0.2)
        rgb[pelo] = rgb[pelo] * 0.55 + T.col("#1e1712") * 0.45
    # venas azuladas (en los brazos y la tripa)
    ven = np.abs(T.ruido3(pos * np.array([1.0, 0.45, 1.0]), 0.75, 621, 2) - 0.5) < 0.014
    rgb[ven] = rgb[ven] * 0.78 + T.col("#3c4652") * 0.22
    # las cicatrices y las heridas cosidas
    cic, bor, her, pun = _cicatrices(pos, nor, 631 + len(pz.nombre), 0.6 if cual == "tronco" else 0.25)
    rgb[bor] = rgb[bor] * 0.75 + T.col("#7a4a44") * 0.25
    rgb[cic] = rgb[cic] * 0.45 + T.col("#b2a290") * 0.55
    rgb[her] = T.col("#2a1210")
    rgb[pun] = T.col("#1a1410")
    # mugre y hollin
    mug = np.clip((T.ruido3(pos, 1.4, 641, 3) - 0.5) * 2.0, 0, 1)
    rgb[:] = rgb * (1 - 0.42 * mug[..., None]) + T.col("#2a2219") * 0.42 * mug[..., None]
    # la sangre: salpicaduras (manchas con gotitas) y regueros que bajan; mas en las manos y los antebrazos y en la tripa
    mas = {"mano": 1.0, "antebrazo": 0.75, "tronco": 0.5, "brazo": 0.35}.get(cual, 0.3)
    sal = np.clip((T.ruido3(pos, 0.6, 651, 4) - (0.75 - 0.14 * mas)) * 5, 0, 1)
    got = (T.ruido3(pos, 0.12, 653, 2) > 0.87 - 0.06 * mas) & (T.ruido3(pos, 0.6, 651, 4) > 0.66 - 0.12 * mas)
    reg = (np.abs(T.ruido3(pos * np.array([1.0, 0.1, 1.0]), 0.35, 657, 2) - 0.5) < 0.02 * mas) & \
        (T.ruido3(pos, 1.2, 659, 2) > 0.55)
    san = np.maximum(sal, (got | reg) * 0.85)
    vieja = T.ruido3(pos, 0.8, 661, 2) > 0.5
    col_s = np.where(vieja[..., None], T.col("#3a0d0a"), T.col("#5e100c"))
    rgb[:] = rgb * (1 - 0.85 * san[..., None]) + col_s * 0.85 * san[..., None]
    return T.rgba(rgb * T.luz_arriba(nor, 0.08)[..., None])


def pintar_brazal(pz, pos, nor, den):
    """El brazal de cuero grueso tachonado: filas de tachones de hierro (la cabeza abombada con su brillo), los bordes cosidos y
    las correas de atras con sus hebillas."""
    img = T.cuero(pz, pos, nor, den, sem=671, base=PAL["cuero"], gastado=0.6)
    rgb = img[..., :3]
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w].astype(float) + 0.5
    borde = (Yg < 3) | (Yg > h - 4)
    rgb[borde] *= 0.7
    pun = borde & ((Xg.astype(int) % 4) == 0) & ((Yg < 2) | (Yg > h - 3))
    rgb[pun] = T.col("#9a8a6a")
    # los tachones: 3 filas, cada 0,62 alrededor (por la u de la textura)
    n = max(6, int(round(w / (0.62 * D))))
    fu = (Xg / w * n) % 1.0
    for fy in (0.27, 0.52, 0.77):
        du = (fu - 0.5) * (w / n)
        dv = Yg - fy * h
        d = np.hypot(du, dv)
        tach = d < 2.0
        luz = np.clip(1.0 - ((du + 0.6) ** 2 + (dv + 0.6) ** 2) / 3.0, 0, 1)
        rgb[tach] = (T.col("#4c4c50") * (0.75 + 0.8 * luz[..., None]))[tach]
        som = (d >= 2.0) & (d < 2.7) & (dv > 0)
        rgb[som] *= 0.6
    # sangre seca
    san = np.clip((T.ruido3(pos, 0.6, 673, 3) - 0.62) * 4, 0, 1)
    rgb[:] = rgb * (1 - 0.6 * san[..., None]) + T.col("#3a0d0a") * 0.6 * san[..., None]
    img[..., :3] = rgb
    return img


def pintar_calzon(pz, pos, nor, den):
    """Los calzones de lana gruesa y oscura: el punto, las rodillas gastadas, remiendos, barro abajo y sangre."""
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w]
    punto = ((Yg % 3 == 0) * 0.6 + (((Xg + (Yg // 3)) % 2) == 0) * 0.4)
    tono = 0.84 + 0.08 * punto + 0.24 * (T.ruido3(pos, 1.5, 681, 3) - 0.5)
    rgb = T.col(PAL["calzon"]) * tono[..., None]
    rod = np.exp(-((pos[..., 1] - 8.4) / 0.9) ** 2) * (pos[..., 2] > 0.3)
    rgb = rgb * (1 + 0.3 * rod[..., None])
    # las costuras de los lados
    cos = np.abs(np.abs(pos[..., 0]) - (1.8 + 1.55)) < 0.05
    rgb[cos] *= 0.6
    barro = np.clip((7.5 - pos[..., 1]) / 3.0, 0, 1) * (0.5 + 0.6 * T.ruido3(pos, 0.9, 683, 3))
    rgb = rgb * (1 - 0.5 * barro[..., None]) + T.col("#3a2e22") * 0.5 * barro[..., None]
    san = np.clip((T.ruido3(pos, 0.7, 685, 4) - 0.7) * 4, 0, 1)
    rgb = rgb * (1 - 0.5 * san[..., None]) + T.col("#3a0d0a") * 0.5 * san[..., None]
    return T.rgba(rgb * T.luz_arriba(nor, 0.08)[..., None])


def pintar_bota(pz, pos, nor, den):
    img = H.pintar_bota(pz, pos, nor, den)
    rgb = img[..., :3]
    san = np.clip((T.ruido3(pos, 0.5, 691, 3) - 0.66) * 4, 0, 1)
    rgb[:] = rgb * (1 - 0.55 * san[..., None]) + T.col("#3a0d0a") * 0.55 * san[..., None]
    img[..., :3] = rgb
    return img


def pintar_capucha(pz, pos, nor, den):
    """La capucha de verdugo: lana basta y tiesa de mugre (negra o roja), con la trama, las costuras de los panos (del centro
    de delante y de atras, hasta la punta), los agujeros de los ojos cortados a cuchillo con el borde deshilachado, sangre que
    la ha empapado a trozos y el borde de abajo de la esclavina, roto en jirones."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    img = T.tela(pz, pos, nor, den, sem=701, base=PAL["capucha"], trama=0.12, sucio=0.0)
    rgb = img[..., :3]
    # las arrugas de la tela (bandas de luz y sombra que bajan desde la punta)
    ang = np.arctan2(z - 0.1, x)
    arr = 1 + 0.12 * np.sin(ang * 9.0 + 2.0 * T.ruido3(pos, 1.2, 703, 2)) * np.clip((31.5 - y) / 2.0, 0, 1) * (y > 25.5)
    rgb[:] = rgb * arr[..., None]
    # las costuras (delante y detras, de arriba abajo)
    cos = (np.abs(x) < 0.05) & ((z > 1.0) & (y > 29.6) | (z < -0.5))
    rgb[cos] *= 0.55
    pc = cos & ((np.floor(y / 0.17) % 2) == 0)
    rgb[pc] = rgb[pc] * 0.6 + T.col("#6a5c44") * 0.25
    # los agujeros de los ojos y su borde
    delante = nor[..., 2] > 0.3
    a = np.full(x.shape, 255.0)
    for s in (-1, 1):
        dx = x - s * OJO_X
        dy = (y - OJO_Y) - 0.18 * s * dx
        e = np.sqrt((dx / 0.27) ** 2 + (dy / 0.15) ** 2)
        hueco = delante & (e < 1.0)
        a[hueco] = 0.0
        orla = delante & (e >= 1.0) & (e < 1.45)
        rgb[orla] *= (0.55 + 0.3 * T.azar(*x.shape, 705 + s)[orla])[..., None]
    # la sangre que ha empapado la tela (mas abajo, delante) y la mugre
    san = np.clip((T.ruido3(pos, 0.9, 711, 4) - 0.64) * 3.5, 0, 1) * (0.6 + 0.4 * (z > 0))
    rgb[:] = rgb * (1 - 0.55 * san[..., None]) + T.col("#2c0907") * 0.55 * san[..., None]
    mug = np.clip((T.ruido3(pos, 1.6, 713, 3) - 0.55) * 2, 0, 1)
    rgb[:] = rgb * (1 - 0.3 * mug[..., None]) + T.col("#141110") * 0.3 * mug[..., None]
    # lo gastado donde roza (los hombros) y el polvo de arriba
    roz = np.clip((T.ruido3(pos, 1.0, 715, 3) - 0.6) * 3, 0, 1) * (y < 25.5)
    rgb[:] = rgb * (1 + 0.3 * roz[..., None])
    img[..., :3] = rgb
    # el borde de abajo: jirones
    corte = ESCLAVINA_Y + 0.45 * T.ruido3(pos * np.array([1, 0, 1]), 0.5, 717, 3) + 0.18 * (T.ruido3(pos, 0.16, 719, 2) - 0.5)
    a[y < corte] = 0.0
    img[..., 3] = a
    return img


def pintar_forro(pz, pos, nor, den):
    rgb = T.col("#0c0908") * (0.7 + 0.5 * T.ruido3(pos, 0.35, 721, 3))[..., None]
    return T.rgba(rgb)


def pintar_ojos(pz, pos, nor, den):
    """Lo que arde detras de los agujeros: brasas rojas y naranjas (a plena luz)."""
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    img = np.zeros((h, w, 4))
    for k in (0, 1):
        cx = w * (0.25 + 0.5 * k)
        dx = (X - cx) / (w * 0.25)
        dy = (Y - h / 2) / (h / 2)
        d = np.sqrt(dx ** 2 + dy ** 2)
        m = d < 1.0
        c = T.rampa(1 - d, ["#5a0c04", "#c8320a", "#ff8a24", "#ffe2a0"])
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
        r2 = dx ** 2 + dy ** 2
        g = np.clip((np.exp(-r2 * 3.0) - math.exp(-3.0)) / (1 - math.exp(-3.0)), 0, 1)
        g *= np.clip(1 - dx ** 2, 0, 1) * np.clip(1 - dy ** 2, 0, 1)
        lado = (X < w / 2) if k == 0 else (X >= w / 2)
        img[lado, 0] += 220 * g[lado]
        img[lado, 1] += 62 * g[lado]
        img[lado, 2] += 14 * g[lado]
    img[..., 3] = 255
    return img


def pintar_mandil(pz, pos, nor, den):
    """El mandil de cuero del verdugo: grueso, grasiento, con cortes, empapado de sangre (la vieja casi negra, la fresca encima,
    regueros que bajan) y el bajo comido."""
    x, y = pos[..., 0], pos[..., 1]
    img = T.cuero(pz, pos, nor, den, sem=731, base=PAL["cuero"], gastado=0.65)
    rgb = img[..., :3]
    grasa = np.clip((T.ruido3(pos, 1.2, 733, 3) - 0.5) * 2, 0, 1)
    rgb[:] = rgb * (1 - 0.3 * grasa[..., None])
    vieja = np.clip((T.ruido3(pos, 1.0, 735, 4) - 0.42) * 2.6, 0, 1)
    rgb[:] = rgb * (1 - 0.7 * vieja[..., None]) + T.col("#260907") * 0.7 * vieja[..., None]
    fresca = np.clip((T.ruido3(pos, 0.5, 737, 4) - 0.64) * 5, 0, 1)
    rgb[:] = rgb * (1 - 0.85 * fresca[..., None]) + T.col("#5a0d09") * 0.85 * fresca[..., None]
    reg = (np.abs(T.ruido3(pos * np.array([1.0, 0.08, 1.0]), 0.3, 739, 2) - 0.5) < 0.035) & \
        (T.ruido3(pos, 1.4, 741, 2) > 0.45)
    rgb[reg] = rgb[reg] * 0.2 + T.col("#4a0b08") * 0.8
    cortes = np.abs(T.ruido3(pos * np.array([3.0, 1.0, 1.0]), 0.6, 743, 2) - 0.5) < 0.012
    rgb[cortes] *= 0.45
    # el ribete cosido de los bordes de los lados
    anc = np.vectorize(_ancho_mandil)(y)
    rib = np.abs(np.abs(x) - (anc - 0.16)) < 0.04
    rgb[rib] *= 0.6
    if pz.op.get("forro"):
        rgb[:] = rgb * 0.7
    img[..., :3] = rgb
    h, w = pos.shape[:2]
    a, corte = T.borde_roto(h, w, 745, hondo=6.0, flecos=False)
    if pz.op.get("forro"):
        a = a[:, ::-1]
    img[..., 3] = a
    return img


def pintar_cinturon(pz, pos, nor, den):
    img = T.cuero(pz, pos, nor, den, sem=751, base="#2e2016", gastado=0.5)
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w]
    cos = ((Yg == 1) | (Yg == h - 2)) & (Xg % 3 == 0)
    img[cos, :3] = T.col("#8a7a5c")
    # remaches cada tanto
    rem = (np.abs(Yg - h / 2) < 1.2) & ((Xg % 24) < 2)
    img[rem, :3] = T.col("#6a6a6e")
    return img


def pintar_hierro(pz, pos, nor, den):
    img = T.acero(pz, pos, nor, den, sem=761, base="#4a4a4e", oxido=0.5, golpes=0.3)
    if pz.nombre == "hebilla":
        # la hebilla: el marco de hierro, por dentro el cuero del cinturon y el clavillo de traves
        x, y = pos[..., 0], pos[..., 1]
        dentro = (np.abs(x) < 0.4) & (np.abs(y - 18.85) < 0.5) & (nor[..., 2] > 0.5)
        img[dentro, :3] = T.col("#22170f") * (0.8 + 0.4 * T.ruido3(pos[dentro], 0.3, 763, 2))[..., None]
        borde = (np.abs(x) < 0.46) & (np.abs(y - 18.85) < 0.56) & ~dentro & (nor[..., 2] > 0.5)
        img[borde, :3] *= 0.55
        clav = dentro & (np.abs(y - 18.85) < 0.07) & (x > -0.4) & (x < 0.12)
        img[clav, :3] = T.col("#6a6a70")
    return img


def pintar_correa(pz, pos, nor, den):
    img = T.cuero(pz, pos, nor, den, sem=771, base=PAL["cuero"], gastado=0.55)
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w]
    cos = ((Xg == 0) | (Xg == w - 1)) & (Yg % 3 == 0)
    img[cos, :3] = T.col("#8a7a5c")
    san = np.clip((T.ruido3(pos, 0.6, 773, 3) - 0.6) * 4, 0, 1)
    img[..., :3] = img[..., :3] * (1 - 0.6 * san[..., None]) + T.col("#3a0d0a") * 0.6 * san[..., None]
    return img


def pintar_soga(pz, pos, nor, den):
    """La soga de canamo: las fibras retorcidas en diagonal, gastada, con sangre seca."""
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    t = ((X + Y * 2.2) / 5.0) % 1.0
    tono = 0.68 + 0.38 * np.sin(t * math.pi) + 0.12 * (T.azar(h, w, 781) - 0.5)
    rgb = T.col("#6c5a3c") * tono[..., None]
    sucio = np.clip((T.ruido3(pos, 0.6, 783, 3) - 0.5) * 2, 0, 1)
    rgb = rgb * (1 - 0.4 * sucio[..., None]) + T.col("#3a2e22") * 0.4 * sucio[..., None]
    return T.rgba(rgb * T.luz_arriba(nor, 0.1)[..., None])


# ------------------------------------------------------------------ hacer, guardar y ver

def hacer(paleta="negro"):
    global PAL
    PAL = PALETAS[paleta]
    ps = piezas()
    for p in ps:
        p.normales()
    alto = M.empaquetar(ps, ATLAS)
    tex = M.pintar_atlas(ps, ATLAS, alto)
    PAL = PALETAS["negro"]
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
    for paleta, pal in PALETAS.items():
        _, t = (ps, tex) if paleta == "negro" else hacer(paleta)
        Image.fromarray(t, "RGBA").save(os.path.join(ASSETS, "textures", "entity", NOMBRE + pal["sufijo"] + ".png"), optimize=True)
    n = sum(len(p.P) for p in ps)
    print("verdugo: %d piezas, %d puntos, %d caras, textura %dx%d -> %s" % (
        len(ps), n, sum(len(p.caras) for p in ps), tex.shape[1], tex.shape[0], os.path.relpath(ruta, RAIZ)))


CAMARAS = {"frente": ((0.25, 1.35, 2.9), (0, 1.0, 0), 36), "lado": ((-3.0, 1.3, 0.2), (0, 1.0, 0), 36),
           "tres_cuartos": ((-2.0, 1.55, 2.3), (0, 1.05, 0), 36), "espalda": ((0.9, 1.5, -2.8), (0, 1.0, 0), 36),
           "cara": ((0.3, 1.82, 1.25), (0, 1.78, 0.05), 20)}


def vistas(carpeta, pose=None, nombre="verdugo", noche=False, camaras=None, paleta="negro"):
    import vista_malla as V
    os.makedirs(carpeta, exist_ok=True)
    esq = esqueleto()
    ps, tex = hacer(paleta)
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
        vistas(carpeta, nombre="rojo", camaras=("frente", "tres_cuartos"), paleta="rojo")
        vistas(carpeta, nombre="noche", camaras=("cara", "frente"), noche=True)
    else:
        guardar()
