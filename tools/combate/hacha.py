"""Lo que hace el caballero con el hacha y con la maza (parte 13a5c; el formulario de los enemigos: "hachas", "martillos y
mazas"): armas de una mano pesadas, de golpes que caen desde arriba con el peso del arma; las dos con los mismos movimientos
(`todas(tipo)`: "hacha" o "maza"). La guardia (el arma levantada a la derecha, la cabeza arriba), llevarla al andar (baja, la
cabeza hacia delante), los tres ligeros (el hachazo en diagonal desde encima del hombro derecho hasta abajo a la izquierda, el
reves que sube de abajo a la izquierda a arriba a la derecha y el golpe de arriba abajo con un paso), la carga del fuerte (el
arma en alto detras de la cabeza, el brazo izquierdo delante) y el fuerte (el golpe de arriba abajo hasta el suelo) y el de
correr (el salto con el golpe de arriba abajo). La mano en los ejes del pecho (`dosmanos.golpe1`: ajustada para que llegue).

Ejes: x a la izquierda, y arriba, z delante (pixeles). La "hoja" es el mango hacia la cabeza del arma y el "filo", hacia donde
mira el filo del hacha (o lo que pega de la maza).
"""
import math

import numpy as np

from movimientos import Mov, pies_quietos
from espada import _torso, _brazo_izq, _pies, PIE_D, PIE_I
import defensa as D
import dosmanos as DM

G_MANO = (-5.4, 17.2, 4.4)
G_HOJA = (-0.05, 0.8, 0.6)
G_FILO = (0.0, -0.6, 0.8)
G_CODO = (-0.6, -1.0, -0.4)
TORSO_G = ((-12, -4, -2), (3, 1, -1), 0.9, 0.0)
BRAZO_I = ((-12.0, -6.0, 10.0), 28.0)

ARRIBA = ((-6.8, 25.6, 0.4), (-0.2, 0.45, -0.87), (-0.1, 0.87, 0.45), (-1.0, 0.3, -0.5))
ABAJO_I = ((0.6, 15.6, 5.6), (0.65, -0.55, -0.5), (0.25, -0.4, 0.88), (-0.2, -1.0, 0.0))
ALTO_D = ((-7.2, 23.4, 1.8), (-0.55, 0.6, -0.58), (0.1, 0.8, 0.6), (-1.0, 0.0, -0.6))
DETRAS = ((-4.5, 27.0, -0.5), (0.0, 0.3, -0.95), (0.0, 0.95, 0.3), (-1.0, 0.3, -0.3))
GOLPE = ((-3.0, 16.6, 7.4), (0.02, 0.14, 0.99), (0.0, -0.99, 0.14), (-0.8, -1.0, 0.0))


def combate(tipo):
    return {tipo + "_ligero_1": {"corta": (0.22, 0.40), "avance": (0.18, 0.36, 0.40), "combo": (0.30, 0.54), "rodar": (0.38,)},
            tipo + "_ligero_2": {"corta": (0.20, 0.36), "avance": (0.14, 0.32, 0.35), "combo": (0.30, 0.52), "rodar": (0.36,)},
            tipo + "_ligero_3": {"corta": (0.28, 0.42), "avance": (0.22, 0.40, 0.75), "combo": (0.50, 0.72), "rodar": (0.46,)},
            tipo + "_pesado_carga": {"rodar": (0.0,), "hiper": (0.0, 99.0)},
            tipo + "_pesado": {"corta": (0.06, 0.22), "avance": (0.06, 0.22, 0.65), "combo": (0.40, 0.66), "rodar": (0.28,),
                               "hiper": (0.0, 0.22)},
            tipo + "_corriendo": {"corta": (0.22, 0.38), "avance": (0.00, 0.36, 1.50), "combo": (0.42, 0.64),
                                  "rodar": (0.40,)}}


COMBATE = {**combate("hacha"), **combate("maza")}


def guardia_de(tipo):
    """En guardia (bloqueando): el mango atravesado delante, la cabeza arriba a la izquierda."""
    return D.Guardia(tipo, (-3.0, 19.6, 6.6), (0.85, 0.45, 0.25), (0.0, -0.4, 1.0), (-1.0, -0.6, -0.2),
                     (-5.6, 16.4, 4.6), (-0.05, 0.62, 0.78), (0.0, -0.78, 0.62), G_CODO, vista=tipo)


def _g(t):
    return (t,) + TORSO_G


def _golpe(m, tipo, claves):
    DM.golpe1(m, claves, tipo)


def guardia(tipo):
    """Quieto en guardia: el arma levantada delante a la derecha, la cabeza arriba (pesa: se mece un poco), respirando."""
    T = 3.0
    m = Mov(tipo + "_guardia", T)
    g, inc, baja, _ = TORSO_G
    m.giro_f("cadera", lambda t: (inc[0], g[0] + 1.0 * math.sin(2 * math.pi * t / T), 0.8 * math.sin(2 * math.pi * t / T)))
    m.mover("cadera", *[(k * T / 12, (0.0, -baja - 0.15 * math.cos(2 * math.pi * k / 12), 0.0)) for k in range(13)])
    m.giro_f("cintura", lambda t: (inc[1], g[1], -0.6 * math.sin(2 * math.pi * t / T)))
    m.giro_f("pecho", lambda t: (inc[2] + 1.3 * math.sin(2 * math.pi * 2 * t / T), g[2], 0.0))
    m.giro_f("cabeza", lambda t: (-2.0, 15.0 + 1.5 * math.sin(2 * math.pi * t / T + 1.0), 0.0))
    _brazo_izq(m, [(0, BRAZO_I[0], BRAZO_I[1])])
    G = np.array(DM.cabe1(G_MANO, G_HOJA, G_FILO))
    mece = lambda t: np.array((0.0, 0.25 * math.sin(2 * math.pi * 2 * t / T - 0.4), 0.0))  # noqa: E731
    h0 = np.array(DM.n(G_HOJA))
    hoja = lambda t: h0 + np.array((0.0, 0.0, 0.04 * math.sin(2 * math.pi * t / T)))  # noqa: E731
    m.arma("d", lambda t: G + mece(t), hoja, DM.n(G_FILO), DM.n(G_CODO), marco="pecho")
    m.vista = tipo
    m.espada = True
    return pies_quietos(m, ancho=2.3, delante_i=1.8, delante_d=-1.4, abre=12.0)


def llevar(tipo):
    """Al andar o correr: baja junto a la cadera, la cabeza hacia delante y abajo (el juego lo pone en el brazo derecho)."""
    m = Mov(tipo + "_llevar", 1.0, bucle=False)
    m.arma("d", (-6.6, 13.8, 1.6), (-0.1, -0.45, 0.89), (0.0, -0.89, -0.45), (-0.7, -0.3, -0.6))
    m.vista = tipo
    m.espada = True
    return m


def ligero_1(tipo):
    """El primero: el hachazo en diagonal desde encima del hombro derecho hasta abajo a la izquierda, con el cuerpo."""
    L = 0.9
    m = Mov(tipo + "_ligero_1", L, bucle=False)
    _torso(m, [_g(0.0),
               (0.16, (-22, -18, -22), (1, -2, -5), 1.2, -0.4),
               (0.26, (-4, 4, 8), (6, 4, 6), 1.7, 0.9),
               (0.34, (8, 14, 20), (8, 7, 9), 2.1, 1.6),
               (0.46, (10, 16, 22), (7, 6, 7), 2.0, 1.6),
               (0.68, (-4, 0, 4), (4, 2, 1), 1.2, 0.6),
               _g(L)])
    _golpe(m, tipo, [(0.00, G_MANO, G_HOJA, G_FILO, G_CODO),
                     (0.16,) + ARRIBA,
                     (0.26, (-4.0, 22.0, 6.4), (0.25, 0.7, 0.67), (0.3, -0.7, 0.62), (-1.0, -0.3, -0.4)),
                     (0.34, (-1.2, 17.0, 7.0), (0.7, -0.2, 0.68), (0.4, -0.85, -0.16), (-0.4, -1.0, -0.2)),
                     (0.46,) + ABAJO_I,
                     (0.68, (-3.0, 15.8, 5.0), (0.2, 0.3, 0.93), (0.0, -0.95, 0.3), G_CODO),
                     (L, G_MANO, G_HOJA, G_FILO, G_CODO)])
    _brazo_izq(m, [(0.00, BRAZO_I[0], BRAZO_I[1]), (0.16, (-24.0, -10.0, 14.0), 40.0), (0.34, (16.0, 6.0, 18.0), 22.0),
                   (0.46, (18.0, 6.0, 16.0), 22.0), (L, BRAZO_I[0], BRAZO_I[1])])
    _pies(m, [(0.0, PIE_D), (0.18, PIE_D), (0.30, (-2.3, 0.0, 0.4)), (L, PIE_D)], [(0.0, PIE_I), (L, PIE_I)])
    return m


def ligero_2(tipo):
    """El segundo: el reves que sube de abajo a la izquierda hasta arriba a la derecha (el filo por delante)."""
    L = 0.9
    m = Mov(tipo + "_ligero_2", L, bucle=False)
    _torso(m, [(0.00, (10, 16, 22), (7, 6, 7), 2.0, 1.6),
               (0.14, (14, 20, 28), (4, 3, 2), 1.8, 1.2),
               (0.24, (0, 2, 2), (5, 4, 5), 1.7, 1.4),
               (0.32, (-12, -14, -18), (2, 1, 0), 1.7, 1.4),
               (0.44, (-14, -16, -22), (0, -1, -2), 1.6, 1.2),
               (0.66, (-14, -8, -6), (3, 2, 1), 1.2, 0.6),
               _g(L)])
    _golpe(m, tipo, [(0.00,) + ABAJO_I,
                     (0.14, (1.2, 14.6, 6.0), (0.55, -0.75, 0.35), (-0.6, 0.5, 0.6), (-0.3, -1.0, -0.2)),
                     (0.24, (-2.0, 17.0, 7.8), (-0.1, 0.1, 0.99), (-0.95, 0.3, 0.0), (-0.7, -0.8, -0.3)),
                     (0.32, (-6.4, 22.0, 5.2), (-0.75, 0.55, 0.36), (-0.4, -0.1, 0.9), (-1.0, -0.4, -0.4)),
                     (0.44,) + ALTO_D,
                     (0.66, (-5.8, 19.0, 3.8), (-0.2, 0.7, 0.68), (0.0, -0.7, 0.71), G_CODO),
                     (L, G_MANO, G_HOJA, G_FILO, G_CODO)])
    _brazo_izq(m, [(0.00, (18.0, 6.0, 16.0), 22.0), (0.14, (10.0, 4.0, 12.0), 30.0), (0.32, (-28.0, -14.0, 16.0), 46.0),
                   (0.44, (-24.0, -12.0, 14.0), 40.0), (L, BRAZO_I[0], BRAZO_I[1])])
    _pies(m, [(0.0, (-2.3, 0.0, 0.4)), (0.30, (-2.3, 0.0, 0.4)), (0.60, PIE_D), (L, PIE_D)], [(0.0, PIE_I), (L, PIE_I)])
    return m


def ligero_3(tipo):
    """El tercero: el arma sube por detras de la cabeza y cae recta de arriba abajo con un paso largo."""
    L = 1.0
    m = Mov(tipo + "_ligero_3", L, bucle=False)
    _torso(m, [(0.00, (-14, -16, -22), (0, -1, -2), 1.6, 1.2),
               (0.18, (-12, -10, -12), (-4, -6, -10), 1.2, -0.6),
               (0.30, (-2, 2, 4), (10, 10, 10), 2.6, 2.2),
               (0.38, (0, 2, 4), (16, 14, 12), 3.2, 2.8),
               (0.56, (0, 2, 4), (14, 12, 10), 3.0, 2.6),
               (0.80, (-6, 0, 2), (5, 3, 2), 1.6, 1.0),
               _g(L)])
    _golpe(m, tipo, [(0.00,) + ALTO_D,
                     (0.18,) + DETRAS,
                     (0.30, (-3.6, 22.5, 7.2), (0.02, 0.6, 0.8), (0.0, -0.8, 0.6), (-1.0, -0.4, -0.2)),
                     (0.38,) + GOLPE,
                     (0.56,) + GOLPE,
                     (0.80, (-4.6, 16.5, 5.6), (-0.05, 0.4, 0.92), (0.0, -0.92, 0.4), G_CODO),
                     (L, G_MANO, G_HOJA, G_FILO, G_CODO)])
    _brazo_izq(m, [(0.00, (-24.0, -12.0, 14.0), 40.0), (0.18, (-70.0, -10.0, 12.0), 40.0), (0.38, (20.0, 4.0, 20.0), 20.0),
                   (0.56, (20.0, 4.0, 20.0), 20.0), (L, BRAZO_I[0], BRAZO_I[1])])
    _pies(m, [(0.0, PIE_D), (0.24, PIE_D), (0.30, (-2.4, 1.6, 1.8)), (0.36, (-2.4, 0.0, 4.4)), (0.70, (-2.4, 0.0, 4.4)),
              (0.84, (-2.4, 1.2, 1.6)), (L, PIE_D)],
          [(0.0, PIE_I), (L, PIE_I)])
    return m


def pesado_carga(tipo):
    """Cargando el fuerte: el arma en alto detras de la cabeza (la cabeza del arma hacia atras), el brazo izquierdo delante
    apuntando al otro, el cuerpo echado atras; temblando un poco."""
    T = 1.2
    m = Mov(tipo + "_pesado_carga", T)
    m.giro_f("cadera", lambda t: (-2.0, -16.0, 0.0))
    m.mover("cadera", (0, (0.0, -1.4, -0.6)), (T, (0.0, -1.4, -0.6)))
    m.giro_f("cintura", lambda t: (-4.0, -8.0, 0.0))
    m.giro_f("pecho", lambda t: (-8.0 + 0.6 * math.sin(2 * math.pi * 6 * t / T), -10.0, 0.0))
    m.giro_f("cabeza", lambda t: (10.0, 30.0, 0.0))
    G = np.array(DM.cabe1(*DETRAS[:3]))
    tiembla = lambda t: np.array((0.0, 0.2 * math.sin(2 * math.pi * 5 * t / T), 0.0))  # noqa: E731
    m.arma("d", lambda t: G + tiembla(t), DM.n(DETRAS[1]), DM.n(DETRAS[2]), DM.n(DETRAS[3]), marco="pecho")
    m.vista = tipo
    m.espada = True
    _brazo_izq(m, [(0, (-78.0, -14.0, 8.0), 12.0), (T, (-78.0, -14.0, 8.0), 12.0)])
    return pies_quietos(m, ancho=2.4, delante_i=2.6, delante_d=-2.0, abre=14.0)


def pesado(tipo):
    """El fuerte: desde detras de la cabeza, el golpe de arriba abajo con todo el cuerpo y un paso hasta casi el suelo."""
    L = 1.0
    m = Mov(tipo + "_pesado", L, bucle=False)
    _torso(m, [(0.00, (-16, -8, -10), (-2, -4, -8), 1.4, -0.6),
               (0.08, (-6, -2, -2), (6, 6, 8), 2.2, 1.2),
               (0.16, (0, 2, 4), (14, 12, 12), 3.4, 2.8),
               (0.32, (0, 2, 4), (15, 13, 12), 3.6, 3.0),
               (0.62, (-6, 0, 2), (8, 6, 4), 2.2, 1.6),
               _g(L)])
    _golpe(m, tipo, [(0.00,) + DETRAS,
                     (0.08, (-3.8, 25.0, 5.8), (0.02, 0.85, 0.53), (0.0, -0.53, 0.85), (-1.0, -0.2, -0.3)),
                     (0.16,) + GOLPE,
                     (0.32,) + GOLPE,
                     (0.62, (-4.6, 16.0, 5.6), (-0.05, 0.3, 0.95), (0.0, -0.95, 0.3), G_CODO),
                     (L, G_MANO, G_HOJA, G_FILO, G_CODO)])
    _brazo_izq(m, [(0.00, (-78.0, -14.0, 8.0), 12.0), (0.10, (-40.0, -6.0, 12.0), 30.0), (0.16, (20.0, 0.0, 20.0), 20.0),
                   (0.32, (22.0, 0.0, 20.0), 20.0), (L, BRAZO_I[0], BRAZO_I[1])])
    _pies(m, [(0.0, (-2.4, 0.0, -2.0)), (0.08, (-2.4, 0.0, -2.0)), (0.13, (-2.5, 1.4, 1.0)), (0.17, (-2.5, 0.0, 3.6)),
              (0.62, (-2.5, 0.0, 3.6)), (0.74, (-2.4, 1.0, 1.0)), (0.86, PIE_D), (L, PIE_D)],
          [(0.0, (2.4, 0.0, 2.6)), (L, PIE_I)])
    return m


def corriendo(tipo):
    """Corriendo: un salto con el arma en alto y el golpe de arriba abajo al caer; frena con un paso."""
    L = 0.9
    m = Mov(tipo + "_corriendo", L, bucle=False)
    _torso(m, [(0.00, (-4, -4, -6), (14, 8, 6), 1.2, 1.0),
               (0.14, (-10, -8, -10), (-4, -6, -8), 0.2, 0.4),
               (0.26, (-2, 2, 4), (12, 10, 10), 2.6, 2.4),
               (0.34, (0, 2, 4), (16, 14, 12), 3.2, 3.0),
               (0.52, (0, 2, 4), (14, 12, 10), 3.0, 2.8),
               _g(L)])
    _golpe(m, tipo, [(0.00, (-6.6, 13.8, 1.6), (-0.1, -0.45, 0.89), (0.0, -0.89, -0.45), (-0.7, -0.3, -0.6)),
                     (0.14,) + DETRAS,
                     (0.26, (-3.6, 22.5, 7.2), (0.02, 0.6, 0.8), (0.0, -0.8, 0.6), (-1.0, -0.4, -0.2)),
                     (0.34,) + GOLPE,
                     (0.52,) + GOLPE,
                     (L, G_MANO, G_HOJA, G_FILO, G_CODO)])
    _brazo_izq(m, [(0.00, (-30.0, -8.0, 8.0), 60.0), (0.14, (-70.0, -10.0, 14.0), 30.0), (0.34, (20.0, 6.0, 18.0), 22.0),
                   (L, BRAZO_I[0], BRAZO_I[1])])
    _pies(m, [(0.0, (-2.3, 0.0, 2.4)), (0.14, (-2.3, 2.4, 0.6)), (0.28, (-2.4, 0.0, 4.2)), (0.60, (-2.4, 0.0, 4.2)),
              (0.76, (-2.3, 1.2, 1.4)), (L, PIE_D)],
          [(0.0, (2.3, 1.5, -3.0)), (0.12, (2.3, 0.0, -1.0)), (0.30, (2.3, 1.8, 2.0)), (0.40, PIE_I), (L, PIE_I)])
    return m


def todas(tipo):
    return [guardia(tipo), llevar(tipo), ligero_1(tipo), ligero_2(tipo), ligero_3(tipo), pesado_carga(tipo), pesado(tipo),
            corriendo(tipo)]
