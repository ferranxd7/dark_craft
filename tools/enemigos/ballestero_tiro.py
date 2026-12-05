"""Los disparos del ballestero hueco (parte 13e2b): apuntar, disparar y armar la ballesta. Con el esqueleto del soldado y las
herramientas de `tirador_mov.py`; al armarla, la ballesta va suelta de las manos (`Mov.libre`: se apoya en el suelo por el estribo)
y las manos van por su cuenta.

    apuntar   (3,0 s) la culata en la mejilla, quieto, apuntando (respira y tiembla un poco): dispara cuando quiere (desde 0,3)
    disparo   (0,55 s) suelta: la ballesta da un golpe hacia arriba (la verga que se suelta), la cabeza se va atras y vuelve
    armar     (2,8 s) baja la ballesta y la pone de punta en el suelo, mete el pie derecho en el estribo, se agacha y coge la
              cuerda con las dos manos (0,85), tira de ella hacia arriba por el tablero hasta la nuez (1,55: queda armada), saca el
              pie, sube la ballesta delante de la tripa, coge un virote de la aljaba de la cadera (2,1), lo pone en el tablero (2,35)
              y vuelve a apuntar

Lo que usa el juego (`TIRO`, en el JSON con lo del combate): `cuerda` (de cuando a cuando las manos tiran de la cuerda), `cebada`
(cuando la cuerda queda en la nuez), `flecha` (cuando coge el virote y cuando lo pone) y `suelta` (en apuntar, desde cuando puede
disparar; en disparo, cuando sale el virote). La cuerda de las puntas de la verga a las manos y el virote en la mano los dibuja el
juego (`client/enemigos/BallestaBallestero`); aqui se dibujan igual para verlos sin el juego.

    python3 tools/enemigos/ballestero_tiro.py --vistas DIR [--solo armar] [--t 0,0.5,1.0] [--camaras lado,tres_cuartos] [--n 8]
    python3 tools/enemigos/ballestero_tiro.py --alcance
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import arquero_tiro as AT  # noqa: E402
import hueco as H  # noqa: E402
import hueco_mov as HM  # noqa: E402
import tirador_mov as TM  # noqa: E402
from movimientos import Mov, marco_mano  # noqa: E402

nrm, orto = TM.nrm, TM.orto

# ------------------------------------------------------------------ la ballesta (en sus ejes, desde el agarre: x a la izquierda
# de quien apunta, y arriba —el tablero—, z hacia la verga y el estribo); las mismas cuentas que `armas3d.ballesta`

ESTRIBO = np.array([0.0, -0.1, 9.48])          # lo de abajo del estribo
PUNTAS_REPOSO = (np.array([-6.2, 0.51, 5.43]), np.array([6.2, 0.51, 5.43]))
PUNTAS_TENSANDO = (np.array([-6.03, 0.51, 4.98]), np.array([6.03, 0.51, 4.98]))
NUEZ = np.array([0.0, 0.58, 2.72])             # la cuerda en la nuez (armada)
VIROTE_CENTRO = np.array([0.0, 0.55, 5.68])    # el centro del virote encima del tablero (armada)
VIROTE_MANO = 1.0                              # en la mano, lo coge a 1 de la culata (el centro, 2,7 - 1 por delante)
DELANTE = 2.7                                  # la mano izquierda, debajo del tablero, por delante del agarre

# donde se apoya: el estribo en el suelo delante del pie derecho (en los ejes del cuerpo), la ballesta de punta, con el tablero
# hacia el ballestero y la culata algo hacia delante (INCLINA grados: asi no le da en el pecho al agacharse sobre ella)
SUELO = np.array([-0.75, 0.0, 6.9])
INCLINA = 22.0
_c, _s = math.cos(math.radians(INCLINA)), math.sin(math.radians(INCLINA))
R_SUELO = np.column_stack([(-1.0, 0.0, 0.0), (0.0, _s, -_c), (0.0, -_c, -_s)])   # de la ballesta al cuerpo
G_SUELO = SUELO - R_SUELO @ ESTRIBO


def _de_R(R):
    """(hoja, filo) de una matriz de la ballesta (columnas x, y, z): su +z y su -y."""
    return tuple(R[:, 2]), tuple(-R[:, 1])


def _R(h, f):
    return AT._R(h, f)


# ------------------------------------------------------------------ las posturas

def _apunta(m, t, esq, desp=(0.0, 0.0, 0.0), arriba=0.0):
    """La ballesta apuntando en t (ejes del pecho: G, R) con la cabeza como este; `arriba`: lo que se levanta la punta (grados)."""
    G, h, f, codo = TM._apuntando(m, t, esq, desp=desp)
    R = _R(h, f)
    if arriba:
        # gira alrededor del x de la ballesta por la culata (la mejilla): la punta sube
        q = A.q_eje(R[:, 0], -arriba)
        Rq = A.q_a_matriz(q)
        culata = np.asarray(G) - R[:, 2] * TM.CULATA
        R = Rq @ R
        G = culata + R[:, 2] * TM.CULATA
    return np.asarray(G, float), R, codo


def _manos_en(G, R, codo_d=(-0.55, -0.8, -0.2), codo_i=(0.7, -0.7, -0.3)):
    """Las dos manos en la ballesta (ejes del pecho): la derecha en el agarre (la llave), la izquierda debajo del tablero."""
    h, f = _de_R(R)
    Gi = np.asarray(G) + R[:, 2] * DELANTE
    return (tuple(G), h, f, codo_d), (tuple(Gi), h, f, codo_i)


def _poner(m, claves_arma, claves_d, claves_i):
    m.libre([(t, tuple(g)) for t, g, _ in claves_arma], [(t, _de_R(R)[0]) for t, _, R in claves_arma],
            [(t, _de_R(R)[1]) for t, _, R in claves_arma])
    HM._espada(m, [(t,) + tuple(d) for t, d in claves_d])
    TM._arco(m, [(t,) + tuple(i) for t, i in claves_i])


def _cuerpo(m, claves):
    AT._cuerpo(m, claves)


def _pies(m, cd, ci, polos=(14.0, 14.0)):
    ad, ai = math.radians(polos[0]), math.radians(polos[1])
    cvd = A.Curva([(t, p) for t, p in cd])
    cvi = A.Curva([(t, p) for t, p in ci])
    m.ik("pierna_d", lambda t: np.ravel(cvd(t)), (-math.sin(ad), 0.0, math.cos(ad)))
    m.ik("pierna_i", lambda t: np.ravel(cvi(t)), (math.sin(ai), 0.0, math.cos(ai)))


def _g():
    return dict(TM.G_GIROS)


def apuntar():
    """Apuntando (3 s): la culata en la mejilla, quieto; respira despacio y tiembla un poco (cada vez mas)."""
    L = 3.0
    m = Mov("apuntar", L, bucle=False)
    r = TM._r(2.4)
    m.mover("cadera", *[(k * L / 15, (0.0, TM.G_CADERA[1] - 0.08 * r(k * L / 15, 2), TM.G_CADERA[2])) for k in range(16)])
    for h, g in TM.G_GIROS.items():
        m.giro_f(h, lambda t, g=g, h=h: (g[0] + (0.6 * r(t, 2) if h == "pecho" else 0.0), g[1], g[2]))
    m.giro_f("cabeza", lambda t: (TM.G_CABEZA[0] + 0.4 * r(t, 2), TM.G_CABEZA[1], TM.G_CABEZA[2]))
    esq = H.esqueleto()
    claves = []
    for k in range(16):
        t = k * L / 15
        tiembla = min(1.0, t / L)
        claves.append((t,) + TM._apuntando(m, t, esq, hacia=(0.004 * tiembla * math.sin(t * 31.0),
                                                              0.02 * r(t, 2) + 0.005 * tiembla * math.sin(t * 23.0), 1.0)))
    TM._ballesta(m, claves)
    a = math.radians(14.0)
    m.ik("pierna_d", TM.G_PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", TM.G_PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


def disparo():
    """Disparar (0,55 s): la verga suelta da un golpe: la punta sube y la ballesta se va un poco atras; la cabeza con ella; y
    vuelve a apuntar (ya sin el virote)."""
    L = 0.55
    m = Mov("disparo", L, bucle=False)
    cab = TM.G_CABEZA
    _cuerpo(m, [(0.0, TM.G_CADERA, _g(), cab), (0.06, (0.0, TM.G_CADERA[1], -0.25), _g(), (cab[0] - 6.0, cab[1], cab[2])),
                (0.3, TM.G_CADERA, _g(), (cab[0] - 1.0, cab[1], cab[2])), (L, TM.G_CADERA, _g(), cab)])
    esq = H.esqueleto()
    claves = []
    for t in (0.0, 0.03, 0.06, 0.1, 0.16, 0.24, 0.34, 0.45, L):
        sube = 7.0 * A.suave(t / 0.05) * (1.0 - A.suave((t - 0.08) / 0.4))
        atras = 0.6 * A.suave(t / 0.05) * (1.0 - A.suave((t - 0.06) / 0.3))
        G, h, f, codo = TM._apuntando(m, t, esq, desp=(0.0, 0.0, 0.0))
        R = _R(h, f)
        culata = np.asarray(G) - R[:, 2] * TM.CULATA
        Rq = A.q_a_matriz(A.q_eje(R[:, 0], -sube)) @ R
        G2 = culata + Rq[:, 2] * TM.CULATA - Rq[:, 2] * atras
        h2, f2 = _de_R(Rq)
        claves.append((t, tuple(G2), h2, f2, codo))
    TM._ballesta(m, claves)
    a = math.radians(14.0)
    m.ik("pierna_d", TM.G_PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", TM.G_PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


# armar: agachado sobre la ballesta (de las caderas hacia delante, las caderas atras y abajo), el pie derecho delante en el
# estribo y el izquierdo atras
AR_CADERA = (0.0, -5.2, -1.6)
AR_GIROS = {"cadera": (52.0, -6.0, 0.0), "cintura": (18.0, 0.0, 0.0), "pecho": (12.0, 3.0, 0.0), "cuello": (-14.0, 0.0, 0.0)}
AR_CABEZA = (-22.0, 0.0, 0.0)
# con la cuerda en la nuez (se ha ido levantando al tirar)
AR2_CADERA = (0.0, -4.6, -1.3)
AR2_GIROS = {"cadera": (46.0, -5.0, 0.0), "cintura": (17.0, 0.0, 0.0), "pecho": (10.0, 2.0, 0.0), "cuello": (-12.0, 0.0, 0.0)}
AR2_CABEZA = (-18.0, 0.0, 0.0)
# cargando el virote: derecho, la ballesta delante de la tripa
CV_CADERA = (0.0, -0.9, 0.0)
CV_GIROS = {"cadera": (4.0, -10.0, 0.0), "cintura": (5.0, -4.0, 0.0), "pecho": (7.0, -6.0, 0.0), "cuello": (6.0, 4.0, 0.0)}
CV_CABEZA = (12.0, -4.0, 0.0)
# la ballesta cargando el virote (ejes del cuerpo: delante de la tripa, a nivel, el tablero arriba)
_HV = nrm((0.18, 0.08, 0.98))
CARGA = (np.array([-1.4, 15.6, 5.2]), _R(_HV, orto(_HV, (0.0, -1.0, 0.0))))


# por donde pasa la mano izquierda al bajar (ejes del cuerpo: el agarre, la hoja, el filo y el codo)
_PASO_I = (np.array([0.9, 12.8, 8.2]), nrm((-0.25, -0.75, 0.6)), (0.0, -0.6, -0.8), (0.9, 0.1, -0.4))


def armar():
    """Armar la ballesta (2,8 s): de punta en el suelo, el pie en el estribo, tira de la cuerda con las dos manos hasta la nuez,
    saca el pie, coge un virote de la aljaba de la cadera, lo pone en el tablero y vuelve a apuntar."""
    L = 2.8
    m = Mov("armar", L, bucle=False)
    g0 = _g()
    _cuerpo(m, [(0.0, TM.G_CADERA, g0, TM.G_CABEZA), (0.3, (0.0, -1.6, -0.6), {k: tuple(np.asarray(g0[k]) * 0.4 + np.asarray(
                    AR_GIROS[k]) * 0.6) for k in g0}, (-10.0, 2.0, 0.0)),
                (0.62, AR_CADERA, AR_GIROS, AR_CABEZA), (0.85, AR_CADERA, AR_GIROS, AR_CABEZA),
                (1.55, AR2_CADERA, AR2_GIROS, AR2_CABEZA), (1.85, CV_CADERA, CV_GIROS, CV_CABEZA),
                (2.35, CV_CADERA, CV_GIROS, CV_CABEZA), (2.65, TM.G_CADERA, g0, TM.G_CABEZA), (L, TM.G_CADERA, g0, TM.G_CABEZA)])
    esq = H.esqueleto()

    def a_pecho(t, G, R):
        _, punto, vector = AT._cuerpo_a_pecho(m, t, esq)
        return punto(G), np.column_stack([vector(R[:, k]) for k in range(3)])

    ts = [round(0.05 * k, 3) for k in range(int(L / 0.05) + 1)]
    arma, md, mi = [], [], []
    for t in ts:
        # la ballesta: apuntando; baja y se pone de punta (0,3 a 0,6); en el suelo (0,6 a 1,55); sube delante de la tripa
        # (1,55 a 1,85); quieta mientras pone el virote; sube a apuntar (2,35 a 2,7)
        Ga, Ra, _ = _apunta(m, t, esq)
        Gs, Rs = a_pecho(t, G_SUELO, R_SUELO)
        Gc, Rc = a_pecho(t, *CARGA)
        if t <= 0.6:
            s = A.suave((t - 0.04) / 0.56)
            G, R, _ = AT._mezcla_arco((Ga, Ra, (0, 0, 1)), (Gs, Rs, (0, 0, 1)), s)
        elif t <= 1.55:
            G, R = Gs, Rs
        elif t <= 2.35:
            s = A.suave((t - 1.55) / 0.3)
            G, R, _ = AT._mezcla_arco((Gs, Rs, (0, 0, 1)), (Gc, Rc, (0, 0, 1)), s)
        else:
            s = A.suave((t - 2.35) / 0.35)
            G, R, _ = AT._mezcla_arco((Gc, Rc, (0, 0, 1)), (Ga, Ra, (0, 0, 1)), s)
        arma.append((t, G, R))
    # las manos: en la ballesta salvo al tirar de la cuerda (las dos) y al coger el virote (la derecha)
    tirar_desde, tirar_hasta = 0.85, 1.55
    _, vec0 = None, None
    for t, G, R in arma:
        d, i = _manos_en(G, R)
        _, punto, vector = AT._cuerpo_a_pecho(m, t, esq)
        # (la ballesta en el suelo; despues de armarla, la de ahora: se la lleva con la cuerda en la nuez)
        Gs, Rs = a_pecho(t, G_SUELO, R_SUELO) if t <= tirar_hasta else (G, R)
        if 0.03 < t < 1.75:
            # a la cuerda: de la de reposo (0,85) a la nuez (1,55), las manos a los lados del tablero; la izquierda la suelta
            # en cuanto la baja (la derecha la lleva al suelo) y va derecha a la cuerda
            k = A.suave((t - tirar_desde) / (tirar_hasta - tirar_desde))
            cz = PUNTAS_REPOSO[0][2] + (NUEZ[2] - PUNTAS_REPOSO[0][2]) * k
            cy = 0.62
            for lado, s in (("d", 1.0), ("i", -1.0)):
                if lado == "d" and t <= 0.6:
                    continue
                p = Gs + Rs @ np.array([s * 1.15, cy, cz])
                # el puno a lo largo de la cuerda; su -y hacia el tablero (abajo de la ballesta: hacia el suelo, por delante)
                h = Rs[:, 0] * (-s)
                f = orto(h, -Rs[:, 1])
                codo = tuple(vector(nrm((s * 0.9, 0.2, -0.4))))
                mano = (tuple(p), tuple(h), f, codo)
                # (antes de cogerla y al soltarla, a medio camino de donde estaba)
                if t < tirar_desde:
                    w = A.suave((t - (0.6 if lado == "d" else 0.12)) / (tirar_desde - (0.6 if lado == "d" else 0.12)))
                elif t > tirar_hasta:
                    w = 1.0 - A.suave((t - tirar_hasta) / 0.2)
                else:
                    w = 1.0
                base = d if lado == "d" else i
                if lado == "i" and t < tirar_desde:
                    # la izquierda: de la ballesta a un sitio de paso delante de la rodilla (asi no se estira hacia la ballesta
                    # que baja lejos) y de ahi a la cuerda
                    paso = (tuple(punto(_PASO_I[0])), tuple(vector(_PASO_I[1])), orto(vector(_PASO_I[1]), vector(_PASO_I[2])),
                            tuple(vector(nrm(_PASO_I[3]))))
                    if t <= 0.42:
                        w = A.suave((t - 0.03) / 0.39)
                        mano = paso
                    else:
                        w = A.suave((t - 0.42) / (tirar_desde - 0.42))
                        base = paso
                g = np.asarray(base[0]) * (1 - w) + np.asarray(mano[0]) * w
                hh = nrm(np.asarray(base[1]) * (1 - w) + np.asarray(mano[1]) * w)
                ff = orto(hh, np.asarray(base[2]) * (1 - w) + np.asarray(mano[2]) * w)
                cc = nrm(np.asarray(base[3]) * (1 - w) + np.asarray(mano[3]) * w)
                if lado == "d":
                    d = (tuple(g), tuple(hh), ff, tuple(cc))
                else:
                    i = (tuple(g), tuple(hh), ff, tuple(cc))
        md.append((t, d))
        mi.append((t, i))
    # la derecha coge un virote de la aljaba (2,1) y lo pone en el tablero (2,35)
    _VIROTE_ALJ = np.array([-2.45, 20.4, -2.75])    # la culata de los virotes, en los ejes de la cadera
    out_d = []
    for t, d in md:
        if 1.9 <= t <= 2.5:
            mundo = TM.giro_pecho(m, t, esq)
            inv = np.linalg.inv(mundo["pecho"])
            coge = (inv @ (mundo["cadera"] @ np.array([*_VIROTE_ALJ, 1.0])))[:3]
            abajo = (inv[:3, :3] @ mundo["cadera"][:3, :3]) @ np.array([0.03, -1.0, 0.1])
            G, R = [(g, r) for tt, g, r in arma if tt == t][0]
            # (el virote en el tablero: su culata en la nuez, la mano a 1 de ella)
            pone = G + R @ (VIROTE_CENTRO - np.array([0.0, 0.0, 2.7 - VIROTE_MANO])) + R[:, 1] * 0.35
            if t <= 2.1:
                s = A.suave((t - 1.9) / 0.2)
                g = np.asarray(d[0]) * (1 - s) + coge * s
                h = nrm(np.asarray(d[1]) * (1 - s) + abajo * s)
                f = orto(h, (1.0, 0.0, 0.0))
                c = (-0.8, -0.3, -0.5)
            elif t <= 2.35:
                s = A.suave((t - 2.1) / 0.25)
                arc = np.array([-1.2, 1.6, 0.4]) * math.sin(math.pi * s)
                g = coge * (1 - s) + pone * s + arc
                h = nrm(abajo * (1 - s) + R[:, 2] * s)
                f = orto(h, (-R[:, 1]) * s + np.array([1.0, 0.0, 0.0]) * (1 - s))
                c = (-0.8, -0.4, -0.3)
            else:
                s = A.suave((t - 2.35) / 0.15)
                g = pone * (1 - s) + np.asarray(d[0]) * s
                h = nrm(R[:, 2] * (1 - s) + np.asarray(d[1]) * s)
                f = orto(h, np.asarray(d[2]))
                c = (-0.55, -0.8, -0.2)
            d = (tuple(g), tuple(h), f, tuple(nrm(c)))
        out_d.append((t, d))
    _poner(m, arma, out_d, mi)
    # (los hombros, metidos como al apuntar mientras la tiene en la cara)
    m.hombros([(0.0, TM.HOMBROS), (0.3, (0.0, 0.0, 0.0)), (2.4, (0.0, 0.0, 0.0)), (2.7, TM.HOMBROS), (L, TM.HOMBROS)])
    # los pies: el derecho al estribo (0,35 a 0,6) y fuera (1,6 a 1,85)
    est = np.array([SUELO[0] + 0.1, HM.TOBILLO_Y, SUELO[2] - 0.9])
    _pies(m, [(0.0, TM.G_PIE_D), (0.3, TM.G_PIE_D), (0.45, (est[0] - 0.4, HM.TOBILLO_Y + 1.6, est[2] - 1.2)), (0.6, tuple(est)),
              (1.6, tuple(est)), (1.72, (est[0] - 0.6, HM.TOBILLO_Y + 1.2, est[2] - 2.0)), (1.85, TM.G_PIE_D), (L, TM.G_PIE_D)],
          [(0.0, TM.G_PIE_I), (0.3, (2.3, HM.TOBILLO_Y, -1.9)), (L - 0.4, (2.3, HM.TOBILLO_Y, -1.9)), (L, TM.G_PIE_I)],
          polos=(6.0, 18.0))
    return m


def todas():
    return [apuntar(), disparo(), armar()]


# lo que usa el juego de cada uno (segundos)
TIRO = {
    "apuntar": {"suelta": [0.3]},
    "disparo": {"suelta": [0.0]},
    "armar": {"cuerda": [0.85, 1.55], "cebada": [1.55], "flecha": [2.1, 2.35]},
}


# ------------------------------------------------------------------ verlo sin el juego

def escena(esq, pose, ps, tex, m, t, cargada=True):
    """Los triangulos del ballestero con la ballesta (en la mano o suelta, la que toque), la cuerda tirada hasta las manos y el
    virote en la mano, como los pone el juego."""
    tc = TIRO.get(m.nombre, {})
    cu, ce, fl = tc.get("cuerda"), tc.get("cebada"), tc.get("flecha")
    tirando = cu is not None and cu[0] <= t <= cu[1]
    if m.nombre == "armar":
        estado = 1.0 if t >= fl[1] else 0.5 if t >= ce[0] else 0.25 if tirando else 0.0
    elif m.nombre == "disparo":
        estado = 0.0
    else:
        estado = 1.0 if cargada else 0.0
    modelo = {0.0: "ballesta", 0.25: "ballesta_tensando", 0.5: "ballesta_cebada", 1.0: "ballesta_armada"}[estado]
    # la ballesta: suelta (lo que diga la animacion) o en la mano derecha
    libre = m.arma_en(t, esq, pose)
    tris, atlas = TM.escena(esq, pose, ps, tex, {})
    th, tw = atlas.shape[:2]
    extra = [(modelo, k) for k in sorted(TM._modelo(modelo)[1])] + [("virote", k) for k in sorted(TM._modelo("virote")[1])]
    nuevo = np.zeros((th, tw + 128 * len(extra), 4), np.uint8)
    nuevo[:, :tw] = atlas
    sitio = {}
    for i, (mod, hueco) in enumerate(extra):
        nuevo[:128, tw + 128 * i:tw + 128 * (i + 1)] = TM._modelo(mod)[1][hueco]
        sitio[(mod, hueco)] = tw + 128 * i
    W = nuevo.shape[1]
    tris = [(P, N, [(u * tw / W, v) for u, v in uvs], mm) for P, N, uvs, mm in tris]
    mundo = esq.mundo(pose)
    gd = np.array([-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
    gi = np.array([H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
    Md, Mi = mundo["mano_d"], mundo["mano_i"]
    od, Rd = (Md @ np.array([*gd, 1.0]))[:3], Md[:3, :3]
    oi = (Mi @ np.array([*gi, 1.0]))[:3]
    if libre is not None:
        ob, Rb = libre[0], A.q_a_matriz(libre[1])
    else:
        ob, Rb = od, Rd

    def poner(mod, R, o):
        caras, _ = TM._modelo(mod)
        for c in caras:
            P = ((R @ (np.array(c["p"], float) - 8.0).T).T + o) / 16.0
            n = R @ np.array(c["n"], float)
            x0 = sitio[(mod, c["t"])]
            uv = [((x0 + u * 8) / W, (v * 8) / th) for u, v in c["uv"]]
            idx = [(0, 1, 2)] if len(P) == 3 else [(0, 1, 2), (0, 2, 3)]
            for a, b, cc in idx:
                tris.append((P[[a, b, cc]], np.array([n, n, n]), [uv[a], uv[b], uv[cc]], 0))

    poner(modelo, Rb, ob)
    if tirando:
        # la cuerda: de las puntas a las manos (en los ejes de la ballesta)
        uv = ((sitio[(modelo, "cuerda")] + 64) / W, 32 / th)
        pd = Rb.T @ (od - ob)
        pi = Rb.T @ (oi - ob)
        a, b = PUNTAS_TENSANDO
        p1, p2 = (pd, pi) if pd[0] < pi[0] else (pi, pd)
        for x0, x1 in ((a, p1), (p1, p2), (p2, b)):
            tris += AT._cuerda_tris(x0, x1, Rb, ob, uv)
    if fl is not None and fl[0] <= t < fl[1]:
        poner("virote", Rd, od + Rd @ np.array([0.0, 0.0, 2.7 - VIROTE_MANO]))
    return tris, nuevo, estado


# de cerca, para ver las manos en la cuerda y el pie en el estribo
CAMS = dict(TM.CAMS, bajo_lado=((-1.9, 0.75, 0.55), (0.0, 0.42, 0.45)), bajo_frente=((0.5, 0.85, 2.1), (-0.05, 0.4, 0.45)),
            bajo_dcha=((-1.5, 0.95, 1.7), (-0.05, 0.42, 0.45)))


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), ts=None):
    import tirador as TI
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = H.esqueleto()
    ps, tex = TI.hacer(TI.GRUPOS, paleta="ballestero")
    ps = [p for p in ps if p.grupo is None or p.grupo in TI.BALLESTERO]
    ts = ts or [m.largo * j / max(1, n - 1) for j in range(n)]
    filas = []
    for k in camaras:
        cam, mira = CAMS[k]
        cuadros = []
        for t in ts:
            pose = m.pose(t, esq)
            tris, atlas, estado = escena(esq, pose, ps, tex, m, t)
            im = V.dibujar(tris, atlas, cam, mira, ancho=200, alto=260, fov=40, ss=1)
            ImageDraw.Draw(im).text((3, 247), "t %.2f  armada %.2f" % (t, estado), fill=(255, 255, 160))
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
