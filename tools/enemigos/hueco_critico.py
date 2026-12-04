"""Los golpes criticos que recibe el soldado hueco (parte 13b3; el formulario de los enemigos: los criticos "con su animacion", por
la espalda, con la guardia rota y tras el desvio), a la vez que el caballero da los suyos (`tools/combate/criticos.py`: con los
mismos tiempos, asi casan):

    critico_espalda_recibe   por la espalda (el caballero detras, a 0,72): le agarran (0,15), la hoja entra (0,38) y se arquea,
                             ensartado se le doblan las rodillas, se la sacan y le empujan (1,05): cae de rodillas y de cara al
                             suelo (tendido desde 2,0) y, si sigue vivo, se levanta (de 2,7 a 4,0)
    critico_frente_recibe    de frente (abierto; el caballero delante, a 0,85): la hoja en la tripa (0,38), se dobla sobre ella y
                             le levanta; la patada (1,05) le tira de espaldas (tendido desde 1,75) y se levanta (de 2,6 a 4,2)
    critico_espalda_golpe_recibe   con el hacha o la maza por la espalda (a 0,80): la patada en la corva le hinca de rodilla, el
                             primer golpe en lo alto de la espalda le dobla y el segundo le tira de cara al suelo (tendido desde
                             1,40); se levanta como el de la espalda
    critico_frente_golpe_recibe    con el hacha o la maza de frente (a 1,30): se hinca de rodilla doblado, el golpe le aplasta y se
                             queda clavado; al arrancarlo cae de cara (tendido desde 1,48) y se levanta

Las de la espada valen tambien para el mandoble y la lanza (el caballero, mas lejos). Las del hacha acaban como la de la espalda:
lo de despues de caer de cara al suelo es comun (`_cola_cara`). La espada del soldado de rodillas cuelga sin fuerza con la punta
justo sobre el suelo (`_Quieta.colgando`; de frente, a su lado: delante esta el caballero).

El cuerpo, por claves explicitas (`_cuerpo`: la cadera —donde va y su giro—, la cintura, el pecho, el cuello y la cabeza); las
manos con lo que llevan, en los ejes del pecho (como las demas), y donde tienen que quedarse quietas en el suelo (al levantarse)
se pasan desde los ejes del cuerpo con lo que hace el cuerpo en ese momento (`_quieta`); los pies con IK y su giro (rodillas en el
suelo: la punta del pie apoyada). Lo que usa el juego, en `COMBATE`: `tendido` (desde cuando esta en el suelo: si muere ahi, se
queda tendido y se deshace en ceniza) y `avance` (el empujon y la patada le mueven de verdad).

    python3 tools/enemigos/hueco_critico.py --vistas DIR [--solo critico_espalda_recibe]
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import hueco_mov as HM  # noqa: E402
from movimientos import Mov  # noqa: E402

TOB = HM.TOBILLO_Y
# la guardia (la animacion "guardia"): de donde se empieza y adonde se vuelve
G_CUERPO = ((0.0, -1.5, -0.2), (6.0, -14.0, 0.0), (4.0, 6.0, 0.0), (5.0, 4.0, 0.0), (3.0, 0.0, 0.0), (-8.0, 4.0, 0.0))
G_PIE_D, G_PIE_I = (-2.3, TOB, -2.2), (1.6, TOB, 2.4)
# tendido de cara al suelo (el final de la animacion "muerte") y boca arriba
CARA = ((0.0, -13.05, 4.6), (89.0, 3.0, 4.0), (0.0, 0.0, 0.0), (-2.0, 0.0, 0.0), (-12.0, 0.0, 0.0), (-6.0, 66.0, 4.0))
ESPALDAS = ((0.0, -12.9, -4.4), (-88.0, -4.0, -3.0), (2.0, 0.0, 0.0), (4.0, 0.0, 0.0), (10.0, 0.0, 0.0), (6.0, -40.0, -6.0))

# lo que usa el juego (segundos): tendido (desde cuando esta en el suelo) y el empujon o la patada (de cuando a cuando y cuanto,
# en bloques: + adelante); los golpes los da el caballero (sus clips: 0,38 y 1,05)
COMBATE = {"critico_espalda_recibe": {"tendido": (2.0,), "avance": (1.05, 1.42, 0.55)},
           "critico_frente_recibe": {"tendido": (1.75,), "avance": (1.05, 1.45, -1.25)},
           "critico_espalda_golpe_recibe": {"tendido": (1.40,), "avance": (1.05, 1.35, 0.25)},
           "critico_frente_golpe_recibe": {"tendido": (1.48,), "avance": (1.05, 1.40, -0.15)}}


def _cuerpo(m, claves):
    """El cuerpo por claves (t, donde va la cadera, su giro, la cintura, el pecho, el cuello, la cabeza)."""
    m.mover("cadera", *[(c[0], c[1]) for c in claves])
    for k, h in enumerate(("cadera", "cintura", "pecho", "cuello", "cabeza")):
        m.giro(h, *[(c[0], c[2 + k]) for c in claves])


class _Quieta:
    """Para poner las manos quietas en un sitio del cuerpo (el suelo): pasa un punto y una direccion de los ejes del cuerpo a los
    del pecho con el cuerpo de esas claves en ese momento."""

    def __init__(self, nombre, L, claves):
        import hueco as H
        self.esq = H.esqueleto()
        self.m = Mov(nombre + "_cuerpo", L, bucle=False)
        _cuerpo(self.m, claves)

    def _W(self, t):
        return self.esq.mundo(self.m.pose(t, self.esq))["pecho"]

    def punto(self, t, p):
        return tuple(float(x) for x in (np.linalg.inv(self._W(t)) @ np.array([*p, 1.0]))[:3])

    def dir(self, t, v):
        R = self._W(t)[:3, :3]
        v = np.linalg.inv(R) @ np.asarray(v, float)
        return tuple(float(x) for x in v / np.linalg.norm(v))

    def mano(self, t, agarre, hoja, filo, codo):
        """Una clave de la mano (t, agarre, hoja, filo, codo) dada en los ejes del cuerpo."""
        return (t, self.punto(t, agarre), self.dir(t, hoja), self.dir(t, filo), self.dir(t, codo))

    def hombro(self, t, lado="d"):
        """Donde esta el hombro (en los ejes del cuerpo) en ese momento."""
        s = -1.0 if lado == "d" else 1.0
        return (self._W(t) @ np.array([s * 3.05, 25.0, -0.3, 1.0]))[:3]

    def colgando(self, t, bajo=8.2, delante=1.8, afuera=-0.9, largo=17.0, suelo=0.8, ladeo=-0.2):
        """La mano derecha que cuelga del hombro sin fuerza (`bajo` pixeles por debajo, `delante` hacia delante) con el arma
        hacia delante y abajo (y hacia su derecha, `ladeo`): la punta justo sobre el suelo (a `suelo`), nunca dentro."""
        g = self.hombro(t, "d") + np.array([afuera, -bajo, delante])
        hy = max(-0.75, min(0.2, (suelo - g[1]) / largo))
        hz = math.sqrt(max(0.0, 1.0 - hy * hy - ladeo * ladeo))
        hoja = (ladeo, hy, hz if ladeo > -0.8 else -hz)
        filo = np.cross(np.array([1.0, 0.0, 0.0]), hoja)
        filo = filo / np.linalg.norm(filo)
        if filo[1] > 0:
            filo = -filo
        return self.mano(t, tuple(g), hoja, tuple(filo), (-0.6, -0.6, -0.4))


def _pies(m, d, i, polo_d, polo_i, pie_d, pie_i):
    """Los pies por claves: los tobillos (t, (x, y, z)), hacia donde las rodillas (t, (x, y, z)) y el giro del pie (t, grados x)."""
    cd, ci = A.Curva([(t, v) for t, v in d]), A.Curva([(t, v) for t, v in i])
    pd, pi = A.Curva([(t, v) for t, v in polo_d]), A.Curva([(t, v) for t, v in polo_i])
    gd, gi = A.Curva([(t, (g, 0.0, 0.0)) for t, g in pie_d]), A.Curva([(t, (g, 0.0, 0.0)) for t, g in pie_i])
    m.ik("pierna_d", lambda t: cd(t), lambda t: pd(t))
    m.ik("pierna_i", lambda t: ci(t), lambda t: pi(t))
    m.pie("d", lambda t: tuple(gd(t)))
    m.pie("i", lambda t: tuple(gi(t)))


# ------------------------------------------------------------------ la cola: de cara al suelo y se levanta (comun)

def _cola_cara(t0):
    """Lo de despues de caer de cara al suelo (desde t0, tendido como `CARA`): el cuerpo, las manos (funciones de la `_Quieta`
    del clip entero: apoyan en el suelo al levantarse), los pies, hacia donde las rodillas y el giro de los pies; dura 2,0."""
    T = lambda d: round(t0 + d, 4)  # noqa: E731
    L = T(2.0)
    C = [(T(0.0),) + CARA, (T(0.70),) + CARA,
         # se levanta: las manos en el suelo, empuja, de rodillas, un pie delante y arriba
         (T(0.95), (0.0, -12.0, 4.0), (74.0, 2.0, 2.0), (2.0, 0.0, 0.0), (-6.0, 0.0, 0.0), (-10.0, 0.0, 0.0), (-14.0, 10.0, 0.0)),
         (T(1.20), (0.0, -8.6, 1.2), (44.0, 0.0, 0.0), (6.0, 0.0, 0.0), (4.0, 0.0, 0.0), (-6.0, 0.0, 0.0), (-18.0, 0.0, 0.0)),
         (T(1.45), (0.0, -6.6, -0.4), (8.0, -6.0, 0.0), (6.0, 0.0, 0.0), (6.0, 0.0, 0.0), (0.0, 0.0, 0.0), (-10.0, 0.0, 0.0)),
         (T(1.75), (0.0, -2.8, -0.4), (10.0, -10.0, 0.0), (6.0, 4.0, 0.0), (6.0, 2.0, 0.0), (2.0, 0.0, 0.0), (-8.0, 2.0, 0.0)),
         (L,) + G_CUERPO]

    def espada(q):
        return [(T(0.0), (-6.8, 31.0, 2.5), (-0.42, 0.91, 0.0), (-0.91, -0.42, 0.0), (-0.6, 0.0, -0.8)),
                (T(0.70), (-6.8, 31.0, 2.5), (-0.42, 0.91, 0.0), (-0.91, -0.42, 0.0), (-0.6, 0.0, -0.8)),
                # la mano en el suelo bajo el hombro y empuja (quieta en el suelo mientras sube el cuerpo)
                q.mano(T(0.95), (-5.6, 1.1, 12.4), (-0.2, 0.0, 0.98), (-0.98, 0.0, -0.2), (-0.6, 0.6, -0.5)),
                q.mano(T(1.06), (-5.6, 1.1, 12.4), (-0.2, 0.0, 0.98), (-0.98, 0.0, -0.2), (-0.6, 0.6, -0.5)),
                (T(1.22), (-5.4, 17.4, 5.0), (-0.3, 0.7, 0.65), (0.0, -0.68, 0.73), (-0.5, -0.8, -0.3)),
                (T(1.45), (-5.0, 16.2, 4.2), (-0.25, 0.05, 0.97), (0.0, -1.0, 0.05), (-0.5, -0.8, -0.3)),
                (T(1.75),) + HM._fija(HM.ESPADA_LISTA, (0.0, -0.6, 0.0)),
                (L,) + HM.ESPADA_LISTA]

    def escudo(q):
        return [(T(0.0), (6.8, 30.6, 2.8), (0.2, 0.25, 0.95), (0.95, -0.25, 0.0), (0.6, 0.0, -0.8)),
                (T(0.70), (6.8, 30.6, 2.8), (0.2, 0.25, 0.95), (0.95, -0.25, 0.0), (0.6, 0.0, -0.8)),
                q.mano(T(0.95), (5.6, 1.3, 12.2), (0.0, -1.0, 0.1), (0.2, 0.0, 0.98), (0.6, 0.6, -0.5)),
                q.mano(T(1.06), (5.6, 1.3, 12.2), (0.0, -1.0, 0.1), (0.2, 0.0, 0.98), (0.6, 0.6, -0.5)),
                (T(1.22), (5.0, 17.6, 5.4), (0.1, 0.9, 0.4), (-0.5, -0.3, 0.8), (0.9, -0.5, -0.3)),
                (T(1.45), (4.6, 17.0, 4.6), (0.08, 1.0, 0.1), (-0.7, -0.1, 0.7), (1.0, -0.5, -0.3)),
                (T(1.75),) + HM._fija(HM.ESCUDO_GUARDIA, (0.0, -0.6, 0.0)),
                (L,) + HM.ESCUDO_GUARDIA]

    pie_d = [(T(0.0), (-2.2, 1.25, -9.4)), (T(0.95), (-2.2, 1.25, -9.2)), (T(1.20), (-2.1, 1.3, -6.0)),
             (T(1.45), (-2.1, 1.3, -5.2)), (T(1.75), (-2.2, 1.9, -2.8)), (L, G_PIE_D)]
    pie_i = [(T(0.0), (2.2, 1.25, -9.4)), (T(0.95), (2.2, 1.25, -9.2)), (T(1.20), (2.1, 1.3, -6.0)), (T(1.32), (2.0, 2.6, -1.0)),
             (T(1.45), (1.9, TOB, 3.0)), (T(1.75), (1.7, TOB, 2.6)), (L, G_PIE_I)]
    polo_d = [(T(0.0), (-0.2, -1.0, 0.2)), (T(0.95), (-0.2, -1.0, 0.2)), (T(1.20), (-0.2, -0.8, 0.6)),
              (T(1.45), (-0.2, -0.7, 0.7)), (T(1.75), (-0.2, 0.0, 1.0)), (L, (-0.2, 0.0, 1.0))]
    polo_i = [(T(0.0), (0.2, -1.0, 0.2)), (T(0.95), (0.2, -1.0, 0.2)), (T(1.20), (0.2, -0.8, 0.6)), (T(1.32), (0.2, 0.0, 1.0)),
              (L, (0.2, 0.0, 1.0))]
    g_d = [(T(0.0), 96.0), (T(0.95), 92.0), (T(1.20), 70.0), (T(1.45), 58.0), (T(1.75), 18.0), (L, 0.0)]
    g_i = [(T(0.0), 96.0), (T(0.95), 92.0), (T(1.20), 70.0), (T(1.32), 20.0), (T(1.45), 0.0), (L, 0.0)]
    return L, C, espada, escudo, pie_d, pie_i, polo_d, polo_i, g_d, g_i


# ------------------------------------------------------------------ por la espalda

def espalda():
    L = 4.0
    m = Mov("critico_espalda_recibe", L, bucle=False)
    C = [(0.00,) + G_CUERPO,
         # le agarran: se endereza de golpe
         (0.15, (0.0, -1.0, -0.4), (2.0, -6.0, 0.0), (0.0, 2.0, 0.0), (-3.0, 0.0, 0.0), (-4.0, 0.0, 0.0), (-14.0, -8.0, 0.0)),
         # la hoja entra: se arquea hacia atras, la cadera adelante, la cabeza atras
         (0.38, (0.0, -1.0, 2.2), (-4.0, -4.0, 0.0), (-7.0, 0.0, 0.0), (-13.0, 0.0, 2.0), (-12.0, 0.0, 0.0), (-24.0, 0.0, 4.0)),
         (0.50, (0.0, -1.3, 1.9), (-3.0, -3.0, 0.0), (-5.0, 0.0, 0.0), (-10.0, 0.0, -2.0), (-8.0, 0.0, 0.0), (-17.0, 6.0, -4.0)),
         (0.62, (0.0, -1.9, 1.5), (-2.0, -2.0, 0.0), (-4.0, 0.0, 0.0), (-8.0, 0.0, 2.0), (-4.0, 0.0, 0.0), (-8.0, -4.0, 4.0)),
         # ensartado: se le doblan las rodillas y la cabeza cae
         (0.85, (0.0, -3.2, 0.2), (3.0, -2.0, 0.0), (2.0, 0.0, 0.0), (2.0, 0.0, 0.0), (8.0, 0.0, 0.0), (14.0, 2.0, 2.0)),
         (1.05, (0.0, -3.7, 0.2), (6.0, -2.0, 0.0), (4.0, 0.0, 0.0), (4.0, 0.0, 0.0), (10.0, 0.0, 0.0), (18.0, 0.0, 0.0)),
         # se la sacan y le empujan: se va adelante, da un traspie y cae de rodillas
         (1.20, (0.0, -4.4, 1.6), (22.0, 0.0, 2.0), (10.0, 0.0, 0.0), (10.0, 0.0, 0.0), (2.0, 0.0, 0.0), (-8.0, 10.0, 0.0)),
         (1.40, (0.0, -7.0, -0.2), (14.0, 4.0, 2.0), (14.0, 0.0, 0.0), (16.0, 0.0, 0.0), (16.0, 0.0, 0.0), (10.0, 12.0, 0.0)),
         # y de cara al suelo (como al morir), con un rebote
         (1.72, (0.0, -12.6, 4.2), (84.0, 4.0, 4.0), (4.0, 0.0, 0.0), (2.0, 0.0, 0.0), (8.0, 0.0, 0.0), (0.0, 30.0, 0.0)),
         (1.80, (0.0, -13.2, 4.6), (91.0, 3.0, 4.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (-6.0, 0.0, 0.0), (-10.0, 62.0, 0.0)),
         (1.90, (0.0, -12.9, 4.6), (88.0, 3.0, 4.0), (0.0, 0.0, 0.0), (-2.0, 0.0, 0.0), (-10.0, 0.0, 0.0), (-6.0, 66.0, 4.0)),
         (2.00,) + CARA,
         (2.70,) + CARA,
         # se levanta: las manos en el suelo, empuja, de rodillas, un pie delante y arriba
         (2.95, (0.0, -12.0, 4.0), (74.0, 2.0, 2.0), (2.0, 0.0, 0.0), (-6.0, 0.0, 0.0), (-10.0, 0.0, 0.0), (-14.0, 10.0, 0.0)),
         (3.20, (0.0, -8.6, 1.2), (44.0, 0.0, 0.0), (6.0, 0.0, 0.0), (4.0, 0.0, 0.0), (-6.0, 0.0, 0.0), (-18.0, 0.0, 0.0)),
         (3.45, (0.0, -6.6, -0.4), (8.0, -6.0, 0.0), (6.0, 0.0, 0.0), (6.0, 0.0, 0.0), (0.0, 0.0, 0.0), (-10.0, 0.0, 0.0)),
         (3.75, (0.0, -2.8, -0.4), (10.0, -10.0, 0.0), (6.0, 4.0, 0.0), (6.0, 2.0, 0.0), (2.0, 0.0, 0.0), (-8.0, 2.0, 0.0)),
         (L,) + G_CUERPO]
    _cuerpo(m, C)
    q = _Quieta(m.nombre, L, C)
    # el arma (la mano derecha) y el escudo, en los ejes del pecho
    HM._espada(m, [(0.00,) + HM.ESPADA_LISTA,
                   (0.15, (-4.6, 17.6, 3.6), (-0.2, 0.3, 0.93), (0.0, -0.93, 0.3), (-0.7, -0.8, -0.4)),
                   # el brazo despedido afuera al entrar la hoja
                   (0.38, (-8.8, 20.4, 2.2), (-0.76, -0.12, 0.64), (-0.1, -0.99, 0.0), (-0.6, -0.5, -0.6)),
                   (0.55, (-8.0, 18.6, 2.6), (-0.62, -0.22, 0.75), (0.0, -0.96, -0.28), (-0.6, -0.7, -0.4)),
                   # cuelga sin fuerza
                   (0.85, (-5.6, 14.4, 2.8), (-0.35, -0.2, 0.91), (0.0, -0.98, -0.2), (-0.4, -0.9, -0.2)),
                   (1.05, (-5.4, 14.0, 2.8), (-0.35, -0.22, 0.91), (0.0, -0.97, -0.24), (-0.4, -0.9, -0.2)),
                   (1.20, (-6.4, 17.6, 6.4), (-0.3, 0.55, 0.78), (0.0, -0.82, 0.57), (-0.6, -0.6, -0.5)),
                   (1.40, (-6.0, 17.2, 6.0), (-0.35, 0.5, 0.79), (0.0, -0.85, 0.53), (-0.5, -0.8, -0.3)),
                   # de cara al suelo: los brazos por delante, el arma en el suelo
                   (1.72, (-6.2, 28.0, 2.6), (-0.4, 0.92, 0.0), (-0.92, -0.4, 0.0), (-0.6, 0.0, -0.8)),
                   (2.00, (-6.8, 31.0, 2.5), (-0.42, 0.91, 0.0), (-0.91, -0.42, 0.0), (-0.6, 0.0, -0.8)),
                   (2.70, (-6.8, 31.0, 2.5), (-0.42, 0.91, 0.0), (-0.91, -0.42, 0.0), (-0.6, 0.0, -0.8)),
                   # la mano en el suelo bajo el hombro y empuja (quieta en el suelo mientras sube el cuerpo)
                   q.mano(2.95, (-5.6, 1.1, 12.4), (-0.2, 0.0, 0.98), (-0.98, 0.0, -0.2), (-0.6, 0.6, -0.5)),
                   q.mano(3.06, (-5.6, 1.1, 12.4), (-0.2, 0.0, 0.98), (-0.98, 0.0, -0.2), (-0.6, 0.6, -0.5)),
                   (3.22, (-5.4, 17.4, 5.0), (-0.3, 0.7, 0.65), (0.0, -0.68, 0.73), (-0.5, -0.8, -0.3)),
                   (3.45, (-5.0, 16.2, 4.2), (-0.25, 0.05, 0.97), (0.0, -1.0, 0.05), (-0.5, -0.8, -0.3)),
                   (3.75,) + HM._fija(HM.ESPADA_LISTA, (0.0, -0.6, 0.0)),
                   (L,) + HM.ESPADA_LISTA])
    HM._escudo(m, [(0.00,) + HM.ESCUDO_GUARDIA,
                   (0.15, (2.8, 19.6, 4.6), (0.08, 1.0, 0.1), (-0.85, -0.1, 0.5), (1.0, -0.4, -0.3)),
                   (0.38, (8.4, 19.8, 1.4), (0.45, 0.85, -0.2), (0.1, -0.3, 0.95), (1.0, -0.4, -0.4)),
                   (0.55, (7.6, 18.2, 2.0), (0.35, 0.92, -0.1), (0.0, -0.4, 0.9), (1.0, -0.5, -0.4)),
                   (0.85, (5.6, 14.4, 2.6), (0.15, 0.95, 0.25), (0.1, -0.5, 0.86), (0.6, -0.8, -0.3)),
                   (1.05, (5.4, 14.0, 2.6), (0.15, 0.95, 0.25), (0.1, -0.5, 0.86), (0.6, -0.8, -0.3)),
                   (1.20, (5.8, 16.6, 6.2), (0.1, 0.8, 0.6), (0.0, -0.6, 0.8), (0.7, -0.6, -0.4)),
                   (1.40, (5.6, 15.4, 5.8), (0.1, 0.95, 0.3), (-0.2, -0.3, 0.93), (0.7, -0.6, -0.4)),
                   (1.72, (6.2, 28.0, 3.0), (0.2, 0.3, 0.93), (0.92, -0.3, 0.0), (0.6, 0.0, -0.8)),
                   (2.00, (6.8, 30.6, 2.8), (0.2, 0.25, 0.95), (0.95, -0.25, 0.0), (0.6, 0.0, -0.8)),
                   (2.70, (6.8, 30.6, 2.8), (0.2, 0.25, 0.95), (0.95, -0.25, 0.0), (0.6, 0.0, -0.8)),
                   q.mano(2.95, (5.6, 1.3, 12.2), (0.0, -1.0, 0.1), (0.2, 0.0, 0.98), (0.6, 0.6, -0.5)),
                   q.mano(3.06, (5.6, 1.3, 12.2), (0.0, -1.0, 0.1), (0.2, 0.0, 0.98), (0.6, 0.6, -0.5)),
                   (3.22, (5.0, 17.6, 5.4), (0.1, 0.9, 0.4), (-0.5, -0.3, 0.8), (0.9, -0.5, -0.3)),
                   (3.45, (4.6, 17.0, 4.6), (0.08, 1.0, 0.1), (-0.7, -0.1, 0.7), (1.0, -0.5, -0.3)),
                   (3.75,) + HM._fija(HM.ESCUDO_GUARDIA, (0.0, -0.6, 0.0)),
                   (L,) + HM.ESCUDO_GUARDIA])
    fr, ab = (0.2, 0.0, 1.0), (0.2, -1.0, 0.2)
    _pies(m,
          [(0.0, G_PIE_D), (1.05, G_PIE_D), (1.18, (-2.1, 2.8, 0.2)), (1.30, (-2.0, TOB, 1.4)), (1.40, (-2.1, 1.3, -3.6)),
           (1.72, (-2.2, 1.4, -8.8)), (1.80, (-2.2, 1.2, -9.4)), (2.0, (-2.2, 1.25, -9.4)), (2.95, (-2.2, 1.25, -9.2)),
           (3.20, (-2.1, 1.3, -6.0)), (3.45, (-2.1, 1.3, -5.2)), (3.75, (-2.2, 1.9, -2.8)), (L, G_PIE_D)],
          [(0.0, G_PIE_I), (1.05, G_PIE_I), (1.30, G_PIE_I), (1.40, (2.1, 1.3, -2.6)),
           (1.72, (2.2, 1.4, -8.8)), (1.80, (2.2, 1.2, -9.4)), (2.0, (2.2, 1.25, -9.4)), (2.95, (2.2, 1.25, -9.2)),
           (3.20, (2.1, 1.3, -6.0)), (3.32, (2.0, 2.6, -1.0)), (3.45, (1.9, TOB, 3.0)), (3.75, (1.7, TOB, 2.6)), (L, G_PIE_I)],
          [(0.0, (-0.2, 0.0, 1.0)), (1.30, (-0.2, 0.0, 1.0)), (1.40, (-0.2, -0.6, 0.8)), (1.72, (-0.2, -1.0, 0.2)),
           (2.95, (-0.2, -1.0, 0.2)), (3.20, (-0.2, -0.8, 0.6)), (3.45, (-0.2, -0.7, 0.7)), (3.75, (-0.2, 0.0, 1.0)),
           (L, (-0.2, 0.0, 1.0))],
          [(0.0, (0.2, 0.0, 1.0)), (1.30, (0.2, 0.0, 1.0)), (1.40, (0.2, -0.6, 0.8)), (1.72, (0.2, -1.0, 0.2)),
           (2.95, (0.2, -1.0, 0.2)), (3.20, (0.2, -0.8, 0.6)), (3.32, (0.2, 0.0, 1.0)), (L, (0.2, 0.0, 1.0))],
          [(0.0, 0.0), (1.30, 0.0), (1.40, 58.0), (1.72, 94.0), (2.0, 96.0), (2.95, 92.0), (3.20, 70.0), (3.45, 58.0),
           (3.75, 18.0), (L, 0.0)],
          [(0.0, 0.0), (1.30, 0.0), (1.40, 58.0), (1.72, 94.0), (2.0, 96.0), (2.95, 92.0), (3.20, 70.0), (3.32, 20.0),
           (3.45, 0.0), (L, 0.0)])
    del fr, ab
    return m


# ------------------------------------------------------------------ de frente

def frente():
    L = 4.2
    m = Mov("critico_frente_recibe", L, bucle=False)
    C = [(0.00, (0.0, -2.4, -1.2), (0.0, 6.0, 0.0), (-4.0, 4.0, 0.0), (-6.0, 4.0, 0.0), (0.0, 0.0, 0.0), (-4.0, 0.0, 0.0)),
         # abierto, tambaleandose; le meten la hoja en la tripa: se dobla sobre ella
         (0.30, (0.0, -2.0, -0.8), (0.0, 2.0, 0.0), (-2.0, 0.0, 0.0), (-4.0, 0.0, 0.0), (0.0, 0.0, 0.0), (-6.0, 0.0, 0.0)),
         (0.40, (0.0, -1.6, -2.8), (6.0, 0.0, 0.0), (11.0, 0.0, 0.0), (13.0, 0.0, 0.0), (12.0, 0.0, 0.0), (10.0, 0.0, 0.0)),
         # ensartado: le levanta un poco (de puntillas) y tiembla
         (0.60, (0.0, -0.8, -2.5), (5.0, 0.0, 2.0), (10.0, 0.0, -2.0), (12.0, 0.0, 2.0), (13.0, 0.0, 0.0), (15.0, -6.0, 0.0)),
         (0.85, (0.0, -0.6, -2.4), (6.0, 0.0, -1.0), (10.0, 0.0, 1.0), (11.0, 0.0, -1.0), (14.0, 0.0, 0.0), (18.0, 4.0, 2.0)),
         (1.05, (0.0, -0.8, -2.4), (7.0, 0.0, 0.0), (10.0, 0.0, 0.0), (11.0, 0.0, 0.0), (14.0, 0.0, 0.0), (16.0, 0.0, 0.0)),
         # la patada: sale despedido de espaldas
         (1.18, (0.0, -1.6, -2.4), (-14.0, 0.0, 0.0), (-10.0, 0.0, 0.0), (-12.0, 0.0, 0.0), (-10.0, 0.0, 0.0), (-16.0, 0.0, 0.0)),
         (1.36, (0.0, -6.0, -4.2), (-48.0, -2.0, -2.0), (-6.0, 0.0, 0.0), (-6.0, 0.0, 0.0), (6.0, 0.0, 0.0), (10.0, 0.0, 0.0)),
         (1.55, (0.0, -12.4, -4.4), (-84.0, -4.0, -3.0), (0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (16.0, 0.0, 0.0), (14.0, 0.0, 0.0)),
         (1.64, (0.0, -13.3, -4.4), (-91.0, -4.0, -3.0), (4.0, 0.0, 0.0), (6.0, 0.0, 0.0), (6.0, 0.0, 0.0), (0.0, -20.0, -4.0)),
         (1.75,) + ESPALDAS,
         (2.60,) + ESPALDAS,
         # se levanta: se incorpora apoyando las manos detras, recoge las piernas, de rodillas y arriba
         (2.95, (0.0, -11.4, -3.8), (-62.0, -2.0, 0.0), (6.0, 0.0, 0.0), (10.0, 0.0, 0.0), (8.0, 0.0, 0.0), (0.0, -10.0, 0.0)),
         (3.10, (0.0, -10.6, -3.2), (-36.0, -1.0, 0.0), (8.0, 0.0, 0.0), (10.0, 0.0, 0.0), (8.0, 0.0, 0.0), (-2.0, -4.0, 0.0)),
         (3.30, (0.0, -9.6, -2.0), (-8.0, 0.0, 0.0), (10.0, 0.0, 0.0), (12.0, 0.0, 0.0), (6.0, 0.0, 0.0), (-6.0, 0.0, 0.0)),
         (3.55, (0.0, -6.8, 0.2), (14.0, -6.0, 0.0), (8.0, 0.0, 0.0), (8.0, 0.0, 0.0), (0.0, 0.0, 0.0), (-10.0, 0.0, 0.0)),
         (3.90, (0.0, -2.8, -0.4), (10.0, -10.0, 0.0), (6.0, 4.0, 0.0), (6.0, 2.0, 0.0), (2.0, 0.0, 0.0), (-8.0, 2.0, 0.0)),
         (L,) + G_CUERPO]
    _cuerpo(m, C)
    q = _Quieta(m.nombre, L, C)
    HM._espada(m, [(0.00, (-7.0, 16.4, 0.4), (-0.45, 0.0, 0.9), (0.0, -1.0, 0.0), (-0.9, -0.5, -0.2)),
                   (0.30, (-6.4, 16.8, 1.2), (-0.4, 0.1, 0.9), (0.0, -1.0, 0.1), (-0.9, -0.5, -0.2)),
                   # las manos van a la hoja que le entra
                   (0.42, (-4.0, 16.4, 5.0), (-0.88, 0.36, 0.3), (0.0, -0.64, 0.77), (-0.8, -0.6, -0.2)),
                   (0.85, (-3.6, 16.0, 5.2), (-0.88, 0.4, 0.26), (0.0, -0.55, 0.83), (-0.8, -0.6, -0.2)),
                   (1.05, (-3.8, 16.2, 5.0), (-0.88, 0.36, 0.3), (0.0, -0.64, 0.77), (-0.8, -0.6, -0.2)),
                   # despedido: los brazos adelante
                   (1.20, (-6.0, 21.0, 6.4), (-0.3, 0.2, 0.93), (0.0, -0.98, 0.2), (-0.8, -0.4, -0.4)),
                   (1.45, (-7.4, 20.6, 4.6), (-0.5, 0.25, 0.83), (0.0, -0.96, 0.29), (-0.8, -0.4, -0.4)),
                   # de espaldas: los brazos abiertos en el suelo
                   (1.75, (-9.0, 18.4, -2.4), (-0.8, 0.0, 0.6), (0.0, 0.0, -1.0), (-0.4, 0.0, 0.9)),
                   (2.60, (-9.0, 18.4, -2.4), (-0.8, 0.0, 0.6), (0.0, 0.0, -1.0), (-0.4, 0.0, 0.9)),
                   # se incorpora apoyando la mano detras (quieta en el suelo)
                   q.mano(2.95, (-6.0, 1.1, -9.4), (-0.3, 0.0, 0.95), (-0.95, 0.0, -0.3), (-0.6, 0.6, -0.4)),
                   q.mano(3.05, (-6.0, 1.1, -9.4), (-0.3, 0.0, 0.95), (-0.95, 0.0, -0.3), (-0.6, 0.6, -0.4)),
                   (3.30, (-5.6, 16.8, 4.6), (-0.3, 0.45, 0.84), (0.0, -0.88, 0.47), (-0.5, -0.8, -0.3)),
                   (3.55, (-5.0, 16.4, 4.2), (-0.25, 0.05, 0.97), (0.0, -1.0, 0.05), (-0.5, -0.8, -0.3)),
                   (3.90,) + HM._fija(HM.ESPADA_LISTA, (0.0, -0.6, 0.0)),
                   (L,) + HM.ESPADA_LISTA])
    HM._escudo(m, [(0.00, (6.6, 17.6, 0.4), (0.3, 0.9, -0.2), (0.1, -0.4, 0.9), (1.0, -0.5, -0.4)),
                   (0.30, (6.0, 17.8, 1.0), (0.25, 0.92, -0.15), (0.0, -0.5, 0.86), (1.0, -0.5, -0.4)),
                   (0.42, (3.0, 16.4, 4.4), (0.1, 0.9, 0.4), (-0.4, -0.4, 0.82), (0.8, -0.6, -0.3)),
                   (1.05, (3.0, 16.4, 4.4), (0.1, 0.9, 0.4), (-0.4, -0.4, 0.82), (0.8, -0.6, -0.3)),
                   (1.20, (6.0, 22.0, 6.0), (0.1, 0.9, 0.4), (-0.4, -0.3, 0.86), (0.8, -0.4, -0.4)),
                   (1.45, (7.2, 21.0, 4.0), (0.3, 0.9, 0.3), (-0.3, -0.2, 0.93), (0.8, -0.4, -0.4)),
                   (1.75, (9.0, 18.4, -2.0), (0.5, 0.0, 0.86), (0.86, 0.0, -0.5), (0.4, 0.0, 0.9)),
                   (2.60, (9.0, 18.4, -2.0), (0.5, 0.0, 0.86), (0.86, 0.0, -0.5), (0.4, 0.0, 0.9)),
                   q.mano(2.95, (6.0, 1.3, -9.2), (0.0, -1.0, 0.1), (0.3, 0.0, 0.95), (0.6, 0.6, -0.4)),
                   q.mano(3.05, (6.0, 1.3, -9.2), (0.0, -1.0, 0.1), (0.3, 0.0, 0.95), (0.6, 0.6, -0.4)),
                   (3.30, (5.0, 17.6, 5.4), (0.1, 0.9, 0.4), (-0.5, -0.3, 0.8), (0.9, -0.5, -0.3)),
                   (3.55, (4.6, 17.0, 4.6), (0.08, 1.0, 0.1), (-0.7, -0.1, 0.7), (1.0, -0.5, -0.3)),
                   (3.90,) + HM._fija(HM.ESCUDO_GUARDIA, (0.0, -0.6, 0.0)),
                   (L,) + HM.ESCUDO_GUARDIA])
    _pies(m,
          [(0.0, (-2.4, TOB, -3.2)), (0.30, (-2.4, TOB, -3.2)), (0.6, (-2.4, 2.2, -3.0)), (1.05, (-2.4, 2.0, -3.0)),
           # despedido: los pies se levantan y caen delante (las piernas por delante del cuerpo tendido)
           (1.20, (-2.4, 3.6, 0.6)), (1.40, (-2.4, 4.4, 4.6)), (1.55, (-2.4, 1.6, 7.4)), (1.75, (-2.4, 1.3, 8.6)),
           (2.60, (-2.4, 1.3, 8.6)), (2.95, (-2.4, TOB, 4.0)), (3.25, (-2.3, TOB, 2.2)), (3.55, (-2.2, 1.3, -4.8)),
           (3.90, (-2.2, 1.9, -2.8)), (L, G_PIE_D)],
          [(0.0, (1.8, TOB, 1.6)), (0.30, (1.8, TOB, 1.6)), (0.6, (1.8, 2.2, 1.6)), (1.05, (1.8, 2.0, 1.6)),
           (1.20, (1.9, 4.4, 4.6)), (1.40, (2.2, 4.4, 6.4)), (1.55, (2.2, 1.6, 8.0)), (1.75, (2.2, 1.3, 9.0)),
           (2.60, (2.2, 1.3, 9.0)), (2.95, (2.0, TOB, 3.4)), (3.25, (1.9, TOB, 2.6)), (3.55, (1.9, TOB, 3.2)),
           (3.90, (1.7, TOB, 2.6)), (L, G_PIE_I)],
          [(0.0, (-0.2, 0.0, 1.0)), (1.05, (-0.2, 0.0, 1.0)), (1.40, (-0.2, 0.6, 0.8)), (1.75, (-0.2, 1.0, 0.2)),
           (2.60, (-0.2, 1.0, 0.2)), (2.95, (-0.2, 0.6, 0.8)), (3.25, (-0.2, 0.3, 1.0)), (3.55, (-0.2, -0.7, 0.7)),
           (3.90, (-0.2, 0.0, 1.0)), (L, (-0.2, 0.0, 1.0))],
          [(0.0, (0.2, 0.0, 1.0)), (1.05, (0.2, 0.0, 1.0)), (1.40, (0.2, 0.6, 0.8)), (1.75, (0.2, 1.0, 0.2)),
           (2.60, (0.2, 1.0, 0.2)), (2.95, (0.2, 0.6, 0.8)), (3.25, (0.2, 0.3, 1.0)), (L, (0.2, 0.0, 1.0))],
          [(0.0, 0.0), (0.45, 0.0), (0.6, 24.0), (1.05, 20.0), (1.20, -20.0), (1.55, -60.0), (1.75, -78.0), (2.60, -78.0),
           (2.95, -20.0), (3.25, 0.0), (3.55, 58.0), (3.90, 18.0), (L, 0.0)],
          [(0.0, 0.0), (0.45, 0.0), (0.6, 24.0), (1.05, 20.0), (1.20, -20.0), (1.55, -60.0), (1.75, -78.0), (2.60, -78.0),
           (2.95, -20.0), (3.25, 0.0), (L, 0.0)])
    return m


# ------------------------------------------------------------------ con el hacha o la maza (de arriba abajo)

def _junta(cabeza, cola):
    """Las claves de la cabeza del clip y las de la cola (sin repetir el primer instante de la cola si ya esta)."""
    return [k for k in cabeza if k[0] < cola[0][0] - 1e-6] + list(cola)


def espalda_golpe():
    """Por la espalda con el hacha o la maza (el caballero detras, a 0,90): la patada en la corva derecha (0,10) le hinca de
    rodilla, el primer golpe en lo alto de la espalda (0,38) le dobla, se lo arrancan y, el segundo (1,05), le tira de cara al
    suelo (tendido desde 1,40); si sigue vivo, se levanta (como al recibirlo por la espalda)."""
    t0 = 1.62
    L, Cc, esp_c, esc_c, pd_c, pi_c, qd_c, qi_c, gd_c, gi_c = _cola_cara(t0)
    m = Mov("critico_espalda_golpe_recibe", L, bucle=False)
    C = _junta([(0.00,) + G_CUERPO,
                # la patada en la corva: la rodilla derecha se va adelante y abajo, el cuerpo da un respingo atras
                (0.10, (0.0, -2.4, -0.6), (2.0, -10.0, -4.0), (-2.0, 0.0, 0.0), (-4.0, 0.0, 0.0), (-4.0, 0.0, 0.0), (-10.0, -4.0, 0.0)),
                (0.20, (0.0, -5.0, -0.8), (10.0, -6.0, -2.0), (6.0, 0.0, 0.0), (6.0, 0.0, 0.0), (2.0, 0.0, 0.0), (-4.0, 0.0, 0.0)),
                # de rodilla (la derecha en el suelo, el pie izquierdo delante), doblado
                (0.28, (0.0, -7.0, -0.8), (18.0, -4.0, 0.0), (10.0, 2.0, 0.0), (10.0, 2.0, 0.0), (4.0, 0.0, 0.0), (-4.0, 0.0, 0.0)),
                (0.34, (0.0, -7.1, -0.8), (19.0, -4.0, 0.0), (11.0, 2.0, 0.0), (11.0, 2.0, 0.0), (2.0, 0.0, 0.0), (-8.0, 0.0, 0.0)),
                # el primer golpe en lo alto de la espalda (a la derecha): se dobla de golpe
                (0.38, (0.0, -7.6, -0.6), (30.0, -4.0, -2.0), (18.0, 0.0, 0.0), (20.0, 4.0, -4.0), (12.0, 0.0, 0.0), (22.0, 0.0, 0.0)),
                (0.48, (0.0, -7.3, -0.7), (26.0, -4.0, 0.0), (16.0, 0.0, 0.0), (17.0, 2.0, -2.0), (10.0, 0.0, 0.0), (14.0, 0.0, 0.0)),
                # se lo arrancan: un tiron atras
                (0.60, (0.0, -7.0, -0.9), (20.0, -4.0, 0.0), (11.0, 0.0, 0.0), (11.0, 2.0, 0.0), (6.0, 0.0, 0.0), (2.0, 0.0, 0.0)),
                # de rodillas, sin fuerzas, la cabeza cuelga
                (0.85, (0.0, -7.2, -0.8), (20.0, -2.0, 0.0), (12.0, 0.0, 0.0), (12.0, 0.0, 0.0), (10.0, 0.0, 0.0), (16.0, 0.0, 0.0)),
                (1.00, (0.0, -7.2, -0.8), (21.0, -2.0, 0.0), (13.0, 0.0, 0.0), (13.0, 0.0, 0.0), (8.0, 0.0, 0.0), (10.0, 2.0, 0.0)),
                # el segundo: se va de cara al suelo
                (1.05, (0.0, -7.8, -0.2), (36.0, -2.0, 0.0), (20.0, 0.0, 0.0), (22.0, 0.0, 0.0), (14.0, 0.0, 0.0), (24.0, 0.0, 0.0)),
                (1.16, (0.0, -8.8, 2.0), (56.0, 0.0, 2.0), (12.0, 0.0, 0.0), (10.0, 0.0, 0.0), (6.0, 0.0, 0.0), (4.0, 0.0, 0.0)),
                (1.32, (0.0, -11.8, 4.0), (80.0, 3.0, 4.0), (4.0, 0.0, 0.0), (2.0, 0.0, 0.0), (4.0, 0.0, 0.0), (0.0, 30.0, 0.0)),
                (1.40, (0.0, -13.2, 4.6), (91.0, 3.0, 4.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (-6.0, 0.0, 0.0), (-10.0, 62.0, 0.0)),
                (1.50, (0.0, -12.9, 4.6), (88.0, 3.0, 4.0), (0.0, 0.0, 0.0), (-2.0, 0.0, 0.0), (-10.0, 0.0, 0.0), (-6.0, 66.0, 4.0))],
               Cc)
    _cuerpo(m, C)
    q = _Quieta(m.nombre, L, C)
    HM._espada(m, _junta([(0.00,) + HM.ESPADA_LISTA,
                          # los brazos se abren al irse la rodilla
                          (0.10, (-7.6, 18.6, 3.4), (-0.6, 0.1, 0.8), (0.0, -1.0, 0.1), (-0.7, -0.6, -0.4)),
                          # de rodilla: el arma delante, la punta en el suelo
                          q.colgando(0.28),
                          # el golpe: el brazo despedido adelante
                          q.colgando(0.38, bajo=6.4, delante=4.2, afuera=-1.6),
                          q.colgando(0.55, bajo=7.6, delante=2.6),
                          q.colgando(0.85),
                          q.colgando(1.00),
                          q.colgando(1.05, bajo=6.0, delante=4.5, afuera=-1.4),
                          q.colgando(1.10, bajo=5.0, delante=5.5, afuera=-1.4),
                          # cae: los brazos por delante
                          (1.32, (-6.2, 26.0, 3.6), (-0.4, 0.91, 0.0), (-0.92, -0.4, 0.0), (-0.6, 0.0, -0.8)),
                          (1.40, (-6.6, 29.6, 3.4), (-0.42, 0.9, -0.12), (-0.91, -0.42, 0.0), (-0.6, 0.0, -0.8))],
                         esp_c(q)))
    HM._escudo(m, _junta([(0.00,) + HM.ESCUDO_GUARDIA,
                          (0.10, (7.4, 19.4, 2.6), (0.35, 0.9, -0.2), (0.0, -0.3, 0.95), (1.0, -0.4, -0.4)),
                          (0.28, (5.8, 15.4, 4.4), (0.15, 0.95, 0.25), (0.1, -0.5, 0.86), (0.6, -0.8, -0.3)),
                          (0.38, (7.6, 18.4, 5.4), (0.3, 0.85, 0.4), (0.0, -0.45, 0.89), (0.9, -0.5, -0.4)),
                          (0.55, (6.2, 16.0, 4.8), (0.2, 0.9, 0.35), (0.1, -0.45, 0.88), (0.7, -0.7, -0.3)),
                          (1.00, (5.8, 15.0, 4.6), (0.15, 0.95, 0.25), (0.1, -0.5, 0.86), (0.6, -0.8, -0.3)),
                          (1.10, (7.0, 19.6, 5.6), (0.25, 0.85, 0.45), (0.0, -0.5, 0.86), (0.9, -0.5, -0.4)),
                          (1.32, (6.4, 26.0, 3.6), (0.2, 0.4, 0.9), (0.92, -0.3, 0.0), (0.6, 0.0, -0.8)),
                          (1.40, (6.6, 29.4, 3.0), (0.2, 0.27, 0.94), (0.95, -0.25, 0.0), (0.6, 0.0, -0.8))],
                         esc_c(q)))
    _pies(m,
          _junta([(0.0, G_PIE_D), (0.06, G_PIE_D), (0.14, (-2.2, 2.4, -3.4)), (0.22, (-2.2, 1.6, -6.0)),
                  (0.28, (-2.2, 1.4, -7.4)), (1.05, (-2.2, 1.4, -7.4)), (1.20, (-2.2, 1.5, -8.2)), (1.40, (-2.2, 1.25, -9.4))], pd_c),
          _junta([(0.0, G_PIE_I), (0.20, G_PIE_I), (0.28, (1.8, TOB, 2.8)), (1.05, (1.8, TOB, 2.8)), (1.16, (1.9, 2.4, 0.0)),
                  (1.30, (2.1, 1.8, -6.0)), (1.40, (2.2, 1.25, -9.4))], pi_c),
          _junta([(0.0, (-0.2, 0.0, 1.0)), (0.10, (-0.2, -0.2, 1.0)), (0.28, (-0.2, -0.6, 0.8)), (1.05, (-0.2, -0.6, 0.8)),
                  (1.40, (-0.2, -1.0, 0.2))], qd_c),
          _junta([(0.0, (0.2, 0.0, 1.0)), (0.28, (0.2, 0.3, 1.0)), (1.05, (0.2, 0.3, 1.0)), (1.20, (0.2, -0.6, 0.8)),
                  (1.40, (0.2, -1.0, 0.2))], qi_c),
          _junta([(0.0, 0.0), (0.10, 10.0), (0.22, 40.0), (0.28, 60.0), (1.05, 60.0), (1.40, 94.0)], gd_c),
          _junta([(0.0, 0.0), (1.05, 0.0), (1.20, 50.0), (1.40, 94.0)], gi_c))
    return m


def frente_golpe():
    """De frente con el hacha o la maza (abierto; el caballero delante, a 1,30): se hinca de rodilla doblado, el golpe en lo alto
    de la espalda (0,38) le aplasta y se queda clavado; al arrancarlo (1,05) tira de el y cae de cara a los pies del caballero
    (tendido desde 1,48); si sigue vivo, se levanta."""
    t0 = 1.70
    L, Cc, esp_c, esc_c, pd_c, pi_c, qd_c, qi_c, gd_c, gi_c = _cola_cara(t0)
    m = Mov("critico_frente_golpe_recibe", L, bucle=False)
    C = _junta([(0.00, (0.0, -2.4, -1.2), (0.0, 6.0, 0.0), (-4.0, 4.0, 0.0), (-6.0, 4.0, 0.0), (0.0, 0.0, 0.0), (-4.0, 0.0, 0.0)),
                # se le van las piernas: de rodilla (la derecha en el suelo), doblado hacia delante
                (0.10, (0.0, -3.6, -1.4), (8.0, 4.0, 0.0), (4.0, 2.0, 0.0), (4.0, 2.0, 0.0), (2.0, 0.0, 0.0), (2.0, 0.0, 0.0)),
                (0.22, (0.0, -6.6, -1.2), (18.0, 6.0, 0.0), (10.0, 2.0, 0.0), (10.0, 2.0, 0.0), (6.0, 0.0, 0.0), (8.0, 0.0, 0.0)),
                # levanta la cabeza: ve venir el golpe
                (0.30, (0.0, -7.0, -1.0), (20.0, 6.0, 0.0), (12.0, 2.0, 0.0), (12.0, 2.0, 0.0), (4.0, 0.0, 0.0), (-8.0, 0.0, 0.0)),
                # el golpe en lo alto de la espalda (a su izquierda): le aplasta
                (0.38, (0.0, -7.6, -0.8), (30.0, 6.0, 2.0), (18.0, 0.0, 0.0), (20.0, -4.0, 4.0), (14.0, 0.0, 0.0), (24.0, 0.0, 0.0)),
                (0.48, (0.0, -7.3, -0.9), (26.0, 6.0, 0.0), (16.0, 0.0, 0.0), (17.0, -2.0, 2.0), (10.0, 0.0, 0.0), (16.0, 0.0, 0.0)),
                # clavado: tiembla
                (0.70, (0.0, -7.5, -0.8), (28.0, 6.0, 1.0), (17.0, 0.0, 0.0), (19.0, -3.0, 3.0), (14.0, 0.0, 0.0), (20.0, -4.0, 0.0)),
                (0.95, (0.0, -7.4, -0.8), (27.0, 5.0, 0.0), (17.0, 0.0, 0.0), (19.0, -2.0, 2.0), (14.0, 0.0, 0.0), (22.0, 4.0, 0.0)),
                (1.05, (0.0, -7.4, -0.8), (27.0, 5.0, 0.0), (17.0, 0.0, 0.0), (19.0, -2.0, 2.0), (14.0, 0.0, 0.0), (22.0, 0.0, 0.0)),
                # se lo arrancan tirando hacia el: se va adelante y cae de cara
                (1.14, (0.0, -7.0, 0.8), (40.0, 4.0, 0.0), (14.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 0.0, 0.0), (-10.0, 0.0, 0.0)),
                (1.26, (0.0, -8.6, 2.6), (58.0, 3.0, 2.0), (8.0, 0.0, 0.0), (8.0, 0.0, 0.0), (6.0, 0.0, 0.0), (2.0, 0.0, 0.0)),
                (1.40, (0.0, -11.8, 4.0), (80.0, 3.0, 4.0), (4.0, 0.0, 0.0), (2.0, 0.0, 0.0), (4.0, 0.0, 0.0), (-4.0, 30.0, 0.0)),
                (1.48, (0.0, -13.2, 4.6), (91.0, 3.0, 4.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (-6.0, 0.0, 0.0), (-10.0, 62.0, 0.0)),
                (1.58, (0.0, -12.9, 4.6), (88.0, 3.0, 4.0), (0.0, 0.0, 0.0), (-2.0, 0.0, 0.0), (-10.0, 0.0, 0.0), (-6.0, 66.0, 4.0))],
               Cc)
    _cuerpo(m, C)
    q = _Quieta(m.nombre, L, C)
    HM._espada(m, _junta([(0.00, (-7.0, 16.4, 0.4), (-0.45, 0.0, 0.9), (0.0, -1.0, 0.0), (-0.9, -0.5, -0.2)),
                          # (el arma a su derecha: delante esta el caballero)
                          q.colgando(0.22, bajo=7.6, ladeo=-0.85),
                          q.colgando(0.30, ladeo=-0.88),
                          q.colgando(0.38, bajo=6.4, delante=2.0, afuera=-2.4, ladeo=-0.88),
                          q.colgando(0.55, bajo=7.6, delante=1.0, ladeo=-0.88),
                          q.colgando(0.80, ladeo=-0.88),
                          q.colgando(1.05, ladeo=-0.88),
                          q.colgando(1.14, bajo=5.0, delante=2.0, afuera=-2.4, ladeo=-0.85),
                          (1.40, (-6.2, 26.0, 3.6), (-0.4, 0.91, 0.0), (-0.92, -0.4, 0.0), (-0.6, 0.0, -0.8)),
                          (1.48, (-6.6, 29.6, 3.4), (-0.42, 0.9, -0.12), (-0.91, -0.42, 0.0), (-0.6, 0.0, -0.8))],
                         esp_c(q)))
    HM._escudo(m, _junta([(0.00, (6.6, 17.6, 0.4), (0.3, 0.9, -0.2), (0.1, -0.4, 0.9), (1.0, -0.5, -0.4)),
                          (0.22, (5.8, 15.6, 4.2), (0.15, 0.95, 0.25), (0.1, -0.5, 0.86), (0.6, -0.8, -0.3)),
                          (0.38, (7.4, 18.0, 5.2), (0.3, 0.85, 0.4), (0.0, -0.45, 0.89), (0.9, -0.5, -0.4)),
                          (0.55, (6.0, 15.8, 4.6), (0.2, 0.9, 0.35), (0.1, -0.45, 0.88), (0.7, -0.7, -0.3)),
                          (1.05, (5.8, 15.2, 4.6), (0.15, 0.95, 0.25), (0.1, -0.5, 0.86), (0.6, -0.8, -0.3)),
                          (1.14, (6.8, 20.0, 5.8), (0.25, 0.85, 0.45), (0.0, -0.5, 0.86), (0.9, -0.5, -0.4)),
                          (1.40, (6.4, 26.0, 3.6), (0.2, 0.4, 0.9), (0.92, -0.3, 0.0), (0.6, 0.0, -0.8)),
                          (1.48, (6.6, 29.4, 3.0), (0.2, 0.27, 0.94), (0.95, -0.25, 0.0), (0.6, 0.0, -0.8))],
                         esc_c(q)))
    _pies(m,
          _junta([(0.0, (-2.4, TOB, -3.2)), (0.10, (-2.3, 2.0, -4.2)), (0.22, (-2.2, 1.6, -6.6)), (0.30, (-2.2, 1.4, -7.4)),
                  (1.05, (-2.2, 1.4, -7.4)), (1.26, (-2.2, 1.6, -8.4)), (1.48, (-2.2, 1.25, -9.4))], pd_c),
          _junta([(0.0, (1.8, TOB, 1.6)), (0.22, (1.8, TOB, 2.4)), (1.05, (1.8, TOB, 2.4)), (1.18, (1.9, 2.4, 0.0)),
                  (1.34, (2.1, 1.8, -6.0)), (1.48, (2.2, 1.25, -9.4))], pi_c),
          _junta([(0.0, (-0.2, 0.0, 1.0)), (0.22, (-0.2, -0.6, 0.8)), (1.05, (-0.2, -0.6, 0.8)), (1.48, (-0.2, -1.0, 0.2))],
                 qd_c),
          _junta([(0.0, (0.2, 0.0, 1.0)), (0.22, (0.2, 0.3, 1.0)), (1.05, (0.2, 0.3, 1.0)), (1.26, (0.2, -0.6, 0.8)),
                  (1.48, (0.2, -1.0, 0.2))], qi_c),
          _junta([(0.0, 0.0), (0.10, 20.0), (0.22, 48.0), (0.30, 60.0), (1.05, 60.0), (1.48, 94.0)], gd_c),
          _junta([(0.0, 0.0), (1.05, 0.0), (1.26, 50.0), (1.48, 94.0)], gi_c))
    return m


def todas():
    return [espalda(), frente(), espalda_golpe(), frente_golpe()]


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        import hueco_pelea as P
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            HM.tira(m, carpeta, n=12, camaras=("lado", "tres_cuartos"))
            pe, pu = P.alcance(m)
            print("vista", m.nombre, "  le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in pe.items()},
                  " la punta:", (round(pu[0], 1), round(pu[1], 2)))
