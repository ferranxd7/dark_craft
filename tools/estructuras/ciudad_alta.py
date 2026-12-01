"""La ciudad alta de la Ciudad Portuaria, al sur del rio (parte 10s; respuestas 39 a 41 y 48 del formulario de 50: "la ciudad
alta de piedra con muchas torres, tejados de pizarra azul en punta, banderas" y "el arbol aureo en una plaza"): en lo alto,
sobre el acantilado verde, de la garganta del Rio de Hiel hacia el sur. Todo se mide desde el borde del acantilado (`dB`, +
tierra adentro):

- **el mirador**: el pretil en el borde, el paseo enlosado con bancos de cara al mar y farolas, y las atalayas (torres
  redondas con el tejado conico) de trecho en trecho;
- **las filas de casas** (`casas.py`, de piedra la mayoria, con su base a la altura del suelo y los cimientos de piedra hasta el
  terreno): la del mirador (dan al mar) y detras, de dos en dos y espalda con espalda, las de la calle real y las que siguen;
  muchas con una torre redonda en la esquina (`torres.py`), estandartes y gallardetes;
- **las calles** de adoquines (a la altura del terreno, con un escalon delante de las puertas donde hace falta), las que
  cruzan de este a oeste y la avenida del arbol, que baja del mirador a la plaza;
- **la plaza del arbol aureo**: el arbol pequeno de la region (`mapa/ArbolesAureos`, en (10840, -3640): no se toca nada a
  menos de 40 de el: sus raices llegan a 38,5) en su jardin de hierba, el murete con cuatro entradas, el anillo de losas con
  bancos de cara al arbol y farolas, y las casas alrededor dando a la plaza.

    python3 tools/estructuras/ciudad_alta.py

Escribe `src/main/resources/darkcraft/estructuras/puerto_alta.bin` (lo pone el generador: `mapa/Estructuras`). El terreno, de
`alto_terreno.npz`.
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from obra import Obra  # noqa: E402
from puerto import Terreno, P_ALTO, P_GARGANTA  # noqa: E402
from casas import Casa, PINTURAS  # noqa: E402
from torres import Torre  # noqa: E402
from ciudad_baja import dilatar  # noqa: E402

TERRENO = os.path.join(AQUI, "alto_terreno.npz")
X0, Z0, SX, SZ = 10740, -3880, 400, 500
Y0, SY = 236, 76
Z_NORTE, Z_SUR = -3858, -3398
ARBOL = (10840, -3640)
R_JARDIN, R_PLAZA = 41, 53
CRUCES = (-3800, -3730, -3560, -3490, -3432)
AVENIDA = -3640                       # la avenida del arbol (z del eje), del mirador a la plaza
ATALAYAS = (-3840, -3712, -3596, -3466)


def filas():
    """Las filas de casas (nombre, hacia donde dan, dB de delante, dB de atras): la del mirador y, de 27 en adelante, de dos en
    dos espalda con espalda cada 33 (calle de 7, fila al este de 12, callejon de 2, fila al oeste de 12)."""
    out = [("mirador", "east", 8, 19)]
    d = 27
    k = 0
    while d + 25 <= 245:
        out.append((f"b{k}_e", "east", d, d + 11))
        out.append((f"b{k}_o", "west", d + 14, d + 25))
        d += 33
        k += 1
    return out


class Alta:
    def __init__(self, t, semilla=3030):
        self.t = t
        self.o = Obra("puerto_alta", X0, Y0, Z0, SX, SY, SZ)
        self.rng = np.random.default_rng(semilla)
        self.casas = []
        self.torres = []
        alto = (t.p == P_ALTO) & (t.g == 12)
        self.alto = alto & ~dilatar(t.p == P_GARGANTA, 7)
        self.ocupado = np.zeros_like(alto)
        self.sin_empedrar = np.zeros_like(alto)
        # el borde del acantilado en cada fila (lo de mas al este del alto)
        self.borde = {}
        for z in range(Z_NORTE - 10, Z_SUR + 11):
            k = z - t.z0
            xs = np.nonzero(alto[:, k])[0]
            if len(xs):
                self.borde[z] = int(xs.max() + t.x0)

    # ------------------------------------------------------------------ utilidades
    def dentro_t(self, x, z):
        return 0 <= x - self.t.x0 < self.t.w and 0 <= z - self.t.z0 < self.t.h

    def y(self, x, z):
        return int(self.t.y[x - self.t.x0, z - self.t.z0])

    def dB(self, x, z):
        return self.borde[z] - x if z in self.borde else None

    def x_de(self, d, z):
        return self.borde[z] - d if z in self.borde else None

    def r_arbol(self, x, z):
        return math.hypot(x + 0.5 - ARBOL[0] - 0.5, z + 0.5 - ARBOL[1] - 0.5)

    def en_cruce(self, z):
        return any(abs(z - zc) <= 3 for zc in CRUCES) or abs(z - AVENIDA) <= 3

    def libre(self, x, z):
        if not self.dentro_t(x, z):
            return False
        i, k = x - self.t.x0, z - self.t.z0
        return bool(self.alto[i, k]) and not self.ocupado[i, k] and self.r_arbol(x, z) >= R_PLAZA

    # ------------------------------------------------------------------ las casas
    def hacer_filas(self):
        for (nombre, cara, d0, d1) in filas():
            tramo = []
            for z in range(Z_NORTE, Z_SUR + 1):
                ok = z in self.borde and not self.en_cruce(z) and not (nombre == "mirador" and any(
                    abs(z - za) <= 7 for za in ATALAYAS))
                if ok:
                    xa, xb = self.x_de(d1, z), self.x_de(d0, z)
                    for x in range(xa, xb + 1):
                        if not self.libre(x, z):
                            ok = False
                            break
                if ok:
                    tramo.append(z)
                    continue
                if len(tramo) >= 6:
                    self.repartir(nombre, cara, d0, d1, tramo[0], tramo[-1])
                tramo = []
            if len(tramo) >= 6:
                self.repartir(nombre, cara, d0, d1, tramo[0], tramo[-1])

    def repartir(self, fila, cara, d0, d1, za, zb):
        r = self.rng
        largo = zb - za + 1
        anchos, resto = [], largo
        while resto >= 6:
            w = int(r.integers(6, 11))
            if resto - w < 6 and resto - w != 0:
                w = resto if resto <= 10 else resto - 6
            w = min(w, resto)
            anchos.append(w)
            resto -= w
        z = za + resto // 2
        for i, w in enumerate(anchos):
            self.casa(fila, cara, d0, d1, z, w, libres=(i == 0, i == len(anchos) - 1))
            z += w

    def casa(self, fila, cara, d0, d1, za, ancho, libres):
        r = self.rng
        t = self.t
        zs = range(za, za + ancho)
        if cara == "east":
            xf = min(self.x_de(d0, z) for z in zs)
            xb = max(self.x_de(d1, z) for z in zs)
            fondo = xf - xb + 1
            xs = range(xb, xf + 1)
        else:
            xf = max(self.x_de(d1, z) for z in zs)
            xb = min(self.x_de(d0, z) for z in zs)
            fondo = xb - xf + 1
            xs = range(xf, xb + 1)
        if fondo < 8:
            return
        fondo = min(fondo, 12)
        xs = range(xf - fondo + 1, xf + 1) if cara == "east" else range(xf, xf + fondo)
        # la base: lo mas alto del terreno debajo (asi nada asoma por el suelo) y los cimientos hasta el terreno
        base = max(self.y(x, z) for x in xs for z in zs)
        for x in xs:
            for z in zs:
                for yy in range(self.y(x, z) + 1, base + 1):
                    self.o.poner(x, yy, z, "sillar_puerto")
        pisos = int(r.choice([2, 2, 3, 3] if fila == "mirador" else [1, 2, 2, 3]))
        q = r.random()
        estilo = "piedra" if q < 0.62 else ("enlucido" if q < 0.84 else "entramado")
        tienda = None
        if ancho >= 7 and r.random() < 0.1:
            tienda = str(r.choice(["taberna", "tienda", "panaderia"]))
        c = Casa(self.o, xf, za, ancho, fondo, cara, pisos, np.random.default_rng(int(r.integers(1 << 30))), estilo=estilo,
                 tejado="frontal" if r.random() < 0.7 or ancho >= 9 else "lateral",
                 voladizo=1 if estilo == "entramado" else 0, pintura=str(r.choice(PINTURAS)), tienda=tienda,
                 libres=libres, glicinia=r.random() < 0.12, bandera=r.random() < 0.3, gallardete=r.random() < 0.2,
                 base=base, vista_atras=fila == "mirador")
        c.hacer()
        self.casas.append(c)
        sg = -1 if cara == "east" else 1
        for z in zs:
            for v in range(-1, fondo):
                x = xf + sg * v
                if self.dentro_t(x, z):
                    self.ocupado[x - t.x0, z - t.z0] = True
                    if v >= 0:
                        self.sin_empedrar[x - t.x0, z - t.z0] = True
        # el escalon delante de la puerta, si la calle queda mas baja
        xd = xf + (1 if cara == "east" else -1)
        zd = za + c.a_puerta
        if self.dentro_t(xd, zd) and self.y(xd, zd) < base:
            for yy in range(self.y(xd, zd) + 1, base):
                self.o.poner(xd, yy, zd, "sillar_puerto")
            self.o.poner(xd, base, zd, "sillar_puerto_escalera", facing=c.dentro, half="bottom", shape="straight")
        # una torre redonda en una esquina de delante (una de cada cuatro)
        if r.random() < 0.27 and pisos >= 2:
            esquina = 0 if not libres[1] or (libres[0] and r.random() < 0.5) else ancho - 1
            zt = za + esquina + (-1 if esquina == 0 else 1)
            xt = xf + (1 if cara == "east" else -1)
            radio = float(r.choice([2.2, 2.6, 3.0]))
            alto = (c.y_alero - base) + int(r.integers(5, 10))
            self.torre(xt, zt, base, radio, alto)

    def torre(self, x, z, base, radio, alto, techo=None):
        r = self.rng
        tw = Torre(self.o, x, z, base, radio, alto, np.random.default_rng(int(r.integers(1 << 30))),
                   techo=techo or ("cono" if r.random() < 0.85 else "almenas"), cimiento=self.y)
        tw.hacer()
        self.torres.append(tw)
        R = int(math.ceil(radio)) + 1
        for dx in range(-R, R + 1):
            for dz in range(-R, R + 1):
                if self.dentro_t(x + dx, z + dz):
                    self.ocupado[x + dx - self.t.x0, z + dz - self.t.z0] = True
                    self.sin_empedrar[x + dx - self.t.x0, z + dz - self.t.z0] = True

    # ------------------------------------------------------------------ el mirador y las atalayas
    def mirador(self):
        """El pretil del borde, el paseo enlosado (de 1 a 7), bancos de cara al mar y farolas; las atalayas."""
        r = self.rng
        ultima_f, ultimo_b = -100, -100
        for z in range(Z_NORTE, Z_SUR + 1):
            if z not in self.borde:
                continue
            xe = self.borde[z]
            if not self.dentro_t(xe, z) or not self.alto[xe - self.t.x0, z - self.t.z0]:
                continue
            self.o.poner(xe, self.y(xe, z) + 1, z, "sillar_puerto_muro")
            self.sin_empedrar[xe - self.t.x0, z - self.t.z0] = True
            for d in range(1, 8):
                x = xe - d
                if self.dentro_t(x, z) and self.alto[x - self.t.x0, z - self.t.z0]:
                    self.o.poner(x, self.y(x, z), z, "losas_puerto")
                    self.sin_empedrar[x - self.t.x0, z - self.t.z0] = True
            if z - ultimo_b >= 9 and not any(abs(z - za) <= 7 for za in ATALAYAS):
                self.o.poner(xe - 2, self.y(xe - 2, z) + 1, z, "banco_roble", facing="west")
                ultimo_b = z
            if z - ultima_f >= 16:
                self.o.poner(xe - 6, self.y(xe - 6, z) + 1, z, "farola")
                self.o.poner(xe - 6, self.y(xe - 6, z) + 2, z, "minecraft:air")
                ultima_f = z
        for za in ATALAYAS:
            if za not in self.borde:
                continue
            x = self.borde[za] - 13
            base = max(self.y(x + dx, za + dz) for dx in range(-5, 6) for dz in range(-5, 6) if self.dentro_t(x + dx, za + dz))
            self.torre(x, za, base, float(r.choice([4.2, 4.6, 5.0])), int(r.integers(26, 35)), techo="cono")

    # ------------------------------------------------------------------ la plaza del arbol
    def plaza(self):
        """El jardin del arbol (hierba y flores, nada mas: el arbol lo pone el generador), el murete con cuatro entradas a 40,
        el anillo de losas hasta 52 con bancos de cara al arbol y farolas."""
        t = self.t
        r = self.rng
        cx, cz = ARBOL
        for x in range(cx - R_PLAZA - 2, cx + R_PLAZA + 3):
            for z in range(cz - R_PLAZA - 2, cz + R_PLAZA + 3):
                if not self.dentro_t(x, z) or not self.alto[x - t.x0, z - t.z0]:
                    continue
                d = self.r_arbol(x, z)
                if d >= R_PLAZA:
                    continue
                self.ocupado[x - t.x0, z - t.z0] = True
                y = self.y(x, z)
                if d < R_JARDIN - 1:
                    # (el jardin, tal cual: las raices del arbol llegan a 38,5 y no se pisan)
                    self.sin_empedrar[x - t.x0, z - t.z0] = True
                    continue
                entrada = min(abs(x - cx), abs(z - cz)) <= 2
                if d < R_JARDIN:
                    self.o.poner(x, y, z, "losas_puerto")
                    if not entrada:
                        self.o.poner(x, y + 1, z, "sillar_puerto_muro")
                else:
                    self.o.poner(x, y, z, "losas_puerto")
                self.sin_empedrar[x - t.x0, z - t.z0] = True
        # bancos de cara al arbol y farolas, en el anillo
        for k in range(24):
            a = 2 * math.pi * (k + 0.5) / 24
            x = int(round(cx + math.cos(a) * (R_JARDIN + 3)))
            z = int(round(cz + math.sin(a) * (R_JARDIN + 3)))
            if min(abs(x - cx), abs(z - cz)) <= 3 or not self.dentro_t(x, z):
                continue
            hacia = "west" if abs(math.cos(a)) > abs(math.sin(a)) and math.cos(a) > 0 else (
                "east" if abs(math.cos(a)) > abs(math.sin(a)) else ("north" if math.sin(a) > 0 else "south"))
            if k % 3 == 1:
                self.o.poner(x, self.y(x, z) + 1, z, "farola")
                self.o.poner(x, self.y(x, z) + 2, z, "minecraft:air")
            else:
                self.o.poner(x, self.y(x, z) + 1, z, "banco_roble", facing=hacia)

    # ------------------------------------------------------------------ las calles
    def calles(self):
        t = self.t
        zona = self.alto & ~self.sin_empedrar
        for z in range(Z_NORTE, Z_SUR + 1):
            if z not in self.borde:
                continue
            k = z - t.z0
            for x in range(self.borde[z] - 250, self.borde[z]):
                if self.dentro_t(x, z) and zona[x - t.x0, k]:
                    self.o.poner(x, self.y(x, z), z, "adoquin_puerto")
        # el pretil en el borde de la garganta (donde el alto da a ella)
        g = dilatar(t.p == P_GARGANTA, 1) & self.alto
        xs, zs = np.nonzero(g)
        for i, k in zip(xs, zs):
            x, z = int(i + t.x0), int(k + t.z0)
            if Z_NORTE - 12 <= z <= Z_SUR and not self.ocupado[i, k]:
                self.o.poner(x, self.y(x, z) + 1, z, "sillar_puerto_muro")

    def hacer(self):
        self.plaza()
        self.mirador()
        self.hacer_filas()
        self.calles()
        self.o.unir()
        return self.o


def main():
    t = Terreno(TERRENO)
    a = Alta(t)
    o = a.hacer()
    print("casas:", len(a.casas), "torres:", len(a.torres), "bloques:", o.cuantos(), "paleta:", len(o.paleta))
    if "--no-guardar" not in sys.argv:
        print(o.guardar())
    return a


if __name__ == "__main__":
    main()
