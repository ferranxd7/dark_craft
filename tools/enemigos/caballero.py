"""El caballero acorazado (parte 13c1): el segundo enemigo, un caballero del castillo de la Ciudad Portuaria en armadura de placas
completa (gotica, de hacia 1480) que, como los soldados, se ha quedado hueco y sigue de guardia. El mismo esqueleto que el
soldado (asi valen sus herramientas y las animaciones de lo que le pasa) con la capa (`capa_1..4`, la mueve el juego como una
tela) y la cimera de crin del capitan (`penacho_1..2`).

Por debajo, lo del soldado que asoma entre las placas (la cota de malla en los sobacos y la cintura, la falda de malla entre
las escarcelas, el gambeson en la flexura del codo y las calzas por detras de los muslos) y encima, las placas (cada una con su
grueso, `malla3d.placa`): el peto con su arista (abombado) y el espaldar, el faldar de tres lamas, las escarcelas sobre los
muslos y el culete, el gorjal de tres lamas, las hombreras grandes (la cupula, dos lamas y la bufa que guarda el cuello), los
brazales, los codales con su aleta, los guanteletes (el pune con lamas en los dedos), los quijotes, las rodilleras con su
aleta, las grebas con la pantorrilla y los escarpes de lamas. Dos yelmos: el almete (la visera en proa con la arista, la
ranura de la vista, los respiraderos a la derecha y la cresta) y el yelmo de cimera (el pan de azucar con su nervio, dos
ranuras y los respiraderos en cruz con su ribete de laton); los ojos brillan dentro, por la ranura. La capa azul (gastada y
rota por abajo, con la cenefa de oro; la del capitan, con el arbol aureo) y la cimera de crin roja del capitan.

La textura (1024 x 1024, 8 texeles por pixel como los bloques) se pinta texel a texel como la del soldado: el acero
pavonado (oscuro) con su reflejo (el cielo arriba, el horizonte que brilla y el suelo abajo), los cantos vueltos que brillan,
lo de debajo de cada lama mas oscuro y con oxido, remaches, rayas, golpes, oxido y mugre; la del capitan, ademas, con las bandas
grabadas y doradas de los cantos.

    python3 tools/enemigos/caballero.py               # cuerpos/caballero_acorazado.json y sus dos texturas
    python3 tools/enemigos/caballero.py --vistas DIR  # dibujos sin el juego
"""
import json
import math
import zlib
import os
import sys

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))
sys.path.insert(0, os.path.join(AQUI, "..", "bloques"))

import cuerpo as C  # noqa: E402
import hueco as H  # noqa: E402
import malla3d as M  # noqa: E402
import pintura as T  # noqa: E402

RAIZ = H.RAIZ
ASSETS = H.ASSETS
D = M.DENS
NOMBRE = "caballero_acorazado"
ATLAS = 1024

# los yelmos y lo demas que puede llevar (grupos de las partes de la malla)
GRUPOS = ("almete", "cimera", "capa", "penacho")


# ------------------------------------------------------------------ el esqueleto

CAPA = [(0.0, 24.1, -2.75), (0.0, 19.6, -2.9), (0.0, 15.1, -3.65), (0.0, 10.6, -3.7)]
PENACHO = [(0.0, 31.6, -1.3), (0.0, 29.6, -2.7)]


def esqueleto():
    """El del soldado (los mismos huesos, en el mismo orden) y despues la capa y la cimera."""
    e = H.esqueleto()
    hs = list(e.huesos)
    padre = "pecho"
    for k, p in enumerate(CAPA):
        hs.append(C.Hueso("capa_%d" % (k + 1), padre, p))
        padre = "capa_%d" % (k + 1)
    padre = "cabeza"
    for k, p in enumerate(PENACHO):
        hs.append(C.Hueso("penacho_%d" % (k + 1), padre, p))
        padre = "penacho_%d" % (k + 1)
    out = C.Esqueleto(hs)
    out.agarre = H.AGARRE
    return out


# ------------------------------------------------------------------ ayudas

def suave(s):
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3 - 2 * s)


def _g(x, s):
    return math.exp(-(x / s) ** 2)


def arco_seccion(cx, cz, rx, rz_f, rz_b, th, e=2.0):
    """El punto (x, z) de una seccion de superelipse a th (0 delante, +90 hacia +x)."""
    s, c = math.sin(th), math.cos(th)
    x = rx * math.copysign(abs(s) ** (2.0 / e), s)
    z = (rz_f if c >= 0 else rz_b) * math.copysign(abs(c) ** (2.0 / e), c)
    return cx + x, cz + z


def pieza_placa(nombre, rejilla, grosor, huesos, pintor, parte="cuerpo", grupo=None, cantos=(True, True, True, True), **op):
    """Una placa con su rectangulo: la cara de fuera arriba (por lo que mide), la de dentro debajo (a la mitad) y los cantos en
    una tira al final."""
    R = np.asarray(rejilla, float)
    ancho = max(float(np.mean(np.linalg.norm(R[:, -1] - R[:, 0], axis=-1))),
                float(sum(np.linalg.norm(R[0, k + 1] - R[0, k]) for k in range(R.shape[1] - 1))))
    alto = float(sum(np.mean(np.linalg.norm(R[k + 1] - R[k], axis=-1)) for k in range(R.shape[0] - 1)))
    perim = 2 * (ancho + alto)
    hf = alto
    hi = alto * 0.5
    hc = 0.5
    w = max(ancho, perim / 4.0)
    h = hf + hi + hc
    pz = M.Pieza(nombre, w * D, h * D, pintor=pintor, parte=parte, grupo=grupo, **op)
    # (el canto, repartido en 4 tiras: u de 0 a 4 dentro de cada una se hace con 4 vueltas a lo ancho)
    f0, f1 = 0.0, hf / h
    i0, i1 = f1, (hf + hi) / h
    c0, c1 = i1, 1.0
    pz.op["regiones"] = (f1, i1)
    pz.op["medidas"] = (ancho, alto, ancho / w)
    M.placa(pz, R, grosor, huesos, fuera=(0.0, ancho / w, f0, f1), dentro=(0.0, ancho / w, i0, i1),
            canto=(0.0, 1.0, c0, c1), cantos=cantos)
    return pz


# ------------------------------------------------------------------ los pesos

def pesos_tronco(p, f=None, c=None):
    return H.pesos_tronco(p)


def pesos_brazo(lado):
    f = H.pesos_brazo(lado)
    return lambda p, *a: f(p)


def pesos_pierna(lado):
    f = H.pesos_pierna(lado)
    return lambda p, *a: f(p)


def pesos_cabeza(p, *a):
    return ("cabeza", "cabeza", 1.0)


# ------------------------------------------------------------------ el peto y el espaldar

def tronco_placa(y):
    """La seccion de la coraza a la altura y: medio ancho, delante, detras, lo cuadrada, el centro en z."""
    rx, zf, zb, e, zc = H.tronco(min(y, 25.5))
    bulto = 0.38 * _g(y - 22.5, 1.7)                  # el peto abombado
    cint = 0.18 * _g(y - 19.4, 0.8)                   # la cintura (el plackart se mete)
    rx = rx + 0.44 - 0.12 * cint
    zf = zf + 0.42 + bulto - cint
    zb = zb + 0.36
    if y > 25.0:
        # lo de arriba se cierra hacia el cuello (bajo el gorjal)
        s = suave((y - 25.0) / 0.95)
        rx = rx * (1 - s) + 1.72 * s
        zf = zf * (1 - s) + 1.42 * s
        zb = zb * (1 - s) + 1.62 * s
    return rx, zf, zb, 2.35, zc


def arista(x, y):
    """Lo que sale la arista del peto (de arriba abajo por el medio)."""
    a = max(0.0, 1 - abs(x) / 1.15) ** 1.6
    return 0.2 * a * float(suave((24.6 - y) / 0.9)) * float(suave((y - 19.6) / 0.8))


def pieza_coraza():
    pz = M.Pieza("coraza", 19.0 * D, 8.6 * D, pintor=pintar_placa, parte="cuerpo", coraza=True, bordes_y=(25.9, 19.05),
                 dorado=True)
    ys = [25.95, 25.75, 25.5, 25.2, 24.85, 24.4, 23.9, 23.3, 22.7, 22.1, 21.5, 20.9, 20.4, 19.95, 19.55, 19.2, 19.05]
    secs = []
    for y in ys:
        rx, zf, zb, e, zc = tronco_placa(y)

        def desp(th, p, y=y, zc=zc):
            if p[2] > zc:
                p = p.copy()
                p[2] += arista(p[0], y)
            return p
        secs.append(((0.0, y, zc), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), M.superelipse(rx, rx, zf, zb, e), desp))
    M.tubo(pz, secs, 34, pesos_tronco, th0=0.0)
    return pz


def pieza_faldar():
    """El faldar: tres lamas alrededor de la cintura y las caderas (cada una sale un poco de la de debajo)."""
    out = []
    for k in range(3):
        top = 19.55 - 1.02 * k
        bot = top - 1.24
        pz = M.Pieza("faldar_%d" % k, 19.6 * D, 1.6 * D, pintor=pintar_placa, parte="cuerpo", lama=True, bordes_y=(top, bot),
                     dorado=k == 2)
        secs = []
        for j, y in enumerate(np.linspace(top, bot, 5)):
            s = (top - y) / (top - bot)
            rx, zf, zb, e, zc = H.tronco(max(y, 15.6))
            g = 0.36 + 0.05 * k + 0.2 * s
            secs.append(((0.0, y, zc), (1.0, 0, 0), (0, 0, 1), M.superelipse(rx + g, rx + g, zf + g + 0.12, zb + g, 2.3)))
        M.tubo(pz, secs, 34, pesos_tronco, th0=0.0)
        out.append(pz)
    return out


def pieza_culete():
    """El culete: dos lamas por detras, sobre las nalgas."""
    out = []
    for k in range(2):
        top = 16.55 - 0.95 * k
        bot = top - 1.15
        filas = []
        for y in np.linspace(top, bot, 4):
            s = (top - y) / (top - bot)
            rx, zf, zb, zc = (H._interp(H.FALDA, max(y, 11.2), j) for j in (1, 2, 3, 4))
            g = 0.62 + 0.06 * k + 0.14 * s
            fila = []
            for th in np.linspace(math.radians(118), math.radians(242), 13):
                x, z = arco_seccion(0.0, zc, rx + g, zf + g, zb + g, th, 2.4)
                fila.append((x, y, z))
            filas.append(fila)
        rej = np.array(filas)

        def pesos(p, f, c):
            return ("cadera", "cadera", 1.0)
        out.append(pieza_placa("culete_%d" % k, rej, 0.12, pesos, pintar_placa, lama=True, bordes_y=(top, bot)))
    return out


def pieza_falda_malla(lado):
    """Media falda de malla (como la del soldado, mas corta: asoma entre las escarcelas y por debajo)."""
    pz = M.Pieza("falda_" + lado, 9.4 * H.D, 4.6 * H.D, pintor=H.pintar_cota, parte="cuerpo", falda=True)
    filas = []
    ys = np.linspace(16.5, 12.4, 10)
    fis = np.linspace(math.radians(270), math.radians(90), 13) if lado == "d" else np.linspace(math.radians(90),
                                                                                                 math.radians(-90), 13)
    for y in ys:
        rx, zf, zb, zc = (H._interp(H.FALDA, max(y, 11.2), k) for k in (1, 2, 3, 4))
        fila = []
        for fi in fis:
            c, sn = math.cos(fi), math.sin(fi)
            e = 2.3
            a = rx * math.copysign(abs(c) ** (2 / e), c)
            b = (zf if sn >= 0 else zb) * math.copysign(abs(sn) ** (2 / e), sn)
            fila.append((a, y, zc + b))
        filas.append(fila)

    def pesos(p, f, c):
        y = p[1]
        w = M.suave((15.8 - y) / 3.4)
        w *= 0.45 + 0.55 * M.suave(abs(p[0]) / 1.6)
        return ("cadera", "muslo_" + lado, 1 - 0.72 * w)
    M.lamina(pz, np.array(filas), pesos)
    return pz


def pieza_escarcela(lado):
    """Una escarcela: tres lamas sobre el muslo (por delante y por fuera), colgadas del faldar."""
    s = -1 if lado == "d" else 1
    out = []
    for k in range(2):
        top = 16.75 - 1.72 * k
        bot = top - 2.0
        filas = []
        for y in np.linspace(top, bot, 5):
            r = float(np.interp(y, [9.5, 11.0, 13.0, 15.0, 16.8], [1.0, 1.18, 1.35, 1.48, 1.52]))
            cx = s * float(np.interp(y, [8.3, 15.8], [1.8, 1.75]))
            r += 0.62 - 0.05 * k
            fila = []
            for a in np.linspace(math.radians(-42), math.radians(88), 11):
                th = s * a
                fila.append((cx + r * math.sin(th), y, 0.15 + r * 1.06 * math.cos(th)))
            filas.append(fila)
        rej = np.array(filas)
        if lado == "d":
            rej = rej[:, ::-1]

        def pesos(p, f, c, lado=lado):
            y = p[1]
            w = float(suave((16.4 - y) / 4.8))
            return ("cadera", "muslo_" + lado, 1 - 0.78 * w)
        out.append(pieza_placa("escarcela_%s%d" % (lado, k), rej, 0.13, pesos, pintar_placa, lama=True, bordes_y=(top, bot),
                               remaches=[tuple(rej[1, 1]), tuple(rej[1, -2])]))
    return out


# ------------------------------------------------------------------ el gorjal

def pieza_gorjal():
    out = []
    lamas = [(25.6, 26.15, 2.0, 1.78, 1.98), (26.05, 26.6, 1.72, 1.52, 1.72), (26.5, 27.15, 1.52, 1.38, 1.6)]
    for k, (y0, y1, rx, zf, zb) in enumerate(lamas):
        pz = M.Pieza("gorjal_%d" % k, 12.0 * D, 1.0 * D, pintor=pintar_placa, parte="cuerpo", lama=True, bordes_y=(y1, y0))
        secs = []
        for y in np.linspace(y1, y0, 4):
            s = (y1 - y) / (y1 - y0)
            g = 0.12 * s
            secs.append(((0.0, y, -0.25), (1.0, 0, 0), (0, 0, 1), M.superelipse(rx + g, rx + g, zf + g, zb + g, 2.2)))

        def pesos(p, *a, k=k):
            y = p[1]
            if y < 25.9:
                return ("pecho", "pecho", 1.0)
            return ("cuello", "pecho", float(suave((y - 25.9) / 1.0)))
        M.tubo(pz, secs, 26, pesos, th0=0.0)
        out.append(pz)
    return out


# ------------------------------------------------------------------ las hombreras

HOMBRERA_C = (3.22, 24.0, -0.32)


def _hombrera_punto(s, alfa, th, rxy=2.06, rz=2.58, c=HOMBRERA_C):
    """Un punto de la cupula de la hombrera (s: el lado, +1 la izquierda): alfa desde lo alto hacia fuera (negativo, hacia el
    cuello), th de delante (-) a detras (+)."""
    a, t = math.radians(alfa), math.radians(th)
    r = rxy * (1.0 - 0.1 * math.sin(max(0.0, a)) ** 2)
    out = (math.sin(a) * r * math.cos(t), math.cos(a) * r * math.cos(t))
    return np.array([c[0] * s + s * out[0], c[1] + out[1], c[2] - math.sin(t) * rz])


def pieza_hombrera(lado):
    s = -1 if lado == "d" else 1
    out = []
    alfas = np.linspace(-40.0, 116.0, 15)
    ths = np.linspace(-66.0, 74.0, 15)
    rej = np.array([[_hombrera_punto(s, a, t) for t in ths] for a in alfas])
    if lado == "d":
        rej = rej[:, ::-1]

    def pesos(p, f, c, lado=lado):
        w = float(suave((f / (len(alfas) - 1) - 0.18) / 0.45))
        return ("pecho", "brazo_" + lado, 1 - (0.25 + 0.6 * w))
    out.append(pieza_placa("hombrera_" + lado, rej, 0.15, pesos, pintar_placa, cupula=True, dorado=True,
                           remaches=[tuple(_hombrera_punto(s, a, t)) for a in (8.0, 60.0) for t in (-48.0, 58.0)]))
    # las lamas de debajo (por fuera del brazo)
    for k in range(2):
        top = 22.95 - 0.82 * k
        bot = top - 1.05
        filas = []
        for y in np.linspace(top, bot, 4):
            sy = (top - y) / (top - bot)
            cx = s * H._brazo_x(y)
            r = 1.42 - 0.08 * k + 0.12 * sy
            fila = []
            for a in np.linspace(-108.0, 112.0, 13):
                t = math.radians(a)
                fila.append((cx + s * r * math.cos(t), y, -0.33 - r * math.sin(t)))
            filas.append(fila)
        rl = np.array(filas)
        if lado == "d":
            rl = rl[:, ::-1]
        out.append(pieza_placa("hombrera_%s_lama%d" % (lado, k), rl, 0.12, lambda p, f, c, lado=lado: ("brazo_" + lado, "brazo_" + lado, 1.0),
                               pintar_placa, lama=True, bordes_y=(top, bot)))
    # la bufa: una aleta de pie en lo alto, que guarda el cuello
    filas = []
    for h in np.linspace(0.0, 1.0, 3):
        fila = []
        for t in np.linspace(-54.0, 54.0, 11):
            p = _hombrera_punto(s, -24.0, t, rxy=2.06 + 0.05)
            fila.append(p + np.array([s * -0.12 * h, 0.95 * h * (1 - 0.35 * (abs(t) / 54.0) ** 2), 0.0]))
        filas.append(fila)
    rb = np.array(filas)[::-1]
    if lado == "i":
        rb = rb[:, ::-1]
    out.append(pieza_placa("bufa_" + lado, rb, 0.13, lambda p, f, c, lado=lado: ("pecho", "brazo_" + lado, 0.7), pintar_placa,
                           bufa=True))
    return out


# ------------------------------------------------------------------ los brazos

def _brazo_tubo(nombre, lado, tabla, ys, lados=16, **op):
    s = -1 if lado == "d" else 1
    pz = M.Pieza(nombre, 7.2 * D, (ys[0] - ys[-1]) * D * 1.1, pintor=pintar_placa, parte="cuerpo", **op)
    secs = []
    for y in ys:
        r = H._interp(tabla, y, 1)
        if y > H.CODO[1]:
            cx, cz = H._brazo_x(y), -0.32
        else:
            cx, cz = H._antebrazo(y)
        secs.append(H._seccion_y(y, r, r, r * 1.04, r * 1.04, 2.0, cx=s * cx, cz=cz))
    M.tubo(pz, secs, lados, pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_brazales(lado):
    sup = _brazo_tubo("brazal_alto_" + lado, lado, [(22.45, 1.06), (21.3, 1.02), (20.05, 0.98)],
                      [22.45, 21.9, 21.3, 20.8, 20.4, 20.05], lama=True, bordes_y=(22.45, 20.05))
    inf = _brazo_tubo("brazal_bajo_" + lado, lado, [(18.85, 1.08), (17.6, 1.05), (16.6, 0.96), (15.75, 0.9)],
                      [18.85, 18.4, 17.9, 17.4, 16.9, 16.4, 16.0, 15.75], bordes_y=(18.85, 15.75))
    return [sup, inf]


def pieza_codal(lado):
    """El codal: la copa por detras del codo y la aleta por fuera."""
    s = -1 if lado == "d" else 1
    cx, cy, cz = s * H.CODO[0], H.CODO[1], H.CODO[2]
    out = []
    filas = []
    for fi in np.linspace(-72.0, 72.0, 9):
        fila = []
        for la in np.linspace(96.0, 262.0, 11):
            f, l = math.radians(fi), math.radians(la)
            r = 1.12
            fila.append((cx + s * 0.08 + r * math.cos(f) * math.sin(l) * s, cy + r * math.sin(f), cz - 0.12 + r * math.cos(f) * math.cos(l)))
        filas.append(fila)
    rej = np.array(filas)[::-1]
    if lado == "d":
        rej = rej[:, ::-1]

    def pesos(p, f, c, lado=lado):
        return ("brazo_" + lado, "antebrazo_" + lado, 0.5)
    out.append(pieza_placa("codal_" + lado, rej, 0.12, pesos, pintar_placa, cupula=True, dorado=True))
    # la aleta: un abanico por fuera del codo
    filas = []
    for rr in np.linspace(0.25, 1.22, 4):
        fila = []
        for a in np.linspace(-150.0, 150.0, 13):
            t = math.radians(a)
            fila.append((cx + s * (1.12 + 0.18 * (1.22 - rr)), cy + rr * math.cos(t), cz - 0.1 + rr * math.sin(t) * 0.95))
        filas.append(fila)
    ra = np.array(filas)
    if lado == "d":
        ra = ra[:, ::-1]
    out.append(pieza_placa("aleta_codo_" + lado, ra, 0.1, pesos, pintar_placa, aleta=True, centro=(cx + s * 1.2, cy, cz - 0.1)))
    return out


def pieza_guantelete(lado):
    """El guantelete: el pune acampanado sobre la muneca y la mano con sus lamas (el mismo puno cerrado del soldado, de acero)."""
    s = -1 if lado == "d" else 1
    out = []
    pz = M.Pieza("punyo_" + lado, 7.0 * D, 1.6 * D, pintor=pintar_placa, parte="cuerpo", lama=True, bordes_y=(16.25, 14.95),
                 dorado=True)
    secs = []
    for y, r in ((16.25, 1.16), (15.9, 1.08), (15.5, 0.98), (15.2, 0.86), (14.95, 0.74)):
        cx, cz = H._antebrazo(y) if y > H.MUNECA[1] else (H.MUNECA[0], H.MUNECA[2])
        secs.append(H._seccion_y(y, r, r, r * 1.05, r * 1.05, 2.0, cx=s * cx, cz=cz))
    M.tubo(pz, secs, 16, lambda p, *a: ("antebrazo_" + lado, "mano_" + lado, float(suave((p[1] - 14.95) / 0.7))),
           th0=0.0 if lado == "d" else math.pi)
    out.append(pz)
    # la mano: el puno del soldado, algo mas grande
    m = H.pieza_mano(lado)
    pul = H.pieza_pulgar(lado)
    for p, nombre in ((m, "mano_acero_" + lado), (pul, "pulgar_acero_" + lado)):
        q = M.Pieza(nombre, p.w * 1.15, p.h * 1.15, pintor=pintar_placa, parte="cuerpo", mano=True)
        P = np.array(p.P)
        cen = P.mean(axis=0)
        p.normales()
        for k in range(len(P)):
            q.punto(P[k] + p.N[k] * 0.11, (p.uv[k][0] * q.w / p.w, p.uv[k][1] * q.h / p.h), p.H[k])
        for cara in p.caras:
            q.cara(*cara)
        out.append(q)
    return out


# ------------------------------------------------------------------ las piernas

def _muslo_r(y):
    return float(np.interp(y, [8.6, 9.5, 11.0, 13.0, 15.0, 16.3], [0.93, 1.0, 1.18, 1.35, 1.48, 1.5]))


def pieza_quijote(lado):
    s = -1 if lado == "d" else 1
    filas = []
    for y in np.linspace(15.2, 9.55, 10):
        r = _muslo_r(y) + 0.3
        cx = s * float(np.interp(y, [8.3, 15.8], [1.8, 1.75]))
        fila = []
        for a in np.linspace(-138.0, 138.0, 15):
            t = s * math.radians(a)
            fila.append((cx + r * math.sin(t), y, 0.16 + r * 1.06 * math.cos(t)))
        filas.append(fila)
    rej = np.array(filas)
    if lado == "d":
        rej = rej[:, ::-1]
    return pieza_placa("quijote_" + lado, rej, 0.13, pesos_pierna(lado), pintar_placa, bordes_y=(15.2, 9.55), dorado=True)


def pieza_rodillera(lado):
    s = -1 if lado == "d" else 1
    cx, cy, cz = s * 1.8, 8.35, 0.72
    out = []

    def pesos(p, f, c, lado=lado):
        return ("muslo_" + lado, "pierna_" + lado, float(suave((p[1] - 7.6) / 1.5)))
    filas = []
    for fi in np.linspace(-74.0, 76.0, 9):
        fila = []
        for la in np.linspace(-84.0, 84.0, 11):
            f, l = math.radians(fi), math.radians(la)
            r = 1.16
            fila.append((cx + r * math.cos(f) * math.sin(l), cy + r * math.sin(f), cz + 0.7 * r * math.cos(f) * math.cos(l) - 0.3))
        filas.append(fila)
    rej = np.array(filas)[::-1]
    out.append(pieza_placa("rodillera_" + lado, rej, 0.12, pesos, pintar_placa, cupula=True, dorado=True,
                           remaches=[(cx - 0.55, cy + 0.85, cz), (cx + 0.55, cy + 0.85, cz)]))
    # la aleta de fuera
    filas = []
    for rr in np.linspace(0.2, 1.08, 4):
        fila = []
        for a in np.linspace(-160.0, 160.0, 13):
            t = math.radians(a)
            fila.append((cx + s * (1.1 + 0.15 * (1.08 - rr)), cy + rr * math.cos(t), cz - 0.55 + rr * math.sin(t)))
        filas.append(fila)
    ra = np.array(filas)
    if lado == "d":
        ra = ra[:, ::-1]
    out.append(pieza_placa("aleta_rodilla_" + lado, ra, 0.1, pesos, pintar_placa, aleta=True, centro=(cx + s * 1.18, cy, cz - 0.55)))
    return out


GREBA = [(7.5, 1.14, 1.2, 1.28), (7.0, 1.18, 1.22, 1.38), (6.3, 1.2, 1.2, 1.5), (5.6, 1.17, 1.16, 1.48), (4.8, 1.08, 1.1, 1.3),
         (4.0, 1.0, 1.06, 1.15), (3.2, 0.95, 1.02, 1.05), (2.55, 0.97, 1.05, 1.06), (2.05, 1.06, 1.14, 1.12)]


def pieza_greba(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("greba_" + lado, 8.6 * D, 5.8 * D, pintor=pintar_placa, parte="cuerpo", bordes_y=(7.5, 2.05))
    secs = []
    for y in np.linspace(7.5, 2.05, 13):
        rx, zf, zb = (H._interp(GREBA, y, k) for k in (1, 2, 3))
        cz = float(np.interp(y, [2.05, 7.5], [-0.18, 0.12]))

        def desp(th, p, y=y, cz=cz):
            # la arista de la espinilla
            if p[2] > cz:
                p = p.copy()
                p[2] += 0.1 * max(0.0, 1 - abs(p[0] - s * 1.8) / 0.55)
            return p
        secs.append(((s * 1.8, y, cz), (1.0, 0, 0), (0, 0, 1), M.superelipse(rx, rx, zf, zb, 2.1), desp))
    M.tubo(pz, secs, 18, pesos_pierna(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_escarpe(lado):
    """El escarpe: el pie del soldado, algo mas grande y de acero (las lamas, pintadas)."""
    pz = H.pieza_bota(lado)[1]
    q = M.Pieza("escarpe_" + lado, pz.w * 1.15, pz.h * 1.15, pintor=pintar_placa, parte="cuerpo", escarpe=True)
    P = np.array(pz.P)
    pz.normales()
    for k in range(len(P)):
        d = pz.N[k] * 0.12
        if P[k][1] < 0.3:
            d[1] = max(d[1], -0.02)
        q.punto(P[k] + d, (pz.uv[k][0] * q.w / pz.w, pz.uv[k][1] * q.h / pz.h), pz.H[k])
    for cara in pz.caras:
        q.cara(*cara)
    return q


# ------------------------------------------------------------------ los yelmos

# almete: y, medio ancho, delante, detras, el centro en z (ceñido a la cabeza: la visera sale en proa)
ALMETE = [(31.85, 0.16, 0.18, 0.18, 0.08), (31.72, 0.82, 0.88, 0.96, 0.08), (31.45, 1.34, 1.43, 1.53, 0.08),
          (31.0, 1.76, 1.88, 1.98, 0.07), (30.45, 2.02, 2.16, 2.22, 0.06), (29.9, 2.12, 2.32, 2.3, 0.05),
          (29.4, 2.14, 2.46, 2.28, 0.04), (28.95, 2.12, 2.6, 2.22, 0.03), (28.45, 2.06, 2.68, 2.12, 0.02),
          (27.95, 1.97, 2.64, 2.0, 0.0), (27.45, 1.84, 2.48, 1.86, -0.05), (27.0, 1.7, 2.24, 1.74, -0.1),
          (26.7, 1.64, 2.06, 1.7, -0.12), (26.5, 1.7, 2.08, 1.76, -0.12)]

# yelmo de cimera (pan de azucar: algo mas grande, descansa sobre el gorjal)
CIMERA = [(32.65, 0.13, 0.13, 0.13, 0.05), (32.4, 0.66, 0.7, 0.75, 0.05), (31.95, 1.24, 1.32, 1.38, 0.05),
          (31.4, 1.74, 1.86, 1.92, 0.05), (30.75, 2.08, 2.24, 2.26, 0.05), (30.1, 2.24, 2.44, 2.4, 0.05),
          (29.4, 2.3, 2.56, 2.42, 0.04), (28.6, 2.32, 2.6, 2.4, 0.03), (27.8, 2.3, 2.6, 2.36, 0.02),
          (27.0, 2.26, 2.58, 2.3, 0.0), (26.4, 2.22, 2.54, 2.26, -0.02), (26.1, 2.25, 2.56, 2.3, -0.02)]

VISTA_Y = (29.08, 29.36)


def _proa(x, y):
    """La visera del almete en proa: la arista de en medio."""
    if y > 29.7 or y < 26.75:
        return 0.0
    a = max(0.0, 1 - abs(x) / 1.3) ** 1.5
    return 0.4 * a * float(suave((29.7 - y) / 0.6)) * float(suave((y - 26.75) / 0.6))


def _nervio(x, y):
    if y > 31.6 or y < 26.2:
        return 0.0
    return 0.12 * max(0.0, 1 - abs(x) / 0.26)


def pieza_yelmo(tabla, nombre, desp_f, lados=30):
    pz = M.Pieza(nombre, 18.0 * D, 7.6 * D, pintor=pintar_yelmo, parte=nombre, grupo=nombre, yelmo=nombre)
    secs = []
    for y, rx, zf, zb, zc in tabla:
        def desp(th, p, y=y, zc=zc):
            if p[2] > zc:
                p = p.copy()
                p[2] += desp_f(p[0], y)
            return p
        secs.append(((0.0, y, zc), (1.0, 0, 0), (0, 0, 1), M.superelipse(rx, rx, zf, zb, 2.25), desp))
    M.tubo(pz, secs, lados, pesos_cabeza, th0=math.pi, tapa_ini=True)
    # el forro: oscuro, por dentro (se ve por la vista y los respiraderos)
    fo = M.Pieza(nombre + "_forro", 9.0 * D, 3.8 * D, pintor=pintar_forro, parte=nombre, grupo=nombre)
    secs = []
    for y, rx, zf, zb, zc in tabla:
        if y > 31.3:
            continue
        def desp(th, p, y=y, zc=zc):
            if p[2] > zc:
                p = p.copy()
                p[2] += desp_f(p[0], y) * 0.9
            return p
        k = 0.92
        secs.append(((0.0, y, zc), (1.0, 0, 0), (0, 0, 1), M.superelipse(rx * k, rx * k, zf * k, zb * k, 2.25), desp))
    M.tubo(fo, secs, 20, pesos_cabeza, th0=math.pi, invertir=True)
    return [pz, fo]


def _perfil_almete():
    """El perfil del almete en x = 0 (de delante, abajo, por lo alto, a detras, abajo): [(y, z)]."""
    dl = [(y, zc + zf + _proa(0.0, y)) for y, rx, zf, zb, zc in ALMETE]
    dt = [(y, zc - zb) for y, rx, zf, zb, zc in ALMETE]
    return dl[::-1][:-1] + dt


def pieza_cresta():
    """La cresta del almete: una aleta baja por lo alto, de delante atras (en el plano x = 0)."""
    pf = _perfil_almete()
    # de la frente (y 30,4 delante) por lo alto a la nuca (y 29,9 detras)
    tray = [(y, z) for (y, z) in pf if y > 29.9]
    tray = [p for p in tray if not (p[1] > 0 and p[0] < 30.4)]
    base = np.array([(0.08, y, z) for (y, z) in tray])
    # mas puntos (a lo largo, cada 0,25)
    L = [0.0]
    for k in range(1, len(base)):
        L.append(L[-1] + float(np.linalg.norm(base[k] - base[k - 1])))
    ss = np.linspace(0, L[-1], 16)
    bb = np.array([[np.interp(t, L, base[:, j]) for j in range(3)] for t in ss])
    fuera = []
    for k in range(len(bb)):
        a, b = bb[max(0, k - 1)], bb[min(len(bb) - 1, k + 1)]
        t = (b - a) / max(np.linalg.norm(b - a), 1e-9)
        n = np.array([0.0, -t[2], t[1]])          # perpendicular en el plano y-z (hacia fuera del casco)
        if np.dot(n, bb[k] - np.array([0.0, 29.6, 0.05])) < 0:
            n = -n
        alto = 0.15 * float(suave(ss[k] / 0.8)) * float(suave((ss[-1] - ss[k]) / 1.0))
        fuera.append(bb[k] + n * (alto - 0.08))
    fuera = np.array(fuera)
    rej = np.array([fuera, bb - (fuera - bb) * 0.6])
    return pieza_placa("cresta", rej, 0.2, pesos_cabeza, pintar_yelmo, parte="almete", grupo="almete", cresta=True)


def pieza_ojos():
    """Los ojos, dentro del yelmo, detras de la vista (a plena luz) y su halo (se suma)."""
    ojos = M.Pieza("ojos", 2.0 * D, 1.0 * D, pintor=H.pintar_ojos, parte="ojos", modo="brilla")
    halo = M.Pieza("halo", 2.0 * D, 1.0 * D, pintor=H.pintar_halo, parte="halo", modo="suma")
    for pz, an, al, dz in ((ojos, 0.2, 0.09, 0.0), (halo, 0.55, 0.34, 0.12)):
        for k, lado in enumerate((-1, 1)):
            c = np.array([lado * 0.6, 29.22, 2.12 + dz])
            pts = [c + np.array([dx, dy, 0.0]) for (dx, dy) in ((-an, -al), (an, -al), (an, al), (-an, al))]
            u0 = 0.0 if k == 0 else 0.5
            ids = [pz.punto(pts[i], ((u0 + (0.0, 0.5, 0.5, 0.0)[i]) * pz.w, (1.0, 1.0, 0.0, 0.0)[i] * pz.h),
                            ("cabeza", "cabeza", 1.0)) for i in range(4)]
            pz.cara(*ids)
    return [ojos, halo]


# ------------------------------------------------------------------ la capa y la cimera

CAPA_Y0, CAPA_Y1 = 25.35, 5.6


def _capa_ancho(y):
    return float(np.interp(y, [CAPA_Y1, 14.0, 21.0, CAPA_Y0], [4.9, 4.35, 3.85, 3.55]))


def pesos_capa(p, f=None, c=None):
    y = p[1]
    juntas = [(24.0, 1.2, "pecho", "capa_1"), (19.6, 1.4, "capa_1", "capa_2"), (15.1, 1.4, "capa_2", "capa_3"),
              (10.6, 1.4, "capa_3", "capa_4")]
    # (de arriba abajo: s = lo que ha bajado)
    for (yj, an, ha, hb) in juntas:
        if y > yj + an / 2:
            return (ha, ha, 1.0)
        if y >= yj - an / 2:
            w = float(suave((y - (yj - an / 2)) / an))
            return (ha, hb, w)
    return ("capa_4", "capa_4", 1.0)


def _capa_z(x, y, sem):
    rx, zf, zb, e, zc = tronco_placa(min(max(y, 19.3), 25.3))
    # (por debajo de los omoplatos cae por encima del culete, que sale hasta -3,15, y de ahi a plomo)
    plomo = float(np.interp(y, [15.0, 19.3], [-3.7, -2.86]))
    if y >= 19.3:
        a = min(1.0, abs(x) / max(rx, 0.1))
        z_cuerpo = zc - zb * max(0.0, 1 - a ** e) ** (1 / e) - 0.24
    else:
        z_cuerpo = plomo
    z = min(z_cuerpo, plomo + 0.12 * (y - 19.3) / 6.0) if y < 22.5 else z_cuerpo
    # los pliegues (mas abajo, mas) y lo que se va hacia delante por los hombros, arriba
    pl = 0.36 * float(suave((22.0 - y) / 9.0))
    z += pl * math.cos(2 * math.pi * x / 1.75 + sem) + 0.1 * pl * math.cos(2 * math.pi * x / 0.8 + 2 * sem)
    hombro = float(suave((abs(x) - 2.2) / 1.4)) * float(suave((y - 23.6) / 1.5))
    z += 1.3 * hombro
    return z


def pieza_capa():
    out = []
    nf, nc = 22, 17
    ys = np.linspace(CAPA_Y0, CAPA_Y1, nf)
    for cara, sentido in (("fuera", 1), ("dentro", -1)):
        pz = M.Pieza("capa_" + cara, 9.8 * D, 19.8 * D, pintor=pintar_capa, parte="capa", grupo="capa", forro=sentido < 0)
        rej = []
        for y in ys:
            an = _capa_ancho(y)
            xs = np.linspace(an, -an, nc) * sentido
            fila = []
            for x in xs:
                yy = y + 0.25 * float(suave((abs(x) - 2.2) / 1.4)) * float(y > 24.5)
                # (el forro, un poco por dentro: mas cerca del cuerpo)
                fila.append((x, yy, _capa_z(x, y, 1.3) + (0.06 if sentido < 0 else 0.0)))
            rej.append(fila)
        M.lamina(pz, np.array(rej), pesos_capa)
        out.append(pz)
    return out


def pesos_penacho(p, f=None, c=None):
    t = float(f) / 7.0 if f is not None else 0.5
    if t < 0.12:
        return ("cabeza", "cabeza", 1.0)
    if t < 0.45:
        return ("penacho_1", "cabeza", float(suave((t - 0.12) / 0.2)))
    return ("penacho_2", "penacho_1", float(suave((t - 0.45) / 0.3)))


def pieza_penacho():
    """La cimera de crin del capitan: un manojo de crines rojas que sale de lo alto del almete y cae por detras."""
    out = []
    # el tubo de laton que la sujeta
    tu = M.Pieza("penacho_tubo", 2.0 * D, 1.2 * D, pintor=pintar_yelmo, parte="penacho", grupo="penacho", laton=True)
    secs = []
    for y in (31.55, 31.95, 32.25):
        secs.append(((0.0, y, -0.85), (1.0, 0, 0), (0, 0, 1), M.superelipse(0.24, 0.24, 0.24, 0.24)))
    M.tubo(tu, secs, 10, pesos_cabeza, tapa_fin=True)
    out.append(tu)
    # las crines: cuatro mechones, cada uno una cinta con sus dos caras
    for k in range(4):
        ang = (k - 1.5) * 0.24
        for cara, sentido in (("a", 1), ("b", -1)):
            pz = M.Pieza("crin_%d%s" % (k, cara), 1.4 * D, 9.5 * D, pintor=pintar_crin, parte="penacho", grupo="penacho",
                         crin=k)
            filas = []
            for j in range(8):
                t = j / 7.0
                # sube un poco, se dobla hacia atras y cae hasta los hombros
                y = 32.2 + 0.25 * math.sin(math.pi * min(1.0, t * 3.0)) - 6.9 * suave((t - 0.1) / 0.9)
                z = -0.85 - 2.4 * math.sin(math.pi / 2 * min(1.0, t * 2.2)) - 0.3 * t
                x = math.sin(ang) * (0.3 + 1.6 * t)
                w = 0.32 + 0.38 * math.sin(math.pi * min(1.0, t * 1.4))
                fila = [(x - sentido * w * math.cos(ang), y, z), (x + sentido * w * math.cos(ang), y, z)]
                filas.append(fila)
            M.lamina(pz, np.array(filas), lambda p, f, c: pesos_penacho(p, f, c))
            out.append(pz)
    return out


# ------------------------------------------------------------------ todo

def piezas(con=GRUPOS):
    ps = []
    # lo de debajo (del soldado): la cota, la falda de malla, el gambeson y las calzas
    ps += [H.pieza_tronco(), pieza_falda_malla("d"), pieza_falda_malla("i")]
    for lado in ("d", "i"):
        g = H.pieza_gambeson(lado)
        g.pintor = H.pintar_cota          # (en la flexura del codo asoma la malla)
        ps += [g, H.pieza_pierna(lado)]
    # las placas
    ps.append(pieza_coraza())
    ps += pieza_faldar() + pieza_culete() + pieza_gorjal()
    for lado in ("d", "i"):
        ps += pieza_escarcela(lado) + pieza_hombrera(lado) + pieza_brazales(lado) + pieza_codal(lado) + pieza_guantelete(lado)
        ps += [pieza_quijote(lado)] + pieza_rodillera(lado) + [pieza_greba(lado), pieza_escarpe(lado)]
    if "almete" in con:
        ps += pieza_yelmo(ALMETE, "almete", _proa)
        ps.append(pieza_cresta())
    if "cimera" in con:
        ps += pieza_yelmo(CIMERA, "cimera", _nervio)
    ps += pieza_ojos()
    if "capa" in con:
        ps += pieza_capa()
    if "penacho" in con:
        ps += pieza_penacho()
    return ps


# ------------------------------------------------------------------ los pintores

CAPITAN = False          # (lo pone `hacer`: la textura del capitan)
ACERO = "#3b3e44"
# (parte 13h1) el caballero gigante (`gigante.py`, que lo pone al pintar): el hierro ennegrecido, las bandas de bronce, la capa roja
GIGANTE = False
ACERO_GIGANTE = "#262523"


def _region(pz, h):
    """Que es cada fila de texeles de una placa: 0 la cara de fuera, 1 la de dentro, 2 el canto."""
    r = pz.op.get("regiones")
    Y = np.mgrid[0:h, 0:1][0][:, 0] + 0.5
    if not r:
        return np.zeros(h, int)
    f1, i1 = r
    out = np.where(Y < f1 * h, 0, np.where(Y < i1 * h, 1, 2))
    return out


def reflejo(nor, pos, sem):
    """El reflejo del acero pulido (oscuro): lo que mira al cielo, claro y frio; una linea de horizonte que brilla; lo que mira
    al suelo, oscuro y pardo (como el cromo, pero pavonado)."""
    ny = nor[..., 1]
    ondula = 0.08 * (T.ruido3(pos, 2.2, sem, 2) - 0.5)
    t = ny + ondula
    cielo = T.rampa(np.clip((t - 0.05) / 0.9, 0, 1), ["#4a5059", "#5d6670", "#727c88", "#7e8894"])
    suelo = T.rampa(np.clip((-t) / 0.8, 0, 1), ["#34363a", "#2a2825", "#1f1c19"])
    rgb = np.where((t >= 0)[..., None], cielo, suelo)
    hor = np.exp(-((t - 0.1) / 0.07) ** 2)
    rgb = rgb + hor[..., None] * T.col("#8b939c") * 0.45
    return rgb


def pintar_placa(pz, pos, nor, den):
    h, w = pos.shape[:2]
    sem = (zlib.crc32(pz.nombre.encode()) % 997) + 7
    reg = _region(pz, h)[:, None] * np.ones((1, w), int)
    base = T.col(ACERO_GIGANTE if GIGANTE else ACERO)
    # el acero: el reflejo, el martillado y las manchas (el del gigante, ennegrecido: refleja menos)
    rgb = 0.55 * base + (0.36 if GIGANTE else 0.6) * reflejo(nor, pos, sem)
    mart = T.ruido3(pos, 0.42, sem + 1, 2)
    rgb *= (0.9 + 0.18 * mart)[..., None]
    man = T.ruido3(pos, 2.8, sem + 2, 3)
    rgb *= (0.88 + 0.22 * man)[..., None]
    y = pos[..., 1]
    # las lamas: lo de arriba de cada una queda bajo la de encima (mas oscuro y con oxido) y el canto de abajo, vuelto, brilla
    by = pz.op.get("bordes_y")
    canto_luz = np.zeros((h, w))
    if by is not None:
        top, bot = by
        d_abajo = y - bot
        d_arriba = top - y
        canto_luz += np.exp(-(d_abajo / 0.09) ** 2) * 1.0
        canto_luz += np.exp(-(d_abajo - 0.2) ** 2 / 0.006) * -0.45
        if pz.op.get("lama"):
            bajo = np.clip(1 - d_arriba / 0.32, 0, 1)
            rgb *= (1 - 0.45 * bajo)[..., None]
        else:
            canto_luz += np.exp(-(d_arriba / 0.09) ** 2) * 0.8
    # el canto vuelto de las placas (lo lejos del borde de la cara de fuera)
    med = pz.op.get("medidas")
    d_borde = None
    if med is not None:
        ancho, alto, umax = med
        f1 = pz.op["regiones"][0]
        Yg, Xg = np.mgrid[0:h, 0:w].astype(float) + 0.5
        uf = np.clip(Xg / (w * umax), 0, 1)
        vf = np.clip(Yg / (h * f1), 0, 1)
        d_borde = np.minimum(np.minimum(uf, 1 - uf) * ancho, np.minimum(vf, 1 - vf) * alto)
        ext = reg == 0
        canto_luz[ext] += np.exp(-(d_borde[ext] / 0.07) ** 2) * 0.9 - np.exp(-((d_borde[ext] - 0.17) / 0.04) ** 2) * 0.4
    # los cantos de la placa (la tira) y lo de dentro
    rgb[reg == 1] = rgb[reg == 1] * 0.45 + T.col("#2a2420") * 0.35
    rgb[reg == 2] = np.minimum(255, rgb[reg == 2] * 1.35 + 18)
    # las rayas (pocas, finas y largas: las lineas de un ruido estirado) y los golpes (una mancha oscura con su labio claro)
    rayas = np.zeros((h, w), bool)
    for k, est in enumerate((np.array([2.6, 0.22, 2.6]), np.array([0.5, 2.2, 1.6]))):
        n = T.ruido3(pos * est, 0.9, sem + 3 + k, 1)
        rayas |= (np.abs(n - 0.5) < 0.006) & (T.ruido3(pos, 1.6, sem + 13 + k, 2) > 0.66)
    rgb[rayas] = np.minimum(255, rgb[rayas] * 1.22 + 10)
    ab = T.ruido3(pos, 0.55, sem + 5, 2)
    golpe = np.clip((ab - 0.78) * 7, 0, 1)
    labio = np.clip((ab - 0.72) * 9, 0, 1) * (1 - golpe)
    rgb *= (1 - 0.3 * golpe + 0.1 * labio)[..., None]
    # el oxido: en lo de abajo, bajo las lamas y en regueros
    reg_ox = T.ruido3(pos * np.array([1.0, 0.25, 1.0]), 0.7, sem + 6, 3)
    ox = np.clip((reg_ox - 0.6) * 3.2, 0, 1) * (0.4 + 0.6 * T.ruido3(pos, 1.4, sem + 7, 2))
    ox = np.clip(ox + 0.35 * np.clip((6.0 - y) / 5.0, 0, 1) * T.ruido3(pos, 0.9, sem + 8, 3), 0, 1)
    ox_col = T.rampa(T.ruido3(pos, 0.5, sem + 9, 2), ["#3d2216", "#5a311b", "#7a4422"])
    rgb = rgb * (1 - 0.7 * ox[..., None]) + ox_col * 0.7 * ox[..., None]
    # la mugre de abajo (barro)
    barro = np.clip((3.2 - y) / 2.4, 0, 1) * T.ruido3(pos, 0.8, sem + 10, 3)
    rgb = rgb * (1 - 0.55 * barro[..., None]) + T.col("#3a3026") * 0.55 * barro[..., None]
    # los cantos que brillan
    rgb = rgb + np.clip(canto_luz, -1, 1)[..., None] * 38.0
    # el peto: la arista (una linea de luz y la sombra de al lado) y los gallones que suben en abanico desde la cintura
    if pz.op.get("coraza"):
        x, z = pos[..., 0], pos[..., 2]
        delante = z > 0.5
        en = delante & (y > 19.6) & (y < 24.6)
        rgb[en & (np.abs(x) < 0.05)] = np.minimum(255, rgb[en & (np.abs(x) < 0.05)] * 1.5 + 14)
        rgb[en & (x > 0.05) & (x < 0.22)] *= 0.82
        rgb[en & (x < -0.05) & (x > -0.22)] *= 1.08
        ang = np.degrees(np.arctan2(x, y - 18.4))
        for a0 in (-56.0, -38.0, -21.0, 21.0, 38.0, 56.0):
            gal = delante & (y > 19.15) & (y < 21.6) & (np.abs(ang - a0) < 1.2)
            rgb[gal] = np.minimum(255, rgb[gal] * 1.35 + 8)
            som = delante & (y > 19.15) & (y < 21.6) & (np.abs(ang - (a0 + 2.4 * np.sign(a0))) < 1.0)
            rgb[som] *= 0.75
    # las aletas: un festón (gallones) y el canto
    if pz.op.get("aleta"):
        c = np.asarray(pz.op["centro"])
        d = np.linalg.norm(pos - c, axis=-1)
        ang = np.arctan2(pos[..., 1] - c[1], pos[..., 2] - c[2])
        gal = np.cos(ang * 7.0) * np.clip(d / 1.1, 0, 1)
        rgb *= (1 + 0.16 * gal)[..., None]
        rgb[d > 1.0] = np.minimum(255, rgb[d > 1.0] * 1.3)
    # la mano y los escarpes: lamas pintadas
    if pz.op.get("mano"):
        lam = (np.abs(((y - 12.7) / 0.42) % 1.0 - 0.5) < 0.1) & (y < 14.4)
        rgb[lam] *= 0.55
        nud = np.abs(y - 13.68) < 0.12
        rgb[nud] = np.minimum(255, rgb[nud] * 1.3)
    if pz.op.get("escarpe"):
        z = pos[..., 2]
        lam = (np.abs(((z + 0.3) / 0.45) % 1.0 - 0.5) < 0.08) & (z > -0.6) & (y > 0.3)
        rgb[lam] *= 0.5
        suela = y < 0.22
        rgb[suela] = T.col("#1a1612") * (0.8 + 0.3 * T.ruido3(pos[suela], 0.3, sem, 2))[..., None]
    # los remaches
    for r in pz.op.get("remaches", ()):
        q = pos - np.asarray(r)
        d = np.linalg.norm(q, axis=-1)
        cab = d < 0.13
        luz = np.clip(0.55 + 0.45 * (q[..., 1] - q[..., 0] * 0.5) / 0.13, 0, 1)
        rgb[cab] = T.rampa(luz[cab], ["#3a3833", "#6e6a5e", "#b0aa98", "#e2dccb"])
        som = (d >= 0.13) & (d < 0.19)
        rgb[som] *= 0.55
    # el capitan: las bandas grabadas y doradas por los cantos de las placas grandes (el gigante: de bronce)
    if (CAPITAN or GIGANTE) and pz.op.get("dorado"):
        if d_borde is not None:
            banda = (reg == 0) & (d_borde > 0.12) & (d_borde < 0.34)
        elif by is not None:
            top, bot = by
            banda = (y - bot > 0.12) & (y - bot < 0.36)
        else:
            banda = np.zeros((h, w), bool)
        grab = T.ruido3(pos, 0.14, sem + 11, 2)
        oro = T.rampa(T.ruido3(pos, 0.6, sem + 12, 2), ["#5a3e1c", "#7f5a2a", "#a2773a"] if GIGANTE
                      else ["#7a5a22", "#a8803a", "#cfa457"])
        lin = np.abs(grab - 0.5) < 0.06
        oro[lin] *= 0.55
        rgb[banda] = oro[banda]
    return T.rgba(rgb * T.luz_arriba(nor, 0.06)[..., None])


def pintar_yelmo(pz, pos, nor, den):
    """El yelmo: el acero (como las placas) con la vista y los respiraderos recortados, el ribete de laton de la cimera."""
    if pz.op.get("laton"):
        img = T.acero(pz, pos, nor, den, sem=171, base="#9a7a3a", oxido=0.15, golpes=0.3)
        return img
    pz.op.setdefault("bordes_y", None)
    img = pintar_placa(pz, pos, nor, den)
    if pz.op.get("cresta"):
        return img
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    h, w = pos.shape[:2]
    reg = _region(pz, h)[:, None] * np.ones((1, w), int)
    delante = (nor[..., 2] > 0.35) & (reg == 0)
    yelmo = pz.op.get("yelmo")
    v0, v1 = VISTA_Y
    a = img[..., 3]
    rgb = img[..., :3]
    if yelmo == "almete":
        vista = delante & (y > v0) & (y < v1) & (np.abs(x) < 1.78)
        # el canto de la vista (por debajo, la visera que sale; por arriba, el borde del casco)
        lab = delante & (np.abs(x) < 1.9) & (((y > v1) & (y < v1 + 0.16)) | ((y < v0) & (y > v0 - 0.12)))
        rgb[lab] = np.minimum(255, rgb[lab] * 1.4 + 10)
        # los respiraderos: ranuras a su derecha (x negativa)
        resp = np.zeros_like(vista)
        for fila in range(4):
            yc = 28.45 - 0.36 * fila
            for col in range(3):
                xc = -0.72 - 0.48 * col
                resp |= delante & (np.abs(y - yc) < 0.055) & (np.abs(x - xc) < 0.17)
        # y agujeros redondos a la izquierda
        for fila in range(3):
            for col in range(4):
                xc, yc = 0.75 + 0.33 * col + 0.16 * (fila % 2), 28.4 - 0.34 * fila
                resp |= delante & ((x - xc) ** 2 + (y - yc) ** 2 < 0.075 ** 2)
        a[vista | resp] = 0
        # el canto vuelto de abajo del yelmo
        canto = y < 26.7
        rgb[canto] = np.minimum(255, rgb[canto] * 1.3 + 8)
    elif yelmo == "yelmo_gigante":
        # (parte 13h1) el gran yelmo: dos ranuras de vista, la cruz de refuerzo (una banda que baja por en medio y otra por encima
        # de la vista) remachada, respiraderos redondos abajo a los dos lados y las bandas de bronce de arriba y de abajo
        vista = delante & (y > v0) & (y < v1 + 0.04) & (np.abs(x) < 1.7) & (np.abs(x) > 0.24)
        resp = np.zeros_like(vista)
        for s in (-1, 1):
            for fila in range(4):
                for col in range(3):
                    xc, yc = s * (0.62 + 0.32 * col + 0.16 * (fila % 2)), 28.4 - 0.36 * fila
                    resp |= delante & ((x - xc) ** 2 + (y - yc) ** 2 < 0.07 ** 2)
        a[vista | resp] = 0
        en_v = (np.abs(x) < 0.3) & (y > 26.8) & (y < 31.6)
        en_h = (y > v1 + 0.04) & (y < v1 + 0.46) & (np.abs(x) < 2.0)
        cruz = delante & (en_v | en_h) & (a > 0)
        rgb[cruz] = np.minimum(255, rgb[cruz] * 1.45 + 16)
        # (los cantos de la cruz: una linea de luz arriba y a su izquierda, sombra abajo y a su derecha)
        borde = delante & (a > 0) & ~cruz & (
            ((np.abs(np.abs(x) - 0.33) < 0.05) & (y > 26.8) & (y < 31.6)) |
            (((np.abs(y - (v1 + 0.49)) < 0.05) | (np.abs(y - (v1 + 0.01)) < 0.04)) & (np.abs(x) < 2.0)))
        rgb[borde] *= 0.45
        luz = delante & cruz & (((x > 0.18) & en_v) | ((y > v1 + 0.36) & en_h))
        rgb[luz] = np.minimum(255, rgb[luz] * 1.25 + 14)
        for yc in (27.25, 28.05, 30.45, 31.25):
            rem = delante & (x ** 2 + (y - yc) ** 2 < 0.1 ** 2)
            rgb[rem] = T.rampa(np.clip(0.5 + (y[rem] - yc) * 4, 0, 1), ["#3a3833", "#7a756a", "#c6bfac"])
        for s in (-1, 1):
            rem = delante & ((x - s * 1.5) ** 2 + (y - (v1 + 0.25)) ** 2 < 0.1 ** 2)
            rgb[rem] = T.rampa(np.clip(0.5 + (y[rem] - (v1 + 0.25)) * 4, 0, 1), ["#3a3833", "#7a756a", "#c6bfac"])
        bronce = T.rampa(T.ruido3(pos, 0.3, 187, 2), ["#4a341a", "#7a5a2c", "#a07a40"])
        # (la banda de bronce de abajo; la de arriba la tapa la corona)
        banda = y < 26.95
        rgb[banda] = bronce[banda] * (0.85 + 0.3 * T.ruido3(pos[banda], 0.2, 189, 2))[..., None]
    elif yelmo == "cimera":
        vista = delante & (y > v0) & (y < v1) & (np.abs(x) < 1.62) & (np.abs(x) > 0.27)
        resp = np.zeros_like(vista)
        for s in (-1, 1):
            cx, cy = s * 0.98, 27.85
            for k in range(-3, 4):
                resp |= delante & ((x - cx) ** 2 + (y - (cy + 0.2 * k)) ** 2 < 0.06 ** 2)
                resp |= delante & ((x - (cx + 0.2 * k)) ** 2 + (y - cy) ** 2 < 0.06 ** 2)
        a[vista | resp] = 0
        # el ribete de laton: alrededor de las ranuras, la cruz de los respiraderos y el borde de abajo
        laton = T.rampa(T.ruido3(pos, 0.3, 177, 2), ["#5f4a22", "#8f7034", "#b8924c"])
        rib = delante & (((y > v0 - 0.14) & (y < v0)) | ((y > v1) & (y < v1 + 0.14))) & (np.abs(x) < 1.75)
        for s in (-1, 1):
            cx, cy = s * 0.98, 27.85
            rib |= delante & (((np.abs(x - cx) < 0.13) & (np.abs(y - cy) < 0.75)) | ((np.abs(y - cy) < 0.13)
                                                                                       & (np.abs(x - cx) < 0.75))) & (a > 0)
        rib |= (y < 26.62)
        rgb[rib] = laton[rib]
    img[..., :3] = rgb
    img[..., 3] = a
    return img


def pintar_forro(pz, pos, nor, den):
    """Lo de dentro del yelmo: oscuro (el acolchado y la sombra)."""
    t = 0.7 + 0.3 * T.ruido3(pos, 0.6, 181, 3)
    rgb = T.col("#141110") * t[..., None]
    return T.rgba(rgb)


def pintar_capa(pz, pos, nor, den):
    forro = pz.op.get("forro")
    h, w = pos.shape[:2]
    x, y = pos[..., 0], pos[..., 1]
    base = "#3a1416" if forro else ("#24345a" if CAPITAN else "#4a1416" if GIGANTE else "#223050")
    img = T.tela(pz, pos, nor, den, sem=191 if forro else 193, base=base, sucio=1.0)
    rgb = img[..., :3]
    # los pliegues (luz y sombra)
    pl = 1 + 0.16 * np.cos(2 * math.pi * x / 1.75 + 1.3 + 0.6) * np.clip((22.0 - y) / 9.0, 0, 1)
    rgb[:] = rgb * pl[..., None]
    a, corte = T.borde_roto(h, w, 197 if not forro else 197, hondo=22.0)
    if forro:
        a = a[:, ::-1]
        corte = corte[::-1]
    else:
        an = np.vectorize(_capa_ancho)(y)
        Yg = np.mgrid[0:h, 0:w][0] + 0.5
        cen = (np.abs(x) > an - 0.32) | ((Yg > corte[None, :] - 9) & (Yg < corte[None, :] - 3))
        oro = T.col("#8a6430" if GIGANTE else H.ORO) * (0.72 + 0.35 * T.ruido3(pos, 0.5, 199, 3))[..., None]
        sucio = np.clip((11.0 - y) / 6.0, 0, 1)[..., None]
        oro = oro * (1 - 0.5 * sucio) + T.col("#3d3026") * 0.5 * sucio
        rgb[cen] = oro[cen]
        if CAPITAN:
            # el arbol aureo en la espalda (visto desde detras: x al reves)
            em = H._emblema(pos * np.array([-1.0, 1.0, 1.0]), (0.0, 18.2), 6.0)
            rgb[em] = oro[em] * 0.95
            from scipy import ndimage
            bord = ndimage.binary_dilation(em, iterations=1) & ~em
            rgb[bord] *= 0.55
    # gastada, rota (agujeros) y la sangre seca
    gast = np.clip((T.ruido3(pos, 1.6, 201, 3) - 0.55) * 2.5, 0, 1)
    rgb[:] = rgb * (1 + 0.2 * gast[..., None])
    san = np.clip((T.ruido3(pos, 1.0, 203, 4) - 0.7) * 4, 0, 1)
    rgb[:] = rgb * (1 - 0.5 * san[..., None]) + T.col("#3a1512") * 0.5 * san[..., None]
    img[..., :3] = rgb
    img[..., 3] = a
    return img


def pintar_crin(pz, pos, nor, den):
    """Crines rojas: hebras a lo largo (u de lado a lado: cada columna, una hebra), puntas sueltas abajo."""
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w].astype(float) + 0.5
    k = pz.op.get("crin", 0)
    heb = T.azar(1, w, 211 + k)[0]
    tono = 0.7 + 0.45 * heb[None, :] + 0.1 * (T.ruido2(h, w, 6, 213 + k, 2) - 0.5)
    rgb = T.col("#7a1414") * tono[..., None]
    rgb *= (1.0 + 0.25 * np.cos(Xg / w * math.pi * 6))[..., None]
    largo = 0.78 + 0.22 * T.azar(1, w, 217 + k)[0]
    a = np.where(Yg / h < largo[None, :], 255.0, 0.0)
    huecos = T.azar(h // 4 + 1, w, 219 + k).repeat(4, axis=0)[:h] > 0.9
    a[huecos] = 0
    out = T.rgba(rgb, a)
    return out


# ------------------------------------------------------------------ hacer, guardar y ver

def hacer(con=GRUPOS, capitan=False):
    global CAPITAN
    CAPITAN = capitan
    ps = piezas(con)
    for p in ps:
        p.normales()
    alto = M.empaquetar(ps, ATLAS)
    tex = M.pintar_atlas(ps, ATLAS, alto)
    CAPITAN = False
    return ps, tex


def guardar():
    esq = esqueleto()
    ps, tex = hacer()
    _, tex_c = hacer(capitan=True)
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
    Image.fromarray(tex, "RGBA").save(os.path.join(ASSETS, "textures", "entity", NOMBRE + ".png"), optimize=True)
    Image.fromarray(tex_c, "RGBA").save(os.path.join(ASSETS, "textures", "entity", NOMBRE + "_capitan.png"), optimize=True)
    n = sum(len(p.P) for p in ps)
    print("caballero acorazado: %d piezas, %d puntos, %d caras, textura %dx%d -> %s" % (
        len(ps), n, sum(len(p.caras) for p in ps), tex.shape[1], tex.shape[0], os.path.relpath(ruta, RAIZ)))


CAMARAS = {"frente": ((0.25, 1.35, 2.9), (0, 1.0, 0), 36), "lado": ((-3.0, 1.3, 0.2), (0, 1.0, 0), 36),
           "tres_cuartos": ((-2.0, 1.55, 2.3), (0, 1.05, 0), 36), "espalda": ((0.9, 1.5, -2.8), (0, 1.0, 0), 36),
           "cara": ((0.35, 1.86, 1.25), (0, 1.8, 0.05), 22)}


def vistas(carpeta, pose=None, nombre="caballero", con=("almete", "capa"), noche=False, camaras=None, capitan=False):
    import vista_malla as V
    os.makedirs(carpeta, exist_ok=True)
    esq = esqueleto()
    ps, tex = hacer(GRUPOS, capitan=capitan)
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
        vistas(carpeta, nombre="cimera", con=("cimera",), camaras=("frente", "tres_cuartos", "cara"))
        vistas(carpeta, nombre="capitan", con=("almete", "capa", "penacho"), capitan=True,
               camaras=("tres_cuartos", "espalda"))
    else:
        guardar()
