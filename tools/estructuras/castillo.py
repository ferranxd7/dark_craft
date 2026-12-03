"""El castillo de la Ciudad Portuaria (parte 10u; respuestas 25, 28 y 29 del formulario de 50: "castillo de muchas torres",
"enorme y con interiores", "los colores como la imagen", y "con un nivel de detalle extremo"): en lo alto del cerro del castillo
(el llano de `mapa/Puerto`, a 297, unos 190 x 220, con el cantil de 60 sobre las gradas al este), de la piedra clara de la
ciudad y con los tejados de pizarra azul en punta:

- **la muralla** que sigue el borde del cerro (tres de grueso y dieciseis de alto, el zocalo en talud, saeteras, el adarve con
  sus almenas) con **torres redondas** cada treinta y tantos pasos (con el tejado conico y su gallardete, o almenadas), que se
  entran desde el adarve;
- **la puerta** al sur (hacia el rio y la ciudad alta): dos torres gordas, el paso abovedado con el rastrillo y las puertas, y
  la cuesta enlosada que baja del cerro; y un portillo al oeste;
- **el alcazar** al este, sobre el cantil: **la torre del homenaje** (21 x 21, de sesenta y tantos de alto, con garitas en las
  esquinas, almenas y una torre linterna con su chapitel), **el palacio** a lo largo del cantil (tres pisos, el gran salon de
  dos alturas con sus ventanas al mar, chimeneas con humo, las torres de las esquinas) y el muro de dentro con su puerta y el
  patio de honor (la fuente, los arriates);
- **el patio de armas**: la capilla gotica (con las ventanas de vidrieras de la catedral: las mismas piezas), los cuarteles,
  las cuadras, la herreria, el pozo, la liza y los huertos;
- **por dentro**, todo amueblado: el gran salon (las mesas largas, los bancos, el estrado con el trono, estandartes, tapices,
  las chimeneas, las aranas), las salas de la torre del homenaje (la armeria, la sala del senor, el dormitorio, la biblioteca),
  la cocina, las despensas, los dormitorios del palacio, los cuarteles (literas y arcones), las cuadras (paja y pesebres) y la
  herreria (yunque, la fragua con su fuego).

    python3 tools/estructuras/castillo.py [--vistas carpeta [--solo 1,2]] [--guardar]

Escribe `darkcraft/estructuras/puerto_castillo.bin` (y otra vez la catedral y las piezas de `talla_puerto`, que comparten: la
catedral va primero, asi sus piezas no cambian de numero); despues, `tools/bloques/bloques.py` para los modelos de las piezas.
"""
import math
import os
import sys

import numpy as np
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import talla as T  # noqa: E402
import elementos as E  # noqa: E402
import catedral_puerto as CP  # noqa: E402
from obra import Obra  # noqa: E402
from puerto import Terreno  # noqa: E402
from torres import Torre, OPUESTO, hacia  # noqa: E402

TERRENO = os.path.join(AQUI, "alto_terreno.npz")
X0, Z0, SX, SZ = 10684, -4302, 214, 302
Y0, SY = 236, 180
S = 297                      # la cima del cerro (lo de encima, 298, es lo primero que es aire)
P = "sillar_puerto"
H_MURALLA = 312              # el adarve (se pisa a 313)
# el alcazar
KEEP = (10834, -4250, 21)    # la torre del homenaje: esquina del noroeste (x, z) y lado
PALACIO = (10834, 10848, -4229, -4124)   # x0, x1, z0, z1 del palacio (el ala del este, sobre el cantil)
MURO_IN = 10802              # el muro de dentro (la x de su cara de fuera)
PUERTA_S = 10802             # la x de en medio de la puerta del sur
CAPILLA = (10724, -4232)     # la capilla: la esquina del noroeste de su nave (x, z), al este su cabecera
PORTILLO_Z = -4176           # el portillo del oeste (z de en medio)


class Castillo:
    def __init__(self, t, fam):
        self.t = t
        self.o = Obra("puerto_castillo", X0, Y0, Z0, SX, SY, SZ)
        self.fam = fam
        self.m = T.MundoVox(self.o, fam)
        self.rng = np.random.default_rng(4040)
        self.torres = []
        # el cerro: lo que esta a 296 o mas, y la distancia al borde
        self.M = np.zeros((SX, SZ), bool)
        self.Y = np.zeros((SX, SZ), int)
        for i in range(SX):
            for k in range(SZ):
                x, z = X0 + i, Z0 + k
                y = self.cima(x, z)
                self.Y[i, k] = y
                self.M[i, k] = y >= 296
        self.dist = ndimage.distance_transform_edt(self.M)
        self.ocupado = np.zeros((SX, SZ), bool)

    # ------------------------------------------------------------------------------------------- ayudas
    def cima(self, x, z):
        i, k = x - self.t.x0, z - self.t.z0
        if 0 <= i < self.t.w and 0 <= k < self.t.h:
            return int(self.t.y[i, k])
        return 200

    def d(self, x, z):
        i, k = x - X0, z - Z0
        if 0 <= i < SX and 0 <= k < SZ:
            return float(self.dist[i, k])
        return 0.0

    def pon(self, x, y, z, b, **props):
        self.m.bloque(x, y, z, b, **props)

    def caja(self, x0, y0, z0, x1, y1, z1, b, **props):
        self.m.caja(x0, y0, z0, x1, y1, z1, b, **props)

    def aire(self, x0, y0, z0, x1, y1, z1):
        self.caja(x0, y0, z0, x1, y1, z1, "minecraft:air")

    def cimientos(self, x, z, hasta):
        """Rellena de sillar del terreno hasta `hasta` (incluido)."""
        for y in range(self.cima(x, z) + 1, hasta + 1):
            self.pon(x, y, z, P)

    def piedra(self, x, y, z):
        r = self.rng.random()
        if y < S + 3 and r < 0.25 - (y - S) * 0.07:
            return "sillar_puerto_musgoso"
        return P

    def muro(self, x0, y0, z0, x1, y1, z1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                for y in range(min(y0, y1), max(y0, y1) + 1):
                    self.pon(x, y, z, self.piedra(x, y, z))

    def marca(self, x0, z0, x1, z1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                i, k = x - X0, z - Z0
                if 0 <= i < SX and 0 <= k < SZ:
                    self.ocupado[i, k] = True

    def en_alcazar(self, x, z, m=1):
        """Si (x, z) cae en la torre del homenaje o en el palacio (con m de margen)."""
        k0, kz0, n = KEEP
        xa, xb, za, zb = PALACIO
        return (k0 - m <= x <= k0 + n - 1 + m and kz0 - m <= z <= kz0 + n - 1 + m) or (xa - m <= x <= xb + m and za - m <= z <= zb + m)

    def torre(self, x, z, radio, alto, techo="cono", base=S, bandera=True, cimiento=True):
        if cimiento:
            # (que no cuelgue sobre el cantil: se mete hacia dentro hasta que todo lo de debajo esta a poca altura)
            for _ in range(10):
                mx = mz = 0
                for dx in range(-7, 8):
                    for dz in range(-7, 8):
                        if math.hypot(dx, dz) < radio + 0.6 and self.cima(x + dx, z + dz) < base - 6:
                            mx += dx
                            mz += dz
                if mx == 0 and mz == 0:
                    break
                x -= int(np.sign(mx))
                z -= int(np.sign(mz))
        tw = Torre(self.o, x, z, base, radio, alto, np.random.default_rng(int(self.rng.integers(1 << 30))), techo=techo,
                   cimiento=self.cima if cimiento else None, bandera=bandera)
        tw.hacer()
        self.torres.append(tw)
        R = int(math.ceil(radio)) + 1
        self.marca(x - R, z - R, x + R, z + R)
        return tw

    def ventana(self, x, y, z, cara, alto=2):
        """Una ventana emplomada de `alto` (las de las casas: se encienden de noche) en la cara de fuera de un muro."""
        for k in range(alto):
            self.pon(x, y + k, z, "ventana_puerto", facing=cara, encendida="false")

    def hueco(self, x, y, z, cara, alto=2):
        """El derrame de dentro de una ventana (la celda de detras, abierta) con el alfeizar de losa."""
        for k in range(alto):
            self.pon(x, y + k, z, "minecraft:air")

    def hacer(self):
        self.muralla()
        self.puerta_sur()
        self.portillo_oeste()
        self.torre_homenaje()
        self.palacio()
        self.muro_dentro()
        self.capilla()
        self.cuarteles()
        self.cuadras()
        self.herreria()
        self.patio_armas()
        self.vida_patio()
        n = self.m.volcar()
        self.entradas_torres()
        print("castillo: torres", len(self.torres), "tallas", n)
        self.o.unir()
        return self.o

    # ------------------------------------------------------------------------------------------- la muralla
    def muralla(self):
        """La muralla por el borde del cerro: la banda de 2,5 a 5,5 del borde (tres de grueso), del terreno al adarve; el zocalo
        en talud por fuera, saeteras, el adarve de losas y las almenas por fuera (merlones y huecos uno si y otro no, con su
        albardilla); las torres redondas en el eje del muro cada 34 o 36 pasos."""
        D = self.dist
        banda = (D >= 2.5) & (D < 5.5) & self.M
        fuera = (D >= 2.5) & (D < 3.5) & self.M
        # (el palacio y la torre del homenaje hacen de muralla en el cantil)
        for i, k in zip(*np.nonzero(banda)):
            x, z = X0 + i, Z0 + k
            if self.en_alcazar(x, z, 1):
                continue
            self.cimientos(x, z, S)
            for y in range(S + 1, H_MURALLA + 1):
                self.pon(x, y, z, self.piedra(x, y, z))
            if fuera[i, k]:
                # las almenas: merlon (sillar y albardilla) o hueco (pretil bajo)
                ang = math.atan2(z + 4180, x - 10776)
                paso = int((ang + math.pi) / (2 * math.pi) * 660)
                if paso % 3 != 0:
                    self.pon(x, H_MURALLA + 1, z, P)
                    self.pon(x, H_MURALLA + 2, z, f"{P}_losa", type="bottom")
                else:
                    self.pon(x, H_MURALLA + 1, z, f"{P}_muro")
            else:
                self.pon(x, H_MURALLA, z, "losas_puerto")
        # el zocalo en talud: la celda de fuera de la banda, a la altura del cerro
        talud = (D >= 1.5) & (D < 2.5) & self.M
        for i, k in zip(*np.nonzero(talud)):
            x, z = X0 + i, Z0 + k
            if self.en_alcazar(x, z, 1):
                continue
            # hacia fuera: donde la distancia baja
            gx = D[min(i + 1, SX - 1), k] - D[max(i - 1, 0), k]
            gz = D[i, min(k + 1, SZ - 1)] - D[i, max(k - 1, 0)]
            self.cimientos(x, z, S)
            self.pon(x, S + 1, z, f"{P}_escalera", facing=hacia(gx, gz), half="bottom", shape="straight")
        # las torres: en el eje de la banda (distancia 4), repartidas por el angulo alrededor del centro
        eje = (D >= 3.6) & (D < 4.4) & self.M
        pts = [(X0 + i, Z0 + k) for i, k in zip(*np.nonzero(eje))]
        cx, cz = 10776.0, -4180.0
        pts.sort(key=lambda p: math.atan2(p[1] - cz, p[0] - cx))
        elegidos = []
        largo = 0.0
        ultimo = None
        for p in pts:
            if ultimo is not None:
                largo += math.hypot(p[0] - ultimo[0], p[1] - ultimo[1]) if math.hypot(p[0] - ultimo[0], p[1] - ultimo[1]) < 6 else 0
            ultimo = p
            if not elegidos or largo >= 34:
                elegidos.append(p)
                largo = 0.0
        for j, (x, z) in enumerate(elegidos):
            r = float(self.rng.choice([4.2, 4.6, 5.0]))
            if any(self.en_alcazar(x + dx, z + dz, 2) for dx in (-6, 0, 6) for dz in (-6, 0, 6)):
                continue
            if abs(x - PUERTA_S) < 18 and z > -4100:
                continue
            if abs(z - PORTILLO_Z) < 9 and x < 10712:
                continue
            # (que no cuelgue sobre el cantil: se mete hacia dentro hasta que todo lo de debajo esta a poca altura)
            for _ in range(8):
                malo = None
                for dx in range(-6, 7):
                    for dz in range(-6, 7):
                        if math.hypot(dx, dz) < r + 0.5 and self.cima(x + dx, z + dz) < S - 6:
                            malo = (dx, dz)
                if malo is None:
                    break
                x -= int(np.sign(malo[0]))
                z -= int(np.sign(malo[1]))
            alto = int(self.rng.integers(26, 34))
            self.torre(x, z, r, alto, techo="cono" if self.rng.random() < 0.8 else "almenas")
        # saeteras en la cara de fuera: una cada seis pasos a lo largo, a media altura
        for i, k in zip(*np.nonzero(fuera)):
            x, z = X0 + i, Z0 + k
            if self.en_alcazar(x, z, 1) or self.ocupado[i, k]:
                continue
            if (x * 7 + z * 13) % 11 == 0:
                for y in (S + 8, S + 9):
                    self.pon(x, y, z, "minecraft:air")

    def entradas_torres(self):
        """Las puertas del adarve a las torres: donde el adarve toca el muro de una torre, un hueco de dos de alto."""
        for tw in self.torres:
            if tw.S != S:
                continue
            for x, z, r in tw.celdas(tw.R + 0.6):
                if not (tw.R - 0.9 <= r < tw.R + 0.5):
                    continue
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, zz = x + dx, z + dz
                    rr = math.hypot(xx + 0.5 - tw.cx, zz + 0.5 - tw.cz)
                    if rr < tw.R + 0.5:
                        continue
                    if self.o.que(xx, H_MURALLA, zz) == "darkcraft:losas_puerto":
                        self.pon(x, H_MURALLA + 1, z, "minecraft:air")
                        self.pon(x, H_MURALLA + 2, z, "minecraft:air")
                        self.pon(x, H_MURALLA, z, "madera_roble")
                        break

    # ------------------------------------------------------------------------------------------- las puertas
    def puerta_sur(self):
        """La puerta del sur: dos torres gordas (radio 5,5) a los lados del paso, el cuerpo de encima con su sala y almenas, el
        paso de 5 de ancho y 8 de alto abovedado, las puertas de madera abiertas, el rastrillo levantado y la cuesta enlosada que
        baja del cerro hacia el rio."""
        x = PUERTA_S
        # el borde del sur, en esa x
        zb = max(z for z in range(-4110, -4060) if self.d(x, z) >= 1)
        z0, z1 = zb - 14, zb - 2          # el cuerpo de la puerta (de norte a sur)
        for (tx) in (x - 8, x + 8):
            self.torre(tx, zb - 4, 5.5, 38, techo="cono")
        # el cuerpo: de x - 5 a x + 5, muros y la sala de encima
        self.muro(x - 5, S + 1, z0, x + 5, S + 22, z1)
        self.aire(x - 4, S + 13, z0 + 1, x + 4, S + 21, z1 - 1)
        self.caja(x - 4, S + 12, z0 + 1, x + 4, S + 12, z1 - 1, "madera_negra")
        # el paso
        self.aire(x - 2, S + 1, z0, x + 2, S + 8, z1)
        for xx in range(x - 2, x + 3):
            for z in range(z0, z1 + 1):
                self.pon(xx, S, z, "adoquin_puerto")
            # la boveda: escalones del reves en los lados de arriba
        for z in range(z0, z1 + 1):
            self.pon(x - 2, S + 8, z, f"{P}_escalera", facing="west", half="top", shape="straight")
            self.pon(x + 2, S + 8, z, f"{P}_escalera", facing="east", half="top", shape="straight")
            self.pon(x - 1, S + 9, z, f"{P}_escalera", facing="west", half="top", shape="straight")
            self.pon(x + 1, S + 9, z, f"{P}_escalera", facing="east", half="top", shape="straight")
            self.pon(x, S + 9, z, "minecraft:air")
            self.pon(x, S + 10, z, P)
        # las caras de la puerta: el arco de piedra labrada (fuera y dentro)
        for z in (z1 + 1, z0 - 1):
            for xx in range(x - 3, x + 4):
                for y in range(S + 1, S + 12):
                    if abs(xx - x) == 3 or y >= S + 10:
                        self.pon(xx, y, z, "sillar_puerto_liso")
            self.pon(x - 2, S + 9, z, "sillar_puerto_liso_escalera", facing="west", half="top", shape="straight")
            self.pon(x + 2, S + 9, z, "sillar_puerto_liso_escalera", facing="east", half="top", shape="straight")
            self.pon(x - 1, S + 10, z, "sillar_puerto_liso_escalera", facing="west", half="top", shape="straight")
            self.pon(x + 1, S + 10, z, "sillar_puerto_liso_escalera", facing="east", half="top", shape="straight")
            self.pon(x - 2, S + 8, z, "minecraft:air")
            self.pon(x + 2, S + 8, z, "minecraft:air")
            for xx in range(x - 1, x + 2):
                self.pon(xx, S + 9, z, "minecraft:air")
        # el rastrillo, levantado: los barrotes en lo alto del paso (en la ranura de en medio)
        zr = (z0 + z1) // 2
        for xx in range(x - 2, x + 3):
            self.pon(xx, S + 8 if abs(xx - x) < 2 else S + 7, zr, "barrotes")
        # las puertas de madera, abiertas contra los lados (dos hojas de dos)
        for xx, bis in ((x - 2, "left"), (x + 2, "right")):
            for dy, mitad in ((1, "lower"), (2, "upper")):
                self.pon(xx, S + dy, zr - 2, "madera_negra_puerta", facing="south", half=mitad, hinge=bis, open="true",
                         powered="false")
        # el escudo de la ciudad y dos estandartes encima del arco de fuera
        self.pon(x, S + 11, z1 + 2, "escudo_pared", facing="south")      # (12b: contra la cara del arco; a S + 13 no habia pared)
        for xx in (x - 3, x + 3):
            self.pon(xx, S + 15, z1 + 2, "estandarte_puerto", facing="south")
        # las almenas del cuerpo
        for xx in range(x - 5, x + 6):
            for z in (z0, z1):
                self.pon(xx, S + 23, z, P if (xx + z) % 2 else f"{P}_muro")
        for z in range(z0, z1 + 1):
            for xx in (x - 5, x + 5):
                self.pon(xx, S + 23, z, P if (xx + z) % 2 else f"{P}_muro")
        self.caja(x - 4, S + 22, z0 + 1, x + 4, S + 22, z1 - 1, "losas_puerto")
        # faroles a los lados del paso, por dentro
        for xx in (x - 3, x + 3):
            self.pon(xx, S + 5, z0 - 2, "farol_pared", facing="north")
        self.marca(x - 6, z0 - 1, x + 6, z1 + 1)
        # la cuesta: de la puerta hacia el sur, bajando por la ladera (adoquines; escalones donde baja mas de uno)
        y_prev = S
        for z in range(z1 + 2, z1 + 70):
            ys = [self.cima(xx, z) for xx in range(x - 3, x + 4)]
            yt = max(ys)
            yt = min(yt, y_prev)
            if yt < y_prev - 1:
                yt = y_prev - 1
            for xx in range(x - 3, x + 4):
                self.cimientos(xx, z, yt - 1)
                if abs(xx - x) == 3:
                    self.pon(xx, yt, z, P)
                    self.pon(xx, yt + 1, z, f"{P}_muro")
                elif yt < y_prev:
                    self.pon(xx, yt, z, f"{P}_escalera", facing="north", half="bottom", shape="straight")
                    self.pon(xx, yt - 1, z, P)
                else:
                    self.pon(xx, yt, z, "adoquin_puerto")
                for y in range(yt + 1, yt + 5):
                    if abs(xx - x) < 3:
                        self.pon(xx, y, z, "minecraft:air")
            y_prev = yt
            if yt <= max(self.cima(x, z + 1), self.cima(x, z + 2)) and z > z1 + 6:
                break

    def portillo_oeste(self):
        """El portillo del oeste: un paso de 3 de ancho por la muralla, con su arco y una puerta de hierro, hacia el llano."""
        z = PORTILLO_Z
        xs = [x for x in range(10690, 10730) if 2.5 <= self.d(x, z) < 5.5]
        if not xs:
            return
        for x in xs:
            self.aire(x, S + 1, z - 1, x, S + 4, z + 1)
            self.pon(x, S, z, "adoquin_puerto")
        xo = min(xs)
        self.pon(xo, S + 1, z, "porton_hierro", facing="west", half="lower", hinge="left", open="false", powered="false")
        self.pon(xo, S + 2, z, "porton_hierro", facing="west", half="upper", hinge="left", open="false", powered="false")
        for dz in (-1, 1):
            self.pon(xo, S + 1, z + dz, P)
            self.pon(xo, S + 2, z + dz, P)
        for x in xs:
            self.pon(x, S + 4, z - 1, f"{P}_escalera", facing="north", half="top", shape="straight")
            self.pon(x, S + 4, z + 1, f"{P}_escalera", facing="south", half="top", shape="straight")

    # ------------------------------------------------------------------------------------------- el alcazar
    def torre_homenaje(self):
        """La torre del homenaje: 21 x 21, muros de 3, ocho pisos de 8 (el bajo, la armeria, la sala del senor con su
        chimenea, el dormitorio, la biblioteca, la sala de guardia y dos mas), ventanas emplomadas en las cuatro caras, la
        escalera de mano por todos los pisos, la cornisa sobre canes con almenas, garitas redondas en las esquinas con su
        cono y la linterna de en medio (9 x 9) con su chapitel de pizarra y el gallardete."""
        x0, z0, n = KEEP
        x1, z1 = x0 + n - 1, z0 + n - 1
        top = S + 64
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.cimientos(x, z, S)
                borde = min(x - x0, x1 - x, z - z0, z1 - z)
                for y in range(S + 1, top + 1):
                    if borde < 3:
                        self.pon(x, y, z, self.piedra(x, y, z))
                    elif (y - S) % 8 == 0:
                        self.pon(x, y, z, "madera_roble")
                    else:
                        self.pon(x, y, z, "minecraft:air")
                self.pon(x, S, z, P if borde < 3 else "losas_puerto")
        self.marca(x0 - 1, z0 - 1, x1 + 1, z1 + 1)
        # el zocalo en talud
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if x0 <= x <= x1 and z0 <= z <= z1:
                    continue
                f = "west" if x < x0 else "east" if x > x1 else "north" if z < z0 else "south"
                self.cimientos(x, z, S)
                self.pon(x, S + 1, z, f"{P}_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
        # las ventanas: dos en cada cara por piso (de dos de alto, con el derrame)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        for k in range(1, 8):
            y = S + 8 * k + 3
            for off in (-4, 4):
                self.ventana(cx + off, y, z0, "north")
                self.hueco(cx + off, y, z0 + 1, "north")
                self.hueco(cx + off, y, z0 + 2, "north")
                self.ventana(cx + off, y, z1, "south")
                self.hueco(cx + off, y, z1 - 1, "south")
                self.hueco(cx + off, y, z1 - 2, "south")
                self.ventana(x0, y, cz + off, "west")
                self.hueco(x0 + 1, y, cz + off, "west")
                self.hueco(x0 + 2, y, cz + off, "west")
                self.ventana(x1, y, cz + off, "east")
                self.hueco(x1 - 1, y, cz + off, "east")
                self.hueco(x1 - 2, y, cz + off, "east")
        # la puerta (al oeste, al patio) con su escalinata
        for dy, mitad in ((1, "lower"), (2, "upper")):
            self.pon(x0, S + dy, cz, "madera_negra_puerta", facing="west", half=mitad, hinge="left", open="false",
                     powered="false")
            self.pon(x0 + 1, S + dy, cz, "minecraft:air")
            self.pon(x0 + 2, S + dy, cz, "minecraft:air")
        self.pon(x0, S + 3, cz, "sillar_puerto_liso_arco", facing="west")
        self.pon(x0 - 1, S + 4, cz, "escudo_pared", facing="west")
        # la escalera de mano: en el rincon del noreste, por todos los pisos
        for y in range(S + 1, top):
            self.pon(x1 - 3, y, z0 + 3, "escalera_mano_roble", facing="west")
        # la cornisa sobre canes, el adarve y las almenas
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                fuera = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
                if fuera:
                    f = "west" if x < x0 else "east" if x > x1 else "north" if z < z0 else "south"
                    self.pon(x, top - 1, z, f"{P}_escalera", facing=OPUESTO[f], half="top", shape="straight")
                    self.pon(x, top, z, P)
                    self.pon(x, top + 1, z, P if (x + z) % 2 else f"{P}_muro")
                    if (x + z) % 2:
                        self.pon(x, top + 2, z, f"{P}_losa", type="bottom")
                else:
                    self.pon(x, top, z, "losas_puerto")
        # las garitas de las esquinas: torrecillas redondas (de las que salen del adarve) con su cono
        for (gx, gz) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
            self.torre(gx, gz, 2.6, 9, techo="cono", base=top, bandera=False, cimiento=False)
        # la linterna de en medio con su chapitel
        lx0, lz0 = cx - 4, cz - 4
        for x in range(lx0, lx0 + 9):
            for z in range(lz0, lz0 + 9):
                borde = min(x - lx0, lx0 + 8 - x, z - lz0, lz0 + 8 - z)
                for y in range(top + 1, top + 13):
                    self.pon(x, y, z, P if borde == 0 else "minecraft:air")
        for y in (top + 4, top + 8):
            for off in (-2, 2):
                self.ventana(cx + off, y, lz0, "north")
                self.ventana(cx + off, y, lz0 + 8, "south")
                self.ventana(lx0, y, cz + off, "west")
                self.ventana(lx0 + 8, y, cz + off, "east")
        for k in range(0, 6):
            for x in range(lx0 - 1 + k, lx0 + 10 - k):
                for z in range(lz0 - 1 + k, lz0 + 10 - k):
                    borde = min(x - (lx0 - 1 + k), lx0 + 9 - k - x, z - (lz0 - 1 + k), lz0 + 9 - k - z)
                    for dy in range(3):
                        y = top + 13 + 3 * k + dy
                        if borde == 0 and dy == 0:
                            f = hacia(x - cx, z - cz)
                            self.pon(x, y, z, "pizarra_azul_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
                        else:
                            self.pon(x, y, z, "pizarra_azul")
        yp = top + 13 + 18
        self.pon(cx, yp, cz, "pizarra_azul")
        self.pon(cx, yp + 1, cz, "sillar_puerto_muro")
        self.pon(cx, yp + 2, cz, "gallardete", facing="north")
        self.amueblar_homenaje(x0, z0, x1, z1)

    def amueblar_homenaje(self, x0, z0, x1, z1):
        """Lo de dentro de la torre del homenaje, piso a piso."""
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        a0, a1, b0, b1 = x0 + 3, x1 - 3, z0 + 3, z1 - 3      # lo de dentro: 15 x 15
        r = self.rng
        # el bajo: el almacen (barriles, cajas, sacos)
        y = S + 1
        for x in range(a0, a1 + 1, 2):
            self.pon(x, y, b0, "barril", axis="y")
            self.pon(x, y, b1, "caja" if x % 4 else "barril_viejo", **({} if x % 4 else {"axis": "y"}))
        for z in range(b0 + 2, b1 - 1, 3):
            self.pon(a0, y, z, "sacos", facing="east")
        self.pon(cx, y + 6, cz, "farol", hanging="true", waterlogged="false")
        # 1: la armeria
        y = S + 9
        for z in range(b0, b1 + 1, 3):
            self.pon(a0, y, z, "armero", facing="east")
            self.pon(a1, y, z, "armadura", facing="west")
        for x in range(a0 + 2, a1 - 1, 4):
            self.pon(x, y + 2, b0, "espadas_pared", facing="south")
        self.pon(cx, y, cz, "mesa_roble")
        self.pon(cx, y + 1, cz, "yelmo_suelo", facing="north")
        self.pon(cx, y + 6, cz, "arana")
        # 2: la sala del senor: la chimenea, la mesa, sillas, tapices, la alfombra
        y = S + 17
        for x in range(cx - 2, cx + 3):
            self.pon(x, y, b0, P)
            self.pon(x, y + 3, b0, f"{P}_cornisa", facing="south")
        self.pon(cx, y, b0, "hoguera")
        for x in range(cx - 1, cx + 2):
            self.pon(x, y + 1, b0, "minecraft:air")
            self.pon(x, y + 2, b0, "minecraft:air")
        for x in range(cx - 3, cx + 4):
            for z in range(cz - 2, cz + 3):
                self.pon(x, y, z, "alfombra_roja")
        for z in range(cz - 1, cz + 2):
            self.pon(cx, y, z, "mesa_caoba")
            self.pon(cx - 1, y, z, "silla_caoba", facing="east")
            self.pon(cx + 1, y, z, "silla_caoba", facing="west")
        self.pon(cx, y + 1, cz, "candelabro_oro", facing="north")
        self.pon(cx, y, cz + 2, "trono_piedra", facing="north")
        for x in (a0, a1):
            for z in range(cz - 3, cz + 4):
                for dy in range(2, 6):
                    self.pon(x, y + dy, z, "tapiz_rojo" if x == a0 else "tapiz_azul", facing="east" if x == a0 else "west")
        self.pon(cx, y + 6, cz, "arana_oro")
        # 3: el dormitorio: la cama, el arcon, la alacena, la mesa con el tintero, el espejo
        y = S + 25
        self.pon(cx, y, b1 - 1, "cama_negra", facing="south", part="foot")
        self.pon(cx, y, b1, "cama_negra", facing="south", part="head")
        self.pon(cx, y, b1 - 2, "arcon_roble", facing="north", abierto="false", brilla="false")
        for x in range(cx - 2, cx + 3):
            for z in range(cz - 2, cz + 3):
                self.pon(x, y, z, "piel_oso" if (x, z) == (cx, cz) else "alfombra_azul")
        self.pon(a0, y, cz, "alacena_negra", facing="east")
        self.pon(a1, y, cz - 2, "mesa_negra")
        self.pon(a1, y + 1, cz - 2, "tintero", facing="west")
        self.pon(a1 - 1, y, cz - 2, "silla_negra", facing="east")
        self.pon(a1, y + 2, cz + 2, "espejo", facing="west")
        self.pon(cx, y + 6, cz, "arana_oro")
        # 4: la biblioteca
        y = S + 33
        for z in range(b0, b1 + 1):
            for dy in range(0, 4):
                self.pon(a0, y + dy, z, "estanteria_caoba")
                self.pon(a1, y + dy, z, "estanteria_caoba")
        for x in range(a0 + 1, a1, 2):
            for dy in range(0, 4):
                self.pon(x, y + dy, b0, "estanteria_caoba")
        self.pon(cx, y, cz, "atril", facing="north")
        self.pon(cx - 3, y, cz + 2, "mesa_caoba")
        self.pon(cx - 3, y + 1, cz + 2, "libros", cuantos="3")
        self.pon(cx - 3, y, cz + 3, "silla_caoba", facing="north")
        self.pon(cx + 3, y, cz + 2, "mesa_caoba")
        self.pon(cx + 3, y + 1, cz + 2, "pergaminos", facing="north")
        self.pon(cx, y + 6, cz, "arana_oro")
        # 5: la sala de guardia
        y = S + 41
        for z in range(b0, b1 + 1, 3):
            self.pon(a0, y, z, "jergon", facing="east")
            self.pon(a1, y, z, "arcon_hierro", facing="west", abierto="false", brilla="false")
        self.pon(cx, y, cz, "mesa_roble")
        for dz in (-1, 1):
            self.pon(cx, y, cz + dz, "taburete_roble")
        self.pon(cx, y + 1, cz, "vela_blanca", velas="2")
        # 6 y 7: el mirador (vacio, con faroles) y la sala alta
        for y in (S + 49, S + 57):
            self.pon(cx, y + 6, cz, "farol", hanging="true", waterlogged="false")
            for x in (a0, a1):
                self.pon(x, y, cz, "banco_roble", facing="east" if x == a0 else "west")
        _ = r

    def palacio(self):
        """El palacio: el ala del este, a lo largo del cantil, de 17 de fondo y unos 100 de largo; tres pisos (7, 14 y 7: el
        de en medio, el gran salon de dos alturas en el centro y las antecamaras a los lados), ventanas emplomadas al mar y al
        patio, la cornisa, el tejado de pizarra azul a 2 por 1 con lucarnas y chimeneas con humo, torres redondas en las dos
        esquinas del sur y del cantil; por dentro, la cocina y las despensas abajo, el gran salon con el estrado, y arriba los
        dormitorios."""
        xa, xb, za, zb = PALACIO
        y1, y2, y3, ytop = S + 8, S + 22, S + 30, S + 31
        for x in range(xa, xb + 1):
            for z in range(za, zb + 1):
                self.cimientos(x, z, S)
                borde = min(x - xa, xb - x, z - za, zb - z)
                for y in range(S + 1, ytop + 1):
                    if borde < 2:
                        self.pon(x, y, z, self.piedra(x, y, z))
                    elif y in (y1, y2, y3):
                        self.pon(x, y, z, "madera_roble")
                    else:
                        self.pon(x, y, z, "minecraft:air")
                self.pon(x, S, z, P if borde < 2 else "losas_puerto")
        self.marca(xa - 1, za - 1, xb + 1, zb + 1)
        # (el zocalo en talud por el lado del cantil)
        for z in range(za, zb + 1):
            self.cimientos(xb + 1, z, S)
            self.pon(xb + 1, S + 1, z, f"{P}_escalera", facing="west", half="bottom", shape="straight")
        # las ventanas: abajo pequenas (de 2), en el salon altas (2 + 2, con la imposta en medio), arriba de 2
        zs_salon = range(za + 30, zb - 29)
        for z in range(za + 3, zb - 2, 4):
            salon = z in zs_salon
            for (xw, xi, cara) in ((xb, xb - 1, "east"), (xa, xa + 1, "west")):
                self.ventana(xw, S + 3, z, cara)
                self.hueco(xi, S + 3, z, cara)
                if salon:
                    for y in (y1 + 3, y1 + 7):
                        self.ventana(xw, y, z, cara, alto=3)
                        self.hueco(xi, y, z, cara, alto=3)
                else:
                    self.ventana(xw, y1 + 4, z, cara)
                    self.hueco(xi, y1 + 4, z, cara)
                    self.ventana(xw, y1 + 10, z, cara)
                    self.hueco(xi, y1 + 10, z, cara)
                self.ventana(xw, y2 + 3, z, cara)
                self.hueco(xi, y2 + 3, z, cara)
        # el salon de dos alturas: sin el suelo de la sala de en medio (y1 + 7)
        # (las salas de los lados del piso de en medio, con su techo bajo a y1 + 7)
        for z in range(za + 2, zb - 1):
            if z in zs_salon:
                continue
            for x in range(xa + 2, xb - 1):
                self.pon(x, y1 + 7, z, "madera_roble")
        # las paredes de dentro: los tabiques entre las salas (los dos del salon y uno mas a cada lado), con su puerta en cada
        # piso
        for zt in (za + 14, za + 29, zb - 29, zb - 14):
            for x in range(xa + 2, xb - 1):
                for y in range(S + 1, y3):
                    if y in (y1, y2, y1 + 7):
                        continue
                    self.pon(x, y, zt, "enlucido_puerto")
            for y0 in (S + 1, y1 + 1, y1 + 8, y2 + 1):
                for dy in (0, 1):
                    self.pon((xa + xb) // 2, y0 + dy, zt, "minecraft:air")
        # las impostas de cada piso (losas que salen) y las pilastras de piedra labrada entre las ventanas, al patio y al mar
        for yi in (y1, y2):
            for z in range(za - 1, zb + 2):
                for xw in (xa - 1, xb + 1):
                    if self.o.que(xw, yi, z) in ("#nada", "minecraft:air"):
                        self.pon(xw, yi, z, f"{P}_losa", type="top")
        for z in range(za + 1, zb, 4):
            for (xw, f) in ((xa - 1, "west"), (xb + 1, "east")):
                for y in range(S + 1, ytop):
                    if y in (y1, y2):
                        continue
                    if self.o.que(xw, y, z) in ("#nada", "minecraft:air"):
                        self.pon(xw, y, z, "sillar_puerto_liso_muro")
                self.pon(xw, S + 1, z, "sillar_puerto_liso")
        # la cornisa y el pretil, el tejado a dos aguas con lucarnas y chimeneas
        ancho = xb - xa + 1
        for z in range(za - 1, zb + 2):
            for x in range(xa - 1, xb + 2):
                fuera = x in (xa - 1, xb + 1) or z in (za - 1, zb + 1)
                if fuera:
                    self.pon(x, ytop, z, f"{P}_losa", type="top")
        mid = (xa + xb) / 2.0
        for z in range(za, zb + 1):
            for x in range(xa, xb + 1):
                e = (ancho / 2.0) - abs(x - mid)
                h = int(math.floor(e * 2))
                if abs(x - mid) < 0.6:
                    self.pon(x, ytop + h, z, "pizarra_azul_losa", type="bottom")
                    self.pon(x, ytop + h - 1, z, "pizarra_azul")
                else:
                    self.pon(x, ytop + h, z, "pizarra_azul_escalera", facing="east" if x < mid else "west", half="bottom",
                             shape="straight")
                    if h >= 1:
                        self.pon(x, ytop + h - 1, z, "pizarra_azul")
        # los hastiales de los extremos: de piedra (rellenan el triangulo)
        for z in (za, zb):
            for x in range(xa, xb + 1):
                e = (ancho / 2.0) - abs(x - mid)
                for y in range(ytop + 1, ytop + int(math.floor(e * 2)) - 1):
                    self.pon(x, y, z, P)
        # lucarnas (al mar y al patio) y chimeneas
        for z in range(za + 6, zb - 4, 12):
            for (xl, cara) in ((xb - 2, "east"), (xa + 2, "west")):
                yb = ytop + 4
                self.pon(xl, yb, z, "ventana_puerto", facing=cara, encendida="false")
                self.pon(xl, yb + 1, z, "ventana_puerto", facing=cara, encendida="false")
                for dz in (-1, 1):
                    for dy in range(0, 3):
                        self.pon(xl, yb + dy, z + dz, P)
                self.pon(xl, yb + 2, z, P)
                self.pon(xl, yb + 3, z, "pizarra_azul_losa", type="bottom")
                for dz in (-1, 1):
                    self.pon(xl, yb + 3, z + dz, "pizarra_azul_escalera", facing="north" if dz > 0 else "south",
                             half="bottom", shape="straight")
        for k, z in enumerate(range(za + 12, zb - 6, 18)):
            xc = xa + 1 if k % 2 == 0 else xb - 1
            yc = ytop + 11
            for y in range(ytop + 1, yc + 1):
                self.pon(xc, y, z, "ladrillo_cocido")
                self.pon(xc, y, z + 1, "ladrillo_cocido")
            self.pon(xc, yc + 1, z, "remate_chimenea")
            self.pon(xc, yc + 1, z + 1, "remate_chimenea")
        # las torres redondas de las esquinas del sur (al cantil y al patio)
        self.torre(xb, zb, 4.0, 36, techo="cono")
        self.torre(xa, zb, 3.6, 34, techo="cono")
        # la entrada del patio al palacio: la puerta grande al gran salon (por la escalera de fuera) y la de abajo
        zc = (za + zb) // 2
        for dz, bis in ((-1, "left"), (0, "right")):
            for dy, mitad in ((1, "lower"), (2, "upper")):
                self.pon(xa, S + dy, zc + dz, "madera_negra_puerta", facing="west", half=mitad, hinge=bis, open="false",
                         powered="false")
                self.pon(xa + 1, S + dy, zc + dz, "minecraft:air")
        # la escalinata de fuera al salon (del patio al piso de en medio), pegada a la fachada del patio
        for k in range(0, 8):
            z = zc + 6 + k
            for x in (xa - 1, xa - 2, xa - 3):
                self.cimientos(x, z, S)
                for y in range(S + 1, S + 1 + k):
                    self.pon(x, y, z, P)
                self.pon(x, S + 1 + k, z, f"{P}_escalera", facing="south", half="bottom", shape="straight")
            self.pon(xa - 4, S + 1 + k, z, P)
            self.pon(xa - 4, S + 2 + k, z, f"{P}_muro")
        z_top = zc + 14
        for z in range(z_top, z_top + 3):
            for x in (xa - 1, xa - 2, xa - 3):
                for y in range(S + 1, y1 + 1):
                    self.pon(x, y, z, P)
        for dy, mitad in ((1, "lower"), (2, "upper")):
            self.pon(xa, y1 + dy, z_top + 1, "madera_negra_puerta", facing="west", half=mitad, hinge="left", open="false",
                     powered="false")
            self.pon(xa + 1, y1 + dy, z_top + 1, "minecraft:air")
        self.amueblar_palacio(xa, xb, za, zb, y1, y2, zs_salon)

    def firme(self, x, y, z):
        """Si en (x, y, z) hay piedra (para colgar algo delante)."""
        q = self.o.que(x, y, z)
        return q.startswith("darkcraft:sillar_puerto") and "[" not in q or q in ("darkcraft:enlucido_puerto",)

    def amueblar_palacio(self, xa, xb, za, zb, y1, y2, zs_salon):
        """El gran salon (las mesas largas con bancos, el estrado con el trono, estandartes y el tapiz, dos chimeneas, aranas,
        tapices, la alfombra), la cocina y las despensas abajo, y los dormitorios arriba."""
        a0, a1 = xa + 2, xb - 2
        s0, s1 = zs_salon.start, zs_salon.stop - 1
        cxs = (a0 + a1) // 2
        y = y1 + 1
        # la alfombra y las mesas largas a los lados, con bancos, velas y calices
        for z in range(s0 + 5, s1 - 3):
            self.pon(cxs, y, z, "alfombra_roja")
            for xm in (cxs - 3, cxs + 3):
                self.pon(xm, y, z, "mesa_roble")
                self.pon(xm - 1, y, z, "banco_roble", facing="east")
                self.pon(xm + 1, y, z, "banco_roble", facing="west")
                if z % 4 == 0:
                    self.pon(xm, y + 1, z, "vela_blanca", velas="3")
                elif z % 4 == 2:
                    self.pon(xm, y + 1, z, "caliz")
        # el estrado al norte del salon: tres de fondo y uno de media altura delante, el trono dorado y dos sillas
        for dz in range(0, 4):
            for x in range(a0, a1 + 1):
                if dz < 3:
                    self.pon(x, y, s0 + dz, "sillar_puerto_liso")
                else:
                    self.pon(x, y, s0 + dz, "sillar_puerto_liso_losa", type="bottom")
        self.pon(cxs, y + 1, s0 + 1, "trono_oro", facing="south")
        for dx in (-2, 2):
            self.pon(cxs + dx, y + 1, s0 + 1, "silla_caoba", facing="south")
        # detras del trono, el tapiz dorado y los estandartes de la ciudad (contra el tabique del norte del salon)
        for dx in range(-1, 2):
            for dy in range(2, 8):
                self.pon(cxs + dx, y + dy, s0, "tapiz_dorado", facing="south")
        for dx in (-4, 4):
            self.pon(cxs + dx, y + 6, s0, "estandarte_puerto", facing="south")
        # las chimeneas en el muro del patio: los lados de piedra, el fuego, la repisa y la campana encima
        for zc in (s0 + 12, s1 - 10):
            for z in (zc - 2, zc + 2):
                for dy in range(0, 4):
                    self.pon(a0, y + dy, z, P)
            for z in range(zc - 1, zc + 2):
                for dy in range(1, 3):
                    self.pon(a0, y + dy, z, "minecraft:air")
                self.pon(a0, y, z, "sillar_puerto_liso")
            self.pon(a0, y + 1, zc, "hoguera")
            for z in range(zc - 2, zc + 3):
                self.pon(a0, y + 3, z, f"{P}_cornisa", facing="east")
                for dy in range(4, 7):
                    self.pon(a0, y + dy, z, P)
        # aranas colgadas del techo del salon y tapices entre las ventanas del lado del mar
        for z in range(s0 + 6, s1 - 2, 8):
            for dy in range(9, 13):
                self.pon(cxs, y + dy, z, "cadena_oro", axis="y")
            self.pon(cxs, y + 8, z, "arana_oro")
        for z in range(s0 + 5, s1, 2):
            if all(self.firme(a1 + 1, y + dy, z) for dy in range(7, 11)):
                for dy in range(7, 11):
                    self.pon(a1, y + dy, z, "tapiz_azul", facing="west")
        # la cocina (abajo, al sur): fogones, la mesa grande, barriles, sacos, alacenas
        y = S + 1
        for z in range(zb - 12, zb - 2):
            if z % 4 == 0:
                self.pon(a1, y, z, "caldero")
            else:
                self.pon(a1, y, z, "barril", axis="y")
        for z in range(zb - 11, zb - 5):
            self.pon(cxs, y, z, "mesa_roble")
            if z % 2 == 0:
                self.pon(cxs, y + 1, z, "cesta", facing="north")
        self.pon(a0, y, zb - 8, "hoguera")
        for z in (zb - 12, zb - 4):
            self.pon(a0, y, z, "alacena_roble", facing="east")
        for z in range(zb - 12, zb - 3, 2):
            self.pon(cxs + 2, y, z, "sacos", facing="west")
        # las despensas (abajo, al norte)
        for z in range(za + 3, za + 12, 2):
            self.pon(a0, y, z, "barril_viejo", axis="y")
            self.pon(a1, y, z, "caja_vieja")
        # los dormitorios (arriba): una cama con su arcon cada 7, la alacena, la mesa con su vela y la alfombra
        y = y2 + 1
        for z in range(za + 4, zb - 3, 7):
            self.pon(a1 - 1, y, z, "cama_roble", facing="east", part="foot")
            self.pon(a1, y, z, "cama_roble", facing="east", part="head")
            self.pon(a1 - 2, y, z, "arcon_roble", facing="west", abierto="false", brilla="false")
            self.pon(a0, y, z, "alacena_roble", facing="east")
            self.pon(a0, y, z + 2, "mesa_roble")
            self.pon(a0, y + 1, z + 2, "vela_blanca", velas="1")
            self.pon(cxs, y, z + 1, "alfombra_azul")
        # la escalera de mano de piso a piso (en el extremo del norte, contra el muro)
        for yy in range(S + 1, y2 + 6):
            self.pon(a1, yy, za + 2, "escalera_mano_roble", facing="south")

    def muro_dentro(self):
        """El muro del alcazar (al oeste y al sur del patio de honor): dos de grueso y catorce de alto con su adarve y almenas,
        la puerta de dentro (con su arco, el escudo y dos torres pequenas) y el patio de honor (losas, la fuente en medio,
        arriates de flores y setos, bancos y farolas)."""
        x0 = MURO_IN
        za, zb = PALACIO[2] - 22, PALACIO[3]
        top = S + 14
        # el muro del oeste (x0 - 1 .. x0) de za a zb, y el del sur (zb - 1 .. zb) de x0 al palacio
        for z in range(za, zb + 1):
            for x in (x0 - 1, x0):
                self.cimientos(x, z, S)
                for y in range(S + 1, top + 1):
                    self.pon(x, y, z, self.piedra(x, y, z))
                self.pon(x, top + 1, z, P if (z + x) % 2 else f"{P}_muro")
        for x in range(x0, PALACIO[0]):
            for z in (zb - 1, zb):
                self.cimientos(x, z, S)
                for y in range(S + 1, top + 1):
                    self.pon(x, y, z, self.piedra(x, y, z))
                self.pon(x, top + 1, z, P if (z + x) % 2 else f"{P}_muro")
        # el muro del norte del alcazar, de la torre del homenaje al muro del oeste
        for x in range(x0, KEEP[0]):
            for z in (za, za + 1):
                self.cimientos(x, z, S)
                for y in range(S + 1, top + 1):
                    self.pon(x, y, z, self.piedra(x, y, z))
                self.pon(x, top + 1, z, P if (z + x) % 2 else f"{P}_muro")
        self.marca(x0 - 2, za - 1, PALACIO[0], zb + 1)
        # la puerta de dentro (en medio del muro del oeste) y sus torres
        zc = (za + zb) // 2
        for z in range(zc - 2, zc + 3):
            for x in (x0 - 1, x0):
                for y in range(S + 1, S + 7):
                    self.pon(x, y, z, "minecraft:air")
                self.pon(x, S, z, "adoquin_puerto")
        for z in (zc - 2, zc + 2):
            self.pon(x0 - 1, S + 6, z, f"{P}_escalera", facing="north" if z < zc else "south", half="top", shape="straight")
        self.pon(x0 - 2, S + 8, zc, "escudo_pared", facing="west")
        for z in (zc - 6, zc + 6):
            self.torre(x0 - 1, z, 3.2, 22, techo="cono")
        # el patio de honor: losas, la fuente, arriates, bancos y farolas
        for x in range(x0 + 1, PALACIO[0]):
            for z in range(za + 2, zb - 1):
                if self.o.que(x, S + 1, z) not in ("#nada", "minecraft:air"):
                    continue
                self.pon(x, S, z, "losas_puerto")
        fx, fz = (x0 + PALACIO[0]) // 2, zc
        self.pon(fx, S + 1, fz, "fuente")
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if max(abs(dx), abs(dz)) == 3:
                    self.pon(fx + dx, S + 1, fz + dz, f"{P}_losa", type="bottom")
        for (ax, az) in ((fx - 8, zc - 20), (fx + 8, zc - 20), (fx - 8, zc + 20), (fx + 8, zc + 20)):
            for dx in range(-3, 4):
                for dz in range(-5, 6):
                    borde = max(abs(dx) == 3, abs(dz) == 5)
                    if borde:
                        self.pon(ax + dx, S + 1, az + dz, "hojas_roble")
                    else:
                        self.pon(ax + dx, S, az + dz, "hierba_verde")
                        r = self.rng.random()
                        if r < 0.45:
                            self.pon(ax + dx, S + 1, az + dz, str(self.rng.choice(
                                ["flores_prado", "flores_oro", "flores_sangre", "trebol"])))
        for z in range(za + 6, zb - 4, 10):
            self.pon(x0 + 2, S + 1, z, "banco_roble", facing="east")
            self.pon(x0 + 2, S + 1, z + 5, "farola")

    # ------------------------------------------------------------------------------------------- el patio de armas
    def capilla(self):
        """La capilla (gotica, de 13 x 33, la cabecera al este): los muros con contrafuertes, ventanas de dos luces con
        vidrieras (las de la catedral: las mismas piezas), la portada al oeste con su arco, el roseton pequeno de bloques, el
        tejado de pizarra azul, la espadana con su campana; dentro, el altar, bancos, velas, la alfombra y aranas."""
        x0, z0 = CAPILLA
        x1, z1 = x0 + 32, z0 + 12
        top = S + 14
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.cimientos(x, z, S)
                borde = min(x - x0, x1 - x, z - z0, z1 - z)
                for y in range(S + 1, top + 1):
                    self.pon(x, y, z, self.piedra(x, y, z) if borde < 2 else "minecraft:air")
                self.pon(x, S, z, P if borde < 2 else "suelo_ajedrez")
        self.marca(x0 - 3, z0 - 3, x1 + 3, z1 + 3)
        # las ventanas de los costados: las de la nave lateral de la catedral (lienzo de 5 x 11, la ventana de 3 x 9) en los
        # tramos de 7 (los muros miran al norte y al sur: las mismas piezas)
        baja = self.cortes.get(("v3", 9)) if hasattr(self, "cortes") else None
        if baja is None:
            baja = E.ventana(3, 9, grosor=2, luces=2, vidrio=CP.V_NAVE)
        for xw in range(x0 + 4, x1 - 4, 7):
            # norte: la cara de fuera en z0 (el lienzo mira al norte), sur: en z1
            self.m.pieza(baja, (xw, S + 2, z0 - 1), "north")
            self.m.pieza(baja, (xw, S + 2, z1 - 1), "south")
        # los contrafuertes entre las ventanas
        for xc in range(x0 + 2, x1, 7):
            for z, f in ((z0 - 1, "north"), (z1 + 1, "south")):
                for y in range(S + 1, top - 2):
                    self.pon(xc, y, z, P)
                self.pon(xc, top - 2, z, f"{P}_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
                self.cimientos(xc, z, S)
        # la portada al oeste: el arco de piedra labrada, la puerta doble (de madera tallada, la de las iglesias) y el roseton
        # de bloques encima
        zc = (z0 + z1) // 2
        for z in range(zc - 1, zc + 2):
            for y in range(S + 1, S + 5):
                self.pon(x0, y, z, "minecraft:air")
                self.pon(x0 + 1, y, z, "minecraft:air")
        for dz, bis in ((-1, "left"), (1, "right")):
            for dy, mitad in ((1, "lower"), (2, "upper")):
                self.pon(x0 + 1, S + dy, zc + dz, "puerta_iglesia", facing="west", half=mitad, hinge=bis, open="false",
                         powered="false")
        # el parteluz, de piedra entera (parte 11i: era un muro, mas estrecho, y a sus lados se veia la capilla por dentro)
        self.pon(x0 + 1, S + 1, zc, "sillar_puerto_liso")
        self.pon(x0 + 1, S + 2, zc, "sillar_puerto_liso")
        # el timpano encima de las puertas (parte 11i: estaba hueco y por encima de las hojas se veia la capilla por dentro)
        for z in range(zc - 1, zc + 2):
            for y in (S + 3, S + 4):
                self.pon(x0 + 1, y, z, "sillar_puerto_liso")
        for z in range(zc - 2, zc + 3):
            self.pon(x0 - 1, S + 5, z, "sillar_puerto_liso_cornisa", facing="west")
        for dz in range(-2, 3):
            for dy in range(-2, 3):
                if dz * dz + dy * dy <= 5:
                    self.pon(x0, S + 9 + dy, zc + dz, "vidriera_roja_panel" if dz * dz + dy * dy <= 1 else "vidriera_azul_panel")
                    self.pon(x0 + 1, S + 9 + dy, zc + dz, "minecraft:air")
        # el hastial de los dos lados (oeste y este) y el tejado a dos aguas (2:1)
        ancho = z1 - z0 + 1
        mid = (z0 + z1) / 2.0
        for x in range(x0, x1 + 1):
            for z in range(z0 - 1, z1 + 2):
                e = (ancho / 2.0 + 1) - abs(z - mid)
                h = int(math.floor(e * 2))
                if h <= 0:
                    continue
                for y in range(top + 1, top + h):
                    self.pon(x, y, z, P if x in (x0, x1) else "minecraft:air")
                if abs(z - mid) < 0.6:
                    self.pon(x, top + h, z, "pizarra_azul_losa", type="bottom")
                else:
                    self.pon(x, top + h, z, "pizarra_azul_escalera", facing="south" if z < mid else "north", half="bottom",
                             shape="straight")
                    self.pon(x, top + h - 1, z, "pizarra_azul")
        # la espadana (al oeste) con la campana
        for y in range(top + 15, top + 21):
            for z in (zc - 1, zc + 1):
                self.pon(x0, y, z, P)
        self.pon(x0, top + 21, zc, P)
        self.pon(x0, top + 22, zc, "sillar_puerto_muro")
        self.pon(x0, top + 20, zc, "campana", facing="west")
        self.pon(x0, top + 21, zc - 1, f"{P}_escalera", facing="south", half="bottom", shape="straight")
        self.pon(x0, top + 21, zc + 1, f"{P}_escalera", facing="north", half="bottom", shape="straight")
        # dentro: el altar, bancos, la alfombra, velas y aranas
        for z in range(z0 + 2, z1 - 1):
            self.pon(x1 - 3, S + 1, z, "sillar_puerto_liso")
        self.pon(x1 - 3, S + 2, zc, "altar_piedra", facing="west")
        for dz in (-2, 2):
            self.pon(x1 - 3, S + 2, zc + dz, "candelabro_oro", facing="west")
        self.pon(x1 - 2, S + 4, zc, "tapiz_dorado", facing="west")
        for x in range(x0 + 3, x1 - 5):
            self.pon(x, S + 1, zc, "alfombra_roja")
        for x in range(x0 + 4, x1 - 6, 2):
            for z in list(range(z0 + 2, zc - 1)) + list(range(zc + 2, z1 - 1)):
                self.pon(x, S + 1, z, "banco_roble", facing="east")
        for x in (x0 + 9, x0 + 20):
            for y in range(S + 9, top + 1):
                self.pon(x, y, zc, "cadena_oro", axis="y")
            self.pon(x, S + 8, zc, "arana_oro")

    def cuarteles(self):
        """Los cuarteles (al norte del patio de armas, contra la muralla): una nave larga de piedra de dos pisos con literas
        (camas), arcones, armeros, mesas y bancos; el tejado de pizarra."""
        x0, z0, x1, z1 = 10745, -4262, 10795, -4250
        self.nave(x0, z0, x1, z1, 2, "cuartel")

    def cuadras(self):
        """Las cuadras (al oeste): una nave de un piso con pesebres (fardos de paja), el pajar arriba y el abrevadero."""
        x0, z0, x1, z1 = 10724, -4152, 10736, -4122
        self.nave(x0, z0, x1, z1, 1, "cuadra")

    def herreria(self):
        """La herreria (al sur del patio de armas): la fragua con su fuego y el fuelle, el yunque, barriles de agua, el armero."""
        x0, z0, x1, z1 = 10740, -4112, 10760, -4102
        self.nave(x0, z0, x1, z1, 1, "herreria")

    def nave(self, x0, z0, x1, z1, pisos, uso):
        """Una nave de piedra (x0..x1, z0..z1) de `pisos` de 6 con el tejado a dos aguas de pizarra (el caballete a lo largo del
        lado mas largo), ventanas, la puerta en medio del lado de dentro y lo de dentro segun el uso."""
        largo_x = x1 - x0 >= z1 - z0
        top = S + 6 * pisos
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.cimientos(x, z, S)
                borde = min(x - x0, x1 - x, z - z0, z1 - z)
                for y in range(S + 1, top + 1):
                    if borde == 0:
                        self.pon(x, y, z, self.piedra(x, y, z))
                    elif (y - S) % 6 == 0:
                        self.pon(x, y, z, "madera_roble")
                    else:
                        self.pon(x, y, z, "minecraft:air")
                self.pon(x, S, z, P if borde == 0 else ("losas_puerto" if uso != "cuadra" else "tierra"))
        self.marca(x0 - 1, z0 - 1, x1 + 1, z1 + 1)
        # ventanas en los lados largos
        if largo_x:
            for x in range(x0 + 3, x1 - 2, 4):
                for k in range(pisos):
                    self.ventana(x, S + 6 * k + 3, z0, "north")
                    self.ventana(x, S + 6 * k + 3, z1, "south")
        else:
            for z in range(z0 + 3, z1 - 2, 4):
                for k in range(pisos):
                    self.ventana(x0, S + 6 * k + 3, z, "west")
                    self.ventana(x1, S + 6 * k + 3, z, "east")
        # la puerta en medio del lado de dentro (al patio: el sur o el este)
        if largo_x:
            xc = (x0 + x1) // 2
            for dy, mitad in ((1, "lower"), (2, "upper")):
                self.pon(xc, S + dy, z1, "madera_negra_puerta", facing="south", half=mitad, hinge="left", open="false",
                         powered="false")
        else:
            zc = (z0 + z1) // 2
            for dz, bis in ((0, "left"), (1, "right")):
                for dy, mitad in ((1, "lower"), (2, "upper")):
                    self.pon(x1, S + dy, zc + dz, "madera_negra_puerta", facing="east", half=mitad, hinge=bis, open="false",
                             powered="false")
        # el tejado a dos aguas de 2:1 (por el lado corto) con los hastiales de piedra
        if largo_x:
            a0, a1, b0, b1 = z0 - 1, z1 + 1, x0, x1
        else:
            a0, a1, b0, b1 = x0 - 1, x1 + 1, z0, z1
        ancho = a1 - a0 + 1
        mid = (a0 + a1) / 2.0
        for a in range(a0, a1 + 1):
            e = ancho / 2.0 - abs(a - mid)
            h = int(math.floor(e * 2)) if e > 0 else 0
            for b in range(b0, b1 + 1):
                x, z = (b, a) if largo_x else (a, b)
                extremo = b in (b0, b1)
                for y in range(top + 1, top + h):
                    self.pon(x, y, z, P if extremo else "minecraft:air")
                if abs(a - mid) < 0.6:
                    self.pon(x, top + h, z, "pizarra_azul_losa", type="bottom")
                else:
                    f = (("south" if a < mid else "north") if largo_x else ("east" if a < mid else "west"))
                    self.pon(x, top + max(h, 0), z, "pizarra_azul_escalera", facing=f, half="bottom", shape="straight")
                    if h >= 1:
                        self.pon(x, top + h - 1, z, "pizarra_azul" if not extremo else P)
        # dentro
        if uso == "cuartel":
            for k in range(pisos):
                y = S + 6 * k + 1
                for x in range(x0 + 2, x1 - 1, 3):
                    self.pon(x, y, z0 + 1, "cama_roble", facing="north", part="head")
                    self.pon(x, y, z0 + 2, "cama_roble", facing="north", part="foot")
                    self.pon(x + 1, y, z0 + 1, "arcon_roble", facing="south", abierto="false", brilla="false")
                for x in range(x0 + 4, x1 - 3, 8):
                    self.pon(x, y, z1 - 3, "mesa_roble")
                    self.pon(x - 1, y, z1 - 3, "banco_roble", facing="east")
                    self.pon(x + 1, y, z1 - 3, "banco_roble", facing="west")
                    self.pon(x, y + 1, z1 - 3, "vela_blanca", velas="2")
                    self.pon(x + 3, y, z1 - 1, "armero", facing="north")
                self.pon((x0 + x1) // 2, y + 4, (z0 + z1) // 2, "farol", hanging="true", waterlogged="false")
            for y in range(S + 1, top):
                self.pon(x0 + 1, y, z1 - 1, "escalera_mano_roble", facing="east")
        elif uso == "cuadra":
            for z in range(z0 + 2, z1 - 1, 3):
                self.pon(x0 + 1, S + 1, z, "fardo_paja", axis="y")
                self.pon(x0 + 2, S + 1, z, "madera_roble_valla")
                self.pon(x0 + 2, S + 1, z + 1, "madera_roble_valla")
                self.pon(x0 + 1, S + 1, z + 1, "jergon", facing="east")
            for z in range(z0 + 2, z1 - 1, 6):
                self.pon(x1 - 1, S + 1, z, "barril", axis="y")
            self.pon((x0 + x1) // 2, S + 5, (z0 + z1) // 2, "farol", hanging="true", waterlogged="false")
        elif uso == "herreria":
            xc, zc = (x0 + x1) // 2, (z0 + z1) // 2
            for x in range(x0 + 1, x0 + 4):
                for z in range(z0 + 1, z0 + 4):
                    self.pon(x, S + 1, z, "ladrillo_cocido")
            self.pon(x0 + 2, S + 2, z0 + 2, "brasero")
            self.pon(xc, S + 1, zc, "yunque", facing="east")
            self.pon(xc + 3, S + 1, z0 + 1, "barril", axis="y")
            self.pon(xc + 4, S + 1, z0 + 1, "barril", axis="y")
            self.pon(x1 - 1, S + 1, zc, "armero", facing="west")
            self.pon(xc - 2, S + 1, z1 - 1, "mesa_roble")
            self.pon(xc - 2, S + 2, z1 - 1, "lingotes", facing="east")
            self.pon(xc, S + 5, zc, "farol", hanging="true", waterlogged="false")

    def patio_armas(self):
        """El patio de armas: los caminos de adoquines (de la puerta del sur al alcazar y a la capilla, y al portillo), el pozo,
        la liza (de arena, con una valla), los huertos, farolas, y hierba en lo demas."""
        # los caminos
        def camino(xa, za, xb, zb, ancho=2):
            n = int(max(abs(xb - xa), abs(zb - za)))
            for k in range(n + 1):
                x = int(round(xa + (xb - xa) * k / max(n, 1)))
                z = int(round(za + (zb - za) * k / max(n, 1)))
                for dx in range(-ancho, ancho + 1):
                    for dz in range(-ancho, ancho + 1):
                        i, kk = x + dx - X0, z + dz - Z0
                        if 0 <= i < SX and 0 <= kk < SZ and self.M[i, kk] and self.dist[i, kk] >= 5.5 \
                                and not self.ocupado[i, kk]:
                            self.pon(x + dx, S, z + dz, "adoquin_puerto")
        zp = max(z for z in range(-4110, -4060) if self.d(PUERTA_S, z) >= 1) - 15
        zg = (PALACIO[2] - 22 + PALACIO[3]) // 2          # la puerta del alcazar
        zcap = CAPILLA[1] + 6                               # la puerta de la capilla
        camino(PUERTA_S, zp, PUERTA_S, zg)
        camino(PUERTA_S, zg, MURO_IN - 3, zg)
        camino(PUERTA_S, PORTILLO_Z, 10718, PORTILLO_Z)
        camino(10718, PORTILLO_Z, 10718, zcap)
        camino(10718, zcap, CAPILLA[0] - 1, zcap, ancho=1)
        camino(10718, PORTILLO_Z, 10700, PORTILLO_Z, ancho=1)
        # el pozo
        px, pz = 10780, -4204
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                self.pon(px + dx, S + 1, pz + dz, P if (dx, dz) != (0, 0) else "minecraft:air")
        for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            self.pon(px + dx, S + 2, pz + dz, "madera_negra_valla")
            self.pon(px + dx, S + 3, pz + dz, "madera_negra_valla")
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                self.pon(px + dx, S + 4, pz + dz, "pizarra_azul_losa", type="bottom")
        self.pon(px, S + 3, pz, "cadena_hierro", axis="y")
        self.marca(px - 2, pz - 2, px + 2, pz + 2)
        # la liza: un rectangulo de arena con valla y dos postes con escudos
        lx0, lz0, lx1, lz1 = 10735, -4210, 10765, -4196
        for x in range(lx0, lx1 + 1):
            for z in range(lz0, lz1 + 1):
                borde = x in (lx0, lx1) or z in (lz0, lz1)
                self.pon(x, S, z, "arena_palida")
                if borde and not (z == (lz0 + lz1) // 2):
                    self.pon(x, S + 1, z, "madera_roble_valla")
        for x in (lx0 + 6, lx1 - 6):
            self.pon(x, S + 1, (lz0 + lz1) // 2, "madera_roble_valla")
            self.pon(x, S + 2, (lz0 + lz1) // 2, "escudo_roto", facing="east")
        self.marca(lx0, lz0, lx1, lz1)
        # farolas a lo largo del camino principal
        for z in range(zp - 2, -4185, -12):
            self.pon(PUERTA_S + 4, S + 1, z, "farola")
        # hierba en lo demas del patio (lo libre, dentro de la muralla)
        for i in range(SX):
            for k in range(SZ):
                if not self.M[i, k] or self.dist[i, k] < 5.5 or self.ocupado[i, k]:
                    continue
                x, z = X0 + i, Z0 + k
                if self.o.que(x, S, z) != "#nada":
                    continue
                self.pon(x, S, z, "hierba_verde")
                r = self.rng.random()
                if r < 0.06:
                    self.pon(x, S + 1, z, "hierba_alta_verde")
                elif r < 0.075:
                    self.pon(x, S + 1, z, str(self.rng.choice(["flores_prado", "trebol"])))


    # ------------------------------------------------------------------------------------------- lo de la vida del patio
    def libre_en(self, x, z, r=1):
        """Si alrededor de (x, z) (r de lado) todo es patio libre (en el cerro, lejos de la muralla, sin nada encima)."""
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                i, k = x + dx - X0, z + dz - Z0
                if not (0 <= i < SX and 0 <= k < SZ) or not self.M[i, k] or self.dist[i, k] < 7 or self.ocupado[i, k]:
                    return False
                if self.o.que(x + dx, S, z + dz) == "darkcraft:adoquin_puerto":
                    return False
                if self.o.que(x + dx, S + 1, z + dz) not in ("#nada", "minecraft:air", "darkcraft:hierba_alta_verde",
                                                            "darkcraft:flores_prado", "darkcraft:trebol"):
                    return False
        return True

    def arbol(self, x, z, alto=5):
        """Un roble del patio: el tronco y una copa redonda de hojas con racimos en el borde, y hojarasca debajo."""
        for y in range(S + 1, S + 1 + alto):
            self.pon(x, y, z, "tronco_roble", axis="y")
        cy = S + alto + 1
        for dx in range(-3, 4):
            for dy in range(-2, 3):
                for dz in range(-3, 4):
                    d = math.sqrt(dx * dx + (dy * 1.3) ** 2 + dz * dz)
                    if d < 2.6 and (dx, dz) != (0, 0) or (dx, dz) == (0, 0) and dy >= 0:
                        self.pon(x + dx, cy + dy, z + dz, "hojas_roble")
                    elif d < 3.3 and self.rng.random() < 0.45:
                        self.pon(x + dx, cy + dy, z + dz, "racimo_roble")
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if (dx, dz) != (0, 0) and self.rng.random() < 0.5:
                    self.pon(x + dx, S + 1, z + dz, "hojarasca_roble")
        self.marca(x - 3, z - 3, x + 3, z + 3)

    def vida_patio(self):
        """Lo que da vida al patio de armas: robles, el abrevadero y los fardos de paja junto a las cuadras, la lena y los
        barriles de la herreria, los muniecos de practica (armaduras) delante de los cuarteles, las dianas, el huerto de trigo y
        unos bancos."""
        r = self.rng
        # robles, donde quepan
        for (x, z) in ((10762, -4160), (10786, -4148), (10746, -4186), (10790, -4236), (10716, -4206), (10772, -4120),
                       (10712, -4238), (10760, -4240), (10740, -4168), (10794, -4168)):
            if self.libre_en(x, z, 3):
                self.arbol(x, z, int(r.integers(4, 7)))
        # junto a las cuadras: el abrevadero (de madera, con agua) y fardos de paja
        ax, az = 10740, -4142
        if self.libre_en(ax, az, 2):
            for dz in range(-3, 4):
                for dx in (-1, 0, 1):
                    borde = abs(dx) == 1 or abs(dz) == 3
                    self.pon(ax + dx, S + 1, az + dz, "madera_negra" if borde else "minecraft:water")
            self.marca(ax - 1, az - 3, ax + 1, az + 3)
        for (x, z, n) in ((10742, -4130, 3), (10744, -4128, 2), (10741, -4126, 1)):
            if self.libre_en(x, z, 0):
                for k in range(n):
                    self.pon(x, S + 1 + k, z, "fardo_paja", axis="y" if k % 2 == 0 else "x")
                self.marca(x, z, x, z)
        # la lena y los barriles de la herreria
        for (x, z) in ((10764, -4110), (10764, -4108), (10765, -4110), (10765, -4108)):
            for k in range(2):
                self.pon(x, S + 1 + k, z, "lena", axis="x")
            self.marca(x, z, x, z)
        for (x, z) in ((10738, -4100), (10737, -4100)):
            if self.libre_en(x, z, 0):
                self.pon(x, S + 1, z, "barril", axis="y")
        # delante de los cuarteles: munecos de practica (armaduras) y armeros
        for x in range(10752, 10792, 6):
            z = -4244
            if self.libre_en(x, z, 0):
                self.pon(x, S + 1, z, "armadura", facing="south")
                self.marca(x, z, x, z)
        # las dianas (escudos rotos en postes) en el lado del oeste, mirando al este
        for z in range(-4236, -4214, 5):
            x = 10708
            if self.libre_en(x, z, 0):
                self.pon(x, S + 1, z, "madera_negra_valla")
                self.pon(x, S + 2, z, "escudo_roto", facing="east")
                self.marca(x, z, x, z)
        # el huerto: surcos de trigo y de tierra entre la herreria y el camino de la puerta
        for x in range(10768, 10792):
            for z in range(-4132, -4114):
                if not self.libre_en(x, z, 0):
                    continue
                if (x - 10768) % 3 == 2:
                    self.pon(x, S, z, "tierra")
                else:
                    self.pon(x, S, z, "tierra")
                    self.pon(x, S + 1, z, "espigas")
                self.marca(x, z, x, z)
        # bancos de piedra a lo largo del camino de la puerta
        for z in range(-4110, -4170, -14):
            for x in (PUERTA_S - 4, PUERTA_S + 4):
                if self.libre_en(x, z, 0):
                    self.pon(x, S + 1, z, f"{P}_losa", type="bottom")


def main():
    args = sys.argv[1:]
    import time
    t0 = time.time()
    t = Terreno(TERRENO)
    # la catedral primero (sus piezas, las primeras de la familia; asi no cambian de numero)
    cat = CP.CatedralPuerto(t)
    T.colocar.familias = {"talla_puerto": cat.fam}
    oc = cat.hacer()
    import flotantes as Fl
    import entradas as En
    En.arreglar(oc, Fl.cimas_de(t, oc))       # (parte 12c: las entradas de la catedral)
    print("catedral: piezas", len(cat.fam.piezas), "%.1f s" % (time.time() - t0))
    c = Castillo(t, cat.fam)
    c.cortes = cat._cortes
    o = c.hacer()
    import flotantes as Fl
    import entradas as En
    En.arreglar(o, Fl.cimas_de(t, o))         # (parte 12c: las entradas bien hechas)
    Fl.asentar(o, Fl.cimas_de(t, o))          # (parte 12b: nada flotando)
    print("castillo: bloques", o.cuantos(), "estados", len(o.paleta), "piezas", len(cat.fam.piezas), "%.1f s" % (time.time() - t0))
    if "--vistas" in args:
        from vista import Vista
        d = args[args.index("--vistas") + 1]
        os.makedirs(d, exist_ok=True)
        v = Vista(o, {"talla_puerto": cat.fam})
        q = v.quads()
        print("caras:", len(q), "%.1f s" % (time.time() - t0))
        vistas = {
            "1_desde_el_mar": ((11060, 330, -4100), (10800, 320, -4180)),
            "2_puerta": ((10802, 300, -4030), (10802, 310, -4090)),
            "3_arriba": ((10650, 420, -4360), (10790, 300, -4180)),
            "4_patio_armas": ((10760, 300.6, -4130), (10800, 315, -4220)),
            "5_patio_honor": ((10808, 299.6, -4150), (10840, 320, -4200)),
            "6_salon": ((10846, 307.6, -4140), (10846, 312, -4200)),
            "7_homenaje": ((10846, 315.6, -4236), (10840, 316, -4244)),
            "8_capilla": ((10726, 299.6, -4226), (10756, 303, -4226)),
        }
        solo = args[args.index("--solo") + 1].split(",") if "--solo" in args else None
        for nombre, (cam, mira) in vistas.items():
            if solo and nombre.split("_")[0] not in solo:
                continue
            v.dibujar(os.path.join(d, nombre + ".png"), cam=cam, mira=mira, quads=q, fov=60, ancho=1280, alto=720,
                      sol=(-0.45, 0.62, -0.62), niebla=700)
            print(nombre, "%.1f s" % (time.time() - t0))
    if "--guardar" in args:
        print(oc.guardar())
        print(o.guardar())
        print(cat.fam.guardar())
    return c


if __name__ == "__main__":
    main()
