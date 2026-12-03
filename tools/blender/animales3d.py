"""Los animales de la Ciudad Portuaria (parte 11h; el formulario de 40 del 2-12-2026: "gaviotas, jabalies y aguilas", "de
verdad y que se puedan cazar", "solo en esa region"; "hazlo en Blender pero basandose en el Minecraft, no ultra realista").

Cada animal es un modelo de cubos al estilo de Minecraft con su esqueleto: huesos (con su pivote) y cubos colgados de ellos,
con la textura desplegada en caja como los del juego (`texOffs`), y sus animaciones (claves de giro y de posicion de cada
hueso). Se arma en Blender (un Armature con un hueso por pieza, todos alineados con los ejes —asi el giro de cada hueso es
el de la pieza—, los cubos colgados de sus huesos y una accion por animacion, con curvas Bezier), se revisa alli con vistas y
de alli sale lo que usa el juego: las curvas de Blender se muestrean a 20 por segundo (un tick) y se escriben en
`assets/darkcraft/animales/<animal>.json` (en los ejes del juego: lo lee `client/fauna/ModeloAnimal`).

Ejes: aqui, los de Blender en pixeles (1/16 de bloque): x hacia la izquierda del animal, y hacia atras (mira a -y), z arriba.
En el juego (los de los modelos de Minecraft): x = x, y = 24 - z (hacia abajo), z = y. Los giros de Blender van en modo XZY
(primero x, luego z, luego y): asi en el juego son (xRot, yRot, zRot) = (ex, -ez, ey), que el juego aplica en orden ZYX.

    python3 tools/blender/animales3d.py --texturas                 # textures/entity/<animal>.png
    python3 tools/blender/animales3d.py --blender gaviota URL      # el codigo que arma el animal en Blender (el MCP)
    python3 tools/blender/animales3d.py --exportar gaviota         # el codigo que lo saca de Blender (imprime JSON)
    python3 tools/blender/animales3d.py --importar gaviota F.json  # lo de Blender -> assets/darkcraft/animales/gaviota.json
"""
import json
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")
PX = 2          # pixeles de la textura por pixel del modelo
FPS = 20        # las animaciones, a un tick por fotograma


# ------------------------------------------------------------------ el modelo

class Cubo:
    def __init__(self, origen, tam, pinta, nombre=""):
        self.origen = tuple(float(v) for v in origen)      # relativo al pivote del hueso (ejes de Blender)
        self.tam = tuple(float(v) for v in tam)            # (dx, dy, dz)
        self.pinta = pinta                                 # la clave del pintor
        self.nombre = nombre
        self.uv = (0, 0)

    # el tamano en los ejes del juego: ancho (x), alto (y) y fondo (z)
    @property
    def w(self):
        return self.tam[0]

    @property
    def h(self):
        return self.tam[2]

    @property
    def d(self):
        return self.tam[1]

    def region(self):
        return 2 * (self.w + self.d), self.d + self.h


class Hueso:
    def __init__(self, nombre, padre, pivote, cubos=()):
        self.nombre = nombre
        self.padre = padre
        self.pivote = tuple(float(v) for v in pivote)      # absoluto (ejes de Blender, pixeles)
        self.cubos = list(cubos)


class Anim:
    """Una animacion: largo (s), si se repite, y por hueso sus claves: {"rot": [(fotograma, (ex, ey, ez))],
    "pos": [(fotograma, (x, y, z))], "esc": [(fotograma, (sx, sy, sz))]} (grados XZY, pixeles y escalas, ejes de Blender)."""

    def __init__(self, largo, bucle=True):
        self.largo = largo
        self.bucle = bucle
        self.canales = {}

    def rot(self, hueso, *claves):
        self.canales.setdefault(hueso, {})["rot"] = [(int(f), tuple(float(v) for v in e)) for f, e in claves]
        return self

    def pos(self, hueso, *claves):
        self.canales.setdefault(hueso, {})["pos"] = [(int(f), tuple(float(v) for v in e)) for f, e in claves]
        return self

    def esc(self, hueso, *claves):
        """La escala de la pieza (sus ejes, ejes de Blender; 1 = como es)."""
        self.canales.setdefault(hueso, {})["esc"] = [(int(f), tuple(float(v) for v in e)) for f, e in claves]
        return self


class Modelo:
    def __init__(self, nombre, tex, huesos, anims):
        self.nombre = nombre
        self.tex = tex                                     # (ancho, alto) en pixeles del modelo
        self.huesos = huesos
        self.anims = anims
        self.empaquetar()

    def cubos(self):
        for h in self.huesos:
            for c in h.cubos:
                yield h, c

    def empaquetar(self):
        """Las regiones de la textura de cada cubo, en estantes (cada una en un sitio entero, como pide texOffs)."""
        regs = sorted(((c.region(), h, c) for h, c in self.cubos()), key=lambda t: -t[0][1])
        x = y = alto = 0
        W, H = self.tex
        for (rw, rh), h, c in regs:
            rw_, rh_ = int(math.ceil(rw)), int(math.ceil(rh))
            if x + rw_ > W:
                x, y, alto = 0, y + alto, 0
            c.uv = (x, y)
            x += rw_
            alto = max(alto, rh_)
            if y + rh_ > H:
                raise ValueError(f"{self.nombre}: la textura de {W} x {H} no basta ({h.nombre})")

    def hueso(self, n):
        for h in self.huesos:
            if h.nombre == n:
                return h
        raise KeyError(n)


def H(nombre, padre, pivote, *cubos):
    return Hueso(nombre, padre, pivote, cubos)


def C(origen, tam, pinta, nombre=""):
    return Cubo(origen, tam, pinta, nombre)


def espejo(v):
    """Una clave de giro del lado izquierdo para el derecho (en el plano x = 0): ex igual, ey y ez al reves."""
    return (v[0], -v[1], -v[2])


def lados(anim, izq, der, claves, fn=espejo):
    anim.rot(izq, *claves)
    anim.rot(der, *[(f, fn(v)) for f, v in claves])


# ------------------------------------------------------------------ la gaviota

def gaviota():
    hs = [
        H("raiz", None, (0, 0, 0)),
        H("cuerpo", "raiz", (0, 0, 5), C((-2.5, -4.5, -2), (5, 10, 4.5), "g_cuerpo")),
        H("cabeza", "cuerpo", (0, -4, 7), C((-1.5, -3.5, -0.5), (3, 3.5, 3), "g_cabeza")),
        H("pico", "cabeza", (0, -7.5, 8), C((-0.5, -2.5, -0.5), (1, 2.5, 1), "g_pico")),
        H("pico_bajo", "cabeza", (0, -7.5, 7.5), C((-0.5, -2, -0.5), (1, 2, 0.5), "g_pico_bajo")),
        H("cola", "cuerpo", (0, 5.5, 6.5), C((-2, 0, -0.5), (4, 3, 1), "g_cola")),
        H("ala_izq", "cuerpo", (2.5, -2.5, 7), C((0, -1, -0.5), (5, 5, 1), "g_ala")),
        H("punta_izq", "ala_izq", (7.5, -2.5, 7), C((0, -1, -0.5), (6, 4, 1), "g_punta")),
        H("ala_der", "cuerpo", (-2.5, -2.5, 7), C((-5, -1, -0.5), (5, 5, 1), "g_ala")),
        H("punta_der", "ala_der", (-7.5, -2.5, 7), C((-6, -1, -0.5), (6, 4, 1), "g_punta_d")),
        H("pata_izq", "cuerpo", (1.2, 1, 3), C((-0.5, -0.5, -3), (1, 1, 3), "g_pata"), C((-1, -2, -3), (2, 2.5, 0), "g_pie")),
        H("pata_der", "cuerpo", (-1.2, 1, 3), C((-0.5, -0.5, -3), (1, 1, 3), "g_pata"), C((-1, -2, -3), (2, 2.5, 0), "g_pie")),
    ]
    PLEGADA = (-90, 0, 90)          # el ala recogida contra el costado (la punta hacia atras)
    A = {}
    # el vuelo: aletazos de 0,8 s (arriba al empezar, abajo a la mitad), la punta con retraso, el cuerpo sube y baja
    a = Anim(0.8)
    lados(a, "ala_izq", "ala_der", [(0, (0, -32, 0)), (8, (0, 36, 0)), (16, (0, -32, 0))])
    lados(a, "punta_izq", "punta_der", [(0, (0, -6, 0)), (4, (0, -24, 0)), (12, (0, 22, 0)), (16, (0, -6, 0))])
    a.pos("cuerpo", (0, (0, 0, -0.5)), (8, (0, 0, 0.6)), (16, (0, 0, -0.5)))
    a.rot("pata_izq", (0, (70, 0, 0)), (16, (70, 0, 0)))
    a.rot("pata_der", (0, (70, 0, 0)), (16, (70, 0, 0)))
    a.rot("cola", (0, (6, 0, 0)), (8, (2, 0, 0)), (16, (6, 0, 0)))
    a.rot("cabeza", (0, (-4, 0, 0)), (8, (2, 0, 0)), (16, (-4, 0, 0)))
    A["vuelo"] = a
    # el planeo: las alas abiertas, el cuerpo se ladea poco a poco y la cabeza mira a los lados
    a = Anim(2.4)
    lados(a, "ala_izq", "ala_der", [(0, (0, -5, 0)), (24, (0, 4, 0)), (48, (0, -5, 0))])
    lados(a, "punta_izq", "punta_der", [(0, (0, -8, 0)), (24, (0, 3, 0)), (48, (0, -8, 0))])
    a.rot("cuerpo", (0, (0, -6, 0)), (24, (0, 6, 0)), (48, (0, -6, 0)))
    a.rot("cabeza", (0, (0, 0, -12)), (24, (0, 0, 12)), (48, (0, 0, -12)))
    a.rot("cola", (0, (4, -6, 0)), (24, (4, 6, 0)), (48, (4, -6, 0)))
    a.rot("pata_izq", (0, (70, 0, 0)), (48, (70, 0, 0)))
    a.rot("pata_der", (0, (70, 0, 0)), (48, (70, 0, 0)))
    A["planeo"] = a
    # posada: las alas recogidas, mira a un lado y a otro, respira y mueve la cola
    a = Anim(4.0)
    lados(a, "ala_izq", "ala_der", [(0, PLEGADA), (40, (-88, 0, 88)), (80, PLEGADA)])
    a.rot("cabeza", (0, (0, 0, 0)), (14, (0, 0, 28)), (30, (0, 0, 28)), (44, (-6, 0, -24)), (62, (-6, 0, -24)), (80, (0, 0, 0)))
    a.pos("cuerpo", (0, (0, 0, 0)), (40, (0, 0, 0.18)), (80, (0, 0, 0)))
    a.rot("cola", (0, (0, 0, 0)), (40, (7, 0, 0)), (80, (0, 0, 0)))
    A["posado"] = a
    # andando: las patas una y otra, el cuerpo se bambolea y la cabeza va y viene como la de las palomas
    a = Anim(0.6)
    lados(a, "ala_izq", "ala_der", [(0, PLEGADA), (12, PLEGADA)])
    a.rot("pata_izq", (0, (28, 0, 0)), (6, (-28, 0, 0)), (12, (28, 0, 0)))
    a.rot("pata_der", (0, (-28, 0, 0)), (6, (28, 0, 0)), (12, (-28, 0, 0)))
    a.rot("cuerpo", (0, (0, 5, 0)), (6, (0, -5, 0)), (12, (0, 5, 0)))
    a.pos("cabeza", (0, (0, -0.6, 0)), (3, (0, 0.6, 0)), (6, (0, -0.6, 0)), (9, (0, 0.6, 0)), (12, (0, -0.6, 0)))
    A["andar"] = a
    # el graznido: la cabeza arriba y el pico que se abre tres veces (se suma a lo que este haciendo)
    a = Anim(1.2, bucle=False)
    a.rot("cabeza", (0, (0, 0, 0)), (4, (-38, 0, 0)), (18, (-34, 0, 0)), (24, (0, 0, 0)))
    a.rot("pico_bajo", (0, (0, 0, 0)), (4, (28, 0, 0)), (7, (6, 0, 0)), (10, (30, 0, 0)), (13, (6, 0, 0)), (16, (30, 0, 0)),
          (20, (0, 0, 0)), (24, (0, 0, 0)))
    A["graznido"] = a
    # el picoteo: la cabeza abajo dos veces
    a = Anim(0.8, bucle=False)
    a.rot("cabeza", (0, (0, 0, 0)), (4, (48, 0, 0)), (6, (30, 0, 0)), (9, (50, 0, 0)), (16, (0, 0, 0)))
    A["picoteo"] = a
    return Modelo("gaviota", (64, 32), hs, A)


# ------------------------------------------------------------------ el aguila

def aguila():
    hs = [
        H("raiz", None, (0, 0, 0)),
        H("cuerpo", "raiz", (0, 0, 8), C((-3, -6, -3), (6, 13, 6), "a_cuerpo")),
        H("cabeza", "cuerpo", (0, -6, 10.5), C((-2.5, -5, -1.5), (5, 5, 5), "a_cabeza")),
        H("pico", "cabeza", (0, -11, 12), C((-1, -2.5, -1), (2, 2.5, 2), "a_pico"), C((-0.5, -3, -2), (1, 1, 1.5), "a_gancho")),
        H("pico_bajo", "cabeza", (0, -11, 11), C((-0.75, -2, -0.5), (1.5, 2, 0.5), "a_pico_bajo")),
        H("cola", "cuerpo", (0, 7, 9.5), C((-3.5, 0, -0.5), (7, 7, 1), "a_cola")),
        H("ala_izq", "cuerpo", (3, -3, 10.5), C((0, -1.5, -0.75), (8, 8, 1.5), "a_ala")),
        H("punta_izq", "ala_izq", (11, -3, 10.5), C((0, -1.5, -0.5), (9, 7, 1), "a_punta"),
          C((9, -1.5, -0.4), (3, 1.5, 0.8), "a_dedo"), C((9, 0.75, -0.4), (2.5, 1.5, 0.8), "a_dedo"),
          C((9, 3, -0.4), (2, 1.5, 0.8), "a_dedo")),
        H("ala_der", "cuerpo", (-3, -3, 10.5), C((-8, -1.5, -0.75), (8, 8, 1.5), "a_ala")),
        H("punta_der", "ala_der", (-11, -3, 10.5), C((-9, -1.5, -0.5), (9, 7, 1), "a_punta_d"),
          C((-12, -1.5, -0.4), (3, 1.5, 0.8), "a_dedo"), C((-11.5, 0.75, -0.4), (2.5, 1.5, 0.8), "a_dedo"),
          C((-11, 3, -0.4), (2, 1.5, 0.8), "a_dedo")),
        H("pata_izq", "cuerpo", (1.5, 2, 5.5), C((-1, -1, -4), (2, 2, 4), "a_calzon"), C((-0.5, -0.5, -5.5), (1, 1, 1.5), "a_tarso"),
          C((-1.5, -2.5, -5.5), (3, 3.5, 0), "a_garras")),
        H("pata_der", "cuerpo", (-1.5, 2, 5.5), C((-1, -1, -4), (2, 2, 4), "a_calzon"), C((-0.5, -0.5, -5.5), (1, 1, 1.5), "a_tarso"),
          C((-1.5, -2.5, -5.5), (3, 3.5, 0), "a_garras")),
    ]
    PLEGADA = (-90, 0, 90)
    A = {}
    # el vuelo: aletazos lentos y hondos (1,2 s)
    a = Anim(1.2)
    lados(a, "ala_izq", "ala_der", [(0, (0, -30, 0)), (12, (0, 34, 0)), (24, (0, -30, 0))])
    lados(a, "punta_izq", "punta_der", [(0, (0, -4, 0)), (6, (0, -22, 0)), (18, (0, 24, 0)), (24, (0, -4, 0))])
    a.pos("cuerpo", (0, (0, 0, -0.6)), (12, (0, 0, 0.7)), (24, (0, 0, -0.6)))
    a.rot("pata_izq", (0, (75, 0, 0)), (24, (75, 0, 0)))
    a.rot("pata_der", (0, (75, 0, 0)), (24, (75, 0, 0)))
    a.rot("cola", (0, (4, 0, 0)), (12, (-2, 0, 0)), (24, (4, 0, 0)))
    A["vuelo"] = a
    # el planeo: las alas en V abierta, los dedos que se mueven, el cuerpo que se mece un poco, la cabeza que mira a un lado y a
    # otro y la cola que gobierna (lo ladeado en los giros lo pone el juego segun lo que gira: client/fauna/RenderAve)
    a = Anim(3.0)
    lados(a, "ala_izq", "ala_der", [(0, (0, -9, 0)), (30, (0, -5, 0)), (60, (0, -9, 0))])
    lados(a, "punta_izq", "punta_der", [(0, (0, -7, 0)), (20, (0, -2, 0)), (40, (0, -9, 0)), (60, (0, -7, 0))])
    a.rot("cuerpo", (0, (0, -3, 0)), (30, (0, 3, 0)), (60, (0, -3, 0)))
    a.rot("cabeza", (0, (6, 0, -12)), (15, (6, 0, -12)), (30, (6, 0, 10)), (45, (6, 0, 10)), (60, (6, 0, -12)))
    a.rot("cola", (0, (0, -6, 0)), (30, (0, 6, 0)), (60, (0, -6, 0)))
    a.rot("pata_izq", (0, (75, 0, 0)), (60, (75, 0, 0)))
    a.rot("pata_der", (0, (75, 0, 0)), (60, (75, 0, 0)))
    A["planeo"] = a
    # el picado: las alas medio recogidas hacia atras, la cabeza al frente y las garras por delante al final
    a = Anim(0.6)
    lados(a, "ala_izq", "ala_der", [(0, (-8, -38, 55)), (6, (-8, -42, 58)), (12, (-8, -38, 55))])
    lados(a, "punta_izq", "punta_der", [(0, (0, 30, 40)), (12, (0, 30, 40))])
    a.rot("cuerpo", (0, (18, 0, 0)), (12, (18, 0, 0)))
    a.rot("cabeza", (0, (-14, 0, 0)), (12, (-14, 0, 0)))
    a.rot("pata_izq", (0, (-40, 0, 0)), (12, (-40, 0, 0)))
    a.rot("pata_der", (0, (-40, 0, 0)), (12, (-40, 0, 0)))
    A["picado"] = a
    # posada: las alas recogidas, mira alrededor y a veces se sacude
    a = Anim(5.0)
    lados(a, "ala_izq", "ala_der", [(0, PLEGADA), (60, PLEGADA), (66, (-80, -6, 80)), (72, PLEGADA), (100, PLEGADA)])
    # la mano recogida bajo el brazo: mas corta a lo largo (asi las primarias llegan a la punta de la cola y no la pasan)
    for p in ("punta_izq", "punta_der"):
        a.esc(p, (0, (0.5, 1, 1)), (100, (0.5, 1, 1)))
    a.rot("cabeza", (0, (0, 0, 0)), (16, (0, 0, 34)), (36, (0, 0, 34)), (52, (-4, 0, -30)), (78, (-4, 0, -30)), (100, (0, 0, 0)))
    a.rot("cuerpo", (0, (-4, 0, 0)), (60, (-4, 0, 0)), (64, (-4, 6, 0)), (68, (-4, -6, 0)), (72, (-4, 0, 0)), (100, (-4, 0, 0)))
    a.rot("cola", (0, (-6, 0, 0)), (50, (-2, 0, 0)), (100, (-6, 0, 0)))
    A["posado"] = a
    # el grito: la cabeza arriba y el pico que se abre (se suma)
    a = Anim(1.0, bucle=False)
    a.rot("cabeza", (0, (0, 0, 0)), (4, (-26, 0, 0)), (16, (-22, 0, 0)), (20, (0, 0, 0)))
    a.rot("pico_bajo", (0, (0, 0, 0)), (4, (30, 0, 0)), (9, (10, 0, 0)), (12, (32, 0, 0)), (17, (0, 0, 0)), (20, (0, 0, 0)))
    A["grito"] = a
    # las garras: las patas adelante de golpe y un aletazo hacia atras (se suma)
    a = Anim(0.6, bucle=False)
    a.rot("pata_izq", (0, (0, 0, 0)), (3, (-115, 0, 0)), (8, (-100, 0, 0)), (12, (0, 0, 0)))
    a.rot("pata_der", (0, (0, 0, 0)), (3, (-115, 0, 0)), (8, (-100, 0, 0)), (12, (0, 0, 0)))
    lados(a, "ala_izq", "ala_der", [(0, (0, 0, 0)), (3, (0, -20, -25)), (8, (0, 15, -10)), (12, (0, 0, 0))])
    A["garras"] = a
    return Modelo("aguila", (128, 64), hs, A)


# ------------------------------------------------------------------ el jabali

def jabali(colmillos=True):
    hs = [
        H("raiz", None, (0, 0, 0)),
        H("cuerpo", "raiz", (0, 0, 13), C((-5, -9, -5), (10, 18, 10), "j_cuerpo")),
        H("crin", "cuerpo", (0, -5, 18), C((-2, -4, -0.5), (4, 11, 2.5), "j_crin")),
        H("cabeza", "cuerpo", (0, -9, 15), C((-3.5, -7, -6), (7, 7, 8), "j_cabeza")),
        H("hocico", "cabeza", (0, -16, 11), C((-2.5, -4, -2), (5, 4, 4), "j_hocico"), C((-2, -4.5, -1.5), (4, 0.5, 3), "j_jeta")),
        H("oreja_izq", "cabeza", (2.5, -10.5, 17), C((-1, -0.5, 0), (2, 1, 3), "j_oreja")),
        H("oreja_der", "cabeza", (-2.5, -10.5, 17), C((-1, -0.5, 0), (2, 1, 3), "j_oreja")),
        H("cola", "cuerpo", (0, 9, 16.5), C((-0.5, 0, -5), (1, 1, 5), "j_cola"), C((-1, -0.5, -6.5), (2, 2, 2), "j_borla")),
        H("pata_di", "cuerpo", (3, -6, 8), C((-1.5, -1.5, -8), (3, 3, 8), "j_pata")),
        H("pata_dd", "cuerpo", (-3, -6, 8), C((-1.5, -1.5, -8), (3, 3, 8), "j_pata")),
        H("pata_ti", "cuerpo", (3, 6, 8), C((-2, -2, -2), (4, 4.5, 5), "j_muslo"), C((-1.5, -1, -8), (3, 3, 6), "j_pata")),
        H("pata_td", "cuerpo", (-3, 6, 8), C((-2, -2, -2), (4, 4.5, 5), "j_muslo"), C((-1.5, -1, -8), (3, 3, 6), "j_pata")),
    ]
    if colmillos:
        hs.insert(5, H("colmillo_izq", "hocico", (2.5, -19, 11), C((-0.5, -0.5, -0.5), (1, 1, 3), "j_colmillo"),
                       C((-0.5, 0.2, 2), (1, 1, 1.5), "j_colmillo")))
        hs.insert(6, H("colmillo_der", "hocico", (-2.5, -19, 11), C((-0.5, -0.5, -0.5), (1, 1, 3), "j_colmillo"),
                       C((-0.5, 0.2, 2), (1, 1, 1.5), "j_colmillo")))
    A = {}
    # al paso: las patas en diagonal (la delantera izquierda con la trasera derecha), el cuerpo sube y baja y la cabeza cabecea
    a = Anim(1.0)
    a.rot("pata_di", (0, (26, 0, 0)), (10, (-26, 0, 0)), (20, (26, 0, 0)))
    a.rot("pata_td", (0, (26, 0, 0)), (10, (-26, 0, 0)), (20, (26, 0, 0)))
    a.rot("pata_dd", (0, (-26, 0, 0)), (10, (26, 0, 0)), (20, (-26, 0, 0)))
    a.rot("pata_ti", (0, (-26, 0, 0)), (10, (26, 0, 0)), (20, (-26, 0, 0)))
    a.pos("cuerpo", (0, (0, 0, 0)), (5, (0, 0, 0.5)), (10, (0, 0, 0)), (15, (0, 0, 0.5)), (20, (0, 0, 0)))
    a.rot("cabeza", (0, (3, 0, 0)), (5, (-3, 0, 0)), (10, (3, 0, 0)), (15, (-3, 0, 0)), (20, (3, 0, 0)))
    a.rot("cola", (0, (0, 0, 14)), (10, (0, 0, -14)), (20, (0, 0, 14)))
    A["andar"] = a
    # a la carrera (la carga): galope, las dos de delante juntas y las de atras juntas, la cabeza baja
    a = Anim(0.5)
    a.rot("pata_di", (0, (45, 0, 0)), (5, (-45, 0, 0)), (10, (45, 0, 0)))
    a.rot("pata_dd", (0, (40, 0, 0)), (5, (-50, 0, 0)), (10, (40, 0, 0)))
    a.rot("pata_ti", (0, (-45, 0, 0)), (5, (45, 0, 0)), (10, (-45, 0, 0)))
    a.rot("pata_td", (0, (-50, 0, 0)), (5, (40, 0, 0)), (10, (-50, 0, 0)))
    a.rot("cuerpo", (0, (-4, 0, 0)), (5, (4, 0, 0)), (10, (-4, 0, 0)))
    a.pos("cuerpo", (0, (0, 0, 0.2)), (3, (0, 0, 1.0)), (5, (0, 0, 0.2)), (8, (0, 0, 1.0)), (10, (0, 0, 0.2)))
    a.rot("cabeza", (0, (14, 0, 0)), (5, (8, 0, 0)), (10, (14, 0, 0)))
    a.rot("cola", (0, (-60, 0, 0)), (10, (-60, 0, 0)))
    A["correr"] = a
    # parado: olfatea (el hocico tiembla), mueve las orejas y la cola
    a = Anim(3.0)
    a.pos("hocico", (0, (0, 0, 0)), (3, (0, -0.35, 0)), (6, (0, 0, 0)), (9, (0, -0.35, 0)), (12, (0, 0, 0)), (60, (0, 0, 0)))
    a.rot("cabeza", (0, (0, 0, 0)), (20, (6, 0, 10)), (34, (6, 0, 10)), (48, (2, 0, -8)), (60, (0, 0, 0)))
    a.rot("oreja_izq", (0, (0, 0, 0)), (22, (0, 0, 0)), (24, (0, -25, 0)), (27, (0, 0, 0)), (60, (0, 0, 0)))
    a.rot("oreja_der", (0, (0, 0, 0)), (40, (0, 0, 0)), (42, (0, 25, 0)), (45, (0, 0, 0)), (60, (0, 0, 0)))
    a.rot("cola", (0, (0, 0, 0)), (8, (0, 0, 26)), (14, (0, 0, -22)), (20, (0, 0, 0)), (60, (0, 0, 0)))
    A["olfatear"] = a
    # hozando: la cabeza abajo y el hocico que empuja la tierra
    a = Anim(2.0)
    a.rot("cabeza", (0, (34, 0, 0)), (10, (38, 0, 4)), (20, (34, 0, 0)), (30, (38, 0, -4)), (40, (34, 0, 0)))
    a.rot("hocico", (0, (0, 0, 0)), (3, (-14, 0, 0)), (6, (6, 0, 0)), (9, (-14, 0, 0)), (12, (6, 0, 0)), (16, (-10, 0, 0)),
          (20, (0, 0, 0)), (23, (-14, 0, 0)), (26, (6, 0, 0)), (30, (-12, 0, 0)), (34, (6, 0, 0)), (40, (0, 0, 0)))
    a.rot("cuerpo", (0, (4, 0, 0)), (40, (4, 0, 0)))
    A["hozar"] = a
    # la embestida: la cabeza baja y sube de golpe (los colmillos por delante)
    a = Anim(0.6, bucle=False)
    a.rot("cabeza", (0, (0, 0, 0)), (4, (30, 0, 0)), (7, (-28, 0, 0)), (12, (0, 0, 0)))
    a.pos("cuerpo", (0, (0, 0, 0)), (4, (0, 1.5, 0)), (7, (0, -2.5, 0)), (12, (0, 0, 0)))
    A["embestida"] = a
    return Modelo("jabali", (128, 64), hs, A)


MODELOS = {"gaviota": gaviota, "aguila": aguila, "jabali": jabali}


# ------------------------------------------------------------------ las texturas

def _ruido(semilla, w, h):
    r = np.random.default_rng(semilla)
    return r.random((h, w))


def caras(c):
    """Las seis caras de la region del cubo en la textura (en pixeles de la textura): nombre -> (x0, y0, x1, y1), y como van
    sus ejes: {"s": de que a que va la u, "t": de que a que va la v} (ver ModelPart.Cube)."""
    u, v = c.uv
    w, h, d = c.w, c.h, c.d
    k = PX
    r = {
        "arriba": (u + d, v, u + d + w, v + d),          # minY: u de der a izq del animal (x creciente), v de atras a delante
        "abajo": (u + d + w, v, u + d + 2 * w, v + d),
        "der": (u, v + d, u + d, v + d + h),             # minX (su derecha): u de atras a delante
        "frente": (u + d, v + d, u + d + w, v + d + h),  # minZ (delante): u de su derecha a su izquierda
        "izq": (u + d + w, v + d, u + 2 * d + w, v + d + h),   # maxX: u de delante a atras
        "atras": (u + 2 * d + w, v + d, u + 2 * d + 2 * w, v + d + h),
    }
    return {n: tuple(int(round(t * k)) for t in q) for n, q in r.items()}


def pintar(modelo, pintores, semilla=7):
    W, Hh = modelo.tex
    img = np.zeros((Hh * PX, W * PX, 4), np.float32)
    rng = np.random.default_rng(semilla)
    for h, c in modelo.cubos():
        p = pintores[c.pinta]
        for nombre, (x0, y0, x1, y1) in caras(c).items():
            if x1 <= x0 or y1 <= y0:
                continue
            ww, hh = x1 - x0, y1 - y0
            ys, xs = np.mgrid[0:hh, 0:ww]
            s = (xs + 0.5) / ww
            t = (ys + 0.5) / hh
            col = p(nombre, s, t, ww, hh, rng)
            img[y0:y1, x0:x1] = col
    return np.clip(img, 0, 1)


def _rgb(hexa, a=1.0):
    hexa = hexa.lstrip("#")
    return np.array([int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [a], np.float32)


def _llano(col, var=0.06, grano=None):
    """Un color con un poco de grano."""
    base = _rgb(col)

    def f(nombre, s, t, ww, hh, rng):
        n = rng.random(s.shape)
        out = np.empty(s.shape + (4,), np.float32)
        k = 1 + var * (n - 0.5) * 2
        out[..., :3] = base[:3] * k[..., None]
        out[..., 3] = 1
        return out
    return f


def _mezcla(a, b, m):
    return a * (1 - m[..., None]) + b * m[..., None]


def pintores_gaviota():
    blanco, gris, gris_os, negro = _rgb("#eceae4"), _rgb("#9ba5ad"), _rgb("#7d8790"), _rgb("#1d1d20")
    amarillo, rojo, pata_c = _rgb("#e9c23b"), _rgb("#c3321f"), _rgb("#dcbb3c")

    def plumas(base, s, t, rng, fuerza=0.07):
        n = rng.random(s.shape)
        out = np.empty(s.shape + (4,), np.float32)
        out[...] = base
        out[..., :3] *= (1 + fuerza * (n - 0.5) * 2)[..., None]
        return out

    def cuerpo(nombre, s, t, ww, hh, rng):
        if nombre == "arriba":
            out = plumas(gris, s, t, rng)
        elif nombre in ("der", "izq"):
            # el lomo gris arriba, el pecho y el vientre blancos
            out = plumas(blanco, s, t, rng, 0.05)
            m = (t < 0.3).astype(np.float32)
            out = _mezcla(out, plumas(gris, s, t, rng), m)
        else:
            out = plumas(blanco, s, t, rng, 0.05)
        return out

    def cabeza(nombre, s, t, ww, hh, rng):
        out = plumas(blanco, s, t, rng, 0.04)
        if nombre in ("der", "izq"):
            # el ojo: amarillo palido con la pupila negra y el anillo rojo, hacia delante y arriba
            sx = s if nombre == "izq" else 1 - s       # 0 delante
            ojo = (np.abs(sx - 0.34) < 0.17) & (np.abs(t - 0.38) < 0.17)
            pupila = (np.abs(sx - 0.34) < 0.09) & (np.abs(t - 0.38) < 0.09)
            out[ojo] = _rgb("#e8d36a")
            out[pupila] = negro
            anillo = ((np.abs(sx - 0.34) < 0.24) & (np.abs(t - 0.38) < 0.24)) & ~ojo
            out[anillo] = _mezcla(out[anillo][None], rojo[None], np.full((1, anillo.sum()), 0.35, np.float32))[0]
        return out

    def pico(nombre, s, t, ww, hh, rng):
        out = plumas(amarillo, s, t, rng, 0.05)
        return out

    def pico_bajo(nombre, s, t, ww, hh, rng):
        out = plumas(amarillo, s, t, rng, 0.05)
        # la mancha roja cerca de la punta
        if nombre in ("der", "izq", "abajo", "frente"):
            sx = s if nombre == "izq" else (1 - s if nombre == "der" else t)
            m = sx < 0.45 if nombre in ("der", "izq") else np.ones_like(s, bool)
            out[m] = _mezcla(out[m][None], rojo[None], np.full((1, m.sum()), 0.85, np.float32))[0]
        return out

    def cola(nombre, s, t, ww, hh, rng):
        out = plumas(blanco, s, t, rng, 0.05)
        return out

    def ala(nombre, s, t, ww, hh, rng):
        if nombre == "abajo":
            out = plumas(_rgb("#dfe1e0"), s, t, rng, 0.05)
        else:
            out = plumas(gris, s, t, rng, 0.06)
            # el borde de atras del ala, blanco (las secundarias)
            if nombre == "arriba":
                out[t < 0.18] = _mezcla(out[t < 0.18][None], blanco[None], np.full((1, (t < 0.18).sum()), 0.8, np.float32))[0]
        return out

    def punta(izquierda):
        def f(nombre, s, t, ww, hh, rng):
            out = plumas(gris, s, t, rng, 0.06)
            # la punta negra con dos manchas blancas (los espejos)
            if nombre in ("arriba", "abajo"):
                sx = s if izquierda else 1 - s           # 0 junto al ala, 1 en la punta
                negra = sx > 0.42
                out[negra] = plumas(negro, s, t, rng, 0.08)[negra]
                espejo = (np.abs(sx - 0.82) < 0.08) & (np.abs(t - 0.4) < 0.16)
                out[espejo] = blanco
                out[(t < 0.14) & ~negra] = blanco
            elif nombre in ("frente", "atras", "izq", "der"):
                out[...] = plumas(negro if nombre in ("izq", "der") else gris_os, s, t, rng, 0.08)
            return out
        return f

    def pata(nombre, s, t, ww, hh, rng):
        return plumas(pata_c, s, t, rng, 0.06)

    def pie(nombre, s, t, ww, hh, rng):
        out = plumas(pata_c, s, t, rng, 0.06)
        if nombre in ("arriba", "abajo"):
            # los tres dedos (lo de en medio, transparente)
            hueco = (t < 0.75) & (((s > 0.22) & (s < 0.4)) | ((s > 0.6) & (s < 0.78)))
            out[hueco, 3] = 0
        return out

    return dict(g_cuerpo=cuerpo, g_cabeza=cabeza, g_pico=pico, g_pico_bajo=pico_bajo, g_cola=cola, g_ala=ala,
                g_punta=punta(True), g_punta_d=punta(False), g_pata=pata, g_pie=pie)


def pintores_aguila():
    marron, oscuro, claro, dorado = _rgb("#4b3424"), _rgb("#2d1f15"), _rgb("#6e4f33"), _rgb("#c8963c")
    amarillo, gris = _rgb("#e2b443"), _rgb("#3b3b3d")

    def plumas(base, s, t, rng, fuerza=0.1, filas=0):
        n = rng.random(s.shape)
        out = np.empty(s.shape + (4,), np.float32)
        out[...] = base
        k = 1 + fuerza * (n - 0.5) * 2
        if filas:
            # filas de plumas: el borde de cada una algo mas claro
            k *= 1 + 0.12 * (np.mod(t * filas, 1.0) > 0.7)
        out[..., :3] *= k[..., None]
        return out

    def cuerpo(nombre, s, t, ww, hh, rng):
        out = plumas(marron, s, t, rng, 0.1, filas=6)
        if nombre == "arriba":
            # la nuca dorada sigue un poco por los hombros
            m = (t > 0.8).astype(np.float32) * 0.5
            out = _mezcla(out, plumas(dorado, s, t, rng, 0.1), m)
        return out

    def cabeza(nombre, s, t, ww, hh, rng):
        out = plumas(marron, s, t, rng, 0.08)
        # la nuca y la coronilla doradas
        if nombre in ("arriba", "atras"):
            out = plumas(dorado, s, t, rng, 0.12)
        elif nombre in ("der", "izq"):
            sx = s if nombre == "izq" else 1 - s
            out = _mezcla(out, plumas(dorado, s, t, rng, 0.12), np.clip((sx - 0.4) * 2.5, 0, 1) * (t < 0.6))
            # el ojo bajo la ceja
            ojo = (np.abs(sx - 0.22) < 0.12) & (np.abs(t - 0.42) < 0.12)
            out[ojo] = _rgb("#8a5a20")
            out[(np.abs(sx - 0.22) < 0.05) & (np.abs(t - 0.42) < 0.06)] = _rgb("#120c08")
            ceja = (np.abs(sx - 0.24) < 0.2) & (np.abs(t - 0.26) < 0.06)
            out[ceja] = oscuro
        return out

    def pico(nombre, s, t, ww, hh, rng):
        out = plumas(gris, s, t, rng, 0.08)
        # la cera amarilla junto a la cara
        if nombre in ("der", "izq", "arriba"):
            sx = s if nombre == "izq" else (1 - s if nombre == "der" else 1 - t)
            out[sx > 0.68] = amarillo
        return out

    def gancho(nombre, s, t, ww, hh, rng):
        return plumas(_rgb("#2a2a2c"), s, t, rng, 0.06)

    def pico_bajo(nombre, s, t, ww, hh, rng):
        return plumas(_rgb("#5a5a5c"), s, t, rng, 0.06)

    def cola(nombre, s, t, ww, hh, rng):
        out = plumas(claro, s, t, rng, 0.1)
        if nombre in ("arriba", "abajo"):
            # las bandas grises y la punta oscura
            bandas = (np.mod(t * 4.5, 1.0) < 0.35)
            out[bandas] = plumas(_rgb("#7a7066"), s, t, rng, 0.08)[bandas]
            out[t < 0.14] = plumas(oscuro, s, t, rng, 0.08)[t < 0.14]
        return out

    def ala(nombre, s, t, ww, hh, rng):
        if nombre == "arriba":
            out = plumas(claro, s, t, rng, 0.1, filas=5)
            out[t < 0.35] = plumas(marron, s, t, rng, 0.1, filas=5)[t < 0.35]
        elif nombre == "abajo":
            out = plumas(oscuro, s, t, rng, 0.1, filas=4)
        else:
            out = plumas(marron, s, t, rng, 0.08)
        return out

    def punta(izquierda):
        def f(nombre, s, t, ww, hh, rng):
            out = plumas(marron, s, t, rng, 0.1, filas=4)
            if nombre in ("arriba", "abajo"):
                sx = s if izquierda else 1 - s
                out = _mezcla(out, plumas(oscuro, s, t, rng, 0.1), np.clip((sx - 0.5) * 2, 0, 1))
            return out
        return f

    def dedo(nombre, s, t, ww, hh, rng):
        return plumas(oscuro, s, t, rng, 0.1)

    def calzon(nombre, s, t, ww, hh, rng):
        return plumas(claro, s, t, rng, 0.12, filas=3)

    def tarso(nombre, s, t, ww, hh, rng):
        return plumas(amarillo, s, t, rng, 0.08)

    def garras(nombre, s, t, ww, hh, rng):
        out = plumas(amarillo, s, t, rng, 0.08)
        if nombre in ("arriba", "abajo"):
            hueco = (t < 0.7) & (((s > 0.2) & (s < 0.4)) | ((s > 0.6) & (s < 0.8)))
            out[hueco, 3] = 0
            out[(t < 0.14) & ~hueco] = _rgb("#151515")
        return out

    return dict(a_cuerpo=cuerpo, a_cabeza=cabeza, a_pico=pico, a_gancho=gancho, a_pico_bajo=pico_bajo, a_cola=cola,
                a_ala=ala, a_punta=punta(True), a_punta_d=punta(False), a_dedo=dedo, a_calzon=calzon, a_tarso=tarso,
                a_garras=garras)


def pintores_jabali(pelaje="adulto"):
    """El jabali: el adulto (pardo oscuro, cerdas), el viejo (canoso, los colmillos grandes) y el rayon (la cria: pardo
    claro con rayas de color crema a lo largo)."""
    if pelaje == "rayon":
        base, os_, crin = _rgb("#8a6a45"), _rgb("#5e4630"), _rgb("#6f5438")
    elif pelaje == "viejo":
        base, os_, crin = _rgb("#4a3d34"), _rgb("#2b231d"), _rgb("#1f1915")
    else:
        base, os_, crin = _rgb("#46372c"), _rgb("#2a211a"), _rgb("#201913")
    canas = _rgb("#8c8378")
    hocico_c, jeta, colmillo = _rgb("#7b6258"), _rgb("#5a4039"), _rgb("#e9ddc2")

    def pelo(col, s, t, rng, fuerza=0.16, ww=1, hh=1, vertical=True):
        # las cerdas: rayitas cortas de luz y sombra
        n = rng.random(s.shape)
        out = np.empty(s.shape + (4,), np.float32)
        out[...] = col
        k = 1 + fuerza * (n - 0.5) * 2
        if vertical:
            k *= 1 + 0.1 * np.sin((s * ww) * 2.1 + 3 * n)
        out[..., :3] *= k[..., None]
        if pelaje == "viejo":
            m = (rng.random(s.shape) < 0.16).astype(np.float32) * 0.6
            out = _mezcla(out, canas, m)
        return out

    def rayas(out, s, t, rng, nombre):
        if pelaje != "rayon":
            return out
        crema = _rgb("#d6bd8e")
        if nombre in ("der", "izq", "arriba"):
            # rayas a lo largo del cuerpo (en los lados, horizontales; arriba, de delante a atras)
            q = t if nombre != "arriba" else s
            m = (np.mod(q * 5.0, 1.0) < 0.32) & (q < 0.85)
            out[m] = _mezcla(out[m][None], crema[None], np.full((1, m.sum()), 0.75, np.float32))[0]
        return out

    def cuerpo(nombre, s, t, ww, hh, rng):
        out = pelo(base, s, t, rng, ww=ww, hh=hh)
        if nombre in ("der", "izq"):
            # el vientre algo mas oscuro y las patas de delante (los hombros) mas oscuros
            out = _mezcla(out, pelo(os_, s, t, rng, ww=ww), (t > 0.75).astype(np.float32) * 0.6)
        return rayas(out, s, t, rng, nombre)

    def crin_(nombre, s, t, ww, hh, rng):
        out = pelo(crin, s, t, rng, 0.25, ww=ww)
        if nombre != "abajo":
            puntas = rng.random(s.shape) < 0.18
            out[puntas] = _mezcla(out[puntas][None], _rgb("#5c4a3c")[None], np.full((1, puntas.sum()), 0.7, np.float32))[0]
        return out

    def cabeza(nombre, s, t, ww, hh, rng):
        out = pelo(base, s, t, rng, ww=ww)
        if nombre in ("der", "izq"):
            sx = s if nombre == "izq" else 1 - s      # 0 delante
            # el ojo pequeno y oscuro, hacia delante y arriba, con la linea clara de la cara
            ojo = (np.abs(sx - 0.3) < 0.07) & (np.abs(t - 0.35) < 0.07)
            out[ojo] = _rgb("#0e0a08")
            brillo = (np.abs(sx - 0.28) < 0.03) & (np.abs(t - 0.33) < 0.03)
            out[brillo] = _rgb("#cfc6b8")
            cara = (np.abs(t - (0.62 - 0.25 * sx)) < 0.06) & (sx < 0.7)
            out[cara] = _mezcla(out[cara][None], _rgb("#6e5d50")[None], np.full((1, cara.sum()), 0.5, np.float32))[0]
        if nombre == "frente":
            out = pelo(os_, s, t, rng, ww=ww)
        return rayas(out, s, t, rng, nombre)

    def hocico(nombre, s, t, ww, hh, rng):
        out = pelo(hocico_c, s, t, rng, 0.1, ww=ww)
        if nombre in ("arriba", "der", "izq"):
            out = _mezcla(out, pelo(os_, s, t, rng, ww=ww), np.full(s.shape, 0.35, np.float32))
        return out

    def jeta_(nombre, s, t, ww, hh, rng):
        out = pelo(jeta, s, t, rng, 0.08, ww=ww)
        if nombre == "frente":
            # los dos agujeros de la nariz
            nar = (np.abs(t - 0.5) < 0.2) & ((np.abs(s - 0.3) < 0.1) | (np.abs(s - 0.7) < 0.1))
            out[nar] = _rgb("#24160f")
        return out

    def oreja(nombre, s, t, ww, hh, rng):
        out = pelo(os_, s, t, rng, 0.15, ww=ww)
        if nombre == "frente":
            out = _mezcla(out, _rgb("#7a5c52")[None, None], np.full(s.shape, 0.4, np.float32) * (np.abs(s - 0.5) < 0.3))
        return out

    def cola(nombre, s, t, ww, hh, rng):
        return pelo(os_, s, t, rng, 0.12, ww=ww)

    def borla(nombre, s, t, ww, hh, rng):
        return pelo(crin, s, t, rng, 0.3, ww=ww)

    def pata(nombre, s, t, ww, hh, rng):
        out = pelo(os_, s, t, rng, 0.12, ww=ww)
        # la pezuna, abajo
        if nombre in ("der", "izq", "frente", "atras"):
            out[t > 0.84] = _rgb("#151110")
            if nombre == "frente":
                out[(t > 0.84) & (np.abs(s - 0.5) < 0.1)] = _rgb("#3a302a")
        elif nombre == "abajo":
            out[...] = _rgb("#151110")
        return out

    def muslo(nombre, s, t, ww, hh, rng):
        return rayas(pelo(base, s, t, rng, ww=ww), s, t, rng, nombre)

    def colm(nombre, s, t, ww, hh, rng):
        out = np.empty(s.shape + (4,), np.float32)
        out[...] = colmillo
        out[..., :3] *= (1 - 0.15 * t)[..., None]
        return out

    return dict(j_cuerpo=cuerpo, j_crin=crin_, j_cabeza=cabeza, j_hocico=hocico, j_jeta=jeta_, j_oreja=oreja, j_cola=cola,
                j_borla=borla, j_pata=pata, j_muslo=muslo, j_colmillo=colm)


def texturas():
    from PIL import Image
    salida = os.path.join(ASSETS, "textures", "entity")
    os.makedirs(salida, exist_ok=True)
    hechas = []
    for nombre, modelo, pint, sem in (("gaviota", gaviota(), pintores_gaviota(), 11), ("aguila", aguila(), pintores_aguila(), 12),
                                      ("jabali", jabali(), pintores_jabali("adulto"), 13),
                                      ("jabali_viejo", jabali(), pintores_jabali("viejo"), 14),
                                      ("jabali_rayon", jabali(), pintores_jabali("rayon"), 15)):
        img = pintar(modelo, pint, sem)
        ruta = os.path.join(salida, nombre + ".png")
        Image.fromarray((img * 255).round().astype(np.uint8), "RGBA").save(ruta)
        hechas.append(ruta)
    return hechas


# ------------------------------------------------------------------ Blender

def datos_blender(M):
    """Lo que necesita el codigo de Blender: huesos (pivote en bloques), cubos (sus 8 esquinas y las uv de cada cara) y las
    animaciones (claves por hueso y canal)."""
    W, Hh = M.tex
    huesos = []
    for h in M.huesos:
        cubos = []
        for c in h.cubos:
            x0, y0, z0 = (h.pivote[i] + c.origen[i] for i in range(3))
            x1, y1, z1 = x0 + c.tam[0], y0 + c.tam[1], z0 + c.tam[2]
            cs = caras(c)

            def uv(nombre):
                a, b, cc, d = cs[nombre]
                return [a / (W * PX), 1 - b / (Hh * PX), cc / (W * PX), 1 - d / (Hh * PX)]
            cubos.append(dict(min=[x0 / 16, y0 / 16, z0 / 16], max=[x1 / 16, y1 / 16, z1 / 16],
                              uv={n: uv(n) for n in cs}))
        huesos.append(dict(nombre=h.nombre, padre=h.padre, pivote=[v / 16 for v in h.pivote], cubos=cubos))
    anims = {}
    for n, a in M.anims.items():
        anims[n] = dict(largo=a.largo, bucle=a.bucle, canales={
            h: {k: [[f, list(v)] for f, v in claves] for k, claves in ch.items()} for h, ch in a.canales.items()})
    return dict(nombre=M.nombre, huesos=huesos, anims=anims)


CODIGO_BLENDER = r'''
import bpy, json, math, os, tempfile, urllib.request
from mathutils import Vector, Matrix
D = json.loads(DATOS)
nombre = D["nombre"]
# lo de antes de este animal, fuera
for o in list(bpy.data.objects):
    if o.name.startswith("dc_" + nombre):
        bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions):
    if a.name.startswith("dc_" + nombre):
        bpy.data.actions.remove(a)
col = bpy.data.collections.get("dc_" + nombre) or bpy.data.collections.new("dc_" + nombre)
if col.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(col)
# la textura (del repositorio, de un commit)
local = os.path.join(tempfile.gettempdir(), "dc_animal_" + nombre + "_" + str(abs(hash(URL)) % 100000) + ".png")
if not os.path.exists(local):
    with urllib.request.urlopen(URL) as r, open(local, "wb") as f:
        f.write(r.read())
img = bpy.data.images.load(local, check_existing=True)
mat = bpy.data.materials.get("dc_" + nombre) or bpy.data.materials.new("dc_" + nombre)
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
ti = nt.nodes.new("ShaderNodeTexImage")
ti.image = img
ti.interpolation = "Closest"
nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
bsdf.inputs["Roughness"].default_value = 0.9
nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
try:
    mat.blend_method = "CLIP"
except Exception:
    pass
# el esqueleto: un hueso por pieza, todos hacia +y (asi su giro es el de los ejes) y sin roll
arm = bpy.data.armatures.new("dc_" + nombre + "_esqueleto")
rig = bpy.data.objects.new("dc_" + nombre + "_esqueleto", arm)
col.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
eb = {}
for h in D["huesos"]:
    b = arm.edit_bones.new(h["nombre"])
    p = Vector(h["pivote"])
    b.head = p
    b.tail = p + Vector((0, 0.08, 0))
    b.roll = 0
    eb[h["nombre"]] = b
for h in D["huesos"]:
    if h["padre"]:
        eb[h["nombre"]].parent = eb[h["padre"]]
        eb[h["nombre"]].use_connect = False
bpy.ops.object.mode_set(mode="OBJECT")
# los cubos: cada uno, una malla colgada de su hueso, con las uv de la caja (como los del juego)
CARAS = {"arriba": ((0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)), "abajo": ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)),
         "frente": ((0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0)), "atras": ((1, 1, 1), (0, 1, 1), (0, 1, 0), (1, 1, 0)),
         "der": ((0, 1, 1), (0, 0, 1), (0, 0, 0), (0, 1, 0)), "izq": ((1, 0, 1), (1, 1, 1), (1, 1, 0), (1, 0, 0))}
# uv de cada esquina de cada cara: (u del lado, v del lado) con u0/v0 el borde izquierdo/de arriba de su region
UVS = {"arriba": ((0, 0), (1, 0), (1, 1), (0, 1)), "abajo": ((0, 0), (1, 0), (1, 1), (0, 1)),
       "frente": ((0, 0), (1, 0), (1, 1), (0, 1)), "atras": ((0, 0), (1, 0), (1, 1), (0, 1)),
       "der": ((0, 0), (1, 0), (1, 1), (0, 1)), "izq": ((0, 0), (1, 0), (1, 1), (0, 1))}
n = 0
for h in D["huesos"]:
    for c in h["cubos"]:
        lo, hi = Vector(c["min"]), Vector(c["max"])
        verts, faces, uvs = [], [], []
        for cara, esq in CARAS.items():
            if cara not in c["uv"]:
                continue
            u0, v0, u1, v1 = c["uv"][cara]
            idx = []
            for (a, b_, cc), (su, sv) in zip(esq, UVS[cara]):
                verts.append((lo.x + a * (hi.x - lo.x), lo.y + b_ * (hi.y - lo.y), lo.z + cc * (hi.z - lo.z)))
                uvs.append((u0 + su * (u1 - u0), v0 + sv * (v1 - v0)))
                idx.append(len(verts) - 1)
            faces.append(idx)
        me = bpy.data.meshes.new("dc_" + nombre + "_m%d" % n)
        me.from_pydata(verts, [], faces)
        uvl = me.uv_layers.new(name="UV")
        for poly in me.polygons:
            for li in poly.loop_indices:
                uvl.data[li].uv = uvs[me.loops[li].vertex_index]
        me.materials.append(mat)
        ob = bpy.data.objects.new("dc_" + nombre + "_cubo%d" % n, me)
        col.objects.link(ob)
        mw = ob.matrix_world.copy()
        ob.parent = rig
        ob.parent_type = "BONE"
        ob.parent_bone = h["nombre"]
        bpy.context.view_layer.update()
        ob.matrix_world = mw
        n += 1
# las animaciones: una accion por cada una (giros en modo XZY, curvas Bezier; las que se repiten, en ciclo)
bpy.context.scene.render.fps = 20
for pb in rig.pose.bones:
    pb.rotation_mode = "XZY"
if rig.animation_data is None:
    rig.animation_data_create()
for an, A in D["anims"].items():
    act = bpy.data.actions.new("dc_" + nombre + "_" + an)
    act.use_fake_user = True
    rig.animation_data.action = act
    for pb in rig.pose.bones:
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    for hb, ch in A["canales"].items():
        pb = rig.pose.bones[hb]
        for f, v in ch.get("rot", []):
            pb.rotation_euler = [math.radians(x) for x in v]
            pb.keyframe_insert("rotation_euler", frame=f)
        for f, v in ch.get("pos", []):
            pb.location = [x / 16 for x in v]
            pb.keyframe_insert("location", frame=f)
        for f, v in ch.get("esc", []):
            pb.scale = list(v)
            pb.keyframe_insert("scale", frame=f)
    for fc in getattr(act, "fcurves", []):
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
            k.handle_left_type = "AUTO_CLAMPED"
            k.handle_right_type = "AUTO_CLAMPED"
        fc.update()
    act["largo"] = A["largo"]
    act["bucle"] = A["bucle"]
print("armado", nombre, "cubos", n, "acciones", len(D["anims"]))
'''


def codigo_blender(nombre, url):
    M = MODELOS[nombre]()
    datos = json.dumps(datos_blender(M))
    return "DATOS = " + repr(datos) + "\nURL = " + repr(url) + "\n" + CODIGO_BLENDER


CODIGO_EXPORTAR = r'''
import bpy, json, math
nombre = NOMBRE
rig = bpy.data.objects["dc_" + nombre + "_esqueleto"]
out = {"nombre": nombre, "huesos": {}, "anims": {}}
for b in rig.data.bones:
    out["huesos"][b.name] = {"padre": b.parent.name if b.parent else None, "pivote": [round(v * 16, 4) for v in b.head_local]}
def curvas(act):
    """Las curvas F de la accion (las de Blender 4.4 en adelante van por capas y tiras)."""
    fcs = list(getattr(act, "fcurves", []) or [])
    if fcs:
        return fcs
    for capa in getattr(act, "layers", []):
        for tira in capa.strips:
            for bolsa in tira.channelbags:
                fcs.extend(bolsa.fcurves)
    return fcs
for act in bpy.data.actions:
    if not act.name.startswith("dc_" + nombre + "_"):
        continue
    an = act.name[len("dc_" + nombre + "_"):]
    largo = float(act.get("largo", 1.0))
    nf = int(round(largo * bpy.context.scene.render.fps))
    canales = {}
    for fc in curvas(act):
        p = fc.data_path
        if not p.startswith('pose.bones["'):
            continue
        hb = p.split('"')[1]
        k = "rot" if p.endswith("rotation_euler") else ("pos" if p.endswith("location") else ("esc" if p.endswith("scale") else None))
        if k is None:
            continue
        vals = [fc.evaluate(f) for f in range(nf + 1)]
        canales.setdefault(hb, {}).setdefault(k, [None, None, None])[fc.array_index] = vals
    res = {}
    for hb, ch in canales.items():
        r = {}
        for k, comps in ch.items():
            filas = []
            for f in range(nf + 1):
                v = [comps[i][f] if comps[i] is not None else (1.0 if k == "esc" else 0.0) for i in range(3)]
                if k == "rot":
                    v = [round(math.degrees(x), 3) for x in v]
                elif k == "esc":
                    v = [round(x, 4) for x in v]
                else:
                    v = [round(x * 16, 4) for x in v]
                filas.append(v)
            r[k] = filas
        res[hb] = r
    out["anims"][an] = {"largo": largo, "bucle": bool(act.get("bucle", True)), "fotogramas": nf, "canales": res}
print("JSON:" + json.dumps(out, separators=(",", ":")))
'''


def codigo_exportar(nombre):
    return "NOMBRE = " + repr(nombre) + "\n" + CODIGO_EXPORTAR


# ------------------------------------------------------------------ al juego

def importar(nombre, ruta_json, salida=None):
    """Lo que ha salido de Blender, en los ejes del juego: los huesos (su pivote relativo al padre y sus cubos, con la uv de
    la caja), y las animaciones (por hueso: los giros (xRot, yRot, zRot) en grados, las posiciones en pixeles y las escalas, un
    valor por tick). Las piezas de este modelo no tienen giro de reposo: el giro de cada fotograma es el de la pieza."""
    M = MODELOS[nombre]()
    B = json.load(open(ruta_json))
    piv = {n: v["pivote"] for n, v in B["huesos"].items()}
    # comprobar que el esqueleto de Blender es el del modelo
    for h in M.huesos:
        q = piv[h.nombre]
        if max(abs(q[i] - h.pivote[i]) for i in range(3)) > 1e-3:
            raise ValueError(f"{nombre}: el hueso {h.nombre} esta en {q} en Blender y en {h.pivote} en el modelo")

    def mc(p):
        return [p[0], 24 - p[2], p[1]]

    huesos = []
    for h in M.huesos:
        pa = mc(h.pivote)
        if h.padre:
            pp = mc(M.hueso(h.padre).pivote)
            off = [pa[i] - pp[i] for i in range(3)]
        else:
            off = pa
        cubos = []
        for c in h.cubos:
            x0, y0, z0 = c.origen
            dx, dy, dz = c.tam
            cubos.append(dict(origen=[x0, -(z0 + dz), y0], tam=[dx, dz, dy], uv=list(c.uv)))
        huesos.append(dict(nombre=h.nombre, padre=h.padre, pivote=[round(v, 4) for v in off], cubos=cubos))
    anims = {}
    for an, A in B["anims"].items():
        canales = {}
        for hb, ch in A["canales"].items():
            r = {}
            if "rot" in ch:
                r["rot"] = [[round(ex, 3), round(-ez, 3), round(ey, 3)] for ex, ey, ez in ch["rot"]]
            if "pos" in ch:
                r["pos"] = [[round(x, 4), round(-z, 4), round(y, 4)] for x, y, z in ch["pos"]]
            esc = None
            if "esc" in ch:
                esc = [[round(x, 4), round(z, 4), round(y, 4)] for x, y, z in ch["esc"]]
            # lo que no cambia y vale 0 (la escala, 1), fuera
            r = {k: v for k, v in r.items() if any(abs(c) > 1e-4 for fila in v for c in fila)}
            if esc and any(abs(c - 1) > 1e-4 for fila in esc for c in fila):
                r["esc"] = esc
            if r:
                canales[hb] = r
        anims[an] = dict(largo=A["largo"], bucle=A["bucle"], canales=canales)
    datos = dict(textura=list(M.tex), huesos=huesos, anims=anims)
    salida = salida or os.path.join(ASSETS, "animales", nombre + ".json")
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    with open(salida, "w") as f:
        json.dump(datos, f, separators=(",", ":"))
    return salida


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--texturas" in a:
        for r in texturas():
            print(r)
    elif "--blender" in a:
        i = a.index("--blender")
        sys.stdout.write(codigo_blender(a[i + 1], a[i + 2]))
    elif "--exportar" in a:
        i = a.index("--exportar")
        sys.stdout.write(codigo_exportar(a[i + 1]))
    elif "--importar" in a:
        i = a.index("--importar")
        print(importar(a[i + 1], a[i + 2]))
    else:
        for n, f in MODELOS.items():
            M = f()
            print(n, "huesos", len(M.huesos), "cubos", sum(1 for _ in M.cubos()), "anims", list(M.anims))
