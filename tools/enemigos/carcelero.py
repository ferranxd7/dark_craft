"""El carcelero (parte 13f1; el formulario de los enemigos de la Ciudad Portuaria: "verdugos y carceleros"): el que guarda las
mazmorras del castillo, hueco como los soldados (la cara seca con los ojos que brillan en el fondo de las cuencas), gordo y con el
farol en la mano: el jubon de cuero tachonado sin mangas (con la tripa, los tachones en filas, el cordon de delante y la falda
hasta medio muslo cortada en lengüetas), la camisa de lino con las mangas remangadas, los antebrazos desnudos con las muñequeras
de cuero, la cofia de cuero con su esclavina, el cinturon bajo la tripa con el aro de las llaves, los grilletes colgados y la
bolsa, los calzones y las botas.

El esqueleto es el del soldado (los mismos huesos y en el mismo orden: valen sus herramientas, lo que le pasa, su muerte en ceniza
y los criticos que recibe). Dos texturas: el cuero pardo (`carcelero`) y el negro (`carcelero_negro`). Lo que lleva (de
`tools/combate/armas3d.py`): la porra herrada o el bracamarte en la mano derecha y el farol en la izquierda (lo cuelga el juego).

    python3 tools/enemigos/carcelero.py               # cuerpos/carcelero.json y sus dos texturas
    python3 tools/enemigos/carcelero.py --vistas DIR  # dibujos sin el juego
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
import verdugo as V  # noqa: E402

RAIZ = H.RAIZ
ASSETS = H.ASSETS
D = M.DENS
NOMBRE = "carcelero"
ATLAS = 512
_interp, _seccion_y = H._interp, H._seccion_y

# los colores de cada textura: el cuero del jubon y de la cofia, los tachones, la camisa, los calzones
PALETAS = {
    "pardo": {"cuero": "#4a3220", "tachon": "#9a7a3e", "camisa": "#8c826c", "calzon": "#3b3228", "sufijo": ""},
    "negro": {"cuero": "#262220", "tachon": "#6c6c72", "camisa": "#7e776a", "calzon": "#2f2a25", "sufijo": "_negro"},
}
PAL = PALETAS["pardo"]          # (la pone `hacer`)


def esqueleto():
    return H.esqueleto()


suave = V.suave
_g = V._g

# ------------------------------------------------------------------ el tronco (gordo: la tripa)

# y, medio ancho, delante, detras, lo cuadrada que es, el centro en z (lo de dentro del jubon)
TRONCO = [(25.5, 2.55, 1.2, 1.55, 2.3, -0.3), (25.0, 3.7, 1.55, 1.9, 2.5, -0.28), (24.3, 3.85, 2.0, 2.15, 2.6, -0.24),
          (23.4, 3.62, 2.3, 2.2, 2.45, -0.18), (22.5, 3.5, 2.5, 2.15, 2.4, -0.12), (21.6, 3.45, 2.72, 2.1, 2.3, -0.06),
          (20.6, 3.46, 3.02, 2.05, 2.25, 0.0), (19.6, 3.46, 3.24, 2.0, 2.25, 0.04), (18.8, 3.44, 3.28, 2.0, 2.25, 0.06),
          (17.8, 3.42, 3.02, 2.05, 2.25, 0.06), (16.8, 3.42, 2.52, 2.1, 2.3, 0.0), (15.6, 3.44, 2.22, 2.18, 2.3, -0.04)]
GROSOR = 0.12        # lo que abulta el cuero del jubon


def tronco(y):
    return tuple(_interp(TRONCO, y, k) for k in range(1, 6))


def frente(x, y, lado=1):
    """La z de la cara de fuera del jubon en (x, y), delante (1) o detras (-1)."""
    rx, zf, zb, e, zc = tronco(y)
    rx, zf, zb = rx + GROSOR, zf + GROSOR, zb + GROSOR
    r = zf if lado > 0 else zb
    a = min(1.0, abs(x) / rx)
    return zc + lado * r * max(0.0, 1 - a ** e) ** (1.0 / e)


def pieza_jubon():
    """El cuerpo del jubon (de los hombros, bajo la esclavina de la cofia, a la cadera)."""
    pz = M.Pieza("jubon", 18.4 * D, 9.8 * D, pintor=pintar_jubon, parte="cuerpo")
    secs = []
    for y in np.arange(25.5, 16.35, -0.35):
        rx, zf, zb, e, zc = tronco(y)
        g = GROSOR * suave((25.4 - y) / 0.8)
        secs.append(_seccion_y(y, rx + g, rx + g, zf + g, zb + g, e, cz=zc))
    M.tubo(pz, secs, 32, H.pesos_tronco, th0=0.0)
    return pz


# la falda del jubon (de la cadera a medio muslo, en dos mitades): y, medio ancho, delante, detras, centro en z
FALDA = [(17.3, 3.6, 2.98, 2.3, -0.02), (16.2, 3.62, 2.74, 2.34, -0.04), (14.8, 3.68, 2.56, 2.4, -0.04),
         (13.0, 3.8, 2.52, 2.48, -0.04), (11.6, 3.92, 2.54, 2.56, -0.04)]
FALDA_ABAJO = 11.6


def pieza_falda(lado):
    pz = M.Pieza("falda_" + lado, 10.6 * D, 6.0 * D, pintor=pintar_jubon, parte="cuerpo", falda=True)
    filas = []
    ys = np.linspace(17.3, FALDA_ABAJO, 12)
    fis = np.linspace(math.radians(270), math.radians(90), 15) if lado == "d" else np.linspace(math.radians(90),
                                                                                             math.radians(-90), 15)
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

    def pesos(p, f, c):
        w = M.suave((16.2 - p[1]) / 4.0)
        w *= 0.45 + 0.55 * M.suave(abs(p[0]) / 1.6)
        return ("cadera", "muslo_" + lado, 1 - 0.7 * w)
    M.lamina(pz, np.array(filas), pesos)
    return pz


# ------------------------------------------------------------------ los brazos: la camisa remangada y los antebrazos desnudos

MANGA = [(25.35, 1.06, 1.08), (24.4, 1.16, 1.16), (23.0, 1.12, 1.12), (21.5, 1.08, 1.1), (20.5, 1.04, 1.06), (20.0, 1.06, 1.08)]


def pieza_manga(lado):
    """La manga de la camisa (holgada) hasta el codo, y el remango: un rollo gordo de tela."""
    s = -1 if lado == "d" else 1
    pz = M.Pieza("manga_" + lado, 7.2 * D, 6.0 * D, pintor=pintar_camisa, parte="cuerpo")
    secs = []
    for y in np.linspace(25.35, 20.0, 13):
        rx, rz = _interp(MANGA, y, 1), _interp(MANGA, y, 2)
        cz = float(np.interp(y, [19.6, 25.35], [-0.35, -0.3]))
        secs.append(_seccion_y(y, rx, rx, rz, rz, 2.0, cx=s * H._brazo_x(y), cz=cz))
    M.tubo(pz, secs, 16, H.pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    rol = M.Pieza("remango_" + lado, 7.4 * D, 1.6 * D, pintor=pintar_camisa, parte="cuerpo", remango=True)
    secs = []
    for y, r in ((20.25, 1.02), (20.12, 1.22), (19.85, 1.3), (19.55, 1.24), (19.4, 1.06)):
        cx, cz = H._antebrazo(min(y, 19.9)) if y < 19.9 else (H._brazo_x(y), -0.35)
        secs.append(_seccion_y(y, r, r, r * 1.02, r * 1.02, 2.0, cx=s * cx, cz=cz))
    M.tubo(rol, secs, 16, H.pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return [pz, rol]


ANTEBRAZO = [(20.0, 0.92), (19.35, 0.92), (18.6, 0.94), (17.4, 0.86), (16.2, 0.74), (15.4, 0.64), (15.2, 0.66), (14.98, 0.62),
             (14.9, 0.5)]


def pieza_antebrazo(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("antebrazo_" + lado, 6.0 * D, 5.6 * D, pintor=V.pintar_piel, parte="cuerpo", piel="antebrazo")
    secs = []
    for y in [20.0, 19.6, 19.35, 19.0, 18.6, 18.0, 17.4, 16.8, 16.2, 15.8, 15.4, 15.2, 14.98, 14.9]:
        r = _interp(ANTEBRAZO, y, 1)
        cx, cz = H._antebrazo(y)
        secs.append(_seccion_y(y, r, r, r * 1.05, r * 1.05, 2.0, cx=s * cx, cz=cz))
    M.tubo(pz, secs, 14, H.pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


def pieza_munequera(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("munequera_" + lado, 5.6 * D, 2.0 * D, pintor=pintar_munequera, parte="cuerpo")
    secs = []
    for y in (16.75, 16.6, 16.0, 15.45, 15.3):
        r = _interp(ANTEBRAZO, y, 1) + (0.12 if 15.4 < y < 16.65 else 0.07)
        cx, cz = H._antebrazo(y)
        secs.append(_seccion_y(y, r, r, r * 1.05, r * 1.05, 2.0, cx=s * cx, cz=cz))
    M.tubo(pz, secs, 14, H.pesos_brazo(lado), th0=0.0 if lado == "d" else math.pi)
    return pz


# ------------------------------------------------------------------ las piernas

PIERNA = [(16.3, 1.56, 1.66, 0.15), (15.0, 1.54, 1.64, 0.15), (13.0, 1.42, 1.5, 0.17), (11.0, 1.24, 1.3, 0.18),
          (9.5, 1.06, 1.12, 0.2), (8.6, 0.98, 1.04, 0.22), (7.8, 1.0, 1.08, 0.12), (6.4, 1.0, 1.08, 0.1), (5.6, 0.94, 1.02, 0.12)]


def pieza_pierna(lado):
    s = -1 if lado == "d" else 1
    pz = M.Pieza("calzon_" + lado, 9.2 * D, 10.8 * D, pintor=pintar_calzon, parte="cuerpo")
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
        p.pintor = H.pintar_bota
    return out


# ------------------------------------------------------------------ la cabeza: la cofia de cuero y la cara hueca

def pieza_cofia():
    pz = M.Pieza("cofia", 22.0 * D, 8.0 * D, pintor=pintar_cofia, parte="cuerpo")
    secs = []
    ys = [31.12, 30.95, 30.7, 30.4, 30.0, 29.55, 29.05, 28.5, 28.0, 27.6, 27.25, 26.95, 26.72, 26.48, 26.2, 25.92, 25.6,
          25.25, 24.85, 24.42, 24.02, 23.5]
    for y in ys:
        rx, zf, zb, zc, e = (_interp(H.COFIA, y, k) for k in (1, 2, 3, 4, 5))
        # (el cuero, algo mas holgado que la malla; la esclavina mas ancha: la tripa y los hombros del gordo)
        g = 0.06 + 0.1 * suave((25.6 - y) / 1.4)
        secs.append(_seccion_y(y, rx + g, rx + g, zf + g, zb + g, e, cz=zc))
    M.tubo(pz, secs, 26, H.pesos_cabeza, th0=-math.pi / 2)
    return pz


# ------------------------------------------------------------------ el cinturon, las llaves, los grilletes y la bolsa

CINTURON_Y = 17.35          # el cinturon va bajo la tripa


def pieza_cinturon():
    pz = M.Pieza("cinturon", 20.0 * D, 1.2 * D, pintor=V.pintar_cinturon, parte="cuerpo")
    secs = []
    for y, g in ((17.82, 0.22), (17.72, 0.3), (16.92, 0.3), (16.82, 0.22)):
        rx, zf, zb, e, zc = tronco(y)
        secs.append(_seccion_y(y, rx + GROSOR + g, rx + GROSOR + g, zf + GROSOR + g, zb + GROSOR + g, e, cz=zc))
    M.tubo(pz, secs, 36, H.pesos_tronco, th0=0.0)
    heb = M.Pieza("hebilla", 1.8 * D, 1.4 * D, pintor=pintar_hierro, parte="cuerpo", hebilla=True)
    z0 = frente(0.0, CINTURON_Y, 1) + 0.38
    secs = []
    for y in (17.92, 17.82, 16.88, 16.78):
        a = 0.5 if 16.83 < y < 17.87 else 0.42
        secs.append(((0.0, y, z0), (1.0, 0, 0), (0, 0, 1), M.superelipse(a, a, 0.09, 0.09, 4.0)))
    M.tubo(heb, secs, 12, H.pesos_tronco, tapa_ini=True, tapa_fin=True)
    return [pz, heb]


def _barra(pz, a, b, r, huesos, lados=6, tapas=True, u0=0.0, u1=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = b - a
    e1, e2 = M.marco(t, (0.0, 1.0, 0.0) if abs(t[1]) < 0.9 * np.linalg.norm(t) else (1.0, 0.0, 0.0))
    secs = [(a, e1, e2, M.superelipse(r, r, r, r)), (b, e1, e2, M.superelipse(r, r, r, r))]
    M.tubo(pz, secs, lados, huesos, tapa_ini=tapas, tapa_fin=tapas, u0=u0, u1=u1)


def pieza_llaves():
    """El aro de las llaves (de hierro, colgado del cinturon delante a la derecha) y seis llaves grandes colgando: el ojo, la caña
    y el paleton."""
    pz = M.Pieza("llaves", 5.0 * D, 1.6 * D, pintor=pintar_hierro, parte="cuerpo")
    hues = lambda p, k: ("cadera", "cadera", 1.0)  # noqa: E731
    cx, cy = -1.85, 16.1
    cz = frente(cx, 16.9, 1) + 0.28
    c = np.array([cx, cy, cz])
    # (el aro, de frente y un poco girado hacia la derecha)
    V._aro(pz, c, 0.56, 0.07, hues, plano="xy", lados=5)
    # el gancho que lo sujeta al cinturon
    _barra(pz, (cx, 16.85, cz - 0.05), (cx, cy + 0.56, cz), 0.07, hues)
    rng = np.random.default_rng(31)
    for k in range(6):
        ang = math.radians(-150 + 22 * k + rng.uniform(-6, 6))
        p0 = c + np.array([0.56 * math.cos(ang), 0.56 * math.sin(ang), 0.0])
        # cuelgan hacia abajo (algo abiertas en abanico) y algo hacia delante: el ojo en el aro
        d = np.array([0.18 * math.cos(ang) + rng.uniform(-0.12, 0.12), -1.0, 0.12 + rng.uniform(-0.05, 0.08)])
        d /= np.linalg.norm(d)
        largo = 1.35 + rng.uniform(-0.15, 0.25)
        ojo_c = p0 + d * 0.2
        V._aro(pz, ojo_c, 0.16, 0.045, hues, plano="xy", n=10, lados=4)
        _barra(pz, p0 + d * 0.36, p0 + d * largo, 0.055, hues, lados=5)
        # el paleton (un dientecillo de lado)
        lat = np.cross(d, np.array([0.0, 0.0, 1.0]))
        lat /= np.linalg.norm(lat)
        pa = p0 + d * (largo - 0.24)
        _barra(pz, pa, pa + lat * 0.3 * (1 if k % 2 else -1), 0.075, hues, lados=4)
    return pz


def pieza_grilletes():
    """Los grilletes colgados del cinturon a la izquierda, por detras: dos argollas y la cadena entre ellas."""
    pz = M.Pieza("grilletes", 5.6 * D, 1.4 * D, pintor=pintar_hierro, parte="cuerpo")
    hues = lambda p, k: ("cadera", "cadera", 1.0)  # noqa: E731
    x0 = 2.75
    z0 = frente(x0, CINTURON_Y, -1) - 0.05
    _barra(pz, (x0, 16.9, z0 + 0.02), (x0, 16.2, z0 - 0.04), 0.07, hues)
    # la cadena: eslabones que cuelgan en una curva hasta las dos argollas
    for k in range(4):
        y = 16.1 - 0.38 * k
        plano = "xy" if k % 2 == 0 else "zy"
        V._aro(pz, (x0 + 0.02 * k, y, z0 - 0.05 - 0.03 * k), 0.17, 0.045, hues, plano=plano, n=10, lados=4)
    for s in (-1, 1):
        c = (x0 + s * 0.22, 14.35, z0 - 0.18 + s * 0.06)
        V._aro(pz, c, 0.42, 0.09, hues, plano="zy", n=16, lados=5)
    return pz


def pieza_bolsa():
    bol = M.Pieza("bolsa", 4.4 * D, 1.6 * D, pintor=H.pintar_bolsa, parte="cuerpo")
    secs = []
    bx = 2.6
    bz = frente(bx, CINTURON_Y, 1) - 0.2
    for y, a, b in ((16.95, 0.42, 0.2), (16.7, 0.5, 0.28), (16.1, 0.55, 0.33), (15.6, 0.52, 0.3), (15.45, 0.35, 0.18)):
        secs.append(((bx, y, bz), (0.74, 0, -0.67), (0.67, 0, 0.74), M.superelipse(a, a, b, b, 2.6)))
    M.tubo(bol, secs, 12, lambda p, k: ("cadera", "cadera", 1.0), tapa_fin=True)
    return bol


# ------------------------------------------------------------------ todo junto

def piezas():
    ps = [pieza_jubon(), pieza_falda("d"), pieza_falda("i")]
    for lado in ("d", "i"):
        ps += pieza_manga(lado)
        ps += [pieza_antebrazo(lado), pieza_munequera(lado), pieza_pierna(lado)]
        ps += V.pieza_mano(lado)
        ps += pieza_bota(lado)
    ps += [pieza_cofia(), H.pieza_forro(0.06), H.pieza_cara()]
    ps += H.pieza_ojos()
    ps += pieza_cinturon()
    ps += [pieza_llaves(), pieza_grilletes(), pieza_bolsa()]
    return ps


# ------------------------------------------------------------------ los pintores

def pintar_jubon(pz, pos, nor, den):
    """El jubon de cuero grueso tachonado: los panos con sus costuras, filas de tachones (cabezas abombadas con su brillo y su
    sombra), el cordon de delante (la abertura con los ojales y el cordon cruzado), lo gastado donde roza la tripa y los brazos,
    grasa, manchas y sangre; la falda, cortada en lengüetas por abajo."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    h, w = pos.shape[:2]
    img = T.cuero(pz, pos, nor, den, sem=801, base=PAL["cuero"], gastado=0.55)
    rgb = img[..., :3]
    # los panos: costuras a los lados y en la espalda
    lado = np.abs(nor[..., 0]) > np.abs(nor[..., 2])
    cos = (np.abs(np.abs(x) - 2.35) < 0.04) & ~lado | (np.abs(x) < 0.04) & (z < 0)
    rgb[cos] *= 0.55
    # los tachones, en hileras: a los dos lados de la abertura de delante, por las costuras de los lados y de la espalda y en dos
    # bandas de lado a lado (el pecho y encima del cinturon); en la falda, por encima del bajo
    s = np.where(lado, z + 40.0 * np.sign(x), x)
    tach = np.zeros(x.shape, bool)
    som = np.zeros(x.shape, bool)
    brillo = np.zeros(x.shape)
    paso = 0.46

    def hilera(dist_a, a_lo_largo, mascara):
        nonlocal tach, som, brillo
        u = (a_lo_largo / paso) % 1.0
        du = (u - 0.5) * paso
        dv = dist_a
        d = np.sqrt(du ** 2 + dv ** 2)
        t = (d < 0.1) & mascara
        tach |= t
        som |= (d >= 0.1) & (d < 0.15) & (dv < 0) & mascara
        brillo = np.where(t, np.clip(1.0 - ((du + 0.035) ** 2 + (dv - 0.035) ** 2) / 0.005, 0, 1), brillo)
    delante = nor[..., 2] > 0.3
    detras = nor[..., 2] < -0.3
    if not pz.op.get("falda"):
        for sgn in (-1, 1):
            hilera(x - sgn * 0.42, y, delante & (y > 17.9) & (y < 24.9))
            hilera(np.abs(x) - 2.35 + 0.0 * sgn, y, ~lado & (y > 17.9) & (y < 24.9) & ((x > 0) == (sgn > 0)))
        hilera(x, y, detras & (np.abs(x) < 0.25) & (y < 24.9) & (y > 17.9))
        for yb in (21.25, 18.35):
            hilera(y - yb, s, (y > yb - 0.2) & (y < yb + 0.2) & ~(delante & (np.abs(x) < 0.6)))
    else:
        hilera(y - (FALDA_ABAJO + 1.1), s, (y > FALDA_ABAJO + 0.9) & (y < FALDA_ABAJO + 1.3))
        hilera(y - 16.9, s, (y > 16.7) & (y < 17.1))
    met = T.col(PAL["tachon"]) * (0.55 + 0.75 * brillo[..., None])
    rgb[tach] = met[tach]
    rgb[som] *= 0.55
    # las costuras de las hileras (un pespunte entre tachon y tachon)
    # el cordon de delante: la abertura, los ojales y el cordon cruzado
    if not pz.op.get("falda"):
        delante = nor[..., 2] > 0.5
        abert = delante & (np.abs(x) < 0.05) & (y > 19.0)
        rgb[abert] = T.col("#120c08")
        for sgn in (-1, 1):
            ojal = delante & (np.abs(x - sgn * 0.25) < 0.06) & (np.abs(((y - 19.0) / 0.5) % 1.0 - 0.5) * 0.5 < 0.06) & (y > 19.0)
            rgb[ojal] = T.col("#0e0a08")
        k = ((y - 19.0) / 0.5) % 1.0
        cr = delante & (y > 19.0) & (y < 24.6) & ((np.abs(x - (k - 0.5) * 0.5) < 0.05) | (np.abs(x + (k - 0.5) * 0.5) < 0.05))
        rgb[cr] = T.col("#6a5a40") * (0.8 + 0.3 * T.ruido3(pos[cr], 0.2, 803, 2))[..., None]
    # lo gastado donde roza (la tripa) y la grasa
    roz = np.clip((T.ruido3(pos, 0.9, 805, 3) - 0.55) * 3, 0, 1) * np.clip(nor[..., 2], 0, 1)
    rgb[:] = rgb * (1 + 0.25 * roz[..., None])
    grasa = np.clip((T.ruido3(pos, 1.3, 807, 3) - 0.52) * 2, 0, 1)
    rgb[:] = rgb * (1 - 0.25 * grasa[..., None])
    san = np.clip((T.ruido3(pos, 0.8, 809, 4) - 0.68) * 4, 0, 1)
    rgb[:] = rgb * (1 - 0.55 * san[..., None]) + T.col("#3a0d0a") * 0.55 * san[..., None]
    img[..., :3] = rgb
    if pz.op.get("falda"):
        # el bajo, en lengüetas (cada 0,9 alrededor: el corte de entre una y otra sube 0,7)
        n = max(6, int(round(w / (0.9 * D))))
        fu = (np.mgrid[0:h, 0:w][1] + 0.5) / w * n % 1.0
        corte = (y < FALDA_ABAJO + 0.7) & (np.abs(fu - 0.5) > 0.44)
        img[corte, 3] = 0
        rib = (y < FALDA_ABAJO + 0.16) | ((y < FALDA_ABAJO + 0.8) & (np.abs(np.abs(fu - 0.5) - 0.42) < 0.03))
        img[rib & (img[..., 3] > 0), :3] *= 0.6
    return img


def pintar_camisa(pz, pos, nor, den):
    """La camisa de lino basto: sucia, amarillenta y manchada (sudor, grasa y sangre), con las arrugas de la manga y, en el
    remango, los pliegues del rollo."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    img = T.tela(pz, pos, nor, den, sem=821, base=PAL["camisa"], trama=0.1, sucio=0.0)
    rgb = img[..., :3]
    if pz.op.get("remango"):
        ang = np.arctan2(z + 0.35, x)
        rgb[:] = rgb * (0.82 + 0.25 * np.sin(ang * 7.0 + 3.0 * (y - 19.8)))[..., None]
    else:
        arr = 1 + 0.12 * np.sin((y * 3.1) + 2.0 * T.ruido3(pos, 0.8, 823, 2) * 3.0)
        rgb[:] = rgb * arr[..., None]
    man = np.clip((T.ruido3(pos, 1.1, 825, 3) - 0.5) * 2.2, 0, 1)
    rgb[:] = rgb * (1 - 0.35 * man[..., None]) + T.col("#5c4f36") * 0.35 * man[..., None]
    san = np.clip((T.ruido3(pos, 0.7, 827, 4) - 0.7) * 4, 0, 1)
    rgb[:] = rgb * (1 - 0.55 * san[..., None]) + T.col("#4a0e0a") * 0.55 * san[..., None]
    img[..., :3] = rgb
    return img


def pintar_munequera(pz, pos, nor, den):
    img = T.cuero(pz, pos, nor, den, sem=831, base=PAL["cuero"], gastado=0.6)
    h, w = pos.shape[:2]
    Yg, Xg = np.mgrid[0:h, 0:w]
    borde = (Yg < 2) | (Yg > h - 3)
    img[borde, :3] *= 0.65
    pun = borde & (Xg % 4 == 0)
    img[pun, :3] = T.col("#8a7a5c")
    return img


def pintar_calzon(pz, pos, nor, den):
    old = V.PAL
    V.PAL = {"calzon": PAL["calzon"]}
    try:
        return V.pintar_calzon(pz, pos, nor, den)
    finally:
        V.PAL = old


def pintar_cofia(pz, pos, nor, den):
    """La cofia de cuero: los panos cosidos (la costura de delante a atras por lo alto y la de alrededor), el hueco de la cara
    con su ribete, gastada y sucia; la esclavina con el borde redondeado y una fila de tachones."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    img = T.cuero(pz, pos, nor, den, sem=841, base=PAL["cuero"], gastado=0.5)
    rgb = img[..., :3]
    re = np.sqrt((x / H.HUECO_X) ** 2 + ((y - H.HUECO_C[1]) / H.HUECO_Y) ** 2)
    delante = nor[..., 2] > 0.25
    hueco = (re < 1.0) & delante
    rib = (re >= 1.0) & (re < 1.12) & delante
    rgb[rib] = rgb[rib] * 0.6
    cos = ((np.abs(x) < 0.04) & (y > 29.3)) | (np.abs(y - 29.5) < 0.04) & (~delante | (re > 1.3))
    rgb[cos] *= 0.5
    pc = cos & ((np.floor((x + y) / 0.16) % 2) == 0)
    rgb[pc] = rgb[pc] * 0.6 + T.col("#5a4c38") * 0.4
    # la fila de tachones de la esclavina
    ang = np.arctan2(z, x)
    fu = (ang / (2 * math.pi) * 34) % 1.0
    tach = (np.abs(y - 24.05) < 0.11) & (np.abs(fu - 0.5) < 0.16)
    rgb[tach] = T.col(PAL["tachon"]) * 1.15
    img[..., :3] = rgb
    a = np.where(hueco, 0.0, 255.0)
    # el borde de abajo de la esclavina, redondeado en ondas
    corte = 23.62 + 0.18 * np.abs(np.sin(ang * 9.0))
    a[y < corte] = 0.0
    img[..., 3] = a
    return img


def pintar_hierro(pz, pos, nor, den):
    img = T.acero(pz, pos, nor, den, sem=851, base="#4c4c50", oxido=0.55, golpes=0.2)
    if pz.op.get("hebilla"):
        x, y = pos[..., 0], pos[..., 1]
        dentro = (np.abs(x) < 0.3) & (np.abs(y - CINTURON_Y) < 0.33) & (nor[..., 2] > 0.5)
        img[dentro, :3] = T.col("#22170f")
        clav = dentro & (np.abs(y - CINTURON_Y) < 0.06) & (x > -0.3) & (x < 0.08)
        img[clav, :3] = T.col("#6a6a70")
    return img


# ------------------------------------------------------------------ hacer, guardar y ver

def hacer(paleta="pardo"):
    global PAL
    PAL = PALETAS[paleta]
    ps = piezas()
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
    for paleta, pal in PALETAS.items():
        _, t = (ps, tex) if paleta == "pardo" else hacer(paleta)
        Image.fromarray(t, "RGBA").save(os.path.join(ASSETS, "textures", "entity", NOMBRE + pal["sufijo"] + ".png"), optimize=True)
    n = sum(len(p.P) for p in ps)
    print("carcelero: %d piezas, %d puntos, %d caras, textura %dx%d -> %s" % (
        len(ps), n, sum(len(p.caras) for p in ps), tex.shape[1], tex.shape[0], os.path.relpath(ruta, RAIZ)))


CAMARAS = V.CAMARAS


def vistas(carpeta, pose=None, nombre="carcelero", noche=False, camaras=None, paleta="pardo"):
    import vista_malla as VM
    os.makedirs(carpeta, exist_ok=True)
    esq = esqueleto()
    ps, tex = hacer(paleta)
    defo = M.deformar(ps, esq, pose or {})
    tris = VM.triangulos(defo, tex.shape[1], tex.shape[0], extra=VM.suelo())
    for k in (camaras or CAMARAS):
        cam, mira, fov = CAMARAS[k]
        img = VM.dibujar(tris, tex, cam, mira, ancho=480, alto=640, fov=fov, noche=noche)
        img.save(os.path.join(carpeta, "%s_%s%s.png" % (nombre, k, "_noche" if noche else "")))
    Image.fromarray(tex, "RGBA").save(os.path.join(carpeta, nombre + "_textura.png"))


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        vistas(carpeta)
        vistas(carpeta, nombre="negro", camaras=("frente", "tres_cuartos"), paleta="negro")
        vistas(carpeta, nombre="noche", camaras=("cara",), noche=True)
    else:
        guardar()
