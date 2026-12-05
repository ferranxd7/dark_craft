"""Las animaciones del caballero gigante (parte 13h1): el esqueleto del caballero acorazado (el del soldado: valen sus
herramientas y lo que le pasa) con la alabarda, despacio y con todo el peso. En el juego el cuerpo va al doble (`escala` 2/16):
todo se hace en los pixeles de su cuerpo y lo que va en bloques del mundo (lo que anda en cada vuelta, la `zancada`, y lo que se
echa adelante en los golpes) se pasa al doble. Con el prefijo "dos_" (la alabarda a dos manos: valen las reacciones del
caballero con el mandoble):

    dos_quieto   de centinela (6 s): la alabarda de pie a su derecha, el regaton en el suelo junto al pie y la mano abajo, en el
                 puno; la izquierda cuelga; respira despacio y mira por aqui y por alla, sin prisa
    dos_andar    la ronda (1,6 bloques por segundo, una vuelta en 1,7 s): pasos largos y lentos, la alabarda de pie en la mano
    dos_correr   a por alguien (4,6 bloques por segundo): la alabarda cruzada delante con las dos manos
    dos_alerta   al ver a alguien (1,5 s): levanta la alabarda del suelo, la coge con la izquierda, la baja hacia el enemigo y
                 se planta de un pisoton en la guardia
    dos_guardia  la guardia (en bucle): agachado, el pie izquierdo delante y la alabarda al frente, la punta al pecho de un hombre
    dos_guardia_andar[_i, _d, _a]  andar en guardia (para rodear, acercarse y apartarse)
    muerte       la del soldado, mas despacio (cae de rodillas y se derrumba de cara al suelo: tarda lo que tarda algo tan grande)
y lo del soldado y del caballero que vale tal cual (`bloquear`, que el animador busca siempre; el tambaleo, desviado y el paso
atras a dos manos).

Para el juego, en `combate` de cada clip: `pisadas` (en las de andar: cuando pisa cada pie, en fraccion de la vuelta: el suelo
tiembla, sale el polvo y suena el paso), `impactos` (en las de una vez: cuando da contra el suelo con todo el cuerpo: al caer de
rodillas, al derrumbarse) y `pisotones` (cuando pisa con todo su peso, con que pie y lo fuerte: el de la alerta). Su pelea (parte
13h2: el barrido, el reves, el golpe de arriba abajo, la estocada y el pisoton), en `gigante_pelea.py`; van en el mismo JSON.

    python3 tools/enemigos/gigante_mov.py                            # assets/darkcraft/animaciones/caballero_gigante.json
    python3 tools/enemigos/gigante_mov.py --vistas DIR [--solo ...]   # tiras de fotogramas con la alabarda de verdad
    python3 tools/enemigos/gigante_mov.py --alcance                  # lo que le falta a cada mano y donde queda el regaton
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
import dosmanos as DM  # noqa: E402
import gigante as G  # noqa: E402
import hueco as H  # noqa: E402
import hueco_mov as HM  # noqa: E402
from movimientos import Mov  # noqa: E402

FPS = HM.FPS
TOBILLO = HM.TOBILLO_Y
ESCALA = G.ESCALA           # lo que mide el cuerpo en el juego (el doble)
DIST = -7.0                 # la mano izquierda, 7 mas arriba en el asta (en su puno de cuero)
HOMBROS = (0.6, -0.2, 0.9)  # los hombros metidos al cogerla con las dos manos
REGATON = 15.2              # del agarre al regaton
PUNTA = 22.2                # del agarre a la punta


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


def gigante(m):
    """Lo del mundo, al doble: lo que anda en cada vuelta."""
    if m.zancada:
        m.zancada *= ESCALA
    return m


def marcha(nombre, vel, vuelta, **kw):
    """La marcha del soldado a `vel` bloques por segundo del mundo (en sus pixeles, la mitad)."""
    return gigante(HM.marcha(nombre, vel / ESCALA, vuelta, **kw))


# ------------------------------------------------------------------ las manos

def _mano_cuerpo(m, lado, claves):
    """Una mano por claves (t, agarre, hoja, filo, codo) en los ejes del cuerpo (la alabarda de pie en el suelo: no se mueve con
    lo que respira el pecho)."""
    m.arma(lado, [(t, g) for t, g, _, _, _ in claves], [(t, h) for t, _, h, _, _ in claves],
           [(t, f) for t, _, _, f, _ in claves], [(t, c) for t, _, _, _, c in claves], marco=None)


def _mano_pecho(m, lado, claves):
    m.arma(lado, [(t, g) for t, g, _, _, _ in claves], [(t, h) for t, _, h, _, _ in claves],
           [(t, f) for t, _, _, f, _ in claves], [(t, c) for t, _, _, _, c in claves], marco="pecho")


def _dos(m, claves, dist=DIST):
    """Las dos manos en el asta (ejes del pecho): la izquierda, `dist` mas arriba."""
    _mano_pecho(m, "d", claves)
    m.dos_manos(dist=dist, hombros=HOMBROS)


def _fija(p, desp=(0.0, 0.0, 0.0)):
    return HM._fija(p, desp)


# las posturas (el agarre, la hoja, hacia donde va la hoja de hacha —su "filo"— y el codo)
# de pie a su derecha: el regaton en el suelo junto al pie; la hoja de hacha hacia delante y afuera (el pico, hacia atras: lejos
# del yelmo) y el asta algo abierta (ejes del cuerpo)
Q_REPOSO = postura((-4.6, 15.3, 0.95), (-0.1, 0.99, 0.08), (-0.4, 0.0, 0.92), (-0.45, -0.25, -0.85))
IZQ_COLGANDO = postura((4.45, 15.4, 0.7), (0.05, -0.2, 0.98), (0.0, -0.98, -0.2), (0.3, -0.6, -0.7))
# llevandola de pie al andar (ejes del pecho): la mano algo mas arriba (el regaton no toca el suelo)
Q_LLEVAR = postura((-4.9, 16.9, 2.2), (-0.1, 0.98, 0.18), (-0.4, 0.0, 0.92), (-0.5, -0.3, -0.8))
IZQ_ANDAR = postura((4.5, 15.7, 0.9), (0.05, -0.2, 0.98), (0.0, -0.98, -0.2), (0.3, -0.6, -0.7))
# cruzada delante, corriendo (la cabeza arriba a la izquierda)
_H_CRUZ = nrm((0.42, 0.85, 0.3))
Q_CRUZADA = ((-3.0, 17.4, 5.4), _H_CRUZ, orto(_H_CRUZ, (0.0, -0.3, 1.0)), (-0.9, -0.5, -0.3))

# la guardia: de lado (el hombro izquierdo delante), agachado; la alabarda al frente con la punta hacia el pecho de un hombre
# (en sus pixeles: unos 10 de alto a unos 26 delante) y la hoja de hacha hacia su derecha
GG_GIROS = (-20.0, -10.0, -6.0)        # (lo que se vuelven la cadera, la cintura y el pecho)
GG_INC = (6.0, 4.0, 6.0)               # (lo que se inclinan)
GG_CADERA = (0.0, -2.0, 0.0)
GG_PIE_D, GG_PIE_I = (-2.3, TOBILLO, -2.8), (2.4, TOBILLO, 2.9)
GG_CABEZA = (-6.0, 18.0, 2.0)
GG_CUELLO = (4.0, 6.0, 0.0)


def _gg(hacia, filo):
    return DM.al_pecho(hacia, GG_GIROS, GG_INC), DM.al_pecho(filo, GG_GIROS, GG_INC)


def _guardia_punto():
    """El agarre de la guardia (ejes del pecho) y la hoja hacia el pecho de un hombre delante."""
    return (-2.4, 18.0, 3.2)


_HG, _FG = _gg(nrm((0.08, -0.24, 0.97)), (-1.0, -0.3, 0.0))
Q_GUARDIA = (_guardia_punto(), nrm(_HG), orto(_HG, _FG), (-1.0, -0.5, -0.5))
_HA, _FA = _gg(nrm((-0.05, 0.95, 0.3)), (-0.2, -0.3, 0.95))
Q_ALTA = ((-3.4, 21.0, 4.4), nrm(_HA), orto(_HA, _FA), (-1.0, -0.3, -0.3))


# ------------------------------------------------------------------ las suyas

def dos_quieto():
    """De centinela (6 s): la alabarda de pie a su derecha con el regaton en el suelo; respira despacio (el pecho se le hincha),
    pasa el peso de un pie a otro y mira por aqui y por alla."""
    T = 6.0
    m = Mov("dos_quieto", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 24, (0.22 * r(k * T / 24), -0.45 - 0.08 * r(k * T / 24, 2, 0.6), 0.0)) for k in range(25)])
    m.giro_f("cadera", lambda t: (1.0, 2.0 * r(t), 1.1 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (0.5, -1.0 * r(t), -0.6 * r(t, 1, 0.5)))
    m.giro_f("pecho", lambda t: (-2.0 + 1.1 * r(t, 2) + 0.3 * r(t, 5, 1.1), -0.8 * r(t), -0.4 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (1.0 + 0.4 * r(t, 2, 0.8), 0.0, 0.0))
    m.giro_f("cabeza", lambda t: (-2.0 + 1.0 * r(t, 2, 1.4), 14.0 * r(t, 1, 1.8) + 3.0 * r(t, 3, 0.3), 1.0 * r(t, 1, 0.2)))
    # (la alabarda no se mueve: el regaton en el suelo; la mano la aprieta un poco al respirar)
    _mano_cuerpo(m, "d", [(0.0,) + Q_REPOSO, (T / 2,) + _fija(Q_REPOSO, (0.0, 0.05, 0.0)), (T,) + Q_REPOSO])
    _mano_cuerpo(m, "i", [(0.0,) + IZQ_COLGANDO, (T / 2,) + _fija(IZQ_COLGANDO, (0.05, -0.12, 0.1)), (T,) + IZQ_COLGANDO])
    return HM.pies_quietos(m, d=(-2.15, -0.25), i=(2.1, 0.3), polo_abre=12.0)


def dos_andar():
    """La ronda: pasos largos y lentos (1,6 bloques por segundo del mundo, una vuelta en 1,7 s), pesado y derecho; la alabarda de
    pie en la mano se mece con los pasos y la izquierda va y viene."""
    m = marcha("dos_andar", 1.6, 1.7, apoyo=0.64, paso=1.35, baja=0.95, bote=0.38, giro_cadera=7.0, inclina=3.0)
    T = m.largo
    _mano_pecho(m, "d", [(k * T / 4,) + _fija(Q_LLEVAR, (0.0, 0.12 * math.sin(math.pi * k / 2), 0.35 * math.cos(math.pi * k / 2)))
                         for k in range(5)])
    _mano_pecho(m, "i", [(k * T / 4,) + _fija(IZQ_ANDAR, (0.0, 0.2 * abs(math.sin(math.pi * k / 2)), -1.2 * math.cos(math.pi * k / 2)))
                         for k in range(5)])
    return m


def dos_correr():
    """A por alguien (4,6 bloques por segundo del mundo): pesado, echado hacia delante, la alabarda cruzada delante."""
    m = marcha("dos_correr", 4.6, 0.95, apoyo=0.42, paso=2.6, baja=1.6, bote=0.62, giro_cadera=7.0, inclina=12.0)
    T = m.largo
    _dos(m, [(k * T / 4,) + _fija(Q_CRUZADA, (0.15 * math.cos(math.pi * k / 2), 0.35 * math.sin(math.pi * k / 2), 0.0))
             for k in range(5)])
    return m


def dos_guardia():
    """La guardia (en bucle, 2,8 s): de lado y agachado, la alabarda al frente; respira hondo y la punta se mece un poco."""
    T = 2.8
    m = Mov("dos_guardia", T)
    r = _r(T)
    m.mover("cadera", *[(k * T / 12, (0.0, GG_CADERA[1] - 0.14 * r(k * T / 12, 2), GG_CADERA[2])) for k in range(13)])
    m.giro_f("cadera", lambda t: (GG_INC[0], GG_GIROS[0], 0.0))
    m.giro_f("cintura", lambda t: (GG_INC[1], GG_GIROS[1], 0.0))
    m.giro_f("pecho", lambda t: (GG_INC[2] + 1.2 * r(t, 2), GG_GIROS[2], 0.0))
    m.giro_f("cuello", lambda t: GG_CUELLO)
    m.giro_f("cabeza", lambda t: tuple(np.array(GG_CABEZA) + np.array((0.8 * r(t, 2), 1.5 * r(t), 0.0))))
    g, h, f, c = Q_GUARDIA
    _dos(m, [(k * T / 8, tuple(np.asarray(g) + np.asarray(h) * 0.5 * r(k * T / 8, 1) + np.array([0.0, 0.15 * r(k * T / 8, 2), 0.0])),
              h, f, c) for k in range(9)])
    a = math.radians(14.0)
    m.ik("pierna_d", GG_PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", GG_PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


ALERTA_PISOTON = 1.08


def dos_alerta():
    """Al ver a alguien (1,5 s): levanta la alabarda del suelo con la derecha, la coge con la izquierda, la baja hacia el enemigo y
    se planta en la guardia de un pisoton (el pie izquierdo delante: el suelo tiembla)."""
    L = 1.5
    m = Mov("dos_alerta", L, bucle=False)
    t1, t2 = 0.75, ALERTA_PISOTON
    m.mover("cadera", (0.0, (0.0, -0.45, 0.0)), (0.2, (0.0, -0.25, -0.15)), (t1, (0.0, -0.7, 0.1)),
            (t2, (0.0, GG_CADERA[1] - 0.35, GG_CADERA[2])), (t2 + 0.18, GG_CADERA), (L, GG_CADERA))
    m.giro("cadera", (0.0, (1.0, 0.0, 0.0)), (0.2, (-1.5, 2.0, 0.0)), (t1, (2.0, -8.0, 0.0)), (t2, (GG_INC[0] + 1.0, GG_GIROS[0], 0.0)),
           (L, (GG_INC[0], GG_GIROS[0], 0.0)))
    m.giro("cintura", (0.0, (0.5, 0.0, 0.0)), (0.2, (-1.0, 0.0, 0.0)), (t1, (2.0, -4.0, 0.0)), (t2, (GG_INC[1], GG_GIROS[1], 0.0)),
           (L, (GG_INC[1], GG_GIROS[1], 0.0)))
    m.giro("pecho", (0.0, (-2.0, 0.0, 0.0)), (0.2, (-5.0, 0.0, 0.0)), (t1, (2.0, -3.0, 0.0)), (t2, (GG_INC[2] + 2.0, GG_GIROS[2], 0.0)),
           (L, (GG_INC[2], GG_GIROS[2], 0.0)))
    m.giro("cuello", (0.0, (1.0, 0.0, 0.0)), (0.15, (-3.0, 0.0, 0.0)), (t1, (2.0, 3.0, 0.0)), (L, GG_CUELLO))
    m.giro("cabeza", (0.0, (-2.0, 0.0, 0.0)), (0.15, (-10.0, 0.0, 2.0)), (0.45, (-8.0, 8.0, 0.0)), (t1, (-6.0, 14.0, 0.0)),
           (L, GG_CABEZA))
    # la derecha: del reposo (en los ejes del pecho, como queda alli) arriba y a la guardia; la izquierda la coge en alto
    esq = K.esqueleto()
    reposo_pecho = _al_pecho_de(Q_REPOSO, esq)
    claves_d = [(0.0,) + reposo_pecho, (0.22,) + _fija(reposo_pecho, (0.2, 2.2, 0.8)), (0.5,) + Q_ALTA, (t1,) + Q_ALTA,
                (t2,) + Q_GUARDIA, (L,) + Q_GUARDIA]
    _mano_pecho(m, "d", claves_d)
    # (la izquierda: colgando hasta que la coge, a los 0,5; despues, `DIST` mas arriba en el asta, siguiendo a la derecha)
    cd = A.Curva([(c[0], c[1]) for c in claves_d])
    ch = A.Curva([(c[0], c[2]) for c in claves_d])
    cf = A.Curva([(c[0], c[3]) for c in claves_d])
    claves_i = [(0.0,) + _al_pecho_de(IZQ_COLGANDO, esq), (0.25,) + _fija(_al_pecho_de(IZQ_COLGANDO, esq), (-0.6, 2.4, 2.6))]
    for t in np.arange(0.5, L + 1e-6, 0.05):
        gd = np.asarray(cd(t))
        hd = np.asarray(ch(t))
        hd = hd / np.linalg.norm(hd)
        claves_i.append((float(t), tuple(gd - hd * DIST), tuple(hd), orto(hd, cf(t)), (0.9, -0.5, -0.3)))
    _mano_pecho(m, "i", claves_i)
    m.hombros([(0.0, (0.0, 0.0, 0.0)), (0.4, (0.0, 0.0, 0.0)), (0.6, HOMBROS), (L, HOMBROS)])
    a = math.radians(14.0)
    s1 = lambda t: A.suave((t - 0.78) / (t2 - 0.78))  # noqa: E731
    m.ik("pierna_d", lambda t: np.array([-2.15 + (GG_PIE_D[0] + 2.15) * A.suave((t - 0.3) / 0.35),
                                         TOBILLO + 0.9 * math.sin(math.pi * min(1, max(0, (t - 0.3) / 0.35))),
                                         -0.25 + (GG_PIE_D[2] + 0.25) * A.suave((t - 0.3) / 0.35)]),
         (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([2.1 + (GG_PIE_I[0] - 2.1) * s1(t), TOBILLO + 1.6 * math.sin(math.pi * s1(t)) ** 0.7,
                                        0.3 + (GG_PIE_I[2] - 0.3) * s1(t)]), (math.sin(a), 0.0, math.cos(a)))
    return m


def _al_pecho_de(p, esq):
    """Una postura de los ejes del cuerpo pasada a los del pecho del reposo (el pecho apenas se mueve; la cadera, 0,45 mas baja:
    el pecho tambien)."""
    return _fija(p, (0.0, 0.45, 0.0))


def dos_andares():
    """Andar en guardia hacia delante, a los lados y atras (1,2 bloques por segundo del mundo; atras, 1)."""
    Gd = dict(pies=(GG_PIE_D, GG_PIE_I), cadera=GG_CADERA,
              giros={"cadera": (GG_INC[0], GG_GIROS[0], 0.0), "cintura": (GG_INC[1], GG_GIROS[1], 0.0),
                     "pecho": (GG_INC[2], GG_GIROS[2], 0.0), "cuello": GG_CUELLO},
              cabeza=GG_CABEZA, manos=_manos_guardia, T=1.25, apoyo=0.58, paso=1.3)
    out = []
    for nombre, dx, dz, vel in (("dos_guardia_andar", 0.0, 1.0, 1.2), ("dos_guardia_andar_i", 1.0, 0.0, 1.2),
                                ("dos_guardia_andar_d", -1.0, 0.0, 1.2), ("dos_guardia_andar_a", 0.0, -1.0, 1.0)):
        out.append(gigante(AM._andar_guardia(nombre, dx, dz, vel=vel / ESCALA, **Gd)))
    return out


def _manos_guardia(m, T):
    _dos(m, [(k * T / 4,) + _fija(Q_GUARDIA, (0.0, 0.18 * math.cos(math.pi * k), 0.0)) for k in range(5)])


class _Estirada:
    """Una animacion mas despacio (lo grande cae mas despacio): la misma, con el tiempo estirado `k` veces."""

    def __init__(self, m, k, nombre=None):
        self.m, self.k = m, k
        self.nombre = nombre or m.nombre
        self.largo = m.largo * k
        self.bucle, self.fase, self.zancada = m.bucle, m.fase, m.zancada
        self._agarres = {}

    def pose(self, t, esq):
        p = self.m.pose(t / self.k, esq)
        self._agarres = self.m._agarres
        return p


MUERTE_K = 1.35


def muerte():
    return _Estirada(HM.muerte(), MUERTE_K)


def propias():
    return [dos_quieto(), dos_andar(), dos_correr(), dos_guardia(), dos_alerta()] + dos_andares()


DEL_SOLDADO = ("bloquear",)
DEL_CABALLERO = ("dos_tambaleo", "dos_tambaleo_fuerte", "dos_desviado", "dos_paso_atras")


def prestadas():
    import caballero_pelea as CP
    import hueco_pelea as P
    return [m for m in P.todas() if m.nombre in DEL_SOLDADO] + [m for m in CP.todas() if m.nombre in DEL_CABALLERO]


def todas():
    import gigante_pelea as GP
    return propias() + [muerte()] + prestadas() + GP.todas()


def combate():
    """Lo que usa el juego de cada clip: lo de las prestadas (el avance, al doble) y las pisadas y los impactos."""
    import caballero_pelea as CP
    out = {}
    for k, v in CP.COMBATE.items():
        if k in DEL_CABALLERO:
            d = dict(v)
            if "avance" in d:
                av = list(d["avance"])
                for j in range(2, len(av), 3):
                    av[j] *= ESCALA
                d["avance"] = tuple(av)
            out[k] = d
    for n in ("dos_andar", "dos_correr", "dos_guardia_andar", "dos_guardia_andar_i", "dos_guardia_andar_d", "dos_guardia_andar_a"):
        out[n] = {"pisadas": (0.0, 0.5)}
    # (al caer: las rodillas en el suelo y el cuerpo; en la alerta, el pisoton del pie izquierdo, menos fuerte que el de la pelea)
    out["muerte"] = {"impactos": (0.62 * MUERTE_K, 1.17 * MUERTE_K)}
    out["dos_alerta"] = {"pisotones": (ALERTA_PISOTON, 1.0, 0.6)}
    # (su pelea, parte 13h2: el avance ya va en bloques del mundo)
    import gigante_pelea as GP
    out.update(GP.COMBATE)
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
    ruta = os.path.join(H.ASSETS, "animaciones", G.NOMBRE + ".json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    print("animaciones del caballero gigante: %d (%d KB) -> %s" % (len(clips), os.path.getsize(ruta) // 1024,
                                                                  os.path.relpath(ruta, H.RAIZ)))


# ------------------------------------------------------------------ ver sin el juego

def alcance(m, n=30):
    """Lo que le falta a cada mano para llegar a donde se pide (pixeles; lo peor de n momentos) y lo mas alto y lo mas bajo del
    regaton (en el reposo tiene que tocar el suelo: 0)."""
    esq = K.esqueleto()
    rest = {l: np.array([s * H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]]) for l, s in (("d", -1), ("i", 1))}
    peor = {}
    reg = []
    for k in range(n + 1):
        t = m.largo * k / n
        pose = m.pose(t, esq)
        mundo = esq.mundo(pose)
        for lado, p in m._agarres.items():
            q = esq.punto(mundo, "mano_" + lado, rest[lado])
            dd = float(np.linalg.norm(q - p))
            if dd > peor.get(lado, (0.0, 0.0))[0]:
                peor[lado] = (dd, t)
        mm = mundo["mano_d"]
        R = mm[:3, :3]
        o = (mm @ np.array([*rest["d"], 1.0]))[:3]
        reg.append(float((o + R @ np.array([0.0, 0.0, -REGATON]))[1]))
    return peor, (min(reg), max(reg))


_CACHE = {}
CAMS = {"lado": ((-4.4, 1.5, 0.4), (0, 1.15, 0.4)), "tres_cuartos": ((-3.0, 1.85, 3.4), (0, 1.15, 0.3)),
        "frente": ((0.3, 1.5, 4.4), (0, 1.15, 0.2)), "detras": ((1.2, 1.7, -4.0), (0, 1.15, 0)),
        "arriba": ((-0.8, 3.6, 1.6), (-0.1, 1.6, 0.0)), "izquierda": ((4.4, 1.5, 0.6), (0, 1.15, 0.3))}


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), nombre=None):
    import tirador_mov as TM
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = K.esqueleto()
    if "cuerpo" not in _CACHE:
        ps, tex = G.hacer()
        _CACHE["cuerpo"] = (ps, tex)
    ps, tex = _CACHE["cuerpo"]
    filas = []
    for k in camaras:
        cam, mira = CAMS[k]
        cuadros = []
        for j in range(n):
            t = m.largo * j / (n if m.bucle else max(1, n - 1))
            pose = m.pose(t, esq)
            tris, atlas = TM.escena(esq, pose, ps, tex, {"d": "alabarda"})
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
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            tira(m, carpeta, camaras=cams)
            print("vista", m.nombre)
    elif "--alcance" in sys.argv:
        for m in propias():
            if solo and m.nombre not in solo:
                continue
            peor, reg = alcance(m)
            print("%-22s le falta %s  regaton y %.2f..%.2f" % (m.nombre, {k: (round(v[0], 2), round(v[1], 2)) for k, v in peor.items()},
                                                             reg[0], reg[1]))
    else:
        guardar()
