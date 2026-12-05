"""La pelea del carcelero (parte 13f2b): sus golpes con la porra herrada o el bracamarte en la derecha y el farol en la izquierda,
como los de un guardian gordo y bruto que lleva toda la vida apaleando presos: lentos y pesados, con todo el peso del cuerpo, el
farol que tambien sirve para pegar (quema) y la tripa para apartar.

    tajo        el porrazo: la porra por encima del hombro derecho y abajo en diagonal con un paso (el primero de la tanda)
    reves       el segundo: de abajo a la izquierda sube cruzando hasta la derecha
    golpe       la porra por encima de la cabeza y abajo de golpe, hasta el suelo (se queda un momento abajo)
    farolazo    el farol atras a la izquierda y de lado a lado por delante, a la altura de la cara (quema)
    barrigazo   se encoge y se echa encima con la tripa por delante (aparta; desde algo lejos)

Como en `aldeano_pelea.py`: el cuerpo por claves desde su guardia (`_torso`, la de `carcelero_mov.guardia`) y las manos por
claves (t, agarre, hoja, filo, codo): el agarre y el codo en los ejes del pecho; la hoja y el filo en los del cuerpo (o ("tajo",
fi, arriba, codo): el golpe en su plano; o ("pecho", hoja, filo, codo): ya en los del pecho). El farol solo lleva la mano (el puno
con el aro: cuelga y se mece en el juego). Los pies, por claves en el mundo (`_pies`: con lo que se echa adelante el golpe
restado). Lo que usa el juego de cada clip, en `COMBATE`.

    python3 tools/enemigos/carcelero_pelea.py --vistas DIR [--solo tajo,...] [--camaras lado,tres_cuartos,frente] [--bracamarte]
    python3 tools/enemigos/carcelero_pelea.py --alcance     (hasta donde llega cada golpe y lo que le falta a cada mano y pie)
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import aldeano_pelea as AP  # noqa: E402
import animar as A  # noqa: E402
import carcelero_mov as CM  # noqa: E402
import hueco_mov as HM  # noqa: E402
import hueco_pelea as P  # noqa: E402
from movimientos import Mov  # noqa: E402

TOBILLO = HM.TOBILLO_Y
PX = HM.PX_BLOQUE
nrm, orto = CM.nrm, CM.orto
paso, quieto, _cadena = AP.paso, AP.quieto, AP._cadena

# lo que usa el juego de cada clip (segundos): `corta` (cuando da el arma; en el farolazo, el farol; en el barrigazo, la tripa),
# `avance` (desde, hasta, bloques), `combo`, `hiper` y `suelo`
COMBATE = {
    "tajo": {"corta": (0.50, 0.64), "avance": (0.42, 0.62, 0.5), "combo": (0.72, 0.78), "hiper": (0.25, 0.64)},
    "reves": {"corta": (0.26, 0.40), "avance": (0.16, 0.38, 0.45)},
    "golpe": {"corta": (0.68, 0.80), "avance": (0.60, 0.78, 0.4), "hiper": (0.25, 0.80), "suelo": (0.79,)},
    "farolazo": {"corta": (0.46, 0.62), "avance": (0.40, 0.60, 0.6)},
    "barrigazo": {"corta": (0.36, 0.56), "avance": (0.28, 0.54, 1.5), "hiper": (0.2, 0.56)},
}

# ------------------------------------------------------------------ la guardia (la de carcelero_mov.guardia)

C_TORSO = CM.TORSO
C_BASE = ((4.0, 3.0, 0.0), (-8.0, 6.0, 0.0), sum(C_TORSO[0]), sum(C_TORSO[1]))
GD = (CM.PORRA_LISTA[0], "pecho") + CM.PORRA_LISTA[1:]       # la porra lista
GI = (CM.FAROL_ALTO[0], "pecho") + CM.FAROL_ALTO[1:]         # el farol delante, alto
PIE_D, PIE_I = CM.PIE_D, CM.PIE_I


def _torso(m, claves, tir=(), grito=()):
    return AP._torso(m, claves, base=C_BASE, tir=tir, grito=grito)


def _porra(m, torso, claves):
    AP._arma(m, torso, claves)


def _farol(m, torso, claves):
    AP._antorcha(m, torso, claves)


def avance_px(nombre, t):
    return AP.avance_px(COMBATE.get(nombre, {}).get("avance", ()), t)


def _avance_total(nombre):
    av = COMBATE[nombre].get("avance", ())
    return sum(av[k + 2] for k in range(0, len(av), 3)) * PX


def _pies(m, nombre, d, i, abre=16.0):
    """Los pies por claves (t, (x, y, z)) en el mundo: se les resta lo que se ha echado adelante el cuerpo."""
    cd, ci = A.Curva(d), A.Curva(i)
    a = math.radians(abre)
    m.ik("pierna_d", lambda t: np.asarray(cd(t), float) - np.array([0.0, 0.0, avance_px(nombre, t)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.asarray(ci(t), float) - np.array([0.0, 0.0, avance_px(nombre, t)]),
         (math.sin(a), 0.0, math.cos(a)))
    m.pies_mundo = (cd, ci, COMBATE.get(nombre, {}).get("avance", ()))


# ------------------------------------------------------------------ el porrazo y el reves

TAJO_A = (-0.5, 0.86, 0.0)          # de arriba a la derecha
REVES_A = (0.95, -0.3, 0.0)         # de la izquierda y algo de abajo
VERTICAL = (-0.1, 1.0, 0.0)
FIN_TAJO = ((1.8, 18.0, 5.4), "tajo", 70.0, TAJO_A, (-0.5, -1.0, 0.1))
TORSO_FIN_TAJO = ((14.0, 12.0, 14.0), (12.0, 9.0, 10.0), 2.4, 1.3)
FIN_TAJO_D, FIN_TAJO_I = (-2.5, TOBILLO, -4.6), (2.2, TOBILLO, 4.8)
# el farol, abierto a la izquierda para el equilibrio (ejes del pecho)
FAROL_FUERA = ((6.2, 19.6, 3.2), (0.6, -0.1, 0.8), (0.0, -1.0, -0.1), (1.0, -0.3, -0.2))


def tajo():
    """El porrazo (1,3 s): echa la porra atras por encima del hombro derecho torciendo el cuerpo (se ve venir: 0,42 s), la baja
    en diagonal hasta abajo a la izquierda con todo el peso y un paso del pie izquierdo (corta de 0,50 a 0,64; se echa adelante
    0,5 bloques), el farol abierto a la izquierda, y vuelve a la guardia."""
    L = 1.3
    nombre = "tajo"
    m = Mov(nombre, L, bucle=False)
    T = _torso(m, [(0.00,) + C_TORSO,
                   (0.28, (-30.0, -12.0, -16.0), (2.0, 0.0, -4.0), 1.0, -0.6),
                   (0.42, (-34.0, -14.0, -20.0), (0.0, -1.0, -6.0), 0.9, -0.8),
                   (0.52, (-14.0, -4.0, -2.0), (6.0, 4.0, 4.0), 1.5, 0.3),
                   (0.60, (6.0, 8.0, 10.0), (10.0, 8.0, 8.0), 2.1, 1.0),
                   (0.70,) + TORSO_FIN_TAJO,
                   (0.98, (2.0, 6.0, 6.0), (7.0, 5.0, 6.0), 1.6, 0.5),
                   (L,) + C_TORSO], grito=((0.3, 0.6),))
    _porra(m, T, [(0.00,) + GD,
                  (0.28, (-4.6, 27.4, -0.6), "tajo", -128.0, TAJO_A, (-1.0, 0.4, -0.3)),
                  (0.42, (-4.4, 28.4, -1.2), "tajo", -142.0, TAJO_A, (-1.0, 0.5, -0.4)),
                  (0.50, (-3.6, 27.0, 2.6), "tajo", -80.0, TAJO_A, (-1.0, 0.0, -0.3)),
                  (0.56, (-1.8, 23.8, 6.4), "tajo", -15.0, TAJO_A, (-0.8, -0.5, -0.1)),
                  (0.63, (0.6, 20.2, 6.6), "tajo", 35.0, TAJO_A, (-0.6, -0.9, 0.0)),
                  (0.70,) + FIN_TAJO,
                  (0.98, (-2.8, 19.4, 4.0), "tajo", -30.0, TAJO_A, (-0.9, -0.4, -0.3)),
                  (L,) + GD])
    _farol(m, T, [(0.00,) + GI, (0.30, FAROL_FUERA[0], "pecho") + FAROL_FUERA[1:], (0.70, FAROL_FUERA[0], "pecho") + FAROL_FUERA[1:],
                  (L,) + GI])
    av = _avance_total(nombre)
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(0.5, xd, zd), paso(0.48, 0.68, -2.5, zd, av + FIN_TAJO_D[2], 0.3),
                  quieto(0.98, -2.5, av + FIN_TAJO_D[2]), paso(0.98, 1.18, -2.5, av + FIN_TAJO_D[2], av + zd, 1.0),
                  quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.42, xi, zi), paso(0.42, 0.58, 2.2, zi, av + FIN_TAJO_I[2], 1.8),
                  quieto(1.0, 2.2, av + FIN_TAJO_I[2]), paso(1.0, 1.2, 2.2, av + FIN_TAJO_I[2], av + zi, 0.8),
                  quieto(L, xi, av + zi)))
    return m


def reves():
    """El reves (1,1 s): el segundo de la tanda; de abajo a la izquierda lleva la porra atras y la pasa de lado a lado, algo de
    abajo arriba, hasta la derecha (corta de 0,26 a 0,40) con un paso del pie derecho, y vuelve a la guardia."""
    L = 1.1
    nombre = "reves"
    m = Mov(nombre, L, bucle=False)
    T = _torso(m, [(0.00,) + TORSO_FIN_TAJO,
                   (0.16, (22.0, 14.0, 18.0), (9.0, 6.0, 6.0), 2.2, 1.0),
                   (0.30, (2.0, 2.0, 4.0), (6.0, 4.0, 4.0), 2.0, 1.0),
                   (0.40, (-22.0, -10.0, -14.0), (4.0, 2.0, 1.0), 1.7, 0.8),
                   (0.56, (-26.0, -12.0, -16.0), (3.0, 2.0, 0.0), 1.6, 0.6),
                   (0.82, (-16.0, 0.0, 0.0), (3.0, 2.0, 3.0), 1.3, 0.1),
                   (L,) + C_TORSO])
    _porra(m, T, [(0.00,) + FIN_TAJO,
                  (0.16, (2.6, 18.6, 3.6), "tajo", -105.0, REVES_A, (-0.7, -0.6, -0.4)),
                  (0.26, (1.0, 20.0, 6.6), "tajo", -50.0, REVES_A, (-0.7, -0.8, -0.2)),
                  (0.33, (-1.6, 21.0, 7.6), "tajo", 0.0, REVES_A, (-0.6, -0.9, -0.1)),
                  (0.40, (-4.0, 21.6, 6.0), "tajo", 50.0, REVES_A, (-0.9, -0.5, -0.2)),
                  (0.56, (-5.0, 22.2, 3.6), "tajo", 78.0, REVES_A, (-1.0, -0.4, -0.3)),
                  (L,) + GD])
    _farol(m, T, [(0.00, FAROL_FUERA[0], "pecho") + FAROL_FUERA[1:], (0.40, FAROL_FUERA[0], "pecho") + FAROL_FUERA[1:],
                  (L,) + GI])
    av = _avance_total(nombre)
    d0, i0 = FIN_TAJO_D, FIN_TAJO_I
    _pies(m, nombre,
          _cadena(quieto(0.0, d0[0], d0[2]), quieto(0.08, d0[0], d0[2]), paso(0.08, 0.32, -2.4, d0[2], av - 1.2, 1.8),
                  quieto(0.78, -2.4, av - 1.2), paso(0.78, 0.98, -2.4, av - 1.2, av + PIE_D[2], 0.8), quieto(L, PIE_D[0], av + PIE_D[2])),
          _cadena(quieto(0.0, i0[0], i0[2]), quieto(0.34, i0[0], i0[2]), paso(0.34, 0.58, 2.1, i0[2], av + PIE_I[2], 1.4),
                  quieto(L, PIE_I[0], av + PIE_I[2])))
    return m


# ------------------------------------------------------------------ el golpe de arriba abajo

def golpe():
    """El golpe de arriba abajo (1,5 s): sube la porra por encima de la cabeza, el farol abierto (0,62 s: se ve venir), la baja
    de golpe hasta el suelo delante con un paso (corta de 0,68 a 0,80; da en el suelo a los 0,79), se queda un momento abajo y la
    sube a la guardia."""
    L = 1.5
    nombre = "golpe"
    m = Mov(nombre, L, bucle=False)
    T = _torso(m, [(0.00,) + C_TORSO,
                   (0.36, (-10.0, -2.0, 0.0), (-3.0, -4.0, -8.0), 0.6, -0.6),
                   (0.62, (-10.0, -2.0, 0.0), (-5.0, -5.0, -10.0), 0.5, -0.8),
                   (0.70, (-6.0, 2.0, 2.0), (8.0, 7.0, 7.0), 1.8, 0.4),
                   (0.80, (-4.0, 4.0, 4.0), (20.0, 13.0, 11.0), 3.4, 1.3),
                   (1.06, (-4.0, 4.0, 4.0), (20.0, 13.0, 11.0), 3.4, 1.3),
                   (1.26, (-6.0, 3.0, 2.0), (8.0, 6.0, 6.0), 1.8, 0.4),
                   (L,) + C_TORSO], grito=((0.5, 0.75),))
    # (la porra de arriba abajo: en el suelo, la cabeza delante; el agarre en los ejes del cuerpo no se puede: con el torso
    # doblado, en los del pecho)
    _porra(m, T, [(0.00,) + GD,
                  (0.18, (-4.2, 25.6, 1.0), "tajo", -95.0, VERTICAL, (-0.9, 0.0, 0.0)),
                  (0.36, (-2.6, 29.6, 0.6), "tajo", -130.0, VERTICAL, (-0.9, 0.3, 0.2)),
                  (0.62, (-2.2, 30.6, -0.4), "tajo", -158.0, VERTICAL, (-0.9, 0.4, 0.2)),
                  (0.68, (-2.0, 28.4, 4.8), "tajo", -70.0, VERTICAL, (-0.9, 0.0, 0.2)),
                  (0.74, (-1.6, 23.6, 8.4), "tajo", 0.0, VERTICAL, (-0.8, -0.5, 0.0)),
                  (0.80, (-1.4, 19.4, 7.4), "tajo", 40.0, VERTICAL, (-0.7, -0.7, 0.0)),
                  (1.06, (-1.4, 19.6, 7.4), "tajo", 40.0, VERTICAL, (-0.7, -0.7, 0.0)),
                  (1.26, (-2.8, 20.6, 5.6), "tajo", -40.0, VERTICAL, (-0.9, -0.3, -0.1)),
                  (L,) + GD])
    _farol(m, T, [(0.00,) + GI, (0.36, FAROL_FUERA[0], "pecho") + FAROL_FUERA[1:], (1.06, FAROL_FUERA[0], "pecho") + FAROL_FUERA[1:],
                  (L,) + GI])
    av = _avance_total(nombre)
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(0.72, xd, zd), paso(0.72, 0.86, -2.5, zd, zd + 2.0, 0.3), quieto(1.2, -2.5, zd + 2.0),
                  paso(1.2, 1.4, -2.5, zd + 2.0, av + zd, 0.8), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.6, xi, zi), paso(0.6, 0.76, 2.2, zi, av + zi + 2.6, 1.8),
                  quieto(1.2, 2.2, av + zi + 2.6), paso(1.2, 1.4, 2.2, av + zi + 2.6, av + zi, 0.8), quieto(L, xi, av + zi)))
    return m


# ------------------------------------------------------------------ el farolazo

FAROL_A = (0.95, 0.3, 0.0)          # de la izquierda y algo de arriba


def farolazo():
    """El farolazo (1,2 s): lleva el farol atras a la izquierda torciendose (0,42 s) y lo pasa de lado a lado por delante a la
    altura de la cara con un paso (corta de 0,46 a 0,62; quema), la porra arriba; y vuelve a la guardia."""
    L = 1.2
    nombre = "farolazo"
    m = Mov(nombre, L, bucle=False)
    T = _torso(m, [(0.00,) + C_TORSO,
                   (0.30, (24.0, 12.0, 16.0), (3.0, 2.0, 2.0), 1.2, -0.4),
                   (0.42, (28.0, 14.0, 18.0), (3.0, 2.0, 2.0), 1.2, -0.5),
                   (0.52, (6.0, 4.0, 6.0), (6.0, 4.0, 5.0), 1.6, 0.6),
                   (0.62, (-24.0, -10.0, -12.0), (7.0, 5.0, 6.0), 1.8, 1.0),
                   (0.86, (-14.0, -2.0, -2.0), (5.0, 4.0, 4.0), 1.5, 0.5),
                   (L,) + C_TORSO], grito=((0.36, 0.6),))
    # la mano del farol: atras a la izquierda, a la altura del hombro, y de lado a lado por delante (en los ejes del cuerpo)
    _farol(m, T, [(0.00,) + GI,
                  (0.30, (6.4, 24.8, -1.0), "tajo", -125.0, FAROL_A, (1.0, -0.2, -0.4)),
                  (0.42, (6.6, 25.4, -1.8), "tajo", -140.0, FAROL_A, (1.0, -0.1, -0.5)),
                  (0.50, (5.0, 25.4, 6.8), "tajo", -60.0, FAROL_A, (0.9, -0.4, -0.2)),
                  (0.56, (1.4, 25.4, 10.0), "tajo", 0.0, FAROL_A, (0.6, -0.7, 0.0)),
                  (0.62, (-2.6, 25.0, 8.6), "tajo", 50.0, FAROL_A, (0.3, -0.8, 0.2)),
                  (0.86, (0.6, 23.0, 6.0), "tajo", 20.0, FAROL_A, (0.6, -0.7, 0.0)),
                  (L,) + GI])
    _porra(m, T, [(0.00,) + GD, (0.42, (-5.6, 22.6, 0.6), "pecho") + CM.PORRA_LISTA[1:], (0.62,) + GD, (L,) + GD])
    av = _avance_total(nombre)
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(0.44, xd, zd), paso(0.44, 0.64, -2.4, zd, av + zd + 1.0, 0.6),
                  quieto(L, -2.4, av + zd + 1.0)),
          _cadena(quieto(0.0, xi, zi), quieto(0.40, xi, zi), paso(0.40, 0.58, 2.2, zi, av + zi + 1.2, 1.6),
                  quieto(0.9, 2.2, av + zi + 1.2), paso(0.9, 1.08, 2.2, av + zi + 1.2, av + zi, 0.7), quieto(L, xi, av + zi)))
    return m


# ------------------------------------------------------------------ el barrigazo

def barrigazo():
    """El barrigazo (1,1 s; tambien desde algo lejos): se encoge echando los brazos atras (0,26 s) y se echa encima con la tripa
    por delante, dos pasos cortos y el pecho atras (de 0,28 a 0,52 se echa adelante 1,3 bloques; la tripa da de 0,36 a 0,54 y
    aparta), los brazos abiertos (la porra arriba, el farol a un lado); y vuelve a la guardia."""
    L = 1.1
    nombre = "barrigazo"
    m = Mov(nombre, L, bucle=False)
    T = _torso(m, [(0.00,) + C_TORSO,
                   (0.24, (-4.0, 0.0, 0.0), (14.0, 10.0, 8.0), 2.6, -1.0),
                   (0.36, (-2.0, 0.0, 0.0), (-6.0, -6.0, -8.0), 1.4, 1.6),
                   (0.52, (0.0, 0.0, 0.0), (-10.0, -8.0, -10.0), 1.0, 2.2),
                   (0.74, (-4.0, 2.0, 1.0), (-2.0, -2.0, -2.0), 1.2, 0.8),
                   (L,) + C_TORSO], grito=((0.3, 0.56),))
    porra_arriba = ((-6.2, 23.4, -1.6), "tajo", -150.0, TAJO_A, (-1.0, 0.3, -0.3))
    farol_fuera = ((7.2, 19.0, 0.6), (0.6, -0.2, 0.75), (0.0, -1.0, -0.2), (1.0, -0.3, -0.4))
    _porra(m, T, [(0.00,) + GD, (0.24,) + porra_arriba, (0.56,) + porra_arriba, (L,) + GD])
    _farol(m, T, [(0.00,) + GI, (0.24, farol_fuera[0], "pecho") + farol_fuera[1:], (0.56, farol_fuera[0], "pecho") + farol_fuera[1:],
                  (L,) + GI])
    av = _avance_total(nombre)
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    a1 = avance_px(nombre, 0.40)
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(0.26, xd, zd), paso(0.27, 0.40, -2.4, zd, a1 + 2.0, 1.4), quieto(0.41, -2.4, a1 + 2.0),
                  paso(0.42, 0.56, -2.4, a1 + 2.0, av + zd + 1.0, 1.2), quieto(0.9, -2.4, av + zd + 1.0),
                  paso(0.9, 1.04, -2.4, av + zd + 1.0, av + zd, 0.6), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.33, xi, zi), paso(0.34, 0.52, 2.2, zi, av + zi + 1.6, 1.2),
                  quieto(0.86, 2.2, av + zi + 1.6), paso(0.86, 1.02, 2.2, av + zi + 1.6, av + zi, 0.7), quieto(L, xi, av + zi)))
    return m


# ------------------------------------------------------------------ todas

def todas():
    return [tajo(), reves(), golpe(), farolazo(), barrigazo()]


# ------------------------------------------------------------------ revisar sin el juego

# lo que corta cada arma (pixeles desde el agarre, como en combate/Armas.java)
ARMAS = {"porra": (4.0, 15.0), "bracamarte": (1.8, 13.8)}


def alcance_golpe(m, arma, n=25):
    """Hasta donde llega un golpe (de centro a centro, bloques) si el otro no se mueve, con lo que se echa adelante; en el
    farolazo, el farol (lo que cuelga: de 2 a 9 por debajo del puno izquierdo); en el barrigazo, la tripa."""
    import hueco as H
    esq = H.esqueleto()
    comb = COMBATE[m.nombre]
    ct = comb["corta"]
    mejor = (-1.0, 0.0)
    for t in np.linspace(ct[0], ct[1], n):
        mundo = esq.mundo(m.pose(float(t), esq))
        adelante = avance_px(m.nombre, float(t)) / PX
        if m.nombre == "farolazo":
            g = esq.punto(mundo, "mano_i", np.array([H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]]))
            pts = [g - np.array([0.0, s_, 0.0]) for s_ in np.linspace(2.0, 9.0, 10)]
        elif m.nombre == "barrigazo":
            pts = [esq.punto(mundo, "cintura", np.array([x, 16.4, 5.4])) for x in np.linspace(-4.0, 4.0, 9)]
        else:
            d0, d1 = ARMAS[arma]
            R = mundo["mano_d"][:3, :3]
            g = esq.punto(mundo, "mano_d", np.array([-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]]))
            pts = [g + R @ np.array([0.0, 0.0, s_]) for s_ in np.linspace(d0, d1, 30)]
        for p in pts:
            x, y, z = p / 16.0
            if abs(x) <= 0.5 and -0.2 <= y <= 2.0 and z + adelante + 0.5 > mejor[0]:
                mejor = (float(z + adelante + 0.5), float(t))
    return mejor


def bajo(m, arma, n=60):
    """Lo mas bajo del arma (pixeles sobre el suelo) y cuando: que no se meta en el suelo."""
    import hueco as H
    esq = H.esqueleto()
    d0, d1 = ARMAS[arma]
    peor = (1e9, 0.0)
    for k in range(n + 1):
        t = m.largo * k / n
        mundo = esq.mundo(m.pose(t, esq))
        R = mundo["mano_d"][:3, :3]
        g = esq.punto(mundo, "mano_d", np.array([-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]]))
        for s_ in (0.0, d1 * 0.5, d1):
            y = (g + R @ np.array([0.0, 0.0, s_]))[1]
            if y < peor[0]:
                peor = (float(y), t)
    return peor


def pies_falta(m, n=40):
    import hueco as H
    esq = H.esqueleto()
    cd, ci, av = m.pies_mundo
    peor = {}
    for k in range(n + 1):
        t = m.largo * k / n
        mundo = esq.mundo(m.pose(t, esq))
        for lado, cv in (("d", cd), ("i", ci)):
            s = -1.0 if lado == "d" else 1.0
            q = esq.punto(mundo, "pie_" + lado, np.array([s * 1.8, 1.35, -0.25]))
            obj = np.asarray(cv(t), float) - np.array([0.0, 0.0, AP.avance_px(av, t)])
            dd = float(np.linalg.norm(q - obj))
            if dd > peor.get(lado, (0.0, 0.0))[0]:
                peor[lado] = (round(dd, 2), round(t, 2))
    return peor


def alcances(solo=None):
    import verdugo_mov as VM
    for m in todas():
        if solo and m.nombre not in solo:
            continue
        manos = {k: (round(v[0], 2), round(v[1], 2)) for k, v in VM.alcance(m).items()}
        print("%-10s manos %s  pies %s" % (m.nombre, manos, pies_falta(m)))
        for arma in ARMAS:
            d, t = alcance_golpe(m, arma)
            b = bajo(m, arma)
            print("    %-11s llega a %.2f (%.2f s); lo mas bajo %.1f (%.2f s)" % (arma, d, t, b[0], b[1]))


if __name__ == "__main__":
    if "--alcance" in sys.argv:
        alcances(sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None)
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 8
        arma = "bracamarte" if "--bracamarte" in sys.argv else "porra"
        import verdugo_mov as VM
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            CM.tira(m, carpeta, n=n, camaras=cams, arma=arma)
            print("vista", m.nombre, " le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in VM.alcance(m).items()},
                  "pies", pies_falta(m))
