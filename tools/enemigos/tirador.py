"""El ballestero y el arquero huecos (parte 13e1; el formulario de los enemigos de la Ciudad Portuaria: "ballesteros y arqueros"):
los tiradores de la guarnicion del castillo, huecos como el soldado (la misma cara seca con los ojos que brillan en el fondo de
las cuencas), pero sin la cota ni la sobreveste: el gambeson acolchado de lino (las costuras del acolchado en canales, sucio y
manchado) hasta medio muslo, las mangas acolchadas, los brazales de cuero, el cinturon con su bolsa, las calzas y las botas.

  el ballestero (`ballestero`)  sobre el gambeson, la brigantina (el pano azul de la guarnicion con las filas de remaches de laton
                                de las placas de dentro, las correas de delante con sus hebillas), la cofia de malla y encima el
                                bacinete (el casco en punta); a la cadera derecha, la aljaba de los virotes (una caja de cuero con
                                los virotes de punta abajo y las plumas de cuero arriba)
  el arquero (`arquero`)        la capucha de lana verde con su esclavina corta sobre los hombros; a la espalda, la aljaba de las
                                flechas (un tubo de cuero que asoma sobre el hombro derecho, las flechas con sus plumas de ganso), y
                                la correa que la cruza por el pecho

El esqueleto es el del soldado (los mismos huesos y en el mismo orden: valen sus herramientas, lo que le pasa, su muerte en ceniza
y los criticos que recibe). Lo de cada uno son grupos de la malla (`GRUPOS`); el color del gambeson, de su textura (`PALETAS`).

    python3 tools/enemigos/tirador.py                  # assets/darkcraft/cuerpos/tirador_hueco.json y sus texturas
    python3 tools/enemigos/tirador.py --vistas DIR     # dibujos sin el juego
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
NOMBRE = "tirador_hueco"
ATLAS = 512
_interp, _seccion_y = H._interp, H._seccion_y

# lo que puede llevar (grupos de las partes de la malla)
BALLESTERO = ("cofia", "bacinete", "brigantina", "aljaba_virotes")
ARQUERO = ("capucha", "aljaba_flechas")
GRUPOS = BALLESTERO + ARQUERO

# los colores de cada textura: el gambeson, la brigantina, la capucha
PALETAS = {
    "ballestero": {"gambeson": "#5d4c35", "brigantina": "#25324c", "capucha": "#3c4a31"},
    "arquero": {"gambeson": "#5e4532", "brigantina": "#25324c", "capucha": "#3c4a31"},
}
PAL = PALETAS["ballestero"]       # (la pone `hacer`)


def esqueleto():
    return H.esqueleto()


def suave(s):
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3 - 2 * s)


# ------------------------------------------------------------------ el gambeson (mas holgado que la cota)

GROSOR = 0.1      # lo que abulta el acolchado sobre la forma del soldado


def pieza_tronco():
    pz = M.Pieza("gambeson", 16.8 * D, 10.2 * D, pintor=pintar_gambeson, parte="cuerpo", tronco=True)
    secs = []
    for y in np.arange(25.5, 15.55, -0.45):
        rx, zf, zb, e, zc = H.tronco(y)
        g = GROSOR * suave((25.4 - y) / 0.8)
        secs.append(_seccion_y(y, rx + g, rx + g, zf + g, zb + g, e, cz=zc))
    M.tubo(pz, secs, 28, H.pesos_tronco, th0=0.0)
    return pz


def pieza_falda(lado):
    """La falda del gambeson hasta medio muslo, en dos mitades (cada una sigue a su muslo, como la de la cota)."""
    pz = M.Pieza("falda_" + lado, 9.4 * D, 5.0 * D, pintor=pintar_gambeson, parte="cuerpo", falda=True)
    filas = []
    ys = np.linspace(16.5, 11.9, 11)
    fis = np.linspace(math.radians(270), math.radians(90), 13) if lado == "d" else np.linspace(math.radians(90), math.radians(-90), 13)
    for y in ys:
        rx, zf, zb, zc = (_interp(H.FALDA, y, k) for k in (1, 2, 3, 4))
        rx, zf, zb = rx + GROSOR, zf + GROSOR, zb + GROSOR
        fila = []
        for fi in fis:
            c, s = math.cos(fi), math.sin(fi)
            e = 2.3
            a = rx * math.copysign(abs(c) ** (2 / e), c)
            b = (zf if s >= 0 else zb) * math.copysign(abs(s) ** (2 / e), s)
            fila.append((a, y, zc + b))
        filas.append(fila)

    def pesos(p, f, c):
        w = M.suave((15.8 - p[1]) / 4.2)
        w *= 0.45 + 0.55 * M.suave(abs(p[0]) / 1.6)
        return ("cadera", "muslo_" + lado, 1 - 0.72 * w)
    M.lamina(pz, np.array(filas), pesos)
    return pz


def pieza_manga(lado):
    """La manga acolchada del hombro al codo (la forma de la manga de malla del soldado, algo mas gorda)."""
    s = -1 if lado == "d" else 1
    pz = M.Pieza("manga_" + lado, 6.6 * D, 5.8 * D, pintor=pintar_gambeson, parte="cuerpo", manga=True)
    tabla = [(25.35, 0.98, 1.02), (24.4, 1.05, 1.07), (23.0, 0.98, 1.0), (21.5, 0.9, 0.94), (20.3, 0.88, 0.92),
             (19.85, 0.92, 0.95)]
    secs = []
    for y in np.linspace(25.35, 19.85, 12):
        rx, rz = _interp(tabla, y, 1), _interp(tabla, y, 2)
        cz = float(np.interp(y, [19.85, 25.35], [-0.35, -0.3]))
        secs.append(_seccion_y(y, rx, rx, rz, rz, 2.0, cx=s * H._brazo_x(y), cz=cz))
    M.tubo(pz, secs, 14, H.pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_antebrazo(lado):
    pz = H.pieza_gambeson(lado)
    pz.pintor = pintar_gambeson
    pz.op["manga"] = True
    return pz


# ------------------------------------------------------------------ lo del ballestero

def pieza_brigantina():
    """La brigantina: un sayo sin mangas de pano sobre placas remachadas, del cuello a la cintura, por encima del gambeson."""
    pz = M.Pieza("brigantina", 17.6 * D, 7.6 * D, pintor=pintar_brigantina, parte="cuerpo", grupo="brigantina")
    secs = []
    for y in np.arange(25.1, 17.75, -0.35):
        rx, zf, zb, e, zc = H.tronco(y)
        g = GROSOR + 0.2 * suave((25.0 - y) / 0.7)
        secs.append(_seccion_y(y, rx + g, rx + g, zf + g + 0.02, zb + g, e, cz=zc))
    M.tubo(pz, secs, 30, H.pesos_tronco, th0=0.0)
    return pz


def pieza_cofia():
    pz = H.pieza_cofia()
    pz.grupo = "cofia"
    pz.parte = "cofia"
    return pz


# el bacinete: un casco que acaba en punta, la punta un poco hacia atras (encima de la cofia: por todas partes por fuera de ella)
# (radio, y, centro en z)
BACINETE = [(0.03, 32.86, -0.36), (0.36, 32.62, -0.31), (0.76, 32.22, -0.21), (1.18, 31.68, -0.09), (1.56, 31.08, 0.03),
            (1.86, 30.48, 0.1), (2.08, 29.92, 0.14), (2.2, 29.47, 0.16), (2.25, 29.17, 0.16), (2.27, 29.02, 0.16),
            (2.22, 28.94, 0.16), (2.12, 29.0, 0.16)]


def pieza_bacinete():
    pz = M.Pieza("bacinete", 22.5 * D, 7.0 * D, pintor=pintar_bacinete, parte="bacinete", grupo="bacinete")
    secs = []
    for r, y, zc in BACINETE:
        secs.append(((0.0, y, zc), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), M.superelipse(r, r, r * 1.12, r * 1.18)))
    M.tubo(pz, secs, 24, lambda p, k: ("cabeza", "cabeza", 1.0), th0=-math.pi / 2)
    return pz


def _flecha(pz, base, dirr, largo, r, plumas, huesos, vanos=3, color_v=(0.0, 1.0)):
    """Un astil (un tubo fino de `base` a lo largo de `dirr`) y, en la punta de arriba, las plumas (`vanos` laminas alrededor): lo
    que asoma de la aljaba."""
    d = np.asarray(dirr, float)
    d = d / np.linalg.norm(d)
    e1, e2 = M.marco(d, (1.0, 0.0, 0.0) if abs(d[0]) < 0.9 else (0.0, 0.0, 1.0))
    e1, e2 = np.asarray(e1), np.asarray(e2)
    secs = []
    for f in (0.0, 1.0):
        c = np.asarray(base, float) + d * largo * f
        secs.append((c, e1, e2, M.superelipse(r, r, r, r)))
    # (el astil en la franja de arriba de la pieza; las plumas, abajo)
    M.tubo(pz, secs, 4, huesos, v0=color_v[0], v1=color_v[0] + 0.2, tapa_fin=True)
    p0 = np.asarray(base, float) + d * (largo - plumas[0])
    p1 = np.asarray(base, float) + d * (largo - 0.08)
    for k in range(vanos):
        a = 2 * math.pi * k / vanos + 0.4
        n = e1 * math.cos(a) + e2 * math.sin(a)
        alto = plumas[1]
        rej = np.array([[p0, p0 + n * alto], [p1, p1 + n * alto * 0.85]])
        M.lamina(pz, rej, lambda p, f, c: huesos(p, 0), v0=0.3, v1=1.0)
        M.lamina(pz, rej[:, ::-1], lambda p, f, c: huesos(p, 0), v0=0.3, v1=1.0)


ALJV_ARRIBA = np.array([-2.4, 18.95, -2.35])
ALJV_ABAJO = np.array([-2.5, 14.45, -2.6])


def pieza_aljaba_virotes():
    """La aljaba de los virotes detras de la cadera derecha: una caja de cuero sobre madera, mas ancha arriba, colgada del
    cinturon (arriba junto a el, abajo por fuera de la falda), con los virotes de punta abajo (asoman los culos con sus aletas
    de cuero, algo echados hacia atras: si siguieran la aljaba se meterian en la espalda)."""
    caja = M.Pieza("aljaba_v", 6.4 * D, 4.8 * D, pintor=pintar_aljaba, parte="cuerpo", grupo="aljaba_virotes")
    huesos = lambda p, k: ("cadera", "cadera", 1.0)  # noqa: E731
    eje = ALJV_ABAJO - ALJV_ARRIBA
    largo = float(np.linalg.norm(eje))
    t = eje / largo
    e1, e2 = M.marco(t, (0.0, 0.0, 1.0))
    secs = []
    for f, a, b in ((0.0, 1.16, 0.6), (0.06, 1.2, 0.64), (0.4, 1.1, 0.6), (0.82, 0.98, 0.54), (0.97, 0.9, 0.5),
                    (1.0, 0.7, 0.38)):
        secs.append((ALJV_ARRIBA + eje * f, e1, e2, M.superelipse(a, a, b, b, 3.4)))
    M.tubo(caja, secs, 16, huesos, th0=0.0, tapa_fin=True)
    vir = M.Pieza("virotes", 3.2 * D, 2.4 * D, pintor=pintar_virotes, parte="cuerpo", grupo="aljaba_virotes")
    rng = np.random.default_rng(9)
    for k in range(7):
        u = (k % 4 - 1.5) / 1.5 * 0.78
        w = (k // 4 - 0.5) * 0.46
        base = ALJV_ARRIBA + t * 0.75 + np.asarray(e1) * u + np.asarray(e2) * w
        d = np.array([0.03 + rng.uniform(-0.08, 0.08), 1.0, -0.1 + rng.uniform(-0.05, 0.03)])
        _flecha(vir, base, d, 1.9 + rng.uniform(-0.15, 0.2), 0.11, (0.85, 0.32), huesos, vanos=2)
    return [caja, vir]


# ------------------------------------------------------------------ lo del arquero

def pieza_capucha():
    """La capucha de lana con su esclavina corta (la forma de la cofia, algo mas holgada; la punta cae por detras)."""
    pz = M.Pieza("capucha", 22.0 * D, 8.0 * D, pintor=pintar_capucha, parte="capucha", grupo="capucha")
    secs = []
    ys = [31.12, 30.95, 30.7, 30.4, 30.0, 29.55, 29.05, 28.5, 28.0, 27.6, 27.25, 26.95, 26.72, 26.48, 26.2, 25.92, 25.6,
          25.25, 24.85, 24.42, 24.02, 23.5]
    for y in ys:
        rx, zf, zb, zc, e = (_interp(H.COFIA, y, k) for k in (1, 2, 3, 4, 5))
        zb2 = zb + 0.16 * suave((y - 29.0) / 1.6)
        g = 0.06 + 0.08 * suave((25.6 - y) / 1.4)
        secs.append(_seccion_y(y, rx + g, rx + g, zf + g, zb2 + g, e, cz=zc))
    M.tubo(pz, secs, 26, H.pesos_cabeza, th0=-math.pi / 2)
    return pz


# la aljaba de las flechas: a la espalda, de la cadera izquierda al hombro derecho (asoma por encima del hombro)
ALJ_ABAJO = np.array([1.45, 16.9, -2.95])
ALJ_ARRIBA = np.array([-1.55, 25.6, -3.05])


def pieza_aljaba_flechas():
    tubo = M.Pieza("aljaba_f", 5.6 * D, 9.4 * D, pintor=pintar_aljaba, parte="cuerpo", grupo="aljaba_flechas", tubo=True)
    huesos = lambda p, k: ("pecho", "pecho", 1.0) if p[1] > 19.5 else ("pecho", "cintura", 0.7)  # noqa: E731
    d = ALJ_ARRIBA - ALJ_ABAJO
    largo = float(np.linalg.norm(d))
    d = d / largo
    e1, e2 = M.marco(d, (0.0, 0.0, 1.0))
    secs = []
    for f, r in ((0.0, 0.5), (0.02, 0.72), (0.5, 0.78), (0.97, 0.82), (1.0, 0.86)):
        c = ALJ_ABAJO + d * largo * f
        secs.append((c, e1, e2, M.superelipse(r, r, r * 0.86, r * 0.86)))
    M.tubo(tubo, secs, 14, huesos, th0=0.0, tapa_ini=True)
    fle = M.Pieza("flechas", 3.6 * D, 2.6 * D, pintor=pintar_flechas, parte="cuerpo", grupo="aljaba_flechas")
    rng = np.random.default_rng(17)
    for k in range(9):
        a = 2 * math.pi * k / 9
        rr = 0.52 * (0.4 + 0.6 * (k % 3) / 2)
        base = ALJ_ARRIBA - d * 0.4 + np.asarray(e1) * rr * math.cos(a) + np.asarray(e2) * rr * 0.86 * math.sin(a)
        dd = d + np.array([rng.uniform(-0.1, 0.1), 0.0, rng.uniform(-0.08, 0.08)])
        _flecha(fle, base, dd, 2.5 + rng.uniform(-0.2, 0.25), 0.08, (1.45, 0.36), huesos)
    # la correa: del hombro derecho por el pecho a la cadera izquierda (y por detras, al tubo)
    cor = M.Pieza("correa", 1.0 * D, 12.0 * D, pintor=pintar_correa, parte="cuerpo", grupo="aljaba_flechas")
    for lado, (xa, ya), (xb, yb) in ((1, (-2.05, 25.25), (2.6, 18.5)), (-1, (-2.0, 25.25), (2.2, 18.9))):
        filas = []
        for f in np.linspace(0.0, 1.0, 14):
            x = xa + (xb - xa) * f
            y = ya + (yb - ya) * f
            fila = []
            for o in (-0.22, 0.22):
                xx, yy = x + o * 0.75, y + o * 0.66
                z = H.frente_tronco(xx, yy, lado) + lado * (GROSOR + 0.12)
                fila.append((xx, yy, z) if lado > 0 else (xx, yy, z))
            filas.append(fila if lado > 0 else fila[::-1])
        M.lamina(cor, np.array(filas), lambda p, f, c: H.pesos_tronco(p))
    return [tubo, fle, cor]


# ------------------------------------------------------------------ todo junto

def piezas(con=GRUPOS):
    ps = [pieza_tronco(), pieza_falda("d"), pieza_falda("i")]
    for lado in ("d", "i"):
        ps += [pieza_manga(lado), pieza_antebrazo(lado), H.pieza_brazal(lado), H.pieza_mano(lado), H.pieza_pulgar(lado),
               H.pieza_pierna(lado)]
        ps += H.pieza_bota(lado)
    ps += [H.pieza_forro(), H.pieza_cara()]
    ps += H.pieza_ojos()
    ps += H.pieza_cinturon()
    if "brigantina" in con:
        ps.append(pieza_brigantina())
    if "cofia" in con:
        ps.append(pieza_cofia())
    if "bacinete" in con:
        ps.append(pieza_bacinete())
    if "aljaba_virotes" in con:
        ps += pieza_aljaba_virotes()
    if "capucha" in con:
        ps.append(pieza_capucha())
    if "aljaba_flechas" in con:
        ps += pieza_aljaba_flechas()
    return ps


# ------------------------------------------------------------------ los pintores

def pintar_gambeson(pz, pos, nor, den):
    """El gambeson de lino acolchado: los canales del acolchado (el surco cosido oscuro y el bulto con su luz; en el cuerpo y la
    falda, de arriba abajo; en las mangas, a lo largo del brazo), costuras de traves cada tanto, el lino gastado y descolorido,
    sucio de barro abajo y de sangre seca, algun roto con el relleno asomando."""
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w].astype(float) + 0.5
    manga = pz.op.get("manga")
    n = max(4, int(round(w / ((0.62 if manga else 0.72) * D))))
    f = (Xg / w * n) % 1.0
    bulto = np.sin(f * math.pi)
    tono = 0.7 + 0.34 * bulto + 0.12 * (T.ruido3(pos, 1.1, 501, 3) - 0.5)
    # (de traves: cada ~2,4 pixeles una costura que hace rombos alargados)
    trav = (np.abs(((pos[..., 1] / 2.4) + 0.25 * f) % 1.0 - 0.5) > 0.47)
    base = T.col(PAL["gambeson"])
    rgb = base * (0.55 + 0.6 * np.clip(tono, 0, 1.4))[..., None]
    cost = (f < 0.08) | trav
    rgb[cost] *= 0.52
    # las puntadas (claras) en las costuras
    pun = (f < 0.08) & ((Yg.astype(int) % 3) == 0)
    rgb[pun] = rgb[pun] * 0.5 + T.col("#8c7c5c") * 0.5
    # descolorido y gastado
    gas = np.clip((T.ruido3(pos, 2.2, 503, 3) - 0.5) * 2.2, 0, 1)
    rgb = rgb * (1 + 0.2 * gas[..., None])
    # sucio de abajo (la falda) y sangre seca
    abajo = np.clip((14.5 - pos[..., 1]) / 3.0, 0, 1) * (0.5 + 0.6 * T.ruido3(pos, 1.3, 505, 3))
    rgb = rgb * (1 - 0.5 * abajo[..., None]) + T.col("#3a2e22") * 0.5 * abajo[..., None]
    san = np.clip((T.ruido3(pos, 0.8, 507, 4) - 0.7) * 4, 0, 1)
    rgb = rgb * (1 - 0.5 * san[..., None]) + T.col("#3b1612") * 0.5 * san[..., None]
    # rotos: el relleno de estopa asomando
    roto = T.ruido3(pos, 0.35, 509, 2) > 0.86
    rgb[roto] = T.col("#8a7c5e") * (0.7 + 0.4 * T.ruido3(pos[roto], 0.15, 511, 2))[..., None]
    img = T.rgba(rgb * T.luz_arriba(nor, 0.08)[..., None])
    if pz.op.get("falda"):
        # el bajo: ribeteado de cuero y algo deshilachado
        y = pos[..., 1]
        rib = y < 12.15
        img[rib, :3] = T.col("#3b2a1c") * (0.8 + 0.4 * T.ruido3(pos[rib], 0.4, 513, 2))[..., None]
    return img


def pintar_brigantina(pz, pos, nor, den):
    """La brigantina: el pano azul de la guarnicion (gastado, con manchas) sobre placas: las filas de remaches de laton (cada uno,
    una cabeza abombada con su brillo arriba a la izquierda y su sombra), el bulto de cada placa entre fila y fila, las correas
    de delante con sus hebillas, el ribete de cuero en los bordes y la cenefa de oro del cuello."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    img = T.tela(pz, pos, nor, den, sem=521, base=PAL["brigantina"], trama=0.07, sucio=0.0)
    rgb = img[..., :3]
    # las placas de dentro: una banda por fila (bulto con luz arriba y sombra abajo)
    fila = 0.95
    fy = ((y - 17.75) / fila) % 1.0
    rgb[:] = rgb * (0.82 + 0.3 * np.sin(fy * math.pi) ** 0.7)[..., None]
    rgb[fy < 0.06] *= 0.6
    # los remaches: en cada fila, uno cada 0,66 (delante y detras a lo largo de x; en los costados, de z)
    lado = np.abs(nor[..., 0]) > np.abs(nor[..., 2])
    s = np.where(lado, z * 1.0 + 40.0 * np.sign(x), x)
    paso = 0.66
    us = (s / paso) % 1.0
    vy = fy - 0.24
    du, dv = (us - 0.5) * paso, vy * fila
    d = np.sqrt(du ** 2 + dv ** 2)
    rem = d < 0.15
    brillo = np.clip(1.0 - ((du + 0.05) ** 2 + (dv - 0.05) ** 2) / 0.012, 0, 1)
    lat = T.col("#a8823e") * (0.62 + 0.6 * brillo[..., None])
    rgb[rem] = lat[rem]
    sombra = (d >= 0.15) & (d < 0.21) & (dv < 0.0)
    rgb[sombra] *= 0.6
    # las correas de delante (tres, de lado a lado del corte) con sus hebillas
    delante = nor[..., 2] > 0.4
    for yc in (24.05, 22.25, 20.45):
        cor = delante & (np.abs(y - yc) < 0.17) & (np.abs(x) < 0.95)
        rgb[cor] = T.col("#3a2818") * (0.85 + 0.3 * T.ruido3(pos[cor], 0.3, 523, 2))[..., None]
        heb = delante & (np.abs(y - yc) < 0.24) & (np.abs(x - 0.48) < 0.17)
        rgb[heb] = T.col("#8a7a5a")
        heb_d = delante & (np.abs(y - yc) < 0.12) & (np.abs(x - 0.48) < 0.08)
        rgb[heb_d] = T.col("#2c241a")
    corte = delante & (np.abs(x) < 0.05)
    rgb[corte] *= 0.4
    # el ribete de cuero de abajo y de las sisas, y la cenefa de oro del cuello
    rib = (y < 18.0)
    rgb[rib] = T.col("#33241a") * (0.85 + 0.3 * T.ruido3(pos[rib], 0.4, 525, 2))[..., None]
    cue = y > 24.75
    rgb[cue] = T.col(H.ORO) * (0.75 + 0.35 * T.ruido3(pos[cue], 0.5, 527, 3))[..., None]
    sis = (np.abs(np.abs(x) - (H.tronco(np.clip(y, 15.6, 25.5).mean())[0] + 0.1)) < 0.1) & (y > 22.0)
    rgb[sis] *= 0.75
    # sucio, sangre y el pano gastado donde roza
    gas = np.clip((T.ruido3(pos, 1.8, 529, 3) - 0.55) * 2.5, 0, 1)
    rgb[:] = rgb * (1 + 0.2 * gas[..., None])
    san = np.clip((T.ruido3(pos, 0.9, 531, 4) - 0.7) * 4, 0, 1)
    rgb[:] = rgb * (1 - 0.5 * san[..., None]) + T.col("#3a1512") * 0.5 * san[..., None]
    img[..., :3] = rgb
    return img


def pintar_bacinete(pz, pos, nor, den):
    img = T.acero(pz, pos, nor, den, sem=541, base="#50535a", oxido=0.36, golpes=0.65)
    y = pos[..., 1]
    # el borde de abajo, doblado (mas claro) y los agujeros de la cofia (remaches) alrededor
    canto = y < 28.86
    img[canto, :3] = np.minimum(255, img[canto, :3] * 1.25)
    ang = np.arctan2(pos[..., 2] - 0.1, pos[..., 0])
    rem = (np.abs(y - 29.05) < 0.07) & (np.abs(((ang / (2 * math.pi) * 18) % 1.0) - 0.5) < 0.13)
    img[rem, :3] = T.col("#2c2c2e")
    # la arista de delante a atras
    ar = (np.abs(pos[..., 0]) < 0.07) & (y > 30.2)
    img[ar, :3] = np.minimum(255, img[ar, :3] * 1.3)
    return img


def pintar_capucha(pz, pos, nor, den):
    """La capucha de lana verde: el hueco de la cara con el borde vuelto, gastada, sucia, algun remiendo; el borde de abajo de la
    esclavina, cortado a picos (como las de los arqueros)."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    img = T.tela(pz, pos, nor, den, sem=551, base=PAL["capucha"], trama=0.1, sucio=0.0)
    rgb = img[..., :3]
    re = np.sqrt((x / H.HUECO_X) ** 2 + ((y - H.HUECO_C[1]) / H.HUECO_Y) ** 2)
    delante = nor[..., 2] > 0.25
    hueco = (re < 1.05) & delante
    vuelta = (re >= 1.05) & (re < 1.2) & delante
    rgb[vuelta] = rgb[vuelta] * 1.3
    rgb[(re >= 1.2) & (re < 1.25) & delante] *= 0.6
    roce = np.clip((T.ruido3(pos, 1.2, 553, 3) - 0.58) * 3, 0, 1)
    rgb[:] = rgb * (1 + 0.22 * roce[..., None])
    mug = np.clip((T.ruido3(pos, 1.5, 555, 3) - 0.55) * 2, 0, 1)
    rgb[:] = rgb * (1 - 0.35 * mug[..., None]) + T.col("#2a2a1e") * 0.35 * mug[..., None]
    img[..., :3] = rgb
    a = np.where(hueco, 0.0, 255.0)
    # el borde de abajo, a picos (dientes de 0,7 de ancho alrededor)
    ang = np.arctan2(z, x)
    dien = np.abs(((ang / (2 * math.pi) * 26) % 1.0) - 0.5) * 2
    corte = 23.55 + 0.55 * dien + 0.12 * (T.ruido3(pos, 0.3, 557, 2) - 0.5)
    a[y < corte] = 0.0
    img[..., 3] = a
    return img


def pintar_aljaba(pz, pos, nor, den):
    """La aljaba: cuero oscuro con sus costuras, el canto de arriba reforzado y, la de las flechas, dos aros de cuero."""
    img = T.cuero(pz, pos, nor, den, sem=561, base="#47301f", gastado=0.55)
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w]
    cos = (np.abs(Xg - w * 0.5) < 0.6) & (Yg % 3 == 0)
    img[cos, :3] = T.col("#8a7a5c")
    arriba = Yg < h * 0.07
    img[arriba, :3] = img[arriba, :3] * 0.6 + T.col("#2b1d13") * 0.4
    if pz.op.get("tubo"):
        for f in (0.3, 0.72):
            aro = np.abs(Yg - h * f) < 1.2
            img[aro, :3] = img[aro, :3] * 0.55 + T.col("#2b1d13") * 0.45
    return img


def _astil_y_plumas(pz, pos, nor, den, plumas, punta):
    """El astil (la franja de arriba de la pieza: madera) y las plumas (lo de abajo): a franjas, con su canon."""
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w].astype(float) + 0.5
    v = Yg / h
    rgb = np.zeros((h, w, 3))
    astil = v < 0.3
    madera = T.col("#8f6c46") * (0.8 + 0.35 * T.ruido3(pos, 0.25, 571, 2))[..., None]
    rgb[astil] = madera[astil]
    # (el culatin, mas oscuro, y el hilo que ata las plumas)
    rgb[astil & (Xg < w * 0.12)] *= 0.55
    pl = ~astil
    fr = (Xg / w)
    barbas = 0.85 + 0.2 * np.sin(fr * 60.0 + Yg * 1.7)
    c = np.where((Xg / w < 0.5)[..., None], T.col(plumas[0]), T.col(plumas[1]))
    rgb[pl] = (c * barbas[..., None])[pl]
    # el canon (la linea de en medio de cada pluma) y el borde recortado
    can = pl & (np.abs(((Yg - 0.3 * h) / (0.7 * h)) - 0.06) < 0.04)
    rgb[can] *= 0.7
    img = T.rgba(rgb * T.luz_arriba(nor, 0.06)[..., None])
    corte = pl & (((Yg - 0.3 * h) / (0.7 * h)) > 0.92 - 0.5 * np.abs(fr - 0.5))
    img[corte, 3] = 0
    return img


def pintar_virotes(pz, pos, nor, den):
    return _astil_y_plumas(pz, pos, nor, den, ("#6a4a30", "#4a3222"), punta=False)


def pintar_flechas(pz, pos, nor, den):
    return _astil_y_plumas(pz, pos, nor, den, ("#d6d0c2", "#6e6a5e"), punta=False)


def pintar_correa(pz, pos, nor, den):
    img = T.cuero(pz, pos, nor, den, sem=581, base="#3d2a1b", gastado=0.5)
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w]
    cos = ((Xg == 0) | (Xg == w - 1)) & (Yg % 3 == 0)
    img[cos, :3] = T.col("#8a7a5c")
    return img


# ------------------------------------------------------------------ guardar y ver

def hacer(con=GRUPOS, paleta="ballestero"):
    global PAL
    PAL = PALETAS[paleta]
    ps = piezas(con)
    for p in ps:
        p.normales()
    alto = M.empaquetar(ps, ATLAS)
    tex = M.pintar_atlas(ps, ATLAS, alto)
    PAL = PALETAS["ballestero"]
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
        _, t = (ps, tex) if paleta == "ballestero" else hacer(paleta=paleta)
        Image.fromarray(t, "RGBA").save(os.path.join(ASSETS, "textures", "entity", NOMBRE + "_" + paleta + ".png"), optimize=True)
    n = sum(len(p.P) for p in ps)
    print("tirador hueco: %d piezas, %d puntos, %d caras, textura %dx%d -> %s" % (
        len(ps), n, sum(len(p.caras) for p in ps), tex.shape[1], tex.shape[0], os.path.relpath(ruta, RAIZ)))


CAMARAS = {"frente": ((0.25, 1.35, 2.9), (0, 1.0, 0), 36), "lado": ((-3.0, 1.3, 0.2), (0, 1.0, 0), 36),
           "tres_cuartos": ((-2.0, 1.55, 2.3), (0, 1.05, 0), 36), "espalda": ((0.9, 1.5, -2.8), (0, 1.0, 0), 36),
           "cara": ((0.3, 1.8, 1.25), (0, 1.77, 0.05), 20)}


def vistas(carpeta, pose=None, nombre="ballestero", con=BALLESTERO, noche=False, camaras=None, paleta="ballestero"):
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
        vistas(carpeta, nombre="arquero", con=ARQUERO, paleta="arquero")
    else:
        guardar()
