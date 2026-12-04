"""Dibujos de los enemigos sin el juego (parte 13b): las piezas deformadas con una pose, con su textura, en un suelo de losas,
de dia o de noche (lo que brilla, con su halo). Usa `vista_malla.c` (se compila solo en /tmp/vista_malla).

    import vista_malla as V
    img = V.dibujar(deformadas, tex, cam=(...), mira=(...))     # en bloques
"""
import os
import struct
import subprocess
import tempfile

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
BIN = "/tmp/vista_malla"


def compilar():
    src = os.path.join(AQUI, "vista_malla.c")
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(src):
        subprocess.run(["gcc", "-O2", "-o", BIN, src, "-lm"], check=True)


def triangulos(deformadas, tex_w, tex_h, escala=1 / 16.0, donde=(0.0, 0.0, 0.0), giro=0.0, extra=()):
    """Los triangulos (puntos y normales en bloques, uv de 0 a 1, modo) de las piezas deformadas; `giro` (grados) alrededor de y
    y `donde` (bloques). `extra`: mas triangulos ya hechos."""
    c, s = np.cos(np.radians(giro)), np.sin(np.radians(giro))
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    out = []
    for pz, Q, N in deformadas:
        modo = {"brilla": 1, "suma": 3}.get(pz.modo, 0)
        P = (Q * escala) @ R.T + np.asarray(donde)
        NN = N @ R.T
        uv = [((pz.x0 + u) / tex_w, (pz.y0 + v) / tex_h) for (u, v) in pz.uv]
        for cara in pz.caras:
            ts = [cara] if len(cara) == 3 else [(cara[0], cara[1], cara[2]), (cara[0], cara[2], cara[3])]
            for t in ts:
                out.append((P[list(t)], NN[list(t)], [uv[i] for i in t], modo))
    out += list(extra)
    return out


def suelo(r=3.0, y=0.0):
    """Un cuadrado de suelo (modo 2: las losas las pinta el dibujante)."""
    a = np.array([[-r, y, -r], [r, y, -r], [r, y, r], [-r, y, r]])
    n = np.array([[0, 1.0, 0]] * 3)
    uv = [(0, 0)] * 3
    return [(a[[0, 2, 1]], n, uv, 2), (a[[0, 3, 2]], n, uv, 2)]


def dibujar(tris, tex, cam, mira, ancho=640, alto=800, fov=40.0, sol=(-0.45, 0.8, 0.5), noche=False, ss=2):
    compilar()
    tex = np.asarray(tex, np.uint8)
    th, tw = tex.shape[:2]
    with tempfile.TemporaryDirectory() as d:
        esc = os.path.join(d, "e.bin")
        with open(esc, "wb") as f:
            f.write(b"DCM1")
            f.write(struct.pack("<ii", tw, th))
            f.write(tex.tobytes())
            f.write(struct.pack("<i", len(tris)))
            buf = bytearray()
            for P, N, uv, modo in tris:
                fl = list(np.ravel(P)) + list(np.ravel(N)) + [x for par in uv for x in par]
                buf += struct.pack("<24f", *fl) + struct.pack("<i", modo)
            f.write(buf)
        sal = os.path.join(d, "s.ppm")
        args = [BIN, esc, sal, str(ancho), str(alto), *map(str, cam), *map(str, mira), str(fov), *map(str, sol),
                "1" if noche else "0", str(ss)]
        subprocess.run(args, check=True)
        return Image.open(sal).copy()
