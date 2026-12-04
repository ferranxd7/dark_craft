"""Lo que hace el caballero con la daga (parte 13a5; el formulario de los enemigos: "dagas"): la guardia baja (la daga
delante, el brazo izquierdo arriba para cubrirse), llevarla, los tres ligeros (la punalada recta, el tajo corto de derecha a
izquierda y la punalada larga echandose encima), la carga del fuerte (la daga atras junto al hombro) y el fuerte (la
punalada con todo el cuerpo) y el de correr (la punalada saltando). Muy deprisa, de cerca.

Ejes: los del cuerpo (pixeles): x a la izquierda, y arriba, z delante.
"""
import math

import numpy as np

from movimientos import Mov, pies_quietos
from espada import _torso, _brazo_izq, _pies
import defensa as D

GUARDIA_MANO = (-4.2, 15.6, 6.2)
GUARDIA_HOJA = (0.1, 0.18, 1.0)
GUARDIA_FILO = (0.0, -1.0, 0.2)
GUARDIA_CODO = (-0.6, -1.0, -0.4)
TORSO_G = ((-16, -6, -4), (6, 3, 2), 1.6, 0.4)
BRAZO_I_G = ((-48.0, -14.0, 14.0), 72.0)

# en guardia (bloqueando): la daga cruzada delante del pecho, la punta a la izquierda
GUARDIA = D.Guardia("daga", (-2.4, 19.4, 6.4), (0.92, 0.3, 0.25), (0.0, 0.2, 1.0), (-1.0, -0.6, -0.2),
                    GUARDIA_MANO, GUARDIA_HOJA, GUARDIA_FILO, GUARDIA_CODO, brazo_i=((-70.0, -24.0, -4.0), 96.0),
                    empuje=(-0.3, 1.0, -2.4))

COMBATE = {"daga_ligero_1": {"corta": (0.09, 0.18), "avance": (0.07, 0.17, 0.35), "combo": (0.14, 0.28), "rodar": (0.18,)},
           "daga_ligero_2": {"corta": (0.08, 0.20), "avance": (0.07, 0.20, 0.30), "combo": (0.16, 0.32), "rodar": (0.20,)},
           "daga_ligero_3": {"corta": (0.12, 0.24), "avance": (0.08, 0.24, 0.80), "combo": (0.22, 0.40), "rodar": (0.24,)},
           "daga_pesado_carga": {"rodar": (0.0,), "hiper": (0.0, 99.0)},
           "daga_pesado": {"corta": (0.04, 0.16), "avance": (0.03, 0.16, 0.70), "combo": (0.28, 0.50), "rodar": (0.20,),
                           "hiper": (0.0, 0.16)},
           "daga_corriendo": {"corta": (0.14, 0.28), "avance": (0.00, 0.28, 1.40), "combo": (0.30, 0.48), "rodar": (0.28,)}}


def _g(t):
    return (t, TORSO_G[0], TORSO_G[1], TORSO_G[2], TORSO_G[3])


def guardia():
    """Quieta: agachado un poco, la daga delante y baja, el brazo izquierdo arriba para cubrirse, moviendose."""
    T = 2.4
    m = Mov("daga_guardia", T)
    m.espada = True
    m.giro_f("cadera", lambda t: (6.0, -16.0 + 1.5 * math.sin(2 * math.pi * t / T), 1.0 * math.sin(2 * math.pi * t / T)))
    m.mover("cadera", *[(k * T / 12, (0.0, -1.6 - 0.2 * math.cos(2 * math.pi * k / 12), 0.4)) for k in range(13)])
    m.giro_f("cintura", lambda t: (3.0, -6.0, -0.8 * math.sin(2 * math.pi * t / T)))
    m.giro_f("pecho", lambda t: (2.0 + 1.3 * math.sin(2 * math.pi * 2 * t / T), -4.0, 0.0))
    m.giro_f("cabeza", lambda t: (-8.0, 24.0 + 2.0 * math.sin(2 * math.pi * t / T + 1.0), 0.0))
    _brazo_izq(m, [(0, BRAZO_I_G[0], BRAZO_I_G[1])])
    sube = lambda t: 0.3 * math.sin(2 * math.pi * 2 * t / T - 0.4)  # noqa: E731
    m.arma("d", lambda t: np.array(GUARDIA_MANO) + (0.0, sube(t), 0.0), GUARDIA_HOJA, GUARDIA_FILO, GUARDIA_CODO)
    return pies_quietos(m, ancho=2.4, delante_i=2.0, delante_d=-1.6, abre=14.0)


def llevar():
    """Al andar: la daga junto a la cadera, la punta hacia delante y abajo."""
    m = Mov("daga_llevar", 1.0, bucle=False)
    m.espada = True
    m.arma("d", (-6.6, 13.6, 1.8), (0.0, -0.55, 0.84), (0.0, -0.84, -0.55), (-0.7, -0.3, -0.6))
    return m


def ligero_1():
    """La punalada recta: recoge un poco y la mete al frente, a la altura del pecho."""
    L = 0.45
    m = Mov("daga_ligero_1", L, bucle=False)
    m.espada = True
    _torso(m, [_g(0.0), (0.07, (-20, -10, -10), (4, 2, 0), 1.6, -0.2), (0.13, (0, 6, 10), (8, 6, 6), 2.0, 1.4),
               (0.25, (2, 8, 12), (8, 6, 6), 2.0, 1.4), _g(0.45)])
    m.arma("d", [(0.00, GUARDIA_MANO), (0.07, (-5.5, 16.5, 2.0)), (0.13, (-2.4, 18.2, 11.0)), (0.25, (-2.4, 18.0, 10.6)),
                 (0.45, GUARDIA_MANO)],
          [(0.00, GUARDIA_HOJA), (0.07, (0.05, 0.1, 1.0)), (0.13, (0.05, 0.02, 1.0)), (0.25, (0.05, 0.0, 1.0)),
           (0.45, GUARDIA_HOJA)],
          [(0.00, GUARDIA_FILO), (0.45, GUARDIA_FILO)],
          [(0.00, GUARDIA_CODO), (0.07, (-0.8, -0.5, -0.6)), (0.13, (-0.5, -1.0, 0.0)), (0.45, GUARDIA_CODO)])
    _brazo_izq(m, [(0.0, BRAZO_I_G[0], BRAZO_I_G[1]), (0.13, (-40.0, -10.0, 22.0), 60.0), (0.45, BRAZO_I_G[0], BRAZO_I_G[1])])
    _pies(m, [(0.0, (-2.4, 0.0, -1.6)), (0.07, (-2.4, 0.0, -1.6)), (0.13, (-2.4, 0.0, -0.6)), (0.45, (-2.4, 0.0, -1.6))],
          [(0.0, (2.4, 0.0, 2.0)), (0.45, (2.4, 0.0, 2.0))])
    return m


def ligero_2():
    """El tajo corto de derecha a izquierda, de vuelta de la punalada."""
    L = 0.5
    m = Mov("daga_ligero_2", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (2, 8, 12), (8, 6, 6), 2.0, 1.4), (0.07, (-14, -14, -18), (5, 3, 2), 1.8, 0.6),
               (0.14, (6, 10, 14), (7, 5, 5), 2.0, 1.2), (0.22, (12, 16, 20), (6, 4, 4), 2.0, 1.2), _g(0.50)])
    m.arma("d", [(0.00, (-2.4, 18.0, 10.6)), (0.07, (-8.0, 18.5, 4.0)), (0.14, (-1.0, 18.0, 9.5)), (0.22, (4.5, 17.5, 6.5)),
                 (0.50, GUARDIA_MANO)],
          [(0.00, (0.05, 0.0, 1.0)), (0.07, (-0.85, 0.1, 0.5)), (0.14, (0.1, 0.0, 1.0)), (0.22, (0.9, 0.0, 0.4)),
           (0.50, GUARDIA_HOJA)],
          [(0.00, GUARDIA_FILO), (0.07, (0.5, 0.0, 0.85)), (0.14, (1.0, 0.0, 0.0)), (0.22, (0.3, 0.0, -0.95)),
           (0.50, GUARDIA_FILO)],
          [(0.00, (-0.5, -1.0, 0.0)), (0.07, (-1.0, 0.0, -0.5)), (0.14, (-0.8, -0.6, -0.2)), (0.22, (-0.2, -1.0, 0.0)),
           (0.50, GUARDIA_CODO)])
    _brazo_izq(m, [(0.0, (-40.0, -10.0, 22.0), 60.0), (0.14, BRAZO_I_G[0], BRAZO_I_G[1]), (0.5, BRAZO_I_G[0], BRAZO_I_G[1])])
    _pies(m, [(0.0, (-2.4, 0.0, -0.6)), (0.3, (-2.4, 0.0, -0.6)), (0.5, (-2.4, 0.0, -1.6))],
          [(0.0, (2.4, 0.0, 2.0)), (0.5, (2.4, 0.0, 2.0))])
    return m


def ligero_3():
    """La punalada larga: se echa encima con un paso y la mete hasta el fondo."""
    L = 0.6
    m = Mov("daga_ligero_3", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (12, 16, 20), (6, 4, 4), 2.0, 1.2), (0.08, (-22, -14, -16), (6, 3, 0), 2.2, -0.4),
               (0.16, (0, 8, 12), (12, 9, 8), 3.0, 2.8), (0.30, (2, 8, 12), (12, 9, 8), 3.0, 2.8), _g(0.60)])
    m.arma("d", [(0.00, (4.5, 17.5, 6.5)), (0.08, (-6.0, 16.0, 0.5)), (0.16, (-2.2, 17.4, 12.0)), (0.30, (-2.2, 17.2, 11.6)),
                 (0.60, GUARDIA_MANO)],
          [(0.00, (0.9, 0.0, 0.4)), (0.08, (0.05, 0.15, 1.0)), (0.16, (0.05, -0.05, 1.0)), (0.30, (0.05, -0.05, 1.0)),
           (0.60, GUARDIA_HOJA)],
          [(0.00, GUARDIA_FILO), (0.60, GUARDIA_FILO)],
          [(0.00, (-0.2, -1.0, 0.0)), (0.08, (-0.9, -0.4, -0.6)), (0.16, (-0.5, -1.0, 0.0)), (0.60, GUARDIA_CODO)])
    _brazo_izq(m, [(0.0, BRAZO_I_G[0], BRAZO_I_G[1]), (0.16, (-20.0, -6.0, 26.0), 40.0), (0.30, (-20.0, -6.0, 26.0), 40.0),
                   (0.60, BRAZO_I_G[0], BRAZO_I_G[1])])
    _pies(m, [(0.0, (-2.4, 0.0, -1.6)), (0.08, (-2.4, 0.0, -1.6)), (0.12, (-2.5, 1.4, 1.0)), (0.16, (-2.5, 0.0, 4.0)),
              (0.42, (-2.5, 0.0, 4.0)), (0.52, (-2.4, 1.0, 1.0)), (0.60, (-2.4, 0.0, -1.6))],
          [(0.0, (2.4, 0.0, 2.0)), (0.60, (2.4, 0.0, 2.0))])
    return m


def pesado_carga():
    """Cargando: la daga atras junto al hombro derecho, la punta al frente, el brazo izquierdo apuntando al otro."""
    T = 1.2
    m = Mov("daga_pesado_carga", T)
    m.espada = True
    m.giro_f("cadera", lambda t: (4.0, -22.0, 0.0))
    m.mover("cadera", (0, (0.0, -2.0, -0.4)), (T, (0.0, -2.0, -0.4)))
    m.giro_f("cintura", lambda t: (2.0, -12.0, 0.0))
    m.giro_f("pecho", lambda t: (0.0 + 0.6 * math.sin(2 * math.pi * 6 * t / T), -12.0, 0.0))
    m.giro_f("cabeza", lambda t: (-4.0, 40.0, 0.0))
    m.arma("d", lambda t: np.array((-6.6, 21.5 + 0.15 * math.sin(2 * math.pi * 5 * t / T), -1.2)), (0.05, -0.08, 1.0),
           (0.0, -1.0, -0.05), (-1.0, -0.2, -0.6))
    _brazo_izq(m, [(0, (-80.0, -20.0, 10.0), 10.0), (T, (-80.0, -20.0, 10.0), 10.0)])
    return pies_quietos(m, ancho=2.6, delante_i=2.6, delante_d=-2.2, abre=14.0)


def pesado():
    """El fuerte: la punalada con todo el cuerpo, un paso largo, y se queda un instante dentro."""
    L = 0.7
    m = Mov("daga_pesado", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (-22, -12, -12), (2, 1, 0), 2.0, -0.4), (0.05, (-14, -6, -6), (6, 4, 4), 2.4, 0.6),
               (0.12, (2, 10, 14), (14, 10, 8), 3.2, 3.0), (0.30, (2, 10, 14), (14, 10, 8), 3.2, 3.0), _g(0.70)])
    m.arma("d", [(0.00, (-6.6, 21.5, -1.2)), (0.05, (-5.0, 20.5, 4.0)), (0.12, (-2.0, 18.0, 12.4)), (0.30, (-2.0, 17.8, 12.0)),
                 (0.70, GUARDIA_MANO)],
          [(0.00, (0.05, -0.08, 1.0)), (0.12, (0.05, -0.08, 1.0)), (0.30, (0.05, -0.1, 1.0)), (0.70, GUARDIA_HOJA)],
          [(0.00, (0.0, -1.0, -0.05)), (0.70, GUARDIA_FILO)],
          [(0.00, (-1.0, -0.2, -0.6)), (0.12, (-0.5, -1.0, 0.0)), (0.70, GUARDIA_CODO)])
    _brazo_izq(m, [(0.0, (-80.0, -20.0, 10.0), 10.0), (0.12, (10.0, 0.0, 22.0), 26.0), (0.30, (10.0, 0.0, 22.0), 26.0),
                   (0.70, BRAZO_I_G[0], BRAZO_I_G[1])])
    _pies(m, [(0.0, (-2.6, 0.0, -2.2)), (0.04, (-2.6, 0.0, -2.2)), (0.08, (-2.6, 1.4, 1.0)), (0.12, (-2.6, 0.0, 4.6)),
              (0.5, (-2.6, 0.0, 4.6)), (0.6, (-2.5, 1.0, 1.0)), (0.70, (-2.4, 0.0, -1.6))],
          [(0.0, (2.6, 0.0, 2.6)), (0.70, (2.4, 0.0, 2.0))])
    return m


def corriendo():
    """Corriendo: salta encima del otro con la punalada."""
    L = 0.65
    m = Mov("daga_corriendo", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (-4, -4, -6), (14, 8, 6), 1.4, 1.0), (0.10, (-18, -10, -12), (10, 4, 2), 1.6, 0.2),
               (0.20, (0, 8, 12), (14, 10, 8), 3.0, 3.0), (0.32, (2, 8, 12), (14, 10, 8), 3.0, 3.0), _g(0.65)])
    m.arma("d", [(0.00, (-6.6, 13.6, 1.8)), (0.10, (-6.4, 17.5, 0.5)), (0.20, (-2.2, 17.6, 12.0)), (0.32, (-2.2, 17.4, 11.8)),
                 (0.65, GUARDIA_MANO)],
          [(0.00, (0.0, -0.55, 0.84)), (0.10, (0.05, 0.1, 1.0)), (0.20, (0.05, -0.04, 1.0)), (0.65, GUARDIA_HOJA)],
          [(0.00, (0.0, -0.84, -0.55)), (0.10, GUARDIA_FILO), (0.65, GUARDIA_FILO)],
          [(0.00, (-0.7, -0.3, -0.6)), (0.10, (-0.9, -0.4, -0.6)), (0.20, (-0.5, -1.0, 0.0)), (0.65, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (-30.0, -8.0, 8.0), 60.0), (0.20, (-10.0, -6.0, 26.0), 40.0), (0.65, BRAZO_I_G[0], BRAZO_I_G[1])])
    _pies(m, [(0.0, (-2.3, 0.0, 2.4)), (0.12, (-2.4, 1.8, 3.0)), (0.20, (-2.4, 0.0, 5.0)), (0.48, (-2.4, 0.0, 5.0)),
              (0.58, (-2.3, 1.2, 1.5)), (0.65, (-2.4, 0.0, -1.6))],
          [(0.0, (2.3, 1.5, -3.0)), (0.12, (2.3, 0.0, -1.0)), (0.65, (2.4, 0.0, 2.0))])
    return m


def todas():
    return [guardia(), llevar(), ligero_1(), ligero_2(), ligero_3(), pesado_carga(), pesado(), corriendo()]
