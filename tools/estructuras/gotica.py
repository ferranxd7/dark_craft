"""Las casas goticas de la Ciudad Portuaria rehecha (parte 11c; el formulario de 40 del 2-12-2026, respuestas 10 a 23: "la
mitad de casas", "de 2-3 plantas con varias habitaciones", "goticas y sombrias, como Leyndell y Stormveil", "abandonadas y en
ruinas", "puertas de madera gruesa con herrajes, con su arco de piedra, dobles en las grandes", "ventanas pequenas
emplomadas y grandes con parteluz y arco, contraventanas bien puestas", "tejados lisos, con buhardillas, chimeneas,
torrecillas y chapiteles", "casas de familia, posadas, herrerias, tiendas, bibliotecas y mansiones", "por dentro abandonadas,
con polvo y telaranas", "nada por el suelo: lo normal apoyado en algun sitio", "escaleras de peldanos, sotanos y bodegas").

Lo que se busco (ver `PLAN.md`): las casas de las ciudades medievales del norte (York, Edimburgo, Flandes) y lo de Stormveil
(el gotico escoces: torrecillas en las esquinas, hastiales escalonados, tejados muy empinados de pizarra) y Leyndell (todo
viejo y gastado, piedra de varios tonos): la planta de dos o tres crujias desde la calle (la sala delante, la escalera de
tramos en medio contra una pared, la chimenea en la otra pared y la cocina o la trastienda detras), los pisos de arriba que
vuelan sobre la calle en las de entramado, las ventanas en hileras sobre la puerta, las buhardillas con su hastial sobre el
alero, las chimeneas altas y las torrecillas voladas en las esquinas de las grandes.

Coordenadas de cada casa (`Marco`): `a` a lo largo de la fachada (hacia la derecha de quien la mira desde la calle) y `v`
hacia dentro (0 la pared de la fachada); `y` la del mundo. La casa ocupa a de 0 a W-1 y v de 0 a F-1 (W y F pares: asi los
tejados tienen la cumbrera en la junta de dos columnas). `S`: el suelo de la planta baja (a ras de la calle).

    casa = Casa(obra, mundo_vox, ox, oz, "north", W=10, F=12, S=66, tipo="familia", rng=rng)
    casa.hacer()
"""
import math

import numpy as np

import talla as T

S2 = 2   # el tejado: 2 de alto por 1 de ancho
DIRS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
DIR_DE = {v: k for k, v in DIRS.items()}
OPUESTO = {"north": "south", "south": "north", "east": "west", "west": "east"}
CW = {"north": "east", "east": "south", "south": "west", "west": "north"}
R = T.R

# las piedras de los muros (varios tonos: respuesta 28), la labrada (esquinas, impostas, arcos), la del zocalo, el relleno de
# los hastiales bajo el tejado liso y las ranuras de la talla (`talla_casas`)
PIEDRAS = {
    "gris": dict(muro=(("carcava", 7), ("carcava_sucia", 3)), labrada="carcava_lisa",
                 zocalo="carcava_musgosa", relleno="carcava", r_muro=2, r_labrada=1, r_musgo=3),
    "clara": dict(muro=(("sillar_puerto", 6), ("sillar_puerto_musgoso", 2), ("sillar_puerto_liso", 1)),
                  labrada="sillar_puerto_liso", zocalo="sillar_puerto_musgoso", relleno="sillar", r_muro=5, r_labrada=4,
                  r_musgo=6),
    "oscura": dict(muro=(("sillar_oscuro", 8), ("sillar_umbrio", 2)), labrada="sillar_gris",
                   zocalo="carcava_musgosa", relleno="carcava", r_muro=7, r_labrada=10, r_musgo=3),
}
MADERAS = ("madera_roble", "madera_negra", "madera_gris")
ENTRAMADOS = ("entramado_puerto", "entramado_puerto_cruz", "entramado_puerto_diagonal", "entramado_puerto_poste",
              "entramado_puerto_contra", "entramado_puerto_travesano")

# los cuartos de cada planta (el de delante del tabique y el de detras) segun el tipo de casa (respuestas 12 y 19: "de 2-3
# plantas con varias habitaciones"; "casas de familia, posadas y tabernas, herrerias, tiendas, bibliotecas y mansiones")
CUARTOS = {
    "familia": (("sala", "cocina"), ("dormitorio", "dormitorio_pobre"), ("estudio", "almacen")),
    "posada": (("taberna", "cocina"), ("cuarto_posada", "cuarto_posada"), ("cuarto_posada", "almacen")),
    "herreria": (("forja", "almacen"), ("dormitorio", "cocina"), ("dormitorio_pobre", "almacen")),
    "tienda": (("tienda", "almacen"), ("dormitorio", "cocina"), ("estudio", "almacen")),
    "biblioteca": (("biblioteca", "estudio"), ("biblioteca", "biblioteca"), ("dormitorio", "estudio")),
    "mansion": (("salon", "cocina"), ("dormitorio_noble", "estudio"), ("biblioteca", "armeria")),
    "almacen": (("almacen", "almacen"), ("almacen", "dormitorio_pobre"), ("almacen", "almacen")),
}
# las direcciones de la casa (a, v) y la de enfrente; los dos lados de cada una (a lo largo de la pared)
LOCAL = {"fuera": (0, -1), "dentro": (0, 1), "izq": (-1, 0), "der": (1, 0)}
CONTRA = {"fuera": "dentro", "dentro": "fuera", "izq": "der", "der": "izq"}
LADOS_DE = {"fuera": ("izq", "der"), "dentro": ("izq", "der"), "izq": ("fuera", "dentro"), "der": ("fuera", "dentro")}
# la telarana del rincon: las dos paredes del rincon (en el mundo) -> su facing (el modelo, sin girar, en el rincon del
# suroeste)
RINCON = {frozenset(("west", "south")): "north", frozenset(("north", "west")): "east",
          frozenset(("north", "east")): "south", frozenset(("south", "east")): "west"}
# la madera de los muebles (mesa_, silla_, banco_, taburete_, alacena_, estanteria_) segun la de la casa
MUEBLE_DE = {"madera_roble": "roble", "madera_negra": "negra", "madera_gris": "negra"}
TAPICES = ("tapiz_rojo", "tapiz_azul", "tapiz_verde", "tapiz_negro", "tapiz_dorado")
# lo que no mira a ningun lado (sin `facing`)
SIN_FACING = ("mesa_", "taburete_", "estanteria_", "alfombra_")
SIN_FACING_IDS = {"caja", "caja_vieja", "caldero", "velas_derretidas", "arana", "arana_oro", "monedas", "caliz", "reloj_arena",
                  "polvo", "telarana_colgante", "barril", "barril_viejo", "lena", "fardo_paja", "libros"}


class Cuarto:
    """Un cuarto mientras se amuebla: sus celdas (a, v) del suelo, las que hay que dejar libres (la puerta, el paso, la
    escalera, la boca del hogar), las que ya tienen un mueble (por donde no se pasa) y hasta donde llega lo de cada una."""

    def __init__(self, k, tipo, celdas, res, y, techo):
        self.k, self.tipo = k, tipo
        self.celdas = set(celdas)
        self.res = set(res) & self.celdas
        self.ocup = set()
        self.alto = {}
        self.y, self.techo = y, techo
        self.pared = set()          # (celda, pared) con algo colgado (y las de al lado, para que no se junten)
        self.mesas = []


def _ruido3(x, y, z):
    """Un ruido suave de 0 a 1 (valor en una rejilla con interpolacion), para repartir los tonos de la piedra a manchas."""
    def h(i, j, k):
        n = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791)
        n = (n ^ (n >> 13)) * 1274126177
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - xi, y - yi, z - zi
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                out += w * h(xi + dx, yi + dy, zi + dz)
    # (la mezcla de 8 valores al azar queda cerca de 0,5: se estira)
    return min(1.0, max(0.0, 0.5 + (out - 0.5) * 2.2))


class Marco:
    """Las coordenadas de una casa: (a, v) -> (x, z) del mundo. `ox, oz`: el bloque de (0, 0) (la esquina de la fachada a la
    izquierda de quien la mira desde la calle); `cara`: hacia donde mira la fachada."""

    def __init__(self, ox, oz, cara):
        self.ox, self.oz, self.cara = ox, oz, cara
        fx, fz = DIRS[cara]
        self.ev = (-fx, -fz)                       # hacia dentro
        self.ea = (-self.ev[1], self.ev[0])        # a la derecha de quien mira hacia dentro

    def xz(self, a, v):
        return (self.ox + a * self.ea[0] + v * self.ev[0], self.oz + a * self.ea[1] + v * self.ev[1])

    def local(self, x, z):
        """Al reves (los bloques)."""
        dx, dz = x - self.ox, z - self.oz
        return (dx * self.ea[0] + dz * self.ea[1], dx * self.ev[0] + dz * self.ev[1])

    def local_punto(self, wx, wz):
        """Un punto (no un bloque) del mundo a (a, v) continuos: el centro del bloque (a, v) es (a + 0.5, v + 0.5)."""
        dx, dz = wx - (self.ox + 0.5), wz - (self.oz + 0.5)
        return (0.5 + dx * self.ea[0] + dz * self.ea[1], 0.5 + dx * self.ev[0] + dz * self.ev[1])

    def dir(self, d):
        """Una direccion de la casa ('fuera', 'dentro', 'der', 'izq') en el mundo."""
        if d == "fuera":
            return self.cara
        if d == "dentro":
            return OPUESTO[self.cara]
        if d == "der":
            return DIR_DE[self.ea]
        return OPUESTO[DIR_DE[self.ea]]


# ------------------------------------------------------------------------------------------------ los tejados lisos
def pieza_tejado(h):
    """De las alturas de las cuatro esquinas de una columna en el mundo ((x0,z0), (x1,z0), (x1,z1), (x0,z1)): (forma, facing,
    base) o None (llana)."""
    b = min(h)
    alto = [v > b + 1e-6 for v in h]
    n = sum(alto)
    if n == 2:
        if alto[1] and alto[2]:
            return ("recta", "east", b)
        if alto[2] and alto[3]:
            return ("recta", "south", b)
        if alto[3] and alto[0]:
            return ("recta", "west", b)
        if alto[0] and alto[1]:
            return ("recta", "north", b)
        return None
    if n == 1:
        return ("exterior", {2: "east", 3: "south", 0: "west", 1: "north"}[alto.index(True)], b)
    if n == 3:
        return ("interior", {0: "east", 1: "south", 2: "west", 3: "north"}[alto.index(False)], b)
    return None


class Tejado:
    """Un tejado de volumenes (en las coordenadas de la casa, continuas): cada uno (a0, v0, a1, v1, tipo) con tipo 'a' (la
    cumbrera a lo largo de a: los aleros en v0 y v1), 'v' (a lo largo de v) o 'cuatro' (a cuatro aguas). La altura en cada
    punto es el maximo de los volumenes que lo cubren (asi salen solas las limahoyas de las buhardillas)."""

    def __init__(self, marco, alero, s=S2):
        self.m = marco
        self.alero = alero     # la y de la celda de abajo de la columna del alero (la placa empieza abajo de esa celda)
        self.s = s
        self.vols = []

    def volumen(self, a0, v0, a1, v1, tipo):
        self.vols.append((a0, v0, a1, v1, tipo))

    def alto(self, pa, pv):
        h = -1e9
        for (a0, v0, a1, v1, tipo) in self.vols:
            if a0 - 1e-9 <= pa <= a1 + 1e-9 and v0 - 1e-9 <= pv <= v1 + 1e-9:
                if tipo == "a":
                    d = min(pv - v0, v1 - pv)
                elif tipo == "v":
                    d = min(pa - a0, a1 - pa)
                else:
                    d = min(pa - a0, a1 - pa, pv - v0, v1 - pv)
                h = max(h, self.s * d)
        return h

    def celdas(self):
        """Las columnas (a, v) del tejado."""
        out = set()
        for (a0, v0, a1, v1, _) in self.vols:
            for a in range(int(math.floor(a0)), int(math.ceil(a1))):
                for v in range(int(math.floor(v0)), int(math.ceil(v1))):
                    out.add((a, v))
        return out

    def pieza(self, a, v):
        """La pieza de la columna (a, v): (forma, facing, y de la base) o None."""
        x, z = self.m.xz(a, v)
        h = []
        for (dx, dz) in ((0, 0), (1, 0), (1, 1), (0, 1)):
            pa, pv = self.m.local_punto(x + dx, z + dz)
            h.append(self.alto(pa, pv))
        if min(h) < -1e8:
            return None
        p = pieza_tejado(h)
        if p is None:
            return None
        forma, facing, b = p
        return forma, facing, self.alero + int(round(b))

    def cima(self, a, v):
        """La y de lo mas alto de la placa en la columna (a, v) (para las chimeneas)."""
        x, z = self.m.xz(a, v)
        h = max(self.alto(*self.m.local_punto(x + dx, z + dz)) for dx in (0, 1) for dz in (0, 1))
        return self.alero + h


# ------------------------------------------------------------------------------------------------ la casa
class Casa:
    """Una casa gotica (ver el principio del fichero). `tipo`: familia, posada, herreria, tienda, biblioteca o mansion;
    `plantas`: 2 o 3 (con la baja); `tejado`: 'a' (cumbrera paralela a la fachada) o 'v' (hastial a la calle); `hastial`:
    'escalonado' (de piedra, por encima del tejado) o 'alero' (el tejado vuela por encima); `arriba`: 'piedra', 'entramado'
    o 'cal' (los pisos de arriba); `libres`: (izquierda, derecha, atras) si esos lados dan a la calle o a un patio (ventanas;
    si no, pared ciega contra la casa de al lado); `ruina`: 0 entera, 1 vieja (algo roto), 2 con el tejado hundido a trozos,
    3 hundida (sin tejado ni pisos de arriba); `suelo(x, z)`: la y de lo de arriba del terreno (para los cimientos)."""

    def __init__(self, o, mv, ox, oz, cara, W, F, S, tipo, rng, plantas=3, sotano=False, piedra="gris", arriba="piedra",
                 tejado="v", hastial="escalonado", pizarra="pizarra_negra", postigos="verde", puerta="puerta_herrada",
                 doble=False, libres=(False, False, True), torrecilla=None, buhardillas=0, ruina=0, suelo=None,
                 madera=None, voladizo=None, ajeno=None, reclamar=None):
        assert W % 2 == 0 and F % 2 == 0, (W, F)
        self.o, self.mv = o, mv
        self.m = Marco(ox, oz, cara)
        self.W, self.F, self.S = W, F, S
        self.tipo, self.r = tipo, rng
        self.n = plantas
        self.sotano = sotano
        self.pd = PIEDRAS[piedra]
        self.arriba = arriba
        self.tipo_tejado = tejado
        self.hastial = hastial
        self.pizarra = pizarra
        self.postigos = postigos
        self.puerta_b = puerta
        self.doble = doble
        self.libres = libres
        self.torrecilla = torrecilla
        self.n_buhardillas = buhardillas
        self.ruina = ruina
        self.suelo = suelo
        self.madera = madera or MADERAS[int(rng.integers(0, 2))]
        # (parte 12b) las columnas de fuera de la casa que son de otra (su solar o el alero que ya ha puesto otra): el tejado
        # no vuela sobre ellas; y lo que vuela de esta, se apunta (`reclamar`)
        self.ajeno = ajeno or (lambda x, z: False)
        self.reclamar = reclamar or (lambda x, z: None)
        self.semilla = float(rng.uniform(0, 1000))
        self.vol = (1 if arriba == "entramado" else 0) if voladizo is None else voladizo
        self.vf = -1 if self.vol else 0              # la fila de la fachada de arriba (con el voladizo, sale 1)
        # los pisos: la y de cada forjado (el suelo de cada planta) y el de arriba del todo (el del desvan)
        self.piso = [S]
        for k in range(1, plantas + 1):
            self.piso.append(self.piso[-1] + (6 if k == 1 else 5))
        self.cima_muro = self.piso[-1]                 # la ultima hilada de las paredes (el suelo del desvan)
        self.puestos = set()                           # (a, v, y): lo que ya tiene algo dentro (muebles, escalera...)
        self.ocupado = set()                           # (a, v) de la planta que no son cuarto (la escalera)
        self.huecos = {}                               # (lado, k) -> [columnas con ventana o puerta]
        self.salidas = []                              # las puertas a la calle (a, v, ancho)

    # ------------------------------------------------------------------ poner
    def xz(self, a, v):
        return self.m.xz(a, v)

    def pon(self, a, v, y, b, **props):
        if b in ("viga_negra", "viga_roble") and "axis" not in props:
            props["axis"] = "y"
        if "facing" in props and (b.startswith(SIN_FACING) or b in SIN_FACING_IDS):
            del props["facing"]
        x, z = self.m.xz(a, v)
        self.mv.bloque(x, y, z, b, **props)

    def que(self, a, v, y):
        x, z = self.m.xz(a, v)
        return self.o.que(x, y, z)

    def libre_en(self, a, v, y):
        return self.que(a, v, y) in ("minecraft:air", "#nada")

    def piedra(self, x=None, y=None, z=None):
        """La piedra del muro: si se da el sitio, a manchas (un ruido suave: trozos de varios bloques del mismo tono, como
        las piedras repuestas y lo que ha ennegrecido el tiempo); si no, al azar."""
        ps, ws = zip(*self.pd["muro"])
        w = np.array(ws, float)
        w = np.cumsum(w / w.sum())
        if x is None:
            u = self.r.random()
        else:
            u = _ruido3(x * 0.23 + self.semilla, y * 0.31, z * 0.23)
        for p, c in zip(ps, w):
            if u <= c:
                return p
        return ps[-1]

    def d(self, nombre):
        return self.m.dir(nombre)

    def pied(self, a, v, y):
        """La piedra del muro en (a, v, y), a manchas."""
        x, z = self.xz(a, v)
        return self.piedra(x, y, z)

    def lado_dir(self, lado):
        """La direccion hacia fuera de cada pared: 'frente', 'atras', 'izq', 'der'."""
        return {"frente": self.d("fuera"), "atras": self.d("dentro"), "izq": self.d("izq"), "der": self.d("der")}[lado]

    # ------------------------------------------------------------------ hacer
    def hacer(self):
        self.planificar()
        self.cimientos()
        self.muros()
        self.forjados()
        self.escalera()
        self.tabiques()
        self.chimenea()
        self.huecos_fachadas()
        self.hacer_tejado()
        if self.torrecilla:
            self.hacer_torrecilla()
        if self.sotano:
            self.bajada_sotano()
        self._llenos = self._llenos_pared()
        self.fachada()
        self.interiores()
        return self

    # ------------------------------------------------------------------ lo de fuera de la fachada
    def fachada(self):
        """Lo de fuera (respuesta 10: "mas cosas en las calles principales, mas verde"): el farol junto a la puerta; en las
        tiendas, posadas y herrerias el letrero, los toldos sobre las ventanas de abajo y el genero en la calle; jardineras
        bajo algunas ventanas de arriba; la glicinia en algunas casas y los estandartes de la ciudad en las mansiones."""
        r = self.r
        S, W = self.S, self.W
        ap, an = self.a_puerta, self.ancho_puerta
        fuera = self.d("fuera")
        llenos = self._llenos

        def pared(a, v, y):
            return self._id(a, v, y) in llenos

        # (las jambas del arco de la puerta son talla: el farol y el letrero, uno mas alla)
        lados = [a for a in (ap - 2, ap + an + 1) if 0 <= a < W]
        r.shuffle(lados)
        usados = set()
        if lados and r.random() < 0.75:
            a = lados[0]
            if self.libre_en(a, -1, S + 3) and pared(a, 0, S + 3):
                self.pon(a, -1, S + 3, "farol_pared", facing=fuera)
                usados.add(a)
        letrero = {"posada": "letrero_taberna", "herreria": "letrero_herreria",
                   "tienda": self._azar(("letrero_panaderia", "letrero_pescaderia"))}.get(self.tipo)
        if letrero:
            for a in lados:
                if a not in usados and self.libre_en(a, -1, S + 4) and pared(a, 0, S + 4):
                    self.pon(a, -1, S + 4, letrero, facing=fuera)
                    usados.add(a)
                    break
            ventanas = [a for a in self.huecos.get(("frente", 0), []) if a not in usados]
            color = self._azar(("rojo", "azul", "verde", "ocre"))
            for a in ventanas:
                if self.tipo == "tienda" and self.libre_en(a, -1, S + 4) and pared(a, 0, S + 4):
                    self.pon(a, -1, S + 4, f"toldo_pared_{color}", facing=fuera)
                if r.random() < 0.65 and self.libre_en(a, -1, S + 1):
                    g = self._azar({"tienda": ("barril", "caja", "cesta", "sacos", "caja_vieja"),
                                    "posada": ("barril", "barril", "barril_viejo", "banco_roble"),
                                    "herreria": ("barril", "fardo_paja", "yunque", "caja_vieja")}[self.tipo])
                    pr = {}
                    if g in ("barril", "barril_viejo", "fardo_paja"):
                        pr["axis"] = "y"
                    elif g not in ("caja", "caja_vieja"):
                        pr["facing"] = fuera
                    self.pon(a, -1, S + 1, g, **pr)
        # las jardineras bajo las ventanas pequenas de arriba (en la mitad de las casas que no estan muy rotas)
        if r.random() < 0.5 and self.ruina < 3:
            flor = self._azar(("jardinera_geranios", "jardinera_petunias"))
            for k in range(1, self.n):
                vf = -1 if self.vol else 0
                for a in self.huecos.get(("frente", k), []):
                    y = self.piso[k] + 2
                    if self._id(a, vf, y).startswith("ventana_rombos") and r.random() < 0.65 and \
                            self.libre_en(a, vf - 1, y):
                        self.pon(a, vf - 1, y, flor, facing=fuera)
        # la glicinia: la que trepa junto a la puerta y, bajo el voladizo, la que cuelga
        if r.random() < 0.14:
            pared_dir = self.d("dentro")
            for a in lados:
                if a not in usados and pared(a, 0, S + 1):
                    for y in range(S + 1, S + 4):
                        if self.libre_en(a, -1, y):
                            self.pon(a, -1, y, "glicinia_pared", **{pared_dir: "true"})
                    break
            if self.vol:
                for a in range(0, W):
                    if a in range(ap - 1, ap + an + 1):
                        continue
                    if r.random() < 0.7 and self.libre_en(a, -1, S + 5):
                        self.pon(a, -1, S + 5, "hojas_glicinia")
                        if r.random() < 0.6 and self.libre_en(a, -1, S + 4):
                            self.pon(a, -1, S + 4, "glicinia", punta="true")
        # los estandartes de la ciudad en las mansiones: entre las ventanas de la planta de arriba
        if self.tipo == "mansion" and self.n >= 2:
            k = self.n - 1
            vf = -1 if self.vol else 0
            cols = set(self.huecos.get(("frente", k), []))
            for a in range(1, W - 1):
                y = self.piso[k] + 3
                if a in cols or (a - 1) in cols and (a + 1) in cols:
                    pass
                if a not in cols and (a - 1 in cols or a + 1 in cols) and pared(a, vf, y) and pared(a, vf, y - 1) and \
                        self.libre_en(a, vf - 1, y) and self.libre_en(a, vf - 1, y - 1) and r.random() < 0.7:
                    self.pon(a, vf - 1, y, "estandarte_puerto", facing=fuera)

    # ------------------------------------------------------------------ el plan
    def planificar(self):
        r = self.r
        W, F = self.W, self.F
        # la escalera de tramos contra una pared del lado (2 de ancho, 4 de fondo) y su caja; la chimenea en la otra
        self.esc_izq = bool(r.random() < 0.5)
        self.a_esc = 1 if self.esc_izq else W - 3           # las dos tiras: a_esc y a_esc + 1
        self.a_caja = self.a_esc + 2 if self.esc_izq else self.a_esc - 1   # la pared de la caja, del lado del cuarto
        self.v_esc = max(2, min(F - 8, (F - 4) // 2 - 1))  # el primer peldano (el rellano de la planta delante)
        self.v_tab = self.v_esc + 4                         # el tabique entre los cuartos de delante y de detras
        self.a_hog = W - 2 if self.esc_izq else 1           # el hogar (pegado a la pared del otro lado)
        self.v_hog = max(2, min(self.v_tab - 2, (1 + self.v_tab - 1) // 2))
        for a in (self.a_esc, self.a_esc + 1):
            for v in range(self.v_esc, self.v_esc + 4):
                self.ocupado.add((a, v))
        # la puerta (o puertas) de la calle: en medio de lo que queda libre de la fachada
        ancho = 2 if self.doble else 1
        cands = [a for a in range(2, W - 1 - ancho) if abs(a + (ancho - 1) / 2 - (W - 1) / 2) <= W / 4]
        self.a_puerta = int(r.choice(cands)) if cands else (W - ancho) // 2
        self.ancho_puerta = ancho
        self.salidas.append((self.a_puerta, 0, ancho))
        # el paso en el tabique (lejos de la escalera y del hogar)
        lado_libre = [a for a in range(1, W - 1) if (a, self.v_esc) not in self.ocupado and a != self.a_caja
                      and abs(a - self.a_hog) > 1]
        self.a_paso = int(r.choice(lado_libre)) if lado_libre else W // 2

    # ------------------------------------------------------------------ los cimientos y el sotano
    def cimientos(self):
        """Los cimientos de piedra hasta el terreno (si esta mas bajo) y, si tiene sotano, el sotano (bodega) debajo."""
        W, F, S = self.W, self.F, self.S
        abajo = S - (5 if self.sotano else 1)
        for a in range(0, W):
            for v in range(0, F):
                x, z = self.xz(a, v)
                fondo = self.suelo(x, z) if self.suelo else S - 1
                for y in range(min(fondo, abajo) - (1 if self.sotano else 0), S):
                    self.mv.bloque(x, y, z, self.piedra(x, y, z))
        if self.sotano:
            # la bodega: de S-4 a S-1 por dentro (el suelo de losas a S-5), bajo los cuartos
            for a in range(1, W - 1):
                for v in range(1, F - 1):
                    self.pon(a, v, S - 5, "enlosado")
                    for y in range(S - 4, S):
                        self.pon(a, v, y, "minecraft:air")
            # las bovedas: arcos de piedra labrada cada 3 (de pared a pared, a lo ancho)
            for v in range(2, F - 2, 3):
                for a in range(1, W - 1):
                    self.pon(a, v, S - 1, self.pd["labrada"])

    # ------------------------------------------------------------------ las paredes
    def es_ventana_fila(self, k):
        return True

    def muros(self):
        """Las cuatro paredes de cada planta: la baja de piedra (con el zocalo y las esquinas de labrada); las de arriba de
        piedra, de entramado o de cal (sobre una imposta); las de entramado, voladas sobre la calle."""
        r = self.r
        W, F = self.W, self.F
        for k in range(self.n):
            y0 = self.piso[k] + (1 if k else 0)
            y1 = self.piso[k + 1]
            for y in range(y0, y1 + 1):
                for a in range(0, W):
                    for v in range(0, F):
                        borde = a in (0, W - 1) or v in (0, F - 1)
                        if not borde:
                            if y > self.piso[k]:
                                self.pon(a, v, y, "minecraft:air")
                            continue
                        esquina = a in (0, W - 1) and v in (0, F - 1)
                        b = self.material_muro(k, a, v, y, esquina)
                        self.pon(a, v, y, b)
            # el vuelo (los pisos de entramado sobre la calle): la fachada sale 1 y debajo, las cabezas de las vigas
            if k >= 1 and self.vol:
                for y in range(y0, y1 + 1):
                    for a in range(0, W):
                        self.pon(a, -1, y, self.material_muro(k, a, -1, y, a in (0, W - 1)))
                        self.pon(a, 0, y, "minecraft:air" if 0 < a < W - 1 else self.material_muro(k, a, 0, y, False))
                for a in range(0, W):
                    self.pon(a, -1, self.piso[k], f"{self.madera}_losa", type="top")
                    if a % 2 == 0:
                        self.pon(a, -1, self.piso[k] - 1, f"{self.madera}_escalera", facing=self.d("dentro"), half="top",
                                 shape="straight", waterlogged="false")

    def material_muro(self, k, a, v, y, esquina):
        r = self.r
        x, z = self.xz(a, v)
        if k == 0 or self.arriba == "piedra":
            if esquina and (y - self.S) % 2 == 0:
                return self.pd["labrada"]
            if y <= self.S + 1 and k == 0:
                return self.pd["zocalo"] if r.random() < 0.6 else self.piedra(x, y, z)
            return self.piedra(x, y, z)
        if self.arriba == "cal":
            if esquina:
                return self.pd["labrada"] if (y - self.S) % 2 == 0 else self.piedra(x, y, z)
            return "enlucido_puerto" if _ruido3(x * 0.3, y * 0.3, z * 0.3) < 0.9 else self.piedra(x, y, z)
        # entramado: postes en las esquinas y en las juntas; dentro, la figura
        if esquina:
            return "viga_negra"
        y_rel = y - self.piso[k]
        if y_rel == self.piso[k + 1] - self.piso[k]:
            return "entramado_puerto_travesano"
        return ENTRAMADOS[int(r.integers(0, len(ENTRAMADOS)))]

    # ------------------------------------------------------------------ los forjados (suelos y techos)
    def forjados(self):
        """El suelo de cada planta: tablas con una viga cada tres (se ven desde abajo); la planta baja de losas o tablas; y
        las impostas de piedra labrada por fuera entre planta y planta (en las de piedra)."""
        W, F = self.W, self.F
        for k in range(self.n + 1):
            y = self.piso[k]
            for a in range(1, W - 1):
                for v in range(1, F - 1):
                    if k == 0:
                        b = "enlosado" if self.tipo in ("posada", "herreria", "tienda") else self.madera
                        self.pon(a, v, y, b)
                        continue
                    viga = (v % 3 == 1)
                    if viga:
                        self.pon(a, v, y, "viga_negra" if self.madera != "madera_roble" else "viga_roble",
                                 axis="x" if DIRS[self.d("der")][0] else "z")
                    else:
                        self.pon(a, v, y, self.madera)
            if k >= 1 and self.vol:
                # (parte 12b) con el voladizo, la fila de la fachada de abajo (v = 0) es parte de los cuartos de arriba: su
                # suelo (en la primera planta lo es la ultima hilada de la pared de abajo)
                for a in range(1, W - 1):
                    if self.libre_en(a, 0, y):
                        self.pon(a, 0, y, self.madera)
            # la imposta: entre planta y planta, una hilada de piedra labrada en las paredes de piedra
            if 1 <= k <= self.n and self.arriba == "piedra":
                for a in range(0, W):
                    for v in range(0, F):
                        if a in (0, W - 1) or v in (0, F - 1):
                            self.pon(a, v, y, self.pd["labrada"])

    # ------------------------------------------------------------------ la escalera
    def escalera(self):
        """La escalera de tramos (de ida y vuelta) en su caja contra la pared: de cada planta a la siguiente, un tramo de ida
        por la tira de la pared (con su zanca de tablas debajo), el rellano de en medio al fondo y el de vuelta por la otra
        tira, que llega al suelo de la planta de arriba junto al rellano de delante (v_esc - 1). En cada forjado se abre lo
        que haria falta para no darse con la cabeza (un jugador mide 1,8) y la caja se cierra con tablas por el lado del cuarto
        y por el fondo (el tabique)."""
        W = self.W
        A = self.a_esc if self.esc_izq else self.a_esc + 1      # la tira de ida (contra la pared)
        B = self.a_esc + 1 if self.esc_izq else self.a_esc      # la de vuelta
        v0 = self.v_esc
        dentro, fuera = self.d("dentro"), self.d("fuera")
        esc = f"{self.madera}_escalera"
        for k in range(self.n):
            p0, p1 = self.piso[k], self.piso[k + 1]
            R_ = p1 - p0
            r1 = (R_ + 1) // 2
            r2 = R_ - r1
            yr = p0 + r1
            # el aire de la caja en esta planta
            for a in (A, B):
                for v in range(v0, v0 + r1 + 1):
                    for y in range(p0 + 1, p1):
                        self.pon(a, v, y, "minecraft:air")
            # el tramo de ida (peldanos hacia dentro, con la zanca maciza debajo)
            for i in range(r1):
                y = p0 + 1 + i
                for yy in range(p0 + 1, y):
                    self.pon(A, v0 + i, yy, self.madera)
                self.pon(A, v0 + i, y, esc, facing=dentro, half="bottom", shape="straight", waterlogged="false")
            # el rellano de en medio, al fondo de las dos tiras
            for a in (A, B):
                for yy in range(p0 + 1, yr):
                    self.pon(a, v0 + r1, yy, self.madera)
                self.pon(a, v0 + r1, yr, self.madera)
            # el tramo de vuelta (peldanos hacia fuera); el ultimo, a la altura del forjado de arriba
            vuelta = []
            for i in range(r2):
                y = yr + 1 + i
                v = v0 + r1 - 1 - i
                self.pon(B, v, y, esc, facing=fuera, half="bottom", shape="straight", waterlogged="false")
                vuelta.append((v, y))
            # el hueco del forjado de arriba: donde la cabeza de quien sube daria con el
            abrir = set()
            for i in range(r1):
                if p0 + 3.8 + i > p1:
                    abrir.add((A, v0 + i))
            if yr + 2.8 > p1:
                abrir.add((A, v0 + r1))
                abrir.add((B, v0 + r1))
            for i, (v, y) in enumerate(vuelta):
                if y < p1 and yr + 3.8 + i > p1:
                    abrir.add((B, v))
            for (a, v) in abrir:
                self.pon(a, v, p1, "minecraft:air")
            # la caja: la pared del lado del cuarto y la del fondo (tablas), hasta el forjado de arriba
            for y in range(p0 + 1, p1 + 1):
                if 0 < self.a_caja < W - 1:
                    for v in range(v0, v0 + r1 + 1):
                        self.pon(self.a_caja, v, y, self.madera)
                for a in (A, B, self.a_caja):
                    if 0 < a < W - 1:
                        self.pon(a, v0 + r1 + 1, y, self.madera)
            for (a, v) in [(A, v0 + i) for i in range(r1)] + [(B, v) for (v, _) in vuelta] + [(A, v0 + r1), (B, v0 + r1)]:
                for y in range(p0 + 1, p1 + 1):
                    self.puestos.add((a, v, y))
        self.A_esc, self.B_esc = A, B

    # ------------------------------------------------------------------ los tabiques
    def tabiques(self):
        """El tabique entre los cuartos de delante y los de detras (de tablas o de entramado), con su paso; en las casas
        anchas, otro entre los dos cuartos de delante del piso de arriba."""
        W, F = self.W, self.F
        vt = self.v_tab
        if vt >= F - 2:
            return
        for k in range(self.n):
            p0, p1 = self.piso[k], self.piso[k + 1]
            for a in range(1, W - 1):
                if (a, vt) in self.ocupado:
                    continue
                for y in range(p0 + 1, p1 + 1):
                    self.pon(a, vt, y, self.madera if k > 0 or self.tipo != "posada" else self.pd["labrada"])
            # el paso (dos de alto) con su dintel
            ap = self.a_paso
            for y in (p0 + 1, p0 + 2):
                self.pon(ap, vt, y, "minecraft:air")
            if self.r.random() < 0.55:
                puerta = f"{self.madera}_puerta" if self.madera != "madera_gris" else "madera_negra_puerta"
                self.r.random()         # (parte 12c: las puertas, cerradas: se abren al tocarlas; antes, el 60 % abiertas)
                abierta = "false"
                self.pon(ap, vt, p0 + 1, puerta, facing=self.d("dentro"), half="lower", hinge="left", open=abierta,
                         powered="false")
                self.pon(ap, vt, p0 + 2, puerta, facing=self.d("dentro"), half="upper", hinge="left", open=abierta,
                         powered="false")
            for v in (vt - 1, vt + 1):
                for y in (p0 + 1, p0 + 2):
                    self.puestos.add((ap, v, y))

    # ------------------------------------------------------------------ la chimenea
    def chimenea(self):
        """El hogar en la pared del otro lado de la escalera, en cada planta (el de la baja, grande): el pecho de piedra que
        sale 1, la boca con su campana y el suelo de ceniza; el canon sube por todas las plantas y sale por el tejado."""
        a, vh = self.a_hog, self.v_hog
        lado = -1 if a == 1 else 1     # hacia la pared de fuera
        hacia = self.d("der") if lado < 0 else self.d("izq")   # hacia donde mira la boca (al cuarto)
        self.chimeneas = [(a, vh)]
        for k in range(self.n):
            p0, p1 = self.piso[k], self.piso[k + 1]
            # la boca: dos de alto en la planta baja (tres en las grandes), uno y medio arriba
            alto = 3 if k == 0 and self.tipo in ("posada", "mansion", "herreria") else 2
            for v in (vh - 1, vh, vh + 1):
                for y in range(p0 + 1, p1 + 1):
                    jamba = v != vh and y <= p0 + alto
                    self.pon(a, v, y, self.pd["labrada"] if jamba else self.pied(a, v, y))
                    self.puestos.add((a, v, y))
            for y in range(p0 + 1, p0 + 1 + alto):
                self.pon(a, vh, y, "minecraft:air")
            self.pon(a, vh, p0, "ceniza")
            # la campana: una cornisa de labrada encima de la boca, mirando al cuarto
            self.pon(a, vh, p0 + 1 + alto, f"{self.pd['labrada']}_cornisa", facing=hacia)
            if k == 0 and self.tipo in ("posada", "mansion", "herreria"):
                for v in (vh - 1, vh + 1):
                    self.pon(a, v, p0 + 1 + alto, f"{self.pd['labrada']}_cornisa", facing=hacia)
            self.hogares = getattr(self, "hogares", []) + [(k, a, vh, hacia)]

    # ------------------------------------------------------------------ las puertas y las ventanas
    def huecos_fachadas(self):
        """Las puertas a la calle (con su arco de piedra tallada) y las ventanas de cada planta en hileras sobre la puerta:
        en la baja, altas con parteluz; arriba, emplomadas pequenas (con contraventanas si a los lados hay pared) o altas en
        las grandes; nunca junto a la puerta (respuesta 16 y la captura de antes: un postigo junto a la puerta parecia otra
        hoja)."""
        W, F = self.W, self.F
        ap, an = self.a_puerta, self.ancho_puerta
        self.puerta_calle(ap, an)
        cols = self.columnas_fachada(W, ap, an)
        for k in range(self.n):
            self.ventanas_fila("frente", k, cols if k > 0 else [c for c in cols if c < ap - 1 or c > ap + an])
        if self.libres[2]:
            for k in range(self.n):
                self.ventanas_fila("atras", k, self.columnas_fachada(W, None, 0))
        for i, lado in enumerate(("izq", "der")):
            if self.libres[i]:
                for k in range(self.n):
                    self.ventanas_fila(lado, k, [v for v in range(2, F - 2, 3) if abs(v - self.v_hog) > 1
                                                 and not self.v_esc <= v <= self.v_esc + 4])

    @staticmethod
    def columnas_fachada(W, ap, an):
        """Las columnas con ventana, simetricas: en la mitad de la izquierda de lo de dentro de las esquinas, una si y una no
        desde la esquina, y lo mismo en la otra mitad, a espejo (con W 8, 1 3 4 6; con 10, 1 3 6 8; con 12, 1 3 5 6 8 10).
        Sobre una puerta doble, las dos columnas de encima."""
        izq = [a for a in range(1, W // 2, 2)]
        out = sorted(set(izq + [W - 1 - a for a in izq]))
        if ap is not None and an == 2:
            out = sorted(set([c for c in out if c < ap - 1 or c > ap + 2] + [ap, ap + 1]))
        return out

    def lado_pared(self, lado, i):
        """(a, v) de la columna i de la pared de un lado y la v (o a) de la cara de fuera."""
        W, F = self.W, self.F
        if lado == "frente":
            return (i, 0)
        if lado == "atras":
            return (W - 1 - i, F - 1)
        if lado == "izq":
            return (0, F - 1 - i)
        return (W - 1, i)

    def ventanas_fila(self, lado, k, cols):
        W = self.W
        p0, p1 = self.piso[k], self.piso[k + 1]
        hacia = self.lado_dir(lado)
        alta = k <= 1 or self.tipo in ("mansion", "biblioteca")
        vf = -1 if (lado == "frente" and k >= 1 and self.vol) else None
        pc = set(cols)
        for i in cols:
            a, v = self.lado_pared(lado, i)
            if vf is not None:
                v = vf
            if (a, v) in self.ocupado:
                continue
            solas = all(i + d not in pc for d in (-2, -1, 1, 2))
            if alta:
                ya = p0 + 2
                self.pon(a, v, ya, "ventana_alta_abajo", facing=hacia, encendida="false")
                self.pon(a, v, ya + 1, "ventana_alta_arriba", facing=hacia, encendida="false")
                for y in (ya, ya + 1):
                    self.puestos.add((a, v, y))
            else:
                b = "ventana_rombos" + (f"_{self.postigos}" if self.postigos and solas else "")
                y = p0 + 2
                self.pon(a, v, y, b, facing=hacia, encendida="false")
                self.puestos.add((a, v, y))
        self.huecos[(lado, k)] = cols

    def puerta_calle(self, ap, an):
        """La puerta de la calle (una hoja o dos) con su arco de piedra tallada alrededor: las jambas con un baqueton que
        sale de la fachada, el arco apuntado con su moldura y el timpano metido; y el escalon de la entrada."""
        S = self.S
        hacia = self.d("fuera")
        for i in range(an):
            bis = "left" if (an == 1 or i == 0) else "right"
            if an == 2:
                bis = "left" if i == 0 else "right"
            self.pon(ap + i, 0, S + 1, self.puerta_b, facing=self.d("dentro"), half="lower", hinge=bis, open="false",
                     powered="false")
            self.pon(ap + i, 0, S + 2, self.puerta_b, facing=self.d("dentro"), half="upper", hinge=bis, open="false",
                     powered="false")
            for y in (S + 1, S + 2):
                self.puestos.add((ap + i, 1, y))
        self.arco_puerta(ap, an)

    def arco_puerta(self, ap, an):
        """El arco de piedra tallado alrededor de la puerta (en `talla_casas`): un lienzo de (an + 2) x (an + 1 + 1) x 2
        bloques mirando a la calle: la fila de fuera (la calle) solo con lo que sale; la de la pared, la jamba con su
        baqueton, las enjutas, la moldura del arco y el timpano metido 3 pixeles."""
        r_m = self.pd["r_muro"]
        r_l = self.pd["r_labrada"]
        filas_arco = 1 if an == 1 else 2
        Wl, Hl = an + 2, 2 + filas_arco
        L = T.Lienzo(Wl, Hl, 2, fondo=T.GUARDA)
        X, Y, Z = L.rejilla()
        ancho = an * R
        u0, u1 = R, R + ancho                  # el hueco (en voxeles, de lado)
        arr = 2 * R                            # el arranque del arco (arriba de la puerta)
        radio = 18.0 if an == 1 else 32.0
        # el arco apuntado (el borde del hueco de arriba)
        ca, cb = u1 - radio, u0 + radio
        dentro_arco = (Y > arr) & ((X - ca) ** 2 + (Y - arr) ** 2 <= radio ** 2) & ((X - cb) ** 2 + (Y - arr) ** 2 <= radio ** 2) & \
            (X > u0) & (X < u1)
        hueco = (X > u0) & (X < u1) & (Y <= arr)
        # la distancia al borde del hueco entero (puerta y arco), para las molduras
        hueco_todo = hueco | dentro_arco
        # la pared (la fila de dentro: z de 16 a 32)
        pared = (Z >= R) & ~hueco_todo
        L.v[pared] = r_m
        # el timpano: dentro del arco, metido 3 pixeles
        L.v[dentro_arco & (Z >= R + 3)] = r_l
        L.v[dentro_arco & (Z < R + 3) & (Z >= R)] = 0
        # el hueco de la puerta: lo deja como estaba (la puerta se pone aparte)
        L.v[hueco & (Z >= R)] = T.GUARDA
        # las molduras: en la cara de la fachada (z = 16) una banda de 3 alrededor del hueco que sale 2 (z de 14 a 16) y un
        # baqueton redondo dentro de ella
        from scipy import ndimage
        plano_h = hueco_todo[:, :, int(R + 0.5)]
        dist = ndimage.distance_transform_edt(~plano_h)            # (u, v) a lo hueco
        banda = (dist > 0) & (dist <= 4.0)
        borde = (dist > 0) & (dist <= 4.0)
        # la banda sale 2 pixeles por fuera de la fachada, y el baqueton (en medio de la banda) 1 mas
        for zz in range(R - 3, R):
            capa = L.v[:, :, zz]
            sale = banda if zz >= R - 2 else ((dist > 1.2) & (dist <= 2.8))
            capa[sale] = r_l
            L.v[:, :, zz] = capa
        L.v[:, :, R:R + 3][borde[:, :, None].repeat(3, axis=2) & ~hueco[:, :, R:R + 3]] = r_l
        x, z = self.xz(ap - 1, -1)
        # (la esquina de abajo del lienzo girado, en el mundo)
        self.mv.pieza(L, self._esquina_lienzo(ap - 1, -1, Wl, 2), facing=self.lienzo_facing())

    def lienzo_facing(self):
        """El `facing` de un lienzo (que mira al norte) para que su frente mire a la calle."""
        return {"north": "north", "south": "south", "east": "east", "west": "west"}[self.d("fuera")]

    def _esquina_lienzo(self, a0, v0, Wl, Dl):
        """La esquina de abajo (la x y z mas pequenas) de un lienzo de Wl x Dl bloques puesto con su columna 0 en la a0 de la
        casa y su fila de fuera en v0 (la fila Dl-1, la de mas dentro)."""
        xs, zs = [], []
        for i in range(Wl):
            for j in range(Dl):
                x, z = self.xz(a0 + i, v0 + j)
                xs.append(x)
                zs.append(z)
        return (min(xs), self.S + 1, min(zs))

    # ------------------------------------------------------------------ el tejado
    def hacer_tejado(self):
        """El tejado liso de pizarra (`<pizarra>_tejado`): un dos aguas con la cumbrera a lo largo de la fachada ('a') o de
        fondo ('v'); con hastial escalonado (las paredes de los hastiales suben por encima, de dos en dos) o con alero (el
        tejado vuela 1 por los cuatro lados); las buhardillas, otro dos aguas que cruza sobre la fachada."""
        W, F = self.W, self.F
        alero = self.cima_muro
        tj = Tejado(self.m, alero)
        self.tj = tj
        esc = self.hastial == "escalonado"
        if self.tipo_tejado == "a":
            a0, a1 = (0, W) if esc else (-1, W + 1)
            tj.volumen(a0, -1, a1, F + 1, "a")
            # las buhardillas: sobre la fachada (dos aguas a lo largo de v), de 4 de ancho
            nb = self.n_buhardillas if W >= 10 else 0
            self.buhardillas = []
            if nb:
                # (buhardillas de 6 de ancho que suben de la fachada: su hastial con la ventana sobre el alero)
                if nb == 1 or W < 16:
                    sitios = [W // 2 - 3]
                else:
                    sitios = [2, W - 8]
                for s0 in sitios:
                    tj.volumen(s0, -1, s0 + 6, 4, "v")
                    self.buhardillas.append(s0)
        else:
            v0, v1 = (self.vf, F) if esc else (-1, F + 1)
            tj.volumen(-1, v0, W + 1, v1, "v")
            self.buhardillas = []
        self.poner_tejado(tj, esc)

    def poner_tejado(self, tj, esc):
        W, F = self.W, self.F
        pz = self.pizarra
        rel = self.pd["relleno"] if self.arriba == "piedra" else "cal"
        muro_relleno = {"carcava": "carcava", "sillar": "sillar_puerto", "cal": "enlucido_puerto", "madera": "madera_negra"}[rel]
        izq, der, atras = self.libres
        vf = self.vf
        for (a, v) in sorted(tj.celdas()):
            p = tj.pieza(a, v)
            if p is None:
                continue
            forma, facing, base = p
            # (parte 12b) con el voladizo, la fachada de arriba esta en v = -1: ahi va el muro bajo la placa (antes iba en
            # v = 0 y la buhardilla y el hastial quedaban metidos uno, con un escalon delante: "buhardillas sin apoyo")
            dentro = 0 <= a <= W - 1 and vf <= v <= F - 1
            if not dentro:
                # (parte 12b) el alero no vuela sobre la casa de al lado (los lados pegados, sin alero) ni donde ya vuela el
                # de otra: si no, los dos tejados se pisaban y quedaban trozos de placa sueltos
                if (a < 0 and not izq) or (a > W - 1 and not der) or (v > F - 1 and not atras):
                    continue
                x, z = self.xz(a, v)
                if self.ajeno(x, z):
                    continue
                self.reclamar(x, z)
            en_muro = dentro and (a in (0, W - 1) or v in (vf, F - 1))
            if esc and ((self.tipo_tejado == "a" and a in (0, W - 1)) or (self.tipo_tejado == "v" and v in (vf, F - 1))):
                # el hastial escalonado: la pared sube por encima de la placa
                continue
            for k, nivel in ((-1, 0), (0, 1), (1, 2)):
                self.pon(a, v, base + k, f"{pz}_tejado", facing=facing, forma=forma, nivel=nivel,
                         relleno=rel if en_muro else "no")
            if en_muro:
                for y in range(self.cima_muro + 1, base - 1):
                    if self.arriba == "entramado":
                        esq = (a in (0, W - 1)) and (v in (0, F - 1))
                        b = "viga_negra" if esq else ENTRAMADOS[int(self.r.integers(0, len(ENTRAMADOS) - 1))]
                        self.pon(a, v, y, b, **({"axis": "y"} if b == "viga_negra" else {}))
                    else:
                        self.pon(a, v, y, muro_relleno)
        if esc:
            self.hastiales_escalonados(tj)
        self.chimenea_alta(tj)
        self.ventanas_buhardillas()
        self.canecillos()

    def canecillos(self):
        """Bajo los aleros (los lados de la placa que vuelan sobre la calle): una mensula de labrada cada dos (escaleras del
        reves pegadas a la pared); y en los hastiales escalonados de piedra, una gargola en cada pie, mirando a la calle."""
        W, F = self.W, self.F
        lab = self.pd["labrada"]
        if self.arriba != "piedra":
            return
        y = self.cima_muro
        if self.tipo_tejado == "a":
            filas = [("frente", [(a, -1) for a in range(1, W - 1, 2)], self.d("dentro")),
                     ("atras", [(a, F) for a in range(1, W - 1, 2)], self.d("fuera"))]
        else:
            filas = [("izq", [(-1, v) for v in range(1, F - 1, 2)], self.d("der")),
                     ("der", [(W, v) for v in range(1, F - 1, 2)], self.d("izq"))]
        for _, cols, hacia in filas:
            for (a, v) in cols:
                if self.libre_en(a, v, y) and self._id(a, v, y + 1).endswith("_tejado"):
                    self.pon(a, v, y, f"{lab}_escalera", facing=hacia, half="top", shape="straight", waterlogged="false")
        if self.hastial == "escalonado":
            # las gargolas: en los pies de los dos hastiales, por fuera, mirando a la calle y atras
            if self.tipo_tejado == "a":
                pies = [((0, -1), self.d("fuera")), ((W - 1, -1), self.d("fuera")), ((0, F), self.d("dentro")),
                        ((W - 1, F), self.d("dentro"))]
            else:
                pies = [((-1, 0), self.d("izq")), ((W, 0), self.d("der"))]
            for (a, v), hacia in pies:
                if self.libre_en(a, v, self.cima_muro + 2):
                    self.pon(a, v, self.cima_muro + 2, "gargola_piedra", facing=hacia)

    def chimenea_alta(self, tj):
        """El canon de la chimenea por el desvan y por encima del tejado (tres de ancho a lo largo de la pared hasta pasar la
        placa y el del medio dos mas), con su albardilla de losas de labrada."""
        a, vh = self.a_hog, self.v_hog
        cols = [(a, v) for v in (vh - 1, vh, vh + 1)]
        tope = max(int(math.ceil(tj.cima(aa, vv))) for (aa, vv) in cols) + 1
        for (aa, vv) in cols:
            for y in range(self.cima_muro + 1, tope + 1):
                self.pon(aa, vv, y, self.pd["labrada"] if y == tope else self.pied(aa, vv, y))
        for y in range(tope + 1, tope + 3):
            self.pon(a, vh, y, self.pied(a, vh, y))
        self.pon(a, vh, tope + 3, f"{self.pd['labrada']}_losa", type="bottom")
        for vv in (vh - 1, vh + 1):
            self.pon(a, vv, tope + 1, f"{self.pd['labrada']}_losa", type="bottom")

    def ventanas_buhardillas(self):
        """En el hastial de cada buhardilla, dos ventanas emplomadas juntas sobre el alero."""
        for s0 in getattr(self, "buhardillas", []):
            for a in (s0 + 2, s0 + 3):
                self.pon(a, self.vf, self.cima_muro + 2, "ventana_rombos", facing=self.d("fuera"), encendida="false")

    def hastiales_escalonados(self, tj):
        """Las paredes de los hastiales por encima del tejado, en escalones de dos (cada escalon, dos columnas) con su
        albardilla de losas de labrada."""
        W, F = self.W, self.F
        lab = self.pd["labrada"]
        if self.tipo_tejado == "a":
            filas = [(a, v) for a in (0, W - 1) for v in range(self.vf, F)]
        else:
            filas = [(a, v) for v in (self.vf, F - 1) for a in range(0, W)]
        for (a, v) in filas:
            # un escalon por columna: uno por encima de lo mas alto de la placa en esa columna (2 por columna)
            vm = min(v, F - 1 - v) if self.tipo_tejado == "a" else min(a, W - 1 - a)
            alto = self.cima_muro + 2 * vm + 4
            for y in range(self.cima_muro + 1, alto + 1):
                self.pon(a, v, y, self.pied(a, v, y))
            self.pon(a, v, alto + 1, f"{lab}_losa", type="bottom")

    # ------------------------------------------------------------------ los interiores
    def interiores(self):
        """Amuebla cada cuarto segun su tipo (`CUARTOS`): los muebles contra las paredes, una mesa en medio si cabe, lo
        pequeno siempre encima de algo (respuesta 21: "nada por el suelo, espacioso todo, las velas y lo normal apoyado en
        algun sitio"), lo colgado en las paredes y del techo; y lo de una casa abandonada (respuesta 20): polvo a manchas y
        telaranas en los rincones. Despues el desvan y la bodega."""
        filas = CUARTOS.get(self.tipo, CUARTOS["familia"])
        self._llenos = self._llenos_pared()
        self.cuartos = []
        for k in range(self.n):
            delante, detras = filas[min(k, len(filas) - 1)]
            for cual, tipo in (("delante", delante), ("detras", detras)):
                cel = self._celdas(k, cual)
                if len(cel) < 4:
                    continue
                q = Cuarto(k, tipo, cel, self._reservadas(k), self.piso[k] + 1, self.piso[k + 1])
                getattr(self, "_c_" + tipo)(q)
                self._abandono(q)
                self.cuartos.append(q)
        self._desvan()
        if self.sotano:
            self._bodega()

    def _llenos_pared(self):
        s = set(MADERAS) | set(ENTRAMADOS) | {"enlucido_puerto", "viga_negra", "viga_roble", "madera_negra"}
        for p in PIEDRAS.values():
            s |= {b for b, _ in p["muro"]} | {p["labrada"], p["zocalo"]}
        return s

    def _celdas(self, k, cual):
        """Las celdas del suelo de un cuarto ('delante' o 'detras' del tabique) en la planta k: lo que esta libre a la altura
        de los pies y de la cabeza, fuera de la caja de la escalera y del hogar."""
        W, F = self.W, self.F
        y = self.piso[k] + 1
        v_ini = 0 if (k >= 1 and self.vol) else 1
        if self.v_tab >= F - 2:
            vs = range(v_ini, F - 1) if cual == "delante" else range(0)
        else:
            vs = range(v_ini, self.v_tab) if cual == "delante" else range(self.v_tab + 1, F - 1)
        hogar = {(self.a_hog, v) for v in (self.v_hog - 1, self.v_hog, self.v_hog + 1)}
        out = set()
        for a in range(1, W - 1):
            for v in vs:
                if (a, v) in self.ocupado or (a, v) in hogar:
                    continue
                if self.libre_en(a, v, y) and self.libre_en(a, v, y + 1):
                    out.add((a, v))
        return out

    def _reservadas(self, k):
        """Lo que se deja libre en la planta k: delante de la escalera, la puerta de la calle (y la celda de detras), el paso
        del tabique por los dos lados y la boca del hogar."""
        A, B, v0 = self.A_esc, self.B_esc, self.v_esc
        res = {(A, v0 - 1), (B, v0 - 1)}
        if k == 0:
            for i in range(self.ancho_puerta):
                res |= {(self.a_puerta + i, 1), (self.a_puerta + i, 2)}
        res |= {(self.a_paso, self.v_tab - 1), (self.a_paso, self.v_tab + 1)}
        dh = 1 if self.a_hog == 1 else -1
        res.add((self.a_hog + dh, self.v_hog))
        return res

    # ------------------------------------------------------------------ ayudas para amueblar
    def _id(self, a, v, y):
        return self.que(a, v, y).split("[")[0].split(":")[-1]

    def _pared_en(self, c, n, y):
        da, dv = LOCAL[n]
        return self._id(c[0] + da, c[1] + dv, y) in self._llenos

    def _aire(self, c, y):
        return self.libre_en(c[0], c[1], y)

    def _azar(self, seq):
        seq = list(seq)
        return seq[int(self.r.integers(0, len(seq)))] if seq else None

    def _conexo(self, q, extra=()):
        """Si con `extra` ocupadas se sigue pudiendo ir de cualquier celda libre del cuarto a cualquier otra (y las que se
        dejan libres siguen libres): asi nada queda encerrado y siempre se pasa."""
        extra = set(extra)
        if extra & q.res:
            return False
        libres = q.celdas - q.ocup - extra
        if not libres:
            return False
        ini = next(iter(q.res & libres)) if q.res & libres else next(iter(libres))
        vistos, pila = {ini}, [ini]
        while pila:
            a, v = pila.pop()
            for da, dv in LOCAL.values():
                nb = (a + da, v + dv)
                if nb in libres and nb not in vistos:
                    vistos.add(nb)
                    pila.append(nb)
        return len(vistos) == len(libres)

    def _lleno(self, q):
        """Si el cuarto ya tiene bastante (para que quede espacioso: los muebles, como mucho el 42 % del suelo)."""
        return len(q.ocup) >= 0.42 * len(q.celdas)

    def _sitios_contra(self, q, alto=1, rincon=False):
        out = []
        for c in sorted(q.celdas):
            if c in q.ocup or c in q.res:
                continue
            ns = [n for n in LOCAL if all(self._pared_en(c, n, q.y + j) for j in range(alto))]
            if rincon:
                ns = [n for n in ns if any(m in ns for m in LADOS_DE[n])]
            for n in ns:
                out.append((c, n))
        return out

    def _ocupar(self, q, cels, alto):
        for c in cels:
            q.ocup.add(c)
            q.alto[c] = max(q.alto.get(c, q.y), q.y + alto)

    def _encima(self, q, c, cosas, y):
        """Algo pequeno encima de un mueble (velas, libros, la jarra...): uno de `cosas` en (c, y) si esta libre."""
        if not cosas or y >= q.techo or not self._aire(c, y):
            return None
        b = self._azar(cosas)
        props = {}
        if b in ("candelabro_mesa", "libros_mesa", "mapa_mesa", "comida_mesa", "jarra_copas", "pergaminos", "tintero",
                 "frascos", "relicario", "calavera", "lingotes"):
            props["facing"] = self._azar(DIRS)
        if b == "libros":
            props["cuantos"] = int(self.r.integers(1, 5))
        if b.startswith("vela_"):
            props["velas"] = int(self.r.integers(1, 4))
        self.pon(c[0], c[1], y, b, **props)
        q.alto[c] = max(q.alto.get(c, q.y), y + 1)
        return b

    def _contra(self, q, b, alto=1, rincon=False, props=None, mira=True, encima=None, apilar=1, cerca=None,
                lejos=None, forzar=False):
        """Pone `b` (un mueble de una celda; `apilar` uno encima de otro) contra una pared del cuarto, mirando hacia fuera
        de ella; si `encima`, algo pequeno encima. `alto`: lo que mide (la pared de detras tiene que ser maciza hasta ahi:
        lo alto no va delante de una ventana). Devuelve (celda, pared) o None."""
        if self._lleno(q) and not forzar:
            return None
        sitios = self._sitios_contra(q, max(alto, apilar), rincon)
        if not sitios:
            return None
        orden = [int(i) for i in self.r.permutation(len(sitios))]
        if cerca is not None:
            orden.sort(key=lambda i: abs(sitios[i][0][0] - cerca[0]) + abs(sitios[i][0][1] - cerca[1]))
        if lejos is not None:
            orden.sort(key=lambda i: -(abs(sitios[i][0][0] - lejos[0]) + abs(sitios[i][0][1] - lejos[1])))
        for i in orden:
            c, n = sitios[i]
            if not self._conexo(q, (c,)):
                continue
            pr = dict(props or {})
            if mira:
                pr["facing"] = self.d(CONTRA[n])
            for j in range(apilar):
                self.pon(c[0], c[1], q.y + j, b, **pr)
            self._ocupar(q, [c], max(alto, apilar))
            if encima:
                self._encima(q, c, encima, q.y + apilar)
            return c, n
        return None

    def _eje(self, n):
        """El eje del mundo ('x' o 'z') de una direccion de la casa."""
        da, dv = LOCAL[n]
        wx = da * self.m.ea[0] + dv * self.m.ev[0]
        return "x" if wx else "z"

    def _contra_largo(self, q, b, largo, props=None, mira=True, encima=None, alto=1, eje=False):
        """Una fila de `largo` muebles iguales a lo largo de una pared (una mesa larga de trabajo, el mostrador, estanterias
        seguidas)."""
        if self._lleno(q):
            return None
        sitios = []
        for (c, n) in self._sitios_contra(q, alto):
            for lado in LADOS_DE[n]:
                la, lv = LOCAL[lado]
                cel = [(c[0] + la * i, c[1] + lv * i) for i in range(largo)]
                if all(cc in q.celdas and cc not in q.ocup and cc not in q.res and
                       all(self._pared_en(cc, n, q.y + j) for j in range(alto)) for cc in cel):
                    sitios.append((cel, n))
        for i in self.r.permutation(len(sitios)):
            cel, n = sitios[int(i)]
            if not self._conexo(q, cel):
                continue
            pr = dict(props or {})
            if mira:
                pr["facing"] = self.d(CONTRA[n])
            if eje:
                pr["axis"] = self._eje(n)
            for cc in cel:
                for j in range(alto):
                    self.pon(cc[0], cc[1], q.y + j, b, **pr)
            self._ocupar(q, cel, alto)
            if encima:
                for cc in cel:
                    if self.r.random() < 0.75:
                        self._encima(q, cc, encima, q.y + alto)
            return cel, n
        return None

    def _mesa(self, q, b, largo=2, silla=None, encima=(), sillas_min=2, prob_silla=0.8, centro=True):
        """Una mesa (de `largo` bloques) exenta, con sillas (o bancos) a los lados largos mirando a la mesa y lo pequeno
        encima; la que queda mas en medio del cuarto. Devuelve sus celdas."""
        if not q.celdas:
            return None
        ca = sum(c[0] for c in q.celdas) / len(q.celdas)
        cv = sum(c[1] for c in q.celdas) / len(q.celdas)
        cands = []
        for (a, v) in q.celdas:
            for eje in ("a", "v"):
                cel = [(a + i, v) if eje == "a" else (a, v + i) for i in range(largo)]
                if not all(c in q.celdas and c not in q.ocup and c not in q.res for c in cel):
                    continue
                if any(self._pared_en(c, n, q.y) for c in cel for n in LOCAL):
                    continue
                lados = ("fuera", "dentro") if eje == "a" else ("izq", "der")
                sillas = []
                for n in lados:
                    da, dv = LOCAL[n]
                    for c in cel:
                        s_ = (c[0] + da, c[1] + dv)
                        if s_ in q.celdas and s_ not in q.ocup and s_ not in q.res:
                            sillas.append((s_, CONTRA[n]))
                if silla and len(sillas) < sillas_min:
                    continue
                d = abs(a + (largo - 1) / 2 * (eje == "a") - ca) + abs(v + (largo - 1) / 2 * (eje == "v") - cv)
                cands.append((d + self.r.random() * 1.5, cel, sillas))
        cands.sort(key=lambda t: t[0])
        for _, cel, sillas in cands[:12]:
            elegidas = [s_ for s_ in sillas if self.r.random() < prob_silla] if silla else []
            if silla and len(elegidas) < sillas_min:
                elegidas = sillas[:]
            # (quita sillas hasta que se pueda pasar)
            while elegidas and not self._conexo(q, list(cel) + [s_ for s_, _ in elegidas]):
                elegidas.pop(int(self.r.integers(0, len(elegidas))))
            if silla and len(elegidas) < min(sillas_min, len(sillas)):
                continue
            if not self._conexo(q, list(cel) + [s_ for s_, _ in elegidas]):
                continue
            for c in cel:
                self.pon(c[0], c[1], q.y, b)
            self._ocupar(q, cel, 1)
            for (s_, n) in elegidas:
                self.pon(s_[0], s_[1], q.y, silla, facing=self.d(n))
                self._ocupar(q, [s_], 2 if silla == "silla_alta" else 1)
            usadas = []
            for c in cel:
                if encima and self.r.random() < 0.85:
                    resto = [e for e in encima if e not in usadas] or list(encima)
                    usadas.append(self._encima(q, c, resto, q.y + 1))
            q.mesas.append(cel)
            return cel
        return None

    def _cama(self, q, b, alto=2):
        """Una cama (de dos bloques) con la cabecera contra una pared maciza (`alto`: lo que mide, el dosel) y los pies hacia
        el cuarto. Devuelve (cabecera, pies, pared)."""
        sitios = []
        for (c, n) in self._sitios_contra(q, alto):
            da, dv = LOCAL[n]
            pies = (c[0] - da, c[1] - dv)
            if pies in q.celdas and pies not in q.ocup and pies not in q.res:
                sitios.append((c, pies, n))
        for i in self.r.permutation(len(sitios)):
            cab, pies, n = sitios[int(i)]
            if not self._conexo(q, (cab, pies)):
                continue
            f = self.d(n)
            self.pon(cab[0], cab[1], q.y, b, facing=f, part="head")
            self.pon(pies[0], pies[1], q.y, b, facing=f, part="foot")
            self._ocupar(q, [cab, pies], alto)
            return cab, pies, n
        return None

    def _junto(self, q, c, b, props=None, encima=None, alto=1):
        """Un mueble en una celda concreta (si esta libre y no encierra nada)."""
        if c not in q.celdas or c in q.ocup or c in q.res or not self._conexo(q, (c,)):
            return False
        self.pon(c[0], c[1], q.y, b, **(props or {}))
        self._ocupar(q, [c], alto)
        if encima:
            self._encima(q, c, encima, q.y + 1)
        return True

    def _en_pared(self, q, b, dy, ancho=1, alto=1, props=None, poner_en=None, mira=True, cerca=None):
        """Cuelga `b` de una pared del cuarto (`ancho` x `alto` bloques desde q.y + dy; delante, libre a esa altura); si
        `poner_en` (0 a alto - 1), solo en esa fila (el estandarte: en la de arriba, el pano baja a la de abajo)."""
        sitios = []
        for c in q.celdas:
            for n in LOCAL:
                for lado in LADOS_DE[n][:(2 if ancho > 1 else 1)]:
                    la, lv = LOCAL[lado]
                    cel = [(c[0] + la * i, c[1] + lv * i) for i in range(ancho)]
                    ok = True
                    for cc in cel:
                        if cc not in q.celdas or (cc, n) in q.pared:
                            ok = False
                            break
                        for j in range(alto):
                            y = q.y + dy + j
                            if y >= q.techo or not self._pared_en(cc, n, y) or not self._aire(cc, y) or \
                                    q.alto.get(cc, q.y) > y:
                                ok = False
                                break
                        if not ok:
                            break
                    if ok:
                        sitios.append((cel, n))
        if not sitios:
            return None
        orden = [int(i) for i in self.r.permutation(len(sitios))]
        if cerca is not None:
            orden.sort(key=lambda i: min(abs(cc[0] - cerca[0]) + abs(cc[1] - cerca[1]) for cc in sitios[i][0]))
        cel, n = sitios[orden[0]]
        pr = dict(props or {})
        if mira:
            pr["facing"] = self.d(CONTRA[n])
        filas = [poner_en] if poner_en is not None else range(alto)
        for cc in cel:
            for j in filas:
                self.pon(cc[0], cc[1], q.y + dy + j, b, **pr)
            # (lo de al lado queda para otra cosa, pero no pegado)
            for lado in LADOS_DE[n]:
                la, lv = LOCAL[lado]
                q.pared.add(((cc[0] + la, cc[1] + lv), n))
            q.pared.add((cc, n))
        return cel, n

    def _colgar(self, q, c, b, props=None):
        """Algo que cuelga del techo (la arana) en la celda c."""
        y = q.techo - 1
        if c in q.celdas and self._aire(c, y) and q.alto.get(c, q.y) <= y:
            self.pon(c[0], c[1], y, b, **(props or {}))
            return True
        return False

    def _junto_hogar(self, q, b, alfombra=None):
        """Dos sillones a los lados de la boca del hogar, uno frente al otro; y una alfombra delante."""
        dh = 1 if self.a_hog == 1 else -1
        a = self.a_hog + dh
        boca = (a, self.v_hog)
        if boca not in q.celdas:
            return
        for dv, n in ((-1, "dentro"), (1, "fuera")):
            self._junto(q, (a, self.v_hog + dv), b, props={"facing": self.d(n)}, alto=2 if b == "silla_alta" else 1)
        if alfombra:
            for c in (boca, (a + dh, self.v_hog)):
                if c in q.celdas and c not in q.ocup and self._aire(c, q.y):
                    self.pon(c[0], c[1], q.y, alfombra)
                    q.alto[c] = q.y

    def _m(self):
        """La madera de los muebles."""
        return "caoba" if self.tipo == "mansion" else MUEBLE_DE.get(self.madera, "roble")

    def _estanteria(self):
        m = self._m()
        return self._azar((f"estanteria_{m}", f"estanteria_{m}", "estanteria_polvo", "estanteria_vacia"))

    def _paredes_comunes(self, q, cuantas=1, tapiz=True):
        """Lo colgado de casi todos los cuartos: un tapiz de 2 x 2, un cuadro o un espejo y algun aplique (apagado o no:
        los apliques tienen sus velas)."""
        if tapiz and self.r.random() < 0.7:
            self._en_pared(q, self._azar(TAPICES), 1, ancho=2, alto=2)
        for _ in range(cuantas):
            if self.r.random() < 0.6:
                self._en_pared(q, self._azar(("cuadro_paisaje", "cuadro_bodegon", "espejo")), 1)
        if self.r.random() < 0.7:
            self._en_pared(q, "aplique" if self.tipo != "mansion" else "aplique_oro", 2)

    # ------------------------------------------------------------------ los cuartos
    def _c_sala(self, q):
        m = self._m()
        mesa = self._mesa(q, f"mesa_{m}", 2, f"silla_{m}", ("velas_derretidas", "jarra_copas", "comida_mesa"))
        if mesa:
            self._colgar(q, mesa[0], "arana")
        self._junto_hogar(q, "silla_alta", alfombra=self._azar(("alfombra_roja", "alfombra_raida", "alfombra_verde")))
        self._contra(q, f"alacena_{m}", encima=("velas_derretidas", "libros", "jarra_copas"))
        self._contra(q, f"banco_{m}")
        if self.r.random() < 0.6:
            self._contra(q, self._estanteria(), alto=2, apilar=2, mira=False)
        self._contra(q, "candelabro", alto=2, rincon=True)
        self._paredes_comunes(q, 2)

    def _c_cocina(self, q):
        m = self._m()
        self._contra_largo(q, f"mesa_{m}", 2, mira=False, encima=("comida_mesa", "jarra_copas", "velas_derretidas"))
        self._contra(q, f"alacena_{m}", encima=("velas_derretidas", "jarra_copas"))
        self._contra(q, self._azar(("barril", "barril_viejo")), props={"axis": "y"}, mira=False, rincon=True,
                     encima=("velas_derretidas",))
        self._contra(q, "vasijas", rincon=True)
        self._contra(q, "caldero", mira=False)
        if self.r.random() < 0.6:
            self._contra(q, "sacos")
        self._en_pared(q, "estante_pared", 1)
        if self.r.random() < 0.5:
            self._en_pared(q, "estante_pared", 1)

    def _c_dormitorio(self, q, noble=False):
        m = self._m()
        cama = self._cama(q, self._azar(("cama_dosel_roja", "cama_dosel_azul")))
        if cama:
            cab, pies, n = cama
            # la mesilla junto a la cabecera, con sus velas; el arcon a los pies
            for lado in LADOS_DE[n]:
                la, lv = LOCAL[lado]
                c = (cab[0] + la, cab[1] + lv)
                if self._junto(q, c, f"mesa_{m}" if not noble else "alacena_caoba",
                               props=None if not noble else {"facing": self.d(CONTRA[n])},
                               encima=("velas_derretidas", "libros", "candelabro_mesa" if noble else "velas_derretidas")):
                    break
            da, dv = LOCAL[n]
            fuera_pies = (pies[0] - da, pies[1] - dv)
            self._junto(q, fuera_pies, "arcon_oro" if noble else "arcon_roble",
                        props={"facing": self.d(CONTRA[n]), "abierto": "false", "brilla": "false"})
            # la alfombra junto a la cama
            for lado in LADOS_DE[n]:
                la, lv = LOCAL[lado]
                c = (pies[0] + la, pies[1] + lv)
                if c in q.celdas and c not in q.ocup and self._aire(c, q.y):
                    self.pon(c[0], c[1], q.y, "alfombra_roja" if noble else self._azar(("alfombra_raida", "alfombra_azul")))
                    q.alto[c] = q.y
                    break
        esc = self._contra(q, "escritorio")
        if esc:
            c, n = esc
            la, lv = LOCAL[CONTRA[n]]
            self._junto(q, (c[0] + la, c[1] + lv), "silla_alta", props={"facing": self.d(n)}, alto=2)
        self._contra(q, f"alacena_{m}", encima=("libros", "velas_derretidas"))
        if noble:
            self._contra(q, "armadura", alto=2, rincon=True)
            self._contra(q, "candelabro_oro", alto=2, rincon=True)
            self._en_pared(q, "espejo", 1)
        self._paredes_comunes(q, 1)

    def _c_dormitorio_noble(self, q):
        self._c_dormitorio(q, noble=True)
        self._colgar(q, self._azar(sorted(q.celdas - q.ocup)), "arana_oro")

    def _c_dormitorio_pobre(self, q):
        m = self._m()
        if self.r.random() < 0.6:
            cama = self._cama(q, self._azar(("cama_roble", "cama_negra")), alto=1)
        else:
            cama = None
            self._contra(q, "jergon")
        if cama:
            cab, pies, n = cama
            for lado in LADOS_DE[n]:
                la, lv = LOCAL[lado]
                if self._junto(q, (cab[0] + la, cab[1] + lv), f"taburete_{m}"):
                    break
        self._contra(q, "arcon_roble", props={"abierto": "false", "brilla": "false"})
        self._contra(q, f"mesa_{m}", encima=("velas_derretidas", "jarra_copas"))
        if self.r.random() < 0.5:
            self._contra(q, "cesta")
        self._en_pared(q, "estante_pared", 1)
        if self.r.random() < 0.5:
            self._en_pared(q, "aplique", 2)

    def _c_estudio(self, q):
        m = self._m()
        esc = self._contra(q, "escritorio")
        if esc:
            c, n = esc
            la, lv = LOCAL[CONTRA[n]]
            self._junto(q, (c[0] + la, c[1] + lv), "silla_alta", props={"facing": self.d(n)}, alto=2)
        for _ in range(2):
            self._contra(q, self._estanteria(), alto=2, apilar=2, mira=False, encima=("libros",))
        self._mesa(q, f"mesa_{m}", 1, None, ("mapa_mesa", "libros_mesa"), sillas_min=0)
        self._contra(q, "atril")
        self._en_pared(q, "estante_pared", 1)
        self._paredes_comunes(q, 1, tapiz=False)

    def _c_biblioteca(self, q):
        m = self._m()
        mesa = self._mesa(q, f"mesa_{m}", 2, "silla_alta", ("libros_mesa", "mapa_mesa", "candelabro_mesa", "velas_derretidas"))
        if mesa:
            self._colgar(q, mesa[-1], "arana")
        alto = min(3, q.techo - q.y - 1)
        for _ in range(8):
            if not self._contra(q, self._estanteria(), alto=alto, apilar=alto, mira=False):
                break
        self._contra(q, "atril", forzar=True)
        self._contra(q, "escritorio")
        if self.r.random() < 0.6:
            self._en_pared(q, "aplique", 2)

    def _c_almacen(self, q):
        m = self._m()
        cosas = (("caja", 2), ("caja_vieja", 1), ("caja", 1), ("barril", 2), ("barril_viejo", 1), ("sacos", 1),
                 ("vasijas", 1), ("lena", 1), ("fardo_paja", 1))
        for _ in range(9):
            b, ap = cosas[int(self.r.integers(0, len(cosas)))]
            props = {"axis": "y"} if b in ("barril", "barril_viejo", "lena", "fardo_paja") else None
            mira = b in ("sacos", "vasijas")
            if not self._contra(q, b, apilar=ap, alto=ap, props=props, mira=mira, rincon=self.r.random() < 0.5):
                break
        self._en_pared(q, "estante_pared", 1)

    def _c_taberna(self, q):
        m = self._m()
        for _ in range(3):
            mesa = self._mesa(q, f"mesa_{m}", 2, f"banco_{m}", ("jarra_copas", "velas_derretidas", "comida_mesa"),
                              prob_silla=0.9)
            if not mesa:
                break
        # los barriles de la pared (dos alturas) y la alacena con las jarras
        self._contra_largo(q, self._azar(("barril", "barril_viejo")), 3, mira=False, eje=True)
        self._contra(q, f"alacena_{m}", encima=("jarra_copas",))
        self._junto_hogar(q, f"silla_{m}")
        sitio = self._azar(sorted(q.celdas - q.ocup))
        if sitio:
            self._colgar(q, sitio, "arana")
        self._paredes_comunes(q, 1)

    def _c_cuarto_posada(self, q):
        m = self._m()
        for _ in range(2):
            cama = self._cama(q, self._azar(("cama_roble", "cama_negra")), alto=1)
            if not cama:
                self._contra(q, "jergon")
        self._contra(q, f"mesa_{m}", encima=("velas_derretidas", "jarra_copas"))
        self._contra(q, "arcon_roble", props={"abierto": "false", "brilla": "false"})
        self._en_pared(q, "estante_pared", 1)

    def _c_forja(self, q):
        m = self._m()
        dh = 1 if self.a_hog == 1 else -1
        a = self.a_hog + 2 * dh
        # el yunque delante del fuego (a dos), el caldero del agua de templar y lo de colgar
        for c in ((a, self.v_hog + 1), (a, self.v_hog - 1), (a + dh, self.v_hog)):
            if self._junto(q, c, "yunque", props={"facing": self.d("izq") if dh > 0 else self.d("der")}):
                break
        self._contra(q, "caldero", mira=False)
        self._contra_largo(q, f"mesa_{m}", 2, mira=False, encima=("lingotes", "velas_derretidas"))
        self._contra(q, "armero", alto=2)
        self._contra(q, "armadura", alto=2, rincon=True)
        self._contra(q, self._azar(("barril", "barril_viejo")), props={"axis": "y"}, mira=False)
        self._en_pared(q, "armas_pared", 1)
        self._en_pared(q, "escudo_pared", 1)
        self._en_pared(q, "espadas_pared", 1)

    def _c_tienda(self, q):
        m = self._m()
        # el mostrador (exento, con lo que se vendia encima) y detras, contra las paredes, estanterias y estantes
        genero = ("monedas", "frascos", "velas_derretidas", "libros", "caliz", "reloj_arena")
        if not (self._mesa(q, f"mesa_{m}", 3, None, genero, sillas_min=0) or
                self._mesa(q, f"mesa_{m}", 2, None, genero, sillas_min=0)):
            self._contra_largo(q, f"mesa_{m}", 2, mira=False, encima=genero)
        for _ in range(2):
            self._contra(q, self._estanteria(), alto=2, apilar=2, mira=False)
        self._contra(q, "sacos", rincon=True)
        self._contra(q, "cesta")
        if self.r.random() < 0.5:
            self._contra(q, "barril", props={"axis": "y"}, mira=False)
        else:
            self._contra(q, "caja", mira=False, apilar=2, alto=2)
        self._en_pared(q, "estante_pared", 1)
        self._en_pared(q, "estante_pared", 1)
        if self.r.random() < 0.6:
            self._en_pared(q, "aplique", 2)

    def _c_salon(self, q):
        m = self._m()
        mesa = self._mesa(q, f"mesa_{m}", 3, "silla_alta",
                          ("candelabro_mesa", "comida_mesa", "jarra_copas", "velas_derretidas", "caliz"), prob_silla=0.9)
        if mesa:
            self._colgar(q, mesa[0], "arana_oro")
            self._colgar(q, mesa[-1], "arana_oro")
        self._junto_hogar(q, "silla_alta", alfombra="alfombra_roja")
        self._contra(q, "armadura", alto=2, rincon=True)
        self._contra(q, "armadura", alto=2, rincon=True)
        self._contra(q, f"alacena_{m}", encima=("candelabro_mesa", "caliz", "jarra_copas"))
        self._contra(q, "candelabro_oro", alto=2, rincon=True)
        self._en_pared(q, "estandarte_puerto", 2, alto=2, poner_en=1)
        self._en_pared(q, "trofeo", 2)
        self._en_pared(q, self._azar(TAPICES), 1, ancho=2, alto=2)
        self._en_pared(q, self._azar(TAPICES), 1, ancho=2, alto=2)
        self._en_pared(q, "aplique_oro", 2)

    def _c_armeria(self, q):
        for _ in range(3):
            self._contra(q, "armadura", alto=2)
        self._contra(q, "armero", alto=2)
        self._contra(q, "arcon_hierro", props={"abierto": "false", "brilla": "false"})
        for b in ("armas_pared", "armas_pared", "espadas_pared", "escudo_pared", "escudo_pared"):
            self._en_pared(q, b, 1)
        self._en_pared(q, "aplique", 2)

    # ------------------------------------------------------------------ lo abandonado
    def _abandono(self, q, polvo=1.0):
        """Telaranas en los rincones de arriba (y alguna colgando junto a una pared) y polvo a manchas por el suelo (mas
        en los rincones y junto a las paredes que en medio)."""
        r = self.r
        yt = q.techo - 1
        for c in sorted(q.celdas):
            if not self._aire(c, yt) or q.alto.get(c, q.y) > yt:
                continue
            ws = [n for n in LOCAL if self._pared_en(c, n, yt)]
            hecho = False
            for i, n1 in enumerate(ws):
                for n2 in ws[i + 1:]:
                    if not hecho and n2 in LADOS_DE[n1] and r.random() < 0.55:
                        self.pon(c[0], c[1], yt, "telarana_rincon", facing=RINCON[frozenset((self.d(n1), self.d(n2)))])
                        hecho = True
        junto = [c for c in sorted(q.celdas) if any(self._pared_en(c, n, yt) for n in LOCAL)
                 and self._aire(c, yt) and q.alto.get(c, q.y) <= yt]
        for _ in range(int(r.integers(0, 3))):
            c = self._azar(junto)
            if c and self._aire(c, yt) and not self._aire(c, yt + 1):     # (12b: con el techo encima, no un hueco)
                self.pon(c[0], c[1], yt, "telarana_colgante")
        for c in sorted(q.celdas):
            if c in q.ocup or not self._aire(c, q.y):
                continue
            paredes = sum(self._pared_en(c, n, q.y) for n in LOCAL)
            x, z = self.xz(*c)
            mancha = _ruido3(x * 0.45 + self.semilla, q.y * 0.5, z * 0.45)
            p = (0.05, 0.2, 0.35, 0.45, 0.45)[paredes] + 0.5 * max(0.0, mancha - 0.55)
            if r.random() < p * polvo:
                self.pon(c[0], c[1], q.y, "polvo")

    # ------------------------------------------------------------------ el desvan y la bodega
    def _desvan(self):
        """El desvan (bajo el tejado): trastos contra las paredes donde hay altura (cajas, barriles, sacos, paja, un jergon
        viejo), telaranas colgando de la pizarra y mucho polvo."""
        W, F = self.W, self.F
        y = self.cima_muro + 1
        cel = set()
        alto = {}
        for a in range(1, W - 1):
            for v in range(1, F - 1):
                if (a, v) in self.ocupado or not self._aire((a, v), y):
                    continue
                h = 0
                while h < 8 and self._aire((a, v), y + h):
                    h += 1
                if h >= 2:
                    cel.add((a, v))
                    alto[(a, v)] = h
        if len(cel) < 4:
            return
        A, B, v0 = self.A_esc, self.B_esc, self.v_esc
        q = Cuarto(self.n, "desvan", cel, {(A, v0 - 1), (B, v0 - 1), (A, v0), (B, v0)}, y, y + 2)
        cosas = (("caja", 1), ("caja_vieja", 1), ("barril_viejo", 1), ("sacos", 1), ("fardo_paja", 1), ("caja", 2))
        for _ in range(9):
            b, ap = cosas[int(self.r.integers(0, len(cosas)))]
            props = {"axis": "y"} if b in ("barril_viejo", "fardo_paja") else None
            self._contra(q, b, apilar=ap, alto=ap, props=props, mira=b == "sacos", forzar=len(q.ocup) < 0.35 * len(cel))
        if self.r.random() < 0.5:
            self._contra(q, "jergon")
        for c in sorted(cel - q.ocup):
            h = alto[c]
            top = y + h - 1
            if h >= 3 and self.r.random() < 0.12 and self._aire(c, top) and not self._aire(c, top + 1):
                self.pon(c[0], c[1], top, "telarana_colgante")
            if self._aire(c, y) and self.r.random() < 0.55:
                self.pon(c[0], c[1], y, "polvo")

    def bajada_sotano(self):
        """La escalera de piedra de la bodega: baja por la tira de vuelta de la escalera (debajo del tramo de vuelta de la
        planta baja hay sitio) desde delante de la caja hacia dentro, cuatro peldanos macizos hasta el suelo de la bodega."""
        S = self.S
        B, v0 = self.B_esc, self.v_esc
        lab = self.pd["labrada"]
        fuera = self.d("fuera")
        for i in range(4):
            v = v0 + i
            y = S - 1 - i
            for yy in range(S - 4, y):
                self.pon(B, v, yy, self.pied(B, v, yy))
            self.pon(B, v, y, f"{lab}_escalera", facing=fuera, half="bottom", shape="straight", waterlogged="false")
            for yy in range(y + 1, S + (1 if i < 2 else 0)):
                self.pon(B, v, yy, "minecraft:air")
        self.baja_sotano = [(B, v0 + i) for i in range(4)]

    def _bodega(self):
        """La bodega (el sotano): barriles en su burro en fila contra las paredes largas, barriles de pie y vasijas en los
        rincones, cajas, un estante; polvo y telaranas. Sin luz."""
        S, W, F = self.S, self.W, self.F
        y = S - 4
        cel = {(a, v) for a in range(1, W - 1) for v in range(1, F - 1) if self._aire((a, v), y) and self._aire((a, v), y + 1)}
        cel -= set(getattr(self, "baja_sotano", []))
        B, v0 = self.B_esc, self.v_esc
        q = Cuarto(-1, "bodega", cel, {(B, v0 + 4)}, y, S)
        for _ in range(3):
            self._contra_largo(q, "barril_tumbado", 3)
        self._contra(q, self._azar(("barril", "barril_viejo")), props={"axis": "y"}, mira=False, apilar=2, alto=2,
                     rincon=True, forzar=True)
        self._contra(q, "vasijas", rincon=True, forzar=True)
        self._contra(q, "caja_vieja", apilar=2, alto=2, mira=False, forzar=True)
        self._en_pared(q, "estante_pared", 1)
        self._abandono(q, polvo=1.2)

    # ------------------------------------------------------------------ la torrecilla
    def hacer_torrecilla(self):
        """Una torrecilla volada en una esquina de la fachada (como las de Stormveil): 2 x 2 de piedra desde el primer piso
        sobre una repisa de mensulas en dos hiladas, con impostas de labrada, una ventana estrecha en cada cara de fuera por
        planta y su chapitel de pizarra (`<pizarra>_chapitel`)."""
        W = self.W
        lado = self.torrecilla
        a0 = -1 if lado == "izq" else W - 1
        v0 = -1
        y0 = self.piso[1] if self.n >= 2 else self.S + 3
        y1 = self.cima_muro + 6
        lab = self.pd["labrada"]
        celdas = [(a, v) for a in (a0, a0 + 1) for v in (v0, v0 + 1)]
        self.celdas_torrecilla = [self.xz(a, v) for (a, v) in celdas]
        esquina = (0, 0) if lado == "izq" else (W - 1, 0)
        for (a, v) in celdas:
            for y in range(y0, y1 + 1):
                self.pon(a, v, y, lab if (y - y0) % 5 == 0 or y == y1 else self.pied(a, v, y))
        # la repisa: escaleras del reves que miran hacia la esquina de la casa, y debajo de la celda de la punta otra
        punta = (a0, v0) if lado == "izq" else (a0 + 1, v0)
        for (a, v) in celdas:
            if (a, v) == esquina:
                continue
            hacia = self.d("dentro") if v == v0 else (self.d("der") if lado == "izq" else self.d("izq"))
            self.pon(a, v, y0 - 1, f"{lab}_escalera", facing=hacia, half="top", shape="straight", waterlogged="false")
        self.pon(punta[0], punta[1], y0 - 2, f"{lab}_escalera", facing=self.d("dentro"), half="top", shape="straight",
                 waterlogged="false")
        # las ventanas estrechas: en la cara de la calle y en la del lado, en medio de cada planta
        afuera = self.d("izq") if lado == "izq" else self.d("der")
        for y in [self.piso[k] + 2 for k in range(1, self.n)] + [self.cima_muro + 3]:
            self.pon(punta[0], v0, y, "ventana_rombos", facing=self.d("fuera"), encendida="false")
            self.pon(a0 if lado == "izq" else a0 + 1, v0 + 1, y, "ventana_rombos", facing=afuera, encendida="false")
        # el chapitel: 2 x 2 columnas, cuatro esquinas que suben hacia el centro
        ch = "pizarra_negra_chapitel" if self.pizarra != "pizarra_azul" else "pizarra_azul_chapitel"
        if self.pizarra == "pizarra_musgo":
            ch = "pizarra_negra_chapitel"
        x0, z0 = self.xz(a0, v0)
        x1, z1 = self.xz(a0 + 1, v0 + 1)
        xa, za = min(x0, x1), min(z0, z1)
        hacia = {(0, 0): "east", (1, 0): "south", (1, 1): "west", (0, 1): "north"}
        for (dx, dz), f in hacia.items():
            for nv in range(4):
                self.mv.bloque(xa + dx, y1 + 1 + nv, za + dz, ch, facing=f, forma="exterior", nivel=nv)

# ------------------------------------------------------------------------------------------------ las ruinas
# las piedras de las casas que se rompen por el borde de lo caido (su ranura de `talla_casas`)
PIEDRAS_ROTAS = {"darkcraft:carcava": 2, "darkcraft:carcava_lisa": 1, "darkcraft:carcava_musgosa": 3,
                 "darkcraft:carcava_sucia": 8, "darkcraft:sillar_puerto": 5, "darkcraft:sillar_puerto_liso": 4,
                 "darkcraft:sillar_puerto_musgoso": 6, "darkcraft:sillar_oscuro": 7, "darkcraft:sillar_gris": 10}
# lo que se puede tapar con escombros dentro de una casa
TAPABLES = ("polvo", "alfombra", "telarana", "hierba_alta", "helecho")


def _caja_casa(c, margen=0):
    """La caja del mundo de las columnas de una casa (a de 0 a W - 1, v de -1 a F - 1): x0, z0, x1, z1."""
    xs, zs = [], []
    for a in (0 - margen, c.W - 1 + margen):
        for v in (-1, c.F - 1):
            x, z = c.xz(a, v)
            xs.append(x)
            zs.append(z)
    return min(xs), min(zs), max(xs), max(zs)


def _libre_escombro(o, x, y, z):
    s = o.que(x, y, z)
    if s in ("#nada", "minecraft:air"):
        return True
    b = s.split("[")[0].split(":")[-1]
    return any(b.startswith(t) for t in TAPABLES)


def _suelo_de(o, x, z, y_desde, y_hasta):
    """Lo primero libre por encima de algo macizo, bajando desde y_desde (o None)."""
    for y in range(y_desde, y_hasta - 1, -1):
        if not _libre_escombro(o, x, y, z):
            return y + 1 if y + 1 <= y_desde else None
    return None


# (parte 12c) las columnas delante y detras de las puertas (la de la calle y la del tabique): sin escombros
PROTEGIDAS = set()


def _monton(o, rng, cx, cz, y0, y_tope, r, mezcla, vigas=1):
    """Un monton pequeno de lo caido sobre un suelo (dentro de una casa): bloques en medio, losas alrededor, alguna viga
    tumbada y polvo; solo donde hay sitio y por debajo de y_tope."""
    puestos = 0
    for dx in range(-int(r) - 1, int(r) + 2):
        for dz in range(-int(r) - 1, int(r) + 2):
            d = math.hypot(dx, dz) / max(r, 0.5) + 0.35 * (rng.random() - 0.5)
            if d >= 1.0:
                continue
            x, z = cx + dx, cz + dz
            if (x, z) in PROTEGIDAS:
                continue
            y = _suelo_de(o, x, z, y0 + 2, y0 - 1)
            if y is None or y >= y_tope:
                continue
            b = mezcla[int(rng.integers(0, len(mezcla)))]
            if d < 0.45 and _libre_escombro(o, x, y, z):
                o.poner(x, y, z, b)
                puestos += 1
                y += 1
            if y < y_tope and _libre_escombro(o, x, y, z):
                if rng.random() < 0.7:
                    o.poner(x, y, z, f"{b}_losa", type="bottom", waterlogged="false")
                else:
                    o.poner(x, y, z, "polvo")
                puestos += 1
    for _ in range(vigas):
        eje = "x" if rng.random() < 0.5 else "z"
        x, z = cx + int(rng.integers(-1, 2)), cz + int(rng.integers(-1, 2))
        y = _suelo_de(o, x, z, y0 + 2, y0 - 1)
        if y is None or y >= y_tope:
            continue
        for k in range(int(rng.integers(2, 4))):
            xx, zz = (x + k, z) if eje == "x" else (x, z + k)
            if (xx, zz) not in PROTEGIDAS and _libre_escombro(o, xx, y, zz) and not _libre_escombro(o, xx, y - 1, zz):
                o.poner(xx, y, zz, "viga_negra", axis=eje)
    return puestos


def arruinar(o, fam, casas, semilla):
    """Lo roto de las casas (respuesta 14: "la ciudad abandonada y en ruinas, como Dark Souls"), despues de volcar las
    tallas, segun la `ruina` de cada una: 1 (vieja) hiedra que cuelga y alguna teja caida; 2 (el tejado hundido a trozos)
    uno o dos agujeros en el tejado y en el suelo del desvan, con lo caido debajo; 3 (hundida) sin tejado ni la planta de
    arriba (lo de encima de una linea rota se ha caido dentro), el suelo de la planta de arriba roto y montones de
    escombros con hierba. Al final, los sillares del borde de lo caido pasan a piezas rotas (`ruinas.Ruina.bordes`)."""
    import ruinas as Ru
    ru = Ru.Ruina(o, fam, semilla, piedras=PIEDRAS_ROTAS)
    rng = np.random.default_rng(semilla)
    PROTEGIDAS.clear()
    for c in casas:
        for a in range(c.a_puerta - 1, c.a_puerta + c.ancho_puerta + 1):
            for v in (-3, -2, -1, 0, 1, 2, 3):
                PROTEGIDAS.add(c.xz(a, v))
        if c.v_tab < c.F - 2:
            for v in range(c.v_tab - 3, c.v_tab + 4):
                PROTEGIDAS.add(c.xz(c.a_paso, v))
    prot = np.zeros((o.sx, o.sz), bool)
    for (px, pz) in PROTEGIDAS:
        if 0 <= px - o.x0 < o.sx and 0 <= pz - o.z0 < o.sz:
            prot[px - o.x0, pz - o.z0] = True

    def libre_de_puertas(X, Z):
        """(los agujeros de los suelos, nunca delante ni detras de una puerta)"""
        i = np.clip(np.asarray(X) - o.x0, 0, o.sx - 1)
        k = np.clip(np.asarray(Z) - o.z0, 0, o.sz - 1)
        return ~prot[i, k]
    for i, c in enumerate(casas):
        if c.ruina <= 0:
            continue
        x0, z0, x1, z1 = _caja_casa(c)
        piedras = [b for b, _ in c.pd["muro"]]
        y_alto = c.cima_muro + 2 * max(c.W, c.F) + 10

        def en_casa(X, Y, Z, x0=x0, z0=z0, x1=x1, z1=z1):
            return (X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1)
        if c.ruina >= 2:
            # los agujeros del tejado y, debajo, el del suelo del desvan (mas pequeno) y lo caido
            for _ in range(1 + int(rng.random() < 0.5)):
                a = int(rng.integers(2, c.W - 2))
                v = int(rng.integers(2, c.F - 2))
                x, z = c.xz(a, v)
                yc = c.tj.cima(a, v)
                rr = float(rng.uniform(1.7, 2.8))
                ru.boquete(x + 0.5, yc - 1.0, z + 0.5, rr, 3.2, rr, semilla=i * 7 + 1,
                           solo=lambda X, Y, Z, cm=c.cima_muro, f=en_casa: f(X, Y, Z) & (Y > cm))
                if rng.random() < 0.7:
                    ru.boquete(x + 0.5, c.cima_muro, z + 0.5, rr * 0.6, 0.6, rr * 0.6, semilla=i * 7 + 2,
                               solo=lambda X, Y, Z, cm=c.cima_muro, f=en_casa: f(X, Y, Z) & (Y == cm) & libre_de_puertas(X, Z))
                    _monton(o, rng, x, z, c.piso[c.n - 1] + 1, c.cima_muro, rr * 0.8,
                            [c.pizarra if c.pizarra != "pizarra_azul" else "pizarra_azul"] + piedras[:1], vigas=1)
                else:
                    _monton(o, rng, x, z, c.cima_muro + 1, c.cima_muro + 4, rr * 0.8, [c.pizarra], vigas=1)
        if c.ruina >= 3:
            # hundida: lo de encima de una linea rota (en la planta de arriba) se ha caido dentro
            base = c.piso[c.n - 1] + 1

            def techo(X, Z, base=base):
                return base + 1.5 + 4.5 * Ru.ruido2(X, Z, 4.5, semilla + i) + 1.5 * Ru.ruido2(X, Z, 1.7, semilla + i + 3)
            caja = (x0, base, z0, x1, y_alto, z1)
            ru.vaciar(caja, lambda X, Y, Z, t=techo: Y > t(X, Z))
            # (la torrecilla, que sale de la caja de la casa, tambien)
            for (tx, tz) in getattr(c, "celdas_torrecilla", []):
                ru.vaciar((tx, base + 2, tz, tx, y_alto, tz), lambda X, Y, Z, t=techo: Y > t(X, Z) + 1)
            # el suelo de la planta de arriba roto y los montones de lo caido, con hierba encima
            yf = c.piso[c.n - 1]
            for _ in range(2):
                a = int(rng.integers(2, c.W - 2))
                v = int(rng.integers(2, c.F - 2))
                x, z = c.xz(a, v)
                rr = float(rng.uniform(1.4, 2.4))
                ru.boquete(x + 0.5, yf, z + 0.5, rr, 0.6, rr, semilla=i * 7 + 5,
                           solo=lambda X, Y, Z, yf=yf, f=en_casa: f(X, Y, Z) & (Y == yf) & libre_de_puertas(X, Z))
                _monton(o, rng, x, z, c.piso[max(0, c.n - 2)] + 1, yf, rr, piedras, vigas=1)
            for _ in range(3):
                a = int(rng.integers(1, c.W - 1))
                v = int(rng.integers(1, c.F - 1))
                x, z = c.xz(a, v)
                _monton(o, rng, x, z, yf + 1, yf + 4, float(rng.uniform(1.2, 2.2)), piedras, vigas=int(rng.random() < 0.6))
            # la hierba y los helechos sobre lo caido (donde ahora da el cielo)
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if rng.random() > 0.28:
                        continue
                    y = _suelo_de(o, x, z, yf + 5, yf)
                    if y is None or not _libre_escombro(o, x, y, z):
                        continue
                    debajo = o.que(x, y - 1, z).split("[")[0].split(":")[-1]
                    if debajo in piedras or debajo.endswith("_losa") or debajo.startswith("madera"):
                        o.poner(x, y, z, "hierba_alta_verde" if rng.random() < 0.6 else "helecho", pisada="false")
        # la hiedra que cuelga de lo alto de los muros (mas en las mas arruinadas)
        ru.hiedra_colgante(prob=(0.0, 0.05, 0.08, 0.12)[min(3, c.ruina)], largo=(3, 10),
                           caja=(x0 - 1, c.S, z0 - 1, x1 + 1, y_alto, z1 + 1))
    ru.bordes(prob=0.55)
    return ru
