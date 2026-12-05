"""La pelea del perro de guerra (parte 13g2; el formulario de los enemigos de la Ciudad Portuaria: "los perros envenenan"): sus
animaciones de ataque, como las de un perro de presa de verdad (un mastin que se lanza, muerde, tira y sacude): el mordisco (se
encoge, se lanza con las de delante y muerde con la cabeza algo ladeada, da un tiron y se rehace), la dentellada (el segundo de la
tanda: vuelve a lanzarse, por el otro lado), la sacudida (muerde, se aferra y sacude la cabeza de lado a lado tirando hacia atras,
suelta y recula) y el salto (desde lejos: se agacha, salta al cuello con las de delante por delante y la boca abierta, muerde en
el aire y cae). El cuerpo y las patas por claves; las patas apoyadas, en el mundo, con lo que se echa adelante el cuerpo (el
`avance` del clip) restado: asi no resbalan. `perro_mov.todas()` las junta con las demas.

    python3 tools/enemigos/perro_pelea.py --vistas DIR [--solo mordisco,...] [--n 8] [--camaras lado,tres_cuartos,...]
    python3 tools/enemigos/perro_pelea.py --alcance        (hasta donde llega cada mordisco y lo que le falta a cada pata)
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import perro as P  # noqa: E402
import perro_mov as PM  # noqa: E402

PX = PM.PX
TH_D, TH_T = PM.TH_D, PM.TH_T

# lo que usa el juego de cada golpe: cuando muerde (`corta`, tramos), cuando y cuanto se echa adelante (`avance`: desde, hasta,
# bloques), desde cuando se puede pedir el siguiente de la tanda y desde cuando empieza (`combo`) y cuando no le tambalea un golpe
# (`hiper`)
COMBATE = {
    "mordisco": {"corta": (0.25, 0.34), "avance": (0.14, 0.30, 0.55), "combo": (0.28, 0.42)},
    "dentellada": {"corta": (0.15, 0.24), "avance": (0.06, 0.20, 0.40)},
    "sacudida": {"corta": (0.30, 0.38, 0.48, 0.86), "avance": (0.18, 0.34, 0.55, 0.96, 1.20, -0.40), "hiper": (0.30, 0.86)},
    "salto": {"corta": (0.48, 0.64), "avance": (0.30, 0.74, 3.40), "hiper": (0.24, 0.76)},
    # (el salto atras de `perro_mov.paso_atras`: recula de verdad, en lo que va por el aire —si no, se quedaba a tiro—)
    "paso_atras": {"avance": (0.12, 0.36, -1.2)},
}

# la guardia (lo de `perro_mov._guardia_cuerpo` y `guardia`): el cuerpo y donde van las patas
G = {"raiz": (0.0, -1.1, 0.0), "cadera": (-3.0, 0.0, 0.0), "lomo": (2.0, 0.0, 0.0), "pecho": (7.0, 0.0, 0.0),
     "cuello": (PM.G_CUELLO, 0.0, 0.0), "cabeza": (PM.G_CABEZA, 0.0, 0.0), "mandibula": 22.0}
PATA_G = {c: PM.REPOSO[c] + np.array([(-1.0 if c[1] == "d" else 1.0) * 0.35, 0.0, 1.8 if c[0] == "d" else -0.6])
          for c in ("dd", "di", "td", "ti")}
TH_G = {"d": TH_D + 8.0, "t": TH_T + 4.0}


def avance_px(av, t):
    """Lo que se ha echado adelante el cuerpo a los t segundos (pixeles; los tramos del `avance`, en linea recta como en el
    juego)."""
    s = 0.0
    for k in range(0, len(av), 3):
        t0, t1, b = av[k:k + 3]
        s += b * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    return s * PX


def _v(*xs):
    return np.array(xs, float)


def _cuerpo(m, claves):
    """Las claves del cuerpo: {hueso: [(t, valor), ...]}; "raiz" se mueve (pixeles) y los demas giran (grados; la mandibula, un
    numero: lo que se abre)."""
    for h, cl in claves.items():
        if h == "raiz":
            m.mover("raiz", *[(t, _v(*v)) for t, v in cl])
        elif h == "mandibula":
            m.giro("mandibula", *[(t, _v(v, 0.0, 0.0)) for t, v in cl])
        else:
            m.giro(h, *[(t, _v(*v)) for t, v in cl])


def _orejas(m, claves):
    """Las orejas (lo de atras que van: grados en x; lo que se abren, en z), las dos a la vez."""
    m.giro("oreja_d", *[(t, _v(x, 0.0, -z)) for t, x, z in claves])
    m.giro("oreja_i", *[(t, _v(x, 0.0, z)) for t, x, z in claves])


def _cola(m, claves, L):
    """La cola: el primer trozo, por claves (grados en x; y, lo de lado); los demas, algo doblados."""
    m.giro("cola1", *[(t, _v(x, y, 0.0)) for t, x, y in claves])
    for k in (2, 3, 4):
        m.giro("cola%d" % k, (0.0, _v(3.0, 0.0, 0.0)), (L, _v(3.0, 0.0, 0.0)))


class Pata:
    """Lo que hace una pata, en el mundo (pixeles en los ejes del modelo al empezar: z desde donde estaba el cuerpo): apoyada en
    un sitio, da pasos (despega, va por el aire y apoya) y, en el aire (el salto), va donde se pide en los ejes del cuerpo."""

    def __init__(self, cual, av, donde=None, th=None):
        self.cual = cual
        self.tipo = cual[0]
        self.av = av
        p = PATA_G[cual] if donde is None else np.asarray(donde, float)
        th = TH_G[self.tipo] if th is None else th
        # (t, donde, pendiente o None) para la posicion; (t, angulo) y (t, mano doblada)
        self.pos = [(0.0, p.copy(), np.zeros(3))]
        self.th = [(0.0, th)]
        self.dedo = [(0.0, 0.0)]
        self.p = p.copy()
        self.th_apoyo = th

    def paso(self, t0, t1, hasta, alto=2.6, th=None, th_aire=None):
        """Un paso de t0 a t1 hasta `hasta` (en el mundo): despega por las unas, sube `alto` y apoya."""
        hasta = np.asarray(hasta, float)
        th = self.th_apoyo if th is None else th
        rec = (-40.0 if self.tipo == "d" else 22.0) if th_aire is None else th_aire
        dt = t1 - t0
        self.pos.append((t0, self.p.copy(), np.zeros(3)))
        medio = self.p + (hasta - self.p) * 0.45 + _v(0.0, alto, 0.0)
        self.pos.append((t0 + dt * 0.45, medio, None))
        self.pos.append((t1, hasta.copy(), np.zeros(3)))
        self.th += [(t0, self.th_apoyo), (t0 + dt * 0.4, self.th_apoyo + rec), (t1, th)]
        self.dedo += [(t0, 0.0), (t0 + dt * 0.25, 34.0), (t0 + dt * 0.6, 18.0), (t1, 0.0)]
        self.p = hasta.copy()
        self.th_apoyo = th
        return self

    def aire(self, t, donde_cuerpo, th, dedo=20.0, desde=None):
        """En el aire a los t segundos, en los ejes del modelo (se le suma lo que se ha echado adelante: la clave va en el mundo);
        con `desde` (la articulacion de arriba de la pata entonces: `articulacion`), lo que se pide es desde ella."""
        p = np.asarray(donde_cuerpo, float) + (np.zeros(3) if desde is None else np.asarray(desde, float))
        p = p + _v(0.0, 0.0, avance_px(self.av, t))
        self.pos.append((t, p, None))
        self.th.append((t, th))
        self.dedo.append((t, dedo))
        return self

    def apoya(self, t, hasta, th=None):
        """Apoya a los t segundos en `hasta` (en el mundo), viniendo del aire."""
        hasta = np.asarray(hasta, float)
        th = self.th_apoyo if th is None else th
        self.pos.append((t, hasta.copy(), np.zeros(3)))
        self.th.append((t, th))
        self.dedo.append((t, 0.0))
        self.p = hasta.copy()
        self.th_apoyo = th
        return self

    def quieta(self, t, th=None):
        """Se queda apoyada hasta los t segundos (su angulo puede cambiar)."""
        th = self.th_apoyo if th is None else th
        self.pos.append((t, self.p.copy(), np.zeros(3)))
        self.th.append((t, th))
        self.dedo.append((t, 0.0))
        self.th_apoyo = th
        return self

    def poner(self, m):
        claves = []
        for t, p, pend in sorted(self.pos, key=lambda c: c[0]):
            if claves and abs(claves[-1][0] - t) < 1e-6:
                continue
            claves.append((t, p, pend) if pend is not None else (t, p))
        cv = A.Curva(claves)
        av = self.av
        th = sorted(dict(self.th).items())
        dedo = sorted(dict(self.dedo).items())
        m.pata(self.cual, lambda t, cv=cv: np.asarray(cv(t), float) - _v(0.0, 0.0, avance_px(av, t)), th, dedo)
        m.patas_mundo[self.cual] = (cv, av)


def articulacion(m, t, cual):
    """Donde esta a los t segundos la articulacion de arriba de la pata `cual` (el hombro o la cadera; pixeles, en los ejes del
    modelo), con el cuerpo de las claves (llamar antes de poner las patas: sin la escapula girada)."""
    esq = P.esqueleto()
    lado = cual[1]
    s = -1.0 if lado == "d" else 1.0
    guardadas = m.patas
    m.patas = {}
    try:
        mundo = esq.mundo(m.pose(t, esq))
    finally:
        m.patas = guardadas
    if cual[0] == "d":
        return esq.punto(mundo, "escapula_" + lado, np.array([s * P.HOMBRO[0], P.HOMBRO[1], P.HOMBRO[2]]))
    return esq.punto(mundo, "cadera", np.array([s * P.CADERA_P[0], P.CADERA_P[1], P.CADERA_P[2]]))


def _nuevo(nombre, L):
    m = PM.MovPerro(nombre, L, bucle=False)
    m.patas_mundo = {}
    return m


# ------------------------------------------------------------------ el mordisco y la dentellada

def mordisco():
    """El mordisco (0,75 s): se encoge un momento (la cabeza baja, las orejas pegadas), se lanza con las de delante y el cuello
    estirado, abre la boca del todo y muerde con la cabeza algo ladeada (a los 0,31), da un tiron y se rehace en guardia."""
    L = 0.75
    m = _nuevo("mordisco", L)
    av = COMBATE["mordisco"]["avance"]
    # (lanzado: largo y bajo, el cuello estirado hacia delante y el morro algo arriba, no de pie)
    _cuerpo(m, {
        "raiz": [(0.0, G["raiz"]), (0.12, (0.0, -1.9, -0.8)), (0.24, (0.0, -1.5, 2.2)), (0.32, (0.0, -1.5, 2.6)),
                 (0.42, (0.0, -1.4, 1.5)), (0.6, (0.0, -1.2, 0.3)), (L, G["raiz"])],
        "cadera": [(0.0, G["cadera"]), (0.12, (1.0, 0.0, 0.0)), (0.24, (-2.0, 0.0, 0.0)), (0.42, (-3.0, 0.0, 0.0)), (L, G["cadera"])],
        "lomo": [(0.0, G["lomo"]), (0.12, (6.0, 0.0, 0.0)), (0.24, (-4.0, 0.0, 0.0)), (0.42, (1.0, 0.0, 0.0)), (L, G["lomo"])],
        "pecho": [(0.0, G["pecho"]), (0.12, (10.0, 0.0, 0.0)), (0.24, (4.0, 0.0, 0.0)), (0.34, (5.0, 0.0, 0.0)),
                  (0.5, (7.0, 0.0, 0.0)), (L, G["pecho"])],
        "cuello": [(0.0, G["cuello"]), (0.12, (40.0, 0.0, 0.0)), (0.24, (18.0, 0.0, 0.0)), (0.30, (16.0, -4.0, 0.0)),
                   (0.36, (22.0, 2.0, 0.0)), (0.5, (28.0, 0.0, 0.0)), (L, G["cuello"])],
        "cabeza": [(0.0, G["cabeza"]), (0.12, (-26.0, 0.0, 0.0)), (0.24, (-12.0, -2.0, 4.0)), (0.30, (-10.0, -6.0, 12.0)),
                   (0.36, (-16.0, 4.0, 4.0)), (0.5, (-20.0, 0.0, 0.0)), (L, G["cabeza"])],
        "mandibula": [(0.0, G["mandibula"]), (0.10, 12.0), (0.2, 44.0), (0.27, 46.0), (0.31, 3.0), (0.38, 6.0), (0.5, 16.0),
                      (L, G["mandibula"])],
    })
    _orejas(m, [(0.0, -25.0, 10.0), (0.15, -40.0, 14.0), (0.42, -38.0, 14.0), (L, -25.0, 10.0)])
    _cola(m, [(0.0, -18.0, 0.0), (0.2, -26.0, 0.0), (0.5, -21.0, 0.0), (L, -18.0, 0.0)], L)
    a = avance_px(av, L)
    dd, di, td, ti = (Pata(c, av) for c in ("dd", "di", "td", "ti"))
    # (las de delante: la derecha delante y se lanza la primera; despues las dos vuelven a la guardia)
    dd.paso(0.15, 0.28, PATA_G["dd"] + _v(-0.15, 0.0, a + 2.6), alto=3.0, th=TH_G["d"] + 14.0).quieta(0.48)
    dd.paso(0.48, 0.62, PATA_G["dd"] + _v(0.0, 0.0, a), alto=1.2).quieta(L)
    di.paso(0.19, 0.31, PATA_G["di"] + _v(0.1, 0.0, a + 0.6), alto=2.8).quieta(0.52)
    di.paso(0.52, 0.64, PATA_G["di"] + _v(0.0, 0.0, a), alto=0.9).quieta(L)
    # (las de detras empujan y se adelantan detras del cuerpo)
    td.quieta(0.13).paso(0.13, 0.27, PATA_G["td"] + _v(0.0, 0.0, a), alto=2.2).quieta(L)
    ti.quieta(0.16).paso(0.16, 0.3, PATA_G["ti"] + _v(0.0, 0.0, a), alto=2.2).quieta(L)
    for p in (dd, di, td, ti):
        p.poner(m)
    return m


def dentellada():
    """La dentellada (0,62 s; el segundo de la tanda, despues del mordisco): se recoge apenas, se lanza otra vez con la
    izquierda y muerde por el otro lado; se rehace en guardia."""
    L = 0.62
    m = _nuevo("dentellada", L)
    av = COMBATE["dentellada"]["avance"]
    _cuerpo(m, {
        "raiz": [(0.0, (0.0, -1.4, 1.5)), (0.08, (0.0, -1.8, 0.5)), (0.18, (0.0, -1.5, 2.6)), (0.24, (0.0, -1.5, 2.6)),
                 (0.36, (0.0, -1.3, 1.2)), (0.5, (0.0, -1.2, 0.3)), (L, G["raiz"])],
        "cadera": [(0.0, (-3.0, 0.0, 0.0)), (0.08, (0.0, 0.0, 0.0)), (0.18, (-2.0, 0.0, 0.0)), (0.36, (-3.0, 0.0, 0.0)),
                   (L, G["cadera"])],
        "lomo": [(0.0, (1.0, 0.0, 0.0)), (0.08, (5.0, 0.0, 0.0)), (0.18, (-3.0, 0.0, 0.0)), (0.36, (1.0, 0.0, 0.0)),
                 (L, G["lomo"])],
        "pecho": [(0.0, (6.0, 0.0, 0.0)), (0.08, (9.0, 0.0, 0.0)), (0.18, (4.0, 0.0, 0.0)), (0.3, (6.0, 0.0, 0.0)),
                  (L, G["pecho"])],
        "cuello": [(0.0, (25.0, 0.0, 0.0)), (0.08, (34.0, 0.0, 0.0)), (0.18, (17.0, 4.0, 0.0)), (0.22, (16.0, 5.0, 0.0)),
                   (0.3, (21.0, -2.0, 0.0)), (0.45, (27.0, 0.0, 0.0)), (L, G["cuello"])],
        "cabeza": [(0.0, (-18.0, 2.0, 2.0)), (0.08, (-22.0, 0.0, 0.0)), (0.18, (-11.0, 6.0, -10.0)), (0.22, (-10.0, 7.0, -12.0)),
                   (0.3, (-15.0, -3.0, -4.0)), (0.45, (-19.0, 0.0, 0.0)), (L, G["cabeza"])],
        "mandibula": [(0.0, 10.0), (0.06, 34.0), (0.15, 46.0), (0.21, 3.0), (0.28, 7.0), (0.42, 16.0), (L, G["mandibula"])],
    })
    _orejas(m, [(0.0, -38.0, 14.0), (0.3, -40.0, 14.0), (L, -25.0, 10.0)])
    _cola(m, [(0.0, -21.0, 0.0), (0.15, -26.0, 0.0), (L, -18.0, 0.0)], L)
    a = avance_px(av, L)
    # (al empezar, las patas donde las deja el mordisco a los 0,42: la derecha de delante adelantada)
    dd = Pata("dd", av, PATA_G["dd"] + _v(-0.15, 0.0, 2.4), th=TH_G["d"] + 6.0)
    di = Pata("di", av)
    td, ti = Pata("td", av), Pata("ti", av)
    di.paso(0.04, 0.16, PATA_G["di"] + _v(0.15, 0.0, a + 2.2), alto=3.0, th=TH_G["d"] + 6.0).quieta(0.38)
    di.paso(0.38, 0.52, PATA_G["di"] + _v(0.0, 0.0, a), alto=1.0, th=TH_G["d"]).quieta(L)
    dd.quieta(0.08).paso(0.08, 0.2, PATA_G["dd"] + _v(0.0, 0.0, a + 0.4), alto=2.6, th=TH_G["d"]).quieta(0.42)
    dd.paso(0.42, 0.54, PATA_G["dd"] + _v(0.0, 0.0, a), alto=0.8).quieta(L)
    td.quieta(0.1).paso(0.1, 0.24, PATA_G["td"] + _v(0.0, 0.0, a), alto=2.0).quieta(L)
    ti.quieta(0.14).paso(0.14, 0.28, PATA_G["ti"] + _v(0.0, 0.0, a), alto=2.0).quieta(L)
    for p in (dd, di, td, ti):
        p.poner(m)
    return m


# ------------------------------------------------------------------ la sacudida

def sacudida():
    """La sacudida (1,3 s): se lanza y muerde (a los 0,37), se aferra y sacude la cabeza de lado a lado tirando hacia atras con
    las de detras (de 0,42 a 0,88), suelta y recula de un salto."""
    L = 1.3
    m = _nuevo("sacudida", L)
    av = COMBATE["sacudida"]["avance"]
    # la sacudida: el cuello y la cabeza de lado a lado (cada 0,07 s) y el cuerpo que se va atras tirando
    sac = [0.42, 0.49, 0.56, 0.63, 0.70, 0.77, 0.84]
    cuello = [(0.0, G["cuello"]), (0.14, (40.0, 0.0, 0.0)), (0.3, (18.0, 0.0, 0.0)), (0.37, (17.0, -3.0, 0.0))]
    cabeza = [(0.0, G["cabeza"]), (0.14, (-26.0, 0.0, 0.0)), (0.3, (-12.0, -3.0, 6.0)), (0.37, (-11.0, -5.0, 10.0))]
    for k, t in enumerate(sac):
        s = 1.0 if k % 2 == 0 else -1.0
        f = 1.0 - 0.12 * k
        cuello.append((t, (20.0, 20.0 * s * f, 6.0 * s * f)))
        cabeza.append((t, (-13.0, 16.0 * s * f, -22.0 * s * f)))
    cuello += [(0.9, (18.0, 0.0, 0.0)), (0.98, (8.0, 0.0, 0.0)), (1.1, (24.0, 0.0, 0.0)), (L, G["cuello"])]
    cabeza += [(0.9, (-12.0, 0.0, 0.0)), (0.98, (-6.0, 0.0, 0.0)), (1.1, (-18.0, 0.0, 0.0)), (L, G["cabeza"])]
    _cuerpo(m, {
        "raiz": [(0.0, G["raiz"]), (0.14, (0.0, -1.9, -0.9)), (0.3, (0.0, -1.5, 2.2)), (0.38, (0.0, -1.6, 2.4)),
                 (0.5, (0.0, -2.0, 0.8)), (0.7, (0.0, -2.3, -0.2)), (0.88, (0.0, -2.3, -0.6)), (0.98, (0.0, -1.5, -0.3)),
                 (1.12, (0.0, -1.0, -0.6)), (L, G["raiz"])],
        "cadera": [(0.0, G["cadera"]), (0.14, (1.0, 0.0, 0.0)), (0.3, (-2.0, 0.0, 0.0)), (0.5, (-7.0, 0.0, 0.0)),
                   (0.88, (-8.0, 0.0, 0.0)), (1.05, (-4.0, 0.0, 0.0)), (L, G["cadera"])],
        "lomo": [(0.0, G["lomo"]), (0.14, (6.0, 0.0, 0.0)), (0.3, (-3.0, 0.0, 0.0)), (0.5, (4.0, 0.0, 0.0)), (0.88, (5.0, 0.0, 0.0)),
                 (L, G["lomo"])],
        "pecho": [(0.0, G["pecho"]), (0.14, (10.0, 0.0, 0.0)), (0.3, (4.0, 0.0, 0.0)), (0.5, (8.0, 0.0, 0.0)), (0.88, (9.0, 0.0, 0.0)),
                  (1.05, (4.0, 0.0, 0.0)), (L, G["pecho"])],
        "cuello": cuello,
        "cabeza": cabeza,
        "mandibula": [(0.0, G["mandibula"]), (0.12, 12.0), (0.26, 44.0), (0.32, 46.0), (0.37, 2.0), (0.86, 3.0), (0.92, 34.0),
                      (1.05, 24.0), (L, G["mandibula"])],
    })
    _orejas(m, [(0.0, -25.0, 10.0), (0.15, -40.0, 14.0), (0.9, -42.0, 16.0), (L, -25.0, 10.0)])
    _cola(m, [(0.0, -18.0, 0.0), (0.2, -26.0, 0.0), (0.5, -10.0, 8.0), (0.63, -10.0, -8.0), (0.77, -10.0, 8.0),
              (0.9, -20.0, 0.0), (L, -18.0, 0.0)], L)
    a1 = avance_px(av, 0.6)
    a2 = avance_px(av, L)
    dd, di, td, ti = (Pata(c, av) for c in ("dd", "di", "td", "ti"))
    # (se lanza como en el mordisco; tirando, las de delante algo mas adelante y las de detras abiertas y atras)
    dd.paso(0.17, 0.3, PATA_G["dd"] + _v(-0.2, 0.0, a1 + 2.4), alto=3.2, th=TH_G["d"] + 10.0).quieta(0.5, th=TH_G["d"] + 16.0)
    dd.quieta(0.94).paso(0.94, 1.08, PATA_G["dd"] + _v(0.0, 0.0, a2), alto=2.4, th=TH_G["d"]).quieta(L)
    di.paso(0.2, 0.33, PATA_G["di"] + _v(0.2, 0.0, a1 + 1.4), alto=2.8, th=TH_G["d"] + 10.0).quieta(0.5, th=TH_G["d"] + 16.0)
    di.quieta(1.0).paso(1.0, 1.14, PATA_G["di"] + _v(0.0, 0.0, a2), alto=2.4, th=TH_G["d"]).quieta(L)
    td.quieta(0.2).paso(0.2, 0.36, PATA_G["td"] + _v(-0.5, 0.0, a1 - 1.0), alto=2.2, th=TH_G["t"] - 4.0).quieta(L - 0.32)
    td.paso(L - 0.32, L - 0.16, PATA_G["td"] + _v(0.0, 0.0, a2), alto=1.8, th=TH_G["t"]).quieta(L)
    ti.quieta(0.24).paso(0.24, 0.4, PATA_G["ti"] + _v(0.5, 0.0, a1 - 1.0), alto=2.2, th=TH_G["t"] - 4.0).quieta(L - 0.28)
    ti.paso(L - 0.28, L - 0.12, PATA_G["ti"] + _v(0.0, 0.0, a2), alto=1.8, th=TH_G["t"]).quieta(L)
    for p in (dd, di, td, ti):
        p.poner(m)
    return m


# ------------------------------------------------------------------ el salto

def salto():
    """El salto (1,35 s; desde lejos): se agacha con las de detras recogidas y la vista arriba (gruñendo), salta de las de detras
    (a los 0,3) con las de delante por delante y la boca abierta, muerde en el aire a la altura del cuello (a los 0,6), cae de las
    de delante (0,72) y de las de detras (0,82) y se rehace."""
    L = 1.35
    m = _nuevo("salto", L)
    av = COMBATE["salto"]["avance"]
    _cuerpo(m, {
        "raiz": [(0.0, G["raiz"]), (0.24, (0.0, -3.4, -1.4)), (0.3, (0.0, -3.0, -1.0)), (0.36, (0.0, 1.6, 0.0)),
                 (0.5, (0.0, 6.2, 0.6)), (0.6, (0.0, 5.6, 0.6)), (0.68, (0.0, 3.0, 0.4)), (0.74, (0.0, 0.2, 0.2)),
                 (0.8, (0.0, -1.8, 0.0)), (0.92, (0.0, -1.3, 0.0)), (L, G["raiz"])],
        "cadera": [(0.0, G["cadera"]), (0.24, (4.0, 0.0, 0.0)), (0.3, (2.0, 0.0, 0.0)), (0.36, (-20.0, 0.0, 0.0)),
                   (0.5, (-12.0, 0.0, 0.0)), (0.62, (-6.0, 0.0, 0.0)), (0.72, (4.0, 0.0, 0.0)), (0.8, (6.0, 0.0, 0.0)),
                   (0.92, (0.0, 0.0, 0.0)), (L, G["cadera"])],
        "lomo": [(0.0, G["lomo"]), (0.24, (7.0, 0.0, 0.0)), (0.36, (-6.0, 0.0, 0.0)), (0.5, (-4.0, 0.0, 0.0)), (0.72, (2.0, 0.0, 0.0)),
                 (0.8, (5.0, 0.0, 0.0)), (L, G["lomo"])],
        "pecho": [(0.0, G["pecho"]), (0.24, (8.0, 0.0, 0.0)), (0.36, (-4.0, 0.0, 0.0)), (0.5, (-2.0, 0.0, 0.0)), (0.72, (6.0, 0.0, 0.0)),
                  (0.8, (9.0, 0.0, 0.0)), (L, G["pecho"])],
        "cuello": [(0.0, G["cuello"]), (0.24, (14.0, 0.0, 0.0)), (0.36, (-2.0, 0.0, 0.0)), (0.5, (-6.0, 0.0, 0.0)),
                   (0.58, (4.0, -3.0, 0.0)), (0.64, (8.0, 3.0, 0.0)), (0.74, (22.0, 0.0, 0.0)), (0.9, (30.0, 0.0, 0.0)),
                   (1.05, (24.0, 0.0, 0.0)), (L, G["cuello"])],
        "cabeza": [(0.0, G["cabeza"]), (0.24, (-12.0, 0.0, 0.0)), (0.36, (-4.0, 0.0, 0.0)), (0.5, (0.0, 0.0, 0.0)),
                   (0.58, (-2.0, -4.0, 8.0)), (0.64, (-6.0, 4.0, 2.0)), (0.74, (-16.0, 0.0, 0.0)), (0.9, (-20.0, 0.0, 0.0)),
                   (1.05, (-12.0, 0.0, 0.0)), (L, G["cabeza"])],
        "mandibula": [(0.0, G["mandibula"]), (0.24, 30.0), (0.36, 40.0), (0.5, 48.0), (0.56, 50.0), (0.6, 3.0), (0.7, 8.0),
                      (0.82, 20.0), (L, G["mandibula"])],
    })
    _orejas(m, [(0.0, -25.0, 10.0), (0.24, -44.0, 16.0), (0.5, -50.0, 18.0), (0.8, -36.0, 12.0), (L, -25.0, 10.0)])
    _cola(m, [(0.0, -18.0, 0.0), (0.24, -30.0, 0.0), (0.4, -2.0, 0.0), (0.6, 6.0, 0.0), (0.8, -14.0, 0.0), (L, -18.0, 0.0)], L)
    a = avance_px(av, L)
    dd, di, td, ti = (Pata(c, av) for c in ("dd", "di", "td", "ti"))
    # las de delante: agachado, algo adelantadas; despegan recogidas, van por delante estiradas hacia el, se recogen y apoyan en
    # 0,72 (en el aire, desde el hombro)
    for p, s, ta in ((dd, -1.0, 0.72), (di, 1.0, 0.75)):
        p.paso(0.04, 0.2, PATA_G[p.cual] + _v(0.0, 0.0, 1.2), alto=1.0, th=TH_G["d"] + 18.0)
        p.quieta(0.3, th=TH_G["d"] + 22.0)
        for t, rel, th, dedo in ((0.4, (0.0, -6.6, 2.0), -30.0, 40.0), (0.52, (0.0, -4.6, 7.0), 50.0, 14.0),
                                 (0.6, (0.0, -5.4, 6.6), 40.0, 10.0), (0.67, (0.0, -8.2, 3.4), 20.0, 6.0)):
            p.aire(t, rel, th, dedo, desde=articulacion(m, t, p.cual))
        p.apoya(ta, PATA_G[p.cual] + _v(0.0, 0.0, avance_px(av, ta) + 2.0), th=TH_G["d"] + 14.0)
        p.quieta(0.88).paso(0.88, 1.04, PATA_G[p.cual] + _v(0.0, 0.0, a), alto=1.2, th=TH_G["d"]).quieta(L)
    # las de detras: recogidas debajo (las rodillas dobladas), empujan, van detras estiradas, se recogen y apoyan en 0,82 (en el
    # aire, desde la cadera)
    for p, s, ta in ((td, -1.0, 0.82), (ti, 1.0, 0.84)):
        p.paso(0.06, 0.22, PATA_G[p.cual] + _v(0.0, 0.0, 2.6), alto=1.0, th=TH_G["t"] + 12.0)
        p.quieta(0.34, th=TH_G["t"] - 18.0)
        for t, rel, th, dedo in ((0.44, (0.0, -6.4, -7.0), TH_T - 50.0, 26.0), (0.58, (0.0, -7.6, -3.4), TH_T - 10.0, 16.0),
                                 (0.72, (0.0, -9.2, -0.6), TH_T + 6.0, 6.0)):
            p.aire(t, rel, th, dedo, desde=articulacion(m, t, p.cual))
        p.apoya(ta, PATA_G[p.cual] + _v(0.0, 0.0, a), th=TH_G["t"])
        p.quieta(L)
    for p in (dd, di, td, ti):
        p.poner(m)
    return m


def todas():
    return [mordisco(), dentellada(), sacudida(), salto()]


def combate():
    return {k: {kk: list(vv) for kk, vv in v.items()} for k, v in COMBATE.items()}


# ------------------------------------------------------------------ revisar sin el juego

# la boca (lo que muerde): de la mejilla a la punta del morro, entre las dos quijadas, en los ejes de la cabeza (pixeles); y lo
# que se ensancha la caja de quien lo recibe (bloques, como en `PerroGuerra.grosor`)
BOCA = ((0.0, 16.3, 12.6), (0.0, 16.1, 17.2))
GROSOR = 0.3


def boca(m, t, esq):
    mundo = esq.mundo(m.pose(t, esq))
    return [esq.punto(mundo, "cabeza", np.array(p, float)) for p in BOCA]


def alcance_golpe(m, n=25):
    """Hasta donde llega un mordisco (de centro a centro, bloques) si el otro no se mueve, con lo que se echa adelante; y lo
    alto de la boca entonces (bloques)."""
    esq = P.esqueleto()
    comb = COMBATE[m.nombre]
    ct = comb["corta"]
    av = comb["avance"]
    mejor = (-1.0, 0.0, 0.0)
    for k in range(0, len(ct), 2):
        for t in np.linspace(ct[k], ct[k + 1], n):
            a, b = boca(m, float(t), esq)
            adelante = avance_px(av, float(t)) / PX
            for p in (a, b, (a + b) / 2):
                x, y, z = p / PX
                if abs(x) <= 0.6 and -0.2 <= y <= 1.9 and z + adelante + 0.3 + GROSOR > mejor[0]:
                    mejor = (float(z + adelante + 0.3 + GROSOR), float(t), float(y))
    return mejor


def patas_falta(m, n=50):
    """Lo que le falta a cada pata para llegar donde se pide (pixeles) y cuando; y si alguna apoyada resbala."""
    m.falta = {}
    esq = P.esqueleto()
    for k in range(n + 1):
        m.pose(m.largo * k / n, esq)
    return {c: (round(v[0], 2), round(v[1], 2)) for c, v in m.falta.items()}


def bajo(m, n=60):
    """Lo mas bajo de la cabeza y del pecho (pixeles sobre el suelo): que no se metan en el suelo."""
    esq = P.esqueleto()
    peor = (1e9, 0.0, "")
    for k in range(n + 1):
        t = m.largo * k / n
        mundo = esq.mundo(m.pose(t, esq))
        for h, p in (("cabeza", BOCA[1]), ("mandibula", (0.0, 14.9, 16.0)), ("pecho", (0.0, 8.6, 5.0))):
            y = esq.punto(mundo, h, np.array(p, float))[1]
            if y < peor[0]:
                peor = (float(y), t, h)
    return peor


def alcances(solo=None):
    for m in todas():
        if solo and m.nombre not in solo:
            continue
        d, t, y = alcance_golpe(m)
        b = bajo(m)
        print("%-10s llega a %.2f (%.2f s, la boca a %.2f de alto); lo mas bajo %.1f (%.2f s, %s); patas %s" % (
            m.nombre, d, t, y, b[0], b[1], b[2], patas_falta(m)))


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), objetivo=None):
    """Una tira de n fotogramas por camara, con el perro donde lo pone lo que se echa adelante (la camara, quieta) y, si se da,
    el sitio de quien recibe (un poste de 0,6 de ancho y 1,8 de alto, a `objetivo` bloques)."""
    import malla3d as M
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = P.esqueleto()
    clave = (("jaco", "cadena"), "pardo")
    if clave not in PM._CACHE:
        PM._CACHE[clave] = P.hacer(*clave)
    ps, tex = PM._CACHE[clave]
    av = COMBATE[m.nombre]["avance"]
    W, H = 320, 250
    img = Image.new("RGB", (W * n, H * len(camaras) + 16), (30, 30, 34))
    d = ImageDraw.Draw(img)
    d.text((4, 2), "%s (%.2f s)" % (m.nombre, m.largo), fill=(230, 230, 230))
    extra = V.suelo(r=5.0)
    if objetivo is not None:
        extra = extra + V.caja((-0.3, 0.0, objetivo - 0.3), (0.3, 1.8, objetivo + 0.3), (0.55, 0.5, 0.45)) \
            if hasattr(V, "caja") else extra
    for k in range(n):
        t = m.largo * k / max(1, n - 1)
        pose = m.pose(t, esq)
        defo = M.deformar(ps, esq, pose)
        dz = avance_px(av, t) / PX
        tris = V.triangulos(defo, tex.shape[1], tex.shape[0], donde=(0.0, 0.0, dz), extra=extra)
        for j, cam in enumerate(camaras):
            c, mira, fov = PM.CAMS[cam]
            mz = avance_px(av, m.largo) / PX * 0.5
            im = V.dibujar(tris, tex, (c[0] * 1.3, c[1] * 1.2, c[2] + mz), (mira[0], mira[1] + 0.2, mira[2] + mz), ancho=W, alto=H,
                           fov=fov + 4, ss=1)
            dd_ = ImageDraw.Draw(im)
            dd_.text((4, H - 14), "%.2f" % t, fill=(230, 230, 230))
            img.paste(im, (k * W, 16 + j * H))
    img.save(os.path.join(carpeta, m.nombre + ".png"))


if __name__ == "__main__":
    if "--alcance" in sys.argv:
        alcances(sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None)
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 8
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            tira(m, carpeta, n=n, camaras=cams)
            print("vista", m.nombre, "patas", patas_falta(m))
