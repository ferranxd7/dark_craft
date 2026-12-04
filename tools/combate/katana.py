"""Lo que hace el caballero con la katana (parte 13a5; el formulario de los enemigos: "katanas", "unos movimientos que
flipas"): la guardia (seigan: la punta a la altura de los ojos del otro), llevarla al andar (baja y hacia atras, el filo
arriba), los tres ligeros seguidos (el tajo horizontal de derecha a izquierda, el reves que sube en diagonal y el corte
vertical con un paso), la carga del fuerte (jodan: en alto sobre el hombro derecho) y el fuerte (el kesa giri: en diagonal de
arriba abajo con todo el cuerpo y un paso largo) y el de correr (el tajo horizontal echandose encima). Mas deprisa que la
espada y con los tajos mas abiertos.

Ejes: los del cuerpo (pixeles): x a la izquierda, y arriba, z delante. La mano (`Mov.arma`): donde va el agarre, hacia donde la
hoja, hacia donde el filo (lo que va delante en el tajo) y hacia donde el codo.
"""
import math

import numpy as np

from movimientos import Mov, pies_quietos
from espada import _torso, _brazo_izq, _pies, PIE_D, PIE_I
import defensa as D

GUARDIA_MANO = (-4.6, 16.4, 5.0)
GUARDIA_HOJA = (0.14, 0.26, 1.0)
GUARDIA_FILO = (0.0, -1.0, 0.25)
GUARDIA_CODO = (-0.6, -1.0, -0.4)
TORSO_G = ((-12, -4, -2), (3, 1, -1), 1.0, 0.0)

# en guardia (bloqueando): la hoja casi de pie delante del lado derecho, la punta arriba y algo a la izquierda, el filo fuera
GUARDIA = D.Guardia("katana", (-2.6, 19.0, 7.0), (0.35, 0.9, 0.2), (0.0, -0.25, 1.0), (-1.0, -0.6, -0.2),
                    GUARDIA_MANO, GUARDIA_HOJA, GUARDIA_FILO, GUARDIA_CODO)

COMBATE = {"katana_ligero_1": {"corta": (0.12, 0.27), "avance": (0.10, 0.26, 0.40), "combo": (0.20, 0.40), "rodar": (0.27,)},
           "katana_ligero_2": {"corta": (0.12, 0.27), "avance": (0.10, 0.26, 0.35), "combo": (0.20, 0.40), "rodar": (0.27,)},
           "katana_ligero_3": {"corta": (0.17, 0.33), "avance": (0.14, 0.30, 0.65), "combo": (0.30, 0.55), "rodar": (0.33,)},
           "katana_pesado_carga": {"rodar": (0.0,), "hiper": (0.0, 99.0)},
           "katana_pesado": {"corta": (0.06, 0.24), "avance": (0.05, 0.22, 0.75), "combo": (0.40, 0.70), "rodar": (0.26,),
                             "hiper": (0.0, 0.22)},
           "katana_corriendo": {"corta": (0.16, 0.32), "avance": (0.00, 0.32, 1.50), "combo": (0.36, 0.58),
                                "rodar": (0.34,)}}


def guardia():
    """Quieta en seigan: los pies abiertos (el izquierdo delante), la katana delante con la punta arriba, el brazo izquierdo
    junto al cuerpo, respirando."""
    T = 3.0
    m = Mov("katana_guardia", T)
    m.espada = True
    m.giro_f("cadera", lambda t: (3.0, -12.0 + 1.0 * math.sin(2 * math.pi * t / T), 0.8 * math.sin(2 * math.pi * t / T)))
    m.mover("cadera", *[(k * T / 12, (0.0, -1.0 - 0.15 * math.cos(2 * math.pi * k / 12), 0.0)) for k in range(13)])
    m.giro_f("cintura", lambda t: (1.0, -4.0, -0.6 * math.sin(2 * math.pi * t / T)))
    m.giro_f("pecho", lambda t: (-1.0 + 1.3 * math.sin(2 * math.pi * 2 * t / T), -2.0, 0.0))
    m.giro_f("cabeza", lambda t: (-3.0, 17.0 + 1.5 * math.sin(2 * math.pi * t / T + 1.0), 0.0))
    _brazo_izq(m, [(0, (-18.0, -8.0, 10.0), 34.0)])
    sube = lambda t: 0.25 * math.sin(2 * math.pi * 2 * t / T - 0.4)  # noqa: E731
    m.arma("d", lambda t: np.array(GUARDIA_MANO) + (0.0, sube(t), 0.0), GUARDIA_HOJA, GUARDIA_FILO, GUARDIA_CODO)
    return pies_quietos(m, ancho=2.4, delante_i=2.0, delante_d=-1.6, abre=12.0)


def llevar():
    """Al andar o correr: baja junto a la cadera, la hoja hacia atras y abajo y el filo arriba."""
    m = Mov("katana_llevar", 1.0, bucle=False)
    m.espada = True
    m.arma("d", (-6.5, 13.8, 1.2), (-0.1, -0.42, -0.9), (0.0, 0.9, -0.4), (-0.7, -0.3, -0.6))
    return m


def _g(t):
    return (t, TORSO_G[0], TORSO_G[1], TORSO_G[2], TORSO_G[3])


def ligero_1():
    """El primero: el tajo horizontal de derecha a izquierda, a la altura del pecho, abierto y deprisa."""
    L = 0.7
    m = Mov("katana_ligero_1", L, bucle=False)
    m.espada = True
    _torso(m, [_g(0.0),
               (0.10, (-18, -18, -24), (2, 0, -2), 1.3, -0.3),
               (0.17, (-4, 0, 4), (4, 3, 4), 1.6, 0.8),
               (0.24, (10, 14, 20), (5, 4, 5), 1.8, 1.2),
               (0.36, (12, 18, 24), (4, 3, 4), 1.7, 1.2),
               (0.55, (-6, 0, 4), (3, 2, 1), 1.2, 0.5),
               _g(0.70)])
    m.arma("d", [(0.00, GUARDIA_MANO), (0.10, (-8.4, 19.5, 2.0)), (0.17, (-2.0, 19.0, 9.0)), (0.24, (4.0, 18.5, 7.0)),
                 (0.36, (5.5, 17.5, 3.5)), (0.55, (-1.0, 16.5, 6.0)), (0.70, GUARDIA_MANO)],
          [(0.00, GUARDIA_HOJA), (0.10, (-0.9, 0.12, -0.3)), (0.17, (0.0, 0.05, 1.0)), (0.24, (0.95, 0.0, 0.3)),
           (0.36, (0.8, -0.2, -0.55)), (0.55, (0.1, 0.1, 1.0)), (0.70, GUARDIA_HOJA)],
          [(0.00, GUARDIA_FILO), (0.10, (0.0, 0.0, 1.0)), (0.17, (1.0, 0.0, 0.0)), (0.24, (0.0, 0.0, -1.0)),
           (0.36, (-0.5, 0.0, -0.8)), (0.55, (0.0, -1.0, 0.0)), (0.70, GUARDIA_FILO)],
          [(0.00, GUARDIA_CODO), (0.10, (-1.0, 0.1, -0.5)), (0.17, (-1.0, -0.5, -0.3)), (0.24, (-0.3, -1.0, -0.2)),
           (0.36, (-0.2, -1.0, 0.0)), (0.70, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (-18.0, -8.0, 10.0), 34.0), (0.10, (-26.0, -10.0, 16.0), 46.0), (0.24, (12.0, 6.0, 20.0), 24.0),
                   (0.36, (14.0, 6.0, 18.0), 24.0), (0.70, (-18.0, -8.0, 10.0), 34.0)])
    _pies(m, [(0.0, (-2.4, 0.0, -1.6)), (0.12, (-2.4, 0.0, -1.6)), (0.22, (-2.4, 0.0, -0.4)), (0.7, (-2.4, 0.0, -1.6))],
          [(0.0, (2.4, 0.0, 2.0)), (0.7, (2.4, 0.0, 2.0))])
    return m


def ligero_2():
    """El segundo: el reves que sube en diagonal, de abajo a la izquierda a arriba a la derecha."""
    L = 0.7
    m = Mov("katana_ligero_2", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (12, 18, 24), (4, 3, 4), 1.7, 1.2),
               (0.10, (14, 20, 28), (8, 6, 6), 2.2, 1.0),
               (0.17, (2, 4, 4), (4, 3, 2), 1.6, 1.2),
               (0.24, (-12, -14, -18), (-1, -2, -4), 1.2, 1.4),
               (0.36, (-14, -16, -22), (0, -1, -3), 1.1, 1.2),
               (0.55, (-14, -8, -6), (2, 1, 0), 1.1, 0.5),
               _g(0.70)])
    m.arma("d", [(0.00, (5.5, 17.5, 3.5)), (0.10, (4.5, 12.5, 4.0)), (0.17, (0.0, 15.5, 9.0)), (0.24, (-6.5, 22.5, 6.0)),
                 (0.36, (-8.0, 24.0, 2.5)), (0.55, (-3.0, 18.0, 6.0)), (0.70, GUARDIA_MANO)],
          [(0.00, (0.8, -0.2, -0.55)), (0.10, (0.6, -0.7, -0.3)), (0.17, (-0.2, 0.4, 0.9)), (0.24, (-0.6, 0.75, 0.25)),
           (0.36, (-0.5, 0.6, -0.6)), (0.55, (0.0, 0.3, 0.95)), (0.70, GUARDIA_HOJA)],
          [(0.00, (-0.5, 0.0, -0.8)), (0.10, (0.0, 0.6, 0.8)), (0.17, (-0.5, 0.6, 0.0)), (0.24, (-0.6, 0.3, -0.7)),
           (0.36, (0.0, 0.6, -0.8)), (0.55, (0.0, -1.0, 0.3)), (0.70, GUARDIA_FILO)],
          [(0.00, (-0.2, -1.0, 0.0)), (0.10, (-0.4, -1.0, -0.4)), (0.17, (-0.8, -0.6, -0.3)), (0.24, (-1.0, -0.3, -0.4)),
           (0.36, (-1.0, 0.0, -0.6)), (0.70, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (14.0, 6.0, 18.0), 24.0), (0.10, (6.0, 4.0, 14.0), 30.0), (0.24, (-30.0, -12.0, 18.0), 44.0),
                   (0.36, (-26.0, -10.0, 16.0), 40.0), (0.70, (-18.0, -8.0, 10.0), 34.0)])
    _pies(m, [(0.0, (-2.4, 0.0, -0.4)), (0.3, (-2.4, 0.0, -0.4)), (0.55, (-2.4, 0.0, -1.6)), (0.7, (-2.4, 0.0, -1.6))],
          [(0.0, (2.4, 0.0, 2.0)), (0.7, (2.4, 0.0, 2.0))])
    return m


def ligero_3():
    """El tercero: el corte vertical (shomen) con un paso: la katana sube por encima de la cabeza y baja recta hasta la cintura."""
    L = 0.85
    m = Mov("katana_ligero_3", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (-14, -16, -22), (0, -1, -3), 1.1, 1.2),
               (0.12, (-6, -6, -6), (-4, -4, -6), 1.0, 0.2),
               (0.20, (-2, 0, 2), (6, 6, 8), 1.8, 1.6),
               (0.27, (0, 2, 4), (12, 10, 10), 2.6, 2.6),
               (0.40, (0, 2, 4), (12, 10, 10), 2.6, 2.6),
               (0.65, (-6, 0, 2), (5, 3, 2), 1.6, 1.2),
               _g(0.85)])
    m.arma("d", [(0.00, (-8.0, 24.0, 2.5)), (0.12, (-3.0, 30.0, 1.0)), (0.20, (-1.5, 24.0, 8.0)), (0.27, (-1.5, 15.5, 10.0)),
                 (0.40, (-1.0, 12.5, 8.0)), (0.65, (-3.0, 15.0, 6.0)), (0.85, GUARDIA_MANO)],
          [(0.00, (-0.5, 0.6, -0.6)), (0.12, (0.0, 0.5, -0.85)), (0.20, (0.0, 0.6, 0.8)), (0.27, (0.0, -0.45, 0.89)),
           (0.40, (0.0, -0.7, 0.7)), (0.65, (0.05, 0.0, 1.0)), (0.85, GUARDIA_HOJA)],
          [(0.00, (0.0, 0.6, -0.8)), (0.12, (0.0, 0.6, 0.8)), (0.20, (0.0, -0.8, 0.6)), (0.27, (0.0, -0.89, -0.45)),
           (0.40, (0.0, -0.7, -0.7)), (0.65, (0.0, -1.0, 0.0)), (0.85, GUARDIA_FILO)],
          [(0.00, (-1.0, 0.0, -0.6)), (0.12, (-1.0, 0.3, -0.4)), (0.20, (-0.8, -0.4, -0.2)), (0.27, (-0.5, -1.0, 0.0)),
           (0.85, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (-26.0, -10.0, 16.0), 40.0), (0.12, (-120.0, -10.0, -6.0), 50.0), (0.27, (-30.0, 0.0, 14.0), 30.0),
                   (0.40, (-20.0, 0.0, 14.0), 30.0), (0.85, (-18.0, -8.0, 10.0), 34.0)])
    _pies(m, [(0.0, (-2.4, 0.0, -1.6)), (0.14, (-2.4, 0.0, -1.6)), (0.20, (-2.5, 1.6, 1.2)), (0.26, (-2.5, 0.0, 4.4)),
              (0.6, (-2.5, 0.0, 4.4)), (0.72, (-2.4, 1.2, 1.4)), (0.85, (-2.4, 0.0, -1.6))],
          [(0.0, (2.4, 0.0, 2.0)), (0.85, (2.4, 0.0, 2.0))])
    return m


def pesado_carga():
    """Cargando el fuerte (jodan): la katana en alto sobre el hombro derecho, la punta hacia atras y arriba, el codo
    izquierdo alto; temblando un poco."""
    T = 1.2
    m = Mov("katana_pesado_carga", T)
    m.espada = True
    m.giro_f("cadera", lambda t: (-2.0, -18.0, 0.0))
    m.mover("cadera", (0, (0.0, -1.6, -0.6)), (T, (0.0, -1.6, -0.6)))
    m.giro_f("cintura", lambda t: (-3.0, -10.0, 0.0))
    m.giro_f("pecho", lambda t: (-6.0 + 0.6 * math.sin(2 * math.pi * 6 * t / T), -10.0, 0.0))
    m.giro_f("cabeza", lambda t: (8.0, 34.0, 0.0))
    m.arma("d", lambda t: np.array((-4.5, 28.5 + 0.2 * math.sin(2 * math.pi * 5 * t / T), 1.0)), (0.1, 0.55, -0.83),
           (0.0, 0.83, 0.55), (-1.0, 0.1, -0.4))
    _brazo_izq(m, [(0, (-140.0, -10.0, -12.0), 60.0), (T, (-140.0, -10.0, -12.0), 60.0)])
    return pies_quietos(m, ancho=2.6, delante_i=2.8, delante_d=-2.2, abre=14.0)


def pesado():
    """El fuerte (kesa giri): de la carga, el corte en diagonal de arriba a la derecha a abajo a la izquierda con todo el
    cuerpo y un paso largo; se queda un instante abajo y vuelve."""
    L = 1.0
    m = Mov("katana_pesado", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (-18, -10, -10), (-2, -3, -6), 1.6, -0.6),
               (0.06, (-12, -6, -6), (2, 2, 4), 2.0, 0.6),
               (0.14, (2, 6, 10), (10, 10, 10), 2.8, 2.2),
               (0.22, (12, 16, 20), (14, 12, 10), 3.4, 3.0),
               (0.45, (12, 16, 20), (14, 12, 10), 3.4, 3.0),
               (0.75, (-4, 0, 4), (6, 4, 3), 2.0, 1.4),
               _g(1.0)])
    m.arma("d", [(0.00, (-4.5, 28.5, 1.0)), (0.06, (-6.0, 27.0, 5.0)), (0.14, (-1.0, 19.0, 10.0)), (0.22, (4.0, 13.0, 8.0)),
                 (0.45, (4.5, 12.5, 6.0)), (0.75, (-2.0, 15.0, 6.0)), (1.0, GUARDIA_MANO)],
          [(0.00, (0.1, 0.55, -0.83)), (0.06, (-0.5, 0.7, 0.5)), (0.14, (0.4, -0.2, 0.9)), (0.22, (0.8, -0.5, 0.3)),
           (0.45, (0.75, -0.55, 0.3)), (0.75, (0.1, 0.0, 1.0)), (1.0, GUARDIA_HOJA)],
          [(0.00, (0.0, 0.83, 0.55)), (0.06, (0.5, 0.2, 0.84)), (0.14, (0.6, -0.7, -0.1)), (0.22, (0.3, -0.5, -0.8)),
           (0.45, (0.3, -0.5, -0.8)), (0.75, (0.0, -1.0, 0.0)), (1.0, GUARDIA_FILO)],
          [(0.00, (-1.0, 0.1, -0.4)), (0.06, (-1.0, -0.2, -0.3)), (0.14, (-0.6, -1.0, -0.2)), (0.22, (-0.2, -1.0, 0.0)),
           (1.0, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (-140.0, -10.0, -12.0), 60.0), (0.08, (-70.0, 0.0, 8.0), 40.0), (0.22, (16.0, 6.0, 22.0), 24.0),
                   (0.45, (16.0, 6.0, 22.0), 24.0), (1.0, (-18.0, -8.0, 10.0), 34.0)])
    _pies(m, [(0.0, (-2.6, 0.0, -2.2)), (0.06, (-2.6, 0.0, -2.2)), (0.12, (-2.6, 1.6, 1.0)), (0.17, (-2.6, 0.0, 4.6)),
              (0.7, (-2.6, 0.0, 4.6)), (0.84, (-2.5, 1.2, 1.0)), (1.0, (-2.4, 0.0, -1.6))],
          [(0.0, (2.6, 0.0, 2.8)), (1.0, (2.4, 0.0, 2.0))])
    return m


def corriendo():
    """Corriendo: el tajo horizontal echandose encima del otro, con el cuerpo bajo, y frena con un paso."""
    L = 0.8
    m = Mov("katana_corriendo", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (-4, -4, -6), (14, 8, 6), 1.4, 1.0),
               (0.12, (-18, -18, -26), (10, 4, 0), 2.0, 0.6),
               (0.22, (-2, 2, 6), (12, 8, 8), 2.6, 2.0),
               (0.30, (12, 16, 22), (12, 9, 8), 3.0, 2.8),
               (0.42, (14, 18, 24), (10, 8, 6), 2.8, 2.8),
               _g(0.80)])
    m.arma("d", [(0.00, (-6.5, 13.8, 1.2)), (0.12, (-9.0, 18.5, 0.5)), (0.22, (-2.0, 17.5, 10.0)), (0.30, (4.5, 17.0, 7.0)),
                 (0.42, (5.5, 16.0, 3.0)), (0.80, GUARDIA_MANO)],
          [(0.00, (-0.1, -0.42, -0.9)), (0.12, (-0.9, 0.0, -0.4)), (0.22, (0.05, 0.0, 1.0)), (0.30, (0.95, -0.05, 0.3)),
           (0.42, (0.8, -0.25, -0.5)), (0.80, GUARDIA_HOJA)],
          [(0.00, (0.0, 0.9, -0.4)), (0.12, (0.0, 0.0, 1.0)), (0.22, (1.0, 0.0, 0.0)), (0.30, (0.0, 0.0, -1.0)),
           (0.42, (-0.5, 0.0, -0.8)), (0.80, GUARDIA_FILO)],
          [(0.00, (-0.7, -0.3, -0.6)), (0.12, (-1.0, 0.1, -0.5)), (0.22, (-1.0, -0.5, -0.3)), (0.30, (-0.3, -1.0, -0.2)),
           (0.80, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (-30.0, -8.0, 8.0), 60.0), (0.12, (-30.0, -10.0, 18.0), 50.0), (0.30, (16.0, 6.0, 20.0), 24.0),
                   (0.80, (-18.0, -8.0, 10.0), 34.0)])
    _pies(m, [(0.0, (-2.3, 0.0, 2.4)), (0.16, (-2.4, 1.8, 3.0)), (0.26, (-2.4, 0.0, 5.0)), (0.6, (-2.4, 0.0, 5.0)),
              (0.72, (-2.3, 1.2, 1.5)), (0.80, (-2.4, 0.0, -1.6))],
          [(0.0, (2.3, 1.5, -3.0)), (0.14, (2.3, 0.0, -1.0)), (0.80, (2.4, 0.0, 2.0))])
    return m


def todas():
    return [guardia(), llevar(), ligero_1(), ligero_2(), ligero_3(), pesado_carga(), pesado(), corriendo()]
