"""Lo que hace el caballero con el mandoble (parte 13a5; el formulario de los enemigos: "espadas grandes", "dos armas a la vez o
una a dos manos", "unos movimientos que flipas"): siempre a dos manos (la derecha junto a la guarda y la izquierda en el puno
por debajo, `Mov.dos_manos`), pesado y lento, con el cuerpo entero en cada golpe. La guardia (el mandoble delante en diagonal,
la punta arriba hacia el otro), llevarlo al andar (apoyado en el hombro derecho), los tres ligeros seguidos (el tajo en
diagonal desde el hombro derecho hasta abajo a la izquierda, el reves que sube de abajo a la izquierda hasta arriba a la derecha
y el golpe vertical de arriba abajo con un paso), la carga del fuerte (el mandoble en alto detras de la cabeza) y el fuerte (el
golpe vertical que llega hasta el suelo, con un paso largo) y el de correr (el salto con el golpe de arriba abajo). Mientras
golpea no le tambalean los golpes que recibe (`hiper`, como las armas colosales de Elden Ring).

Las manos van en los ejes del pecho (`dosmanos`: como si el cuerpo estuviera derecho, los hombros en (+-5, 22, 0)): el golpe
sale de lo que se tuercen la cadera, la cintura y el pecho, y los brazos (cortos, los del juego) solo llevan el mandoble delante
del pecho; cada punto se ajusta para que las dos manos lleguen (`dosmanos.cabe`).

Ejes: x a la izquierda, y arriba, z delante (pixeles). La hoja, el filo y el codo: hacia donde (los de la mano derecha).
"""
import math

import numpy as np

from movimientos import Mov, pies_quietos
from espada import _torso, _pies
import defensa as D
import dosmanos as DM

DIST = 3.8                      # de una mano a la otra, a lo largo del puno
HOMBROS = (1.3, -0.4, 1.4)      # lo que se meten los hombros (hacia dentro, abajo y delante)


def _cabe(G, h, f):
    return DM.cabe(G, h, f, DIST, HOMBROS)


def _n(v):
    return DM.n(v)


def _golpe(m, claves):
    """Las manos por claves (t, agarre, hoja, filo, codo) en los ejes del pecho: cada agarre ajustado para que lleguen."""
    DM.golpe(m, claves, DIST, HOMBROS, "mandoble")


# la guardia: el mandoble delante en diagonal, la punta arriba y hacia el otro
G_MANO = (0.4, 18.8, 6.0)
G_HOJA = (0.45, 0.45, 0.77)
G_FILO = (0.0, -0.86, 0.5)
G_CODO = (-1.0, -0.8, -0.1)
TORSO_G = ((-18, -10, -8), (3, 1, 0), 1.4, 0.0)
PIE_D, PIE_I = (-2.6, 0.0, -2.0), (2.6, 0.0, 2.4)

# arriba, sobre el hombro derecho (para el primer tajo y la carga): la hoja hacia atras y arriba
ARRIBA = ((-1.8, 23.0, 4.4), (-0.3, 0.62, -0.72), (-0.2, 0.75, 0.62), (-1.0, -0.2, -0.5))
# la carga del fuerte: en alto junto a la cabeza, la hoja hacia atras y arriba
CARGA = ((-2.6, 25.0, 3.6), (-0.25, 0.82, -0.5), (-0.1, 0.5, 0.86), (-1.0, 0.2, -0.3))
# abajo a la izquierda (el final del primero): la hoja hacia delante, a la izquierda y abajo
ABAJO_I = ((0.3, 17.0, 6.2), (0.55, -0.1, 0.83), (0.1, -0.99, -0.05), (-0.5, -1.0, 0.2))
# el final de los golpes de arriba abajo: la hoja casi recta en los ejes del pecho (el cuerpo echado hacia delante la baja
# hasta que la punta toca el suelo)
ABAJO = ((-0.2, 17.6, 6.8), (0.02, 0.2, 0.98), (0.0, -0.98, 0.2), (-0.8, -1.0, 0.1))
ABAJO_TORSO = ((-4, 0, 2), (14, 12, 10), 3.6, 3.0)

COMBATE = {"mandoble_ligero_1": {"corta": (0.42, 0.62), "avance": (0.30, 0.58, 0.55), "combo": (0.66, 0.90),
                                 "rodar": (0.70,), "hiper": (0.14, 0.62)},
           "mandoble_ligero_2": {"corta": (0.38, 0.58), "avance": (0.26, 0.54, 0.45), "combo": (0.62, 0.86),
                                 "rodar": (0.66,), "hiper": (0.12, 0.58)},
           "mandoble_ligero_3": {"corta": (0.50, 0.68), "avance": (0.36, 0.62, 0.85), "combo": (0.80, 1.06),
                                 "rodar": (0.80,), "hiper": (0.14, 0.68)},
           "mandoble_pesado_carga": {"rodar": (0.0,), "hiper": (0.0, 99.0)},
           "mandoble_pesado": {"corta": (0.10, 0.30), "avance": (0.06, 0.30, 0.95), "combo": (0.80, 1.10),
                               "rodar": (0.70,), "hiper": (0.0, 0.32)},
           "mandoble_corriendo": {"corta": (0.42, 0.60), "avance": (0.00, 0.50, 1.90), "combo": (0.84, 1.10),
                                  "rodar": (0.84,), "hiper": (0.10, 0.60)}}

# en guardia (bloqueando): el mandoble atravesado delante, de plano, la punta arriba a la izquierda
GUARDIA = D.Guardia("mandoble", (0.6, 20.2, 5.4), (0.78, 0.6, 0.18), (0.0, -0.3, 1.0), (-1.0, -0.8, -0.2),
                    G_MANO, G_HOJA, G_FILO, G_CODO, dos=(DIST, HOMBROS), vista="mandoble", ajustar=lambda G, h, f: _cabe(G, h, f),
                    empuje=(0.0, 0.8, -1.6), desvio_mano=(-1.2, 21.0, 5.2), desvio_hoja=(-0.7, 0.68, 0.22),
                    desvio_fin=(-1.0, 20.0, 5.0), desvio_hoja_fin=(-0.75, 0.6, 0.28))


def guardia():
    """Quieto con el mandoble en guardia: los pies abiertos (el izquierdo delante), el cuerpo de lado y el mandoble delante en
    diagonal, respirando hondo (pesa)."""
    T = 3.2
    m = Mov("mandoble_guardia", T)
    g, inc, baja, _ = TORSO_G
    m.giro_f("cadera", lambda t: (inc[0], g[0] + 1.2 * math.sin(2 * math.pi * t / T), 0.8 * math.sin(2 * math.pi * t / T)))
    m.mover("cadera", *[(k * T / 12, (0.0, -baja - 0.2 * math.cos(2 * math.pi * k / 12), 0.0)) for k in range(13)])
    m.giro_f("cintura", lambda t: (inc[1], g[1], -0.6 * math.sin(2 * math.pi * t / T)))
    m.giro_f("pecho", lambda t: (inc[2] + 1.5 * math.sin(2 * math.pi * 2 * t / T), g[2], 0.0))
    m.giro_f("cabeza", lambda t: (-4.0, -(g[0] + g[1] + g[2]) * 0.85 + 1.5 * math.sin(2 * math.pi * t / T + 1.0), 0.0))
    sube = lambda t: 0.3 * math.sin(2 * math.pi * 2 * t / T - 0.4)  # noqa: E731
    G = np.array(_cabe(G_MANO, G_HOJA, G_FILO))
    m.arma("d", lambda t: G + (0.0, sube(t), 0.0), _n(G_HOJA), _n(G_FILO), _n(G_CODO), marco="pecho")
    m.dos_manos(DIST, HOMBROS)
    m.vista = "mandoble"
    m.espada = True
    return pies_quietos(m, ancho=2.5, delante_i=2.4, delante_d=-2.0, abre=14.0)


def llevar():
    """Al andar o correr: apoyado en el hombro derecho, la hoja hacia atras y arriba, las dos manos delante del pecho (el juego
    lo pone en los dos brazos encima de trotar y correr)."""
    m = Mov("mandoble_llevar", 1.0, bucle=False)
    _golpe(m, [(0.0, (-1.2, 20.4, 5.2), (-0.36, 0.42, -0.83), (0.85, 0.2, -0.27), (-1.0, -0.6, 0.0))])
    return m


def _gt(t):
    return (t,) + TORSO_G


def ligero_1():
    """El primero: sube el mandoble sobre el hombro derecho y lo baja en diagonal hasta abajo a la izquierda con un paso,
    todo el cuerpo detras; se queda un instante abajo (pesa) y vuelve."""
    L = 1.2
    m = Mov("mandoble_ligero_1", L, bucle=False)
    _torso(m, [_gt(0.0),
               (0.30, (-30, -20, -16), (-2, -3, -4), 1.6, -0.6),
               (0.42, (-16, -8, -2), (4, 3, 4), 2.0, 0.6),
               (0.52, (4, 10, 14), (10, 8, 8), 2.8, 1.8),
               (0.62, (12, 16, 18), (12, 10, 8), 3.2, 2.2),
               (0.85, (12, 14, 16), (10, 8, 6), 3.0, 2.0),
               (1.20,) + TORSO_G])
    _golpe(m, [(0.00, G_MANO, G_HOJA, G_FILO, G_CODO),
               (0.30,) + ARRIBA,
               (0.42, (-1.6, 22.4, 6.4), (-0.1, 0.85, 0.5), (0.1, 0.5, -0.86), (-1.0, -0.4, -0.3)),
               (0.52, (-0.6, 19.6, 7.2), (0.25, 0.15, 0.95), (0.2, -0.98, 0.1), (-0.9, -0.8, -0.1)),
               (0.62,) + ABAJO_I,
               (0.85,) + ABAJO_I,
               (1.20, G_MANO, G_HOJA, G_FILO, G_CODO)])
    _pies(m, [(0.0, PIE_D), (0.40, PIE_D), (0.50, (-2.6, 1.6, 0.6)), (0.58, (-2.6, 0.0, 2.6)), (0.92, (-2.6, 0.0, 2.6)),
              (1.04, (-2.6, 1.2, 0.2)), (1.20, PIE_D)],
          [(0.0, PIE_I), (1.2, PIE_I)])
    return m


def ligero_2():
    """El segundo: desde abajo a la izquierda, el reves que sube en diagonal hasta arriba a la derecha (el cuerpo se tuerce
    al reves) y vuelve."""
    L = 1.15
    m = Mov("mandoble_ligero_2", L, bucle=False)
    _torso(m, [(0.00, (12, 14, 16), (10, 8, 6), 3.0, 2.0),
               (0.26, (16, 20, 22), (8, 6, 4), 2.8, 1.6),
               (0.38, (6, 6, 6), (4, 3, 2), 2.4, 1.6),
               (0.48, (-14, -12, -10), (-2, -3, -4), 2.0, 1.4),
               (0.58, (-26, -20, -18), (-4, -5, -6), 1.8, 1.0),
               (0.80, (-26, -18, -16), (-2, -3, -4), 1.7, 0.8),
               (1.15,) + TORSO_G])
    _golpe(m, [(0.00,) + ABAJO_I,
               (0.26, (1.0, 16.6, 5.8), (0.75, -0.45, 0.48), (0.4, 0.85, -0.2), (-0.6, -1.0, 0.2)),
               (0.38, (0.4, 17.8, 7.2), (0.35, -0.1, 0.93), (0.1, 0.99, 0.05), (-0.8, -0.8, 0.0)),
               (0.48, (-1.0, 20.4, 6.8), (-0.25, 0.55, 0.8), (-0.2, 0.8, -0.5), (-1.0, -0.6, -0.2)),
               (0.58, (-1.8, 22.6, 5.0), (-0.45, 0.75, -0.48), (0.1, 0.5, 0.86), (-1.0, -0.3, -0.4)),
               (0.80, (-1.8, 22.4, 4.8), (-0.4, 0.7, -0.58), (0.1, 0.6, 0.8), (-1.0, -0.3, -0.4)),
               (1.15, G_MANO, G_HOJA, G_FILO, G_CODO)])
    _pies(m, [(0.0, (-2.6, 0.0, 2.6)), (0.30, (-2.6, 0.0, 2.6)), (0.42, (-2.6, 1.4, 0.4)), (0.52, PIE_D), (1.15, PIE_D)],
          [(0.0, PIE_I), (1.15, PIE_I)])
    return m


def ligero_3():
    """El tercero: el mandoble sube por encima de la cabeza y cae recto de arriba abajo con un paso largo hasta casi el suelo;
    se levanta despacio."""
    L = 1.4
    m = Mov("mandoble_ligero_3", L, bucle=False)
    _torso(m, [(0.00, (-26, -18, -16), (-2, -3, -4), 1.7, 0.8),
               (0.34, (-12, -6, -4), (-6, -8, -10), 1.2, -0.4),
               (0.50, (-6, -2, 0), (6, 6, 8), 2.4, 1.4),
               (0.60, (-4, 0, 2), (12, 10, 8), 3.2, 2.6),
               (0.68,) + ABAJO_TORSO,
               (0.95,) + ABAJO_TORSO,
               (1.40,) + TORSO_G])
    _golpe(m, [(0.00, (-1.8, 22.4, 4.8), (-0.4, 0.7, -0.58), (0.1, 0.6, 0.8), (-1.0, -0.3, -0.4)),
               (0.34, (-0.6, 24.2, 3.8), (-0.05, 0.55, -0.83), (0.0, 0.83, 0.55), (-1.0, 0.2, -0.3)),
               (0.50, (-0.4, 22.6, 7.0), (0.0, 0.9, 0.44), (0.0, 0.44, -0.9), (-1.0, -0.4, -0.2)),
               (0.60, (-0.2, 19.0, 7.4), (0.02, 0.3, 0.95), (0.0, -0.95, 0.3), (-0.9, -0.9, 0.0)),
               (0.68,) + ABAJO,
               (0.95,) + ABAJO,
               (1.40, G_MANO, G_HOJA, G_FILO, G_CODO)])
    _pies(m, [(0.0, PIE_D), (0.48, PIE_D), (0.56, (-2.7, 1.6, 1.4)), (0.64, (-2.7, 0.0, 4.4)), (1.04, (-2.7, 0.0, 4.4)),
              (1.20, (-2.6, 1.2, 1.0)), (1.40, PIE_D)],
          [(0.0, PIE_I), (1.4, PIE_I)])
    return m


def pesado_carga():
    """Cargando el fuerte: el mandoble en alto detras de la cabeza (la punta hacia atras y abajo), el cuerpo echado hacia atras
    y torcido, las piernas abiertas; temblando un poco del peso."""
    T = 1.2
    m = Mov("mandoble_pesado_carga", T)
    m.giro_f("cadera", lambda t: (-3.0, -26.0, 0.0))
    m.mover("cadera", (0, (0.0, -2.0, -0.8)), (T, (0.0, -2.0, -0.8)))
    m.giro_f("cintura", lambda t: (-4.0, -14.0, 0.0))
    m.giro_f("pecho", lambda t: (-8.0 + 0.7 * math.sin(2 * math.pi * 6 * t / T), -10.0, 0.0))
    m.giro_f("cabeza", lambda t: (14.0, 44.0, 0.0))
    tiembla = lambda t: 0.18 * math.sin(2 * math.pi * 5 * t / T)  # noqa: E731
    G = np.array(_cabe(*CARGA[:3]))
    m.arma("d", lambda t: G + (0.0, tiembla(t), 0.0), _n(CARGA[1]), _n(CARGA[2]), _n(CARGA[3]), marco="pecho")
    m.dos_manos(DIST, HOMBROS)
    m.vista = "mandoble"
    m.espada = True
    return pies_quietos(m, ancho=2.8, delante_i=3.0, delante_d=-2.6, abre=16.0)


def pesado():
    """El fuerte: desde detras de la cabeza, el golpe vertical con todo el cuerpo y un paso largo; la punta llega al suelo y se
    queda un momento; se levanta."""
    L = 1.5
    m = Mov("mandoble_pesado", L, bucle=False)
    _torso(m, [(0.00, (-26, -14, -10), (-3, -4, -8), 2.0, -0.8),
               (0.10, (-14, -6, -4), (4, 4, 4), 2.4, 0.6),
               (0.20, (-6, -2, 0), (12, 10, 8), 3.4, 2.6),
               (0.30,) + ABAJO_TORSO,
               (0.80,) + ABAJO_TORSO,
               (1.50,) + TORSO_G])
    _golpe(m, [(0.00,) + CARGA,
               (0.10, (-0.4, 23.2, 7.0), (0.0, 0.95, 0.3), (0.0, 0.3, -0.95), (-1.0, -0.3, -0.2)),
               (0.20, (-0.2, 19.2, 7.4), (0.02, 0.3, 0.95), (0.0, -0.95, 0.3), (-0.9, -0.9, 0.0)),
               (0.30,) + ABAJO,
               (0.80,) + ABAJO,
               (1.50, G_MANO, G_HOJA, G_FILO, G_CODO)])
    _pies(m, [(0.0, (-2.8, 0.0, -2.6)), (0.08, (-2.8, 0.0, -2.6)), (0.16, (-2.8, 1.8, 1.0)), (0.24, (-2.8, 0.0, 4.6)),
              (0.95, (-2.8, 0.0, 4.6)), (1.20, (-2.7, 1.2, 1.0)), (1.50, PIE_D)],
          [(0.0, (2.8, 0.0, 3.0)), (1.5, PIE_I)])
    return m


def corriendo():
    """Corriendo: un salto con el mandoble en alto y el golpe de arriba abajo al caer; frena con las piernas abiertas."""
    L = 1.3
    m = Mov("mandoble_corriendo", L, bucle=False)
    _torso(m, [(0.00, (-6, -4, -4), (12, 8, 6), 1.4, 1.0),
               (0.16, (-16, -10, -8), (-2, -4, -6), -0.6, 0.4),
               (0.30, (-14, -8, -6), (-6, -8, -10), -1.8, 0.0),
               (0.44, (-6, -2, 0), (10, 8, 6), 2.4, 2.4),
               (0.54,) + ABAJO_TORSO,
               (0.90,) + ABAJO_TORSO,
               (1.30,) + TORSO_G])
    _golpe(m, [(0.00, (-1.2, 20.4, 5.2), (-0.36, 0.42, -0.83), (0.85, 0.2, -0.27), (-1.0, -0.6, 0.0)),
               (0.16, (-1.0, 23.6, 4.0), (-0.1, 0.45, -0.89), (0.0, 0.89, 0.45), (-1.0, 0.1, -0.3)),
               (0.30, (-0.6, 24.8, 3.6), (-0.05, 0.2, -0.98), (0.0, 0.98, 0.2), (-1.0, 0.3, -0.3)),
               (0.44, (-0.3, 21.0, 7.4), (0.0, 0.6, 0.8), (0.0, -0.8, 0.6), (-0.9, -0.7, -0.1)),
               (0.54,) + ABAJO,
               (0.90,) + ABAJO,
               (1.30, G_MANO, G_HOJA, G_FILO, G_CODO)])
    # (el salto: los dos pies en el aire de 0,16 a 0,46; cae con el izquierdo delante)
    _pies(m, [(0.0, (-2.4, 0.0, 2.2)), (0.12, (-2.4, 0.4, 0.0)), (0.30, (-2.6, 3.2, -1.0)), (0.46, (-2.8, 0.0, -1.6)),
              (1.0, (-2.8, 0.0, -1.6)), (1.30, PIE_D)],
          [(0.0, (2.4, 1.6, -2.4)), (0.12, (2.4, 0.0, -0.6)), (0.30, (2.6, 3.0, 2.6)), (0.46, (2.8, 0.0, 3.4)),
           (1.0, (2.8, 0.0, 3.4)), (1.30, PIE_I)])
    return m


def todas():
    return [guardia(), llevar(), ligero_1(), ligero_2(), ligero_3(), pesado_carga(), pesado(), corriendo()]
