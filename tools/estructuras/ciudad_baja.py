"""La ciudad baja de la Ciudad Portuaria (parte 10q; respuestas 25, 27, 32 y 45 del formulario de 50; ver `casas.py`): las casas en la
franja llana del puerto, detras del paseo del muelle (`puerto.py`), de la orilla hasta el pie del acantilado y de las gradas.

Todo se mide desde el frente de la costa (`d`, + tierra adentro; el terreno de `puerto_terreno.npz`):

- **las filas de casas**: la del muelle (de 16 a 26: las tiendas y tabernas que dan al paseo), y detras, de dos en dos y
  espalda con espalda con un callejon entre ellas, las de la calle mayor, la del medio y la de atras; la ultima, al pie del
  acantilado, con los huertos detras;
- **las calles** de norte a sur: la calle mayor (de 27 a 33), la del medio (de 56 a 62) y la de atras (de 82 a 88: la del
  puente de atras del canal), de adoquines; y las que bajan al muelle, de este a oeste, una frente a cada pantalan (5 de
  ancho); los puentes del canal de las calles nuevas (en `puerto.py`);
- **la plaza del mercado** frente al pantalan del medio, con la fuente, los puestos con sus toldos y bancos;
- **los pozos** en algunos cruces, las farolas en los cruces y en la plaza, y en los huertos de atras arboles, setos y
  flores.

    python3 tools/estructuras/ciudad_baja.py

Escribe `src/main/resources/darkcraft/estructuras/puerto_ciudad.bin` (lo pone el generador: `mapa/Estructuras`).
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from obra import Obra  # noqa: E402
from puerto import Terreno, Puerto, P_TIRA, P_MUESCA, CAUCE, CAE, POZA, SUELO  # noqa: E402
from casas import Casa, PINTURAS, OPUESTO  # noqa: E402

X0, Z0, SX, SZ = 11000, -4232, 300, 910
Y0, SY = 60, 72

# las filas: (nombre, hacia donde dan, d de delante, d de atras) -- d crece tierra adentro
FILAS = (("muelle", "east", 16, 26), ("mayor", "east", 34, 43), ("medio_e", "west", 46, 55), ("medio_o", "east", 63, 71),
         ("atras_e", "west", 74, 81), ("atras_o", "east", 89, 99))
CALLES = ((27, 33), (56, 62), (82, 88))                     # de norte a sur: la mayor, la del medio y la de atras
CALLEJONES = ((44, 45), (72, 73))
PANTALANES = (-4130, -4050, -3970, -3840, -3770, -3700, -3630, -3560)
CRUCES = PANTALANES + (-4205, -3490, -3420)                 # las calles que bajan al muelle (z del eje), de 5 de ancho
PLAZA = (-3736, -3664, 16, 55)                              # la plaza del mercado: z de, z a, d de, d a
TIENDAS_FILA = {"muelle": 0.55, "mayor": 0.4, "medio_e": 0.12, "medio_o": 0.15, "atras_e": 0.1, "atras_o": 0.25}


def dilatar(m, r):
    """La mascara crecida r celdas (en cruz, r veces)."""
    out = m.copy()
    for _ in range(r):
        o = out.copy()
        o[1:, :] |= out[:-1, :]
        o[:-1, :] |= out[1:, :]
        o[:, 1:] |= out[:, :-1]
        o[:, :-1] |= out[:, 1:]
        out = o
    return out


class Ciudad:
    def __init__(self, t, semilla=1010, puerto=None):
        self.t = t
        self.o = Obra("puerto_ciudad", X0, Y0, Z0, SX, SY, SZ)
        self.rng = np.random.default_rng(semilla)
        self.casas = []
        t_ok = (t.p == P_TIRA) & (t.y == SUELO) & ((t.fl & (CAUCE | CAE | POZA)) == 0)
        agua = (t.fl & (CAUCE | POZA | CAE)) != 0
        lejos_agua = ~dilatar(agua, 5)
        lejos_muesca = ~dilatar(t.p == P_MUESCA, 6)
        # lo que ya pone el puerto (`puerto.py`: el paseo, las orillas del canal y sus puentes): no se toca
        ob = puerto if puerto is not None else Puerto(t).hacer()
        del_puerto = np.zeros_like(t_ok)
        k0 = SUELO - ob.y0
        hay = (ob.v[:, k0:, :] > 0).any(axis=1)
        xs, zs = np.nonzero(hay)
        for i, k in zip(xs, zs):
            x, z = int(i + ob.x0), int(k + ob.z0)
            if 0 <= x - t.x0 < t.w and 0 <= z - t.z0 < t.h:
                del_puerto[x - t.x0, z - t.z0] = True
        self.del_puerto = del_puerto
        self.suelo = t_ok & lejos_agua & lejos_muesca & ~del_puerto   # donde se puede construir
        self.pisable = t_ok & ~del_puerto                       # donde se puede empedrar
        self.ocupado = np.zeros_like(t_ok)                      # lo que ocupan las casas (con su voladizo) y lo demas
        self.sin_empedrar = np.zeros_like(t_ok)                 # lo que no se empiedra: las casas (sin el voladizo), la
        #                                                         fuente y los pozos

    # ------------------------------------------------------------------ utilidades
    def i(self, x, z):
        return x - self.t.x0, z - self.t.z0

    def dentro_t(self, x, z):
        return 0 <= x - self.t.x0 < self.t.w and 0 <= z - self.t.z0 < self.t.h

    def d(self, x, z):
        return float(self.t.d[x - self.t.x0, z - self.t.z0])

    def x_de(self, d, z):
        """La x de la fila z donde el frente queda a d (d crece hacia el oeste)."""
        k = z - self.t.z0
        fila = self.t.d[:, k]
        ok = self.t.p[:, k] == P_TIRA
        cand = np.nonzero(ok & (np.abs(fila - d) < 0.75))[0]
        if len(cand) == 0:
            return None
        return int(cand[np.argmin(np.abs(fila[cand] - d))] + self.t.x0)

    def en_cruce(self, z):
        return any(abs(z - zc) <= 2 for zc in CRUCES)

    def en_plaza(self, x, z):
        za, zb, da, db = PLAZA
        return za <= z <= zb and da - 0.5 <= self.d(x, z) <= db + 0.5 if self.dentro_t(x, z) else False

    # ------------------------------------------------------------------ las casas
    def filas(self):
        t = self.t
        zs = range(t.z0 + 2, t.z0 + t.h - 2)
        for (nombre, cara, d0, d1) in FILAS:
            tramo = []
            for z in zs:
                xa, xb = self.x_de(d0, z), self.x_de(d1, z)
                ok = xa is not None and xb is not None and not self.en_cruce(z)
                if ok:
                    for x in range(min(xa, xb), max(xa, xb) + 1):
                        if not self.suelo[x - t.x0, z - t.z0] or self.en_plaza(x, z):
                            ok = False
                            break
                if ok:
                    tramo.append(z)
                    continue
                if len(tramo) >= 5:
                    self.repartir(nombre, cara, d0, d1, tramo[0], tramo[-1])
                tramo = []
            if len(tramo) >= 5:
                self.repartir(nombre, cara, d0, d1, tramo[0], tramo[-1])

    def repartir(self, fila, cara, d0, d1, za, zb):
        """Un tramo de fila de za a zb: casas de 5 a 9 de ancho, juntas; lo que sobra (menos de 5), un callejon."""
        r = self.rng
        largo = zb - za + 1
        anchos = []
        resto = largo
        while resto >= 5:
            w = int(r.integers(5, 10))
            if resto - w < 5 and resto - w != 0:
                w = resto if resto <= 9 else resto - 5
            w = min(w, resto)
            anchos.append(w)
            resto -= w
        z = za + resto // 2
        for k, w in enumerate(anchos):
            self.casa(fila, cara, d0, d1, z, w, libres=(k == 0, k == len(anchos) - 1))
            z += w

    def casa(self, fila, cara, d0, d1, za, ancho, libres):
        r = self.rng
        zs = range(za, za + ancho)
        if cara == "east":
            xs_f = [self.x_de(d0, z) for z in zs]
            xs_b = [self.x_de(d1, z) for z in zs]
            if None in xs_f or None in xs_b:
                return
            xf, xb = min(xs_f), max(xs_b)
            fondo = xf - xb + 1
        else:
            xs_f = [self.x_de(d1, z) for z in zs]
            xs_b = [self.x_de(d0, z) for z in zs]
            if None in xs_f or None in xs_b:
                return
            xf, xb = max(xs_f), min(xs_b)
            fondo = xb - xf + 1
        if fondo < 7:
            return
        fondo = min(fondo, 12)
        pisos = int(r.choice([1, 2, 2, 3] if fila != "muelle" else [2, 2, 3, 3]))
        q = r.random()
        estilo = "entramado" if q < 0.62 else ("piedra" if q < 0.82 else "enlucido")
        tejado = "frontal" if r.random() < 0.78 or ancho >= 9 else "lateral"
        tienda = None
        if ancho >= 6 and r.random() < TIENDAS_FILA[fila]:
            tienda = r.choice(["taberna", "pescaderia", "tienda", "panaderia", "herreria"] if fila != "muelle" else
                              ["taberna", "pescaderia", "pescaderia", "tienda", "taberna"])
        c = Casa(self.o, xf, za, ancho, fondo, cara, pisos, np.random.default_rng(int(r.integers(1 << 30))), estilo=estilo,
                 tejado=tejado, voladizo=1 if estilo != "piedra" else 0, pintura=str(r.choice(PINTURAS)), tienda=tienda,
                 libres=libres, glicinia=r.random() < 0.22,
                 bandera=r.random() < (0.3 if fila in ("muelle", "mayor") else 0.12),
                 gallardete=r.random() < (0.25 if fila == "muelle" or any(libres) else 0.08))
        c.hacer()
        self.casas.append(c)
        sg = -1 if cara == "east" else 1
        for z in zs:
            for v in range(-1, fondo):
                x = xf + sg * v
                if self.dentro_t(x, z):
                    self.ocupado[x - self.t.x0, z - self.t.z0] = True
                    if v >= 0:
                        self.sin_empedrar[x - self.t.x0, z - self.t.z0] = True

    # ------------------------------------------------------------------ las calles y la plaza
    def calles(self):
        """Los adoquines en todo lo pisable de la franja que no es casa (de 15 del frente hacia dentro, hasta los huertos)."""
        t = self.t
        D = t.d
        zona = self.pisable & (D >= 15) & ~self.sin_empedrar
        calle = zona & (D < 100)
        xs, zs = np.nonzero(calle)
        for i, k in zip(xs, zs):
            x, z = int(i + t.x0), int(k + t.z0)
            self.o.poner(x, SUELO, z, "adoquin_puerto")

    def huertos(self):
        """Lo de detras de la ultima fila (hasta el acantilado): huertos con setos, frutales, flores y hierba."""
        t = self.t
        r = self.rng
        zona = self.pisable & (t.d >= 100) & ~self.ocupado & self.suelo
        xs, zs = np.nonzero(zona)
        for i, k in zip(xs, zs):
            x, z = int(i + t.x0), int(k + t.z0)
            q = r.random()
            if q < 0.012 and self.libre_alrededor(x, z, 3):
                self.frutal(x, z)
            elif q < 0.12:
                self.o.poner(x, SUELO + 1, z, str(r.choice(["hierba_alta_verde", "flores_prado", "trebol", "helecho"])))
        # los setos: a lo largo de los huertos, cada 24 de z, una hilera de hojas de roble de 1 de alto
        for zc in range(t.z0 + 12, t.z0 + t.h, 24):
            for i in range(t.w):
                x = i + t.x0
                if 0 <= zc - t.z0 < t.h and zona[i, zc - t.z0] and r.random() < 0.85:
                    self.o.poner(x, SUELO + 1, zc, "hojas_roble")

    def libre_alrededor(self, x, z, r):
        t = self.t
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                xx, zz = x + dx, z + dz
                if not self.dentro_t(xx, zz) or self.ocupado[xx - t.x0, zz - t.z0] or not self.suelo[xx - t.x0, zz - t.z0]:
                    return False
        return True

    def frutal(self, x, z):
        """Un frutal pequeño: el tronco de roble de 3 y la copa de hojas redonda."""
        r = self.rng
        alto = int(r.integers(3, 5))
        for y in range(SUELO + 1, SUELO + 1 + alto):
            self.o.poner(x, y, z, "tronco_roble", axis="y")
        yc = SUELO + alto
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                for dy in range(0, 3):
                    if dx * dx + dz * dz + (dy - 1) ** 2 * 1.6 <= 5.2 and r.random() < 0.92:
                        if not (dx == 0 and dz == 0 and dy == 0):
                            self.o.poner(x + dx, yc + dy, z + dz, "hojas_roble")
        for (dx, dz) in ((2, 1), (-1, 2), (-2, -1), (1, -2)):
            if r.random() < 0.5:
                self.o.poner(x + dx, yc + 2, z + dz, "racimo_roble")

    def plaza(self):
        """La plaza del mercado: la fuente en medio (el pilon de 5 x 5 con su borde y la columna con el agua), cuatro filas de
        puestos con toldos de colores y genero, bancos y farolas."""
        t = self.t
        r = self.rng
        za, zb, da, db = PLAZA
        zc = (za + zb) // 2
        xc = self.x_de((da + db) / 2, zc)
        if xc is None:
            return
        # la fuente: pilon hundido de 5 x 5 con el agua a ras, el borde de muro y la columna con el remate
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                x, z = xc + dx, zc + dz
                borde = max(abs(dx), abs(dz)) == 3
                if borde:
                    self.o.poner(x, SUELO, z, "sillar_puerto")
                    self.o.poner(x, SUELO + 1, z, "sillar_puerto_muro")
                else:
                    self.o.poner(x, SUELO - 1, z, "sillar_puerto")
                    self.o.poner(x, SUELO, z, "minecraft:water")
                    self.o.poner(x, SUELO + 1, z, "minecraft:air")
        for y in range(SUELO, SUELO + 4):
            self.o.poner(xc, y, zc, "sillar_puerto_muro" if y > SUELO + 1 else "sillar_puerto")
        self.o.poner(xc, SUELO + 4, zc, "sillar_puerto_losa", type="bottom")
        for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            self.o.poner(xc + dx, SUELO + 1, zc + dz, "minecraft:water")
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                self.ocupado[xc + dx - t.x0, zc + dz - t.z0] = True
                self.sin_empedrar[xc + dx - t.x0, zc + dz - t.z0] = True
        # los puestos: en filas a los lados de la fuente (de este a oeste), de 3 x 2 con toldo de 5 x 2 sobre postes
        colores = ["rojo", "azul", "verde", "ocre"]
        k = 0
        for zp in (za + 6, za + 16, zb - 16, zb - 6):
            for d in range(da + 6, db - 4, 9):
                x = self.x_de(d, zp)
                if x is None:
                    continue
                if any(self.ocupado[xx - t.x0, zz - t.z0] for xx in range(x - 1, x + 2) for zz in range(zp - 2, zp + 4)
                       if self.dentro_t(xx, zz)):
                    continue
                self.puesto(x, zp, colores[k % 4], r)
                k += 1
        # bancos y farolas
        for (dx, dz) in ((-6, 0), (6, 0), (0, -6), (0, 6)):
            x, z = xc + dx, zc + dz
            if self.dentro_t(x, z) and not self.ocupado[x - t.x0, z - t.z0]:
                self.o.poner(x, SUELO + 1, z, "banco_roble", facing="east" if dz else "north")
        for (dx, dz) in ((-5, -5), (5, 5), (-5, 5), (5, -5)):
            x, z = xc + dx, zc + dz
            self.o.poner(x, SUELO + 1, z, "farola")
            self.o.poner(x, SUELO + 2, z, "minecraft:air")

    def puesto(self, x, z, color, r):
        """Un puesto de la plaza (de norte a sur, de cara al este): el mostrador de losas de roble con el genero, cajas detras,
        cuatro postes de valla y el toldo de 5 x 2 encima."""
        genero = r.choice([("caja_pescado", "caja_pescado", "caja_pescado"), ("cesta", "sacos", "cesta"),
                           ("frascos", "cesta", "sacos"), ("sacos", "sacos", "cesta")])
        for i, zz in enumerate(range(z, z + 3)):
            self.o.poner(x, SUELO + 1, zz, "madera_roble_losa", type="top")
            self.o.poner(x, SUELO + 2, zz, genero[i], facing="east")
            if i != 1:
                self.o.poner(x - 1, SUELO + 1, zz, "caja")
        for zz in range(z - 1, z + 4):
            for xx in (x, x - 1):
                self.o.poner(xx, SUELO + 4, zz, f"toldo_{color}", facing="east")
        for zz in (z - 1, z + 3):
            for xx in (x, x - 1):
                for y in (SUELO + 1, SUELO + 2, SUELO + 3):
                    self.o.poner(xx, y, zz, "madera_roble_valla")
        for zz in range(z - 2, z + 5):
            for xx in range(x - 2, x + 2):
                if self.dentro_t(xx, zz):
                    self.ocupado[xx - self.t.x0, zz - self.t.z0] = True

    def pozos_y_farolas(self):
        """En los cruces de las calles de norte a sur con las que bajan al muelle: un pozo (en uno de cada tres) o una farola
        en cada esquina."""
        t = self.t
        k = 0
        for zc in CRUCES:
            for (da, db) in CALLES:
                dm = (da + db) / 2
                x = self.x_de(dm, zc)
                if x is None or not self.libre_alrededor(x, zc, 2):
                    continue
                k += 1
                if k % 3 == 0:
                    self.pozo(x, zc)
                else:
                    for (dx, dz) in ((-3, -3), (3, 3)):
                        xx, zz = x + dx, zc + dz
                        if self.dentro_t(xx, zz) and self.pisable[xx - t.x0, zz - t.z0] and not self.ocupado[xx - t.x0, zz - t.z0]:
                            self.o.poner(xx, SUELO + 1, zz, "farola")
                            self.o.poner(xx, SUELO + 2, zz, "minecraft:air")
                            self.ocupado[xx - t.x0, zz - t.z0] = True

    def pozo(self, x, z):
        """Un pozo de 3 x 3: el brocal de muro, el agua abajo, dos postes de roble con el travesaño, la cadena con el cubo
        (un barril pequeño no: la cadena sola) y el tejadillo de pizarra azul."""
        t = self.t
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                xx, zz = x + dx, z + dz
                if dx == 0 and dz == 0:
                    for y in range(SUELO - 4, SUELO + 1):
                        self.o.poner(xx, y, zz, "minecraft:water" if y < SUELO - 1 else "minecraft:air")
                    self.o.poner(xx, SUELO - 5, zz, "sillar_puerto")
                else:
                    self.o.poner(xx, SUELO, zz, "sillar_puerto")
                    self.o.poner(xx, SUELO + 1, zz, "sillar_puerto_muro")
                self.ocupado[xx - t.x0, zz - t.z0] = True
                self.sin_empedrar[xx - t.x0, zz - t.z0] = True
        for dz in (-1, 1):
            for y in (SUELO + 2, SUELO + 3):
                self.o.poner(x, y, z + dz, "madera_roble_valla")
        self.o.poner(x, SUELO + 4, z - 1, "viga_roble", axis="z")
        self.o.poner(x, SUELO + 4, z, "viga_roble", axis="z")
        self.o.poner(x, SUELO + 4, z + 1, "viga_roble", axis="z")
        self.o.poner(x, SUELO + 3, z, "cadena_hierro")
        self.o.poner(x, SUELO + 2, z, "cadena_hierro")
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                self.o.poner(x + dx, SUELO + 5, z + dz, "pizarra_azul_losa", type="bottom")

    # ------------------------------------------------------------------ hacer
    def hacer(self):
        self.plaza()
        self.filas()
        self.pozos_y_farolas()
        self.calles()
        self.huertos()
        self.o.unir()
        return self.o


def main():
    t = Terreno()
    c = Ciudad(t)
    o = c.hacer()
    print("casas:", len(c.casas), "bloques:", o.cuantos(), "paleta:", len(o.paleta))
    if "--no-guardar" not in sys.argv:
        print(o.guardar())
    return c


if __name__ == "__main__":
    main()
