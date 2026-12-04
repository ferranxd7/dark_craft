"""Los golpes criticos del caballero (parte 13b3; el formulario de los enemigos: los criticos "con su animacion", como en Elden
Ring: por la espalda y de frente, con la guardia rota o tras desviar su golpe): a la vez que el soldado hueco los recibe
(`tools/enemigos/hueco_critico.py`, con los mismos tiempos: los golpes a los 0,38 y a los 1,05).

    critico_espalda            por la espalda con la espada, la katana o la daga (el soldado a 0,80, de espaldas): el paso, la
                               mano izquierda en su hombro, la estocada por la espalda (le sale por el pecho), la empuja, la saca y
                               le empuja
    critico_frente             de frente (a 0,85, de cara, abierto): la estocada en la tripa, le levanta con la hoja y la patada
                               que le tira de espaldas
    critico_espalda_golpe      por la espalda con el hacha o la maza (a 0,80): la patada en la corva le hinca de rodilla, el golpe
                               de arriba abajo en lo alto de la espalda, la arranca, la levanta otra vez y el segundo le tira de
                               cara al suelo (el soldado: `critico_espalda_golpe_recibe`)
    critico_frente_golpe       de frente con el hacha o la maza (a 1,30): se le van las piernas, el golpe en lo alto de la espalda
                               se queda clavado y, al arrancarlo dando un paso atras, se le cae de cara a los pies
                               (`critico_frente_golpe_recibe`)
    mandoble_critico_espalda   a dos manos y mas lejos (el mandoble a 1,30, la lanza a 1,45: el arma es larga): la levanta, un paso
    lanza_critico_espalda      atras para recogerla junto a la cadera sin tocarle, la estocada con un paso adelante, la empuja, la
    mandoble_critico_frente    retuerce y se la saca empujandole (de frente, le levanta con ella y le empuja arriba y fuera: sale
    lanza_critico_frente       despedido de espaldas)

Lo que usa el juego de cada uno, en `COMBATE`: `critico` (cuando da cada golpe y que parte del dano: 0,38 y 1,05), `distancia` (a
cuanto se pone el soldado, `DISTANCIA`), `inmune` (nada le hace dano mientras), `hiper` (no se tambalea), `rodar` (desde cuando se
puede rodar) y, los que se mueven, `avance` (el paso atras y el de delante de los de dos manos; el de atras del hacha de frente).
Revisar con el soldado: `python3 tools/combate/criticos.py --vistas DIR [--solo critico_espalda] [--t 0.3,0.38] [--maza]` (las dos
figuras juntas, `tools/enemigos/vista_par.py`).

Ejes: los del cuerpo (pixeles): x a la izquierda, y arriba, z delante. Las manos de los de una mano en los ejes del cuerpo (el
soldado esta quieto delante y lo que tocan las manos es de el); las de dos manos, en los del pecho (`_AlPecho` las pasa) y
ajustadas para que lleguen las dos (`dosmanos.golpe`).
"""
import math
import os
import sys

import numpy as np

import animar as A
import cuerpo as C
import dosmanos as DM
import espada as E
from movimientos import Mov

# el soldado: a cuanto esta (bloques) y lo que usa el juego de cada golpe critico
D_ESPALDA, D_FRENTE = 0.80, 0.85
GOLPES = (0.38, 0.4, 1.05, 0.6)
COMBATE = {n: {"critico": GOLPES, "inmune": (0.0, 1.6), "hiper": (0.0, 99.0), "rodar": (1.55,)}
           for n in ("critico_espalda", "critico_frente", "critico_espalda_golpe", "critico_frente_golpe",
                     "mandoble_critico_espalda", "mandoble_critico_frente", "lanza_critico_espalda", "lanza_critico_frente")}
COMBATE["critico_frente_golpe"]["avance"] = (1.05, 1.30, -0.25)

GM, GH, GF, GC = E.GUARDIA_MANO, E.GUARDIA_HOJA, E.GUARDIA_FILO, E.GUARDIA_CODO
G_TORSO = ((-14, -4, -2), (3, 1, -1), 0.9, 0.0)
PIE_D, PIE_I = E.PIE_D, E.PIE_I

_ESQ = None


def _esq():
    global _ESQ
    if _ESQ is None:
        _ESQ = C.esqueleto_jugador()
    return _ESQ


def mano_en(m, t, lado):
    """Donde esta la mano (el agarre), hacia donde su +z y su -y en la pose de `m` a los t segundos (ejes del cuerpo): para
    empezar y acabar con la IK donde estaba la mano de la guardia."""
    esq = _esq()
    mundo = esq.mundo(m.pose(t, esq))
    W = mundo["mano_" + lado]
    g = np.array([*C.agarres_jugador()[lado], 1.0])
    p = (W @ g)[:3]
    R = W[:3, :3]
    return tuple(p), tuple(R @ np.array([0.0, 0.0, 1.0])), tuple(R @ np.array([0.0, -1.0, 0.0]))


def _izq_guardia():
    """La mano izquierda de la guardia de la espada (clave para la IK)."""
    p, h, f = mano_en(E.guardia(), 0.0, "i")
    return (p, h, f, (0.6, -1.0, -0.4))


def espalda():
    """Por la espalda (2,1 s): un paso con el pie izquierdo y la mano en su hombro (0,22), recoge la espada junto a la cadera, la
    mete por la espalda (0,38: le sale por el pecho), la empuja y la retuerce, la saca de un tiron empujandole con la izquierda
    (1,05) y vuelve a la guardia."""
    L = 2.1
    m = Mov("critico_espalda", L, bucle=False)
    m.espada = True
    E._torso(m, [(0.00,) + G_TORSO,
                 (0.16, (-8, -4, -6), (4, 2, 1), 1.3, 0.8),
                 (0.30, (-22, -14, -18), (4, 2, 1), 1.7, 0.9),
                 (0.38, (2, 8, 12), (5, 3, 2), 2.0, 1.2),
                 (0.60, (4, 10, 14), (6, 3, 2), 2.1, 1.4),
                 (0.98, (4, 10, 14), (5, 3, 2), 2.0, 1.3),
                 (1.12, (-8, -6, -8), (2, 0, -2), 1.6, 0.6),
                 (1.32, (-12, -8, -8), (2, 1, -1), 1.3, 0.6),
                 (L,) + G_TORSO])
    m.arma("d", [(0.00, GM), (0.16, (-6.2, 16.6, 1.2)), (0.30, (-6.6, 17.2, -2.2)), (0.38, (-1.6, 21.0, 8.6)),
                 (0.60, (-1.2, 21.2, 9.4)), (0.98, (-1.2, 21.0, 9.4)), (1.06, (-2.0, 20.6, 6.6)), (1.14, (-5.2, 19.2, -0.6)),
                 (1.36, (-5.6, 17.6, 1.6)), (L, GM)],
          [(0.00, GH), (0.16, (0.1, 0.1, 1.0)), (0.30, (0.15, 0.08, 1.0)), (0.38, (0.04, -0.06, 1.0)), (0.60, (0.02, -0.08, 1.0)),
           (0.98, (0.02, -0.1, 1.0)), (1.06, (0.04, -0.08, 1.0)), (1.18, (0.1, 0.0, 1.0)), (1.36, (-0.08, -0.1, 1.0)), (L, GH)],
          [(0.00, GF), (0.30, (0.0, -1.0, 0.0)), (0.38, (0.0, -1.0, 0.0)), (0.60, (-0.45, -0.9, 0.0)), (0.98, (-0.6, -0.8, 0.0)),
           (1.06, (-0.3, -0.95, 0.0)), (1.18, (0.0, -1.0, 0.0)), (L, GF)],
          [(0.00, GC), (0.16, (-0.6, -0.6, -0.6)), (0.30, (-0.5, -0.4, -0.8)), (0.38, (-0.7, -0.6, -0.3)),
           (0.98, (-0.7, -0.6, -0.3)), (1.18, (-0.6, -0.6, -0.6)), (L, GC)])
    gi = _izq_guardia()
    # la mano izquierda en su espalda mientras recoge la espada (el cuerpo vuelto: el hombro izquierdo delante), atras al meterla
    # (el cuerpo se vuelve al otro lado) y, al sacarla, le empuja
    m.arma("i", [(0.00, gi[0]), (0.14, (4.8, 21.0, 7.4)), (0.22, (3.4, 22.2, 10.4)), (0.30, (3.4, 22.0, 10.6)),
                 (0.40, (6.2, 18.4, 2.4)), (0.98, (6.0, 18.6, 2.6)), (1.04, (4.6, 20.6, 7.4)), (1.09, (3.4, 21.2, 10.8)),
                 (1.20, (4.8, 20.2, 7.6)), (1.40, (5.8, 18.0, 4.8)), (L, gi[0])],
          [(0.00, gi[1]), (0.22, (0.0, 0.4, 0.92)), (0.30, (0.0, 0.4, 0.92)), (0.40, (0.2, -0.4, 0.9)), (0.98, (0.2, -0.4, 0.9)),
           (1.09, (0.0, 0.4, 0.92)), (L, gi[1])],
          [(0.00, gi[2]), (0.22, (0.0, -0.92, 0.4)), (0.30, (0.0, -0.92, 0.4)), (0.40, (0.0, -0.9, -0.4)),
           (1.09, (0.0, -0.92, 0.4)), (L, gi[2])],
          [(0.00, gi[3]), (0.22, (0.8, -0.5, -0.3)), (0.40, (0.7, -0.7, -0.2)), (1.09, (0.8, -0.6, -0.2)), (L, gi[3])])
    E._pies(m, [(0.0, PIE_D), (0.30, PIE_D), (0.36, (-2.3, 0.0, 0.2)), (1.05, (-2.3, 0.0, 0.2)), (1.30, (-2.3, 0.0, -0.6)),
                (L, PIE_D)],
            [(0.0, PIE_I), (0.08, (2.3, 1.4, 3.0)), (0.18, (2.2, 0.0, 5.2)), (1.12, (2.2, 0.0, 5.2)), (1.30, (2.3, 1.0, 3.6)),
             (1.48, PIE_I), (L, PIE_I)])
    return m


def frente():
    """De frente (2,2 s): recoge la espada junto a la cadera, se la mete en la tripa (0,38: le sale por la espalda), le levanta
    con ella, la patada con el pie izquierdo mientras la saca (1,05) y vuelve a la guardia."""
    L = 2.2
    m = Mov("critico_frente", L, bucle=False)
    m.espada = True
    E._torso(m, [(0.00,) + G_TORSO,
                 (0.26, (-22, -14, -18), (6, 3, 1), 1.8, 0.8),
                 (0.38, (2, 8, 12), (5, 3, 2), 2.0, 1.2),
                 (0.62, (4, 10, 14), (3, 1, -1), 1.8, 1.0),
                 (0.98, (4, 10, 14), (2, 0, -2), 1.7, 0.9),
                 (1.06, (6, 8, 10), (-6, -4, -6), 1.2, 0.6),
                 (1.22, (-4, 0, 0), (-4, -2, -3), 1.2, -0.6),
                 (1.50, (-12, -4, -2), (2, 1, -1), 1.0, -0.2),
                 (L,) + G_TORSO])
    m.arma("d", [(0.00, GM), (0.26, (-6.6, 16.6, -2.4)), (0.38, (-1.4, 18.6, 8.4)), (0.62, (-1.2, 19.8, 8.8)),
                 (0.98, (-1.2, 20.0, 8.8)), (1.06, (-1.8, 19.6, 7.4)), (1.18, (-4.6, 18.6, 1.6)), (1.40, (-5.8, 16.6, 2.6)),
                 (L, GM)],
          [(0.00, GH), (0.26, (0.12, 0.2, 1.0)), (0.38, (0.02, 0.06, 1.0)), (0.62, (0.0, 0.16, 0.99)), (0.98, (0.0, 0.18, 0.98)),
           (1.06, (0.02, 0.12, 1.0)), (1.18, (0.08, 0.05, 1.0)), (1.40, (-0.08, -0.1, 1.0)), (L, GH)],
          [(0.00, GF), (0.26, (0.0, -1.0, 0.0)), (0.62, (-0.4, -0.9, 0.0)), (0.98, (-0.5, -0.85, 0.0)), (1.18, (0.0, -1.0, 0.0)),
           (L, GF)],
          [(0.00, GC), (0.26, (-0.5, -0.4, -0.8)), (0.38, (-0.7, -0.6, -0.3)), (0.98, (-0.7, -0.6, -0.3)),
           (1.18, (-0.6, -0.6, -0.6)), (L, GC)])
    gi = _izq_guardia()
    m.arma("i", [(0.00, gi[0]), (0.26, (6.6, 17.6, 4.0)), (0.38, (6.8, 17.0, -2.0)), (0.98, (6.6, 17.2, -1.6)),
                 (1.10, (7.0, 18.6, -3.4)), (1.40, (6.4, 16.4, 0.4)), (L, gi[0])],
          [(0.00, gi[1]), (0.38, (0.2, -0.6, -0.8)), (1.10, (0.3, -0.4, -0.86)), (L, gi[1])],
          [(0.00, gi[2]), (0.38, (0.0, -0.8, 0.6)), (1.10, (0.0, -0.86, 0.4)), (L, gi[2])],
          [(0.00, gi[3]), (0.38, (0.8, -0.4, -0.4)), (L, gi[3])])
    # la patada: el pie izquierdo sube y empuja (a la altura de sus muslos) y vuelve
    E._pies(m, [(0.0, PIE_D), (0.26, PIE_D), (0.36, (-2.3, 0.0, 0.6)), (0.98, (-2.3, 0.0, 0.6)), (1.04, (-2.3, 0.0, -0.4)),
                (1.40, (-2.3, 0.0, -0.4)), (1.70, PIE_D), (L, PIE_D)],
            [(0.0, PIE_I), (0.98, PIE_I), (1.02, (2.2, 5.0, 5.0)), (1.08, (2.1, 9.2, 10.4)), (1.16, (2.2, 7.0, 7.8)),
             (1.30, (2.3, 1.2, 3.4)), (1.42, PIE_I), (L, PIE_I)],
            polo_i=(0.25, 0.5, 1.0))
    return m


# ------------------------------------------------------------------ con el hacha o la maza (de una mano: golpes de arriba abajo)
#
# El soldado tiene que estar doblado (de pie es mas alto que el caballero y lo alto de la espalda no se alcanza de arriba abajo):
# por la espalda, una patada en la corva le hinca de rodilla; de frente, abierto, se le van las piernas. Sus clips son otros
# (`critico_espalda_golpe_recibe` y `critico_frente_golpe_recibe`) y estan mas lejos (`D_GOLPE`).

D_GOLPE_ESPALDA, D_GOLPE_FRENTE = 0.80, 1.30
FILO_HACHA = (0.0, -4.4, 12.5)      # el filo de la hoja del hacha en los ejes de la mano (la maza da 2,6 mas arriba)


def _hg():
    """La guardia del hacha (las dos manos en los ejes del cuerpo: agarre, hoja, filo y codo) y su cuerpo."""
    import hacha as H
    g = H.guardia("hacha")
    d = mano_en(g, 0.0, "d")
    i = mano_en(g, 0.0, "i")
    return (d[0], d[1], d[2], (-0.6, -1.0, -0.4)), (i[0], i[1], i[2], (0.6, -1.0, -0.4)), H.TORSO_G


def _phi(phi, ladeo=0.03):
    """El mango hacia `phi` grados (en el plano de delante: 0 hacia delante, 90 arriba, 180 atras) y el filo hacia donde va al
    bajar (phi bajando)."""
    a = math.radians(phi)
    h = np.array([ladeo, math.sin(a), math.cos(a)])
    h = h / np.linalg.norm(h)
    f = np.array([0.0, -math.cos(a), math.sin(a)])
    f = f - h * float(np.dot(f, h))
    return tuple(h), tuple(f / np.linalg.norm(f))


def _hk(t, G, phi, codo=(-0.8, -0.5, -0.3)):
    h, f = _phi(phi)
    return (t, G, h, f, codo)


def _hachazo(t, filo_en, phi=-22.0, codo=(-0.7, -0.6, -0.3)):
    """La clave con el filo del hacha en `filo_en` (ejes del cuerpo) y el mango hacia `phi`."""
    h, f = _phi(phi)
    G = np.asarray(filo_en, float) - FILO_HACHA[2] * np.asarray(h) - (-FILO_HACHA[1]) * np.asarray(f)
    return (t, tuple(float(x) for x in G), h, f, codo)


def _arma_d(m, claves):
    m.arma("d", [(k[0], k[1]) for k in claves], [(k[0], k[2]) for k in claves], [(k[0], k[3]) for k in claves],
           [(k[0], k[4]) for k in claves])


def _arma_i(m, claves):
    m.arma("i", [(k[0], k[1]) for k in claves], [(k[0], k[2]) for k in claves], [(k[0], k[3]) for k in claves],
           [(k[0], k[4]) for k in claves])


def _izq_libre(t, p, h=(0.0, 0.2, 1.0), f=(0.0, -1.0, 0.2), codo=(0.8, -0.6, -0.3)):
    hh = np.asarray(h, float) / np.linalg.norm(h)
    ff = np.asarray(f, float)
    ff = ff - hh * float(np.dot(ff, hh))
    return (t, p, tuple(hh), tuple(ff / np.linalg.norm(ff)), codo)


def espalda_golpe():
    """Por la espalda con el hacha o la maza (2,1 s; el soldado a 0,80): la patada en la corva (0,10) le hinca de rodilla, el
    arma en alto (0,26) y el primer golpe en lo alto de la espalda (0,38), la arranca, la levanta otra vez y espera (0,95) y el
    segundo (1,05) le tira de cara al suelo; vuelve a la guardia."""
    L = 2.1
    m = Mov("critico_espalda_golpe", L, bucle=False)
    m.espada = True
    m.vista = "hacha"
    gd, gi, tg = _hg()
    E._torso(m, [(0.00,) + tg,
                 (0.10, (-10, -6, -8), (-4, -2, -2), 0.6, 1.4),
                 (0.26, (-14, -10, -12), (-3, -4, -6), 1.0, 1.6),
                 (0.38, (4, 6, 8), (8, 8, 9), 2.2, 2.4),
                 (0.50, (4, 6, 8), (7, 7, 8), 2.1, 2.4),
                 (0.62, (-6, -4, -4), (2, 0, -2), 1.4, 2.0),
                 (0.80, (-16, -12, -14), (-4, -6, -8), 0.9, 1.8),
                 (0.95, (-17, -12, -15), (-5, -6, -8), 0.9, 1.8),
                 (1.05, (6, 8, 10), (9, 9, 10), 2.6, 2.6),
                 (1.16, (8, 10, 12), (10, 10, 11), 2.8, 2.4),
                 (1.45, (-8, -4, -2), (4, 2, 0), 1.4, 0.8),
                 (L,) + tg])
    _arma_d(m, [(0.00,) + gd,
                _hk(0.12, (-5.6, 23.0, 1.2), 110.0),
                _hk(0.26, (-4.0, 29.4, -0.6), 165.0),
                _hk(0.31, (-3.6, 30.4, 1.4), 120.0),
                _hk(0.345, (-2.8, 27.4, 4.4), 60.0),
                _hk(0.365, (-2.2, 26.0, 7.2), 15.0),
                # clavada en lo alto de la espalda (le sigue al doblarse)
                _hachazo(0.38, (-1.4, 14.4, 18.4)),
                _hachazo(0.48, (-1.7, 15.1, 17.3)),
                # la arranca y la levanta otra vez, mas alto: espera arriba
                _hk(0.54, (-2.6, 25.6, 6.0), 0.0),
                _hk(0.62, (-3.4, 28.0, 3.6), 60.0),
                _hk(0.75, (-4.0, 29.8, -0.8), 170.0),
                _hk(0.95, (-4.1, 30.0, -1.0), 172.0),
                _hk(0.99, (-3.6, 30.4, 1.4), 120.0),
                _hk(1.02, (-2.8, 27.4, 4.8), 60.0),
                _hk(1.035, (-2.3, 25.6, 7.8), 15.0),
                _hachazo(1.05, (-1.6, 13.3, 19.4)),
                # sale sola al caer el
                _hk(1.10, (-2.4, 20.0, 8.8), -45.0),
                _hk(1.20, (-3.0, 18.8, 7.2), -40.0),
                _hk(1.45, (-5.6, 17.6, 4.0), 20.0),
                (L,) + gd])
    _arma_i(m, [(0.00,) + gi,
                _izq_libre(0.10, (8.6, 17.6, 2.0), (0.5, 0.2, 0.84), (0.0, -1.0, 0.24), (0.8, -0.6, -0.2)),
                _izq_libre(0.26, (4.6, 21.6, 7.6), (-0.1, 0.25, 0.96)),
                _izq_libre(0.38, (6.6, 15.6, -1.2), (0.2, -0.3, 0.93), (0.0, -0.95, -0.3), (0.6, -0.6, -0.6)),
                _izq_libre(0.62, (6.0, 18.0, 3.0), (0.0, 0.1, 1.0)),
                _izq_libre(0.80, (4.6, 21.0, 7.2), (-0.1, 0.25, 0.96)),
                _izq_libre(0.95, (4.6, 21.2, 7.4), (-0.1, 0.25, 0.96)),
                _izq_libre(1.05, (6.6, 15.4, -1.0), (0.2, -0.3, 0.93), (0.0, -0.95, -0.3), (0.6, -0.6, -0.6)),
                _izq_libre(1.45, (6.2, 15.0, 2.8), (0.0, 0.2, 1.0)),
                (L,) + gi])
    E._pies(m, [(0.0, PIE_D), (0.04, (-2.3, 1.6, 0.6)), (0.10, (-1.3, 7.0, 8.5)), (0.17, (-2.0, 3.6, 5.2)),
                (0.24, (-2.3, 0.0, 3.0)), (1.40, (-2.3, 0.0, 3.0)), (1.56, (-2.3, 1.4, 0.8)), (1.72, PIE_D), (L, PIE_D)],
            [(0.0, PIE_I), (0.30, PIE_I), (0.36, (2.3, 0.0, 2.6)), (1.40, (2.3, 0.0, 2.6)), (1.70, PIE_I), (L, PIE_I)],
            polo_d=(-0.25, 0.3, 1.0))
    return m


def frente_golpe():
    """De frente con el hacha o la maza (2,2 s; el soldado a 1,30, abierto: se le van las piernas): el arma en alto (0,26), el
    golpe en lo alto de la espalda mientras se dobla (0,38: se queda clavada y le aprieta), la arranca tirando hacia si (1,05:
    se le cae de cara a los pies) dando un paso atras, y vuelve a la guardia."""
    L = 2.2
    m = Mov("critico_frente_golpe", L, bucle=False)
    m.espada = True
    m.vista = "hacha"
    gd, gi, tg = _hg()
    E._torso(m, [(0.00,) + tg,
                 (0.12, (-10, -6, -8), (0, -2, -4), 1.0, 0.8),
                 (0.26, (-14, -10, -12), (-3, -4, -6), 1.2, 1.4),
                 (0.38, (4, 6, 8), (8, 8, 9), 2.2, 2.2),
                 (0.48, (4, 6, 8), (8, 8, 9), 2.2, 2.2),
                 (0.70, (3, 5, 7), (7, 7, 8), 2.1, 2.1),
                 (1.05, (3, 5, 7), (7, 7, 8), 2.1, 2.1),
                 (1.14, (-6, -4, -6), (-4, -4, -4), 1.6, 0.4),
                 (1.30, (-10, -6, -8), (-2, -2, -2), 1.2, 0.0),
                 (1.60, (-12, -4, -2), (2, 1, -1), 1.0, 0.0),
                 (L,) + tg])
    _arma_d(m, [(0.00,) + gd,
                _hk(0.12, (-5.6, 23.0, 1.2), 110.0),
                _hk(0.26, (-4.0, 29.4, -0.6), 165.0),
                _hk(0.31, (-3.6, 30.4, 1.4), 120.0),
                _hk(0.345, (-2.8, 27.4, 4.2), 60.0),
                _hk(0.365, (-2.3, 26.0, 6.6), 15.0),
                # clavada: le sigue y le aprieta
                _hachazo(0.38, (-1.6, 14.4, 17.7)),
                _hachazo(0.48, (-1.8, 15.1, 18.8)),
                _hachazo(0.70, (-1.7, 14.7, 18.2)),
                _hachazo(0.95, (-1.8, 14.9, 18.3)),
                _hachazo(1.05, (-1.8, 14.9, 18.3)),
                # la arranca tirando hacia si (el se viene de cara) y la sube al hombro
                _hk(1.14, (-3.2, 23.4, 4.0), 10.0),
                _hk(1.24, (-4.6, 26.0, 1.0), 70.0),
                _hk(1.40, (-5.6, 24.4, 1.4), 120.0),
                _hk(1.70, (-6.2, 18.6, 2.6), 70.0),
                (L,) + gd])
    _arma_i(m, [(0.00,) + gi,
                _izq_libre(0.12, (7.0, 19.0, 4.0), (0.2, 0.2, 0.96)),
                _izq_libre(0.26, (4.6, 21.6, 7.6), (-0.1, 0.25, 0.96)),
                _izq_libre(0.38, (6.6, 15.6, -1.2), (0.2, -0.3, 0.93), (0.0, -0.95, -0.3), (0.6, -0.6, -0.6)),
                _izq_libre(1.05, (6.4, 15.8, -0.8), (0.2, -0.3, 0.93), (0.0, -0.95, -0.3), (0.6, -0.6, -0.6)),
                _izq_libre(1.14, (7.6, 18.6, 3.4), (0.4, 0.2, 0.9), (0.0, -1.0, 0.2), (0.8, -0.6, -0.2)),
                _izq_libre(1.60, (6.0, 15.0, 4.0), (0.0, 0.3, 0.95)),
                (L,) + gi])
    E._pies(m, [(0.0, PIE_D), (0.38, (-2.3, 0.0, -1.0)), (1.08, (-2.3, 0.0, -1.0)), (1.16, (-2.3, 1.2, -1.8)),
                (1.26, (-2.3, 0.0, -1.6)), (1.70, PIE_D), (L, PIE_D)],
            [(0.0, PIE_I), (0.10, (2.3, 1.2, 3.4)), (0.20, (2.3, 0.0, 4.8)), (1.06, (2.3, 0.0, 4.8)), (1.18, (2.3, 1.4, 3.0)),
             (1.30, (2.3, 0.0, 1.8)), (L, PIE_I)])
    return m


# ------------------------------------------------------------------ a dos manos (el mandoble, la lanza)

class _AlPecho:
    """Para poner las manos a dos manos (que van en los ejes del pecho) donde toca en el cuerpo: pasa puntos y direcciones de
    los ejes del cuerpo a los del pecho con el cuerpo de unas claves (las de `espada._torso`) en ese momento."""

    def __init__(self, L, claves):
        self.m = Mov("_cuerpo", L, bucle=False)
        E._torso(self.m, claves)

    def _W(self, t):
        esq = _esq()
        return esq.mundo(self.m.pose(t, esq))["pecho"]

    def clave(self, t, agarre, hoja, filo, codo):
        W = self._W(t)
        Wi = np.linalg.inv(W)
        R = np.linalg.inv(W[:3, :3])
        p = tuple(float(x) for x in (Wi @ np.array([*agarre, 1.0]))[:3])
        d = lambda v: tuple(float(x) for x in R @ (np.asarray(v, float) / np.linalg.norm(v)))  # noqa: E731
        return (t, p, d(hoja), d(filo), d(codo))


def _dos(tipo):
    import mandoble as MD
    import lanza as LZ
    return MD if tipo == "mandoble" else LZ


def _guardia_dos(tipo):
    """La guardia del arma a dos manos (la clave de las manos en los ejes del pecho y el cuerpo)."""
    M = _dos(tipo)
    if tipo == "mandoble":
        return (M.G_MANO, M.G_HOJA, M.G_FILO, M.G_CODO), M.TORSO_G, M.PIE_D, M.PIE_I
    _, G, h, f, c = M._clave(0.0, M.TORSO_G, M.G_MANO, M.G_HACIA)
    return (G, h, f, c), M.TORSO_G, M.PIE_D, M.PIE_I


D_DOS = {"mandoble": 1.30, "lanza": 1.45}
# el paso atras para recogerla (la punta no le toca) y la estocada con un paso adelante: lo que se mueve el caballero
PASO_DOS = (0.0, 0.26, -0.25, 0.26, 0.38, 0.25)


def _dos_claves(ap, claves):
    return [ap.clave(*k) for k in claves]


def _torso_dos(tipo, frente):
    """El cuerpo de los criticos a dos manos (la lanza, de lado como su guardia)."""
    import mandoble as MD
    import lanza as LZ
    if tipo == "lanza":
        tg = LZ.TORSO_G
        B = [(0.10, (-30, -18, -12), (0, 0, -2), 1.6, -0.4),
             (0.26, (-34, -20, -14), (3, 2, 1), 1.9, -0.8),
             (0.38, (-10, -6, -2), (6, 4, 3), 2.0, 1.6)]
        reposo = ((-32, -18, -12), (3, 2, 1), 1.7, -0.2)
        atras = ((-30, -18, -12), (-3, -3, -3), 1.5, -0.6)
        hold = (-8, -4, 0)
    else:
        tg = MD.TORSO_G
        B = [(0.10, (-20, -12, -10), (0, 0, -2), 1.3, -0.4),
             (0.26, (-26, -16, -14), (2, 1, 0), 1.7, -0.6),
             (0.38, (-4, 2, 4), (6, 4, 3), 2.0, 1.6)]
        reposo = ((-16, -8, -6), (2, 1, 0), 1.4, 0.0)
        atras = ((-14, -8, -6), (-3, -3, -3), 1.5, -0.4)
        hold = (-2, 4, 6)
    if frente:
        R = [(0.62, hold, (3, 1, -1), 1.8, 1.2),
             (0.98, hold, (2, 0, -2), 1.7, 1.1),
             # le empuja arriba y fuera y la arranca
             (1.05, tuple(g + 4 for g in hold), (6, 4, 2), 1.4, 1.8),
             (1.12,) + atras,
             (1.50,) + reposo]
    else:
        R = [(0.60, hold, (7, 4, 3), 2.1, 1.8),
             (0.98, hold, (6, 4, 3), 2.0, 1.7),
             (1.05, hold, (7, 5, 4), 2.1, 1.9),
             (1.14,) + atras,
             (1.40,) + reposo]
    return [(0.00,) + tg] + B + R


def espalda_dos(tipo):
    """Por la espalda a dos manos (2,1 s; el soldado mas lejos, `D_DOS`: el arma es larga): la levanta, da un paso atras y la
    recoge junto a la cadera (la punta sin tocarle), se la mete por la espalda con un paso adelante (0,38: le sale por el
    pecho), la empuja y la retuerce, se la saca empujandole adelante (1,05) y vuelve a la guardia."""
    L = 2.1
    m = Mov(tipo + "_critico_espalda", L, bucle=False)
    M = _dos(tipo)
    g0, tg, pd0, pi0 = _guardia_dos(tipo)
    lanza = tipo == "lanza"
    T = _torso_dos(tipo, False) + [(L,) + tg]
    E._torso(m, T)
    ap = _AlPecho(L, T)
    c0 = (-1.0, -0.6, -0.3)
    if lanza:
        manos = [(0.10, (-5.6, 19.0, -1.0), (0.05, 0.45, 0.89), (0.0, -0.89, 0.45), c0),
                 (0.26, (-6.0, 17.2, -5.0), (0.06, 0.12, 0.99), (0.0, -1.0, 0.12), c0),
                 (0.38, (-3.0, 18.4, 6.0), (0.04, 0.10, 0.99), (0.0, -1.0, 0.10), c0),
                 (0.60, (-2.8, 18.6, 6.6), (0.03, 0.10, 0.99), (-0.35, -0.94, 0.1), c0),
                 (0.98, (-2.8, 18.6, 6.6), (0.03, 0.10, 0.99), (-0.45, -0.89, 0.1), c0),
                 (1.05, (-2.6, 18.8, 7.6), (0.04, 0.12, 0.99), (-0.2, -0.98, 0.1), c0),
                 (1.14, (-6.0, 17.6, -4.0), (0.06, 0.16, 0.98), (0.0, -1.0, 0.15), c0),
                 (1.40, (-5.6, 16.8, -1.0), (0.05, 0.14, 0.99), (0.0, -1.0, 0.14), c0)]
        dist = [(0.0, M.DIST), (0.26, -9.0), (0.38, -2.5), (1.05, -2.5), (1.14, -8.0), (L, M.DIST)]
    else:
        manos = [(0.10, (-3.4, 21.0, 1.0), (0.1, 0.85, 0.5), (0.0, -0.5, 0.85), c0),
                 (0.26, (-4.6, 17.4, -2.6), (0.06, 0.12, 0.99), (0.0, -1.0, 0.12), c0),
                 (0.38, (-1.4, 18.2, 7.4), (0.03, 0.13, 0.99), (0.0, -1.0, 0.13), c0),
                 (0.60, (-1.2, 18.4, 8.0), (0.02, 0.12, 0.99), (-0.35, -0.94, 0.1), c0),
                 (0.98, (-1.2, 18.4, 8.0), (0.02, 0.12, 0.99), (-0.45, -0.89, 0.1), c0),
                 (1.05, (-1.2, 18.6, 8.8), (0.03, 0.14, 0.99), (-0.2, -0.98, 0.1), c0),
                 (1.14, (-4.4, 18.0, -1.6), (0.06, 0.18, 0.98), (0.0, -1.0, 0.15), c0),
                 (1.40, (-3.0, 18.6, 2.4), (0.25, 0.4, 0.88), (0.0, -0.9, 0.42), c0)]
        dist = M.DIST
    claves = [(0.00,) + g0] + _dos_claves(ap, manos) + [(L,) + g0]
    DM.golpe(m, claves, dist, M.HOMBROS, tipo)
    E._pies(m, [(0.0, pd0), (0.26, (pd0[0], 0.0, pd0[2] - 0.6)), (0.38, (pd0[0], 0.0, pd0[2] + 0.4)),
                (1.05, (pd0[0], 0.0, pd0[2] + 0.4)), (1.14, (pd0[0], 0.0, pd0[2] - 0.4)), (1.50, pd0), (L, pd0)],
            [(0.0, pi0), (0.06, (pi0[0], 1.0, pi0[2] - 0.6)), (0.14, (pi0[0], 0.0, pi0[2] - 1.6)), (0.30, (pi0[0], 1.2, pi0[2])),
             (0.38, (pi0[0], 0.0, pi0[2] + 2.6)), (1.06, (pi0[0], 0.0, pi0[2] + 2.6)), (1.18, (pi0[0], 1.0, pi0[2] + 1.2)),
             (1.30, pi0), (L, pi0)])
    return m


def frente_dos(tipo):
    """De frente a dos manos (2,2 s; el soldado a `D_DOS`): la levanta, un paso atras y la recoge junto a la cadera, se la mete
    en la tripa con un paso adelante (0,38: le sale por la espalda), le levanta con ella, le empuja arriba y fuera y la arranca
    (1,05: sale despedido de espaldas) y vuelve a la guardia."""
    L = 2.2
    m = Mov(tipo + "_critico_frente", L, bucle=False)
    M = _dos(tipo)
    g0, tg, pd0, pi0 = _guardia_dos(tipo)
    lanza = tipo == "lanza"
    T = _torso_dos(tipo, True) + [(L,) + tg]
    E._torso(m, T)
    ap = _AlPecho(L, T)
    c0 = (-1.0, -0.6, -0.3)
    if lanza:
        manos = [(0.10, (-5.6, 19.0, -1.0), (0.05, 0.45, 0.89), (0.0, -0.89, 0.45), c0),
                 (0.26, (-6.0, 16.8, -5.0), (0.06, 0.10, 0.99), (0.0, -1.0, 0.10), c0),
                 (0.38, (-3.0, 17.6, 6.0), (0.04, 0.08, 1.0), (0.0, -1.0, 0.08), c0),
                 (0.62, (-2.8, 18.8, 6.4), (0.03, 0.2, 0.98), (0.0, -0.98, 0.2), c0),
                 (0.98, (-2.8, 19.2, 6.4), (0.03, 0.22, 0.97), (0.0, -0.97, 0.22), c0),
                 (1.05, (-2.4, 20.4, 8.0), (0.03, 0.3, 0.95), (0.0, -0.95, 0.3), c0),
                 (1.12, (-6.0, 18.6, -3.6), (0.06, 0.2, 0.98), (0.0, -0.98, 0.2), c0),
                 (1.40, (-5.6, 16.8, -1.0), (0.05, 0.14, 0.99), (0.0, -1.0, 0.14), c0)]
        dist = [(0.0, M.DIST), (0.26, -9.0), (0.38, -2.5), (1.05, -2.0), (1.12, -8.0), (L, M.DIST)]
    else:
        manos = [(0.10, (-3.4, 21.0, 1.0), (0.1, 0.85, 0.5), (0.0, -0.5, 0.85), c0),
                 (0.26, (-4.6, 16.8, -2.6), (0.06, 0.10, 0.99), (0.0, -1.0, 0.10), c0),
                 (0.38, (-1.4, 17.4, 7.6), (0.03, 0.08, 1.0), (0.0, -1.0, 0.08), c0),
                 (0.62, (-1.2, 19.0, 8.0), (0.03, 0.22, 0.97), (-0.3, -0.92, 0.22), c0),
                 (0.98, (-1.2, 19.4, 8.0), (0.03, 0.24, 0.97), (-0.4, -0.88, 0.24), c0),
                 (1.05, (-1.0, 20.6, 9.4), (0.03, 0.3, 0.95), (0.0, -0.95, 0.3), c0),
                 (1.12, (-4.2, 19.0, 0.0), (0.06, 0.2, 0.98), (0.0, -0.98, 0.2), c0),
                 (1.40, (-2.6, 18.8, 3.0), (0.25, 0.4, 0.88), (0.0, -0.9, 0.42), c0)]
        dist = M.DIST
    claves = [(0.00,) + g0] + _dos_claves(ap, manos) + [(L,) + g0]
    DM.golpe(m, claves, dist, M.HOMBROS, tipo)
    E._pies(m, [(0.0, pd0), (0.26, (pd0[0], 0.0, pd0[2] - 0.6)), (0.38, (pd0[0], 0.0, pd0[2] + 0.4)),
                (1.05, (pd0[0], 0.0, pd0[2] + 0.8)), (1.12, (pd0[0], 0.0, pd0[2] + 0.2)), (1.50, pd0), (L, pd0)],
            [(0.0, pi0), (0.06, (pi0[0], 1.0, pi0[2] - 0.6)), (0.14, (pi0[0], 0.0, pi0[2] - 1.6)), (0.30, (pi0[0], 1.2, pi0[2])),
             (0.38, (pi0[0], 0.0, pi0[2] + 2.6)), (1.06, (pi0[0], 0.0, pi0[2] + 2.6)), (1.18, (pi0[0], 1.0, pi0[2] + 1.2)),
             (1.30, pi0), (L, pi0)])
    return m


# a cuanto esta el soldado (bloques, de centro a centro) en cada uno: lo pone el juego al empezar
DISTANCIA = {"critico_espalda": D_ESPALDA, "critico_frente": D_FRENTE,
             "critico_espalda_golpe": D_GOLPE_ESPALDA, "critico_frente_golpe": D_GOLPE_FRENTE,
             "mandoble_critico_espalda": D_DOS["mandoble"], "mandoble_critico_frente": D_DOS["mandoble"],
             "lanza_critico_espalda": D_DOS["lanza"], "lanza_critico_frente": D_DOS["lanza"]}
for _n, _d in DISTANCIA.items():
    COMBATE[_n]["distancia"] = (_d,)
for _n in ("mandoble_critico_espalda", "mandoble_critico_frente", "lanza_critico_espalda", "lanza_critico_frente"):
    COMBATE[_n]["avance"] = PASO_DOS


def todas():
    return [espalda(), frente(), espalda_golpe(), frente_golpe(), espalda_dos("mandoble"), frente_dos("mandoble"),
            espalda_dos("lanza"), frente_dos("lanza")]


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "enemigos"))
        import vista_par as VP
        import hueco_critico as HC
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        recibe = {m.nombre: m for m in HC.todas()}
        import movimientos as MV
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            frente_ = "frente" in m.nombre
            golpe_ = m.nombre.endswith("_golpe")
            ms = recibe["critico_%s%s_recibe" % ("frente" if frente_ else "espalda", "_golpe" if golpe_ else "")]
            arma = "hacha" if golpe_ else m.nombre.split("_")[0] if not m.nombre.startswith("critico") else "espada"
            if "--maza" in sys.argv and golpe_:
                arma = "maza"
            ts = [0.0, 0.10, 0.26, 0.345, 0.38, 0.6, 0.95, 1.05, 1.16, 1.4] if golpe_ else \
                [0.0, 0.16, 0.3, 0.38, 0.6, 0.98, 1.08, 1.2, 1.4, 1.75]
            if "--t" in sys.argv:
                ts = [float(x) for x in sys.argv[sys.argv.index("--t") + 1].split(",")]
            av = VP.avance_de(HC.COMBATE[ms.nombre].get("avance"))
            avj = VP.avance_de(COMBATE.get(m.nombre, {}).get("avance"))
            d = DISTANCIA[m.nombre]
            print(VP.tira(m, ms, carpeta, d=d, frente=frente_, arma=arma, tiempos=ts,
                          camaras=("lado", "otro_lado", "tres_cuartos"), avance=av, avance_j=avj))
            print("  le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in MV.alcance(m, _esq()).items()})
