"""Las gradas de la Ciudad Portuaria (parte 10r; respuestas 25 y 27 del formulario de 50: "las casas que suben por la ladera,
como en la imagen"): las once gradas de `mapa/Puerto.java` (terrazas de 15 en 15, de 82 a 237, al norte del rio, entre la
tira y lo alto), cada una con su fila de casas al borde (`casas.py`: dan a la calle de la grada y la fachada de atras, con
todas sus ventanas, postigos y flores, se ve desde el mar), la calle empedrada entre las casas y el muro de la grada de arriba,
el pretil donde no hay casas, farolas y, de grada en grada (y desde la tira, detras de la ciudad baja, a la primera),
escaleras de piedra pegadas al muro (con su pretil y un rellano arriba; las casas de la grada de arriba dejan el paso libre).

    python3 tools/estructuras/gradas.py

Escribe `src/main/resources/darkcraft/estructuras/puerto_gradas.bin` (lo pone el generador: `mapa/Estructuras`). El terreno,
de `alto_terreno.npz` (de `ProbarTerreno puerto`, mas ancho que el de `puerto_terreno.npz`: hasta lo alto).
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from obra import Obra  # noqa: E402
from puerto import Terreno, P_GRADA, P_TIRA, CAUCE, CAE, POZA, SUELO  # noqa: E402
from casas import Casa, PINTURAS  # noqa: E402

TERRENO = os.path.join(AQUI, "alto_terreno.npz")
X0, Z0, SX, SZ = 10830, -4272, 420, 345
Y0, SY = 78, 192
GRADAS = range(1, 12)


class Gradas:
    def __init__(self, t, semilla=2020):
        self.t = t
        self.o = Obra("puerto_gradas", X0, Y0, Z0, SX, SY, SZ)
        self.rng = np.random.default_rng(semilla)
        self.casas = []
        self.escaleras = []
        self.malo = (t.fl & (CAUCE | CAE | POZA)) != 0
        self.ocupado = np.zeros((t.w, t.h), bool)
        self.y = {0: SUELO}
        for k in GRADAS:
            m = (t.g == k) & (t.p == P_GRADA)
            self.y[k] = int(np.median(t.y[m])) if m.any() else None

    # ------------------------------------------------------------------ la banda de cada grada
    def banda(self, k, z):
        """(xa, xb): el tramo mas largo de la grada k en la fila z (xa al pie del muro de la de arriba, al oeste; xb al borde,
        sobre la de abajo, al este), o None."""
        t = self.t
        kk = z - t.z0
        if not 0 <= kk < t.h:
            return None
        tipo = P_GRADA if k > 0 else P_TIRA
        m = (t.g[:, kk] == k) & (t.p[:, kk] == tipo) & (t.y[:, kk] == self.y[k]) & ~self.malo[:, kk]
        xs = np.nonzero(m)[0]
        if len(xs) == 0:
            return None
        cortes = np.nonzero(np.diff(xs) > 1)[0]
        tramos = np.split(xs, cortes + 1)
        # (la tira: el tramo de mas al oeste, el del pie de la primera grada; las gradas: el mas largo)
        mejor = tramos[0] if k == 0 else max(tramos, key=len)
        if k == 0 and len(mejor) > 30:
            mejor = mejor[:30]
        return int(mejor[0] + t.x0), int(mejor[-1] + t.x0)

    def filas_z(self, k):
        t = self.t
        if k == 0:
            return self.filas_z(1)
        m = (t.g == k) & (t.p == P_GRADA)
        zs = np.nonzero(m.any(axis=0))[0]
        return int(zs.min() + t.z0), int(zs.max() + t.z0)

    # ------------------------------------------------------------------ las escaleras
    def escaleras_de(self, k):
        """Las escaleras de la grada k a la k + 1: pegadas al muro de la de arriba (al oeste de la calle de la k), subiendo
        hacia el sur de escalon en escalon y con el rellano arriba; tres por grada, en sitios distintos de una grada a otra."""
        if k + 1 not in self.y or self.y[k + 1] is None:
            return []
        za, zb = self.filas_z(k)
        sube = self.y[k + 1] - self.y[k]
        out = []
        for f in ((0.22, 0.55, 0.85) if k % 2 else (0.35, 0.68, 0.95)):
            zs = int(za + (zb - za) * f)
            filas = list(range(zs - sube + 1, zs + 1))
            bandas = [self.banda(k, z) for z in filas]
            arriba = [self.banda(k + 1, z) for z in (zs - 1, zs, zs + 1)]
            if None in bandas or None in arriba:
                continue
            x_s = max(b[0] for b in bandas)
            if any(b[1] - x_s < 9 for b in bandas):
                continue
            out.append((k, zs, x_s, filas, bandas))
        return out

    def escalera(self, k, zs, x_s, filas, bandas):
        """La escalera de piedra: 3 de ancho junto al muro (con el relleno hasta el muro), escalon a escalon hacia el sur, el
        pretil de muro por fuera y el rellano a la altura de la grada de arriba."""
        y0, y1 = self.y[k], self.y[k + 1]
        t = self.t
        for i, (z, (xa, xb)) in enumerate(zip(filas, bandas)):
            ultimo = i == len(filas) - 1
            ytop = y0 + 1 + i if not ultimo else y1
            for x in range(xa, x_s + 4):
                for y in range(y0 + 1, ytop):
                    self.o.poner(x, y, z, "sillar_puerto")
                if x <= x_s + 2:
                    if ultimo or x < x_s:
                        self.o.poner(x, ytop, z, "losas_puerto")
                    else:
                        self.o.poner(x, ytop, z, "sillar_puerto_escalera", facing="south", half="bottom", shape="straight")
                    for y in range(ytop + 1, ytop + 4):
                        self.o.poner(x, y, z, "minecraft:air")
                else:
                    self.o.poner(x, ytop, z, "sillar_puerto")
                    self.o.poner(x, ytop + 1, z, "sillar_puerto_muro")
                self.ocupado[x - t.x0, z - t.z0] = True
        # el rellano sigue hasta el borde de la grada de arriba (lo de mas al oeste, a su altura)
        self.escaleras.append((k, zs, x_s))

    # ------------------------------------------------------------------ las casas
    def filas_casas(self, k, huecos):
        """La fila de casas al borde de la grada k (dan al oeste, a la calle; la de atras se ve desde el mar), en tramos sin los
        huecos de las escaleras que llegan."""
        za, zb = self.filas_z(k)
        tramo = []
        for z in range(za, zb + 1):
            b = self.banda(k, z)
            ok = b is not None and b[1] - b[0] + 1 >= 13 and not any(abs(z - h) <= 2 for h in huecos)
            if ok:
                tramo.append(z)
                continue
            if len(tramo) >= 5:
                self.repartir(k, tramo[0], tramo[-1])
            tramo = []
        if len(tramo) >= 5:
            self.repartir(k, tramo[0], tramo[-1])

    def repartir(self, k, za, zb):
        r = self.rng
        largo = zb - za + 1
        anchos, resto = [], largo
        while resto >= 5:
            w = int(r.integers(5, 10))
            if resto - w < 5 and resto - w != 0:
                w = resto if resto <= 9 else resto - 5
            w = min(w, resto)
            anchos.append(w)
            resto -= w
        z = za + resto // 2
        for i, w in enumerate(anchos):
            self.casa(k, z, w, libres=(i == 0, i == len(anchos) - 1))
            z += w

    def casa(self, k, za, ancho, libres):
        r = self.rng
        t = self.t
        zs = range(za, za + ancho)
        bandas = [self.banda(k, z) for z in zs]
        if None in bandas:
            return
        x_borde = min(b[1] for b in bandas)            # la pared de atras, al borde
        x_muro = max(b[0] for b in bandas)             # el pie del muro de la grada de arriba
        fondo = min(10, x_borde - x_muro + 1 - 5)      # (la calle, de 5 por lo menos)
        if fondo < 7:
            return
        fondo = int(r.integers(7, fondo + 1))
        xf = x_borde - fondo + 1                       # la fachada, al oeste
        pisos = int(r.choice([1, 2, 2, 3]))
        q = r.random()
        estilo = "entramado" if q < 0.5 else ("piedra" if q < 0.8 else "enlucido")
        tienda = None
        if ancho >= 6 and r.random() < 0.15:
            tienda = str(r.choice(["taberna", "tienda", "panaderia"]))
        c = Casa(self.o, xf, za, ancho, fondo, "west", pisos, np.random.default_rng(int(r.integers(1 << 30))), estilo=estilo,
                 tejado="frontal" if r.random() < 0.8 or ancho >= 9 else "lateral",
                 voladizo=1 if estilo != "piedra" else 0, pintura=str(r.choice(PINTURAS)), tienda=tienda, libres=libres,
                 glicinia=r.random() < 0.18, bandera=r.random() < 0.15, gallardete=r.random() < 0.2,
                 base=self.y[k], vista_atras=True)
        c.hacer()
        self.casas.append(c)
        for z in zs:
            for x in range(xf - 1, x_borde + 1):
                self.ocupado[x - t.x0, z - t.z0] = True

    # ------------------------------------------------------------------ las calles, el pretil y las farolas
    def calles(self, k):
        """Lo que queda de la grada: empedrado; el pretil de muro en el borde donde no hay casa (salvo junto a los rellanos de
        las escaleras que llegan) y una farola cada 18 junto al muro."""
        t = self.t
        y = self.y[k]
        za, zb = self.filas_z(k)
        rellanos = [zs for (kk, zs, _) in self.escaleras if kk + 1 == k]
        ultima = -100
        for z in range(za, zb + 1):
            b = self.banda(k, z)
            if b is None:
                continue
            xa, xb = b
            for x in range(xa, xb + 1):
                if self.ocupado[x - t.x0, z - t.z0]:
                    continue
                self.o.poner(x, y, z, "adoquin_puerto")
            if not self.ocupado[xb - t.x0, z - t.z0] and not any(abs(z - rz) <= 2 for rz in rellanos):
                self.o.poner(xb, y + 1, z, "sillar_puerto_muro")
            if z - ultima >= 18 and not self.ocupado[xa - t.x0, z - t.z0] and xb - xa >= 6:
                self.o.poner(xa + 1, y + 1, z, "farola")
                self.o.poner(xa + 1, y + 2, z, "minecraft:air")
                ultima = z

    def hacer(self):
        # primero las escaleras (las casas de la grada de arriba dejan el hueco donde llegan)
        for k in (0,) + tuple(GRADAS):
            for e in self.escaleras_de(k):
                self.escalera(*e)
        for k in GRADAS:
            if self.y[k] is None:
                continue
            huecos = [zs for (kk, zs, _) in self.escaleras if kk + 1 == k]
            self.filas_casas(k, huecos)
        for k in GRADAS:
            if self.y[k] is not None:
                self.calles(k)
        self.o.unir()
        return self.o


def main():
    t = Terreno(TERRENO)
    g = Gradas(t)
    o = g.hacer()
    print("casas:", len(g.casas), "escaleras:", len(g.escaleras), "bloques:", o.cuantos(), "paleta:", len(o.paleta))
    if "--no-guardar" not in sys.argv:
        print(o.guardar())
    return g


if __name__ == "__main__":
    main()
