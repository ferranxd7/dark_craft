"""Las animaciones del carcelero (parte 13f1): gordo y lento, la porra herrada o el bracamarte en la mano derecha (de
`tools/combate/armas3d.py`: miden lo mismo de la mano a la punta, asi valen las mismas animaciones) y el farol en la izquierda (el
farol lo cuelga el juego de la mano: aqui solo va la mano, el puno con el aro; `client/enemigos/FarolCarcelero`):

    quieto       de pie, la porra apoyada en el hombro derecho y el farol colgando a un lado; respira con la tripa, se rasca
                 (la cabeza que va de un lado a otro) y mira por aqui y por alla
    andar        la ronda (1,0 bloques por segundo): pesado, abierto de piernas (se bambolea), la porra al hombro y el farol que
                 se mece por delante
    correr       a por alguien (3,8 bloques por segundo): la porra en alto y el farol delante
    alerta       al ver a alguien (1,0 s): adelanta el farol y lo levanta para ver ("¿quien anda ahi?") y sube la porra
    guardia      la guardia: el farol delante a la altura del hombro (alumbra) y la porra levantada, lista (en bucle)
    guardia_andar[_i, _d, _a]  andar en guardia

y lo del soldado que vale tal cual (lo que le pasa, la muerte y los criticos que recibe): el mismo esqueleto.

    python3 tools/enemigos/carcelero_mov.py               # assets/darkcraft/animaciones/carcelero.json
    python3 tools/enemigos/carcelero_mov.py --vistas DIR [--solo quieto,...] [--camaras lado,tres_cuartos] [--bracamarte]
    python3 tools/enemigos/carcelero_mov.py --alcance
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import carcelero as CA  # noqa: E402
import hueco as H  # noqa: E402
import hueco_mov as HM  # noqa: E402
import tirador_mov as TM  # noqa: E402
import verdugo_mov as VM  # noqa: E402
from movimientos import Mov  # noqa: E402

TOBILLO = HM.TOBILLO_Y
nrm, orto = VM.nrm, VM.orto


def _manos(m, claves_d, claves_i, marco="pecho"):
    m.arma("d", [(c[0], c[1]) for c in claves_d], [(c[0], c[2]) for c in claves_d], [(c[0], c[3]) for c in claves_d],
           [(c[0], c[4]) for c in claves_d], marco=marco)
    m.arma("i", [(c[0], c[1]) for c in claves_i], [(c[0], c[2]) for c in claves_i], [(c[0], c[3]) for c in claves_i],
           [(c[0], c[4]) for c in claves_i], marco=marco)


# ------------------------------------------------------------------ las posturas (ejes del pecho)

# la porra al hombro: la mano delante del pecho a la derecha, la cabeza por encima y detras del hombro
_H_HOMBRO = nrm((-0.08, 0.72, -0.69))
PORRA_HOMBRO = ((-3.6, 20.2, 3.3), _H_HOMBRO, orto(_H_HOMBRO, (1.0, 0.0, 0.0)), (-0.9, -0.55, 0.1))
# la porra lista (en la guardia): levantada junto al hombro derecho, la cabeza arriba y algo atras
_H_LISTA = nrm((-0.36, 0.82, -0.45))
PORRA_LISTA = ((-5.3, 21.0, 1.8), _H_LISTA, orto(_H_LISTA, (0.0, 0.0, 1.0)), (-0.9, -0.5, -0.4))
# corriendo: la porra en alto delante del hombro
_H_CORRE = nrm((-0.15, 0.75, 0.64))
PORRA_CORRE = ((-4.4, 18.6, 3.6), _H_CORRE, orto(_H_CORRE, (0.0, -1.0, 0.0)), (-0.7, -0.8, -0.4))

# el farol: el puno con el aro (el farol cuelga de el: lo pone el juego); la "hoja" del puno, hacia delante (el aro de lado)
FAROL_COLGADO = ((4.55, 14.9, 1.4), (0.08, -0.12, 0.99), (0.0, -0.99, -0.12), (0.35, -0.6, -0.7))
FAROL_ANDAR = ((4.35, 15.6, 2.4), (0.05, -0.05, 1.0), (0.0, -1.0, -0.05), (0.35, -0.6, -0.7))
FAROL_ALTO = ((3.0, 21.6, 7.2), (-0.2, 0.0, 0.98), (0.0, -1.0, 0.0), (0.9, -0.4, -0.1))
FAROL_CORRE = ((4.2, 17.0, 4.4), (0.0, 0.1, 1.0), (0.0, -1.0, 0.1), (0.5, -0.7, -0.5))
TORSO = ((-8.0, 3.0, 2.0), (2.0, 2.0, 3.0), 1.1, 0.0)
PIE_D, PIE_I = (-2.5, TOBILLO, -1.9), (2.05, TOBILLO, 2.1)


# ------------------------------------------------------------------ las animaciones

def quieto():
    """De pie (6 s): la porra al hombro, el farol colgando; la tripa sube y baja al respirar, pasa el peso de un pie a otro,
    mira por aqui y por alla y, a los 3,6 s, se rasca la tripa con el puno de la porra (un momento)."""
    T = 6.0
    m = Mov("quieto", T)
    r = lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)  # noqa: E731
    m.mover("cadera", *[(k * T / 24, (0.36 * r(k * T / 24), -0.35 - 0.06 * r(k * T / 24, 3, 0.6), -0.1)) for k in range(25)])
    m.giro_f("cadera", lambda t: (-2.0, 3.0 * r(t), 2.4 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (-1.0, -1.4 * r(t), -1.4 * r(t, 1, 0.5)))
    m.giro_f("pecho", lambda t: (2.0 + 1.0 * r(t, 3), -1.0 * r(t), -0.7 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (6.0, 0.0, 0.0))
    m.giro_f("cabeza", lambda t: (-6.0 + 1.0 * r(t, 2, 1.4), 16.0 * r(t, 1, 1.8) + 4.0 * r(t, 3, 0.3), 2.5 * r(t, 1, 0.2)))
    rasca = ((-1.8, 18.4, 4.2), nrm((-0.3, 0.85, -0.42)), orto((-0.3, 0.85, -0.42), (1.0, 0.0, 0.0)), (-0.9, -0.5, -0.1))
    _manos(m, [(0.0,) + PORRA_HOMBRO, (3.3,) + PORRA_HOMBRO, (3.6,) + rasca, (3.8,) + HM._fija(rasca, (0.3, 0.15, 0.0)),
               (4.0,) + rasca, (4.35,) + PORRA_HOMBRO, (T,) + PORRA_HOMBRO],
           [(0.0,) + FAROL_COLGADO, (T / 2,) + HM._fija(FAROL_COLGADO, (0.0, -0.1, 0.1)), (T,) + FAROL_COLGADO])
    return HM.pies_quietos(m, d=(-2.3, -0.3), i=(2.25, 0.3), polo_abre=18.0)


def andar():
    """La ronda (1,0 bloques por segundo): pesado y abierto de piernas (se bambolea de un lado a otro), la porra al hombro y el
    farol por delante (lo mece el juego)."""
    m = HM.marcha("andar", 1.0, 1.35, apoyo=0.64, paso=1.3, baja=0.8, bote=0.26, giro_cadera=7.0, inclina=1.0)
    T = m.largo
    # (el bamboleo: la cadera de un lado a otro con cada paso)
    m.mover("cadera", *[(k * T / 24, (0.42 * math.sin(2 * math.pi * k / 24), -0.8 + 0.26 * math.cos(4 * math.pi * (k / 24 - 0.32)),
                                      0.0)) for k in range(25)])
    m.giro_f("cadera", lambda t: (0.4 + 1.0 * math.cos(4 * math.pi * (t / T - 0.32)), 7.0 * math.cos(2 * math.pi * t / T),
                                  4.0 * math.sin(2 * math.pi * t / T)))
    _manos(m, [(k * T / 4,) + HM._fija(PORRA_HOMBRO, (0.0, 0.12 * math.sin(math.pi * k / 2), 0.15 * math.cos(math.pi * k / 2)))
               for k in range(5)],
           [(k * T / 4,) + HM._fija(FAROL_ANDAR, (0.0, 0.15 * abs(math.sin(math.pi * k / 2)), -0.5 * math.cos(math.pi * k / 2)))
            for k in range(5)])
    return m


def correr():
    """A por alguien (3,8 bloques por segundo): la porra en alto y el farol delante."""
    m = HM.marcha("correr", 3.8, 0.72, apoyo=0.42, paso=2.6, baja=1.4, bote=0.55, giro_cadera=8.0, inclina=9.0)
    T = m.largo
    _manos(m, [(k * T / 4,) + HM._fija(PORRA_CORRE, (0.0, 0.3 * math.sin(math.pi * k / 2), 0.6 * math.cos(math.pi * k / 2)))
               for k in range(5)],
           [(k * T / 4,) + HM._fija(FAROL_CORRE, (0.0, 0.25 * math.sin(math.pi * k / 2), -0.6 * math.cos(math.pi * k / 2)))
            for k in range(5)])
    return m


def alerta():
    """Al ver a alguien (1,0 s): se para, adelanta el farol y lo levanta para ver mejor, echa la cabeza adelante y sube la porra a
    la guardia; abre las piernas."""
    L = 1.0
    m = Mov("alerta", L, bucle=False)
    g, inc, baja, ad = TORSO
    m.mover("cadera", (0.0, (0.0, -0.35, -0.1)), (0.2, (0.0, -0.4, 0.0)), (0.6, (0.0, -baja, ad)), (L, (0.0, -baja, ad)))
    m.giro("cadera", (0.0, (-2.0, 0.0, 0.0)), (0.6, (inc[0], g[0], 0.0)), (L, (inc[0], g[0], 0.0)))
    m.giro("cintura", (0.0, (-1.0, 0.0, 0.0)), (0.6, (inc[1], g[1], 0.0)), (L, (inc[1], g[1], 0.0)))
    m.giro("pecho", (0.0, (2.0, 0.0, 0.0)), (0.3, (6.0, 2.0, 0.0)), (0.6, (inc[2], g[2], 0.0)), (L, (inc[2], g[2], 0.0)))
    m.giro("cuello", (0.0, (6.0, 0.0, 0.0)), (0.25, (12.0, 0.0, 0.0)), (L, (4.0, 3.0, 0.0)))
    m.giro("cabeza", (0.0, (-6.0, 0.0, 0.0)), (0.25, (-14.0, -6.0, 4.0)), (0.5, (-10.0, 4.0, 0.0)), (L, (-8.0, 6.0, 0.0)))
    _manos(m, [(0.0,) + PORRA_HOMBRO, (0.45,) + HM._fija(PORRA_HOMBRO, (-0.4, 0.5, 0.0)), (0.75,) + PORRA_LISTA,
               (L,) + PORRA_LISTA],
           [(0.0,) + FAROL_COLGADO, (0.3,) + HM._fija(FAROL_ALTO, (0.4, -2.4, -2.6)), (0.6,) + FAROL_ALTO, (L,) + FAROL_ALTO])
    a = math.radians(16.0)
    m.ik("pierna_d", lambda t: np.array([-2.3 - 0.2 * A.suave((t - 0.3) / 0.35),
                                         TOBILLO + 0.7 * math.sin(math.pi * min(1, max(0, (t - 0.3) / 0.35))),
                                         -0.3 - 1.6 * A.suave((t - 0.3) / 0.35)]), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([2.25 - 0.2 * A.suave((t - 0.45) / 0.3),
                                        TOBILLO + 0.5 * math.sin(math.pi * min(1, max(0, (t - 0.45) / 0.3))),
                                        0.3 + 1.8 * A.suave((t - 0.45) / 0.3)]), (math.sin(a), 0.0, math.cos(a)))
    return m


def guardia():
    """La guardia (en bucle, 2,4 s): el farol delante a la altura del hombro, la porra levantada junto al hombro derecho; abierto
    de piernas, la tripa por delante; respira y el farol se mece."""
    T = 2.4
    m = Mov("guardia", T)
    r = lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)  # noqa: E731
    g, inc, baja, ad = TORSO
    m.mover("cadera", *[(k * T / 12, (0.0, -baja - 0.12 * r(k * T / 12, 2), ad)) for k in range(13)])
    m.giro_f("cadera", lambda t: (inc[0], g[0], 0.0))
    m.giro_f("cintura", lambda t: (inc[1], g[1], 0.0))
    m.giro_f("pecho", lambda t: (inc[2] + 1.0 * r(t, 2), g[2], 0.0))
    m.giro_f("cuello", lambda t: (4.0, 3.0, 0.0))
    m.giro_f("cabeza", lambda t: (-8.0, 6.0 + 1.5 * r(t), 0.0))
    _manos(m, [(0.0,) + PORRA_LISTA, (T / 2,) + HM._fija(PORRA_LISTA, (0.0, -0.25, 0.0)), (T,) + PORRA_LISTA],
           [(0.0,) + FAROL_ALTO, (T / 2,) + HM._fija(FAROL_ALTO, (0.15, -0.3, 0.1)), (T,) + FAROL_ALTO])
    a = math.radians(16.0)
    m.ik("pierna_d", PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


def guardia_andar(nombre, dx, dz, vel=0.8, T=0.85, apoyo=0.56, paso=1.1):
    """Andar en guardia hacia (dx, dz): pasitos cortos y pesados, el farol delante y la porra lista."""
    S = vel * T * HM.PX_BLOQUE
    A_ = S * apoyo / 2.0
    m = Mov(nombre, T, bucle=True, fase="distancia", zancada=vel * T)
    d = np.array([dx, 0.0, dz], float)
    d = d / np.linalg.norm(d)
    base = {"d": np.array(PIE_D, float), "i": np.array(PIE_I, float)}

    def pie(t, lado):
        psi = ((t / T) - (0.0 if lado == "d" else 0.5)) % 1.0
        if psi < apoyo:
            return base[lado] + d * A_ * (1.0 - 2.0 * psi / apoyo)
        u = (psi - apoyo) / (1.0 - apoyo)
        q = base[lado] + d * A_ * (-1.0 + 2.0 * A.suave(u))
        q[1] += paso * math.sin(math.pi * u) ** 1.2
        return q

    a = math.radians(16.0)
    m.ik("pierna_d", lambda t: pie(t, "d"), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: pie(t, "i"), (math.sin(a), 0.0, math.cos(a)))
    g, inc, baja, ad = TORSO
    m.mover("cadera", *[(k * T / 12, (0.3 * math.sin(2 * math.pi * k / 12), -baja - 0.1 + 0.2 * math.cos(4 * math.pi * k / 12), ad))
                        for k in range(13)])
    m.giro_f("cadera", lambda t: (inc[0], g[0], 2.6 * math.sin(2 * math.pi * t / T)))
    m.giro_f("cintura", lambda t: (inc[1], g[1], 0.0))
    m.giro_f("pecho", lambda t: (inc[2] + 0.6 * math.cos(4 * math.pi * t / T), g[2], -1.0 * math.sin(2 * math.pi * t / T)))
    m.giro_f("cuello", lambda t: (4.0, 3.0, 0.0))
    m.giro_f("cabeza", lambda t: (-8.0, 6.0, 0.0))
    _manos(m, [(k * T / 4,) + HM._fija(PORRA_LISTA, (0.0, 0.2 * math.cos(math.pi * k), 0.0)) for k in range(5)],
           [(k * T / 4,) + HM._fija(FAROL_ALTO, (0.0, 0.15 * math.cos(math.pi * k), 0.0)) for k in range(5)])
    return m


def andares():
    return [guardia_andar("guardia_andar", 0.0, 1.0), guardia_andar("guardia_andar_i", 1.0, 0.0),
            guardia_andar("guardia_andar_d", -1.0, 0.0), guardia_andar("guardia_andar_a", 0.0, -1.0, vel=0.7)]


# ------------------------------------------------------------------ todas

def propias():
    return [quieto(), andar(), correr(), alerta(), guardia()] + andares()


# lo del soldado que vale tal cual (lo que le pasa; sus golpes, de carcelero_pelea.py: parte 13f2b)
DEL_SOLDADO = ("bloquear", "bloqueo", "tambaleo", "tambaleo_fuerte", "guardia_rota", "desviado", "paso_atras")


def prestadas():
    import hueco_critico as HC
    import hueco_pelea as P
    return [m for m in P.todas() if m.nombre in DEL_SOLDADO] + [HM.muerte()] + HC.todas()


def todas():
    import carcelero_pelea as CP
    return propias() + prestadas() + CP.todas()


def combate():
    import carcelero_pelea as CP
    import hueco_critico as HC
    import hueco_pelea as P
    return {**{k: v for k, v in {**P.COMBATE, **HC.COMBATE}.items() if k in DEL_SOLDADO or k in HC.COMBATE}, **CP.COMBATE}


def guardar():
    VM.guardar(CA.NOMBRE, todas, combate(), "carcelero")


# ------------------------------------------------------------------ ver sin el juego

def giro_farol(R_mano):
    """El giro del farol colgado (como lo pone el juego): su +z hacia arriba y su +x (lo que atraviesa el aro: el puno) hacia donde
    apunta el puno, en horizontal."""
    zf = R_mano[:, 2].copy()
    zf[1] = 0.0
    if np.linalg.norm(zf) < 1e-6:
        zf = np.array([0.0, 0.0, 1.0])
    x = zf / np.linalg.norm(zf)
    z = np.array([0.0, 1.0, 0.0])
    y = np.cross(z, x)
    return np.column_stack([x, y, z])


def escena(esq, pose, ps, tex, arma):
    """Como `tirador_mov.escena` (el cuerpo y el arma de la derecha en el puno), con el farol colgando de la izquierda."""
    tris, atlas = TM.escena(esq, pose, ps, tex, {"d": arma, "i": "farol_carcelero"})
    # (quita el farol en el puno y lo pone colgado)
    caras_f, _ = TM._modelo("farol_carcelero")
    n_f = sum(1 if len(c["p"]) == 3 else 2 for c in caras_f)
    caras_a, _ = TM._modelo(arma)
    n_a = sum(1 if len(c["p"]) == 3 else 2 for c in caras_a)
    farol = tris[len(tris) - n_f:]
    tris = tris[:len(tris) - n_f]
    mundo = esq.mundo(pose)
    mm = mundo["mano_i"]
    g = np.array([H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
    o = (mm @ np.array([*g, 1.0]))[:3]
    R = mm[:3, :3]
    Rf = giro_farol(R)
    for P, N, uv, modo in farol:
        # (de vuelta a los ejes del farol y otra vez, colgado)
        Q = ((P * 16.0 - o) @ R) @ Rf.T + o
        NN = (N @ R) @ Rf.T
        tris.append((Q / 16.0, NN, uv, modo))
    return tris, atlas


_CACHE = {}


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), arma="porra", paleta="pardo", nombre=None):
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = H.esqueleto()
    if paleta not in _CACHE:
        _CACHE[paleta] = CA.hacer(paleta)
    ps, tex = _CACHE[paleta]
    filas = []
    for k in camaras:
        cam, mira = VM.CAMS[k]
        cuadros = []
        for j in range(n):
            t = m.largo * j / (n if m.bucle else max(1, n - 1))
            pose = m.pose(t, esq)
            tris, atlas = escena(esq, pose, ps, tex, arma)
            cuadros.append(V.dibujar(tris, atlas, cam, mira, ancho=200, alto=260, fov=40, ss=1))
        fila = Image.new("RGB", (200 * n, 260))
        for j, c in enumerate(cuadros):
            fila.paste(c, (200 * j, 0))
        filas.append(fila)
    out = Image.new("RGB", (200 * n, 260 * len(filas) + 16), (30, 30, 36))
    for j, f in enumerate(filas):
        out.paste(f, (0, 16 + 260 * j))
    ImageDraw.Draw(out).text((4, 2), "%s (%.2f s%s)" % (m.nombre, m.largo, ", bucle" if m.bucle else ""), fill=(255, 255, 255))
    out.save(os.path.join(carpeta, (nombre or m.nombre) + ".png"))


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        carpeta = sys.argv[sys.argv.index("--vistas") + 1]
        os.makedirs(carpeta, exist_ok=True)
        solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        cams = tuple(sys.argv[sys.argv.index("--camaras") + 1].split(",")) if "--camaras" in sys.argv else ("lado", "tres_cuartos")
        arma = "bracamarte" if "--bracamarte" in sys.argv else "porra"
        for m in propias():
            if solo and m.nombre not in solo:
                continue
            tira(m, carpeta, camaras=cams, arma=arma)
            print("vista", m.nombre, " le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in VM.alcance(m).items()})
    elif "--alcance" in sys.argv:
        for m in propias():
            print(m.nombre, {k: (round(v[0], 2), round(v[1], 2)) for k, v in VM.alcance(m).items()})
    else:
        guardar()
