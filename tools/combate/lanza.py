"""Lo que hace el caballero con la lanza (parte 13a5; el formulario de los enemigos: "lanzas y alabardas", "dos armas a la vez o
una a dos manos"): a dos manos, la derecha detras (el agarre) y la izquierda unos 7 pixeles mas adelante en el asta
(`Mov.dos_manos` con la distancia negativa), con el cuerpo de lado (el hombro izquierdo delante) como los que luchan con
lanza. La guardia (la lanza al frente, la punta a la altura del pecho del otro), llevarla al andar (cruzada delante, la punta
arriba a la izquierda), los tres ligeros (la estocada recta, la estocada alta a la cara y el barrido de derecha a izquierda con
la hoja), la carga del fuerte (la lanza en alto por encima del hombro, la punta hacia delante y abajo, como un arpon) y el fuerte
(la estocada de arriba abajo con un paso largo) y el de correr (la estocada echandose encima). En las estocadas el asta corre
por la mano de delante (la derecha empuja y se acerca a la izquierda: la distancia cambia con el tiempo).

Las manos van en los ejes del pecho (`dosmanos`) y la lanza apunta a un sitio del mundo: su direccion se da en los ejes del
cuerpo (hacia delante aunque el cuerpo este de lado) y se pasa al pecho con lo torcido del cuerpo en cada clave
(`dosmanos.al_pecho`).

Ejes: x a la izquierda, y arriba, z delante (pixeles).
"""
import math

import numpy as np

from movimientos import Mov, pies_quietos
from espada import _torso, _pies
import defensa as D
import dosmanos as DM

DIST = -7.0                     # la izquierda, 7 mas adelante en el asta
HOMBROS = (1.1, -0.3, 1.2)
ABAJO = (0.0, -1.0, 0.0)        # el "filo" de las manos: los antebrazos hacia abajo (las dos cogen el asta por encima)

# la guardia: de lado (el hombro izquierdo delante), la lanza al frente y un poco arriba
TORSO_G = ((-30, -18, -12), (4, 3, 2), 1.8, 0.0)
G_MANO = (-5.9, 16.4, 1.2)
G_HACIA = (0.0, 0.14, 1.0)
G_CODO = (-1.0, -0.5, -0.6)
PIE_D, PIE_I = (-2.2, 0.0, -2.6), (2.4, 0.0, 3.0)

COMBATE = {"lanza_ligero_1": {"corta": (0.16, 0.30), "avance": (0.13, 0.28, 0.55), "combo": (0.30, 0.48), "rodar": (0.30,)},
           "lanza_ligero_2": {"corta": (0.16, 0.30), "avance": (0.13, 0.28, 0.50), "combo": (0.30, 0.48), "rodar": (0.30,)},
           "lanza_ligero_3": {"corta": (0.22, 0.44), "avance": (0.18, 0.40, 0.40), "combo": (0.48, 0.68), "rodar": (0.46,)},
           "lanza_pesado_carga": {"rodar": (0.0,), "hiper": (0.0, 99.0)},
           "lanza_pesado": {"corta": (0.10, 0.28), "avance": (0.06, 0.26, 1.10), "combo": (0.56, 0.80), "rodar": (0.44,),
                            "hiper": (0.0, 0.26)},
           "lanza_corriendo": {"corta": (0.16, 0.34), "avance": (0.00, 0.34, 1.80), "combo": (0.48, 0.72),
                               "rodar": (0.46,)}}


def _cabe(G, h, f, dist=DIST):
    return DM.cabe(G, h, f, dist, HOMBROS)


def _clave(t, torso, G, hacia, codo=G_CODO, filo=ABAJO):
    """Una clave de las manos (t, agarre, hoja, filo, codo) en los ejes del pecho, con la lanza hacia `hacia` (en los ejes del
    cuerpo) y el filo (los antebrazos) hacia `filo` (tambien del cuerpo) con el cuerpo torcido como `torso`."""
    giros, inc = torso[0], torso[1]
    return (t, G, DM.al_pecho(hacia, giros, inc), DM.al_pecho(filo, giros, inc), codo)


def _lanza(m, claves, dist=DIST):
    DM.golpe(m, claves, dist, HOMBROS, "lanza")


def _gt(t):
    return (t,) + TORSO_G


# en guardia (bloqueando): el asta atravesada delante (como un baston), la punta arriba a la izquierda; los ejes del pecho
# con el cuerpo de `defensa.bloquear` (la cintura -8 y el pecho -6). Al desviar, el asta sube y aparta el golpe hacia arriba y
# vuelve atravesada (despues, la guardia de siempre)
_BLOQ = ((0, -8, -6), (0, 6, 6))
B_MANO, B_HOJA, B_FILO, B_CODO = (-4.4, 18.6, 4.0), DM.al_pecho((0.9, 0.42, 0.1), *_BLOQ), \
    DM.al_pecho((0.0, -0.3, 1.0), *_BLOQ), (-1.0, -0.6, -0.3)
GUARDIA = D.Guardia("lanza", B_MANO, B_HOJA, B_FILO, B_CODO, B_MANO, B_HOJA, B_FILO, B_CODO, dos=(DIST, HOMBROS),
                    vista="lanza", ajustar=lambda G, h, f: _cabe(G, h, f), empuje=(0.0, 0.6, -1.4),
                    desvio_mano=(-3.6, 21.0, 4.8), desvio_hoja=(0.55, 0.8, 0.2), desvio_fin=(-3.8, 20.4, 4.8),
                    desvio_hoja_fin=(0.62, 0.74, 0.2), desvio_giro=-0.3)


def guardia():
    """Quieto en guardia: de lado, las rodillas dobladas, la lanza al frente, la punta un poco arriba; respirando y con la punta
    que se mueve un poco (amenaza)."""
    T = 2.8
    m = Mov("lanza_guardia", T)
    g, inc, baja, _ = TORSO_G
    m.giro_f("cadera", lambda t: (inc[0], g[0] + 1.0 * math.sin(2 * math.pi * t / T), 0.6 * math.sin(2 * math.pi * t / T)))
    m.mover("cadera", *[(k * T / 12, (0.0, -baja - 0.2 * math.cos(2 * math.pi * k / 12), 0.0)) for k in range(13)])
    m.giro_f("cintura", lambda t: (inc[1], g[1], -0.5 * math.sin(2 * math.pi * t / T)))
    m.giro_f("pecho", lambda t: (inc[2] + 1.2 * math.sin(2 * math.pi * 2 * t / T), g[2], 0.0))
    m.giro_f("cabeza", lambda t: (-4.0, -(g[0] + g[1] + g[2]) * 0.85 + 1.5 * math.sin(2 * math.pi * t / T + 1.0), 0.0))
    _, G, h, f, c = _clave(0.0, TORSO_G, G_MANO, G_HACIA)
    G = np.array(_cabe(G, h, f))
    punta = lambda t: np.array((0.0, 0.22 * math.sin(2 * math.pi * 2 * t / T), 0.12 * math.sin(2 * math.pi * t / T)))  # noqa
    m.arma("d", lambda t: G + punta(t), DM.n(h), DM.n(f), DM.n(c), marco="pecho")
    m.dos_manos(DIST, HOMBROS)
    m.vista = "lanza"
    m.espada = True
    return pies_quietos(m, ancho=2.3, delante_i=3.0, delante_d=-2.6, abre=22.0)


def llevar():
    """Al andar o correr: cruzada delante del cuerpo, la derecha junto a la cadera y la punta arriba a la izquierda (el juego lo
    pone en los dos brazos encima de trotar y correr)."""
    m = Mov("lanza_llevar", 1.0, bucle=False)
    _lanza(m, [(0.0, (-4.2, 15.6, 3.8), (0.55, 0.6, 0.58), (0.0, -0.7, 0.71), (-1.0, -0.5, -0.3))])
    return m


def _estocada(nombre, L, hacia, alto, paso):
    """Una estocada: recoge la lanza (la derecha atras y el asta corre por la izquierda), la mete al frente con el cuerpo y un paso
    del pie de delante, se queda un instante y vuelve. `hacia`: adonde (en los ejes del cuerpo); `alto`: lo que sube la mano."""
    m = Mov(nombre, L, bucle=False)
    t_rec = ((-34, -22, -16), (2, 2, 0), 1.6, -0.6)
    t_met = ((-24, -14, -8), (8, 6, 4), 2.4, 1.6)
    t_fin = ((-22, -12, -6), (9, 7, 5), 2.6, 2.0)
    t_vue = ((-28, -16, -10), (5, 4, 3), 2.0, 0.6)
    _torso(m, [_gt(0.0), (0.12,) + t_rec, (0.20,) + t_met, (0.30,) + t_fin, (0.50,) + t_vue, (L,) + TORSO_G])
    _lanza(m, [_clave(0.00, TORSO_G, G_MANO, G_HACIA),
               _clave(0.12, t_rec, (-7.0, 16.6 + alto * 0.5, -0.8), hacia),
               _clave(0.20, t_met, (-4.6, 17.0 + alto, 3.4), hacia),
               _clave(0.30, t_fin, (-3.8, 17.2 + alto, 4.4), hacia),
               _clave(0.50, t_vue, (-5.4, 16.6 + alto * 0.5, 1.8), hacia),
               _clave(L, TORSO_G, G_MANO, G_HACIA)],
          dist=[(0.0, DIST), (0.12, -8.4), (0.20, -4.4), (0.30, -3.8), (0.50, -6.0), (L, DIST)])
    _pies(m, [(0.0, PIE_D), (L, PIE_D)],
          [(0.0, PIE_I), (0.12, PIE_I), (0.17, (2.4, 1.4, 3.0 + paso * 0.5)), (0.23, (2.4, 0.0, 3.0 + paso)),
           (0.50, (2.4, 0.0, 3.0 + paso)), (0.62, (2.4, 1.0, 3.0 + paso * 0.4)), (L, PIE_I)],
          polo_d=(-0.4, 0.0, 0.9), polo_i=(0.4, 0.0, 0.9))
    return m


def ligero_1():
    """La primera: la estocada recta al pecho."""
    return _estocada("lanza_ligero_1", 0.75, (0.0, 0.06, 1.0), 0.0, 2.2)


def ligero_2():
    """La segunda: la estocada alta, a la cara."""
    return _estocada("lanza_ligero_2", 0.75, (0.0, 0.26, 1.0), 1.4, 2.0)


def ligero_3():
    """La tercera: el barrido con la hoja de derecha a izquierda a la altura del pecho, girando el cuerpo; vuelve a la guardia."""
    L = 0.95
    m = Mov("lanza_ligero_3", L, bucle=False)
    t0 = ((-22, -12, -6), (9, 7, 5), 2.6, 2.0)
    t1 = ((-36, -24, -18), (4, 3, 2), 2.0, 0.6)
    t2 = ((-16, -10, -4), (6, 5, 4), 2.4, 1.2)
    t3 = ((4, 6, 8), (8, 6, 4), 2.6, 1.4)
    t4 = ((6, 8, 10), (6, 5, 3), 2.4, 1.2)
    _torso(m, [(0.0,) + t0, (0.18,) + t1, (0.30,) + t2, (0.42,) + t3, (0.62,) + t4, (L,) + TORSO_G])
    _lanza(m, [_clave(0.00, t0, (-3.8, 18.6, 4.4), (0.0, 0.26, 1.0)),
               _clave(0.18, t1, (-4.8, 17.8, 3.4), (-0.75, 0.15, 0.62), (-1.0, -0.3, -0.6), (0.3, -0.95, 0.1)),
               _clave(0.30, t2, (-3.8, 18.0, 4.4), (0.0, 0.1, 1.0), (-1.0, -0.6, -0.3), (0.0, -0.95, 0.3)),
               _clave(0.42, t3, (-3.0, 18.0, 4.6), (0.85, 0.05, 0.5), (-0.8, -0.9, -0.1), (-0.3, -0.95, 0.1)),
               _clave(0.62, t4, (-3.0, 17.8, 4.4), (0.9, 0.0, 0.4), (-0.8, -0.9, -0.1), (-0.3, -0.95, 0.0)),
               _clave(L, TORSO_G, G_MANO, G_HACIA)],
          dist=[(0.0, -3.8), (0.18, -5.0), (0.42, -5.0), (0.62, -5.0), (L, DIST)])
    _pies(m, [(0.0, PIE_D), (0.20, PIE_D), (0.30, (-2.3, 1.2, -1.2)), (0.40, (-2.4, 0.0, 0.2)), (0.72, (-2.4, 0.0, 0.2)),
              (0.84, (-2.3, 1.0, -1.4)), (L, PIE_D)],
          [(0.0, (2.4, 0.0, 5.2)), (0.12, (2.4, 0.0, 5.2)), (0.24, (2.4, 1.2, 4.0)), (0.32, PIE_I), (L, PIE_I)],
          polo_d=(-0.4, 0.0, 0.9), polo_i=(0.4, 0.0, 0.9))
    return m


# la carga del fuerte: la lanza en alto por encima del hombro derecho, la punta hacia delante y abajo (las manos por encima)
TORSO_C = ((-28, -18, -10), (-2, -3, -4), 1.6, -0.6)
CARGA_MANO = (-5.2, 24.6, -0.6)
CARGA_HACIA = (0.0, -0.22, 1.0)
CARGA_FILO = (0.0, 1.0, 0.0)


def pesado_carga():
    """Cargando el fuerte: la lanza en alto como un arpon, el cuerpo echado atras y de lado; temblando un poco."""
    T = 1.2
    m = Mov("lanza_pesado_carga", T)
    g, inc, baja, adel = TORSO_C
    m.giro_f("cadera", lambda t: (inc[0], g[0], 0.0))
    m.mover("cadera", (0, (0.0, -baja, adel)), (T, (0.0, -baja, adel)))
    m.giro_f("cintura", lambda t: (inc[1], g[1], 0.0))
    m.giro_f("pecho", lambda t: (inc[2] + 0.6 * math.sin(2 * math.pi * 6 * t / T), g[2], 0.0))
    m.giro_f("cabeza", lambda t: (6.0, -(g[0] + g[1] + g[2]) * 0.85, 0.0))
    _, G, h, f, c = _clave(0.0, TORSO_C, CARGA_MANO, CARGA_HACIA, (-1.0, 0.3, -0.4), CARGA_FILO)
    G = np.array(_cabe(G, h, f))
    tiembla = lambda t: 0.15 * math.sin(2 * math.pi * 5 * t / T)  # noqa: E731
    m.arma("d", lambda t: G + (0.0, tiembla(t), 0.0), DM.n(h), DM.n(f), DM.n(c), marco="pecho")
    m.dos_manos(DIST, HOMBROS)
    m.vista = "lanza"
    m.espada = True
    return pies_quietos(m, ancho=2.4, delante_i=3.4, delante_d=-3.0, abre=22.0)


def pesado():
    """El fuerte: desde arriba, la estocada hacia delante y abajo con todo el cuerpo y un paso largo; se queda un instante y
    vuelve."""
    L = 1.1
    m = Mov("lanza_pesado", L, bucle=False)
    t1 = ((-32, -22, -14), (-4, -5, -6), 1.4, -1.0)
    t2 = ((-20, -10, -4), (12, 10, 8), 3.0, 2.6)
    t3 = ((-18, -8, -2), (14, 12, 10), 3.2, 3.0)
    t4 = ((-24, -14, -8), (8, 6, 4), 2.4, 1.4)
    _torso(m, [(0.0,) + TORSO_C, (0.06,) + t1, (0.16,) + t2, (0.30,) + t3, (0.62,) + t3, (0.84,) + t4, (L,) + TORSO_G])
    alto = (-1.0, 0.3, -0.4)
    _lanza(m, [_clave(0.00, TORSO_C, CARGA_MANO, CARGA_HACIA, alto, CARGA_FILO),
               _clave(0.06, t1, (-4.6, 26.0, -1.2), CARGA_HACIA, alto, CARGA_FILO),
               _clave(0.16, t2, (-2.6, 23.6, 4.2), (0.0, -0.34, 1.0), alto, CARGA_FILO),
               _clave(0.30, t3, (-2.2, 23.2, 4.6), (0.0, -0.36, 1.0), alto, CARGA_FILO),
               _clave(0.62, t3, (-2.2, 23.2, 4.6), (0.0, -0.36, 1.0), alto, CARGA_FILO),
               _clave(0.84, t4, (-5.0, 18.0, 2.0), (0.0, 0.1, 1.0)),
               _clave(L, TORSO_G, G_MANO, G_HACIA)],
          dist=[(0.0, DIST), (0.06, -8.0), (0.16, -4.0), (0.30, -3.6), (0.62, -3.6), (0.84, -6.0), (L, DIST)])
    _pies(m, [(0.0, (-2.4, 0.0, -3.0)), (L, PIE_D)],
          [(0.0, (2.4, 0.0, 3.4)), (0.06, (2.4, 0.0, 3.4)), (0.11, (2.5, 1.8, 4.6)), (0.17, (2.5, 0.0, 6.4)),
           (0.66, (2.5, 0.0, 6.4)), (0.86, (2.4, 1.0, 4.4)), (L, PIE_I)],
          polo_d=(-0.4, 0.0, 0.9), polo_i=(0.4, 0.0, 0.9))
    return m


def corriendo():
    """Corriendo: recoge la lanza y la mete al frente echandose encima, el cuerpo bajo; frena con las piernas abiertas."""
    L = 0.95
    m = Mov("lanza_corriendo", L, bucle=False)
    t0 = ((-6, -4, -2), (12, 8, 6), 1.4, 1.0)
    t1 = ((-30, -20, -14), (6, 4, 2), 2.2, 0.4)
    t2 = ((-22, -12, -6), (14, 10, 8), 3.4, 2.6)
    t3 = ((-22, -12, -6), (12, 9, 7), 3.2, 2.4)
    t4 = ((-28, -16, -10), (6, 5, 4), 2.2, 0.8)
    _torso(m, [(0.0,) + t0, (0.10,) + t1, (0.20,) + t2, (0.34,) + t3, (0.60,) + t4, (L,) + TORSO_G])
    _lanza(m, [(0.0, (-4.2, 15.6, 3.8), DM.al_pecho((0.55, 0.6, 0.58), *t0[:2]), DM.al_pecho((0.0, -0.7, 0.71), *t0[:2]),
                (-1.0, -0.5, -0.3)),
               _clave(0.10, t1, (-6.6, 16.8, -0.4), (0.0, 0.05, 1.0)),
               _clave(0.20, t2, (-3.8, 17.0, 4.6), (0.0, 0.0, 1.0)),
               _clave(0.34, t3, (-3.8, 17.0, 4.6), (0.0, 0.02, 1.0)),
               _clave(0.60, t4, (-5.4, 16.6, 1.8), (0.0, 0.1, 1.0)),
               _clave(L, TORSO_G, G_MANO, G_HACIA)],
          dist=[(0.0, DIST), (0.10, -8.0), (0.20, -3.8), (0.34, -3.8), (0.60, -6.0), (L, DIST)])
    _pies(m, [(0.0, (-2.3, 1.5, -3.0)), (0.10, (-2.3, 0.0, -1.6)), (0.40, (-2.3, 0.0, -1.6)), (L, PIE_D)],
          [(0.0, (2.3, 0.0, 2.4)), (0.12, (2.4, 1.8, 4.0)), (0.22, (2.4, 0.0, 6.4)), (0.60, (2.4, 0.0, 6.4)),
           (0.78, (2.4, 1.0, 4.0)), (L, PIE_I)],
          polo_d=(-0.4, 0.0, 0.9), polo_i=(0.4, 0.0, 0.9))
    return m


def todas():
    return [guardia(), llevar(), ligero_1(), ligero_2(), ligero_3(), pesado_carga(), pesado(), corriendo()]
