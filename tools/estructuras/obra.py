"""Una obra: lo que se construye a mano bloque a bloque (la Prision de Carcava, el puente y lo que venga) en una caja del
mundo, con los bloques del mod (y aire). Se dibuja sin el juego (`vista`) y se guarda para el juego (`guardar`): el
generador del terreno la pone encima del terreno al crear el mundo (`estructuras/Estructuras.java`).

El fichero (`src/main/resources/darkcraft/estructuras/<nombre>.bin`, con gzip): "DCE1", el nombre, la esquina de abajo
(x0, y0, z0) y el tamano (sx, sy, sz) en enteros de 4 bytes, la paleta (cuantos y cada estado como texto:
`darkcraft:id[prop=valor,...]`; el 0 es "#nada" —se deja lo que haya— y el 1, el aire) y, columna a columna (x de oeste a
este y dentro z de norte a sur), los tramos de abajo arriba: cuantos tramos (2 bytes) y cada uno (largo y estado, 2 bytes
cada uno).
"""
import gzip
import os
import struct

import numpy as np

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SALIDA = os.path.join(RAIZ, "src", "main", "resources", "darkcraft", "estructuras")
NADA, AIRE = 0, 1


def texto(bloque, props=None):
    """El estado como texto: `darkcraft:id[a=1,b=2]` (las propiedades en orden); sin espacio de nombres, `darkcraft:`."""
    if ":" not in bloque:
        bloque = "darkcraft:" + bloque
    if not props:
        return bloque
    return bloque + "[" + ",".join(f"{k}={str(v).lower()}" for k, v in sorted(props.items())) + "]"


def leer_texto(s):
    """Al reves: (bloque, {props})."""
    if "[" not in s:
        return s, {}
    b, resto = s.split("[", 1)
    props = dict(p.split("=") for p in resto.rstrip("]").split(",") if p)
    return b, props


class Obra:
    def __init__(self, nombre, x0, y0, z0, sx, sy, sz):
        self.nombre = nombre
        self.x0, self.y0, self.z0 = x0, y0, z0
        self.sx, self.sy, self.sz = sx, sy, sz
        self.paleta = ["#nada", "minecraft:air"]
        self.indice = {s: i for i, s in enumerate(self.paleta)}
        self.v = np.zeros((sx, sy, sz), np.uint16)

    # ------------------------------------------------------------------ poner
    def estado(self, bloque, **props):
        s = texto(bloque, props)
        i = self.indice.get(s)
        if i is None:
            i = len(self.paleta)
            self.paleta.append(s)
            self.indice[s] = i
        return i

    def dentro(self, x, y, z):
        return 0 <= x - self.x0 < self.sx and 0 <= y - self.y0 < self.sy and 0 <= z - self.z0 < self.sz

    def poner(self, x, y, z, bloque, **props):
        """Un bloque en (x, y, z) del mundo (fuera de la caja no se pone)."""
        if self.dentro(x, y, z):
            self.v[x - self.x0, y - self.y0, z - self.z0] = bloque if isinstance(bloque, (int, np.integer)) else self.estado(bloque, **props)

    def caja(self, x0, y0, z0, x1, y1, z1, bloque, **props):
        """Una caja llena (las esquinas incluidas, en cualquier orden)."""
        i = bloque if isinstance(bloque, (int, np.integer)) else self.estado(bloque, **props)
        xa, xb = sorted((x0, x1))
        ya, yb = sorted((y0, y1))
        za, zb = sorted((z0, z1))
        xa, xb = max(xa, self.x0), min(xb, self.x0 + self.sx - 1)
        ya, yb = max(ya, self.y0), min(yb, self.y0 + self.sy - 1)
        za, zb = max(za, self.z0), min(zb, self.z0 + self.sz - 1)
        if xa > xb or ya > yb or za > zb:
            return
        self.v[xa - self.x0:xb - self.x0 + 1, ya - self.y0:yb - self.y0 + 1, za - self.z0:zb - self.z0 + 1] = i

    def get(self, x, y, z):
        if not self.dentro(x, y, z):
            return NADA
        return int(self.v[x - self.x0, y - self.y0, z - self.z0])

    def que(self, x, y, z):
        """El estado en (x, y, z) como texto."""
        return self.paleta[self.get(x, y, z)]

    # ------------------------------------------------------------------ guardar
    def guardar(self, ruta=None):
        ruta = ruta or os.path.join(SALIDA, self.nombre + ".bin")
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        # la paleta, solo con lo que se usa (y el 0 y el 1 siempre)
        usados = np.unique(self.v)
        nueva = [0, 1] + [int(u) for u in usados if u > 1]
        mapa = np.zeros(len(self.paleta), np.uint16)
        for k, u in enumerate(nueva):
            mapa[u] = k
        v = mapa[self.v]
        partes = [b"DCE1"]

        def cadena(s):
            b = s.encode("utf-8")
            return struct.pack(">H", len(b)) + b
        partes.append(cadena(self.nombre))
        partes.append(struct.pack(">6i", self.x0, self.y0, self.z0, self.sx, self.sy, self.sz))
        partes.append(struct.pack(">i", len(nueva)))
        for u in nueva:
            partes.append(cadena(self.paleta[u]))
        cols = []
        for x in range(self.sx):
            for z in range(self.sz):
                c = v[x, :, z]
                cambios = np.flatnonzero(np.diff(c)) + 1
                inicios = np.concatenate(([0], cambios))
                fines = np.concatenate((cambios, [self.sy]))
                tramos = []
                for a, b in zip(inicios, fines):
                    largo = int(b - a)
                    while largo > 65535:
                        tramos.append((65535, int(c[a])))
                        largo -= 65535
                    tramos.append((largo, int(c[a])))
                cols.append(struct.pack(">H", len(tramos)) + b"".join(struct.pack(">HH", l, s) for l, s in tramos))
        partes.append(b"".join(cols))
        datos = gzip.compress(b"".join(partes), 9)
        with open(ruta, "wb") as f:
            f.write(datos)
        return ruta, len(datos), len(nueva)

    def unir(self):
        """Une los muros, las vallas, los paneles de vidrio y las rejas con lo de al lado, como los deja el juego al ponerlos
        (el generador los pone tal cual: un muro sin sus lados es un poste suelto): los muros con muros, paneles, rejas y lo
        que es un cubo entero (bajos; sin el poste de en medio si siguen recto y no tienen nada encima), las vallas solo con
        vallas, y los paneles y las rejas con paneles, rejas, muros y cubos enteros. Lo de fuera de la caja
        y lo "#nada" (el terreno) no une."""
        import sys
        sys.path.insert(0, os.path.join(RAIZ, "tools", "bloques"))
        import ver_modelo as V
        llenos = self._llenos(V)
        tipo = np.zeros(len(self.paleta), np.int8)       # 1 muro, 2 valla, 3 panel o reja
        for i, s in enumerate(self.paleta):
            b, _ = leer_texto(s)
            nombre = b.split(":")[-1]
            if nombre.endswith("_muro"):
                tipo[i] = 1
            elif nombre.endswith("_valla") or nombre.startswith("valla_troncos"):
                tipo[i] = 2
            elif nombre.endswith("_panel") or nombre.startswith("barrotes") or nombre == "reja_forjada":
                tipo[i] = 3
        con = np.nonzero(tipo)[0]
        if len(con) == 0:
            return 0
        xs, ys, zs = np.nonzero(np.isin(self.v, con))
        cambios = 0
        poner = []
        for i, j, k in zip(xs, ys, zs):
            idx = int(self.v[i, j, k])
            b, props = leer_texto(self.paleta[idx])
            tp = tipo[idx]
            une = {}
            for lado, (di, dk) in (("north", (0, -1)), ("south", (0, 1)), ("east", (1, 0)), ("west", (-1, 0))):
                ii, kk = i + di, k + dk
                n = int(self.v[ii, j, kk]) if 0 <= ii < self.sx and 0 <= kk < self.sz else 0
                tn = tipo[n]
                if tp == 1:
                    une[lado] = bool(llenos[n]) or tn in (1, 3)
                elif tp == 2:
                    une[lado] = tn == 2      # (las vallas, solo con vallas: los postes de un puesto no se agarran a las cajas)
                else:
                    une[lado] = bool(llenos[n]) or tn in (1, 3)
            nuevo = {k_: v_ for k_, v_ in props.items() if k_ == "waterlogged"}
            if tp == 1:
                for lado, u in une.items():
                    nuevo[lado] = "low" if u else "none"
                recto = (une["north"] and une["south"] and not une["east"] and not une["west"]) or \
                        (une["east"] and une["west"] and not une["north"] and not une["south"])
                arriba = int(self.v[i, j + 1, k]) if j + 1 < self.sy else 0
                nuevo["up"] = "false" if recto and not (llenos[arriba] or tipo[arriba]) else "true"
            else:
                for lado, u in une.items():
                    nuevo[lado] = "true" if u else "false"
            poner.append((i, j, k, b, nuevo, idx))
        # (despues: los vecinos se miran con la paleta de antes)
        for (i, j, k, b, nuevo, idx) in poner:
            s = self.estado(b, **nuevo)
            if s != idx:
                self.v[i, j, k] = s
                cambios += 1
        return cambios

    def cuantos(self):
        return int(np.count_nonzero(self.v > 1))

    # ------------------------------------------------------------------ ver
    def escena(self, caja=None, todo=False):
        """Una escena de `ver_modelo` con lo que se ve (los bloques con algun vecino que deja ver: aire, nada o algo que no
        es un cubo entero)."""
        import sys
        sys.path.insert(0, os.path.join(RAIZ, "tools", "bloques"))
        import ver_modelo as V
        e = V.Escena()
        llenos = self._llenos(V)
        x0, y0, z0, x1, y1, z1 = caja or (self.x0, self.y0, self.z0, self.x0 + self.sx - 1, self.y0 + self.sy - 1,
                                          self.z0 + self.sz - 1)
        sub = self.v[x0 - self.x0:x1 - self.x0 + 1, y0 - self.y0:y1 - self.y0 + 1, z0 - self.z0:z1 - self.z0 + 1]
        lleno = llenos[sub]
        # visible: algun vecino que no es un cubo lleno
        p = np.pad(lleno, 1, constant_values=False)
        rodeado = p[2:, 1:-1, 1:-1] & p[:-2, 1:-1, 1:-1] & p[1:-1, 2:, 1:-1] & p[1:-1, :-2, 1:-1] & p[1:-1, 1:-1, 2:] & p[1:-1, 1:-1, :-2]
        ver = (sub > 1) & (todo | ~rodeado)
        for (i, j, k) in zip(*np.nonzero(ver)):
            s = self.paleta[int(sub[i, j, k])]
            b, props = leer_texto(s)
            caras_ocultas = set()
            if lleno[i, j, k]:
                for nombre, (di, dj, dk) in (("east", (1, 0, 0)), ("west", (-1, 0, 0)), ("up", (0, 1, 0)), ("down", (0, -1, 0)),
                                             ("south", (0, 0, 1)), ("north", (0, 0, -1))):
                    if p[i + 1 + di, j + 1 + dj, k + 1 + dk]:
                        caras_ocultas.add(nombre)
            e.ocultas = caras_ocultas
            e.poner((x0 + i, y0 + j, z0 + k), b, props)
        e.ocultas = set()
        return e

    _cache_llenos = {}

    def _llenos(self, V):
        """Para cada estado de la paleta, si es un cubo entero (un solo elemento de 0 a 16, sin transparencia)."""
        out = np.zeros(len(self.paleta), bool)
        for i, s in enumerate(self.paleta):
            if i <= 1:
                continue
            if s in Obra._cache_llenos:
                out[i] = Obra._cache_llenos[s]
                continue
            b, props = leer_texto(s)
            ok = False
            try:
                modelos = V.estado(b, props)
                if len(modelos) == 1:
                    elementos, texs = V.modelo(modelos[0][0])
                    ok = (len(elementos) == 1 and elementos[0]["from"] == [0, 0, 0] and elementos[0]["to"] == [16, 16, 16]
                          and len(elementos[0].get("faces", {})) == 6)
                    if ok:
                        # sin transparencia (vidrio, hojas...)
                        for f in elementos[0]["faces"].values():
                            t = V.textura(f["texture"], texs)
                            if (t[..., 3] < 0.99).any():
                                ok = False
                                break
            except Exception:
                ok = False
            Obra._cache_llenos[s] = ok
            out[i] = ok
        return out
