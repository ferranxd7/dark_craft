"""Las casas de la ciudad baja de la Ciudad Portuaria (parte 10q; respuestas 25, 27, 32 y 45 del formulario de 50: "casas de entramado
como en la imagen, amuebladas por dentro", "glicinias y flores", "chimeneas con humo", "faroles y ventanas encendidas de
noche", "tiendas con su letrero"; y "con un nivel de detalle extremo, que cuadre todo bien").

Una casa (`Casa`) se hace en una obra (`obra.py`) con su planta (la fachada en `xf`, de `za` a `za + ancho - 1` a lo largo de
la calle y `fondo` hacia dentro), hacia donde mira (`este` u `oeste`: todas dan a calles de norte a sur) y sus pisos:

- **la planta baja**, de piedra clara (`sillar_puerto`, la hilada de abajo a ratos musgosa), de 4 de alto, con la puerta
  pintada, ventanas con postigos, el farol de pared junto a la puerta y, si es tienda, el escaparate con su toldo, el
  mostrador, el letrero colgado y el genero en la calle;
- **los pisos de arriba** (1 a 3, de 3 de alto con el suelo de 1), de entramado de cal y roble (o de piedra, o enlucidos),
  con el voladizo de 1 sobre la calle sostenido por las cabezas de las vigas; las vigas de cada piso, ventanas emplomadas
  de 2 de alto (que se encienden de noche), postigos pintados y jardineras de geranios o petunias;
- **el tejado** de pizarra azul, empinado (2 de subida por 1), con el hastial a la calle (o el caballete a lo largo de la
  calle, a 1 por 1), aleros de 1 donde no hay vecino, la ventana del desvan y a veces la viga de la polea;
- **la chimenea** de piedra desde el hogar de la planta baja (con su fuego) hasta encima del tejado, con su remate de barro
  que echa humo;
- **por dentro**: el suelo de tablas (o de losas en la planta baja), la escalera de mano en un rincon de atras que sube por
  todos los pisos hasta el desvan, la mesa con sillas y velas, la estanteria, la alacena, barriles y cajas, el farol colgado
  del techo, la alfombra junto al hogar; arriba, la cama con su arcon, la mesita con la vela, un cuadro o un espejo; y en el
  desvan, cajas, sacos, barriles y paja;
- **la glicinia** en algunas: la que trepa junto a la puerta y la mata con racimos colgando bajo el voladizo.
"""
import numpy as np

OPUESTO = {"east": "west", "west": "east", "north": "south", "south": "north"}
SUELO = 66          # el bloque de arriba de la tira (se anda a 67)
Y0 = 67             # el primer bloque de las paredes de la planta baja

PINTURAS = ("azul", "verde", "roja")
TIENDAS = ("taberna", "pescaderia", "panaderia", "herreria", "tienda")


class Casa:
    def __init__(self, obra, xf, za, ancho, fondo, cara, pisos, rng, estilo="entramado", tejado="frontal", voladizo=1,
                 pintura="azul", tienda=None, libres=(False, False), glicinia=False, bandera=False, gallardete=False,
                 base=SUELO, puerta_delante=True, vista_atras=False, puerta_atras=True):
        self.o = obra
        self.xf, self.za, self.W, self.F = xf, za, ancho, fondo
        self.cara = cara                       # hacia donde da la fachada: "east" o "west"
        self.dentro = OPUESTO[cara]
        self.P = pisos
        self.rng = rng
        self.estilo = estilo
        self.tejado = tejado
        self.vol = voladizo if pisos > 0 else 0
        self.pintura = pintura
        self.tienda = tienda
        self.libres = libres                   # (lado norte libre, lado sur libre): aleros y ventanas en los lados
        self.glicinia = glicinia
        self.bandera = bandera and pisos >= 1     # estandartes de la ciudad colgados en el piso de arriba
        self.gallardete = gallardete               # el gallardete en la punta del hastial
        self.puestos = {}                      # (a, v, y) -> True: lo que ya esta puesto dentro (los muebles no se pisan)
        self.S = base                          # el bloque del suelo (se anda encima): la tira, 66; las gradas, la suya
        self.Y0 = base + 1
        self.puerta_delante = puerta_delante   # sin ella (las casas al borde de una grada), la de atras es la de entrar
        self.vista_atras = vista_atras         # la fachada de atras como la de delante (la que se ve desde el mar)
        self.puerta_atras = puerta_atras       # (parte 12c) sin ella, si detras el suelo no queda a la altura del de la casa
        self.y_alero = base + 5 + 4 * pisos

    # ------------------------------------------------------------------ coordenadas
    def X(self, v):
        return self.xf - v if self.cara == "east" else self.xf + v

    def Z(self, a):
        return self.za + a

    def pon(self, a, v, y, bloque, **props):
        self.o.poner(self.X(v), y, self.Z(a), bloque, **props)

    def get(self, a, v, y):
        return self.o.get(self.X(v), y, self.Z(a))

    def lado_a(self, signo):
        """La direccion del mundo hacia donde crece (+1) o mengua (-1) a (a lo largo de la fachada: el sur o el norte)."""
        return "south" if signo > 0 else "north"

    def ys(self, k):
        """El primer bloque de las paredes del piso k (0 la planta baja)."""
        return self.Y0 if k == 0 else self.S + 6 + 4 * (k - 1)

    def alto(self, k):
        return 4 if k == 0 else 3

    def suelo_de(self, k):
        """El bloque del suelo del piso k (la planta baja, el del terreno)."""
        return self.S if k == 0 else self.S + 5 + 4 * (k - 1)

    def frente(self, k):
        """La v de la pared de delante del piso k (con voladizo, los de arriba salen 1 a la calle)."""
        return -self.vol if k >= 1 else 0

    # ------------------------------------------------------------------ hacer
    def hacer(self):
        r = self.rng
        W, F = self.W, self.F
        # donde va cada cosa: la escalera de mano (rincon de atras), el hogar (en el otro lado), la puerta
        self.a_esc = W - 2 if r.random() < 0.5 else 1
        self.a_hog = 1 if self.a_esc == W - 2 else W - 2
        self.v_hog = max(2, min(F - 3, F // 2))
        self.a_puerta = W // 2 if W % 2 == 1 else W // 2 - (1 if r.random() < 0.5 else 0)
        if self.tienda and W >= 6:
            # la puerta a un lado y el escaparate al otro
            self.a_puerta = 1 if self.a_hog == W - 2 else W - 2
        self.ventanas = self.columnas_ventana(W)
        self.limpiar()
        self.planta_baja()
        for k in range(1, self.P + 1):
            self.piso(k)
        self.hacer_tejado()
        self.chimenea()
        self.escalera()
        self.amueblar()
        self.fuera()
        return self

    @staticmethod
    def columnas_ventana(W):
        """Las columnas de la fachada con ventana (simetricas): las que quedan a una distancia impar de la esquina mas
        cercana (W 5: 1 y 3; 6: 1 y 4; 7: 1, 3 y 5; 8: 1, 3, 4 y 6; 9: 1, 3, 5 y 7)."""
        return [a for a in range(1, W - 1) if min(a, W - 1 - a) % 2 == 1]

    def limpiar(self):
        """Aire dentro de toda la casa (de la planta baja al tejado) y el suelo."""
        W, F = self.W, self.F
        for k in range(0, self.P + 1):
            vf = self.frente(k)
            for a in range(0, W):
                for v in range(vf, F):
                    for y in range(self.ys(k), self.ys(k) + self.alto(k)):
                        self.pon(a, v, y, "minecraft:air")

    # ------------------------------------------------------------------ la planta baja
    def planta_baja(self):
        r = self.rng
        W, F = self.W, self.F
        piedra = "sillar_puerto"
        # el suelo: losas en las tiendas y junto al hogar, tablas en lo demas
        for a in range(1, W - 1):
            for v in range(1, F - 1):
                self.pon(a, v, self.S, "losas_puerto" if self.tienda or abs(v - self.v_hog) <= 1 and abs(a - self.a_hog) <= 1
                         else "madera_roble")
        # las paredes
        for y in range(self.Y0, self.Y0 + 4):
            for a in range(0, W):
                for v in (0, F - 1):
                    self.pon(a, v, y, "sillar_puerto_musgoso" if y == self.Y0 and r.random() < 0.3 else piedra)
            for v in range(1, F - 1):
                for a in (0, W - 1):
                    self.pon(a, v, y, "sillar_puerto_musgoso" if y == self.Y0 and r.random() < 0.3 else piedra)
        # la puerta de delante (dos bloques) y la de atras
        ap = self.a_puerta
        pt = f"madera_{self.pintura}_puerta"
        bisagra = "left" if r.random() < 0.5 else "right"
        self.pon(ap, 0, self.Y0, pt, facing=self.cara, half="lower", hinge=bisagra, open="false", powered="false")
        self.pon(ap, 0, self.Y0 + 1, pt, facing=self.cara, half="upper", hinge=bisagra, open="false", powered="false")
        self.puestos[(ap, 1, self.Y0)] = self.puestos[(ap, 1, self.Y0 + 1)] = True
        ab = W - 1 - ap if W - 1 - ap not in (self.a_esc,) else ap
        if ab in (0, W - 1):
            ab = ap
        self.a_puerta_atras = None
        if not self.vista_atras and self.puerta_atras:
            self.pon(ab, F - 1, self.Y0, "madera_roble_puerta", facing=self.dentro, half="lower", hinge="left", open="false",
                     powered="false")
            self.pon(ab, F - 1, self.Y0 + 1, "madera_roble_puerta", facing=self.dentro, half="upper", hinge="left",
                     open="false", powered="false")
            self.a_puerta_atras = ab
            self.puestos[(ab, F - 2, self.Y0)] = self.puestos[(ab, F - 2, self.Y0 + 1)] = True
        # las ventanas de la planta baja (de 2 de alto, a 68-69): delante en las columnas de ventana que no son la puerta
        if self.tienda and W >= 6:
            # el escaparate: de 2 o 3 de ancho al otro lado de la puerta, abierto con el mostrador por dentro
            lado = 1 if ap <= 1 else -1
            cols = [a for a in range(1, W - 1) if abs(a - ap) >= 2][:3] if lado > 0 else \
                [a for a in range(W - 2, 0, -1) if abs(a - ap) >= 2][:3]
            self.escaparate = sorted(cols)
            for a in self.escaparate:
                self.pon(a, 0, self.Y0, f"madera_{self.pintura}_losa", type="top")
                self.pon(a, 0, self.Y0 + 1, "minecraft:air")
                self.pon(a, 0, self.Y0 + 2, "minecraft:air")
        else:
            self.escaparate = []
            for a in self.ventanas:
                if abs(a - ap) >= 1:
                    for y in (self.Y0 + 1, self.Y0 + 2):
                        self.pon(a, 0, y, "ventana_puerto", facing=self.cara, encendida="false")
                    self.postigos(a, 0, (self.Y0 + 1, self.Y0 + 2), self.cara)
        # atras, una ventana pequena a cada lado (o todas, si la de atras es la fachada que se ve desde el mar)
        for a in (self.ventanas if self.vista_atras else self.ventanas[:1] + self.ventanas[-1:]):
            if a != self.a_puerta_atras and a != self.a_esc:
                for y in (self.Y0 + 1, self.Y0 + 2):
                    self.pon(a, F - 1, y, "ventana_puerto", facing=self.dentro, encendida="false")
                if self.vista_atras:
                    self.postigos(a, F - 1, (self.Y0 + 1, self.Y0 + 2), self.dentro, fuera=1)
        # en los lados libres, ventanas
        for lado, a_pared in ((0, 0), (1, W - 1)):
            if self.libres[lado]:
                for v in range(2, F - 2, 3):
                    if abs(v - self.v_hog) > 1:
                        for y in (self.Y0 + 1, self.Y0 + 2):
                            self.pon(a_pared, v, y, "ventana_puerto", facing=self.lado_a(1 if lado else -1), encendida="false")

    def postigos(self, a, v, ys, cara, fuera=-1):
        """Los postigos pintados de una ventana: trampillas abiertas contra la pared a los dos lados (si alli hay pared);
        `fuera`: hacia donde queda la calle (-1 delante, +1 detras)."""
        W = self.W
        for da in (-1, 1):
            aa = a + da
            if aa < 0 or aa > W - 1 or aa in self.ventanas and v != 0:
                continue
            if aa in self.ventanas or aa == self.a_puerta and v == 0 or aa in getattr(self, "escaparate", []):
                continue
            for y in ys:
                self.pon(aa, v + fuera, y, f"madera_{self.pintura}_trampilla", facing=cara, half="bottom", open="true",
                         powered="false", waterlogged="false")

    # ------------------------------------------------------------------ los pisos de arriba
    def piso(self, k):
        r = self.rng
        W, F = self.W, self.F
        vf = self.frente(k)
        yb = self.suelo_de(k)          # la banda del suelo (vigas por fuera, tablas por dentro)
        y0 = self.ys(k)
        # el suelo de dentro y la banda de fuera
        for a in range(0, W):
            for v in range(vf, F):
                borde = a in (0, W - 1) or v in (vf, F - 1)
                if not borde:
                    self.pon(a, v, yb, "madera_roble")
                elif self.estilo == "piedra":
                    self.pon(a, v, yb, "sillar_puerto")
                else:
                    eje = "z" if v in (vf, F - 1) else "x"
                    self.pon(a, v, yb, "viga_roble", axis=eje)
        if k == 1 and self.vol:
            # las cabezas de las vigas que sostienen el voladizo (por debajo, en la calle)
            for a in range(0, W):
                if a % 2 == 0 or a == W - 1:
                    self.pon(a, -1, yb - 1, "viga_roble", axis="x")
        if self.estilo == "piedra" and k >= 1:
            # la imposta: una losa que sale de la fachada en cada piso
            for a in range(0, W):
                self.pon(a, vf - 1, yb, "sillar_puerto_losa", type="top")
        # las paredes
        for y in range(y0, y0 + 3):
            fila = y - y0
            for a in range(0, W):
                for (v, cara) in ((vf, self.cara), (F - 1, self.dentro)):
                    self.pon(a, v, y, self.panel(a, fila, W, ventana=a in self.ventanas))
            for v in range(vf + 1, F - 1):
                for (a, lado) in ((0, 0), (W - 1, 1)):
                    self.pon(a, v, y, self.panel(v - vf, fila, F - vf, ventana=False, lateral=True))
        # las ventanas: delante todas las columnas de ventana; atras, las de los extremos
        flores = self.P >= 1 and r.random() < 0.7
        tipo_flor = "jardinera_geranios" if r.random() < 0.6 else "jardinera_petunias"
        con_bandera = self.bandera and k == self.P
        for a in self.ventanas:
            for y in (y0 + 1, y0 + 2):
                self.pon(a, vf, y, "ventana_puerto", facing=self.cara, encendida="false")
            if (self.estilo != "piedra" or r.random() < 0.5) and not con_bandera:
                self.postigos(a, vf, (y0 + 1, y0 + 2), self.cara)
        if con_bandera:
            # los estandartes de la ciudad (azules con el arbol aureo, que ondean) entre las ventanas, de dos en dos a los lados
            # del medio: cuelgan de lo alto del piso hasta la fila de debajo
            libres_ = [a for a in range(1, W - 1) if a not in self.ventanas]
            if len(libres_) > 2:
                libres_ = [libres_[0], libres_[-1]]
            for a in libres_:
                self.pon(a, vf - 1, y0 + 2, "estandarte_puerto", facing=self.cara)
                self.pon(a, vf - 1, y0 + 1, "minecraft:air")
            if flores and r.random() < 0.75:
                self.pon(a, vf - 1, y0 + 1, tipo_flor, facing=self.cara)
        for a in self.ventanas:
            if a == self.a_esc:
                continue      # (la escalera de mano va agarrada a la pared de atras)
            if self.vista_atras or a in (self.ventanas[0], self.ventanas[-1]) or r.random() < 0.4:
                for y in (y0 + 1, y0 + 2):
                    self.pon(a, F - 1, y, "ventana_puerto", facing=self.dentro, encendida="false")
                if self.vista_atras:
                    self.postigos(a, F - 1, (y0 + 1, y0 + 2), self.dentro, fuera=1)
                    if flores and r.random() < 0.75:
                        self.pon(a, F, y0 + 1, tipo_flor, facing=self.dentro)
        for lado, a_pared in ((0, 0), (1, W - 1)):
            if self.libres[lado]:
                for v in range(vf + 2, F - 2, 3):
                    for y in (y0 + 1, y0 + 2):
                        self.pon(a_pared, v, y, "ventana_puerto", facing=self.lado_a(1 if lado else -1), encendida="false")

    def panel(self, a, fila, W, ventana, lateral=False):
        """El bloque de la pared de un piso de arriba en la columna a (de W) y la fila (0 la de abajo): entramado (las esquinas
        con poste; bajo las ventanas, la cruz; junto a ellas, las tornapuntas que bajan hacia la esquina mas cercana), piedra
        o enlucido."""
        if self.estilo == "piedra":
            return "sillar_puerto"
        esquina = a in (0, W - 1)
        if self.estilo == "enlucido":
            return "entramado_puerto_poste" if esquina else "enlucido_puerto"
        if esquina:
            return "entramado_puerto_poste"
        if lateral:
            return ("entramado_puerto_diagonal" if a < W / 2 else "entramado_puerto_contra") if fila == 1 else \
                "entramado_puerto"
        if ventana:
            return "entramado_puerto_cruz" if fila == 0 else "entramado_puerto"
        if fila == 1:
            return "entramado_puerto_diagonal" if a < (W - 1) / 2 else (
                "entramado_puerto_contra" if a > (W - 1) / 2 else "entramado_puerto_poste")
        return "entramado_puerto" if fila == 2 else "entramado_puerto_travesano"

    # ------------------------------------------------------------------ el tejado
    def hacer_tejado(self):
        W, F = self.W, self.F
        ya = self.y_alero
        vf = self.frente(self.P)
        # la solera de arriba (el suelo del desvan y la banda del alero)
        for a in range(0, W):
            for v in range(vf, F):
                borde = a in (0, W - 1) or v in (vf, F - 1)
                if not borde:
                    self.pon(a, v, ya, "madera_roble")
                elif self.estilo == "piedra":
                    self.pon(a, v, ya, "sillar_puerto")
                else:
                    self.pon(a, v, ya, "viga_roble", axis="z" if v in (vf, F - 1) else "x")
        if self.tejado == "frontal":
            self.tejado_frontal(vf)
        else:
            self.tejado_lateral(vf)

    def _hastial(self, a, v, y):
        """El relleno de los hastiales."""
        if self.estilo == "piedra":
            return "sillar_puerto"
        if self.estilo == "enlucido":
            return "enlucido_puerto"
        return "entramado_puerto"

    def tejado_frontal(self, vf):
        """El hastial a la calle: el caballete de delante atras (a lo largo de v), a 2 por 1; el alero de 1 en los lados libres
        y por delante y por detras; los hastiales de delante y de atras rellenos (con la ventana del desvan y la polea)."""
        W, F = self.W, self.F
        ya = self.y_alero
        lo = -1 if self.libres[0] else 0
        hi = W if self.libres[1] else W - 1

        def e(a):
            return min(a + 1, W - a)

        def R(a):
            return ya + 2 * e(a)
        emax = max(e(a) for a in range(W))
        self.cima = {}
        for a in range(lo, hi + 1):
            ea = e(a)
            if a < 0 or a > W - 1:
                ea = 0
            arriba = ya + 2 * ea
            abajo = ya + 2 * (ea - 1) if ea > 0 else ya
            centro = ea == emax and W % 2 == 1
            par_centro = ea == emax and W % 2 == 0
            sube = "south" if a < (W - 1) / 2 else "north"
            for v in range(vf - 1, F + 1):
                if centro:
                    for y in range(abajo, arriba):
                        self.pon(a, v, y, "pizarra_azul")
                    self.pon(a, v, arriba, "pizarra_azul_losa", type="bottom")
                else:
                    for y in range(abajo, arriba):
                        self.pon(a, v, y, "pizarra_azul")
                    self.pon(a, v, arriba, "pizarra_azul_escalera", facing=sube if not par_centro else
                             ("south" if a < W / 2 else "north"), half="bottom", shape="straight")
            self.cima[a] = arriba
        if self.gallardete and W % 2 == 1:
            # el gallardete en la punta del hastial de delante (en lugar de la losa del caballete del alero)
            ac = (W - 1) // 2
            self.pon(ac, vf - 1, ya + 2 * e(ac), "gallardete", facing="north")
        # los hastiales: delante (en vf) y detras (en F - 1), por debajo del tejado de cada columna
        for v in (vf, F - 1):
            for a in range(0, W):
                ea = e(a)
                tope = ya + 2 * (ea - 1)      # el primer bloque del tejado en esta columna
                for y in range(ya + 1, tope):
                    self.pon(a, v, y, self._hastial(a, v, y))
        # el desvan por dentro (aire)
        for a in range(1, W - 1):
            for v in range(vf + 1, F - 1):
                tope = ya + 2 * (e(a) - 1)
                for y in range(ya + 1, tope):
                    self.pon(a, v, y, "minecraft:air")
        # la ventana del desvan en el hastial de delante (y la de atras) y la viga de la polea
        ac = (W - 1) // 2
        hueco = ya + 2 * (e(ac) - 1) - 1
        if hueco - (ya + 1) >= 2:
            for (v, cara) in ((vf, self.cara), (F - 1, self.dentro)):
                for y in (ya + 1, ya + 2):
                    self.pon(ac, v, y, "ventana_puerto", facing=cara, encendida="false")
                    if W % 2 == 0:
                        self.pon(ac + 1, v, y, "ventana_puerto", facing=cara, encendida="false")
            if hueco - (ya + 1) >= 4 and self.rng.random() < 0.45:
                yp = ya + 4
                self.pon(ac, vf - 1, yp, "viga_roble", axis="x")
                self.pon(ac, vf - 2, yp, "viga_roble", axis="x")
                self.pon(ac, vf - 2, yp - 1, "cadena_hierro", axis="y")
                self.pon(ac, vf - 2, yp - 2, "cadena_hierro", axis="y")

    def tejado_lateral(self, vf):
        """El caballete a lo largo de la calle (a 1 por 1): faldones a la calle y atras, con alero de 1, y los hastiales en
        los lados."""
        W, F = self.W, self.F
        ya = self.y_alero
        v0, v1 = vf - 1, F
        lo = -1 if self.libres[0] else 0
        hi = W if self.libres[1] else W - 1
        n = v1 - v0 + 1

        def e(v):
            return min(v - v0, v1 - v)
        emax = max(e(v) for v in range(v0, v1 + 1))
        self.cima = {}
        for v in range(v0, v1 + 1):
            ev = e(v)
            arriba = ya + ev
            centro = ev == emax and n % 2 == 1
            sube = self.dentro if v - v0 < (n - 1) / 2 else self.cara
            for a in range(lo, hi + 1):
                if ev > 0:
                    self.pon(a, v, arriba - 1, "pizarra_azul")
                if centro:
                    self.pon(a, v, arriba, "pizarra_azul_losa", type="bottom")
                else:
                    self.pon(a, v, arriba, "pizarra_azul_escalera", facing=sube, half="bottom", shape="straight")
        for a in range(0, W):
            self.cima[a] = ya + emax
        for a in (0, W - 1):
            for v in range(vf, F):
                for y in range(ya + 1, ya + e(v) - 1):
                    self.pon(a, v, y, self._hastial(a, v, y))
        for a in range(1, W - 1):
            for v in range(vf + 1, F - 1):
                for y in range(ya + 1, ya + e(v) - 1):
                    self.pon(a, v, y, "minecraft:air")
        # la ventana del desvan en los hastiales de los lados libres
        vc = (vf + F - 1) // 2
        if emax >= 4:
            for (lado, a, cara) in ((0, 0, "north"), (1, W - 1, "south")):
                if self.libres[lado]:
                    for y in (ya + 1, ya + 2):
                        self.pon(a, vc, y, "ventana_puerto", facing=cara, encendida="false")

    # ------------------------------------------------------------------ la chimenea y la escalera
    def chimenea(self):
        """El hogar en la pared de un lado (el fuego entre dos jambas con la repisa) y el cañon de piedra hasta 2 por encima
        del tejado, con el remate de barro que echa humo."""
        a, v = self.a_hog, self.v_hog
        self.pon(a, v, self.Y0, "fuego")
        self.pon(a, v, self.Y0 + 1, "minecraft:air")
        for dv in (-1, 1):
            self.pon(a, v + dv, self.Y0, "sillar_puerto")
            self.pon(a, v + dv, self.Y0 + 1, "sillar_puerto")
            self.pon(a, v + dv, self.Y0 + 2, "sillar_puerto_losa", type="bottom")
            self.puestos[(a, v + dv, self.Y0)] = self.puestos[(a, v + dv, self.Y0 + 1)] = self.puestos[(a, v + dv, self.Y0 + 2)] = True
        tope = self.cima.get(a, self.y_alero + 4) + 2
        for y in range(self.Y0 + 2, tope + 1):
            self.pon(a, v, y, "sillar_puerto")
        self.pon(a, v, tope + 1, "remate_chimenea")
        for k in range(0, self.P + 1):
            for y in range(self.ys(k), self.ys(k) + self.alto(k)):
                self.puestos[(a, v, y)] = True
        # delante del hogar, la alfombra y nada mas
        self.puestos[(a + (1 if a == 1 else -1), v, self.Y0)] = True
        self.pon(a + (1 if a == 1 else -1), v, self.Y0, "alfombra_roja")

    def escalera(self):
        """La escalera de mano en el rincon de atras (contra la pared de atras), de la planta baja al desvan, con el hueco en
        cada suelo."""
        a, v = self.a_esc, self.F - 2
        for y in range(self.Y0, self.y_alero + 1):
            self.pon(a, v, y, "escalera_mano_roble", facing=self.cara)
            self.puestos[(a, v, y)] = True

    # ------------------------------------------------------------------ los muebles
    def props(self, b):
        """Las propiedades de lo que se pone suelto (barriles y paja de pie, lo que mira, a la calle)."""
        if b in ("barril", "fardo_paja", "lena"):
            return {"axis": "y"}
        if b in ("sacos", "cesta", "caja_pescado", "frascos", "banco_roble", "yunque"):
            return {"facing": self.cara}
        return {}

    def libre(self, a, v, y, k):
        W, F = self.W, self.F
        vf = self.frente(k)
        if a < 1 or a > W - 2 or v < vf + 1 or v > F - 2:
            return False
        return not self.puestos.get((a, v, y))

    def mueble(self, a, v, y, k, bloque, **props):
        if not self.libre(a, v, y, k):
            return False
        self.pon(a, v, y, bloque, **props)
        self.puestos[(a, v, y)] = True
        return True

    def amueblar(self):
        r = self.rng
        self.planta_baja_dentro()
        for k in range(1, self.P + 1):
            if k == self.P and self.P >= 2 and r.random() < 0.3:
                self.almacen(k)
            else:
                self.dormitorio(k)
        self.desvan()

    def planta_baja_dentro(self):
        r = self.rng
        W, F = self.W, self.F
        y = self.Y0
        # el paso de la puerta de delante a la de atras: libre
        for v in range(1, F - 1):
            self.puestos.setdefault((self.a_puerta, v, y), False)
        if self.tienda:
            self.tienda_dentro()
            return
        # la mesa con sillas y velas, en medio
        at = (W - 1) // 2 if (W - 1) // 2 != self.a_puerta else (W - 1) // 2 + 1
        vt = max(2, (F - 1) // 2 + (1 if self.v_hog <= (F - 1) // 2 else -1))
        if self.mueble(at, vt, y, 0, "mesa_roble"):
            self.pon(at, vt, y + 1, "vela_blanca", velas=str(int(r.integers(1, 4))))
            for dv, f in ((-1, self.dentro), (1, self.cara)):
                self.mueble(at, vt + dv, y, 0, "silla_roble", facing=f)
            for da, f in ((-1, "south"), (1, "north")):
                if r.random() < 0.6:
                    self.mueble(at + da, vt, y, 0, "silla_roble", facing=f)
        # contra la pared de atras: estanteria, alacena, barriles y cajas
        for a in range(1, W - 1):
            if not self.libre(a, F - 2, y, 0):
                continue
            q = r.random()
            if q < 0.3:
                self.mueble(a, F - 2, y, 0, "estanteria_roble")
                if r.random() < 0.5:
                    self.mueble(a, F - 2, y + 1, 0, "estanteria_roble")
            elif q < 0.5:
                self.mueble(a, F - 2, y, 0, "alacena_roble", facing=self.cara)
            elif q < 0.7:
                self.mueble(a, F - 2, y, 0, "barril", axis="y")
            elif q < 0.82:
                self.mueble(a, F - 2, y, 0, "caja")
        # en las esquinas de delante, un barril o un arcon
        for a in (1, W - 2):
            if self.libre(a, 1, y, 0) and a != self.a_puerta and r.random() < 0.6:
                b = "barril" if r.random() < 0.6 else "sacos"
                self.mueble(a, 1, y, 0, b, **self.props(b))
        # el farol del techo y el aplique junto a la puerta
        self.mueble(at, vt, self.Y0 + 3, 0, "farol", hanging="true", waterlogged="false")
        if self.libre(self.a_puerta + 1, 1, self.Y0 + 2, 0) and self.a_puerta + 1 not in self.ventanas:
            self.mueble(self.a_puerta + 1, 1, self.Y0 + 2, 0, "aplique", facing=self.dentro)

    def tienda_dentro(self):
        """La planta baja de una tienda: el mostrador detras del escaparate con el genero, estantes y barriles al fondo."""
        r = self.rng
        W, F = self.W, self.F
        y = self.Y0
        t = self.tienda
        genero = {"taberna": ("barril", "barril", "barril"), "pescaderia": ("caja_pescado", "caja_pescado", "barril"),
                  "panaderia": ("cesta", "sacos", "cesta"), "herreria": ("yunque", "caldero", "lena"),
                  "tienda": ("sacos", "cesta", "frascos")}[t]
        # el mostrador: detras del escaparate, a lo largo (v = 2)
        for i, a in enumerate(self.escaparate):
            if self.mueble(a, 2, y, 0, "madera_roble_losa", type="top"):
                g = genero[i % 3]
                if g in ("caja_pescado", "cesta", "sacos", "frascos"):
                    self.pon(a, 2, y + 1, g, facing=self.cara)
                elif g == "barril":
                    self.pon(a, 2, y + 1, "barril", axis="y")
        if t == "taberna":
            # mesas con taburetes y barriles tumbados al fondo
            for (a, v) in ((1, F // 2), (W - 2, F // 2 + 1)):
                if self.mueble(a, v, y, 0, "mesa_roble"):
                    self.pon(a, v, y + 1, "vela_blanca", velas="2")
                    for dv in (-1, 1):
                        self.mueble(a, v + dv, y, 0, "taburete_roble")
            for a in range(1, W - 1):
                if self.mueble(a, F - 2, y, 0, "barril", axis="z" if self.cara in ("north", "south") else "x"):
                    self.mueble(a, F - 2, y + 1, 0, "barril", axis="z" if self.cara in ("north", "south") else "x")
        elif t == "herreria":
            self.mueble((W - 1) // 2, F // 2, y, 0, "yunque", facing=self.cara)
            self.mueble(1, F - 2, y, 0, "lena", axis="y")
            self.mueble(W - 2, F - 2, y, 0, "caldero")
        else:
            for a in range(1, W - 1):
                q = r.random()
                if q < 0.45:
                    self.mueble(a, F - 2, y, 0, "estanteria_roble")
                elif q < 0.7:
                    self.mueble(a, F - 2, y, 0, "barril", axis="y")
                else:
                    self.mueble(a, F - 2, y, 0, "sacos", facing=self.cara)
        self.mueble((W - 1) // 2, F // 2, self.Y0 + 3, 0, "farol", hanging="true", waterlogged="false")

    def dormitorio(self, k):
        """Un piso de arriba: la cama contra la pared del lado (la cabecera en la pared) con el arcon a los pies y la mesita con
        la vela; a veces un jergon; la mesa junto a las ventanas de delante con sus sillas y una vela; la alacena y la
        estanteria contra la pared de atras; un cuadro o un espejo; el farol del techo y la alfombra."""
        r = self.rng
        W, F = self.W, self.F
        y = self.ys(k)
        vf = self.frente(k)
        ac = W - 2 if self.a_esc == 1 else 1
        haciaf = "south" if ac == W - 2 else "north"     # hacia la cabecera (la pared del lado)
        pies = ac - 1 if ac == W - 2 else ac + 1
        camas = 0
        for v in (F - 3, F - 5, vf + 2, vf + 4):
            if camas >= (2 if W >= 8 and r.random() < 0.5 else 1):
                break
            if not (vf + 1 <= v <= F - 2) or pies in (0, W - 1):
                continue
            if self.libre(ac, v, y, k) and self.libre(pies, v, y, k):
                cama = "cama_roble" if r.random() < 0.7 else "cama_negra"
                self.mueble(pies, v, y, k, cama, facing=haciaf, part="foot")
                self.pon(ac, v, y, cama, facing=haciaf, part="head")
                self.puestos[(ac, v, y)] = True
                aa = pies - 1 if ac == W - 2 else pies + 1
                self.mueble(aa, v, y, k, "arcon_roble", facing="north" if haciaf == "south" else "south", abierto="false",
                            brilla="false")
                for dv in (-1, 1):
                    if self.mueble(ac, v + dv, y, k, "taburete_roble" if r.random() < 0.3 else "mesa_roble"):
                        self.pon(ac, v + dv, y + 1, "vela_blanca", velas="1")
                        break
                camas += 1
        if camas < 2 and r.random() < 0.4:
            for v in range(F - 2, vf, -1):
                if self.mueble(ac, v, y, k, "jergon", facing=self.cara):
                    break
        # la mesa junto a las ventanas de delante, con sus sillas y una vela
        am = (W - 1) // 2
        vm = vf + 2
        if self.mueble(am, vm, y, k, "mesa_roble"):
            self.pon(am, vm, y + 1, "vela_blanca", velas=str(int(r.integers(1, 3))))
            for da, f in ((-1, "south"), (1, "north")):
                self.mueble(am + da, vm, y, k, "silla_roble", facing=f)
        # contra la pared de atras: la alacena, la estanteria y algo mas
        puestos_atras = 0
        for a in range(1, W - 1):
            if puestos_atras >= 3 or not self.libre(a, F - 2, y, k):
                continue
            q = r.random()
            b = "alacena_roble" if q < 0.35 else ("estanteria_roble" if q < 0.65 else ("barril" if q < 0.8 else "caja"))
            self.mueble(a, F - 2, y, k, b, **({"facing": self.cara} if b == "alacena_roble" else self.props(b)))
            puestos_atras += 1
        # un cuadro o un espejo en la pared del lado de la escalera
        for v in range(vf + 2, F - 2):
            a = self.a_esc
            if self.libre(a, v, y + 1, k) and self.libre(a, v, y, k):
                self.mueble(a, v, y + 1, k, "cuadro_paisaje" if r.random() < 0.5 else (
                    "cuadro_bodegon" if r.random() < 0.5 else "espejo"), facing="south" if a == 1 else "north")
                break
        # el farol del techo y la alfombra
        self.mueble(am, (vf + F - 1) // 2 + 1, y + 2, k, "farol", hanging="true", waterlogged="false")
        self.mueble(am, (vf + F - 1) // 2 + 1, y, k, "alfombra_roja")

    def almacen(self, k):
        r = self.rng
        W, F = self.W, self.F
        y = self.ys(k)
        vf = self.frente(k)
        for a in range(1, W - 1):
            for v in range(vf + 1, F - 1):
                if (a + v) % 3 == 0 and r.random() < 0.6:
                    b = str(r.choice(["caja", "barril", "sacos", "fardo_paja"]))
                    self.mueble(a, v, y, k, b, **self.props(b))
        self.mueble((W - 1) // 2, (vf + F - 1) // 2, y + 2, k, "farol", hanging="true", waterlogged="false")

    def desvan(self):
        r = self.rng
        W, F = self.W, self.F
        y = self.y_alero + 1
        vf = self.frente(self.P)
        for v in range(vf + 1, F - 1):
            for a in (1, W - 2):
                if a == self.a_esc and v == F - 2:
                    continue
                if self.get(a, v, y) == 1 and r.random() < 0.35:
                    b = str(r.choice(["caja", "sacos", "barril", "fardo_paja"]))
                    self.pon(a, v, y, b, **self.props(b))

    # ------------------------------------------------------------------ lo de fuera
    def fuera(self):
        """El farol junto a la puerta, el letrero y el toldo de las tiendas con el genero en la calle y la glicinia."""
        r = self.rng
        W = self.W
        ap = self.a_puerta
        lados = [d for d in (-1, 1) if 0 <= ap + d <= W - 1 and ap + d not in self.escaparate]
        lado_farol = lados[0] if lados else None
        if lado_farol is not None:
            self.pon(ap + lado_farol, -1, self.Y0 + 2, "farol_pared", facing=self.cara)
        if self.tienda:
            for a in self.escaparate:
                self.pon(a, -1, self.Y0 + 3, f"toldo_pared_{r.choice(['rojo', 'azul', 'verde', 'ocre'])}", facing=self.cara)
            letrero = {"taberna": "letrero_taberna", "pescaderia": "letrero_pescaderia", "panaderia": "letrero_panaderia",
                       "herreria": "letrero_herreria"}.get(self.tienda)
            otro = [d for d in (-1, 1) if 0 <= ap + d <= W - 1 and d != lado_farol]
            if letrero and otro:
                self.pon(ap + otro[0], -1, self.Y0 + 3, letrero, facing=self.cara)
                self.a_letrero = ap + otro[0]
            # el genero en la calle, delante del escaparate
            for a in self.escaparate:
                if r.random() < 0.6:
                    g = str(r.choice(["barril", "caja", "cesta", "sacos", "caja_pescado"] if self.tienda != "taberna" else
                                     ["barril", "barril", "banco_roble"]))
                    self.pon(a, -1, self.Y0, g, **self.props(g))
        if self.glicinia:
            # la que trepa junto a la puerta (al otro lado del farol) y la mata con racimos bajo el voladizo
            lado_gl = -lado_farol if lado_farol else 1
            ag = ap + lado_gl
            if 0 <= ag <= W - 1 and ag not in self.escaparate:
                pared = OPUESTO[self.cara]
                for y in range(self.Y0, self.Y0 + 3):
                    self.pon(ag, -1, y, "glicinia_pared", **{pared: "true"})
            for a in range(0, W):
                if a in (ap, getattr(self, "a_letrero", None)) or a in self.escaparate and self.tienda:
                    continue
                if self.vol and r.random() < 0.8:
                    self.pon(a, -1, self.Y0 + 3, "hojas_glicinia")
                    if r.random() < 0.7 and a != ap + (lado_farol or 0):
                        self.pon(a, -1, self.Y0 + 2, "glicinia", punta="true")
