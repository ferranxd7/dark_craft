"""La pelea del verdugo (parte 13f2a; "los verdugos hacen sangrar"): sus golpes con el hacha o la espada de verdugo, a dos manos,
como los de los verdugos y los gigantes de las mazmorras de Elden Ring: lentos y pesadisimos, con la preparacion larga (se ven
venir), el cuerpo entero detras de cada golpe y, despues, el hueco para castigarle.

    dos_tajo        el hachazo: del hombro derecho, en diagonal hasta abajo a la izquierda, con un paso (el primero de la tanda)
    dos_reves       el segundo: de abajo a la izquierda sube cruzando hasta la derecha, con un paso del pie derecho
    dos_ejecucion   el golpe del verdugo: sube el arma por encima de la cabeza con las dos manos, la aguanta arriba (se ve venir) y
                    la baja de arriba abajo con todo el cuerpo; se queda clavada en el suelo y la arranca de un tiron
    dos_barrido     agachado, el arma atras a la derecha a la altura de las rodillas, y barre de lado a lado por el suelo (aparta)
    dos_arrastre    desde lejos: baja el arma al suelo y corre hacia el arrastrandola (saltan chispas) y la sube de abajo arriba

Como en `caballero_pelea.py` (el caballero con el mandoble): el cuerpo por claves desde su guardia (`_torso`, la de
`verdugo_mov.dos_guardia`) y la mano derecha por claves (t, agarre, hoja, filo, codo) con la izquierda en el mango (`_dos`): el
agarre y el codo en los ejes del pecho; la hoja y el filo en los del cuerpo (o ("tajo", fi, arriba, codo): el golpe en su plano;
o ("pecho", hoja, filo, codo): ya en los del pecho). Los pies, por claves en el mundo (`_pies`, como en `aldeano_pelea.py`: con lo
que se echa adelante el golpe restado, asi el pie apoyado no resbala). Lo que usa el juego de cada clip, en `COMBATE`; lo nuevo,
`arrastra` (de cuando a cuando el arma va arrastrando por el suelo: las chispas y el ruido).

    python3 tools/enemigos/verdugo_pelea.py --vistas DIR [--solo dos_tajo,...] [--camaras lado,tres_cuartos,frente] [--espada]
    python3 tools/enemigos/verdugo_pelea.py --alcance     (hasta donde llega cada golpe, lo que le falta a cada mano y pie y lo
                                                           mas bajo del arma)
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import aldeano_pelea as AP  # noqa: E402
import animar as A  # noqa: E402
import hueco_mov as HM  # noqa: E402
import hueco_pelea as P  # noqa: E402
import verdugo_mov as VM  # noqa: E402
from movimientos import Mov  # noqa: E402

TOBILLO = HM.TOBILLO_Y
PX = HM.PX_BLOQUE
nrm, orto = VM.nrm, VM.orto
paso, quieto, _cadena = AP.paso, AP.quieto, AP._cadena

# lo que usa el juego de cada clip (segundos; como los del caballero): `corta`, `avance` (desde, hasta, bloques; varios tramos),
# `combo`, `hiper` (cuando un golpe casi no le tambalea), `suelo` (cuando el arma da contra el suelo y, si se queda clavada,
# cuando la saca) y `arrastra` (de cuando a cuando va arrastrandola por el suelo)
COMBATE = {
    "dos_tajo": {"corta": (0.70, 0.86), "avance": (0.60, 0.86, 0.7), "combo": (0.94, 1.0), "hiper": (0.3, 0.86)},
    "dos_reves": {"corta": (0.32, 0.50), "avance": (0.14, 0.50, 0.8), "hiper": (0.1, 0.5)},
    "dos_ejecucion": {"corta": (0.98, 1.10), "avance": (0.92, 1.08, 0.5), "hiper": (0.25, 1.10), "suelo": (1.09, 1.78)},
    "dos_barrido": {"corta": (0.64, 0.84), "avance": (0.56, 0.84, 0.45), "hiper": (0.3, 0.84)},
    "dos_arrastre": {"corta": (1.16, 1.32), "avance": (0.28, 1.16, 3.0, 1.16, 1.3, 0.35), "hiper": (0.2, 1.32),
                     "arrastra": (0.34, 1.12)},
}

# ------------------------------------------------------------------ la guardia (la de verdugo_mov.dos_guardia)

V_TORSO = VM.TORSO                                     # (giros), (inclinaciones), baja, adelante
SG0, SI0 = sum(V_TORSO[0]), sum(V_TORSO[1])
GUARDIA = (VM.GUARDIA[0], "pecho") + VM.GUARDIA[1:]    # la mano derecha (ya en los ejes del pecho)
PIE_D, PIE_I = VM.PIE_D, VM.PIE_I                      # los pies (en el cuerpo)


# ------------------------------------------------------------------ ayudas

def _torso(m, claves):
    """El cuerpo por claves (t, (giro de la cadera, de la cintura, del pecho), (inclinacion de cada uno), lo que baja la cadera,
    lo que va adelante); el cuello y la cabeza deshacen lo que se tuerce y se inclina desde la guardia (miran al enemigo).
    Devuelve las claves (para `_dos`)."""
    m.giro("cadera", *[(t, (inc[0], g[0], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("cintura", *[(t, (inc[1], g[1], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("pecho", *[(t, (inc[2], g[2], 0.0)) for t, g, inc, _, _ in claves])
    m.mover("cadera", *[(t, (0.0, -baja, adelante)) for t, _, _, baja, adelante in claves])
    m.giro("cuello", *[(t, (3.0 - (sum(inc) - SI0) * 0.35, 2.0 - (sum(g) - SG0) * 0.4, 0.0)) for t, g, inc, _, _ in claves])
    m.giro("cabeza", *[(t, (-8.0 - (sum(inc) - SI0) * 0.65, 5.0 - (sum(g) - SG0) * 0.6, 0.0)) for t, g, inc, _, _ in claves])
    return claves


def _claves_pecho(torso, claves):
    """Las claves de la mano derecha con la hoja y el filo pasados de los ejes del cuerpo a los del pecho."""
    out = []
    for k in claves:
        t, g = k[0], k[1]
        if k[2] == "pecho":
            out.append((t, g, k[3], k[4], k[5]))
            continue
        if k[2] == "tajo":
            h, f = P.tajo(k[3], k[4], *(k[6:7] or ()))
            c = k[5]
        else:
            h, f, c = k[2], k[3], k[4]
        h, f = nrm(h), orto(h, f)
        R = P._giro_pecho(*P._torso_en(torso, t))
        out.append((t, g, tuple(R.T @ np.asarray(h, float)), tuple(R.T @ np.asarray(f, float)), c))
    return out


def _dos(m, torso, claves, dist=VM.DIST):
    """Las dos manos en el mango (la derecha por claves; la izquierda, `dist` mas abajo)."""
    VM._manos(m, _claves_pecho(torso, claves), marco="pecho", dist=dist)


def avance_px(nombre, t):
    return AP.avance_px(COMBATE.get(nombre, {}).get("avance", ()), t)


def _pies(m, nombre, d, i, abre=14.0):
    """Los pies por claves (t, (x, y, z)) en el mundo (z: desde donde estaba el cuerpo al empezar): se les resta lo que se ha
    echado adelante el cuerpo (el `avance` del clip), asi el pie apoyado se queda quieto en el suelo."""
    cd, ci = A.Curva(d), A.Curva(i)
    a = math.radians(abre)
    m.ik("pierna_d", lambda t: np.asarray(cd(t), float) - np.array([0.0, 0.0, avance_px(nombre, t)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.asarray(ci(t), float) - np.array([0.0, 0.0, avance_px(nombre, t)]),
         (math.sin(a), 0.0, math.cos(a)))
    m.pies_mundo = (cd, ci, COMBATE.get(nombre, {}).get("avance", ()))


def _avance_total(nombre):
    av = COMBATE[nombre].get("avance", ())
    return sum(av[k + 2] for k in range(0, len(av), 3)) * PX


# ------------------------------------------------------------------ el hachazo y el reves

TAJO_A = (-0.55, 0.83, 0.0)         # el hachazo viene de arriba a la derecha
REVES_A = (0.96, -0.25, 0.0)        # el reves, de la izquierda y algo de abajo
FIN_TAJO = ((2.2, 19.6, 6.2), "tajo", 50.0, TAJO_A, (-0.6, -0.9, 0.1))
TORSO_FIN_TAJO = ((14.0, 14.0, 16.0), (13.0, 10.0, 9.0), 2.8, 1.3)
# los pies al acabar el hachazo (en el cuerpo): el izquierdo delante, una zancada larga
FIN_TAJO_D, FIN_TAJO_I = (-2.4, TOBILLO, -6.0), (1.9, TOBILLO, 5.4)


def dos_tajo():
    """El hachazo (1,6 s): sube el arma por encima del hombro derecho torciendo el cuerpo hasta que la cabeza del hacha queda
    detras (se ve venir: 0,62 s), la baja en diagonal hasta abajo a la izquierda con todo el cuerpo y un paso largo del pie
    izquierdo (corta de 0,70 a 0,86; se echa adelante 0,7 bloques), la deja seguir (la cabeza junto al suelo) y vuelve a la
    guardia (el pie derecho viene detras)."""
    L = 1.6
    nombre = "dos_tajo"
    m = Mov(nombre, L, bucle=False)
    T = _torso(m, [(0.00,) + V_TORSO,
                   (0.38, (-36.0, -14.0, -16.0), (1.0, 0.0, -5.0), 1.1, -0.9),
                   (0.62, (-44.0, -17.0, -21.0), (-1.0, -2.0, -8.0), 1.0, -1.2),
                   (0.72, (-20.0, -5.0, -5.0), (6.0, 4.0, 3.0), 1.8, 0.2),
                   (0.80, (6.0, 8.0, 10.0), (11.0, 8.0, 7.0), 2.5, 1.0),
                   (0.90,) + TORSO_FIN_TAJO,
                   (1.22, (2.0, 9.0, 9.0), (10.0, 7.0, 7.0), 2.1, 0.6),
                   (L,) + V_TORSO])
    _dos(m, T, [(0.00,) + GUARDIA,
                (0.38, (-4.0, 26.4, 0.4), "tajo", -128.0, TAJO_A, (-1.0, 0.3, -0.3)),
                (0.62, (-4.3, 27.6, -0.6), "tajo", -142.0, TAJO_A, (-1.0, 0.4, -0.4)),
                (0.70, (-3.4, 26.4, 3.6), "tajo", -72.0, TAJO_A, (-1.0, -0.1, -0.3)),
                (0.76, (-1.8, 23.4, 7.6), "tajo", -6.0, TAJO_A, (-0.8, -0.6, -0.1)),
                (0.84, (0.8, 20.8, 7.4), "tajo", 32.0, TAJO_A, (-0.6, -0.9, 0.0)),
                (0.90,) + FIN_TAJO,
                (1.22, (-0.6, 19.0, 6.8), (-0.1, 0.3, 0.95), (0.0, -0.95, 0.3), (-0.8, -0.6, -0.2)),
                (L,) + GUARDIA])
    av = _avance_total(nombre)
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    # (el derecho se arrastra detras del cuerpo mientras se lanza: de 0,66 a 0,9, casi sin levantarse; despues, a la guardia)
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(0.66, xd, zd), paso(0.66, 0.90, -2.4, zd, av + FIN_TAJO_D[2], 0.4),
                  quieto(1.24, -2.4, av + FIN_TAJO_D[2]), paso(1.24, 1.48, -2.4, av + FIN_TAJO_D[2], av + zd, 1.1),
                  quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.62, 1.8, zi), paso(0.62, 0.80, 1.9, zi, av + FIN_TAJO_I[2], 2.0),
                  quieto(1.3, 1.9, av + FIN_TAJO_I[2]), paso(1.3, 1.5, 1.9, av + FIN_TAJO_I[2], av + zi, 0.8),
                  quieto(L, xi, av + zi)))
    return m


def dos_reves():
    """El reves (1,3 s): el segundo de la tanda; de donde acaba el hachazo (abajo a la izquierda) lleva el arma atras a la
    izquierda y la pasa de lado a lado, algo de abajo arriba, hasta la derecha (corta de 0,32 a 0,50) con un paso adelante del pie
    derecho (se echa adelante 0,8 bloques) y vuelve a la guardia."""
    L = 1.3
    nombre = "dos_reves"
    m = Mov(nombre, L, bucle=False)
    T = _torso(m, [(0.00,) + TORSO_FIN_TAJO,
                   (0.20, (24.0, 17.0, 21.0), (10.0, 7.0, 6.0), 2.6, 1.0),
                   (0.36, (4.0, 4.0, 6.0), (7.0, 5.0, 4.0), 2.3, 1.0),
                   (0.48, (-26.0, -13.0, -17.0), (5.0, 2.0, 0.0), 2.0, 1.0),
                   (0.64, (-32.0, -15.0, -19.0), (4.0, 2.0, -1.0), 1.9, 0.8),
                   (0.96, (-22.0, 2.0, 2.0), (6.0, 4.0, 4.0), 1.7, 0.1),
                   (L,) + V_TORSO])
    _dos(m, T, [(0.00,) + FIN_TAJO,
                (0.20, (2.6, 19.2, 4.4), "tajo", -105.0, REVES_A, (-0.7, -0.6, -0.4)),
                (0.32, (1.0, 20.6, 7.6), "tajo", -48.0, REVES_A, (-0.7, -0.8, -0.2)),
                (0.40, (-1.6, 21.8, 8.6), "tajo", 2.0, REVES_A, (-0.6, -0.9, -0.1)),
                (0.48, (-4.2, 22.4, 6.8), "tajo", 52.0, REVES_A, (-0.9, -0.5, -0.2)),
                (0.64, (-5.0, 22.8, 4.4), "tajo", 76.0, REVES_A, (-1.0, -0.4, -0.3)),
                (L,) + GUARDIA])
    av = _avance_total(nombre)
    # (al empezar, la zancada del final del hachazo; el derecho pasa delante y despues los dos a la guardia)
    d0, i0 = FIN_TAJO_D, FIN_TAJO_I
    _pies(m, nombre,
          _cadena(quieto(0.0, d0[0], d0[2]), quieto(0.1, d0[0], d0[2]), paso(0.1, 0.40, -2.3, d0[2], av - 1.4, 2.0),
                  quieto(0.92, -2.3, av - 1.4), paso(0.92, 1.14, -2.3, av - 1.4, av + PIE_D[2], 0.9), quieto(L, PIE_D[0], av + PIE_D[2])),
          _cadena(quieto(0.0, i0[0], i0[2]), quieto(0.42, i0[0], i0[2]), paso(0.42, 0.70, 1.9, i0[2], av + PIE_I[2], 1.6),
                  quieto(L, PIE_I[0], av + PIE_I[2])))
    return m


# ------------------------------------------------------------------ el golpe del verdugo

VERTICAL = (0.0, 1.0, 0.0)


def _filo_abajo(h):
    """El filo perpendicular a la hoja `h` en su plano de delante (y-z), hacia abajo."""
    h = np.asarray(nrm(h), float)
    f = np.array([0.0, -h[2], h[1]]) if h[2] >= 0 else np.array([0.0, h[2], -h[1]])
    if f[1] > 0:
        f = -f
    return tuple(f / np.linalg.norm(f))


# clavada en el suelo (en los ejes del cuerpo): el mango hacia delante y abajo 55 grados y el filo abajo (el hacha muerde el
# suelo; la espada, mas estrecha, se queda a un pixel)
_H_CLAVA = nrm((0.0, -math.sin(math.radians(55)), math.cos(math.radians(55))))
CLAVADA = ((-0.5, 14.6, 8.6), _H_CLAVA, _filo_abajo(_H_CLAVA), (-0.85, -0.35, 0.3))
TORSO_CLAVA = ((-4.0, 4.0, 4.0), (16.0, 12.0, 10.0), 3.6, 1.0)


def dos_ejecucion():
    """El golpe del verdugo (2,3 s): sube el arma por encima de la cabeza con las dos manos, echandose atras (0,55 s), la aguanta
    arriba (se ve venir: hasta 0,95), la baja de arriba abajo con todo el cuerpo y un paso del pie izquierdo (corta de 0,98 a
    1,10; se echa adelante 0,5 bloques); se queda clavada en el suelo (de 1,09 a 1,78: el hueco para castigarle), tira de ella
    dos veces y la arranca, y vuelve a la guardia."""
    L = 2.3
    nombre = "dos_ejecucion"
    m = Mov(nombre, L, bucle=False)
    tirando = ((-6.0, 2.0, 2.0), (11.0, 8.0, 6.0), 3.0, 0.5)
    T = _torso(m, [(0.00,) + V_TORSO,
                   (0.30, (-8.0, -2.0, 0.0), (-2.0, -4.0, -8.0), 0.6, -0.8),
                   (0.55, (-6.0, 0.0, 2.0), (-6.0, -7.0, -12.0), 0.2, -1.2),
                   (0.95, (-6.0, 0.0, 2.0), (-7.0, -8.0, -13.0), 0.2, -1.3),
                   (1.00, (-4.0, 2.0, 2.0), (6.0, 6.0, 6.0), 2.0, 0.2),
                   (1.10,) + TORSO_CLAVA,
                   (1.45,) + TORSO_CLAVA,
                   (1.54,) + tirando,
                   (1.62,) + TORSO_CLAVA,
                   (1.70,) + tirando,
                   (1.80, (-8.0, 0.0, 0.0), (6.0, 4.0, 2.0), 2.4, 0.2),
                   (2.00, (-12.0, 4.0, 3.0), (5.0, 4.0, 5.0), 1.8, -0.1),
                   (L,) + V_TORSO])
    tira = HM._fija(CLAVADA, (0.0, 0.7, -0.5))
    _dos_cuerpo_y_pecho(m, T, [(0.00, "pecho") + GUARDIA,
                               (0.30, "pecho", (-1.6, 29.0, 2.0), "tajo", -125.0, VERTICAL, (-0.9, 0.2, 0.3)),
                               (0.55, "pecho", (-1.2, 31.4, 0.0), "tajo", -160.0, VERTICAL, (-0.9, 0.3, 0.2)),
                               (0.95, "pecho", (-1.2, 31.6, -0.4), "tajo", -164.0, VERTICAL, (-0.9, 0.3, 0.2)),
                               (1.00, "pecho", (-1.0, 29.0, 5.4), "tajo", -80.0, VERTICAL, (-0.9, 0.0, 0.2)),
                               (1.05, "pecho", (-0.8, 23.0, 9.4), "tajo", -8.0, VERTICAL, (-0.8, -0.5, 0.0)),
                               (1.10, "cuerpo") + CLAVADA,
                               (1.45, "cuerpo") + CLAVADA,
                               (1.54, "cuerpo") + tira,
                               (1.62, "cuerpo") + CLAVADA,
                               (1.70, "cuerpo") + tira,
                               (1.80, "pecho", (-0.8, 19.6, 7.6), "tajo", 10.0, VERTICAL, (-0.8, -0.6, 0.0)),
                               (2.00, "pecho", (-1.0, 19.6, 6.6), (-0.3, 0.6, 0.75), (0.0, -0.8, 0.6), (-0.9, -0.5, -0.2)),
                               (L, "pecho") + GUARDIA])
    av = _avance_total(nombre)
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    # (el izquierdo atras al levantar el arma y un paso largo con el golpe; el derecho se arrastra un poco detras)
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(0.96, xd, zd), paso(0.96, 1.10, -2.4, zd, zd + 3.0, 0.3), quieto(1.82, -2.4, zd + 3.0),
                  paso(1.82, 2.10, -2.4, zd + 3.0, av + zd, 1.0), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.3, xi, zi), paso(0.3, 0.55, 1.7, zi, zi - 1.0, 1.2), quieto(0.92, 1.7, zi - 1.0),
                  paso(0.92, 1.06, 1.9, zi - 1.0, av + zi + 2.2, 1.8), quieto(1.9, 1.9, av + zi + 2.2),
                  paso(1.9, 2.15, 1.9, av + zi + 2.2, av + zi, 0.8), quieto(L, xi, av + zi)))
    return m


# ------------------------------------------------------------------ el barrido

BARRE_A = (-1.0, 0.0, 0.0)          # de la derecha, de lado a lado
BARRE_ADELANTE = nrm((0.0, -0.24, 0.97))    # (el plano del barrido, algo inclinado: por delante, mas bajo)


def _barre(t, agarre, fi, codo):
    """Una clave del barrido en los ejes del cuerpo: el arma a `fi` grados en el plano del barrido."""
    h, f = P.tajo(fi, BARRE_A, BARRE_ADELANTE)
    return (t, "cuerpo", agarre, h, f, codo)


def dos_barrido():
    """El barrido (1,7 s): se agacha torciendose a la derecha con el arma atras a ese lado, baja, a la altura de las rodillas
    (0,58 s), y la pasa de lado a lado por delante (corta de 0,64 a 0,84; aparta) con un paso del pie izquierdo; el arma sigue
    hasta la izquierda y vuelve a la guardia."""
    L = 1.7
    nombre = "dos_barrido"
    m = Mov(nombre, L, bucle=False)
    T = _torso(m, [(0.00,) + V_TORSO,
                   (0.36, (-32.0, -14.0, -16.0), (14.0, 10.0, 8.0), 4.6, -0.6),
                   (0.58, (-38.0, -16.0, -18.0), (16.0, 11.0, 9.0), 5.0, -0.8),
                   (0.68, (-14.0, -4.0, -4.0), (16.0, 11.0, 8.0), 5.0, 0.4),
                   (0.76, (12.0, 8.0, 10.0), (15.0, 10.0, 8.0), 4.8, 0.9),
                   (0.88, (28.0, 13.0, 16.0), (14.0, 9.0, 7.0), 4.4, 1.0),
                   (1.20, (16.0, 9.0, 10.0), (10.0, 7.0, 6.0), 3.0, 0.5),
                   (L,) + V_TORSO])
    _dos_cuerpo_y_pecho(m, T, [(0.00, "pecho") + GUARDIA,
                               _barre(0.36, (-5.0, 12.4, 3.4), -128.0, (-0.9, -0.2, -0.4)),
                               _barre(0.58, (-5.4, 11.6, 2.2), -146.0, (-0.9, -0.1, -0.5)),
                               _barre(0.66, (-4.0, 11.0, 6.4), -84.0, (-0.9, -0.3, -0.2)),
                               _barre(0.74, (-0.6, 11.0, 8.6), -12.0, (-0.7, -0.6, 0.0)),
                               _barre(0.82, (2.8, 11.2, 7.4), 48.0, (-0.4, -0.8, 0.2)),
                               _barre(0.90, (4.4, 12.0, 4.6), 92.0, (-0.3, -0.8, 0.3)),
                               (1.20, "pecho", (2.0, 17.6, 6.0), (0.3, 0.55, 0.78), (0.0, -0.8, 0.6), (-0.7, -0.6, -0.1)),
                               (L, "pecho") + GUARDIA])
    av = _avance_total(nombre)
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(0.2, xd, zd), paso(0.2, 0.42, -3.0, zd, zd - 1.0, 1.0), quieto(0.62, -3.0, zd - 1.0),
                  paso(0.62, 0.86, -3.0, zd - 1.0, zd + 3.0, 0.3), quieto(1.0, -3.0, zd + 3.0),
                  paso(1.0, 1.3, -3.0, zd + 3.0, av + zd, 1.2), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.56, xi, zi), paso(0.56, 0.74, 2.6, zi, av + zi + 2.6, 1.8),
                  quieto(1.3, 2.6, av + zi + 2.6), paso(1.3, 1.52, 2.6, av + zi + 2.6, av + zi, 0.8), quieto(L, xi, av + zi)))
    return m


# ------------------------------------------------------------------ el arrastre (desde lejos)

# el arma arrastrando (en los ejes del cuerpo: no se levanta del suelo con el bote de los pasos): la de `verdugo_mov.dos_andar`,
# con el cuerpo echado hacia delante
ARR = VM.ARRASTRA
SUBE_A = (-0.6, -0.8, 0.0)          # de abajo a la derecha, hacia arriba a la izquierda


def dos_arrastre():
    """El arrastre (2,3 s; desde lejos): baja el arma hasta que la cabeza toca el suelo detras, a su derecha (0,3 s), y corre
    hacia el con cuatro zancadas pesadas arrastrandola (de 0,34 a 1,12 va por el suelo: saltan chispas; se echa adelante 3
    bloques), y con el ultimo paso la sube de abajo a la derecha hasta arriba a la izquierda (corta de 1,16 a 1,32); el arma
    sigue por encima de la cabeza y vuelve a la guardia."""
    L = 2.3
    nombre = "dos_arrastre"
    m = Mov(nombre, L, bucle=False)
    T = _torso(m, [(0.00,) + V_TORSO,
                   (0.28, (-12.0, -4.0, -4.0), (12.0, 8.0, 6.0), 2.4, 0.4),
                   (0.70, (-14.0, -4.0, -4.0), (16.0, 10.0, 7.0), 3.0, 0.8),
                   (1.12, (-30.0, -12.0, -14.0), (18.0, 12.0, 8.0), 4.0, 0.6),
                   (1.22, (-2.0, 2.0, 4.0), (6.0, 2.0, -2.0), 2.6, 1.0),
                   (1.32, (24.0, 12.0, 16.0), (-4.0, -6.0, -10.0), 1.4, 0.6),
                   (1.62, (16.0, 8.0, 10.0), (-2.0, -3.0, -6.0), 1.4, 0.3),
                   (L,) + V_TORSO])
    # (la mano, de la guardia a arrastrandola: la ARRASTRA de verdugo_mov, en los ejes del cuerpo; despues, por claves)
    arr = VM.al_cuerpo(VM.GUARDIA, VM.dos_guardia(), 0.0)
    _dos_cuerpo_y_pecho(m, T, [(0.00, "cuerpo") + arr,
                               (0.30, "cuerpo") + ARR,
                               (1.12, "cuerpo") + HM._fija(ARR, (0.0, 0.2, -0.4)),
                               (1.18, "pecho", (-5.4, 17.0, 4.0), "tajo", -70.0, SUBE_A, (-0.9, -0.4, -0.1)),
                               (1.25, "pecho", (-2.6, 22.0, 8.4), "tajo", 0.0, SUBE_A, (-0.7, -0.6, 0.1)),
                               (1.32, "pecho", (1.0, 27.6, 5.8), "tajo", 62.0, SUBE_A, (-0.5, -0.2, 0.6)),
                               (1.62, "pecho", (0.0, 28.2, 3.0), "tajo", 92.0, SUBE_A, (-0.6, 0.0, 0.5)),
                               (L, "pecho") + GUARDIA])
    av = _avance_total(nombre)
    # cuatro zancadas (del pie izquierdo, derecho, izquierdo y derecho) y la ultima, la del golpe, con el izquierdo
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    s = [avance_px(nombre, t) for t in (0.45, 0.65, 0.85, 1.05, 1.25)]
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(0.34, xd, zd), paso(0.40, 0.62, -2.3, zd, s[1] + 4.0, 2.6),
                  quieto(0.78, -2.3, s[1] + 4.0), paso(0.80, 1.02, -2.3, s[1] + 4.0, s[3] + 6.5, 2.6), quieto(1.5, -2.3, s[3] + 6.5),
                  paso(1.55, 1.85, -2.3, s[3] + 6.5, av + zd, 1.0), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.28, xi, zi), paso(0.30, 0.50, 1.9, zi, s[0] + 6.0, 2.6),
                  quieto(0.62, 1.9, s[0] + 6.0), paso(0.62, 0.84, 1.9, s[0] + 6.0, s[2] + 6.0, 2.6), quieto(1.0, 1.9, s[2] + 6.0),
                  paso(1.02, 1.22, 1.9, s[2] + 6.0, av + zi + 3.0, 2.0), quieto(1.8, 1.9, av + zi + 3.0),
                  paso(1.85, 2.1, 1.9, av + zi + 3.0, av + zi, 0.8), quieto(L, xi, av + zi)))
    return m


def _dos_cuerpo_y_pecho(m, torso, claves):
    """Como `_dos`, pero cada clave dice en que ejes va: ("cuerpo", agarre, hoja, filo, codo) —todo en los del cuerpo: lo que va
    por el suelo— o ("pecho", ...) —el agarre y el codo en los del pecho y lo demas como en `_dos`—. Se pasa todo a los del
    pecho con la pose de cada momento."""
    import hueco as H
    esq = H.esqueleto()
    # primero el cuerpo (ya puesto en m) para saber donde esta el pecho en cada clave
    out = []
    for k in claves:
        t = k[0]
        if k[1] == "cuerpo":
            W = esq.mundo(m.pose(t, esq))["pecho"]
            R, o = W[:3, :3], W[:3, 3]
            g, h, f, c = k[2], k[3], k[4], k[5]
            out.append((t, tuple(R.T @ (np.asarray(g, float) - o)), "pecho", tuple(R.T @ np.asarray(h, float)),
                        tuple(R.T @ np.asarray(f, float)), tuple(R.T @ np.asarray(c, float))))
        else:
            out.append((t,) + tuple(k[2:]))
    _dos(m, torso, out)


# ------------------------------------------------------------------ todas

def todas():
    return [dos_tajo(), dos_reves(), dos_ejecucion(), dos_barrido(), dos_arrastre()]


# ------------------------------------------------------------------ revisar sin el juego

# lo que corta cada arma (pixeles desde el agarre, como en combate/Armas.java)
ARMAS = {"hacha_verdugo": (7.4, 16.0), "espada_verdugo": (2.2, 16.0)}


def alcance_golpe(m, arma, n=25):
    """Hasta donde llega un golpe: la mayor distancia (de centro a centro, bloques) a la que lo que corta toca la caja del jugador
    (0,6 de ancho y 1,8 de alto, mas los 0,2 de Combate.HOJA por cada lado) si el otro no se mueve, con lo que se echa adelante;
    y cuando."""
    import hueco as H
    esq = H.esqueleto()
    d0, d1 = ARMAS[arma]
    comb = COMBATE[m.nombre]
    ct = comb["corta"]
    mejor = (-1.0, 0.0)
    rest = np.array([-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
    for t in np.linspace(ct[0], ct[1], n):
        mundo = esq.mundo(m.pose(float(t), esq))
        R = mundo["mano_d"][:3, :3]
        g = esq.punto(mundo, "mano_d", rest)
        adelante = avance_px(m.nombre, float(t)) / PX
        for s_ in np.linspace(d0, d1, 30):
            x, y, z = (g + R @ np.array([0.0, 0.0, s_])) / 16.0
            if abs(x) <= 0.5 and -0.2 <= y <= 2.0 and z + adelante + 0.5 > mejor[0]:
                mejor = (float(z + adelante + 0.5), float(t))
    return mejor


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
            obj = np.asarray(cv(t), float) - np.array([0.0, 0.0, AP.avance_px(av, t)])
            dd = float(np.linalg.norm(q - obj))
            if dd > peor.get(lado, (0.0, 0.0))[0]:
                peor[lado] = (round(dd, 2), round(t, 2))
    return peor


def alcances(solo=None):
    for m in todas():
        if solo and m.nombre not in solo:
            continue
        manos = {k: (round(v[0], 2), round(v[1], 2)) for k, v in VM.alcance(m).items()}
        print("%-14s manos %s  pies %s" % (m.nombre, manos, pies_falta(m)))
        for arma in ARMAS:
            d, t = alcance_golpe(m, arma)
            bajo = min(VM.puntas(m, arma, n=60), key=lambda x: x[1])
            print("    %-15s llega a %.2f (%.2f s); lo mas bajo %.1f (%.2f s)" % (arma, d, t, bajo[1], bajo[0]))


if __name__ == "__main__":
    if "--alcance" in sys.argv:
        alcances(sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None)
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 8
        arma = "espada_verdugo" if "--espada" in sys.argv else "hacha_verdugo"
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            VM.tira(m, carpeta, n=n, camaras=cams, arma=arma)
            print("vista", m.nombre, " le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in VM.alcance(m).items()},
                  "pies", pies_falta(m), " lo mas bajo:", min(y for _, y in VM.puntas(m, arma)))
