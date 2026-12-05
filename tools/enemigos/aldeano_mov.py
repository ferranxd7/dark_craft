"""Las animaciones del aldeano enloquecido (parte 13d1): como las del soldado (`hueco_mov.py`: el mismo esqueleto, las mismas
herramientas), pero de alguien vivo que ha perdido la cabeza: encorvado, los hombros subidos, la cabeza adelantada y ladeada que
da tirones, la respiracion agitada (jadea), un pie que cojea; la antorcha en alto en la mano izquierda y lo otro (la cuchilla,
la hoz o el garrote) en la derecha, que tiembla. Corre como un loco, echado hacia delante con el arma en alto, y al ver a alguien
grita con los brazos abiertos (la antorcha y el arma arriba) y se agacha para pelear.

  con una mano y la antorcha, sin prefijo:
    quieto      de pie, encorvado, la antorcha en alto delante y el arma baja; jadea, se mece y la cabeza da tirones
    andar       la ronda (1,2 bloques por segundo): encorvado, cojeando, la antorcha en alto
    correr      a por alguien (4,8 bloques por segundo): echado hacia delante, el arma en alto y la antorcha delante
    alerta      al ver a alguien: se endereza, echa la cabeza atras y grita con los brazos abiertos (acaba en la guardia)
    guardia     agachado, la antorcha delante hacia el enemigo y el arma en alto junto al hombro (en bucle)
    guardia_andar[_i, _d, _a]  andar en guardia (para rodear, acercarse y apartarse)
  con la horca, a dos manos, con el prefijo "dos_" (la derecha detras y la izquierda 7 mas adelante en el palo):
    dos_quieto  de pie, la horca cruzada delante con los dientes arriba
    dos_andar   la ronda con la horca cruzada
    dos_correr  a por alguien con la horca por delante, los dientes al frente
    dos_guardia de lado, la horca al frente con los dientes a la altura del pecho del otro (en bucle)
    dos_alerta  grita con la horca en alto y la baja hacia el enemigo
    dos_guardia_andar[_i, _d, _a]
y lo del soldado que vale tal cual (lo que le pasa —el tambaleo, desviado, el paso atras—, la muerte y los criticos que recibe;
con la horca, lo del caballero con el mandoble). Sus golpes (parte 13d2), en `aldeano_pelea.py`.

    python3 tools/enemigos/aldeano_mov.py               # assets/darkcraft/animaciones/aldeano_enloquecido.json
    python3 tools/enemigos/aldeano_mov.py --vistas DIR  # tiras de fotogramas sin el juego (y lo que le falta a cada mano)
"""
import json
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import dosmanos as DM  # noqa: E402
import hueco as H  # noqa: E402
import hueco_mov as HM  # noqa: E402
from movimientos import Mov  # noqa: E402

FPS = HM.FPS
TOBILLO = HM.TOBILLO_Y
NOMBRE = "aldeano_enloquecido"
DIST_HORCA = -7.0          # la mano izquierda, 7 mas adelante en el palo de la horca
HOMBROS_HORCA = (0.6, -0.2, 0.9)


def nrm(v):
    v = np.asarray(v, float)
    return tuple(v / np.linalg.norm(v))


def orto(h, f):
    """f hecho perpendicular a h (y normalizado)."""
    h = np.asarray(h, float)
    h = h / np.linalg.norm(h)
    f = np.asarray(f, float)
    f = f - h * np.dot(f, h)
    return tuple(f / np.linalg.norm(f))


def tirones(t, lista):
    """Tirones (giros rapidos que van y vuelven): para cada (t0, (x, y, z), ancho), un pico en t0."""
    out = np.zeros(3)
    for t0, v, w in lista:
        out += np.asarray(v, float) * math.exp(-((t - t0) / w) ** 2)
    return out


def _postura(G, h, f, c):
    return (tuple(G), nrm(h), orto(h, f), nrm(c))


def _pb(G, h, f, c, inc):
    """Una postura con la hoja y el filo dados en los ejes del cuerpo (la antorcha derecha aunque el pecho se eche hacia
    delante), pasados a los del pecho con lo que se inclinan la cadera, la cintura y el pecho (`inc`)."""
    hh = DM.al_pecho(h, (0.0, 0.0, 0.0), inc)
    ff = DM.al_pecho(f, (0.0, 0.0, 0.0), inc)
    return _postura(G, hh, ff, c)


# lo que se inclinan la cadera, la cintura y el pecho en cada una (para los `_pb`)
INC_QUIETO, INC_ANDAR, INC_CORRER, INC_GUARDIA = (5.0, 6.0, 12.0), (5.25, 4.5, 5.25), (7.7, 6.6, 7.7), (8.0, 6.0, 12.0)


# ------------------------------------------------------------------ las posturas de las manos (ejes del pecho; los hombros en
# (+-3.05, 25, -0.3))

# la antorcha en alto delante (el puno a la altura del pecho, la antorcha casi derecha, un poco hacia delante)
ANT_ALTA = _pb((4.1, 22.6, 6.6), (0.08, 0.97, 0.22), (0.0, 0.0, 1.0), (0.8, -0.55, -0.3), INC_QUIETO)
ANT_ANDAR = _pb((4.1, 22.6, 6.6), (0.08, 0.97, 0.22), (0.0, 0.0, 1.0), (0.8, -0.55, -0.3), INC_ANDAR)
# corriendo: delante, la llama algo adelantada
ANT_CORRER = _pb((3.6, 21.6, 8.0), (0.05, 0.88, 0.47), (0.0, 0.0, 1.0), (0.8, -0.5, -0.4), INC_CORRER)
# en guardia: echada hacia el enemigo
ANT_GUARDIA = _pb((3.0, 20.8, 8.6), (0.0, 0.8, 0.6), (0.0, -0.3, 1.0), (0.85, -0.45, -0.3), INC_GUARDIA)
# gritando: arriba y abierta
ANT_ARRIBA = _postura((6.6, 30.2, 2.4), (0.35, 0.92, 0.18), (0.4, -0.3, 1.0), (0.9, -0.3, -0.3))

# el arma baja (en la mano, la punta hacia delante y abajo)
ARMA_BAJA = _postura((-4.5, 16.2, 3.4), (-0.12, -0.3, 0.95), (0.0, -1.0, -0.28), (-0.6, -0.8, -0.4))
# en alto junto al hombro, lista para bajar (el filo hacia delante)
ARMA_ALTA = _postura((-5.6, 26.4, 1.6), (-0.28, 0.82, -0.5), (0.0, 0.45, 1.0), (-0.95, -0.25, -0.2))
# corriendo: en alto, algo mas delante
ARMA_CORRER = _postura((-5.4, 25.6, 3.2), (-0.2, 0.92, -0.32), (0.0, 0.3, 1.0), (-0.95, -0.3, -0.1))
# gritando: arriba y abierta
ARMA_ARRIBA = _postura((-6.8, 30.0, 2.0), (-0.45, 0.88, 0.1), (-0.2, -0.15, 1.0), (-0.9, -0.3, -0.3))


def _fija(postura, desp=(0.0, 0.0, 0.0)):
    return HM._fija(postura, desp)


def _arma(m, claves):
    HM._espada(m, claves)


def _antorcha(m, claves):
    HM._escudo(m, claves)


def _r(T):
    return lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)


# ------------------------------------------------------------------ con una mano y la antorcha

def quieto():
    """De pie, encorvado (5 s): la antorcha en alto delante, el arma baja; jadea (deprisa), pasa el peso de un pie a otro, la
    cabeza ladeada y adelantada da tirones y el arma tiembla."""
    T = 5.0
    m = Mov("quieto", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 25, (0.34 * r(k * T / 25), -0.85 - 0.1 * r(k * T / 25, 4, 0.6), 0.1)) for k in range(26)])
    m.giro_f("cadera", lambda t: (5.0, 3.0 * r(t), 2.2 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (6.0, -1.5 * r(t), -1.2 * r(t, 1, 0.5)))
    tir = [(1.3, (0.0, 0.0, 14.0), 0.07), (1.45, (0.0, 0.0, -6.0), 0.09), (3.55, (0.0, -16.0, 0.0), 0.08),
           (3.75, (0.0, 7.0, 0.0), 0.1), (4.4, (-8.0, 0.0, 0.0), 0.06)]
    m.giro_f("pecho", lambda t: (12.0 + 1.8 * r(t, 4) + 0.6 * r(t, 7, 1.1), -1.0 * r(t), -0.8 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (13.0 + 0.8 * r(t, 4, 0.8), 0.0, 0.0))
    m.giro_f("cabeza", lambda t: tuple(np.array((-21.0 + 1.5 * r(t, 4, 1.4), 7.0 * r(t, 1, 1.8) + 2.0 * r(t, 3, 0.3),
                                                 9.0 + 2.5 * r(t, 1, 0.2))) + tirones(t, tir)))
    # el arma tiembla (y un respingo a los 2,2 s) y la antorcha se mece (la llama sube y baja con lo que jadea)
    claves = []
    for k in range(21):
        t = k * T / 20
        tb = 0.12 * math.sin(2 * math.pi * 7 * t / T) + tirones(t, [(2.2, (0.0, 1.6, 0.8), 0.08)])[1]
        claves.append((t,) + _fija(ARMA_BAJA, (0.0, tb, 0.05 * math.sin(2 * math.pi * 5 * t / T))))
    _arma(m, claves)
    _antorcha(m, [(k * T / 10,) + _fija(ANT_ALTA, (0.15 * r(k * T / 10, 1, 0.3), 0.3 * r(k * T / 10, 4), 0.2 * r(k * T / 10, 2)))
                  for k in range(11)])
    return HM.pies_quietos(m, d=(-2.15, -0.7), i=(2.05, 0.75), polo_abre=14.0)


def _cabeza_loca(m, base_x, T, amp=1.0):
    """La cabeza ladeada que da tirones al andar o correr (encima de lo de la marcha)."""
    tir = [(0.3 * T, (0.0, 0.0, 9.0 * amp), 0.05 * T), (0.72 * T, (0.0, -8.0 * amp, 0.0), 0.05 * T)]
    m.giro_f("cabeza", lambda t: tuple(np.array((base_x - 1.0 * math.cos(4 * math.pi * t / T), 0.0, 7.0 * amp)) + tirones(t, tir)))


def andar():
    """La ronda (1,2 bloques por segundo): encorvado, las rodillas dobladas, cojea del pie derecho; la antorcha en alto (se mece
    con los pasos) y el arma baja que va y viene."""
    m = HM.marcha("andar", 1.2, 1.05, apoyo=0.63, paso=1.8, baja=1.35, bote=0.34, giro_cadera=8.0, inclina=15.0, arrastra=0.32,
                  cabeza=6.0)
    T = m.largo
    _cabeza_loca(m, -17.0, T)
    _arma(m, [(k * T / 4,) + _fija(ARMA_BAJA, (0.0, 0.15 * math.sin(math.pi * k / 2), 0.7 * math.cos(math.pi * k / 2)))
              for k in range(5)])
    _antorcha(m, [(k * T / 4,) + _fija(ANT_ANDAR, (0.0, 0.35 * abs(math.sin(math.pi * k / 2)), -0.3 * math.cos(math.pi * k / 2)))
                  for k in range(5)])
    return m


def correr():
    """A por alguien (4,8 bloques por segundo): echado hacia delante, como un loco, el arma en alto lista para bajar y la antorcha
    por delante."""
    m = HM.marcha("correr", 4.8, 0.56, apoyo=0.34, paso=3.8, baja=1.8, bote=0.65, giro_cadera=10.0, inclina=22.0)
    T = m.largo
    _cabeza_loca(m, -24.0, T, 0.6)
    _arma(m, [(k * T / 4,) + _fija(ARMA_CORRER, (0.0, 0.5 * math.sin(math.pi * k / 2), 0.6 * math.cos(math.pi * k / 2)))
              for k in range(5)])
    _antorcha(m, [(k * T / 4,) + _fija(ANT_CORRER, (0.0, 0.45 * math.sin(math.pi * k / 2 + 1.0), -0.6 * math.cos(math.pi * k / 2)))
                  for k in range(5)])
    return m


# la guardia: agachado, el pie izquierdo delante, el pecho echado hacia delante
G_CADERA = (0.0, -2.1, 0.3)
G_GIROS = {"cadera": (8.0, -12.0, 0.0), "cintura": (6.0, 4.0, 0.0), "pecho": (12.0, 6.0, 0.0), "cuello": (10.0, 0.0, 0.0)}
G_CABEZA = (-24.0, 3.0, 6.0)
G_PIE_D, G_PIE_I = (-2.45, TOBILLO, -2.0), (1.9, TOBILLO, 2.3)


def guardia():
    """Agachado para pelear (en bucle, 2 s): la antorcha echada hacia el enemigo (la mueve como para quemarle), el arma en alto
    junto al hombro, que tiembla; jadea y no se esta quieto."""
    T = 2.0
    m = Mov("guardia", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 12, (0.18 * r(k * T / 12), G_CADERA[1] - 0.15 * r(k * T / 12, 2), G_CADERA[2])) for k in range(13)])
    for h, g in G_GIROS.items():
        m.giro_f(h, lambda t, g=g, h=h: (g[0] + (1.5 * r(t, 3) if h == "pecho" else 0.0), g[1] + (2.0 * r(t) if h == "cadera" else 0.0),
                                         g[2]))
    tir = [(0.6, (0.0, 0.0, 12.0), 0.05), (1.55, (0.0, -9.0, 0.0), 0.06)]
    m.giro_f("cabeza", lambda t: tuple(np.array((G_CABEZA[0] + 1.2 * r(t, 3), G_CABEZA[1] + 2.0 * r(t), G_CABEZA[2]))
                                       + tirones(t, tir)))
    _arma(m, [(k * T / 8,) + _fija(ARMA_ALTA, (0.15 * r(k * T / 8, 3), 0.25 * r(k * T / 8, 4), 0.1 * r(k * T / 8, 2)))
              for k in range(9)])
    _antorcha(m, [(k * T / 8,) + _fija(ANT_GUARDIA, (0.6 * r(k * T / 8, 1, 0.4), 0.45 * r(k * T / 8, 2, 1.0), 0.5 * r(k * T / 8, 1)))
                  for k in range(9)])
    a = math.radians(16.0)
    m.ik("pierna_d", G_PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", G_PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


def alerta():
    """Al ver a alguien (1,2 s): se endereza de golpe, echa la cabeza atras y grita con los brazos abiertos (la antorcha y el arma
    arriba) y se agacha en la guardia."""
    L = 1.2
    m = Mov("alerta", L, bucle=False)
    m.mover("cadera", (0.0, (0.0, -0.85, 0.1)), (0.14, (0.0, -0.15, -0.3)), (0.62, (0.0, -0.4, -0.2)), (0.95, G_CADERA), (L, G_CADERA))
    m.giro("cadera", (0.0, (5.0, 0.0, 0.0)), (0.14, (-4.0, 0.0, 0.0)), (0.62, (-3.0, -4.0, 0.0)), (0.95, G_GIROS["cadera"]),
           (L, G_GIROS["cadera"]))
    m.giro("cintura", (0.0, (6.0, 0.0, 0.0)), (0.14, (-6.0, 0.0, 0.0)), (0.62, (-5.0, 2.0, 0.0)), (0.95, G_GIROS["cintura"]),
           (L, G_GIROS["cintura"]))
    m.giro("pecho", (0.0, (12.0, 0.0, 0.0)), (0.14, (-10.0, 0.0, 0.0)), (0.62, (-9.0, 3.0, 0.0)), (0.95, G_GIROS["pecho"]),
           (L, G_GIROS["pecho"]))
    m.giro("cuello", (0.0, (13.0, 0.0, 0.0)), (0.14, (-8.0, 0.0, 0.0)), (0.62, (-10.0, 0.0, 0.0)), (0.95, G_GIROS["cuello"]),
           (L, G_GIROS["cuello"]))
    # (la cabeza atras gritando: tiembla del grito)
    m.giro_f("cabeza", lambda t: tuple(np.array(A.Curva([(0.0, (-21.0, 0.0, 9.0)), (0.14, (-30.0, 0.0, 4.0)), (0.24, (-34.0, 0.0, 0.0)),
                                                         (0.62, (-32.0, 2.0, 0.0)), (0.95, G_CABEZA), (L, G_CABEZA)])(t))
                                       + np.array((0.0, 0.0, 2.5 * math.sin(2 * math.pi * 11 * t)))
                                       * (1.0 if 0.2 < t < 0.7 else 0.0)))
    _arma(m, [(0.0,) + ARMA_BAJA, (0.14,) + _fija(ARMA_BAJA, (0.0, 1.0, 0.5)), (0.3,) + ARMA_ARRIBA, (0.62,) + ARMA_ARRIBA,
              (0.95,) + ARMA_ALTA, (L,) + ARMA_ALTA])
    _antorcha(m, [(0.0,) + ANT_ALTA, (0.14,) + _fija(ANT_ALTA, (0.0, 1.2, -0.5)), (0.3,) + ANT_ARRIBA, (0.62,) + ANT_ARRIBA,
                  (0.95,) + ANT_GUARDIA, (L,) + ANT_GUARDIA])
    a = math.radians(14.0)
    m.ik("pierna_d", lambda t: np.array([-2.15 - 0.3 * A.suave((t - 0.62) / 0.3), TOBILLO + 0.8 * math.sin(math.pi *
                                         min(1, max(0, (t - 0.62) / 0.3))), -0.7 - 1.3 * A.suave((t - 0.62) / 0.3)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([2.05 - 0.15 * A.suave((t - 0.68) / 0.27), TOBILLO + 0.6 * math.sin(math.pi *
                                        min(1, max(0, (t - 0.68) / 0.27))), 0.75 + 1.55 * A.suave((t - 0.68) / 0.27)]),
         (math.sin(a), 0.0, math.cos(a)))
    return m


def _andar_guardia(nombre, dx, dz, pies, cadera, giros, cabeza, manos, vel=0.95, T=0.72, apoyo=0.55, paso=1.4):
    """Andar en guardia hacia (dx, dz) (pasitos cortos sin bajar la guardia): `pies` los dos tobillos de la guardia, `cadera` su
    sitio, `giros` los de cada hueso, `cabeza` la suya y `manos` una funcion (m, T) que pone las manos."""
    S = vel * T * HM.PX_BLOQUE
    A_ = S * apoyo / 2.0
    m = Mov(nombre, T, bucle=True, fase="distancia", zancada=vel * T)
    d = np.array([dx, 0.0, dz], float)
    d = d / np.linalg.norm(d)
    base = {"d": np.array(pies[0], float), "i": np.array(pies[1], float)}

    def pie(t, lado):
        psi = ((t / T) - (0.0 if lado == "d" else 0.5)) % 1.0
        if psi < apoyo:
            return base[lado] + d * A_ * (1.0 - 2.0 * psi / apoyo)
        u = (psi - apoyo) / (1.0 - apoyo)
        q = base[lado] + d * A_ * (-1.0 + 2.0 * A.suave(u))
        q[1] += paso * math.sin(math.pi * u) ** 1.2
        return q

    a = math.radians(16.0)
    m.ik("pierna_d", lambda t: pie(t, "d"), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: pie(t, "i"), (math.sin(a), 0.0, math.cos(a)))
    m.mover("cadera", *[(k * T / 12, (cadera[0], cadera[1] - 0.1 + 0.2 * math.cos(4 * math.pi * k / 12), cadera[2]))
                        for k in range(13)])
    for h, g in giros.items():
        if h == "cadera":
            m.giro_f(h, lambda t, g=g: (g[0], g[1], g[2] + 1.8 * dx * math.sin(2 * math.pi * t / T)))
        elif h == "pecho":
            m.giro_f(h, lambda t, g=g: (g[0] + 0.7 * math.cos(4 * math.pi * t / T), g[1], g[2] - 0.9 * dx * math.sin(2 * math.pi * t / T)))
        else:
            m.giro_f(h, lambda t, g=g: g)
    m.giro_f("cabeza", lambda t: cabeza)
    manos(m, T)
    return m


def _manos_guardia(m, T):
    _arma(m, [(k * T / 4,) + _fija(ARMA_ALTA, (0.0, 0.25 * math.cos(math.pi * k), 0.0)) for k in range(5)])
    _antorcha(m, [(k * T / 4,) + _fija(ANT_GUARDIA, (0.0, 0.3 * math.cos(math.pi * k + 0.6), 0.0)) for k in range(5)])


def andares():
    G = dict(pies=(G_PIE_D, G_PIE_I), cadera=G_CADERA, giros=G_GIROS, cabeza=G_CABEZA, manos=_manos_guardia)
    return [_andar_guardia("guardia_andar", 0.0, 1.0, **G), _andar_guardia("guardia_andar_i", 1.0, 0.0, **G),
            _andar_guardia("guardia_andar_d", -1.0, 0.0, **G), _andar_guardia("guardia_andar_a", 0.0, -1.0, vel=0.8, **G)]


# ------------------------------------------------------------------ con la horca, a dos manos

def _horca(m, claves, dist=DIST_HORCA):
    """Las dos manos en el palo de la horca por claves (t, agarre, hoja, filo, codo) de la derecha (ejes del pecho): la
    izquierda, `dist` mas adelante en el palo."""
    HM._espada(m, claves)
    m.dos_manos(dist=dist, hombros=HOMBROS_HORCA)


# cruzada delante, los dientes arriba a la izquierda (los antebrazos hacia delante)
_H_CRUZ = nrm((0.5, 0.8, 0.33))
H_CRUZADA = ((-3.1, 17.0, 5.6), _H_CRUZ, orto(_H_CRUZ, (0.0, -0.2, 1.0)), (-0.9, -0.5, -0.3))

# la guardia: de lado (el hombro izquierdo delante), la horca al frente, los dientes a la altura del pecho del otro
DG_GIROS = (-22.0, -12.0, -8.0)        # (lo que se vuelven la cadera, la cintura y el pecho)
DG_INC = (6.0, 5.0, 8.0)               # (lo que se inclinan)
DG_CADERA = (0.0, -1.9, 0.0)
DG_PIE_D, DG_PIE_I = (-2.2, TOBILLO, -2.6), (2.3, TOBILLO, 2.8)
DG_CABEZA = (-14.0, 20.0, 4.0)


def _dg(hacia, filo=(0.0, -1.0, 0.0)):
    """La hoja (hacia un sitio del cuerpo) y el filo pasados a los ejes del pecho con el cuerpo de la guardia."""
    return DM.al_pecho(hacia, DG_GIROS, DG_INC), DM.al_pecho(filo, DG_GIROS, DG_INC)


_HG, _FG = _dg((0.0, 0.1, 1.0))
H_GUARDIA = ((-2.8, 17.6, 4.4), nrm(_HG), orto(_HG, _FG), (-1.0, -0.5, -0.5))
_HC, _FC = _dg((0.0, -0.06, 1.0))
H_CORRER = ((-2.6, 18.2, 4.0), nrm(_HC), orto(_HC, _FC), (-1.0, -0.5, -0.5))
_H_ALTA = nrm((0.25, 0.95, 0.15))
H_ALTA = ((-3.2, 26.5, 4.2), _H_ALTA, orto(_H_ALTA, (0.0, 0.0, 1.0)), (-1.0, -0.3, -0.3))


def dos_quieto():
    """De pie, encorvado (5 s), la horca cruzada delante con los dientes arriba; jadea y la cabeza da tirones."""
    T = 5.0
    m = Mov("dos_quieto", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 25, (0.3 * r(k * T / 25), -0.85 - 0.1 * r(k * T / 25, 4, 0.6), 0.1)) for k in range(26)])
    m.giro_f("cadera", lambda t: (5.0, 3.0 * r(t), 2.0 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (6.0, -1.4 * r(t), -1.0 * r(t, 1, 0.5)))
    m.giro_f("pecho", lambda t: (11.0 + 1.8 * r(t, 4) + 0.6 * r(t, 7, 1.1), -1.0 * r(t), -0.7 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (12.0 + 0.8 * r(t, 4, 0.8), 0.0, 0.0))
    tir = [(1.2, (0.0, 0.0, -13.0), 0.07), (3.3, (0.0, 15.0, 0.0), 0.08), (4.5, (-7.0, 0.0, 0.0), 0.06)]
    m.giro_f("cabeza", lambda t: tuple(np.array((-20.0 + 1.5 * r(t, 4, 1.4), 6.0 * r(t, 1, 1.8), -8.0 + 2.0 * r(t, 1, 0.2)))
                                       + tirones(t, tir)))
    _horca(m, [(k * T / 10,) + _fija(H_CRUZADA, (0.1 * r(k * T / 10, 1), 0.25 * r(k * T / 10, 4), 0.1 * r(k * T / 10, 2)))
               for k in range(11)])
    return HM.pies_quietos(m, d=(-2.15, -0.7), i=(2.05, 0.75), polo_abre=14.0)


def dos_andar():
    """La ronda con la horca cruzada delante (se mece con los pasos)."""
    m = HM.marcha("dos_andar", 1.2, 1.05, apoyo=0.63, paso=1.8, baja=1.35, bote=0.34, giro_cadera=7.0, inclina=15.0, arrastra=0.32,
                  cabeza=6.0)
    T = m.largo
    _cabeza_loca(m, -17.0, T)
    _horca(m, [(k * T / 4,) + _fija(H_CRUZADA, (0.15 * math.cos(math.pi * k / 2), 0.3 * abs(math.sin(math.pi * k / 2)), 0.0))
               for k in range(5)])
    return m


def dos_correr():
    """A por alguien con la horca por delante (los dientes al frente), echado hacia delante."""
    m = HM.marcha("dos_correr", 4.6, 0.58, apoyo=0.35, paso=3.6, baja=1.8, bote=0.6, giro_cadera=6.0, inclina=20.0)
    T = m.largo
    _cabeza_loca(m, -22.0, T, 0.5)
    # (la marcha no se tuerce de lado: la horca en los ejes del pecho con el cuerpo derecho)
    base = _pb((-2.4, 19.4, 2.4), (0.42, 0.1, 1.0), (0.0, -1.0, 0.0), (-1.0, -0.5, -0.5), INC_CORRER)
    _horca(m, [(k * T / 4,) + _fija(base, (0.0, 0.35 * math.sin(math.pi * k / 2), 0.4 * math.cos(math.pi * k / 2)))
               for k in range(5)])
    return m


def dos_guardia():
    """De lado (en bucle, 2,2 s), agachado, la horca al frente con los dientes a la altura del pecho del otro; la mete y la saca un
    poco (amenaza) y la cabeza da tirones."""
    T = 2.2
    m = Mov("dos_guardia", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 12, (0.0, DG_CADERA[1] - 0.15 * r(k * T / 12, 2), DG_CADERA[2])) for k in range(13)])
    m.giro_f("cadera", lambda t: (DG_INC[0], DG_GIROS[0], 0.0))
    m.giro_f("cintura", lambda t: (DG_INC[1], DG_GIROS[1], 0.0))
    m.giro_f("pecho", lambda t: (DG_INC[2] + 1.4 * r(t, 3), DG_GIROS[2], 0.0))
    m.giro_f("cuello", lambda t: (8.0, 6.0, 0.0))
    tir = [(0.8, (0.0, 0.0, 11.0), 0.05)]
    m.giro_f("cabeza", lambda t: tuple(np.array(DG_CABEZA) + np.array((1.0 * r(t, 3), 2.0 * r(t), 0.0)) + tirones(t, tir)))
    g, h, f, c = H_GUARDIA
    _horca(m, [(k * T / 8, tuple(np.asarray(g) + np.asarray(h) * 0.9 * r(k * T / 8, 1) + np.array([0.0, 0.2 * r(k * T / 8, 2), 0.0])),
                h, f, c) for k in range(9)])
    a = math.radians(14.0)
    m.ik("pierna_d", DG_PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", DG_PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


def dos_alerta():
    """Grita con la horca en alto (1,2 s) y la baja hacia el enemigo, de lado, en la guardia."""
    L = 1.2
    m = Mov("dos_alerta", L, bucle=False)
    m.mover("cadera", (0.0, (0.0, -0.85, 0.1)), (0.14, (0.0, -0.15, -0.3)), (0.62, (0.0, -0.4, -0.2)), (0.95, DG_CADERA), (L, DG_CADERA))
    m.giro("cadera", (0.0, (5.0, 0.0, 0.0)), (0.14, (-4.0, 0.0, 0.0)), (0.62, (-3.0, -4.0, 0.0)), (0.95, (DG_INC[0], DG_GIROS[0], 0.0)),
           (L, (DG_INC[0], DG_GIROS[0], 0.0)))
    m.giro("cintura", (0.0, (6.0, 0.0, 0.0)), (0.14, (-6.0, 0.0, 0.0)), (0.62, (-5.0, 0.0, 0.0)),
           (0.95, (DG_INC[1], DG_GIROS[1], 0.0)), (L, (DG_INC[1], DG_GIROS[1], 0.0)))
    m.giro("pecho", (0.0, (11.0, 0.0, 0.0)), (0.14, (-10.0, 0.0, 0.0)), (0.62, (-9.0, 0.0, 0.0)),
           (0.95, (DG_INC[2], DG_GIROS[2], 0.0)), (L, (DG_INC[2], DG_GIROS[2], 0.0)))
    m.giro("cuello", (0.0, (12.0, 0.0, 0.0)), (0.14, (-8.0, 0.0, 0.0)), (0.62, (-10.0, 0.0, 0.0)), (0.95, (8.0, 6.0, 0.0)),
           (L, (8.0, 6.0, 0.0)))
    m.giro_f("cabeza", lambda t: tuple(np.array(A.Curva([(0.0, (-20.0, 0.0, -8.0)), (0.14, (-30.0, 0.0, -3.0)), (0.24, (-34.0, 0.0, 0.0)),
                                                         (0.62, (-32.0, 0.0, 0.0)), (0.95, DG_CABEZA), (L, DG_CABEZA)])(t))
                                       + np.array((0.0, 0.0, 2.5 * math.sin(2 * math.pi * 11 * t)))
                                       * (1.0 if 0.2 < t < 0.7 else 0.0)))
    _horca(m, [(0.0,) + H_CRUZADA, (0.14,) + _fija(H_CRUZADA, (0.0, 2.0, 0.0)), (0.32,) + H_ALTA, (0.62,) + H_ALTA,
               (0.95,) + H_GUARDIA, (L,) + H_GUARDIA])
    a = math.radians(14.0)
    m.ik("pierna_d", lambda t: np.array([-2.15 - 0.05 * A.suave((t - 0.62) / 0.3), TOBILLO + 0.8 * math.sin(math.pi *
                                         min(1, max(0, (t - 0.62) / 0.3))), -0.7 - 1.9 * A.suave((t - 0.62) / 0.3)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([2.05 + 0.25 * A.suave((t - 0.68) / 0.27), TOBILLO + 0.6 * math.sin(math.pi *
                                        min(1, max(0, (t - 0.68) / 0.27))), 0.75 + 2.05 * A.suave((t - 0.68) / 0.27)]),
         (math.sin(a), 0.0, math.cos(a)))
    return m


def _manos_dos(m, T):
    _horca(m, [(k * T / 4,) + _fija(H_GUARDIA, (0.0, 0.2 * math.cos(math.pi * k), 0.0)) for k in range(5)])


def dos_andares():
    G = dict(pies=(DG_PIE_D, DG_PIE_I), cadera=DG_CADERA,
             giros={"cadera": (DG_INC[0], DG_GIROS[0], 0.0), "cintura": (DG_INC[1], DG_GIROS[1], 0.0),
                    "pecho": (DG_INC[2], DG_GIROS[2], 0.0), "cuello": (8.0, 6.0, 0.0)},
             cabeza=DG_CABEZA, manos=_manos_dos)
    return [_andar_guardia("dos_guardia_andar", 0.0, 1.0, **G), _andar_guardia("dos_guardia_andar_i", 1.0, 0.0, **G),
            _andar_guardia("dos_guardia_andar_d", -1.0, 0.0, **G), _andar_guardia("dos_guardia_andar_a", 0.0, -1.0, vel=0.8, **G)]


# ------------------------------------------------------------------ todas

def propias():
    return [quieto(), andar(), correr(), alerta(), guardia()] + andares() \
        + [dos_quieto(), dos_andar(), dos_correr(), dos_guardia(), dos_alerta()] + dos_andares()


# lo del soldado y del caballero que vale tal cual (lo que le pasa; sus golpes, en aldeano_pelea.py)
DEL_SOLDADO = ("bloquear", "bloqueo", "tambaleo", "tambaleo_fuerte", "guardia_rota", "desviado", "paso_atras")
DEL_CABALLERO = ("dos_tambaleo", "dos_tambaleo_fuerte", "dos_desviado", "dos_paso_atras")


def prestadas():
    import caballero_pelea as CP
    import hueco_critico as HC
    import hueco_pelea as P
    return ([m for m in P.todas() if m.nombre in DEL_SOLDADO] + [m for m in CP.todas() if m.nombre in DEL_CABALLERO]
            + [HM.muerte()] + HC.todas())


def pelea():
    """Sus golpes (parte 13d2: `aldeano_pelea.py`)."""
    import aldeano_pelea as AP
    return AP.todas()


def todas():
    return propias() + pelea() + prestadas()


def combate():
    import aldeano_pelea as AP
    import caballero_pelea as CP
    import hueco_critico as HC
    import hueco_pelea as P
    out = {k: v for k, v in {**P.COMBATE, **HC.COMBATE, **CP.COMBATE}.items()
           if k in DEL_SOLDADO or k in DEL_CABALLERO or k in HC.COMBATE}
    out.update(AP.COMBATE)
    return out


def guardar():
    esq = H.esqueleto()
    nombres = [h.nombre for h in esq.huesos]
    clips = {}
    comb = combate()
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
        if m.nombre in comb:
            c["combate"] = {k: [round(x, 3) for x in v] for k, v in comb[m.nombre].items()}
        clips[m.nombre] = c
    d = {"formato": 1, "fps": FPS, "huesos": nombres, "clips": clips}
    ruta = os.path.join(H.ASSETS, "animaciones", NOMBRE + ".json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    print("animaciones del aldeano enloquecido: %d (%d KB) -> %s" % (len(clips), os.path.getsize(ruta) // 1024,
                                                                    os.path.relpath(ruta, H.RAIZ)))


# ------------------------------------------------------------------ ver sin el juego

def alcance(m, n=30):
    """Lo que le falta a cada mano para llegar a donde se pide (pixeles; lo peor de n momentos)."""
    esq = H.esqueleto()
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


def _cajas(nombre):
    """Las armas de cada mano como cajas (en los ejes de la mano desde su agarre: x, y, z de -a +, la hoja hacia +z)."""
    if nombre.startswith("dos_"):
        return {"d": [((-0.4, -0.4, -10.0), (0.4, 0.4, 17.0)), ((-2.2, -0.3, 17.0), (2.2, 0.3, 17.6)),
                      ((-2.2, -0.2, 17.6), (-1.8, 0.2, 25.7)), ((-0.2, -0.2, 17.6), (0.2, 0.2, 25.7)),
                      ((1.8, -0.2, 17.6), (2.2, 0.2, 25.7))]}
    return {"d": [((-0.4, -0.5, -4.0), (0.4, 0.5, 2.9)), ((-0.2, -4.4, 2.9), (0.2, 0.8, 11.8))],
            "i": [((-0.45, -0.45, -5.2), (0.45, 0.45, 6.6)), ((-1.0, -1.0, 6.6), (1.0, 1.0, 11.1)),
                  ((-1.6, -0.15, 7.4), (1.6, 0.15, 17.9))]}


def armas(esq, pose, nombre):
    mundo = esq.mundo(pose)
    out = []
    col = {"d": (0.72, 0.74), "i": (0.42, 0.3)}
    for lado, cs in _cajas(nombre).items():
        mm = mundo["mano_" + lado]
        g = np.array([(-1 if lado == "d" else 1) * H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
        o = (mm @ np.array([*g, 1.0]))[:3]
        R = mm[:3, :3]
        for a, b in cs:
            x0, y0, z0 = a
            x1, y1, z1 = b
            Pp = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1],
                           [x0, y1, z1]])
            Pp = ((R @ Pp.T).T + o) / 16.0
            for c in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]:
                nn = np.cross(Pp[c[1]] - Pp[c[0]], Pp[c[2]] - Pp[c[0]])
                nn = nn / max(np.linalg.norm(nn), 1e-9)
                for tri in ((c[0], c[1], c[2]), (c[0], c[2], c[3])):
                    out.append((Pp[list(tri)], np.array([nn] * 3), [col[lado]] * 3, 4))
    return out


_CACHE = {}


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), con=("sombrero",), paleta="pardo", nombre=None):
    import aldeano as AL
    import malla3d as M
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = H.esqueleto()
    clave = (con, paleta)
    if clave not in _CACHE:
        ps, tex = AL.hacer(AL.GRUPOS, paleta)
        _CACHE[clave] = ([p for p in ps if p.grupo is None or p.grupo in con], tex)
    ps, tex = _CACHE[clave]
    cams = {"lado": ((-3.6, 1.25, 0.3), (0, 0.95, 0.3)), "tres_cuartos": ((-2.5, 1.55, 2.8), (0, 0.95, 0.2)),
            "frente": ((0.3, 1.25, 3.6), (0, 0.95, 0)), "detras": ((1.0, 1.45, -3.4), (0, 0.95, 0)),
            "arriba": ((-0.6, 3.1, 1.3), (-0.1, 1.5, 0.0))}
    filas = []
    for k in camaras:
        cam, mira = cams[k]
        cuadros = []
        for j in range(n):
            t = m.largo * j / (n if m.bucle else max(1, n - 1))
            pose = m.pose(t, esq)
            defo = M.deformar(ps, esq, pose)
            tris = V.triangulos(defo, tex.shape[1], tex.shape[0], extra=V.suelo() + armas(esq, pose, m.nombre))
            cuadros.append(V.dibujar(tris, tex, cam, mira, ancho=200, alto=260, fov=40, ss=1))
        fila = Image.new("RGB", (200 * n, 260))
        for j, c in enumerate(cuadros):
            fila.paste(c, (200 * j, 0))
        filas.append(fila)
    out = Image.new("RGB", (200 * n, 260 * len(filas) + 16), (30, 30, 36))
    for j, f in enumerate(filas):
        out.paste(f, (0, 16 + 260 * j))
    ImageDraw.Draw(out).text((4, 2), "%s (%.2f s%s)" % (m.nombre, m.largo, ", bucle" if m.bucle else ""), fill=(255, 255, 255))
    out.save(os.path.join(carpeta, (nombre or m.nombre) + ".png"))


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
    elif "--alcance" in sys.argv:
        for m in propias():
            print(m.nombre, {k: (round(v[0], 2), round(v[1], 2)) for k, v in alcance(m).items()})
    else:
        guardar()
