"""Las torres redondas de la Ciudad Portuaria (parte 10s; respuestas 25 y 29 del formulario de 50: "la ciudad alta de piedra
con muchas torres", "tejados de pizarra azul en punta", "banderas"): un cilindro de sillar claro con su zocalo, pisos de
tablas cada 5 con la escalera de mano, saeteras y ventanas emplomadas, la imposta de arriba y el tejado conico de pizarra
azul (a 2 de subida por 1, en anillos de escaleras hacia dentro) con el pinaculo y un gallardete; o, en lugar del cono, un
adarve con almenas.

    Torre(obra, cx, cz, y_suelo, radio, alto, rng).hacer()
"""
import math

OPUESTO = {"east": "west", "west": "east", "north": "south", "south": "north"}


def hacia(vx, vz):
    """La direccion (norte, sur, este u oeste) de un vector en el plano."""
    if abs(vx) >= abs(vz):
        return "east" if vx > 0 else "west"
    return "south" if vz > 0 else "north"


class Torre:
    def __init__(self, obra, cx, cz, y_suelo, radio, alto, rng, techo="cono", piedra="sillar_puerto", bandera=True,
                 cimiento=None):
        self.o = obra
        self.cx, self.cz = cx + 0.5, cz + 0.5      # el centro, en medio del bloque (cx, cz)
        self.S = y_suelo                            # el bloque del suelo de la torre
        self.R = radio
        self.H = alto                               # el alto del cilindro (de S + 1 a S + H)
        self.rng = rng
        self.techo = techo
        self.piedra = piedra
        self.bandera = bandera
        self.cimiento = cimiento                    # (x, z) -> la y de la cima del terreno (para el zocalo), o None

    def pon(self, x, y, z, b, **p):
        self.o.poner(x, y, z, b, **p)

    def celdas(self, r):
        R = int(math.ceil(r)) + 1
        for dx in range(-R, R + 1):
            for dz in range(-R, R + 1):
                x, z = int(math.floor(self.cx)) + dx, int(math.floor(self.cz)) + dz
                yield x, z, math.hypot(x + 0.5 - self.cx, z + 0.5 - self.cz)

    def hacer(self):
        S, H, R = self.S, self.H, self.R
        p = self.piedra
        top = S + H
        # el zocalo hasta el terreno y el cilindro
        for x, z, r in self.celdas(R + 1.2):
            if r < R + 0.5:
                if self.cimiento:
                    for y in range(self.cimiento(x, z) + 1, S + 1):
                        self.pon(x, y, z, p)
                self.pon(x, S, z, p if r > R - 0.8 else "madera_roble")
            if R - 0.9 <= r < R + 0.5:
                for y in range(S + 1, top + 1):
                    self.pon(x, y, z, p)
            elif r < R - 0.9:
                for y in range(S + 1, top + 1):
                    self.pon(x, y, z, "minecraft:air" if (y - S) % 5 else "madera_roble")
            # el zocalo en talud y la imposta de arriba
            if R + 0.5 <= r < R + 1.3:
                self.pon(x, S + 1, z, f"{p}_escalera", facing=OPUESTO[hacia(x + 0.5 - self.cx, z + 0.5 - self.cz)],
                         half="bottom", shape="straight")
                self.pon(x, top, z, f"{p}_losa", type="top")
        # la escalera de mano por dentro, contra la pared del este
        ix, iz = int(math.floor(self.cx)), int(math.floor(self.cz))
        xe = int(math.floor(self.cx + R - 1.4))
        for y in range(S + 1, top + 1):
            self.pon(xe, y, iz, "escalera_mano_roble", facing="west")
        # las ventanas: saeteras abajo y ventanas emplomadas arriba, a los cuatro vientos, alternando por pisos
        for k, y in enumerate(range(S + 3, top - 1, 5)):
            for (ux, uz, cara) in ((0, -1, "north"), (0, 1, "south"), (-1, 0, "west"), (1, 0, "east")):
                if (k + (1 if ux else 0)) % 2:
                    continue
                if cara == "east" and abs(xe - (self.cx + ux * (R - 0.4))) < 1.2:
                    continue
                x = int(math.floor(self.cx + ux * (R - 0.4)))
                z = int(math.floor(self.cz + uz * (R - 0.4)))
                for yy in (y, y + 1):
                    self.pon(x, yy, z, "ventana_puerto", facing=cara, encendida="false")
        # el tejado
        if self.techo == "cono":
            self.cono(top)
        else:
            self.almenas(top)

    def cono(self, top):
        """El tejado conico: anillos de escaleras de pizarra azul hacia dentro, cada uno mas estrecho, a 2 por 1 (asi queda en
        punta, como en la imagen), con el alero que sale 1 por fuera de la imposta; el pinaculo y el gallardete arriba."""
        R = self.R + 1.0
        y = top + 1
        r = R
        while r > 0.6:
            for x, z, rr in self.celdas(r):
                if rr <= r and rr > r - 1.0:
                    f = hacia(x + 0.5 - self.cx, z + 0.5 - self.cz)
                    self.pon(x, y, z, "pizarra_azul_escalera", facing=OPUESTO[f], half="bottom", shape="straight")
                    self.pon(x, y + 1, z, "pizarra_azul")
                elif rr <= r - 1.0:
                    self.pon(x, y, z, "pizarra_azul")
                    self.pon(x, y + 1, z, "pizarra_azul")
            y += 2
            r -= 1.0
        ix, iz = int(math.floor(self.cx)), int(math.floor(self.cz))
        self.pon(ix, y, iz, "pizarra_azul")
        self.pon(ix, y + 1, iz, "sillar_puerto_muro")
        if self.bandera:
            self.pon(ix, y + 2, iz, "gallardete", facing="north")
        self.cima = y + 2

    def almenas(self, top):
        """El adarve de arriba: el suelo de losas y un pretil de almenas (merlones de muro, uno si y otro no)."""
        for x, z, r in self.celdas(self.R + 0.5):
            if r < self.R + 0.5:
                self.pon(x, top, z, "losas_puerto" if r < self.R - 0.9 else self.piedra)
            if self.R - 0.9 <= r < self.R + 0.5:
                a = math.atan2(z + 0.5 - self.cz, x + 0.5 - self.cx)
                if int((a + math.pi) / (2 * math.pi) * max(8, int(self.R * 4))) % 2 == 0:
                    self.pon(x, top + 1, z, self.piedra)
                    self.pon(x, top + 2, z, f"{self.piedra}_losa", type="bottom")
                else:
                    self.pon(x, top + 1, z, f"{self.piedra}_muro")
        ix, iz = int(math.floor(self.cx)), int(math.floor(self.cz))
        if self.bandera:
            self.pon(ix, top + 1, iz, "madera_negra_valla")
            self.pon(ix, top + 2, iz, "madera_negra_valla")
            self.pon(ix, top + 3, iz, "gallardete", facing="north")
        self.cima = top + 3
