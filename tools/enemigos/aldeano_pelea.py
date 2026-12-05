"""La pelea del aldeano enloquecido (parte 13d2): sus golpes, como los de la gente del pueblo que ha perdido la cabeza (los
cazadores de Yharnam, los aldeanos de Elden Ring): a lo loco, deprisa y sin guardia, echandose encima; la antorcha que quema ("los
del pueblo queman"); y, con la horca, los pinchazos y el barrido de quien la ha usado toda la vida para echar paja.

  con una mano (la cuchilla, la hoz o el garrote) y la antorcha:
    tajo        el hachazo: el arma por detras de la cabeza gritando y abajo en diagonal con un paso (el primero de la tanda)
    reves       el segundo: de abajo a la izquierda sube cruzando hasta la derecha
    frenesi     tres hachazos seguidos, a lo loco, un paso con cada uno (el tercero, el mas fuerte, echandose encima)
    antorcha    el antorchazo: la antorcha atras a la izquierda y de lado a lado por delante, a la altura de la cara (quema)
    abalanza    se agacha, salta hacia delante gritando con el arma en alto y cae con el hachazo (desde lejos)
  con la horca, a dos manos (prefijo "dos_"):
    dos_estocada    el pinchazo: la recoge y la mete de frente con un paso (a veces dos seguidos)
    dos_clavar      la sube por encima del hombro y la clava de arriba abajo (como en la paja)
    dos_barrido     la lleva atras a la derecha y barre de lado a lado (empuja)
    dos_embestida   corre tres pasos con la horca por delante y la mete (desde lejos)

Como en `hueco_pelea.py`: el cuerpo por claves desde su guardia (`_torso`: la cadera, la cintura y el pecho; el cuello y la
cabeza deshacen lo torcido y miran al enemigo, con tirones y el grito) y las manos por claves (t, agarre, hoja, filo, codo): el
agarre y el codo en los ejes del pecho; la hoja y el filo en los del cuerpo (o ("tajo", fi, arriba, codo): un golpe en su plano;
o ("pecho", hoja, filo, codo): ya en los del pecho). Los pies van por claves en el mundo (`_pies`): con lo que se echa adelante el
golpe (su `avance`) restado, asi el pie apoyado no resbala. Lo que usa el juego de cada clip, en `COMBATE` (`corta` puede tener
varios tramos: los tres hachazos del frenesi).

    python3 tools/enemigos/aldeano_pelea.py --vistas DIR [--solo tajo,...] [--camaras lado,tres_cuartos,frente,arriba]
    python3 tools/enemigos/aldeano_pelea.py --alcance     (hasta donde llega cada golpe, y lo que le falta a cada mano y pie)
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import aldeano_mov as AM  # noqa: E402
import animar as A  # noqa: E402
import hueco_mov as HM  # noqa: E402
import hueco_pelea as P  # noqa: E402
from movimientos import Mov  # noqa: E402

TOBILLO = HM.TOBILLO_Y
PX = HM.PX_BLOQUE
nrm, orto = AM.nrm, AM.orto

# lo que usa el juego de cada clip (segundos; como los del soldado): `corta` (cuando da el arma; varios tramos: t0, t1, t2, t3...;
# en el antorchazo, la antorcha), `avance` (desde, hasta, bloques; varios tramos seguidos), `combo` (desde cuando se puede pedir el
# siguiente y desde cuando empieza) y `suelo` (cuando el arma da contra el suelo)
COMBATE = {
    "tajo": {"corta": (0.44, 0.57), "avance": (0.38, 0.56, 0.6), "combo": (0.62, 0.68)},
    "reves": {"corta": (0.24, 0.37), "avance": (0.14, 0.36, 0.4)},
    "frenesi": {"corta": (0.33, 0.44, 0.63, 0.74, 0.93, 1.06),
                "avance": (0.28, 0.42, 0.45, 0.58, 0.72, 0.45, 0.86, 1.04, 0.55)},
    "antorcha": {"corta": (0.41, 0.57), "avance": (0.36, 0.56, 0.5)},
    "abalanza": {"corta": (0.80, 0.96), "avance": (0.40, 0.86, 2.6), "suelo": (0.95,)},
    "dos_estocada": {"corta": (0.38, 0.51), "avance": (0.32, 0.5, 0.55), "combo": (0.78, 0.82)},
    "dos_clavar": {"corta": (0.56, 0.69), "avance": (0.5, 0.68, 0.6)},
    "dos_barrido": {"corta": (0.42, 0.59), "avance": (0.36, 0.58, 0.45)},
    "dos_embestida": {"corta": (0.60, 0.75), "avance": (0.12, 0.7, 2.6)},
}

# ------------------------------------------------------------------ las guardias (las de aldeano_mov) en estas claves

# con una mano: (giros de la cadera, la cintura y el pecho), (inclinaciones), lo que baja la cadera, lo que va adelante
G_TORSO = ((AM.G_GIROS["cadera"][1], AM.G_GIROS["cintura"][1], AM.G_GIROS["pecho"][1]),
           (AM.G_GIROS["cadera"][0], AM.G_GIROS["cintura"][0], AM.G_GIROS["pecho"][0]), -AM.G_CADERA[1], AM.G_CADERA[2])
G_BASE = (AM.G_GIROS["cuello"], AM.G_CABEZA, sum(G_TORSO[0]), sum(G_TORSO[1]))
G_PIE_D, G_PIE_I = AM.G_PIE_D, AM.G_PIE_I
# con la horca
D_TORSO = (AM.DG_GIROS, AM.DG_INC, -AM.DG_CADERA[1], AM.DG_CADERA[2])
D_BASE = ((8.0, 6.0, 0.0), AM.DG_CABEZA, sum(AM.DG_GIROS), sum(AM.DG_INC))
D_PIE_D, D_PIE_I = AM.DG_PIE_D, AM.DG_PIE_I


def _al_cuerpo(postura, torso):
    """Una postura de aldeano_mov (en los ejes del pecho) como clave de `_mano` (la hoja y el filo en los del cuerpo)."""
    g, h, f, c = postura
    R = P._giro_pecho(torso[0], torso[1])
    return (g, tuple(R @ np.asarray(h, float)), tuple(R @ np.asarray(f, float)), c)


GD = _al_cuerpo(AM.ARMA_ALTA, G_TORSO)          # el arma en alto junto al hombro
GI = _al_cuerpo(AM.ANT_GUARDIA, G_TORSO)        # la antorcha echada hacia el enemigo
GH = _al_cuerpo(AM.H_GUARDIA, D_TORSO)          # la horca al frente


# ------------------------------------------------------------------ ayudas

def _torso(m, claves, base=G_BASE, tir=(), grito=()):
    """El cuerpo por claves (t, (giros), (inclinaciones), baja, adelante); el cuello y la cabeza deshacen lo torcido y lo
    inclinado desde la guardia (`base`: el cuello, la cabeza y lo torcido y lo inclinado de la guardia), con tirones (`tir`: los
    de `aldeano_mov.tirones`) y el grito (`grito`: (desde, hasta): la cabeza tiembla). Devuelve las claves (para `_mano`)."""
    cu0, ca0, sg0, si0 = base
    m.giro("cadera", *[(t, (inc[0], g[0], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("cintura", *[(t, (inc[1], g[1], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("pecho", *[(t, (inc[2], g[2], 0.0)) for t, g, inc, _, _ in claves])
    m.mover("cadera", *[(t, (0.0, -baja, adelante)) for t, _, _, baja, adelante in claves])
    m.giro("cuello", *[(t, (cu0[0] - (sum(inc) - si0) * 0.35, cu0[1] - (sum(g) - sg0) * 0.4, cu0[2])) for t, g, inc, _, _ in claves])
    cab = A.Curva([(t, (ca0[0] - (sum(inc) - si0) * 0.65, ca0[1] - (sum(g) - sg0) * 0.6, ca0[2])) for t, g, inc, _, _ in claves])

    def cabeza(t):
        v = np.asarray(cab(t), float) + AM.tirones(t, tir)
        for a, b in grito:
            if a < t < b:
                s = math.sin(math.pi * (t - a) / (b - a))
                v = v + np.array((-6.0 * s, 0.0, 2.2 * s * math.sin(2 * math.pi * 12 * t)))
        return tuple(v)

    m.giro_f("cabeza", cabeza)
    return claves


def _claves(torso, claves):
    """Las claves de una mano (t, agarre, hoja, filo, codo) con la hoja y el filo pasados de los ejes del cuerpo a los del pecho
    (o ("tajo", fi, arriba, codo): el golpe en su plano; o ("pecho", hoja, filo, codo): ya en los del pecho)."""
    out = []
    for k in claves:
        t, g = k[0], k[1]
        if k[2] == "pecho":
            out.append((t, g, k[3], k[4], k[5]))
            continue
        if k[2] == "tajo":
            h, f = P.tajo(k[3], k[4])
            c = k[5]
        else:
            h, f, c = k[2], k[3], k[4]
        h, f = nrm(h), orto(h, f)
        R = P._giro_pecho(*P._torso_en(torso, t))
        out.append((t, g, tuple(R.T @ np.asarray(h, float)), tuple(R.T @ np.asarray(f, float)), c))
    return out


def _arma(m, torso, claves):
    HM._espada(m, _claves(torso, claves))


def _antorcha(m, torso, claves):
    HM._escudo(m, _claves(torso, claves))


def _horca(m, torso, claves, dist=AM.DIST_HORCA):
    AM._horca(m, _claves(torso, claves), dist)


def avance_px(av, t):
    """Lo que se ha echado adelante el cuerpo a los t segundos (pixeles; los tramos del `avance`, en linea recta como en el
    juego)."""
    s = 0.0
    for k in range(0, len(av), 3):
        t0, t1, b = av[k:k + 3]
        s += b * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    return s * PX


def _pies(m, nombre, d, i, abre=16.0):
    """Los pies por claves (t, (x, y, z)) en el mundo (z: desde donde estaba el cuerpo al empezar): se les resta lo que se ha
    echado adelante el cuerpo (el `avance` del clip), asi el pie apoyado se queda quieto en el suelo."""
    av = COMBATE.get(nombre, {}).get("avance", ())
    cd, ci = A.Curva(d), A.Curva(i)
    a = math.radians(abre)
    m.ik("pierna_d", lambda t: np.asarray(cd(t), float) - np.array([0.0, 0.0, avance_px(av, t)]), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.asarray(ci(t), float) - np.array([0.0, 0.0, avance_px(av, t)]), (math.sin(a), 0.0, math.cos(a)))
    m.pies_mundo = (cd, ci, av)


def paso(t0, t1, x, z0, z1, alto=1.7):
    """Un paso (claves de un pie): en el aire de t0 a t1, de z0 a z1 (en el mundo), subiendo `alto` a medio camino."""
    return [(t0, (x, TOBILLO, z0)), ((t0 + t1) / 2, (x, TOBILLO + alto, (z0 + z1) / 2)), (t1, (x, TOBILLO, z1))]


def quieto(t, x, z):
    return [(t, (x, TOBILLO, z))]


def _cadena(*trozos):
    """Junta claves de pies (listas de (t, v)), sin repetir los tiempos."""
    out = []
    for tr in trozos:
        for c in tr:
            if out and abs(out[-1][0] - c[0]) < 1e-6:
                out[-1] = c
            else:
                out.append(c)
    return out


# ------------------------------------------------------------------ con una mano: el hachazo y el reves

TAJO_A = (-0.5, 0.86, 0.0)          # el hachazo viene de arriba a la derecha
VERTICAL = (-0.15, 1.0, 0.0)        # casi de arriba abajo
REVES_A = (0.95, -0.3, 0.0)         # el reves, de la izquierda y algo de abajo
ALTA = ((-4.2, 30.2, -1.2), "tajo", -150.0, TAJO_A, (-1.0, 0.5, -0.3))   # el arma por detras de la cabeza
FIN_TAJO = ((1.8, 18.6, 5.2), "tajo", 72.0, TAJO_A, (-0.5, -1.0, 0.1))
TORSO_FIN_TAJO = ((14.0, 12.0, 16.0), (16.0, 12.0, 14.0), 2.9, 1.6)
ANT_ATRAS = ((5.6, 21.6, 1.6), (0.25, 0.9, -0.35), (0.0, -0.35, -0.94), (1.0, -0.4, -0.3))   # la antorcha recogida al costado
ANT_ALTA_G = ((4.8, 25.0, 7.0), (0.1, 0.95, 0.3), (0.0, -0.3, 0.95), (0.9, -0.45, -0.2))     # alta delante (al gritar)


def tajo():
    """El hachazo (1,15 s): echa el arma atras por detras de la cabeza torciendo el cuerpo y gritando (se ve venir: 0,4 s), la
    baja en diagonal hasta abajo a la izquierda echandose encima con un paso del pie izquierdo (corta de 0,44 a 0,57; se echa
    adelante 0,6 bloques) y el derecho le sigue; doblado, jadea un momento y vuelve a la guardia."""
    L = 1.15
    m = Mov("tajo", L, bucle=False)
    T = _torso(m, [(0.00,) + G_TORSO,
                   (0.30, (-30.0, -14.0, -18.0), (0.0, -2.0, -4.0), 1.2, -0.6),
                   (0.40, (-34.0, -16.0, -22.0), (-2.0, -3.0, -6.0), 1.1, -0.8),
                   (0.47, (-14.0, -4.0, -2.0), (8.0, 6.0, 6.0), 1.9, 0.6),
                   (0.54, (8.0, 10.0, 14.0), (14.0, 10.0, 12.0), 2.6, 1.4),
                   (0.62,) + TORSO_FIN_TAJO,
                   (0.68,) + TORSO_FIN_TAJO,
                   (0.92, (0.0, 6.0, 8.0), (12.0, 8.0, 12.0), 2.4, 0.9),
                   (L,) + G_TORSO], tir=[(0.95, (0.0, 0.0, 10.0), 0.05)], grito=[(0.16, 0.42)])
    _arma(m, T, [(0.00,) + GD,
                 (0.30, (-4.4, 30.0, -1.0), "tajo", -146.0, TAJO_A, (-1.0, 0.5, -0.3)),
                 (0.40,) + ALTA,
                 (0.45, (-3.4, 27.8, 4.2), "tajo", -62.0, TAJO_A, (-1.0, -0.1, -0.3)),
                 (0.49, (-1.6, 23.8, 8.4), "tajo", -4.0, TAJO_A, (-0.8, -0.6, -0.1)),
                 (0.53, (0.4, 20.4, 7.6), "tajo", 42.0, TAJO_A, (-0.6, -0.9, 0.0)),
                 (0.57, (1.6, 18.8, 5.8), "tajo", 66.0, TAJO_A, (-0.5, -1.0, 0.1)),
                 (0.62,) + FIN_TAJO,
                 (0.68,) + FIN_TAJO,
                 (0.92, (-2.8, 22.6, 5.2), (-0.1, 0.55, 0.83), (0.0, -0.83, 0.55), (-0.7, -0.7, -0.3)),
                 (L,) + GD])
    _antorcha(m, T, [(0.00,) + GI,
                     (0.30,) + ANT_ALTA_G,
                     (0.40,) + ANT_ALTA_G,
                     (0.54,) + ANT_ATRAS,
                     (0.68,) + ANT_ATRAS,
                     (L,) + GI])
    # los pies: el izquierdo se echa adelante con el golpe (el cuerpo avanza 9,6) y el derecho le sigue; despues, a la guardia
    av = 0.6 * PX
    xd, xi = G_PIE_D[0], G_PIE_I[0]
    zd, zi = G_PIE_D[2], G_PIE_I[2]
    _pies(m, "tajo",
          _cadena(quieto(0.0, xd, zd), quieto(0.44, xd, zd), paso(0.46, 0.62, xd, zd, av - 3.4, 1.4), quieto(0.86, xd, av - 3.4),
                  paso(0.86, 1.02, xd, av - 3.4, av + zd, 0.9), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.36, xi, zi), paso(0.36, 0.5, xi, zi, av + 4.4, 1.9), quieto(0.8, xi, av + 4.4),
                  paso(0.8, 0.96, xi, av + 4.4, av + zi, 0.8), quieto(L, xi, av + zi)))
    return m


def reves():
    """El reves (0,95 s): el segundo de la tanda; de donde acaba el hachazo (abajo a la izquierda) se lleva el arma atras a la
    izquierda y la pasa cruzando de abajo arriba hasta la derecha (corta de 0,24 a 0,37), con un paso del pie derecho, y vuelve
    a la guardia."""
    L = 0.95
    m = Mov("reves", L, bucle=False)
    T = _torso(m, [(0.00,) + TORSO_FIN_TAJO,
                   (0.14, (20.0, 14.0, 20.0), (12.0, 8.0, 10.0), 2.6, 1.0),
                   (0.27, (2.0, 2.0, 4.0), (8.0, 5.0, 6.0), 2.2, 1.0),
                   (0.36, (-22.0, -12.0, -18.0), (4.0, 2.0, 2.0), 1.9, 0.9),
                   (0.50, (-26.0, -14.0, -20.0), (4.0, 2.0, 2.0), 1.8, 0.6),
                   (0.76, (-16.0, 2.0, 4.0), (7.0, 5.0, 9.0), 1.9, 0.3),
                   (L,) + G_TORSO], tir=[(0.62, (0.0, -9.0, 0.0), 0.05)])
    _arma(m, T, [(0.00,) + FIN_TAJO,
                 (0.14, (2.4, 19.0, 3.4), "tajo", -100.0, REVES_A, (-0.8, -0.6, -0.3)),
                 (0.24, (0.8, 20.6, 7.2), "tajo", -42.0, REVES_A, (-0.7, -0.8, -0.2)),
                 (0.30, (-1.8, 22.0, 9.0), "tajo", 8.0, REVES_A, (-0.6, -0.9, -0.1)),
                 (0.37, (-4.8, 23.0, 6.8), "tajo", 58.0, REVES_A, (-0.9, -0.5, -0.2)),
                 (0.50, (-6.0, 24.0, 4.4), "tajo", 80.0, REVES_A, (-1.0, -0.4, -0.3)),
                 (0.76, (-5.8, 25.6, 2.2), (-0.3, 0.8, -0.3), (0.0, 0.4, 1.0), (-0.95, -0.3, -0.2)),
                 (L,) + GD])
    _antorcha(m, T, [(0.00,) + ANT_ATRAS,
                     (0.14, (5.2, 21.0, 0.6), (0.2, 0.95, -0.25), (0.0, -0.25, -0.97), (1.0, -0.4, -0.3)),
                     (0.37, (4.4, 23.2, 6.4), (0.1, 0.9, 0.4), (0.0, -0.4, 0.9), (0.9, -0.45, -0.2)),
                     (L,) + GI])
    # los pies: de donde acaba el hachazo (el izquierdo delante, el derecho atras); el derecho pasa adelante con el golpe y despues
    # el izquierdo vuelve delante
    av = 0.4 * PX
    xd, xi = G_PIE_D[0], G_PIE_I[0]
    _pies(m, "reves",
          _cadena(quieto(0.0, xd, -3.4), quieto(0.1, xd, -3.4), paso(0.1, 0.3, xd, -3.4, av - 1.6, 1.6), quieto(0.62, xd, av - 1.6),
                  paso(0.62, 0.8, xd, av - 1.6, av + G_PIE_D[2], 0.8), quieto(L, xd, av + G_PIE_D[2])),
          _cadena(quieto(0.0, xi, 4.4), quieto(0.4, xi, 4.4), paso(0.42, 0.62, xi, 4.4, av + G_PIE_I[2], 1.2),
                  quieto(L, xi, av + G_PIE_I[2])))
    return m


# ------------------------------------------------------------------ el frenesi: tres hachazos seguidos

def frenesi():
    """El frenesi (1,95 s): grita con el arma en alto (0,24 s) y da tres hachazos seguidos a lo loco (cortan de 0,33 a 0,44, de
    0,63 a 0,74 y de 0,93 a 1,06), un paso con cada uno (el derecho, el izquierdo y el derecho; se echa adelante 0,45, 0,45 y 0,55
    bloques: le sigue aunque cada golpe le eche atras; el tercero, el mas fuerte, echandose encima); entre uno y otro sube el arma deprisa y sigue al enemigo. Despues,
    doblado, jadea (el hueco para castigarle) y vuelve a la guardia."""
    L = 1.95
    m = Mov("frenesi", L, bucle=False)
    T = _torso(m, [(0.00,) + G_TORSO,
                   (0.24, (-28.0, -12.0, -16.0), (0.0, -2.0, -6.0), 1.0, -0.6),
                   (0.36, (-6.0, 0.0, 2.0), (10.0, 8.0, 10.0), 1.9, 0.6),
                   (0.44, (10.0, 10.0, 14.0), (14.0, 10.0, 14.0), 2.5, 1.2),
                   (0.58, (-22.0, -10.0, -14.0), (4.0, 2.0, 0.0), 1.6, 0.0),
                   (0.67, (-2.0, 2.0, 4.0), (12.0, 8.0, 12.0), 2.2, 0.8),
                   (0.74, (8.0, 8.0, 12.0), (16.0, 12.0, 14.0), 2.6, 1.2),
                   (0.88, (-26.0, -12.0, -16.0), (2.0, 0.0, -2.0), 1.6, -0.2),
                   (0.98, (0.0, 4.0, 6.0), (14.0, 10.0, 12.0), 2.4, 1.0),
                   (1.06, (16.0, 12.0, 16.0), (18.0, 14.0, 16.0), 3.0, 1.6),
                   (1.30, (14.0, 10.0, 14.0), (16.0, 12.0, 15.0), 2.9, 1.4),
                   (1.65, (-4.0, 4.0, 6.0), (10.0, 7.0, 11.0), 2.3, 0.6),
                   (L,) + G_TORSO],
               tir=[(0.5, (0.0, 0.0, 12.0), 0.04), (0.8, (0.0, 0.0, -10.0), 0.04), (1.42, (0.0, 8.0, 0.0), 0.05)],
               grito=[(0.06, 0.3), (0.84, 1.0)])
    _arma(m, T, [(0.00,) + GD,
                 (0.24, (-4.0, 30.4, -1.0), "tajo", -150.0, TAJO_A, (-1.0, 0.5, -0.3)),
                 # el primero
                 (0.33, (-3.2, 27.6, 4.4), "tajo", -60.0, TAJO_A, (-1.0, -0.1, -0.3)),
                 (0.37, (-1.4, 23.6, 8.2), "tajo", 0.0, TAJO_A, (-0.8, -0.6, -0.1)),
                 (0.41, (0.4, 20.4, 7.0), "tajo", 45.0, TAJO_A, (-0.6, -0.9, 0.0)),
                 (0.45, (1.4, 19.0, 5.4), "tajo", 68.0, TAJO_A, (-0.5, -1.0, 0.1)),
                 # lo sube deprisa, por fuera del hombro derecho (no por delante de la cara)
                 (0.51, (-5.6, 23.4, 3.0), (-0.25, 1.0, 0.05), (0.0, -0.05, 1.0), (-1.0, -0.3, -0.2)),
                 (0.58, (-3.8, 29.8, 0.0), "tajo", -145.0, VERTICAL, (-1.0, 0.5, -0.3)),
                 # el segundo, casi de arriba abajo
                 (0.63, (-2.6, 28.0, 5.0), "tajo", -55.0, VERTICAL, (-1.0, -0.1, -0.3)),
                 (0.67, (-1.2, 23.8, 8.6), "tajo", 5.0, VERTICAL, (-0.8, -0.6, -0.1)),
                 (0.71, (-0.4, 20.6, 7.4), "tajo", 45.0, VERTICAL, (-0.6, -0.9, 0.0)),
                 (0.75, (0.0, 20.2, 6.6), "tajo", 60.0, VERTICAL, (-0.5, -1.0, 0.1)),
                 # lo sube otra vez, mas atras
                 (0.81, (-5.6, 23.8, 3.0), (-0.25, 1.0, 0.05), (0.0, -0.05, 1.0), (-1.0, -0.3, -0.2)),
                 (0.88, (-4.2, 30.6, -0.6), "tajo", -155.0, TAJO_A, (-1.0, 0.5, -0.3)),
                 # el tercero, el mas grande
                 (0.93, (-3.4, 28.2, 4.6), "tajo", -60.0, TAJO_A, (-1.0, -0.1, -0.3)),
                 (0.97, (-1.4, 23.8, 8.8), "tajo", 0.0, TAJO_A, (-0.8, -0.6, -0.1)),
                 (1.01, (0.8, 20.0, 7.4), "tajo", 45.0, TAJO_A, (-0.6, -0.9, 0.0)),
                 (1.06, (1.8, 18.6, 5.6), "tajo", 70.0, TAJO_A, (-0.5, -1.0, 0.1)),
                 (1.12, (2.0, 18.4, 5.0), "tajo", 74.0, TAJO_A, (-0.5, -1.0, 0.1)),
                 (1.30, (1.8, 18.6, 5.2), "tajo", 72.0, TAJO_A, (-0.5, -1.0, 0.1)),
                 (1.65, (-2.6, 22.6, 5.0), (-0.1, 0.55, 0.83), (0.0, -0.83, 0.55), (-0.7, -0.7, -0.3)),
                 (L,) + GD])
    # la antorcha: alta al gritar y despues se agita a cada golpe (atras al pegar, delante al subir el arma)
    adel = ((5.0, 23.6, 6.0), (0.1, 0.92, 0.35), (0.0, -0.35, 0.93), (0.9, -0.45, -0.2))
    _antorcha(m, T, [(0.00,) + GI, (0.24,) + ANT_ALTA_G,
                     (0.44,) + ANT_ATRAS, (0.58,) + adel, (0.74,) + ANT_ATRAS, (0.88,) + adel, (1.06,) + ANT_ATRAS,
                     (1.30,) + ANT_ATRAS, (L,) + GI])
    # los pies: un paso con cada hachazo (el derecho pasa delante, despues el izquierdo y otra vez el derecho) y, al acabar, a la
    # guardia (el izquierdo delante, el derecho atras)
    a1, a2, a3 = 0.45 * PX, 0.9 * PX, 1.45 * PX
    xd, xi = G_PIE_D[0], G_PIE_I[0]
    zd, zi = G_PIE_D[2], G_PIE_I[2]
    d1, i2, d3 = a1 + 3.3, a2 + 3.3, a3 + 3.8
    _pies(m, "frenesi",
          _cadena(quieto(0.0, xd, zd), paso(0.26, 0.42, xd, zd, d1, 2.0), quieto(0.84, xd, d1), paso(0.84, 1.04, xd, d1, d3, 2.2),
                  quieto(1.48, xd, d3), paso(1.48, 1.7, xd, d3, a3 + zd, 1.0), quieto(L, xd, a3 + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.56, xi, zi), paso(0.56, 0.72, xi, zi, i2, 2.0), quieto(1.28, xi, i2),
                  paso(1.28, 1.5, xi, i2, a3 + zi, 1.2), quieto(L, xi, a3 + zi)))
    return m


# ------------------------------------------------------------------ el antorchazo

ANT_PLANO = (0.98, 0.16, 0.0)       # el antorchazo viene de la izquierda (algo de arriba)


def antorcha():
    """El antorchazo (1,2 s): echa la antorcha atras a la izquierda torciendo el cuerpo (0,36 s), y la pasa de lado a lado por
    delante, a la altura de la cara, con un paso del pie izquierdo (corta de 0,41 a 0,57; se echa adelante 0,5 bloques: quema); la
    deja seguir hasta la derecha, el derecho le sigue y vuelve a la guardia. El arma, en alto junto al hombro."""
    L = 1.2
    m = Mov("antorcha", L, bucle=False)
    T = _torso(m, [(0.00,) + G_TORSO,
                   (0.30, (24.0, 10.0, 14.0), (4.0, 2.0, 4.0), 1.7, -0.4),
                   (0.38, (28.0, 12.0, 16.0), (3.0, 1.0, 3.0), 1.6, -0.5),
                   (0.46, (8.0, 4.0, 6.0), (8.0, 6.0, 8.0), 2.0, 0.6),
                   (0.53, (-14.0, -6.0, -8.0), (10.0, 8.0, 10.0), 2.3, 1.2),
                   (0.62, (-24.0, -10.0, -14.0), (11.0, 8.0, 10.0), 2.4, 1.3),
                   (0.70, (-24.0, -10.0, -14.0), (11.0, 8.0, 10.0), 2.4, 1.3),
                   (0.94, (-14.0, 2.0, 4.0), (9.0, 6.0, 11.0), 2.2, 0.6),
                   (L,) + G_TORSO], tir=[(0.86, (0.0, 0.0, 11.0), 0.05)], grito=[(0.3, 0.6)])
    _antorcha(m, T, [(0.00,) + GI,
                     (0.30, (6.2, 24.0, -1.6), "tajo", -122.0, ANT_PLANO, (1.0, 0.0, -0.4)),
                     (0.38, (6.4, 24.4, -2.4), "tajo", -130.0, ANT_PLANO, (1.0, 0.1, -0.5)),
                     (0.43, (4.8, 24.4, 4.6), "tajo", -60.0, ANT_PLANO, (1.0, -0.1, -0.3)),
                     (0.47, (1.6, 24.0, 8.8), "tajo", -8.0, ANT_PLANO, (0.8, -0.5, -0.1)),
                     (0.51, (-2.2, 23.6, 8.6), "tajo", 36.0, ANT_PLANO, (0.5, -0.8, 0.0)),
                     (0.56, (-5.0, 23.2, 5.0), "tajo", 70.0, ANT_PLANO, (0.3, -0.9, 0.2)),
                     (0.62, (-5.6, 22.6, 3.2), "tajo", 80.0, ANT_PLANO, (0.3, -0.9, 0.3)),
                     (0.70, (-5.6, 22.6, 3.2), "tajo", 80.0, ANT_PLANO, (0.3, -0.9, 0.3)),
                     (0.94, (2.0, 21.8, 7.6), (0.0, 0.85, 0.55), (0.0, -0.55, 0.85), (0.85, -0.45, -0.3)),
                     (L,) + GI])
    _arma(m, T, [(0.00,) + GD,
                 (0.38,) + GD,
                 (0.56, (-5.4, 24.6, 0.4), (-0.4, 0.75, -0.55), (0.0, 0.55, 0.8), (-0.95, -0.25, -0.2)),
                 (0.70, (-5.4, 24.6, 0.4), (-0.4, 0.75, -0.55), (0.0, 0.55, 0.8), (-0.95, -0.25, -0.2)),
                 (L,) + GD])
    av = 0.5 * PX
    xd, xi = G_PIE_D[0], G_PIE_I[0]
    zd, zi = G_PIE_D[2], G_PIE_I[2]
    _pies(m, "antorcha",
          _cadena(quieto(0.0, xd, zd), quieto(0.44, xd, zd), paso(0.45, 0.62, xd, zd, av - 2.8, 1.2), quieto(0.9, xd, av - 2.8),
                  paso(0.9, 1.06, xd, av - 2.8, av + zd, 0.8), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.32, xi, zi), paso(0.34, 0.48, xi + 0.4, zi, av + 3.6, 1.7), quieto(0.82, xi + 0.4, av + 3.6),
                  paso(0.82, 0.98, xi + 0.4, av + 3.6, av + zi, 0.8), quieto(L, xi, av + zi)))
    return m


# ------------------------------------------------------------------ se abalanza

def abalanza():
    """Se abalanza (1,65 s): se agacha gritando con el arma atras por detras de la cabeza y la antorcha atras (0,4 s), salta hacia
    delante (de 0,4 a 0,86; la cadera sube 4 pixeles; se echa adelante 2,6 bloques) con las piernas recogidas y cae con el
    hachazo de arriba abajo (corta de 0,8 a 0,96: el arma da contra el suelo), las rodillas dobladas; se levanta y vuelve a la
    guardia."""
    L = 1.65
    m = Mov("abalanza", L, bucle=False)
    T = _torso(m, [(0.00,) + G_TORSO,
                   (0.30, (-20.0, -8.0, -12.0), (16.0, 10.0, 10.0), 4.0, -0.6),
                   (0.40, (-22.0, -10.0, -14.0), (18.0, 10.0, 10.0), 4.4, -0.8),
                   (0.60, (-16.0, -6.0, -10.0), (-2.0, -2.0, -6.0), -8.5, 0.2),
                   (0.76, (-12.0, -4.0, -6.0), (2.0, 0.0, -2.0), -5.5, 0.6),
                   (0.88, (-2.0, 4.0, 6.0), (14.0, 10.0, 12.0), 4.4, 1.5),
                   (1.20, (0.0, 4.0, 6.0), (14.0, 10.0, 12.0), 4.2, 1.4),
                   (1.45, (-8.0, 4.0, 6.0), (11.0, 7.0, 11.0), 2.6, 0.5),
                   (L,) + G_TORSO], tir=[(1.32, (0.0, 0.0, -10.0), 0.05)], grito=[(0.2, 0.8)])
    _arma(m, T, [(0.00,) + GD,
                 (0.30, (-4.2, 30.0, -1.2), "tajo", -150.0, VERTICAL, (-1.0, 0.4, -0.3)),
                 (0.76, (-3.8, 30.4, -0.8), "tajo", -162.0, VERTICAL, (-1.0, 0.4, -0.3)),
                 (0.83, (-2.8, 27.4, 5.0), "tajo", -50.0, VERTICAL, (-0.9, -0.2, -0.2)),
                 (0.88, (-1.4, 22.6, 8.6), "tajo", 10.0, VERTICAL, (-0.8, -0.6, -0.1)),
                 (0.92, (-0.8, 20.6, 7.6), "tajo", 40.0, VERTICAL, (-0.7, -0.8, -0.1)),
                 (0.96, (-0.6, 20.6, 6.8), "tajo", 48.0, VERTICAL, (-0.6, -0.9, -0.1)),
                 (1.20, (-0.7, 20.8, 6.8), "tajo", 48.0, VERTICAL, (-0.6, -0.9, -0.1)),
                 (1.45, (-2.8, 22.6, 5.2), (-0.1, 0.55, 0.83), (0.0, -0.83, 0.55), (-0.7, -0.7, -0.3)),
                 (L,) + GD])
    afuera = ((6.6, 25.0, 3.0), (0.4, 0.9, 0.15), (0.0, -0.15, 0.99), (1.0, -0.3, -0.3))
    _antorcha(m, T, [(0.00,) + GI, (0.30,) + ANT_ATRAS, (0.58,) + afuera, (0.80,) + afuera, (0.92,) + ANT_ATRAS,
                     (1.2,) + ANT_ATRAS, (L,) + GI])
    av = 2.6 * PX
    xd, xi = G_PIE_D[0], G_PIE_I[0]
    zd, zi = G_PIE_D[2], G_PIE_I[2]
    # (en el aire, las piernas recogidas: los pies suben y van con el cuerpo)
    _pies(m, "abalanza",
          [(0.0, (xd, TOBILLO, zd)), (0.40, (xd, TOBILLO, zd)), (0.6, (xd, TOBILLO + 13.0, 0.42 * av - 3.0)),
           (0.76, (xd, TOBILLO + 8.5, 0.76 * av - 3.6)), (0.88, (xd, TOBILLO, av - 3.2)), (1.30, (xd, TOBILLO, av - 3.2)),
           (1.40, (xd, TOBILLO + 0.8, av - 2.6)), (1.50, (xd, TOBILLO, av + zd)), (L, (xd, TOBILLO, av + zd))],
          [(0.0, (xi, TOBILLO, zi)), (0.42, (xi, TOBILLO, zi)), (0.62, (xi, TOBILLO + 14.0, 0.45 * av + 4.0)),
           (0.78, (xi, TOBILLO + 9.0, 0.8 * av + 4.2)), (0.88, (xi, TOBILLO, av + 3.4)), (1.38, (xi, TOBILLO, av + 3.4)),
           (1.52, (xi, TOBILLO + 0.6, av + 2.8)), (1.6, (xi, TOBILLO, av + zi)), (L, (xi, TOBILLO, av + zi))])
    return m


# ------------------------------------------------------------------ con la horca

def _dh(h, f=(0.0, -1.0, 0.0)):
    """La hoja (hacia donde apunta la horca, en los ejes del cuerpo) y el filo (los dientes de plano: perpendicular)."""
    h = nrm(h)
    return h, orto(h, f)


H_CODO = (-1.0, -0.5, -0.5)


def dos_estocada():
    """El pinchazo (1,05 s): recoge la horca hacia atras torciendo el cuerpo (0,3 s) y la mete de frente al pecho con un paso del
    pie izquierdo (corta de 0,38 a 0,51; se echa adelante 0,55 bloques): la mano de atras empuja y el palo corre por la de
    delante; la saca y vuelve a la guardia (desde 0,78 puede seguir el segundo)."""
    L = 1.05
    m = Mov("dos_estocada", L, bucle=False)
    T = _torso(m, [(0.00,) + D_TORSO,
                   (0.28, (-30.0, -16.0, -12.0), (2.0, 2.0, 4.0), 1.6, -0.8),
                   (0.34, (-30.0, -16.0, -12.0), (2.0, 2.0, 4.0), 1.6, -0.8),
                   (0.44, (-20.0, -10.0, -6.0), (12.0, 8.0, 8.0), 2.6, 1.6),
                   (0.56, (-20.0, -10.0, -6.0), (12.0, 8.0, 8.0), 2.6, 1.6),
                   (0.80, (-22.0, -11.0, -7.0), (7.0, 5.0, 8.0), 2.0, 0.4),
                   (L,) + D_TORSO], base=D_BASE, grito=[(0.36, 0.56)])
    al, fl = _dh((0.0, 0.08, 1.0))
    _horca(m, T, [(0.00,) + GH,
                  (0.28, (-3.6, 18.6, -2.2), al, fl, H_CODO),
                  (0.34, (-3.6, 18.6, -2.6), al, fl, H_CODO),
                  (0.42, (-2.4, 19.4, 5.4), al, fl, H_CODO),
                  (0.47, (-2.0, 19.6, 8.0), al, fl, H_CODO),
                  (0.56, (-2.0, 19.5, 7.8), al, fl, H_CODO),
                  (0.80, (-2.6, 18.0, 5.0)) + GH[1:],
                  (L,) + GH],
           dist=[(0.0, AM.DIST_HORCA), (0.34, -7.4), (0.47, -4.8), (0.56, -4.8), (0.82, AM.DIST_HORCA),
                 (L, AM.DIST_HORCA)])
    av = 0.55 * PX
    xd, xi = D_PIE_D[0], D_PIE_I[0]
    zd, zi = D_PIE_D[2], D_PIE_I[2]
    _pies(m, "dos_estocada",
          _cadena(quieto(0.0, xd, zd), quieto(0.4, xd, zd), paso(0.4, 0.56, xd, zd, av - 3.4, 1.2), quieto(0.82, xd, av - 3.4),
                  paso(0.82, 0.96, xd, av - 3.4, av + zd, 0.8), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.3, xi, zi), paso(0.3, 0.44, xi, zi, av + 4.4, 1.6), quieto(0.74, xi, av + 4.4),
                  paso(0.74, 0.88, xi, av + 4.4, av + zi, 0.8), quieto(L, xi, av + zi)), abre=14.0)
    return m


def dos_clavar():
    """La clava (1,4 s): sube la horca por encima del hombro derecho con los dientes hacia delante y abajo, echandose atras (0,5
    s: se ve venir), y la clava de arriba abajo con un paso del pie izquierdo (corta de 0,56 a 0,69; se echa adelante 0,6
    bloques); se queda un momento y la saca hasta la guardia."""
    L = 1.4
    m = Mov("dos_clavar", L, bucle=False)
    T = _torso(m, [(0.00,) + D_TORSO,
                   (0.38, (-26.0, -10.0, -8.0), (-4.0, -3.0, -6.0), 1.3, -0.6),
                   (0.50, (-28.0, -12.0, -10.0), (-6.0, -4.0, -8.0), 1.2, -0.8),
                   (0.60, (-16.0, -6.0, -4.0), (10.0, 8.0, 10.0), 2.4, 1.0),
                   (0.68, (-14.0, -6.0, -3.0), (10.0, 7.0, 8.0), 2.6, 1.4),
                   (0.84, (-14.0, -6.0, -3.0), (10.0, 7.0, 8.0), 2.6, 1.4),
                   (1.10, (-18.0, -10.0, -6.0), (8.0, 6.0, 8.0), 2.2, 0.5),
                   (L,) + D_TORSO], base=D_BASE, grito=[(0.3, 0.56)])
    arriba_h, arriba_f = _dh((0.0, -0.36, 0.93))
    abajo_h, abajo_f = _dh((0.0, -0.52, 0.85))
    _horca(m, T, [(0.00,) + GH,
                  (0.38, (-3.2, 29.6, 0.6), arriba_h, arriba_f, (-1.0, 0.3, -0.4)),
                  (0.50, (-3.2, 30.4, 0.0), arriba_h, arriba_f, (-1.0, 0.3, -0.4)),
                  (0.60, (-2.8, 26.4, 3.0), arriba_h, arriba_f, (-1.0, -0.1, -0.4)),
                  (0.66, (-2.4, 22.6, 4.2), abajo_h, abajo_f, (-1.0, -0.5, -0.3)),
                  (0.84, (-2.4, 22.4, 4.2), abajo_h, abajo_f, (-1.0, -0.5, -0.3)),
                  (1.10, (-2.8, 19.4, 5.6)) + GH[1:],
                  (L,) + GH])
    av = 0.6 * PX
    xd, xi = D_PIE_D[0], D_PIE_I[0]
    zd, zi = D_PIE_D[2], D_PIE_I[2]
    _pies(m, "dos_clavar",
          _cadena(quieto(0.0, xd, zd), quieto(0.6, xd, zd), paso(0.6, 0.76, xd, zd, av - 3.6, 1.2), quieto(1.06, xd, av - 3.6),
                  paso(1.06, 1.22, xd, av - 3.6, av + zd, 0.8), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.48, xi, zi), paso(0.48, 0.64, xi, zi, av + 4.6, 1.8), quieto(1.0, xi, av + 4.6),
                  paso(1.0, 1.16, xi, av + 4.6, av + zi, 0.8), quieto(L, xi, av + zi)), abre=14.0)
    return m


BARRIDO_A = (-1.0, 0.12, 0.0)       # el barrido viene de la derecha


def dos_barrido():
    """El barrido (1,2 s): lleva la horca atras a la derecha torciendo el cuerpo (0,36 s) y barre de lado a lado por delante, a la
    altura de la cintura (corta de 0,42 a 0,59; se echa adelante 0,45 bloques: empuja), hasta la izquierda; vuelve a la guardia."""
    L = 1.2
    m = Mov("dos_barrido", L, bucle=False)
    T = _torso(m, [(0.00,) + D_TORSO,
                   (0.30, (-44.0, -18.0, -16.0), (4.0, 2.0, 2.0), 2.2, -0.4),
                   (0.38, (-48.0, -20.0, -18.0), (4.0, 2.0, 2.0), 2.3, -0.5),
                   (0.47, (-22.0, -8.0, -6.0), (8.0, 6.0, 6.0), 2.4, 0.6),
                   (0.54, (0.0, 4.0, 6.0), (10.0, 7.0, 8.0), 2.4, 1.1),
                   (0.64, (10.0, 8.0, 10.0), (10.0, 7.0, 8.0), 2.3, 1.1),
                   (0.72, (10.0, 8.0, 10.0), (10.0, 7.0, 8.0), 2.3, 1.1),
                   (0.96, (-12.0, -6.0, -2.0), (7.0, 5.0, 8.0), 2.0, 0.4),
                   (L,) + D_TORSO], base=D_BASE, grito=[(0.32, 0.6)])
    _horca(m, T, [(0.00,) + GH,
                  (0.30, (-2.6, 19.6, 4.4), "tajo", -100.0, BARRIDO_A, H_CODO),
                  (0.38, (-2.6, 19.8, 4.0), "tajo", -112.0, BARRIDO_A, H_CODO),
                  (0.44, (-3.8, 19.6, 3.0), "tajo", -58.0, BARRIDO_A, H_CODO),
                  (0.49, (-1.6, 19.8, 3.6), "tajo", -4.0, BARRIDO_A, H_CODO),
                  (0.54, (1.4, 19.8, 3.4), "tajo", 46.0, BARRIDO_A, H_CODO),
                  (0.60, (3.0, 19.6, 2.6), "tajo", 80.0, BARRIDO_A, H_CODO),
                  (0.72, (3.2, 19.4, 2.4), "tajo", 88.0, BARRIDO_A, H_CODO),
                  (0.96, (-1.6, 18.4, 4.6)) + GH[1:],
                  (L,) + GH],
           dist=[(0.0, AM.DIST_HORCA), (0.2, -4.4), (0.3, -3.6), (0.5, -4.4), (0.72, -5.4), (0.96, AM.DIST_HORCA),
                 (L, AM.DIST_HORCA)])
    av = 0.45 * PX
    xd, xi = D_PIE_D[0], D_PIE_I[0]
    zd, zi = D_PIE_D[2], D_PIE_I[2]
    _pies(m, "dos_barrido",
          _cadena(quieto(0.0, xd, zd), quieto(0.46, xd, zd), paso(0.48, 0.64, xd, zd, av - 3.2, 1.1), quieto(0.9, xd, av - 3.2),
                  paso(0.9, 1.04, xd, av - 3.2, av + zd, 0.8), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.32, xi, zi), paso(0.34, 0.48, xi, zi, av + 3.8, 1.5), quieto(0.84, xi, av + 3.8),
                  paso(0.84, 0.98, xi, av + 3.8, av + zi, 0.8), quieto(L, xi, av + zi)), abre=14.0)
    return m


def dos_embestida():
    """La embestida (1,5 s): se agacha con la horca baja por delante, corre tres pasos echado hacia delante (de 0,12 a 0,7; se
    echa adelante 2,6 bloques) y la mete con el ultimo (corta de 0,6 a 0,75); trastabillea y vuelve a la guardia."""
    L = 1.5
    m = Mov("dos_embestida", L, bucle=False)
    T = _torso(m, [(0.00,) + D_TORSO,
                   (0.12, (-18.0, -8.0, -6.0), (16.0, 10.0, 12.0), 2.8, 0.6),
                   (0.30, (-16.0, -6.0, -4.0), (20.0, 12.0, 14.0), 2.2, 1.6),
                   (0.50, (-16.0, -6.0, -4.0), (20.0, 12.0, 14.0), 2.2, 1.6),
                   (0.66, (-16.0, -8.0, -4.0), (16.0, 10.0, 10.0), 3.0, 2.4),
                   (0.82, (-16.0, -8.0, -4.0), (15.0, 10.0, 10.0), 3.0, 2.2),
                   (1.10, (-16.0, -8.0, -4.0), (9.0, 6.0, 9.0), 2.2, 0.6),
                   (L,) + D_TORSO], base=D_BASE, grito=[(0.1, 0.7)])
    baja_h, baja_f = _dh((0.0, 0.02, 1.0))
    _horca(m, T, [(0.00,) + GH,
                  (0.12, (-2.6, 17.0, 3.4), baja_h, baja_f, H_CODO),
                  (0.56, (-2.6, 17.0, 3.0), baja_h, baja_f, H_CODO),
                  (0.64, (-2.2, 18.6, 4.8), baja_h, baja_f, H_CODO),
                  (0.70, (-1.8, 19.0, 6.6), baja_h, baja_f, H_CODO),
                  (0.84, (-1.8, 18.9, 6.4), baja_h, baja_f, H_CODO),
                  (1.12, (-2.6, 18.0, 5.0)) + GH[1:],
                  (L,) + GH],
           dist=[(0.0, AM.DIST_HORCA), (0.56, AM.DIST_HORCA), (0.70, -5.4), (0.84, -5.4), (1.12, AM.DIST_HORCA),
                 (L, AM.DIST_HORCA)])
    # los pies: corre (el cuerpo va a 4,5 bloques por segundo): cada pie apoya unos 4 por delante del cuerpo y se levanta cuando
    # se le ha quedado atras; el ultimo, el izquierdo, apoya delante para meterla; despues el derecho vuelve a su sitio
    av = COMBATE["dos_embestida"]["avance"]

    def cuerpo(t):
        return avance_px(av, t)

    xd, xi = D_PIE_D[0], D_PIE_I[0]
    zd, zi = D_PIE_D[2], D_PIE_I[2]
    r1, r2 = cuerpo(0.26) + 4.0, cuerpo(0.54) + 4.0
    l1, l2 = cuerpo(0.38) + 4.0, cuerpo(0.66) + 5.8
    fin = cuerpo(L)
    _pies(m, "dos_embestida",
          _cadena(quieto(0.0, xd, zd), quieto(0.12, xd, zd), paso(0.12, 0.26, xd, zd, r1, 2.6), quieto(0.40, xd, r1),
                  paso(0.40, 0.54, xd, r1, r2, 2.6), quieto(0.86, xd, r2), paso(0.86, 1.04, xd, r2, fin + zd, 1.2), quieto(L, xd, fin + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.2, xi, zi), paso(0.2, 0.38, xi, zi, l1, 2.6), quieto(0.5, xi, l1),
                  paso(0.5, 0.66, xi, l1, l2, 2.4), quieto(1.1, xi, l2), paso(1.1, 1.26, xi, l2, fin + zi, 0.8), quieto(L, xi, fin + zi)),
          abre=14.0)
    return m


# ------------------------------------------------------------------ todas

def todas():
    return [tajo(), reves(), frenesi(), antorcha(), abalanza(), dos_estocada(), dos_clavar(), dos_barrido(), dos_embestida()]


# ------------------------------------------------------------------ revisar sin el juego

# lo que corta cada arma (pixeles desde el agarre, como en combate/Armas.java) y con que mano
ARMAS = {"cuchilla": ("d", 2.9, 11.8), "hoz": ("d", 2.6, 8.2), "garrote": ("d", 5.0, 14.7), "antorcha": ("i", 6.6, 13.0),
         "horca": ("d", 17.0, 25.7)}


def _rest(lado):
    import hueco as H
    s = -1.0 if lado == "d" else 1.0
    return np.array([s * H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])


def alcance_golpe(m, arma, n=25):
    """Hasta donde llega un golpe: la mayor distancia (de centro a centro, bloques) a la que lo que corta toca la caja del jugador
    (0,6 de ancho y 1,8 de alto, mas los 0,2 de Combate.HOJA por cada lado) si el otro no se mueve, con lo que se echa adelante;
    y cuando. (Cada tramo de `corta`.)"""
    import hueco as H
    esq = H.esqueleto()
    lado, d0, d1 = ARMAS[arma]
    comb = COMBATE[m.nombre]
    ct = comb["corta"]
    av = comb.get("avance") or ()
    out = []
    for k in range(0, len(ct), 2):
        mejor = (-1.0, 0.0)
        for t in np.linspace(ct[k], ct[k + 1], n):
            mundo = esq.mundo(m.pose(float(t), esq))
            R = mundo["mano_" + lado][:3, :3]
            g = esq.punto(mundo, "mano_" + lado, _rest(lado))
            adelante = avance_px(av, float(t)) / PX
            for s_ in np.linspace(d0, d1, 30):
                x, y, z = (g + R @ np.array([0.0, 0.0, s_])) / 16.0
                if abs(x) <= 0.5 and -0.2 <= y <= 2.0 and z + adelante + 0.5 > mejor[0]:
                    mejor = (float(z + adelante + 0.5), float(t))
        out.append(mejor)
    return out


def bajo(m, arma, n=60):
    """Lo mas bajo de lo que lleva (pixeles sobre el suelo: el agarre, medio y la punta) y cuando: que no se meta en el suelo."""
    import hueco as H
    esq = H.esqueleto()
    lado, d0, d1 = ARMAS[arma]
    peor = (1e9, 0.0)
    for k in range(n + 1):
        t = m.largo * k / n
        mundo = esq.mundo(m.pose(t, esq))
        R = mundo["mano_" + lado][:3, :3]
        g = esq.punto(mundo, "mano_" + lado, _rest(lado))
        for s_ in (0.0, d1 * 0.5, d1):
            y = (g + R @ np.array([0.0, 0.0, s_]))[1]
            if y < peor[0]:
                peor = (float(y), t)
    return peor


def pies_falta(m, n=40):
    """Lo que le falta a cada pie para llegar a donde se pide (pixeles; lo peor y cuando): la pierna no llega."""
    import hueco as H
    esq = H.esqueleto()
    cd, ci, av = m.pies_mundo
    peor = {}
    for k in range(n + 1):
        t = m.largo * k / n
        mundo = esq.mundo(m.pose(t, esq))
        for lado, cv in (("d", cd), ("i", ci)):
            s = -1.0 if lado == "d" else 1.0
            q = esq.punto(mundo, "pie_" + lado, np.array([s * 1.8, 1.35, -0.25]))
            obj = np.asarray(cv(t), float) - np.array([0.0, 0.0, avance_px(av, t)])
            dd = float(np.linalg.norm(q - obj))
            if dd > peor.get(lado, (0.0, 0.0))[0]:
                peor[lado] = (round(dd, 2), round(t, 2))
    return peor


USA = {"tajo": ("cuchilla", "hoz", "garrote"), "reves": ("cuchilla", "hoz", "garrote"), "frenesi": ("cuchilla", "hoz", "garrote"),
       "antorcha": ("antorcha",), "abalanza": ("cuchilla", "hoz", "garrote"), "dos_estocada": ("horca",),
       "dos_clavar": ("horca",), "dos_barrido": ("horca",), "dos_embestida": ("horca",)}


def alcances():
    for m in todas():
        manos = {k: (round(v[0], 2), round(v[1], 2)) for k, v in AM.alcance(m).items()}
        print("%-14s manos %s  pies %s" % (m.nombre, manos, pies_falta(m)))
        for arma in USA[m.nombre]:
            llega = ", ".join("%.2f (%.2f s)" % v for v in alcance_golpe(m, arma))
            print("    %-9s llega a %s; lo mas bajo %.1f (%.2f s)" % ((arma,) + (llega,) + bajo(m, arma)))


if __name__ == "__main__":
    if "--alcance" in sys.argv:
        alcances()
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 8
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            AM.tira(m, carpeta, n=n, camaras=cams)
            print("vista", m.nombre, " le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in AM.alcance(m).items()},
                  "pies", pies_falta(m))
