"""La pelea del soldado hueco (parte 13b2): sus golpes con la espada (o lo que lleve de una mano) y el escudo, como los de los
soldados de Elden Ring: la preparacion lenta (se ve venir: para esquivar o parar), el golpe deprisa, el seguir del golpe y la
vuelta a la guardia; con el cuerpo que se tuerce (la fuerza sale de la cadera), el paso (los pies con IK) y la cabeza mirando al
enemigo. Y lo que le pasa: cubrirse con el escudo y el golpe parado, el tambaleo (flojo y fuerte), la guardia rota y el golpe
desviado (se queda abierto: ahi entran los criticos de la parte 13b3), el paso atras y andar en guardia hacia los cuatro lados.

    tajo            en diagonal, del hombro derecho a la cadera izquierda, con un paso (el primero de la tanda)
    reves           el segundo: de abajo a la izquierda, sube cruzando hasta la derecha
    estocada        recoge el arma junto a la cadera, se lanza con un paso largo y mete la punta
    escudo          el golpe de escudo: se echa encima con el hombro y lo empuja de frente (empuja mucho, apenas hace dano)
    bloquear        cubierto con el escudo (en bucle): el escudo alto y el arma atras, lista
    bloqueo         el golpe parado con el escudo
    tambaleo        un golpe: la cabeza y el pecho atras, un paso atras
    tambaleo_fuerte un golpe fuerte: se dobla atras, dos pasos con los brazos abiertos
    guardia_rota    el escudo sale despedido, abierto y tambaleandose (el critico)
    desviado        su golpe desviado: el brazo despedido atras, abierto (el critico)
    paso_atras      un saltito atras sin bajar la guardia
    guardia_andar   andar en guardia (y _i, _d, _a: a la izquierda, a la derecha y hacia atras)

Las manos van por claves (t, agarre, hoja, filo, codo): el agarre y el codo en los ejes del pecho (como si el cuerpo estuviera
derecho: los hombros en (+-3,05, 25, -0,3)) y la hoja y el filo en los del cuerpo (hacia donde apunta de verdad: delante, al
enemigo), que se pasan a los del pecho con lo que se tuerce el cuerpo en cada clave (`_mano`). Un tajo es un giro de la hoja en
su plano (`tajo(fi, arriba)`: a `fi` grados; 0, delante). Lo que usa el juego de cada clip, en `COMBATE`.

Ejes: los del cuerpo (pixeles): x a la izquierda, y arriba, z delante.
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

TOBILLO = HM.TOBILLO_Y
# la guardia (la animacion "guardia"): lo que se tuerce y se inclina el cuerpo (cadera, cintura, pecho), las manos y los pies
G_GIROS, G_INCL, G_BAJA, G_ADELANTE = (-14.0, 6.0, 4.0), (6.0, 4.0, 5.0), 1.5, -0.2
G_TORSO = (G_GIROS, G_INCL, G_BAJA, G_ADELANTE)
G_ESPADA, G_ESCUDO = HM.ESPADA_LISTA, HM.ESCUDO_GUARDIA
G_PIE_D, G_PIE_I = (-2.3, TOBILLO, -2.2), (1.6, TOBILLO, 2.4)
SG0, SI0 = sum(G_GIROS), sum(G_INCL)

# lo que usa el juego de cada clip (como los del caballero; segundos): `corta` (cuando da el arma; en el golpe de escudo, el
# escudo), `avance` (de cuando a cuando se echa adelante y cuantos bloques; negativo, atras), `combo` (desde cuando sigue el
# siguiente golpe de la tanda) y `abierto` (cuando se le puede dar el golpe critico: con la guardia rota y desviado)
COMBATE = {
    "tajo": {"corta": (0.49, 0.62), "avance": (0.42, 0.62, 0.5), "combo": (0.66, 0.72)},
    "reves": {"corta": (0.27, 0.40), "avance": (0.2, 0.42, 0.3)},
    "estocada": {"corta": (0.57, 0.69), "avance": (0.5, 0.7, 1.4)},
    "escudo": {"corta": (0.40, 0.50), "avance": (0.32, 0.5, 0.55)},
    "paso_atras": {"avance": (0.04, 0.3, -1.4)},
    "guardia_rota": {"abierto": (0.3, 1.3)},
    "desviado": {"abierto": (0.25, 1.3)},
}


# ------------------------------------------------------------------ ayudas

def _torso(m, claves):
    """El cuerpo por claves (t, (giro de la cadera, de la cintura, del pecho), (inclinacion de la cadera, de la cintura, del
    pecho), lo que baja la cadera, lo que va adelante); el cuello y la cabeza deshacen lo que se tuerce y se inclina desde la
    guardia (asi miran al enemigo; en la guardia, los de la guardia). Devuelve las claves (para `_mano`)."""
    m.giro("cadera", *[(t, (inc[0], g[0], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("cintura", *[(t, (inc[1], g[1], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("pecho", *[(t, (inc[2], g[2], 0.0)) for t, g, inc, _, _ in claves])
    m.mover("cadera", *[(t, (0.0, -baja, adelante)) for t, _, _, baja, adelante in claves])
    m.giro("cuello", *[(t, (3.0 - (sum(inc) - SI0) * 0.35, -(sum(g) - SG0) * 0.4, 0.0)) for t, g, inc, _, _ in claves])
    m.giro("cabeza", *[(t, (-8.0 - (sum(inc) - SI0) * 0.65, 4.0 - (sum(g) - SG0) * 0.6, 0.0)) for t, g, inc, _, _ in claves])
    return claves


def _torso_en(claves, t):
    """Lo torcido y lo inclinado del cuerpo a los t segundos (lo de las claves, en linea recta entre ellas)."""
    if t <= claves[0][0]:
        return claves[0][1], claves[0][2]
    for a, b in zip(claves, claves[1:]):
        if a[0] <= t <= b[0]:
            s = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (tuple(x + (y - x) * s for x, y in zip(a[1], b[1])), tuple(x + (y - x) * s for x, y in zip(a[2], b[2])))
    return claves[-1][1], claves[-1][2]


def _giro_pecho(giros, incl):
    R = np.eye(3)
    for g, i in zip(giros, incl):
        R = R @ A.q_a_matriz(A.q_euler(i, g, 0.0))
    return R


def tajo(fi, arriba, adelante=(0.0, 0.0, 1.0)):
    """La hoja y el filo de un tajo a `fi` grados en su plano (el de `arriba` —de donde viene— y `adelante`, en los ejes del
    cuerpo): 0, la hoja delante; -90, hacia `arriba`; 90, hacia el otro lado. El filo, hacia donde va el golpe."""
    a = np.asarray(arriba, float)
    a = a / np.linalg.norm(a)
    b = np.asarray(adelante, float)
    b = b - a * np.dot(a, b)
    b = b / np.linalg.norm(b)
    r = math.radians(fi)
    return tuple(math.cos(r) * b - math.sin(r) * a), tuple(-math.sin(r) * b - math.cos(r) * a)


def _mano(m, lado, torso, claves):
    """Una mano por claves (t, agarre, hoja, filo, codo): el agarre y el codo en los ejes del pecho; la hoja y el filo en los del
    cuerpo (se pasan a los del pecho con el cuerpo de las claves de `torso`). En vez de (hoja, filo), ("tajo", fi, arriba)."""
    out = []
    for k in claves:
        t, g = k[0], k[1]
        if k[2] == "tajo":
            h, f = tajo(k[3], k[4])
            c = k[5]
        else:
            h, f, c = k[2], k[3], k[4]
        R = _giro_pecho(*_torso_en(torso, t))
        out.append((t, g, tuple(R.T @ np.asarray(h, float)), tuple(R.T @ np.asarray(f, float)), c))
    (HM._espada if lado == "d" else HM._escudo)(m, out)


def _guardia_mano(lado):
    """La mano de la guardia como clave de `_mano` (la hoja y el filo de la guardia pasados a los ejes del cuerpo)."""
    g, h, f, c = G_ESPADA if lado == "d" else G_ESCUDO
    R = _giro_pecho(G_GIROS, G_INCL)
    return (g, tuple(R @ np.asarray(h, float)), tuple(R @ np.asarray(f, float)), c)


GD, GI = _guardia_mano("d"), _guardia_mano("i")


def _pies(m, d, i, abre=12.0):
    """Los pies por claves (t, (x, y, z) del tobillo), planos (con la rodilla hacia delante y algo afuera)."""
    cd = A.Curva([(t, v) for t, v in d])
    ci = A.Curva([(t, v) for t, v in i])
    a = math.radians(abre)
    m.ik("pierna_d", lambda t: cd(t), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: ci(t), (math.sin(a), 0.0, math.cos(a)))


# ------------------------------------------------------------------ los golpes

TAJO_ARRIBA = (-0.5, 0.85, 0.0)          # el tajo viene de arriba a la derecha
REVES_ARRIBA = (0.95, -0.3, 0.0)         # el reves, de la izquierda y algo de abajo
FIN_TAJO = ((0.6, 18.4, 5.6), "tajo", 72.0, TAJO_ARRIBA, (-0.5, -1.0, 0.1))
TORSO_FIN_TAJO = ((12.0, 14.0, 18.0), (10.0, 8.0, 9.0), 2.2, 1.2)
ESCUDO_FIN_TAJO = ((4.0, 19.4, 2.4), (0.1, 1.0, -0.1), (-0.3, -0.3, 0.9), (1.0, -0.5, -0.4))


def tajo_clip():
    """El tajo en diagonal (1,25 s): sube la espada por encima del hombro derecho torciendo el cuerpo (se ve venir: 0,42 s), la
    baja en diagonal hasta la cadera izquierda con un paso adelante (corta de 0,49 a 0,62), la deja seguir y la vuelve a subir
    delante (sin pasar por las piernas) hasta la guardia."""
    L = 1.25
    m = Mov("tajo", L, bucle=False)
    T = _torso(m, [(0.00,) + G_TORSO,
                   (0.28, (-28.0, -14.0, -18.0), (3.0, 1.0, -3.0), 1.4, -0.6),
                   (0.42, (-32.0, -16.0, -22.0), (2.0, 0.0, -5.0), 1.3, -0.8),
                   (0.50, (-14.0, -4.0, -2.0), (6.0, 4.0, 3.0), 1.7, 0.3),
                   (0.58, (6.0, 10.0, 14.0), (9.0, 7.0, 8.0), 2.1, 1.0),
                   (0.68,) + TORSO_FIN_TAJO,
                   (0.92, (2.0, 8.0, 8.0), (8.0, 6.0, 6.0), 1.9, 0.6),
                   (L,) + G_TORSO])
    _mano(m, "d", T, [(0.00,) + GD,
                      (0.28, (-4.4, 27.2, -0.4), "tajo", -125.0, TAJO_ARRIBA, (-1.0, 0.4, -0.3)),
                      (0.42, (-4.2, 28.6, -1.0), "tajo", -140.0, TAJO_ARRIBA, (-1.0, 0.5, -0.4)),
                      (0.50, (-3.6, 27.0, 4.5), "tajo", -40.0, TAJO_ARRIBA, (-1.0, -0.2, -0.3)),
                      (0.55, (-2.2, 23.6, 8.6), "tajo", 8.0, TAJO_ARRIBA, (-0.8, -0.7, -0.1)),
                      (0.60, (-0.5, 20.2, 7.2), "tajo", 48.0, TAJO_ARRIBA, (-0.6, -1.0, 0.0)),
                      (0.68,) + FIN_TAJO,
                      (0.92, (-2.4, 19.2, 6.4), (-0.1, 0.35, 0.93), (0.0, -0.93, 0.35), (-0.6, -0.9, -0.3)),
                      (L,) + GD])
    _mano(m, "i", T, [(0.00,) + GI,
                      (0.42, (3.0, 20.4, 4.8), (0.05, 1.0, 0.1), (-0.85, -0.1, 0.5), (1.0, -0.4, -0.3)),
                      (0.68,) + ESCUDO_FIN_TAJO,
                      (L,) + GI])
    _pies(m, [(0.0, G_PIE_D), (0.42, (-2.4, TOBILLO, -2.6)), (0.62, (-2.3, TOBILLO, -5.6)), (0.82, (-2.2, TOBILLO + 0.9, -3.8)),
              (0.98, G_PIE_D), (L, G_PIE_D)],
          [(0.0, G_PIE_I), (0.42, (1.7, TOBILLO, 2.2)), (0.50, (1.8, TOBILLO + 1.2, 4.0)), (0.58, (1.9, TOBILLO, 5.8)),
           (0.82, (1.9, TOBILLO, 4.8)), (1.06, (1.7, TOBILLO + 0.6, 3.3)), (L, G_PIE_I)])
    return m


def reves():
    """El reves (1,0 s): el segundo golpe de la tanda; de donde acaba el tajo (abajo a la izquierda) se lleva la espada atras a la
    izquierda y la pasa cruzando, algo de abajo arriba, hasta la derecha (corta de 0,27 a 0,40), y vuelve a la guardia."""
    L = 1.0
    m = Mov("reves", L, bucle=False)
    T = _torso(m, [(0.00,) + TORSO_FIN_TAJO,
                   (0.16, (18.0, 16.0, 22.0), (8.0, 6.0, 6.0), 2.2, 1.0),
                   (0.30, (2.0, 2.0, 4.0), (5.0, 3.0, 3.0), 1.9, 0.9),
                   (0.40, (-20.0, -12.0, -18.0), (3.0, 1.0, -2.0), 1.7, 0.9),
                   (0.55, (-24.0, -14.0, -20.0), (3.0, 1.0, -2.0), 1.6, 0.7),
                   (0.80, (-16.0, 2.0, 2.0), (5.0, 3.0, 4.0), 1.5, 0.1),
                   (L,) + G_TORSO])
    _mano(m, "d", T, [(0.00,) + FIN_TAJO,
                      (0.16, (1.6, 19.6, 3.6), "tajo", -100.0, REVES_ARRIBA, (-0.8, -0.6, -0.3)),
                      (0.27, (0.2, 21.0, 7.4), "tajo", -40.0, REVES_ARRIBA, (-0.7, -0.8, -0.2)),
                      (0.33, (-2.2, 22.0, 9.0), "tajo", 10.0, REVES_ARRIBA, (-0.6, -0.9, -0.1)),
                      (0.40, (-5.0, 22.6, 6.6), "tajo", 60.0, REVES_ARRIBA, (-0.9, -0.5, -0.2)),
                      (0.55, (-6.0, 23.0, 4.6), "tajo", 78.0, REVES_ARRIBA, (-1.0, -0.4, -0.3)),
                      (L,) + GD])
    _mano(m, "i", T, [(0.00,) + ESCUDO_FIN_TAJO,
                      (0.40, (3.0, 20.2, 4.8), (0.05, 1.0, 0.1), (-0.85, -0.1, 0.5), (1.0, -0.4, -0.3)),
                      (L,) + GI])
    _pies(m, [(0.0, (-2.3, TOBILLO, -5.6)), (0.25, (-2.3, TOBILLO, -6.2)), (0.42, (-2.3, TOBILLO, -7.2)),
              (0.62, (-2.3, TOBILLO + 0.8, -4.6)), (0.82, G_PIE_D), (L, G_PIE_D)],
          [(0.0, (1.9, TOBILLO, 4.8)), (0.42, (1.9, TOBILLO, 4.0)), (0.7, (1.7, TOBILLO + 0.5, 3.0)), (L, G_PIE_I)])
    return m


def estocada():
    """La estocada (1,35 s): recoge el arma atras junto a la cadera con la punta al frente y se agacha (0,48 s), se lanza con un
    paso largo y mete la punta derecha al frente (corta de 0,57 a 0,69; se echa adelante 1,4 bloques) y vuelve."""
    L = 1.35
    m = Mov("estocada", L, bucle=False)
    T = _torso(m, [(0.00,) + G_TORSO,
                   (0.32, (-28.0, -10.0, -12.0), (10.0, 4.0, 2.0), 2.6, -1.4),
                   (0.48, (-32.0, -12.0, -14.0), (12.0, 5.0, 3.0), 2.9, -1.8),
                   (0.60, (-4.0, 6.0, 10.0), (14.0, 7.0, 7.0), 3.0, 1.8),
                   (0.70, (8.0, 10.0, 14.0), (15.0, 7.0, 7.0), 3.2, 2.4),
                   (0.92, (4.0, 8.0, 10.0), (12.0, 6.0, 6.0), 2.8, 1.6),
                   (L,) + G_TORSO])
    adelante, abajo = (0.03, 0.04, 1.0), (0.0, -1.0, 0.04)
    _mano(m, "d", T, [(0.00,) + GD,
                      (0.32, (-5.2, 18.0, -1.6), adelante, abajo, (-0.7, -0.4, -0.7)),
                      (0.48, (-5.4, 18.2, -2.4), adelante, abajo, (-0.7, -0.3, -0.8)),
                      (0.58, (-3.0, 20.6, 5.0), adelante, abajo, (-0.6, -0.8, -0.3)),
                      (0.66, (-1.7, 22.0, 9.0), adelante, abajo, (-0.4, -1.0, 0.0)),
                      (0.80, (-1.9, 21.6, 8.6), adelante, abajo, (-0.4, -1.0, 0.0)),
                      (L,) + GD])
    _mano(m, "i", T, [(0.00,) + GI,
                      (0.48, (2.2, 20.2, 5.2), (0.05, 1.0, 0.1), (-0.9, 0.0, 0.3), (1.0, -0.4, -0.3)),
                      (0.66, (5.0, 18.6, 0.8), (0.12, 1.0, -0.15), (-0.2, -0.4, 0.9), (1.0, -0.6, -0.5)),
                      (L,) + GI])
    _pies(m, [(0.0, G_PIE_D), (0.48, (-2.4, TOBILLO, -3.0)), (0.66, (-2.4, TOBILLO, -10.5)), (0.9, (-2.4, TOBILLO, -9.5)),
              (1.1, (-2.3, TOBILLO + 1.0, -5.0)), (L, G_PIE_D)],
          [(0.0, G_PIE_I), (0.48, (1.6, TOBILLO, 1.6)), (0.56, (1.8, TOBILLO + 1.6, 4.8)), (0.64, (1.9, TOBILLO, 7.4)),
           (0.95, (1.9, TOBILLO, 6.4)), (1.2, (1.7, TOBILLO + 0.6, 3.6)), (L, G_PIE_I)])
    return m


def escudo():
    """El golpe de escudo (1,0 s): recoge el escudo, se echa encima con el hombro y lo empuja de frente (da de 0,40 a 0,50;
    empuja mucho y apenas hace dano) y vuelve."""
    L = 1.0
    m = Mov("escudo", L, bucle=False)
    T = _torso(m, [(0.00,) + G_TORSO,
                   (0.28, (12.0, 14.0, 18.0), (6.0, 4.0, 4.0), 2.2, -0.8),
                   (0.42, (-14.0, -10.0, -16.0), (12.0, 7.0, 7.0), 2.6, 1.8),
                   (0.55, (-18.0, -12.0, -18.0), (11.0, 6.0, 6.0), 2.4, 1.6),
                   (L,) + G_TORSO])
    arriba, brazo = (0.0, 1.0, 0.05), (-1.0, 0.0, 0.1)
    _mano(m, "d", T, [(0.00,) + GD,
                      (0.28, (-4.8, 18.6, 1.0), (-0.2, 0.3, 0.93), (0.0, -0.95, 0.3), (-0.8, -0.6, -0.4)),
                      (0.45, (-5.4, 18.2, -0.6), (-0.3, 0.2, 0.93), (0.0, -0.98, 0.2), (-0.8, -0.5, -0.5)),
                      (L,) + GD])
    _mano(m, "i", T, [(0.00,) + GI,
                      (0.28, (2.6, 20.4, 3.4), arriba, brazo, (1.0, -0.3, -0.4)),
                      (0.44, (1.4, 21.0, 8.2), arriba, brazo, (1.0, -0.4, -0.2)),
                      (0.55, (1.5, 20.8, 7.8), arriba, brazo, (1.0, -0.4, -0.2)),
                      (L,) + GI])
    _pies(m, [(0.0, G_PIE_D), (0.3, (-2.3, TOBILLO, -2.6)), (0.48, (-2.3, TOBILLO, -6.0)), (0.7, (-2.3, TOBILLO + 0.8, -3.5)),
              (L, G_PIE_D)],
          [(0.0, G_PIE_I), (0.32, (1.7, TOBILLO + 1.0, 3.6)), (0.44, (1.8, TOBILLO, 5.6)), (0.75, (1.7, TOBILLO, 4.4)),
           (L, G_PIE_I)])
    return m


# ------------------------------------------------------------------ cubrirse y lo que le pasa

B_TORSO = ((-18.0, 4.0, 0.0), (9.0, 6.0, 6.0), 2.1, -0.3)
B_ESPADA = ((-4.6, 18.6, 2.6), (-0.12, 0.28, 0.95), (0.0, -0.95, 0.28), (-0.7, -0.6, -0.4))
B_ESCUDO = ((1.0, 22.6, 6.4), (0.05, 1.0, 0.08), (-1.0, 0.0, 0.1), (1.0, -0.3, -0.3))


def bloquear():
    """Cubierto con el escudo (en bucle, 2 s): mas agachado, el escudo alto delante de la cara y el arma atras, lista."""
    T = 2.0
    m = Mov("bloquear", T)
    tor = _torso(m, [(0.0,) + B_TORSO, (T / 2, B_TORSO[0], (B_TORSO[1][0], B_TORSO[1][1], B_TORSO[1][2] + 1.0), B_TORSO[2] + 0.12,
                                       B_TORSO[3]), (T,) + B_TORSO])
    _mano(m, "d", tor, [(0.0,) + B_ESPADA, (T / 2,) + HM._fija(B_ESPADA, (0.0, -0.2, 0.0)), (T,) + B_ESPADA])
    _mano(m, "i", tor, [(0.0,) + B_ESCUDO, (T / 2,) + HM._fija(B_ESCUDO, (0.0, -0.15, 0.0)), (T,) + B_ESCUDO])
    _pies(m, [(0.0, (-2.4, TOBILLO, -2.6)), (T, (-2.4, TOBILLO, -2.6))], [(0.0, (1.7, TOBILLO, 2.6)), (T, (1.7, TOBILLO, 2.6))],
          abre=15.0)
    return m


def bloqueo():
    """El golpe parado con el escudo (0,45 s): el escudo y el cuerpo empujados hacia atras, y vuelve a cubrirse."""
    L = 0.45
    m = Mov("bloqueo", L, bucle=False)
    tor = _torso(m, [(0.0,) + B_TORSO, (0.07, (-10.0, 10.0, 8.0), (-3.0, -2.0, -3.0), 2.4, -1.4), (L,) + B_TORSO])
    _mano(m, "d", tor, [(0.0,) + B_ESPADA, (0.07, (-4.8, 18.8, 1.6), (-0.2, 0.4, 0.9), (0.0, -0.9, 0.4), (-0.7, -0.6, -0.4)),
                        (L,) + B_ESPADA])
    _mano(m, "i", tor, [(0.0,) + B_ESCUDO, (0.07, (1.6, 23.2, 4.4), (0.15, 1.0, -0.12), (-1.0, 0.0, 0.05), (1.0, -0.3, -0.3)),
                        (L,) + B_ESCUDO])
    _pies(m, [(0.0, (-2.4, TOBILLO, -2.6)), (0.12, (-2.4, TOBILLO, -3.0)), (L, (-2.4, TOBILLO, -2.6))],
          [(0.0, (1.7, TOBILLO, 2.6)), (0.1, (1.7, TOBILLO, 2.2)), (L, (1.7, TOBILLO, 2.6))], abre=15.0)
    return m


def _reaccion(nombre, L, torso, espada, escudo_, pies_d, pies_i):
    m = Mov(nombre, L, bucle=False)
    tor = _torso(m, torso)
    _mano(m, "d", tor, espada)
    _mano(m, "i", tor, escudo_)
    _pies(m, pies_d, pies_i)
    return m


def tambaleo():
    """El tambaleo de un golpe (0,7 s): la cabeza y el pecho atras, un paso atras y vuelve."""
    return _reaccion("tambaleo", 0.7,
                     [(0.00,) + G_TORSO, (0.08, (-6.0, 14.0, 16.0), (-10.0, -10.0, -14.0), 1.8, -1.2),
                      (0.30, (-8.0, 10.0, 12.0), (-4.0, -4.0, -6.0), 1.9, -1.4), (0.7,) + G_TORSO],
                     [(0.00,) + GD, (0.1, (-5.6, 18.8, 1.6), (-0.4, 0.45, 0.8), (0.0, -0.87, 0.5), (-0.8, -0.6, -0.3)), (0.7,) + GD],
                     [(0.00,) + GI, (0.1, (3.6, 20.6, 3.4), (0.2, 1.0, -0.1), (-0.7, -0.1, 0.7), (1.0, -0.4, -0.3)), (0.7,) + GI],
                     [(0.0, G_PIE_D), (0.22, (-2.4, TOBILLO + 0.6, -3.6)), (0.34, (-2.4, TOBILLO, -4.2)), (0.7, G_PIE_D)],
                     [(0.0, G_PIE_I), (0.4, (1.6, TOBILLO, 1.6)), (0.7, G_PIE_I)])


def tambaleo_fuerte():
    """El tambaleo de un golpe fuerte (1,1 s): se dobla hacia atras, dos pasos atras con los brazos abiertos y vuelve."""
    return _reaccion("tambaleo_fuerte", 1.1,
                     [(0.00,) + G_TORSO, (0.1, (-4.0, 16.0, 18.0), (-14.0, -14.0, -18.0), 2.0, -1.8),
                      (0.45, (-10.0, 8.0, 10.0), (-6.0, -6.0, -8.0), 2.4, -2.4), (0.8, (-12.0, 6.0, 6.0), (2.0, 1.0, 0.0), 1.8, -0.8),
                      (1.1,) + G_TORSO],
                     [(0.00,) + GD, (0.12, (-6.4, 20.0, -0.2), (-0.6, 0.6, 0.5), (0.0, -0.64, 0.77), (-0.9, -0.3, -0.3)),
                      (0.6, (-6.0, 18.0, 1.6), (-0.4, 0.3, 0.86), (0.0, -0.95, 0.33), (-0.8, -0.6, -0.3)), (1.1,) + GD],
                     [(0.00,) + GI, (0.12, (5.6, 19.6, 1.6), (0.3, 1.0, -0.2), (-0.3, -0.1, 0.95), (1.0, -0.5, -0.3)),
                      (0.6, (4.6, 19.6, 3.0), (0.15, 1.0, -0.1), (-0.6, -0.1, 0.8), (1.0, -0.4, -0.3)), (1.1,) + GI],
                     [(0.0, G_PIE_D), (0.2, (-2.5, TOBILLO + 0.9, -4.2)), (0.32, (-2.5, TOBILLO, -5.4)), (0.75, (-2.4, TOBILLO, -5.0)),
                      (0.95, (-2.3, TOBILLO + 0.6, -3.2)), (1.1, G_PIE_D)],
                     [(0.0, G_PIE_I), (0.42, (1.6, TOBILLO + 0.9, 0.4)), (0.55, (1.7, TOBILLO, -0.6)), (0.85, (1.6, TOBILLO, 1.2)),
                      (1.1, G_PIE_I)])


def guardia_rota():
    """La guardia rota (1,7 s; de cubierto con el escudo): el escudo sale despedido hacia fuera, el cuerpo atras y abierto,
    tambaleandose (de 0,3 a 1,3 se le puede dar el critico), y vuelve a la guardia."""
    return _reaccion("guardia_rota", 1.7,
                     [(0.00,) + B_TORSO, (0.12, (10.0, 18.0, 22.0), (-12.0, -12.0, -16.0), 2.2, -1.8),
                      (0.5, (14.0, 16.0, 18.0), (-8.0, -8.0, -10.0), 3.0, -2.2), (1.0, (10.0, 12.0, 14.0), (2.0, 0.0, -2.0), 3.2, -1.6),
                      (1.35, (-4.0, 8.0, 8.0), (4.0, 3.0, 3.0), 2.2, -0.6), (1.7,) + G_TORSO],
                     [(0.00,) + B_ESPADA, (0.14, (-7.0, 18.2, -0.6), (-0.7, 0.3, 0.6), (0.0, -0.9, 0.42), (-1.0, -0.3, -0.2)),
                      (0.9, (-6.6, 16.0, 0.8), (-0.45, 0.0, 0.9), (0.0, -1.0, 0.0), (-0.9, -0.5, -0.2)), (1.7,) + GD],
                     [(0.00,) + B_ESCUDO, (0.14, (7.4, 19.6, -0.6), (0.6, 0.8, -0.3), (0.2, -0.3, 0.9), (1.0, -0.4, -0.4)),
                      (0.9, (6.4, 17.0, 0.8), (0.3, 0.9, -0.2), (0.1, -0.6, 0.8), (1.0, -0.5, -0.4)),
                      (1.4, (4.0, 19.2, 3.6), (0.1, 1.0, 0.0), (-0.6, -0.2, 0.75), (1.0, -0.4, -0.3)), (1.7,) + GI],
                     [(0.0, (-2.4, TOBILLO, -2.6)), (0.22, (-2.6, TOBILLO + 1.0, -4.6)), (0.36, (-2.6, TOBILLO, -6.0)),
                      (1.3, (-2.5, TOBILLO, -5.6)), (1.5, (-2.3, TOBILLO + 0.7, -3.4)), (1.7, G_PIE_D)],
                     [(0.0, (1.7, TOBILLO, 2.6)), (0.5, (1.8, TOBILLO, 1.0)), (1.2, (1.8, TOBILLO, 1.0)), (1.7, G_PIE_I)])


def desviado():
    """Su golpe desviado (1,7 s; del golpe, con el brazo delante): el brazo del arma sale despedido hacia atras y arriba, el
    cuerpo se abre y se tambalea (de 0,25 a 1,3, el critico), y vuelve."""
    return _reaccion("desviado", 1.7,
                     [(0.00, (6.0, 10.0, 14.0), (9.0, 7.0, 8.0), 2.1, 1.0), (0.1, (-22.0, -14.0, -20.0), (-10.0, -10.0, -14.0), 2.0, -1.2),
                      (0.55, (-24.0, -16.0, -22.0), (-6.0, -6.0, -8.0), 2.8, -1.8), (1.05, (-16.0, -8.0, -10.0), (2.0, 0.0, -2.0), 3.0, -1.4),
                      (1.4, (-14.0, 2.0, 2.0), (4.0, 3.0, 3.0), 2.0, -0.6), (1.7,) + G_TORSO],
                     [(0.00, (-2.2, 23.6, 8.6), "tajo", 8.0, TAJO_ARRIBA, (-0.8, -0.7, -0.1)),
                      (0.12, (-6.6, 26.4, -1.4), (-0.4, 0.8, -0.45), (-0.5, 0.4, 0.75), (-1.0, 0.2, -0.3)),
                      (0.9, (-6.4, 23.0, -0.4), (-0.5, 0.55, 0.65), (-0.2, -0.8, 0.55), (-1.0, -0.2, -0.3)), (1.7,) + GD],
                     [(0.00,) + GI, (0.14, (6.0, 19.0, 1.0), (0.3, 1.0, -0.2), (-0.2, -0.3, 0.9), (1.0, -0.5, -0.4)),
                      (1.3, (4.0, 19.4, 3.6), (0.1, 1.0, 0.0), (-0.6, -0.2, 0.75), (1.0, -0.4, -0.3)), (1.7,) + GI],
                     [(0.0, (-2.3, TOBILLO, -5.0)), (0.25, (-2.5, TOBILLO, -5.6)), (1.3, (-2.5, TOBILLO, -5.0)),
                      (1.5, (-2.3, TOBILLO + 0.8, -3.6)), (1.7, G_PIE_D)],
                     [(0.0, (1.9, TOBILLO, 5.0)), (0.2, (1.9, TOBILLO + 1.0, 3.0)), (0.32, (1.9, TOBILLO, 1.6)), (1.3, (1.8, TOBILLO, 1.6)),
                      (1.7, G_PIE_I)])


def paso_atras():
    """El paso atras (0,6 s): un saltito hacia atras sin bajar la guardia (lo mueve el juego: 1,4 bloques)."""
    return _reaccion("paso_atras", 0.6,
                     [(0.00,) + G_TORSO, (0.05, G_GIROS, (10.0, 6.0, 6.0), 2.4, 0.2), (0.2, G_GIROS, (-2.0, 2.0, 3.0), 0.8, -0.6),
                      (0.36, G_GIROS, (8.0, 6.0, 6.0), 2.6, -0.2), (0.6,) + G_TORSO],
                     [(0.00,) + GD, (0.6,) + GD],
                     [(0.00,) + GI, (0.6,) + GI],
                     [(0.0, G_PIE_D), (0.06, (-2.3, TOBILLO, -2.2)), (0.18, (-2.3, TOBILLO + 1.4, -1.0)), (0.32, (-2.3, TOBILLO, -2.4)),
                      (0.6, G_PIE_D)],
                     [(0.0, G_PIE_I), (0.08, (1.6, TOBILLO, 2.4)), (0.2, (1.6, TOBILLO + 1.6, 3.6)), (0.34, (1.6, TOBILLO, 2.6)),
                      (0.6, G_PIE_I)])


# ------------------------------------------------------------------ andar en guardia

def andar_guardia(nombre, dx, dz, vel=0.8, T=0.75, apoyo=0.55, paso=1.2):
    """Andar en guardia hacia (dx, dz) (en los ejes del cuerpo: x a la izquierda, z delante) a `vel` bloques por segundo, para
    rodear al enemigo, acercarse o apartarse: los pies desde los de la guardia (uno delante y otro detras: al ir de lado no se
    tropiezan), pasitos cortos sin bajar la guardia; el escudo y el arma, quietos delante."""
    S = vel * T * HM.PX_BLOQUE
    A_ = S * apoyo / 2.0
    m = Mov(nombre, T, bucle=True, fase="distancia", zancada=vel * T)
    d = np.array([dx, 0.0, dz], float)
    d = d / np.linalg.norm(d)
    base = {"d": np.array(G_PIE_D, float), "i": np.array(G_PIE_I, float)}

    def pie(t, lado):
        psi = ((t / T) - (0.0 if lado == "d" else 0.5)) % 1.0
        if psi < apoyo:
            return base[lado] + d * A_ * (1.0 - 2.0 * psi / apoyo)
        u = (psi - apoyo) / (1.0 - apoyo)
        q = base[lado] + d * A_ * (-1.0 + 2.0 * A.suave(u))
        q[1] += paso * math.sin(math.pi * u) ** 1.2
        return q

    a = math.radians(14.0)
    m.ik("pierna_d", lambda t: pie(t, "d"), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: pie(t, "i"), (math.sin(a), 0.0, math.cos(a)))
    m.mover("cadera", *[(k * T / 12, (0.0, -1.6 + 0.18 * math.cos(4 * math.pi * k / 12), -0.2)) for k in range(13)])
    m.giro_f("cadera", lambda t: (6.0, -14.0, 1.6 * dx * math.sin(2 * math.pi * t / T)))
    m.giro_f("cintura", lambda t: (4.0, 6.0, 0.0))
    m.giro_f("pecho", lambda t: (5.0 + 0.6 * math.cos(4 * math.pi * t / T), 4.0, -0.8 * dx * math.sin(2 * math.pi * t / T)))
    m.giro_f("cuello", lambda t: (3.0, 0.0, 0.0))
    m.giro_f("cabeza", lambda t: (-8.0, 4.0, 0.0))
    HM._espada(m, [(k * T / 4,) + HM._fija(G_ESPADA, (0.0, 0.2 * math.cos(math.pi * k), 0.0)) for k in range(5)])
    HM._escudo(m, [(k * T / 4,) + HM._fija(G_ESCUDO, (0.0, 0.15 * math.cos(math.pi * k), 0.0)) for k in range(5)])
    return m


def andares():
    return [andar_guardia("guardia_andar", 0.0, 1.0), andar_guardia("guardia_andar_i", 1.0, 0.0),
            andar_guardia("guardia_andar_d", -1.0, 0.0), andar_guardia("guardia_andar_a", 0.0, -1.0, vel=0.7)]


def todas():
    return [tajo_clip(), reves(), estocada(), escudo(), bloquear(), bloqueo(), tambaleo(), tambaleo_fuerte(), guardia_rota(),
            desviado(), paso_atras()] + andares()


# ------------------------------------------------------------------ revisar sin el juego

def alcance(m, n=30):
    """Lo que le falta a cada mano para llegar a donde se pide (pixeles; lo peor de n momentos) y lo mas bajo que llega la
    punta del arma (y, en pixeles sobre el suelo)."""
    import hueco as H
    esq = H.esqueleto()
    rest = {l: np.array([s * H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]]) for l, s in (("d", -1), ("i", 1))}
    peor, punta = {}, (1e9, 0.0)
    for k in range(n + 1):
        t = m.largo * k / n
        pose = m.pose(t, esq)
        mundo = esq.mundo(pose)
        for lado, p in m._agarres.items():
            q = esq.punto(mundo, "mano_" + lado, rest[lado])
            dd = float(np.linalg.norm(q - p))
            if dd > peor.get(lado, (0.0, 0.0))[0]:
                peor[lado] = (dd, t)
        y = float(esq.punto(mundo, "mano_d", rest["d"] + np.array([0.0, 0.0, 17.0]))[1])
        if y < punta[0]:
            punta = (y, t)
    return peor, punta


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            HM.tira(m, carpeta, camaras=("lado", "frente"))
            pe, pu = alcance(m)
            print("vista", m.nombre, "  le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in pe.items()},
                  " la punta:", (round(pu[0], 1), round(pu[1], 2)))
