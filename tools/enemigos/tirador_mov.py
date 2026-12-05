"""Las animaciones del ballestero y del arquero huecos (parte 13e1): como las del soldado (`hueco_mov.py`: el mismo esqueleto, las
mismas herramientas y lo de los huecos: encorvados, la cabeza que da tirones, el paso pesado), con la ballesta o el arco.

  el ballestero, sin prefijo (la ballesta en la mano derecha, el agarre en la llave; la izquierda debajo del tablero, mas
  adelante):
    quieto      de pie, encorvado, la ballesta baja delante (la culata junto a la cadera derecha, la verga abajo a la izquierda)
    andar       la ronda con la ballesta baja
    correr      a por su sitio, la ballesta cruzada delante del pecho
    alerta      al ver a alguien: un respingo y se la echa a la cara (acaba en la guardia)
    guardia     apuntando: la culata en la mejilla, la ballesta a nivel hacia delante, el ojo por el tablero (en bucle)
    guardia_andar[_i, _d, _a]  andar apuntando (para rodear, acercarse y apartarse)
  el arquero, con el prefijo "arco_" (el arco en la mano izquierda; la derecha, libre o en la cuerda):
    arco_quieto     de pie, el arco en la izquierda en diagonal (la pala de arriba hacia delante), la derecha colgando
    arco_andar      la ronda con el arco
    arco_correr     a por su sitio, el arco mas tumbado
    arco_alerta     al ver a alguien: sube el arco delante y lleva la derecha a la cuerda (acaba en la guardia)
    arco_guardia    listo: de lado, el arco delante a media altura, la derecha en la cuerda (en bucle)
    arco_guardia_andar[_i, _d, _a]
y lo del soldado que vale tal cual (el tambaleo, desviado, el paso atras, la muerte y los criticos que recibe). Los disparos del
arquero (encocar, tensar y soltar), en `arquero_tiro.py` (parte 13e2); los del ballestero (apuntar, disparar y armar, con la
ballesta suelta de las manos al armarla: `arma` en el JSON), en `ballestero_tiro.py` (parte 13e2b).

    python3 tools/enemigos/tirador_mov.py               # assets/darkcraft/animaciones/tirador_hueco.json
    python3 tools/enemigos/tirador_mov.py --vistas DIR  # tiras de fotogramas sin el juego, con la ballesta y el arco de verdad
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
NOMBRE = "tirador_hueco"

# la ballesta: la culata 4,65 por detras del agarre; la mano izquierda debajo del tablero, 2,7 por delante
CULATA = 4.65
DIST_BALLESTA = -2.7
HOMBROS = (0.25, 0.0, 0.45)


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
    out = np.zeros(3)
    for t0, v, w in lista:
        out += np.asarray(v, float) * math.exp(-((t - t0) / w) ** 2)
    return out


def _r(T):
    return lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)


def _fija(postura, desp=(0.0, 0.0, 0.0)):
    return HM._fija(postura, desp)


def _ballesta(m, claves, dist=DIST_BALLESTA):
    """La ballesta por claves (t, agarre, hoja, filo, codo) de la mano derecha (ejes del pecho): la izquierda, `dist` mas adelante
    en el tablero (por debajo)."""
    HM._espada(m, claves)
    m.dos_manos(dist=dist, hombros=HOMBROS)


def _arco(m, claves):
    """El arco en la mano izquierda por claves (t, agarre, la pala de arriba —su +z—, la cuerda —su -y—, codo)."""
    HM._escudo(m, claves)


def _mano_d(m, claves):
    """La mano derecha sola (el arquero: libre o en la cuerda), por claves (t, agarre, hacia donde el puno —su +z—, su -y, codo)."""
    HM._espada(m, claves)


def giro_pecho(m, t, esq):
    """La matriz del pecho en el mundo en la pose de m en t (sin las manos)."""
    pose = m.pose(t, esq)
    return esq.mundo(pose)


def en_pecho(m, t, esq, hueso, p):
    """Un punto de un hueso (en reposo) en los ejes del pecho, en la pose de m en t."""
    mundo = giro_pecho(m, t, esq)
    q = mundo[hueso] @ np.array([*p, 1.0])
    return (np.linalg.inv(mundo["pecho"]) @ q)[:3]


def al_pecho_m(m, t, esq, v):
    """Una direccion del cuerpo en los ejes del pecho, en la pose de m en t."""
    mundo = giro_pecho(m, t, esq)
    return tuple(mundo["pecho"][:3, :3].T @ np.asarray(v, float))


# ------------------------------------------------------------------ el ballestero

# donde se apoya la culata: la mejilla derecha (un poco por delante y por debajo del ojo derecho), en los ejes de la cabeza
MEJILLA = (-0.95, 28.05, 2.05)


def _apuntando(m, t, esq, desp=(0.0, 0.0, 0.0), hacia=(0.0, 0.0, 1.0)):
    """La postura de la ballesta apuntando en t: la culata en la mejilla (con la cabeza como este en t), el virote hacia
    `hacia` (en los ejes del cuerpo), el filo (la llave) hacia abajo."""
    h = nrm(al_pecho_m(m, t, esq, hacia))
    f = orto(h, al_pecho_m(m, t, esq, (0.0, -1.0, 0.0)))
    mej = en_pecho(m, t, esq, "cabeza", MEJILLA)
    # el eje del tablero pasa 0,55 por debajo de lo que se apoya (el tablero y el virote): la culata en la mejilla
    arriba = -np.asarray(f)
    G = mej - arriba * 0.55 + np.asarray(h) * CULATA + np.asarray(desp)
    return (tuple(G), h, f, (-0.55, -0.8, -0.2))


# la ballesta baja (las dos manos delante de la cadera, la verga abajo a la izquierda): en los ejes del pecho
_HB = nrm((0.45, -0.42, 0.79))
BAJA = ((-1.8, 18.4, 4.7), _HB, orto(_HB, (0.25, -0.9, -0.3)), (-0.7, -0.6, -0.4))
# cruzada delante del pecho (corriendo): la verga arriba a la izquierda
_HC = nrm((0.62, 0.55, 0.56))
CRUZADA = ((-2.4, 19.4, 5.0), _HC, orto(_HC, (0.3, -0.8, 0.3)), (-0.9, -0.6, -0.3))


def quieto():
    """De pie, encorvado (6 s): la ballesta baja delante, cogida con las dos manos; respira mal, pasa el peso de un pie a otro y
    la cabeza da algun tiron."""
    T = 6.0
    m = Mov("quieto", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 24, (0.3 * r(k * T / 24), -0.55 - 0.1 * r(k * T / 24, 2, 0.6), 0.0)) for k in range(25)])
    m.giro_f("cadera", lambda t: (3.5, 2.5 * r(t), 1.8 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (5.0, -1.2 * r(t), -1.0 * r(t, 1, 0.5)))
    m.giro_f("pecho", lambda t: (8.0 + 1.2 * r(t, 3) + 0.5 * r(t, 5, 1.1), -0.8 * r(t), -0.6 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (7.0 + 0.6 * r(t, 3, 0.8), 0.0, 0.0))
    tir = [(2.1, (0.0, 0.0, 9.0), 0.08), (2.3, (0.0, 0.0, -4.0), 0.12), (4.6, (0.0, -12.0, 0.0), 0.09)]
    m.giro_f("cabeza", lambda t: tuple(np.array((-12.0 + 1.2 * r(t, 3, 1.4), 9.0 * r(t, 1, 1.8) + 3.0 * r(t, 2, 0.3),
                                                 3.5 * r(t, 1, 0.2))) + tirones(t, tir)))
    _ballesta(m, [(k * T / 6,) + _fija(BAJA, (0.0, 0.18 * r(k * T / 6, 3), 0.1 * r(k * T / 6, 1))) for k in range(7)])
    return HM.pies_quietos(m)


def andar():
    """La ronda (1,15 bloques por segundo): encorvado, el pie derecho que arrastra; la ballesta baja, que se mece con los pasos."""
    m = HM.marcha("andar", 1.15, 1.15, apoyo=0.64, paso=1.6, baja=1.25, bote=0.22, giro_cadera=6.0, inclina=12.0, arrastra=0.35,
                  cabeza=4.0)
    T = m.largo
    _ballesta(m, [(k * T / 4,) + _fija(BAJA, (0.0, 0.25 * abs(math.sin(math.pi * k / 2)), 0.4 * math.cos(math.pi * k / 2)))
                  for k in range(5)])
    return m


def correr():
    """A su sitio (4,4 bloques por segundo): echado hacia delante, la ballesta cruzada delante del pecho."""
    m = HM.marcha("correr", 4.4, 0.62, apoyo=0.36, paso=3.4, baja=1.6, bote=0.55, giro_cadera=8.0, inclina=17.0)
    T = m.largo
    _ballesta(m, [(k * T / 4,) + _fija(CRUZADA, (0.0, 0.35 * math.sin(math.pi * k / 2), 0.5 * math.cos(math.pi * k / 2)))
                  for k in range(5)])
    return m


# la guardia: de lado (el pie izquierdo delante), las rodillas algo dobladas, la cadera vuelta y el pecho de frente; la cabeza
# vuelta hacia el blanco y caida hacia la culata
G_CADERA = (0.0, -1.3, -0.2)
G_GIROS = {"cadera": (4.0, -30.0, 0.0), "cintura": (2.0, 9.0, 0.0), "pecho": (3.0, 7.0, 0.0), "cuello": (4.0, 6.0, 0.0)}
G_CABEZA = (-2.0, 7.0, 8.0)
G_PIE_D, G_PIE_I = (-2.6, TOBILLO, -2.3), (1.7, TOBILLO, 2.2)


def guardia():
    """Apuntando (en bucle, 2,4 s): la culata en la mejilla, la ballesta a nivel hacia delante, el ojo por el tablero; respira
    despacio (la punta sube y baja un poco)."""
    T = 2.4
    m = Mov("guardia", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 12, (0.0, G_CADERA[1] - 0.1 * r(k * T / 12, 2), G_CADERA[2])) for k in range(13)])
    for h, g in G_GIROS.items():
        m.giro_f(h, lambda t, g=g, h=h: (g[0] + (0.8 * r(t, 2) if h == "pecho" else 0.0), g[1], g[2]))
    m.giro_f("cabeza", lambda t: (G_CABEZA[0] + 0.5 * r(t, 2), G_CABEZA[1], G_CABEZA[2]))
    esq = H.esqueleto()
    _ballesta(m, [(k * T / 6,) + _apuntando(m, k * T / 6, esq, hacia=(0.0, 0.03 * r(k * T / 6, 2), 1.0)) for k in range(7)])
    a = math.radians(14.0)
    m.ik("pierna_d", G_PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", G_PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


def alerta():
    """Al ver a alguien (0,9 s): un respingo, la cabeza arriba hacia el, y se echa la ballesta a la cara (acaba en la guardia)."""
    L = 0.9
    m = Mov("alerta", L, bucle=False)
    m.mover("cadera", (0.0, (0.0, -0.55, 0.0)), (0.12, (0.0, -0.2, -0.3)), (0.5, G_CADERA), (L, G_CADERA))
    m.giro("cadera", (0.0, (3.5, 0.0, 0.0)), (0.12, (-3.0, 0.0, 0.0)), (0.5, G_GIROS["cadera"]), (L, G_GIROS["cadera"]))
    m.giro("cintura", (0.0, (5.0, 0.0, 0.0)), (0.12, (-2.0, 0.0, 0.0)), (0.5, G_GIROS["cintura"]), (L, G_GIROS["cintura"]))
    m.giro("pecho", (0.0, (8.0, 0.0, 0.0)), (0.12, (-6.0, 0.0, 0.0)), (0.5, G_GIROS["pecho"]), (L, G_GIROS["pecho"]))
    m.giro("cuello", (0.0, (7.0, 0.0, 0.0)), (0.1, (-4.0, 0.0, 0.0)), (0.5, G_GIROS["cuello"]), (L, G_GIROS["cuello"]))
    m.giro("cabeza", (0.0, (-12.0, 0.0, 0.0)), (0.08, (-22.0, 0.0, 6.0)), (0.3, (-8.0, 5.0, 2.0)), (0.55, G_CABEZA), (L, G_CABEZA))
    esq = H.esqueleto()
    _ballesta(m, [(0.0,) + BAJA, (0.14,) + _fija(BAJA, (0.0, 0.9, 0.3)), (0.32,) + _fija(CRUZADA, (0.0, 2.6, 0.6)),
                  (0.55,) + _apuntando(m, 0.55, esq), (L,) + _apuntando(m, L, esq)])
    a = math.radians(14.0)
    m.ik("pierna_d", lambda t: np.array([-1.95 - 0.65 * A.suave((t - 0.2) / 0.35), TOBILLO + 0.9 * math.sin(math.pi *
                                         min(1, max(0, (t - 0.2) / 0.35))), -0.5 - 1.8 * A.suave((t - 0.2) / 0.35)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([1.9 - 0.2 * A.suave((t - 0.3) / 0.3), TOBILLO + 0.7 * math.sin(math.pi *
                                        min(1, max(0, (t - 0.3) / 0.3))), 0.4 + 1.8 * A.suave((t - 0.3) / 0.3)]),
         (math.sin(a), 0.0, math.cos(a)))
    return m


def _manos_apuntando(m, T):
    esq = H.esqueleto()
    _ballesta(m, [(k * T / 4,) + _apuntando(m, k * T / 4, esq) for k in range(5)])


def andares():
    import aldeano_mov as AM
    G = dict(pies=(G_PIE_D, G_PIE_I), cadera=G_CADERA, giros=G_GIROS, cabeza=G_CABEZA, manos=_manos_apuntando)
    return [AM._andar_guardia("guardia_andar", 0.0, 1.0, **G), AM._andar_guardia("guardia_andar_i", 1.0, 0.0, **G),
            AM._andar_guardia("guardia_andar_d", -1.0, 0.0, **G), AM._andar_guardia("guardia_andar_a", 0.0, -1.0, vel=0.8, **G)]


def todas_ballestero():
    import ballestero_tiro as BT
    return [quieto(), andar(), correr(), alerta(), guardia()] + andares() + BT.todas()


# ------------------------------------------------------------------ el arquero (el arco en la mano izquierda)

# el arco bajo, en diagonal (la pala de arriba hacia delante y arriba, la cuerda hacia abajo), en los ejes del pecho
_AB = nrm((0.12, 0.62, 0.78))
ARCO_BAJO = ((4.05, 14.7, 2.1), _AB, orto(_AB, (0.0, -1.0, 0.0)), (0.2, -0.35, -1.0))
# corriendo: mas tumbado y algo mas alto
_AC = nrm((0.1, 0.38, 0.92))
ARCO_CORRER = ((4.0, 16.6, 3.0), _AC, orto(_AC, (0.0, -1.0, 0.0)), (0.25, -0.4, -1.0))
# la derecha colgando, relajada (el puno hacia delante y algo abajo)
_MD = nrm((-0.04, -0.25, 0.97))
MANO_COLGANDO = ((-4.05, 14.0, 0.55), _MD, orto(_MD, (0.0, -1.0, 0.0)), (-0.15, -0.25, -1.0))

# la guardia del arquero: de lado (el hombro izquierdo hacia el blanco), las rodillas algo dobladas, la cabeza vuelta hacia
# el blanco; el arco delante a media altura (el brazo izquierdo medio estirado hacia el blanco, algo abajo) y la derecha en la
# cuerda, sin tensar
AG_CADERA = (0.0, -1.1, 0.0)
AG_GIROS = {"cadera": (3.0, -46.0, 0.0), "cintura": (2.0, 4.0, 0.0), "pecho": (2.0, 2.0, 0.0), "cuello": (2.0, 16.0, 0.0)}
AG_CABEZA = (-6.0, 22.0, 0.0)
AG_PIE_D, AG_PIE_I = (-2.0, TOBILLO, -2.7), (2.4, TOBILLO, 2.0)
# la cuerda en los ejes del arco (desde el agarre): en el sitio de la flecha (justo encima de la repisa)
CUERDA_EN = (0.0, -2.45, 1.6)


def _arco_listo(m, t, esq, desp=(0.0, 0.0, 0.0), abajo=0.32, alto=21.4):
    """El arco delante, listo, en t (y la derecha en la cuerda): el brazo izquierdo hacia el blanco (algo abajo); el arco casi
    derecho (la pala de arriba un poco hacia fuera), la cuerda hacia el arquero."""
    mundo = giro_pecho(m, t, esq)
    W = mundo["pecho"]
    inv = np.linalg.inv(W)
    hombro = np.array([H.HOMBRO[0], H.HOMBRO[1], H.HOMBRO[2]])
    # hacia el blanco (en los ejes del cuerpo: +z), algo abajo, desde el hombro izquierdo (en los ejes del pecho)
    hacia = np.asarray(al_pecho_m(m, t, esq, nrm((0.0, -abajo, 1.0))))
    G = hombro + hacia * 8.2 + np.asarray(desp)
    G[1] = G[1] + (alto - 22.0) * 0.0
    h = nrm(al_pecho_m(m, t, esq, (0.18, 0.98, 0.05)))
    f = orto(h, al_pecho_m(m, t, esq, (0.0, 0.0, -1.0)))
    arco = (tuple(G), h, f, (0.3, -0.85, -0.4))
    # la derecha: en la cuerda (el puno un poco por detras de la cuerda), el puno hacia arriba (como el arco)
    cuerda = G + np.asarray(f) * (-CUERDA_EN[1]) + np.asarray(h) * CUERDA_EN[2]
    Gd = cuerda + np.asarray(f) * 0.35
    fd = orto(h, al_pecho_m(m, t, esq, (0.0, 0.0, 1.0)))
    mano = (tuple(Gd), h, fd, nrm(al_pecho_m(m, t, esq, (-0.6, -0.2, -0.75))))
    return arco, mano


def arco_quieto():
    """De pie, encorvado (6 s): el arco en la izquierda en diagonal, la derecha colgando; respira mal y la cabeza da tirones."""
    T = 6.0
    m = Mov("arco_quieto", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 24, (0.3 * r(k * T / 24), -0.55 - 0.1 * r(k * T / 24, 2, 0.6), 0.0)) for k in range(25)])
    m.giro_f("cadera", lambda t: (3.5, 2.5 * r(t), 1.8 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (5.0, -1.2 * r(t), -1.0 * r(t, 1, 0.5)))
    m.giro_f("pecho", lambda t: (8.0 + 1.2 * r(t, 3) + 0.5 * r(t, 5, 1.1), -0.8 * r(t), -0.6 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (7.0 + 0.6 * r(t, 3, 0.8), 0.0, 0.0))
    tir = [(1.7, (0.0, -10.0, 0.0), 0.09), (4.1, (0.0, 0.0, 9.0), 0.08), (4.3, (0.0, 0.0, -4.0), 0.12)]
    m.giro_f("cabeza", lambda t: tuple(np.array((-12.0 + 1.2 * r(t, 3, 1.4), 9.0 * r(t, 1, 1.8) + 3.0 * r(t, 2, 0.3),
                                                 3.5 * r(t, 1, 0.2))) + tirones(t, tir)))
    _arco(m, [(k * T / 6,) + _fija(ARCO_BAJO, (0.0, 0.15 * r(k * T / 6, 3), 0.1 * r(k * T / 6, 1))) for k in range(7)])
    _mano_d(m, [(k * T / 6,) + _fija(MANO_COLGANDO, (0.0, 0.12 * r(k * T / 6, 3, 0.5), 0.15 * r(k * T / 6, 1, 0.3)))
                for k in range(7)])
    return HM.pies_quietos(m)


def arco_andar():
    """La ronda con el arco en la izquierda (se mece con los pasos) y la derecha que va y viene."""
    m = HM.marcha("arco_andar", 1.15, 1.15, apoyo=0.64, paso=1.6, baja=1.25, bote=0.22, giro_cadera=6.0, inclina=12.0,
                  arrastra=0.35, cabeza=4.0)
    T = m.largo
    _arco(m, [(k * T / 4,) + _fija(ARCO_BAJO, (0.0, 0.2 * abs(math.sin(math.pi * k / 2)), -0.6 * math.cos(math.pi * k / 2)))
              for k in range(5)])
    _mano_d(m, [(k * T / 4,) + _fija(MANO_COLGANDO, (0.0, 0.25 * abs(math.sin(math.pi * k / 2)), 1.1 * math.cos(math.pi * k / 2)))
                for k in range(5)])
    return m


def arco_correr():
    """A su sitio (4,4 bloques por segundo): el arco mas tumbado delante, la derecha que corre."""
    m = HM.marcha("arco_correr", 4.4, 0.62, apoyo=0.36, paso=3.4, baja=1.6, bote=0.55, giro_cadera=8.0, inclina=17.0)
    T = m.largo
    _arco(m, [(k * T / 4,) + _fija(ARCO_CORRER, (0.0, 0.3 * math.sin(math.pi * k / 2), -0.9 * math.cos(math.pi * k / 2)))
              for k in range(5)])
    _MC = nrm((-0.1, 0.3, 0.95))
    corre = ((-4.0, 17.2, 1.8), _MC, orto(_MC, (0.0, -1.0, 0.0)), (-0.25, -0.4, -1.0))
    _mano_d(m, [(k * T / 4,) + _fija(corre, (0.0, 0.6 * math.sin(math.pi * k / 2), 2.6 * math.cos(math.pi * k / 2)))
                for k in range(5)])
    return m


def _poner_listo(m, ts, esq, desp=lambda t: (0.0, 0.0, 0.0)):
    arcos, manos = [], []
    for t in ts:
        a, d = _arco_listo(m, t, esq, desp(t))
        arcos.append((t,) + a)
        manos.append((t,) + d)
    _arco(m, arcos)
    _mano_d(m, manos)


def arco_guardia():
    """Listo (en bucle, 2,4 s): de lado, el arco delante a media altura y la derecha en la cuerda; respira despacio."""
    T = 2.4
    m = Mov("arco_guardia", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 12, (0.0, AG_CADERA[1] - 0.1 * r(k * T / 12, 2), AG_CADERA[2])) for k in range(13)])
    for h, g in AG_GIROS.items():
        m.giro_f(h, lambda t, g=g, h=h: (g[0] + (0.8 * r(t, 2) if h == "pecho" else 0.0), g[1], g[2]))
    m.giro_f("cabeza", lambda t: (AG_CABEZA[0] + 0.6 * r(t, 2), AG_CABEZA[1], AG_CABEZA[2]))
    esq = H.esqueleto()
    _poner_listo(m, [k * T / 6 for k in range(7)], esq, lambda t: (0.0, 0.12 * r(t, 2), 0.0))
    a = math.radians(14.0)
    m.ik("pierna_d", AG_PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", AG_PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


def arco_alerta():
    """Al ver a alguien (0,95 s): un respingo, se pone de lado, sube el arco delante y lleva la derecha a la cuerda (acaba en la
    guardia)."""
    L = 0.95
    m = Mov("arco_alerta", L, bucle=False)
    m.mover("cadera", (0.0, (0.0, -0.55, 0.0)), (0.12, (0.0, -0.2, -0.3)), (0.55, AG_CADERA), (L, AG_CADERA))
    m.giro("cadera", (0.0, (3.5, 0.0, 0.0)), (0.12, (-3.0, 0.0, 0.0)), (0.55, AG_GIROS["cadera"]), (L, AG_GIROS["cadera"]))
    m.giro("cintura", (0.0, (5.0, 0.0, 0.0)), (0.12, (-2.0, 0.0, 0.0)), (0.55, AG_GIROS["cintura"]), (L, AG_GIROS["cintura"]))
    m.giro("pecho", (0.0, (8.0, 0.0, 0.0)), (0.12, (-6.0, 0.0, 0.0)), (0.55, AG_GIROS["pecho"]), (L, AG_GIROS["pecho"]))
    m.giro("cuello", (0.0, (7.0, 0.0, 0.0)), (0.1, (-4.0, 0.0, 0.0)), (0.55, AG_GIROS["cuello"]), (L, AG_GIROS["cuello"]))
    m.giro("cabeza", (0.0, (-12.0, 0.0, 0.0)), (0.08, (-22.0, 0.0, 6.0)), (0.3, (-10.0, 12.0, 2.0)), (0.55, AG_CABEZA),
           (L, AG_CABEZA))
    esq = H.esqueleto()
    a6, d6 = _arco_listo(m, 0.6, esq)
    aL, dL = _arco_listo(m, L, esq)
    _arco(m, [(0.0,) + ARCO_BAJO, (0.14,) + _fija(ARCO_BAJO, (0.0, 1.2, 0.8)), (0.6,) + a6, (L,) + aL])
    _mano_d(m, [(0.0,) + MANO_COLGANDO, (0.14,) + _fija(MANO_COLGANDO, (0.0, 0.6, 0.4)), (0.36,) + _fija(MANO_COLGANDO, (0.6, 4.0, 3.0)),
                (0.6,) + d6, (L,) + dL])
    a = math.radians(14.0)
    m.ik("pierna_d", lambda t: np.array([-1.95 - 0.05 * A.suave((t - 0.2) / 0.35), TOBILLO + 0.9 * math.sin(math.pi *
                                         min(1, max(0, (t - 0.2) / 0.35))), -0.5 - 2.2 * A.suave((t - 0.2) / 0.35)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([1.9 + 0.5 * A.suave((t - 0.3) / 0.3), TOBILLO + 0.7 * math.sin(math.pi *
                                        min(1, max(0, (t - 0.3) / 0.3))), 0.4 + 1.6 * A.suave((t - 0.3) / 0.3)]),
         (math.sin(a), 0.0, math.cos(a)))
    return m


def _manos_listo(m, T):
    esq = H.esqueleto()
    _poner_listo(m, [k * T / 4 for k in range(5)], esq)


def arco_andares():
    import aldeano_mov as AM
    G = dict(pies=(AG_PIE_D, AG_PIE_I), cadera=AG_CADERA, giros=AG_GIROS, cabeza=AG_CABEZA, manos=_manos_listo)
    return [AM._andar_guardia("arco_guardia_andar", 0.0, 1.0, **G), AM._andar_guardia("arco_guardia_andar_i", 1.0, 0.0, **G),
            AM._andar_guardia("arco_guardia_andar_d", -1.0, 0.0, **G),
            AM._andar_guardia("arco_guardia_andar_a", 0.0, -1.0, vel=0.8, **G)]


def todas_arquero():
    import arquero_tiro as AT
    return [arco_quieto(), arco_andar(), arco_correr(), arco_alerta(), arco_guardia()] + arco_andares() + AT.todas()


# ------------------------------------------------------------------ ver sin el juego (con la ballesta y el arco de verdad)

MODELOS = os.path.join(H.ASSETS, "models", "item")
_ARMAS = {}


def _modelo(nombre):
    """Las caras de un arma (de su modelo del cargador `poligonos`) y sus texturas."""
    if nombre not in _ARMAS:
        from PIL import Image
        m = json.load(open(os.path.join(MODELOS, nombre + ".json")))
        texs = sorted(set(c["t"] for c in m["caras"]))
        imgs = {}
        for k in texs:
            ruta = m["textures"][k].split(":")[1]
            im = Image.open(os.path.join(H.ASSETS, "textures", ruta + ".png")).convert("RGBA")
            imgs[k] = np.array(im.crop((0, 0, 128, 128)))
        _ARMAS[nombre] = (m["caras"], imgs)
    return _ARMAS[nombre]


def escena(esq, pose, ps, tex, armas):
    """Los triangulos del cuerpo y de las armas (`armas`: {"d": modelo, "i": modelo}) y el atlas (la textura del cuerpo y, a su
    derecha, las de las armas)."""
    import malla3d as M
    import vista_malla as V
    usadas = []
    for lado, nom in armas.items():
        for k, im in _modelo(nom)[1].items():
            if (nom, k) not in [u[0] for u in usadas]:
                usadas.append(((nom, k), im))
    th, tw = tex.shape[:2]
    W = tw + 128 * len(usadas)
    atlas = np.zeros((th, W, 4), np.uint8)
    atlas[:, :tw] = tex
    sitio = {}
    for i, (clave, im) in enumerate(usadas):
        atlas[:128, tw + 128 * i:tw + 128 * (i + 1)] = im
        sitio[clave] = tw + 128 * i
    defo = M.deformar(ps, esq, pose)
    tris = V.triangulos(defo, W, th, extra=V.suelo())
    mundo = esq.mundo(pose)
    for lado, nom in armas.items():
        mm = mundo["mano_" + lado]
        g = np.array([(-1 if lado == "d" else 1) * H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
        o = (mm @ np.array([*g, 1.0]))[:3]
        R = mm[:3, :3]
        caras, _ = _modelo(nom)
        for c in caras:
            P = ((R @ (np.array(c["p"], float) - 8.0).T).T + o) / 16.0
            n = R @ np.array(c["n"], float)
            x0 = sitio[(nom, c["t"])]
            uv = [((x0 + u * 8) / W, (v * 8) / th) for u, v in c["uv"]]
            idx = [(0, 1, 2)] if len(P) == 3 else [(0, 1, 2), (0, 2, 3)]
            for a, b, cc in idx:
                tris.append((P[[a, b, cc]], np.array([n, n, n]), [uv[a], uv[b], uv[cc]], 0))
    return tris, atlas


_CACHE = {}
CAMS = {"lado": ((-3.6, 1.25, 0.3), (0, 0.95, 0.3)), "tres_cuartos": ((-2.5, 1.55, 2.8), (0, 0.95, 0.2)),
        "frente": ((0.3, 1.25, 3.6), (0, 0.95, 0)), "detras": ((1.0, 1.45, -3.4), (0, 0.95, 0)),
        "arriba": ((-0.6, 3.1, 1.3), (-0.1, 1.5, 0.0)), "cara": ((-1.6, 1.85, 1.3), (0.0, 1.65, 0.4)),
        "izquierda": ((3.6, 1.25, 0.6), (0, 0.95, 0.3))}


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), nombre=None):
    import tirador as TI
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = H.esqueleto()
    arco = m.nombre.startswith("arco_")
    clave = "arquero" if arco else "ballestero"
    if clave not in _CACHE:
        con = TI.ARQUERO if arco else TI.BALLESTERO
        ps, tex = TI.hacer(TI.GRUPOS, paleta=clave)
        _CACHE[clave] = ([p for p in ps if p.grupo is None or p.grupo in con], tex)
    ps, tex = _CACHE[clave]
    armas = {"i": "arco_largo"} if arco else {"d": "ballesta_armada"}
    filas = []
    for k in camaras:
        cam, mira = CAMS[k]
        cuadros = []
        for j in range(n):
            t = m.largo * j / (n if m.bucle else max(1, n - 1))
            pose = m.pose(t, esq)
            tris, atlas = escena(esq, pose, ps, tex, armas)
            cuadros.append(V.dibujar(tris, atlas, cam, mira, ancho=200, alto=260, fov=40, ss=1))
        fila = Image.new("RGB", (200 * n, 260))
        for j, c in enumerate(cuadros):
            fila.paste(c, (200 * j, 0))
        filas.append(fila)
    out = Image.new("RGB", (200 * n, 260 * len(filas) + 16), (30, 30, 36))
    for j, f in enumerate(filas):
        out.paste(f, (0, 16 + 260 * j))
    ImageDraw.Draw(out).text((4, 2), "%s (%.2f s%s)" % (m.nombre, m.largo, ", bucle" if m.bucle else ""), fill=(255, 255, 255))
    out.save(os.path.join(carpeta, (nombre or m.nombre) + ".png"))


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


def propias():
    return todas_ballestero() + todas_arquero()


# lo del soldado que vale tal cual (lo que le pasa; "bloquear", porque el animador la busca siempre; sus disparos, en la 13e2)
DEL_SOLDADO = ("bloquear", "tambaleo", "tambaleo_fuerte", "desviado", "paso_atras")


def prestadas():
    import hueco_critico as HC
    import hueco_pelea as P
    return [m for m in P.todas() if m.nombre in DEL_SOLDADO] + [HM.muerte()] + HC.todas()


def todas():
    return propias() + prestadas()


def combate():
    import arquero_tiro as AT
    import hueco_critico as HC
    import hueco_pelea as P
    out = {k: v for k, v in {**P.COMBATE, **HC.COMBATE}.items() if k in DEL_SOLDADO or k in HC.COMBATE}
    # (parte 13e2) lo del arco: cuando tiene la cuerda la mano, cuando coge y encoca la flecha y cuando suelta
    out.update(AT.TIRO)
    out.update(AT.tiro_de_guardias())
    # (parte 13e2b) lo de la ballesta: cuando las manos tiran de la cuerda, cuando queda en la nuez, cuando coge y pone el virote
    # y cuando dispara
    import ballestero_tiro as BT
    out.update(BT.TIRO)
    return out


def guardar():
    esq = H.esqueleto()
    nombres = [h.nombre for h in esq.huesos]
    clips = {}
    comb = combate()
    for m in todas():
        q, p = [], []
        usados = set()
        poses = HM.muestras(m, esq)
        for pose in poses:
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
        if m.arma_libre is not None:
            # (parte 13e2b) el arma suelta de las manos: por fotograma, su agarre y su giro (w, x, y, z) en los ejes del cuerpo
            arma = []
            for k, pose in enumerate(poses):
                t = k / FPS if not m.bucle else k * m.largo / len(poses)
                g, qa = m.arma_en(min(t, m.largo), esq, pose)
                qa = A.q_norm(qa)
                if qa[0] < 0:
                    qa = -qa
                arma.append([round(float(x), 3) for x in g] + [round(float(x), 4) for x in qa])
            c["arma"] = arma
        clips[m.nombre] = c
    d = {"formato": 1, "fps": FPS, "huesos": nombres, "clips": clips}
    ruta = os.path.join(H.ASSETS, "animaciones", NOMBRE + ".json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    print("animaciones de los tiradores huecos: %d (%d KB) -> %s" % (len(clips), os.path.getsize(ruta) // 1024,
                                                                    os.path.relpath(ruta, H.RAIZ)))


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        nn = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 8
        for m in propias():
            if solo and m.nombre not in solo:
                continue
            tira(m, carpeta, n=nn, camaras=cams)
            print("vista", m.nombre, " le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in alcance(m).items()})
    elif "--alcance" in sys.argv:
        for m in propias():
            print(m.nombre, {k: (round(v[0], 2), round(v[1], 2)) for k, v in alcance(m).items()})
    else:
        guardar()
