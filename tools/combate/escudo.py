"""El escudo en el brazo izquierdo (parte 13a5c; el formulario de los enemigos: "escudos", "bloquear y parar"): llevarlo (el
antebrazo delante, el escudo de canto a la izquierda), en guardia (el antebrazo atravesado delante del pecho, la cara del escudo al
frente), el golpe parado con el escudo y el desvio (parar en el momento justo: el escudo sale hacia fuera apartando el golpe).
Solo el brazo izquierdo (y algo el pecho): el juego deja el derecho con lo suyo (el arma).

La mano del escudo: su +z, hacia donde va lo de arriba del escudo; su -y (el "filo"), del codo a la mano; la cara del escudo, su +x.
En los ejes del pecho (`marco="pecho"`).
"""
import math

import numpy as np

from movimientos import Mov

LLEVAR = ((6.0, 15.2, 3.6), (0.0, 1.0, 0.05), (0.0, -0.2, 1.0), (0.4, -0.9, -0.3))
GUARDIA = ((1.0, 20.2, 6.0), (0.05, 1.0, 0.15), (-1.0, 0.0, 0.15), (1.0, -0.4, -0.3))

COMBATE = {"escudo_bloquear_golpe": {"avance": (0.0, 0.12, -0.25), "combo": (0.10, 0.24), "rodar": (0.14,)},
           "escudo_desvio": {"combo": (0.08, 0.20), "rodar": (0.16,)}}


def _escudo(m, claves):
    """La mano izquierda por claves (t, agarre, arriba, del codo a la mano, codo) en los ejes del pecho."""
    m.arma("i", [(t, G) for t, G, _, _, _ in claves], [(t, h) for t, _, h, _, _ in claves],
           [(t, f) for t, _, _, f, _ in claves], [(t, c) for t, _, _, _, c in claves], marco="pecho")
    m.vista = "escudo"


def llevar():
    """Llevandolo: el antebrazo delante, el escudo a la izquierda (el juego lo pone en el brazo izquierdo encima de todo)."""
    m = Mov("escudo_llevar", 1.0, bucle=False)
    m.arma("i", LLEVAR[0], LLEVAR[1], LLEVAR[2], LLEVAR[3], marco="pecho")
    m.vista = "escudo"
    return m


def bloquear():
    """En guardia: el escudo delante del pecho, un poco vuelto el cuerpo hacia el; respirando (en bucle)."""
    T = 2.0
    m = Mov("escudo_bloquear", T)
    m.giro_f("cintura", lambda t: (4.0, 6.0, 0.0))
    m.giro_f("pecho", lambda t: (4.0 + 0.8 * math.sin(2 * math.pi * 2 * t / T), 4.0, 0.0))
    G = np.array(GUARDIA[0])
    m.arma("i", lambda t: G + (0.0, 0.18 * math.sin(2 * math.pi * 2 * t / T), 0.0), GUARDIA[1], GUARDIA[2], GUARDIA[3],
           marco="pecho")
    m.vista = "escudo"
    return m


def bloquear_golpe():
    """El golpe parado con el escudo (0,35 s): el escudo y el cuerpo empujados hacia atras, y vuelve."""
    L = 0.35
    m = Mov("escudo_bloquear_golpe", L, bucle=False)
    m.giro("cadera", (0.00, (0.0, 0.0, 0.0)), (0.06, (-6.0, 4.0, 0.0)), (0.35, (0.0, 0.0, 0.0)))
    m.mover("cadera", (0.00, (0.0, -0.6, 0.0)), (0.06, (0.0, -1.4, -1.0)), (0.35, (0.0, -0.6, 0.0)))
    m.giro("cintura", (0.00, (4.0, 6.0, 0.0)), (0.06, (-4.0, 10.0, 0.0)), (0.35, (4.0, 6.0, 0.0)))
    m.giro("pecho", (0.00, (4.0, 4.0, 0.0)), (0.06, (-6.0, 8.0, 0.0)), (0.35, (4.0, 4.0, 0.0)))
    G = np.array(GUARDIA[0])
    _escudo(m, [(0.00,) + GUARDIA, (0.06, tuple(G + (0.4, 0.6, -1.4)), (0.1, 1.0, 0.0), (-1.0, 0.0, 0.1), GUARDIA[3]),
                (0.35,) + GUARDIA])
    return m


def desvio():
    """El desvio con el escudo (0,45 s): el escudo sale hacia fuera y a la izquierda apartando el golpe (el cuerpo se vuelve con
    el) y vuelve a llevarlo."""
    L = 0.45
    m = Mov("escudo_desvio", L, bucle=False)
    m.giro("cadera", (0.00, (0.0, 0.0, 0.0)), (0.08, (2.0, 8.0, 0.0)), (0.22, (2.0, 10.0, 0.0)), (0.45, (0.0, 0.0, 0.0)))
    m.giro("cintura", (0.00, (4.0, 6.0, 0.0)), (0.08, (2.0, 10.0, 0.0)), (0.22, (2.0, 12.0, 0.0)), (0.45, (0.0, 0.0, 0.0)))
    m.giro("pecho", (0.00, (4.0, 4.0, 0.0)), (0.08, (0.0, 12.0, 0.0)), (0.22, (0.0, 14.0, 0.0)), (0.45, (0.0, 0.0, 0.0)))
    _escudo(m, [(0.00,) + GUARDIA,
                (0.08, (4.6, 21.0, 6.4), (0.3, 0.95, 0.1), (-0.5, 0.0, 0.87), (1.0, -0.3, -0.4)),
                (0.22, (6.2, 19.4, 5.0), (0.2, 0.98, 0.0), (-0.2, -0.1, 0.98), (0.8, -0.6, -0.4)),
                (0.45,) + LLEVAR])
    return m


def todas():
    return [llevar(), bloquear(), bloquear_golpe(), desvio()]
