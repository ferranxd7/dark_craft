"""La catedral de la Ciudad Portuaria (parte 10t; respuestas 25 y 26 del formulario de 50: "la ciudad alta de piedra con muchas
torres, tejados de pizarra azul en punta", "la catedral", y "con un nivel de detalle extremo"): gotica, de la piedra clara de la
ciudad, en lo alto, al oeste de la plaza del arbol aureo y con la fachada de cara a el (al este), en el eje de la avenida que
sube del mirador (z = -3640). La piedra tallada pixel a pixel (`talla.py`, la familia `talla_puerto`: la piedra labrada, el
sillar, la pizarra azul, el oro, el marmol de las estatuas y las vidrieras) y lo demas de bloques:

- **la fachada**: dos torres de 13 x 13 con torrecillas en las esquinas, cuatro cuerpos (las portadas de los lados, ventanas
  altas con vidrieras, el campanario abierto con sus campanas y un cuerpo de lancetas), la cornisa con su parapeto, las coronas
  de pinaculos y **las agujas de pizarra azul** (piramides talladas con las aristas de piedra, sus cardinas, cuatro lucarnas y
  el remate de oro); entre ellas, la portada mayor (arquivoltas y gablete) con las puertas, la galeria de cinco estatuas, el
  roseton de vidrieras y el hastial;
- **la nave** de seis tramos con las naves laterales: contrafuertes con pinaculos y un arbotante en cada uno, ventanas de dos
  luces con vidrieras (como las de Chartres: el fondo azul, la orla roja y medallones de ambar), el claristorio, cornisas con
  el parapeto calado y los tejados de pizarra azul;
- **el crucero** con sus testeros (portada, roseton y hastial) y **la torre del crucero**, una linterna con vidrieras y su
  aguja; **el coro** de tres tramos y **la cabecera** plana con la gran ventana de tres luces;
- **por dentro**: la arcada, el triforio, las bovedas con sus arcos fajones y baquetones, el suelo ajedrezado y de mosaico,
  bancos, aranas doradas, tapices, la pila del agua bendita, el pulpito, las capillas de los brazos del crucero y el
  presbiterio con sus gradas, el altar dorado, candelabros, el trono y el incensario; las campanas en los campanarios;
- **delante**, el atrio enlosado con la escalinata que baja a la plaza.

    python3 tools/estructuras/catedral_puerto.py [--vistas carpeta [--solo 1,2]] [--guardar]

Escribe `darkcraft/estructuras/puerto_catedral.bin` (la pone el generador despues de la ciudad alta) y las piezas
(`darkcraft/tallas/talla_puerto.bin`); despues, `tools/bloques/bloques.py` para los modelos de las piezas.

Medidas (como las de la Prision de Carcava, `catedral.py`, pero girada: la fachada mira al este): dx de lado a lado (+ al sur),
dz desde la cara de la fachada hacia dentro (+ al oeste) y dy desde el suelo de dentro (lo primero que es aire).
"""
import math
import os
import sys
import zlib

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import elementos as E  # noqa: E402
import talla as T  # noqa: E402
import catedral as C  # noqa: E402  (las piezas de la Prision que se repiten: portadas, torrecillas, coronas, arbotantes...)
from obra import Obra  # noqa: E402
from puerto import Terreno  # noqa: E402

TERRENO = os.path.join(AQUI, "alto_terreno.npz")

# ---------------------------------------------------------------------------------------------------- el sitio
XF = 10782                  # la cara de la fachada (x): al oeste de la plaza del arbol (su anillo empieza en 10787)
ZC = -3640                  # el eje (z): el de la avenida del arbol
F = 252                     # el suelo de dentro (el enlosado en 251: por encima de lo mas alto del terreno debajo, 250)
# la planta (dz)
TRAMO = 7
TORRES = (0, 12)
NAVE_TRAMOS = 6
NAVE = (13, 13 + TRAMO * NAVE_TRAMOS - 1)          # 13..54
CRUCERO = (NAVE[1] + 1, NAVE[1] + 13)             # 55..67
CORO_TRAMOS = 3
CORO = (CRUCERO[1] + 1, CRUCERO[1] + TRAMO * CORO_TRAMOS)   # 68..88
CABECERA = (CORO[1] + 1, CORO[1] + 3)             # 89..91
# el ancho (dx)
NAVE_X = 6
ARCADA = (7, 8)
LATERAL = (9, 14)
MURO_X = (15, 16)
CONTRA = (17, 19)
BRAZO = 29
TORRE_X = (7, 19)           # las torres de la fachada (a cada lado)
# las alturas (dy)
H_LATERAL = 15              # lo ultimo del muro de las naves laterales (la cornisa en 16)
H_NAVE = 37                 # lo ultimo del claristorio (la cornisa en 38)
H_TORRE = 70                # lo ultimo de los muros de las torres (la cornisa en 71)
H_LINTERNA = H_NAVE + 35    # lo ultimo de la torre del crucero (sus ventanas, por encima de los caballetes de los tejados)

# las vidrieras de cada ventana (`elementos.colores_vidriera`)
V_NAVE = {"fondo": E.VID_AZUL, "orla": E.VID_ROJA, "medallon": E.VID_AMBAR, "centro": E.VID_ROJA}
V_ALTA = {"fondo": E.VID_ROJA, "orla": E.VID_AZUL, "medallon": E.VID_AMBAR, "centro": E.VID_VIOLETA}
V_TORRE = {"fondo": E.VID_AZUL, "orla": E.VID_AMBAR, "medallon": E.VID_ROJA, "centro": E.VID_VERDE}
V_GRANDE = {"fondo": E.VID_AZUL, "orla": E.VID_ROJA, "medallon": E.VID_AMBAR, "centro": E.VID_VERDE}

GIRO = {"north": "east", "east": "south", "south": "west", "west": "north", "up": "up", "down": "down"}
P = "sillar_puerto"


def girar_props(props):
    """Las propiedades de un bloque puesto en medidas de la catedral, en las del mundo (girado un cuarto de vuelta)."""
    out = dict(props)
    if "facing" in out:
        out["facing"] = GIRO[out["facing"]]
    if "axis" in out:
        out["axis"] = {"x": "z", "z": "x"}.get(out["axis"], out["axis"])
    return out


# ---------------------------------------------------------------------------------------------------- piezas propias
def aguja(a0_vox, alto_filas, pendiente=8, hueca=True):
    """Una aguja de pizarra azul (una piramide de cuatro caras) tallada: de `a0_vox` voxeles de medio lado abajo, que se cierra
    un voxel cada `pendiente` (cada 8 filas, un bloque: las piezas se repiten cada 8 filas, y una aguja mas pequena son las
    mismas piezas que lo de arriba de la grande), con las aristas de piedra labrada, una cardina en cada arista cada 8 filas,
    hueca por dentro. Lienzo de (2 a0 / 16) x alto x (2 a0 / 16), con el centro en medio."""
    n = int(math.ceil(2 * a0_vox / T.R))
    L = T.Lienzo(n, alto_filas, n, fondo=0)
    Xg, Yg, Zg = L.rejilla()
    c = n * T.R / 2.0
    ax, az = np.abs(Xg - c), np.abs(Zg - c)
    A = a0_vox - Yg / pendiente
    fuera = np.maximum(ax, az)
    cara = (fuera < A) & (A > 0)
    if hueca:
        cara &= fuera >= A - 10
    L.v[cara] = E.PIZARRA
    # las aristas: donde las dos caras se juntan (|x| y |z| cerca de A)
    arista = cara & (np.minimum(ax, az) > A - 4.5)
    L.v[arista] = E.LISA
    # las cardinas: un bulto en cada arista cada 8 filas (en el mismo sitio de cada periodo)
    for yy in np.arange(8.0, alto_filas * T.R - 12, 8 * T.R / 2):
        aa = a0_vox - yy / pendiente
        if aa < 8:
            continue
        for sx_ in (-1, 1):
            for sz_ in (-1, 1):
                px, pz = c + sx_ * (aa - 1.0), c + sz_ * (aa - 1.0)
                m = ((Xg - px) ** 2 + ((Yg - yy) / 1.4) ** 2 + (Zg - pz) ** 2) <= 3.2 ** 2
                L.v[m] = E.LISA
    return L


def remate_oro(alto=3):
    """El remate de oro de una aguja (una celda de ancho, `alto` de alto): la bola, el cuello y la cruz de brazos con flor de
    lis."""
    L = T.Lienzo(1, alto, 1, fondo=0)
    Xg, Yg, Zg = L.rejilla()
    v = L.v
    c = 8.0
    v[((Xg - c) ** 2 + (Yg - 9) ** 2 + (Zg - c) ** 2) <= 4.2 ** 2] = E.ORO
    v[(np.abs(Xg - c) < 1.6) & (np.abs(Zg - c) < 1.6) & (Yg >= 9) & (Yg < alto * T.R - 4)] = E.ORO
    yc = alto * T.R - 14
    brazo = ((np.abs(Xg - c) < 6.5) & (np.abs(Zg - c) < 1.4) | (np.abs(Zg - c) < 6.5) & (np.abs(Xg - c) < 1.4))
    v[brazo & (np.abs(Yg - yc) < 1.5)] = E.ORO
    for dx_, dz_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        v[((Xg - c - dx_ * 7) ** 2 + (Yg - yc) ** 2 + (Zg - c - dz_ * 7) ** 2) <= 2.0 ** 2] = E.ORO
    v[((Xg - c) ** 2 + (Yg - (alto * T.R - 3)) ** 2 + (Zg - c) ** 2) <= 2.2 ** 2] = E.ORO
    return L


def lucarna(ancho=3, alto=4):
    """Una lucarna de la aguja (mirando al norte): un gablete de piedra labrada con su hueco apuntado (abierto) y el tejadillo
    de pizarra detras, que sale de la cara de la aguja. Lienzo ancho x alto x 3."""
    L = T.Lienzo(ancho, alto, 3, fondo=T.GUARDA)
    Xg, Yg, Zg = L.rejilla()
    W = ancho * T.R
    c = W / 2.0
    tope = (c - np.abs(Xg - c)) * 1.6 + 20
    muro = (Yg < tope) & (Zg >= 2) & (Zg < 8) & (np.abs(Xg - c) < c - 1)
    L.v[muro] = E.LISA
    hueco = T.arco_apuntado(Xg[:, :, 0] - (c - 10), Yg[:, :, 0], 0, 20, 4) & (Yg[:, :, 0] >= 4)
    for z in range(2, 8):
        L.v[:, :, z][hueco & (L.v[:, :, z] == E.LISA)] = 0
    # el tejadillo de dos aguas que va hacia atras hasta la cara de la aguja
    tej = (Yg < tope + 2) & (Yg >= tope - 3) & (Zg >= 8) & (np.abs(Xg - c) < c)
    L.v[tej] = E.PIZARRA
    # el remate del gablete
    L.v[((Xg - c) ** 2 + (Yg - (c * 1.6 + 22)) ** 2 + (Zg - 5) ** 2) <= 2.6 ** 2] = E.LISA
    return L


def pulpito():
    """El pulpito (2 x 3 x 2 celdas, mirando al norte): el pie de piedra labrada, el vaso ochavado con arquillos ciegos y la
    barandilla, y el tornavoz de madera dorada encima."""
    L = T.Lienzo(2, 4, 2, fondo=0)
    Xg, Yg, Zg = L.rejilla()
    c = 16.0
    ax, az = np.abs(Xg - c), np.abs(Zg - c)
    ocho = lambda r: (ax < r) & (az < r) & (ax + az < r * 1.42)  # noqa: E731
    v = L.v
    v[ocho(6) & (Yg < 22)] = E.LISA
    v[ocho(9) & (Yg < 3)] = E.LISA
    v[ocho(13) & (Yg >= 22) & (Yg < 26)] = E.LISA
    vaso = ocho(13) & ~ocho(11) & (Yg >= 26) & (Yg < 42)
    v[vaso] = E.LISA
    v[ocho(14) & ~ocho(11) & (Yg >= 42) & (Yg < 44)] = E.ORO
    # el tornavoz: un tejadillo ochavado dorado sostenido por un poste
    v[(ax < 1.5) & (Zg > 27) & (Zg < 31) & (Yg >= 26) & (Yg < 58)] = E.ORO
    v[ocho(15) & (Yg >= 56) & (Yg < 58)] = E.ORO
    piramide = ocho(14 - (Yg - 58) * 1.2) & (Yg >= 58) & (Yg < 64)
    v[piramide] = E.ORO
    return L


# ---------------------------------------------------------------------------------------------------- la catedral
class CatedralPuerto:
    def __init__(self, t):
        self.t = t
        self.o = Obra("puerto_catedral", XF - 96, F - 14, ZC - 36, 112, 136, 73)
        self.fam = T.Familia("talla_puerto")
        self.m = T.MundoVox(self.o, self.fam)
        self.rng = np.random.default_rng(2032)
        self._cortes = {}

    # ------------------------------------------------------------------------------------------- medidas
    def W(self, dx, dy, dz):
        """Lo de la catedral en el mundo."""
        return XF - dz, F + dy, ZC + dx

    def cima(self, dx, dz):
        x, _, z = self.W(dx, 0, dz)
        return int(self.t.y[x - self.t.x0, z - self.t.z0])

    def b(self, dx, dy, dz, bloque, **props):
        x, y, z = self.W(dx, dy, dz)
        self.m.bloque(x, y, z, bloque, **girar_props(props))

    def lleno(self, dx0, dy0, dz0, dx1, dy1, dz1, b, **props):
        x0, y0, z0 = self.W(dx0, dy0, dz0)
        x1, y1, z1 = self.W(dx1, dy1, dz1)
        self.m.caja(x0, y0, z0, x1, y1, z1, b, **girar_props(props))

    def aire(self, dx0, dy0, dz0, dx1, dy1, dz1):
        self.lleno(dx0, dy0, dz0, dx1, dy1, dz1, "minecraft:air")

    def piedra(self, dx, dy, dz):
        """La piedra de un muro: el sillar de la ciudad; abajo, en el lado del norte, algo de musgo."""
        r = self.rng.random()
        if dy < 3 and dx < 0 and r < 0.3 - dy * 0.08:
            return "sillar_puerto_musgoso"
        return P

    def muro(self, dx0, dy0, dz0, dx1, dy1, dz1):
        for dx in range(min(dx0, dx1), max(dx0, dx1) + 1):
            for dy in range(min(dy0, dy1), max(dy0, dy1) + 1):
                for dz in range(min(dz0, dz1), max(dz0, dz1) + 1):
                    self.b(dx, dy, dz, self.piedra(dx, dy, dz))

    def corte(self, clave, hacer):
        if clave not in self._cortes:
            self._cortes[clave] = hacer()
        return self._cortes[clave]

    def libre(self, dx0, dy0, dz0, L, cara="north"):
        """Un lienzo girado hacia `cara` (en medidas de la catedral) con su esquina de abajo (ya girado) en dx0, dy0, dz0."""
        v = L.v if isinstance(L, T.Lienzo) else L
        W_, H_, D_ = (s // T.R for s in v.shape)
        ex, ez = (W_, D_) if cara in ("north", "south") else (D_, W_)
        self.m.pieza(L, (XF - (dz0 + ez - 1), F + dy0, ZC + dx0), GIRO[cara])

    def en_muro(self, L, cara, fuera, desde, dy0, delante=1):
        """Un lienzo en un muro que mira hacia `cara` (como en `catedral.py`): `fuera` la dx (este, oeste) o la dz (norte, sur)
        de la cara de fuera del muro, `desde` lo primero a lo largo del muro, `dy0` la fila de abajo y `delante` cuantas
        celdas quedan fuera del muro."""
        v = L.v if isinstance(L, T.Lienzo) else L
        W_, H_, D_ = (s // T.R for s in v.shape)
        if cara == "east":
            self.libre(fuera + delante - D_ + 1, dy0, desde, L, cara)
        elif cara == "west":
            self.libre(fuera - delante, dy0, desde, L, cara)
        elif cara == "north":
            self.libre(desde, dy0, fuera - delante, L, cara)
        else:
            self.libre(desde, dy0, fuera + delante - D_ + 1, L, cara)

    # ------------------------------------------------------------------------------------------- la planta
    def huella(self):
        """Las columnas de la catedral (dx, dz): las torres, la nave con sus contrafuertes, el crucero y la cabecera."""
        out = set()
        for dz in range(-1, TORRES[1] + 1):
            for dx in range(-TORRE_X[1] - 1, TORRE_X[1] + 2):
                out.add((dx, dz))
        for dz in range(TORRES[1] + 1, CABECERA[1] + 2):
            for dx in range(-CONTRA[1], CONTRA[1] + 1):
                out.add((dx, dz))
        for dz in range(CRUCERO[0] - 3, CRUCERO[1] + 4):
            for dx in range(-BRAZO - 1, BRAZO + 2):
                out.add((dx, dz))
        return out

    def hacer(self):
        self.cimientos()
        self.cuerpo()
        self.ventanas()
        self.contrafuertes()
        self.crucero()
        self.cabecera()
        self.torres()
        self.fachada()
        self.linterna()
        self.remates()
        self.tejados()
        self.bovedas()
        self.mobiliario()
        self.campanarios()
        self.atrio()
        n = self.m.volcar()
        self.puertas()
        print("tallas puestas:", n, "piezas distintas:", len(self.fam.piezas), "ajenos:", self.m.ajenos)
        self.o.unir()
        return self.o

    # ------------------------------------------------------------------------------------------- cimientos y cuerpo
    def cimientos(self):
        """Los cimientos (de sillar, del terreno al suelo) y el enlosado: el ajedrezado de marmol en la nave y el coro, losas
        en las naves laterales, las torres y los brazos, y el mosaico en el crucero (azul con una rosa roja)."""
        zc = (CRUCERO[0] + CRUCERO[1]) // 2
        for (dx, dz) in self.huella():
            y0 = self.cima(dx, dz)
            for dy in range(y0 + 1 - F, -1):
                self.b(dx, dy, dz, P)
            if abs(dx) <= NAVE_X and (2 <= dz <= NAVE[1] or CORO[0] <= dz <= CORO[1]):
                suelo = "suelo_ajedrez"
            elif abs(dx) <= NAVE_X and CRUCERO[0] <= dz <= CRUCERO[1]:
                r = math.hypot(dx, dz - zc)
                suelo = "mosaico_rojo" if (r < 1.6 or 4.4 <= r < 5.4) else "mosaico_azul"
            else:
                suelo = "losas_puerto"
            self.b(dx, -1, dz, suelo)

    def cuerpo(self):
        """Los muros: el de las naves laterales, el de la arcada y el claristorio (con los huecos de la arcada y el triforio),
        el techo de las naves laterales y lo de dentro, aire."""
        largo = CABECERA[1]
        self.aire(-MURO_X[1], 0, TORRES[1] - 1, MURO_X[1], H_NAVE + 22, largo)
        self.aire(-BRAZO, 0, CRUCERO[0] - 2, BRAZO, H_NAVE + 22, CRUCERO[1] + 2)
        for s in (-1, 1):
            for (a, b) in (NAVE, CORO):
                self.muro(s * MURO_X[0], 0, a, s * MURO_X[1], H_LATERAL, b)
                self.muro(s * ARCADA[0], 0, a, s * ARCADA[1], H_NAVE, b)
                self.lleno(s * LATERAL[0], H_LATERAL, a, s * LATERAL[1], H_LATERAL, b, P)
        # los huecos de la arcada: un arco apuntado de 5 en cada tramo, de dos de grueso
        arcada = self.corte("arcada", lambda: E.ventana(5, 11, grosor=2, luces=1, alfeizar=0, frente=0,
                                                         perfil=lambda zz, g: 2 + abs(zz - 15.5) * 0.12 if 4 < zz < 28 else 5))
        # el triforio: tres lancetas ciegas por tramo, por la cara de la nave, encima de la arcada
        lanceta = self.corte("triforio", lambda: C.solo_talla(E.ventana(1, 4, grosor=1, luces=1, alfeizar=3, frente=0,
                                                                        perfil=lambda zz, g: 0 if zz < 6 else -99)))
        for s, cara in ((-1, "west"), (1, "east")):
            for (a, b), tramos in ((NAVE, NAVE_TRAMOS), (CORO, CORO_TRAMOS)):
                for t in range(tramos):
                    z0 = a + TRAMO * t
                    self.en_muro(arcada, cara, s * ARCADA[1], z0, -1, delante=0)
                    for k in (0, 2, 4):
                        self.en_muro(lanceta, "east" if s < 0 else "west", s * ARCADA[0], z0 + k, H_LATERAL + 1, delante=0)

    def ventanas(self):
        """Las ventanas de las naves laterales y del claristorio (una por tramo, de dos luces, con vidrieras)."""
        baja = self.corte(("v3", 9), lambda: E.ventana(3, 9, grosor=2, luces=2, vidrio=V_NAVE))
        alta = self.corte(("v3a", 10), lambda: E.ventana(3, 10, grosor=2, luces=2, vidrio=V_ALTA))
        for s, cara in ((-1, "west"), (1, "east")):
            for (a, b), tramos in ((NAVE, NAVE_TRAMOS), (CORO, CORO_TRAMOS)):
                for t in range(tramos):
                    z0 = a + TRAMO * t
                    self.en_muro(baja, cara, s * MURO_X[1], z0 + 1, 2)
                    self.en_muro(alta, cara, s * ARCADA[1], z0 + 1, H_LATERAL + 9)

    def contrafuertes(self):
        """Los contrafuertes entre los tramos, con su pinaculo y un arbotante que sube al claristorio por encima del tejado de
        la nave lateral."""
        alto_cf = H_LATERAL + 16
        cf = self.corte("contrafuerte", lambda: E.contrafuerte(alto_cf, fondo=3, ancho=2, retallos=((7, 2.5), (15, 2)),
                                                                impostas=(6,)))
        pin = self.corte("pin_contra", lambda: E.pinaculo(1, fuste=1.4, aguja=2.8, base=0))
        arbo = self.corte("arbotante", lambda: C.arbotante(largo=10, alto=11))
        bordes = [NAVE[0] + TRAMO * t - 1 for t in range(1, NAVE_TRAMOS)] + \
                 [CORO[0] + TRAMO * t - 1 for t in range(1, CORO_TRAMOS)] + [CORO[1]]
        for s, cara in ((-1, "west"), (1, "east")):
            for z0 in bordes:
                self.en_muro(cf, cara, s * MURO_X[1], z0, 0, delante=3)
                for k in range(2):
                    self.libre(s * (MURO_X[1] + 2), alto_cf, z0 + k, pin)
                largo_a = arbo.v.shape[2] // T.R
                if cara == "east":
                    self.libre(ARCADA[1] + 1, H_LATERAL + 9, z0, arbo, "west")
                else:
                    self.libre(-(ARCADA[1] + 1) - largo_a + 1, H_LATERAL + 9, z0, arbo, "east")

    # ------------------------------------------------------------------------------------------- el crucero y la cabecera
    def crucero(self):
        """Los brazos del crucero: muros de dos; los testeros de tres con la portada, el roseton de vidrieras y el hastial;
        ventanas altas en los muros de los brazos, torrecillas en las esquinas y cornisas."""
        za, zb = CRUCERO[0] - 2, CRUCERO[1] + 2
        zc = (za + zb) // 2
        ros = self.corte("roseton_c", lambda: E.roseton(9, grosor=2, marco=1, vidrio=True))
        pl = self.corte("portada_l", lambda: C.portada(3, 8))
        vb = self.corte(("v3a", 10), lambda: E.ventana(3, 10, grosor=2, luces=2, vidrio=V_ALTA))
        hast = self.corte(("hastial", zb - za + 1), lambda: E.hastial(zb - za + 1, pendiente=2.0, grosor=2))
        esq = self.corte("torre_esquina_b", lambda: C.torrecilla(3, H_NAVE + 5, bandas=(H_LATERAL + 1, H_NAVE - 1)))
        cor = self.corte("corona", lambda: C.corona(3))
        cp = self.corte("cornisa", lambda: E.cornisa_parapeto())
        for s in (-1, 1):
            xa, xb = sorted((s * (MURO_X[1] + 1), s * (BRAZO - 2)))
            self.muro(xa, 0, za, xb, H_NAVE, za + 1)
            self.muro(xa, 0, zb - 1, xb, H_NAVE, zb)
            # (y por encima de la nave lateral, hasta el claristorio: si no, entre el tejado de la nave lateral y el del brazo
            # quedaba un hueco por el que se veia lo de dentro de los tejados)
            xl = sorted((s * LATERAL[0], s * MURO_X[1]))
            self.muro(xl[0], H_LATERAL + 1, za, xl[1], H_NAVE, za + 1)
            self.muro(xl[0], H_LATERAL + 1, zb - 1, xl[1], H_NAVE, zb)
            xt = sorted((s * (BRAZO - 1), s * BRAZO))
            self.muro(xt[0], 0, za, xt[1], H_NAVE, zb)
            cara = "east" if s > 0 else "west"
            cx = s * ((MURO_X[1] + 1 + BRAZO - 2) // 2)
            for cara_m, fuera in (("north", za), ("south", zb)):
                self.en_muro(vb, cara_m, fuera, cx - 2, H_LATERAL + 9)
            # el testero: la portada (de 3), encima el roseton (9 de diametro: lienzo de 11) y el hastial
            self.en_muro(pl, cara, s * BRAZO, zc - 2, -1, delante=1)
            self.en_muro(ros, cara, s * BRAZO, zc - 5, H_NAVE - 16, delante=1)
            self.en_muro(hast, cara, s * BRAZO, za, H_NAVE + 1, delante=1)
            xe = BRAZO - 1 if s > 0 else -BRAZO - 1
            for ze in (za - 1, zb - 1):
                self.libre(xe, 0, ze, esq)
                self.libre(xe, H_NAVE + 5, ze, cor)
            for dx in range(xa, xb + 1):
                self.en_muro(cp, "north", za, dx, H_NAVE + 1, delante=1)
                self.en_muro(cp, "south", zb, dx, H_NAVE + 1, delante=1)

    def cabecera(self):
        """La cabecera plana (al oeste): el muro de tres con la gran ventana de tres luces (9 x 24) en medio, una ventana en
        cada nave lateral, el hastial y las torrecillas de las esquinas."""
        z1 = CABECERA[1]
        self.muro(-MURO_X[1], 0, z1 - 2, MURO_X[1], H_LATERAL, z1)
        self.muro(-ARCADA[1], H_LATERAL + 1, z1 - 2, ARCADA[1], H_NAVE, z1)
        gran = self.corte("gran_ventana", lambda: E.ventana(9, 25, grosor=3, luces=3, vidrio=V_GRANDE))
        self.en_muro(gran, "south", z1, -5, 4, delante=1)
        hast = self.corte(("hastial", 2 * ARCADA[1] + 1), lambda: E.hastial(2 * ARCADA[1] + 1, pendiente=2.0, grosor=2))
        self.en_muro(hast, "south", z1, -ARCADA[1], H_NAVE + 1, delante=1)
        tor = self.corte("torrecilla", lambda: C.torrecilla(3, H_NAVE + 8, bandas=(H_LATERAL + 1, H_NAVE + 1)))
        cor = self.corte("corona", lambda: C.corona(3))
        esq = self.corte("torre_esquina", lambda: C.torrecilla(3, H_LATERAL + 9, bandas=(H_LATERAL + 1,)))
        for s in (-1, 1):
            dx0 = ARCADA[0] if s > 0 else -ARCADA[1] - 1
            self.libre(dx0, 0, z1 - 1, tor)
            self.libre(dx0, H_NAVE + 8, z1 - 1, cor)
            dx1 = CONTRA[0] if s > 0 else -CONTRA[1]
            self.libre(dx1, 0, z1 - 1, esq)
            self.libre(dx1, H_LATERAL + 9, z1 - 1, cor)
        cp = self.corte("cornisa", lambda: E.cornisa_parapeto())
        for dx in list(range(-MURO_X[1], -ARCADA[1] - 2)) + list(range(ARCADA[1] + 3, MURO_X[1] + 1)):
            self.en_muro(cp, "south", z1, dx, H_LATERAL + 1, delante=1)

    # ------------------------------------------------------------------------------------------- las torres y la fachada
    def torres(self):
        """Las dos torres de la fachada (13 x 13): los muros de dos, las torrecillas de las esquinas, los suelos de madera, la
        portada del lado en el frente y los huecos a la nave y a la nave lateral; las ventanas altas con vidrieras, el
        campanario abierto (una ventana alta de traceria en cada cara), el cuerpo de lancetas, la cornisa con su parapeto, las
        coronas de las torrecillas y la aguja de pizarra con sus lucarnas y el remate de oro."""
        pl = self.corte("portada_l", lambda: C.portada(3, 8))
        v_alta = self.corte(("vt", 14), lambda: E.ventana(3, 14, grosor=2, luces=2, vidrio=V_TORRE))
        v_camp = self.corte(("vc", 14), lambda: E.ventana(3, 14, grosor=2, luces=2))
        v_lanc = self.corte(("vl", 7), lambda: E.ventana(1, 7, grosor=2, luces=1))
        tor = self.corte("torrecilla_t", lambda: C.torrecilla(3, H_TORRE + 1, bandas=(H_LATERAL + 1, H_NAVE + 1, 56)))
        cor = self.corte("corona", lambda: C.corona(3))
        cp = self.corte("cornisa", lambda: E.cornisa_parapeto())
        im = self.corte("imposta", lambda: E.imposta())
        ag = self.corte("aguja", lambda: aguja(88, 46))
        luc = self.corte("lucarna", lambda: lucarna(3, 4))
        rem = self.corte("remate_oro", lambda: remate_oro(3))
        for s in (-1, 1):
            xa, xb = sorted((s * TORRE_X[0], s * TORRE_X[1]))
            za, zb = TORRES
            cx = s * 13
            # los muros (dos de grueso) y lo de dentro
            self.aire(xa + 2, 0, za + 2, xb - 2, H_TORRE, zb - 2)
            self.muro(xa, 0, za, xb, H_TORRE, za + 1)
            self.muro(xa, 0, zb - 1, xb, H_TORRE, zb)
            self.muro(xa, 0, za, xa + 1, H_TORRE, zb)
            self.muro(xb - 1, 0, za, xb, H_TORRE, zb)
            # los suelos de madera de cada cuerpo; la escalera de mano en el rincon de fuera y de atras (hace el hueco)
            for dy in (H_LATERAL, H_NAVE, 56):
                self.lleno(xa + 2, dy, za + 2, xb - 2, dy, zb - 2, "madera_negra")
            xe = s * (TORRE_X[1] - 2)
            for dy in range(0, 57):
                self.b(xe, dy, zb - 2, "escalera_mano_roble", facing="west" if s > 0 else "east")
            # el arco a la nave (en el muro de dentro) y el de la nave lateral (en el de atras)
            arco_t = self.corte("arcada", lambda: E.ventana(5, 11, grosor=2, luces=1, alfeizar=0, frente=0,
                                                             perfil=lambda zz, g: 2 + abs(zz - 15.5) * 0.12 if 4 < zz < 28 else 5))
            self.en_muro(arco_t, "west" if s > 0 else "east", s * TORRE_X[0], 3, -1, delante=0)
            arco_l = self.corte("arco_lateral", lambda: E.ventana(5, 9, grosor=2, luces=1, alfeizar=0, frente=0,
                                                                   perfil=lambda zz, g: 2 + abs(zz - 15.5) * 0.12 if 4 < zz < 28 else 5))
            self.en_muro(arco_l, "south", zb, 8 if s > 0 else -14, -1, delante=0)
            # la portada del lado, en el frente
            self.en_muro(pl, "north", za, cx - 2, -1, delante=1)
            # las ventanas altas (segundo cuerpo): en el frente y en la cara de fuera
            self.en_muro(v_alta, "north", za, cx - 2, H_LATERAL + 3)
            cara_f = "east" if s > 0 else "west"
            self.en_muro(v_alta, cara_f, s * TORRE_X[1], (za + zb) // 2 - 2, H_LATERAL + 3)
            # el campanario: una ventana alta de traceria (sin vidrio) en cada cara
            yc = H_NAVE + 2
            self.en_muro(v_camp, "north", za, cx - 2, yc)
            self.en_muro(v_camp, "south", zb, cx - 2, yc)
            self.en_muro(v_camp, cara_f, s * TORRE_X[1], (za + zb) // 2 - 2, yc)
            self.en_muro(v_camp, "west" if s > 0 else "east", s * TORRE_X[0], (za + zb) // 2 - 2, yc)
            # el cuerpo de arriba: tres lancetas abiertas en cada cara
            yl = 58
            for k in (-3, 0, 3):
                self.en_muro(v_lanc, "north", za, cx + k - 1, yl)
                self.en_muro(v_lanc, "south", zb, cx + k - 1, yl)
                self.en_muro(v_lanc, cara_f, s * TORRE_X[1], (za + zb) // 2 + k - 1, yl)
                self.en_muro(v_lanc, "west" if s > 0 else "east", s * TORRE_X[0], (za + zb) // 2 + k - 1, yl)
            # impostas entre los cuerpos (en el frente y la cara de fuera)
            for dy in (H_LATERAL + 1, H_NAVE + 1, 56):
                for dx in range(xa + 2, xb - 1):
                    self.en_muro(im, "north", za, dx, dy, delante=1)
                for dz in range(za + 2, zb - 1):
                    self.en_muro(im, cara_f, s * TORRE_X[1], dz, dy, delante=1)
            # las torrecillas de las esquinas (tres: la de dentro de atras queda en el tejado) y sus coronas
            dentro_x = TORRE_X[0] if s > 0 else -TORRE_X[0] - 2
            fuera_x = TORRE_X[1] - 1 if s > 0 else -TORRE_X[1] - 1
            esquinas = [(dentro_x, za - 1), (fuera_x, za - 1), (fuera_x, zb - 1)]
            for (ex, ez) in esquinas:
                self.libre(ex, 0, ez, tor)
                self.libre(ex, H_TORRE + 1, ez, cor)
            # la cornisa con su parapeto, en las cuatro caras, entre las torrecillas
            for dx in range(xa + 2, xb - 1):
                self.en_muro(cp, "north", za, dx, H_TORRE + 1, delante=1)
                self.en_muro(cp, "south", zb, dx, H_TORRE + 1, delante=1)
            for dz in range(za + 2, zb - 1):
                self.en_muro(cp, "east", xb, dz, H_TORRE + 1, delante=1)
                self.en_muro(cp, "west", xa, dz, H_TORRE + 1, delante=1)
            # la azotea y la aguja (de 11 de lado, en medio)
            self.lleno(xa + 1, H_TORRE + 1, za + 1, xb - 1, H_TORRE + 1, zb - 1, "losas_puerto")
            n = ag.v.shape[0] // T.R
            self.libre(cx - n // 2, H_TORRE + 2, (za + zb) // 2 - n // 2, ag)
            # las lucarnas, en las cuatro caras de la aguja (al pie)
            a = n // 2
            for cara_l, (lx, lz) in (("north", (cx - 1, (za + zb) // 2 - a - 1)), ("south", (cx - 1, (za + zb) // 2 + a - 1)),
                                      ("east", (cx + a - 1, (za + zb) // 2 - 1)), ("west", (cx - a - 1, (za + zb) // 2 - 1))):
                self.libre(lx, H_TORRE + 3, lz, luc, cara_l)
            self.libre(cx, H_TORRE + 2 + 44, (za + zb) // 2, rem)

    def fachada(self):
        """La fachada entre las torres: el muro, la portada mayor (5 de hueco, arquivoltas y gablete), las impostas, la
        galeria de cinco estatuas en sus hornacinas, el roseton de vidrieras (11 de diametro) y el hastial con su floron."""
        self.muro(-NAVE_X, 0, 0, NAVE_X, H_NAVE, 1)
        pc = self.corte("portada", lambda: C.portada(5, 10))
        self.en_muro(pc, "north", 0, -3, -1, delante=1)
        # el parteluz con su estatua, delante de las puertas
        self.libre(0, 0, 0, self.corte("estatua_orante", lambda: C.estatua("orante")), "north")
        im = self.corte("imposta", lambda: E.imposta())
        for dx in range(-NAVE_X, NAVE_X + 1):
            self.en_muro(im, "north", 0, dx, 19, delante=1)
            self.en_muro(im, "north", 0, dx, 24, delante=1)
        arq = self.corte("hornacina", lambda: C.hornacina())
        figuras = [self.corte("estatua_orante", lambda: C.estatua("orante")),
                   self.corte("estatua_doliente", lambda: C.estatua("doliente"))]
        for k, dx in enumerate((-4, -2, 0, 2, 4)):
            self.aire(dx, 20, 0, dx, 22, 0)
            self.libre(dx, 23, 0, arq)
            self.libre(dx, 20, 0, figuras[k % 2], "north")
        ros = self.corte("roseton", lambda: E.roseton(11, grosor=2, marco=1, vidrio=True))
        self.en_muro(ros, "north", 0, -6, 25, delante=1)
        hast = self.corte(("hastial", 2 * NAVE_X + 1), lambda: E.hastial(2 * NAVE_X + 1, pendiente=2.0, grosor=2))
        self.en_muro(hast, "north", 0, -NAVE_X, H_NAVE + 1, delante=1)
        fl = self.corte("floron", lambda: E.pinaculo(1, fuste=0.5, aguja=1.6, remate=0.8))
        self.libre(0, H_NAVE + 14, -1, fl)
        # los arquillos ciegos del hastial (suben con la cuesta)
        for dx, alto in ((-4, 2), (-2, 5), (0, 9), (2, 5), (4, 2)):
            ln = self.corte(("lanceta", alto), lambda alto=alto: C.solo_talla(E.ventana(
                1, alto, grosor=1, luces=1, alfeizar=4, frente=0, perfil=lambda zz, g: 0 if zz < 5 else -99)))
            self.en_muro(ln, "north", 0, dx - 1, H_NAVE + 1, delante=0)

    def linterna(self):
        """La torre del crucero: una linterna de 17 x 17 encima del crucero, hueca (la luz de sus vidrieras cae en el crucero),
        con dos ventanas en cada cara, la cornisa con su parapeto, torrecillas en las esquinas y la aguja (las mismas piezas
        que lo de arriba de las de la fachada) con su remate de oro."""
        za, zb = CRUCERO[0] - 2, CRUCERO[1] + 2
        xa, xb = -ARCADA[1], ARCADA[1]
        y0 = H_NAVE + 1
        self.muro(xa, y0, za, xb, H_LINTERNA, za + 1)
        self.muro(xa, y0, zb - 1, xb, H_LINTERNA, zb)
        self.muro(xa, y0, za, xa + 1, H_LINTERNA, zb)
        self.muro(xb - 1, y0, za, xb, H_LINTERNA, zb)
        vt = self.corte(("vt", 14), lambda: E.ventana(3, 14, grosor=2, luces=2, vidrio=V_TORRE))
        zm = (za + zb) // 2
        yv = H_LINTERNA - 15
        for d0 in (-6, 2):
            self.en_muro(vt, "north", za, d0, yv)
            self.en_muro(vt, "south", zb, d0, yv)
            self.en_muro(vt, "east", xb, zm + d0, yv)
            self.en_muro(vt, "west", xa, zm + d0, yv)
        im = self.corte("imposta", lambda: E.imposta())
        for d in range(xa + 2, xb - 1):
            self.en_muro(im, "north", za, d, yv - 2, delante=1)
            self.en_muro(im, "south", zb, d, yv - 2, delante=1)
        for d in range(za + 2, zb - 1):
            self.en_muro(im, "east", xb, d, yv - 2, delante=1)
            self.en_muro(im, "west", xa, d, yv - 2, delante=1)
        cp = self.corte("cornisa", lambda: E.cornisa_parapeto())
        for d in range(xa + 2, xb - 1):
            self.en_muro(cp, "north", za, d, H_LINTERNA + 1, delante=1)
            self.en_muro(cp, "south", zb, d, H_LINTERNA + 1, delante=1)
        for d in range(za + 2, zb - 1):
            self.en_muro(cp, "east", xb, d, H_LINTERNA + 1, delante=1)
            self.en_muro(cp, "west", xa, d, H_LINTERNA + 1, delante=1)
        esq = self.corte("torre_esquina_t", lambda: C.torrecilla(3, H_LINTERNA - H_NAVE + 1, bandas=(17,)))
        cor = self.corte("corona", lambda: C.corona(3))
        for ex in (xa - 1, xb - 1):
            for ez in (za - 1, zb - 1):
                self.libre(ex, H_NAVE + 1, ez, esq)
                self.libre(ex, H_LINTERNA + 2, ez, cor)
        # el techo de la linterna (de madera, con su azotea) y la aguja de encima
        self.lleno(xa + 2, H_LINTERNA, za + 2, xb - 2, H_LINTERNA, zb - 2, "madera_negra")
        self.lleno(xa + 1, H_LINTERNA + 1, za + 1, xb - 1, H_LINTERNA + 1, zb - 1, "losas_puerto")
        ag = self.corte("aguja_l", lambda: aguja(72, 37))
        n = ag.v.shape[0] // T.R
        self.libre(-(n // 2), H_LINTERNA + 2, zm - n // 2, ag)
        self.libre(0, H_LINTERNA + 2 + 36, zm, self.corte("remate_oro", lambda: remate_oro(3)))

    def remates(self):
        """Las cornisas con su parapeto en lo alto de los muros de las naves laterales y del claristorio."""
        cp = self.corte("cornisa", lambda: E.cornisa_parapeto())
        for s, cara in ((-1, "west"), (1, "east")):
            for (a, b) in (NAVE, CORO):
                for z in range(a, b + 1):
                    if CRUCERO[0] - 2 <= z <= CRUCERO[1] + 2:
                        continue
                    self.en_muro(cp, cara, s * MURO_X[1], z, H_LATERAL + 1, delante=1)
                    self.en_muro(cp, cara, s * ARCADA[1], z, H_NAVE + 1, delante=1)

    def tejados(self):
        """Los tejados de pizarra azul: el de la nave y el coro (2:1, de cara a cara del claristorio), el del crucero y los de
        una agua de las naves laterales."""
        ancho = 2 * ARCADA[1] + 1
        tj = self.corte("tejado", lambda: E.tejado(ancho, pendiente=2.0, grosor=1.0, largo=1))

        def entre_torres():
            L = E.tejado(ancho, pendiente=2.0, grosor=1.0, largo=1)
            L.v[:2 * T.R] = T.GUARDA
            L.v[-2 * T.R:] = T.GUARDA
            return L
        tjt = self.corte("tejado_t", entre_torres)
        for z in list(range(TORRES[0] + 2, CRUCERO[0] - 2)) + list(range(CRUCERO[1] + 3, CABECERA[1] - 1)):
            self.libre(-ARCADA[1], H_NAVE + 1, z, tjt if z <= TORRES[1] else tj)
        tc = self.corte("tejado_c", lambda: E.tejado(CRUCERO[1] - CRUCERO[0] + 5, pendiente=2.0, grosor=1.0, largo=1))
        for x in list(range(-BRAZO + 1, -ARCADA[1])) + list(range(ARCADA[1] + 1, BRAZO)):
            self.libre(x, H_NAVE + 1, CRUCERO[0] - 2, tc, "east")
        tl = self.corte("tejado_l", lambda: E.tejado_una_agua(LATERAL[1] - LATERAL[0] + 3, 5.0, grosor=1.0, largo=1))
        w = LATERAL[1] - LATERAL[0] + 3
        for (a, b) in (NAVE, CORO):
            for z in range(a, b + 1):
                if CRUCERO[0] - 2 <= z <= CRUCERO[1] + 2:
                    continue
                self.libre(ARCADA[1] + 1, H_LATERAL + 1, z, tl, "south")
                self.libre(-ARCADA[1] - w, H_LATERAL + 1, z, tl, "north")

    def bovedas(self):
        """Las bovedas de la nave, del coro y de los brazos del crucero (canon apuntado de 13 de luz y 10 de flecha) con un arco
        fajon en cada pilar y el espinazo, y los baquetones que suben por los pilares."""
        y0 = H_NAVE - 1
        lisa = self.corte("boveda", lambda: E.boveda(2 * NAVE_X + 1, 10))
        fajon_s = self.corte("boveda_fajon_s", lambda: E.boveda(2 * NAVE_X + 1, 10, nervio="sur"))
        fajon_n = self.corte("boveda_fajon_n", lambda: E.boveda(2 * NAVE_X + 1, 10, nervio="norte"))
        pilares = set()
        for (a, b), tramos in ((NAVE, NAVE_TRAMOS), (CORO, CORO_TRAMOS)):
            for t in range(tramos + 1):
                pilares.add(a + TRAMO * t - 1)
        for (a, b) in ((TORRES[0] + 2, NAVE[1]), CORO):
            for z in range(a, b + 1):
                self.libre(-NAVE_X, y0, z, fajon_s if z in pilares else fajon_n if z - 1 in pilares else lisa)
        for x in list(range(-BRAZO + 2, -NAVE_X - 1)) + list(range(NAVE_X + 2, BRAZO - 1)):
            self.libre(x, y0, CRUCERO[0], lisa, "east")
        bq = self.corte("baqueton", lambda: E.baqueton(H_NAVE - 1))
        for z in sorted(pilares):
            if not (NAVE[0] <= z <= CORO[1]) or CRUCERO[0] - 2 <= z <= CRUCERO[1] + 2:
                continue
            self.libre(-NAVE_X, 0, z, bq, "east")
            self.libre(NAVE_X, 0, z, bq, "west")

    # ------------------------------------------------------------------------------------------- lo de dentro
    def mobiliario(self):
        """La pila del agua bendita junto a las puertas, bancos a los dos lados del pasillo (de cara al altar), la alfombra
        roja, aranas doradas colgadas de las claves, tapices en las naves laterales, apliques dorados en los pilares, el
        pulpito, las capillas de los brazos del crucero (altar, velas, tapiz, candelabros), el presbiterio con sus gradas, el
        altar dorado, candelabros, el trono, el atril y el incensario colgado."""
        rng = np.random.default_rng(77)
        for dx in (-3, 3):
            self.b(dx, 0, 3, "pila_agua")
        for dz in range(TORRES[0] + 2, CORO[0] + 6):
            self.b(0, 0, dz, "alfombra_roja")
        for dz in range(NAVE[0] + 2, NAVE[1] - 6, 2):
            for dx in list(range(-NAVE_X + 1, -1)) + list(range(2, NAVE_X)):
                self.b(dx, 0, dz, "banco_roble", facing="north")
        # aranas doradas colgadas de la clave de la boveda (una por tramo)
        for (a, b), tramos in ((NAVE, NAVE_TRAMOS), (CORO, CORO_TRAMOS)):
            for t in range(tramos):
                dz = a + TRAMO * t + 3
                for dy in range(24, H_NAVE + 9):
                    self.b(0, dy, dz, "cadena_oro", axis="y")
                self.b(0, 23, dz, "arana_oro")
        # tapices y apliques dorados
        for (a, b), tramos in ((NAVE, NAVE_TRAMOS), (CORO, CORO_TRAMOS)):
            for t in range(tramos):
                z0 = a + TRAMO * t
                for s, mira in ((-1, "east"), (1, "west")):
                    if t % 2 == 1 and t < tramos:
                        for dz in (z0 - 1, z0):
                            for dy in range(4, 10):
                                self.b(s * LATERAL[1], dy, dz, "tapiz_azul" if s < 0 else "tapiz_rojo", facing=mira)
                    if t > 0:
                        self.b(s * NAVE_X, 7, z0, "aplique_oro", facing=mira)
        # el pulpito, junto al pilar del norte del ultimo tramo de la nave
        self.libre(-NAVE_X + 1, 0, NAVE[1] - 4, self.corte("pulpito", pulpito), "east")
        # las capillas de los brazos del crucero
        zc = (CRUCERO[0] + CRUCERO[1]) // 2
        for s_, mira in ((-1, "east"), (1, "west")):
            x = s_ * (BRAZO - 3)
            self.b(x, 0, zc, "altar_piedra", facing=mira)
            for dz in (-2, 2):
                self.b(x, 0, zc + dz, "vela_blanca", velas="3")
            for dz in (-4, 4):
                self.b(x, 0, zc + dz, "candelabro_oro", facing=mira)
            self.b(x - s_ * 2, 0, zc - 6, "banco_roble", facing=mira)
            self.b(x - s_ * 2, 0, zc + 6, "banco_roble", facing=mira)
        # una arana grande en la linterna
        for dy in range(26, H_LINTERNA):
            self.b(0, dy, zc, "cadena_oro", axis="y")
        self.b(0, 25, zc, "arana_oro")
        # el presbiterio: tres gradas de piedra labrada, el altar dorado, candelabros, el trono, el atril y el incensario
        z_alt = CORO[1] - 3
        for g in range(3):
            dz0 = CORO[0] + 8 + g
            for dz in range(dz0, CABECERA[0]):
                for dx in range(-NAVE_X, NAVE_X + 1):
                    if dz == dz0:
                        self.b(dx, g, dz, "sillar_puerto_liso_escalera", facing="south", half="bottom", shape="straight")
                    else:
                        self.b(dx, g, dz, "sillar_puerto_liso")
        for dz in range(CORO[0] + 11, CABECERA[0]):
            self.b(0, 3, dz, "alfombra_roja")
        self.b(0, 3, z_alt, "altar_oro", facing="north")
        for dx in (-2, 2):
            self.b(dx, 3, z_alt, "candelabro_oro", facing="north")
        for dx in (-5, 5):
            self.b(dx, 3, z_alt - 2, "candelabro_oro", facing="north")
        self.b(0, 3, z_alt + 2, "trono_oro", facing="north")
        self.b(3, 3, z_alt - 4, "atril", facing="north")
        for dy in range(10, H_NAVE + 9):
            self.b(0, dy, z_alt - 3, "cadena_oro", axis="y")
        self.b(0, 9, z_alt - 3, "incensario")
        # la sillería del coro: bancos a los lados, de cara al pasillo
        for dz in range(CORO[0] + 1, CORO[0] + 8):
            self.b(-NAVE_X + 1, 0, dz, "banco_roble", facing="east")
            self.b(NAVE_X - 1, 0, dz, "banco_roble", facing="west")
        # (velas en el altar mayor y estandartes de la ciudad a los lados de la gran ventana)
        for dx in (-NAVE_X, NAVE_X):
            self.b(dx, 15, CABECERA[0] - 1, "estandarte_puerto", facing="north")
        _ = rng

    def campanarios(self):
        """Las campanas de bronce de los campanarios (dos por torre) colgadas de un yugo de vigas."""
        cmp_ = self.corte("campana", lambda: C.campana_talla())
        for s in (-1, 1):
            cx = s * 13
            for dx in range(cx - 4, cx + 5):
                self.b(dx, H_NAVE + 13, 4, "viga_negra", axis="x")
                self.b(dx, H_NAVE + 13, 8, "viga_negra", axis="x")
            for (x0, z0) in ((cx - 4, 2), (cx + 2, 6)):
                self.libre(x0, H_NAVE + 8, z0, cmp_)

    def atrio(self):
        """El atrio delante de la fachada: el enlosado a la altura del suelo y la escalinata que baja a la plaza (de lado a lado
        de la fachada), con un pretil en los lados."""
        for dx in range(-TORRE_X[1] - 1, TORRE_X[1] + 2):
            for k in range(1, 9):
                dz = -1 - k
                y0 = self.cima(dx, dz)
                # (parte 12c) el primer peldano con lo alto a la altura del atrio (antes uno mas abajo: al bajar se caia un
                # bloque y al subir habia que saltar)
                yt = -k
                if F + yt <= y0:
                    # (ya en la plaza: el enlosado a su altura)
                    break
                for dy in range(y0 + 1 - F, yt):
                    self.b(dx, dy, dz, P)
                self.b(dx, yt, dz, "sillar_puerto_escalera", facing="south", half="bottom", shape="straight")
            self.b(dx, -1, -1, "losas_puerto")
        for s in (-1, 1):
            dx = s * (TORRE_X[1] + 2)
            for k in range(0, 5):
                dz = -1 - k
                y0 = self.cima(dx, dz)
                if F - 1 - k <= y0:
                    break
                for dy in range(y0 + 1 - F, -k):
                    self.b(dx, dy, dz, P)
                self.b(dx, -k, dz, "sillar_puerto_muro")

    def puertas(self):
        """Las puertas de madera oscura tallada de las portadas (`puerta_iglesia`, desde la parte 11i; despues de volcar las
        tallas: van en el hueco, en la celda de dentro del muro) con el timpano de piedra labrada encima: la mayor, de dos hojas
        a cada lado del parteluz; las de las torres y las de los testeros del crucero, de una hoja en medio con la piedra a
        los lados."""
        for dx, bis in ((-2, "left"), (-1, "right"), (1, "left"), (2, "right")):
            for dy, mitad in ((0, "lower"), (1, "upper")):
                self.b(dx, dy, 1, "puerta_iglesia", facing="north", half=mitad, hinge=bis, open="false", powered="false")
        for dy in range(0, 2):
            self.b(0, dy, 1, "sillar_puerto_liso")
        self.lleno(-2, 2, 1, 2, 10, 1, "sillar_puerto_liso")
        for s in (-1, 1):
            cx = s * 13
            for dy, mitad in ((0, "lower"), (1, "upper")):
                self.b(cx, dy, 1, "puerta_iglesia", facing="north", half=mitad, hinge="left", open="false",
                       powered="false")
                self.b(cx - 1, dy, 1, "sillar_puerto_liso")
                self.b(cx + 1, dy, 1, "sillar_puerto_liso")
            self.lleno(cx - 1, 2, 1, cx + 1, 8, 1, "sillar_puerto_liso")
        zc = (CRUCERO[0] - 2 + CRUCERO[1] + 2) // 2
        for s in (-1, 1):
            x = s * (BRAZO - 1)
            cara = "east" if s > 0 else "west"
            for dy, mitad in ((0, "lower"), (1, "upper")):
                self.b(x, dy, zc, "puerta_iglesia", facing=cara, half=mitad, hinge="left", open="false", powered="false")
                self.b(x, dy, zc - 1, "sillar_puerto_liso")
                self.b(x, dy, zc + 1, "sillar_puerto_liso")
            self.lleno(x, 2, zc - 1, x, 8, zc + 1, "sillar_puerto_liso")


def main():
    args = sys.argv[1:]
    import time
    t0 = time.time()
    t = Terreno(TERRENO)
    c = CatedralPuerto(t)
    T.colocar.familias = {"talla_puerto": c.fam}
    o = c.hacer()
    print("bloques:", o.cuantos(), "estados:", len(o.paleta), "piezas:", len(c.fam.piezas), "%.1f s" % (time.time() - t0))
    if "--vistas" in args:
        from vista import Vista
        d = args[args.index("--vistas") + 1]
        os.makedirs(d, exist_ok=True)
        v = Vista(o, {"talla_puerto": c.fam})
        q = v.quads()
        print("caras:", len(q), "%.1f s" % (time.time() - t0))
        W = c.W
        vistas = {
            "1_plaza": (W(-30, 6, -70), W(0, 40, 20)),
            "2_tres_cuartos": (W(-90, 30, -60), W(0, 40, 40)),
            "3_lado": (W(-120, 40, 46), W(0, 30, 46)),
            "4_detras": (W(70, 50, 170), W(0, 40, 50)),
            "5_portada": (W(-6, 2, -16), W(0, 12, 0)),
            "6_nave": (W(0, 3, 6), W(0, 14, 80)),
            "7_arriba": (W(-60, 130, -40), W(0, 40, 45)),
            "8_crucero": (W(-20, 4, 61), W(10, 30, 61)),
        }
        solo = args[args.index("--solo") + 1].split(",") if "--solo" in args else None
        for nombre, (cam, mira) in vistas.items():
            if solo and nombre.split("_")[0] not in solo:
                continue
            v.dibujar(os.path.join(d, nombre + ".png"), cam=cam, mira=mira, quads=q, fov=60, ancho=1280, alto=720,
                      sol=(-0.45, 0.62, -0.62), niebla=600)
            print(nombre, "%.1f s" % (time.time() - t0))
    if "--guardar" in args:
        print(o.guardar())
        print(c.fam.guardar())
    return c


if __name__ == "__main__":
    main()
