"""Las ruinas (parte 10f, 30-11-2026; el formulario de 40 preguntas, 1 a 10): la Prision de Carcava, su muralla y el puente,
abandonados al estilo de Elden Ring y "todo igual de roto" (medio en ruinas): tejados hundidos en parte, la torre medio caida,
brechas en los muros, tramos de muralla caidos y torres rotas, el puente roto pero que se puede pasar, montones de escombros
por los que se sube y casi todas las luces apagadas.

Trabaja sobre una `Obra` ya hecha (despues de `MundoVox.volcar`): quita bloques con mascaras ruidosas (`vaciar`, `boquete`,
`derrumbe`), pone montones de escombros (`escombros`: sillares dentro y losas y rampas por encima, asi se sube andando) y, al
final, cambia los sillares que han quedado al borde de lo quitado por **piezas rotas** (`bordes`): tallas de la familia con
la cara libre desconchada voxel a voxel. Las piezas rotas son pocas (seis dibujos por cara y por piedra) y se repiten: asi
la familia no crece mucho.
"""
import math

import numpy as np

import talla as T
from obra import AIRE, NADA, leer_texto

R = T.R
# las piedras que se pueden romper (su ranura de la familia talla_carcava)
PIEDRAS = {"darkcraft:carcava": 2, "darkcraft:carcava_musgosa": 3, "darkcraft:carcava_sucia": 6, "darkcraft:carcava_lisa": 1}
# lo que da luz (casi todo se apaga: se quita)
LUCES = {"darkcraft:antorcha", "darkcraft:antorcha_pared", "darkcraft:aplique", "darkcraft:aplique_oro", "darkcraft:arana",
         "darkcraft:arana_oro", "darkcraft:brasero", "darkcraft:candelabro", "darkcraft:candelabro_oro", "darkcraft:farol",
         "darkcraft:vela_blanca", "darkcraft:vela_negra", "darkcraft:vela_roja"}
# lo que se puede tapar con escombros (lo ligero)
LIGEROS = ("darkcraft:hierba_alta", "darkcraft:espigas", "darkcraft:cardo", "darkcraft:banco", "darkcraft:alfombra",
           "darkcraft:hojarasca", "darkcraft:flores", "darkcraft:trebol", "darkcraft:telarana", "darkcraft:monton_huesos",
           "darkcraft:calavera")
CARAS = {"up": (0, 1, 0), "north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0)}
DIRS = (("east", 1, 0), ("west", -1, 0), ("south", 0, 1), ("north", 0, -1))


def ruido2(x, z, escala, semilla=0):
    """Ruido de valores suave (0 a 1) en el plano; x y z escalares o arrays."""
    x = np.asarray(x, np.float64) / escala
    z = np.asarray(z, np.float64) / escala
    xi, zi = np.floor(x), np.floor(z)
    fx, fz = x - xi, z - zi
    fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    xi, zi = xi.astype(np.int64), zi.astype(np.int64)

    def h(a, b):
        with np.errstate(over="ignore"):
            n = (a * 73856093) ^ (b * 19349663) ^ np.int64(semilla * 83492791 + 12345)
            n = (n ^ (n >> 13)) * np.int64(1274126177)
            return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    a = h(xi, zi) * (1 - fx) + h(xi + 1, zi) * fx
    b = h(xi, zi + 1) * (1 - fx) + h(xi + 1, zi + 1) * fx
    return a * (1 - fz) + b * fz


def ruido3(x, y, z, escala, semilla=0):
    """Lo mismo en 3D (dos planos mezclados: barato y basta para bordes rotos)."""
    return 0.5 * ruido2(x + 0.37 * y, z - 0.29 * y, escala, semilla) + 0.5 * ruido2(x - 0.41 * y, z + 0.33 * y, escala * 0.7,
                                                                                    semilla + 7)


class Ruina:
    def __init__(self, obra, fam, semilla, piedras=None):
        self.o = obra
        self.fam = fam
        # las piedras que se rompen y su ranura de la familia (por defecto, las de Carcava en talla_carcava)
        self.piedras = piedras or PIEDRAS
        self.rng = np.random.default_rng(semilla)
        self.semilla = semilla
        self.vaciado = np.zeros(obra.v.shape, bool)
        self._rotas = {}
        self.n_rotas = 0
        self.n_escombros = 0

    # ------------------------------------------------------------------ ayudas
    def _sub(self, caja):
        """La rejilla de una caja del mundo (recortada a la obra): X, Y, Z (arrays) y el trozo de la obra."""
        o = self.o
        x0, y0, z0, x1, y1, z1 = caja
        x0, y0, z0 = max(x0, o.x0), max(y0, o.y0), max(z0, o.z0)
        x1, y1, z1 = min(x1, o.x0 + o.sx - 1), min(y1, o.y0 + o.sy - 1), min(z1, o.z0 + o.sz - 1)
        if x0 > x1 or y0 > y1 or z0 > z1:
            return None
        X, Y, Z = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1), np.arange(z0, z1 + 1), indexing="ij")
        sl = (slice(x0 - o.x0, x1 - o.x0 + 1), slice(y0 - o.y0, y1 - o.y0 + 1), slice(z0 - o.z0, z1 - o.z0 + 1))
        return X, Y, Z, sl

    def vaciar(self, caja, dentro):
        """Quita (aire) lo que haya en la caja donde `dentro(X, Y, Z)`; devuelve cuantos."""
        r = self._sub(caja)
        if r is None:
            return 0
        X, Y, Z, sl = r
        v = self.o.v[sl]
        m = dentro(X, Y, Z) & (v > AIRE)
        v[m] = AIRE
        self.vaciado[sl] |= m
        return int(m.sum())

    def boquete(self, cx, cy, cz, rx, ry, rz, aspereza=0.35, semilla=0, caja=None, solo=None):
        """Un agujero con forma de bola aplastada y el borde ruidoso; `solo(X, Y, Z)` lo limita (p. ej. no tocar un muro)."""
        caja = caja or (int(cx - rx - 2), int(cy - ry - 2), int(cz - rz - 2), int(cx + rx + 2), int(cy + ry + 2), int(cz + rz + 2))

        def dentro(X, Y, Z):
            d = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + ((Z - cz) / rz) ** 2
            n = ruido3(X, Y, Z, 2.6, self.semilla + semilla) - 0.5
            m = d + aspereza * 2 * n < 1
            return m if solo is None else m & solo(X, Y, Z)
        return self.vaciar(caja, dentro)

    def derrumbe(self, caja, techo):
        """Quita todo lo que queda por encima de `techo(X, Z)` (una superficie rota) dentro de la caja."""
        return self.vaciar(caja, lambda X, Y, Z: Y > techo(X, Z))

    def es(self, x, y, z, *ids):
        b = self.o.que(x, y, z).split("[")[0]
        return any(b == i or b.startswith(i + "_") for i in ids)

    def libre_para(self, x, y, z):
        """Si ahi se pueden poner escombros (aire, nada o algo ligero)."""
        s = self.o.que(x, y, z)
        if s in ("#nada", "minecraft:air"):
            return True
        b = s.split("[")[0]
        return b in LUCES or any(b.startswith(l) for l in LIGEROS)

    # ------------------------------------------------------------------ los escombros
    def piedra(self, mezcla):
        """Un bloque de escombro: la mezcla es {bloque: peso}."""
        ks = list(mezcla)
        p = np.array([mezcla[k] for k in ks], float)
        return ks[int(self.rng.choice(len(ks), p=p / p.sum()))]

    def escombros(self, cx, cz, rx, rz, alto, suelo, mezcla=None, agua=None, vigas=0.0):
        """Un monton de escombros: una loma ruidosa de `alto` en medio, de sillares por dentro y, por encima, losas y rampas
        (con lo alto hacia el vecino mas alto: se sube andando). `suelo(x, z)`: lo primero libre (donde se apoya) o None;
        `agua`: la y del agua (lo que queda debajo, anegado); `vigas`: cuantas vigas sueltas por encima."""
        mezcla = mezcla or {"carcava": 6, "carcava_musgosa": 2, "carcava_sucia": 2}
        H = {}
        for x in range(int(math.floor(cx - rx)) - 1, int(math.ceil(cx + rx)) + 2):
            for z in range(int(math.floor(cz - rz)) - 1, int(math.ceil(cz + rz)) + 2):
                d = math.hypot((x - cx) / rx, (z - cz) / rz) + 0.45 * (float(ruido2(x, z, 2.2, self.semilla + 3)) - 0.5)
                if d >= 1:
                    continue
                H[(x, z)] = alto * (1 - d) ** 1.15 + 0.6 * (float(ruido2(x, z, 1.4, self.semilla + 5)) - 0.5)
        for (x, z), h in H.items():
            y0 = suelo(x, z)
            if y0 is None or h <= 0.15:
                continue
            n = int(math.floor(h))
            for k in range(n):
                if self.libre_para(x, y0 + k, z):
                    self.o.poner(x, y0 + k, z, self.piedra(mezcla))
                    self.n_escombros += 1
            frac = h - n
            y = y0 + n
            if frac < 0.3 or not self.libre_para(x, y, z):
                continue
            mojado = "true" if agua is not None and y <= agua else "false"
            base = self.piedra(mezcla).split("[")[0]
            base = base if base in ("carcava", "carcava_musgosa", "carcava_sucia", "carcava_lisa") else "carcava"
            # la rampa mira al vecino mas alto (si lo es bastante); si no, una losa
            alto_v, hacia = max(((H.get((x + dx, z + dz), -1.0), d) for d, dx, dz in DIRS), key=lambda t: t[0])
            if alto_v > h + 0.4 and base != "carcava_sucia":
                self.o.poner(x, y, z, base + "_rampa", facing=hacia, half="bottom", shape="straight", waterlogged=mojado)
            else:
                self.o.poner(x, y, z, base + "_losa", type="bottom", waterlogged=mojado)
            self.n_escombros += 1
        # alguna viga caida por encima
        if vigas > 0 and H:
            for _ in range(int(vigas + self.rng.random())):
                (x, z), h = list(H.items())[int(self.rng.integers(len(H)))]
                y0 = suelo(x, z)
                if y0 is None:
                    continue
                eje = "x" if self.rng.random() < 0.5 else "z"
                largo = 2 + int(self.rng.integers(3))
                for k in range(largo):
                    xx, zz = (x + k, z) if eje == "x" else (x, z + k)
                    hh = H.get((xx, zz))
                    if hh is None:
                        break
                    yy = y0 + int(math.floor(hh)) + (1 if hh - math.floor(hh) >= 0.3 else 0)
                    if self.libre_para(xx, yy, zz):
                        self.o.poner(xx, yy, zz, "viga_gris", axis=eje)

    def rellenar(self, cx, cz, rx, rz, suelo, superficie, mezcla):
        """Llena de escombros un hoyo hasta una superficie dada (`superficie(x, z)`, con decimales): sillares y, arriba, una
        losa o una rampa hacia el vecino mas alto (asi se baja y se sube andando)."""
        S = {}
        for x in range(int(math.floor(cx - rx)) - 1, int(math.ceil(cx + rx)) + 2):
            for z in range(int(math.floor(cz - rz)) - 1, int(math.ceil(cz + rz)) + 2):
                if ((x + 0.5 - cx) / rx) ** 2 + ((z + 0.5 - cz) / rz) ** 2 > 1.3:
                    continue
                y0 = suelo(x, z)
                if y0 is None:
                    continue
                S[(x, z)] = (y0, superficie(x, z))
        for (x, z), (y0, sup) in S.items():
            n = int(math.floor(sup))
            for y in range(y0, n):
                if self.libre_para(x, y, z):
                    self.o.poner(x, y, z, self.piedra(mezcla))
                    self.n_escombros += 1
            frac = sup - n
            if frac < 0.25 or not self.libre_para(x, n, z) or n < y0:
                continue
            base = self.piedra(mezcla).split("[")[0]
            base = base if base in ("carcava", "carcava_musgosa", "carcava_lisa") else "carcava"
            alto_v, hacia = max(((S.get((x + dx, z + dz), (0, -1.0))[1], d) for d, dx, dz in DIRS), key=lambda t: t[0])
            if alto_v > sup + 0.3:
                self.o.poner(x, n, z, base + "_rampa", facing=hacia, half="bottom", shape="straight", waterlogged="false")
            else:
                self.o.poner(x, n, z, base + "_losa", type="bottom", waterlogged="false")
            self.n_escombros += 1

    # ------------------------------------------------------------------ las luces
    def apagar(self, quedan=0.2, caja=None):
        """Quita casi todas las luces (de cada una, con `quedan` de probabilidad se queda encendida). Devuelve (quitadas,
        quedan)."""
        o = self.o
        idx = [i for i, s in enumerate(o.paleta) if s.split("[")[0] in LUCES]
        if not idx:
            return 0, 0
        if caja:
            r = self._sub(caja)
            if r is None:
                return 0, 0
            v = o.v[r[3]]
        else:
            v = o.v
        m = np.isin(v, idx)
        quitadas = 0
        pos = np.argwhere(m)
        for p in pos:
            if self.rng.random() < quedan:
                continue
            v[tuple(p)] = AIRE
            quitadas += 1
        return quitadas, len(pos) - quitadas

    # ------------------------------------------------------------------ los bordes rotos
    def pieza_rota(self, ranura, cara, k):
        """Un sillar desconchado por una cara (la que da a lo quitado): lleno de su ranura y, desde esa cara, mordidas de 0 a
        11 voxeles con el borde ruidoso y alguna grieta. Seis dibujos por cara (k) y piedra."""
        clave = (ranura, cara, k)
        if clave in self._rotas:
            return self._rotas[clave]
        v = np.full((R, R, R), ranura, np.uint8)
        U, W = np.meshgrid(np.arange(R), np.arange(R), indexing="ij")
        hondo = 11.0 * ruido2(U + 0.5, W + 0.5, 5.0, 100 + k) ** 1.4 + 3.0 * ruido2(U + 0.5, W + 0.5, 2.0, 200 + k) - 1.0
        # una esquina mas mordida (cada dibujo la suya)
        ca, cb = [(0, 0), (15, 0), (0, 15), (15, 15), (7, 0), (0, 7)][k % 6]
        hondo += 5.0 * np.clip(1 - np.hypot(U - ca, W - cb) / 9.0, 0, 1)
        hondo = np.clip(np.round(hondo), 0, 12).astype(int)
        I = np.arange(R)
        if cara == "up":
            quita = I[None, :, None] >= (R - hondo)[:, None, :]          # [x, y, z]: y desde arriba
        elif cara == "north":
            quita = I[None, None, :] < hondo[:, :, None]                 # [x, y, z]: z desde el norte (u = x, w = y)
        elif cara == "south":
            quita = I[None, None, :] >= (R - hondo)[:, :, None]
        elif cara == "east":
            quita = I[:, None, None] >= (R - hondo)[None, :, :]          # [x, y, z]: x desde el este (u = y, w = z)
        else:  # west
            quita = I[:, None, None] < hondo[None, :, :]
        v[quita] = 0
        if not v.any() or v.all():
            v[0:2, 14:16, 0:2] = 0
        p = self.fam.pieza(v)
        self._rotas[clave] = p
        return p

    def bordes(self, prob=0.6, caja=None):
        """Los sillares al borde de lo quitado: con `prob`, una pieza rota por la cara que da al hueco."""
        o = self.o
        ids = {o.indice[s]: m for s, m in self.piedras.items() if s in o.indice}
        if not ids:
            return 0
        V = o.v
        piedra = np.isin(V, list(ids))
        vac = self.vaciado
        n = 0
        hechos = np.zeros(V.shape, bool)
        for cara, (dx, dy, dz) in CARAS.items():
            vecino = np.zeros_like(vac)
            sx = slice(max(0, -dx), V.shape[0] - max(0, dx))
            sy = slice(max(0, -dy), V.shape[1] - max(0, dy))
            sz = slice(max(0, -dz), V.shape[2] - max(0, dz))
            tx = slice(max(0, dx), V.shape[0] + min(0, dx) if dx < 0 else V.shape[0])
            ty = slice(max(0, dy), V.shape[1] + min(0, dy) if dy < 0 else V.shape[1])
            tz = slice(max(0, dz), V.shape[2] + min(0, dz) if dz < 0 else V.shape[2])
            vecino[sx, sy, sz] = vac[tx, ty, tz]
            m = piedra & vecino & ~hechos
            for (i, j, k) in np.argwhere(m):
                if self.rng.random() > prob:
                    continue
                ni, nj, nk = i + dx, j + dy, k + dz
                if not (0 <= ni < V.shape[0] and 0 <= nj < V.shape[1] and 0 <= nk < V.shape[2]) or V[ni, nj, nk] != AIRE:
                    continue
                ranura = ids.get(int(V[i, j, k]))
                if ranura is None:
                    continue
                p = self.pieza_rota(ranura, cara, int(self.rng.integers(6)))
                V[i, j, k] = o.estado(self.fam.id, pieza=p)
                hechos[i, j, k] = True
                n += 1
        self.n_rotas += n
        return n

    # ------------------------------------------------------------------ las tallas
    def quitar_ranura(self, caja, ranura):
        """Las tallas de la caja sin los voxeles de una ranura (el chorro de la fuente seca): cada una pasa a la pieza sin
        eso (o a aire si no le queda nada)."""
        o, fam = self.o, self.fam
        x0, y0, z0, x1, y1, z1 = caja
        n = 0
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    b, props = leer_texto(o.que(x, y, z))
                    if b != "darkcraft:" + fam.id or "pieza" not in props:
                        continue
                    vox = fam.piezas[int(props["pieza"])].copy()
                    if not (vox == ranura).any():
                        continue
                    vox[vox == ranura] = 0
                    if vox.any():
                        o.poner(x, y, z, fam.id, pieza=fam.pieza(vox))
                    else:
                        o.poner(x, y, z, "minecraft:air")
                    n += 1
        return n

    def descabezar(self, cerca):
        """La estatua sin cabeza: en la columna de `cerca` (y la de delante), la talla mas alta pierde lo de encima de un
        corte roto a media altura."""
        o, fam = self.o, self.fam
        x, y, z = cerca
        mejor = None
        for zz in (z, z + 1):
            for yy in range(y + 6, y - 4, -1):
                b, props = leer_texto(o.que(x, yy, zz))
                if b == "darkcraft:" + fam.id and "pieza" in props:
                    if mejor is None or yy > mejor[1]:
                        mejor = (x, yy, zz, int(props["pieza"]))
                    break
        if mejor is None:
            return False
        x, yy, zz, p = mejor
        vox = fam.piezas[p].copy()
        U, W = np.meshgrid(np.arange(R), np.arange(R), indexing="ij")
        corte = 6 + 5 * ruido2(U + 0.5, W + 0.5, 4.0, 300) + 0.25 * (U - 8)
        I = np.arange(R)
        vox[I[None, :, None] >= corte[:, None, :]] = 0
        o.poner(x, yy, zz, fam.id, pieza=fam.pieza(vox)) if vox.any() else o.poner(x, yy, zz, "minecraft:air")
        return True

    # ------------------------------------------------------------------ las raices
    def raices(self, prob=0.1):
        """Raices que cuelgan (1 a 3) de los sillares que han quedado de techo sobre lo quitado."""
        o = self.o
        V = o.v
        ids = [o.indice[st] for st in self.piedras if st in o.indice]
        if not ids:
            return 0
        encima = np.zeros_like(V)
        encima[:, :-1, :] = V[:, 1:, :]
        cand = (V == AIRE) & self.vaciado & np.isin(encima, ids)
        n = 0
        for (i, j, k) in np.argwhere(cand):
            if self.rng.random() > prob:
                continue
            largo = 1 + int(self.rng.integers(3))
            fin = j
            while fin - 1 >= 0 and j - fin + 1 < largo and V[i, fin - 1, k] == AIRE:
                fin -= 1
            for jj in range(j, fin - 1, -1):
                V[i, jj, k] = o.estado("raices_colgantes", punta="true" if jj == fin else "false")
                n += 1
        return n

    # ------------------------------------------------------------------ la hiedra que cuelga
    def hiedra_colgante(self, prob=0.06, largo=(3, 12), caja=None):
        """Matas de hiedra que cuelgan de lo alto de los muros de piedra (de la ultima hilada hacia abajo, pegadas a la cara
        del muro mientras haya muro y aire delante)."""
        o = self.o
        V = o.v
        ids = [o.indice[st] for st in self.piedras if st in o.indice]
        if not ids:
            return 0
        piedra = np.isin(V, ids)
        n = 0
        x0, y0, z0, x1, y1, z1 = caja or (o.x0, o.y0, o.z0, o.x0 + o.sx - 1, o.y0 + o.sy - 1, o.z0 + o.sz - 1)
        for cara, dx, dz in DIRS:
            # el aire de delante de una piedra que es la de arriba del muro (encima no hay piedra) y encima del aire, aire
            pi = np.zeros_like(piedra)
            sx = slice(max(0, -dx), V.shape[0] - max(0, dx))
            sz = slice(max(0, -dz), V.shape[2] - max(0, dz))
            tx = slice(max(0, dx), V.shape[0] + min(0, dx) if dx < 0 else V.shape[0])
            tz = slice(max(0, dz), V.shape[2] + min(0, dz) if dz < 0 else V.shape[2])
            pi[sx, :, sz] = piedra[tx, :, tz]                  # la piedra de al lado (hacia `cara`)
            pi_arriba = np.zeros_like(pi)
            pi_arriba[:, :-1, :] = pi[:, 1:, :]
            cand = (V == AIRE) & pi & ~pi_arriba
            for (i, j, k) in np.argwhere(cand):
                x, y, z = o.x0 + i, o.y0 + j, o.z0 + k
                if not (x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1) or self.rng.random() > prob:
                    continue
                L = int(self.rng.integers(largo[0], largo[1] + 1))
                for m in range(L):
                    jj = j - m
                    if jj < 0 or V[i, jj, k] != AIRE or not pi[i, jj, k]:
                        break
                    if m > 2 and self.rng.random() < 0.12:
                        continue          # (algun hueco)
                    props = {"north": "false", "south": "false", "east": "false", "west": "false", "up": "false"}
                    props[cara] = "true"
                    V[i, jj, k] = o.estado("hiedra", **props)
                    n += 1
        return n

