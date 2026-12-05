"""Como se mueve el perro de guerra (parte 13g1): las animaciones de cuatro patas.

Las patas van con IK (`MovPerro.pata`): para cada una, donde va la mano (o el pie: el punto del menudillo, en los ejes del
modelo: y = 0 el suelo), hacia donde va su ultimo tramo (el metacarpo o el metatarso: un angulo desde la vertical, positivo con
lo de abajo hacia delante) y lo que se dobla la mano (positivo, las unas hacia abajo); los dos huesos de arriba salen de la IK de
dos huesos (el codo hacia atras, la rodilla hacia delante). Las marchas (`marcha`): al paso (las de un lado y luego las del
otro: detras izquierda, delante izquierda, detras derecha, delante derecha), al trote (en diagonal) y al galope (rotatorio, con
la columna que se encoge y se estira y un rato en el aire); cada pata en su fase, apoyada (va hacia atras lo que avanza el cuerpo:
no resbala; al final se le levanta el talon y se despega por las unas) o en el aire (se recoge: el carpo se dobla hacia atras y
el corvejon se cierra). Su fase va con lo andado en el juego (`zancada`, bloques por vuelta). Y lo demas: quieto (jadea con la
boca abierta, la cola, las orejas, mira por aqui y por alla), la alerta (baja la cabeza, gruñe enseñando los dientes, el pelo del
lomo de punta), la guardia (agachado, la cabeza baja, gruñendo) y andar en guardia hacia los cuatro lados (rodeando), lo que le
pasa (el tambaleo, el fuerte, desviado y el salto atras) y la muerte (se le doblan las patas y cae de lado).

    python3 tools/enemigos/perro_mov.py                       (escribe animaciones/perro_guerra.json)
    python3 tools/enemigos/perro_mov.py --vistas DIR [--solo andar,...] [--camaras lado,tres_cuartos] [--n 8]
    python3 tools/enemigos/perro_mov.py --alcance             (lo que le falta a cada pata para llegar)
"""
import json
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import animar as A  # noqa: E402
import perro as P  # noqa: E402
from movimientos import FPS, Mov, _escalar, _funcion  # noqa: E402

PX = 16.0                     # pixeles por bloque
REPOSO = {"dd": np.array([-P.MANO[0], P.MANO[1], P.MANO[2]]), "di": np.array(P.MANO, float),
          "td": np.array([-P.PIE[0], P.PIE[1], P.PIE[2]]), "ti": np.array(P.PIE, float)}
# el angulo del ultimo tramo en reposo (de la vertical; positivo, lo de abajo hacia delante)
TH_D = math.degrees(math.atan2(P.MANO[2] - P.CARPO[2], P.CARPO[1] - P.MANO[1]))
TH_T = math.degrees(math.atan2(P.PIE[2] - P.CORVEJON[2], P.CORVEJON[1] - P.PIE[1]))
DEDO_LARGO = 1.55            # del menudillo a la punta de las unas (para despegar por las unas)


# ------------------------------------------------------------------ la IK de las patas

CADENAS = {"d": ("hombro", "codo", "carpo", "mano", -1.0), "t": ("muslo", "pierna", "corvejon", "pie", 1.0)}
# la escapula gira con lo adelantada que va la mano (grados por pixel; lo de abajo hacia delante) hasta un tope
K_ESCAPULA, TOPE_ESCAPULA = 3.0, 26.0


def ik_pata(esq, pose, cual, donde, th, dedo):
    """Pone los giros de los cuatro huesos de la pata `cual` ("dd", "di", "td", "ti") para que el menudillo llegue a `donde` (en
    los ejes del modelo), con su ultimo tramo a `th` grados de la vertical y la mano doblada `dedo` grados. Devuelve lo que le
    falta para llegar (pixeles)."""
    tipo, lado = cual[0], cual[1]
    na, nb, nc, nd, polo_z = CADENAS[tipo]
    a, b, c, d = (n + "_" + lado for n in (na, nb, nc, nd))
    ha, hb, hc, hd = esq[a], esq[b], esq[c], esq[d]
    l1 = float(np.linalg.norm(hb.pivote - ha.pivote))
    l2 = float(np.linalg.norm(hc.pivote - hb.pivote))
    l3 = float(np.linalg.norm(hd.pivote - hc.pivote))
    for n in (a, b, c, d):
        pose.pop(n, None)
    if tipo == "d":
        # la escapula: con la mano delante, lo de abajo de la escapula (el hombro) va hacia delante
        dz = float(donde[2]) - REPOSO[cual][2]
        al = max(-TOPE_ESCAPULA, min(TOPE_ESCAPULA, K_ESCAPULA * dz))
        pose["escapula_" + lado] = (A.q_eje((1.0, 0.0, 0.0), -al), None)
    mundo = esq.mundo(pose)
    padre = ha.padre
    raiz = esq.punto(mundo, padre, ha.pivote)
    r = math.radians(th)
    u = np.array([0.0, -math.cos(r), math.sin(r)])
    objetivo = np.asarray(donde, float) - u * l3
    medio, fin = A.ik_dos(raiz, objetivo, l1, l2, np.array([0.0, 0.0, polo_z]))
    delante = np.array([0.0, 0.0, 1.0])
    q_padre = esq.giro_mundo(mundo, padre)
    qa_w = A.giro_hueso(hb.pivote - ha.pivote, medio - raiz, delante=delante)
    qb_w = A.giro_hueso(hc.pivote - hb.pivote, fin - medio, delante=delante)
    qc_w = A.giro_hueso(hd.pivote - hc.pivote, u, delante=delante)
    qd_w = A.q_eje((1.0, 0.0, 0.0), dedo)
    pose[a] = (A.q_norm(A.q_mul(A.q_conj(q_padre), qa_w)), None)
    pose[b] = (A.q_norm(A.q_mul(A.q_conj(qa_w), qb_w)), None)
    pose[c] = (A.q_norm(A.q_mul(A.q_conj(qb_w), qc_w)), None)
    pose[d] = (A.q_norm(A.q_mul(A.q_conj(qc_w), qd_w)), None)
    return float(np.linalg.norm(fin - objetivo))


class MovPerro(Mov):
    def __init__(self, nombre, largo, bucle=True, fase="tiempo", zancada=None):
        super().__init__(nombre, largo, bucle=bucle, fase=fase, zancada=zancada)
        self.patas = {}
        self.falta = {}

    def pata(self, cual, donde, th, dedo=0.0):
        """La pata `cual` ("dd" delante derecha, "di", "td" detras derecha, "ti"): donde va su menudillo (en los ejes del modelo),
        el angulo de su ultimo tramo y lo que se dobla la mano; un valor, claves [(t, valor), ...] o una funcion de t."""
        self.patas[cual] = (_funcion(donde), _escalar(th), _escalar(dedo))
        return self

    def pose(self, t, esq):
        pose = super().pose(t, esq)
        for cual, (donde, th, dedo) in self.patas.items():
            f = ik_pata(esq, pose, cual, np.ravel(donde(t)), float(th(t)), float(dedo(t)))
            if f > self.falta.get(cual, (0.0, 0.0))[0]:
                self.falta[cual] = (f, t)
        return pose


def suave(s):
    return A.suave(s)


# ------------------------------------------------------------------ las marchas

def paso(phi, beta, avance, alto, tipo, th_apoyo, th_aire, despega=0.18, adelante_aire=0.0, lado=(0.0, 0.0)):
    """Donde va una pata en la fase phi (0..1) de su vuelta: apoyada de 0 a beta (va hacia atras `avance` pixeles; al final, el
    talon se levanta y despega por las unas) y en el aire el resto (sube `alto`, se recoge). Devuelve (desplazamiento x, y, z
    desde el reposo, angulo del ultimo tramo, lo que se dobla la mano). `lado`: lo que va de lado (la x de al principio y al final
    del apoyo: andar de lado)."""
    phi %= 1.0
    th0, th1 = th_apoyo
    if phi < beta:
        s = phi / beta
        z = avance * (0.5 - s)
        x = lado[0] + (lado[1] - lado[0]) * s
        th = th0 + (th1 - th0) * s
        y = 0.0
        dedo = 0.0
        if s > 1.0 - despega:
            k = suave((s - (1.0 - despega)) / despega)
            dedo = 38.0 * k
            # (las unas se quedan en el suelo: el menudillo sube y va un poco hacia atras)
            y = DEDO_LARGO * math.sin(math.radians(dedo))
            z -= DEDO_LARGO * (1 - math.cos(math.radians(dedo))) * 0.6
            th = th + (-25.0 if tipo == "d" else -12.0) * k
        return x, y, z, th, dedo
    s = (phi - beta) / (1.0 - beta)
    # adelante: la mano va de detras a delante (deprisa en medio); arriba: sube y baja
    f = suave(s)
    z = avance * (-0.5 + f) + adelante_aire * math.sin(math.pi * s)
    x = lado[1] + (lado[0] - lado[1]) * f
    y = alto * math.sin(math.pi * s) ** 0.8 + DEDO_LARGO * math.sin(math.radians(38.0)) * (1 - s) ** 3
    # el ultimo tramo: se recoge (el carpo hacia atras; el corvejon se cierra) y se abre antes de apoyar
    rec = math.sin(math.pi * min(1.0, s * 1.15)) ** 0.7
    th_fin = th0
    th = (th1 - 25.0 if tipo == "d" else th1 - 12.0) * (1 - s) + th_fin * s + th_aire * rec
    dedo = 38.0 * (1 - suave(s / 0.35)) + (30.0 if tipo == "d" else 18.0) * rec * (1 - suave((s - 0.6) / 0.35))
    return x, y, z, th, dedo


def marcha(nombre, zancada_bl, ciclo, desfases, beta, alto, th, th_aire, bote, cabeceo=0.0, columna=0.0, cola=(0.0, 0.0),
           cabeza=0.0, vaiven=0.0, adelante_aire=0.0, direccion=(0.0, 1.0), giro_cuerpo=0.0, boca=0.0, agacha=0.0,
           centro=(0.8, -0.2)):
    """Una marcha de vuelta entera (fase por distancia): `desfases` de cada pata, `beta` lo que esta apoyada (de cada vuelta),
    `alto` lo que sube cada pata (delante, detras), `th` los angulos del ultimo tramo apoyado (delante y detras: al apoyar y al
    despegar), `th_aire` lo que se recoge, `bote` (lo que sube y baja el cuerpo, veces por vuelta), `cabeceo` (lo que se mece
    adelante y atras), `columna` (lo que se encoge y se estira el lomo: el galope), `direccion` (x, z: hacia donde anda en los
    ejes del cuerpo; andar en guardia de lado o hacia atras), `giro_cuerpo` (lo que se tuerce la columna de lado), `agacha` (lo
    que baja el cuerpo: las patas, algo dobladas, llegan mas lejos) y `centro` (donde va el medio del apoyo de las de delante y
    las de detras, desde su reposo: las de delante algo adelantadas)."""
    m = MovPerro(nombre, ciclo, bucle=True, fase="distancia", zancada=zancada_bl)
    Z = zancada_bl * PX
    dx, dz = direccion
    for cual, desfase in desfases.items():
        tipo = cual[0]
        b = beta[tipo] if isinstance(beta, dict) else beta
        al = alto[0] if tipo == "d" else alto[1]
        tha = th[tipo]
        thaire = th_aire[tipo]

        def donde(t, cual=cual, desfase=desfase, b=b, al=al, tha=tha, thaire=thaire, tipo=tipo):
            phi = t / ciclo - desfase
            x, y, z, _, _ = paso(phi, b, Z * b, al, tipo, tha, thaire, adelante_aire=adelante_aire)
            # (andar de lado o hacia atras: el apoyo va al reves de hacia donde se anda)
            c = centro[0] if tipo == "d" else centro[1]
            zz = z * dz + c * dz
            xx = z * dx + c * dx
            return REPOSO[cual] + np.array([xx + x, y, zz])

        def ang(t, desfase=desfase, b=b, al=al, tha=tha, thaire=thaire, tipo=tipo):
            return paso(t / ciclo - desfase, b, Z * b, al, tipo, tha, thaire)[3]

        def dedo(t, desfase=desfase, b=b, al=al, tha=tha, thaire=thaire, tipo=tipo):
            return paso(t / ciclo - desfase, b, Z * b, al, tipo, tha, thaire)[4]
        m.pata(cual, donde, ang, dedo)
    veces, amp, fase_bote = bote

    def raiz_p(t):
        return np.array([0.0, amp * math.cos(2 * math.pi * (veces * t / ciclo - fase_bote)) - agacha, 0.0])
    m.funcs_p = {"raiz": raiz_p}
    m.mover("raiz", *[(k * ciclo / 16, raiz_p(k * ciclo / 16)) for k in range(17)])
    if cabeceo or columna or giro_cuerpo:
        claves_c, claves_l, claves_p = [], [], []
        for k in range(17):
            t = k * ciclo / 16
            w = 2 * math.pi * t / ciclo
            claves_c.append((t, (cabeceo * math.sin(w + 0.6) - columna * math.cos(w) * 0.5, giro_cuerpo * math.sin(w), 0.0)))
            claves_l.append((t, (columna * math.cos(w), -giro_cuerpo * math.sin(w) * 0.5, 0.0)))
            claves_p.append((t, (columna * math.cos(w) * 0.6, -giro_cuerpo * math.sin(w) * 0.6, 0.0)))
        m.giro("cadera", *claves_c)
        m.giro("lomo", *claves_l)
        m.giro("pecho", *claves_p)
    # la cabeza y el cuello: se mecen con el paso (lo contrario del cuerpo, para que la cabeza vaya mas quieta)
    claves_cu, claves_ca, claves_m = [], [], []
    for k in range(17):
        t = k * ciclo / 16
        w = 2 * math.pi * t / ciclo
        claves_cu.append((t, (cabeza + vaiven * math.sin(veces * w + 0.4), 0.0, 0.0)))
        claves_ca.append((t, (-cabeza * 0.4 - vaiven * 0.6 * math.sin(veces * w + 0.4), 0.0, 0.0)))
        claves_m.append((t, (boca * (0.7 + 0.3 * math.sin(veces * w)), 0.0, 0.0)))
    m.giro("cuello", *claves_cu)
    m.giro("cabeza", *claves_ca)
    if boca:
        m.giro("mandibula", *claves_m)
    # la cola: se mece con el paso
    c_alto, c_vaiven = cola
    for k_cola in range(4):
        claves = []
        for k in range(17):
            t = k * ciclo / 16
            w = 2 * math.pi * t / ciclo
            claves.append((t, (c_alto * (1 if k_cola == 0 else 0.3), c_vaiven * math.sin(w - 0.8 * k_cola) * (0.5 + 0.25 * k_cola),
                               0.0)))
        m.giro("cola%d" % (k_cola + 1), *claves)
    return m


# los desfases de cada pata en cada marcha (de la vuelta: cuando se apoya)
AL_PASO = {"ti": 0.0, "di": 0.25, "td": 0.5, "dd": 0.75}
AL_TROTE = {"ti": 0.0, "dd": 0.0, "td": 0.5, "di": 0.5}
AL_GALOPE = {"ti": 0.0, "td": 0.1, "dd": 0.42, "di": 0.52}


def andar():
    """Al paso (la ronda, 1,3 bloques por segundo: una vuelta cada 1,3 bloques)."""
    return marcha("andar", 1.0, 0.8, AL_PASO, 0.62, (1.5, 1.4), {"d": (TH_D + 6, TH_D - 6), "t": (TH_T + 8, TH_T - 6)},
                  {"d": -55.0, "t": 26.0}, (2, 0.18, 0.1), cabeceo=1.2, cola=(-8.0, 9.0), cabeza=-4.0, vaiven=2.0,
                  giro_cuerpo=2.5, agacha=0.3)


def trotar():
    """Al trote (unos 3,2 bloques por segundo)."""
    return marcha("trotar", 1.35, 0.42, AL_TROTE, 0.44, (2.1, 2.0), {"d": (TH_D + 10, TH_D - 8), "t": (TH_T + 10, TH_T - 8)},
                  {"d": -75.0, "t": 34.0}, (2, 0.42, 0.94), cabeceo=1.0, cola=(-4.0, 6.0), cabeza=-6.0, vaiven=2.5,
                  boca=8.0, agacha=0.55)


def correr():
    """Al galope (unos 7 bloques por segundo): la columna se encoge (las de atras pasan por delante) y se estira (un rato en el
    aire), la cabeza adelante y la boca abierta."""
    return marcha("correr", 2.2, 0.31, AL_GALOPE, {"d": 0.27, "t": 0.32}, (2.8, 2.6),
                  {"d": (TH_D + 14, TH_D - 10), "t": (TH_T + 14, TH_T - 10)}, {"d": -85.0, "t": 40.0}, (1, 1.0, 0.9),
                  cabeceo=4.0, columna=9.0, cola=(10.0, 4.0), cabeza=-14.0, vaiven=4.0, adelante_aire=1.0, boca=16.0,
                  agacha=0.9, centro=(0.3, -0.4))


# ------------------------------------------------------------------ quieto, la alerta y la guardia

def _patas_quietas(m, delante=0.0, detras=0.0, abre=0.0, baja_d=0.0, baja_t=0.0, th_d=None, th_t=None):
    """Las cuatro patas quietas en el suelo (algo adelantadas o atrasadas, abiertas)."""
    for cual in ("dd", "di", "td", "ti"):
        s = -1.0 if cual[1] == "d" else 1.0
        dz = delante if cual[0] == "d" else -detras
        p = REPOSO[cual] + np.array([s * abre, 0.0, dz])
        th = (th_d if th_d is not None else TH_D) if cual[0] == "d" else (th_t if th_t is not None else TH_T)
        m.pata(cual, p, th, 0.0)


def quieto():
    """Quieto (4 s, en bucle): de pie, jadea con la boca entreabierta, mece la cola despacio, mueve las orejas y mira por aqui y
    por alla."""
    L = 4.0
    m = MovPerro("quieto", L)
    _patas_quietas(m)
    m.mover("raiz", (0.0, (0, 0, 0)), (1.0, (0, -0.08, 0)), (2.0, (0, 0, 0)), (3.0, (0, -0.08, 0)), (L, (0, 0, 0)))
    # el pecho respira deprisa (jadea)
    claves = [(k * L / 24, (0.8 * math.sin(2 * math.pi * k / 3), 0.0, 0.0)) for k in range(25)]
    m.giro("pecho", *claves)
    m.giro("mandibula", *[(k * L / 24, (10.0 + 5.0 * math.sin(2 * math.pi * k / 3), 0.0, 0.0)) for k in range(25)])
    m.giro("cuello", (0.0, (-6.0, 0.0, 0.0)), (1.2, (-4.0, 10.0, 0.0)), (2.2, (-7.0, 6.0, 0.0)), (3.1, (-5.0, -8.0, 0.0)),
           (L, (-6.0, 0.0, 0.0)))
    m.giro("cabeza", (0.0, (2.0, 0.0, 0.0)), (1.2, (0.0, 8.0, 4.0)), (2.2, (4.0, 4.0, 0.0)), (3.1, (1.0, -6.0, -3.0)),
           (L, (2.0, 0.0, 0.0)))
    m.giro("oreja_d", (0.0, (0, 0, 0)), (1.4, (0, 0, -6)), (1.6, (0, 0, 4)), (2.0, (0, 0, 0)), (L, (0, 0, 0)))
    m.giro("oreja_i", (0.0, (0, 0, 0)), (2.9, (0, 0, 6)), (3.1, (0, 0, -4)), (3.5, (0, 0, 0)), (L, (0, 0, 0)))
    for k in range(4):
        m.giro("cola%d" % (k + 1), *[(j * L / 8, ((-6.0 if k == 0 else 4.0), 7.0 * math.sin(2 * math.pi * j / 8 - 0.7 * k), 0.0))
                                      for j in range(9)])
    return m


G_CUELLO, G_CABEZA = 32.0, -22.0      # la cabeza en guardia: baja, a la altura del lomo, y el morro al frente


def _guardia_cuerpo(m, L, temblor=True, boca=22.0):
    """Lo de la guardia de cintura... de cuello para arriba y el cuerpo agachado (delante mas bajo): la cabeza baja y estirada
    hacia delante, la boca abierta enseñando los dientes, las orejas atras y la cola baja y tiesa."""
    n = 12
    tr = 0.6 if temblor else 0.0
    m.mover("raiz", *[(k * L / n, (0.0, -1.1 + 0.12 * math.sin(2 * math.pi * k * 3 / n) * tr, 0.0)) for k in range(n + 1)])
    m.giro("cadera", (0.0, (-3.0, 0.0, 0.0)), (L, (-3.0, 0.0, 0.0)))
    m.giro("lomo", (0.0, (2.0, 0.0, 0.0)), (L, (2.0, 0.0, 0.0)))
    m.giro("pecho", *[(k * L / n, (7.0 + 0.6 * math.sin(2 * math.pi * k * 3 / n) * tr, 0.0, 0.0)) for k in range(n + 1)])
    m.giro("cuello", *[(k * L / n, (G_CUELLO + 1.5 * math.sin(2 * math.pi * k * 2 / n) * tr, 2.0 * math.sin(2 * math.pi * k / n),
                                     0.0)) for k in range(n + 1)])
    m.giro("cabeza", *[(k * L / n, (G_CABEZA, -2.0 * math.sin(2 * math.pi * k / n), 0.0)) for k in range(n + 1)])
    m.giro("mandibula", *[(k * L / n, (boca + 3.0 * math.sin(2 * math.pi * k * 4 / n) * tr, 0.0, 0.0)) for k in range(n + 1)])
    m.giro("oreja_d", (0.0, (-25.0, 0.0, -10.0)), (L, (-25.0, 0.0, -10.0)))
    m.giro("oreja_i", (0.0, (-25.0, 0.0, 10.0)), (L, (-25.0, 0.0, 10.0)))
    for k in range(4):
        m.giro("cola%d" % (k + 1), (0.0, ((-18.0 if k == 0 else 3.0), 0.0, 0.0)), (L, ((-18.0 if k == 0 else 3.0), 0.0, 0.0)))


def guardia():
    """La guardia (2 s, en bucle): agachado, las patas de delante adelantadas y abiertas, la cabeza baja, gruñendo."""
    L = 2.0
    m = MovPerro("guardia", L)
    _guardia_cuerpo(m, L)
    _patas_quietas(m, delante=1.8, detras=0.6, abre=0.35, th_d=TH_D + 8, th_t=TH_T + 4)
    return m


def alerta():
    """La alerta (1,1 s): levanta la cabeza de golpe, la baja gruñendo, se le eriza el lomo y se agacha en guardia."""
    L = 1.1
    m = MovPerro("alerta", L, bucle=False)
    m.mover("raiz", (0.0, (0, 0, 0)), (0.25, (0, 0.2, 0)), (0.7, (0, -1.0, 0)), (L, (0, -1.1, 0)))
    m.giro("cadera", (0.0, (0, 0, 0)), (0.7, (-3.0, 0, 0)), (L, (-3.0, 0, 0)))
    m.giro("lomo", (0.0, (0, 0, 0)), (0.7, (2.0, 0, 0)), (L, (2.0, 0, 0)))
    m.giro("pecho", (0.0, (0, 0, 0)), (0.25, (-3.0, 0, 0)), (0.7, (7.0, 0, 0)), (L, (7.0, 0, 0)))
    m.giro("cuello", (0.0, (0, 0, 0)), (0.2, (-14.0, 0, 0)), (0.45, (-10.0, 0, 0)), (0.8, (G_CUELLO, 0, 0)), (L, (G_CUELLO, 0, 0)))
    m.giro("cabeza", (0.0, (0, 0, 0)), (0.2, (4.0, 0, 0)), (0.8, (G_CABEZA, 0, 0)), (L, (G_CABEZA, 0, 0)))
    m.giro("mandibula", (0.0, (8.0, 0, 0)), (0.3, (2.0, 0, 0)), (0.6, (24.0, 0, 0)), (0.8, (18.0, 0, 0)), (L, (22.0, 0, 0)))
    m.giro("oreja_d", (0.0, (0, 0, 0)), (0.2, (10.0, 0, -6.0)), (0.7, (-25.0, 0, -10.0)), (L, (-25.0, 0, -10.0)))
    m.giro("oreja_i", (0.0, (0, 0, 0)), (0.2, (10.0, 0, 6.0)), (0.7, (-25.0, 0, 10.0)), (L, (-25.0, 0, 10.0)))
    for k in range(4):
        m.giro("cola%d" % (k + 1), (0.0, ((-6.0 if k == 0 else 4.0), 0, 0)), (0.3, ((12.0 if k == 0 else -2.0), 0, 0)),
               (0.8, ((-18.0 if k == 0 else 3.0), 0, 0)), (L, ((-18.0 if k == 0 else 3.0), 0, 0)))
    for cual in ("dd", "di", "td", "ti"):
        s = -1.0 if cual[1] == "d" else 1.0
        if cual[0] == "d":
            m.pata(cual, [(0.0, REPOSO[cual]), (0.5, REPOSO[cual]), (0.62, REPOSO[cual] + np.array([s * 0.2, 1.2, 1.0])),
                          (0.78, REPOSO[cual] + np.array([s * 0.35, 0.0, 1.8])), (L, REPOSO[cual] + np.array([s * 0.35, 0.0, 1.8]))],
                   [(0.0, TH_D), (0.5, TH_D), (0.62, TH_D - 30.0), (0.78, TH_D + 8), (L, TH_D + 8)],
                   [(0.0, 0.0), (0.5, 0.0), (0.62, 20.0), (0.78, 0.0), (L, 0.0)])
        else:
            m.pata(cual, [(0.0, REPOSO[cual]), (0.6, REPOSO[cual]), (0.72, REPOSO[cual] + np.array([s * 0.2, 1.0, -0.3])),
                          (0.88, REPOSO[cual] + np.array([s * 0.35, 0.0, -0.6])), (L, REPOSO[cual] + np.array([s * 0.35, 0.0, -0.6]))],
                   [(0.0, TH_T), (0.6, TH_T), (0.72, TH_T + 20.0), (0.88, TH_T + 4), (L, TH_T + 4)],
                   [(0.0, 0.0), (0.6, 0.0), (0.72, 15.0), (0.88, 0.0), (L, 0.0)])
    return m


def guardia_andar(sufijo, direccion):
    """Andar en guardia (rodeando: de lado, hacia delante o hacia atras), agachado y gruñendo; una vuelta cada 0,8 bloques."""
    nombre = "guardia_andar" + sufijo
    m = marcha(nombre, 0.8, 0.8, AL_PASO, 0.64, (1.2, 1.1), {"d": (TH_D + 10, TH_D + 2), "t": (TH_T + 8, TH_T)},
               {"d": -45.0, "t": 22.0}, (2, 0.12, 0.1), direccion=direccion)
    L = 0.8
    # (encima, lo de la guardia: el cuerpo agachado, la cabeza baja, la boca abierta; sin el temblor)
    for h in ("cuello", "cabeza", "mandibula", "cola1", "cola2", "cola3", "cola4"):
        m.giros.pop(h, None)
    _guardia_cuerpo(m, L, temblor=False)
    # (las patas un poco adelantadas delante y atrasadas detras, como en la guardia)
    for cual in ("dd", "di", "td", "ti"):
        donde, th, dedo = m.patas[cual]
        dz = 1.8 if cual[0] == "d" else -0.6
        s = -1.0 if cual[1] == "d" else 1.0
        m.patas[cual] = ((lambda t, f=donde, dz=dz, s=s: np.ravel(f(t)) + np.array([s * 0.3, 0.0, dz])), th, dedo)
    # el bote de la marcha, sumado a lo agachado
    raiz_marcha = m.funcs_p["raiz"]
    m.mover("raiz", *[(k * L / 16, raiz_marcha(k * L / 16) + np.array([0.0, -1.1, 0.0])) for k in range(17)])
    return m


# ------------------------------------------------------------------ lo que le pasa

def tambaleo():
    """El tambaleo (0,55 s): la cabeza y el cuerpo atras y de lado de golpe (un gañido) y vuelve a la guardia."""
    L = 0.55
    m = MovPerro("tambaleo", L, bucle=False)
    _guardia_cuerpo(m, L, temblor=False)
    g = dict(m.giros)
    m.mover("raiz", (0.0, (0, -1.1, 0)), (0.1, (0.3, -0.7, -0.9)), (0.3, (0.1, -1.0, -0.6)), (L, (0, -1.1, 0)))
    m.giro("pecho", (0.0, (7.0, 0, 0)), (0.1, (-6.0, 6.0, 5.0)), (0.3, (2.0, 2.0, 2.0)), (L, (7.0, 0, 0)))
    m.giro("cuello", (0.0, (G_CUELLO, 0, 0)), (0.1, (6.0, -14.0, 0)), (0.3, (22.0, -4.0, 0)), (L, (G_CUELLO, 0, 0)))
    m.giro("cabeza", (0.0, (G_CABEZA, 0, 0)), (0.1, (-6.0, -10.0, 8.0)), (0.3, (-16.0, -2.0, 2.0)), (L, (G_CABEZA, 0, 0)))
    m.giro("mandibula", (0.0, (22.0, 0, 0)), (0.08, (30.0, 0, 0)), (0.25, (6.0, 0, 0)), (L, (22.0, 0, 0)))
    del g
    _patas_quietas(m, delante=1.8, detras=0.6, abre=0.35, th_d=TH_D + 8, th_t=TH_T + 4)
    return m


def tambaleo_fuerte():
    """El tambaleo fuerte (1,0 s): le echa hacia atras y de lado, recula dos pasos con las patas de delante abiertas y se
    rehace."""
    L = 1.0
    m = MovPerro("tambaleo_fuerte", L, bucle=False)
    _guardia_cuerpo(m, L, temblor=False)
    m.mover("raiz", (0.0, (0, -1.1, 0)), (0.12, (0.6, -0.4, -2.2)), (0.4, (0.3, -1.4, -3.0)), (0.7, (0.1, -1.2, -2.0)),
            (L, (0, -1.1, 0)))
    m.giro("cadera", (0.0, (-3.0, 0, 0)), (0.15, (-8.0, 0, 6.0)), (0.5, (-4.0, 0, 2.0)), (L, (-3.0, 0, 0)))
    m.giro("pecho", (0.0, (7.0, 0, 0)), (0.12, (-12.0, 10.0, 10.0)), (0.45, (12.0, 4.0, 4.0)), (L, (7.0, 0, 0)))
    m.giro("cuello", (0.0, (G_CUELLO, 0, 0)), (0.12, (-4.0, -18.0, 0)), (0.45, (34.0, -6.0, 0)), (L, (G_CUELLO, 0, 0)))
    m.giro("cabeza", (0.0, (G_CABEZA, 0, 0)), (0.12, (2.0, -14.0, 12.0)), (0.45, (-20.0, -4.0, 4.0)), (L, (G_CABEZA, 0, 0)))
    m.giro("mandibula", (0.0, (22.0, 0, 0)), (0.1, (34.0, 0, 0)), (0.4, (8.0, 0, 0)), (L, (22.0, 0, 0)))
    for cual in ("dd", "di", "td", "ti"):
        s = -1.0 if cual[1] == "d" else 1.0
        base = REPOSO[cual] + np.array([s * 0.35, 0.0, 1.8 if cual[0] == "d" else -0.6])
        if cual[0] == "d":
            m.pata(cual, [(0.0, base), (0.1, base + np.array([s * 0.2, 1.4, -1.5])), (0.25, base + np.array([s * 0.9, 0.0, -2.6])),
                          (0.55, base + np.array([s * 0.9, 0.0, -2.6])), (0.7, base + np.array([s * 0.4, 1.0, -1.0])),
                          (0.85, base), (L, base)],
                   [(0.0, TH_D + 8), (0.1, TH_D - 30), (0.25, TH_D + 14), (0.55, TH_D + 14), (0.7, TH_D - 20), (0.85, TH_D + 8),
                    (L, TH_D + 8)], [(0.0, 0.0), (0.1, 25.0), (0.25, 0.0), (0.55, 0.0), (0.7, 18.0), (0.85, 0.0), (L, 0.0)])
        else:
            m.pata(cual, [(0.0, base), (0.15, base + np.array([0.0, 1.2, -1.6])), (0.35, base + np.array([s * 0.3, 0.0, -3.0])),
                          (0.6, base + np.array([s * 0.3, 0.0, -3.0])), (0.75, base + np.array([0.0, 1.0, -1.2])), (0.9, base),
                          (L, base)],
                   [(0.0, TH_T + 4), (0.15, TH_T + 24), (0.35, TH_T), (0.6, TH_T), (0.75, TH_T + 20), (0.9, TH_T + 4), (L, TH_T + 4)],
                   [(0.0, 0.0), (0.15, 15.0), (0.35, 0.0), (0.6, 0.0), (0.75, 12.0), (0.9, 0.0), (L, 0.0)])
    return m


def desviado():
    """Desviado (0,9 s; al pararle un mordisco): la cabeza despedida hacia arriba y de lado, el cuerpo encabritado un momento y
    cae de las de delante."""
    L = 0.9
    m = MovPerro("desviado", L, bucle=False)
    _guardia_cuerpo(m, L, temblor=False)
    m.mover("raiz", (0.0, (0, -1.1, 0)), (0.15, (0.0, 0.4, -1.2)), (0.45, (0.0, -0.4, -1.6)), (L, (0, -1.1, 0)))
    m.giro("cadera", (0.0, (-3.0, 0, 0)), (0.15, (-14.0, 0, 0)), (0.45, (-4.0, 0, 0)), (L, (-3.0, 0, 0)))
    m.giro("pecho", (0.0, (7.0, 0, 0)), (0.15, (-10.0, 0, 0)), (0.45, (8.0, 0, 0)), (L, (7.0, 0, 0)))
    m.giro("cuello", (0.0, (G_CUELLO, 0, 0)), (0.12, (-10.0, 16.0, 0)), (0.45, (20.0, 6.0, 0)), (L, (G_CUELLO, 0, 0)))
    m.giro("cabeza", (0.0, (G_CABEZA, 0, 0)), (0.12, (-6.0, 12.0, -14.0)), (0.45, (-16.0, 4.0, -4.0)), (L, (G_CABEZA, 0, 0)))
    m.giro("mandibula", (0.0, (22.0, 0, 0)), (0.1, (34.0, 0, 0)), (0.5, (14.0, 0, 0)), (L, (22.0, 0, 0)))
    for cual in ("dd", "di", "td", "ti"):
        s = -1.0 if cual[1] == "d" else 1.0
        base = REPOSO[cual] + np.array([s * 0.35, 0.0, 1.8 if cual[0] == "d" else -0.6])
        if cual[0] == "d":
            m.pata(cual, [(0.0, base), (0.15, base + np.array([0.0, 3.2, -1.4])), (0.4, base + np.array([s * 0.3, 0.6, -1.2])),
                          (0.5, base + np.array([s * 0.3, 0.0, -1.0])), (L, base)],
                   [(0.0, TH_D + 8), (0.15, TH_D - 50), (0.4, TH_D - 10), (0.5, TH_D + 8), (L, TH_D + 8)],
                   [(0.0, 0.0), (0.15, 40.0), (0.4, 10.0), (0.5, 0.0), (L, 0.0)])
        else:
            m.pata(cual, [(0.0, base), (0.3, base + np.array([0.0, 0.0, -1.0])), (L, base)], [(0.0, TH_T + 4), (0.3, TH_T), (L, TH_T + 4)])
    return m


def paso_atras():
    """El salto atras (0,5 s): recula de un salto, de cara a el."""
    L = 0.5
    m = MovPerro("paso_atras", L, bucle=False)
    _guardia_cuerpo(m, L, temblor=False)
    m.mover("raiz", (0.0, (0, -1.1, 0)), (0.12, (0, -1.5, 0)), (0.25, (0, -0.2, 0)), (0.38, (0, -1.3, 0)), (L, (0, -1.1, 0)))
    m.giro("pecho", (0.0, (7.0, 0, 0)), (0.15, (2.0, 0, 0)), (0.3, (10.0, 0, 0)), (L, (7.0, 0, 0)))
    for cual in ("dd", "di", "td", "ti"):
        s = -1.0 if cual[1] == "d" else 1.0
        base = REPOSO[cual] + np.array([s * 0.35, 0.0, 1.8 if cual[0] == "d" else -0.6])
        sube = 1.6 if cual[0] == "d" else 0.9
        th0 = TH_D + 8 if cual[0] == "d" else TH_T + 4
        m.pata(cual, [(0.0, base), (0.12, base), (0.25, base + np.array([0.0, sube, 0.8])), (0.38, base), (L, base)],
               [(0.0, th0), (0.12, th0), (0.25, th0 - (30 if cual[0] == "d" else -15)), (0.38, th0), (L, th0)])
    return m


def muerte():
    """La muerte (1,7 s): se le doblan las de detras (se sienta), luego las de delante (cae de pecho) y rueda sobre la derecha;
    tendido de lado, las patas sueltas (las de arriba caidas sobre las de abajo) y un temblor. (El giro de la raiz es alrededor
    del suelo de debajo del perro: al rodar, la raiz se mueve para que el cuerpo quede tendido en el suelo y no se hunda.)"""
    L = 1.7
    m = MovPerro("muerte", L, bucle=False)
    # tendido sobre la derecha: giro +z (el lomo hacia -x); el centro del cuerpo, a unos 4 del suelo y 3,5 a su derecha
    m.giro("raiz", (0.0, (0, 0, 0)), (0.35, (-6.0, 0, 0)), (0.7, (6.0, 0, 14.0)), (0.85, (4.0, 0, 46.0)), (1.0, (2.0, 0, 78.0)),
           (1.15, (2.0, 0, 88.0)), (1.25, (2.0, 0, 82.0)), (L, (2.0, 0, 84.0)))
    m.mover("raiz", (0.0, (0, 0, 0)), (0.35, (0, -0.9, -0.3)), (0.7, (1.2, -2.6, 0.0)), (0.85, (5.9, 0.6, 0.2)),
            (1.0, (8.8, 3.4, 0.2)), (1.15, (9.1, 4.5, 0.2)), (1.25, (9.0, 3.6, 0.2)), (L, (9.0, 3.9, 0.2)))
    m.giro("cuello", (0.0, (0, 0, 0)), (0.5, (10.0, 0, 0)), (1.0, (14.0, 0, -6.0)), (1.2, (18.0, 0, -14.0)), (1.3, (16.0, 0, -11.0)),
           (L, (16.0, 0, -12.0)))
    m.giro("cabeza", (0.0, (0, 0, 0)), (0.8, (-6.0, 0, 0)), (1.2, (-8.0, 0, -8.0)), (L, (-8.0, 0, -8.0)))
    m.giro("mandibula", (0.0, (6.0, 0, 0)), (0.3, (26.0, 0, 0)), (1.0, (14.0, 0, 0)), (L, (16.0, 0, 0)))
    for k in range(4):
        m.giro("cola%d" % (k + 1), (0.0, (0, 0, 0)), (1.0, ((-10.0 if k == 0 else 4.0), 0, -6.0)),
               (L, ((-10.0 if k == 0 else 4.0), 0, -6.0)))
    # las patas: las de detras se doblan primero (se sienta), luego las de delante (cae de pecho); tendido, quedan sueltas y las
    # de arriba (las izquierdas) caen hacia el suelo (giro -z: hacia la -x del cuerpo, que tendido es abajo)
    for lado, s in (("d", -1.0), ("i", 1.0)):
        cae = -4.0 if lado == "d" else -18.0
        m.giro("muslo_" + lado, (0.0, (0, 0, 0)), (0.35, (-38.0, 0, 0)), (0.7, (-44.0, 0, 0)), (1.0, (-20.0, 0, cae * 0.6)),
               (L, (-18.0, 0, cae)))
        m.giro("pierna_" + lado, (0.0, (0, 0, 0)), (0.35, (58.0, 0, 0)), (0.7, (66.0, 0, 0)), (1.0, (30.0, 0, 0)), (L, (28.0, 0, 0)))
        m.giro("corvejon_" + lado, (0.0, (0, 0, 0)), (0.35, (-34.0, 0, 0)), (0.7, (-44.0, 0, 0)), (1.0, (-15.0, 0, 0)),
               (L, (-12.0, 0, 0)))
        m.giro("pie_" + lado, (0.0, (0, 0, 0)), (0.35, (14.0, 0, 0)), (1.0, (30.0, 0, 0)), (L, (30.0, 0, 0)))
        m.giro("hombro_" + lado, (0.0, (0, 0, 0)), (0.4, (12.0, 0, 0)), (0.7, (50.0, 0, 0)), (1.0, (20.0, 0, cae * 0.6)),
               (L, (18.0, 0, cae)))
        m.giro("codo_" + lado, (0.0, (0, 0, 0)), (0.4, (-22.0, 0, 0)), (0.7, (-100.0, 0, 0)), (1.0, (-25.0, 0, 0)), (L, (-22.0, 0, 0)))
        m.giro("carpo_" + lado, (0.0, (0, 0, 0)), (0.7, (70.0, 0, 0)), (1.0, (10.0, 0, 0)), (L, (12.0, 0, 0)))
        m.giro("mano_" + lado, (0.0, (0, 0, 0)), (0.7, (20.0, 0, 0)), (1.0, (25.0, 0, 0)), (L, (25.0, 0, 0)))
    return m


# ------------------------------------------------------------------ todas

def todas():
    import perro_pelea as PP
    return [quieto(), andar(), trotar(), correr(), alerta(), guardia(), guardia_andar("", (0.0, 1.0)),
            guardia_andar("_i", (1.0, 0.0)), guardia_andar("_a", (0.0, -1.0)), guardia_andar("_d", (-1.0, 0.0)), tambaleo(),
            tambaleo_fuerte(), desviado(), paso_atras(), muerte()] + PP.todas()


def combate():
    """Lo que usa el juego de cada clip: los de la pelea (parte 13g2, `perro_pelea.COMBATE`)."""
    import perro_pelea as PP
    return PP.combate()


def muestras(m, esq, fps=FPS):
    n = max(2, int(round(m.largo * fps)) + (0 if m.bucle else 1))
    return [m.pose(k / fps if not m.bucle else k * m.largo / n, esq) for k in range(n)]


def guardar(clips_de=None, comb=None):
    esq = P.esqueleto()
    nombres = [h.nombre for h in esq.huesos]
    clips = {}
    comb = combate() if comb is None else comb
    for m in (clips_de or todas)():
        q, p = [], []
        usados = set()
        for pose in muestras(m, esq):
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
    ruta = os.path.join(P.ASSETS, "animaciones", P.NOMBRE + ".json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    print("animaciones del perro: %d (%d KB) -> %s" % (len(clips), os.path.getsize(ruta) // 1024, os.path.relpath(ruta, P.RAIZ)))


# ------------------------------------------------------------------ ver sin el juego

def alcance(m, n=40):
    m.falta = {}
    esq = P.esqueleto()
    for k in range(n + 1):
        m.pose(m.largo * k / n, esq)
    return dict(m.falta)


_CACHE = {}
CAMS = {"lado": ((-3.4, 0.75, 0.0), (0, 0.55, 0.0), 36), "tres_cuartos": ((-2.4, 1.2, 2.2), (0, 0.55, 0.1), 36),
        "frente": ((-0.4, 0.9, 3.2), (0, 0.6, 0.2), 36), "detras": ((1.0, 1.1, -3.1), (0, 0.55, -0.1), 36),
        "arriba": ((0.1, 3.6, 0.3), (0, 0.4, 0.0), 36), "bajo": ((-2.6, 0.25, 0.6), (0, 0.35, 0.1), 30), "suelo": ((-2.2, 1.4, 2.0), (0, 0.2, 0.0), 40)}


def tira(m, carpeta, n=8, camaras=("lado", "tres_cuartos"), con=("jaco", "cadena"), paleta="pardo", avanza=True):
    """Una tira de n fotogramas por camara (filas); con `avanza`, el perro anda lo que toca (las de distancia: una vuelta, la
    zancada) y la camara se queda: las patas apoyadas no se tienen que mover."""
    import malla3d as M
    import vista_malla as V
    from PIL import Image, ImageDraw
    esq = P.esqueleto()
    clave = (con, paleta)
    if clave not in _CACHE:
        _CACHE[clave] = P.hacer(con, paleta)
    ps, tex = _CACHE[clave]
    W, H = 300, 230
    img = Image.new("RGB", (W * n, H * len(camaras) + 16), (30, 30, 34))
    d = ImageDraw.Draw(img)
    d.text((4, 2), "%s (%.2f s)" % (m.nombre, m.largo), fill=(230, 230, 230))
    for k in range(n):
        t = m.largo * k / (n if m.bucle else max(1, n - 1))
        pose = m.pose(t, esq)
        defo = M.deformar(ps, esq, pose)
        dz = (m.zancada * t / m.largo) if (avanza and m.fase == "distancia" and m.zancada) else 0.0
        tris = V.triangulos(defo, tex.shape[1], tex.shape[0], donde=(0.0, 0.0, dz), extra=V.suelo(r=4.0))
        for j, cam in enumerate(camaras):
            c, mira, fov = CAMS[cam]
            mira = (mira[0], mira[1], mira[2] + (m.zancada * 0.5 if (avanza and m.fase == "distancia" and m.zancada) else 0.0))
            c = (c[0], c[1], c[2] + (m.zancada * 0.5 if (avanza and m.fase == "distancia" and m.zancada) else 0.0))
            im = V.dibujar(tris, tex, c, mira, ancho=W, alto=H, fov=fov, ss=1)
            img.paste(im, (k * W, 16 + j * H))
    img.save(os.path.join(carpeta, m.nombre + ".png"))


if __name__ == "__main__":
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
            print("vista", m.nombre, " le falta:", {k: (round(v[0], 2), round(v[1], 2)) for k, v in alcance(m).items()})
    elif "--alcance" in sys.argv:
        for m in todas():
            print(m.nombre, {k: (round(v[0], 2), round(v[1], 2)) for k, v in alcance(m).items()})
    else:
        guardar()
