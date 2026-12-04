"""Las animaciones del soldado hueco (parte 13b1): como las del caballero (`tools/combate/movimientos.py`: curvas como las de
Blender, IK de piernas y brazos, las manos con su arma), con lo de los huecos: encorvado, la cabeza que cuelga y se mueve a
tirones, el paso pesado que arrastra un poco un pie, y los pies que ruedan (el talon al pisar y la punta al despegar: tienen su
hueso).

    quieto      de pie, encorvado, el arma baja y el escudo colgando; respira mal, se balancea y la cabeza da tirones
    andar       la ronda: despacio, encorvado, un pie que arrastra
    correr      a por alguien: echado hacia delante, el arma lista y el escudo delante
    alerta      al ver a alguien: se endereza de golpe, la cabeza arriba, sube el escudo y el arma (acaba en la guardia)
    guardia     listo para pelear: las rodillas dobladas, el escudo delante y el arma a punto (en bucle)
    muerte      el golpe que lo tira: se dobla, cae de rodillas y se derrumba de cara al suelo

    python3 tools/enemigos/hueco_mov.py               # assets/darkcraft/animaciones/soldado_hueco.json (con las de la
                                                      # pelea, de hueco_pelea.py)
    python3 tools/enemigos/hueco_mov.py --vistas DIR  # tiras de fotogramas sin el juego
"""
import json
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import hueco as H  # noqa: E402
from movimientos import Mov  # noqa: E402

FPS = 30
PX_BLOQUE = 16.0

# los puntos del pie (desde el tobillo, en reposo): el talon y la bola (donde rueda)
TALON = np.array([0.0, -1.35, -0.95])
BOLA = np.array([0.0, -1.35, 2.05])
TOBILLO_Y = 1.35
PIES = {"d": -1.92, "i": 1.92}


def _rx(g):
    a = math.radians(g)
    return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


# ------------------------------------------------------------------ las manos con lo suyo

def _espada(m, claves):
    """La mano derecha con el arma, por claves (t, agarre, hoja, filo, codo) en los ejes del pecho."""
    m.arma("d", [(t, g) for t, g, _, _, _ in claves], [(t, h) for t, _, h, _, _ in claves],
           [(t, f) for t, _, _, f, _ in claves], [(t, c) for t, _, _, _, c in claves], marco="pecho")


def _escudo(m, claves):
    """La mano izquierda con el escudo (su +z hacia lo de arriba del escudo, su -y del codo a la mano: la cara, su +x)."""
    m.arma("i", [(t, g) for t, g, _, _, _ in claves], [(t, h) for t, _, h, _, _ in claves],
           [(t, f) for t, _, _, f, _ in claves], [(t, c) for t, _, _, _, c in claves], marco="pecho")


# las posturas de las manos (en los ejes del pecho): el agarre, la hoja (o lo de arriba del escudo), el filo (o el antebrazo) y
# el codo
ESPADA_BAJA = ((-4.4, 16.0, 3.2), (-0.1, -0.18, 0.98), (0.0, -0.98, -0.18), (-0.5, -0.9, -0.5))
ESPADA_LISTA = ((-4.2, 17.2, 4.6), (-0.15, 0.15, 1.0), (0.0, -1.0, 0.15), (-0.6, -0.9, -0.4))
ESPADA_CORRER = ((-4.6, 17.8, 3.4), (-0.1, 0.45, 0.88), (0.0, -0.88, 0.45), (-0.6, -0.8, -0.5))
ESCUDO_COLGADO = ((4.7, 16.2, 2.2), (0.06, 1.0, 0.12), (0.1, -0.55, 0.83), (0.35, -0.6, -0.7))
ESCUDO_GUARDIA = ((1.4, 20.6, 6.1), (0.05, 1.0, 0.12), (-1.0, 0.0, 0.12), (1.0, -0.4, -0.3))
ESCUDO_CORRER = ((3.0, 19.0, 5.2), (0.05, 1.0, 0.1), (-0.7, -0.2, 0.68), (0.8, -0.5, -0.3))


def _fija(postura, desp=(0.0, 0.0, 0.0)):
    g, h, f, c = postura
    return (tuple(np.asarray(g) + np.asarray(desp)), h, f, c)


# ------------------------------------------------------------------ los pies

def pies_quietos(m, d=(-1.95, -0.5), i=(1.9, 0.4), polo_abre=10.0):
    """Los dos pies apoyados (x, z del tobillo), planos, con la rodilla hacia delante y un poco afuera."""
    a = math.radians(polo_abre)
    m.ik("pierna_d", (d[0], TOBILLO_Y, d[1]), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", (i[0], TOBILLO_Y, i[1]), (math.sin(a), 0.0, math.cos(a)))
    return m


def marcha(nombre, vel, vuelta, apoyo, paso, baja, bote, giro_cadera, inclina, arrastra=0.0, cabeza=0.0):
    """Un ciclo de andar o correr hacia delante a `vel` bloques por segundo, una vuelta (dos pasos) en `vuelta` segundos;
    `apoyo`: la parte de la vuelta con cada pie en el suelo; `paso`: lo que sube el pie; `baja`: lo que baja la cadera (las
    rodillas dobladas); `bote`: lo que sube y baja; `inclina`: lo que se echa hacia delante; `arrastra`: lo que arrastra el pie
    derecho (sube menos y despega tarde). Los pies ruedan: al pisar, el talon (la punta arriba) y al despegar, la bola (el talon
    arriba); siempre sin resbalar."""
    T = vuelta
    S = vel * vuelta * PX_BLOQUE
    m = Mov(nombre, T, bucle=True, fase="distancia", zancada=vel * vuelta)
    A_ = S * apoyo / 2.0
    golpe, despega = -14.0, 32.0          # el giro del pie al pisar (la punta arriba) y al despegar (el talon arriba)

    def estado(t, lado):
        des = 0.0 if lado == "d" else 0.5
        psi = ((t / T) - des) % 1.0
        arr = arrastra if lado == "d" else 0.0
        if psi < apoyo:
            s = psi / apoyo
            c = A_ * (1 - 2 * s)                    # el pie plano: va hacia atras lo que avanza el cuerpo
            plano = np.array([PIES[lado], TOBILLO_Y, c])
            if s < 0.14:
                g = golpe * (1 - A.suave(s / 0.14))
                piv = plano + TALON
                ank = piv - _rx(g) @ TALON
            elif s < 0.62:
                g = 0.0
                ank = plano
            else:
                g = despega * (1 - arr * 0.5) * A.suave((s - 0.62) / 0.38) ** 1.4
                piv = plano + BOLA
                ank = piv - _rx(g) @ BOLA
            return ank, g
        # en el aire: del despegue al siguiente golpe de talon
        u = (psi - apoyo) / (1 - apoyo)
        g0 = despega * (1 - arr * 0.5)
        a0 = np.array([PIES[lado], TOBILLO_Y, -A_]) + BOLA - _rx(g0) @ BOLA
        a1 = np.array([PIES[lado], TOBILLO_Y, A_]) + TALON - _rx(golpe) @ TALON
        e = A.suave(u ** 1.1)
        ank = a0 + (a1 - a0) * e
        ank[1] += paso * (1 - arr) * math.sin(math.pi * u ** 0.85) ** 1.3
        g = g0 + (golpe - g0) * A.suave(u)
        return ank, g

    for lado, sg in (("d", -1), ("i", 1)):
        m.ik("pierna_" + lado, lambda t, lado=lado: estado(t, lado)[0],
             lambda t, sg=sg: np.array([sg * 0.16, 0.0, 1.0]))
        m.pie(lado, lambda t, lado=lado: (estado(t, lado)[1], 0.0, 0.0))
    vuela = apoyo < 0.5
    pico = apoyo / 2 + (0.25 if vuela else 0.0)
    m.mover("cadera", *[(k * T / 24, (0.0, -baja + bote * math.cos(4 * math.pi * (k / 24 - pico)), 0.0))
                        for k in range(25)])
    m.giro_f("cadera", lambda t: (inclina * 0.35 + 1.2 * math.cos(4 * math.pi * (t / T - pico)),
                                  giro_cadera * math.cos(2 * math.pi * t / T),
                                  2.2 * math.sin(2 * math.pi * t / T)))
    m.giro_f("cintura", lambda t: (inclina * 0.3, -giro_cadera * 0.55 * math.cos(2 * math.pi * t / T),
                                   -1.4 * math.sin(2 * math.pi * t / T)))
    m.giro_f("pecho", lambda t: (inclina * 0.35 + 0.9 * math.cos(4 * math.pi * (t / T - pico - 0.08)),
                                 -giro_cadera * 0.4 * math.cos(2 * math.pi * t / T), -0.9 * math.sin(2 * math.pi * t / T)))
    m.giro_f("cuello", lambda t: (inclina * 0.2 + cabeza * 0.5, 0.0, 0.0))
    m.giro_f("cabeza", lambda t: (-inclina * 0.85 - cabeza * 0.3 - 1.0 * math.cos(4 * math.pi * (t / T - pico - 0.12)),
                                  giro_cadera * 0.05 * math.cos(2 * math.pi * t / T), 0.0))
    return m


# ------------------------------------------------------------------ las animaciones

def quieto():
    """De pie, encorvado: el arma baja, el escudo colgando; respira mal (dos ritmos), pasa el peso de un pie a otro y la cabeza
    da algun tiron (como los muertos que siguen de guardia)."""
    T = 6.0
    m = Mov("quieto", T)
    r = lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)  # noqa: E731
    m.mover("cadera", *[(k * T / 24, (0.32 * r(k * T / 24), -0.55 - 0.1 * r(k * T / 24, 2, 0.6), 0.0)) for k in range(25)])
    m.giro_f("cadera", lambda t: (3.5, 2.5 * r(t), 1.8 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (5.0, -1.2 * r(t), -1.0 * r(t, 1, 0.5)))
    m.giro_f("pecho", lambda t: (8.0 + 1.2 * r(t, 3) + 0.5 * r(t, 5, 1.1), -0.8 * r(t), -0.6 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (7.0 + 0.6 * r(t, 3, 0.8), 0.0, 0.0))

    def cabeza(t):
        # mira por aqui y por alla, y un tiron de lado a los 4,3 s
        tiron = 9.0 * math.exp(-((t - 4.35) / 0.08) ** 2) if t < 4.7 else 0.0
        tiron += -4.0 * math.exp(-((t - 4.55) / 0.12) ** 2)
        return (-12.0 + 1.2 * r(t, 3, 1.4), 9.0 * r(t, 1, 1.8) + 3.0 * r(t, 2, 0.3), 3.5 * r(t, 1, 0.2) + tiron)
    m.giro_f("cabeza", cabeza)
    _espada(m, [(0.0,) + _fija(ESPADA_BAJA), (T / 2,) + _fija(ESPADA_BAJA, (0.0, -0.25, 0.1)), (T,) + _fija(ESPADA_BAJA)])
    _escudo(m, [(0.0,) + _fija(ESCUDO_COLGADO), (T / 2,) + _fija(ESCUDO_COLGADO, (0.0, -0.2, 0.0)),
                (T,) + _fija(ESCUDO_COLGADO)])
    return pies_quietos(m)


def andar():
    """La ronda: despacio (1,15 bloques por segundo), encorvado, las rodillas algo dobladas y el pie derecho que arrastra."""
    m = marcha("andar", 1.15, 1.15, apoyo=0.64, paso=1.6, baja=1.25, bote=0.22, giro_cadera=6.0, inclina=12.0, arrastra=0.35,
               cabeza=4.0)
    T = m.largo
    _espada(m, [(k * T / 4,) + _fija(ESPADA_BAJA, (0.0, 0.1 * math.sin(math.pi * k / 2), 0.5 * math.cos(math.pi * k / 2)))
                for k in range(5)])
    _escudo(m, [(k * T / 4,) + _fija(ESCUDO_COLGADO, (0.0, 0.0, -0.4 * math.cos(math.pi * k / 2))) for k in range(5)])
    return m


def correr():
    """A por alguien (4,4 bloques por segundo): echado hacia delante, el arma lista y el escudo delante."""
    m = marcha("correr", 4.4, 0.62, apoyo=0.36, paso=3.4, baja=1.6, bote=0.55, giro_cadera=8.0, inclina=17.0)
    T = m.largo
    _espada(m, [(k * T / 4,) + _fija(ESPADA_CORRER, (0.0, 0.3 * math.sin(math.pi * k / 2), 0.8 * math.cos(math.pi * k / 2)))
                for k in range(5)])
    _escudo(m, [(k * T / 4,) + _fija(ESCUDO_CORRER, (0.0, 0.25 * math.sin(math.pi * k / 2), -0.5 * math.cos(math.pi * k / 2)))
                for k in range(5)])
    return m


def guardia():
    """Listo para pelear (en bucle): las rodillas dobladas, el pie izquierdo delante, el escudo delante y el arma a punto."""
    T = 2.4
    m = Mov("guardia", T)
    r = lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)  # noqa: E731
    m.mover("cadera", *[(k * T / 12, (0.0, -1.5 - 0.12 * r(k * T / 12, 2), -0.2)) for k in range(13)])
    m.giro_f("cadera", lambda t: (6.0, -14.0, 0.0))
    m.giro_f("cintura", lambda t: (4.0, 6.0, 0.0))
    m.giro_f("pecho", lambda t: (5.0 + 1.0 * r(t, 2), 4.0, 0.0))
    m.giro_f("cuello", lambda t: (3.0, 0.0, 0.0))
    m.giro_f("cabeza", lambda t: (-8.0, 4.0 + 1.5 * r(t), 0.0))
    _espada(m, [(0.0,) + _fija(ESPADA_LISTA), (T / 2,) + _fija(ESPADA_LISTA, (0.0, -0.3, 0.0)), (T,) + _fija(ESPADA_LISTA)])
    _escudo(m, [(0.0,) + _fija(ESCUDO_GUARDIA), (T / 2,) + _fija(ESCUDO_GUARDIA, (0.0, 0.25, 0.0)), (T,) + _fija(ESCUDO_GUARDIA)])
    return pies_quietos(m, d=(-2.3, -2.2), i=(1.6, 2.4), polo_abre=14.0)


def alerta():
    """Al ver a alguien (0,9 s): un respingo, la cabeza arriba hacia el y sube el escudo y el arma (acaba en la guardia)."""
    L = 0.9
    m = Mov("alerta", L, bucle=False)
    m.mover("cadera", (0.0, (0.0, -0.55, 0.0)), (0.12, (0.0, -0.2, -0.3)), (0.45, (0.0, -1.6, -0.2)), (L, (0.0, -1.5, -0.2)))
    m.giro("cadera", (0.0, (3.5, 0.0, 0.0)), (0.12, (-3.0, 0.0, 0.0)), (0.5, (6.0, -12.0, 0.0)), (L, (6.0, -14.0, 0.0)))
    m.giro("cintura", (0.0, (5.0, 0.0, 0.0)), (0.12, (-2.0, 0.0, 0.0)), (0.5, (4.0, 5.0, 0.0)), (L, (4.0, 6.0, 0.0)))
    m.giro("pecho", (0.0, (8.0, 0.0, 0.0)), (0.12, (-6.0, 0.0, 0.0)), (0.5, (5.0, 4.0, 0.0)), (L, (5.0, 4.0, 0.0)))
    m.giro("cuello", (0.0, (7.0, 0.0, 0.0)), (0.1, (-4.0, 0.0, 0.0)), (L, (3.0, 0.0, 0.0)))
    m.giro("cabeza", (0.0, (-12.0, 0.0, 0.0)), (0.08, (-22.0, 0.0, 6.0)), (0.3, (-10.0, 3.0, 0.0)), (L, (-8.0, 4.0, 0.0)))
    _espada(m, [(0.0,) + ESPADA_BAJA, (0.15,) + _fija(ESPADA_BAJA, (0.0, 0.8, 0.0)), (0.55,) + ESPADA_LISTA, (L,) + ESPADA_LISTA])
    _escudo(m, [(0.0,) + ESCUDO_COLGADO, (0.18,) + _fija(ESCUDO_COLGADO, (0.0, 1.0, 0.6)), (0.5,) + ESCUDO_GUARDIA,
                (L,) + ESCUDO_GUARDIA])
    a = math.radians(12.0)
    m.ik("pierna_d", lambda t: np.array([-1.95 - 0.35 * A.suave((t - 0.2) / 0.35), TOBILLO_Y + 0.9 * math.sin(math.pi *
                                         min(1, max(0, (t - 0.2) / 0.35))), -0.5 - 1.7 * A.suave((t - 0.2) / 0.35)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([1.9 - 0.3 * A.suave((t - 0.3) / 0.3), TOBILLO_Y + 0.7 * math.sin(math.pi *
                                        min(1, max(0, (t - 0.3) / 0.3))), 0.4 + 2.0 * A.suave((t - 0.3) / 0.3)]),
         (math.sin(a), 0.0, math.cos(a)))
    return m


def muerte():
    """El golpe que lo tira (1,7 s): se dobla hacia atras, cae de rodillas, suelta lo que lleva y se derrumba de cara al suelo
    (la cadera gira 90 grados hacia delante y baja hasta el suelo; las piernas, estiradas detras)."""
    L = 1.7
    m = Mov("muerte", L, bucle=False)
    # la cadera: atras, de rodillas, y de cara al suelo (con un pequeno rebote)
    m.mover("cadera", (0.0, (0.0, -0.5, 0.0)), (0.22, (0.0, -0.4, -1.2)), (0.62, (0.0, -7.0, -0.6)),
            (1.12, (0.0, -12.6, 4.2)), (1.22, (0.0, -13.2, 4.6)), (1.34, (0.0, -12.9, 4.6)), (L, (0.0, -13.05, 4.6)))
    m.giro("cadera", (0.0, (3.0, 0.0, 0.0)), (0.22, (-12.0, 4.0, 3.0)), (0.62, (8.0, 6.0, 2.0)),
           (1.12, (84.0, 4.0, 4.0)), (1.22, (91.0, 3.0, 4.0)), (1.34, (88.0, 3.0, 4.0)), (L, (89.0, 3.0, 4.0)))
    m.giro("cintura", (0.0, (5.0, 0.0, 0.0)), (0.22, (-10.0, 0.0, 0.0)), (0.62, (14.0, 0.0, 0.0)), (1.12, (4.0, 0.0, 0.0)),
           (L, (0.0, 0.0, 0.0)))
    m.giro("pecho", (0.0, (8.0, 0.0, 0.0)), (0.22, (-14.0, 0.0, 0.0)), (0.62, (16.0, 0.0, 0.0)), (1.12, (2.0, 0.0, 0.0)),
           (L, (-2.0, 0.0, 0.0)))
    m.giro("cuello", (0.0, (7.0, 0.0, 0.0)), (0.22, (-10.0, 0.0, 0.0)), (0.62, (18.0, 0.0, 0.0)), (1.1, (8.0, 0.0, 0.0)),
           (L, (-12.0, 0.0, 0.0)))
    m.giro("cabeza", (0.0, (-12.0, 0.0, 0.0)), (0.22, (-26.0, 0.0, -6.0)), (0.62, (12.0, 10.0, 0.0)), (1.1, (0.0, 30.0, 0.0)),
           (1.22, (-10.0, 62.0, 0.0)), (L, (-6.0, 66.0, 4.0)))
    # los brazos, sin fuerza: hacia atras al recibir, cuelgan de rodillas y quedan por delante en el suelo
    for lado, s in (("d", -1), ("i", 1)):
        m.giro("brazo_" + lado, (0.0, (-14.0, s * -4.0, s * 6.0)), (0.22, (22.0, 0.0, s * 26.0)), (0.62, (8.0, 0.0, s * 10.0)),
               (1.12, (-110.0, s * 10.0, s * 30.0)), (1.22, (-150.0, s * 14.0, s * 40.0)), (L, (-150.0 + 6 * s, s * 14.0, s * 42.0)))
        m.giro("antebrazo_" + lado, (0.0, (-34.0, 0.0, 0.0)), (0.22, (-20.0, 0.0, 0.0)), (0.62, (-10.0, 0.0, 0.0)),
               (1.12, (-20.0, 0.0, 0.0)), (L, (-40.0 if lado == "d" else -70.0, 0.0, 0.0)))
        m.giro("mano_" + lado, (0.0, (0.0, 0.0, 0.0)), (L, (20.0, 0.0, 0.0)))
    # las piernas: un paso atras, de rodillas (las espinillas en el suelo), y estiradas detras
    for lado, s in (("d", -1), ("i", 1)):
        x = PIES[lado]

        def tobillo(t, x=x, s=s):
            cl = [(0.0, (x, TOBILLO_Y, -0.5 if s < 0 else 0.4)), (0.22, (x, TOBILLO_Y + 0.3, -1.8 if s < 0 else 0.0)),
                  (0.62, (x * 1.05, 1.3, -4.4)), (1.12, (x * 1.15, 1.4, -8.8)), (1.22, (x * 1.15, 1.2, -9.4)),
                  (L, (x * 1.15, 1.25, -9.4))]
            return A.Curva(cl)(t)
        m.ik("pierna_" + lado, tobillo, lambda t, s=s: np.array([s * 0.2, -A.suave((t - 0.3) / 0.6), 1.0 - A.suave((t - 0.6) / 0.6)]))
        m.pie(lado, lambda t: (A.Curva([(0.0, (0.0, 0, 0)), (0.3, (8.0, 0, 0)), (0.62, (60.0, 0, 0)), (1.12, (95.0, 0, 0)),
                                        (L, (96.0, 0, 0))])(t)[0], 0.0, 0.0))
    return m


def todas():
    return [quieto(), andar(), correr(), guardia(), alerta(), muerte()]


# ------------------------------------------------------------------ guardar y ver

def muestras(m, esq, fps=FPS):
    n = max(2, int(round(m.largo * fps)) + (0 if m.bucle else 1))
    return [m.pose(k / fps if not m.bucle else k * m.largo / n, esq) for k in range(n)]


def guardar():
    import hueco_pelea as P
    import hueco_critico as HC
    esq = H.esqueleto()
    nombres = [h.nombre for h in esq.huesos]
    clips = {}
    combate = {**P.COMBATE, **HC.COMBATE}
    for m in todas() + P.todas() + HC.todas():
        q, p = [], []
        usados = set()
        for pose in muestras(m, esq):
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
        if m.nombre in combate:
            c["combate"] = {k: [round(x, 3) for x in v] for k, v in combate[m.nombre].items()}
        clips[m.nombre] = c
    d = {"formato": 1, "fps": FPS, "huesos": nombres, "clips": clips}
    ruta = os.path.join(H.ASSETS, "animaciones", "soldado_hueco.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    print("animaciones del soldado hueco: %d (%d KB) -> %s" % (len(clips), os.path.getsize(ruta) // 1024,
                                                              os.path.relpath(ruta, H.RAIZ)))


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), noche=False):
    """Una tira de n fotogramas por camara (con el soldado, sin las armas: las pone el juego)."""
    import malla3d as M
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = H.esqueleto()
    ps, tex = H.hacer(("capacete",))
    ps = [p for p in ps if p.grupo is None or p.grupo == "capacete"]
    cams = {"lado": ((-3.4, 1.2, 0.3), (0, 0.95, 0.3)), "tres_cuartos": ((-2.4, 1.5, 2.6), (0, 0.95, 0.2)),
            "frente": ((0.3, 1.2, 3.4), (0, 0.95, 0)), "detras": ((1.0, 1.4, -3.2), (0, 0.95, 0))}
    filas = []
    for k in camaras:
        cam, mira = cams[k]
        cuadros = []
        for j in range(n):
            t = m.largo * j / (n if m.bucle else max(1, n - 1))
            pose = m.pose(t, esq)
            defo = M.deformar(ps, esq, pose)
            extra = V.suelo() + armas(esq, pose)
            tris = V.triangulos(defo, tex.shape[1], tex.shape[0], extra=extra)
            cuadros.append(V.dibujar(tris, tex, cam, mira, ancho=200, alto=260, fov=38, noche=noche, ss=1))
        fila = Image.new("RGB", (200 * n, 260))
        for j, c in enumerate(cuadros):
            fila.paste(c, (200 * j, 0))
        filas.append(fila)
    out = Image.new("RGB", (200 * n, 260 * len(filas) + 16), (30, 30, 36))
    for j, f in enumerate(filas):
        out.paste(f, (0, 16 + 260 * j))
    ImageDraw.Draw(out).text((4, 2), "%s (%.2f s%s)" % (m.nombre, m.largo, ", bucle" if m.bucle else ""), fill=(255, 255, 255))
    out.save(os.path.join(carpeta, m.nombre + ".png"))


def armas(esq, pose):
    """La espada y el escudo como cajas de color (para ver donde van): en los ejes de cada mano, desde su agarre."""
    mundo = esq.mundo(pose)
    out = []
    caja_esp = [((-0.25, -0.85, 2.0), (0.25, 0.85, 17.0)), ((-0.6, -3.0, 1.2), (0.6, 3.0, 2.0)), ((-0.5, -0.6, -2.6), (0.5, 0.6, 1.2))]
    caja_esc = [((2.0, -3.6, -7.6), (2.6, 7.6, 6.2))]
    for lado, cajas, col in (("d", caja_esp, (0.72, 0.74)), ("i", caja_esc, (0.42, 0.3))):
        m = mundo["mano_" + lado]
        g = np.array([(-1 if lado == "d" else 1) * H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
        o = (m @ np.array([*g, 1.0]))[:3]
        R = m[:3, :3]
        for a, b in cajas:
            x0, y0, z0 = a
            x1, y1, z1 = b
            P = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1],
                          [x0, y1, z1]])
            P = ((R @ P.T).T + o) / 16.0
            for c in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]:
                n = np.cross(P[c[1]] - P[c[0]], P[c[2]] - P[c[0]])
                n = n / max(np.linalg.norm(n), 1e-9)
                for tri in ((c[0], c[1], c[2]), (c[0], c[2], c[3])):
                    out.append((P[list(tri)], np.array([n] * 3), [col] * 3, 4))
    return out


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            tira(m, carpeta)
            print("vista", m.nombre)
    else:
        guardar()
