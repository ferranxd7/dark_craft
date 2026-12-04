"""Lo que hace el caballero para no recibir (parte 13a4; el formulario de los enemigos: el combate como Elden Ring): rodar (en
cualquier direccion: el cuerpo se vuelve hacia alli y da la voltereta), el paso atras (sin direccion), la guardia con el arma
(bloquear: la espada cruzada delante, en bucle; encima de andar), el golpe parado con la guardia, el desvio (parar en el momento
justo), la guardia rota y el tambaleo al recibir un golpe (flojo y fuerte).

Ejes: los del cuerpo (pixeles): x a la izquierda, y arriba, z delante. Los giros en grados (x: hacia delante lo de arriba; los
brazos con x negativo hacia delante y arriba; los muslos con x negativo hacia delante; las rodillas con x positivo dobladas).
"""
import math

import numpy as np

import animar as A
from movimientos import Mov, pies_quietos
import espada as E

# lo que usa el juego de cada una (`Combate`; segundos desde que empieza): avance (de cuando a cuando se mueve y cuanto, en
# bloques: + hacia donde va, - hacia atras), combo (desde cuando se puede pedir lo siguiente y desde cuando empieza), rodar
# (desde cuando se puede rodar), inmune (cuando no le hace nada un golpe) e hiper (cuando un golpe no le tambalea)
# los tipos de arma con guardia (sus `<tipo>_bloquear`, `_bloquear_golpe` y `_desvio`)
TIPOS = ("espada", "katana", "daga", "mandoble", "lanza", "hacha", "maza")

COMBATE = {
    "rodar": {"avance": (0.03, 0.46, 3.1), "combo": (0.30, 0.56), "rodar": (0.56,), "inmune": (0.03, 0.43)},
    "paso_atras": {"avance": (0.02, 0.28, -1.5), "combo": (0.18, 0.36), "rodar": (0.36,), "inmune": (0.02, 0.24)},
    "guardia_rota": {"avance": (0.0, 0.3, -0.6), "rodar": (0.95,)},
    "tambaleo": {"avance": (0.0, 0.16, -0.35), "combo": (0.26, 0.40), "rodar": (0.32,)},
    "tambaleo_fuerte": {"avance": (0.0, 0.34, -0.9), "combo": (0.62, 0.84), "rodar": (0.78,)},
}
for _t in TIPOS:
    COMBATE[_t + "_bloquear_golpe"] = {"avance": (0.0, 0.12, -0.25), "combo": (0.10, 0.24), "rodar": (0.14,)}
    COMBATE[_t + "_desvio"] = {"combo": (0.08, 0.20), "rodar": (0.16,)}


def _brazos_sueltos(m, claves):
    """Los dos brazos por claves (t, (brazo x, y, z), codo): el derecho con y y z cambiados de signo."""
    for lado, s in (("d", -1), ("i", 1)):
        m.giro("brazo_" + lado, *[(t, (g[0], s * g[1], s * g[2])) for t, g, _ in claves])
        m.giro("antebrazo_" + lado, *[(t, (-c, 0.0, 0.0)) for t, _, c in claves])


def rodar():
    """La voltereta (0,75 s): se agacha, se lanza con la barbilla recogida, da la vuelta entera hecho una bola sobre los hombros y
    la espalda, cae agachado y se levanta. El sitio lo mueve el juego (`avance`)."""
    L = 0.75
    m = Mov("rodar", L, bucle=False)
    # (t, giro de la cadera, lo que baja, lo que va delante, cintura, pecho, cabeza)
    cuerpo = [(0.00, 4, 0.0, 0.0, 2, 2, -4),
              (0.06, 24, 3.0, 1.0, 12, 12, -10),
              (0.13, 60, 2.0, 2.4, 30, 32, 30),
              (0.20, 140, 5.0, 2.8, 34, 32, 38),
              (0.28, 224, 6.4, 2.6, 34, 32, 40),
              (0.36, 292, 5.8, 2.0, 30, 28, 34),
              (0.44, 346, 4.8, 1.2, 20, 16, 18),
              (0.52, 378, 3.6, 0.4, 10, 6, -8),
              (0.62, 368, 1.8, 0.0, 4, 2, -6),
              (0.75, 360, 0.0, 0.0, 1, -1, 0)]
    m.giro("cadera", *[(t, (g, 0.0, 0.0)) for t, g, _, _, _, _, _ in cuerpo])
    m.mover("cadera", *[(t, (0.0, -b, d)) for t, _, b, d, _, _, _ in cuerpo])
    m.giro("cintura", *[(t, (c, 0.0, 0.0)) for t, _, _, _, c, _, _ in cuerpo])
    m.giro("pecho", *[(t, (p, 0.0, 0.0)) for t, _, _, _, _, p, _ in cuerpo])
    m.giro("cabeza", *[(t, (h, 0.0, 0.0)) for t, _, _, _, _, _, h in cuerpo])
    # las piernas: una empuja, las dos recogidas en la vuelta y debajo al caer
    piernas = [(0.00, (-6, 10), (-4, 8)),
               (0.06, (-40, 62), (-56, 80)),
               (0.13, (-50, 20), (-70, 50)),
               (0.20, (-100, 120), (-108, 128)),
               (0.28, (-118, 136), (-122, 138)),
               (0.36, (-112, 132), (-116, 134)),
               (0.44, (-96, 124), (-100, 126)),
               (0.52, (-78, 112), (-64, 104)),
               (0.62, (-40, 64), (-30, 52)),
               (0.75, (-4, 8), (-3, 6))]
    m.giro("muslo_d", *[(t, (d[0], 0.0, -4.0)) for t, d, _ in piernas])
    m.giro("pierna_d", *[(t, (d[1], 0.0, 0.0)) for t, d, _ in piernas])
    m.giro("muslo_i", *[(t, (i[0], 0.0, 4.0)) for t, _, i in piernas])
    m.giro("pierna_i", *[(t, (i[1], 0.0, 0.0)) for t, _, i in piernas])
    _brazos_sueltos(m, [(0.00, (-6.0, 0.0, 6.0), 14.0),
                        (0.06, (-44.0, 0.0, 10.0), 30.0),
                        (0.13, (-112.0, 0.0, 14.0), 20.0),
                        (0.20, (-72.0, -10.0, 18.0), 96.0),
                        (0.36, (-70.0, -10.0, 18.0), 100.0),
                        (0.44, (-58.0, -6.0, 16.0), 80.0),
                        (0.52, (-34.0, 0.0, 22.0), 40.0),
                        (0.62, (-14.0, 0.0, 14.0), 26.0),
                        (0.75, (-4.0, 0.0, 6.0), 14.0)])
    return m


def paso_atras():
    """El paso atras (0,5 s): un salto corto hacia atras, el cuerpo algo hacia delante y los brazos abiertos para equilibrarse;
    cae con las rodillas dobladas."""
    L = 0.5
    m = Mov("paso_atras", L, bucle=False)
    m.giro("cadera", (0.00, (2.0, 0.0, 0.0)), (0.05, (12.0, 0.0, 0.0)), (0.16, (16.0, 0.0, 0.0)), (0.30, (12.0, 0.0, 0.0)),
           (0.50, (1.0, 0.0, 0.0)))
    m.mover("cadera", (0.00, (0.0, 0.0, 0.0)), (0.05, (0.0, -2.2, 0.6)), (0.15, (0.0, 0.6, -0.8)), (0.26, (0.0, -0.4, -1.0)),
            (0.32, (0.0, -2.6, -0.6)), (0.50, (0.0, 0.0, 0.0)))
    m.giro("pecho", (0.00, (0.0, 0.0, 0.0)), (0.05, (8.0, 0.0, 0.0)), (0.20, (6.0, 0.0, 0.0)), (0.32, (10.0, 0.0, 0.0)),
           (0.50, (-1.0, 0.0, 0.0)))
    m.giro("cabeza", (0.00, (0.0, 0.0, 0.0)), (0.05, (-14.0, 0.0, 0.0)), (0.32, (-18.0, 0.0, 0.0)), (0.50, (0.0, 0.0, 0.0)))
    _brazos_sueltos(m, [(0.00, (-4.0, 0.0, 6.0), 14.0), (0.08, (-30.0, 0.0, 26.0), 30.0), (0.22, (-24.0, 0.0, 30.0), 26.0),
                        (0.34, (-26.0, 0.0, 22.0), 30.0), (0.50, (-4.0, 0.0, 6.0), 14.0)])
    # los pies: despegan, vuelan un poco y caen detras (la cadera ya se ha movido; los pies, en los ejes del cuerpo)
    pd = A.Curva([(0.00, (-2.1, 0.0, -0.4)), (0.06, (-2.1, 0.0, -0.4)), (0.14, (-2.1, 1.6, 0.4)), (0.24, (-2.1, 1.2, -0.6)),
                  (0.30, (-2.1, 0.0, -1.2)), (0.50, (-2.1, 0.0, -0.4))])
    pi = A.Curva([(0.00, (2.1, 0.0, 0.6)), (0.07, (2.1, 0.0, 0.6)), (0.15, (2.1, 2.0, 1.6)), (0.25, (2.1, 1.0, 1.0)),
                  (0.31, (2.1, 0.0, 0.6)), (0.50, (2.1, 0.0, 0.6))])
    m.ik("pierna_d", lambda t: pd(t), (-0.15, 0.0, 1.0))
    m.ik("pierna_i", lambda t: pi(t), (0.15, 0.0, 1.0))
    return m


# la guardia con la espada: la mano derecha delante del pecho, la hoja cruzada hacia arriba y a la izquierda, el filo hacia
# fuera; el antebrazo izquierdo levantado detras de la hoja
BLOQ_MANO = (-3.4, 19.6, 7.6)
BLOQ_HOJA = (0.62, 0.72, 0.30)
BLOQ_FILO = (0.0, 0.25, 1.0)
BLOQ_CODO = (-1.0, -0.6, -0.2)


class Guardia:
    """La guardia de un tipo de arma: la mano (el agarre), la hoja, el filo y el codo en guardia (bloqueando) y en la guardia de
    siempre (a la que vuelve despues de desviar), el brazo izquierdo (giro y codo) y lo que se aparta la mano al parar un golpe
    y al desviarlo."""
    def __init__(self, tipo, mano, hoja, filo, codo, g_mano, g_hoja, g_filo, g_codo, brazo_i=((-62.0, -26.0, -6.0), 86.0),
                 empuje=(-0.4, 1.4, -3.0), desvio_mano=(-8.0, 22.0, 6.0), desvio_hoja=(-0.70, 0.62, 0.36),
                 desvio_fin=(-10.0, 21.0, 4.0), desvio_hoja_fin=(-0.82, 0.40, 0.42), dos=None, vista="espada",
                 ajustar=None, desvio_giro=1.0):
        """`dos`: las de dos manos (parte 13a5: (lo que hay de una mano a la otra, los hombros); todo en los ejes del pecho y
        cada agarre ajustado con `ajustar(agarre, hoja, filo)` para que lleguen las dos manos)."""
        self.dos, self.vista, self.ajustar = dos, vista, ajustar
        # lo que se vuelve el cuerpo al desviar (1: como con la espada, hacia la izquierda; menos, menos; las de dos manos)
        self.desvio_giro = desvio_giro
        if ajustar:
            mano = ajustar(mano, hoja, filo)
            g_mano = ajustar(g_mano, g_hoja, g_filo)
            desvio_mano = ajustar(desvio_mano, desvio_hoja, (-0.4, 0.0, 0.9))
            desvio_fin = ajustar(desvio_fin, desvio_hoja_fin, g_filo)
        self.tipo, self.mano, self.hoja, self.filo, self.codo = tipo, mano, hoja, filo, codo
        self.g_mano, self.g_hoja, self.g_filo, self.g_codo = g_mano, g_hoja, g_filo, g_codo
        self.brazo_i, self.empuje = brazo_i, empuje
        self.desvio_mano, self.desvio_hoja, self.desvio_fin, self.desvio_hoja_fin = desvio_mano, desvio_hoja, desvio_fin, \
            desvio_hoja_fin


def _arma(m, g, mano, hoja, filo, codo):
    """La mano del arma (y, con las de dos manos, las dos en los ejes del pecho, con las claves ajustadas para que lleguen las
    dos manos tambien entre una y otra: `dosmanos.ajustar_claves`)."""
    m.espada = True
    m.vista = g.vista
    if g.dos:
        import dosmanos as DM
        def claves(x):
            return x if isinstance(x, list) else None
        ks = [claves(x) for x in (mano, hoja, filo, codo)]
        if callable(mano) or all(k is None for k in ks):
            m.arma("d", mano, hoja, filo, codo, marco="pecho")
        else:
            # todas las claves en los mismos tiempos (las que no cambian, con su valor en cada uno)
            ts = sorted({t for k in ks if k for t, _ in k})
            def en(x, t):
                if not isinstance(x, list):
                    return x
                import animar as A
                return tuple(A.Curva([(c[0], c[1]) for c in x])(t))
            juntas = [(t, en(mano, t), en(hoja, t), en(filo, t), en(codo, t)) for t in ts]
            aj = DM.ajustar_claves(juntas, g.dos[0], g.dos[1])
            m.arma("d", [(t, G) for t, G, _, _, _ in aj], [(t, h) for t, _, h, _, _ in aj], [(t, f) for t, _, _, f, _ in aj],
                   [(t, c) for t, _, _, _, c in aj], marco="pecho")
        m.dos_manos(*g.dos)
    else:
        m.arma("d", mano, hoja, filo, codo)


def bloquear(g):
    """En guardia (en bucle; el juego la pone en el cuerpo de arriba encima de quieto o andando): el arma delante, el cuerpo
    encogido detras, el brazo izquierdo levantado y respirando."""
    T = 2.0
    m = Mov(g.tipo + "_bloquear", T)
    m.giro_f("cintura", lambda t: (6.0, -8.0, 0.0))
    m.giro_f("pecho", lambda t: (6.0 + 1.0 * math.sin(2 * math.pi * 2 * t / T), -6.0, 0.0))
    m.giro_f("cabeza", lambda t: (-10.0, 14.0, 0.0))
    sube = lambda t: 0.2 * math.sin(2 * math.pi * 2 * t / T)  # noqa: E731
    _arma(m, g, lambda t: np.array(g.mano) + (0.0, sube(t), 0.0), g.hoja, g.filo, g.codo)
    if not g.dos:
        m.giro_f("brazo_i", lambda t: g.brazo_i[0])
        m.giro_f("antebrazo_i", lambda t: (-g.brazo_i[1], 0.0, 0.0))
    return pies_quietos(m, ancho=2.3, delante_i=1.6, delante_d=-1.2, abre=12.0)


def bloquear_golpe(g):
    """El golpe parado (0,35 s): el arma y el cuerpo empujados hacia atras, y vuelve a la guardia."""
    L = 0.35
    m = Mov(g.tipo + "_bloquear_golpe", L, bucle=False)
    m.giro("cadera", (0.00, (0.0, -4.0, 0.0)), (0.06, (-8.0, -6.0, 0.0)), (0.35, (0.0, -4.0, 0.0)))
    m.mover("cadera", (0.00, (0.0, -0.8, 0.0)), (0.06, (0.0, -1.8, -1.2)), (0.35, (0.0, -0.8, 0.0)))
    m.giro("cintura", (0.00, (6.0, -8.0, 0.0)), (0.06, (-4.0, -12.0, 0.0)), (0.35, (6.0, -8.0, 0.0)))
    m.giro("pecho", (0.00, (6.0, -6.0, 0.0)), (0.06, (-6.0, -10.0, 0.0)), (0.35, (6.0, -6.0, 0.0)))
    m.giro("cabeza", (0.00, (-10.0, 14.0, 0.0)), (0.06, (6.0, 18.0, 0.0)), (0.35, (-10.0, 14.0, 0.0)))
    hoja_atras = np.array(g.hoja) + (-0.06, 0.08, -0.12)
    hoja_atras = hoja_atras / np.linalg.norm(hoja_atras)
    empujada = np.array(g.mano) + g.empuje
    if g.ajustar:
        empujada = g.ajustar(empujada, hoja_atras, g.filo)
    _arma(m, g, [(0.00, g.mano), (0.06, tuple(empujada)), (0.35, g.mano)],
          [(0.00, g.hoja), (0.06, tuple(hoja_atras)), (0.35, g.hoja)], g.filo, g.codo)
    if not g.dos:
        bi = g.brazo_i[0]
        m.giro("brazo_i", (0.00, bi), (0.06, (bi[0] + 8.0, bi[1] + 4.0, bi[2] + 4.0)), (0.35, bi))
        m.giro("antebrazo_i", (0.00, (-g.brazo_i[1], 0.0, 0.0)), (0.35, (-g.brazo_i[1], 0.0, 0.0)))
    return pies_quietos(m, ancho=2.3, delante_i=1.6, delante_d=-1.2, abre=12.0)


def desvio(g):
    """El desvio (parar el golpe en el momento justo, 0,45 s): el arma sale hacia fuera y a la derecha apartando el golpe, el
    cuerpo se vuelve con ella y queda abierto un instante, listo para devolverlo."""
    L = 0.45
    m = Mov(g.tipo + "_desvio", L, bucle=False)
    k = g.desvio_giro
    m.giro("cadera", (0.00, (0.0, -4.0, 0.0)), (0.08, (2.0, 10.0 * k, 0.0)), (0.22, (2.0, 14.0 * k, 0.0)), (0.45, (0.0, -10.0, 0.0)))
    m.mover("cadera", (0.00, (0.0, -0.8, 0.0)), (0.08, (0.0, -1.6, 0.6)), (0.45, (0.0, -0.9, 0.0)))
    m.giro("cintura", (0.00, (6.0, -8.0, 0.0)), (0.08, (4.0, 12.0 * k, 0.0)), (0.22, (4.0, 16.0 * k, 0.0)),
           (0.45, (2.0, -4.0, 0.0)))
    m.giro("pecho", (0.00, (6.0, -6.0, 0.0)), (0.08, (2.0, 16.0 * k, 0.0)), (0.22, (2.0, 20.0 * k, 0.0)), (0.45, (-1.0, -2.0, 0.0)))
    m.giro("cabeza", (0.00, (-10.0, 14.0, 0.0)), (0.08, (-6.0, -18.0 * k, 0.0)), (0.45, (-2.0, 10.0, 0.0)))
    _arma(m, g, [(0.00, g.mano), (0.08, g.desvio_mano), (0.22, g.desvio_fin), (0.45, g.g_mano)],
          [(0.00, g.hoja), (0.08, g.desvio_hoja), (0.22, g.desvio_hoja_fin), (0.45, g.g_hoja)],
          [(0.00, g.filo), (0.08, (-0.4, 0.0, 0.9)), (0.45, g.g_filo)],
          [(0.00, g.codo), (0.08, (-1.0, -0.3, -0.4)), (0.45, g.g_codo)])
    if not g.dos:
        m.giro("brazo_i", (0.00, g.brazo_i[0]), (0.08, (-20.0, -4.0, 26.0)), (0.45, (-10.0, -6.0, 9.0)))
        m.giro("antebrazo_i", (0.00, (-86.0, 0.0, 0.0)), (0.08, (-30.0, 0.0, 0.0)), (0.45, (-26.0, 0.0, 0.0)))
    return pies_quietos(m, ancho=2.3, delante_i=1.8, delante_d=-1.4, abre=12.0)


def guardia_rota():
    """La guardia rota (1,1 s): el golpe le abre los brazos y le echa hacia atras; da un paso atras, se encorva y se recupera
    despacio."""
    L = 1.1
    m = Mov("guardia_rota", L, bucle=False)
    m.espada = True
    m.giro("cadera", (0.00, (0.0, 0.0, 0.0)), (0.08, (-10.0, 6.0, 0.0)), (0.30, (-5.0, 8.0, 0.0)), (0.55, (8.0, 2.0, 0.0)),
           (0.85, (6.0, 0.0, 0.0)), (1.10, (1.0, 0.0, 0.0)))
    m.mover("cadera", (0.00, (0.0, -0.6, 0.0)), (0.08, (0.0, -0.4, -1.6)), (0.30, (0.0, -1.4, -1.2)), (0.55, (0.0, -2.6, 0.0)),
            (0.85, (0.0, -1.8, 0.0)), (1.10, (0.0, 0.0, 0.0)))
    m.giro("cintura", (0.00, (2.0, 0.0, 0.0)), (0.08, (-8.0, 0.0, 0.0)), (0.55, (8.0, 0.0, 0.0)), (1.10, (0.0, 0.0, 0.0)))
    m.giro("pecho", (0.00, (2.0, 0.0, 0.0)), (0.08, (-12.0, 4.0, 0.0)), (0.30, (-6.0, 4.0, 0.0)), (0.55, (9.0, 0.0, 0.0)),
           (0.85, (6.0, 0.0, 0.0)), (1.10, (0.0, 0.0, 0.0)))
    m.giro("cabeza", (0.00, (0.0, 0.0, 0.0)), (0.08, (24.0, -6.0, 0.0)), (0.30, (10.0, -4.0, 0.0)), (0.55, (-10.0, 0.0, 0.0)),
           (1.10, (0.0, 0.0, 0.0)))
    m.arma("d", [(0.00, BLOQ_MANO), (0.08, (-9.0, 24.0, 2.0)), (0.30, (-9.5, 22.0, 1.0)), (0.55, (-7.0, 13.0, 3.0)),
                 (0.85, (-6.6, 13.6, 2.0)), (1.10, E.GUARDIA_MANO)],
           [(0.00, BLOQ_HOJA), (0.08, (-0.5, 0.8, -0.3)), (0.30, (-0.6, 0.7, -0.4)), (0.55, (-0.1, -0.6, 0.8)),
            (1.10, E.GUARDIA_HOJA)],
           [(0.00, BLOQ_FILO), (0.08, (0.0, 0.3, -0.9)), (0.55, (0.0, -0.8, -0.6)), (1.10, E.GUARDIA_FILO)],
           [(0.00, BLOQ_CODO), (0.08, (-1.0, 0.2, -0.6)), (0.55, (-0.8, -0.6, -0.2)), (1.10, E.GUARDIA_CODO)])
    m.giro("brazo_i", (0.00, (-62.0, -26.0, -6.0)), (0.08, (-70.0, 0.0, 40.0)), (0.30, (-40.0, 0.0, 34.0)),
           (0.55, (-10.0, 0.0, 12.0)), (1.10, (-10.0, -6.0, 9.0)))
    m.giro("antebrazo_i", (0.00, (-86.0, 0.0, 0.0)), (0.08, (-20.0, 0.0, 0.0)), (0.55, (-30.0, 0.0, 0.0)),
           (1.10, (-26.0, 0.0, 0.0)))
    pd = A.Curva([(0.00, (-2.3, 0.0, -1.2)), (0.10, (-2.3, 0.0, -1.2)), (0.20, (-2.3, 1.6, -2.4)), (0.30, (-2.3, 0.0, -3.4)),
                  (0.80, (-2.3, 0.0, -3.4)), (0.92, (-2.3, 1.0, -2.2)), (1.10, (-2.1, 0.0, -0.4))])
    pi = A.Curva([(0.00, (2.3, 0.0, 1.6)), (0.60, (2.3, 0.0, 1.6)), (1.10, (2.1, 0.0, 0.6))])
    m.ik("pierna_d", lambda t: pd(t), (-0.2, 0.0, 1.0))
    m.ik("pierna_i", lambda t: pi(t), (0.2, 0.0, 1.0))
    return m


def _tambaleo(nombre, L, fuerza):
    """El golpe recibido: la cabeza y el pecho se van hacia atras (y a un lado), un paso atras para no caer y vuelve."""
    m = Mov(nombre, L, bucle=False)
    f = fuerza
    a, b, c = 0.06 * L / 0.45, 0.22 * L / 0.45, 0.45 * L / 0.45
    m.giro("cadera", (0.0, (0.0, 0.0, 0.0)), (a, (-5.0 * f, 4.0 * f, 2.0 * f)), (b, (4.0 * f, 0.0, 0.0)), (c, (0.0, 0.0, 0.0)))
    m.mover("cadera", (0.0, (0.0, 0.0, 0.0)), (a, (0.0, -0.6 * f, -1.2 * f)), (b, (0.0, -1.6 * f, -0.6 * f)),
            (c, (0.0, 0.0, 0.0)))
    m.giro("pecho", (0.0, (0.0, 0.0, 0.0)), (a, (-10.0 * f, 8.0 * f, 4.0 * f)), (b, (6.0 * f, 2.0 * f, 0.0)),
           (c, (0.0, 0.0, 0.0)))
    m.giro("cintura", (0.0, (0.0, 0.0, 0.0)), (a, (-5.0 * f, 4.0 * f, 0.0)), (b, (3.0 * f, 0.0, 0.0)), (c, (0.0, 0.0, 0.0)))
    m.giro("cabeza", (0.0, (0.0, 0.0, 0.0)), (a, (-14.0 * f, -10.0 * f, 6.0 * f)), (b, (6.0 * f, 0.0, 0.0)),
           (c, (0.0, 0.0, 0.0)))
    _brazos_sueltos(m, [(0.0, (-4.0, 0.0, 6.0), 14.0), (a, (-40.0 * f, 0.0, 30.0 * f), 40.0), (b, (-10.0, 0.0, 16.0), 24.0),
                        (c, (-4.0, 0.0, 6.0), 14.0)])
    pd = A.Curva([(0.0, (-2.1, 0.0, -0.4)), (a, (-2.1, 0.0, -0.4)), ((a + b) / 2, (-2.2, 1.4 * f, -1.4 * f)),
                  (b, (-2.2, 0.0, -2.2 * f)), (b + (c - b) * 0.5, (-2.2, 0.0, -2.2 * f)), (c, (-2.1, 0.0, -0.4))])
    m.ik("pierna_d", lambda t: pd(t), (-0.15, 0.0, 1.0))
    m.ik("pierna_i", (2.1, 0.0, 0.6), (0.15, 0.0, 1.0))
    return m


def tambaleo():
    return _tambaleo("tambaleo", 0.45, 1.0)


def tambaleo_fuerte():
    return _tambaleo("tambaleo_fuerte", 0.95, 1.7)


GUARDIAS = {"espada": Guardia("espada", BLOQ_MANO, BLOQ_HOJA, BLOQ_FILO, BLOQ_CODO, E.GUARDIA_MANO, E.GUARDIA_HOJA,
                              E.GUARDIA_FILO, E.GUARDIA_CODO)}


def guardias():
    """Las guardias de todos los tipos (las de cada arma las pone su modulo)."""
    import katana
    import daga
    import mandoble
    import lanza
    g = dict(GUARDIAS)
    g["katana"] = katana.GUARDIA
    g["daga"] = daga.GUARDIA
    g["mandoble"] = mandoble.GUARDIA
    g["lanza"] = lanza.GUARDIA
    import hacha
    g["hacha"] = hacha.guardia_de("hacha")
    g["maza"] = hacha.guardia_de("maza")
    return {k: v for k, v in g.items() if v is not None}


def todas():
    movs = [rodar(), paso_atras(), guardia_rota(), tambaleo(), tambaleo_fuerte()]
    for g in guardias().values():
        movs += [bloquear(g), bloquear_golpe(g), desvio(g)]
    return movs
