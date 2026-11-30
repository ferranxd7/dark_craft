"""Ver una obra sin el juego, deprisa: escribe sus caras (las que se ven) para `vista.c` (el dibujante en C: sombras del sol,
oclusion, niebla) y lo lanza. Los bloques normales salen de sus modelos (`tools/bloques/ver_modelo.py`) y las tallas de sus
voxeles (`talla.malla`).

    from vista import Vista
    v = Vista(obra, {"talla_carcava": familia})
    v.dibujar("salida.png", cam=(x, y, z), mira=(x, y, z), caja=(x0, y0, z0, x1, y1, z1))
"""
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "tools", "bloques"))
sys.path.insert(0, AQUI)
import ver_modelo as V  # noqa: E402
import talla as T  # noqa: E402
from obra import leer_texto  # noqa: E402

BIN = "/tmp/vista_dc"
# mientras no esten sus texturas, las de antes
SUSTITUTAS = {"carcava_lisa": "estatua_caliza", "carcava": "sillar_gris", "carcava_musgo": "sillar_musgoso",
              "carcava_musgosa": "sillar_musgoso", "carcava_sucia": "sillar_agrietado", "estatua_carcava": "estatua_caliza"}
GIRO = {"north": 0, "east": 90, "south": 180, "west": 270}


def compilar():
    src = os.path.join(AQUI, "vista.c")
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(src):
        subprocess.run(["gcc", "-O2", "-o", BIN, src, "-lm"], check=True)


def tex(nombre):
    ruta = os.path.join(V.ASSETS, "darkcraft", "textures", "block", nombre + ".png")
    if not os.path.exists(ruta):
        nombre = SUSTITUTAS.get(nombre, nombre)
    return V.textura("darkcraft:block/" + nombre, {})


class Vista:
    def __init__(self, obra, familias=None):
        self.o = obra
        self.familias = familias or {}
        self._mallas = {}
        self._llenos = None

    def _malla(self, fam, pieza):
        k = (fam, pieza)
        if k not in self._mallas:
            self._mallas[k] = T.malla(self.familias[fam].piezas[pieza])
        return self._mallas[k]

    def quads(self, caja=None):
        o = self.o
        x0, y0, z0, x1, y1, z1 = caja or (o.x0, o.y0, o.z0, o.x0 + o.sx - 1, o.y0 + o.sy - 1, o.z0 + o.sz - 1)
        x0, y0, z0 = max(x0, o.x0), max(y0, o.y0), max(z0, o.z0)
        x1, y1, z1 = min(x1, o.x0 + o.sx - 1), min(y1, o.y0 + o.sy - 1), min(z1, o.z0 + o.sz - 1)
        sub = o.v[x0 - o.x0:x1 - o.x0 + 1, y0 - o.y0:y1 - o.y0 + 1, z0 - o.z0:z1 - o.z0 + 1]
        llenos = o._llenos(V)
        for i, s in enumerate(o.paleta):
            if s.startswith("darkcraft:talla_"):
                llenos[i] = False
        lleno = llenos[sub]
        p = np.pad(lleno, 1, constant_values=False)
        rodeado = (p[2:, 1:-1, 1:-1] & p[:-2, 1:-1, 1:-1] & p[1:-1, 2:, 1:-1] & p[1:-1, :-2, 1:-1] & p[1:-1, 1:-1, 2:]
                   & p[1:-1, 1:-1, :-2])
        ver = (sub > 1) & ~rodeado
        esc = V.Escena()
        dirs = {"east": (1, 0, 0), "west": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0), "south": (0, 0, 1), "north": (0, 0, -1)}
        talla_q = []
        for (i, j, k) in zip(*np.nonzero(ver)):
            s = o.paleta[int(sub[i, j, k])]
            b, props = leer_texto(s)
            pos = (x0 + i, y0 + j, z0 + k)
            if b.startswith("darkcraft:talla_"):
                fam = b.split(":")[1]
                ry = 0
                for cara, mat, a, bb, borde in self._malla(fam, int(props["pieza"])):
                    pts = V._CARAS[cara](a, bb)
                    # hacia donde queda la cara en el mundo
                    n = V._NORMALES[cara]
                    q = V._rot((8 + n[0] * 8, 8 + n[1] * 8, 8 + n[2] * 8), "y", -ry, (8, 8, 8))
                    d = (round((q[0] - 8) / 8), round((q[1] - 8) / 8), round((q[2] - 8) / 8))
                    if borde and p[i + 1 + d[0], j + 1 + d[1], k + 1 + d[2]]:
                        continue
                    uv = V._uv_defecto(cara, a, bb)
                    uvs = [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]
                    pts = [V._rot(pt, "y", -ry, (8, 8, 8)) for pt in pts]
                    pts = [(pos[0] + pt[0] / 16, pos[1] + pt[1] / 16, pos[2] + pt[2] / 16) for pt in pts]
                    cara_mundo = [c for c, v in dirs.items() if v == d][0]
                    t = tex(T.FAMILIAS[fam]["texturas"].get(mat, "carcava_lisa"))
                    talla_q.append((pts, uvs, t, V._LUZ[cara_mundo]))
                continue
            caras = set()
            if lleno[i, j, k]:
                for nombre, (di, dj, dk) in dirs.items():
                    if p[i + 1 + di, j + 1 + dj, k + 1 + dk]:
                        caras.add(nombre)
            esc.ocultas = caras
            nombre = b.split(":")[1]
            if nombre in SUSTITUTAS and not os.path.exists(os.path.join(V.ASSETS, "darkcraft", "blockstates", nombre + ".json")):
                b = "darkcraft:" + SUSTITUTAS[nombre]
            try:
                esc.poner(pos, b, props)
            except Exception as e:  # noqa: BLE001
                print("sin modelo:", s, e)
        return esc.quads + talla_q

    def escribir(self, ruta, quads):
        texs = {}
        lista = []
        for pts, uvs, t, luz in quads:
            k = id(t)
            if k not in texs:
                texs[k] = (len(texs), t)
            lista.append((pts, uvs, texs[k][0], luz))
        with open(ruta, "wb") as f:
            f.write(b"DCV1")
            f.write(struct.pack("<i", len(texs)))
            for _, (i, t) in sorted(texs.items(), key=lambda kv: kv[1][0]):
                a = (np.clip(t, 0, 1) * 255 + 0.5).astype(np.uint8)
                if a.shape[2] == 3:
                    a = np.concatenate([a, np.full(a.shape[:2] + (1,), 255, np.uint8)], 2)
                f.write(struct.pack("<ii", a.shape[1], a.shape[0]))
                f.write(a.tobytes())
            f.write(struct.pack("<i", len(lista)))
            buf = bytearray()
            for pts, uvs, ti, luz in lista:
                if len(pts) == 3:
                    pts = list(pts) + [pts[2]]
                    uvs = list(uvs) + [uvs[2]]
                fl = [c for pt in pts[:4] for c in pt] + [c / 16.0 for uv in uvs[:4] for c in uv]
                buf += struct.pack("<20f", *fl) + struct.pack("<if", ti, luz)
            f.write(buf)
        return len(lista)

    def dibujar(self, salida, cam, mira, caja=None, fov=60, ancho=1280, alto=720, sol=(-0.5, 0.75, -0.35), niebla=320.0, ss=2,
                quads=None):
        compilar()
        q = quads if quads is not None else self.quads(caja)
        tmp = "/tmp/vista_escena.bin"
        n = self.escribir(tmp, q)
        ppm = "/tmp/vista_salida.ppm"
        args = [BIN, tmp, ppm, str(ancho), str(alto)] + [str(c) for c in cam] + [str(c) for c in mira] + [str(fov)] + \
               [str(c) for c in sol] + [str(niebla), str(ss)]
        subprocess.run(args, check=True)
        Image.open(ppm).save(salida)
        os.remove(ppm)
        os.remove(tmp)
        return n
