"""El barrio de los pescadores de la Ciudad Portuaria (parte 10x; respuestas 25 y 27 del formulario de 50: "el puerto ... casas
amuebladas", y lo que dice `mapa/Puerto` del tramo del astillero: "los muelles, el astillero y el barrio de pescadores"): en la
punta del noroeste de la tira del astillero, entre el pie del acantilado y el agua. Lo pone `astillero.py` en su misma obra
(`puerto_astillero`):

- **la calle de los pescadores**, de canto rodado, con dos filas de casas (`casas.Casa`: enlucidas de cal o de piedra, de una o
  dos plantas, la puerta y los postigos pintados, amuebladas, con su chimenea) que dan a ella;
- **la plazuela** del norte con el pozo y la cruz de piedra, y **la ermita** de los pescadores (la espadaña con su campana, el
  altar, los bancos y el exvoto: un barco colgado);
- **la ribera**: los tendederos de redes, bancos para remendarlas, el varadero (una rampa de piedra con una barca subida y un
  bote en sus caballetes), el ahumadero (con su chimenea que echa humo), barriles, cestas, cajas de pescado y rollos de
  cuerda; y **el embarcadero** de madera con barcas y botes amarrados (los dibuja el cliente meciendose, como los del puerto).
"""
import math

import numpy as np

import barcos
from casas import Casa

SUELO = 66
MAR = 64

# las filas de casas: (la x de la fachada, hacia donde da, de que z a que z)
FILA_OESTE = (10601, "east", -5022, -4937)
FILA_ESTE = (10606, "west", -5015, -4941)
CALLE = (10602, 10605)            # la calle, de x a x
ERMITA = (10599, -5042, 10607, -5032)
PLAZA = (-5031, -5023)
VARADERO = (-4985, -4979)          # las z del varadero
EMBARCADERO = (-4966, -4963)       # las z del embarcadero
AHUMADERO = (10622, -4958, 10630, -4951)


class Pescadores:
    def __init__(self, a):
        self.a = a
        self.o = a.o
        self.rng = np.random.default_rng(7070)

    def pon(self, x, y, z, b, **p):
        self.a.pon(x, y, z, b, **p)

    def libre(self, x, y, z):
        return self.a.libre(x, y, z)

    # ------------------------------------------------------------------ el suelo
    def suelo(self):
        """La calle y la plazuela de canto rodado; la ribera de arena con grava y algo de hierba; el borde del agua de losas."""
        a = self.a
        for z in range(-5058, -4934):
            if not a.dentro_t(10600, z):
                continue
            try:
                xa, xb = a.x_pie(z), a.x_costa(z)
            except ValueError:
                continue
            for x in range(xa, xb + 1):
                if not a.es_tira(x, z):
                    continue
                if "losas_puerto" in a.get(x, SUELO, z):
                    continue          # el borde del muelle
                if CALLE[0] <= x <= CALLE[1] or PLAZA[0] <= z <= PLAZA[1]:
                    m = "piedra_rio"
                elif x > FILA_ESTE[0] + 8 or z < FILA_ESTE[2] - 1:
                    r = a.ruido(x, z, 0.12, 11) + 0.4 * a.ruido(x, z, 0.37, 12)
                    m = "arena_palida" if r < 0.2 else ("grava" if r < 0.55 else "piedra_rio")
                else:
                    continue
                self.pon(x, SUELO, z, m)

    # ------------------------------------------------------------------ las casas
    def casas(self):
        """Las dos filas de casas de la calle: anchos de 5 a 7, a veces un callejon de 1 entre dos, de una o dos plantas."""
        a = self.a
        r = self.rng
        for (xf, cara, z0, z1) in (FILA_OESTE, FILA_ESTE):
            z = z0
            while z < z1 - 4:
                ancho = int(r.choice([5, 5, 6, 6, 7]))
                if z + ancho > z1 + 1:
                    ancho = z1 + 1 - z
                if ancho < 5:
                    break
                fondo = 8
                # que la casa quepa: la de atras por delante del pie del acantilado
                atras = xf - (fondo - 1) if cara == "east" else xf + fondo - 1
                ok = all(a.es_tira(atras, zz) and a.es_tira(xf, zz) and a.x_pie(zz) < min(atras, xf) - 1
                         for zz in range(z, z + ancho))
                if not ok:
                    z += 1
                    continue
                q = r.random()
                estilo = "enlucido" if q < 0.65 else ("piedra" if q < 0.9 else "entramado")
                pisos = int(r.choice([0, 1, 1, 1, 2])) if estilo != "piedra" else int(r.choice([0, 1, 1]))
                c = Casa(self.o, xf, z, ancho, fondo, cara, pisos, np.random.default_rng(int(r.integers(1 << 30))),
                         estilo=estilo, tejado="frontal" if r.random() < 0.6 else "lateral",
                         voladizo=0, pintura=str(r.choice(["azul", "azul", "verde", "roja"])),
                         libres=(False, False), glicinia=r.random() < 0.12, bandera=False,
                         gallardete=r.random() < 0.1)
                c.hacer()
                sg = -1 if cara == "east" else 1
                for zz in range(z, z + ancho):
                    for v in range(-1, fondo):
                        a.ocupado.add((xf + sg * v, zz))
                # una red colgada en la fachada, junto a la puerta (en algunas)
                if r.random() < 0.45:
                    aa = c.a_puerta + (2 if c.a_puerta + 2 < ancho - 1 else -2)
                    fx = xf + (1 if cara == "east" else -1)
                    if a.libre(fx, SUELO + 2, z + aa) and a.libre(fx, SUELO + 1, z + aa):
                        self.pon(fx, SUELO + 2, z + aa, "red_colgada", facing=cara)
                z += ancho + (1 if r.random() < 0.3 else 0)

    # ------------------------------------------------------------------ la ermita y la plazuela
    def ermita(self):
        """La ermita de los pescadores: de piedra, la puerta al sur (a la plazuela), dos ventanas por lado, el tejado de pizarra
        azul, la espadaña sobre la fachada con su campana; dentro el altar con su cruz y velas, bancos y un barco colgado (el
        exvoto) del techo."""
        a = self.a
        x0, z0, x1, z1 = ERMITA
        S, top = a.edificio(x0, z0, x1, z1, pisos=1, alto=7, eje="z", ventanas=False)
        xc = (x0 + x1) // 2
        # la puerta (dos hojas) con su arco
        for dx, bis in ((0, "left"), (1, "right")):
            for dy, mitad in ((1, "lower"), (2, "upper")):
                self.pon(xc + dx - 1 + 1, S + dy, z1, "madera_negra_puerta", facing="south", half=mitad, hinge=bis,
                         open="false", powered="false")
        for dx in (-1, 2):
            for dy in (1, 2, 3):
                self.pon(xc + dx, S + dy, z1, "sillar_puerto_liso")
        self.pon(xc, S + 3, z1, "sillar_puerto_liso")
        self.pon(xc + 1, S + 3, z1, "sillar_puerto_liso")
        self.pon(xc, S + 4, z1, "sillar_puerto_arco", facing="south")
        self.pon(xc + 1, S + 4, z1, "sillar_puerto_arco", facing="south")
        # ventanas altas y estrechas en los lados
        for z in (z0 + 3, z0 + 7):
            for x, f in ((x0, "west"), (x1, "east")):
                for y in (S + 3, S + 4):
                    self.pon(x, y, z, "ventana_puerto", facing=f, encendida="false")
        # la espadaña: un muro sobre el hastial del sur con el hueco de la campana (colgada de una cadena bajo el arco)
        yh = top + 1 + (x1 - x0 + 2) // 2
        for x in range(xc - 1, xc + 3):
            for y in range(top + 1, yh + 6):
                self.pon(x, y, z1, "sillar_puerto")
        for y in (yh + 1, yh + 2, yh + 3):
            for x in (xc, xc + 1):
                self.pon(x, y, z1, "minecraft:air")
        self.pon(xc, yh + 4, z1, "sillar_puerto_arco", facing="south")
        self.pon(xc + 1, yh + 4, z1, "sillar_puerto_arco", facing="south")
        self.pon(xc, yh + 3, z1, "cadena_hierro", axis="y")
        self.pon(xc, yh + 2, z1, "campana", facing="south")
        self.pon(xc, yh + 6, z1, "cruz_piedra", facing="south")
        # dentro: el altar al norte, bancos, velas y el exvoto
        self.pon(xc, S + 1, z0 + 1, "altar_piedra", facing="south")
        self.pon(xc + 1, S + 1, z0 + 1, "altar_piedra", facing="south")
        self.pon(xc, S + 3, z0, "escudo_pared", facing="south")
        for z in range(z0 + 4, z1 - 1, 2):
            for x in (x0 + 1, x0 + 2, x1 - 2, x1 - 1):
                self.pon(x, S + 1, z, "banco_roble", facing="north")
        self.pon(x0 + 1, S + 1, z0 + 1, "candelabro", facing="south")
        self.pon(x1 - 1, S + 1, z0 + 1, "candelabro", facing="south")
        self.pon(xc, top - 1, (z0 + z1) // 2, "cadena_hierro", axis="y")
        self.pon(xc, top - 2, (z0 + z1) // 2, "farol", hanging="true", waterlogged="false")

    def plazuela(self):
        """El pozo y la cruz de piedra de la plazuela, un banco y una farola."""
        a = self.a
        x, z = 10612, -5027
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                xx, zz = x + dx, z + dz
                if dx == 0 and dz == 0:
                    for y in range(SUELO - 4, SUELO + 1):
                        self.pon(xx, y, zz, "minecraft:water" if y < SUELO - 1 else "minecraft:air")
                    self.pon(xx, SUELO - 5, zz, "sillar_puerto")
                else:
                    self.pon(xx, SUELO, zz, "sillar_puerto")
                    self.pon(xx, SUELO + 1, zz, "sillar_puerto_muro")
                a.ocupado.add((xx, zz))
        for dz in (-1, 1):
            for y in (SUELO + 2, SUELO + 3):
                self.pon(x, y, z + dz, "madera_roble_valla")
        for dz in (-1, 0, 1):
            self.pon(x, SUELO + 4, z + dz, "viga_roble", axis="z")
        self.pon(x, SUELO + 3, z, "cuerda_tendida", axis="y")
        self.pon(x, SUELO + 2, z, "cuerda_tendida", axis="y")
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                self.pon(x + dx, SUELO + 5, z + dz, "pizarra_azul_losa", type="bottom")
        self.pon(10596, SUELO + 1, -5027, "cruz_piedra", facing="east")
        self.pon(10617, SUELO + 1, -5029, "banco_roble", facing="west")
        self.pon(10617, SUELO + 1, -5025, "farola")
        for p in ((10596, -5027), (10617, -5029), (10617, -5025)):
            a.ocupado.add(p)

    # ------------------------------------------------------------------ la ribera
    def tendedero(self, x, z, largo=6):
        """Un tendedero de redes: un murete de tablas de 2 de alto sobre dos postes, con redes colgadas a los dos lados."""
        for dz in range(largo):
            for y in (SUELO + 1, SUELO + 2):
                self.pon(x, y, z + dz, "madera_gris")
            self.pon(x, SUELO + 3, z + dz, "madera_gris_losa", type="bottom")
            for f, dx in (("east", 1), ("west", -1)):
                if dz % 3 != 2:
                    self.pon(x + dx, SUELO + 2, z + dz, "red_colgada", facing=f)
            self.a.ocupado.add((x, z + dz))

    def varadero(self):
        """El varadero: una rampa de piedra que baja al agua (1 cada 2 desde 6 antes de la orilla, con sus muretes a los lados
        donde se mete en la tierra y el agua hasta el nivel del mar), con una barca subida en lo llano y un bote en sus
        caballetes al lado."""
        a = self.a
        z0, z1 = VARADERO
        zc = (z0 + z1) // 2
        x_mar = max(a.x_costa(z) for z in range(z0, z1 + 1)) + 1
        x_ini = x_mar - 22
        for x in range(x_ini, x_mar + 26):
            n = max(0, (x - (x_mar - 6)) // 2)
            yt = SUELO - n
            if yt < 54:
                break
            for z in range(z0, z1 + 1):
                mar = a.es_mar(x, z)
                fondo = a.cima(x, z) if mar else yt - 2
                for y in range(min(fondo, yt), yt):
                    self.pon(x, y, z, "sillar_puerto_musgoso" if y < MAR else "sillar_puerto")
                borde = z in (z0, z1)
                ultima = n > 0 and (x - (x_mar - 6)) % 2 == 1
                m = "sillar_puerto" if borde else "losas_puerto"
                if ultima and not borde:
                    self.pon(x, yt, z, m + "_escalera", facing="west", half="bottom", shape="straight",
                             waterlogged="true" if yt < MAR else "false")
                else:
                    self.pon(x, yt, z, m)
                for y in range(yt + 1, SUELO + 1):
                    self.pon(x, y, z, "minecraft:water" if y < MAR else "minecraft:air")
                a.ocupado.add((x, z))
            # los muretes de los lados donde la rampa se mete en la tierra
            if yt < SUELO:
                for z in (z0 - 1, z1 + 1):
                    if not a.es_mar(x, z):
                        for y in range(yt - 2, SUELO + 1):
                            self.pon(x, y, z, "sillar_puerto")
        # la barca subida en lo llano (los bloques del diseno, sin palo), la proa a tierra, con sus calzos
        d = barcos.barca()
        xb = x_mar - 14
        self.estampar(d, xb, SUELO + 1 + 3, zc, "west")
        for dx in (-3, 0, 3):
            for dz in (-2, 2):
                if a.libre(xb + dx, SUELO + 1, zc + dz):
                    self.pon(xb + dx, SUELO + 1, zc + dz, "madera_roble_losa", type="bottom")
        # el bote en sus caballetes, al norte del varadero (en la ribera)
        b = barcos.bote()
        xt, zt = x_ini + 2, z0 - 8
        for dz in (-2, 2):
            for dx in (-1, 1):
                self.pon(xt + dx, SUELO + 1, zt + dz, "madera_roble_valla")
            self.pon(xt, SUELO + 1, zt + dz, "madera_roble_losa", type="top")
        self.estampar(b, xt, SUELO + 1 + 4, zt, "south")

    def estampar(self, d, ax, ay, az, proa):
        """Los bloques de un diseno de barcos.py puestos tal cual (quieto: un barco en tierra), sin el casco invisible."""
        g = barcos.GIROS[proa]
        od = d.o
        for x in range(od.x0, od.x0 + od.sx):
            for z in range(od.z0, od.z0 + od.sz):
                for y in range(od.y0, min(od.y0 + od.sy, 4)):
                    e = od.que(x, y, z)
                    if e in ("#nada", "minecraft:air") or "casco" in e or "gallardete" in e or "barco" in e:
                        continue
                    wx, wz = g(x, z)
                    bl, props = e.split("[")[0], {}
                    if "[" in e:
                        props = dict(p.split("=") for p in e[e.index("[") + 1:-1].split(","))
                    if "facing" in props:
                        props["facing"] = barcos.GIRO_FACING[proa][props["facing"]]
                    if "axis" in props and props["axis"] in ("x", "z") and proa in ("east", "west"):
                        props["axis"] = "z" if props["axis"] == "x" else "x"
                    if "waterlogged" in props:
                        props["waterlogged"] = "false"
                    self.pon(ax + wx, ay + y, az + wz, bl, **props)
                    self.a.ocupado.add((ax + wx, az + wz))

    def embarcadero(self):
        """El embarcadero de los pescadores: de madera gris sobre pilotes, 4 de ancho y 30 de largo, con norays, una farola en
        la punta, cajas de pescado y redes; y amarrados, dos barcas y dos botes (los dibuja el cliente meciendose)."""
        a = self.a
        z0, z1 = EMBARCADERO
        x0 = min(a.x_costa(z) for z in range(z0, z1 + 1)) + 1
        x1 = x0 + 30
        for x in range(x0 - 1, x1 + 1):
            for z in range(z0, z1 + 1):
                if a.es_mar(x, z):
                    self.pon(x, SUELO, z, "madera_gris")
                    a.ocupado.add((x, z))
        for x in range(x1, x0, -4):
            for z in (z0, z1):
                for y in range(a.cima(x, z) + 1, SUELO):
                    self.pon(x, y, z, "viga_gris", axis="y")
            for z in range(z0 + 1, z1):
                self.pon(x, SUELO - 1, z, "viga_gris", axis="z")
        for x in range(x0 + 4, x1, 8):
            for z in (z0, z1):
                self.pon(x, SUELO + 1, z, "noray")
        self.pon(x1 - 1, SUELO + 1, z0 + 1, "farola")
        for (dx, dz, cosa) in ((6, 1, "caja_pescado"), (7, 1, "caja_pescado"), (14, 2, "rollo_cuerda"), (21, 1, "cesta")):
            if a.libre(x0 + dx, SUELO + 1, z0 + dz):
                self.pon(x0 + dx, SUELO + 1, z0 + dz, cosa, facing="north")
        # los barcos amarrados: barcas y botes, con la proa al mar
        puestos = (("barca", x0 + 9, z0 - 4), ("bote", x0 + 22, z0 - 3), ("barca", x0 + 12, z1 + 4), ("bote", x0 + 24, z1 + 3))
        self.amarres = []
        for (nombre, ax, az) in puestos:
            d = barcos.HACER[nombre]()
            barcos.poner_barco(self.o, d, ax, 64, az, "east", barcos.DISENOS.index(nombre))
            self.amarres.append((nombre, ax, 64, az))

    def ahumadero(self):
        """El ahumadero: una casita de piedra con el hogar y los pescados colgados (cajas en las baldas) y la chimenea grande
        que echa humo."""
        a = self.a
        x0, z0, x1, z1 = AHUMADERO
        S, top = a.edificio(x0, z0, x1, z1, pisos=1, alto=5, ventanas=False)
        a.puerta(x0, (z0 + z1) // 2, "west")
        xc, zc = (x0 + x1) // 2, (z0 + z1) // 2
        for x in range(xc - 1, xc + 2):
            for z in range(zc - 1, zc + 2):
                self.pon(x, S + 1, z, "ladrillo_cocido")
        self.pon(xc, S + 2, zc, "fuego")
        for y in range(top - 1, top + 9):
            self.pon(xc + 2, y, zc, "ladrillo_cocido")
        self.pon(xc + 2, top + 9, zc, "remate_chimenea")
        for x in (x0 + 1, x1 - 1):
            for z in range(z0 + 1, z1):
                self.pon(x, S + 3, z, "madera_gris_losa", type="bottom")
                self.pon(x, S + 4, z, "caja_pescado", facing="north")

    def ribera(self):
        """La ribera: tendederos de redes, bancos para remendarlas, barriles, cestas, cajas de pescado, rollos de cuerda, la
        leña del ahumadero y farolas."""
        a = self.a
        for z in (-5005, -4995, -4945):
            self.tendedero(10620, z)
        for (x, z) in ((10624, -4999), (10624, -4989)):
            if a.libre(x, SUELO + 1, z):
                self.pon(x, SUELO + 1, z, "banco_roble", facing="west")
                a.ocupado.add((x, z))
        cosas = ((10617, -5010, "barril"), (10618, -5010, "barril"), (10617, -5011, "cesta"), (10630, -4992, "caja_pescado"),
                 (10631, -4992, "caja_pescado"), (10630, -4991, "rollo_cuerda"), (10636, -4975, "barril"),
                 (10637, -4975, "caja"), (10645, -4960, "cesta"), (10646, -4960, "cesta"), (10650, -4972, "rollo_cuerda"),
                 (10620, -4957, "lena"), (10620, -4956, "lena"), (10620, -4955, "lena"), (10660, -4950, "ancla"))
        for (x, z, cosa) in cosas:
            if (x, z) in a.ocupado or not a.libre(x, SUELO + 1, z) or not a.es_tira(x, z):
                continue
            if cosa == "barril":
                self.pon(x, SUELO + 1, z, "barril", axis="y")
            elif cosa == "caja":
                self.pon(x, SUELO + 1, z, "caja")
            elif cosa == "lena":
                self.pon(x, SUELO + 1, z, "lena", axis="z")
                self.pon(x, SUELO + 2, z, "lena", axis="z")
            else:
                self.pon(x, SUELO + 1, z, cosa, facing="east")
            a.ocupado.add((x, z))
        for (x, z) in ((10603, -5012), (10603, -4996), (10603, -4980), (10603, -4964), (10603, -4948), (10640, -4995),
                       (10655, -4968), (10680, -4950)):
            if (x, z) not in a.ocupado and a.libre(x, SUELO + 1, z) and a.es_tira(x, z):
                self.pon(x, SUELO + 1, z, "farola")
                a.ocupado.add((x, z))

    def hacer(self):
        self.suelo()
        self.ermita()
        self.plazuela()
        self.casas()
        self.varadero()
        self.embarcadero()
        self.ahumadero()
        self.ribera()
