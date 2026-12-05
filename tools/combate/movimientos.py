"""Las animaciones del cuerpo del caballero (parte 13a2): estar quieto, trotar (lo de siempre al andar: en el juego se anda a
4,3 bloques por segundo, lo que corre un caballero de Elden Ring), correr (esprintar), agachado, saltar, en el aire, caer,
aterrizar, sentado, con algo en la mano, el golpe de siempre, el arco, el escudo y comer.

Cada animacion es un `Mov`: curvas de los giros (en grados) y de los desplazamientos de algunos huesos (como las claves de
Blender: `animar.Curva`) y, para las piernas (y los brazos cuando hace falta), IK: donde va el pie y hacia donde la rodilla, en
cada fotograma (asi los pies no resbalan y no se meten en el suelo). Andar y correr salen de un generador (`zancadas`): el
camino de cada pie (apoyado en el suelo, va hacia atras lo que avanza el cuerpo; en el aire, vuelve hacia delante y sube), la
cadera que sube y baja y se tuerce, el pecho que se tuerce al reves, los brazos que van con la pierna contraria y la cabeza
quieta mirando al frente. En el juego la fase de las de andar va con lo andado (`zancada`, en bloques por vuelta): los pies se
quedan quietos en el suelo a cualquier velocidad.

    python3 tools/combate/movimientos.py                 # assets/darkcraft/animaciones/jugador.json
    python3 tools/combate/movimientos.py --vistas DIR    # dibujos de cada animacion (sin el juego)
"""
import json
import math
import os
import sys

import numpy as np

import animar as A
import cuerpo as C

FPS = 30
ESCALA = 0.9375                 # la del jugador en el juego
PX_BLOQUE = 16 / ESCALA         # pixeles del modelo por bloque del mundo


def _funcion(x):
    """Un vector, claves [(t, vector), ...] (una curva como las de Blender) o una funcion de t: una funcion de t (None, None)."""
    if x is None or callable(x):
        return x
    if isinstance(x, (list, tuple)) and len(x) and isinstance(x[0], (list, tuple)) and len(x[0]) == 2 \
            and np.ndim(x[0][1]) == 1:
        cv = A.Curva([(c[0], c[1]) for c in x])
        return lambda t, cv=cv: cv(t)
    return lambda t, v=np.asarray(x, float): v


def _escalar(x):
    """Un numero, claves [(t, numero), ...] o una funcion de t: una funcion de t que da un numero."""
    if callable(x):
        return lambda t: float(np.ravel(x(t))[0])
    if isinstance(x, (list, tuple)):
        cv = A.Curva([(c[0], (float(c[1]),)) for c in x])
        return lambda t, cv=cv: float(np.ravel(cv(t))[0])
    return lambda t, v=float(x): v


class Mov:
    def __init__(self, nombre, largo, bucle=True, fase="tiempo", zancada=None):
        self.nombre = nombre
        self.largo = float(largo)
        self.bucle = bucle
        self.fase = fase            # "tiempo" o "distancia"
        self.zancada = zancada      # bloques por vuelta (las de distancia)
        self.giros = {}             # hueso -> Curva (grados x, y, z)
        self.despl = {}             # hueso -> Curva (pixeles)
        self.funcs = {}             # hueso -> f(t) -> (gx, gy, gz): giros calculados
        self.iks = []               # (cadena, objetivo(t), polo(t))
        self.armas = []             # (lado, mano(t), hoja(t), filo(t), polo(t))
        self.dos = None             # a dos manos: (lo que hay de una mano a la otra a lo largo del puno, hombros, filo_i, codo_i)
        self.solo_hombros = None    # los hombros metidos sin el arma a dos manos (una funcion de t)
        self.marco = None           # "pecho": las manos en los ejes del pecho
        self.pies = {}              # lado -> f(t) -> giro del pie en el cuerpo (grados x, y, z): los que tienen pie (el soldado)
        self._agarres = {}          # donde se pidio cada mano en la ultima pose (para `alcance`)
        self.arma_libre = None      # el arma suelta de las manos (parte 13e2b): (agarre(t), hoja(t), filo(t)) en los ejes del pecho

    def giro(self, hueso, *claves):
        self.giros[hueso] = A.Curva([(c[0], c[1]) + tuple(c[2:]) for c in claves], bucle=self.bucle and len(claves) > 1
                                    and np.allclose(claves[0][1], claves[-1][1]) and claves[-1][0] == self.largo)
        return self

    def mover(self, hueso, *claves):
        self.despl[hueso] = A.Curva([(c[0], c[1]) + tuple(c[2:]) for c in claves], bucle=self.bucle and len(claves) > 1
                                    and np.allclose(claves[0][1], claves[-1][1]) and claves[-1][0] == self.largo)
        return self

    def giro_f(self, hueso, f):
        self.funcs[hueso] = f
        return self

    def arma(self, lado, mano, hoja, filo, polo, marco=None):
        """La mano con un arma (parte 13a3): donde va la mano (su punto, en los ejes del cuerpo), hacia donde apunta la hoja, hacia
        donde mira el filo y hacia donde el codo; funciones de t o claves [(t, vector), ...] (curvas como las de Blender). El
        brazo sale con IK y la muneca gira para que la hoja (el +z de la mano) y el filo (su -y) vayan donde se pide. Con
        `marco="pecho"` (parte 13a5, las de dos manos) todo va en los ejes del pecho (como si el cuerpo estuviera derecho: los
        hombros en (+-5, 22, 0)) y se mueve con lo que se tuercen la cadera, la cintura y el pecho."""
        self.armas.append((lado, _funcion(mano), _funcion(hoja), _funcion(filo), _funcion(polo)))
        self.marco = marco
        return self

    def dos_manos(self, dist=4.0, hombros=(1.2, -0.4, 1.3), filo_i=None, codo_i=None):
        """El arma a dos manos (parte 13a5): la mano izquierda coge el puno `dist` pixeles por debajo de la derecha (hacia el
        pomo; negativo, por encima: la lanza), con la hoja de la derecha, su filo (o `filo_i`) y el codo al otro lado (o
        `codo_i`); y, para que lleguen (los brazos del juego son cortos para lo anchos que son los hombros), los dos hombros un
        poco hacia dentro y hacia delante (`hombros`: lo que se meten, lo que bajan y lo que adelantan, en los ejes del pecho).
        Cada cosa, un vector, claves [(t, vector), ...] o una funcion de t; `dist`, un numero, claves [(t, numero), ...] o una
        funcion de t (el asta de la lanza corre por la mano de delante al meter la estocada)."""
        self.dos = (_escalar(dist), _funcion(hombros), _funcion(filo_i), _funcion(codo_i))
        return self

    def hombros(self, hombros):
        """Los hombros hacia dentro y hacia delante como en `dos_manos` (lo que se meten, lo que bajan y lo que adelantan, en los
        ejes del pecho), pero con cada mano por su cuenta (parte 13e2b: el ballestero, con la ballesta suelta). Un vector, claves
        [(t, vector), ...] o una funcion de t."""
        self.solo_hombros = _funcion(hombros)
        return self

    def libre(self, agarre, hoja, filo):
        """El arma suelta de las manos (parte 13e2b: la ballesta al armarla, apoyada en el suelo): donde va su agarre y hacia donde
        su +z y su -y, en los ejes del pecho (como las manos con `marco="pecho"`); claves [(t, vector), ...] o funciones de t. El
        juego la dibuja ahi (`arma` en el JSON: por fotograma, el agarre y el giro en los ejes del cuerpo) en lugar de en la mano;
        las manos van por su cuenta (cogiendola o no)."""
        self.arma_libre = (_funcion(agarre), _funcion(hoja), _funcion(filo))
        return self

    def arma_en(self, t, esq, pose=None):
        """El agarre del arma suelta en t y su giro (cuaternion), en los ejes del cuerpo; None si no la hay."""
        if self.arma_libre is None:
            return None
        pose = pose if pose is not None else self.pose(t, esq)
        W = esq.mundo(pose)["pecho"]
        g = (W @ np.array([*np.ravel(self.arma_libre[0](t)), 1.0]))[:3]
        h = W[:3, :3] @ np.ravel(self.arma_libre[1](t)).astype(float)
        f = W[:3, :3] @ np.ravel(self.arma_libre[2](t)).astype(float)
        return g, marco_mano(h, f)

    def pie(self, lado, giro):
        """El giro del pie (en los ejes del cuerpo, grados x, y, z) tras la IK de su pierna: una funcion de t o claves; sin
        nada, plano. Solo los cuerpos con pie (el soldado hueco)."""
        self.pies[lado] = _funcion(giro)
        return self

    def ik(self, cadena, objetivo, polo):
        """cadena: "pierna_d", "pierna_i", "brazo_d" o "brazo_i"; objetivo y polo: funciones de t (o vectores fijos), en los ejes
        del cuerpo."""
        self.iks.append((cadena, objetivo if callable(objetivo) else (lambda t, o=objetivo: o),
                         polo if callable(polo) else (lambda t, p=polo: p)))
        return self

    def pose(self, t, esq):
        pose = {}
        for h in esq.huesos:
            q = None
            if h.nombre in self.funcs:
                q = A.q_euler(*self.funcs[h.nombre](t))
            elif h.nombre in self.giros:
                q = A.q_euler(*self.giros[h.nombre](t))
            p = self.despl[h.nombre](t) if h.nombre in self.despl else None
            if q is not None or p is not None:
                pose[h.nombre] = (q if q is not None else np.array([1.0, 0, 0, 0]), p)
        for cadena, objetivo, polo in self.iks:
            ik_cadena(esq, pose, cadena, np.asarray(objetivo(t), float), np.asarray(polo(t), float))
            # (el pie, si lo hay: como se pida o plano en el cuerpo)
            pie = "pie_" + cadena[-1]
            if cadena.startswith("pierna") and pie in esq.i:
                g = self.pies[cadena[-1]](t) if cadena[-1] in self.pies else (0.0, 0.0, 0.0)
                mundo = esq.mundo(pose)
                q_padre = esq.giro_mundo(mundo, "pierna_" + cadena[-1])
                pose[pie] = (A.q_norm(A.q_mul(A.q_conj(q_padre), A.q_euler(*g))), None)
        if self.dos or self.solo_hombros is not None:
            hm = self.dos[1](t) if self.dos else self.solo_hombros(t)
            pose["brazo_d"] = (np.array([1.0, 0, 0, 0]), np.array([hm[0], hm[1], hm[2]]))
            pose["brazo_i"] = (np.array([1.0, 0, 0, 0]), np.array([-hm[0], hm[1], hm[2]]))
        # (en los ejes del pecho: lo que se ha torcido el cuerpo hasta el pecho)
        if self.marco == "pecho":
            W = esq.mundo(pose)["pecho"]
            R = W[:3, :3]
            punto = lambda v: (W @ np.array([*v, 1.0]))[:3]  # noqa: E731
            vector = lambda v: R @ np.asarray(v, float)  # noqa: E731
        else:
            punto = vector = lambda v: np.asarray(v, float)  # noqa: E731
        self._agarres = {}
        for lado, mano, hoja, filo, polo in self.armas:
            # el agarre (el centro del puno) va donde se pide: la muneca, 1,5 por encima segun hacia donde mire la mano
            g, h, f, po = punto(mano(t)), vector(hoja(t)), vector(filo(t)), vector(polo(t))
            self._agarres[lado] = g
            q_mano = marco_mano(h, f)
            agarre = getattr(esq, "agarre", C.AGARRE)
            muneca_en = g - A.q_rot(q_mano, agarre)
            ik_cadena(esq, pose, "brazo_" + lado, muneca_en, po)
            muneca(esq, pose, lado, h, f)
            if self.dos and lado == "d":
                # la izquierda, en el puno por debajo de la derecha
                h = h / np.linalg.norm(h)
                if self.dos[2] is not None:
                    f = vector(self.dos[2](t))
                g = g - h * self.dos[0](t)
                self._agarres["i"] = g
                q_mano = marco_mano(h, f)
                muneca_en = g - A.q_rot(q_mano, agarre)
                po = vector(self.dos[3](t)) if self.dos[3] is not None else po * np.array([-1.0, 1.0, 1.0])
                ik_cadena(esq, pose, "brazo_i", muneca_en, po)
                muneca(esq, pose, "i", h, f)
        return pose


def alcance(m, esq, n=24):
    """Lo que le falta a cada mano para llegar a donde se pide (pixeles; lo peor de n momentos): con los brazos del juego, cortos,
    a veces no llegan (sobre todo a dos manos)."""
    peor = {}
    rest = C.agarres_jugador()
    for k in range(n + 1):
        t = m.largo * k / n
        pose = m.pose(t, esq)
        mundo = esq.mundo(pose)
        for lado, p in m._agarres.items():
            q = esq.punto(mundo, "mano_" + lado, rest[lado])
            d = float(np.linalg.norm(q - p))
            if d > peor.get(lado, (0.0, 0.0))[0]:
                peor[lado] = (d, t)
    return peor


CADENAS = {"pierna_d": ("muslo_d", "pierna_d", None), "pierna_i": ("muslo_i", "pierna_i", None),
           "brazo_d": ("brazo_d", "antebrazo_d", "mano_d"), "brazo_i": ("brazo_i", "antebrazo_i", "mano_i")}


def ik_cadena(esq, pose, cadena, objetivo, polo):
    """Pone en la pose los giros de los dos huesos de la cadena para que su punta llegue al objetivo (en los ejes del cuerpo)."""
    a, b, c = CADENAS[cadena]
    ha, hb = esq[a], esq[b]
    punta = esq[c].pivote if c else ha.pivote + (hb.pivote - ha.pivote) * 2 if cadena.startswith("pierna") else None
    if cadena.startswith("pierna"):
        pie = "pie_" + cadena[-1]
        punta = esq[pie].pivote if pie in esq.i else np.array([hb.pivote[0], 0.0, hb.pivote[2]])
    l1 = float(np.linalg.norm(hb.pivote - ha.pivote))
    l2 = float(np.linalg.norm(punta - hb.pivote))
    # (lo que se mueve el primero, si se mueve: el hombro hacia dentro de las armas a dos manos)
    pa = pose.get(a, (None, None))[1]
    for n in (a, b):
        pose.pop(n, None)
    mundo = esq.mundo(pose)
    padre = esq[ha.padre].nombre
    raiz_a = esq.punto(mundo, padre, ha.pivote + (pa if pa is not None else 0.0))
    medio, fin = A.ik_dos(raiz_a, objetivo, l1, l2, polo)
    q_padre = esq.giro_mundo(mundo, padre)
    # el giro del primero (en el cuerpo) y en los ejes de su padre
    qa_mundo = A.giro_hueso(hb.pivote - ha.pivote, medio - raiz_a, delante=polo if cadena.startswith("pierna") else -polo)
    qa = A.q_mul(A.q_conj(q_padre), qa_mundo)
    # el segundo: su giro en el cuerpo, con el mismo plano
    qb_mundo = A.giro_hueso(punta - hb.pivote, fin - medio, delante=polo if cadena.startswith("pierna") else -polo)
    qb = A.q_mul(A.q_conj(qa_mundo), qb_mundo)
    pose[a] = (A.q_norm(qa), pa)
    pose[b] = (A.q_norm(qb), None)


def marco_mano(hoja, filo):
    """El giro (en los ejes del cuerpo) de la mano con un arma: su +z hacia la hoja y su -y hacia el filo."""
    z = hoja / np.linalg.norm(hoja)
    e = filo - z * np.dot(filo, z)
    if np.linalg.norm(e) < 1e-6:
        e = np.array([0.0, -1.0, 0.0]) - z * (-z[1])
    e = e / np.linalg.norm(e)
    y = -e
    x = np.cross(y, z)
    return A.q_matriz(np.column_stack([x, y, z]))


def muneca(esq, pose, lado, hoja, filo):
    """Gira la mano (su hueso, hijo del antebrazo) para que su +z (la hoja del arma) vaya hacia `hoja` y su -y (el filo) hacia
    `filo` (lo que no es perpendicular a la hoja no cuenta), en los ejes del cuerpo."""
    q_mundo = marco_mano(hoja, filo)
    mundo = esq.mundo(pose)
    q_padre = esq.giro_mundo(mundo, "antebrazo_" + lado)
    pose["mano_" + lado] = (A.q_norm(A.q_mul(A.q_conj(q_padre), q_mundo)), None)


# ------------------------------------------------------------------ andar y correr

def zancadas(nombre, direccion, velocidad, vuelta, apoyo, paso, cadera, bote, giro_cadera, inclina, brazos, codo, codo_vaiven,
             abre_brazos=6.0, ancho_pies=1.9, agachado=0.0, alto_talon=0.0, cabeza=0.0):
    """Un ciclo de andar o correr hacia `direccion` (grados: 0 delante, 90 a la izquierda, -90 a la derecha, 180 atras) a
    `velocidad` (bloques por segundo), una vuelta (dos pasos) en `vuelta` segundos; `apoyo`: la parte de la vuelta con cada pie
    en el suelo; `paso`: lo que sube el pie (pixeles); `cadera`: su altura en medio del apoyo; `bote`: lo que sube y baja;
    `giro_cadera`: lo que se tuerce (grados); `inclina`: lo que se echa hacia delante; `brazos` y `codo`: el vaiven de los
    brazos y lo doblado de los codos."""
    S = velocidad * vuelta * PX_BLOQUE              # pixeles por vuelta
    T = vuelta
    th = math.radians(direccion)
    # de lado, la cadera se vuelve hacia donde va (y el pecho sigue mirando al frente)
    lado = math.sin(th)
    vuelve = math.degrees(math.asin(max(-1, min(1, lado)))) * 0.55 if abs(direccion) < 135 else 0.0
    if abs(direccion) > 90:
        vuelve = math.copysign(min(abs(vuelve), 35.0), lado) * (180 - abs(direccion)) / 90.0
    eje = np.array([math.sin(th), 0.0, math.cos(th)])
    vr = math.radians(vuelve)
    base = {"d": np.array([-ancho_pies * math.cos(vr), 0.0, ancho_pies * math.sin(vr)]),
            "i": np.array([ancho_pies * math.cos(vr), 0.0, -ancho_pies * math.sin(vr)])}
    A_ = S * apoyo / 2.0                            # medio recorrido del pie apoyado

    def pie(t, desfase):
        psi = ((t / T) - desfase) % 1.0
        if psi < apoyo:
            s = A_ * (1 - 2 * psi / apoyo)
            y = 0.0
        else:
            u = (psi - apoyo) / (1 - apoyo)
            e = A.suave(u ** 1.15)
            s = -A_ + 2 * A_ * e
            # sube deprisa y baja mas despacio (el talon hacia atras al despegar)
            y = paso * math.sin(math.pi * u ** 0.8) ** 1.2 + alto_talon * math.sin(math.pi * min(1.0, u * 1.8)) ** 2 * (1 - u)
        return s, y

    def objetivo(lado_):
        des = 0.0 if lado_ == "d" else 0.5

        def f(t):
            s, y = pie(t, des)
            return base[lado_] + eje * s + np.array([0.0, y, 0.0])
        return f

    def polo(lado_):
        def f(t):
            g = math.radians(vuelve + (8 if lado_ == "i" else -8))
            return np.array([math.sin(g), 0.0, math.cos(g)])
        return f

    m = Mov(nombre, T, bucle=True, fase="distancia", zancada=S / PX_BLOQUE)
    # la cadera: abajo al apoyar, arriba en medio (andar) o en el vuelo (correr)
    vuela = apoyo < 0.5
    pico = apoyo / 2 + (0.25 if vuela else 0.0)

    def alto(t):
        f = t / T
        return cadera - agachado + bote * math.cos(4 * math.pi * (f - pico))

    def cad_y(t):
        y = alto(t)
        # que la pierna apoyada llegue (doblada un poco)
        for lado_, des in (("d", 0.0), ("i", 0.5)):
            psi = ((t / T) - des) % 1.0
            if psi < apoyo:
                s, _ = pie(t, des)
                horiz = abs(s) + 0.3
                tope = math.sqrt(max(0.0, (C.MUSLO + C.ESPINILLA) ** 2 * 0.965 ** 2 - horiz ** 2)) + 0.0
                y = min(y, tope + 0.0)
        return y

    m.mover("cadera", *[(k * T / 24, (0.0, cad_y(k * T / 24) - 12.0, 0.0)) for k in range(25)])
    # la cadera se tuerce con la pierna de delante, se ladea y se inclina
    m.giro_f("cadera", lambda t: (inclina * 0.4 + 1.5 * math.cos(4 * math.pi * (t / T - pico)),
                                  vuelve + giro_cadera * math.cos(2 * math.pi * t / T),
                                  2.5 * math.sin(2 * math.pi * t / T) * (1 if vuela else 0.7)))
    m.giro_f("cintura", lambda t: (inclina * 0.35, -vuelve * 0.5 - giro_cadera * 0.55 * math.cos(2 * math.pi * t / T),
                                   -1.5 * math.sin(2 * math.pi * t / T)))
    m.giro_f("pecho", lambda t: (inclina * 0.25 + 1.0 * math.cos(4 * math.pi * (t / T - pico - 0.08)),
                                 -vuelve * 0.5 - giro_cadera * 0.45 * math.cos(2 * math.pi * t / T),
                                 -1.0 * math.sin(2 * math.pi * t / T)))
    # la cabeza, quieta mirando al frente
    m.giro_f("cabeza", lambda t: (-inclina * 0.95 + cabeza - 1.2 * math.cos(4 * math.pi * (t / T - pico - 0.12)),
                                  giro_cadera * 0.05 * math.cos(2 * math.pi * t / T), 0.0))
    # los brazos: con la pierna contraria (el derecho atras cuando la pierna derecha esta delante, al apoyarla)
    atras = -1.0 if abs(direccion) > 120 else 1.0
    for lado_, sg in (("d", 1.0), ("i", -1.0)):
        abre = -abre_brazos if lado_ == "d" else abre_brazos
        m.giro_f("brazo_" + lado_, lambda t, sg=sg, abre=abre: (
            atras * sg * brazos * math.cos(2 * math.pi * (t / T - 0.04)) - codo * 0.12,
            sg * 4.0 * math.cos(2 * math.pi * t / T),
            abre + (2.0 if abre > 0 else -2.0) * math.cos(4 * math.pi * (t / T - pico))))
        m.giro_f("antebrazo_" + lado_, lambda t, sg=sg: (
            -codo - codo_vaiven * (0.5 + 0.5 * math.cos(2 * math.pi * (t / T - 0.04))) * (1 if sg * atras > 0 else 1)
            + codo_vaiven * 0.5, 0.0, 0.0))
    m.ik("pierna_d", objetivo("d"), polo("d"))
    m.ik("pierna_i", objetivo("i"), polo("i"))
    return m


# las velocidades del juego (bloques por segundo)
ANDAR, ESPRINTAR, AGACHADO = 4.317, 5.612, 1.295

DIRECCIONES = {"": 0, "_di": 45, "_i": 90, "_ai": 135, "_a": 180, "_ad": -135, "_d": -90, "_dd": -45}


def trotar(sufijo, direccion):
    return zancadas("trotar" + sufijo, direccion, ANDAR, vuelta=0.54, apoyo=0.26, paso=3.2, cadera=11.3, bote=0.55,
                    giro_cadera=7.0, inclina=7.0, brazos=26.0, codo=62.0, codo_vaiven=18.0, abre_brazos=7.0, alto_talon=2.5)


def correr():
    return zancadas("correr", 0, ESPRINTAR, vuelta=0.5, apoyo=0.22, paso=4.2, cadera=11.1, bote=0.7, giro_cadera=9.0,
                    inclina=15.0, brazos=38.0, codo=80.0, codo_vaiven=20.0, abre_brazos=8.0, alto_talon=4.5)


def agachado_andar(sufijo, direccion):
    m = zancadas("agachado_andar" + sufijo, direccion, AGACHADO, vuelta=1.0, apoyo=0.62, paso=2.0, cadera=12.0, bote=0.3,
                 giro_cadera=5.0, inclina=26.0, brazos=14.0, codo=28.0, codo_vaiven=6.0, abre_brazos=9.0, agachado=3.4,
                 cabeza=-4.0)
    return m


# ------------------------------------------------------------------ las de estar

def pies_quietos(m, ancho=1.9, delante_i=0.6, delante_d=-0.4, abre=8.0):
    """Los pies apoyados (un poco abiertos y uno algo delante), con la rodilla hacia delante y un poco afuera."""
    m.ik("pierna_d", (-ancho - 0.2, 0.0, delante_d), (-math.sin(math.radians(abre)), 0.0, math.cos(math.radians(abre))))
    m.ik("pierna_i", (ancho + 0.2, 0.0, delante_i), (math.sin(math.radians(abre)), 0.0, math.cos(math.radians(abre))))
    return m


def quieto():
    """De pie, respirando (el pecho y los hombros) y pasando el peso de una pierna a la otra (la cadera de lado y ladeada)."""
    T = 4.0
    m = Mov("quieto", T)
    m.giro_f("cadera", lambda t: (1.0, 2.0 * math.sin(2 * math.pi * t / T), 1.6 * math.sin(2 * math.pi * t / T + 0.4)))
    m.mover("cadera", *[(k * T / 16, (0.35 * math.sin(2 * math.pi * k / 16), -0.25 - 0.12 * math.cos(4 * math.pi * k / 16),
                                      0.0)) for k in range(17)])
    m.giro_f("cintura", lambda t: (-0.5, -1.2 * math.sin(2 * math.pi * t / T), -1.0 * math.sin(2 * math.pi * t / T + 0.4)))
    m.giro_f("pecho", lambda t: (-1.2 + 1.4 * math.sin(2 * math.pi * 2 * t / T), -0.6 * math.sin(2 * math.pi * t / T),
                                 -0.5 * math.sin(2 * math.pi * t / T + 0.4)))
    m.giro_f("cabeza", lambda t: (0.5 - 1.0 * math.sin(2 * math.pi * 2 * t / T - 0.6), 3.0 * math.sin(2 * math.pi * t / T + 1.2),
                                  0.8 * math.sin(2 * math.pi * t / T)))
    for lado_, s in (("d", -1), ("i", 1)):
        m.giro_f("brazo_" + lado_, lambda t, s=s: (-3.0 + 1.5 * math.sin(2 * math.pi * 2 * t / T + 0.3),
                                                    s * 3.0, s * (5.0 + 1.2 * math.sin(2 * math.pi * 2 * t / T))))
        m.giro_f("antebrazo_" + lado_, lambda t: (-12.0 - 2.0 * math.sin(2 * math.pi * 2 * t / T + 0.5), 0.0, 0.0))
    return pies_quietos(m)


def agachado():
    """Agachado y quieto: las rodillas dobladas, el cuerpo hacia delante y la cabeza arriba, respirando."""
    T = 3.0
    m = Mov("agachado", T)
    m.mover("cadera", *[(k * T / 12, (0.0, -3.6 - 0.15 * math.cos(2 * math.pi * k / 12), -0.6)) for k in range(13)])
    m.giro_f("cadera", lambda t: (14.0, 0.0, 0.0))
    m.giro_f("cintura", lambda t: (8.0 + 0.8 * math.sin(2 * math.pi * t / T), 0.0, 0.0))
    m.giro_f("pecho", lambda t: (4.0 + 1.2 * math.sin(2 * math.pi * t / T), 0.0, 0.0))
    m.giro_f("cabeza", lambda t: (-24.0, 2.0 * math.sin(2 * math.pi * t / T), 0.0))
    for lado_, s in (("d", -1), ("i", 1)):
        m.giro_f("brazo_" + lado_, lambda t, s=s: (-14.0, s * 4.0, s * 9.0))
        m.giro_f("antebrazo_" + lado_, lambda t: (-30.0, 0.0, 0.0))
    return pies_quietos(m, ancho=2.4, delante_i=1.2, delante_d=-0.8, abre=14.0)


def sentado():
    """Sentado (en una montura o en un barco): los muslos hacia delante, las espinillas colgando y los brazos delante."""
    m = Mov("sentado", 2.0)
    m.giro("cadera", (0, (0.0, 0.0, 0.0)), (1.0, (-1.0, 0.0, 0.0)), (2.0, (0.0, 0.0, 0.0)))
    m.giro("pecho", (0, (2.0, 0.0, 0.0)), (1.0, (3.0, 0.0, 0.0)), (2.0, (2.0, 0.0, 0.0)))
    for lado_, s in (("d", -1), ("i", 1)):
        m.giro("muslo_" + lado_, (0, (-80.0, s * -8.0, s * 6.0)))
        m.giro("pierna_" + lado_, (0, (70.0, 0.0, 0.0)))
        m.giro("brazo_" + lado_, (0, (-36.0, s * -6.0, s * 4.0)))
        m.giro("antebrazo_" + lado_, (0, (-34.0, 0.0, 0.0)))
    m.giro("cabeza", (0, (-2.0, 0.0, 0.0)))
    return m


# ------------------------------------------------------------------ saltar y caer

def saltar():
    """El impulso (0,3 s; el juego ya ha empezado a subir): agachado un instante, se estira, los brazos arriba."""
    m = Mov("saltar", 0.3, bucle=False)
    m.mover("cadera", (0.0, (0.0, -2.2, 0.0)), (0.12, (0.0, 0.4, 0.0)), (0.3, (0.0, 0.0, 0.0)))
    m.giro("cadera", (0.0, (12.0, 0.0, 0.0)), (0.12, (2.0, 0.0, 0.0)), (0.3, (4.0, 0.0, 0.0)))
    m.giro("pecho", (0.0, (10.0, 0.0, 0.0)), (0.12, (-6.0, 0.0, 0.0)), (0.3, (-2.0, 0.0, 0.0)))
    m.giro("cabeza", (0.0, (-14.0, 0.0, 0.0)), (0.3, (-2.0, 0.0, 0.0)))
    for lado_, s in (("d", -1), ("i", 1)):
        m.giro("brazo_" + lado_, (0.0, (30.0, 0.0, s * 8.0)), (0.14, (-60.0, 0.0, s * 14.0)), (0.3, (-40.0, 0.0, s * 18.0)))
        m.giro("antebrazo_" + lado_, (0.0, (-20.0, 0.0, 0.0)), (0.3, (-35.0, 0.0, 0.0)))
    m.ik("pierna_d", lambda t: (-2.1, 0.0 if t < 0.12 else (t - 0.12) * 18, 0.4 if t < 0.12 else 0.4 - (t - 0.12) * 6),
         (-0.15, 0.0, 1.0))
    m.ik("pierna_i", lambda t: (2.1, 0.0 if t < 0.1 else (t - 0.1) * 26, 0.0 if t < 0.1 else (t - 0.1) * 14),
         (0.15, 0.0, 1.0))
    return m


def aire():
    """En el aire (subiendo o cayendo poco): una pierna recogida delante, la otra atras, los brazos algo abiertos."""
    T = 1.2
    m = Mov("aire", T)
    m.giro_f("cadera", lambda t: (6.0, 0.0, 1.0 * math.sin(2 * math.pi * t / T)))
    m.giro_f("pecho", lambda t: (2.0 + 1.0 * math.sin(2 * math.pi * t / T), 0.0, 0.0))
    m.giro_f("cabeza", lambda t: (-6.0, 0.0, 0.0))
    m.giro_f("muslo_i", lambda t: (-58.0 + 3 * math.sin(2 * math.pi * t / T), 0.0, 4.0))
    m.giro_f("pierna_i", lambda t: (72.0, 0.0, 0.0))
    m.giro_f("muslo_d", lambda t: (-8.0 - 3 * math.sin(2 * math.pi * t / T), 0.0, -4.0))
    m.giro_f("pierna_d", lambda t: (48.0, 0.0, 0.0))
    for lado_, s in (("d", -1), ("i", 1)):
        m.giro_f("brazo_" + lado_, lambda t, s=s: (-20.0 * (1 if s < 0 else 0.3) + 6 * math.sin(2 * math.pi * t / T + s),
                                                    0.0, s * (24.0 + 4 * math.sin(2 * math.pi * t / T))))
        m.giro_f("antebrazo_" + lado_, lambda t: (-30.0, 0.0, 0.0))
    return m


def caer():
    """Cayendo de alto: los brazos arriba y abiertos moviendose, las piernas colgando y moviendose."""
    T = 0.9
    m = Mov("caer", T)
    m.giro_f("cadera", lambda t: (-4.0, 0.0, 2.0 * math.sin(2 * math.pi * t / T)))
    m.giro_f("pecho", lambda t: (-6.0, 3.0 * math.sin(2 * math.pi * t / T), 0.0))
    m.giro_f("cabeza", lambda t: (8.0, 0.0, 0.0))
    for lado_, s in (("d", -1), ("i", 1)):
        m.giro_f("brazo_" + lado_, lambda t, s=s: (-30.0 + 14 * math.sin(2 * math.pi * t / T + (0 if s < 0 else math.pi)),
                                                    s * 10.0, s * (62.0 + 10 * math.sin(2 * math.pi * 2 * t / T))))
        m.giro_f("antebrazo_" + lado_, lambda t, s=s: (-24.0 + 10 * math.sin(2 * math.pi * t / T + s), 0.0, 0.0))
        m.giro_f("muslo_" + lado_, lambda t, s=s: (-16.0 + 18 * math.sin(2 * math.pi * t / T + (0 if s < 0 else math.pi)),
                                                    0.0, s * 6.0))
        m.giro_f("pierna_" + lado_, lambda t, s=s: (34.0 + 14 * math.sin(2 * math.pi * t / T + (0.8 if s < 0 else 0.8 + math.pi)),
                                                     0.0, 0.0))
    return m


def aterrizar():
    """Al tocar el suelo (0,35 s): se agacha para frenar la caida y se levanta."""
    m = Mov("aterrizar", 0.35, bucle=False)
    m.mover("cadera", (0.0, (0.0, -0.8, 0.0)), (0.08, (0.0, -3.0, -0.3)), (0.35, (0.0, 0.0, 0.0)))
    m.giro("cadera", (0.0, (6.0, 0.0, 0.0)), (0.08, (16.0, 0.0, 0.0)), (0.35, (1.0, 0.0, 0.0)))
    m.giro("pecho", (0.0, (2.0, 0.0, 0.0)), (0.1, (12.0, 0.0, 0.0)), (0.35, (-1.0, 0.0, 0.0)))
    m.giro("cabeza", (0.0, (-4.0, 0.0, 0.0)), (0.1, (-20.0, 0.0, 0.0)), (0.35, (0.0, 0.0, 0.0)))
    for lado_, s in (("d", -1), ("i", 1)):
        m.giro("brazo_" + lado_, (0.0, (-20.0, 0.0, s * 22.0)), (0.1, (-30.0, 0.0, s * 26.0)), (0.35, (-3.0, s * 3.0, s * 5.0)))
        m.giro("antebrazo_" + lado_, (0.0, (-30.0, 0.0, 0.0)), (0.35, (-12.0, 0.0, 0.0)))
    return pies_quietos(m, ancho=2.1)


# ------------------------------------------------------------------ las de los brazos

def sostener(lado_):
    """Con algo en la mano: el brazo un poco hacia delante y el codo doblado (la cosa por delante)."""
    s = -1 if lado_ == "d" else 1
    m = Mov("sostener_" + lado_, 1.0, bucle=False)
    m.giro("brazo_" + lado_, (0, (-14.0, s * -4.0, s * 3.0)))
    m.giro("antebrazo_" + lado_, (0, (-34.0, 0.0, 0.0)))
    m.giro("mano_" + lado_, (0, (0.0, 0.0, 0.0)))
    return m


def golpe():
    """El golpe de siempre (0,3 s, lo que dura el del juego): el brazo derecho arriba y atras y baja en diagonal cruzando el
    cuerpo; el pecho se tuerce con el."""
    m = Mov("golpe", 0.3, bucle=False)
    m.giro("pecho", (0.0, (-3.0, 18.0, 0.0)), (0.09, (-6.0, 26.0, 2.0)), (0.17, (10.0, -24.0, -4.0)), (0.3, (2.0, -6.0, 0.0)))
    m.giro("cintura", (0.0, (0.0, 6.0, 0.0)), (0.17, (4.0, -10.0, 0.0)), (0.3, (0.0, 0.0, 0.0)))
    m.giro("brazo_d", (0.0, (-120.0, 10.0, -30.0)), (0.09, (-150.0, 20.0, -36.0)), (0.17, (-30.0, -40.0, 6.0)),
           (0.3, (-12.0, -16.0, -2.0)))
    m.giro("antebrazo_d", (0.0, (-30.0, 0.0, 0.0)), (0.09, (-60.0, 0.0, 0.0)), (0.17, (-8.0, 0.0, 0.0)), (0.3, (-30.0, 0.0, 0.0)))
    m.giro("brazo_i", (0.0, (-10.0, 0.0, 10.0)), (0.17, (14.0, 0.0, 14.0)), (0.3, (0.0, 0.0, 6.0)))
    m.giro("antebrazo_i", (0.0, (-40.0, 0.0, 0.0)), (0.3, (-20.0, 0.0, 0.0)))
    return m


def arco():
    """Tensando el arco: el brazo izquierdo estirado delante (sujeta el arco) y el derecho tirando de la cuerda hasta la cara."""
    m = Mov("arco", 1.0, bucle=False)
    m.giro("pecho", (0, (0.0, 32.0, 0.0)))
    m.giro("cintura", (0, (0.0, 10.0, 0.0)))
    m.giro("brazo_i", (0, (-88.0, -36.0, 0.0)))
    m.giro("antebrazo_i", (0, (-4.0, 0.0, 0.0)))
    m.giro("brazo_d", (0, (-86.0, 30.0, -10.0)))
    m.giro("antebrazo_d", (0, (-118.0, 0.0, 0.0)))
    m.giro("cabeza", (0, (0.0, -34.0, 0.0)))
    return m


def escudo():
    """Cubriendose con el escudo (en la mano izquierda): el antebrazo delante del pecho, el escudo de cara."""
    m = Mov("escudo", 1.0, bucle=False)
    m.giro("brazo_i", (0, (-46.0, -24.0, -8.0)))
    m.giro("antebrazo_i", (0, (-62.0, 0.0, 0.0)))
    m.giro("pecho", (0, (4.0, -6.0, 0.0)))
    return m


def comer():
    """Comiendo o bebiendo: la mano derecha a la boca, con un vaiven pequeno."""
    T = 0.6
    m = Mov("comer", T)
    m.giro_f("brazo_d", lambda t: (-62.0 + 4 * math.sin(2 * math.pi * t / T), 28.0, -8.0))
    m.giro_f("antebrazo_d", lambda t: (-96.0 - 6 * math.sin(2 * math.pi * t / T), 0.0, 0.0))
    m.giro_f("cabeza", lambda t: (6.0 + 3 * math.sin(2 * math.pi * t / T + 0.5), 0.0, 0.0))
    return m


# ------------------------------------------------------------------ todas

def todas():
    movs = [quieto()]
    movs += [trotar(s, d) for s, d in DIRECCIONES.items()]
    movs.append(correr())
    movs.append(agachado())
    movs += [agachado_andar(s, d) for s, d in DIRECCIONES.items()]
    movs += [saltar(), aire(), caer(), aterrizar(), sentado(), sostener("d"), sostener("i"), golpe(), arco(), escudo(), comer()]
    import espada
    import defensa
    import katana
    import daga
    import mandoble
    import lanza
    import hacha
    import escudo as esc
    movs += espada.todas()
    movs += katana.todas()
    movs += daga.todas()
    movs += mandoble.todas()
    movs += lanza.todas()
    movs += hacha.todas("hacha")
    movs += hacha.todas("maza")
    movs += esc.todas()
    movs += defensa.todas()
    import criticos
    movs += criticos.todas()
    return movs


def muestras(m, esq, fps=FPS):
    n = max(2, int(round(m.largo * fps)) + (0 if m.bucle else 1))
    return [m.pose(k / fps if not m.bucle else k * m.largo / n, esq) for k in range(n)]


def guardar():
    esq = C.esqueleto_jugador()
    nombres = [h.nombre for h in esq.huesos]
    clips = {}
    for m in todas():
        q, p = [], []
        usados = set()
        poses = muestras(m, esq)
        for pose in poses:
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
        import espada
        import defensa
        import katana
        import daga
        import mandoble
        import lanza
        import hacha
        import escudo as esc
        import criticos
        datos = (espada.COMBATE.get(m.nombre) or katana.COMBATE.get(m.nombre) or daga.COMBATE.get(m.nombre)
                 or mandoble.COMBATE.get(m.nombre) or lanza.COMBATE.get(m.nombre) or hacha.COMBATE.get(m.nombre)
                 or esc.COMBATE.get(m.nombre) or defensa.COMBATE.get(m.nombre) or criticos.COMBATE.get(m.nombre))
        if datos:
            c["combate"] = {k: [round(x, 3) for x in v] for k, v in datos.items()}
        clips[m.nombre] = c
    d = {"formato": 1, "fps": FPS, "huesos": nombres, "clips": clips}
    ruta = os.path.join(C.ASSETS, "animaciones", "jugador.json")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    print("animaciones del jugador: %d (%d KB) -> %s" % (len(clips), os.path.getsize(ruta) // 1024, os.path.relpath(ruta, C.RAIZ)))


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        import vista_cuerpo
        vista_cuerpo.vistas(sys.argv[sys.argv.index("--vistas") + 1], todas())
    else:
        guardar()
