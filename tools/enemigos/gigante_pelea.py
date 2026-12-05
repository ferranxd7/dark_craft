"""La pelea del caballero gigante (parte 13h2): sus golpes con la alabarda, a dos manos, como los de los gigantes y los grandes
caballeros de Elden Ring: lentisimos de preparar (se ven venir desde lejos), con todo el peso del cuerpo detras de cada golpe y,
despues, el hueco para castigarle. Todo en los pixeles de su cuerpo (como en `gigante_mov.py`: en el juego va al doble); lo que
se echa adelante (`avance`), en bloques del mundo.

    dos_barrido     se tuerce a la derecha con la alabarda atras a ese lado (se ve venir) y la pasa de lado a lado por delante, a
                    la altura del pecho de un hombre, con un paso del pie izquierdo (el primero de la tanda; aparta)
    dos_reves       el segundo: de la izquierda la vuelve a pasar hasta la derecha, subiendo, con un paso del pie derecho
    dos_golpe       sube la alabarda por encima de la cabeza con las dos manos juntas, la aguanta arriba y la baja de arriba abajo
                    con todo el cuerpo: la hoja de hacha se clava en el suelo (el suelo tiembla); tira de ella y la arranca
    dos_estocada    desde lejos: la recoge junto a la cadera derecha, se agacha y se lanza con un paso larguisimo metiendo la
                    punta (el asta corre por la mano de delante)
    dos_pisoton     si se le mete debajo: levanta la rodilla izquierda y pisa con todo su peso (la onda alrededor del pie: aparta)

Como en `verdugo_pelea.py`: el cuerpo por claves desde su guardia (`_torso`, la de `gigante_mov.dos_guardia`) y la mano derecha
por claves con la izquierda en el asta (`_dos`: `DIST` mas arriba; en los barridos y el golpe de arriba abajo, las manos mas
juntas). Cada clave de la mano dice en que ejes va: ("pecho", agarre, hoja, filo, codo) —el agarre y el codo en los del pecho; la
hoja y el filo, en los del cuerpo, o ("tajo", fi, arriba): el golpe en su plano— o ("cuerpo", ...) —todo en los del cuerpo: lo que
tiene que ir por un sitio del mundo (el barrido a la altura del pecho de un hombre, la hoja clavada en el suelo)—. Los pies, por
claves en el mundo (`_pies`: con lo que se echa adelante restado). Lo que usa el juego de cada clip, en `COMBATE`; lo nuevo,
`pisotones` (cuando pisa con todo el peso, con que pie —0 el derecho, 1 el izquierdo— y lo fuerte; la onda, el polvo y el temblor).

    python3 tools/enemigos/gigante_pelea.py --vistas DIR [--solo dos_barrido,...] [--camaras lado,tres_cuartos,frente,arriba]
    python3 tools/enemigos/gigante_pelea.py --alcance [--solo ...]   (lo que le falta a cada mano y pie, hasta donde llega cada
                                                                      golpe, lo mas bajo de la alabarda y si se mete en el cuerpo)
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import aldeano_pelea as AP  # noqa: E402
import animar as A  # noqa: E402
import caballero as K  # noqa: E402
import gigante_mov as GM  # noqa: E402
import hueco as H  # noqa: E402
import hueco_mov as HM  # noqa: E402
import hueco_pelea as P  # noqa: E402
from movimientos import Mov  # noqa: E402

TOBILLO = HM.TOBILLO_Y
ESCALA = GM.ESCALA
PX = HM.PX_BLOQUE / ESCALA          # pixeles de su cuerpo por bloque del mundo (8)
nrm, orto = GM.nrm, GM.orto
paso, quieto, _cadena = AP.paso, AP.quieto, AP._cadena

# lo que usa el juego de cada clip (segundos; `avance` en bloques del mundo): `corta`, `avance`, `combo`, `hiper`, `suelo` (cuando
# la hoja da contra el suelo y cuando la arranca) y `pisotones` (cuando pisa con todo el peso, con que pie y lo fuerte)
COMBATE = {
    "dos_barrido": {"corta": (0.90, 1.16), "avance": (0.84, 1.14, 0.6), "combo": (1.24, 1.30), "hiper": (0.35, 1.16)},
    "dos_reves": {"corta": (0.36, 0.62), "avance": (0.30, 0.62, 0.7), "hiper": (0.1, 0.62)},
    "dos_golpe": {"corta": (1.06, 1.20), "avance": (1.0, 1.18, 0.6), "hiper": (0.3, 1.2), "suelo": (1.19, 2.02)},
    "dos_estocada": {"corta": (0.80, 0.96), "avance": (0.66, 0.94, 2.4), "hiper": (0.3, 0.96)},
    "dos_pisoton": {"corta": (0.80, 0.92), "hiper": (0.2, 0.92), "pisotones": (0.82, 1.0, 1.0)},
}

# ------------------------------------------------------------------ la guardia (la de gigante_mov.dos_guardia)

G_TORSO = (GM.GG_GIROS, GM.GG_INC, -GM.GG_CADERA[1], GM.GG_CADERA[2])
SG0, SI0 = sum(GM.GG_GIROS), sum(GM.GG_INC)
GUARDIA = ("pecho!",) + tuple(GM.Q_GUARDIA)                       # la mano derecha (todo ya en los ejes del pecho)
ALTA = ("pecho!",) + tuple(GM.Q_ALTA)
PIE_D, PIE_I = GM.GG_PIE_D, GM.GG_PIE_I


# ------------------------------------------------------------------ ayudas

def _torso(m, claves):
    """El cuerpo por claves (t, (giro de la cadera, de la cintura, del pecho), (inclinacion de cada uno), lo que baja la cadera,
    lo que va adelante); el cuello y la cabeza deshacen lo que se tuerce y se inclina desde la guardia (miran al enemigo)."""
    cu, ca = GM.GG_CUELLO, GM.GG_CABEZA
    m.giro("cadera", *[(t, (inc[0], g[0], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("cintura", *[(t, (inc[1], g[1], 0.0)) for t, g, inc, _, _ in claves])
    m.giro("pecho", *[(t, (inc[2], g[2], 0.0)) for t, g, inc, _, _ in claves])
    m.mover("cadera", *[(t, (0.0, -baja, adelante)) for t, _, _, baja, adelante in claves])
    m.giro("cuello", *[(t, (cu[0] - (sum(inc) - SI0) * 0.35, cu[1] - (sum(g) - SG0) * 0.4, cu[2]))
                       for t, g, inc, _, _ in claves])
    m.giro("cabeza", *[(t, (ca[0] - (sum(inc) - SI0) * 0.65, ca[1] - (sum(g) - SG0) * 0.6, ca[2]))
                       for t, g, inc, _, _ in claves])
    return claves


def _hoja_filo(k):
    """La hoja y el filo de una clave (en los ejes del cuerpo): ("tajo", fi, arriba[, adelante]) o (hoja, filo)."""
    if k[0] == "tajo":
        return P.tajo(k[1], k[2], *(k[3:4] or ()))
    h = nrm(k[0])
    return h, orto(h, k[1])


def _dos(m, claves, dist=GM.DIST):
    """Las dos manos en el asta (la derecha por claves; la izquierda, `dist` mas arriba: un numero o claves (t, numero)).
    Cada clave: (t, "pecho", agarre, hoja, filo, codo) o (t, "pecho", agarre, "tajo", fi, arriba[, adelante], codo) (el agarre y el codo en
    los ejes del pecho; la hoja y el filo, en los del cuerpo), (t, "pecho!", ...) (todo ya en los del pecho: las posturas de
    `gigante_mov`) o (t, "cuerpo", ...) (todo en los del cuerpo). Se pasa todo a los del pecho con la pose de cada momento (el
    cuerpo ya puesto en m)."""
    esq = K.esqueleto()
    out = []
    for k in claves:
        t, marco, g = k[0], k[1], k[2]
        if marco == "pecho!":
            out.append((t, g, k[3], k[4], k[5]))
            continue
        if k[3] == "tajo":
            # (t, marco, agarre, "tajo", fi, arriba[, adelante], codo)
            h, f = _hoja_filo(k[3:-1])
            c = k[-1]
        else:
            h, f = _hoja_filo(k[3:5])
            c = k[5]
        W = esq.mundo(m.pose(t, esq))["pecho"]
        R, o = W[:3, :3], W[:3, 3]
        if marco == "cuerpo":
            g = tuple(R.T @ (np.asarray(g, float) - o))
            c = tuple(R.T @ np.asarray(c, float))
        out.append((t, g, tuple(R.T @ np.asarray(h, float)), tuple(R.T @ np.asarray(f, float)), c))
    GM._mano_pecho(m, "d", out)
    m.dos_manos(dist=dist, hombros=GM.HOMBROS)


def avance_px(nombre, t):
    """Lo que se ha echado adelante el cuerpo a los t segundos (pixeles de su cuerpo; los tramos del `avance`, en linea recta
    como en el juego)."""
    av = COMBATE.get(nombre, {}).get("avance", ())
    s = 0.0
    for k in range(0, len(av), 3):
        t0, t1, b = av[k:k + 3]
        s += b * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    return s * PX


def _avance_total(nombre):
    av = COMBATE[nombre].get("avance", ())
    return sum(av[k + 2] for k in range(0, len(av), 3)) * PX


def _pies(m, nombre, d, i, abre=14.0):
    """Los pies por claves (t, (x, y, z)) en el mundo (z: desde donde estaba el cuerpo al empezar): se les resta lo que se ha
    echado adelante el cuerpo (asi el pie apoyado se queda quieto en el suelo)."""
    cd, ci = A.Curva(d), A.Curva(i)
    a = math.radians(abre)
    m.ik("pierna_d", lambda t: np.asarray(cd(t), float) - np.array([0.0, 0.0, avance_px(nombre, t)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.asarray(ci(t), float) - np.array([0.0, 0.0, avance_px(nombre, t)]),
         (math.sin(a), 0.0, math.cos(a)))
    m.pies_mundo = (cd, ci, nombre)


def _giros(total, inc=(10.0, 7.0, 5.0)):
    """Lo que se tuerce el cuerpo repartido entre la cadera, la cintura y el pecho."""
    return (total * 0.45, total * 0.25, total * 0.30), inc


def _barre(t, fi, th, r, y, inclina, codo=None):
    """Una clave del barrido (en los ejes del cuerpo): la alabarda a `fi` grados del frente (+, a la izquierda) e `inclina`
    grados hacia abajo (la cabeza mas baja que las manos), con el agarre a `r` del eje del cuerpo a `th` grados y a `y` de alto;
    el filo (la hoja de hacha) hacia donde va el golpe (de derecha a izquierda: hacia +fi)."""
    a, b = math.radians(fi), math.radians(inclina)
    h = (math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b))
    f = (math.cos(a), 0.0, -math.sin(a))
    g = (r * math.sin(math.radians(th)), y, r * math.cos(math.radians(th)))
    c = codo or (math.sin(math.radians(th - 70)), -0.75, math.cos(math.radians(th - 70)))
    return (t, "cuerpo", g, h, f, c)


def _vuelve(t, fi, th, r, y, inclina, codo=None):
    """Como `_barre`, pero el golpe va de izquierda a derecha (el reves): el filo sigue como al acabar el barrido (por delante va
    el pico de atras)."""
    a, b = math.radians(fi), math.radians(inclina)
    h = (math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b))
    f = (math.cos(a), 0.0, -math.sin(a))
    g = (r * math.sin(math.radians(th)), y, r * math.cos(math.radians(th)))
    c = codo or (math.sin(math.radians(th - 60)), -0.75, math.cos(math.radians(th - 60)))
    return (t, "cuerpo", g, h, f, c)


# ------------------------------------------------------------------ el barrido y el reves

def dos_barrido():
    """El barrido (2,2 s): se tuerce a la derecha agachandose, con la alabarda atras a ese lado y la cabeza alta (0,62 s), la
    aguanta (se ve venir: hasta 0,82) y la pasa de lado a lado por delante con todo el cuerpo, a la altura del pecho de un hombre
    (corta de 0,90 a 1,16; un paso del pie izquierdo: se echa adelante 0,6 bloques); la alabarda sigue hasta la izquierda y vuelve
    a la guardia."""
    L = 2.2
    nombre = "dos_barrido"
    m = Mov(nombre, L, bucle=False)
    _torso(m, [(0.00,) + G_TORSO,
               (0.24,) + _giros(-24.0, (0.0, 0.0, -1.0)) + (1.4, -0.3),
               (0.44,) + _giros(-66.0, (8.0, 6.0, 4.0)) + (3.0, -0.7),
               (0.62,) + _giros(-78.0, (10.0, 7.0, 4.0)) + (3.4, -0.8),
               (0.82,) + _giros(-82.0, (10.0, 7.0, 4.0)) + (3.6, -0.9),
               (0.92,) + _giros(-50.0, (11.0, 8.0, 5.0)) + (3.8, -0.2),
               (1.00,) + _giros(-12.0, (12.0, 8.0, 5.0)) + (3.8, 0.4),
               (1.08,) + _giros(24.0, (11.0, 7.0, 5.0)) + (3.6, 0.6),
               (1.18,) + _giros(48.0, (10.0, 6.0, 4.0)) + (3.4, 0.6),
               (1.30,) + _giros(54.0, (9.0, 6.0, 4.0)) + (3.2, 0.5),
               (1.44,) + _giros(40.0, (2.0, 1.0, 0.0)) + (2.2, 0.3),
               (1.60,) + _giros(-6.0, (0.0, 0.0, -1.0)) + (1.6, 0.1),
               (1.78,) + _giros(-40.0, (2.0, 1.0, 1.0)) + (1.8, 0.0),
               (1.98,) + _giros(-38.0, (5.0, 3.0, 4.0)) + (2.0, 0.0),
               (L,) + G_TORSO])
    # (de la guardia al barrido y del barrido a la guardia, el asta pasa de un lado del cuerpo al otro: lo hace de pie delante de
    # la cara, con las manos altas, asi ni la cabeza de la alabarda ni el regaton atraviesan el cuerpo)
    _dos(m, [(0.00,) + GUARDIA,
             _barre(0.24, 0.0, -20.0, 5.8, 27.5, -85.0),
             _barre(0.44, -110.0, -40.0, 5.2, 20.0, -35.0),
             _barre(0.62, -118.0, -38.0, 4.6, 15.6, -10.0),
             _barre(0.82, -124.0, -40.0, 4.4, 15.4, -10.0),
             _barre(0.92, -84.0, -12.0, 4.6, 14.6, 4.0),
             _barre(0.98, -40.0, 18.0, 4.8, 14.0, 12.0),
             _barre(1.04, 0.0, 46.0, 4.8, 13.8, 14.0),
             _barre(1.10, 40.0, 82.0, 4.6, 13.8, 12.0),
             _barre(1.18, 62.0, 112.0, 4.2, 14.2, 8.0),
             _barre(1.30, 70.0, 128.0, 4.0, 14.6, 4.0),
             _barre(1.44, 70.0, 95.0, 5.2, 24.0, -88.0),
             _barre(1.60, 0.0, 10.0, 5.8, 27.0, -88.0),
             _barre(1.78, 0.0, -85.0, 4.9, 24.0, -85.0),
             _barre(1.98, 0.0, -82.0, 4.6, 18.0, -20.0),
             (L,) + GUARDIA],
        dist=[(0.0, GM.DIST), (0.24, -2.6), (0.5, -4.0), (1.32, -4.0), (1.44, -2.6), (1.80, -2.6), (2.0, GM.DIST), (L, GM.DIST)])
    av = _avance_total(nombre)
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(0.84, xd, zd), paso(0.90, 1.12, -2.4, zd, av + zd + 0.8, 0.6),
                  quieto(1.7, -2.4, av + zd + 0.8), paso(1.7, 1.98, -2.4, av + zd + 0.8, av + zd, 1.0), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.3, xi, zi), paso(0.3, 0.55, 1.8, zi, zi - 1.6, 1.4), quieto(0.84, 1.8, zi - 1.6),
                  paso(0.84, 1.04, 3.0, zi - 1.6, av + zi + 2.4, 2.4), quieto(1.8, 3.0, av + zi + 2.4),
                  paso(1.8, 2.04, 2.4, av + zi + 2.4, av + zi, 1.0), quieto(L, xi, av + zi)))
    return m


def dos_reves():
    """El reves (1,7 s): el segundo de la tanda; de donde acaba el barrido (la alabarda a la izquierda) la recoge por delante y
    la vuelve a pasar de izquierda a derecha subiendo (corta de 0,36 a 0,62; por delante va el pico) con un paso del pie derecho
    (se echa adelante 0,7 bloques), y vuelve a la guardia."""
    L = 1.7
    nombre = "dos_reves"
    m = Mov(nombre, L, bucle=False)
    _torso(m, [(0.00,) + _giros(54.0, (9.0, 6.0, 4.0)) + (3.2, 0.5),
               (0.18,) + _giros(62.0, (10.0, 7.0, 4.0)) + (3.6, 0.2),
               (0.36,) + _giros(40.0, (11.0, 7.0, 5.0)) + (3.8, 0.6),
               (0.44,) + _giros(14.0, (11.0, 7.0, 5.0)) + (3.8, 0.8),
               (0.52,) + _giros(-14.0, (10.0, 6.0, 4.0)) + (3.6, 0.9),
               (0.62,) + _giros(-40.0, (8.0, 5.0, 3.0)) + (3.2, 0.9),
               (0.74,) + _giros(-52.0, (8.0, 5.0, 3.0)) + (3.0, 0.7),
               (0.82,) + _giros(-44.0, (4.0, 3.0, 2.0)) + (2.4, 0.5),
               (0.92,) + _giros(-30.0, (2.0, 1.0, 0.0)) + (1.8, 0.4),
               (1.08,) + _giros(-40.0, (2.0, 1.0, 1.0)) + (1.8, 0.2),
               (1.30,) + _giros(-38.0, (5.0, 3.0, 4.0)) + (2.0, 0.1),
               (L,) + G_TORSO])
    _dos(m, [_barre(0.00, 70.0, 128.0, 4.0, 14.6, 4.0),
             _vuelve(0.18, 84.0, 144.0, 4.0, 15.0, 0.0),
             _vuelve(0.36, 52.0, 112.0, 4.4, 14.6, 6.0),
             _vuelve(0.44, 14.0, 74.0, 4.8, 14.4, 8.0),
             _vuelve(0.52, -24.0, 36.0, 4.8, 14.8, 4.0),
             _vuelve(0.62, -58.0, 2.0, 5.2, 15.8, -6.0),
             _vuelve(0.74, -72.0, -12.0, 5.4, 16.8, -14.0),
             _vuelve(0.82, -76.0, -14.0, 6.4, 22.0, -42.0),
             _vuelve(0.92, -60.0, -22.0, 6.4, 26.5, -86.0),
             _vuelve(1.08, 0.0, -85.0, 5.0, 26.0, -86.0),
             _vuelve(1.30, 0.0, -82.0, 4.6, 18.0, -20.0),
             (L,) + GUARDIA],
        dist=[(0.0, -4.0), (0.76, -4.0), (0.92, -2.6), (1.12, -2.6), (1.36, GM.DIST), (L, GM.DIST)])
    av = _avance_total(nombre)
    # (al empezar, los pies del final del barrido; el derecho pasa delante y despues los dos a la guardia)
    d0 = (-2.4, TOBILLO, PIE_D[2] + 0.8)
    i0 = (3.0, TOBILLO, PIE_I[2] + 2.4)
    _pies(m, nombre,
          _cadena(quieto(0.0, d0[0], d0[2]), quieto(0.2, d0[0], d0[2]), paso(0.26, 0.56, -2.6, d0[2], av + 2.0, 2.2),
                  quieto(1.0, -2.6, av + 2.0), paso(1.0, 1.3, -2.4, av + 2.0, av + PIE_D[2], 1.0), quieto(L, PIE_D[0], av + PIE_D[2])),
          _cadena(quieto(0.0, i0[0], i0[2]), quieto(0.5, i0[0], i0[2]), paso(0.5, 0.78, 2.4, i0[2], av + PIE_I[2], 1.4),
                  quieto(L, PIE_I[0], av + PIE_I[2])))
    return m


# ------------------------------------------------------------------ el golpe de arriba abajo

VERTICAL = (0.0, 1.0, 0.0)


def _filo_abajo(h):
    """El filo perpendicular a la hoja `h` en su plano de delante (y-z), hacia abajo."""
    h = np.asarray(nrm(h), float)
    f = np.array([0.0, -h[2], h[1]]) if h[2] >= 0 else np.array([0.0, h[2], -h[1]])
    if f[1] > 0:
        f = -f
    return tuple(f / np.linalg.norm(f))


# clavada en el suelo (en los ejes del cuerpo): el asta hacia delante y abajo y la hoja de hacha abajo (muerde el suelo)
# (el asta va hacia atras por fuera de la cadera derecha: el regaton, que sale 15 pixeles por detras de la mano, no se mete en el
# cuerpo inclinado encima)
_H_CLAVA = nrm((0.16, -0.57, 0.81))
CLAVADA = ((-4.0, 12.0, 9.0), _H_CLAVA, orto(_H_CLAVA, (0.0, -0.82, -0.57)), (-0.85, -0.35, 0.3))
# la bajada, en un plano algo abierto: el regaton pasa por fuera del muslo derecho
BAJA = nrm((0.18, 0.0, 1.0))
TORSO_CLAVA = ((-6.0, 2.0, 2.0), (22.0, 16.0, 12.0), 5.4, 1.4)


def dos_golpe():
    """El golpe de arriba abajo (2,5 s): sube la alabarda por encima de la cabeza juntando las manos, echandose atras (0,55 s),
    la aguanta arriba (se ve venir: hasta 0,95), la baja con todo el cuerpo y un paso del pie izquierdo (corta de 1,06 a 1,20; se
    echa adelante 0,6 bloques): la hoja de hacha se clava en el suelo (de 1,19 a 2,02: el hueco para castigarle; el suelo
    tiembla), tira de ella dos veces y la arranca, y vuelve a la guardia."""
    L = 2.5
    nombre = "dos_golpe"
    m = Mov(nombre, L, bucle=False)
    tirando = ((-8.0, 1.0, 1.0), (16.0, 12.0, 8.0), 4.6, 0.9)
    _torso(m, [(0.00,) + G_TORSO,
               (0.32, (-10.0, -3.0, 0.0), (-1.0, -3.0, -6.0), 1.0, -0.6),
               (0.55, (-8.0, -1.0, 2.0), (-5.0, -6.0, -10.0), 0.6, -1.0),
               (0.95, (-8.0, -1.0, 2.0), (-6.0, -7.0, -11.0), 0.6, -1.1),
               (1.06, (-6.0, 1.0, 2.0), (8.0, 6.0, 6.0), 2.6, 0.2),
               (1.19,) + TORSO_CLAVA,
               (1.55,) + TORSO_CLAVA,
               (1.66,) + tirando,
               (1.78,) + TORSO_CLAVA,
               (1.90,) + tirando,
               (2.04, (-10.0, 0.0, 0.0), (8.0, 5.0, 3.0), 3.0, 0.3),
               (2.24, (-16.0, -6.0, -4.0), (6.0, 4.0, 5.0), 2.4, 0.0),
               (L,) + G_TORSO])
    tira = HM._fija(CLAVADA, (0.0, 0.8, -0.6))
    _dos(m, [(0.00,) + GUARDIA,
             (0.32, "pecho", (-3.0, 27.0, 3.4), "tajo", -100.0, VERTICAL, BAJA, (-0.9, 0.0, 0.3)),
             (0.55, "pecho", (-4.2, 30.0, 0.8), "tajo", -150.0, VERTICAL, BAJA, (-0.9, 0.3, 0.2)),
             (0.95, "pecho", (-4.2, 30.4, 0.4), "tajo", -156.0, VERTICAL, BAJA, (-0.9, 0.3, 0.2)),
             (1.04, "pecho", (-2.8, 29.0, 5.6), "tajo", -82.0, VERTICAL, BAJA, (-0.9, 0.0, 0.2)),
             (1.12, "pecho", (-3.0, 23.4, 9.4), "tajo", -18.0, VERTICAL, BAJA, (-0.8, -0.5, 0.0)),
             (1.19, "cuerpo") + CLAVADA,
             (1.55, "cuerpo") + CLAVADA,
             (1.66, "cuerpo") + tira,
             (1.78, "cuerpo") + CLAVADA,
             (1.90, "cuerpo") + tira,
             (2.04, "pecho", (-2.8, 19.8, 6.8), "tajo", 8.0, VERTICAL, BAJA, (-0.8, -0.6, 0.0)),
             (2.24, "pecho", (-1.6, 19.0, 5.4), (0.1, 0.3, 0.95), (-1.0, -0.2, 0.0), (-0.9, -0.5, -0.3)),
             (L,) + GUARDIA],
        dist=[(0.0, GM.DIST), (0.4, -2.6), (2.04, -2.6), (2.3, GM.DIST), (L, GM.DIST)])
    av = _avance_total(nombre)
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    # (el izquierdo atras al subir la alabarda y un paso largo con el golpe; el derecho se arrastra un poco detras)
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(1.0, xd, zd), paso(1.0, 1.18, -2.4, zd, zd + 2.4, 0.3), quieto(2.06, -2.4, zd + 2.4),
                  paso(2.06, 2.32, -2.4, zd + 2.4, av + zd, 1.0), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.3, xi, zi), paso(0.3, 0.55, 2.0, zi, zi - 1.4, 1.3), quieto(0.96, 2.0, zi - 1.4),
                  paso(0.96, 1.14, 2.2, zi - 1.4, av + zi + 2.6, 2.0), quieto(2.1, 2.2, av + zi + 2.6),
                  paso(2.1, 2.36, 2.4, av + zi + 2.6, av + zi, 0.8), quieto(L, xi, av + zi)))
    return m


# ------------------------------------------------------------------ la estocada (desde lejos)

def dos_estocada():
    """La estocada (2,1 s; desde lejos): recoge la alabarda junto a la cadera derecha con la punta al frente y se agacha
    torciendose (0,62 s), se lanza con un paso larguisimo del pie izquierdo metiendo la punta a la altura del pecho de un hombre
    (corta de 0,80 a 0,96; se echa adelante 2,4 bloques; el asta corre por la mano de delante) y vuelve a la guardia."""
    L = 2.1
    nombre = "dos_estocada"
    m = Mov(nombre, L, bucle=False)
    _torso(m, [(0.00,) + G_TORSO,
               (0.40, (-30.0, -14.0, -12.0), (12.0, 8.0, 6.0), 3.8, -1.0),
               (0.62, (-34.0, -16.0, -14.0), (13.0, 9.0, 6.0), 4.2, -1.3),
               (0.80, (-16.0, -6.0, -2.0), (15.0, 9.0, 6.0), 4.4, 1.0),
               (0.94, (-6.0, 0.0, 4.0), (17.0, 10.0, 7.0), 4.6, 2.0),
               (1.30, (-8.0, -2.0, 2.0), (14.0, 8.0, 6.0), 4.0, 1.4),
               (1.70, (-16.0, -8.0, -4.0), (9.0, 6.0, 6.0), 2.8, 0.4),
               (L,) + G_TORSO])
    adelante = nrm((0.04, -0.22, 0.97))
    al_lado = (-1.0, 0.0, 0.05)
    _dos(m, [(0.00,) + GUARDIA,
             (0.40, "cuerpo", (-4.6, 14.8, -1.6), adelante, al_lado, (-0.7, -0.6, -0.4)),
             (0.62, "cuerpo", (-4.8, 14.6, -2.2), adelante, al_lado, (-0.7, -0.6, -0.4)),
             (0.80, "cuerpo", (-4.2, 15.4, 2.6), adelante, al_lado, (-0.7, -0.6, -0.2)),
             (0.92, "cuerpo", (-4.0, 15.8, 8.0), adelante, al_lado, (-0.6, -0.8, 0.0)),
             (1.20, "cuerpo", (-4.0, 15.8, 7.6), adelante, al_lado, (-0.6, -0.8, 0.0)),
             (1.62, "cuerpo", (-4.2, 15.6, 3.6), adelante, al_lado, (-0.8, -0.6, -0.2)),
             (L,) + GUARDIA],
        dist=[(0.0, GM.DIST), (0.62, -9.0), (0.80, -6.0), (0.92, -2.4), (1.2, -2.4), (1.7, GM.DIST), (L, GM.DIST)])
    av = _avance_total(nombre)
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(0.4, xd, zd), paso(0.4, 0.6, -2.6, zd, zd - 1.2, 1.0), quieto(0.70, -2.6, zd - 1.2),
                  paso(0.70, 0.98, -2.6, zd - 1.2, av * 0.8 + zd, 0.5), quieto(1.6, -2.6, av * 0.8 + zd),
                  paso(1.6, 1.86, -2.4, av * 0.8 + zd, av + zd, 1.2), quieto(L, xd, av + zd)),
          _cadena(quieto(0.0, xi, zi), quieto(0.66, xi, zi), paso(0.66, 0.88, 2.2, zi, av + zi + 3.4, 2.8),
                  quieto(1.5, 2.2, av + zi + 3.4), paso(1.5, 1.76, 2.4, av + zi + 3.4, av + zi, 1.0), quieto(L, xi, av + zi)))
    return m


# ------------------------------------------------------------------ el pisoton

def dos_pisoton():
    """El pisoton (1,9 s; si se le mete debajo): sube la alabarda delante del pecho y levanta la rodilla izquierda todo lo que
    puede echandose atras (0,62 s) y pisa con todo su peso (a los 0,82: la onda alrededor del pie aparta y hace dano; el polvo y
    el temblor), se queda agachado y vuelve a la guardia."""
    L = 1.9
    nombre = "dos_pisoton"
    m = Mov(nombre, L, bucle=False)
    _torso(m, [(0.00,) + G_TORSO,
               (0.40, (-12.0, -6.0, -2.0), (-4.0, -4.0, -4.0), 0.6, -0.6),
               (0.64, (-10.0, -5.0, -2.0), (-7.0, -5.0, -6.0), 0.2, -0.9),
               (0.76, (-14.0, -6.0, -4.0), (8.0, 6.0, 6.0), 2.4, 0.2),
               (0.84, (-18.0, -8.0, -5.0), (16.0, 10.0, 8.0), 5.0, 0.8),
               (1.10, (-18.0, -8.0, -5.0), (14.0, 9.0, 7.0), 4.4, 0.6),
               (1.50, (-19.0, -9.0, -5.0), (8.0, 5.0, 6.0), 2.6, 0.2),
               (L,) + G_TORSO])
    _dos(m, [(0.00,) + GUARDIA,
             (0.40, "pecho", (-2.8, 19.6, 3.6), (0.05, 0.3, 0.95), (-1.0, 0.0, 0.05), (-1.0, -0.5, -0.4)),
             (0.64, "pecho", (-2.8, 19.8, 3.4), (0.05, 0.34, 0.94), (-1.0, 0.0, 0.05), (-1.0, -0.5, -0.4)),
             (0.84, "pecho", (-2.4, 18.4, 4.8), (0.06, -0.1, 0.99), (-1.0, -0.3, 0.0), (-1.0, -0.5, -0.4)),
             (1.10, "pecho", (-2.4, 18.2, 4.6), (0.06, -0.15, 0.99), (-1.0, -0.3, 0.0), (-1.0, -0.5, -0.4)),
             (L,) + GUARDIA])
    xd, zd = PIE_D[0], PIE_D[2]
    xi, zi = PIE_I[0], PIE_I[2]
    _pies(m, nombre,
          _cadena(quieto(0.0, xd, zd), quieto(L, xd, zd)),
          [(0.0, (xi, TOBILLO, zi)), (0.24, (xi, TOBILLO, zi)), (0.44, (2.4, TOBILLO + 5.4, zi + 1.0)),
           (0.64, (2.5, TOBILLO + 8.6, zi + 2.0)), (0.74, (2.6, TOBILLO + 5.0, zi + 2.6)), (0.82, (2.6, TOBILLO, zi + 2.8)),
           (1.40, (2.6, TOBILLO, zi + 2.8)), (1.58, (2.5, TOBILLO + 1.0, zi + 1.4)), (1.76, (xi, TOBILLO, zi)), (L, (xi, TOBILLO, zi))])
    return m


# ------------------------------------------------------------------ todas

def todas():
    return [dos_barrido(), dos_reves(), dos_golpe(), dos_estocada(), dos_pisoton()]


# ------------------------------------------------------------------ revisar sin el juego

HOJA = (10.0, 22.2)                 # lo que corta la alabarda (pixeles desde el agarre, como en combate/Armas.java)
PIE_ONDA = 1.9                      # lo que alcanza la onda del pisoton alrededor del pie (bloques; en el juego, la caja de quien lo
#                                     recibe se ensancha eso: CaballeroGigante.ONDA)


def _rest_d():
    return np.array([-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])


def alcance_golpe(m, n=25):
    """Hasta donde llega un golpe: la mayor distancia (de centro a centro, bloques del mundo) a la que lo que corta toca la caja
    del jugador (0,6 de ancho y 1,8 de alto, mas los 0,2 de Combate.HOJA por cada lado) si el otro no se mueve, con lo que se
    echa adelante; y cuando. En el pisoton, la onda alrededor del pie."""
    esq = K.esqueleto()
    comb = COMBATE[m.nombre]
    ct = comb["corta"]
    mejor = (-1.0, 0.0)
    rest = _rest_d()
    for t in np.linspace(ct[0], ct[1], n):
        mundo = esq.mundo(m.pose(float(t), esq))
        adelante = avance_px(m.nombre, float(t)) / PX
        if "pisotones" in comb:
            q = esq.punto(mundo, "pie_i", np.array([1.8, 1.35, 1.0])) * ESCALA / 16.0
            d = q[2] + adelante + PIE_ONDA + 0.3
            if d > mejor[0]:
                mejor = (float(d), float(t))
            continue
        R = mundo["mano_d"][:3, :3]
        g = esq.punto(mundo, "mano_d", rest)
        for s_ in np.linspace(HOJA[0], HOJA[1], 30):
            x, y, z = (g + R @ np.array([0.0, 0.0, s_])) * ESCALA / 16.0
            if abs(x) <= 0.5 and -0.2 <= y <= 2.0 and z + adelante + 0.5 > mejor[0]:
                mejor = (float(z + adelante + 0.5), float(t))
    return mejor


def barrido_ancho(m, n=40):
    """De que angulo a que angulo pasa la hoja por delante a la altura del jugador (grados; 0 delante, + a la izquierda) y a que
    distancia (bloques), en lo que corta: lo que barre."""
    esq = K.esqueleto()
    ct = COMBATE[m.nombre]["corta"]
    angs = []
    rest = _rest_d()
    for t in np.linspace(ct[0], ct[1], n):
        mundo = esq.mundo(m.pose(float(t), esq))
        R = mundo["mano_d"][:3, :3]
        g = esq.punto(mundo, "mano_d", rest)
        p = (g + R @ np.array([0.0, 0.0, 16.0])) * ESCALA / 16.0
        angs.append((round(float(math.degrees(math.atan2(p[0], p[2]))), 0), round(float(p[1]), 2),
                     round(float(math.hypot(p[0], p[2])), 2)))
    return angs[0], angs[len(angs) // 2], angs[-1]


def pies_falta(m, n=40):
    """Lo que le falta a cada pie para llegar a donde se pide (pixeles; lo peor y cuando): la pierna no llega."""
    esq = K.esqueleto()
    cd, ci, nombre = m.pies_mundo
    peor = {}
    for k in range(n + 1):
        t = m.largo * k / n
        mundo = esq.mundo(m.pose(t, esq))
        for lado, cv in (("d", cd), ("i", ci)):
            s = -1.0 if lado == "d" else 1.0
            q = esq.punto(mundo, "pie_" + lado, np.array([s * 1.8, 1.35, -0.25]))
            obj = np.asarray(cv(t), float) - np.array([0.0, 0.0, avance_px(nombre, t)])
            dd = float(np.linalg.norm(q - obj))
            if dd > peor.get(lado, (0.0, 0.0))[0]:
                peor[lado] = (round(dd, 2), round(t, 2))
    return peor


# las cajas del cuerpo (en los ejes de cada hueso en reposo, pixeles; un poco mas estrechas que la armadura: lo que no se puede
# atravesar con el asta)
CAJAS = {"cadera": ((-3.2, 13.6, -2.4), (3.2, 17.6, 2.6)), "cintura": ((-3.2, 17.4, -2.2), (3.2, 21.0, 2.6)),
         "pecho": ((-3.8, 20.8, -2.4), (3.8, 25.6, 2.8)), "cabeza": ((-2.5, 27.0, -2.4), (2.5, 32.4, 2.6)),
         "muslo_d": ((-3.2, 9.0, -1.4), (-0.4, 15.4, 1.7)), "muslo_i": ((0.4, 9.0, -1.4), (3.2, 15.4, 1.7)),
         "pierna_d": ((-2.8, 2.0, -1.2), (-0.8, 8.6, 1.4)), "pierna_i": ((0.8, 2.0, -1.2), (2.8, 8.6, 1.4))}


def _puntos_alabarda():
    """Los puntos del modelo de la alabarda (pixeles desde el agarre; z a lo largo del asta): lo que se mira contra el cuerpo y
    el suelo."""
    import tirador_mov as TM
    caras, _ = TM._modelo("alabarda")
    vert = np.array([p for c in caras for p in c["p"]], float) - 8.0
    # (los vertices del asta solo estan en sus puntas: el eje, cada medio pixel)
    eje = np.array([(0.0, 0.0, z) for z in np.arange(-15.2, 22.21, 0.5)])
    return np.vstack([vert, eje])


def choques(m, n=60):
    """Lo mas bajo de la alabarda (y, pixeles; y cuando) y lo que se mete el asta en el cuerpo (el punto mas metido en una caja:
    pixeles, la caja y cuando). Las manos cogen el asta: lo de alrededor de cada mano no cuenta."""
    esq = K.esqueleto()
    Q0 = _puntos_alabarda()
    rest = _rest_d()
    bajo = (1e9, 0.0)
    peor = (0.0, "", 0.0)
    for k in range(n + 1):
        t = m.largo * k / n
        mundo = esq.mundo(m.pose(t, esq))
        mm = mundo["mano_d"]
        o = (mm @ np.array([*rest, 1.0]))[:3]
        R = mm[:3, :3]
        dist = float(m.dos[0](t)) if m.dos else 0.0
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
    return (round(bajo[0], 2), round(bajo[1], 2)), (round(peor[0], 2), peor[1], round(peor[2], 2))


def alcances(solo=None):
    for m in todas():
        if solo and m.nombre not in solo:
            continue
        manos = {k: (round(v[0], 2), round(v[1], 2)) for k, v in GM.alcance(m)[0].items()}
        bajo, metido = choques(m)
        d, t = alcance_golpe(m)
        print("%-13s manos %s  pies %s" % (m.nombre, manos, pies_falta(m)))
        print("    llega a %.2f (%.2f s); lo mas bajo %s; metido en el cuerpo %s" % (d, t, bajo, metido))
        if m.nombre in ("dos_barrido", "dos_reves"):
            print("    barre (angulo, alto, lejos):", barrido_ancho(m))


class _Tramo:
    """Un trozo de una animacion (de t0 a t1) para verlo de cerca: la misma, con el tiempo desde t0."""

    def __init__(self, m, t0, t1):
        self.m, self.t0 = m, t0
        self.nombre = "%s_%.2f_%.2f" % (m.nombre, t0, t1)
        self.largo = t1 - t0
        self.bucle, self.fase, self.zancada = False, 0.0, None
        self._agarres = {}

    def pose(self, t, esq):
        p = self.m.pose(self.t0 + t, esq)
        self._agarres = self.m._agarres
        return p


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), nombre=None, tramo=None):
    if tramo:
        m = _Tramo(m, *tramo)
    GM.tira(m, carpeta, n=n, camaras=camaras, nombre=nombre)


if __name__ == "__main__":
    solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
    if "--alcance" in sys.argv:
        alcances(solo)
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 8
        tramo = tuple(float(x) for x in sys.argv[sys.argv.index("--t") + 1].split(",")) if "--t" in sys.argv else None
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            tira(m, carpeta, n=n, camaras=cams, tramo=tramo)
            print("vista", m.nombre)
