"""Los disparos del arquero hueco (parte 13e2): coger una flecha de la aljaba y encocharla, tensar el arco hasta la cara y soltar.
Con el esqueleto del soldado y las herramientas de `tirador_mov.py` (el arco en la mano izquierda por claves; la derecha, sola).

    arco_cargar   (1,2 s) la derecha deja la cuerda, va por encima del hombro derecho a la aljaba, coge una flecha por la culata
                  (0,38), la saca hacia arriba y hacia fuera, la trae por delante del hombro, la pone en la repisa del arco y la
                  encoca (0,92: la culata en la cuerda); y coge la cuerda (acaba listo, como la guardia)
    arco_tensar   (3,2 s) sube el arco hasta apuntar (el brazo izquierdo estirado hacia el blanco, el arco casi derecho e inclinado
                  un poco), se pone del todo de lado y tira de la cuerda hasta la cara (el ancla: junto a la comisura derecha,
                  a 12 pixeles del agarre); y aguanta tenso (tiembla cada vez mas) hasta que suelta (desde 0,8)
    arco_soltar   (0,7 s) suelta: la mano de la cuerda sale hacia atras por la cara, el arco se va hacia delante (la pala de
                  arriba hacia el blanco) y vuelve a estar listo, con la mano en la cuerda

Lo que usa el juego de cada uno (`TIRO`, en el JSON con lo del combate): `cuerda` (de cuando a cuando la mano derecha tiene la
cuerda: tramos), `flecha` (cuando coge la flecha y cuando la encoca) y `suelta` (en tensar, desde cuando puede soltar; en soltar,
cuando sale la flecha). La cuerda y la flecha encocada las dibuja el juego (`client/enemigos/DibujoHueco`): la cuerda de culata a
culata del arco (el dibujo del arco sin cuerda, `arco_largo_0..3`, segun lo tensado) pasando por donde la pellizca la mano
derecha, y la flecha de la cuerda a la repisa; aqui se dibujan igual para verlas sin el juego.

    python3 tools/enemigos/arquero_tiro.py --vistas DIR [--solo arco_tensar] [--camaras lado,tres_cuartos] [--n 8]
    python3 tools/enemigos/arquero_tiro.py --alcance
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import hueco as H  # noqa: E402
import tirador_mov as TM  # noqa: E402
from movimientos import Mov  # noqa: E402

nrm, orto = TM.nrm, TM.orto

# ------------------------------------------------------------------ el arco (en sus ejes, desde el agarre: x al lado de la
# flecha, y hacia el blanco, z la pala de arriba)

# la cuerda en reposo (donde se encoca: justo encima de la repisa) y tensada del todo (lo que se tira: 10,5 pixeles del agarre;
# con los brazos del cuerpo no llega mas: el hombro izquierdo, ademas, se adelanta un poco)
BRAZO_CUERDA = 2.45
TENSA = 10.5
HOMBRO_ADELANTA = 0.7
ENCOCA_Z = 1.6
# la repisa: la flecha pasa por el lado de fuera del arco (x -0.45), sobre la repisa de cuero
REPISA = np.array([-0.45, -0.1, 1.8])
# la pala de arriba, inclinada hacia la derecha del arquero al apuntar (grados)
CANTEO = 9.0
# donde va la cuerda al tensar del todo: junto a la comisura derecha (en los ejes de la cabeza)
ANCLA = (-1.55, 26.45, 1.85)
# lo de la flecha: la culata, a 1,85 por detras del centro de su dibujo (de 12,5 de largo, la punta hacia +z); en la mano, la coge
# a 1,5 de la culata
FLECHA_CULATA = 6.15
FLECHA_MANO = 1.5


def cuerda_en(tirada):
    """El punto de la cuerda donde se encoca (ejes del arco, desde el agarre) con lo tirado (pixeles desde el agarre)."""
    return np.array([0.0, -tirada, ENCOCA_Z])


def culatas(tension):
    """Las dos culatas del arco (donde va la cuerda) con su tension (de 0 a 1), en los ejes del arco desde el agarre: las mismas
    cuentas que el dibujo (`armas3d.arco_palas` y `arco_largo`)."""
    out = []
    for s in (-1.0, 1.0):
        pts = []
        for a in (0.9, 1.0):
            dobla = 2.35 + 2.4 * tension
            y = 8.0 - dobla * a ** 1.85
            z = 8.0 + s * a * 14.2 * (1.0 - (0.035 + 0.07 * tension) * a ** 2.4)
            pts.append(np.array([8.0, y, z]))
        q, p = pts
        d = (p - q) / np.linalg.norm(p - q)
        out.append(p - d * 0.3 + np.array([0.0, -0.1, 0.0]) - 8.0)
    return out


# las tensiones de los dibujos del arco sin cuerda (`arco_largo_0..3`) y desde que tension se usa cada uno
NIVELES = [(0.0, 0.0), (0.25, 0.33), (0.5, 0.66), (0.8, 1.0)]


def nivel(tension):
    """El dibujo del arco (0 a 3) y su tension para lo tensado."""
    k = 0
    for i, (desde, _) in enumerate(NIVELES):
        if tension >= desde:
            k = i
    return k, NIVELES[k][1]


# ------------------------------------------------------------------ las posturas

def _R(h, f):
    """La matriz del arco (columnas: sus x, y, z) desde su +z (h) y su -y (f)."""
    z = np.asarray(h, float)
    z = z / np.linalg.norm(z)
    y = -np.asarray(f, float)
    y = y - z * np.dot(y, z)
    y = y / np.linalg.norm(y)
    x = np.cross(y, z)
    return np.column_stack([x, y, z])


def _postura_de(G, R, codo):
    return (tuple(G), tuple(R[:, 2]), tuple(-R[:, 1]), codo)


def _cuerpo_a_pecho(m, t, esq):
    mundo = TM.giro_pecho(m, t, esq)
    W = mundo["pecho"]
    inv = np.linalg.inv(W)
    return mundo, (lambda p: (inv @ np.array([*p, 1.0]))[:3]), (lambda v: W[:3, :3].T @ np.asarray(v, float))


def tenso(m, t, esq, temblor=(0.0, 0.0, 0.0)):
    """La postura tensando del todo en t (con el cuerpo como este en t): el arco (G, R en los ejes del pecho) y la mano derecha.
    La flecha va de la cuerda (en el ancla) hacia el blanco (+z del cuerpo; con `temblor`, un poco desviada)."""
    mundo, punto, vector = _cuerpo_a_pecho(m, t, esq)
    ancla = (mundo["cabeza"] @ np.array([*ANCLA, 1.0]))[:3]
    hacia = nrm(np.array([0.0, 0.0, 1.0]) + np.asarray(temblor))
    # el arco: la flecha (de la cuerda a la repisa) hacia el blanco y la pala de arriba hacia arriba, inclinada
    a_b = nrm(REPISA - cuerda_en(TENSA))
    u_b = orto(a_b, (0.0, 0.0, 1.0))
    c = math.radians(CANTEO)
    a_w = np.asarray(hacia)
    u_w = np.asarray(orto(a_w, (-math.sin(c), math.cos(c), 0.0)))
    B = np.column_stack([a_b, u_b, np.cross(a_b, u_b)])
    Wm = np.column_stack([a_w, u_w, np.cross(a_w, u_w)])
    Rc = Wm @ B.T                                   # del arco al cuerpo
    G = ancla - Rc @ cuerda_en(TENSA)
    # en los ejes del pecho
    Rp = np.column_stack([vector(Rc[:, k]) for k in range(3)])
    Gp = punto(G)
    codo_i = tuple(vector(nrm((0.45, -0.85, -0.1))))
    arco = (Gp, Rp, codo_i)
    codo_d = tuple(vector(nrm((-0.35, 0.3, -1.0))))
    return arco, codo_d


def listo(m, t, esq, desp=(0.0, 0.0, 0.0)):
    """La postura lista de `tirador_mov` (el arco delante a media altura, la mano en la cuerda sin tensar): el arco (G, R) y el
    codo de la derecha, en los ejes del pecho."""
    a, d = TM._arco_listo(m, t, esq, desp)
    G, h, f, codo = a
    return (np.asarray(G, float), _R(h, f), codo), d[3]


def _mezcla_arco(a0, a1, s):
    """Entre dos posturas del arco (G, R, codo)."""
    G = a0[0] * (1 - s) + a1[0] * s
    q0, q1 = A.q_matriz(a0[1]), A.q_matriz(a1[1])
    R = A.q_a_matriz(A.q_slerp(q0, q1, s))
    codo = nrm(np.asarray(a0[2]) * (1 - s) + np.asarray(a1[2]) * s)
    return (G, R, codo)


def mano_en_cuerda(arco, tirada, codo, mas=0.35):
    """La mano derecha pellizcando la cuerda tirada `tirada` (pixeles desde el agarre): el agarre un poco por detras de la cuerda,
    el puno hacia arriba (como el arco) y su -y hacia el blanco."""
    G, R, _ = arco
    s = G + R @ cuerda_en(tirada)
    Gd = s + R @ np.array([0.0, -mas, 0.0])
    h = R[:, 2]
    f = orto(h, R[:, 1])
    return (tuple(Gd), tuple(h), f, codo)


def _poner(m, claves_arco, claves_mano):
    TM._arco(m, [(t,) + _postura_de(*a) for t, a in claves_arco])
    TM._mano_d(m, [(t,) + d for t, d in claves_mano])


# el cuerpo tensando: del todo de lado (el hombro izquierdo hacia el blanco), la cabeza vuelta hacia el blanco y caida sobre la
# flecha; las piernas abiertas
AT_CADERA = (0.0, -1.25, 0.0)
AT_GIROS = {"cadera": (2.0, -56.0, 0.0), "cintura": (0.0, -12.0, 0.0), "pecho": (-2.0, -14.0, 0.0), "cuello": (6.0, 34.0, 0.0)}
AT_CABEZA = (2.0, 44.0, 9.0)
AT_PIE_D, AT_PIE_I = (-2.2, TM.TOBILLO, -2.9), (2.6, TM.TOBILLO, 2.3)


def _cuerpo(m, claves, temblor=None):
    """El cuerpo por claves: [(t, cadera (x, y, z), giros {hueso: (x, y, z)}, cabeza (x, y, z))]."""
    m.mover("cadera", *[(t, c) for t, c, _, _ in claves])
    for h in ("cadera", "cintura", "pecho", "cuello"):
        cv = A.Curva([(t, g[h]) for t, _, g, _ in claves])
        if temblor and h == "pecho":
            m.giro_f(h, lambda t, cv=cv: tuple(np.ravel(cv(t)) + temblor(t)))
        else:
            m.giro_f(h, lambda t, cv=cv: tuple(np.ravel(cv(t))))
    cvc = A.Curva([(t, c) for t, _, _, c in claves])
    m.giro_f("cabeza", lambda t: tuple(np.ravel(cvc(t))))


def _pies(m, claves_d, claves_i):
    a = math.radians(14.0)
    cd = A.Curva([(t, p) for t, p in claves_d])
    ci = A.Curva([(t, p) for t, p in claves_i])
    m.ik("pierna_d", lambda t: np.ravel(cd(t)), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.ravel(ci(t)), (math.sin(a), 0.0, math.cos(a)))


def _adelanta(m, esq, cuanto):
    """El hombro izquierdo (el del arco) un poco hacia el blanco, `cuanto` (de 0 a 1) en cada t: empujando el arco."""
    def f(t):
        d = np.asarray(TM.al_pecho_m(m, t, esq, (0.0, 0.0, 1.0)))
        return tuple(d * HOMBRO_ADELANTA * cuanto(t))
    claves = [(k * m.largo / 16, f(k * m.largo / 16)) for k in range(17)]
    m.mover("brazo_i", *claves)


def _ag():
    return dict(TM.AG_GIROS)


def arco_tensar():
    """Tensar (3,2 s): sube el arco hasta apuntar, se pone del todo de lado y tira de la cuerda hasta la cara; y aguanta tenso
    (la mano y el arco tiemblan cada vez mas) hasta que suelta (desde 0,8)."""
    L = 3.2
    m = Mov("arco_tensar", L, bucle=False)
    r = TM._r(2.4)
    _cuerpo(m, [(0.0, TM.AG_CADERA, _ag(), TM.AG_CABEZA), (0.5, AT_CADERA, AT_GIROS, AT_CABEZA),
                (L, (0.0, AT_CADERA[1] - 0.05, 0.0), AT_GIROS, AT_CABEZA)],
            temblor=lambda t: np.array([0.6 * r(t, 2), 0.0, 0.0]) * min(1.0, max(0.0, (t - 0.8) / 0.8)))
    esq = H.esqueleto()
    ka, km = [], []
    pasos = [0.0, 0.08, 0.16, 0.24, 0.32, 0.4, 0.48, 0.56, 0.64, 0.72, 0.8] + [0.8 + 0.2 * k for k in range(1, 13)]
    for t in pasos:
        sb = A.suave(t / 0.42)                      # sube el arco
        sd = A.suave((t - 0.12) / 0.62)             # tira de la cuerda
        tiembla = min(1.0, max(0.0, (t - 0.8) / 2.4))
        tem = (0.004 * tiembla * math.sin(t * 37.0), 0.005 * tiembla * math.sin(t * 29.0 + 1.0), 0.0)
        a0, c0 = listo(m, t, esq)
        a1, c1 = tenso(m, t, esq, tem)
        arco = _mezcla_arco(a0, a1, sb)
        tirada = BRAZO_CUERDA + (TENSA - BRAZO_CUERDA) * sd
        codo = nrm(np.asarray(c0) * (1 - sd) + np.asarray(c1) * sd)
        ka.append((t, arco))
        km.append((t, mano_en_cuerda(arco, tirada, tuple(codo))))
    _poner(m, ka, km)
    _adelanta(m, esq, lambda t: A.suave(t / 0.45))
    _pies(m, [(0.0, TM.AG_PIE_D), (0.45, AT_PIE_D), (L, AT_PIE_D)], [(0.0, TM.AG_PIE_I), (0.45, AT_PIE_I), (L, AT_PIE_I)])
    return m


def arco_soltar():
    """Soltar (0,7 s): la mano de la cuerda sale hacia atras por la cara, el arco se va hacia delante (la pala de arriba hacia el
    blanco) y vuelve a estar listo, con la mano en la cuerda."""
    L = 0.7
    m = Mov("arco_soltar", L, bucle=False)
    _cuerpo(m, [(0.0, AT_CADERA, AT_GIROS, AT_CABEZA), (0.28, AT_CADERA, AT_GIROS, (AT_CABEZA[0] - 2.0, AT_CABEZA[1], 6.0)),
                (0.62, TM.AG_CADERA, _ag(), TM.AG_CABEZA), (L, TM.AG_CADERA, _ag(), TM.AG_CABEZA)])
    esq = H.esqueleto()
    ka, km = [], []
    for t in [0.0, 0.03, 0.06, 0.1, 0.15, 0.2, 0.28, 0.36, 0.44, 0.52, 0.6, L]:
        a1, c1 = tenso(m, t, esq)
        a0, c0 = listo(m, t, esq)
        # el arco: se va hacia delante (gira por su x: la pala de arriba hacia el blanco) y vuelve
        tumba = 14.0 * A.suave(t / 0.07) * (1.0 - A.suave((t - 0.22) / 0.3))
        G, R, codo_i = a1
        Rx = A.q_a_matriz(A.q_eje(R[:, 0], tumba))
        arco_t = (G + R[:, 1] * 0.5 * A.suave(t / 0.07) * (1.0 - A.suave((t - 0.22) / 0.3)), Rx @ R, codo_i)
        s = A.suave((t - 0.3) / 0.32)
        arco = _mezcla_arco(arco_t, a0, s)
        ka.append((t, arco))
        # la mano: suelta y sale hacia atras y afuera por la cara; luego vuelve a la cuerda
        sale = A.suave(t / 0.08)
        G1, R1, _ = a1
        cuerda = G1 + R1 @ cuerda_en(TENSA)
        fuera = cuerda + R1 @ np.array([0.0, -2.6 * sale, 0.0]) + np.asarray(TM.al_pecho_m(m, t, esq, (-0.9, -0.3, 0.0))) * sale
        h = R1[:, 2]
        f = orto(h, R1[:, 1])
        mano_suelta = (fuera + R1 @ np.array([0.0, -0.35, 0.0]), h, f)
        vuelta = mano_en_cuerda(a0, BRAZO_CUERDA, c0)
        k = A.suave((t - 0.32) / 0.26)
        g = np.asarray(mano_suelta[0]) * (1 - k) + np.asarray(vuelta[0]) * k
        hh = nrm(np.asarray(mano_suelta[1]) * (1 - k) + np.asarray(vuelta[1]) * k)
        ff = orto(hh, np.asarray(mano_suelta[2]) * (1 - k) + np.asarray(vuelta[2]) * k)
        codo = nrm(np.asarray(c1) * (1 - k) + np.asarray(c0) * k)
        km.append((t, (tuple(g), tuple(hh), ff, tuple(codo))))
    _poner(m, ka, km)
    _adelanta(m, esq, lambda t: 1.0 - A.suave((t - 0.3) / 0.32))
    _pies(m, [(0.0, AT_PIE_D), (0.3, AT_PIE_D), (0.62, TM.AG_PIE_D), (L, TM.AG_PIE_D)],
          [(0.0, AT_PIE_I), (0.3, AT_PIE_I), (0.62, TM.AG_PIE_I), (L, TM.AG_PIE_I)])
    return m


# la aljaba (en los ejes del pecho, que la lleva): las culatas de las flechas asoman por encima del hombro derecho
def _aljaba():
    import tirador as TI
    d = np.asarray(nrm(TI.ALJ_ARRIBA - TI.ALJ_ABAJO))
    return d, TI.ALJ_ARRIBA + d * 2.0


_ALJ_D, CULATAS_ALJABA = _aljaba()


def arco_cargar():
    """Encocar una flecha (1,2 s): la derecha deja la cuerda, va por encima del hombro a la aljaba, coge una flecha por la culata
    (0,38), la saca hacia arriba y hacia fuera, la trae por delante del hombro, la pone en la repisa y la encoca (0,92); y coge
    la cuerda."""
    L = 1.2
    m = Mov("arco_cargar", L, bucle=False)
    g_atras = dict(TM.AG_GIROS)
    g_atras["pecho"] = (TM.AG_GIROS["pecho"][0] - 3.0, TM.AG_GIROS["pecho"][1] - 10.0, 0.0)
    g_atras["cintura"] = (TM.AG_GIROS["cintura"][0], TM.AG_GIROS["cintura"][1] - 4.0, 0.0)
    g_mira = dict(TM.AG_GIROS)
    g_mira["cuello"] = (TM.AG_GIROS["cuello"][0] + 8.0, TM.AG_GIROS["cuello"][1], 0.0)
    cab_mira = (TM.AG_CABEZA[0] + 10.0, TM.AG_CABEZA[1] - 6.0, TM.AG_CABEZA[2])
    _cuerpo(m, [(0.0, TM.AG_CADERA, _ag(), TM.AG_CABEZA), (0.36, TM.AG_CADERA, g_atras, (TM.AG_CABEZA[0] - 4.0, TM.AG_CABEZA[1],
                                                                                         4.0)),
                (0.62, TM.AG_CADERA, _ag(), TM.AG_CABEZA), (0.86, TM.AG_CADERA, g_mira, cab_mira),
                (1.0, TM.AG_CADERA, g_mira, cab_mira), (L, TM.AG_CADERA, _ag(), TM.AG_CABEZA)])
    esq = H.esqueleto()
    ka, km = [], []
    # el arco: listo; mientras encoca, mas cerca del cuerpo y algo mas bajo (si no, la derecha no llega)
    def arco_en(t):
        k = math.sin(math.pi * min(1.0, max(0.0, (t - 0.5) / 0.66)))
        return listo(m, t, esq, (-0.9 * k, -0.9 * k, -1.6 * k))

    for t in [0.0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.88, 0.95, 1.02, 1.1, L]:
        ka.append((t, arco_en(t)[0]))

    a0, c0 = arco_en(0.0)
    km.append((0.0, mano_en_cuerda(a0, BRAZO_CUERDA, c0)))
    # deja la cuerda: atras y arriba
    a1, c1 = arco_en(0.1)
    d1 = mano_en_cuerda(a1, BRAZO_CUERDA + 1.2, c1)
    km.append((0.1, (tuple(np.asarray(d1[0]) + np.array([-0.4, 1.4, -0.6])), d1[1], d1[2], c1)))
    # por encima del hombro derecho, a la aljaba (el codo arriba y afuera)
    codo_arriba = (-0.75, 0.6, 0.1)
    abajo = -np.asarray(_ALJ_D)
    km.append((0.24, ((-4.3, 29.4, -0.8), nrm((0.2, -0.5, -0.8)), orto(nrm((0.2, -0.5, -0.8)), (1.0, 0.0, 0.0)), codo_arriba)))
    coge = CULATAS_ALJABA + np.array([-0.25, 0.35, -0.35])
    km.append((0.38, (tuple(coge), tuple(abajo), orto(abajo, (1.0, 0.0, 0.0)), codo_arriba)))
    # la saca hacia arriba y afuera (la flecha cuelga, la punta abajo, por fuera del hombro)
    h52 = nrm((0.12, -0.96, -0.25))
    km.append((0.52, ((-5.6, 31.0, -1.7), h52, orto(h52, (1.0, 0.0, 0.0)), (-0.8, 0.4, -0.2))))
    # por delante del hombro, la punta hacia delante y abajo
    h68 = nrm((0.1, -0.68, 0.72))
    km.append((0.68, ((-5.4, 26.4, 3.6), h68, orto(h68, (1.0, 0.0, 0.0)), (-0.7, -0.3, -0.6))))
    # a la repisa: la flecha a lo largo (de la cuerda hacia la repisa), encocandola
    a84, c84 = arco_en(0.82)
    a92, c92 = arco_en(0.92)
    for t, a, c, lado in ((0.82, a84, c84, 1.0), (0.92, a92, c92, 0.0)):
        G, R, _ = a
        s = G + R @ cuerda_en(BRAZO_CUERDA)
        dirf = nrm(G + R @ REPISA - s)
        # (antes de encocar, la culata a un lado de la cuerda y algo por encima: luego entra)
        g = s + np.asarray(dirf) * FLECHA_MANO + R @ np.array([-1.4, -0.6, 0.9]) * lado
        km.append((t, (tuple(g), dirf, orto(dirf, R[:, 2]), c)))
    # coge la cuerda (listo)
    for t in (1.06, L):
        a, c = arco_en(t)
        km.append((t, mano_en_cuerda(a, BRAZO_CUERDA, c)))
    _poner(m, ka, km)
    _pies(m, [(0.0, TM.AG_PIE_D), (L, TM.AG_PIE_D)], [(0.0, TM.AG_PIE_I), (L, TM.AG_PIE_I)])
    return m


def todas():
    return [arco_cargar(), arco_tensar(), arco_soltar()]


# lo que usa el juego de cada uno (segundos)
TIRO = {
    "arco_cargar": {"cuerda": [0.0, 0.08, 1.0, 1.2], "flecha": [0.38, 0.92]},
    "arco_tensar": {"cuerda": [0.0, 3.2], "suelta": [0.8]},
    "arco_soltar": {"cuerda": [0.56, 0.7], "suelta": [0.0]},
}


def tiro_de_guardias():
    """La cuerda en lo del arquero de antes: la guardia y andar en guardia (todo), la alerta (desde 0,6)."""
    out = {"arco_guardia": {"cuerda": [0.0, 2.4]}, "arco_alerta": {"cuerda": [0.6, 0.95]}}
    for m in TM.arco_andares():
        out[m.nombre] = {"cuerda": [0.0, round(m.largo, 4)]}
    return out


def en_cuerda(nombre, t, tiros):
    """Si la mano derecha tiene la cuerda en t (segun los tramos de `cuerda`)."""
    c = tiros.get(nombre, {}).get("cuerda", [])
    return any(c[k] <= t <= c[k + 1] for k in range(0, len(c) - 1, 2))


# ------------------------------------------------------------------ verlo sin el juego (la cuerda y la flecha como en el juego)

def _cuerda_tris(P0, P1, R, o, uv, n=4, r=0.07):
    """Un tubo fino de P0 a P1 (ejes del arco, desde el agarre) puesto en el cuerpo con R y o (pixeles)."""
    a, b = np.asarray(P0, float), np.asarray(P1, float)
    d = nrm(b - a)
    e1 = np.asarray(orto(d, (1.0, 0.0, 0.0)))
    e2 = np.cross(d, e1)
    tris = []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        v0 = e1 * math.cos(a0) + e2 * math.sin(a0)
        v1 = e1 * math.cos(a1) + e2 * math.sin(a1)
        pts = [a + v0 * r, a + v1 * r, b + v1 * r, b + v0 * r]
        P = np.array([(R @ p + o) / 16.0 for p in pts])
        nn = R @ nrm(v0 + v1)
        for i, j, k2 in ((0, 1, 2), (0, 2, 3)):
            tris.append((P[[i, j, k2]], np.array([nn, nn, nn]), [uv, uv, uv], 0))
    return tris


def escena(esq, pose, ps, tex, nombre, t, cargado=True):
    """Los triangulos del arquero con el arco (el dibujo que toque segun lo tensado), la cuerda y la flecha (encocada o en la
    mano), como los pone el juego."""
    tiros = {**TIRO, **tiro_de_guardias()}
    mundo = esq.mundo(pose)
    gi = np.array([H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
    gd = np.array([-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
    Mi, Md = mundo["mano_i"], mundo["mano_d"]
    oi, Ri = (Mi @ np.array([*gi, 1.0]))[:3], Mi[:3, :3]
    od, Rd = (Md @ np.array([*gd, 1.0]))[:3], Md[:3, :3]
    # la cuerda: donde la pellizca la mano (ejes del arco), si la tiene
    s = Ri.T @ (od - oi) + np.array([0.0, 0.35, 0.0])
    tiene = en_cuerda(nombre, t, tiros) and abs(s[0]) < 1.6 and -15.0 < s[1] < -1.0 and -2.5 < s[2] < 5.0
    tension = min(1.0, max(0.0, (-s[1] - BRAZO_CUERDA) / (TENSA - BRAZO_CUERDA))) if tiene else 0.0
    k, tn = nivel(tension)
    arco = "arco_largo_%d" % k if tiene else "arco_largo"
    tc = TIRO.get(nombre, {})
    fl = tc.get("flecha")
    if fl is not None:
        con_flecha = t >= fl[0]
    elif nombre == "arco_soltar":
        con_flecha = False
    else:
        con_flecha = cargado
    armas = {"i": arco}
    if con_flecha:
        armas["flecha"] = "flecha"
    tris, atlas = TM.escena(esq, pose, ps, tex, {"i": arco})
    # (la textura de la cuerda: la del dibujo del arco con cuerda; la de la flecha: la suya)
    import vista_malla as V  # noqa: F401
    th, tw = atlas.shape[:2]
    extra = [("arco_largo", "cuerda"), ("flecha", "asta"), ("flecha", "hueso"), ("flecha", "pluma"), ("flecha", "punta")]
    sitio = {}
    nuevo = np.zeros((th, tw + 128 * len(extra), 4), np.uint8)
    nuevo[:, :tw] = atlas
    for i, (mod, hueco) in enumerate(extra):
        im = TM._modelo(mod)[1][hueco]
        nuevo[:128, tw + 128 * i:tw + 128 * (i + 1)] = im
        sitio[(mod, hueco)] = tw + 128 * i
    W = nuevo.shape[1]
    # (las uv de lo de antes, otra vez: el atlas es mas ancho)
    tris = [(P, N, [(u * tw / W, v) for u, v in uvs], m) for P, N, uvs, m in tris]
    if tiene:
        uv = ((sitio[("arco_largo", "cuerda")] + 64) / W, 32 / th)
        a, b = culatas(tn)
        p = np.array([0.0, s[1], s[2]])
        tris += _cuerda_tris(a, p, Ri, oi, uv) + _cuerda_tris(p, b, Ri, oi, uv)
    if con_flecha and not (fl is not None and t < fl[0]):
        encocada = tiene and (fl is None or t >= fl[1])
        caras, _ = TM._modelo("flecha")
        if encocada:
            p = np.array([0.0, s[1], s[2]])
            d = np.asarray(nrm(REPISA - p))
            x = np.asarray(orto(d, (1.0, 0.0, 0.0)))
            y = np.cross(d, x)
            Rf = Ri @ np.column_stack([x, y, d])
            of = oi + Ri @ (p + d * FLECHA_CULATA)
        else:
            Rf = Rd
            of = od + Rd @ np.array([0.0, 0.0, FLECHA_CULATA - FLECHA_MANO])
        for c in caras:
            P = ((Rf @ (np.array(c["p"], float) - 8.0).T).T + of) / 16.0
            nn = Rf @ np.array(c["n"], float)
            x0 = sitio[("flecha", c["t"])]
            uvs = [((x0 + u * 8) / W, (v * 8) / th) for u, v in c["uv"]]
            idx = [(0, 1, 2)] if len(P) == 3 else [(0, 1, 2), (0, 2, 3)]
            for i, j, k2 in idx:
                tris.append((P[[i, j, k2]], np.array([nn, nn, nn]), [uvs[i], uvs[j], uvs[k2]], 0))
    return tris, nuevo, tension


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), ts=None):
    import tirador as TI
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = H.esqueleto()
    ps, tex = TI.hacer(TI.GRUPOS, paleta="arquero")
    ps = [p for p in ps if p.grupo is None or p.grupo in TI.ARQUERO]
    ts = ts or [m.largo * j / max(1, n - 1) for j in range(n)]
    filas = []
    for k in camaras:
        cam, mira = TM.CAMS[k]
        cuadros = []
        for t in ts:
            pose = m.pose(t, esq)
            tris, atlas, tension = escena(esq, pose, ps, tex, m.nombre, t)
            im = V.dibujar(tris, atlas, cam, mira, ancho=200, alto=260, fov=40, ss=1)
            ImageDraw.Draw(im).text((3, 247), "t %.2f  tension %.2f" % (t, tension), fill=(255, 255, 160))
            cuadros.append(im)
        fila = Image.new("RGB", (200 * len(ts), 260))
        for j, c in enumerate(cuadros):
            fila.paste(c, (200 * j, 0))
        filas.append(fila)
    out = Image.new("RGB", (200 * len(ts), 260 * len(filas) + 16), (30, 30, 36))
    for j, f in enumerate(filas):
        out.paste(f, (0, 16 + 260 * j))
    ImageDraw.Draw(out).text((4, 2), "%s (%.2f s)" % (m.nombre, m.largo), fill=(255, 255, 255))
    out.save(os.path.join(carpeta, m.nombre + ".png"))


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        nn = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 8
        ts = [float(x) for x in sys.argv[sys.argv.index("--t") + 1].split(",")] if "--t" in sys.argv else None
        for m in todas():
            if solo and m.nombre not in solo:
                continue
            tira(m, carpeta, n=nn, camaras=cams, ts=ts)
            print("vista", m.nombre, " le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in TM.alcance(m).items()})
    elif "--alcance" in sys.argv:
        for m in todas():
            print(m.nombre, {k: (round(v[0], 2), round(v[1], 2)) for k, v in TM.alcance(m).items()})
