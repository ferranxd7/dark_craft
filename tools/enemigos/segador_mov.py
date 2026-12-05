"""Las animaciones del Segador (parte 13i1): el esqueleto del caballero acorazado (el del soldado con la capa: valen sus
herramientas, lo que le pasa, la muerte y los criticos que recibe; la coroza la mueve el juego con los huesos de la capa), alto,
flaco y algo encorvado, que se mueve despacio y a tirones (la cabeza ladeada que da tirones, como los aldeanos, pero sin prisa) y
la guadana (`tools/combate/armas3d.py`, "guadana"): la mano derecha en el agarre y la izquierda 7 mas abajo, junto al regaton
(`DIST`: la hoja en la otra punta).

    quieto      de pie (5,6 s): la guadana derecha a su derecha con las dos manos, la hoja por encima de la cabeza (hacia su
                izquierda: la media luna sobre el sombrero); respira despacio, la cabeza ladeada mira por aqui y por alla y da
                algun tiron
    andar       la ronda (1,1 bloques por segundo): la guadana al hombro derecho con una mano, la hoja colgando a la espalda; la
                izquierda va y viene; pasos largos y lentos, encorvado
    correr      a por alguien (4,6 bloques por segundo): echado hacia delante, la guadana en la derecha, baja y atras, con la hoja
                casi rozando el suelo a su derecha
    alerta      al ver a alguien (1,4 s): un tiron de la cabeza hacia el, levanta la guadana con las dos manos por encima de la
                cabeza, echa la cabeza atras (llama a los suyos) y la baja a la guardia
    guardia     agachado y abierto de piernas (en bucle): la guadana alzada delante con las dos manos y la hoja por encima del
                enemigo, hacia el (como el aguijon de un alacran)
    guardia_andar[_i, _d, _a]  andar en guardia (para rodear, acercarse y apartarse)
    tambaleo, tambaleo_fuerte, desviado (abierto: el critico de frente), paso_atras: con la guadana en las dos manos
y del soldado lo que el juego busca aunque no lo use (`bloquear`, `bloqueo`, `guardia_rota`), la muerte y los criticos que recibe.
Sus golpes (parte 13i2), en `segador_pelea.py`.

    python3 tools/enemigos/segador_mov.py                            # assets/darkcraft/animaciones/segador.json
    python3 tools/enemigos/segador_mov.py --vistas DIR [--solo ...]   # tiras de fotogramas con la guadana de verdad
    python3 tools/enemigos/segador_mov.py --alcance [--solo ...]      # lo que le falta a cada mano y si la guadana se mete en el
                                                                      # cuerpo, el sombrero o el suelo
"""
import json
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import aldeano_mov as AM  # noqa: E402
import animar as A  # noqa: E402
import caballero as K  # noqa: E402
import hueco as H  # noqa: E402
import hueco_mov as HM  # noqa: E402
from movimientos import Mov  # noqa: E402

FPS = HM.FPS
TOBILLO = HM.TOBILLO_Y
NOMBRE = "segador"
DIST = 7.0                  # la mano izquierda, 7 mas abajo en el astil (en su puno de cuero, junto al regaton)
HOMBROS = (0.6, -0.2, 0.9)  # los hombros metidos al cogerla con las dos manos
REGATON = 9.7               # del agarre al regaton
TALON = 16.05               # del agarre al talon de la hoja (a lo largo del astil)


def nrm(v):
    v = np.asarray(v, float)
    return tuple(v / np.linalg.norm(v))


def orto(h, f):
    h = np.asarray(h, float)
    h = h / np.linalg.norm(h)
    f = np.asarray(f, float)
    f = f - h * np.dot(f, h)
    return tuple(f / np.linalg.norm(f))


def postura(G_, h, f, c):
    return (tuple(G_), nrm(h), orto(h, f), nrm(c))


def _r(T):
    return lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)


def tirones(t, lista):
    return AM.tirones(t, lista)


def _fija(p, desp=(0.0, 0.0, 0.0)):
    return HM._fija(p, desp)


# ------------------------------------------------------------------ las manos

def _mano(m, lado, claves, marco="pecho"):
    """Una mano por claves (t, agarre, hoja, filo, codo): en los ejes del pecho (`marco` "pecho") o del cuerpo (None). (Los ejes
    son los de todo el clip: los de la ultima mano que se pone; las dos manos de un clip, en los mismos.)"""
    m.arma(lado, [(t, g) for t, g, _, _, _ in claves], [(t, h) for t, _, h, _, _ in claves],
           [(t, f) for t, _, _, f, _ in claves], [(t, c) for t, _, _, _, c in claves], marco=marco)


def _dos(m, claves, dist=DIST):
    """Las dos manos en el astil (la derecha por claves; la izquierda, `dist` mas abajo: un numero o claves (t, numero)). Cada
    clave: (t, "cuerpo", agarre, hoja, filo, codo) —todo en los ejes del cuerpo: se pasa a los del pecho con la pose de cada
    momento (el cuerpo ya puesto en m)— o (t, "pecho", agarre, hoja, filo, codo) (ya en los del pecho)."""
    esq = K.esqueleto()
    out = []
    for k in claves:
        t, marco, g, h, f, c = k
        if marco == "pecho":
            out.append((t, tuple(g), nrm(h), orto(h, f), nrm(c)))
            continue
        W = esq.mundo(m.pose(t, esq))["pecho"]
        R, o = W[:3, :3], W[:3, 3]
        hh, ff = nrm(h), orto(h, f)
        out.append((t, tuple(R.T @ (np.asarray(g, float) - o)), tuple(R.T @ np.asarray(hh)), tuple(R.T @ np.asarray(ff)),
                    tuple(R.T @ np.asarray(nrm(c)))))
    _mano(m, "d", out)
    m.dos_manos(dist=dist, hombros=HOMBROS)


def cuerpo(t, p):
    """Una clave de las manos en los ejes del cuerpo (para `_dos`)."""
    return (t, "cuerpo") + tuple(p)


# ------------------------------------------------------------------ las posturas (ejes del cuerpo; los hombros en
# (+-3.05, 25, -0.3); la guadana: el astil hacia la "hoja", la hoja de la guadana hacia el "filo")

# de pie, la guadana derecha a su derecha: la hoja por encima de la cabeza, hacia su izquierda y algo delante
Q_REPOSO = postura((-2.1, 23.2, 7.3), (-0.33, 0.93, 0.15), (0.9, -0.1, 0.42), (-1.0, -0.5, -0.25))
# alzada para llamar a los suyos: por encima de la cabeza, la hoja hacia delante
Q_ALZADA = postura((-1.6, 27.2, 4.6), (-0.05, 0.99, 0.1), (0.1, -0.1, 1.0), (-1.0, 0.1, -0.2))
# la guardia: alzada delante, la hoja por encima del enemigo, hacia el (y la punta hacia abajo)
Q_GUARDIA = postura((-0.9, 22.4, 7.9), (-0.22, 0.86, 0.46), (0.05, -0.35, 1.0), (-1.0, -0.45, -0.35))
# al hombro (ejes del pecho): el astil sobre el hombro derecho hacia atras y arriba, la hoja colgando a la espalda
Q_HOMBRO = postura((-2.85, 25.35, 3.0), (-0.15, 0.2, -0.97), (0.0, -1.0, -0.15), (-0.35, -1.0, 0.05))
# corriendo, al hombro (ejes del pecho: el pecho va echado hacia delante, la guadana algo mas tumbada)
Q_HOMBRO_CORRER = postura((-2.85, 25.3, 3.0), (-0.15, 0.2, -0.97), (0.0, -1.0, -0.1), (-0.35, -1.0, 0.05))
# la izquierda suelta (al andar y corriendo; ejes del pecho: las dos manos de un clip van en los mismos ejes)
IZQ_ANDAR = postura((4.45, 15.6, 0.9), (0.05, -0.2, 0.98), (0.0, -0.98, -0.2), (0.3, -0.6, -0.7))
IZQ_CORRER = postura((4.2, 17.4, 1.6), (0.1, -0.1, 0.99), (0.0, -0.99, -0.1), (0.4, -0.5, -0.75))

# la guardia: agachado, el pie izquierdo delante, algo vuelto a la derecha
GG_GIROS = (-14.0, -6.0, -4.0)
GG_INC = (7.0, 5.0, 8.0)
GG_CADERA = (0.0, -1.7, 0.0)
GG_PIE_D, GG_PIE_I = (-2.45, TOBILLO, -2.5), (2.35, TOBILLO, 2.7)
GG_CUELLO = (4.0, 4.0, 0.0)
GG_CABEZA = (-22.0, 12.0, 8.0)          # (la cabeza levantada: mira al enemigo y se le ven los ojos bajo el ala)


# ------------------------------------------------------------------ las suyas

def quieto():
    """De pie (5,6 s), algo encorvado, con la guadana derecha a su derecha y las dos manos en el astil; respira despacio, se mece,
    la cabeza ladeada mira por aqui y por alla y da algun tiron."""
    T = 5.6
    m = Mov("quieto", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 24, (0.24 * r(k * T / 24), -0.55 - 0.08 * r(k * T / 24, 2, 0.6), 0.0)) for k in range(25)])
    m.giro_f("cadera", lambda t: (2.0, 2.0 * r(t), 1.0 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (2.0, -1.0 * r(t), -0.6 * r(t, 1, 0.5)))
    m.giro_f("pecho", lambda t: (5.0 + 1.2 * r(t, 2) + 0.3 * r(t, 5, 1.1), -0.8 * r(t), -0.5 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (6.0 + 0.5 * r(t, 2, 0.8), 0.0, 0.0))
    tir = [(1.6, (0.0, 0.0, -16.0), 0.07), (1.75, (0.0, 0.0, 6.0), 0.09), (3.9, (0.0, 18.0, 0.0), 0.08),
           (4.1, (0.0, -6.0, 0.0), 0.1)]
    m.giro_f("cabeza", lambda t: tuple(np.array((-9.0 + 1.0 * r(t, 2, 1.4), 16.0 * r(t, 1, 1.8) + 3.0 * r(t, 3, 0.3),
                                                 13.0 + 2.0 * r(t, 1, 0.2))) + tirones(t, tir)))
    _dos(m, [cuerpo(k * T / 8, _fija(Q_REPOSO, (0.06 * r(k * T / 8, 1), 0.12 * r(k * T / 8, 2), 0.08 * r(k * T / 8, 1, 0.5))))
             for k in range(9)])
    return HM.pies_quietos(m, d=(-2.2, -0.35), i=(2.1, 0.45), polo_abre=12.0)


def andar():
    """La ronda (1,1 bloques por segundo, una vuelta en 1,15 s): pasos largos y lentos, encorvado; la guadana al hombro derecho
    con una mano (la hoja colgando a la espalda) y la izquierda que va y viene."""
    m = HM.marcha("andar", 1.1, 1.15, apoyo=0.64, paso=1.6, baja=1.1, bote=0.32, giro_cadera=8.0, inclina=11.0, cabeza=5.0)
    T = m.largo
    tir = [(0.38 * T, (0.0, 0.0, 9.0), 0.05 * T)]
    m.giro_f("cabeza", lambda t: tuple(np.array((-9.0 - 1.0 * math.cos(4 * math.pi * t / T), 0.0, 11.0)) + tirones(t, tir)))
    _mano(m, "d", [(k * T / 4,) + _fija(Q_HOMBRO, (0.0, 0.12 * abs(math.sin(math.pi * k / 2)), 0.2 * math.cos(math.pi * k / 2)))
                   for k in range(5)])
    _mano(m, "i", [(k * T / 4,) + _fija(IZQ_ANDAR, (0.0, 0.2 * abs(math.sin(math.pi * k / 2)), -1.3 * math.cos(math.pi * k / 2)))
                   for k in range(5)])
    return m


def correr():
    """A por alguien (4,6 bloques por segundo): echado hacia delante, la guadana al hombro (algo mas tumbada que al andar: la hoja
    colgando detras) y la izquierda que va y viene."""
    m = HM.marcha("correr", 4.6, 0.6, apoyo=0.36, paso=3.6, baja=1.8, bote=0.62, giro_cadera=9.0, inclina=20.0)
    T = m.largo
    # (la cabeza, sin ladear: con el sombrero tan ancho, el ala bajaba hasta la guadana del hombro)
    m.giro_f("cabeza", lambda t: (-10.0 - 1.0 * math.cos(4 * math.pi * t / T), 0.0, -3.0))
    _mano(m, "d", [(k * T / 4,) + _fija(Q_HOMBRO_CORRER, (0.0, 0.25 * math.sin(math.pi * k / 2), 0.3 * math.cos(math.pi * k / 2)))
                   for k in range(5)])
    _mano(m, "i", [(k * T / 4,) + _fija(IZQ_CORRER, (0.0, 0.5 * abs(math.sin(math.pi * k / 2)), -2.4 * math.cos(math.pi * k / 2)))
                   for k in range(5)])
    return m


def guardia():
    """La guardia (en bucle, 2,4 s): agachado y abierto de piernas, la guadana alzada delante con la hoja por encima del enemigo;
    la hoja se mece despacio (como el aguijon de un alacran) y la cabeza da algun tiron."""
    T = 2.4
    m = Mov("guardia", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 12, (0.0, GG_CADERA[1] - 0.15 * r(k * T / 12, 2), GG_CADERA[2])) for k in range(13)])
    m.giro_f("cadera", lambda t: (GG_INC[0], GG_GIROS[0], 0.0))
    m.giro_f("cintura", lambda t: (GG_INC[1], GG_GIROS[1], 0.0))
    m.giro_f("pecho", lambda t: (GG_INC[2] + 1.2 * r(t, 2), GG_GIROS[2], 0.0))
    m.giro_f("cuello", lambda t: GG_CUELLO)
    tir = [(0.9, (0.0, 0.0, -12.0), 0.05)]
    m.giro_f("cabeza", lambda t: tuple(np.array(GG_CABEZA) + np.array((0.8 * r(t, 2), 2.0 * r(t), 0.0)) + tirones(t, tir)))
    g, h, f, c = Q_GUARDIA
    claves = []
    for k in range(9):
        t = k * T / 8
        a = math.radians(5.0 * r(t, 1))
        hh = (h[0] * math.cos(a) + h[2] * math.sin(a), h[1], -h[0] * math.sin(a) + h[2] * math.cos(a))
        claves.append(cuerpo(t, (tuple(np.asarray(g) + np.array([0.15 * r(t, 1), 0.18 * r(t, 2), 0.0])), hh, f, c)))
    _dos(m, claves)
    a = math.radians(14.0)
    m.ik("pierna_d", GG_PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", GG_PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


def alerta():
    """Al ver a alguien (1,4 s): un tiron de la cabeza hacia el, levanta la guadana con las dos manos por encima de la cabeza y echa
    la cabeza atras (llama a los suyos: los avisa), y la baja hacia el en la guardia, abriendo las piernas."""
    L = 1.4
    m = Mov("alerta", L, bucle=False)
    m.mover("cadera", (0.0, (0.0, -0.55, 0.0)), (0.2, (0.0, -0.45, 0.0)), (0.5, (0.0, -0.15, -0.3)), (0.85, (0.0, -0.25, -0.3)),
            (1.12, GG_CADERA), (L, GG_CADERA))
    m.giro("cadera", (0.0, (3.0, 0.0, 0.0)), (0.2, (3.0, 4.0, 0.0)), (0.5, (-4.0, 2.0, 0.0)), (0.85, (-3.0, 0.0, 0.0)),
           (1.12, (GG_INC[0], GG_GIROS[0], 0.0)), (L, (GG_INC[0], GG_GIROS[0], 0.0)))
    m.giro("cintura", (0.0, (3.0, 0.0, 0.0)), (0.2, (3.0, 2.0, 0.0)), (0.5, (-6.0, 0.0, 0.0)), (0.85, (-5.0, 0.0, 0.0)),
           (1.12, (GG_INC[1], GG_GIROS[1], 0.0)), (L, (GG_INC[1], GG_GIROS[1], 0.0)))
    m.giro("pecho", (0.0, (8.0, 0.0, 0.0)), (0.2, (8.0, 2.0, 0.0)), (0.5, (-10.0, 0.0, 0.0)), (0.85, (-9.0, 0.0, 0.0)),
           (1.12, (GG_INC[2], GG_GIROS[2], 0.0)), (L, (GG_INC[2], GG_GIROS[2], 0.0)))
    m.giro("cuello", (0.0, (9.0, 0.0, 0.0)), (0.2, (6.0, 0.0, 0.0)), (0.5, (-8.0, 0.0, 0.0)), (0.85, (-10.0, 0.0, 0.0)),
           (1.12, GG_CUELLO), (L, GG_CUELLO))
    # (la cabeza: el tiron hacia el, atras gritando —tiembla— y a la guardia)
    m.giro_f("cabeza", lambda t: tuple(np.array(A.Curva([(0.0, (-12.0, 0.0, 13.0)), (0.12, (-14.0, 26.0, 4.0)), (0.22, (-12.0, 18.0, -6.0)),
                                                         (0.5, (-30.0, 2.0, 0.0)), (0.85, (-34.0, 0.0, 0.0)), (1.12, GG_CABEZA),
                                                         (L, GG_CABEZA)])(t))
                                       + np.array((0.0, 0.0, 2.2 * math.sin(2 * math.pi * 11 * t))) * (1.0 if 0.5 < t < 0.9 else 0.0)))
    _dos(m, [cuerpo(0.0, Q_REPOSO), cuerpo(0.22, _fija(Q_REPOSO, (0.2, 0.4, 0.2))), cuerpo(0.5, Q_ALZADA),
             cuerpo(0.85, _fija(Q_ALZADA, (0.0, 0.3, 0.0))), cuerpo(1.12, Q_GUARDIA), cuerpo(L, Q_GUARDIA)])
    a = math.radians(14.0)
    s1 = lambda t: A.suave((t - 0.9) / 0.24)  # noqa: E731
    s2 = lambda t: A.suave((t - 0.96) / 0.24)  # noqa: E731
    m.ik("pierna_d", lambda t: np.array([-2.2 + (GG_PIE_D[0] + 2.2) * s1(t), TOBILLO + 0.8 * math.sin(math.pi * s1(t)),
                                         -0.35 + (GG_PIE_D[2] + 0.35) * s1(t)]), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([2.1 + (GG_PIE_I[0] - 2.1) * s2(t), TOBILLO + 1.0 * math.sin(math.pi * s2(t)),
                                        0.45 + (GG_PIE_I[2] - 0.45) * s2(t)]), (math.sin(a), 0.0, math.cos(a)))
    return m


def _andar_guardia(nombre, dx, dz, vel):
    G = dict(pies=(GG_PIE_D, GG_PIE_I), cadera=GG_CADERA,
             giros={"cadera": (GG_INC[0], GG_GIROS[0], 0.0), "cintura": (GG_INC[1], GG_GIROS[1], 0.0),
                    "pecho": (GG_INC[2], GG_GIROS[2], 0.0), "cuello": GG_CUELLO},
             cabeza=GG_CABEZA, manos=_manos_guardia, T=0.86, apoyo=0.56, paso=1.4)
    return AM._andar_guardia(nombre, dx, dz, vel=vel, **G)


def _manos_guardia(m, T):
    _dos(m, [cuerpo(k * T / 4, _fija(Q_GUARDIA, (0.0, 0.18 * math.cos(math.pi * k), 0.0))) for k in range(5)])


def andares():
    return [_andar_guardia("guardia_andar", 0.0, 1.0, 1.0), _andar_guardia("guardia_andar_i", 1.0, 0.0, 1.0),
            _andar_guardia("guardia_andar_d", -1.0, 0.0, 1.0), _andar_guardia("guardia_andar_a", 0.0, -1.0, 0.85)]


# ------------------------------------------------------------------ lo que le pasa (con la guadana en las dos manos)

def _torso(m, claves):
    """El cuerpo por claves (t, (giros de la cadera, la cintura y el pecho), (inclinaciones), lo que baja la cadera, lo que va
    adelante); el cuello y la cabeza deshacen lo que se tuerce y se inclina desde la guardia (miran al enemigo)."""
    s0, i0 = sum(GG_GIROS), sum(GG_INC)
    m.giro("cadera", *[(t, (inc[0], g[0], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("cintura", *[(t, (inc[1], g[1], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("pecho", *[(t, (inc[2], g[2], 0.0)) for t, g, inc, _, _ in claves])
    m.mover("cadera", *[(t, (0.0, -baja, adelante)) for t, _, _, baja, adelante in claves])
    m.giro("cuello", *[(t, (GG_CUELLO[0] - (sum(inc) - i0) * 0.35, GG_CUELLO[1] - (sum(g) - s0) * 0.4, 0.0))
                       for t, g, inc, _, _ in claves])
    m.giro("cabeza", *[(t, (GG_CABEZA[0] - (sum(inc) - i0) * 0.65, GG_CABEZA[1] - (sum(g) - s0) * 0.6, GG_CABEZA[2]))
                       for t, g, inc, _, _ in claves])
    return claves


G_TORSO = (GG_GIROS, GG_INC, -GG_CADERA[1], GG_CADERA[2])
PX = HM.PX_BLOQUE           # pixeles por bloque (16)


def _pies(m, d, i, avance=None, abre=14.0):
    """Los pies por claves (t, (x, y, z)) en el mundo (z desde donde estaba el cuerpo al empezar; se les resta lo que se ha
    echado adelante el cuerpo: `avance(t)`, pixeles)."""
    cd, ci = A.Curva(d), A.Curva(i)
    av = avance or (lambda t: 0.0)
    a = math.radians(abre)
    m.ik("pierna_d", lambda t: np.asarray(cd(t), float) - np.array([0.0, 0.0, av(t)]), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.asarray(ci(t), float) - np.array([0.0, 0.0, av(t)]), (math.sin(a), 0.0, math.cos(a)))


def tambaleo(fuerte=False):
    """Un golpe (0,7 s; el fuerte, 1,1 s): la cabeza y el pecho atras, la guadana se le va arriba y atras, uno o dos pasos atras,
    y vuelve a la guardia."""
    L = 1.1 if fuerte else 0.7
    k = 1.7 if fuerte else 1.0
    m = Mov("tambaleo_fuerte" if fuerte else "tambaleo", L, bucle=False)
    _torso(m, [(0.00,) + G_TORSO,
               (0.10 * k, (-6.0, 6.0 * k, 8.0 * k), (-6.0 * k, -5.0 * k, -9.0 * k), 1.0, -1.0 * k),
               (0.30 * k, (-8.0, 5.0 * k, 6.0 * k), (-3.0 * k, -2.0 * k, -4.0 * k), 1.3, -1.4 * k),
               (L,) + G_TORSO])
    _dos(m, [cuerpo(0.0, Q_GUARDIA),
             cuerpo(0.10 * k, postura((-0.8, 23.7, 5.4), (-0.15, 0.95, 0.15), (0.2, -0.2, 1.0), (-1.0, -0.3, -0.3))),
             cuerpo(0.30 * k, postura((-1.0, 24.0, 6.8), (-0.18, 0.93, 0.3), (0.15, -0.3, 1.0), (-1.0, -0.35, -0.3))),
             cuerpo(L, Q_GUARDIA)],
         dist=[(0.0, DIST), (0.10 * k, DIST - 2.0 * (k - 1.0)), (0.30 * k, DIST - 0.9 * (k - 1.0)), (L, DIST)] if fuerte else DIST)
    p = 2.2 * k
    _pies(m, [(0.0, GG_PIE_D), (0.18 * k, (-2.5, TOBILLO + 0.8, -2.5 - p * 0.6)), (0.32 * k, (-2.5, TOBILLO, -2.5 - p)),
              (L, GG_PIE_D)],
          [(0.0, GG_PIE_I), (0.3 * k, (2.2, TOBILLO, 2.7)), (0.45 * k, (2.2, TOBILLO + 0.8, 2.7 - p * 0.7)),
           (min(L, 0.6 * k), (2.2, TOBILLO, 2.7 - p * 0.4)), (L, GG_PIE_I)])
    return m


def desviado():
    """Su golpe desviado (1,4 s): la guadana despedida hacia arriba y atras por encima del hombro derecho, los brazos abiertos, el
    cuerpo girado y dos pasos atras tambaleandose: abierto (el critico, de 0,25 a 1,3) y vuelve a la guardia."""
    L = 1.4
    m = Mov("desviado", L, bucle=False)
    _torso(m, [(0.00,) + G_TORSO,
               (0.14, (-26.0, -10.0, -12.0), (-8.0, -6.0, -10.0), 1.0, -1.2),
               (0.50, (-30.0, -12.0, -14.0), (-4.0, -3.0, -6.0), 1.3, -1.8),
               (1.10, (-22.0, -6.0, -8.0), (2.0, 1.0, -1.0), 1.4, -0.8),
               (L,) + G_TORSO])
    _dos(m, [cuerpo(0.0, Q_GUARDIA),
             cuerpo(0.14, postura((-4.4, 25.0, 1.6), (-0.3, 0.75, -0.6), (0.2, 0.6, 0.4), (-1.0, 0.2, -0.2))),
             cuerpo(0.50, postura((-4.8, 25.6, 0.6), (-0.3, 0.6, -0.75), (0.15, 0.75, 0.3), (-1.0, 0.3, -0.3))),
             cuerpo(1.10, postura((-3.2, 23.4, 5.4), (-0.3, 0.9, 0.3), (0.1, -0.2, 1.0), (-1.0, -0.2, -0.3))),
             cuerpo(L, Q_GUARDIA)], dist=[(0.0, DIST), (0.14, DIST - 1.5), (1.1, DIST - 1.0), (L, DIST)])
    _pies(m, [(0.0, GG_PIE_D), (0.2, (-2.6, TOBILLO + 0.9, -4.0)), (0.34, (-2.7, TOBILLO, -5.0)), (1.1, (-2.7, TOBILLO, -5.0)),
              (L, GG_PIE_D)],
          [(0.0, GG_PIE_I), (0.38, (2.2, TOBILLO, 2.7)), (0.55, (2.2, TOBILLO + 0.9, 0.8)), (0.7, (2.2, TOBILLO, -0.2)),
           (1.15, (2.2, TOBILLO + 0.6, 1.4)), (L, GG_PIE_I)])
    return m


def paso_atras():
    """Un saltito atras sin bajar la guardia (0,6 s; se echa atras 1,4 bloques)."""
    L = 0.6
    m = Mov("paso_atras", L, bucle=False)
    _torso(m, [(0.00,) + G_TORSO, (0.12, (-16.0, -4.0, -2.0), (4.0, 3.0, 3.0), 2.2, -0.8),
               (0.34, (-16.0, -4.0, -2.0), (6.0, 4.0, 6.0), 2.0, -0.4), (L,) + G_TORSO])
    _dos(m, [cuerpo(0.0, Q_GUARDIA), cuerpo(0.2, _fija(Q_GUARDIA, (0.0, 0.6, -0.6))), cuerpo(L, Q_GUARDIA)])
    _pies(m, [(0.0, GG_PIE_D), (0.1, (-2.5, TOBILLO + 1.2, -3.4)), (0.3, (-2.5, TOBILLO, -3.0)), (L, GG_PIE_D)],
          [(0.0, GG_PIE_I), (0.14, (2.2, TOBILLO + 1.4, 1.2)), (0.34, (2.2, TOBILLO, 1.6)), (L, GG_PIE_I)])
    return m


# lo que usa el juego de cada clip (segundos; `avance` en bloques del mundo)
COMBATE_REACCIONES = {
    "paso_atras": {"avance": (0.04, 0.3, -1.4)},
    "desviado": {"abierto": (0.25, 1.3)},
}


# ------------------------------------------------------------------ todas

def propias():
    return [quieto(), andar(), correr(), alerta(), guardia()] + andares() \
        + [tambaleo(), tambaleo(True), desviado(), paso_atras()]


DEL_SOLDADO = ("bloquear", "bloqueo", "guardia_rota")


def prestadas():
    import hueco_critico as HC
    import hueco_pelea as P
    return [m for m in P.todas() if m.nombre in DEL_SOLDADO] + [HM.muerte()] + HC.todas()


def pelea():
    """Sus golpes (parte 13i2: `segador_pelea.py`), si ya estan."""
    try:
        import segador_pelea as SP
    except ImportError:
        return []
    return SP.todas()


def todas():
    return propias() + pelea() + prestadas()


def combate():
    import hueco_critico as HC
    import hueco_pelea as P
    out = {k: v for k, v in {**P.COMBATE, **HC.COMBATE}.items() if k in DEL_SOLDADO or k in HC.COMBATE}
    out.update(COMBATE_REACCIONES)
    try:
        import segador_pelea as SP
        out.update(SP.COMBATE)
    except ImportError:
        pass
    return out


def guardar():
    esq = K.esqueleto()
    nombres = [h.nombre for h in esq.huesos]
    clips = {}
    comb = combate()
    for m in todas():
        q, p = [], []
        usados = set()
        for pose in HM.muestras(m, esq):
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
        if m.nombre in comb:
            c["combate"] = {k: [round(x, 3) for x in v] for k, v in comb[m.nombre].items()}
        clips[m.nombre] = c
    d = {"formato": 1, "fps": FPS, "huesos": nombres, "clips": clips}
    ruta = os.path.join(H.ASSETS, "animaciones", NOMBRE + ".json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    print("animaciones del segador: %d (%d KB) -> %s" % (len(clips), os.path.getsize(ruta) // 1024, os.path.relpath(ruta, H.RAIZ)))


# ------------------------------------------------------------------ ver sin el juego

def _rest(lado):
    s = -1 if lado == "d" else 1
    return np.array([s * H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])


def alcance(m, n=30):
    """Lo que le falta a cada mano para llegar a donde se pide (pixeles; lo peor de n momentos y cuando)."""
    esq = K.esqueleto()
    peor = {}
    for k in range(n + 1):
        t = m.largo * k / n
        mundo = esq.mundo(m.pose(t, esq))
        for lado, p in m._agarres.items():
            q = esq.punto(mundo, "mano_" + lado, _rest(lado))
            dd = float(np.linalg.norm(q - p))
            if dd > peor.get(lado, (0.0, 0.0))[0]:
                peor[lado] = (dd, t)
    return peor


# las cajas del cuerpo (en los ejes de cada hueso en reposo, pixeles: lo que la guadana no puede atravesar)
CAJAS = {"cadera": ((-2.9, 13.6, -2.3), (2.9, 17.6, 2.3)), "cintura": ((-2.9, 17.4, -2.1), (2.9, 21.0, 2.2)),
         "pecho": ((-3.4, 20.8, -2.3), (3.4, 25.5, 2.3)), "cabeza": ((-2.1, 26.8, -2.2), (2.1, 31.2, 2.4)),
         "muslo_d": ((-3.2, 9.0, -1.4), (-0.4, 15.4, 1.6)), "muslo_i": ((0.4, 9.0, -1.4), (3.2, 15.4, 1.6)),
         "pierna_d": ((-2.7, 2.0, -1.1), (-0.9, 8.6, 1.2)), "pierna_i": ((0.9, 2.0, -1.1), (2.7, 8.6, 1.2))}


def _puntos_guadana():
    """Los puntos del modelo de la guadana (pixeles desde el agarre; z a lo largo del astil) y el eje del astil cada medio pixel."""
    import tirador_mov as TM
    caras, _ = TM._modelo("guadana")
    vert = np.array([p for c in caras for p in c["p"]], float) - 8.0
    eje = np.array([(0.0, 0.0, z) for z in np.arange(-9.7, 16.5, 0.5)])
    return np.vstack([vert, eje])


def _en_sombrero(L):
    """Si los puntos (en los ejes de la cabeza) estan dentro del sombrero (el ala, un disco; la copa)."""
    import segador as S
    zc = S.SOMBRERO_ZC
    r = np.hypot(L[:, 0], (L[:, 2] - zc) / 1.08)
    ala = (r < 5.3) & (L[:, 1] > 28.9) & (L[:, 1] < 30.3)
    copa = (r < 2.3) & (L[:, 1] > 30.0) & (L[:, 1] < 33.4)
    return ala | copa


def choques(m, n=60):
    """Lo mas bajo de la guadana (y, pixeles; y cuando) y lo que se mete en el cuerpo (el punto mas metido en una caja: pixeles,
    la caja y cuando) y en el sombrero (cuantos puntos y cuando). Lo de alrededor de las manos no cuenta."""
    esq = K.esqueleto()
    Q0 = _puntos_guadana()
    rest = _rest("d")
    bajo = (1e9, 0.0)
    peor = (0.0, "", 0.0)
    sombrero = (0, 0.0)
    for k in range(n + 1):
        t = m.largo * k / n
        mundo = esq.mundo(m.pose(t, esq))
        mm = mundo["mano_d"]
        o = (mm @ np.array([*rest, 1.0]))[:3]
        R = mm[:3, :3]
        dist = float(m.dos[0](t)) if m.dos else 1e9
        lejos = (np.abs(Q0[:, 2]) > 2.6) & (np.abs(Q0[:, 2] + dist) > 2.6)
        Q = (R @ Q0.T).T + o
        if Q[:, 1].min() < bajo[0]:
            bajo = (float(Q[:, 1].min()), t)
        for hueso, (a, b) in CAJAS.items():
            Mi = np.linalg.inv(mundo[hueso])
            L = (Mi[:3, :3] @ Q[lejos].T).T + Mi[:3, 3]
            dentro = np.all((L > np.array(a)) & (L < np.array(b)), axis=1)
            if dentro.any():
                prof = np.minimum(L[dentro] - np.array(a), np.array(b) - L[dentro]).min(axis=1).max()
                if prof > peor[0]:
                    peor = (float(prof), hueso, t)
        Mi = np.linalg.inv(mundo["cabeza"])
        L = (Mi[:3, :3] @ Q.T).T + Mi[:3, 3]
        c = int(_en_sombrero(L).sum())
        if c > sombrero[0]:
            sombrero = (c, t)
    return (round(bajo[0], 2), round(bajo[1], 2)), (round(peor[0], 2), peor[1], round(peor[2], 2)), \
        (sombrero[0], round(sombrero[1], 2))


_CACHE = {}
CAMS = {"lado": ((-4.6, 1.55, 0.5), (0, 1.3, 0.5)), "tres_cuartos": ((-3.3, 1.9, 3.6), (0, 1.3, 0.4)),
        "frente": ((0.3, 1.6, 4.6), (0, 1.3, 0.3)), "detras": ((1.2, 1.8, -4.4), (0, 1.3, 0)),
        "arriba": ((-0.8, 3.8, 1.8), (-0.1, 1.6, 0.0)), "izquierda": ((4.6, 1.55, 0.7), (0, 1.3, 0.4))}


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), nombre=None):
    import segador as S
    import tirador_mov as TM
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = K.esqueleto()
    if "cuerpo" not in _CACHE:
        _CACHE["cuerpo"] = S.hacer()
    ps, tex = _CACHE["cuerpo"]
    filas = []
    for k in camaras:
        cam, mira = CAMS[k]
        cuadros = []
        for j in range(n):
            t = m.largo * j / (n if m.bucle else max(1, n - 1))
            pose = m.pose(t, esq)
            tris, atlas = TM.escena(esq, pose, ps, tex, {"d": "guadana"})
            cuadros.append(V.dibujar(tris, atlas, cam, mira, ancho=220, alto=300, fov=40, ss=1))
        fila = Image.new("RGB", (220 * n, 300))
        for j, c in enumerate(cuadros):
            fila.paste(c, (220 * j, 0))
        filas.append(fila)
    out = Image.new("RGB", (220 * n, 300 * len(filas) + 16), (30, 30, 36))
    for j, f in enumerate(filas):
        out.paste(f, (0, 16 + 300 * j))
    ImageDraw.Draw(out).text((4, 2), "%s (%.2f s%s)" % (m.nombre, m.largo, ", bucle" if m.bucle else ""), fill=(255, 255, 255))
    out.save(os.path.join(carpeta, (nombre or m.nombre) + ".png"))


if __name__ == "__main__":
    solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
    if "--alcance" in sys.argv:
        for m in propias() + pelea():
            if solo and m.nombre not in solo:
                continue
            manos = {k: (round(v[0], 2), round(v[1], 2)) for k, v in alcance(m).items()}
            bajo, metido, somb = choques(m)
            print("%-20s manos %s  lo mas bajo %s  metido %s  sombrero %s" % (m.nombre, manos, bajo, metido, somb))
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 8
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            tira(m, carpeta, n=n, camaras=cams)
            print("vista", m.nombre)
    if "--alcance" not in sys.argv and "--vistas" not in sys.argv:
        guardar()
