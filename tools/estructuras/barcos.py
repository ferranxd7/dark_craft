"""Los barcos de la Ciudad Portuaria (parte 10w; respuestas 33 a 36 del formulario de 50: "unos 10 barcos, galeones de velas y
barcas", "que se mecen amarrados", "que se pueda subir"; y "con un nivel de detalle extremo").

Cada barco es un **diseno** (`Diseno`): los bloques de lo que se ve (una obra pequena con el ancla en (0, 0, 0): la celda de
encima de la cubierta principal, junto al palo mayor; la proa al norte, -z; estribor al este, +x; la linea del agua a -3,1) y
lo que dibuja el cliente aparte (`RenderBarco`): los palos (cajas largas con la textura de las vigas), las cuerdas (de la
jarcia) y las velas (rejillas que se hinchan). Se guardan en `darkcraft/barcos/<nombre>.bin` (como una obra) y `.txt`.

En el mundo (la obra `puerto_barcos`, `Amarres`), cada barco amarrado a un pantalan es: el ancla (`darkcraft:barco[diseno=,
facing=]`, el bloque invisible cuya entidad dibuja el barco meciendose), el casco invisible quieto donde el diseno tiene algo
con choque (`casco`, `casco_losa`, `casco_escalera`), aire en lo hueco del casco (la bodega no se llena de agua), la luz de
sus faroles (`casco_luz`) y la pasarela de tablas desde el pantalan.

    python3 tools/estructuras/barcos.py [--vistas carpeta] [--guardar]
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from obra import Obra, SALIDA, texto  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
BARCOS = os.path.join(RAIZ, "src", "main", "resources", "darkcraft", "barcos")
ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")
DISENOS = ("galeon", "carabela", "barca", "bote", "galeon_armando")   # el orden de Barcos.DISENOS (la propiedad diseno)
VIGA = "darkcraft:block/viga_negra_lado"
CUERDA = "darkcraft:block/cuerda_trenzada"
LONA = "darkcraft:block/lino"


def solido(estado):
    """Si un bloque del diseno tiene choque (y que casco le toca en el mundo): 'casco', 'losa:<tipo>', 'escalera' o None."""
    b = estado.split("[")[0].replace("darkcraft:", "")
    if b in ("minecraft:air", "#nada"):
        return None
    if b.endswith("_losa"):
        tipo = "bottom" if "type=bottom" in estado else ("top" if "type=top" in estado else "double")
        return "casco" if tipo == "double" else "losa:" + tipo
    if b.endswith("_escalera"):
        return "escalera"
    if (b.endswith("_trampilla") or b.endswith("_puerta") or b in ("farol", "rollo_cuerda", "campana", "gallardete",
                                                                     "estandarte_puerto", "ancla", "red_colgada", "farol_pared")
            or b.startswith("ventana")):
        return None
    if b.endswith("_valla") or b.endswith("_muro"):
        return "casco"
    return "casco"


class Diseno:
    """Un barco: sus bloques (la obra, con el ancla en (0, 0, 0)), sus palos, cuerdas y velas, el pivote y como se mece."""

    def __init__(self, nombre, x0, y0, z0, sx, sy, sz):
        self.nombre = nombre
        self.o = Obra(nombre, x0, y0, z0, sx, sy, sz)
        self.palos, self.cuerdas, self.velas = [], [], []
        self.luces = []           # celdas de los faroles (ahi va la luz en el mundo)
        self.pivote = (0.5, -3.1, 0.5)
        self.mece = (1.5, 0.5, 0.06, 7.0)
        self.costado = 5          # (para amarrar: lo que sale de la linea de en medio a la altura de la borda)
        self.borda = 0            # la y de la borda (lo de arriba del costado en la cubierta principal)
        self.largo = (0, 0)       # de la proa a la popa (z) del casco

    def pon(self, x, y, z, b, **p):
        self.o.poner(x, y, z, b if ":" in b else "darkcraft:" + b, **p)

    def que(self, x, y, z):
        return self.o.que(x, y, z)

    def palo(self, a, b, r, tex=VIGA):
        self.palos.append((a, b, r, tex))

    def cuerda(self, a, b, r=0.035, tex=CUERDA):
        self.cuerdas.append((a, b, r, tex))

    def vela(self, c00, c10, c01, c11, comba, n, tex=LONA):
        self.velas.append((c00, c10, c01, c11, comba, n, tex))

    def guardar(self):
        os.makedirs(BARCOS, exist_ok=True)
        ruta = os.path.join(BARCOS, self.nombre + ".bin")
        self.o.guardar(ruta)
        f = lambda v: " ".join("%.3f" % c for c in v)  # noqa: E731
        lineas = [f"# {self.nombre}: lo que dibuja el cliente aparte de los bloques (barcos.py)",
                  "pivote " + f(self.pivote), "mece " + f(self.mece)]
        for a, b, r, tex in self.palos:
            lineas.append(f"palo {f(a)} {f(b)} {r:.3f} {tex}")
        for a, b, r, tex in self.cuerdas:
            lineas.append(f"cuerda {f(a)} {f(b)} {r:.3f} {tex}")
        for c00, c10, c01, c11, comba, n, tex in self.velas:
            lineas.append(f"vela {f(c00)} {f(c10)} {f(c01)} {f(c11)} {comba:.3f} {f(n)} {tex}")
        with open(os.path.join(BARCOS, self.nombre + ".txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lineas) + "\n")
        return ruta


# ---------------------------------------------------------------------------------------------------------------- el casco
class Casco:
    """La forma del casco: para cada (y, z) la mitad del ancho (`hw`), con la proa afilada y lanzada hacia delante, la popa
    algo estrecha y cuadrada (el espejo) y, de lado, la panza redonda hasta la quilla y un poco de recogimiento por encima
    del agua."""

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


def hacer_casco(d, c, alto, pintura, ancho_franja=(-2,), material="madera_negra"):
    """El forro del casco (las celdas de dentro de la forma con algun vecino fuera, hasta la borda `alto(z)`), con la franja
    pintada en las `ancho_franja`; devuelve el conjunto de celdas de dentro (para las cubiertas y lo hueco)."""
    o = d.o
    dentro = set()
    for z in range(o.z0, o.z0 + o.sz):
        for y in range(o.y0, o.y0 + o.sy):
            if y > alto(z):
                continue
            for x in range(o.x0, o.x0 + o.sx):
                if c.dentro(x, y, z):
                    dentro.add((x, y, z))
    for (x, y, z) in dentro:
        borde = any((x + dx, y + dy, z + dz) not in dentro for dx, dy, dz in
                    ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)))
        arriba = (x, y + 1, z) not in dentro and y == alto(z)
        if borde or arriba:
            b = pintura if y in ancho_franja else material
            # la panza redondeada: donde el casco se mete al bajar (lo de debajo y lo de fuera, fuera), una escalera del
            # reves con lo de arriba entero y abajo solo lo de dentro (el canto a 45 grados); igual en la proa y en la popa
            abajo_fuera = (x, y - 1, z) not in dentro
            s = 1 if x > 0 else (-1 if x < 0 else 0)
            if abajo_fuera and y < alto(z) and s and (x + s, y, z) not in dentro:
                d.pon(x, y, z, b + "_escalera", facing="west" if s > 0 else "east", half="top", shape="straight")
            elif abajo_fuera and y < alto(z) and (x, y, z - 1) not in dentro and x == 0:
                d.pon(x, y, z, b + "_escalera", facing="south", half="top", shape="straight")
            elif abajo_fuera and y < alto(z) and (x, y, z + 1) not in dentro and x == 0:
                d.pon(x, y, z, b + "_escalera", facing="north", half="top", shape="straight")
            else:
                d.pon(x, y, z, b)
    return dentro


def galeon(velas=True):
    """El galeon: 36 de largo y 11 de manga, el castillo de proa, la toldilla de dos pisos a popa con la galeria de
    ventanas y sus faroles, tres palos (trinquete, mayor y mesana), velas cuadras en los dos de delante (la mayor y la
    gavia) y latina en la mesana, el baupres, la jarcia, la franja azul con las portas cerradas, el oro de las molduras, el
    mascaron y el ancla. Sin `velas`, el galeon que se esta aparejando en el astillero (parte 10x): los palos, las vergas y
    la jarcia, sin las velas ni sus escotas."""
    d = Diseno("galeon" if velas else "galeon_armando", -8, -8, -21, 17, 30, 41)
    d.mece = (1.4, 0.45, 0.07, 8.0)
    agua, quilla = -3.1, -7.0
    c = Casco(manga=5.7, proa=-14.5, popa=16.5, agua=agua, quilla=quilla, lanzamiento=4.5, recoge=0.085)
    d.largo = (-19, 17)
    PROA_FIN, POPA_INI, TOLDILLA = -11, 8, 12

    def alto(z):     # la borda (lo de arriba del costado), con el arrufo: sube hacia los castillos
        if z < PROA_FIN:
            return 3
        if z >= TOLDILLA:
            return 6
        if z >= POPA_INI:
            return 3
        return 1 if (z < PROA_FIN + 3 or z >= POPA_INI - 3) else 0
    dentro = hacer_casco(d, c, alto, "madera_azul", ancho_franja=(-2,))
    # la obra muerta de los castillos, azul con molduras de oro
    for (x, y, z) in list(dentro):
        if y >= 1 and d.que(x, y, z) != "#nada":
            d.pon(x, y, z, "madera_azul")
        if y == alto(z) and z != PROA_FIN and d.que(x, y, z) != "#nada" and (y == 3 or y == 6):
            d.pon(x, y, z, "oro_gastado")
    # las cubiertas: la principal a -1, la del castillo de proa a 2, la del alcazar a 2 y la de la toldilla a 5
    for (x, y, z) in dentro:
        lado = any((x + dx, y, z) not in dentro for dx in (1, -1))
        if lado:
            continue
        if y == -1 or (y == 2 and (z < PROA_FIN or z >= POPA_INI)) or (y == 5 and z >= TOLDILLA):
            d.pon(x, y, z, "madera_gris")
        elif y < -1 or (y in (0, 1) and (z < PROA_FIN or z >= POPA_INI)) or (y in (3, 4) and z >= TOLDILLA):
            d.pon(x, y, z, "minecraft:air")
    # los mamparos de los castillos (con su puerta) y las escaleras para subir a ellos
    for zf, y0, y1 in ((PROA_FIN, 0, 1), (POPA_INI, 0, 1), (TOLDILLA, 3, 4)):
        for x in range(-6, 7):
            for y in range(y0, y1 + 1):
                if (x, y, zf) in dentro and d.que(x, y, zf) == "minecraft:air":
                    d.pon(x, y, zf, "madera_negra")
        cara = "south" if zf == PROA_FIN else "north"
        d.pon(0, y0, zf, "madera_negra_puerta", facing=cara, half="lower", hinge="left", open="false", powered="false")
        d.pon(0, y0 + 1, zf, "madera_negra_puerta", facing=cara, half="upper", hinge="left", open="false", powered="false")
    for lado in (-1, 1):
        # al castillo de proa: escalera junto al mamparo, subiendo hacia la proa
        x = 3 * lado
        for k in range(3):
            d.pon(x, k, PROA_FIN + 3 - k, "madera_gris_escalera", facing="north", half="bottom", shape="straight")
            for y in range(k + 1, 3):
                d.pon(x, y, PROA_FIN + 3 - k, "minecraft:air")
        # al alcazar: subiendo hacia popa
        for k in range(3):
            d.pon(x, k, POPA_INI - 3 + k, "madera_gris_escalera", facing="south", half="bottom", shape="straight")
        # a la toldilla, desde el alcazar
        for k in range(3):
            d.pon(x, 3 + k, TOLDILLA - 3 + k, "madera_gris_escalera", facing="south", half="bottom", shape="straight")
    # barandillas de valla en lo alto de los castillos (por dentro de la borda de oro) y la de la cubierta principal
    for z in range(d.o.z0, d.o.z0 + d.o.sz):
        a = alto(z)
        if a in (3, 6):
            xs = [x for x in range(-7, 8) if (x, a, z) in dentro]
            if xs:
                for x in (min(xs), max(xs)):
                    d.pon(x, a + 1, z, "madera_negra_valla")
    # el frente de los castillos sobre la cubierta: barandilla
    for x in range(-6, 7):
        if (x, 2, PROA_FIN) in dentro:
            d.pon(x, 3, PROA_FIN, "madera_negra_valla")
        if (x, 2, POPA_INI) in dentro and not (abs(x) == 3):
            d.pon(x, 3, POPA_INI, "madera_negra_valla")
        if (x, 5, TOLDILLA) in dentro and abs(x) != 3:
            d.pon(x, 6, TOLDILLA, "madera_negra_valla")
    # la quilla, la roda (con el mascaron de oro) y el timon
    for z in range(-15, 17):
        if c.dentro(0, quilla, z):
            d.pon(0, int(quilla) - 1, z, "madera_negra")
    for y in range(int(quilla), 4):
        zb = int(math.floor(c.z_proa(y + 0.5)))
        d.pon(0, y, zb - 1, "madera_negra")
    d.pon(0, 3, int(math.floor(c.z_proa(3.5))) - 2, "oro_labrado")
    d.pon(0, 2, int(math.floor(c.z_proa(2.5))) - 2, "oro_gastado")
    for y in range(int(quilla), 0):
        zs = int(math.floor(c.z_popa(y + 0.5)))
        d.pon(0, y, zs + 1, "madera_negra")
    # el espejo de popa: ventanas de la camara y de la toldilla, molduras de oro, el estandarte y los faroles
    zp = int(math.floor(c.z_popa(1.5)))
    for x in range(-4, 5):
        for y in (0, 1, 3, 4):
            if (x, y, zp) in dentro and abs(x) % 2 == 1 and abs(x) <= 3:
                d.pon(x, y, zp + 1, "ventana_puerto", facing="south", encendida="false")
    d.pon(0, 4, zp + 1, "estandarte_puerto", facing="south")
    for x in (-4, 4):
        d.pon(x, 7, zp - 1, "farol", hanging="false")
        d.luces.append((x, 7, zp - 1))
    # las portas de los canones: tapas rojas cerradas en la franja azul
    for z in (-8, -4, 0, 4):
        for lado in (-1, 1):
            xs = [x for x in range(-7, 8) if (x, -2, z) in dentro]
            if not xs:
                continue
            x = (min(xs) - 1) if lado < 0 else (max(xs) + 1)
            d.pon(x, -2, z, "madera_roja_trampilla", facing="west" if lado < 0 else "east", half="bottom", open="true",
                  powered="false")
    # en la cubierta: escotillas, barriles, cajas, rollos de cuerda, la campana y el ancla
    for z in (-6, 3):
        for x in (-1, 0, 1):
            d.pon(x, 0, z, "madera_negra_trampilla", facing="north", half="bottom", open="false", powered="false")
    for (x, z, cosa) in ((-3, -8, "barril"), (-3, -7, "barril"), (3, 5, "caja"), (2, 6, "barril"), (-3, 6, "caja"),
                         (3, -9, "rollo_cuerda"), (-2, 2, "rollo_cuerda")):
        if cosa == "barril":
            d.pon(x, 0, z, "barril", axis="y")
        elif cosa == "caja":
            d.pon(x, 0, z, "caja")
        else:
            d.pon(x, 0, z, cosa, facing="north")
    for lado in (-1, 1):
        xs = [x for x in range(-7, 8) if (x, 1, -15) in dentro]
        if xs:
            d.pon((min(xs) - 1) if lado < 0 else (max(xs) + 1), 1, -15, "ancla", facing="west" if lado < 0 else "east")
    # los palos: el pie con choque (casco invisible) y el palo de la jarcia (lo dibuja el cliente)
    palos = ((-13, 2, 12, 20, 7.5, 5.0), (-1, -1, 14, 25, 9.0, 6.0), (10, 2, 0, 16, 0, 0))
    for (zm, ycub, ycofa, ytope, verga, verga2) in palos:
        for y in range(ycub + 1, ycub + 3):
            d.pon(0, y, zm, "darkcraft:casco")
        d.palo((0.5, quilla, zm + 0.5), (0.5, ytope, zm + 0.5), 0.36)
        d.pon(0, ytope, zm, "gallardete", facing="north")
        if ycofa:
            # la cofa: un tablero de losas alrededor del palo
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if dx or dz:
                        d.pon(dx, ycofa, zm + dz, "madera_negra_losa", type="bottom")
            # las vergas (de babor a estribor) y las velas cuadras que cuelgan de ellas, hinchadas hacia proa
            for (yv, mv, ybajo) in ((ycofa - 1, verga, ycub + 1.6), (ytope - 3, verga2, ycofa + 0.6)):
                zv = zm + 0.5 - 0.55
                d.palo((0.5 - mv, yv + 0.5, zv), (0.5 + mv, yv + 0.5, zv), 0.2)
                ab = mv * 0.86
                if velas:
                    d.vela((0.5 - mv + 0.3, yv + 0.3, zv - 0.25), (0.5 + mv - 0.3, yv + 0.3, zv - 0.25),
                           (0.5 - ab, ybajo, zv - 0.25), (0.5 + ab, ybajo, zv - 0.25), 1.3 if mv > 7 else 0.9, (0, 0, -1))
                # las brazas: de los penoles de la verga a popa, a la borda
                for s in (-1, 1):
                    d.cuerda((0.5 + s * mv, yv + 0.5, zv), (0.5 + s * 4.2, 1.0, zm + 6.5))
                    # las escotas: de los puños de abajo de la vela a la borda
                    if velas:
                        d.cuerda((0.5 + s * ab, ybajo, zv - 0.25), (0.5 + s * 4.6, 1.0, zm + 2.5))
        else:
            # la mesana: la entena latina y su vela de tres puntas, de lado
            a, b = (0.5, ycub + 4.0, zm + 6.0), (0.5, ytope - 1.0, zm - 5.0)
            d.palo(a, b, 0.17)
            if velas:
                d.vela((a[0] + 0.25, b[1] - 0.2, b[2] + 0.4), (a[0] + 0.25, b[1] - 0.2, b[2] + 0.4),
                       (a[0] + 0.25, a[1] + 0.2, a[2] - 0.4), (0.75, ycub + 1.8, zm + 5.5), 0.8, (1, 0, 0))
    # la obenquedura: tres obenques por banda en cada palo, de la mesa de guarnicion (fuera de la borda) a la cabeza del
    # palo, con sus flechates (las cuerdas de lado que hacen la escala)
    for (zm, ycub, ycofa, ytope, verga, verga2) in palos:
        cab = ycofa if ycofa else ytope - 3
        for s in (-1, 1):
            hw = c.hw(0.5, zm + 0.5)
            xb = 0.5 + s * (hw + 0.6)
            yb = (alto(zm) + 1.0)
            obenques = []
            for dz in (-1.2, 0.0, 1.2):
                a = (xb, yb, zm + 0.5 + dz)
                b = (0.5 + s * 0.4, cab, zm + 0.5)
                d.cuerda(a, b)
                obenques.append((a, b))
            for k in range(1, 9):
                t = k / 9.0
                pa = [tuple(a[i] + (b[i] - a[i]) * t for i in range(3)) for a, b in (obenques[0], obenques[2])]
                d.cuerda(pa[0], pa[1], 0.025)
            if ycofa:
                # los masteleros: de los bordes de la cofa a lo alto
                d.cuerda((0.5 + s * 1.4, ycofa + 0.5, zm + 0.5), (0.5 + s * 0.3, ytope - 1.0, zm + 0.5))
    # el baupres y los estays
    bp_a, bp_b = (0.5, 2.6, -17.0), (0.5, 8.0, -27.0)
    d.palo(bp_a, bp_b, 0.3)
    d.cuerda((0.5, 12.0, -12.5), (0.5, 6.0, -23.5))     # estay del trinquete
    d.cuerda((0.5, 19.0, -12.5), bp_b)                  # estay del velacho
    d.cuerda((0.5, 14.0, -0.5), (0.5, 3.0, -12.5))      # estay mayor
    d.cuerda((0.5, 24.0, -0.5), (0.5, 12.5, -12.5))     # estay de la gavia
    d.cuerda((0.5, 15.0, 10.5), (0.5, 13.5, -0.5))      # estay de la mesana
    # la cebadera: una vela pequena bajo el baupres
    d.palo((-3.0, 4.2, -23.5), (4.0, 4.2, -23.5), 0.14)
    if velas:
        d.vela((-2.6, 4.0, -23.4), (3.6, 4.0, -23.4), (-2.2, 0.8, -23.4), (3.2, 0.8, -23.4), 0.6, (0, 0, -1))
    d.costado = 5
    d.borda = 0
    d.pivote = (0.5, agua, 0.5)
    return d


def barca():
    """La barca de pesca: 11 de largo y 5 de manga, un palo con su vela latina, redes, cajas de pescado y dos remos."""
    d = Diseno("barca", -4, -4, -7, 9, 16, 14)
    d.mece = (2.6, 1.1, 0.09, 5.5)
    agua, quilla = -1.1, -2.6
    c = Casco(manga=2.3, proa=-5.5, popa=5.0, agua=agua, quilla=quilla, lanzamiento=1.6, entrada=0.42, salida=0.66,
              espejo=0.62, recoge=0.03, panza=0.7)
    d.largo = (-6, 5)
    dentro = hacer_casco(d, c, lambda z: 1 if (z <= -5 or z >= 4) else 0, "madera_verde", ancho_franja=(-1,))
    for (x, y, z) in dentro:
        if any((x + dx, y, z) not in dentro for dx in (1, -1)):
            continue
        if y == -2:
            d.pon(x, y, z, "madera_gris_losa", type="top")
        elif y >= -1:
            d.pon(x, y, z, "minecraft:air")
    for z in range(-6, 6):
        if c.dentro(0, quilla, z):
            d.pon(0, int(quilla) - 1, z, "madera_negra")
    d.pon(0, 0, int(math.floor(c.z_proa(0.5))) - 1, "madera_negra")
    # los bancos de los remeros y la carga
    for z in (-2, 2):
        for x in (-1, 0, 1):
            if (x, -1, z) in dentro:
                d.pon(x, -1, z, "madera_gris_losa", type="bottom")
    d.pon(-1, -1, 3, "caja_pescado", facing="north")
    d.pon(1, -1, -3, "caja_pescado", facing="east")
    d.pon(1, -1, 3, "rollo_cuerda", facing="north")
    # el palo y la vela latina
    d.pon(0, -1, -1, "darkcraft:casco")
    d.palo((0.5, -2.0, -0.5), (0.5, 9.0, -0.5), 0.17)
    a, b = (0.5, 0.6, 4.2), (0.5, 9.6, -4.0)
    d.palo(a, b, 0.1)
    d.vela((0.75, b[1] - 0.2, b[2] + 0.3), (0.75, b[1] - 0.2, b[2] + 0.3), (0.75, a[1] + 0.2, a[2] - 0.3),
           (0.75, -0.2, 3.4), 0.55, (1, 0, 0))
    for s in (-1, 1):
        d.cuerda((0.5 + s * 2.1, 0.2, -1.0), (0.5, 8.0, -0.5))
    d.cuerda((0.5, 8.2, -0.5), (0.5, 0.4, -5.3))
    # los remos, recogidos a lo largo de la borda
    for s in (-1, 1):
        d.palo((0.5 + s * 1.6, 0.25, -3.5), (0.5 + s * 1.9, 0.25, 4.0), 0.06)
    d.costado = 2
    d.borda = 0
    d.pivote = (0.5, agua, 0.5)
    return d


def bote():
    """El bote de remos: 7 de largo y 3 de manga, dos bancos y dos remos."""
    d = Diseno("bote", -3, -3, -5, 7, 6, 10)
    d.mece = (3.2, 1.5, 0.1, 4.6)
    agua, quilla = -1.1, -2.1
    c = Casco(manga=1.55, proa=-3.6, popa=3.4, agua=agua, quilla=quilla, lanzamiento=1.0, entrada=0.45, salida=0.62,
              espejo=0.6, recoge=0.02, panza=0.8)
    d.largo = (-4, 3)
    dentro = hacer_casco(d, c, lambda z: 0, "madera_roja", ancho_franja=(0,), material="madera_roble")
    for (x, y, z) in dentro:
        if any((x + dx, y, z) not in dentro for dx in (1, -1)):
            continue
        if y == -1:
            d.pon(x, y, z, "madera_roble_losa", type="top")
        elif y >= 0:
            d.pon(x, y, z, "minecraft:air")
    for z in (-1, 2):
        d.pon(0, 0, z, "madera_roble_losa", type="bottom")
    for s in (-1, 1):
        d.palo((0.5 + s * 0.9, 0.7, -2.5), (0.5 + s * 1.3, 0.55, 3.0), 0.05)
    d.costado = 1
    d.borda = 0
    d.pivote = (0.5, agua, 0.5)
    return d


def carabela():
    """La carabela: 26 de largo y 8 de manga, el castillo de popa con su camara, tres palos con velas latinas (y una cuadra
    en el trinquete) y franja roja."""
    d = Diseno("carabela", -6, -6, -16, 13, 26, 31)
    d.mece = (1.9, 0.6, 0.08, 6.8)
    agua, quilla = -3.1, -6.0
    c = Casco(manga=4.1, proa=-10.5, popa=12.0, agua=agua, quilla=quilla, lanzamiento=3.0)
    d.largo = (-14, 12)
    POPA_INI = 6

    def alto(z):
        return 3 if z >= POPA_INI else 0
    dentro = hacer_casco(d, c, alto, "madera_roja", ancho_franja=(-2,))
    for (x, y, z) in list(dentro):
        if y >= 1 and d.que(x, y, z) != "#nada":
            d.pon(x, y, z, "madera_roja")
        if y == 3 and d.que(x, y, z) != "#nada":
            d.pon(x, y, z, "oro_gastado")
    for (x, y, z) in dentro:
        if any((x + dx, y, z) not in dentro for dx in (1, -1)):
            continue
        if y == -1 or (y == 2 and z >= POPA_INI):
            d.pon(x, y, z, "madera_gris")
        elif y < -1 or (y in (0, 1) and z >= POPA_INI):
            d.pon(x, y, z, "minecraft:air")
    for x in range(-5, 6):
        for y in (0, 1):
            if (x, y, POPA_INI) in dentro and d.que(x, y, POPA_INI) == "minecraft:air":
                d.pon(x, y, POPA_INI, "madera_negra")
    d.pon(0, 0, POPA_INI, "madera_negra_puerta", facing="north", half="lower", hinge="left", open="false", powered="false")
    d.pon(0, 1, POPA_INI, "madera_negra_puerta", facing="north", half="upper", hinge="left", open="false", powered="false")
    for s in (-1, 1):
        for k in range(3):
            d.pon(2 * s, k, POPA_INI - 3 + k, "madera_gris_escalera", facing="south", half="bottom", shape="straight")
    for z in range(d.o.z0, d.o.z0 + d.o.sz):
        if alto(z) == 3:
            xs = [x for x in range(-6, 7) if (x, 3, z) in dentro]
            if xs:
                for x in (min(xs), max(xs)):
                    d.pon(x, 4, z, "madera_negra_valla")
    for x in range(-4, 5):
        if (x, 2, POPA_INI) in dentro and abs(x) != 2:
            d.pon(x, 3, POPA_INI, "madera_negra_valla")
    for z in range(-11, 12):
        if c.dentro(0, quilla, z):
            d.pon(0, int(quilla) - 1, z, "madera_negra")
    for y in range(int(quilla), 2):
        d.pon(0, y, int(math.floor(c.z_proa(y + 0.5))) - 1, "madera_negra")
    for y in range(int(quilla), 0):
        d.pon(0, y, int(math.floor(c.z_popa(y + 0.5))) + 1, "madera_negra")
    zp = int(math.floor(c.z_popa(1.5)))
    for x in (-2, 0, 2):
        d.pon(x, 1, zp + 1, "ventana_puerto", facing="south", encendida="false")
    for x in (-3, 3):
        d.pon(x, 4, zp - 1, "farol", hanging="false")
        d.luces.append((x, 4, zp - 1))
    for (x, z, cosa) in ((-2, -6, "barril"), (2, -5, "caja"), (-2, 2, "rollo_cuerda"), (2, 3, "barril")):
        if cosa == "barril":
            d.pon(x, 0, z, "barril", axis="y")
        elif cosa == "caja":
            d.pon(x, 0, z, "caja")
        else:
            d.pon(x, 0, z, cosa, facing="north")
    for z in (-3, 1):
        for x in (-1, 0, 1):
            d.pon(x, 0, z, "madera_negra_trampilla", facing="north", half="bottom", open="false", powered="false")
    # los palos: el trinquete con una vela cuadra, el mayor y la mesana con latinas
    for (zm, ycub, ytope) in ((-8, -1, 15), (-1, -1, 19), (9, 2, 14)):
        for y in range(ycub + 1, ycub + 3):
            d.pon(0, y, zm, "darkcraft:casco")
        d.palo((0.5, quilla, zm + 0.5), (0.5, ytope, zm + 0.5), 0.28)
        d.pon(0, ytope, zm, "gallardete", facing="north")
        hw = c.hw(0.5, zm + 0.5)
        for s in (-1, 1):
            for dz in (-0.9, 0.9):
                d.cuerda((0.5 + s * (hw + 0.4), alto(zm) + 1.0, zm + 0.5 + dz), (0.5 + s * 0.3, ytope - 2.5, zm + 0.5))
        if zm == -8:
            yv, mv = ytope - 3, 5.5
            zv = zm + 0.5 - 0.45
            d.palo((0.5 - mv, yv + 0.5, zv), (0.5 + mv, yv + 0.5, zv), 0.17)
            d.vela((0.5 - mv + 0.3, yv + 0.3, zv - 0.2), (0.5 + mv - 0.3, yv + 0.3, zv - 0.2),
                   (0.5 - mv * 0.85, ycub + 2.0, zv - 0.2), (0.5 + mv * 0.85, ycub + 2.0, zv - 0.2), 1.0, (0, 0, -1))
        else:
            a, b = (0.5, ycub + 3.0, zm + 6.5), (0.5, ytope + 1.0, zm - 6.5)
            d.palo(a, b, 0.14)
            d.vela((0.75, b[1] - 0.2, b[2] + 0.4), (0.75, b[1] - 0.2, b[2] + 0.4), (0.75, a[1] + 0.2, a[2] - 0.4),
                   (0.75, ycub + 1.8, zm + 5.5), 0.9, (1, 0, 0))
    d.palo((0.5, 1.8, -12.0), (0.5, 5.6, -18.5), 0.2)
    d.cuerda((0.5, 13.0, -7.5), (0.5, 5.2, -17.5))
    d.costado = 3
    d.borda = 0
    d.pivote = (0.5, agua, 0.5)
    return d


HACER = {"galeon": galeon, "carabela": carabela, "barca": barca, "bote": bote, "galeon_armando": lambda: galeon(False)}


# ------------------------------------------------------------------------------------------------- los bloques invisibles
def estados_invisibles():
    """Los estados y el modelo vacio del ancla y del casco invisible (no los escribe bloques.py: no son del catalogo)."""
    import json
    os.makedirs(os.path.join(ASSETS, "blockstates"), exist_ok=True)
    os.makedirs(os.path.join(ASSETS, "models", "block"), exist_ok=True)
    with open(os.path.join(ASSETS, "models", "block", "vacio.json"), "w") as f:
        json.dump({"textures": {"particle": "darkcraft:block/madera_negra"}, "elements": []}, f, indent=1)
    for b in ("barco", "casco", "casco_losa", "casco_escalera", "casco_luz"):
        with open(os.path.join(ASSETS, "blockstates", b + ".json"), "w") as f:
            json.dump({"multipart": [{"apply": {"model": "darkcraft:block/vacio"}}]}, f, indent=1)


# ------------------------------------------------------------------------------------------------------------ los amarres
GIROS = {"north": lambda dx, dz: (dx, dz), "east": lambda dx, dz: (-dz, dx), "south": lambda dx, dz: (-dx, -dz),
         "west": lambda dx, dz: (dz, -dx)}
GIRO_FACING = {"north": {"north": "north", "east": "east", "south": "south", "west": "west"},
               "east": {"north": "east", "east": "south", "south": "west", "west": "north"},
               "south": {"north": "south", "east": "west", "south": "north", "west": "east"},
               "west": {"north": "west", "east": "north", "south": "east", "west": "south"}}


def poner_barco(o, d, ax, ay, az, proa, diseno, tope=8):
    """El barco d con el ancla en (ax, ay, az) y la proa hacia `proa`: el ancla, el casco invisible donde el diseno tiene
    choque, aire en lo hueco (la bodega, los castillos: no se llenan de agua) y la luz de los faroles. Por encima de `tope`
    (las cofas, en lo alto de los palos), nada."""
    g = GIROS[proa]
    od = d.o
    for x in range(od.x0, od.x0 + od.sx):
        for z in range(od.z0, od.z0 + od.sz):
            for y in range(od.y0, min(od.y0 + od.sy, tope + 1)):
                e = od.que(x, y, z)
                if e == "#nada":
                    continue
                wx, wz = g(x, z)
                X, Y, Z = ax + wx, ay + y, az + wz
                if e == "minecraft:air":
                    o.poner(X, Y, Z, "minecraft:air")
                    continue
                s = solido(e)
                if s is None:
                    o.poner(X, Y, Z, "minecraft:air")
                elif s == "casco":
                    o.poner(X, Y, Z, "darkcraft:casco")
                elif s.startswith("losa:"):
                    o.poner(X, Y, Z, "darkcraft:casco_losa", type=s[5:], waterlogged="false")
                else:
                    import re
                    props = dict(re.findall(r"(\w+)=(\w+)", e[e.index("["):])) if "[" in e else {}
                    o.poner(X, Y, Z, "darkcraft:casco_escalera", facing=GIRO_FACING[proa][props.get("facing", "north")],
                            half=props.get("half", "bottom"), shape=props.get("shape", "straight"), waterlogged="false")
    for (x, y, z) in d.luces:
        wx, wz = g(x, z)
        o.poner(ax + wx, ay + y, az + wz, "darkcraft:casco_luz")
    o.poner(ax, ay, az, "darkcraft:barco", diseno=str(diseno), facing=proa)


# los amarres: (pantalan, lado —-1 al norte, +1 al sur—, diseno, la x del ancla desde la raiz del pantalan)
AMARRES = ((-4130, -1, "galeon", 19), (-4130, 1, "barca", 9), (-4050, -1, "bote", 7), (-4050, 1, "carabela", 14),
           (-3970, -1, "barca", 9), (-3970, 1, "barca", 22), (-3840, -1, "galeon", 19), (-3770, -1, "bote", 8),
           (-3700, -1, "carabela", 14), (-3700, -1, "bote", 38), (-3630, 1, "barca", 10))
X0, Y0, Z0, SX, SY, SZ = 11150, 50, -4160, 150, 50, 640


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


def amarres(hechos):
    """La obra `puerto_barcos`: cada barco junto a su pantalan, con la proa al este (al mar), el costado a dos del pantalan
    a la altura de la borda y su pasarela de tablas (una losa arriba: se pasa andando del pantalan a la borda)."""
    o = Obra("puerto_barcos", X0, Y0, Z0, SX, SY, SZ)
    r = raices()
    puestos = []
    for (zc, lado, nombre, dx) in AMARRES:
        d = hechos[nombre]
        x_ini, x_fin = r[zc]
        ay = int(round(62.9 - d.pivote[1]))
        # el costado de la borda (de la linea de en medio a lo de fuera, a la altura de la borda) a dos del pantalan
        borda = d.costado
        if nombre == "galeon":
            borda = 4
        elif nombre == "carabela":
            borda = 3
        elif nombre == "barca":
            borda = 2
        else:
            borda = 1
        az = zc + lado * (2 + 1 + borda + 1) if nombre in ("galeon", "carabela") else zc + lado * (2 + borda + 2)
        ax = x_ini + dx
        poner_barco(o, d, ax, ay, az, "east", DISENOS.index(nombre))
        # la pasarela: de la orilla del pantalan a la borda, a la altura del tablero (se anda a 67)
        zp0, zp1 = (zc + lado * 3, az - lado * (borda + 1))
        for z in range(min(zp0, zp1), max(zp0, zp1) + 1):
            for x in (ax, ax + 1):
                yb = ay + d.borda if nombre in ("galeon", "carabela") else 66
                o.poner(x, min(66, yb), z, "darkcraft:madera_gris_losa", type="top", waterlogged="false")
        puestos.append((nombre, ax, ay, az))
    o.unir()
    return o, puestos


def main():
    args = sys.argv[1:]
    hechos = {n: HACER[n]() for n in DISENOS}
    for n, d in hechos.items():
        print(n, "bloques", d.o.cuantos(), "palos", len(d.palos), "cuerdas", len(d.cuerdas), "velas", len(d.velas))
    if "--vistas" in args:
        carpeta = args[args.index("--vistas") + 1]
        vistas(hechos, carpeta)
    if "--guardar" in args:
        estados_invisibles()
        for d in hechos.values():
            print(d.guardar())
        o, puestos = amarres(hechos)
        for p in puestos:
            print("amarre", p)
        print(o.guardar())
    return hechos


def vistas(hechos, carpeta):
    """Una vista de cada barco (los palos, cuerdas y velas, como bloques aproximados: solo para ver las proporciones)."""
    from vista import Vista
    os.makedirs(carpeta, exist_ok=True)
    for n, d in hechos.items():
        o = d.o
        v = Obra("v_" + n, o.x0 - 14, o.y0, o.z0 - 10, o.sx + 28, o.sy + 6, o.sz + 20)
        for x in range(o.x0, o.x0 + o.sx):
            for y in range(o.y0, o.y0 + o.sy):
                for z in range(o.z0, o.z0 + o.sz):
                    e = o.que(x, y, z)
                    if e not in ("#nada", "minecraft:air", "darkcraft:casco"):
                        b, props = _estado(e)
                        v.poner(x, y, z, b, **props)
        def linea(a, b, bloque, paso=0.4):
            n_ = max(1, int(math.dist(a, b) / paso))
            for k in range(n_ + 1):
                t = k / n_
                p = [a[i] + (b[i] - a[i]) * t for i in range(3)]
                X, Y, Z = (int(math.floor(c_)) for c_ in p)
                if v.dentro(X, Y, Z) and v.get(X, Y, Z) == 0:
                    v.poner(X, Y, Z, bloque)
        for a, b, r, tex in d.palos:
            linea(a, b, "darkcraft:viga_negra", 0.4)
        for a, b, r, tex in d.cuerdas:
            linea(a, b, "darkcraft:madera_roble_valla", 0.6)
        for c00, c10, c01, c11, comba, nn, tex in d.velas:
            for i in range(21):
                for j in range(21):
                    s, r_ = i / 20, j / 20
                    arr = [c00[k] + (c10[k] - c00[k]) * s for k in range(3)]
                    aba = [c01[k] + (c11[k] - c01[k]) * s for k in range(3)]
                    q = [arr[k] + (aba[k] - arr[k]) * r_ for k in range(3)]
                    h = comba * math.sin(math.pi * s) * (1 - (1 - r_) ** 2)
                    q = [q[k] + h * nn[k] for k in range(3)]
                    X, Y, Z = (int(math.floor(c_)) for c_ in q)
                    if v.dentro(X, Y, Z) and v.get(X, Y, Z) == 0:
                        v.poner(X, Y, Z, "darkcraft:enlucido")
        # el agua: un plano a la linea del agua
        yw = int(math.floor(d.pivote[1]))
        for x in range(v.x0, v.x0 + v.sx):
            for z in range(v.z0, v.z0 + v.sz):
                if v.get(x, yw, z) == 0:
                    v.poner(x, yw, z, "darkcraft:vidrio_viejo")
        vi = Vista(v, {})
        q = vi.quads()
        L = o.sz
        for nombre, cam, mira in ((f"{n}_1", (L * 0.9, L * 0.35, -L * 0.25), (0.5, 3, 0)),
                                  (f"{n}_2", (-L * 0.7, L * 0.2, L * 0.6), (0.5, 4, 0)),
                                  (f"{n}_3", (2.5, 1.6, o.z0 + o.sz - 4), (0.5, 1, -6))):
            vi.dibujar(os.path.join(carpeta, nombre + ".png"), cam=cam, mira=mira, quads=q, fov=70, ancho=1280, alto=720,
                       sol=(-0.45, 0.62, -0.62), niebla=400)
        print("vista", n)


def _estado(e):
    import re
    b = e.split("[")[0]
    props = dict(re.findall(r"(\w+)=(\w+)", e[e.index("["):])) if "[" in e else {}
    return b, props


if __name__ == "__main__":
    main()
