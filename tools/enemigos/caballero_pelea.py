"""La pelea del caballero acorazado (parte 13c2): sus golpes con el mandoble, a dos manos, como los de los caballeros de Elden
Ring: pesados, con la preparacion larga (se ven venir), el golpe que arrastra el cuerpo entero, el seguir del golpe y la vuelta a
la guardia; y lo que le pasa con el mandoble (el tambaleo, desviado, el paso atras). Con el escudo (la espada larga o la maza)
pelea como el soldado (sus golpes, `hueco_pelea.py`) y, ademas, el salto.

    dos_tajo        del hombro derecho, en diagonal hasta abajo a la izquierda, con un paso (el primero de la tanda)
    dos_reves       el segundo: de abajo a la izquierda, barre de lado a lado hasta la derecha
    dos_golpe       sube el mandoble por encima de la cabeza y lo baja de arriba abajo hasta el suelo (se queda clavado un momento)
    dos_estocada    lo recoge junto a la cadera, se lanza con un paso largo y mete la punta
    dos_tambaleo, dos_tambaleo_fuerte, dos_desviado (abierto: el critico), dos_paso_atras
    salto           (con el escudo) se agacha, salta hacia delante y cae con un tajo de arriba abajo

Como en `hueco_pelea.py`: el cuerpo por claves (`_torso`, aqui desde la guardia a dos manos de `caballero_mov.dos_guardia`) y las
manos por claves (t, agarre, hoja, filo, codo) de la derecha, con la izquierda en el puno (`_dos`): el agarre y el codo en los ejes
del pecho; la hoja y el filo en los del cuerpo (se pasan a los del pecho con lo torcido de cada momento). Lo que usa el juego de
cada clip, en `COMBATE`.

    python3 tools/enemigos/caballero_pelea.py --vistas DIR [--solo dos_tajo,...]
    python3 tools/enemigos/caballero_pelea.py --alcance      (hasta donde llega cada golpe)
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import caballero_mov as CM  # noqa: E402
import hueco_mov as HM  # noqa: E402
import hueco_pelea as P  # noqa: E402
from movimientos import Mov  # noqa: E402

TOBILLO = HM.TOBILLO_Y
orto, nrm = CM.orto, CM.nrm

# la guardia a dos manos (la de caballero_mov.dos_guardia): el cuerpo, la mano derecha y los pies
D_TORSO = CM.DOS_TORSO
D_GIROS, D_INCL = D_TORSO[0], D_TORSO[1]
SG0, SI0 = sum(D_GIROS), sum(D_INCL)
D_PIE_D, D_PIE_I = CM.DOS_PIE_D, CM.DOS_PIE_I

# lo que usa el juego de cada clip (segundos; como los del soldado): `corta`, `avance` (desde, hasta, bloques; varios tramos
# seguidos), `combo` (desde cuando se puede pedir el siguiente y desde cuando empieza), `abierto`, los pesados `hiper` (cuando
# un golpe casi no le tambalea) y `suelo` (cuando el arma da contra el suelo y, si se queda clavada, cuando la saca)
COMBATE = {
    "dos_tajo": {"corta": (0.66, 0.82), "avance": (0.56, 0.82, 0.8), "combo": (0.88, 0.94), "hiper": (0.3, 0.82)},
    "dos_reves": {"corta": (0.30, 0.48), "avance": (0.12, 0.48, 0.85), "hiper": (0.1, 0.48)},
    "dos_golpe": {"corta": (0.86, 0.98), "avance": (0.72, 0.96, 0.7), "hiper": (0.3, 0.98), "suelo": (0.95, 1.37)},
    "dos_estocada": {"corta": (0.62, 0.76), "avance": (0.54, 0.76, 1.6), "hiper": (0.3, 0.76)},
    "dos_paso_atras": {"avance": (0.04, 0.32, -1.3)},
    "dos_desviado": {"abierto": (0.25, 1.3)},
    "salto": {"corta": (0.86, 0.98), "avance": (0.42, 0.9, 2.8), "hiper": (0.3, 0.98), "suelo": (0.95,)},
}


# ------------------------------------------------------------------ ayudas

def _torso(m, claves):
    """El cuerpo por claves (t, (giro de la cadera, de la cintura, del pecho), (inclinacion de cada uno), lo que baja la cadera,
    lo que va adelante); el cuello y la cabeza deshacen lo que se tuerce y se inclina desde la guardia a dos manos (miran al
    enemigo). Devuelve las claves (para `_dos`)."""
    m.giro("cadera", *[(t, (inc[0], g[0], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("cintura", *[(t, (inc[1], g[1], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("pecho", *[(t, (inc[2], g[2], 0.0)) for t, g, inc, _, _ in claves])
    m.mover("cadera", *[(t, (0.0, -baja, adelante)) for t, _, _, baja, adelante in claves])
    m.giro("cuello", *[(t, (3.0 - (sum(inc) - SI0) * 0.35, 2.0 - (sum(g) - SG0) * 0.4, 0.0)) for t, g, inc, _, _ in claves])
    m.giro("cabeza", *[(t, (-8.0 - (sum(inc) - SI0) * 0.65, 5.0 - (sum(g) - SG0) * 0.6, 0.0)) for t, g, inc, _, _ in claves])
    return claves


def _claves_pecho(torso, claves):
    """Las claves de la mano derecha (t, agarre, hoja, filo, codo) o (t, agarre, "tajo", fi, arriba, codo), con la hoja y el filo
    pasados de los ejes del cuerpo a los del pecho."""
    out = []
    for k in claves:
        t, g = k[0], k[1]
        if k[2] == "tajo":
            h, f = P.tajo(k[3], k[4])
            c = k[5]
        elif k[2] == "pecho":
            # (ya en los ejes del pecho: las posturas de caballero_mov)
            out.append((t, g, k[3], k[4], k[5]))
            continue
        else:
            h, f, c = k[2], k[3], k[4]
        R = P._giro_pecho(*P._torso_en(torso, t))
        out.append((t, g, tuple(R.T @ np.asarray(h, float)), tuple(R.T @ np.asarray(f, float)), c))
    return out


def _dos(m, torso, claves, dist=CM.DIST_DOS):
    """Las dos manos en el puno del mandoble (la derecha por claves; la izquierda, `dist` por debajo)."""
    CM._dos(m, _claves_pecho(torso, claves), dist=dist)


GUARDIA = (CM.M_GUARDIA[0], "pecho") + CM.M_GUARDIA[1:]


def _pies(m, d, i, abre=14.0):
    P._pies(m, d, i, abre=abre)


# ------------------------------------------------------------------ los golpes con el mandoble

TAJO_ARRIBA = (-0.55, 0.83, 0.0)          # del hombro derecho
REVES_ARRIBA = (0.97, -0.2, 0.0)          # de la izquierda, algo de abajo
FIN_TAJO = ((2.2, 20.0, 6.0), "tajo", 42.0, TAJO_ARRIBA, (-0.6, -0.9, 0.1))
TORSO_FIN_TAJO = ((14.0, 14.0, 16.0), (12.0, 9.0, 8.0), 2.6, 1.3)
PIE_FIN_TAJO_D, PIE_FIN_TAJO_I = (-2.4, TOBILLO, -5.4), (1.9, TOBILLO, 5.6)


def dos_tajo():
    """El tajo a dos manos (1,55 s): sube el mandoble por encima del hombro derecho torciendo el cuerpo (se ve venir: 0,58 s),
    lo baja en diagonal hasta abajo a la izquierda con un paso adelante (corta de 0,66 a 0,82; arrastra el cuerpo 0,8 bloques),
    lo deja seguir (la punta no toca el suelo) y vuelve a la guardia."""
    L = 1.55
    m = Mov("dos_tajo", L, bucle=False)
    T = _torso(m, [(0.00,) + D_TORSO,
                   (0.36, (-34.0, -14.0, -16.0), (2.0, 0.0, -4.0), 1.2, -0.8),
                   (0.58, (-40.0, -16.0, -20.0), (0.0, -1.0, -6.0), 1.1, -1.0),
                   (0.68, (-18.0, -4.0, -4.0), (6.0, 4.0, 3.0), 1.8, 0.2),
                   (0.76, (6.0, 8.0, 10.0), (10.0, 8.0, 7.0), 2.4, 1.0),
                   (0.86,) + TORSO_FIN_TAJO,
                   (1.15, (0.0, 8.0, 8.0), (9.0, 6.0, 6.0), 2.0, 0.6),
                   (L,) + D_TORSO])
    _dos(m, T, [(0.00,) + GUARDIA,
                (0.36, (-4.0, 26.2, 0.6), "tajo", -128.0, TAJO_ARRIBA, (-1.0, 0.3, -0.3)),
                (0.58, (-4.2, 27.4, -0.4), "tajo", -138.0, TAJO_ARRIBA, (-1.0, 0.4, -0.4)),
                (0.66, (-3.4, 26.4, 3.8), "tajo", -70.0, TAJO_ARRIBA, (-1.0, -0.1, -0.3)),
                (0.72, (-1.8, 23.4, 7.8), "tajo", -5.0, TAJO_ARRIBA, (-0.8, -0.6, -0.1)),
                (0.80, (0.6, 20.8, 7.4), "tajo", 34.0, TAJO_ARRIBA, (-0.6, -0.9, 0.0)),
                (0.86,) + FIN_TAJO,
                (1.15, (-0.6, 18.8, 7.0), (-0.05, 0.25, 0.97), (0.0, -0.97, 0.25), (-0.8, -0.6, -0.2)),
                (L,) + GUARDIA])
    _pies(m, [(0.0, D_PIE_D), (0.58, (-2.5, TOBILLO, -2.8)), (0.82, PIE_FIN_TAJO_D), (1.1, (-2.4, TOBILLO + 0.9, -4.0)),
              (1.3, D_PIE_D), (L, D_PIE_D)],
          [(0.0, D_PIE_I), (0.58, (1.8, TOBILLO, 2.4)), (0.66, (1.9, TOBILLO + 1.4, 4.2)), (0.76, PIE_FIN_TAJO_I),
           (1.1, (1.9, TOBILLO, 5.0)), (1.38, (1.7, TOBILLO + 0.6, 3.4)), (L, D_PIE_I)])
    return m


def dos_reves():
    """El reves a dos manos (1,25 s): el segundo de la tanda; de donde acaba el tajo (abajo a la izquierda) lleva el mandoble
    atras a la izquierda y lo pasa de lado a lado, algo de abajo arriba, hasta la derecha (corta de 0,30 a 0,48) con un paso
    adelante del pie derecho (se echa adelante 0,85 bloques: asi llega aunque el del tajo se haya ido atras tambaleandose) y vuelve
    a la guardia (el pie izquierdo otra vez delante)."""
    L = 1.25
    m = Mov("dos_reves", L, bucle=False)
    T = _torso(m, [(0.00,) + TORSO_FIN_TAJO,
                   (0.20, (22.0, 16.0, 20.0), (9.0, 6.0, 6.0), 2.5, 1.0),
                   (0.34, (4.0, 4.0, 6.0), (6.0, 4.0, 4.0), 2.2, 1.0),
                   (0.46, (-24.0, -12.0, -16.0), (4.0, 2.0, 0.0), 1.9, 1.0),
                   (0.62, (-30.0, -14.0, -18.0), (4.0, 2.0, -1.0), 1.8, 0.8),
                   (0.92, (-20.0, 2.0, 2.0), (6.0, 4.0, 4.0), 1.7, 0.1),
                   (L,) + D_TORSO])
    _dos(m, T, [(0.00,) + FIN_TAJO,
                (0.20, (2.4, 19.0, 4.4), "tajo", -105.0, REVES_ARRIBA, (-0.7, -0.6, -0.4)),
                (0.30, (1.0, 20.6, 7.6), "tajo", -50.0, REVES_ARRIBA, (-0.7, -0.8, -0.2)),
                (0.38, (-1.6, 21.8, 8.8), "tajo", 0.0, REVES_ARRIBA, (-0.6, -0.9, -0.1)),
                (0.46, (-4.2, 22.4, 7.0), "tajo", 50.0, REVES_ARRIBA, (-0.9, -0.5, -0.2)),
                (0.62, (-5.0, 22.8, 4.6), "tajo", 75.0, REVES_ARRIBA, (-1.0, -0.4, -0.3)),
                (L,) + GUARDIA])
    # el pie derecho pasa delante (se levanta, va adelante con el cuerpo y apoya a 0,38); el izquierdo se queda (se arrastra un
    # poco mientras el cuerpo pasa); despues, el izquierdo otra vez delante y el derecho atras, a la guardia
    _pies(m, [(0.0, PIE_FIN_TAJO_D), (0.1, (-2.4, TOBILLO, -5.4)), (0.24, (-2.3, TOBILLO + 1.7, -1.6)),
              (0.38, (-2.2, TOBILLO, 2.6)), (0.48, (-2.2, TOBILLO, -1.2)), (0.9, (-2.2, TOBILLO, -1.2)),
              (1.0, (-2.3, TOBILLO + 0.8, -1.8)), (1.12, D_PIE_D), (L, D_PIE_D)],
          [(0.0, PIE_FIN_TAJO_I), (0.12, PIE_FIN_TAJO_I), (0.3, (1.9, TOBILLO, 1.4)), (0.48, (1.9, TOBILLO, -3.0)),
           (0.6, (1.9, TOBILLO, -3.0)), (0.74, (1.8, TOBILLO + 1.4, 0.0)), (0.88, D_PIE_I), (L, D_PIE_I)])
    return m


def dos_golpe():
    """El golpe de arriba abajo (1,9 s): sube el mandoble por encima de la cabeza, la hoja atras (0,72 s: se ve venir), lo baja
    de golpe hasta el suelo delante con un paso (corta de 0,86 a 0,98), se queda clavado un momento (el hueco para castigarle) y
    lo levanta despacio hasta la guardia."""
    L = 1.9
    m = Mov("dos_golpe", L, bucle=False)
    T = _torso(m, [(0.00,) + D_TORSO,
                   (0.40, (-12.0, -2.0, 0.0), (-4.0, -4.0, -8.0), 0.9, -0.8),
                   (0.72, (-14.0, -2.0, 0.0), (-6.0, -5.0, -10.0), 0.8, -1.0),
                   (0.86, (-8.0, 2.0, 2.0), (10.0, 8.0, 8.0), 2.2, 0.6),
                   (0.96, (-6.0, 4.0, 4.0), (22.0, 14.0, 12.0), 3.6, 1.6),
                   (1.30, (-6.0, 4.0, 4.0), (22.0, 14.0, 12.0), 3.7, 1.6),
                   (1.60, (-10.0, 4.0, 3.0), (10.0, 7.0, 6.0), 2.4, 0.6),
                   (L,) + D_TORSO])
    arriba = (0.0, 1.0, 0.0)
    _dos(m, T, [(0.00,) + GUARDIA,
                (0.40, (-1.6, 30.0, 1.0), "tajo", -122.0, arriba, (-0.9, 0.2, 0.2)),
                (0.72, (-1.4, 30.6, 0.2), "tajo", -140.0, arriba, (-0.9, 0.3, 0.2)),
                (0.86, (-1.0, 28.0, 6.4), "tajo", -60.0, arriba, (-0.9, -0.1, 0.2)),
                (0.92, (-0.8, 22.0, 9.4), "tajo", 10.0, arriba, (-0.8, -0.6, 0.0)),
                (0.98, (-0.6, 19.0, 6.5), "tajo", 26.0, arriba, (-0.7, -0.8, -0.1)),
                (1.30, (-0.6, 19.2, 6.5), "tajo", 26.0, arriba, (-0.7, -0.8, -0.1)),
                (1.60, (-1.0, 18.2, 8.2), "tajo", 20.0, arriba, (-0.8, -0.7, -0.1)),
                (L,) + GUARDIA])
    _pies(m, [(0.0, D_PIE_D), (0.72, (-2.4, TOBILLO, -2.0)), (0.96, (-2.4, TOBILLO, -4.6)), (1.4, (-2.4, TOBILLO, -4.6)),
              (1.65, (-2.4, TOBILLO + 0.8, -3.4)), (L, D_PIE_D)],
          [(0.0, D_PIE_I), (0.72, (1.7, TOBILLO, 2.0)), (0.82, (1.8, TOBILLO + 1.6, 4.2)), (0.92, (1.9, TOBILLO, 6.2)),
           (1.4, (1.9, TOBILLO, 6.2)), (1.7, (1.8, TOBILLO + 0.6, 4.0)), (L, D_PIE_I)])
    return m


def dos_estocada():
    """La estocada a dos manos (1,45 s): recoge el mandoble junto a la cadera derecha con la punta al frente y se agacha (0,52 s),
    se lanza con un paso largo y mete la punta derecha al frente (corta de 0,62 a 0,76; se echa adelante 1,6 bloques) y vuelve."""
    L = 1.45
    m = Mov("dos_estocada", L, bucle=False)
    T = _torso(m, [(0.00,) + D_TORSO,
                   (0.34, (-18.0, -6.0, -6.0), (10.0, 4.0, 2.0), 2.6, -1.4),
                   (0.52, (-22.0, -8.0, -8.0), (12.0, 5.0, 3.0), 2.9, -1.8),
                   (0.64, (-6.0, 4.0, 6.0), (14.0, 7.0, 6.0), 3.0, 1.8),
                   (0.76, (6.0, 8.0, 10.0), (16.0, 8.0, 7.0), 3.3, 2.4),
                   (1.0, (2.0, 6.0, 8.0), (12.0, 6.0, 6.0), 2.8, 1.6),
                   (L,) + D_TORSO])
    adelante, abajo = (0.02, 0.05, 1.0), (0.0, -1.0, 0.05)
    _dos(m, T, [(0.00,) + GUARDIA,
                (0.34, (-1.4, 18.8, 3.4), adelante, abajo, (-0.8, -0.4, -0.5)),
                (0.52, (-1.6, 18.6, 2.8), adelante, abajo, (-0.8, -0.3, -0.6)),
                (0.62, (-2.6, 20.4, 5.0), adelante, abajo, (-0.7, -0.7, -0.2)),
                (0.72, (-1.2, 21.4, 9.6), adelante, abajo, (-0.5, -0.9, 0.0)),
                (0.86, (-1.4, 21.2, 9.2), adelante, abajo, (-0.5, -0.9, 0.0)),
                (L,) + GUARDIA])
    _pies(m, [(0.0, D_PIE_D), (0.52, (-2.5, TOBILLO, -3.4)), (0.72, (-2.5, TOBILLO, -11.0)), (0.98, (-2.5, TOBILLO, -10.0)),
              (1.2, (-2.4, TOBILLO + 1.0, -5.6)), (L, D_PIE_D)],
          [(0.0, D_PIE_I), (0.52, (1.7, TOBILLO, 1.8)), (0.60, (1.9, TOBILLO + 1.8, 5.2)), (0.70, (2.0, TOBILLO, 8.0)),
           (1.0, (2.0, TOBILLO, 7.0)), (1.25, (1.8, TOBILLO + 0.6, 4.2)), (L, D_PIE_I)])
    return m


# ------------------------------------------------------------------ lo que le pasa con el mandoble

def dos_tambaleo(fuerte=False):
    """Un golpe (0,7 s; el fuerte, 1,1 s): la cabeza y el pecho atras, el mandoble se le va arriba y atras, uno o dos pasos atras
    con los brazos abiertos, y vuelve a la guardia."""
    L = 1.1 if fuerte else 0.7
    k = 1.7 if fuerte else 1.0
    m = Mov("dos_tambaleo_fuerte" if fuerte else "dos_tambaleo", L, bucle=False)
    T = _torso(m, [(0.00,) + D_TORSO,
                   (0.10 * k, (-8.0, 8.0 * k, 10.0 * k), (-6.0 * k, -5.0 * k, -9.0 * k), 1.2, -1.0 * k),
                   (0.30 * k, (-10.0, 6.0 * k, 8.0 * k), (-3.0 * k, -3.0 * k, -5.0 * k), 1.4, -1.4 * k),
                   (L,) + D_TORSO])
    _dos(m, T, [(0.00,) + GUARDIA,
                (0.10 * k, (-2.4, 22.0, 4.6), (0.1, 0.8, 0.6), (0.0, -0.6, 0.8), (-0.9, -0.4, -0.2)),
                (0.30 * k, (-2.0, 21.0, 5.6), (0.1, 0.6, 0.8), (0.0, -0.8, 0.6), (-0.9, -0.5, -0.2)),
                (L,) + GUARDIA])
    paso = 2.2 * k
    _pies(m, [(0.0, D_PIE_D), (0.18 * k, (-2.4, TOBILLO + 0.8, -2.4 - paso * 0.6)), (0.32 * k, (-2.4, TOBILLO, -2.4 - paso)),
              (L, D_PIE_D)],
          [(0.0, D_PIE_I), (0.3 * k, (1.7, TOBILLO, 2.6)), (0.45 * k, (1.7, TOBILLO + 0.8, 2.6 - paso * 0.7)),
           (min(L, 0.6 * k), (1.7, TOBILLO, 2.6 - paso * 0.4)), (L, D_PIE_I)])
    return m


def dos_desviado():
    """Su golpe desviado (1,4 s): el mandoble despedido hacia atras por encima del hombro derecho, los brazos abiertos, el cuerpo
    girado y dos pasos atras tambaleandose: abierto (el critico, de 0,25 a 1,3) y vuelve a la guardia."""
    L = 1.4
    m = Mov("dos_desviado", L, bucle=False)
    T = _torso(m, [(0.00,) + D_TORSO,
                   (0.14, (-26.0, -10.0, -14.0), (-8.0, -6.0, -10.0), 1.0, -1.2),
                   (0.50, (-30.0, -12.0, -16.0), (-4.0, -3.0, -6.0), 1.3, -1.8),
                   (1.10, (-22.0, -6.0, -8.0), (2.0, 1.0, -1.0), 1.4, -0.8),
                   (L,) + D_TORSO])
    _dos(m, T, [(0.00,) + GUARDIA,
                (0.14, (-5.0, 26.0, 0.6), "tajo", -150.0, TAJO_ARRIBA, (-1.0, 0.3, -0.3)),
                (0.50, (-5.4, 26.6, -0.6), "tajo", -165.0, TAJO_ARRIBA, (-1.0, 0.4, -0.4)),
                (1.10, (-4.0, 24.4, 2.4), "tajo", -120.0, TAJO_ARRIBA, (-1.0, 0.1, -0.3)),
                (L,) + GUARDIA])
    _pies(m, [(0.0, D_PIE_D), (0.2, (-2.5, TOBILLO + 0.9, -4.0)), (0.34, (-2.6, TOBILLO, -5.0)), (1.1, (-2.6, TOBILLO, -5.0)),
              (L, D_PIE_D)],
          [(0.0, D_PIE_I), (0.38, (1.8, TOBILLO, 2.6)), (0.55, (1.8, TOBILLO + 0.9, 0.6)), (0.7, (1.8, TOBILLO, -0.4)),
           (1.15, (1.8, TOBILLO + 0.6, 1.4)), (L, D_PIE_I)])
    return m


def dos_paso_atras():
    """Un saltito atras sin bajar la guardia (0,6 s)."""
    L = 0.6
    m = Mov("dos_paso_atras", L, bucle=False)
    T = _torso(m, [(0.00,) + D_TORSO, (0.12, (-16.0, 6.0, 3.0), (2.0, 2.0, 0.0), 2.2, -0.8),
                   (0.34, (-16.0, 6.0, 3.0), (5.0, 3.0, 3.0), 2.0, -0.4), (L,) + D_TORSO])
    _dos(m, T, [(0.00,) + GUARDIA, (0.2, CM.M_GUARDIA[0], "pecho") + CM.M_GUARDIA[1:], (L,) + GUARDIA])
    _pies(m, [(0.0, D_PIE_D), (0.1, (-2.4, TOBILLO + 1.2, -3.4)), (0.3, (-2.4, TOBILLO, -3.0)), (L, D_PIE_D)],
          [(0.0, D_PIE_I), (0.14, (1.7, TOBILLO + 1.4, 1.2)), (0.34, (1.7, TOBILLO, 1.6)), (L, D_PIE_I)])
    return m


# ------------------------------------------------------------------ con el escudo: el salto

def salto():
    """El salto (con el escudo; 1,7 s): se agacha recogiendo la espada atras por encima del hombro y el escudo delante (0,42 s),
    salta hacia delante (de 0,42 a 0,86; la cadera sube 6 pixeles; se echa adelante 2,8 bloques) y cae con un tajo de arriba abajo
    (corta de 0,86 a 0,98), las rodillas dobladas; se levanta y vuelve a la guardia."""
    L = 1.7
    m = Mov("salto", L, bucle=False)
    G = P.G_TORSO
    T = P._torso(m, [(0.00,) + G,
                     (0.30, (-20.0, -8.0, -10.0), (14.0, 8.0, 6.0), 4.2, -0.8),
                     (0.42, (-22.0, -10.0, -12.0), (16.0, 8.0, 6.0), 4.6, -1.0),
                     (0.58, (-18.0, -8.0, -10.0), (-4.0, -3.0, -6.0), -5.0, 0.0),
                     (0.76, (-14.0, -6.0, -8.0), (0.0, -1.0, -4.0), -3.2, 0.4),
                     (0.90, (-2.0, 2.0, 4.0), (16.0, 10.0, 10.0), 4.8, 1.4),
                     (1.20, (0.0, 4.0, 6.0), (16.0, 10.0, 10.0), 4.6, 1.4),
                     (1.45, (-8.0, 2.0, 2.0), (9.0, 6.0, 6.0), 2.6, 0.4),
                     (L,) + G])
    arriba = (-0.2, 1.0, 0.0)
    P._mano(m, "d", T, [(0.00,) + P.GD,
                        (0.30, (-4.0, 26.8, -0.6), "tajo", -150.0, arriba, (-1.0, 0.3, -0.3)),
                        (0.76, (-3.8, 28.4, -0.8), "tajo", -165.0, arriba, (-1.0, 0.4, -0.3)),
                        (0.86, (-2.4, 25.0, 5.6), "tajo", -40.0, arriba, (-0.9, -0.3, -0.2)),
                        (0.94, (-1.2, 19.0, 8.0), "tajo", 30.0, arriba, (-0.7, -0.8, -0.1)),
                        (1.00, (-0.8, 19.5, 6.0), "tajo", 30.0, arriba, (-0.6, -0.9, -0.1)),
                        (1.20, (-0.9, 19.7, 6.0), "tajo", 30.0, arriba, (-0.6, -0.9, -0.1)),
                        (L,) + P.GD])
    _mano_i = [(0.00,) + P.GI,
               (0.42, (2.6, 20.6, 5.6), (0.05, 1.0, 0.1), (-0.85, -0.1, 0.5), (1.0, -0.4, -0.3)),
               (0.86, (4.2, 19.6, 3.2), (0.1, 1.0, -0.1), (-0.3, -0.3, 0.9), (1.0, -0.5, -0.4)),
               (1.20, (4.4, 19.2, 2.6), (0.1, 1.0, -0.1), (-0.3, -0.3, 0.9), (1.0, -0.5, -0.4)),
               (L,) + P.GI]
    P._mano(m, "i", T, _mano_i)
    # los pies: se agacha, despega, en el aire las piernas recogidas y cae con el izquierdo delante
    _pies(m, [(0.0, P.G_PIE_D), (0.42, (-2.4, TOBILLO, -2.6)), (0.56, (-2.4, TOBILLO + 7.0, -4.4)),
              (0.76, (-2.4, TOBILLO + 6.0, -3.6)), (0.88, (-2.4, TOBILLO, -4.8)), (1.3, (-2.4, TOBILLO, -4.8)),
              (1.5, (-2.3, TOBILLO + 0.8, -3.2)), (L, P.G_PIE_D)],
          [(0.0, P.G_PIE_I), (0.42, (1.7, TOBILLO, 2.2)), (0.56, (1.8, TOBILLO + 8.0, 3.4)), (0.76, (1.8, TOBILLO + 6.6, 5.0)),
           (0.88, (1.9, TOBILLO, 5.6)), (1.3, (1.9, TOBILLO, 5.6)), (1.55, (1.7, TOBILLO + 0.6, 3.6)), (L, P.G_PIE_I)])
    return m


def todas():
    return [dos_tajo(), dos_reves(), dos_golpe(), dos_estocada(), dos_tambaleo(), dos_tambaleo(True), dos_desviado(),
            dos_paso_atras(), salto()]


def puntas(m, n=60, largo=CM.MANDOBLE):
    """Lo mas bajo de la hoja (pixeles sobre el suelo: el agarre, la cruz y la punta) y cuando; para que no se meta en el suelo."""
    import caballero as K
    import hueco as H
    esq = K.esqueleto()
    rest = np.array([-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
    peor = (1e9, 0.0, None)
    for k in range(n + 1):
        t = m.largo * k / n
        pose = m.pose(t, esq)
        mundo = esq.mundo(pose)
        R = mundo["mano_d"][:3, :3]
        g = esq.punto(mundo, "mano_d", rest)
        for s in (0.0, 3.4, largo * 0.6, largo):
            y = (g + R @ np.array([0.0, 0.0, s]))[1]
            if y < peor[0]:
                peor = (float(y), t, s)
    return peor


ARMAS_HOJA = {"mandoble": (3.4, 22.4), "espada": (1.9, 18.4), "maza": (8.6, 15.6)}   # (como en combate/Armas.java)


def alcance_golpe(m, arma, combate, n=25):
    """Hasta donde llega un golpe: la mayor distancia (de centro a centro, bloques) a la que la hoja toca la caja del jugador
    (0,6 de ancho y 1,8 de alto, mas los 0,2 de Combate.HOJA por cada lado) si el otro no se mueve, con lo que se echa adelante;
    y cuando. Para elegir lo que alcanza cada uno (`CaballeroAcorazado.alcance`) y desde donde salta."""
    import caballero as K
    import hueco as H
    esq = K.esqueleto()
    rest = np.array([-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
    t0, t1 = combate["corta"]
    av = combate.get("avance") or ()
    d0, d1 = ARMAS_HOJA[arma]
    mejor = (-1.0, 0.0)
    for t in np.linspace(t0, t1, n):
        mundo = esq.mundo(m.pose(float(t), esq))
        R = mundo["mano_d"][:3, :3]
        g = esq.punto(mundo, "mano_d", rest)
        adelante = sum(av[k + 2] * min(1.0, max(0.0, (t - av[k]) / (av[k + 1] - av[k]))) for k in range(0, len(av), 3))
        for s_ in np.linspace(d0, d1, 30):
            x, y, z = (g + R @ np.array([0.0, 0.0, s_])) / 16.0
            if abs(x) <= 0.5 and -0.2 <= y <= 2.0 and z + adelante + 0.5 > mejor[0]:
                mejor = (float(z + adelante + 0.5), float(t))
    return mejor


def alcances():
    clips = {m.nombre: m for m in todas()}
    clips.update({m.nombre: m for m in P.todas()})
    combate = {**P.COMBATE, **COMBATE}
    for nombre, arma in (("dos_tajo", "mandoble"), ("dos_reves", "mandoble"), ("dos_golpe", "mandoble"),
                         ("dos_estocada", "mandoble"), ("salto", "espada"), ("salto", "maza"), ("tajo", "espada"),
                         ("reves", "espada"), ("estocada", "espada"), ("tajo", "maza"), ("reves", "maza")):
        d, t = alcance_golpe(clips[nombre], arma, combate[nombre])
        print("%-13s %-9s llega a %.2f (a los %.2f s)" % (nombre, arma, d, t))


if __name__ == "__main__":
    if "--alcance" in sys.argv:
        alcances()
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            CM.tira(m, carpeta, camaras=cams, con=("cimera",) if m.nombre == "salto" else ("almete", "capa"))
            print("vista", m.nombre, " le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in CM.alcance(m).items()})
