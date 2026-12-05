"""El Segador (parte 13i1): el minijefe de los campos y las aldeas de la Ciudad Portuaria, el cabecilla de los aldeanos
enloquecidos. Con el esqueleto del caballero acorazado (el del soldado y la capa: asi valen sus herramientas, la muerte, lo que le
pasa, los criticos que recibe y la capa que mueve el juego) y proporciones de verdad: alto y flaco; un saco de arpillera por
cabeza, atado al cuello con una cuerda (los ojos que arden por dos agujeros rotos, la boca cosida con bramante, sangre que le
cae de los agujeros), un sombrero de paja de segador enorme (la trenza de paja en espiral, el ala blanda y roida, la cinta de
trapo), la coroza (la capa de paja de los pastores: cuatro hileras de paja que se montan, cada una con su borde de pajas sueltas;
cuelga de los huesos de la capa y la mueve el juego), el sayo oscuro del aldeano (quemado y con sangre), la cuerda de esparto
con la bolsa, una hoz metida en ella y un munequito de paja atado con hilo rojo que le cuelga delante (se mece al andar), los
calzones, las vendas y los zapatos. Su arma, la guadana (`tools/combate/armas3d.py`).

    python3 tools/enemigos/segador.py               # cuerpos/segador.json y su textura
    python3 tools/enemigos/segador.py --vistas DIR  # dibujos sin el juego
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

import aldeano as A  # noqa: E402
import caballero as K  # noqa: E402
import hueco as H  # noqa: E402
import malla3d as M  # noqa: E402
import pintura as T  # noqa: E402

RAIZ = H.RAIZ
ASSETS = H.ASSETS
D = M.DENS
NOMBRE = "segador"
ATLAS = 1024

# los colores de lo del aldeano (el sayo, los calzones; los demas no los usa)
PAL = {"sayo": "#2e2822", "capucha": "#3a3128", "calzon": "#27231f", "sombrero": "#2c241f", "mandil": "#4a3020"}

_interp = H._interp
_seccion_y = H._seccion_y


def esqueleto():
    """El del caballero acorazado: el del soldado (los mismos huesos, en el mismo orden) y la capa (la coroza cuelga de ella) y
    el penacho (no lo usa)."""
    return K.esqueleto()


def suave(s):
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3 - 2 * s)


def _g(x, s):
    return np.exp(-(np.asarray(x, float) / s) ** 2)


# ------------------------------------------------------------------ el saco de la cabeza

SACO_HOLGURA = 0.08
SACO_ABAJO = 25.85            # donde acaba el saco (sobre los hombros, por debajo de la cuerda)
CUERDA_Y = 26.62              # la cuerda que lo ata al cuello
OJO_X, OJO_Y = 0.6, 28.9      # los agujeros de los ojos
OJO_R = (0.34, 0.27)
BOCA_Y = 27.55                # la boca cosida


def _holgura_saco(y):
    """Lo holgado del saco sobre la forma de la cofia: suelto arriba, apretado en la cuerda y abierto por debajo (se ahueca)."""
    if y >= 26.95:
        return SACO_HOLGURA
    if y >= CUERDA_Y:
        return float(np.interp(y, [CUERDA_Y, 26.95], [-0.04, SACO_HOLGURA]))
    return float(np.interp(y, [SACO_ABAJO, CUERDA_Y], [0.2, -0.04]))


def seccion_saco(y):
    rx, zf, zb, zc, e = (_interp(H.COFIA, y, k) for k in (1, 2, 3, 4, 5))
    g = _holgura_saco(y)
    return rx + g, zf + g, zb + g, zc, e


def pieza_saco():
    """El saco de arpillera: la forma de la cofia del soldado (algo mas holgado), apretado en el cuello por la cuerda y abierto
    por debajo sobre los hombros; los agujeros de los ojos, la boca cosida y el borde roto, en la textura."""
    pz = M.Pieza("saco", 2 * 21.0 * D, 2 * 6.6 * D, pintor=pintar_saco, parte="cuerpo")
    secs = []
    ys = [31.12, 30.95, 30.7, 30.4, 30.0, 29.55, 29.05, 28.5, 28.0, 27.6, 27.25, 26.95, 26.8, CUERDA_Y, 26.45, 26.25, 26.05,
          SACO_ABAJO]
    for y in ys:
        rx, zf, zb, zc, e = seccion_saco(y)
        # (los pliegues de lo que queda por debajo de la cuerda: la tela recogida)
        if y < CUERDA_Y:
            amp = 0.12 * (CUERDA_Y - y) / (CUERDA_Y - SACO_ABAJO)

            def desp(th, p, amp=amp, zc=zc):
                k = 1.0 + amp * math.cos(11 * th + 0.7) / max(1.0, math.hypot(p[0], p[2] - zc))
                return np.array([p[0] * k, p[1], zc + (p[2] - zc) * k])
            secs.append(_seccion_y(y, rx, rx, zf, zb, e, cz=zc) + (desp,))
        else:
            secs.append(_seccion_y(y, rx, rx, zf, zb, e, cz=zc))
    M.tubo(pz, secs, 28, H.pesos_cabeza, th0=-math.pi / 2)
    return pz


def pieza_cuerda_cuello():
    """La cuerda que ata el saco al cuello (dos vueltas) con el nudo delante y los dos cabos que cuelgan."""
    pz = M.Pieza("cuerda_cuello", 14.0 * D, 1.0 * D, pintor=A.pintar_cuerda, parte="cuerpo")
    secs = []
    for y, g in ((CUERDA_Y + 0.14, 0.04), (CUERDA_Y + 0.1, 0.13), (CUERDA_Y - 0.1, 0.13), (CUERDA_Y - 0.14, 0.04)):
        rx, zf, zb, zc, e = seccion_saco(CUERDA_Y)
        secs.append(_seccion_y(y, rx + g, rx + g, zf + g, zb + g, e, cz=zc))
    M.tubo(pz, secs, 24, H.pesos_cabeza, th0=-math.pi / 2)
    out = [pz]
    # el nudo y los cabos (delante, algo a la izquierda)
    rx, zf, zb, zc, e = seccion_saco(CUERDA_Y)
    zn = zc + zf + 0.12
    nudo = M.Pieza("nudo_cuello", 2.0 * D, 1.6 * D, pintor=A.pintar_cuerda, parte="cuerpo")
    secs = []
    for f, r in ((0.0, 0.05), (0.2, 0.17), (0.5, 0.22), (0.8, 0.17), (1.0, 0.05)):
        secs.append(((0.32, CUERDA_Y + 0.22 - 0.44 * f, zn), (1.0, 0, 0), (0, 0, 1), M.superelipse(r, r, r, r)))
    M.tubo(nudo, secs, 8, lambda p, k: ("cuello", "pecho", 0.6))
    out.append(nudo)
    for k, (dx, largo, ang) in enumerate(((0.22, 1.5, 0.18), (0.46, 1.15, -0.12))):
        cabo = M.Pieza("cabo_%d" % k, 1.0 * D, 2.0 * D, pintor=A.pintar_cuerda, parte="cuerpo")
        secs = []
        for f in np.linspace(0, 1, 6):
            p = (dx + ang * f * largo, CUERDA_Y - 0.1 - largo * f, zn + 0.06 + 0.12 * f)
            r = 0.085 * (1 - 0.35 * f)
            secs.append((p, (1.0, 0, 0), (0, 0, 1), M.superelipse(r, r, r, r)))
        M.tubo(cabo, secs, 6, lambda p, k: ("pecho", "pecho", 1.0), tapa_fin=True)
        out.append(cabo)
    return out


def ojo(lado):
    """Donde arden los ojos: dentro del saco, por detras de los agujeros."""
    return np.array([lado * OJO_X, OJO_Y, 1.85])


def pieza_ojos():
    """Los ojos (dentro, a plena luz) y el resplandor que sale por los agujeros (por fuera, se suma: de noche se ve de lejos)."""
    ojos = M.Pieza("ojos", 2.0 * D, 1.0 * D, pintor=pintar_ojos, parte="ojos", modo="brilla")
    halo = M.Pieza("halo", 2.0 * D, 1.0 * D, pintor=pintar_halo, parte="halo", modo="suma")
    rx, zf, zb, zc, e = seccion_saco(OJO_Y)
    for pz, an, al, z in ((ojos, 0.27, 0.18, 1.85), (halo, 0.72, 0.56, zc + zf + 0.1)):
        for k, lado in enumerate((-1, 1)):
            c = np.array([lado * OJO_X, OJO_Y, z])
            # (el resplandor, girado como la cara del saco a esa altura)
            gx = 0.0 if pz is ojos else -lado * 0.28
            pts = [c + np.array([dx, dy, gx * dx]) for (dx, dy) in ((-an, -al), (an, -al), (an, al), (-an, al))]
            u0 = 0.0 if k == 0 else 0.5
            ids = [pz.punto(pts[i], ((u0 + (0.0, 0.5, 0.5, 0.0)[i]) * pz.w, (1.0, 1.0, 0.0, 0.0)[i] * pz.h),
                            ("cabeza", "cabeza", 1.0)) for i in range(4)]
            pz.cara(*ids)
    return [ojos, halo]


# ------------------------------------------------------------------ el sombrero de paja

# (radio, y): de lo alto de la copa (algo en punta, redondeada) al canto del ala y por debajo del ala hasta la copa; el ala, por
# encima de los ojos (si no, de frente, a la altura de los ojos de quien le mira, el ala los tapaba); lo de debajo del ala sigue
# hasta dentro del saco (si no, desde abajo se veia el cielo por dentro de la copa)
SOMBRERO = [(0.05, 33.45), (0.6, 33.4), (1.1, 33.25), (1.55, 32.95), (1.88, 32.5), (2.08, 31.9), (2.2, 31.2), (2.28, 30.6),
            (2.32, 30.25), (2.46, 30.12), (3.1, 30.0), (3.9, 29.8), (4.6, 29.6), (5.15, 29.42), (5.4, 29.3), (5.36, 29.2),
            (4.7, 29.42), (3.9, 29.62), (3.05, 29.82), (2.42, 29.98), (2.05, 30.04), (1.7, 30.08)]
SOMBRERO_ZC = 0.16
CINTA = (30.3, 30.88)


def pieza_sombrero():
    """El sombrero de paja de segador: la copa algo en punta y el ala muy ancha, blanda y ondulada: cae por detras y por los
    lados y por delante se levanta un poco (asi se le ven los ojos); la cinta de trapo, el canto roido y un roto, en la
    textura."""
    pz = M.Pieza("sombrero", 34.0 * D, 10.0 * D, pintor=pintar_sombrero, parte="cuerpo")
    secs = []
    for k, (r, y) in enumerate(SOMBRERO):
        def forma(th, r=r):
            c, s = math.cos(th), math.sin(th)
            return r * c, r * 1.08 * s

        def desp(th, p, r=r):
            ala = max(0.0, r - 2.5) / 2.9
            s = math.sin(th)
            ondas = (0.14 * math.sin(3 * th + 0.8) + 0.05 * math.sin(7 * th)) * (1 - 0.7 * max(0.0, s))
            caida = ala * (0.42 * (1 - s) / 2 - 0.14 * max(0.0, s) ** 2 + ondas)
            return np.array([p[0], p[1] - caida, p[2]])
        secs.append(((0.0, y, SOMBRERO_ZC), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), forma, desp))
    M.tubo(pz, secs, 36, lambda p, k: ("cabeza", "cabeza", 1.0), th0=-math.pi / 2)
    return pz


# ------------------------------------------------------------------ la coroza (la capa de paja)

# la esclavina de paja (por los hombros, alrededor del cuello: abierta delante) y las hileras de la espalda (de arriba abajo:
# donde empieza y donde acaba cada una; cada una por fuera de la siguiente)
HILERAS = [(22.6, 15.1), (16.6, 9.9), (11.4, 5.7)]
# la esclavina: y, medio ancho, detras, delante, centro en z (por fuera del saco, de los hombros y de los brazos)
ESCLAVINA = [(26.45, 1.98, 2.42, 1.98, -0.18), (25.9, 3.15, 2.75, 2.3, -0.22), (25.3, 4.25, 2.95, 2.55, -0.25),
             (24.5, 4.6, 3.02, 2.78, -0.25), (23.2, 4.88, 3.1, 2.95, -0.25), (22.0, 5.02, 3.18, 3.05, -0.25),
             (21.3, 5.2, 3.34, 3.2, -0.25)]
ESCLAVINA_ANG = 132.0         # hasta donde llega por delante (grados desde lo de atras)


def _cor_ancho(y):
    return float(np.interp(y, [5.7, 10.0, 14.0, 19.0, 22.0, 24.6, 26.3], [4.6, 4.05, 3.65, 3.5, 3.7, 4.1, 2.95]))


def _cor_base(y):
    """La z del centro de la coroza en reposo (los huesos de la capa: cuelga de los hombros y a plomo desde los omoplatos)."""
    return float(np.interp(y, [5.7, 10.6, 15.1, 19.6, 22.0, 24.1, 25.4, 26.3], [-3.95, -3.88, -3.75, -3.05, -2.85, -2.82,
                                                                               -2.78, -2.55]))


def _cuerpo_atras(x, y):
    """La z de lo de atras del cuerpo (el sayo y el saco) en (x, y), o None si x queda fuera de lo ancho del cuerpo."""
    zs = []
    if 15.6 <= y <= 25.5:
        rx, zf, zb, e, zc = H.tronco(y)
        rx, zb = rx - 0.02, zb + 0.02
        if abs(x) < rx:
            zs.append(zc - zb * (1 - (abs(x) / rx) ** e) ** (1 / e))
    if SACO_ABAJO <= y <= 27.2:
        rx, zf, zb, zc, e = seccion_saco(y)
        rx, zb = rx + 0.14, zb + 0.14
        if abs(x) < rx:
            zs.append(zc - zb * (1 - (abs(x) / rx) ** e) ** (1 / e))
    return min(zs) if zs else None


def _cor_z(x, y, t, k):
    """La z de la coroza en (x, y): `t`, lo que va de la hilera (0 arriba, 1 abajo); `k`, la hilera."""
    an = _cor_ancho(y)
    a = min(1.0, abs(x) / an)
    z = _cor_base(y) + 1.25 * a ** 2.2 * float(np.interp(y, [5.7, 14.0, 19.0, 26.3], [0.5, 0.62, 1.0, 1.0]))
    # los manojos de paja (abultan) y la hilera, que abre por abajo (y por fuera de la de debajo)
    z += 0.07 * math.cos(2 * math.pi * x / 1.25 + 1.7 * k)
    z -= 0.09 * (3 - k) + 0.34 * t ** 2
    # nunca dentro del cuerpo (con el grueso de la paja)
    zc = _cuerpo_atras(x, y)
    if zc is not None:
        z = min(z, zc - 0.32 - 0.06 * (3 - k))
    return z


def pesos_coroza(p, f=None, c=None):
    return K.pesos_capa(p)


def pesos_esclavina(p, f=None, c=None, th=0.0):
    """Lo de atras, con la capa (como la del caballero: el pecho arriba y la capa abajo); lo de los lados y lo de delante, con el
    pecho y algo con el brazo (al subirlo, la esclavina sube con el)."""
    x, y, z = p
    a = abs(math.degrees(th))
    if a < 55.0:
        return K.pesos_capa(p)
    wb = 0.55 * float(suave((a - 55.0) / 40.0)) * float(suave((25.6 - y) / 2.2))
    return ("pecho", "brazo_" + ("i" if x > 0 else "d"), 1 - wb)


def pieza_esclavina():
    """La esclavina de paja: los hombros, alrededor del cuello y abierta delante (hasta `ESCLAVINA_ANG` desde atras), por las
    dos caras; las pajas cuelgan y abren abajo."""
    out = []
    ys = np.linspace(ESCLAVINA[0][0], ESCLAVINA[-1][0], 9)
    nc = 29
    ths = np.radians(np.linspace(-ESCLAVINA_ANG, ESCLAVINA_ANG, nc))
    e = 2.4
    for cara, sentido in (("fuera", 1), ("dentro", -1)):
        pz = M.Pieza("esclavina_" + cara, 26.0 * D, 6.0 * D, pintor=pintar_paja, parte="cuerpo", hilera=0,
                     forro=sentido < 0)
        rej, ths_f = [], ths if sentido > 0 else ths[::-1]
        for j, y in enumerate(ys):
            t = j / (len(ys) - 1)
            rx, zb, zf, zc = (_interp(ESCLAVINA, y, k) for k in (1, 2, 3, 4))
            fila = []
            for th in ths_f:
                s, c = math.sin(th), math.cos(th)
                xx = rx * math.copysign(abs(s) ** (2 / e), s)
                zz = zc - (zb if c >= 0 else zf) * math.copysign(abs(c) ** (2 / e), c)
                # los manojos (abultan un poco) y lo de dentro, algo por dentro
                g = 0.06 * math.cos(14 * th) + (-0.07 if sentido < 0 else 0.0) + 0.16 * t ** 2
                k = 1.0 + g / max(1.0, math.hypot(xx, zz - zc))
                fila.append((xx * k, y - 0.1 * t ** 2 * abs(math.sin(th)), zc + (zz - zc) * k))
            rej.append(fila)
        rej = np.array(rej)
        # (los pesos, con el angulo de cada columna)
        ids_th = {}
        for ci, th in enumerate(ths_f):
            ids_th[ci] = th
        M.lamina(pz, rej, lambda p, f, ci: pesos_esclavina(p, f, ci, ids_th[ci]))
        out.append(pz)
    return out


def pieza_coroza():
    """La esclavina y las tres hileras de paja de la espalda, cada una por las dos caras (la de dentro, a la sombra)."""
    out = pieza_esclavina()
    nc = 19
    for k, (y0, y1) in enumerate(HILERAS, start=1):
        nf = max(6, int(round((y0 - y1) / 0.7)) + 1)
        ys = np.linspace(y0, y1, nf)
        alto = (y0 - y1) * D * 1.05
        for cara, sentido in (("fuera", 1), ("dentro", -1)):
            pz = M.Pieza("coroza_%d_%s" % (k, cara), 10.6 * D, alto, pintor=pintar_paja, parte="cuerpo", hilera=k,
                         forro=sentido < 0)
            rej = []
            for j, y in enumerate(ys):
                t = j / (nf - 1)
                an = _cor_ancho(y) + 0.22 * t ** 2
                xs = np.linspace(an, -an, nc) * sentido
                fila = []
                for x in xs:
                    fila.append((x, y, _cor_z(x, y, t, k) + (0.07 if sentido < 0 else 0.0)))
                rej.append(fila)
            M.lamina(pz, np.array(rej), pesos_coroza)
            out.append(pz)
    return out


# ------------------------------------------------------------------ lo del cinturon: la hoz y el muneco de paja

def pieza_hoz_cinto():
    """La hoz metida en la cuerda, a la izquierda: el mango por detras de la cuerda y la hoja en media luna por encima."""
    out = []
    mx, mz = 3.12, 0.55
    mango = M.Pieza("hoz_mango", 2.0 * D, 3.0 * D, pintor=pintar_hoz, parte="cuerpo", mango=True)
    secs = []
    for y, r in ((16.35, 0.14), (16.5, 0.21), (17.4, 0.22), (18.5, 0.21), (19.05, 0.2), (19.15, 0.15)):
        secs.append(((mx + 0.05 * (19.0 - y), y, mz), (1.0, 0, 0), (0, 0, 1), M.superelipse(r, r, r, r)))
    M.tubo(mango, secs, 8, lambda p, k: ("cadera", "cadera", 1.0), tapa_ini=True, tapa_fin=True)
    out.append(mango)
    # la hoja: en el plano y-z, de la virola sube, se curva hacia delante y baja con la punta
    yc, zc, R = 19.95, mz + 0.62, 0.85
    n = 12
    th0, th1 = math.radians(-125), math.radians(150)
    for cara, s in (("a", 1), ("b", -1)):
        hj = M.Pieza("hoz_hoja_" + cara, 4.0 * D, 1.0 * D, pintor=pintar_hoz, parte="cuerpo")
        rej = []
        for j in range(n + 1):
            f = j / n
            th = th0 + (th1 - th0) * f
            w = 0.36 * (1 - f) ** 0.7 + 0.04
            fila = []
            for q in ((R + 0.12 * w, 1), (R - 0.75 * w, 0)) if s > 0 else ((R - 0.75 * w, 0), (R + 0.12 * w, 1)):
                r = q[0]
                fila.append((mx + 0.02 * s, yc + r * math.cos(th), zc + r * math.sin(th)))
            rej.append(fila)
        M.lamina(hj, np.array(rej), lambda p, f, c: ("cadera", "cadera", 1.0))
        out.append(hj)
    return out


MUNECO = (-1.25, 2.02)        # (x, z) del muneco de paja, delante a la derecha


def pieza_muneco():
    """El munequito de paja (el de la ultima gavilla de la siega) atado con hilo rojo, colgado de la cuerda delante: la cabeza,
    el cuerpo que se abre abajo como una falda, los brazos de un manojo atado por las puntas; cuelga del faldon de delante del
    soldado (se mece al andar)."""
    out = []
    mx, mz = MUNECO

    def pesos(p, k=None):
        return ("faldon_d1", "cadera", 0.85)
    # el hilo
    hilo = M.Pieza("muneco_hilo", 0.8 * D, 1.6 * D, pintor=pintar_hilo, parte="cuerpo")
    secs = []
    for f in np.linspace(0, 1, 5):
        secs.append(((mx, 18.65 - 0.75 * f, mz + 0.03 * f), (1.0, 0, 0), (0, 0, 1), M.superelipse(0.04, 0.04, 0.04, 0.04)))
    M.tubo(hilo, secs, 5, pesos)
    out.append(hilo)
    cuerpo = M.Pieza("muneco", 3.0 * D, 3.2 * D, pintor=pintar_muneco, parte="cuerpo")
    secs = []
    for y, r in ((17.92, 0.05), (17.86, 0.2), (17.68, 0.29), (17.48, 0.27), (17.34, 0.13), (17.26, 0.14), (17.1, 0.2),
                 (16.6, 0.21), (16.35, 0.16), (16.25, 0.17), (16.0, 0.27), (15.7, 0.36), (15.55, 0.38), (15.5, 0.05)):
        secs.append(((mx, y, mz + 0.03), (1.0, 0, 0), (0, 0, 1), M.superelipse(r, r, r * 0.85, r * 0.85)))
    M.tubo(cuerpo, secs, 10, pesos)
    out.append(cuerpo)
    brazos = M.Pieza("muneco_brazos", 2.2 * D, 0.8 * D, pintor=pintar_muneco, parte="cuerpo", brazos=True)
    secs = []
    for x, r in ((mx - 0.62, 0.05), (mx - 0.6, 0.1), (mx - 0.5, 0.09), (mx, 0.11), (mx + 0.5, 0.09), (mx + 0.6, 0.1),
                 (mx + 0.62, 0.05)):
        secs.append(((x, 17.08, mz + 0.05), (0, 1.0, 0), (0, 0, 1), M.superelipse(r, r, r, r)))
    M.tubo(brazos, secs, 6, pesos)
    out.append(brazos)
    return out


# ------------------------------------------------------------------ todas

def piezas():
    ps = [A.pieza_sayo(), A.pieza_falda("d"), A.pieza_falda("i")]
    for lado in ("d", "i"):
        ps += [A.pieza_manga(lado), A.pieza_antebrazo(lado), A.pieza_pierna(lado)]
        ps += A.pieza_mano(lado)
        ps += A.pieza_zapato(lado)
    ps += [pieza_saco(), H.pieza_forro(SACO_HOLGURA)]
    ps += pieza_cuerda_cuello()
    ps += pieza_ojos()
    ps.append(pieza_sombrero())
    ps += pieza_coroza()
    ps += A.pieza_cuerda()
    ps += pieza_hoz_cinto()
    ps += pieza_muneco()
    return ps


# ------------------------------------------------------------------ los pintores

def _arpillera(h, w, sem, paso=3.2):
    """La trama de la arpillera (texeles): hilos gordos de yute (de 3 texeles con su hueco), por encima y por debajo, que
    ondulan un poco; devuelve (luz de cada texel 0..1, hueco)."""
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    ox = 0.7 * (T.ruido2(h, w, 9, sem, 2) - 0.5)
    oy = 0.7 * (T.ruido2(h, w, 9, sem + 1, 2) - 0.5)
    xs, ys = X + ox, Y + oy
    fx, fy = (xs / paso) % 1.0, (ys / paso) % 1.0
    celda = (np.floor(xs / paso) + np.floor(ys / paso)) % 2
    urdimbre = np.clip(1 - np.abs(fx - 0.5) * 2.4, 0, 1)
    trama = np.clip(1 - np.abs(fy - 0.5) * 2.4, 0, 1)
    arriba = np.where(celda > 0, urdimbre, trama)
    abajo = np.where(celda > 0, trama, urdimbre)
    luz = np.maximum(arriba * (0.75 + 0.25 * np.sin(np.pi * np.where(celda > 0, fy, fx))), abajo * 0.55)
    hueco = (urdimbre < 0.05) & (trama < 0.05)
    return luz, hueco


def pintar_saco(pz, pos, nor, den):
    """La arpillera del saco: la trama gorda de yute, sucia (sudor, barro, hollin), los agujeros de los ojos rotos a cuchillo con
    los hilos deshilachados alrededor y la sangre que cae de ellos, la boca cosida con bramante (puntadas en aspa, la tela
    fruncida), un remiendo, los pliegues de la tela recogida debajo de la cuerda y el borde de abajo roto."""
    h, w = pos.shape[:2]
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    luz, hueco = _arpillera(h, w, 501)
    n = T.ruido3(pos, 1.2, 503, 3)
    fibra = T.azar(h, w, 502)
    rgb = T.rampa(np.clip(0.3 + 0.52 * luz * (0.8 + 0.4 * n) + 0.08 * (fibra - 0.5), 0, 1),
                  ["#1c140c", "#4a3a24", "#7a6240", "#9a8052", "#b39a68"])
    # sucio: el sudor y el barro (manchas), el hollin arriba y la tierra abajo
    man = np.clip((T.ruido3(pos, 0.9, 505, 4) - 0.52) * 2.4, 0, 1)
    rgb = rgb * (1 - 0.45 * man[..., None]) + T.col("#2e2216") * 0.45 * man[..., None]
    hol = np.clip((T.ruido3(pos, 1.4, 507, 3) - 0.58) * 2.5, 0, 1)
    rgb = rgb * (1 - 0.4 * hol[..., None]) + T.col("#14100c") * 0.4 * hol[..., None]
    delante = nor[..., 2] > 0.2
    a = np.full((h, w), 255.0)
    # los agujeros de los ojos (rotos: el borde con ruido) y lo de alrededor (la tela tirante y oscura de sudor)
    for lado in (-1, 1):
        dx = (x - lado * OJO_X) / OJO_R[0]
        dy = (y - OJO_Y) / OJO_R[1]
        d = np.sqrt(dx ** 2 + dy ** 2) + 0.28 * (T.ruido3(pos, 0.12, 509 + lado, 2) - 0.5)
        agujero = (d < 1.0) & delante
        a[agujero] = 0.0
        orla = (d >= 1.0) & (d < 1.75) & delante
        rgb[orla] *= (0.55 + 0.35 * (d[orla] - 1.0) / 0.75)[..., None]
        # los hilos sueltos del corte
        hil = (d >= 1.0) & (d < 1.22) & delante & (T.azar(h, w, 511 + lado) > 0.45)
        rgb[hil] = T.col("#a08860") * (0.8 + 0.3 * n[hil])[..., None]
        # la sangre que cae del agujero (dos o tres regueros que bajan hasta la boca y mas)
        for j in range(3):
            xr = lado * OJO_X + 0.12 * (j - 1) + 0.05 * lado
            ancho = 0.07 + 0.03 * j
            fin = OJO_Y - 0.9 - 0.55 * j - 0.4 * (lado > 0)
            reg = (np.abs(x - xr - 0.04 * np.sin((y - 28.0) * 7 + j)) < ancho * np.clip((y - fin) / 0.4, 0.2, 1.0)) \
                & (y < OJO_Y - 0.15) & (y > fin) & delante
            rgb[reg] = rgb[reg] * 0.25 + T.col("#3c0807") * 0.75
    # la boca cosida: la costura (la tela fruncida) y las puntadas de bramante en aspa
    en_boca = delante & (np.abs(x) < 0.82)
    fr = np.abs(y - BOCA_Y) < 0.2
    pliegue = np.cos((x / 0.16) * math.pi) * np.clip(1 - np.abs(y - BOCA_Y) / 0.2, 0, 1)
    rgb[en_boca & fr] *= (0.8 + 0.18 * pliegue[en_boca & fr])[..., None]
    costura = en_boca & (np.abs(y - BOCA_Y) < 0.035)
    rgb[costura] = T.col("#120a06")
    paso = 0.36
    u = (x + 0.72) / paso
    fu = u - np.floor(u)
    for sg in (-1, 1):
        diag = np.abs((y - BOCA_Y) / 0.21 - sg * (fu * 2 - 1)) < 0.3
        punt = en_boca & (np.abs(y - BOCA_Y) < 0.22) & diag & (np.abs(x) < 0.72)
        sombra = en_boca & (np.abs(y - BOCA_Y + 0.04) < 0.24) & (np.abs((y - BOCA_Y + 0.04) / 0.21 - sg * (fu * 2 - 1)) < 0.42)
        rgb[sombra & ~punt] *= 0.55
        rgb[punt] = T.col("#c8b080") * (0.75 + 0.35 * n[punt])[..., None]
    sangre_boca = delante & (np.abs(x - 0.15) < 0.06 + 0.02 * (BOCA_Y - y)) & (y < BOCA_Y - 0.1) & (y > BOCA_Y - 1.0)
    rgb[sangre_boca] = rgb[sangre_boca] * 0.3 + T.col("#3a0806") * 0.7
    san = np.clip((T.ruido3(pos, 0.5, 515, 3) - 0.66) * 4, 0, 1)
    rgb = rgb * (1 - 0.6 * san[..., None]) + T.col("#320908") * 0.6 * san[..., None]
    # un remiendo (otra arpillera, mas clara, con sus puntadas) en el lado izquierdo de la cabeza
    rem = (np.abs(x - 1.55) < 0.42) & (np.abs(y - 29.7) < 0.36) & (nor[..., 0] > 0.3)
    rgb[rem] = rgb[rem] * 0.5 + T.col("#8a7450") * 0.55
    borde_rem = rem & ((np.abs(np.abs(x - 1.55) - 0.4) < 0.04) | (np.abs(np.abs(y - 29.7) - 0.34) < 0.04))
    rgb[borde_rem] = T.col("#2a1e12")
    # los pliegues de la tela recogida debajo de la cuerda
    deb = y < CUERDA_Y
    ang = np.arctan2(x, z + 0.2)
    pl = np.cos(11 * ang + 0.7)
    rgb[deb] *= (0.82 + 0.22 * pl[deb] * np.clip((CUERDA_Y - y[deb]) / 0.4, 0, 1))[..., None]
    rgb[np.abs(y - CUERDA_Y) < 0.22] *= 0.6
    rgb = rgb * T.luz_arriba(nor, 0.08)[..., None]
    out = T.rgba(rgb, a)
    # el borde de abajo, roto (con hilos sueltos)
    corte = SACO_ABAJO + 0.15 + 0.28 * T.ruido3(pos * np.array([1, 0, 1]), 0.45, 517, 3)
    out[y < corte, 3] = 0
    hilos = (y < corte) & (y > corte - 0.22) & (T.azar(h, w, 519) > 0.83)
    out[hilos, 3] = 255
    out[hilos, :3] = T.col("#8a7450")
    return out


def _paja(h, w, sem, ancho_hebra=1.0):
    """Hebras de paja a lo largo de la v (texeles): cada columna una hebra con su tono, que ondula un poco, con sus nudos y la
    sombra entre hebra y hebra. Devuelve (tono 0..1, sombra 0..1, id de la hebra)."""
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    xo = X + 1.1 * np.sin(Y / 23.0 + 0.7 * sem) + 0.6 * (T.ruido2(h, w, 30, sem, 2) - 0.5) * 2
    ih = np.floor(xo / ancho_hebra)
    fx = (xo / ancho_hebra) % 1.0
    t0 = T._hash3(ih, ih * 0, ih * 0, sem)
    t1 = T._hash3(ih, ih * 0 + 1, ih * 0, sem)
    tono = 0.25 + 0.7 * t0
    # los nudos (anillos oscuros) a lo largo de cada hebra
    paso = 22 + 18 * t1
    nudo = np.abs(((Y + 37 * t1) / paso) % 1.0 - 0.5) < 0.03
    tono = np.where(nudo, tono * 0.6, tono)
    # el brillo de cada hebra en su centro
    tono = tono * (0.82 + 0.25 * np.sin(np.pi * fx))
    sombra = (T._hash3(ih, ih * 0 + 2, ih * 0, sem) < 0.3).astype(float) * 0.5 + (fx < 0.12) * 0.25
    return np.clip(tono, 0, 1), sombra, ih


def pintar_paja(pz, pos, nor, den):
    """La paja de la coroza: las hebras (centeno y junco: doradas, otras viejas y grises, alguna podrida), los atados de
    bramante arriba de cada hilera, mas oscura y mojada abajo, barro en la de abajo y el borde de pajas sueltas (cada manojo de
    un largo); la cara de dentro, a la sombra."""
    h, w = pos.shape[:2]
    k = pz.op.get("hilera", 0)
    tono, sombra, ih = _paja(h, w, 531 + 7 * k)
    vieja = T.ruido3(pos, 2.0, 533 + k, 3)
    rgb = T.rampa(tono, ["#3a2c18", "#6a5228", "#9a7c40", "#c4a45c", "#dcc27c"])
    gris = T.rampa(tono, ["#2c2822", "#4a443a", "#6e665a", "#8a8274"])
    mg = np.clip((vieja - 0.45) * 2.5, 0, 1)
    rgb = rgb * (1 - mg[..., None]) + gris * mg[..., None]
    rgb *= (1 - 0.55 * sombra)[..., None]
    # podrida (alguna hebra negra) y el hollin
    pod = T._hash3(ih, ih * 0 + 3, ih * 0, 535 + k) < 0.06
    rgb[pod] = rgb[pod] * 0.35 + T.col("#1a140c") * 0.4
    # mas oscura y mojada hacia abajo de toda la coroza, y barro en la de abajo
    moj = np.clip((14.0 - pos[..., 1]) / 9.0, 0, 1)
    rgb *= (1 - 0.4 * moj)[..., None]
    barro = np.clip((9.0 - pos[..., 1]) / 3.5, 0, 1) * np.clip((T.ruido3(pos, 0.8, 537, 3) - 0.35) * 2, 0, 1)
    rgb = rgb * (1 - 0.6 * barro[..., None]) + T.col("#2e2418") * 0.6 * barro[..., None]
    # el atado de arriba de cada hilera (dos vueltas de bramante; la de arriba del todo, a la vista junto al cuello)
    Y = np.mgrid[0:h, 0:w][0].astype(float)
    for yy in (5.0, 9.0):
        at = np.abs(Y - yy) < 1.0
        rgb[at] = T.col("#4a3a26") * (0.75 + 0.3 * T.ruido3(pos[at], 0.2, 539, 2))[..., None]
    if pz.op.get("forro"):
        rgb *= 0.7
    rgb = rgb * T.luz_arriba(nor, 0.05)[..., None]
    out = T.rgba(rgb)
    # el borde de abajo: cada manojo de pajas de un largo, y alguna paja suelta mas larga
    ma = np.floor(np.mgrid[0:h, 0:w][1] / 3.0)
    largo = 4 + 14 * T._hash3(ma, ma * 0, ma * 0, 541 + k) ** 1.5
    suelta = T._hash3(ih, ih * 0 + 4, ih * 0, 543 + k)
    largo = np.where(suelta > 0.93, largo - 8, largo)
    out[Y > h - largo, 3] = 0
    return out


def pintar_sombrero(pz, pos, nor, den):
    """La trenza de paja del sombrero cosida en espiral (bandas con su espiga), quemada por el sol arriba y mas oscura por debajo
    del ala; la cinta de trapo con sangre en la copa, el canto del ala roido (pajas sueltas) y un roto en el ala."""
    h, w = pos.shape[:2]
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    # la trenza: bandas a lo largo de v, cada una con la espiga (pajas en diagonal que cambian de sentido)
    banda = 4.5
    fb = (Y / banda) % 1.0
    ib = np.floor(Y / banda)
    sentido = np.where(fb < 0.5, 1.0, -1.0)
    esp = ((X + sentido * Y * 1.2) / 2.6) % 1.0
    tono = 0.55 + 0.3 * np.sin(np.pi * esp) - 0.25 * (np.abs(fb - 0.5) < 0.05) - 0.3 * (fb < 0.08)
    tono += 0.1 * (T._hash3(ib, ib * 0, ib * 0, 551) - 0.5)
    n = T.ruido3(pos, 1.0, 553, 3)
    rgb = T.rampa(np.clip(tono * (0.85 + 0.3 * n), 0, 1), ["#2a2010", "#5a4626", "#9a7c44", "#c8ac6a", "#e2cc8e"])
    # quemado por el sol (lo de arriba, claro) y la sombra de debajo del ala
    arriba = np.clip(nor[..., 1], 0, 1)
    rgb = rgb * (0.72 + 0.4 * arriba)[..., None]
    debajo = nor[..., 1] < -0.3
    rgb[debajo] *= 0.62
    sucio = np.clip((T.ruido3(pos, 1.4, 555, 3) - 0.5) * 2, 0, 1)
    rgb = rgb * (1 - 0.35 * sucio[..., None]) + T.col("#3a2c1a") * 0.35 * sucio[..., None]
    r = np.hypot(x, (z - SOMBRERO_ZC) / 1.08)
    # la cinta de trapo de la copa (con su nudo detras) y la sangre
    cinta = (y > CINTA[0]) & (y < CINTA[1]) & (r < 2.45)
    tc = T.ruido3(pos, 0.3, 557, 2)
    rgb[cinta] = T.col("#2e1c16") * (0.75 + 0.4 * tc[cinta])[..., None]
    san = cinta & (T.ruido3(pos, 0.35, 559, 3) > 0.6)
    rgb[san] = T.col("#4a0e0a") * (0.8 + 0.3 * tc[san])[..., None]
    nudo = (y > CINTA[0] - 0.4) & (y < CINTA[1] + 0.1) & (np.abs(x + 0.5) < 0.35) & (z < -1.5) & (r < 2.6)
    rgb[nudo] = T.col("#26170f") * (0.8 + 0.3 * tc[nudo])[..., None]
    out = T.rgba(rgb)
    # el canto roido (pajas sueltas) y el roto del ala (detras a la derecha)
    ala = r > 4.6
    roido = ala & (r > 5.05 + 0.25 * (T.ruido3(pos, 0.25, 561, 2) - 0.5)) & (T.azar(h, w, 563) > 0.35)
    out[roido, 3] = 0
    ang = np.arctan2(x, z - SOMBRERO_ZC)
    roto = (np.abs(ang - math.radians(-140)) < 0.16 + 0.05 * (T.ruido3(pos, 0.3, 565, 2) - 0.5)) & (r > 3.7) & (r < 4.7)
    out[roto, 3] = 0
    hilos_roto = (np.abs(ang - math.radians(-140)) < 0.21) & ~roto & (r > 3.6) & (r < 4.8) & (T.azar(h, w, 567) > 0.6)
    out[hilos_roto, :3] = T.col("#c8ac6a")
    return out


def pintar_hoz(pz, pos, nor, den):
    if pz.op.get("mango"):
        img = T.cuero(pz, pos, nor, den, sem=571, base="#3a2a1c", gastado=0.8)
        y = pos[..., 1]
        vir = y > 18.9
        img[vir, :3] = T.col("#4a4640") * (0.7 + 0.4 * T.ruido3(pos[vir], 0.3, 573, 2))[..., None]
        return img
    img = T.acero(pz, pos, nor, den, sem=575, base="#55534e", oxido=0.95, golpes=0.6)
    return img


def pintar_hilo(pz, pos, nor, den):
    rgb = T.col("#6a120e") * (0.7 + 0.5 * T.ruido3(pos, 0.2, 581, 2))[..., None]
    return T.rgba(rgb)


def pintar_muneco(pz, pos, nor, den):
    """La paja del muneco (las hebras a lo largo) con sus atados de hilo rojo en el cuello, la cintura y las munecas."""
    h, w = pos.shape[:2]
    tono, sombra, ih = _paja(h, w, 591)
    rgb = T.rampa(tono, ["#4a3a1c", "#8a6e36", "#b8984e", "#d6bc76"])
    rgb *= (1 - 0.5 * sombra)[..., None]
    y, x = pos[..., 1], pos[..., 0]
    if pz.op.get("brazos"):
        atado = np.abs(np.abs(x - MUNECO[0]) - 0.52) < 0.06
    else:
        atado = (np.abs(y - 17.3) < 0.07) | (np.abs(y - 16.3) < 0.07)
    rgb[atado] = T.col("#7a140e") * (0.75 + 0.35 * T.ruido3(pos[atado], 0.2, 593, 2))[..., None]
    sucio = np.clip((T.ruido3(pos, 0.6, 595, 3) - 0.5) * 2, 0, 1)
    rgb = rgb * (1 - 0.4 * sucio[..., None]) + T.col("#2e2216") * 0.4 * sucio[..., None]
    return T.rgba(rgb * T.luz_arriba(nor, 0.1)[..., None])


def pintar_ojos(pz, pos, nor, den):
    """Lo que arde dentro del saco: dos brasas (rojas por fuera, amarillas en medio) sin pupila."""
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    img = np.zeros((h, w, 4))
    for k in (0, 1):
        cx = w * (0.25 + 0.5 * k)
        dx = (X - cx) / (w * 0.25)
        dy = (Y - h / 2) / (h / 2)
        d = np.sqrt(dx ** 2 + dy ** 2)
        m = d < 1.0
        c = T.rampa(1 - d, ["#5a1004", "#c0360a", "#ff7a1e", "#ffd27a", "#fff2cc"])
        img[m, :3] = c[m]
        img[m, 3] = 255
    return img


def pintar_halo(pz, pos, nor, den):
    """El resplandor de las brasas sobre la arpillera (se suma): naranja, sale por los agujeros."""
    h, w = pos.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(float) + 0.5
    img = np.zeros((h, w, 4))
    for k in (0, 1):
        cx = w * (0.25 + 0.5 * k)
        dx = (X - cx) / (w * 0.25)
        dy = (Y - h / 2) / (h / 2)
        g = np.exp(-(dx ** 2 + dy ** 2) * 2.6) * (np.abs(dx) < 1) * (np.abs(dy) < 1)
        lado = (X < w / 2) if k == 0 else (X >= w / 2)
        img[lado, 0] += 210 * g[lado]
        img[lado, 1] += 80 * g[lado]
        img[lado, 2] += 12 * g[lado]
    img[..., 3] = 255
    return img


# ------------------------------------------------------------------ hacer, guardar y ver

def hacer():
    antes = A.PAL
    A.PAL = PAL
    try:
        ps = piezas()
        for p in ps:
            p.normales()
        alto = M.empaquetar(ps, ATLAS)
        tex = M.pintar_atlas(ps, ATLAS, alto)
    finally:
        A.PAL = antes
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
    Image.fromarray(tex, "RGBA").save(os.path.join(ASSETS, "textures", "entity", NOMBRE + ".png"), optimize=True)
    n = sum(len(p.P) for p in ps)
    print("segador: %d piezas, %d puntos, %d caras, textura %dx%d -> %s" % (
        len(ps), n, sum(len(p.caras) for p in ps), tex.shape[1], tex.shape[0], os.path.relpath(ruta, RAIZ)))


CAMARAS = {"frente": ((0.25, 1.35, 2.9), (0, 1.0, 0), 36), "lado": ((-3.0, 1.3, 0.2), (0, 1.0, 0), 36),
           "tres_cuartos": ((-2.0, 1.55, 2.3), (0, 1.05, 0), 36), "espalda": ((0.9, 1.5, -2.8), (0, 1.0, 0), 36),
           "espalda_lado": ((2.4, 1.4, -2.0), (0, 1.0, 0), 36),
           "cara": ((0.3, 1.8, 1.25), (0, 1.77, 0.05), 20), "arriba": ((-1.2, 2.9, 1.6), (0, 1.6, 0), 30)}


def vistas(carpeta, pose=None, nombre="segador", noche=False, camaras=None):
    import vista_malla as V
    os.makedirs(carpeta, exist_ok=True)
    esq = esqueleto()
    ps, tex = hacer()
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
        vistas(carpeta, nombre="noche", camaras=("cara", "frente"), noche=True)
    else:
        guardar()
