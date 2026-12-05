"""Las animaciones del caballero acorazado (parte 13c1): como las del soldado (`hueco_mov.py`: el mismo esqueleto, las mismas
herramientas), pero derecho y pesado: un caballero en armadura completa no va encorvado; anda despacio, con el peso de las
placas, y corre como puede. Dos maneras de llevar las armas:

  con escudo (la espada larga o la maza y el escudo de caballero), sin prefijo:
    quieto      de pie, derecho: la espada baja a un lado (la punta atras) y el escudo colgado; respira despacio y mira
    andar       la ronda: despacio (0,95 bloques por segundo), pesado, derecho
    correr      a por alguien (3,6 bloques por segundo): el arma lista y el escudo delante
    alerta      al ver a alguien: sube el escudo y el arma y acaba en la guardia (la del soldado: valen sus reacciones)
  a dos manos (el mandoble), con el prefijo "dos_":
    dos_quieto  de pie, el mandoble apoyado en el hombro derecho; la mano izquierda libre
    dos_andar   la ronda con el mandoble al hombro
    dos_correr  a por alguien, el mandoble cruzado delante con las dos manos
    dos_guardia la guardia a dos manos: la punta a la cara del enemigo, el pie izquierdo delante (en bucle)
    dos_alerta  del hombro a la guardia (la mano izquierda coge el puno a medio camino)
    dos_guardia_andar[_i, _d, _a]  andar en guardia a dos manos (para rodear, acercarse y apartarse)
y lo del soldado tal cual (su guardia, andar en guardia y cubierto con el escudo, lo que le pasa —el tambaleo, la guardia rota,
desviado, el paso atras—, la muerte y los criticos que recibe): el mismo esqueleto.

    python3 tools/enemigos/caballero_mov.py               # assets/darkcraft/animaciones/caballero_acorazado.json
    python3 tools/enemigos/caballero_mov.py --vistas DIR  # tiras de fotogramas sin el juego
"""
import json
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import caballero as K  # noqa: E402
import hueco as H  # noqa: E402
import hueco_critico as HC  # noqa: E402
import hueco_mov as HM  # noqa: E402
import hueco_pelea as P  # noqa: E402
from movimientos import Mov  # noqa: E402

FPS = HM.FPS
TOBILLO = HM.TOBILLO_Y
MANDOBLE = 22.4          # de la mano a la punta del mandoble
ESPADA = 18.4            # y de la espada larga
DIST_DOS = 4.4           # de la mano derecha a la izquierda por el puno del mandoble


def orto(h, f):
    """f hecho perpendicular a h (y normalizado): el filo de una hoja."""
    h = np.asarray(h, float)
    h = h / np.linalg.norm(h)
    f = np.asarray(f, float)
    f = f - h * np.dot(f, h)
    return tuple(f / np.linalg.norm(f))


def nrm(v):
    v = np.asarray(v, float)
    return tuple(v / np.linalg.norm(v))


# ------------------------------------------------------------------ las posturas de las manos (ejes del pecho)

_H_REPOSO = nrm((-0.22, -0.72, -0.66))
K_ESPADA_REPOSO = ((-4.55, 15.9, 1.4), _H_REPOSO, orto(_H_REPOSO, (0.0, 0.0, 1.0)), (-0.6, -0.5, -0.7))
K_ESCUDO_REPOSO = ((4.85, 16.6, 1.9), (0.06, 1.0, 0.12), (0.12, -0.5, 0.86), (0.35, -0.6, -0.7))

# el mandoble al hombro: la hoja sube hacia atras y apoya de plano en la hombrera derecha (su linea pasa por
# HOMBRO_APOYO: encima de la hombrera, fuera del yelmo y de la bufa); la mano, 8 mas abajo por la hoja, delante del pecho;
# el filo hacia dentro (la mano, de lado: el puno cruzado delante del pecho; la muneca, por fuera)
_H_HOMBRO = nrm((-0.11, 0.68, -0.72))
HOMBRO_APOYO = (-3.7, 26.6, 0.0)
M_HOMBRO = (tuple(np.asarray(HOMBRO_APOYO) - 8.0 * np.asarray(_H_HOMBRO)), _H_HOMBRO, orto(_H_HOMBRO, (1.0, 0.0, 0.0)),
            (-0.85, -0.5, -0.15))
_H_GUARDIA = nrm((0.12, 0.45, 0.88))
M_GUARDIA = ((-1.6, 19.4, 7.2), _H_GUARDIA, orto(_H_GUARDIA, (0.0, -1.0, 0.0)), (-0.9, -0.5, -0.2))
_H_CRUZADO = nrm((-0.45, 0.85, 0.25))
M_CRUZADO = ((-2.1, 19.5, 5.1), _H_CRUZADO, orto(_H_CRUZADO, (0.0, 0.0, 1.0)), (-0.9, -0.5, -0.1))
IZQ_LIBRE = ((4.5, 15.6, 0.9), (0.05, -0.2, 0.98), (0.0, -0.98, -0.2), (0.3, -0.6, -0.7))


def _izq_en_puno(postura):
    """Donde va la mano izquierda en el puno del mandoble (por debajo de la derecha, hacia el pomo) con esa postura."""
    g, h, f, c = postura
    return (tuple(np.asarray(g) - np.asarray(h) * DIST_DOS), h, f, (0.9, -0.5, -0.2))


def _mano_d(m, claves):
    HM._espada(m, claves)


def _mano_i(m, claves):
    HM._escudo(m, claves)


# ------------------------------------------------------------------ con escudo

def quieto():
    """De pie, derecho (6 s): la espada baja a un lado con la punta atras, el escudo colgado; respira despacio, pasa el peso de
    un pie a otro y mira por aqui y por alla, sin prisa."""
    T = 6.0
    m = Mov("quieto", T)
    r = lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)  # noqa: E731
    m.mover("cadera", *[(k * T / 24, (0.28 * r(k * T / 24), -0.45 - 0.08 * r(k * T / 24, 2, 0.6), 0.0)) for k in range(25)])
    m.giro_f("cadera", lambda t: (1.0, 3.0 * r(t), 1.4 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (1.0, -1.4 * r(t), -0.8 * r(t, 1, 0.5)))
    m.giro_f("pecho", lambda t: (-1.5 + 0.9 * r(t, 2) + 0.3 * r(t, 5, 1.1), -1.0 * r(t), -0.5 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (1.0 + 0.4 * r(t, 2, 0.8), 0.0, 0.0))
    m.giro_f("cabeza", lambda t: (-1.0 + 0.8 * r(t, 2, 1.4), 12.0 * r(t, 1, 1.8) + 3.0 * r(t, 3, 0.3), 1.5 * r(t, 1, 0.2)))
    _mano_d(m, [(0.0,) + K_ESPADA_REPOSO, (T / 2,) + HM._fija(K_ESPADA_REPOSO, (0.0, -0.15, 0.1)), (T,) + K_ESPADA_REPOSO])
    _mano_i(m, [(0.0,) + K_ESCUDO_REPOSO, (T / 2,) + HM._fija(K_ESCUDO_REPOSO, (0.0, -0.15, 0.0)), (T,) + K_ESCUDO_REPOSO])
    return HM.pies_quietos(m, d=(-2.15, -0.3), i=(2.1, 0.35), polo_abre=12.0)


def andar():
    """La ronda (0,95 bloques por segundo): pesado y derecho; la espada y el escudo se mecen un poco."""
    m = HM.marcha("andar", 0.95, 1.3, apoyo=0.63, paso=1.45, baja=0.75, bote=0.3, giro_cadera=7.0, inclina=3.0)
    T = m.largo
    _mano_d(m, [(k * T / 4,) + HM._fija(K_ESPADA_REPOSO, (0.0, 0.12 * math.sin(math.pi * k / 2), 0.6 * math.cos(math.pi * k / 2)))
                for k in range(5)])
    _mano_i(m, [(k * T / 4,) + HM._fija(K_ESCUDO_REPOSO, (0.0, 0.0, -0.45 * math.cos(math.pi * k / 2))) for k in range(5)])
    return m


def correr():
    """A por alguien (3,6 bloques por segundo): pesado, el arma lista y el escudo delante."""
    m = HM.marcha("correr", 3.6, 0.72, apoyo=0.4, paso=3.0, baja=1.45, bote=0.6, giro_cadera=8.0, inclina=12.0)
    T = m.largo
    _mano_d(m, [(k * T / 4,) + HM._fija(HM.ESPADA_CORRER, (0.0, 0.3 * math.sin(math.pi * k / 2), 0.7 * math.cos(math.pi * k / 2)))
                for k in range(5)])
    _mano_i(m, [(k * T / 4,) + HM._fija(HM.ESCUDO_CORRER, (0.0, 0.25 * math.sin(math.pi * k / 2), -0.5 * math.cos(math.pi * k / 2)))
                for k in range(5)])
    return m


def alerta():
    """Al ver a alguien (0,9 s): se planta, sube el escudo y la espada y acaba en la guardia (la del soldado)."""
    L = 0.9
    m = Mov("alerta", L, bucle=False)
    m.mover("cadera", (0.0, (0.0, -0.45, 0.0)), (0.15, (0.0, -0.3, -0.2)), (0.5, (0.0, -1.55, -0.2)), (L, (0.0, -1.5, -0.2)))
    m.giro("cadera", (0.0, (1.0, 0.0, 0.0)), (0.15, (-1.5, 0.0, 0.0)), (0.5, (6.0, -12.0, 0.0)), (L, (6.0, -14.0, 0.0)))
    m.giro("cintura", (0.0, (1.0, 0.0, 0.0)), (0.15, (-1.0, 0.0, 0.0)), (0.5, (4.0, 5.0, 0.0)), (L, (4.0, 6.0, 0.0)))
    m.giro("pecho", (0.0, (-1.5, 0.0, 0.0)), (0.15, (-4.0, 0.0, 0.0)), (0.5, (5.0, 4.0, 0.0)), (L, (5.0, 4.0, 0.0)))
    m.giro("cuello", (0.0, (1.0, 0.0, 0.0)), (0.12, (-2.0, 0.0, 0.0)), (L, (3.0, 0.0, 0.0)))
    m.giro("cabeza", (0.0, (-1.0, 0.0, 0.0)), (0.1, (-8.0, 0.0, 3.0)), (0.35, (-8.0, 3.0, 0.0)), (L, (-8.0, 4.0, 0.0)))
    # (la espada sube por fuera: de la punta atras a la punta delante pasando por el lado, no por el suelo)
    _H_FUERA = nrm((-0.75, -0.15, 0.62))
    fuera = ((-5.0, 17.2, 2.8), _H_FUERA, orto(_H_FUERA, (0.0, -1.0, 0.0)), (-0.7, -0.8, -0.3))
    _mano_d(m, [(0.0,) + K_ESPADA_REPOSO, (0.2,) + HM._fija(K_ESPADA_REPOSO, (0.0, 1.2, 1.0)), (0.36,) + fuera,
                (0.55,) + HM.ESPADA_LISTA, (L,) + HM.ESPADA_LISTA])
    _mano_i(m, [(0.0,) + K_ESCUDO_REPOSO, (0.2,) + HM._fija(K_ESCUDO_REPOSO, (0.0, 1.0, 0.6)), (0.5,) + HM.ESCUDO_GUARDIA,
                (L,) + HM.ESCUDO_GUARDIA])
    a = math.radians(12.0)
    m.ik("pierna_d", lambda t: np.array([-2.15 - 0.15 * A.suave((t - 0.2) / 0.35), TOBILLO + 0.8 * math.sin(math.pi *
                                         min(1, max(0, (t - 0.2) / 0.35))), -0.3 - 1.9 * A.suave((t - 0.2) / 0.35)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([2.1 - 0.5 * A.suave((t - 0.3) / 0.3), TOBILLO + 0.6 * math.sin(math.pi *
                                        min(1, max(0, (t - 0.3) / 0.3))), 0.35 + 2.05 * A.suave((t - 0.3) / 0.3)]),
         (math.sin(a), 0.0, math.cos(a)))
    return m


# ------------------------------------------------------------------ a dos manos (el mandoble)

def _dos(m, claves, dist=DIST_DOS):
    """Las dos manos en el puno del mandoble por claves (t, agarre, hoja, filo, codo) de la derecha (ejes del pecho)."""
    HM._espada(m, claves)
    m.dos_manos(dist=dist, hombros=(0.0, 0.0, 0.0))


def dos_quieto():
    """De pie, derecho (6 s), el mandoble apoyado en el hombro derecho; la izquierda, libre, junto a la cadera."""
    T = 6.0
    m = Mov("dos_quieto", T)
    r = lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)  # noqa: E731
    m.mover("cadera", *[(k * T / 24, (0.25 * r(k * T / 24), -0.45 - 0.08 * r(k * T / 24, 2, 0.6), 0.0)) for k in range(25)])
    m.giro_f("cadera", lambda t: (1.0, 4.0 + 2.5 * r(t), 1.2 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (1.0, -1.2 * r(t), -0.7 * r(t, 1, 0.5)))
    m.giro_f("pecho", lambda t: (-1.5 + 0.9 * r(t, 2) + 0.3 * r(t, 5, 1.1), -3.0 - 0.8 * r(t), -0.4 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (1.0 + 0.4 * r(t, 2, 0.8), 0.0, 0.0))
    m.giro_f("cabeza", lambda t: (-1.0 + 0.8 * r(t, 2, 1.4), 10.0 * r(t, 1, 1.8) + 3.0 * r(t, 3, 0.3), 1.2 * r(t, 1, 0.2)))
    _mano_d(m, [(0.0,) + M_HOMBRO, (T / 2,) + HM._fija(M_HOMBRO, (0.0, -0.12, 0.0)), (T,) + M_HOMBRO])
    _mano_i(m, [(0.0,) + IZQ_LIBRE, (T / 2,) + HM._fija(IZQ_LIBRE, (0.0, -0.15, 0.1)), (T,) + IZQ_LIBRE])
    return HM.pies_quietos(m, d=(-2.15, -0.25), i=(2.1, 0.3), polo_abre=12.0)


def dos_andar():
    """La ronda con el mandoble al hombro: pesado y derecho; la mano izquierda se mece."""
    m = HM.marcha("dos_andar", 0.95, 1.3, apoyo=0.63, paso=1.45, baja=0.75, bote=0.3, giro_cadera=7.0, inclina=3.0)
    T = m.largo
    _mano_d(m, [(k * T / 4,) + HM._fija(M_HOMBRO, (0.0, 0.1 * math.sin(math.pi * k / 2), 0.15 * math.cos(math.pi * k / 2)))
                for k in range(5)])
    _mano_i(m, [(k * T / 4,) + HM._fija(IZQ_LIBRE, (0.0, 0.2 * abs(math.sin(math.pi * k / 2)), -1.1 * math.cos(math.pi * k / 2)))
                for k in range(5)])
    return m


def dos_correr():
    """A por alguien: el mandoble cruzado delante, con las dos manos (la punta por encima del hombro derecho)."""
    m = HM.marcha("dos_correr", 3.6, 0.72, apoyo=0.4, paso=3.0, baja=1.45, bote=0.6, giro_cadera=6.0, inclina=12.0)
    T = m.largo
    _dos(m, [(k * T / 4,) + HM._fija(M_CRUZADO, (0.15 * math.cos(math.pi * k / 2), 0.3 * math.sin(math.pi * k / 2), 0.0))
             for k in range(5)])
    return m


DOS_TORSO = ((-16.0, 6.0, 3.0), (6.0, 4.0, 4.0), 1.6, -0.2)
DOS_PIE_D, DOS_PIE_I = (-2.4, TOBILLO, -2.4), (1.7, TOBILLO, 2.6)


def dos_guardia():
    """La guardia a dos manos (en bucle, 2,4 s): las rodillas dobladas, el pie izquierdo delante y la punta del mandoble a la
    cara del enemigo; respira y la punta se mece un poco."""
    T = 2.4
    m = Mov("dos_guardia", T)
    r = lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)  # noqa: E731
    g, inc, baja, ad = DOS_TORSO
    m.mover("cadera", *[(k * T / 12, (0.0, -baja - 0.12 * r(k * T / 12, 2), ad)) for k in range(13)])
    m.giro_f("cadera", lambda t: (inc[0], g[0], 0.0))
    m.giro_f("cintura", lambda t: (inc[1], g[1], 0.0))
    m.giro_f("pecho", lambda t: (inc[2] + 1.0 * r(t, 2), g[2], 0.0))
    m.giro_f("cuello", lambda t: (3.0, 2.0, 0.0))
    m.giro_f("cabeza", lambda t: (-8.0, 5.0 + 1.5 * r(t), 0.0))
    _dos(m, [(0.0,) + M_GUARDIA, (T / 2,) + HM._fija(M_GUARDIA, (0.0, -0.3, 0.0)), (T,) + M_GUARDIA])
    a = math.radians(14.0)
    m.ik("pierna_d", DOS_PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", DOS_PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


def dos_alerta():
    """Del hombro a la guardia (0,9 s): baja el mandoble por delante y la mano izquierda lo coge a medio camino."""
    L = 0.9
    m = Mov("dos_alerta", L, bucle=False)
    g, inc, baja, ad = DOS_TORSO
    m.mover("cadera", (0.0, (0.0, -0.45, 0.0)), (0.15, (0.0, -0.3, -0.2)), (0.5, (0.0, -baja - 0.05, ad)), (L, (0.0, -baja, ad)))
    m.giro("cadera", (0.0, (1.0, 4.0, 0.0)), (0.15, (-1.5, 2.0, 0.0)), (0.5, (inc[0], g[0] + 2.0, 0.0)), (L, (inc[0], g[0], 0.0)))
    m.giro("cintura", (0.0, (1.0, 0.0, 0.0)), (0.5, (inc[1], g[1], 0.0)), (L, (inc[1], g[1], 0.0)))
    m.giro("pecho", (0.0, (-1.5, -3.0, 0.0)), (0.15, (-4.0, -2.0, 0.0)), (0.5, (inc[2], g[2], 0.0)), (L, (inc[2], g[2], 0.0)))
    m.giro("cuello", (0.0, (1.0, 0.0, 0.0)), (0.12, (-2.0, 0.0, 0.0)), (L, (3.0, 2.0, 0.0)))
    m.giro("cabeza", (0.0, (-1.0, 0.0, 0.0)), (0.1, (-8.0, 0.0, 3.0)), (0.35, (-8.0, 4.0, 0.0)), (L, (-8.0, 5.0, 0.0)))
    # la derecha: del hombro, la hoja hacia arriba delante, a la guardia
    _H_ALTO = nrm((-0.05, 0.98, 0.2))
    alto = ((-1.8, 21.6, 6.6), _H_ALTO, orto(_H_ALTO, (0.0, 0.0, 1.0)), (-0.9, -0.5, -0.1))
    claves_d = [(0.0,) + M_HOMBRO, (0.3,) + alto, (0.6,) + M_GUARDIA, (L,) + M_GUARDIA]
    _mano_d(m, claves_d)
    # la izquierda: de libre al puno (por debajo de la derecha, siguiendola cada 0,05 s desde que lo coge)
    cd = A.Curva([(c[0], c[1]) for c in claves_d])
    ch = A.Curva([(c[0], c[2]) for c in claves_d])
    claves_i = [(0.0,) + IZQ_LIBRE, (0.18,) + HM._fija(IZQ_LIBRE, (-1.0, 1.2, 2.0))]
    for t in np.arange(0.36, L + 1e-6, 0.05):
        gd = np.asarray(cd(t))
        hd = np.asarray(ch(t))
        hd = hd / np.linalg.norm(hd)
        claves_i.append((float(t), tuple(gd - hd * DIST_DOS), tuple(hd), orto(hd, (0.0, -1.0, 0.0)), (0.9, -0.5, -0.2)))
    _mano_i(m, claves_i)
    a = math.radians(12.0)
    m.ik("pierna_d", lambda t: np.array([-2.15 - 0.25 * A.suave((t - 0.2) / 0.35), TOBILLO + 0.8 * math.sin(math.pi *
                                         min(1, max(0, (t - 0.2) / 0.35))), -0.25 - 2.15 * A.suave((t - 0.2) / 0.35)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([2.1 - 0.4 * A.suave((t - 0.3) / 0.3), TOBILLO + 0.6 * math.sin(math.pi *
                                        min(1, max(0, (t - 0.3) / 0.3))), 0.3 + 2.3 * A.suave((t - 0.3) / 0.3)]),
         (math.sin(a), 0.0, math.cos(a)))
    return m


def dos_andar_guardia(nombre, dx, dz, vel=0.8, T=0.8, apoyo=0.55, paso=1.2):
    """Andar en guardia a dos manos hacia (dx, dz) (como el del soldado: pasitos cortos sin bajar la guardia)."""
    S = vel * T * HM.PX_BLOQUE
    A_ = S * apoyo / 2.0
    m = Mov(nombre, T, bucle=True, fase="distancia", zancada=vel * T)
    d = np.array([dx, 0.0, dz], float)
    d = d / np.linalg.norm(d)
    base = {"d": np.array(DOS_PIE_D, float), "i": np.array(DOS_PIE_I, float)}

    def pie(t, lado):
        psi = ((t / T) - (0.0 if lado == "d" else 0.5)) % 1.0
        if psi < apoyo:
            return base[lado] + d * A_ * (1.0 - 2.0 * psi / apoyo)
        u = (psi - apoyo) / (1.0 - apoyo)
        q = base[lado] + d * A_ * (-1.0 + 2.0 * A.suave(u))
        q[1] += paso * math.sin(math.pi * u) ** 1.2
        return q

    a = math.radians(14.0)
    m.ik("pierna_d", lambda t: pie(t, "d"), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: pie(t, "i"), (math.sin(a), 0.0, math.cos(a)))
    g, inc, baja, ad = DOS_TORSO
    m.mover("cadera", *[(k * T / 12, (0.0, -baja - 0.1 + 0.18 * math.cos(4 * math.pi * k / 12), ad)) for k in range(13)])
    m.giro_f("cadera", lambda t: (inc[0], g[0], 1.6 * dx * math.sin(2 * math.pi * t / T)))
    m.giro_f("cintura", lambda t: (inc[1], g[1], 0.0))
    m.giro_f("pecho", lambda t: (inc[2] + 0.6 * math.cos(4 * math.pi * t / T), g[2], -0.8 * dx * math.sin(2 * math.pi * t / T)))
    m.giro_f("cuello", lambda t: (3.0, 2.0, 0.0))
    m.giro_f("cabeza", lambda t: (-8.0, 5.0, 0.0))
    _dos(m, [(k * T / 4,) + HM._fija(M_GUARDIA, (0.0, 0.2 * math.cos(math.pi * k), 0.0)) for k in range(5)])
    return m


def dos_andares():
    return [dos_andar_guardia("dos_guardia_andar", 0.0, 1.0), dos_andar_guardia("dos_guardia_andar_i", 1.0, 0.0),
            dos_andar_guardia("dos_guardia_andar_d", -1.0, 0.0), dos_andar_guardia("dos_guardia_andar_a", 0.0, -1.0, vel=0.7)]


# ------------------------------------------------------------------ todas

def propias():
    return [quieto(), andar(), correr(), alerta(), dos_quieto(), dos_andar(), dos_correr(), dos_guardia(), dos_alerta()] \
        + dos_andares()


def todas():
    """Las suyas, las de su pelea (`caballero_pelea.py`: con el mandoble y el salto) y las del soldado que valen tal cual (su
    guardia, la muerte, la pelea con el escudo y los criticos que recibe)."""
    import caballero_pelea as CP
    return propias() + CP.todas() + [HM.guardia(), HM.muerte()] + P.todas() + HC.todas()


def guardar():
    esq = K.esqueleto()
    nombres = [h.nombre for h in esq.huesos]
    clips = {}
    import caballero_pelea as CP
    combate = {**P.COMBATE, **HC.COMBATE, **CP.COMBATE}
    for m in todas():
        q, p = [], []
        usados = set()
        for pose in HM.muestras(m, esq):
            fq, fp = [], []
            for n in nombres:
                qq, pp = pose.get(n, (None, None))
                qq = np.array([1.0, 0, 0, 0]) if qq is None else A.q_norm(qq)
                if qq[0] < 0:
                    qq = -qq
                pp = np.zeros(3) if pp is None else np.asarray(pp, float)
                if n in pose:
                    usados.add(n)
                fq += [round(float(x), 4) for x in qq]
                fp += [round(float(x), 3) for x in pp]
            q.append(fq)
            p.append(fp)
        c = {"largo": round(m.largo, 4), "bucle": m.bucle, "fase": m.fase, "huesos": sorted(usados, key=nombres.index),
             "q": q, "p": p}
        if m.zancada:
            c["zancada"] = round(m.zancada, 4)
        if m.nombre in combate:
            c["combate"] = {k: [round(x, 3) for x in v] for k, v in combate[m.nombre].items()}
        clips[m.nombre] = c
    d = {"formato": 1, "fps": FPS, "huesos": nombres, "clips": clips}
    ruta = os.path.join(H.ASSETS, "animaciones", K.NOMBRE + ".json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    print("animaciones del caballero acorazado: %d (%d KB) -> %s" % (len(clips), os.path.getsize(ruta) // 1024,
                                                                    os.path.relpath(ruta, H.RAIZ)))


# ------------------------------------------------------------------ ver sin el juego

def armas(esq, pose, dos):
    """El mandoble (o la espada y el escudo) como cajas de color, en los ejes de cada mano desde su agarre."""
    mundo = esq.mundo(pose)
    out = []
    if dos:
        cajas = {"d": [((-0.3, -1.0, 3.4), (0.3, 1.0, 22.4)), ((-0.7, -3.4, 2.6), (0.7, 3.4, 3.4)), ((-0.45, -0.45, -6.2), (0.45, 0.45, 2.6))]}
    else:
        cajas = {"d": [((-0.25, -0.85, 2.0), (0.25, 0.85, 18.4)), ((-0.6, -3.0, 1.2), (0.6, 3.0, 2.0)), ((-0.5, -0.6, -2.6), (0.5, 0.6, 1.2))],
                 "i": [((2.0, -3.6, -7.6), (2.6, 7.6, 6.2))]}
    col = {"d": (0.72, 0.74), "i": (0.42, 0.3)}
    for lado, cs in cajas.items():
        m = mundo["mano_" + lado]
        g = np.array([(-1 if lado == "d" else 1) * H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
        o = (m @ np.array([*g, 1.0]))[:3]
        R = m[:3, :3]
        for a, b in cs:
            x0, y0, z0 = a
            x1, y1, z1 = b
            Pp = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1],
                           [x0, y1, z1]])
            Pp = ((R @ Pp.T).T + o) / 16.0
            for c in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]:
                n = np.cross(Pp[c[1]] - Pp[c[0]], Pp[c[2]] - Pp[c[0]])
                n = n / max(np.linalg.norm(n), 1e-9)
                for tri in ((c[0], c[1], c[2]), (c[0], c[2], c[3])):
                    out.append((Pp[list(tri)], np.array([n] * 3), [col[lado]] * 3, 4))
    return out


class FisicaCapa:
    """La capa y el penacho como los mueve el juego (`client/enemigos/AnimadorHueco`: las mismas cuentas), para verlos sin el
    juego: `paso(pose, dt, adelante, acel, yaw_vel, t)` pone en la pose los giros de sus huesos."""

    ABAJO = 5.6

    def __init__(self, esq, desfase=0.0):
        self.esq = esq
        self.desfase = desfase
        self.Y = [esq["capa_%d" % (k + 1)].pivote[1] for k in range(4)] + [self.ABAJO]
        self.Z = [esq["capa_%d" % (k + 1)].pivote[2] for k in range(4)]
        self.Z.append(self.Z[3])
        self.L, self.rest = [], []
        for k in range(4):
            dy, dz = self.Y[k] - self.Y[k + 1], self.Z[k] - self.Z[k + 1]
            self.L.append(math.hypot(dy, dz))
            self.rest.append(math.degrees(math.atan2(dz, dy)))
        self.ang, self.vel = [0.0] * 4, [0.0] * 4
        self.lado = self.lado_vel = 0.0
        self.pen, self.pen_vel = [0.0, 0.0], [0.0, 0.0]
        self.pen_lado = self.pen_lado_vel = 0.0
        self.lista = False
        self.empuje = 0.0

    @staticmethod
    def _inc(mundo, n):
        m = mundo[n]
        return math.degrees(math.atan2(m[2, 1], m[1, 1]))

    def _obstaculos(self, mundo):
        out = []

        def punto(h, x, y, z, r):
            p = self.esq.punto(mundo, h, (x, y, z))
            out.append((p[1], p[2], r))
        punto("cadera", 0.0, 15.6, -0.45, 2.75)
        punto("cadera", 0.0, 13.6, -0.3, 2.2)
        for lado, x in (("d", -1.8), ("i", 1.8)):
            for k in range(4):
                s = k / 3.0
                punto("muslo_" + lado, x, 14.6 - 6.3 * s, 0.17, 1.35)
            for k in range(4):
                s = k / 3.0
                punto("pierna_" + lado, x, 8.0 - 5.6 * s, 0.05 - 0.25 * s, 1.45)
        return out

    @staticmethod
    def _minimo(obs, y0, z0, L, ang):
        mn = -90.0
        r0 = math.radians(ang)
        dy, dz = -math.cos(r0), -math.sin(r0)
        for oy, oz, r in obs:
            cy, cz = oy - y0, oz - z0
            along = cy * dy + cz * dz
            if along < -0.5 or along > L + 0.6:
                continue
            rr = r + 0.3
            R = math.hypot(cy, cz)
            if R <= rr + 1e-3:
                continue
            psi = math.atan2(cz, -cy)
            mn = max(mn, math.degrees(math.asin(rr / R) - psi))
        return mn

    @staticmethod
    def _xz(x, z):
        hx, hz = math.radians(x) / 2, math.radians(z) / 2
        ca, sa, cc, sc = math.cos(hx), math.sin(hx), math.cos(hz), math.sin(hz)
        return np.array([ca * cc, sa * cc, -sa * sc, ca * sc])

    def paso(self, pose, dt, adelante, acel, yaw_vel, t):
        mundo = self.esq.mundo(pose)
        inc = self._inc(mundo, "pecho")
        if not self.lista:
            self.ang = [max(0.0, inc)] * 4
            self.lista = True
        pasos = max(1, math.ceil(dt / (1 / 60)))
        h = dt / pasos
        a = min(12.0, max(-12.0, acel * 1.4))
        for k in range(4):
            libre = adelante * (4.0 + 2.0 * k) + a * (0.6 + 0.25 * k) + (1.2 + 0.9 * k) * math.sin(
                t * (1.7 + 0.3 * k) + self.desfase + k * 0.9)
            libre = min(70.0, max(-10.0, libre))
            kk, c = 48.0 - 6.0 * k, 8.0 - 0.8 * k
            for _ in range(pasos):
                self.vel[k] += ((libre - self.ang[k]) * kk - self.vel[k] * c) * h
                self.ang[k] += self.vel[k] * h
        lado = min(9.0, max(-9.0, -yaw_vel * 0.05))
        for _ in range(pasos):
            self.lado_vel += ((lado - self.lado) * 30.0 - self.lado_vel * 6.0) * h
            self.lado += self.lado_vel * h
        self.empuje = 0.0
        obs = self._obstaculos(mundo)
        if self.ang[0] < inc - 0.5:
            self.ang[0] = inc - 0.5
            self.vel[0] = max(self.vel[0], 0.0)
        for _ in range(2):
            p = self.esq.punto(mundo, "pecho", (0.0, self.Y[0], self.Z[0]))
            y, z = p[1], p[2]
            for k in range(4):
                ang = self.rest[k] + self.ang[k]
                mn = self._minimo(obs, y, z, self.L[k], ang)
                if ang < mn:
                    self.empuje = max(self.empuje, mn - ang)
                    self.ang[k] = mn - self.rest[k]
                    self.vel[k] = max(self.vel[k], 0.0)
                    ang = mn
                r = math.radians(ang)
                y -= self.L[k] * math.cos(r)
                z -= self.L[k] * math.sin(r)
            for k in range(3, 0, -1):
                tope = self.ang[k] - 20.0
                if self.ang[k - 1] < tope:
                    self.ang[k - 1] = tope
                    self.vel[k - 1] = max(self.vel[k - 1], 0.0)
        for k in range(4):
            local = self.ang[k] - (inc if k == 0 else self.ang[k - 1])
            pose["capa_%d" % (k + 1)] = (self._xz(local, self.lado * (0.5 if k == 0 else 0.25)), None)
        # el penacho
        inc_c = self._inc(mundo, "cabeza")
        for k in range(2):
            libre = -inc_c * (0.4 if k == 0 else 0.15) + adelante * (4.0 + 3.0 * k) + (1.5 + 1.5 * k) * math.sin(
                t * (2.1 + 0.5 * k) + self.desfase * 1.3 + k)
            libre = min(45.0, max(-20.0, libre))
            for _ in range(pasos):
                self.pen_vel[k] += ((libre - self.pen[k]) * (60.0 - 10.0 * k) - self.pen_vel[k] * (6.0 - k)) * h
                self.pen[k] += self.pen_vel[k] * h
            self.pen[k] = min(45.0, max(-20.0, self.pen[k]))
        lado = min(22.0, max(-22.0, -yaw_vel * 0.09))
        for _ in range(pasos):
            self.pen_lado_vel += ((lado - self.pen_lado) * 40.0 - self.pen_lado_vel * 5.0) * h
            self.pen_lado += self.pen_lado_vel * h
        pose["penacho_1"] = (self._xz(self.pen[0], self.pen_lado * 0.6), None)
        pose["penacho_2"] = (self._xz(self.pen[1], self.pen_lado * 0.5), None)
        return pose


_CACHE = {}


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), con=("almete", "capa"), vel=None, nombre=None):
    import malla3d as M
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = K.esqueleto()
    if con not in _CACHE:
        ps, tex = K.hacer(K.GRUPOS)
        _CACHE[con] = ([p for p in ps if p.grupo is None or p.grupo in con], tex)
    ps, tex = _CACHE[con]
    dos = m.nombre.startswith("dos_")
    cams = {"lado": ((-3.6, 1.25, 0.3), (0, 0.98, 0.3)), "tres_cuartos": ((-2.5, 1.55, 2.8), (0, 0.98, 0.2)),
            "frente": ((0.3, 1.25, 3.6), (0, 0.98, 0)), "detras": ((1.0, 1.45, -3.4), (0, 0.98, 0)),
            "arriba": ((-0.6, 3.1, 1.3), (-0.1, 1.55, 0.0))}
    tiempos = [m.largo * j / (n if m.bucle else max(1, n - 1)) for j in range(n)]
    poses = {}
    if vel is not None:
        # (la capa y el penacho como en el juego: desde 2 s antes, a 60 por segundo; en bucle, el clip da vueltas)
        fis = FisicaCapa(esq)
        dt = 1 / 60
        t = -2.0
        while t <= m.largo + 1e-6:
            tt = t % m.largo if m.bucle else max(0.0, t)
            pose = m.pose(tt, esq)
            fis.paso(pose, dt, vel, 0.0, 0.0, t)
            for j, tj in enumerate(tiempos):
                if j not in poses and t >= tj - 1e-6:
                    poses[j] = pose
            t += dt
    filas = []
    for k in camaras:
        cam, mira = cams[k]
        cuadros = []
        for j in range(n):
            t = tiempos[j]
            pose = poses.get(j) or m.pose(t, esq)
            defo = M.deformar(ps, esq, pose)
            tris = V.triangulos(defo, tex.shape[1], tex.shape[0], extra=V.suelo() + armas(esq, pose, dos))
            cuadros.append(V.dibujar(tris, tex, cam, mira, ancho=200, alto=260, fov=40, ss=1))
        fila = Image.new("RGB", (200 * n, 260))
        for j, c in enumerate(cuadros):
            fila.paste(c, (200 * j, 0))
        filas.append(fila)
    out = Image.new("RGB", (200 * n, 260 * len(filas) + 16), (30, 30, 36))
    for j, f in enumerate(filas):
        out.paste(f, (0, 16 + 260 * j))
    ImageDraw.Draw(out).text((4, 2), "%s (%.2f s%s)%s" % (m.nombre, m.largo, ", bucle" if m.bucle else "",
                                                         "" if vel is None else ", capa a %.1f b/s" % vel), fill=(255, 255, 255))
    out.save(os.path.join(carpeta, (nombre or m.nombre) + ".png"))


def alcance(m, n=30):
    """Lo que le falta a cada mano para llegar a donde se pide (pixeles; lo peor de n momentos)."""
    esq = K.esqueleto()
    rest = {l: np.array([s * H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]]) for l, s in (("d", -1), ("i", 1))}
    peor = {}
    for k in range(n + 1):
        t = m.largo * k / n
        pose = m.pose(t, esq)
        mundo = esq.mundo(pose)
        for lado, p in m._agarres.items():
            q = esq.punto(mundo, "mano_" + lado, rest[lado])
            dd = float(np.linalg.norm(q - p))
            if dd > peor.get(lado, (0.0, 0.0))[0]:
                peor[lado] = (dd, t)
    return peor


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        for m in propias():
            if solo and m.nombre not in solo:
                continue
            tira(m, carpeta, camaras=cams)
            print("vista", m.nombre, " le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in alcance(m).items()})
    else:
        guardar()
