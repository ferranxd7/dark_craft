"""El castillo de la Ciudad Portuaria sala a sala (parte 12h5; el plano en `PLAN.md`: "lo de cada sala —decoracion, luz,
abandonado: polvo, telaranas y lo roto— y los muebles nuevos hechos en Blender —tronos, aranas, candelabros—"; las respuestas
del castillo: "entero pero abandonado", "unas 90 salas", "la decoracion y la luz segun la sala").

- **Los cuartos de las alas** (los que hay detras de cada puerta del cuerpo principal, `cuartos`): cada uno con su tipo segun
  el piso y el ala (`TIPOS`: las cocinas, las despensas, la armeria y los cuarteles abajo; salas, estudios, la sala del
  consejo, la capilla de las habitaciones y la tesoreria en la planta 1 y la 2; estudios y bibliotecas en la 3 y la 4; los
  dormitorios de los nobles de la 5 a la 7; los cuartos de la servidumbre en la 8) amueblados con lo de las casas goticas
  (`Sala`: las ayudas de `gotica.Casa`, con sus reglas —lo alto contra las paredes y nunca delante de una ventana, lo pequeno
  encima de algo, que todo el suelo libre se comunique, como mucho el 42 % del suelo con muebles— y sus cuartos, mas los del
  castillo) y abandonados (`_abandono`: polvo a manchas y telaranas en los rincones).
- **Las salas grandes**: la sala del trono (el trono real, las aranas grandes, candelabros de pie a lo largo de las columnas,
  los restos de la ultima pelea y lo roto), el gran salon (la mesa larga del banquete con sus sillas, el hogar, las aranas
  grandes, tapices y estandartes), la biblioteca (estanterias de tres alturas abajo y en la galeria, mesas de lectura,
  atriles, la esfera armilar) y la capilla (candelabros de pie, la arana grande).
- **El claustro**: el jardin abandonado (los andadores, la fuente con su pilon, cuatro arboles, setos, bancos, hierba alta y
  flores, hiedra por los muros) y sus tres puertas desde los pasillos de la planta baja.
- **Los pasillos** (alfombras gastadas o rojas, bancos, bustos, armaduras, jarrones, tapices) y **las torres** (en cada piso,
  lo de los centinelas).
- **El patio de armas** (carros, barriles, cajas, paja, armeros y, junto a la puerta, los restos de la pelea).

Lo llama `castillo.Castillo.hacer()` despues de los sotanos (`salas(c)`).
"""
import math

import numpy as np

import castillo as C
import gotica as G
from torres import OPUESTO

P, L = C.P, C.L
S = C.S
PISOS = [S + 8 * k for k in range(9)]
DIRS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
# lo que cuenta como pared para amueblar (la piedra del castillo y lo macizo)
LLENOS = {"sillar_puerto", "sillar_puerto_musgoso", "sillar_puerto_liso", "carcava", "carcava_sucia", "carcava_musgosa",
          "sillar_gris", "columna_palida", "marmol_blanco", "madera_negra", "osario", "losas_puerto",
          "sillar_puerto_escalera", "sillar_puerto_liso_cornisa"}
PUERTAS_CUARTO = ("puerta_herrada_negra", "puerta_reja")
# los restos de la ultima pelea (sin choque: se pasa por encima) y lo de los muertos
RESTOS = (("monton_huesos", 3), ("calavera", 2), ("escudo_roto", 2), ("espada_clavada", 2), ("yelmo_suelo", 2),
          ("flechas_clavadas", 1), ("lanza_clavada", 1), ("charco_sangre", 2))
CON_FACING = {"calavera", "escudo_roto", "espada_clavada", "yelmo_suelo", "flechas_clavadas", "lanza_clavada"}


def _id(e):
    return e.split("[")[0].split(":")[-1]


def _prop(e, k):
    if "[" not in e:
        return None
    for kv in e[e.index("[") + 1:-1].split(","):
        a, _, b = kv.partition("=")
        if a == k:
            return b
    return None


def _libre(c, x, y, z):
    return c.get(x, y, z) in ("minecraft:air", "#nada")


# ------------------------------------------------------------------------------------------------ amueblar con lo gotico
class Sala(G.Casa):
    """Un cuarto del castillo amueblado con lo de las casas goticas (`gotica.Casa`, parte 11c): sus ayudas y sus tipos de
    cuarto (sala, cocina, dormitorio noble y pobre, estudio, biblioteca, almacen, armeria...) y los del castillo
    (`_c_guardia`, `_c_cuartel`, `_c_consejo`, `_c_capilla`, `_c_tesoreria`, `_c_cocina_castillo`, `_c_torre`). Las
    coordenadas de cada cuarto, (a, v) = (x - xa, zb - z): un marco que mira al sur."""

    def __init__(self, c, semilla, noble=False):
        self.c, self.o = c, c.o
        self.r = np.random.default_rng(semilla)
        self.tipo = "mansion" if noble else "castillo"
        self.madera = "madera_negra"
        self.semilla = (semilla % 997) * 0.37
        self._llenos = LLENOS
        self.a_hog = self.v_hog = None
        self.m = G.Marco(0, 0, "south")
        self.puerta_local = None

    def cuarto(self, celdas, res, y, techo, tipo):
        """El `gotica.Cuarto` de unas celdas (x, z) del mundo (con las que se dejan libres: delante de las puertas)."""
        xa = min(x for x, z in celdas)
        zb = max(z for x, z in celdas)
        self.m = G.Marco(xa, zb, "south")
        loc = [(x - xa, zb - z) for (x, z) in res]
        self.puerta_local = loc[0] if loc else None
        return G.Cuarto(0, tipo, [(x - xa, zb - z) for (x, z) in celdas], loc, y, techo)

    def pon(self, a, v, y, b, **props):
        if b in ("viga_negra", "viga_roble") and "axis" not in props:
            props["axis"] = "y"
        if "facing" in props and (b.startswith(G.SIN_FACING) or b in G.SIN_FACING_IDS):
            del props["facing"]
        x, z = self.m.xz(a, v)
        self.c.pon(x, y, z, b, **props)

    def que(self, a, v, y):
        x, z = self.m.xz(a, v)
        return self.c.get(x, y, z)

    def _junto_hogar(self, q, b, alfombra=None):
        # (los hogares del castillo los pone `hogar`: no hace falta que los cuartos los busquen)
        return None

    # ------------------------------------------------------------------ los cuartos del castillo
    def _c_guardia(self, q):
        """La sala de guardia: mesas con bancos (jarras, velas, comida), los armeros, armaduras, el arcon y lo de colgar."""
        m = self._m()
        for _ in range(2):
            if not self._mesa(q, f"mesa_{m}", 2, f"banco_{m}", ("jarra_copas", "velas_derretidas", "comida_mesa"),
                              prob_silla=0.9):
                break
        self._contra(q, "armero", alto=2)
        self._contra(q, "armero", alto=2)
        self._contra(q, "armadura", alto=2, rincon=True)
        self._contra(q, self._azar(("barril", "barril_viejo")), props={"axis": "y"}, mira=False, rincon=True,
                     encima=("velas_derretidas",))
        self._contra(q, "arcon_hierro", props={"abierto": "false", "brilla": "false"})
        for b in ("armas_pared", "espadas_pared", "escudo_pared", "escudo_pared"):
            self._en_pared(q, b, 1)
        self._en_pared(q, "estandarte_puerto", 2, alto=2, poner_en=1)

    def _c_cuartel(self, q):
        """Donde dormia la guardia: jergones y camas sencillas contra las paredes, el arcon, el armero y una mesa con su
        taburete y la vela."""
        m = self._m()
        for _ in range(5):
            if self.r.random() < 0.4:
                if not self._cama(q, self._azar(("cama_roble", "cama_negra")), alto=1):
                    self._contra(q, "jergon")
            else:
                self._contra(q, "jergon")
        self._contra(q, "arcon_roble", props={"abierto": "false", "brilla": "false"})
        self._contra(q, "armero", alto=2)
        self._mesa(q, f"mesa_{m}", 1, f"taburete_{m}", ("velas_derretidas", "jarra_copas"), sillas_min=1)
        self._en_pared(q, "estante_pared", 1)
        self._en_pared(q, "aplique", 2)

    def _c_consejo(self, q):
        """La sala del consejo: la mesa larga con sillas de respaldo alto (el mapa, los pergaminos, el tintero y candelabros),
        la arana, la esfera armilar, el candelabro de pie, una estanteria y los estandartes."""
        m = self._m()
        mesa = (self._mesa(q, f"mesa_{m}", 3, "silla_alta", ("mapa_mesa", "candelabro_mesa", "pergaminos", "tintero",
                                                             "libros_mesa"), prob_silla=0.95)
                or self._mesa(q, f"mesa_{m}", 2, "silla_alta", ("mapa_mesa", "candelabro_mesa", "pergaminos")))
        if mesa:
            self._colgar(q, mesa[len(mesa) // 2], "arana_oro")
        self._contra(q, "esfera_armilar", rincon=True)
        self._contra(q, "candelabro_pie_oro", alto=2, rincon=True, mira=False)
        self._contra(q, self._estanteria(), alto=2, apilar=2, mira=False, encima=("libros",))
        self._en_pared(q, "estandarte_puerto", 2, alto=2, poner_en=1)
        self._en_pared(q, "estandarte_puerto", 2, alto=2, poner_en=1)
        self._en_pared(q, self._azar(G.TAPICES), 1, ancho=2, alto=2)

    def _c_capilla(self, q):
        """La capilla de las habitaciones: el altar contra la pared mas lejos de la puerta, el tapiz dorado encima, los
        candelabros de pie a los lados, dos filas de bancos mirando al altar y velas."""
        alt = self._contra(q, "altar_piedra", forzar=True, lejos=self.puerta_local)
        if not alt:
            return self._c_sala(q)
        c, n = alt
        da, dv = G.LOCAL[G.CONTRA[n]]
        for lado in G.LADOS_DE[n]:
            la, lv = G.LOCAL[lado]
            self._junto(q, (c[0] + la, c[1] + lv), "candelabro_pie_oro", alto=2)
        for k in (3, 5):
            fila = (c[0] + da * k, c[1] + dv * k)
            for lado in G.LADOS_DE[n]:
                la, lv = G.LOCAL[lado]
                for i in (1, 2):
                    self._junto(q, (fila[0] + la * i, fila[1] + lv * i), "banco_caoba", props={"facing": self.d(n)})
        self._en_pared(q, "tapiz_dorado", 1, ancho=2, alto=2, cerca=c)
        for _ in range(2):
            sitio = self._azar(sorted(q.celdas - q.ocup - q.res))
            if sitio:
                self._junto(q, sitio, "vela_blanca", props={"velas": int(self.r.integers(2, 5))})

    def _c_tesoreria(self, q):
        """La tesoreria (detras de su reja): arcones del tesoro contra las paredes, la mesa del tesorero con monedas, lingotes,
        el libro de cuentas, el caliz y el reloj de arena, la alacena y cajas."""
        for _ in range(3):
            self._contra(q, "arcon_oro", props={"abierto": "false", "brilla": "false"}, forzar=True)
        m = self._m()
        self._mesa(q, f"mesa_{m}", 2, "silla_alta", ("monedas", "lingotes", "libros_mesa", "candelabro_mesa", "caliz",
                                                     "reloj_arena"), sillas_min=1)
        self._contra(q, f"alacena_{m}", encima=("caliz", "monedas"))
        self._contra(q, "caja", mira=False, apilar=2, alto=2)

    def _c_cocina_castillo(self, q):
        """Las cocinas: las mesas de trabajo (comida, jarras, velas), alacenas, el caldero, barriles, el barril en su burro,
        sacos, cestas, vasijas y los estantes (el hogar lo pone `hogar`)."""
        m = self._m()
        (self._mesa(q, f"mesa_{m}", 3, None, ("comida_mesa", "jarra_copas", "velas_derretidas"), sillas_min=0)
         or self._mesa(q, f"mesa_{m}", 2, None, ("comida_mesa", "jarra_copas"), sillas_min=0))
        self._contra_largo(q, f"mesa_{m}", 2, mira=False, encima=("comida_mesa", "velas_derretidas", "jarra_copas"))
        self._contra(q, f"alacena_{m}", encima=("jarra_copas", "velas_derretidas"))
        self._contra(q, "caldero", mira=False)
        self._contra(q, self._azar(("barril", "barril_viejo")), props={"axis": "y"}, mira=False, rincon=True)
        self._contra(q, "barril_tumbado")
        self._contra(q, "sacos")
        self._contra(q, "cesta")
        self._contra(q, "vasijas", rincon=True)
        self._en_pared(q, "estante_pared", 1)
        self._en_pared(q, "estante_pared", 1)

    def _c_torre(self, q):
        """Un piso de una torre: lo de los centinelas (un jergon, un barril con la vela, cajas, la mesa, el armero y un
        escudo)."""
        m = self._m()
        self._contra(q, "jergon")
        self._contra(q, self._azar(("barril", "barril_viejo")), props={"axis": "y"}, mira=False, encima=("velas_derretidas",))
        self._contra(q, self._azar(("caja", "caja_vieja")), mira=False, apilar=int(self.r.integers(1, 3)), alto=2)
        self._contra(q, f"mesa_{m}", encima=("velas_derretidas", "jarra_copas"))
        if self.r.random() < 0.6:
            self._contra(q, "armero", alto=2)
        self._en_pared(q, "escudo_pared", 1)


# ------------------------------------------------------------------------------------------------ los cuartos
def inundar(c, ini, y, lim, max_celdas=180, alto=2, bloqueo=None):
    """Las celdas a la altura y que se llegan andando desde `ini` (aire hasta y + alto - 1), dentro de `lim` (x0, x1, z0, z1)
    y sin pasar por las de `bloqueo`; None si pasan de `max_celdas` (no es un cuarto: es un pasillo o una sala)."""
    x0, x1, z0, z1 = lim
    if not all(c.get(ini[0], y + k, ini[1]) == "minecraft:air" for k in range(alto)):
        return None
    vistas, pila = {ini}, [ini]
    while pila:
        x, z = pila.pop()
        for dx, dz in DIRS.values():
            q = (x + dx, z + dz)
            if q in vistas or not (x0 <= q[0] <= x1 and z0 <= q[1] <= z1) or (bloqueo and q in bloqueo):
                continue
            if all(c.get(q[0], y + k, q[1]) == "minecraft:air" for k in range(alto)):
                vistas.add(q)
                pila.append(q)
                if len(vistas) > max_celdas:
                    return None
    return vistas


def cuartos(c):
    """Los cuartos de las alas del cuerpo: detras de cada puerta (la mitad de abajo; el cuarto queda al otro lado de su
    `facing`), lo que se llega andando sin pasar por otra puerta. Devuelve [{F, celdas, puertas: [(x, z, facing)]}]."""
    x0, x1, z0, z1 = C.CUERPO
    out = []
    for F in PISOS:
        y = F + 1
        de = {}
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                e = c.get(x, y, z)
                if _id(e) not in PUERTAS_CUARTO or _prop(e, "half") != "lower":
                    continue
                f = _prop(e, "facing")
                dx, dz = DIRS[OPUESTO[f]]
                s = (x + dx, z + dz)
                if s in de:
                    de[s]["puertas"].append((x, z, f))
                    continue
                cel = inundar(c, s, y, (x0, x1, z0, z1))
                if not cel:
                    continue
                cu = {"F": F, "celdas": cel, "puertas": [(x, z, f)]}
                for q in cel:
                    de[q] = cu
                out.append(cu)
    return out


def ala_de(cel):
    """El ala de un cuarto (por donde cae su centro respecto del claustro)."""
    c0, c1, d0, d1 = C.CLAUSTRO
    mx = sum(x for x, z in cel) / len(cel)
    mz = sum(z for x, z in cel) / len(cel)
    if mz < d0:
        return "N"
    if mz > d1:
        return "S"
    return "W" if mx < c0 else "E"


def tipo_de(c, cu, i):
    """El tipo de cada cuarto segun el piso y el ala (i: el numero del cuarto en su piso y su ala)."""
    F, ala, n = cu["F"], cu["ala"], len(cu["celdas"])
    if any(_id(c.get(x, F + 1, z)) == "puerta_reja" for (x, z, f) in cu["puertas"]):
        return "tesoreria"
    if F == S:
        if ala == "N":
            return ("cocina_castillo", "cocina_castillo", "almacen", "almacen")[i % 4]
        if ala == "W":
            return "guardia" if n > 50 else "armeria"
        if ala == "E":
            return ("almacen", "armeria", "almacen", "cuartel", "almacen", "cuartel", "armeria")[i % 7]
        return "cuartel"
    if F in (305, 313):
        return ("sala", "estudio", "consejo", "capilla", "sala", "armeria", "estudio", "sala")[(i + F // 8) % 8]
    if F in (321, 329):
        return ("estudio", "biblioteca", "sala", "estudio", "biblioteca")[(i + F // 8) % 5]
    if F in (337, 345, 353):
        return ("dormitorio_noble", "dormitorio_noble", "sala", "dormitorio_noble", "estudio")[(i + F // 8) % 5]
    return ("dormitorio_pobre", "dormitorio_pobre", "almacen", "dormitorio_pobre")[i % 4]


def amueblar_cuartos(c):
    """Amuebla cada cuarto de las alas con su tipo y lo deja abandonado (polvo y telaranas)."""
    cus = cuartos(c)
    cuenta = {}
    hechos = {}
    for k, cu in enumerate(cus):
        cu["ala"] = ala_de(cu["celdas"])
        i = cuenta.get((cu["F"], cu["ala"]), 0)
        cuenta[(cu["F"], cu["ala"])] = i + 1
        tipo = tipo_de(c, cu, i)
        noble = cu["F"] >= 337 and tipo != "dormitorio_pobre"
        s = Sala(c, 7919 * k + cu["F"], noble=noble)
        res = []
        for (x, z, f) in cu["puertas"]:
            dx, dz = DIRS[OPUESTO[f]]
            for t in (1, 2):
                q = (x + dx * t, z + dz * t)
                if q in cu["celdas"]:
                    res.append(q)
        yq = cu["F"] + 1
        cel = {p for p in cu["celdas"] if (p[0], p[1], yq) not in getattr(c, "hogar_boca", ())}
        res += [p for p in sorted(cel) if (p[0], p[1], yq) in getattr(c, "hogar_delante", ())]
        q = s.cuarto(cel, res, cu["F"] + 1, cu["F"] + 8, tipo)
        getattr(s, "_c_" + tipo)(q)
        s._abandono(q)
        if s.r.random() < 0.3:
            restos(c, s, q, 1 + int(s.r.integers(0, 2)))
        hechos[tipo] = hechos.get(tipo, 0) + 1
        if tipo in ("dormitorio_noble", "dormitorio_pobre", "consejo", "capilla", "cocina_castillo", "guardia", "biblioteca",
                    "cuartel", "tesoreria", "estudio", "armeria", "almacen") and "cuarto_" + tipo not in c.sitios:
            mx = sum(x for x, z in cu["celdas"]) // len(cu["celdas"])
            mz = sum(z for x, z in cu["celdas"]) // len(cu["celdas"])
            c.sitios["cuarto_" + tipo] = (mx, cu["F"] + 1, mz, cu["puertas"][0])
    return hechos


def restos(c, s, q, n):
    """n cosas de los muertos o de la ultima pelea por el suelo libre de un cuarto (huesos, calaveras, escudos rotos, espadas
    clavadas, yelmos, flechas, sangre): sin choque, nunca delante de las puertas."""
    libres = sorted(q.celdas - q.ocup - q.res)
    bolsa = [b for b, w in RESTOS for _ in range(w)]
    for _ in range(n):
        if not libres:
            return
        cel = libres.pop(int(s.r.integers(0, len(libres))))
        if not s._aire(cel, q.y) or s.que(cel[0], cel[1], q.y - 1) in ("minecraft:air", "#nada"):
            continue
        b = bolsa[int(s.r.integers(0, len(bolsa)))]
        pr = {"facing": ("north", "east", "south", "west")[int(s.r.integers(0, 4))]} if b in CON_FACING else {}
        s.pon(cel[0], cel[1], q.y, b, **pr)


# ------------------------------------------------------------------------------------------------ el hogar
def hogar(c, xc, F, z_dentro, hacia, fuego=True):
    """Un hogar en un muro de fuera (que corre a lo largo de x; el cuarto, hacia `hacia`, north o south): la boca de 3 de
    ancho y 2 de alto metida uno en el muro, con su lecho de ladrillo y el fuego (o la ceniza, si esta apagado), las jambas de
    piedra labrada que salen uno, la repisa (una cornisa) y la campana encima."""
    dz = DIRS[hacia][1]
    zm = z_dentro - dz                 # la primera hilada del muro
    # (la boca no es del cuarto: nada dentro; y lo de delante, libre)
    if not hasattr(c, "hogar_boca"):
        c.hogar_boca, c.hogar_delante = set(), set()
    for x in range(xc - 1, xc + 2):
        c.hogar_boca.add((x, zm, F + 1))
        c.hogar_delante.add((x, z_dentro, F + 1))
        c.hogar_delante.add((x, z_dentro + dz, F + 1))
    for x in range(xc - 1, xc + 2):
        c.pon(x, F, zm, "ladrillo_cocido")
        c.pon(x, F + 1, zm, "minecraft:air")
        c.pon(x, F + 2, zm, "minecraft:air")
        c.pon(x, F + 3, zm, L)
    if fuego:
        c.pon(xc, F + 1, zm, "fuego")
    else:
        c.pon(xc, F + 1, zm, "capa_ceniza", layers="1")
    for x in (xc - 2, xc + 2):
        for y in (F + 1, F + 2):
            c.pon(x, y, z_dentro, L)
    for x in range(xc - 2, xc + 3):
        c.pon(x, F + 3, z_dentro, f"{L}_cornisa", facing=hacia)
    for x in range(xc - 1, xc + 2):
        for y in (F + 4, F + 5):
            c.pon(x, y, z_dentro, L if y == F + 4 or x == xc else P)
    # sobre la repisa, velas y una jarra
    c.pon(xc - 2, F + 4, z_dentro, "velas_derretidas")
    c.pon(xc + 2, F + 4, z_dentro, "jarra_copas", facing=OPUESTO[hacia])


def hogares(c):
    """Los hogares: dos en las cocinas (la planta baja del ala del norte) y el del gran salon (en el muro del norte, entre dos
    ventanas)."""
    z0 = C.CUERPO[2]
    zin = z0 + 3                       # la primera fila de dentro del ala del norte
    for xc in (10797, 10806):
        hogar(c, xc, S, zin, "south")
    hogar(c, 10814, 305, zin, "south")


# ------------------------------------------------------------------------------------------------ las salas grandes
def sala_grande(c, celdas, res, y, techo, semilla, noble=True):
    """El `Sala` y el `Cuarto` de una sala grande (para amueblarla con las ayudas de lo gotico)."""
    s = Sala(c, semilla, noble=noble)
    q = s.cuarto(celdas, res, y, techo, "sala")
    return s, q


def celdas_rect(c, xa, xb, za, zb, y, alto=2):
    return {(x, z) for x in range(xa, xb + 1) for z in range(za, zb + 1)
            if all(c.get(x, y + k, z) == "minecraft:air" for k in range(alto))}


def gran_salon(c):
    """El gran salon de banquetes (el ala del norte, plantas 1 y 2): la mesa larga del banquete de punta a punta con las
    sillas de respaldo alto a los dos lados y la del senor en la cabecera (el trono de piedra), lo del banquete encima (velas,
    candelabros, pan y queso, jarras y copas), el hogar, tres aranas grandes doradas (en lugar de las pequenas), tapices,
    estandartes, armaduras y candelabros de pie; y abandonado."""
    c0, c1, d0, d1 = C.CLAUSTRO
    xa, xb, za, zb = c0 - 2, c1 + 2, C.CUERPO[2] + 3, d0 - 4
    F, y = 305, 306
    zt = (za + zb) // 2
    # las aranas pequenas de antes, fuera (y sus cadenas), y las grandes, mas bajas
    for xl in range(xa + 5, xb - 3, 9):
        c.pon(xl, F + 15, zt, "minecraft:air")
        c.pon(xl, F + 14, zt, "minecraft:air")
    for xl in (xa + 9, (xa + xb) // 2, xb - 9):
        for yy in range(F + 12, F + 16):
            c.pon(xl, yy, zt, "cadena_hierro", axis="y")
        c.pon(xl, F + 11, zt, "arana_grande_oro")
    # la mesa del banquete y las sillas
    x0m, x1m = xa + 4, xb - 4
    for x in range(x0m, x1m + 1):
        c.pon(x, y, zt, "mesa_caoba")
    s = Sala(c, 4242, noble=True)
    cosas = ("candelabro_mesa", "comida_mesa", "jarra_copas", "velas_derretidas", "caliz", "comida_mesa", "jarra_copas")
    for k, x in enumerate(range(x0m, x1m + 1)):
        if k % 4 == 1:
            c.pon(x, y + 1, zt, "candelabro_mesa", facing="north")
        elif s.r.random() < 0.7:
            b = cosas[int(s.r.integers(0, len(cosas)))]
            if b in ("comida_mesa", "jarra_copas", "candelabro_mesa"):
                c.pon(x, y + 1, zt, b, facing=("north", "south", "east", "west")[int(s.r.integers(0, 4))])
            else:
                c.pon(x, y + 1, zt, b)
        for (dz, cara) in ((-1, "south"), (1, "north")):
            if s.r.random() < 0.85:
                c.pon(x, y, zt + dz, "silla_alta", facing=cara)
    c.pon(x1m + 1, y, zt, "trono_piedra", facing="west")
    c.pon(x0m - 1, y, zt, "silla_alta", facing="east")
    # lo demas, con las ayudas de lo gotico: tapices, estandartes, armaduras, candelabros de pie, escudos
    cel = celdas_rect(c, xa, xb, za, zb, y)
    res = {(x, z) for x in range(xa, xb + 1) for z in (zb - 1, zb, zb + 1)} | \
          {(x, z) for x in range(x0m - 2, x1m + 3) for z in range(zt - 1, zt + 2)} | \
          {(x, z) for (x, z, yy) in getattr(c, "hogar_delante", ()) if yy == y}
    s, q = sala_grande(c, cel, sorted(res & cel), y, F + 16, 4243)
    q.ocup |= {(x - min(x for x, z in cel), max(z for x, z in cel) - z) for x in range(x0m - 1, x1m + 2)
               for z in range(zt - 1, zt + 2)}
    for _ in range(4):
        s._en_pared(q, s._azar(G.TAPICES), 2, ancho=2, alto=2)
    for _ in range(4):
        s._en_pared(q, "estandarte_puerto", 6, alto=2, poner_en=1)
    for _ in range(3):
        s._en_pared(q, "escudo_pared", 3)
    for _ in range(4):
        s._contra(q, "armadura", alto=2, forzar=True)
    for _ in range(4):
        s._contra(q, "candelabro_pie_oro", alto=2, rincon=True, mira=False, forzar=True)
    s._contra(q, "alacena_caoba", encima=("caliz", "jarra_copas"), forzar=True)
    s._abandono(q, polvo=0.8)
    c.sitios["gran_salon_mesa"] = (x0m, y, zt)


def biblioteca(c):
    """La biblioteca (el ala del sur, plantas 3 y 4, con su galeria): abajo, estanterias de tres alturas contra los muros
    (tambien bajo la galeria), mesas de lectura con sillas de respaldo alto, libros, candelabros y velas, atriles, el
    escritorio y la esfera armilar; tres aranas grandes de hierro (en lugar de las pequenas); en la galeria, estanterias contra
    el muro de fuera; libros por el suelo y polvo."""
    c0, c1, d0, d1 = C.CLAUSTRO
    xa, xb, za, zb = c0 - 2, c1 + 2, d1 + 4, C.CUERPO[3] - 3
    F, y = 321, 322
    zl = za + 2
    for xl in range(xa + 5, xb - 3, 9):
        c.pon(xl, F + 15, zl, "minecraft:air")
        c.pon(xl, F + 14, zl, "minecraft:air")
    for xl in (xa + 9, (xa + xb) // 2, xb - 9):
        for yy in range(F + 12, F + 16):
            c.pon(xl, yy, zl, "cadena_hierro", axis="y")
        c.pon(xl, F + 11, zl, "arana_grande")
    # abajo
    cel = celdas_rect(c, xa, xb, za, zb, y)
    zpm = -4198                                       # el medio del pasillo, por donde se entra a la biblioteca
    res = {(x, z) for x in (xa, xa + 1, xb - 1, xb) for z in range(zpm - 1, zpm + 2)}
    res |= {(xa, zb - 3), (xa, zb - 4), (xa + 1, zb - 4)}     # el pie de la escalera de la galeria
    s, q = sala_grande(c, cel, sorted(res & cel), y, F + 7, 3210)
    for _ in range(3):
        mesa = s._mesa(q, "mesa_caoba", 2, "silla_alta", ("libros_mesa", "candelabro_mesa", "mapa_mesa", "velas_derretidas",
                                                           "pergaminos", "tintero"), prob_silla=0.8)
        if not mesa:
            break
    # (antes que las estanterias: si no, no les quedan sitios)
    for _ in range(3):
        s._contra(q, "candelabro_pie", alto=2, mira=False, forzar=True)
    s._contra(q, "esfera_armilar", rincon=True, forzar=True)
    for _ in range(16):
        s._contra(q, s._azar(("estanteria_caoba", "estanteria_caoba", "estanteria_polvo", "estanteria_vacia")), alto=3,
                  apilar=3, mira=False, forzar=True)
    s._contra(q, "atril", forzar=True)
    s._contra(q, "atril", forzar=True)
    s._contra(q, "escritorio", forzar=True)
    libros_por_el_suelo(s, q, 6)
    s._abandono(q)
    # la galeria
    yg = F + 9
    cel = celdas_rect(c, xa, xb, zb - 2, zb, yg)
    res = {(x, z) for x in range(xa, xa + 10) for z in range(zb - 2, zb + 1)}
    s, q = sala_grande(c, cel, sorted(res & cel), yg, F + 16, 3211)
    for _ in range(10):
        s._contra(q, s._azar(("estanteria_caoba", "estanteria_polvo", "estanteria_vacia")), alto=3, apilar=3, mira=False,
                  forzar=True)
    s._contra(q, "atril", forzar=True)
    libros_por_el_suelo(s, q, 3)
    s._abandono(q)
    c.sitios["biblioteca_mesas"] = ((xa + xb) // 2, y, (za + zb) // 2)


def libros_por_el_suelo(s, q, n):
    """Libros caidos por el suelo libre (las pilas, de una a tres)."""
    libres = sorted(q.celdas - q.ocup - q.res)
    for _ in range(n):
        if not libres:
            return
        cel = libres.pop(int(s.r.integers(0, len(libres))))
        if s._aire(cel, q.y):
            s.pon(cel[0], cel[1], q.y, "libros", cuantos=int(s.r.integers(1, 4)))


def trono(c):
    """La sala del trono (jefe 2): el trono real (hecho en Blender) en lugar del de oro, las aranas grandes doradas colgadas
    mas bajo, candelabros de pie dorados a los lados del trono y a lo largo de las dos filas de columnas, tapices en el muro
    del norte, un estandarte desgarrado y los restos de la ultima pelea por el suelo (huesos, armas, escudos y sangre); y
    abandonado."""
    c0, c1, d0, d1 = C.CLAUSTRO
    zs = -4231
    zc = (d0 + zs) // 2
    c.pon(c1 - 1, 309, zc, "trono_real", facing="west")
    for x in range(c0 + 7, c1 - 4, 9):              # tres: la ultima, delante del estrado
        for yy in range(330, 345):
            c.pon(x, yy, zc, "cadena_hierro", axis="y")
        c.pon(x, 329, zc, "arana_grande_oro")
    for dz in (-2, 2):
        c.pon(c1 - 1, 309, zc + dz, "candelabro_pie_oro")
    filas = (d0 + 6, zs - 6)
    for x in range(c0 + 4, c1 - 5, 6):
        c.pon(x, 306, filas[0] + 2, "candelabro_pie_oro")
        c.pon(x, 306, filas[1] - 1, "candelabro_pie_oro")
    c.pon(c1, 316, zc + 3, "estandarte_roto", facing="west")
    cel = celdas_rect(c, c0, c1 - 8, d0, zs, 306)
    res = {(x, z) for x in range(c0, c1 - 7) for z in range(zc - 1, zc + 2)}
    s, q = sala_grande(c, cel, sorted(res & cel), 306, 321, 3060)
    for _ in range(3):
        s._en_pared(q, s._azar(("tapiz_rojo", "tapiz_dorado", "tapiz_negro")), 4, ancho=2, alto=2)
    restos(c, s, q, 22)
    s._abandono(q, polvo=0.7)
    c.sitios["trono_restos"] = (c0 + 8, 306, zc + 4)


def capilla(c):
    """La capilla del patio: candelabros de pie dorados a los lados del altar y por la nave, la arana grande dorada (en lugar
    de las pequenas), velas en las gradas del presbiterio y abandonada."""
    xa, xb, za, zb = 10730, 10771, -4140, -4124
    zc = (za + zb) // 2
    for z in (za + 2, zb - 2):
        c.pon(xb - 4, S + 3, z, "candelabro_pie_oro")
    for x in range(xa + 5, xb - 8, 8):
        for z in (za + 2, zb - 2):
            if c.get(x, S + 1, z) == "minecraft:air" and c.get(x, S + 2, z) == "minecraft:air" and \
                    _id(c.get(x, S, z)) in ("suelo_ajedrez", L):
                c.pon(x, S + 1, z, "candelabro_pie_oro")
    for x in range(xa + 2, xb - 1):
        for z in range(za + 2, zb - 1):
            for y in range(S + 6, S + 17):
                if _id(c.get(x, y, z)) == "arana_oro":
                    c.pon(x, y, z, "cadena_hierro", axis="y")
                    c.pon(x, y - 1, z, "cadena_hierro", axis="y")
                    c.pon(x, y - 2, z, "arana_grande_oro")
    for z in (zc - 4, zc + 4):
        c.pon(xb - 5, S + 2, z, "vela_blanca", velas="3")
    cel = celdas_rect(c, xa + 2, xb - 6, za + 2, zb - 2, S + 1)
    res = {(x, z) for x in range(xa + 2, xb - 5) for z in range(zc - 1, zc + 2)}
    s, q = sala_grande(c, cel, sorted(res & cel), S + 1, S + 12, 2970)
    s._abandono(q, polvo=0.6)


# ------------------------------------------------------------------------------------------------ el claustro
def claustro(c):
    """El jardin del claustro (la mitad del sur), abandonado: los andadores de losas (alrededor y en cruz), la fuente de en
    medio (el pilon de 5 x 5 con agua, lenteja y la estatua de la orante sobre su pedestal), un arbol en cada cuarto (robles
    y fresnos), setos, bancos de cara a la fuente, hierba alta, helechos y flores y hiedra por los muros; y las tres puertas
    desde los pasillos de la planta baja (del oeste, del este y del sur), en lugar de una ventana cada una."""
    c0, c1, d0, d1 = C.CLAUSTRO
    za, zb = -4227, d1
    xm, zm = (c0 + c1) // 2, (za + zb) // 2
    s = Sala(c, 2971)
    r = s.r
    # el suelo: los andadores y la tierra del jardin
    for x in range(c0, c1 + 1):
        for z in range(za, zb + 1):
            borde = min(x - c0, c1 - x, z - za, zb - z)
            cruz = abs(x - xm) <= 1 or abs(z - zm) <= 1
            if borde <= 1 or cruz:
                c.pon(x, S, z, "losas_puerto")
                c.pon(x, S + 1, z, "minecraft:air")
                c.pon(x, S + 2, z, "minecraft:air")
            else:
                c.pon(x, S, z, "hierba_verde")
                for y in range(S + 1, S + 4):
                    c.pon(x, y, z, "minecraft:air")
    # la fuente: el pilon de 5 x 5 con su borde, el agua con lenteja y la estatua sobre su pedestal
    for x in range(xm - 3, xm + 4):
        for z in range(zm - 3, zm + 4):
            borde = max(abs(x - xm), abs(z - zm)) == 3
            if borde:
                c.pon(x, S, z, L)
                c.pon(x, S + 1, z, f"{L}_losa", type="bottom")
            else:
                c.pon(x, S - 1, z, L)
                c.pon(x, S, z, "minecraft:water")
                c.pon(x, S + 1, z, "minecraft:air")
                if max(abs(x - xm), abs(z - zm)) == 2 and r.random() < 0.35:
                    c.pon(x, S + 1, z, "lenteja_agua")
    for y in (S, S + 1):
        c.pon(xm, y, zm, L)
    c.pon(xm, S + 2, zm, "estatua_orante", facing="north")
    # los arboles: uno en cada cuarto del jardin
    for (ax, az, esp) in ((xm - 8, zm - 6, "roble"), (xm + 8, zm - 6, "ceniza"), (xm - 8, zm + 6, "ceniza"),
                          (xm + 8, zm + 6, "roble")):
        arbolito(c, ax, az, esp, r)
    # setos a lo largo de la cruz (de hojas, con huecos) y bancos de cara a la fuente
    for x in range(c0 + 3, c1 - 2):
        for z in (zm - 2, zm + 2):
            if abs(x - xm) > 4 and c.get(x, S + 1, z) == "minecraft:air" and _id(c.get(x, S, z)) == "hierba_verde" \
                    and C.ruido(x, 6, z) < 0.8:
                c.pon(x, S + 1, z, "hojas_roble")
    for z in range(za + 3, zb - 2):
        for x in (xm - 2, xm + 2):
            if abs(z - zm) > 4 and c.get(x, S + 1, z) == "minecraft:air" and _id(c.get(x, S, z)) == "hierba_verde" \
                    and C.ruido(x, 7, z) < 0.8:
                c.pon(x, S + 1, z, "hojas_roble")
    for (bx, bz, cara) in ((xm, zm - 5, "south"), (xm, zm + 5, "north"), (xm - 5, zm, "east"), (xm + 5, zm, "west")):
        for d in (-1, 1):
            x, z = (bx + d, bz) if cara in ("south", "north") else (bx, bz + d)
            if _id(c.get(x, S, z)) == "losas_puerto":
                c.pon(x, S + 1, z, "banco_caoba", facing=cara)
    # lo que crece (abandonado): hierba alta, helechos y flores en lo verde; hiedra por los muros
    for x in range(c0, c1 + 1):
        for z in range(za, zb + 1):
            if _id(c.get(x, S, z)) != "hierba_verde" or c.get(x, S + 1, z) != "minecraft:air":
                continue
            u = r.random()
            if u < 0.38:
                c.pon(x, S + 1, z, "hierba_alta_verde")
            elif u < 0.46:
                c.pon(x, S + 1, z, "helecho")
            elif u < 0.53:
                c.pon(x, S + 1, z, s._azar(("flores_prado", "flores_luna", "flores_ceniza")))
            elif u < 0.57:
                c.pon(x, S + 1, z, "hojarasca_roble")
    for x in range(c0, c1 + 1):
        for z in range(za, zb + 1):
            for (dx, dz, cara) in ((-1, 0, "west"), (1, 0, "east"), (0, 1, "south")):
                xx, zz = x + dx, z + dz
                if c0 <= xx <= c1 and za <= zz <= zb:
                    continue
                if C.ruido(x, 9, z) > 0.42:
                    continue
                alto = 3 + int(C.ruido(x, 10, z) * 6)
                for y in range(S + 1, S + 1 + alto):
                    if c.get(x, y, z) == "minecraft:air" and _id(c.get(xx, y, zz)) in LLENOS:
                        pr = {k: "false" for k in ("north", "east", "south", "west", "up")}
                        pr[cara] = "true"
                        c.pon(x, y, z, "hiedra", **pr)
    # las tres puertas desde los pasillos (en lugar de la ventana de en medio de cada lado)
    for (x0_, x1_, z0_, z1_) in ((c0 - 3, c0 - 1, -4215, -4213), (c1 + 1, c1 + 3, -4215, -4213),
                                 (xm - 1, xm + 1, d1 + 1, d1 + 3)):
        for x in range(x0_, x1_ + 1):
            for z in range(z0_, z1_ + 1):
                c.pon(x, S, z, "losas_puerto")
                for y in range(S + 1, S + 5):
                    c.pon(x, y, z, "minecraft:air")
                c.pon(x, S + 5, z, L)
    c.sitios["claustro"] = (xm - 6, S + 1, zm - 9)


def arbolito(c, x, z, esp, r):
    """Un arbol de jardin (de 5 a 7 de tronco): el tronco, la copa redonda e irregular y racimos en el borde (sin islas: lo
    que no toca el resto, fuera)."""
    g = S
    alto = int(r.integers(4, 6))
    for y in range(g + 1, g + 1 + alto):
        c.pon(x, y, z, f"tronco_{esp}", axis="y")
    yc = g + alto + 1
    rad = 3.2
    puestas = set()
    for dx in range(-4, 5):
        for dy in range(-2, 4):
            for dz in range(-4, 5):
                d = math.sqrt(dx * dx + (dy * 1.5) ** 2 + dz * dz) + 0.8 * (C.ruido(x + dx, yc + dy, z + dz) - 0.5)
                xx, yy, zz = x + dx, yc + dy, z + dz
                if not _libre(c, xx, yy, zz):
                    continue
                if d <= rad:
                    puestas.add((xx, yy, zz))
    unidas, pila = set(), [p for p in puestas if abs(p[0] - x) + abs(p[2] - z) <= 1 and p[1] <= yc]
    while pila:
        p = pila.pop()
        if p in unidas:
            continue
        unidas.add(p)
        for (ex, ey, ez) in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (p[0] + ex, p[1] + ey, p[2] + ez)
            if q in puestas and q not in unidas:
                pila.append(q)
    for p in unidas:
        c.pon(p[0], p[1], p[2], f"hojas_{esp}")
    for p in unidas:
        for (ex, ez) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (p[0] + ex, p[1], p[2] + ez)
            if q not in unidas and _libre(c, *q) and r.random() < 0.18 and p[1] > yc - 1:
                c.pon(q[0], q[1], q[2], f"racimo_{esp}")


# ------------------------------------------------------------------------------------------------ los pasillos
PASILLOS = (("N", 10794, 10830, -4259, -4257), ("S", 10794, 10830, -4199, -4197), ("W", 10791, 10793, -4256, -4200),
            ("E", 10831, 10833, -4256, -4200))


def pasillos(c):
    """Los pasillos de cada piso (salvo donde son parte de una sala grande): la alfombra por el medio (roja en los pisos de
    los nobles, gastada y a trozos en los demas), bancos, bustos y armaduras contra las paredes, jarrones que se rompen,
    tapices y escudos entre las puertas; y abandonados (polvo y telaranas)."""
    t0, t1, u0, u1 = C.TORRE
    for F in PISOS:
        for (ala, xa, xb, za, zb) in PASILLOS:
            if (ala == "N" and F in (305, 313)) or (ala == "S" and F in (321, 329)):
                continue
            y = F + 1
            cel = celdas_rect(c, xa, xb, za, zb, y)
            if len(cel) < 10:
                continue
            s = Sala(c, 9001 * F + ord(ala), noble=F >= 337)
            # lo de delante de las puertas y de las bocas (lo que da a otra cosa que no es pared), libre
            res = set()
            for (x, z) in cel:
                for dx, dz in DIRS.values():
                    q = (x + dx, z + dz)
                    if q in cel:
                        continue
                    e = c.get(q[0], y, q[1])
                    if e == "minecraft:air" or _id(e).startswith("puerta"):
                        res.add((x, z))
            q = s.cuarto(cel, sorted(res), y, F + 8, "pasillo")
            # la alfombra
            larga = (xb - xa) > (zb - za)
            if F >= 305:
                roja = F >= 337
                for (x, z) in cel:
                    medio = (z == (za + zb) // 2) if larga else (x == (xa + xb) // 2)
                    if medio and (roja or C.ruido(x, F, z) > 0.3):
                        c.pon(x, y, z, "alfombra_roja" if roja else "alfombra_raida")
            n = max(1, len(cel) // 30)
            for _ in range(n):
                s._contra(q, s._azar(("banco_caoba", "banco_negra")) if F >= 305 else "banco_negra", forzar=True)
            for _ in range(n):
                s._contra(q, s._azar(("busto", "armadura")), alto=2, forzar=True)
                s._contra(q, s._azar(("jarron", "jarron_grande", "urna_huesos")), mira=False, rincon=True, forzar=True)
            for _ in range(n):
                s._en_pared(q, s._azar(G.TAPICES), 1, ancho=2, alto=2)
                s._en_pared(q, s._azar(("escudo_pared", "espadas_pared", "cuadro_paisaje")), 2)
            s._abandono(q, polvo=0.6)
            if F == 337 and ala == "E":
                c.sitios["pasillo_noble"] = ((xa + xb) // 2, y, zb - 2)


# ------------------------------------------------------------------------------------------------ las torres
def torres(c):
    """En cada piso de cada torre (las de las murallas, las de las puertas y las de las esquinas del cuerpo, salvo las que
    llevan una escalera de caracol), lo de los centinelas y abandonado; la escalera de mano y los pasos, libres."""
    hechos = 0
    for k, (tx, tz, R) in enumerate(c.torres):
        lim = (int(tx - R), int(tx + R + 1), int(tz - R), int(tz + R + 1))
        for y in range(160, 520):
            if c.get(int(tx), y, int(tz)) not in ("minecraft:air",) or c.get(int(tx), y - 1, int(tz)) in ("minecraft:air", "#nada"):
                continue
            if _id(c.get(int(tx), y - 1, int(tz))) not in ("losas_puerto",):
                continue
            # con techo: nunca en una azotea (lo de encima del centro, algo macizo a menos de 12)
            if not any(not _libre(c, int(tx), y + k, int(tz)) for k in range(2, 12)):
                continue
            cel = inundar(c, (int(tx), int(tz)), y, lim, max_celdas=140)
            if not cel or len(cel) < 9:
                continue
            if any(_id(c.get(x, y + dy, z)).endswith("_escalera") and _id(c.get(x, y + dy, z)).startswith("losas_puerto")
                   for (x, z) in cel for dy in (0, 1, 2)):
                continue
            res = set()
            for (x, z) in cel:
                for dx, dz in DIRS.values():
                    q = (x + dx, z + dz)
                    e = c.get(q[0], y, q[1])
                    if q not in cel and (e == "minecraft:air" or _id(e).startswith("escalera_mano")):
                        res.add((x, z))
                if _id(c.get(x, y, z)).startswith("escalera_mano"):
                    res.add((x, z))
            # (la escalera de mano esta en una celda de la pared o de dentro: la de delante, libre)
            for (x, z) in list(cel):
                for dx, dz in DIRS.values():
                    if _id(c.get(x + dx, y, z + dz)).startswith("escalera_mano"):
                        res.add((x, z))
            s = Sala(c, 50021 * k + y)
            q = s.cuarto(cel, sorted(res), y, y + 7, "torre")
            s._c_torre(q)
            s._abandono(q)
            hechos += 1
            if "torre_cuarto" not in c.sitios and len(cel) >= 30 and 300 <= y <= 340:
                c.sitios["torre_cuarto"] = (int(tx), y, int(tz), int(R))
    return hechos


# ------------------------------------------------------------------------------------------------ la gran torre
# lo de cada piso de la gran torre (alrededor de su caracol): abajo la guardia, la armeria y el consejo de guerra; en medio
# los aposentos del senor; arriba los cuarteles y los almacenes; en lo mas alto, los centinelas
PISOS_TORRE = {305: "guardia", 313: "armeria", 321: "consejo", 329: "sala", 337: "estudio", 345: "biblioteca",
               353: "dormitorio_noble", 361: "almacen", 369: "sala", 377: "cuartel", 385: "guardia", 393: "armeria",
               401: "almacen", 409: "estudio", 417: "dormitorio_pobre", 425: "torre", 433: "almacen", 441: "cuartel",
               449: "armeria", 457: "torre", 465: "almacen", 473: "torre", 481: "torre", 489: "torre", 497: "torre"}


def gran_torre(c):
    """Los pisos de la gran torre, cada uno un cuarto alrededor de la escalera de caracol de en medio (el hueco de la
    escalera y lo de su alrededor, libres; tambien lo de delante de las puertas de los puentes y de las azoteas)."""
    t0, t1, u0, u1 = C.TORRE
    cx, cz = (t0 + t1) // 2, (u0 + u1) // 2
    fx, fz = cx + 0.5, cz + 0.5
    hechos = {}
    for F, tipo in sorted(PISOS_TORRE.items()):
        y = F + 1
        e, gr = (0, 3) if F < 369 else (1, 2) if F < 425 else (2, 2) if F < 473 else (4, 2)
        xa, xb, za, zb = t0 + e + gr, t1 - e - gr, u0 + e + gr, u1 - e - gr
        cel = set()
        for x in range(xa, xb + 1):
            for z in range(za, zb + 1):
                if math.hypot(x + 0.5 - fx, z + 0.5 - fz) < 4.6:
                    continue
                if c.get(x, y, z) == "minecraft:air" and c.get(x, y + 1, z) == "minecraft:air" \
                        and _id(c.get(x, F, z)) == "losas_puerto":
                    cel.add((x, z))
        if len(cel) < 16:
            continue
        res = {p for p in cel if math.hypot(p[0] + 0.5 - fx, p[1] + 0.5 - fz) < 6.3}
        for (x, z) in cel:
            for dx, dz in DIRS.values():
                q = (x + dx, z + dz)
                if q in cel:
                    continue
                e2 = c.get(q[0], y, q[1])
                if (_libre(c, q[0], y, q[1]) and math.hypot(q[0] + 0.5 - fx, q[1] + 0.5 - fz) >= 4.6) \
                        or _id(e2).startswith(("escalera_mano", "puerta")):
                    res.add((x, z))
        s = Sala(c, 60013 * F + 17, noble=tipo == "dormitorio_noble")
        q = s.cuarto(cel, sorted(res), y, F + 8, tipo)
        getattr(s, "_c_" + tipo)(q)
        s._abandono(q)
        if s.r.random() < 0.35:
            restos(c, s, q, 1 + int(s.r.integers(0, 2)))
        hechos[tipo] = hechos.get(tipo, 0) + 1
        if F in (321, 353, 441):
            c.sitios["gran_torre_%d" % F] = (cx, y, cz)
    return hechos


# ------------------------------------------------------------------------------------------------ el patio de armas
def patio(c):
    """El patio de armas (jefe 1): contra los muros, carros, barriles, cajas, fardos de paja, armeros y dianas (armaduras);
    junto a la puerta del oeste y al pie de la gran torre, los restos de la pelea; el centro, libre."""
    xa, xb, za, zb = 10724, 10764, -4258, -4150
    sx, sz = 10744, -4200
    y = S + 1
    cel = {(x, z) for x in range(xa, xb + 1) for z in range(za, zb + 1)
           if _libre(c, x, y, z) and _libre(c, x, y + 1, z) and _id(c.get(x, S, z)) in ("adoquin_puerto", "losas_puerto")}
    res = {(x, z) for (x, z) in cel if math.hypot(x - sx, z - sz) < 13 or abs(z - C.PM_Z) <= 4 or
           abs(z - (C.TORRE[2] + C.TORRE[3]) // 2) <= 4}
    s = Sala(c, 2972)
    q = s.cuarto(cel, sorted(res), y, y + 20, "patio")
    for b, n, pr, al in (("barril", 6, {"axis": "y"}, 1), ("barril_viejo", 4, {"axis": "y"}, 1), ("caja", 6, None, 2),
                         ("caja_vieja", 4, None, 1), ("fardo_paja", 5, {"axis": "y"}, 1), ("armero", 4, None, 2),
                         ("armadura", 4, None, 2), ("barril_tumbado", 2, None, 1)):
        for _ in range(n):
            s._contra(q, b, props=pr, mira=pr is None, apilar=al if b == "caja" else 1, alto=al, forzar=True)
    restos(c, s, q, 18)
    c.sitios["patio_restos"] = (xa + 6, y, C.PM_Z + 6)


# ------------------------------------------------------------------------------------------------ todo
def salas(c):
    hogares(c)
    trono(c)
    gran_salon(c)
    biblioteca(c)
    capilla(c)
    claustro(c)
    hechos = amueblar_cuartos(c)
    pasillos(c)
    n_t = torres(c)
    g_t = gran_torre(c)
    patio(c)
    print("salas: cuartos", hechos, "pisos de torres", n_t, "la gran torre", g_t)
