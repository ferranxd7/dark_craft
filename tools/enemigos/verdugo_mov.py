"""Las animaciones del verdugo (parte 13f1): grande y pesado, siempre con el arma a dos manos (el hacha de verdugo o la espada de
verdugo, de `tools/combate/armas3d.py`: las dos miden 16 de la mano derecha a la punta, asi valen las mismas animaciones), con el
estilo "dos_" (el del caballero con el mandoble: asi valen tambien sus reacciones):

    dos_quieto   apoyado en el arma: de pie con el arma de punta en el suelo delante y las dos manos encima del puno (la
                 izquierda arriba); respira hondo, la cabeza gacha, y a ratos levanta la cabeza y la ladea
    dos_andar    la ronda (0,9 bloques por segundo), pesado, arrastrando el arma por el suelo a su derecha (la punta, detras);
                 la izquierda se mece
    dos_correr   a por alguien (3,4 bloques por segundo): el arma cruzada delante con las dos manos
    dos_alerta   al ver a alguien (1,2 s): levanta la cabeza, la ladea de un lado y del otro (le crujen los huesos del cuello),
                 levanta el arma del suelo y la sube a la guardia
    dos_guardia  la guardia: el arma alzada en diagonal, la cabeza del hacha arriba a la derecha y las manos a la cintura; las
                 rodillas dobladas y el pie izquierdo delante (en bucle)
    dos_guardia_andar[_i, _d, _a]  andar en guardia (para rodear, acercarse y apartarse)

y lo del soldado y del caballero que vale tal cual (lo que le pasa —el tambaleo, desviado, el paso atras—, la muerte y los
criticos que recibe): el mismo esqueleto.

    python3 tools/enemigos/verdugo_mov.py               # assets/darkcraft/animaciones/verdugo.json
    python3 tools/enemigos/verdugo_mov.py --vistas DIR [--solo dos_andar,...] [--camaras lado,tres_cuartos] [--espada]
    python3 tools/enemigos/verdugo_mov.py --alcance     # lo que le falta a cada mano para llegar
"""
import json
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import hueco as H  # noqa: E402
import hueco_mov as HM  # noqa: E402
import tirador_mov as TM  # noqa: E402
import verdugo as VE  # noqa: E402
from movimientos import Mov  # noqa: E402

FPS = HM.FPS
TOBILLO = HM.TOBILLO_Y
LARGO = 16.0            # de la mano derecha a la punta del arma (la espada) o al pico de la hoja (el hacha)
DIST = 2.2              # de la mano derecha a la izquierda por el puno (hacia el pomo)


def nrm(v):
    v = np.asarray(v, float)
    return tuple(v / np.linalg.norm(v))


def orto(h, f):
    h = np.asarray(h, float)
    h = h / np.linalg.norm(h)
    f = np.asarray(f, float)
    f = f - h * np.dot(f, h)
    return tuple(f / np.linalg.norm(f))


def _manos(m, claves_d, claves_i=None, marco="pecho", dist=DIST, hombros=(0.0, 0.0, 0.0)):
    """La derecha con el arma por claves (t, agarre, hoja, filo, codo) (en los ejes del pecho o, con `marco=None`, del cuerpo: lo
    que tiene que quedar en el suelo) y la izquierda: en el puno (`claves_i` None) o por su cuenta."""
    m.arma("d", [(c[0], c[1]) for c in claves_d], [(c[0], c[2]) for c in claves_d], [(c[0], c[3]) for c in claves_d],
           [(c[0], c[4]) for c in claves_d], marco=marco)
    if claves_i is None:
        m.dos_manos(dist=dist, hombros=hombros)
    else:
        m.arma("i", [(c[0], c[1]) for c in claves_i], [(c[0], c[2]) for c in claves_i], [(c[0], c[3]) for c in claves_i],
               [(c[0], c[4]) for c in claves_i], marco=marco)


# ------------------------------------------------------------------ las posturas

def _apoyada(agarre, punta, filo=(-1.0, 0.0, 0.0), codo=(-0.85, -0.25, -0.45)):
    """El arma de punta en el suelo: del agarre a la punta (a `LARGO`)."""
    h = np.asarray(punta, float) - np.asarray(agarre, float)
    return (tuple(agarre), nrm(h), orto(h, filo), codo)


# apoyado en el arma (en los ejes del cuerpo): la punta delante en el suelo, el agarre a 16 por encima
_P_APOYO = np.array([-0.35, 0.12, 6.9])
APOYO = _apoyada((-0.25, 16.1, 5.2), _P_APOYO)

# arrastrandola (ejes del cuerpo): la mano derecha a un lado, el brazo casi estirado, la punta detras en el suelo
_ARR_MANO = np.array([-4.75, 14.2, -0.7])
_ARR_PUNTA = np.array([-5.6, 0.12, -0.7 - math.sqrt(LARGO ** 2 - (14.2 - 0.12) ** 2 - 0.85 ** 2)])
ARRASTRA = _apoyada(_ARR_MANO, _ARR_PUNTA, filo=(-1.0, 0.0, 0.0), codo=(-0.7, -0.4, -0.6))
IZQ_LIBRE = ((4.6, 15.2, 0.8), (0.05, -0.2, 0.98), (0.0, -0.98, -0.2), (0.3, -0.6, -0.7))

# cruzada delante, corriendo (ejes del pecho): las manos a la izquierda de la tripa y el arma en diagonal por delante del pecho, la
# cabeza junto al hombro derecho con la hoja hacia fuera
_H_CRUZ = nrm((-0.42, 0.88, -0.18))
CRUZADA = ((1.0, 17.5, 4.2), _H_CRUZ, orto(_H_CRUZ, (-1.0, 0.0, 0.0)), (-0.6, -0.75, 0.1))

# la guardia (ejes del pecho): alzada en diagonal, la cabeza arriba a la derecha y algo delante; el filo hacia delante
_H_GUARDIA = nrm((-0.55, 0.78, 0.3))
GUARDIA = ((-0.9, 18.4, 4.9), _H_GUARDIA, orto(_H_GUARDIA, (-0.2, -0.3, 1.0)), (-0.9, -0.45, -0.25))
TORSO = ((-14.0, 5.0, 3.0), (5.0, 4.0, 6.0), 1.5, -0.2)        # giros (cadera, cintura, pecho), inclinacion, lo que baja, adelanta
PIE_D, PIE_I = (-2.45, TOBILLO, -2.3), (1.75, TOBILLO, 2.5)


def al_cuerpo(postura, m, t):
    """La postura (agarre, hoja, filo, codo) de los ejes del pecho a los del cuerpo, con la pose de `m` en t."""
    esq = H.esqueleto()
    W = esq.mundo(m.pose(t, esq))["pecho"]
    R = W[:3, :3]
    g, h, f, c = postura
    return (tuple((W @ np.array([*g, 1.0]))[:3]), tuple(R @ np.asarray(h, float)), tuple(R @ np.asarray(f, float)),
            tuple(R @ np.asarray(c, float)))


# ------------------------------------------------------------------ las animaciones

def dos_quieto():
    """Apoyado en el arma (7 s): respira hondo (el pecho sube y baja), la cabeza gacha; a los 4,4 s levanta la cabeza, la ladea a
    un lado (le cruje el cuello) y vuelve a bajarla."""
    T = 7.0
    m = Mov("dos_quieto", T)
    r = lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)  # noqa: E731
    resp = lambda t: math.sin(2 * math.pi * 3 * t / T)  # noqa: E731
    m.mover("cadera", *[(k * T / 28, (0.22 * r(k * T / 28), -0.45 - 0.06 * resp(k * T / 28), 0.12)) for k in range(29)])
    m.giro_f("cadera", lambda t: (2.0, 2.0 * r(t), 1.2 * r(t, 1, 0.5)))
    m.giro_f("cintura", lambda t: (3.0, -1.0 * r(t), -0.6 * r(t, 1, 0.5)))
    m.giro_f("pecho", lambda t: (4.0 - 1.6 * resp(t), -0.8 * r(t), -0.4 * r(t, 1, 0.4)))
    m.giro_f("cuello", lambda t: (10.0 - 0.8 * resp(t), 0.0, 0.0))

    def cabeza(t):
        # gacha; a los 4,4 s la levanta y la ladea (un crujido) y vuelve
        s = A.suave((t - 4.2) / 0.45) * (1 - A.suave((t - 5.9) / 0.6))
        ladea = 16.0 * math.exp(-((t - 5.0) / 0.22) ** 2) - 6.0 * math.exp(-((t - 5.45) / 0.2) ** 2)
        return (14.0 - 22.0 * s + 1.0 * resp(t), 6.0 * r(t, 1, 1.8) * (1 - s), ladea)
    m.giro_f("cabeza", cabeza)
    _manos(m, [(0.0,) + APOYO, (T / 2,) + APOYO, (T,) + APOYO], marco=None)
    return HM.pies_quietos(m, d=(-2.2, -0.35), i=(2.15, 0.2), polo_abre=14.0)


def dos_andar():
    """La ronda (0,9 bloques por segundo), arrastrando el arma: la mano derecha a un lado con el brazo casi estirado y la punta
    por el suelo detras (en los ejes del cuerpo: no se levanta del suelo con el bote del paso); la izquierda se mece."""
    m = HM.marcha("dos_andar", 0.9, 1.4, apoyo=0.64, paso=1.35, baja=0.85, bote=0.24, giro_cadera=6.5, inclina=7.0)
    T = m.largo
    claves_d = []
    for k in range(9):
        t = k * T / 8
        mano = _ARR_MANO + np.array([0.0, 0.18 * math.cos(4 * math.pi * t / T), 0.25 * math.cos(2 * math.pi * t / T)])
        claves_d.append((t,) + _apoyada(mano, _ARR_PUNTA, filo=(-1.0, 0.0, 0.0), codo=(-0.7, -0.4, -0.6)))
    claves_i = [(k * T / 4,) + HM._fija(IZQ_LIBRE, (0.0, 0.25 * abs(math.sin(math.pi * k / 2)), -1.5 * math.cos(math.pi * k / 2)))
                for k in range(5)]
    _manos(m, claves_d, claves_i, marco=None)
    return m


def dos_correr():
    """A por alguien (3,4 bloques por segundo), pesado: el arma cruzada delante con las dos manos."""
    m = HM.marcha("dos_correr", 3.4, 0.74, apoyo=0.4, paso=2.8, baja=1.5, bote=0.55, giro_cadera=6.0, inclina=12.0)
    T = m.largo
    _manos(m, [(k * T / 4,) + HM._fija(CRUZADA, (0.15 * math.cos(math.pi * k / 2), 0.3 * math.sin(math.pi * k / 2), 0.0))
               for k in range(5)])
    return m


def _torso(m, t_ini, t_fin, desde=None):
    g, inc, baja, ad = TORSO
    d = desde or ((0.0, 0.0, 0.0), (2.0, 3.0, 4.0), 0.45, 0.12)
    dg, dinc, dbaja, dad = d
    m.mover("cadera", (0.0, (0.0, -dbaja, dad)), (t_ini, (0.0, -dbaja, dad)), (t_fin, (0.0, -baja, ad)),
            (t_fin + 0.3, (0.0, -baja, ad)))
    for k, n in enumerate(("cadera", "cintura", "pecho")):
        m.giro(n, (0.0, (dinc[k], dg[k], 0.0)), (t_ini, (dinc[k], dg[k], 0.0)), (t_fin, (inc[k], g[k], 0.0)),
               (t_fin + 0.3, (inc[k], g[k], 0.0)))


def dos_alerta():
    """Al ver a alguien (1,2 s): levanta la cabeza, la ladea a la derecha y a la izquierda (le crujen los huesos del cuello), y
    sube el arma del suelo a la guardia (la cabeza del hacha por delante y arriba), las piernas a la guardia."""
    L = 1.2
    m = Mov("dos_alerta", L, bucle=False)
    _torso(m, 0.35, 0.85)
    m.giro("cuello", (0.0, (10.0, 0.0, 0.0)), (0.15, (2.0, 0.0, 0.0)), (L, (3.0, 2.0, 0.0)))
    m.giro("cabeza", (0.0, (14.0, 0.0, 0.0)), (0.12, (-4.0, 0.0, 0.0)), (0.24, (-6.0, 0.0, 18.0)), (0.34, (-6.0, 0.0, -14.0)),
           (0.46, (-8.0, 2.0, 0.0)), (L, (-8.0, 5.0, 0.0)))
    # el arma: del suelo (las manos encima) a la guardia, pasando por delante (la cabeza sube por delante, no por el suelo); en los
    # ejes del cuerpo (al principio, como apoyado: la punta en el suelo) y la guardia pasada a ellos (la de `dos_guardia`)
    _H_SUBE = nrm((-0.2, 0.3, 0.93))
    sube = ((-0.8, 17.6, 6.2), _H_SUBE, orto(_H_SUBE, (-1.0, 0.0, 0.0)), (-0.9, -0.4, -0.3))
    guardia = al_cuerpo(GUARDIA, dos_guardia(), 0.0)
    _manos(m, [(0.0,) + APOYO, (0.36,) + HM._fija(APOYO, (0.0, 0.4, 0.2)), (0.62,) + sube, (0.9,) + guardia,
               (L,) + guardia], marco=None)
    a = math.radians(14.0)
    m.ik("pierna_d", lambda t: np.array([-2.2 - 0.25 * A.suave((t - 0.4) / 0.35),
                                         TOBILLO + 0.8 * math.sin(math.pi * min(1, max(0, (t - 0.4) / 0.35))),
                                         -0.35 - 1.95 * A.suave((t - 0.4) / 0.35)]), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: np.array([2.15 - 0.4 * A.suave((t - 0.5) / 0.3),
                                        TOBILLO + 0.6 * math.sin(math.pi * min(1, max(0, (t - 0.5) / 0.3))),
                                        0.2 + 2.3 * A.suave((t - 0.5) / 0.3)]), (math.sin(a), 0.0, math.cos(a)))
    return m


def dos_guardia():
    """La guardia (en bucle, 2,6 s): el arma alzada en diagonal, la cabeza del hacha arriba a la derecha; las rodillas dobladas, el
    pie izquierdo delante; respira y el arma se mece un poco."""
    T = 2.6
    m = Mov("dos_guardia", T)
    r = lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (k * t / T) + f)  # noqa: E731
    g, inc, baja, ad = TORSO
    m.mover("cadera", *[(k * T / 12, (0.0, -baja - 0.14 * r(k * T / 12, 2), ad)) for k in range(13)])
    m.giro_f("cadera", lambda t: (inc[0], g[0], 0.0))
    m.giro_f("cintura", lambda t: (inc[1], g[1], 0.0))
    m.giro_f("pecho", lambda t: (inc[2] + 1.2 * r(t, 2), g[2], 0.0))
    m.giro_f("cuello", lambda t: (3.0, 2.0, 0.0))
    m.giro_f("cabeza", lambda t: (-8.0, 5.0 + 1.5 * r(t), 0.0))
    _manos(m, [(0.0,) + GUARDIA, (T / 2,) + HM._fija(GUARDIA, (0.0, -0.3, 0.0)), (T,) + GUARDIA])
    a = math.radians(14.0)
    m.ik("pierna_d", PIE_D, (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", PIE_I, (math.sin(a), 0.0, math.cos(a)))
    return m


def guardia_andar(nombre, dx, dz, vel=0.75, T=0.85, apoyo=0.56, paso=1.2):
    """Andar en guardia hacia (dx, dz): pasitos cortos y pesados sin bajar el arma."""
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

    a = math.radians(14.0)
    m.ik("pierna_d", lambda t: pie(t, "d"), (-math.sin(a), 0.0, math.cos(a)))
    m.ik("pierna_i", lambda t: pie(t, "i"), (math.sin(a), 0.0, math.cos(a)))
    g, inc, baja, ad = TORSO
    m.mover("cadera", *[(k * T / 12, (0.0, -baja - 0.1 + 0.2 * math.cos(4 * math.pi * k / 12), ad)) for k in range(13)])
    m.giro_f("cadera", lambda t: (inc[0], g[0], 1.8 * dx * math.sin(2 * math.pi * t / T)))
    m.giro_f("cintura", lambda t: (inc[1], g[1], 0.0))
    m.giro_f("pecho", lambda t: (inc[2] + 0.7 * math.cos(4 * math.pi * t / T), g[2], -0.9 * dx * math.sin(2 * math.pi * t / T)))
    m.giro_f("cuello", lambda t: (3.0, 2.0, 0.0))
    m.giro_f("cabeza", lambda t: (-8.0, 5.0, 0.0))
    _manos(m, [(k * T / 4,) + HM._fija(GUARDIA, (0.0, 0.22 * math.cos(math.pi * k), 0.0)) for k in range(5)])
    return m


def andares():
    return [guardia_andar("dos_guardia_andar", 0.0, 1.0), guardia_andar("dos_guardia_andar_i", 1.0, 0.0),
            guardia_andar("dos_guardia_andar_d", -1.0, 0.0), guardia_andar("dos_guardia_andar_a", 0.0, -1.0, vel=0.65)]


# ------------------------------------------------------------------ todas

def propias():
    return [dos_quieto(), dos_andar(), dos_correr(), dos_alerta(), dos_guardia()] + andares()


# lo del soldado y del caballero que vale tal cual (lo que le pasa; sus golpes, de verdugo_pelea.py: parte 13f2a)
DEL_SOLDADO = ("bloquear", "bloqueo", "guardia_rota")
DEL_CABALLERO = ("dos_tambaleo", "dos_tambaleo_fuerte", "dos_desviado", "dos_paso_atras")


def prestadas():
    import caballero_pelea as CP
    import hueco_critico as HC
    import hueco_pelea as P
    return ([m for m in P.todas() if m.nombre in DEL_SOLDADO] + [m for m in CP.todas() if m.nombre in DEL_CABALLERO]
            + [HM.muerte()] + HC.todas())


def todas():
    import verdugo_pelea as VP
    return propias() + prestadas() + VP.todas()


def combate():
    import caballero_pelea as CP
    import hueco_critico as HC
    import hueco_pelea as P
    import verdugo_pelea as VP
    return {**{k: v for k, v in {**P.COMBATE, **HC.COMBATE, **CP.COMBATE}.items()
               if k in DEL_SOLDADO or k in DEL_CABALLERO or k in HC.COMBATE}, **VP.COMBATE}


def guardar(nombre=VE.NOMBRE, clips_de=None, comb=None, quien="verdugo"):
    esq = H.esqueleto()
    nombres = [h.nombre for h in esq.huesos]
    clips = {}
    comb = combate() if comb is None else comb
    for m in (clips_de or todas)():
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
    ruta = os.path.join(H.ASSETS, "animaciones", nombre + ".json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    print("animaciones del %s: %d (%d KB) -> %s" % (quien, len(clips), os.path.getsize(ruta) // 1024, os.path.relpath(ruta, H.RAIZ)))


# ------------------------------------------------------------------ ver sin el juego

def alcance(m, n=30):
    return TM.alcance(m, n)


def puntas(m, arma="hacha_verdugo", n=40):
    """Lo mas bajo del arma (y) en cada momento: que no se meta en el suelo (con el modelo de verdad)."""
    esq = H.esqueleto()
    caras, _ = TM._modelo(arma)
    P = np.array([p for c in caras for p in c["p"]], float)
    out = []
    for k in range(n + 1):
        t = m.largo * k / n
        pose = m.pose(t, esq)
        mundo = esq.mundo(pose)
        mm = mundo["mano_d"]
        g = np.array([-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]])
        o = (mm @ np.array([*g, 1.0]))[:3]
        R = mm[:3, :3]
        Q = (R @ (P - 8.0).T).T + o
        out.append((round(t, 2), round(float(Q[:, 1].min()), 2)))
    return out


_CACHE = {}
CAMS = dict(TM.CAMS)


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), arma="hacha_verdugo", paleta="negro", nombre=None):
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = H.esqueleto()
    if paleta not in _CACHE:
        _CACHE[paleta] = VE.hacer(paleta)
    ps, tex = _CACHE[paleta]
    filas = []
    for k in camaras:
        cam, mira = CAMS[k]
        cuadros = []
        for j in range(n):
            t = m.largo * j / (n if m.bucle else max(1, n - 1))
            pose = m.pose(t, esq)
            tris, atlas = TM.escena(esq, pose, ps, tex, {"d": arma})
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
        arma = "espada_verdugo" if "--espada" in sys.argv else "hacha_verdugo"
        for m in propias():
            if solo and m.nombre not in solo:
                continue
            tira(m, carpeta, camaras=cams, arma=arma)
            print("vista", m.nombre, " le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in alcance(m).items()},
                  " lo mas bajo:", min(y for _, y in puntas(m, arma)))
    elif "--alcance" in sys.argv:
        for m in propias():
            print(m.nombre, {k: (round(v[0], 2), round(v[1], 2)) for k, v in alcance(m).items()},
                  " lo mas bajo:", min(y for _, y in puntas(m)), min(y for _, y in puntas(m, "espada_verdugo")))
    else:
        guardar()
