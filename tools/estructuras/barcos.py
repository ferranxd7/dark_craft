"""Los barcos en el mundo (partes 10w y 11a): donde va cada uno y lo que se pisa.

Los barcos en si los hace `tools/blender/barcos3d.py` (parte 11a: modelos de voxeles de 1/8 de bloque, "hechos en Blender pero
estilo Minecraft"; escribe `darkcraft/barcos/<nombre>.barco`, `.txt` y `.casco`). Aqui se ponen en las obras:

- el **ancla** (`darkcraft:barco[diseno=, facing=, quieto=, ruta=]`): un bloque invisible cuya entidad hace que el cliente dibuje
  el barco (`RenderBarco`): meciendose (amarrado), quieto (`quieto`: en tierra, en la grada) o navegando por una de las rutas de
  `Barcos.RUTAS` (`ruta` > 0: su ancla esta enterrada en el fondo, cerca del puerto, y el barco se dibuja donde le toca);
- el **casco invisible** (de `<nombre>.casco`): lo que se pisa, quieto (`casco`, `casco_losa`, `casco_escalera`; en tierra
  `casco_seco`, que no tapa lo de al lado), aire en lo hueco (la bodega no se llena de agua; en tierra no) y la luz de sus
  faroles (`casco_luz`). Los que navegan no tienen (no se suben).

La obra `puerto_barcos`: los barcos amarrados a los pantalanes del puerto (con su pasarela) y las anclas de los que navegan.
`Casco` (la forma de los cascos de la parte 10w) la siguen usando los barcos a medio hacer del astillero.

    python3 tools/estructuras/barcos.py [--guardar]
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from obra import Obra, SALIDA  # noqa: E402

# (parte 12a) el agua del mar llega hasta el bloque 63 y su cara de arriba queda a 63,89: la linea de flotacion de los barcos
# (su pivote) va ahi (`Barcos.AGUA` en el juego; hasta la 12a, 62,9: iban un bloque mas hundidos). Lo del casco que queda en
# el agua (y <= AGUA_HASTA) va anegado: asi el agua sigue por dentro y su superficie no tiene el hueco del casco.
AGUA = 63.9
AGUA_HASTA = 63
PIE = 67          # se anda a 67 en los pantalanes y en los diques

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
BARCOS = os.path.join(RAIZ, "src", "main", "resources", "darkcraft", "barcos")
ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")
# el orden de Barcos.DISENOS (la propiedad diseno); los hace tools/blender/barcos3d.py
DISENOS = ("galeon", "carabela", "barca", "bote", "galeon_armando", "galeon_obra")


# ---------------------------------------------------------------------------------------------------------------- el casco
class Casco:
    """La forma de un casco de la parte 10w (la usan los barcos a medio hacer del astillero): para cada (y, z) la mitad del
    ancho (`hw`), con la proa afilada y lanzada hacia delante, la popa algo estrecha y cuadrada (el espejo) y, de lado, la
    panza redonda hasta la quilla y un poco de recogimiento por encima del agua."""

    def __init__(self, manga, proa, popa, agua, quilla, lanzamiento=4.0, entrada=0.38, salida=0.72, espejo=0.68,
                 recoge=0.055, panza=0.55):
        self.manga, self.proa, self.popa, self.agua, self.quilla = manga, proa, popa, agua, quilla
        self.lanzamiento, self.entrada, self.salida, self.espejo = lanzamiento, entrada, salida, espejo
        self.recoge, self.panza = recoge, panza

    def z_proa(self, y):
        t = min(max((y - self.quilla) / (2.0 - self.quilla), 0.0), 1.0)
        return self.proa - self.lanzamiento * t ** 1.6

    def z_popa(self, y):
        corte = self.quilla + 2.5
        return self.popa if y > corte else self.popa - (corte - y) * 1.3

    def hw(self, y, z):
        zb, zs = self.z_proa(y), self.z_popa(y)
        if z < zb or z > zs or y < self.quilla:
            return 0.0
        u = (z - zb) / max(zs - zb, 1e-6)
        if u < self.entrada:
            f = 1 - (1 - u / self.entrada) ** 2.2
        elif u < self.salida:
            f = 1.0
        else:
            f = 1 - (1 - self.espejo) * ((u - self.salida) / (1 - self.salida)) ** 2
        if y < self.agua:
            g = ((y - self.quilla) / (self.agua - self.quilla)) ** self.panza
        else:
            g = 1 - self.recoge * (y - self.agua)
        return self.manga * f * max(g, 0.0)

    def dentro(self, x, y, z):
        """Si la celda (x, y, z) es del casco (su centro dentro de la forma; la linea de en medio en x = 0,5)."""
        return abs(x) <= self.hw(y + 0.5, z + 0.5)


# ------------------------------------------------------------------------------------------------- los bloques invisibles
def estados_invisibles():
    """Los estados y el modelo vacio del ancla y del casco invisible (no los escribe bloques.py: no son del catalogo)."""
    import json
    os.makedirs(os.path.join(ASSETS, "blockstates"), exist_ok=True)
    os.makedirs(os.path.join(ASSETS, "models", "block"), exist_ok=True)
    with open(os.path.join(ASSETS, "models", "block", "vacio.json"), "w") as f:
        json.dump({"textures": {"particle": "darkcraft:block/madera_negra"}, "elements": []}, f, indent=1)
    for b in ("barco", "casco", "casco_seco", "casco_losa", "casco_escalera", "casco_luz"):
        with open(os.path.join(ASSETS, "blockstates", b + ".json"), "w") as f:
            json.dump({"multipart": [{"apply": {"model": "darkcraft:block/vacio"}}]}, f, indent=1)


# ------------------------------------------------------------------------------------------------------------ poner un barco
GIROS = {"north": lambda dx, dz: (dx, dz), "east": lambda dx, dz: (-dz, dx), "south": lambda dx, dz: (-dx, -dz),
         "west": lambda dx, dz: (dz, -dx)}
GIRO_FACING = {"north": {"north": "north", "east": "east", "south": "south", "west": "west"},
               "east": {"north": "east", "east": "south", "south": "west", "west": "north"},
               "south": {"north": "south", "east": "west", "south": "north", "west": "east"},
               "west": {"north": "west", "east": "north", "south": "east", "west": "south"}}

_CASCOS = {}


def casco(nombre):
    """El casco invisible de un diseno (de `<nombre>.casco`): {(x, y, z): ('casco',) | ('losa', tipo) | ('escalera', hacia) |
    ('luz',) | ('aire',)} y lo de la cabecera (borda, costado)."""
    if nombre not in _CASCOS:
        celdas, info = {}, {"borda": 1, "costado": 1}
        with open(os.path.join(BARCOS, nombre + ".casco"), encoding="utf-8") as f:
            for linea in f:
                t = linea.split()
                if not t:
                    continue
                if t[0] == "#":
                    for k in ("borda", "costado"):
                        if k in t:
                            info[k] = int(t[t.index(k) + 1])
                    continue
                celdas[(int(t[0]), int(t[1]), int(t[2]))] = tuple(t[3:])
        _CASCOS[nombre] = (celdas, info)
    return _CASCOS[nombre]


# (parte 12a) las celdas del casco que caen encima de algo que ya habia (piedra, madera...): el barco se meteria en ello
CHOQUES = []


def altura_ancla(nombre):
    """La altura del ancla para que la linea de flotacion del diseno (su pivote) quede en la superficie del mar."""
    return int(round(AGUA - pivote(nombre)[1]))


def poner_barco(o, nombre, ax, ay, az, proa, quieto=False, ruta=0, en_tierra=False, tope=None):
    """El barco `nombre` con el ancla en (ax, ay, az) y la proa hacia `proa`: el ancla y, si no navega, el casco invisible
    (en tierra, `casco_seco`, y sin el aire de dentro). En el agua, lo del casco que queda por debajo de la superficie va
    anegado y lo hueco de dentro se deja como esta (el mar: parte 12a; antes era aire, y el hueco se veia en el agua). Por
    encima de `tope` (si lo hay), nada."""
    if ruta == 0:
        celdas, _ = casco(nombre)
        g = GIROS[proa]
        for (x, y, z), c in celdas.items():
            if tope is not None and y > tope:
                continue
            wx, wz = g(x, z)
            X, Y, Z = ax + wx, ay + y, az + wz
            if c[0] != "aire":
                antes = o.que(X, Y, Z)
                if antes not in ("#nada", "minecraft:air") and not antes.startswith("minecraft:water") \
                        and not antes.startswith("darkcraft:casco"):
                    CHOQUES.append((nombre, X, Y, Z, antes))
            mojado = "true" if (not en_tierra and Y <= AGUA_HASTA) else "false"
            if c[0] == "aire":
                if not en_tierra and Y > AGUA_HASTA:
                    o.poner(X, Y, Z, "minecraft:air")
            elif c[0] == "casco":
                if en_tierra:
                    o.poner(X, Y, Z, "darkcraft:casco_seco")
                else:
                    o.poner(X, Y, Z, "darkcraft:casco", waterlogged=mojado)
            elif c[0] == "losa":
                o.poner(X, Y, Z, "darkcraft:casco_losa", type=c[1], waterlogged=mojado)
            elif c[0] == "escalera":
                o.poner(X, Y, Z, "darkcraft:casco_escalera", facing=GIRO_FACING[proa][c[1]], half="bottom",
                        shape="straight", waterlogged=mojado)
            elif c[0] == "luz":
                o.poner(X, Y, Z, "darkcraft:casco_luz")
    o.poner(ax, ay, az, "darkcraft:barco", diseno=str(DISENOS.index(nombre)), facing=proa,
            quieto="true" if quieto else "false", ruta=str(ruta))


# ------------------------------------------------------------------------------------------------------------ los amarres
# los amarres: (pantalan, lado —-1 al norte, +1 al sur—, diseno, la x del ancla desde la raiz del pantalan)
AMARRES = ((-4130, -1, "galeon", 19), (-4130, 1, "barca", 9), (-4050, -1, "bote", 7), (-4050, 1, "carabela", 14),
           (-3970, -1, "barca", 9), (-3840, -1, "galeon", 19), (-3770, -1, "bote", 8), (-3700, -1, "carabela", 14),
           (-3630, 1, "barca", 10))
# los que navegan: (diseno, ruta de Barcos.RUTAS, el ancla —enterrada dos bloques en el fondo, al este de los pantalanes: el
# cliente dibuja el barco si tiene cargado el chunk del ancla, asi que va entre el puerto y la ruta—)
NAVEGAN = (("carabela", 1, (11400, 49, -3900)), ("galeon", 2, (11400, 49, -3800)), ("barca", 3, (11400, 29, -3450)))
X0, Y0, Z0, SX, SY, SZ = 11150, 28, -4160, 255, 72, 730


def raices():
    """Donde empieza (la raiz, en el muelle) y donde acaba cada pantalan: de la obra del puerto (el tablero de madera gris a
    la altura del muelle)."""
    import murallas as MU
    (ox, oy, oz), v = MU.leer_obra("puerto_muelles")
    pal = _paleta("puerto_muelles")
    gris = [i for i, e in enumerate(pal) if e.split("[")[0] == "darkcraft:madera_gris"]
    out = {}
    for zc in {a[0] for a in AMARRES}:
        xs = np.flatnonzero(np.isin(v[:, 66 - oy, zc - oz], gris))
        out[zc] = (ox + int(xs.min()), ox + int(xs.max()))
    return out


def _paleta(nombre):
    import gzip
    import struct
    with open(os.path.join(SALIDA, nombre + ".bin"), "rb") as f:
        dd = gzip.decompress(f.read())
    p = 4
    n = struct.unpack(">H", dd[p:p + 2])[0]
    p += 2 + n + 24
    k = struct.unpack(">i", dd[p:p + 4])[0]
    p += 4
    pal = []
    for _ in range(k):
        n = struct.unpack(">H", dd[p:p + 2])[0]
        p += 2
        pal.append(dd[p:p + n].decode())
        p += n
    return pal


def costado(nombre, lado_barco):
    """Cuantas celdas con choque hay de la linea de en medio hacia un lado (+1 estribor, -1 babor) a la altura de la borda,
    en el medio del barco (lo que hay entre el ancla y lo de fuera de la borda)."""
    celdas, info = casco(nombre)
    y = info["borda"] - 1
    xs = [x for (x, yy, z), c in celdas.items() if yy == y and z in PASARELA and c[0] in ("casco", "losa")]
    return max(xs) if lado_barco > 0 else -min(xs)


# las dos filas del barco (z del diseno) por donde llega la pasarela: entre los palos, sin mesas de guarnicion
PASARELA = (-3, -4)


def pivote(nombre):
    with open(os.path.join(BARCOS, nombre + ".txt"), encoding="utf-8") as f:
        for linea in f:
            t = linea.split()
            if t and t[0] == "pivote":
                return float(t[1]), float(t[2]), float(t[3])
    return 0.5, 0.0, 0.5


def pasarela(poner, xs, zs, borda, hacia):
    """La pasarela de tablas del pantalan (se anda a PIE) a la borda del barco (se anda a `borda`), sin escalones de un bloque
    (parte 12a, "las entradas bien hechas"): a la misma altura, losas arriba; uno mas alta, losas abajo en la altura del pie
    (medio y medio); uno mas baja, losas abajo un bloque por debajo; dos o mas, una escalera que baja hacia el barco
    (`hacia`: de que lado queda el barco). `poner(x, y, z, estado, **props)` pone cada bloque."""
    for z in zs:
        for x in xs:
            if borda >= PIE + 1:
                poner(x, PIE, z, "darkcraft:madera_gris_losa", type="bottom", waterlogged="false")
            elif borda == PIE:
                poner(x, PIE - 1, z, "darkcraft:madera_gris_losa", type="top", waterlogged="false")
            elif borda == PIE - 1:
                poner(x, PIE - 1, z, "darkcraft:madera_gris_losa", type="bottom", waterlogged="false")
            else:
                # la escalera sube hacia el pantalan (lo contrario de `hacia`)
                sube = {"north": "south", "south": "north"}[hacia]
                poner(x, PIE - 2, z, "darkcraft:madera_gris_escalera", facing=sube, half="bottom", shape="straight",
                      waterlogged="false")


def amarres():
    """La obra `puerto_barcos`: cada barco junto a su pantalan, con la proa al este (al mar), el costado a uno del pantalan
    y su pasarela de tablas a la altura de la borda (se pasa andando del pantalan a la borda); y las anclas de los que
    navegan, enterradas en el fondo."""
    o = Obra("puerto_barcos", X0, Y0, Z0, SX, SY, SZ)
    r = raices()
    puestos = []
    for (zc, lado, nombre, dx) in AMARRES:
        _, info = casco(nombre)
        ay = altura_ancla(nombre)
        # el costado que da al pantalan (con la proa al este, estribor queda al sur: el barco del norte le da estribor)
        cost = costado(nombre, -lado)
        # lo de fuera de la borda a uno del pantalan (que va de zc - 2 a zc + 2)
        az = zc + lado * (2 + 1 + cost + 1)
        x_ini, x_fin = r[zc]
        ax = x_ini + dx
        poner_barco(o, nombre, ax, ay, az, "east")
        z_borde = az - lado * cost
        # (parte 12b) si la pasarela va por encima del tablero, empieza encima de su orilla (si no, quedaba en el aire)
        z_ini = zc + lado * (2 if ay + info["borda"] >= PIE + 1 else 3)
        pasarela(o.poner, (ax - PASARELA[0], ax - PASARELA[1]), range(min(z_ini, z_borde - lado),
                                                                max(z_ini, z_borde - lado) + 1),
                 ay + info["borda"], hacia="north" if lado < 0 else "south")
        puestos.append((nombre, ax, ay, az))
    for (nombre, ruta, (ax, ay, az)) in NAVEGAN:
        poner_barco(o, nombre, ax, ay, az, "east", ruta=ruta)
        puestos.append((nombre + " (ruta %d)" % ruta, ax, ay, az))
    o.unir()
    return o, puestos


def main():
    args = sys.argv[1:]
    o, puestos = amarres()
    import flotantes as Fl
    from puerto import Terreno
    Fl.asentar(o, Fl.cimas_de(Terreno(), o), apoyos=[Fl.obra_de_bin("puerto_muelles")])     # (parte 12b)
    for p in puestos:
        print("barco", p)
    print("el casco encima de algo:", len(CHOQUES), CHOQUES[:6])
    if "--guardar" in args:
        estados_invisibles()
        print(o.guardar())


if __name__ == "__main__":
    main()
