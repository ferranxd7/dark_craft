"""La Ciudad Portuaria: el puerto (parte 10p; respuestas 25, 26, 29-32 y 45 del formulario de 50: "el puerto y el mercado",
"muelles de piedra y madera", "puestos y toldos, barriles, redes, cuerdas y cajas de pescado", "el faro", "faroles de
noche", el arbol aureo en azul en los estandartes; y "con un nivel de detalle extremo, que cuadre todo bien"). Una obra
(`obra.py`) encima del terreno del puerto (`mapa/Puerto.java`, parte 10o), que se lee de `puerto_terreno.bin.gz` (de
`ProbarTerreno puerto`: la cima, el agua, lo que es cada columna y lo lejos del frente):

- **el muelle**: el paramento de sillar desde el fondo de la darsena (musgoso hasta el agua), la albardilla de losas y el
  paseo de adoquines por todo el borde de la tira, del cabo al sur; norays cada 9, escaleras de hierro al agua cada 60;
- **el canal del Rio de Hiel**: sus orillas de piedra (los ribazos de tierra, rellenos) y dos puentes de piedra (el del paseo
  y el de la calle de detras);
- **los pantalanes**: de madera gris sobre pilotes (cada 4, con sus traviesas), con norays, cajas y rollos de cuerda y una
  farola en la punta;
- **el mercado**: puestos con toldos de colores entre el canal y el sur, con pescado, cestas, sacos y barriles;
- **el faro**: en la punta del cabo, la torre redonda de sillar con su galeria, la linterna de vidrio con el fuego y el
  tejadillo de pizarra azul con un gallardete;
- **las farolas** del paseo, cada 16.

    python3 tools/estructuras/puerto.py [--vistas carpeta]

Escribe `src/main/resources/darkcraft/estructuras/puerto_muelles.bin` (lo pone el generador: `mapa/Estructuras`).
"""
import gzip
import math
import os
import struct
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from obra import Obra, NADA  # noqa: E402

TERRENO = os.path.join(AQUI, "puerto_terreno.npz")

MAR = 64            # el agua llega hasta 63 (la superficie, a 64)
SUELO = 66          # el bloque de arriba de la tira (se anda a 67)
P_TIRA, P_GRADA, P_PARED, P_ALTO, P_MUESCA, P_PIE, P_MAR, P_GARGANTA = 1, 2, 3, 4, 5, 6, 7, 8
CAUCE, CAE, POZA = 1, 2, 4

# la caja de la obra
X0, Z0, SX, SZ = 10950, -4640, 520, 1400
Y0, SY = 44, 80


class Terreno:
    """El terreno del puerto, columna a columna (de `ProbarTerreno puerto`, guardado aqui en `puerto_terreno.npz`): `y` la
    cima (el bloque de arriba), `agua` el primero sin agua (MAR si hay mar: el agua hasta 63), `p` lo que es
    (`Puerto.P_*`), `g` la grada (0 la tira, 1 a 11, 12 lo alto), `fl` las banderas (cauce, cae, poza) y `d` lo lejos del
    frente (+ tierra adentro)."""

    def __init__(self, ruta=TERRENO):
        if ruta.endswith(".gz"):
            # lo que escribe el juego fuera del juego (`ProbarTerreno puerto`)
            with gzip.open(ruta, "rb") as f:
                self.x0, self.z0, self.w, self.h = struct.unpack(">iiii", f.read(16))
                dt = np.dtype([("y", ">i2"), ("a", ">i2"), ("p", "i1"), ("g", "i1"), ("fl", "u1"), ("d", ">f4"),
                               ("zf", ">f4")])
                a = np.frombuffer(f.read(), dtype=dt).reshape(self.h, self.w)
            self.y = a["y"].T.astype(int)
            self.agua = a["a"].T.astype(int)
            self.p = a["p"].T.astype(int)
            self.g = a["g"].T.astype(int)
            self.fl = a["fl"].T.astype(int)
            self.d = a["d"].T.astype(float)
            self.zf = a["zf"].T.astype(float)
        else:
            a = np.load(ruta)
            self.x0, self.z0 = int(a["origen"][0]), int(a["origen"][1])
            self.y = a["y"].astype(int)
            self.agua = a["agua"].astype(int)
            self.p = a["p"].astype(int)
            self.g = a["g"].astype(int) if "g" in a else np.zeros_like(self.p)
            self.fl = a["fl"].astype(int)
            self.d = a["d"].astype(float) / 8.0
            self.zf = a["zf"].astype(float)
            self.w, self.h = self.y.shape

    def guardar(self, ruta=TERRENO):
        """Lo guarda compacto (la d en octavos de bloque)."""
        np.savez_compressed(ruta, origen=np.array([self.x0, self.z0]), y=self.y.astype(np.int16), agua=self.agua.astype(np.int16),
                            p=self.p.astype(np.int8), g=self.g.astype(np.int8), fl=self.fl.astype(np.uint8),
                            d=np.clip(np.round(self.d * 8), -32000, 32000).astype(np.int16),
                            zf=np.round(self.zf).astype(np.int16))

    def i(self, x, z):
        return x - self.x0, z - self.z0

    def dentro(self, x, z):
        return 0 <= x - self.x0 < self.w and 0 <= z - self.z0 < self.h

    def cima(self, x, z):
        return int(self.y[x - self.x0, z - self.z0])

    def que(self, x, z):
        return int(self.p[x - self.x0, z - self.z0]) if self.dentro(x, z) else 0

    def mojado(self, x, z):
        """Si hay agua encima de la cima (el mar, el canal, las pozas)."""
        i, k = self.i(x, z)
        return self.agua[i, k] > self.y[i, k] + 1

    def lejos(self, x, z):
        return float(self.d[x - self.x0, z - self.z0])


LADOS = ((1, 0, "east"), (-1, 0, "west"), (0, 1, "south"), (0, -1, "north"))
OPUESTO = {"east": "west", "west": "east", "south": "north", "north": "south"}


class Puerto:
    def __init__(self, t):
        self.t = t
        self.o = Obra("puerto_muelles", X0, Y0, Z0, SX, SY, SZ)
        self.ocupado = set()      # (x, z) donde ya hay algo encima del suelo (no poner otra cosa)
        self.zonas_pantalan = []  # las z de cada pantalan (sin escaleras ni norays del muelle ahi)
        self.puentes = []

    def pon(self, x, y, z, bloque, **props):
        self.o.poner(x, y, z, bloque, **props)

    # ------------------------------------------------------------------ el muelle
    def borde(self):
        """Las columnas del borde del muelle: tira con el mar al lado (y hacia donde esta el mar)."""
        t = self.t
        out = []
        tira = (t.p == P_TIRA) & (t.y == SUELO) & ((t.fl & CAUCE) == 0)
        mar = (t.p == P_MAR) & (t.agua >= MAR)
        for dx, dz, lado in LADOS:
            vecino = np.roll(np.roll(mar, -dx, axis=0), -dz, axis=1)
            xs, zs = np.nonzero(tira & vecino)
            for i, k in zip(xs, zs):
                out.append((int(i + t.x0), int(k + t.z0), dx, dz, lado))
        return out

    def muelle(self):
        """El paramento del muelle, la albardilla y el paseo de adoquines."""
        t = self.t
        borde = self.borde()
        cols = {}
        for (x, z, dx, dz, lado) in borde:
            cols.setdefault((x, z), []).append((dx, dz, lado))
        self.cols_borde = cols
        # el paramento: de lo hondo del mar de al lado hasta 65; musgoso hasta el agua
        for (x, z), lados in cols.items():
            fondo = min(t.cima(x + dx, z + dz) for (dx, dz, _) in lados)
            for y in range(fondo - 1, SUELO):
                self.pon(x, y, z, "sillar_puerto_musgoso" if y <= MAR else "sillar_puerto")
        # la albardilla (el borde y el de detras) y el paseo de adoquines (hasta 14 del frente), y rellenar lo bajo
        tira = (t.p == P_TIRA) & ((t.fl & (CAUCE | POZA)) == 0)
        xs, zs = np.nonzero(tira)
        for i, k in zip(xs, zs):
            x, z = int(i + t.x0), int(k + t.z0)
            d = t.d[i, k]
            if t.mojado(x, z):
                continue
            if d < 15:
                cerca = any((x + a, z + b) in cols for a in (-1, 0, 1) for b in (-1, 0, 1))
                self.pon(x, SUELO, z, "losas_puerto" if cerca else "adoquin_puerto")
                for y in range(t.y[i, k] + 1, SUELO):
                    self.pon(x, y, z, "sillar_puerto")

    def norays(self):
        """Un noray cada 9 a lo largo del borde (y una escalera de hierro al agua cada 60), sin repetirse en columnas de al lado."""
        t = self.t
        # el borde, en orden a lo largo de la costa (por la z del frente y la x)
        orden = sorted(self.cols_borde.items(), key=lambda kv: (round(t.zf[kv[0][0] - t.x0, kv[0][1] - t.z0], 1), kv[0][0]))
        cuenta = 0
        ultimo = None
        for (x, z), lados in orden:
            if ultimo and abs(x - ultimo[0]) + abs(z - ultimo[1]) < 3:
                continue
            cuenta += 1
            dx, dz, lado = lados[0]
            if any(a <= z <= b for (a, b) in self.zonas_pantalan):
                continue
            if cuenta % 60 == 30 and len(lados) == 1:
                # la escalera de hierro: en el agua junto al paramento (anegada por debajo del agua)
                for y in range(MAR - 4, SUELO + 1):
                    self.pon(x + dx, y, z + dz, "escalera_mano_hierro", facing=lado, waterlogged=y < MAR)
                ultimo = (x, z)
                continue
            if cuenta % 9 == 0 and (x, z) not in self.ocupado:
                self.pon(x, SUELO + 1, z, "noray")
                self.ocupado.add((x, z))
                ultimo = (x, z)

    # ------------------------------------------------------------------ el canal del rio
    def canal(self):
        """Las orillas del canal, de piedra (lo que no es agua y esta por debajo de la tira, relleno hasta la tira con el
        paramento musgoso por la cara del agua) y los dos puentes."""
        t = self.t
        cauce = (t.fl & CAUCE) != 0
        # lo bajo de junto al canal: hasta la tira
        tira = (t.p == P_TIRA) | (t.p == P_MUESCA)
        xs, zs = np.nonzero(tira & ~cauce & (t.y < SUELO) & (t.y > MAR - 8))
        for i, k in zip(xs, zs):
            x, z = int(i + t.x0), int(k + t.z0)
            if t.mojado(x, z) or (t.fl[i, k] & POZA):
                continue
            if t.p[i, k] == P_MUESCA:
                continue
            for y in range(int(t.y[i, k]) - 2, SUELO):
                self.pon(x, y, z, "sillar_puerto_musgoso" if y <= MAR else "sillar_puerto")
            self.pon(x, SUELO, z, "losas_puerto")
        # las orillas que ya estan a la altura de la tira: su cara al agua, de piedra (musgosa abajo), y la albardilla
        agua_canal = cauce & (t.agua > t.y + 1)
        for dx, dz, _ in LADOS:
            vecino = np.roll(np.roll(agua_canal, -dx, axis=0), -dz, axis=1)
            xs, zs = np.nonzero(tira & ~cauce & (t.y == SUELO) & vecino)
            for i, k in zip(xs, zs):
                x, z = int(i + t.x0), int(k + t.z0)
                if t.fl[i, k] & POZA:
                    continue
                fondo = t.cima(x + dx, z + dz)
                for y in range(fondo - 1, SUELO):
                    self.pon(x, y, z, "sillar_puerto_musgoso" if y <= MAR else "sillar_puerto")
                self.pon(x, SUELO, z, "losas_puerto")
        # los puentes: donde el canal cruza la tira, uno en el paseo, otro a 70 tierra adentro (la calle de atras) y (parte 10q)
        # los de la calle mayor y la del medio de la ciudad baja
        zs_canal = {}
        for i, k in zip(*np.nonzero(cauce & (t.p == P_TIRA) | cauce & (t.agua == MAR) & (t.d > 0) & (t.d < 130))):
            x, z = int(i + t.x0), int(k + t.z0)
            zs_canal.setdefault(x, []).append(z)
        for xc in (11152, 11135, 11106, 11080):
            lista = [z for x in range(xc - 4, xc + 5) for z in zs_canal.get(x, [])]
            if not lista:
                continue
            za, zb = min(lista) - 1, max(lista) + 1
            self.puente(xc, za, zb)

    def puente(self, xc, za, zb, ancho=7):
        """Un puente de piedra sobre el canal (de norte a sur, de za a zb, centrado en x = xc): pilas de dos cada 6 desde el
        fondo (con el agua por debajo del tablero entre ellas: dos de alto), el tablero de adoquines a la altura de la tira, a
        los lados la cornisa (que lo ensancha uno por cada lado) y encima de ella el pretil de muro."""
        t = self.t
        mitad = ancho // 2
        largo = zb - za
        for z in range(za, zb + 1):
            u = z - za
            pila = (u % 6 in (0, 1)) or u <= 1 or u >= largo - 1
            for x in range(xc - mitad, xc + mitad + 1):
                if pila:
                    for y in range(t.cima(x, z) + 1, SUELO):
                        self.pon(x, y, z, "sillar_puerto_musgoso" if y <= MAR else "sillar_puerto")
                self.pon(x, SUELO, z, "adoquin_puerto")
                self.ocupado.add((x, z))
            for x, lado in ((xc - mitad - 1, "west"), (xc + mitad + 1, "east")):
                self.pon(x, SUELO, z, "sillar_puerto_cornisa", facing=lado)
                self.pon(x, SUELO + 1, z, "sillar_puerto_muro")
                self.ocupado.add((x, z))
        self.puentes.append((xc, za, zb))

    # ------------------------------------------------------------------ los pantalanes
    PANTALANES = (-4130, -4050, -3970, -3840, -3770, -3700, -3630, -3560)

    def pantalanes(self):
        """Los pantalanes de madera hacia el este desde el borde: 5 de ancho, de 34 a 46 de largo, el tablero de losas de
        madera gris a la altura del muelle, pilotes de viga gris cada 4 a los dos lados (desde el fondo) con traviesas debajo,
        norays a los lados, cosas del puerto encima y una farola en la punta."""
        t = self.t
        rng = np.random.default_rng(1010)
        for zc in self.PANTALANES:
            largo = int(rng.integers(34, 47))
            filas = list(range(zc - 2, zc + 3))
            # donde empieza cada fila: la primera columna de mar al este del borde de la tira
            inicio = {}
            for z in filas:
                fila = [x for x in range(t.x0, t.x0 + t.w) if t.que(x, z) == P_MAR and t.que(x - 1, z) == P_TIRA]
                if not fila:
                    break
                inicio[z] = min(fila)
            if len(inicio) < 5:
                continue
            x_ini = min(inicio.values())
            x_fin = max(inicio.values()) + largo
            for z in filas:
                for x in range(inicio[z], x_fin + 1):
                    self.pon(x, SUELO, z, "madera_gris")
                    self.ocupado.add((x, z))
            self.zonas_pantalan.append((zc - 3, zc + 3))
            # los pilotes y las traviesas
            for x in range(x_fin, x_ini, -4):
                for z in (filas[0], filas[-1]):
                    if x < inicio[z]:
                        continue
                    for y in range(t.cima(x, z) + 1, SUELO):
                        self.pon(x, y, z, "viga_gris", axis="y")
                for z in filas[1:-1]:
                    if x >= inicio[z]:
                        self.pon(x, SUELO - 1, z, "viga_gris", axis="z")
            # norays a los lados y la farola en la punta
            for x in range(x_fin - 2, x_ini + 3, -8):
                for z in (filas[0], filas[-1]):
                    if x > inicio[z] + 1:
                        self.pon(x, SUELO + 1, z, "noray")
            self.pon(x_fin - 1, SUELO + 1, zc, "farola")
            # cosas del puerto encima (pocas y a un lado: se pasa por el medio)
            for x in range(x_ini + 4, x_fin - 4, 5):
                if rng.random() < 0.55:
                    z = filas[1] if rng.random() < 0.5 else filas[-2]
                    cosa = rng.choice(["caja_pescado", "rollo_cuerda", "barril", "caja", "rollo_cuerda", "caja_pescado"])
                    if cosa in ("barril",):
                        self.pon(x, SUELO + 1, z, cosa, axis="y")
                    elif cosa == "caja":
                        self.pon(x, SUELO + 1, z, cosa)
                    else:
                        self.pon(x, SUELO + 1, z, cosa, facing=str(rng.choice(["north", "east", "south", "west"])))

    # ------------------------------------------------------------------ el mercado
    VENTAS = (("caja_pescado", "caja_pescado", "caja_pescado"), ("sacos", "cesta", "sacos"), ("cesta", "caja_pescado", "cesta"),
              ("frascos", "cesta", "sacos"), ("caja_pescado", "rollo_cuerda", "caja_pescado"))

    def borde_en(self, z):
        """La x del borde del muelle en la fila z (la ultima columna de tira antes del mar), o None."""
        t = self.t
        fila = [x for x in range(t.x0, t.x0 + t.w - 1) if t.que(x, z) == P_TIRA and t.que(x + 1, z) == P_MAR]
        return max(fila) if fila else None

    def mercado(self):
        """Los puestos del pescado: a cada lado de la raiz de cada pantalan, uno en el paseo (al fondo, a 11 del borde, de
        cara al mar): el mostrador de losas de roble de 3 con lo que vende, detras cajas y un barril, cuatro postes de valla
        de roble en las esquinas (uno mas alla de cada punta del mostrador) y encima el toldo de su color (5 x 2), que
        descansa en lo alto de los postes con el faldon de ondas hacia el mar. El mercado grande ira con la ciudad baja."""
        t = self.t
        rng = np.random.default_rng(2020)
        colores = ["rojo", "azul", "verde", "ocre"]
        k = 0
        for zc in self.PANTALANES:
            for z in (zc - 8, zc + 6):
                xb = self.borde_en(z + 1)
                if xb is None:
                    continue
                x_delante, x_detras = xb - 11, xb - 12
                xs = (x_delante, x_detras)
                ok = all(t.que(x, zz) == P_TIRA and not t.mojado(x, zz) and (x, zz) not in self.ocupado
                         for x in xs + (x_detras - 1,) for zz in range(z - 2, z + 5))
                if not ok:
                    continue
                col = colores[k % 4]
                venta = self.VENTAS[int(rng.integers(0, len(self.VENTAS)))]
                for i, zz in enumerate(range(z, z + 3)):
                    self.pon(x_delante, SUELO + 1, zz, "madera_roble_losa", type="top")
                    self.pon(x_delante, SUELO + 2, zz, venta[i], facing="east")
                    if i != 1:
                        self.pon(x_detras, SUELO + 1, zz, "caja" if i == 0 else "caja_pescado",
                                 **({} if i == 0 else {"facing": "east"}))
                for zz in range(z - 1, z + 4):
                    for x in xs:
                        self.pon(x, SUELO + 4, zz, f"toldo_{col}", facing="east")
                        self.ocupado.add((x, zz))
                for zz in (z - 1, z + 3):
                    for x in xs:
                        for y in (SUELO + 1, SUELO + 2, SUELO + 3):
                            self.pon(x, y, zz, "madera_roble_valla")
                self.pon(x_detras - 1, SUELO + 1, z + 1, "barril", axis="y")
                self.ocupado.add((x_detras - 1, z + 1))
                k += 1

    # ------------------------------------------------------------------ el rompeolas y el faro
    def rompeolas(self, x0=11258, z0=-4283, dx=1.0, dz=0.36, largo=62, ancho=7):
        """El rompeolas: de la punta del cabo hacia el este-sudeste (la boca del puerto), macizo desde el fondo (musgoso hasta
        el agua), de 7 de ancho a la altura del muelle, con losas, el pretil de muro por el lado del mar abierto (el norte),
        norays por el de la darsena, escolleras de pedregal al pie del lado del mar y, en la punta, la plataforma redonda del
        faro. Devuelve el centro de la plataforma."""
        t = self.t
        n = math.hypot(dx, dz)
        dx, dz = dx / n, dz / n
        px, pz = -dz, dx                      # a la derecha del eje (hacia el sur: la darsena)
        mitad = ancho / 2
        cx, cz = x0 + dx * largo, z0 + dz * largo
        xs = range(int(min(x0, cx) - 12), int(max(x0, cx) + 13))
        zs = range(int(min(z0, cz) - 12), int(max(z0, cz) + 13))
        pretil, norays = set(), []
        for x in xs:
            for z in zs:
                vx, vz = x + 0.5 - x0, z + 0.5 - z0
                s = vx * dx + vz * dz
                d = vx * px + vz * pz
                en_eje = -2 <= s <= largo and abs(d) <= mitad
                r_plat = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
                en_plat = r_plat <= 6.2
                if not (en_eje or en_plat):
                    # la escollera: piedras al pie por el lado del mar abierto
                    if (-2 <= s <= largo and mitad < -d <= mitad + 2.5) or (6.2 < r_plat <= 8.2):
                        if t.que(x, z) == P_MAR:
                            for y in range(t.cima(x, z) + 1, MAR + 1 - (1 if (x * 7 + z * 3) % 4 == 0 else 0)):
                                self.pon(x, y, z, "pedregal")
                    continue
                if t.que(x, z) not in (P_MAR, P_TIRA, P_PIE):
                    continue
                for y in range(t.cima(x, z) + 1 if t.que(x, z) == P_MAR else SUELO - 1, SUELO):
                    self.pon(x, y, z, "sillar_puerto_musgoso" if y <= MAR else "sillar_puerto")
                self.pon(x, SUELO, z, "losas_puerto")
                self.ocupado.add((x, z))
                if en_eje and not en_plat and s > 2 and d < -mitad + 1:
                    pretil.add((x, z))
                # (parte 12f: ninguno en los 10 de antes de la plataforma: el ultimo quedaba justo delante de la puerta del faro)
                if en_eje and not en_plat and 3 < s < largo - 10 and d > mitad - 1 and int(s) % 9 == 0:
                    norays.append((x, z))
        for (x, z) in pretil:
            self.pon(x, SUELO + 1, z, "sillar_puerto_muro")
        for (x, z) in norays:
            self.pon(x, SUELO + 1, z, "noray")
        return cx, cz

    @staticmethod
    def _hacia_fuera(x, z, cx, cz):
        """La direccion (norte, sur, este u oeste) del centro (cx, cz) hacia la columna (x, z)."""
        vx, vz = x + 0.5 - cx, z + 0.5 - cz
        if abs(vx) >= abs(vz):
            return "east" if vx > 0 else "west"
        return "south" if vz > 0 else "north"

    def faro(self, alto=30):
        """El faro en la punta del rompeolas: una torre redonda de sillar que se estrecha al subir (de 4,3 a 3,4 de radio), con
        el zocalo en talud, impostas de losas cada 9, la puerta al cabo, ventanas, la escalera de mano por dentro; arriba la
        galeria que vuela sobre canecillos (escaleras del reves) con su pretil, la linterna de 5 x 5 (pilares de muro y vidrio)
        con el fuego en medio y el tejado conico de pizarra azul con el gallardete."""
        cx, cz = self.rompeolas()
        y_base = SUELO + 1
        y_gal = y_base + alto

        def radio(y):
            return 4.3 - 0.9 * (y - y_base) / alto

        x_a, x_b = int(cx - 8), int(cx + 9)
        z_a, z_b = int(cz - 8), int(cz + 9)
        for x in range(x_a, x_b):
            for z in range(z_a, z_b):
                r = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
                fuera = self._hacia_fuera(x, z, cx, cz)
                # el zocalo en talud: dos escalones
                if r < radio(y_base) + 1.6:
                    self.pon(x, y_base, z, "sillar_puerto")
                if radio(y_base) + 0.9 <= r < radio(y_base) + 1.9:
                    self.pon(x, y_base + 1, z, "sillar_puerto_escalera", facing=OPUESTO[fuera], half="bottom",
                             shape="straight")
                for y in range(y_base + 1, y_gal):
                    rr = radio(y)
                    if r < rr:
                        self.pon(x, y, z, "sillar_puerto" if r > rr - 1.3 else "minecraft:air")
                    elif (y - y_base) % 9 == 0 and r < rr + 1.0:
                        self.pon(x, y, z, "sillar_puerto_losa", type="bottom")   # la imposta
                # la galeria: el suelo que vuela, los canecillos debajo y el pretil
                rg = radio(y_gal)
                if r < rg + 1.05:
                    self.pon(x, y_gal, z, "losas_puerto")
                if rg <= r < rg + 1.05:
                    self.pon(x, y_gal - 1, z, "sillar_puerto_escalera", facing=OPUESTO[fuera], half="top", shape="straight")
                    self.pon(x, y_gal + 1, z, "sillar_puerto_muro")
        # la puerta (al oeste: hacia el cabo), la escalera de dentro (pegada a la pared del este) y las ventanas
        ix, iz = int(math.floor(cx)), int(math.floor(cz))
        xo = int(math.floor(cx - radio(y_base + 1) + 0.6))
        for y in (y_base + 1, y_base + 2):
            self.pon(xo - 1, y, iz, "minecraft:air")
        self.pon(xo - 1, y_base, iz, "losas_puerto")
        # (parte 12c) delante de la puerta, el rellano a su altura: el talud se abre (antes un peldano pegado a la puerta, un
        # bloque mas alto que su umbral); los peldanos hasta el rompeolas los pone `entradas.arreglar`
        for k in range(1, 5):
            for w in (-1, 0, 1):
                if "_escalera" in self.o.que(xo - k, y_base + 1, iz + w):
                    self.pon(xo - k, y_base + 1, iz + w, "minecraft:air")
        self.pon(xo, y_base + 1, iz, "madera_roble_puerta", facing="east", half="lower", hinge="left", open="false")
        self.pon(xo, y_base + 2, iz, "madera_roble_puerta", facing="east", half="upper", hinge="left", open="false")
        for y in range(y_base + 1, y_gal + 1):
            xe = int(math.floor(cx + radio(y) - 1.3))
            if xe <= ix:
                xe = ix + 1
            self.pon(xe, y, iz, "escalera_mano_roble", facing="west")
        for y in range(y_base + 6, y_gal - 2, 9):
            for (vx, vz, props) in ((0, -1, {"east": "true", "west": "true"}), (0, 1, {"east": "true", "west": "true"}),
                                    (1, 0, {"north": "true", "south": "true"})):
                rr = radio(y)
                x = int(math.floor(cx + vx * (rr - 0.7)))
                z = int(math.floor(cz + vz * (rr - 0.7)))
                pr = {"north": "false", "south": "false", "east": "false", "west": "false"}
                pr.update(props)
                self.pon(x, y, z, "vidrio_emplomado_panel", **pr)
        # la linterna: 5 x 5 con pilares de muro en las esquinas y vidrio entre ellos, el fuego en medio
        for vx in range(-2, 3):
            for vz in range(-2, 3):
                borde = max(abs(vx), abs(vz)) == 2
                for y in range(y_gal + 1, y_gal + 6):
                    if not borde:
                        self.pon(ix + vx, y, iz + vz, "minecraft:air")
                    elif abs(vx) == 2 and abs(vz) == 2:
                        self.pon(ix + vx, y, iz + vz, "sillar_puerto_muro")
                    else:
                        pr = {"north": "false", "south": "false", "east": "false", "west": "false"}
                        pr.update({"east": "true", "west": "true"} if abs(vz) == 2 else {"north": "true", "south": "true"})
                        self.pon(ix + vx, y, iz + vz, "vidrio_viejo_panel", **pr)
        self.pon(ix, y_gal, iz, "sillar_puerto")
        self.pon(ix, y_gal + 1, iz, "brasero_sagrado")
        # el tejado conico: anillos de escaleras de pizarra hacia dentro, del 7 x 7 al vertice, con su punta
        for k, rr in enumerate((3.6, 2.7, 1.8, 1.0)):
            y = y_gal + 6 + k
            for vx in range(-4, 5):
                for vz in range(-4, 5):
                    r = math.hypot(vx + 0.5 - 0.5, vz + 0.5 - 0.5)
                    if r <= rr and r > rr - 1.0:
                        f = self._hacia_fuera(ix + vx, iz + vz, ix + 0.5, iz + 0.5)
                        self.pon(ix + vx, y, iz + vz, "pizarra_azul_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
                    elif r <= rr - 1.0:
                        self.pon(ix + vx, y, iz + vz, "pizarra_azul")
        self.pon(ix, y_gal + 10, iz, "sillar_puerto_muro")
        self.pon(ix, y_gal + 11, iz, "gallardete", facing="north")
        self.faro_en = (cx, cz, y_gal)

    # ------------------------------------------------------------------ las farolas
    def farolas(self, cada=16):
        """Farolas por el paseo, a 4 del borde (cada 16 a lo largo; no donde ya hay algo ni junto a los puentes)."""
        t = self.t
        cand = np.nonzero((t.p == P_TIRA) & (np.abs(t.d - 4) < 0.5) & ((t.fl & CAUCE) == 0))
        puntos = sorted(((int(i + t.x0), int(k + t.z0)) for i, k in zip(*cand)), key=lambda p: (p[1], p[0]))
        ultimo = -10 ** 9
        for (x, z) in puntos:
            if z - ultimo < cada or (x, z) in self.ocupado or t.mojado(x, z) or t.cima(x, z) != SUELO:
                continue
            if any(abs(z - za) < 5 or abs(z - zb) < 5 for (_, za, zb) in getattr(self, "puentes", [])):
                continue
            self.pon(x, SUELO + 1, z, "farola")
            self.pon(x, SUELO + 2, z, "minecraft:air")
            self.ocupado.add((x, z))
            ultimo = z

    def hacer(self):
        self.muelle()
        self.canal()
        self.pantalanes()
        self.mercado()
        self.faro()
        self.norays()
        self.farolas()
        self.o.unir()
        return self.o


def main():
    t = Terreno()
    p = Puerto(t)
    o = p.hacer()
    import flotantes as Fl
    import entradas as En
    En.arreglar(o, Fl.cimas_de(t, o))         # (parte 12c: las entradas bien hechas)
    Fl.asentar(o, Fl.cimas_de(t, o))          # (parte 12b: nada flotando)
    print("bloques:", o.cuantos(), "paleta:", len(o.paleta))
    if "--vistas" not in sys.argv:
        print(o.guardar())
    return p


if __name__ == "__main__":
    main()
