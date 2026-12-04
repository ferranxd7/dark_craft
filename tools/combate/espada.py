"""Lo que hace el caballero con la espada larga (parte 13a3; el formulario de los enemigos: el combate como Elden Ring, las armas
"muy muy realistas" y las animaciones "perfectas"): la guardia (quieto con la espada), llevarla al andar, los tres golpes
ligeros seguidos (el tajo en diagonal de derecha a izquierda, el reves de izquierda a derecha y la estocada), el golpe fuerte
(cargando con la espada en alto y el tajo vertical) y el golpe corriendo.

Los golpes se hacen con el camino de la mano y de la hoja (`Mov.arma`: donde va la mano, hacia donde apunta la hoja, hacia
donde mira el filo y hacia donde el codo; el brazo sale con IK y la muneca con lo que pida la hoja), con el cuerpo que se
tuerce (la cadera, la cintura y el pecho: la fuerza sale de ahi), un paso con la pierna (IK de los pies) y lo de siempre de
una buena animacion: la preparacion (se recoge antes), el golpe deprisa, el seguir del golpe y la vuelta a la guardia. Las
ventanas en las que corta (`CORTA`) las usa el juego para ver a quien da.

Ejes: los del cuerpo (pixeles): x a la izquierda, y arriba, z delante. La mano: su punto es el de abajo del antebrazo; la hoja,
su +z; el filo, su -y.
"""
import math

import numpy as np

import animar as A
from movimientos import Mov, pies_quietos

# la guardia: la mano derecha baja y delante, la hoja hacia delante y un poco abajo, el filo abajo
GUARDIA_MANO = (-5.8, 15.8, 4.4)
GUARDIA_HOJA = (-0.12, -0.2, 1.0)
GUARDIA_FILO = (0.0, -1.0, -0.1)
GUARDIA_CODO = (-0.6, -1.0, -0.4)

# lo del combate de cada golpe (segundos desde que empieza; lo lee el juego, `Combate`):
# corta: cuando corta (el juego busca a quien da con la hoja); avance: de cuando a cuando se echa hacia delante y cuanto
# (bloques); combo: desde cuando se puede pedir el siguiente y desde cuando empieza (lo de antes se corta ahi); rodar: desde
# cuando se puede rodar (cortando lo que queda del golpe); hiper: cuando un golpe recibido no le tambalea (el fuerte)
COMBATE = {"espada_ligero_1": {"corta": (0.15, 0.30), "avance": (0.12, 0.30, 0.35), "combo": (0.22, 0.44), "rodar": (0.30,)},
           "espada_ligero_2": {"corta": (0.15, 0.30), "avance": (0.11, 0.30, 0.30), "combo": (0.22, 0.44), "rodar": (0.30,)},
           "espada_ligero_3": {"corta": (0.21, 0.33), "avance": (0.14, 0.30, 0.70), "combo": (0.30, 0.56), "rodar": (0.33,)},
           "espada_pesado_carga": {"rodar": (0.0,), "hiper": (0.0, 99.0)},
           "espada_pesado": {"corta": (0.05, 0.20), "avance": (0.06, 0.20, 0.60), "combo": (0.35, 0.62), "rodar": (0.24,),
                             "hiper": (0.0, 0.20)},
           "espada_corriendo": {"corta": (0.18, 0.34), "avance": (0.00, 0.34, 1.40), "combo": (0.35, 0.56),
                                "rodar": (0.34,)}}
CORTA = {k: v["corta"] for k, v in COMBATE.items() if "corta" in v}


def _torso(m, claves):
    """El cuerpo, por claves: (t, (giro de la cadera, de la cintura, del pecho), (inclinacion de la cadera, de la cintura, del
    pecho), lo que baja la cadera, lo que va adelante)."""
    m.giro("cadera", *[(t, (inc[0], g[0], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("cintura", *[(t, (inc[1], g[1], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("pecho", *[(t, (inc[2], g[2], 0.0)) for t, g, inc, _, _ in claves])
    m.mover("cadera", *[(t, (0.0, -baja, adelante)) for t, _, _, baja, adelante in claves])
    m.giro("cabeza", *[(t, (-inc[0] - inc[1] - inc[2] + 2.0, -(g[0] + g[1] + g[2]) * 0.85, 0.0)) for t, g, inc, _, _ in claves])


def _brazo_izq(m, claves):
    """El brazo izquierdo (sin nada): por claves (t, giro del brazo (x, y, z), lo doblado del codo)."""
    m.giro("brazo_i", *[(t, g) for t, g, _ in claves])
    m.giro("antebrazo_i", *[(t, (-c, 0.0, 0.0)) for t, _, c in claves])


def _pies(m, d, i, polo_d=(-0.25, 0.0, 1.0), polo_i=(0.25, 0.0, 1.0)):
    """Los pies por claves (t, (x, y, z)): el derecho y el izquierdo."""
    cd = A.Curva([(t, v) for t, v in d])
    ci = A.Curva([(t, v) for t, v in i])
    m.ik("pierna_d", lambda t: cd(t), polo_d)
    m.ik("pierna_i", lambda t: ci(t), polo_i)


PIE_D, PIE_I = (-2.3, 0.0, -1.4), (2.3, 0.0, 1.8)


def guardia():
    """Quieto con la espada: en guardia (los pies abiertos, el izquierdo delante, el cuerpo algo de lado), respirando."""
    T = 3.0
    m = Mov("espada_guardia", T)
    m.espada = True
    m.giro_f("cadera", lambda t: (3.0, -14.0 + 1.0 * math.sin(2 * math.pi * t / T), 0.8 * math.sin(2 * math.pi * t / T)))
    m.mover("cadera", *[(k * T / 12, (0.0, -0.9 - 0.15 * math.cos(2 * math.pi * k / 12), 0.0)) for k in range(13)])
    m.giro_f("cintura", lambda t: (1.0, -4.0, -0.6 * math.sin(2 * math.pi * t / T)))
    m.giro_f("pecho", lambda t: (-1.0 + 1.3 * math.sin(2 * math.pi * 2 * t / T), -2.0, 0.0))
    m.giro_f("cabeza", lambda t: (-2.0, 19.0 + 1.5 * math.sin(2 * math.pi * t / T + 1.0), 0.0))
    _brazo_izq(m, [(0, (-10.0, -6.0, 9.0), 26.0)])
    sube = lambda t: 0.25 * math.sin(2 * math.pi * 2 * t / T - 0.4)  # noqa: E731
    m.arma("d", lambda t: np.array(GUARDIA_MANO) + (0.0, sube(t), 0.0), GUARDIA_HOJA, GUARDIA_FILO, GUARDIA_CODO)
    return pies_quietos(m, ancho=2.3, delante_i=1.8, delante_d=-1.4, abre=12.0)


def llevar():
    """La espada al andar o correr: la mano baja junto a la cadera y la hoja hacia atras y abajo (el juego lo pone en el brazo
    derecho encima de trotar y correr)."""
    m = Mov("espada_llevar", 1.0, bucle=False)
    m.espada = True
    m.arma("d", (-6.6, 13.8, 0.8), (-0.12, -0.5, -0.86), (0.0, -0.85, 0.5), (-0.7, -0.3, -0.6))
    return m


def ligero_1():
    """El primer golpe: el tajo en diagonal de arriba a la derecha a abajo a la izquierda."""
    L = 0.8
    m = Mov("espada_ligero_1", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (-14, -4, -2), (3, 1, -1), 0.9, 0.0),
               (0.12, (-18, -16, -22), (2, -2, -5), 1.2, -0.4),
               (0.20, (-4, 2, 6), (5, 3, 4), 1.6, 0.8),
               (0.27, (8, 14, 20), (7, 6, 8), 2.0, 1.6),
               (0.38, (10, 16, 22), (6, 5, 6), 1.9, 1.6),
               (0.60, (-6, 0, 4), (4, 2, 1), 1.2, 0.6),
               (0.80, (-14, -4, -2), (3, 1, -1), 0.9, 0.0)])
    m.arma("d", [(0.00, GUARDIA_MANO), (0.12, (-8.6, 23.6, 0.8)), (0.20, (-4.0, 20.5, 9.0)), (0.27, (3.0, 14.5, 9.0)),
                 (0.38, (5.0, 12.5, 4.5)), (0.60, (-1.5, 13.5, 6.0)), (0.80, GUARDIA_MANO)],
          [(0.00, GUARDIA_HOJA), (0.12, (-0.3, 0.75, -0.6)), (0.20, (0.35, 0.55, 0.76)), (0.27, (0.78, -0.42, 0.45)),
           (0.38, (0.6, -0.55, -0.58)), (0.60, (0.15, -0.3, 0.94)), (0.80, GUARDIA_HOJA)],
          [(0.00, GUARDIA_FILO), (0.12, (0.3, 0.5, 0.8)), (0.20, (0.55, -0.6, 0.55)), (0.27, (0.35, -0.85, -0.4)),
           (0.38, (0.1, -0.8, 0.6)), (0.60, (0.0, -1.0, 0.0)), (0.80, GUARDIA_FILO)],
          [(0.00, GUARDIA_CODO), (0.12, (-1.0, 0.3, -0.5)), (0.20, (-1.0, -0.4, -0.4)), (0.27, (-0.4, -1.0, -0.3)),
           (0.38, (-0.2, -1.0, 0.0)), (0.80, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (-10.0, -6.0, 9.0), 26.0), (0.12, (-24.0, -10.0, 14.0), 40.0), (0.27, (16.0, 6.0, 18.0), 22.0),
                   (0.38, (18.0, 6.0, 16.0), 22.0), (0.80, (-10.0, -6.0, 9.0), 26.0)])
    _pies(m, [(0.0, PIE_D), (0.14, PIE_D), (0.26, (-2.3, 0.0, -0.2)), (0.8, PIE_D)], [(0.0, PIE_I), (0.8, PIE_I)])
    return m


def ligero_2():
    """El segundo: el reves, de izquierda a derecha (empieza donde acabo el primero)."""
    L = 0.8
    m = Mov("espada_ligero_2", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (10, 16, 22), (6, 5, 6), 1.9, 1.6),
               (0.11, (12, 20, 28), (4, 3, 2), 1.8, 1.2),
               (0.20, (0, 2, 2), (5, 4, 5), 1.7, 1.4),
               (0.27, (-12, -14, -18), (5, 4, 6), 1.8, 1.6),
               (0.38, (-14, -16, -22), (4, 3, 4), 1.7, 1.4),
               (0.60, (-14, -8, -6), (3, 2, 1), 1.2, 0.6),
               (0.80, (-14, -4, -2), (3, 1, -1), 0.9, 0.0)])
    m.arma("d", [(0.00, (5.0, 12.5, 4.5)), (0.11, (3.8, 21.0, 2.5)), (0.20, (-1.0, 18.8, 10.0)), (0.27, (-8.6, 17.2, 6.4)),
                 (0.38, (-9.4, 15.6, 1.5)), (0.60, (-7.5, 14.5, 4.0)), (0.80, GUARDIA_MANO)],
          [(0.00, (0.6, -0.55, -0.58)), (0.11, (0.55, 0.45, -0.7)), (0.20, (0.25, 0.08, 0.96)), (0.27, (-0.9, 0.02, 0.4)),
           (0.38, (-0.62, -0.12, -0.77)), (0.60, (-0.3, -0.25, 0.92)), (0.80, GUARDIA_HOJA)],
          [(0.00, (0.1, -0.8, 0.6)), (0.11, (-0.6, -0.1, -0.2)), (0.20, (-0.98, -0.05, 0.2)), (0.27, (-0.35, -0.1, -0.93)),
           (0.38, (0.6, -0.3, -0.5)), (0.60, (0.0, -1.0, 0.0)), (0.80, GUARDIA_FILO)],
          [(0.00, (-0.2, -1.0, 0.0)), (0.11, (-0.3, -1.0, -0.6)), (0.20, (-0.7, -0.8, -0.3)), (0.27, (-0.9, -0.5, -0.4)),
           (0.38, (-0.8, -0.8, -0.3)), (0.80, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (18.0, 6.0, 16.0), 22.0), (0.11, (10.0, 4.0, 12.0), 30.0), (0.27, (-28.0, -14.0, 16.0), 46.0),
                   (0.38, (-24.0, -12.0, 14.0), 40.0), (0.80, (-10.0, -6.0, 9.0), 26.0)])
    _pies(m, [(0.0, (-2.3, 0.0, -0.2)), (0.3, (-2.3, 0.0, -0.2)), (0.6, PIE_D), (0.8, PIE_D)], [(0.0, PIE_I), (0.8, PIE_I)])
    return m


def ligero_3():
    """El tercero: la estocada (recoge la espada junto a la cadera y la mete al frente con un paso largo)."""
    L = 0.9
    m = Mov("espada_ligero_3", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (-14, -16, -22), (4, 3, 4), 1.7, 1.4),
               (0.14, (-20, -18, -26), (1, 0, -3), 1.4, -0.8),
               (0.26, (2, 8, 14), (8, 6, 8), 2.6, 3.4),
               (0.34, (4, 10, 16), (9, 6, 8), 2.7, 3.6),
               (0.55, (-4, 2, 4), (6, 3, 3), 2.0, 2.0),
               (0.90, (-14, -4, -2), (3, 1, -1), 0.9, 0.0)])
    m.arma("d", [(0.00, (-9.4, 15.6, 1.5)), (0.14, (-6.8, 17.2, -3.4)), (0.26, (-2.2, 18.6, 12.8)), (0.34, (-2.0, 18.4, 13.2)),
                 (0.55, (-4.0, 16.0, 9.0)), (0.90, GUARDIA_MANO)],
          [(0.00, (-0.62, -0.12, -0.77)), (0.14, (0.05, 0.08, 1.0)), (0.26, (0.06, 0.0, 1.0)), (0.34, (0.06, -0.02, 1.0)),
           (0.55, (-0.05, -0.15, 1.0)), (0.90, GUARDIA_HOJA)],
          [(0.00, (0.6, -0.3, -0.5)), (0.14, (0.0, -1.0, 0.0)), (0.34, (0.0, -1.0, 0.0)), (0.90, GUARDIA_FILO)],
          [(0.00, (-0.8, -0.8, -0.3)), (0.14, (-0.9, -0.6, -0.6)), (0.26, (-0.5, -1.0, 0.0)), (0.90, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (-24.0, -12.0, 14.0), 40.0), (0.14, (-30.0, -6.0, 12.0), 50.0), (0.26, (30.0, 10.0, 14.0), 18.0),
                   (0.34, (32.0, 10.0, 14.0), 18.0), (0.90, (-10.0, -6.0, 9.0), 26.0)])
    # el paso: el pie derecho avanza al meter la estocada y vuelve al recuperarse
    _pies(m, [(0.0, PIE_D), (0.14, PIE_D), (0.2, (-2.4, 1.6, 2.0)), (0.26, (-2.4, 0.0, 5.2)), (0.6, (-2.4, 0.0, 5.2)),
              (0.72, (-2.4, 1.2, 2.0)), (0.84, PIE_D), (0.9, PIE_D)],
          [(0.0, PIE_I), (0.9, PIE_I)])
    return m


def pesado_carga():
    """Cargando el golpe fuerte: la espada en alto por encima de la cabeza, el cuerpo hacia atras (se queda asi mientras se
    carga, temblando un poco)."""
    T = 1.2
    m = Mov("espada_pesado_carga", T)
    m.espada = True
    m.giro_f("cadera", lambda t: (-2.0, -16.0, 0.0))
    m.mover("cadera", (0, (0.0, -1.4, -0.6)), (T, (0.0, -1.4, -0.6)))
    m.giro_f("cintura", lambda t: (-4.0, -8.0, 0.0))
    m.giro_f("pecho", lambda t: (-8.0 + 0.6 * math.sin(2 * math.pi * 6 * t / T), -10.0, 0.0))
    m.giro_f("cabeza", lambda t: (10.0, 30.0, 0.0))
    m.arma("d", lambda t: np.array((-4.0, 30.5 + 0.2 * math.sin(2 * math.pi * 5 * t / T), -1.5)), (0.05, -0.25, -1.0),
           (0.0, 1.0, -0.2), (-1.0, 0.2, -0.4))
    _brazo_izq(m, [(0, (-150.0, 0.0, -10.0), 40.0), (T, (-150.0, 0.0, -10.0), 40.0)])
    return pies_quietos(m, ancho=2.4, delante_i=2.6, delante_d=-2.0, abre=14.0)


def pesado():
    """El golpe fuerte: desde la espada en alto, un tajo vertical que baja hasta el suelo con todo el cuerpo y un paso."""
    L = 0.95
    m = Mov("espada_pesado", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (-16, -8, -10), (-2, -4, -8), 1.4, -0.6),
               (0.08, (-6, -2, -2), (6, 6, 8), 2.2, 1.2),
               (0.16, (0, 2, 4), (16, 14, 14), 3.4, 2.8),
               (0.30, (0, 2, 4), (17, 15, 14), 3.6, 3.0),
               (0.60, (-6, 0, 2), (8, 6, 4), 2.2, 1.6),
               (0.95, (-14, -4, -2), (3, 1, -1), 0.9, 0.0)])
    m.arma("d", [(0.00, (-4.0, 30.5, -1.5)), (0.08, (-2.6, 26.0, 8.0)), (0.16, (-1.6, 10.5, 11.0)), (0.30, (-1.6, 10.0, 11.0)),
                 (0.60, (-3.5, 13.0, 8.0)), (0.95, GUARDIA_MANO)],
          [(0.00, (0.05, -0.25, -1.0)), (0.08, (0.02, 0.8, 0.6)), (0.16, (0.0, -0.62, 0.78)), (0.30, (0.0, -0.66, 0.75)),
           (0.60, (-0.05, -0.35, 0.94)), (0.95, GUARDIA_HOJA)],
          [(0.00, (0.0, 1.0, -0.2)), (0.08, (0.0, 0.6, -0.8)), (0.16, (0.0, -0.78, -0.62)), (0.60, (0.0, -1.0, 0.0)),
           (0.95, GUARDIA_FILO)],
          [(0.00, (-1.0, 0.2, -0.4)), (0.08, (-1.0, -0.2, -0.3)), (0.16, (-0.6, -1.0, 0.0)), (0.95, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (-150.0, 0.0, -10.0), 40.0), (0.10, (-60.0, 0.0, 10.0), 30.0), (0.16, (20.0, 0.0, 20.0), 20.0),
                   (0.30, (22.0, 0.0, 20.0), 20.0), (0.95, (-10.0, -6.0, 9.0), 26.0)])
    _pies(m, [(0.0, (-2.4, 0.0, -2.0)), (0.08, (-2.4, 0.0, -2.0)), (0.13, (-2.5, 1.4, 1.0)), (0.17, (-2.5, 0.0, 3.6)),
              (0.62, (-2.5, 0.0, 3.6)), (0.74, (-2.4, 1.0, 1.0)), (0.86, PIE_D), (0.95, PIE_D)],
          [(0.0, (2.4, 0.0, 2.6)), (0.95, PIE_I)])
    return m


def corriendo():
    """Corriendo: un tajo en diagonal echando el cuerpo encima y frenando con un paso."""
    L = 0.85
    m = Mov("espada_corriendo", L, bucle=False)
    m.espada = True
    _torso(m, [(0.00, (-4, -4, -6), (14, 8, 6), 1.2, 1.0),
               (0.12, (-16, -16, -24), (8, 2, -4), 1.6, 0.6),
               (0.22, (-2, 4, 8), (12, 8, 8), 2.4, 2.0),
               (0.30, (10, 16, 22), (14, 10, 10), 3.0, 3.0),
               (0.42, (12, 18, 24), (12, 8, 8), 2.8, 3.0),
               (0.85, (-14, -4, -2), (3, 1, -1), 0.9, 0.0)])
    m.arma("d", [(0.00, (-6.6, 13.8, 0.8)), (0.12, (-8.8, 23.0, -0.5)), (0.22, (-3.6, 20.0, 10.0)), (0.30, (3.4, 13.4, 10.0)),
                 (0.42, (5.2, 11.6, 4.5)), (0.85, GUARDIA_MANO)],
          [(0.00, (-0.12, -0.5, -0.86)), (0.12, (-0.25, 0.7, -0.67)), (0.22, (0.35, 0.5, 0.79)), (0.30, (0.8, -0.45, 0.4)),
           (0.42, (0.6, -0.55, -0.58)), (0.85, GUARDIA_HOJA)],
          [(0.00, (0.0, -0.85, 0.5)), (0.12, (0.3, 0.55, 0.8)), (0.22, (0.55, -0.6, 0.55)), (0.30, (0.35, -0.85, -0.4)),
           (0.42, (0.1, -0.8, 0.6)), (0.85, GUARDIA_FILO)],
          [(0.00, (-0.7, -0.3, -0.6)), (0.12, (-1.0, 0.3, -0.5)), (0.22, (-1.0, -0.4, -0.4)), (0.30, (-0.4, -1.0, -0.3)),
           (0.85, GUARDIA_CODO)])
    _brazo_izq(m, [(0.00, (-30.0, -8.0, 8.0), 60.0), (0.12, (-34.0, -10.0, 16.0), 50.0), (0.30, (20.0, 6.0, 18.0), 24.0),
                   (0.85, (-10.0, -6.0, 9.0), 26.0)])
    _pies(m, [(0.0, (-2.3, 0.0, 2.4)), (0.18, (-2.4, 1.8, 3.0)), (0.28, (-2.4, 0.0, 5.0)), (0.6, (-2.4, 0.0, 5.0)),
              (0.74, (-2.3, 1.2, 1.5)), (0.85, PIE_D)],
          [(0.0, (2.3, 1.5, -3.0)), (0.14, (2.3, 0.0, -1.0)), (0.85, PIE_I)])
    return m


def todas():
    return [guardia(), llevar(), ligero_1(), ligero_2(), ligero_3(), pesado_carga(), pesado(), corriendo()]
