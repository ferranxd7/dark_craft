"""La Ciudad Portuaria rehecha (parte 11d; el formulario de 40 del 2-12-2026): los barrios de casas goticas (`gotica.py`) con
sus calles en curva, plazas, patios y jardines (`urbe.py`), en lugar de la ciudad de la parte 10q-10s:

- **la ciudad baja** (`puerto_ciudad`): la franja llana del puerto, del paseo del muelle (`puerto.py`) al pie del acantilado;
- **las gradas** (`puerto_gradas`) y **la ciudad alta** (`puerto_alta`), en partes que vienen.

Todo se mide desde el frente de la costa (`d`, + tierra adentro; el terreno de `alto_terreno.npz`).

    python3 tools/estructuras/ciudad_gotica.py [--vistas carpeta]

Escribe las obras en `src/main/resources/darkcraft/estructuras/` y la familia `talla_casas`.
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from puerto import Terreno, P_TIRA, SUELO, CAUCE, CAE, POZA, P_MUESCA  # noqa: E402
import talla as T  # noqa: E402
import gotica as G  # noqa: E402
import urbe as U  # noqa: E402
import flotantes as Fl  # noqa: E402
import entradas as En  # noqa: E402

TERRENO = os.path.join(AQUI, "alto_terreno.npz")
PANTALANES = (-4130, -4050, -3970, -3840, -3770, -3700, -3630, -3560)
CANAL_Z = -3880


def dilatar(m, r):
    out = m.copy()
    for _ in range(r):
        o = out.copy()
        o[1:, :] |= out[:-1, :]
        o[:-1, :] |= out[1:, :]
        o[:, 1:] |= out[:, :-1]
        o[:, :-1] |= out[:, 1:]
        out = o
    return out


def x_de(t, d, z):
    """La x de la tira a una distancia d del frente en la fila z (interpolada; None si no hay)."""
    k = z - t.z0
    if not 0 <= k < t.h:
        return None
    fila = t.d[:, k]
    tira = (t.p[:, k] == P_TIRA)
    xs = np.nonzero(tira)[0]
    if len(xs) == 0:
        return None
    # d baja hacia el este (el mar): la primera x (de este a oeste) con d >= el pedido
    for i in xs[::-1]:
        if fila[i] >= d:
            return int(i) + t.x0
    return int(xs[0]) + t.x0


def estilo_baja(lote, r):
    """Los argumentos de cada casa de la ciudad baja: la piedra, lo de arriba, el tejado, la pizarra, la puerta..."""
    tipo, W = lote["tipo"], lote["W"]
    piedra = str(r.choice(("gris", "clara", "oscura"), p=(0.38, 0.4, 0.22)))
    arriba = str(r.choice(("piedra", "entramado", "cal"), p=(0.45, 0.35, 0.2)))
    if tipo in ("mansion", "biblioteca"):
        arriba = "piedra"
    tejado = "v" if r.random() < 0.55 else "a"
    hastial = "escalonado" if (arriba == "piedra" and r.random() < 0.6) else "alero"
    pizarra = str(r.choice(("pizarra_negra", "pizarra_azul", "pizarra_musgo"), p=(0.55, 0.35, 0.1)))
    torrecilla = None
    if W >= 10 and r.random() < (0.45 if tipo == "mansion" else 0.15):
        torrecilla = "izq" if r.random() < 0.5 else "der"
    return dict(piedra=piedra, arriba=arriba, tejado=tejado, hastial=hastial, pizarra=pizarra,
                postigos=str(r.choice(("verde", "azul", "roja", "verde"))),
                puerta=str(r.choice(("puerta_herrada", "puerta_herrada_negra", "puerta_herrada_verde"))),
                doble=(W >= 12 or tipo in ("posada", "mansion")) and W >= 10,
                buhardillas=(int(r.integers(1, 3)) if tejado == "a" and W >= 10 else 0),
                sotano=r.random() < 0.4, torrecilla=torrecilla)


class Baja(U.Urbe):
    """La ciudad baja: la franja llana del puerto (ver el principio del fichero)."""

    def __init__(self, t, fam, semilla=4040, gradas=None):
        super().__init__(t, "puerto_ciudad", 11000, -4236, 11300, -3320, 50, 150, fam, semilla,
                         ajenas=("puerto_muelles",), margen_ajenas=1)
        if gradas is not None:
            self.marcar_obra(gradas, margen=2)          # (las escaleras de la tira a la primera grada)
        tt = t
        ok = np.zeros((self.w, self.h), bool)
        for i in range(self.w):
            for j in range(self.h):
                x, z = i + self.X0, j + self.Z0
                if tt.dentro(x, z):
                    ii, jj = x - tt.x0, z - tt.z0
                    ok[i, j] = (tt.p[ii, jj] == P_TIRA) and (tt.y[ii, jj] == SUELO) and \
                        (tt.fl[ii, jj] & (CAUCE | CAE | POZA)) == 0
        agua = np.zeros_like(ok)
        for i in range(self.w):
            for j in range(self.h):
                x, z = i + self.X0, j + self.Z0
                if tt.dentro(x, z):
                    agua[i, j] = (tt.fl[x - tt.x0, z - tt.z0] & (CAUCE | CAE | POZA)) != 0 or \
                        tt.p[x - tt.x0, z - tt.z0] == P_MUESCA
        self.base = ok & ~dilatar(agua, 4)
        self.base_calle = ok

    def linea(self, d_de_z, z0, z1, paso=20):
        """Los puntos de una calle a lo largo de la costa: para cada z (cada `paso`), la x a la distancia d_de_z(z)."""
        pts = []
        for z in range(z0, z1 + 1, paso):
            x = x_de(self.t, d_de_z(z), z)
            if x is not None:
                pts.append((x + 0.5, z + 0.5))
        return pts

    def hacer(self):
        r = self.r
        Z_N, Z_S = -4222, -3336
        # el paseo del muelle (lo pone `puerto.py`): solo para las casas que dan a el
        paseo = self.calle("paseo", self.linea(lambda z: 7.5, Z_N, Z_S), 15, pintar=False)
        # la calle mayor (al cruzar el canal, por su puente: d de 27 a 33), la del medio (puente de 56 a 62) y la de atras
        # (puente de 82 a 88), con sus curvas
        def meandro(base, amp, per, fase, canal):
            def f(z):
                w = math.exp(-((z - CANAL_Z) / 70.0) ** 2)
                return (1 - w) * (base + amp * math.sin(z / per + fase)) + w * canal
            return f
        mayor = self.calle("mayor", self.linea(meandro(41, 6, 37, 0.7, 30), Z_N + 4, Z_S - 4), 8, principal=True,
                           altura=SUELO)
        medio = self.calle("medio", self.linea(meandro(70, 7, 29, 2.1, 59), Z_N + 20, Z_S - 10), 7, altura=SUELO)
        atras = self.calle("atras", self.linea(meandro(102, 5, 23, 4.0, 85), Z_N + 30, Z_S - 20), 6, altura=SUELO)
        # las bajadas al muelle: una frente a cada pantalan, con una curva suave
        bajadas = []
        for k, zp in enumerate(PANTALANES + (-4200, -3490, -3420)):
            sx = 1 if k % 2 else -1
            pts = []
            for d in (12, 30, 50, 70, 90, 112):
                x = x_de(self.t, d, zp + int(round(sx * 4 * math.sin(d / 25.0))))
                if x is not None:
                    pts.append((x + 0.5, zp + 0.5 + sx * 4 * math.sin(d / 25.0)))
            if len(pts) >= 3:
                bajadas.append(self.calle(f"bajada{k}", pts, 6 if zp in (-3700, -3840, -4050) else 5, altura=SUELO))
        # la plaza del mercado (frente al pantalan del medio) y otras pequenas en los cruces
        xm = x_de(self.t, 40, -3700)
        self.plaza("mercado", xm + 0.5, -3699.5, 20, 15, y=SUELO)
        for (d, z, rr) in ((60, -4050, 9), (45, -3560, 8), (75, -3970, 7), (40, -4180, 7), (65, -3420, 8)):
            x = x_de(self.t, d, z)
            if x is not None:
                self.plaza(f"plazuela{z}", x + 0.5, z + 0.5, rr, rr * 0.8, y=SUELO)
        # las parcelas: a los dos lados de cada calle
        tipos_paseo = {"tienda": 30, "posada": 22, "almacen": 25, "familia": 15, "herreria": 8}
        tipos = {"familia": 40, "tienda": 18, "posada": 8, "herreria": 8, "almacen": 12, "biblioteca": 4, "mansion": 10}
        self.parcelas(paseo, -1 if self._lado_tierra(paseo) < 0 else 1, tipos_paseo)
        for c in (mayor, medio, atras):
            for lado in (1, -1):
                self.parcelas(c, lado, tipos)
        for c in bajadas:
            for lado in (1, -1):
                self.parcelas(c, lado, tipos, ini=10, fin=6)
        self.construir(estilo_baja)
        self.jardines()
        self.pavimentar()
        # lo roto se decide antes de los pasadizos (no entre casas hundidas)
        for c in self.casas:
            u = r.random()
            c.ruina = 0 if u < 0.42 else (1 if u < 0.72 else (2 if u < 0.88 else 3))
        self.n_pasadizos = U.pasadizos(self)
        U.cercas(self)
        U.mobiliario(self)
        self.mv.volcar()
        G.arruinar(self.o, self.fam, self.casas, self.semilla + 1)
        U.escombros_calle(self)
        # (parte 12c) las calles sin escalones de un bloque y las entradas: el rellano delante y detras de cada puerta y
        # peldanos de uno en uno hasta la calle
        En.suavizar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])
        En.arreglar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])
        # (parte 12b) lo que se ha quedado sin nada debajo se cae: nada flotando
        Fl.asentar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])
        self.o.unir()
        return self

    def _lado_tierra(self, c):
        """El lado (+1 / -1) de la calle que va tierra adentro (donde d crece)."""
        k = len(c.pts) // 2
        x, z = c.pts[k]
        tx, tz = c.tan[k]
        nx, nz = -tz, tx
        d1 = self.t.d[int(x + nx * 20) - self.t.x0, int(z + nz * 20) - self.t.z0]
        d0 = self.t.d[int(x) - self.t.x0, int(z) - self.t.z0]
        return 1 if d1 > d0 else -1


# ------------------------------------------------------------------------------------------------ las gradas
def estilo_gradas(lote, r):
    kw = estilo_baja(lote, r)
    kw["sotano"] = False
    kw["torrecilla"] = None if r.random() < 0.85 else kw["torrecilla"]
    return kw


class Gradas(U.Urbe):
    """Las once gradas al norte del rio (de 82 a 237, de 15 en 15): en cada una la calle al pie del muro de la de arriba y la
    fila de casas al borde (miran a la calle; la fachada de atras, con sus ventanas, se ve desde el mar), con huecos de jardin
    con el pretil; y las escaleras de piedra de grada en grada (las de `gradas.py`: 3 de ancho, pegadas al muro, subiendo
    hacia el sur, con el pretil por fuera y el rellano arriba)."""

    def __init__(self, t, fam, semilla=5050):
        super().__init__(t, "puerto_gradas", 10830, -4272, 11249, -3928, 62, 269, fam, semilla,
                         ajenas=("puerto_castillo", "puerto_muelles"), margen_ajenas=2)
        import gradas as Gr
        self.g = Gr.Gradas(t)
        self.g.o = self.o                      # (las escaleras de `gradas.py` ponen en esta obra)
        self.g.ocupado = np.zeros((t.w, t.h), bool)

    def banda_mask(self, k):
        m = np.zeros((self.w, self.h), bool)
        za, zb = self.g.filas_z(k)
        for z in range(za, zb + 1):
            b = self.g.banda(k, z)
            if b is None or not self.dentro(b[0], z):
                continue
            xa, xb = b
            for x in range(max(xa, self.X0), min(xb, self.X1) + 1):
                m[x - self.X0, z - self.Z0] = True
        return m

    def hacer(self):
        r = self.r
        g = self.g
        # las escaleras primero (como en `gradas.py`)
        for k in (0,) + tuple(range(1, 12)):
            for e in g.escaleras_de(k):
                g.escalera(*e)
        ocup = g.ocupado
        esc = np.zeros((self.w, self.h), bool)
        xs, zs = np.nonzero(ocup)
        for i, j in zip(xs, zs):
            x, z = i + self.t.x0, j + self.t.z0
            if self.dentro(x, z):
                esc[x - self.X0, z - self.Z0] = True
        esc = dilatar(esc, 1)
        self.uso[esc] = U.COSA
        llegan = {}
        for (kk, zs_, x_s) in g.escaleras:
            llegan.setdefault(kk + 1, []).append(zs_)
        bandas = {}
        for k in range(1, 12):
            if g.y[k] is None:
                continue
            band = self.banda_mask(k)
            bandas[k] = band
            y = g.y[k]
            za, zb = g.filas_z(k)
            # la calle al pie del muro: 5 de ancho (se aparta de las escaleras que suben de esta grada)
            pts = []
            for z in range(za + 2, zb - 1, 6):
                b = g.banda(k, z)
                if b is None:
                    continue
                x = b[0] + 2.5
                if any(abs(z - zz) <= 18 for (kk, zz, _) in g.escaleras if kk == k):
                    x += 3
                pts.append((x, z + 0.5))
            if len(pts) < 3:
                continue
            self.base = band & ~esc
            self.base_calle = band
            c = self.calle(f"grada{k}", pts, 4, altura=y, principal=False)
            # las casas, al este de la calle, sin pisar donde llegan las escaleras de abajo
            for zz in llegan.get(k, []):
                for z in range(zz - 4, zz + 5):
                    for x in range(self.X0, self.X1 + 1):
                        if self.dentro(x, z) and band[x - self.X0, z - self.Z0] and self.uso[x - self.X0, z - self.Z0] == U.LIBRE:
                            self.uso[x - self.X0, z - self.Z0] = U.PLAZA
                            self.ysuelo[x - self.X0, z - self.Z0] = y
            lado = 1 if c.tan[len(c.tan) // 2][1] < 0 else -1
            self.parcelas(c, lado, {"familia": 50, "tienda": 12, "posada": 8, "almacen": 8, "herreria": 5, "biblioteca": 5,
                                    "mansion": 6}, anchos=(8, 10, 12), fondos=(10, 10, 12), hueco=(0.6, 0.25, 0.15),
                          retranqueo_max=3, plantas=(2, 2, 3))
        self.base = np.zeros((self.w, self.h), bool)
        for band in bandas.values():
            self.base |= band
        self.base &= ~esc
        self.construir(estilo_gradas)
        self.jardines()
        self.pavimentar()
        self.pretiles(bandas)
        for c in self.casas:
            u = r.random()
            c.ruina = 0 if u < 0.42 else (1 if u < 0.72 else (2 if u < 0.88 else 3))
        self.n_pasadizos = U.pasadizos(self)
        U.cercas(self, prob=0.4)
        U.mobiliario(self, farolas_cada=(18, 18))
        self.mv.volcar()
        G.arruinar(self.o, self.fam, self.casas, self.semilla + 1)
        U.escombros_calle(self)
        # (parte 12c) las calles sin escalones de un bloque y las entradas: el rellano delante y detras de cada puerta y
        # peldanos de uno en uno hasta la calle
        En.suavizar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])
        En.arreglar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])
        # (parte 12b) lo que se ha quedado sin nada debajo se cae: nada flotando
        Fl.asentar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])
        self.o.unir()
        return self

    def pretiles(self, bandas):
        """El pretil en el borde de cada grada donde no hay casa (salvo junto a donde llegan las escaleras)."""
        for k, band in bandas.items():
            y = self.g.y[k]
            za, zb = self.g.filas_z(k)
            for z in range(za, zb + 1):
                b = self.g.banda(k, z)
                if b is None or not self.dentro(b[1], z):
                    continue
                x = b[1]
                i, j = self.i(x, z)
                if self.uso[i, j] in (U.CASA, U.COSA):
                    continue
                if self.libre(x, y + 1, z):
                    self.pon(x, y + 1, z, "sillar_puerto_muro")


# ------------------------------------------------------------------------------------------------ la ciudad alta
ARBOL = (10840, -3640)
R_JARDIN, R_PLAZA = 41, 54
PUENTES = (10802, 10958)
PUERTA_OESTE = (10668, -3500)
PUERTA_SUR = (10950, -3382)


def estilo_alta(lote, r):
    """La ciudad alta: de piedra casi toda, mas mansiones, muchas torrecillas y la pizarra azul de la ciudad."""
    tipo, W = lote["tipo"], lote["W"]
    piedra = str(r.choice(("clara", "gris", "oscura"), p=(0.5, 0.32, 0.18)))
    arriba = str(r.choice(("piedra", "cal", "entramado"), p=(0.72, 0.18, 0.1)))
    if tipo in ("mansion", "biblioteca"):
        arriba = "piedra"
    tejado = "v" if r.random() < 0.5 else "a"
    hastial = "escalonado" if (arriba == "piedra" and r.random() < 0.55) else "alero"
    pizarra = str(r.choice(("pizarra_azul", "pizarra_negra", "pizarra_musgo"), p=(0.5, 0.42, 0.08)))
    torrecilla = None
    if W >= 10 and r.random() < (0.6 if tipo == "mansion" else 0.25):
        torrecilla = "izq" if r.random() < 0.5 else "der"
    return dict(piedra=piedra, arriba=arriba, tejado=tejado, hastial=hastial, pizarra=pizarra,
                postigos=str(r.choice(("verde", "azul", "roja", "azul"))),
                puerta=str(r.choice(("puerta_herrada", "puerta_herrada_negra", "puerta_herrada_verde"))),
                doble=(W >= 12 or tipo in ("posada", "mansion")) and W >= 10,
                buhardillas=(int(r.integers(1, 3)) if tejado == "a" and W >= 10 else 0),
                sotano=r.random() < 0.5, torrecilla=torrecilla)


class Alta(U.Urbe):
    """La ciudad alta, al sur del rio (en lo alto, sobre el acantilado verde): las calles siguen el terreno; la avenida del
    arbol del mirador a la plaza del arbol aureo, la calle real del puente nuevo a la puerta del sur, la del puente viejo a la
    plaza, la del oeste de su puerta a la plaza, dos que cruzan de este a oeste y el mirador por el borde del acantilado con su
    pretil, bancos de cara al mar y atalayas; plazas en los cruces; casas de piedra, muchas mansiones y torrecillas."""

    def __init__(self, t, fam, semilla=6060):
        super().__init__(t, "puerto_alta", 10660, -3880, 11080, -3380, 220, 335, fam, semilla,
                         ajenas=("puerto_catedral", "puerto_murallas"), margen_ajenas=2)
        from puerto import P_ALTO, P_GARGANTA
        tt = t
        alto = (tt.p == P_ALTO) & (tt.g == 12)
        lejos_g = ~dilatar(tt.p == P_GARGANTA, 7)
        m = np.zeros((self.w, self.h), bool)
        mc = np.zeros((self.w, self.h), bool)
        for i in range(self.w):
            x = i + self.X0
            if not 0 <= x - tt.x0 < tt.w:
                continue
            for j in range(self.h):
                z = j + self.Z0
                if not 0 <= z - tt.z0 < tt.h:
                    continue
                a = alto[x - tt.x0, z - tt.z0]
                mc[i, j] = a and lejos_g[x - tt.x0, z - tt.z0]
                d_arbol = math.hypot(x + 0.5 - ARBOL[0] - 0.5, z + 0.5 - ARBOL[1] - 0.5)
                if d_arbol < R_JARDIN:
                    self.uso[i, j] = U.PROHIBIDO
                    mc[i, j] = False
                m[i, j] = mc[i, j] and d_arbol > R_PLAZA + 1
        # (lo de cerca del borde del acantilado: el mirador; las casas, a mas de 9)
        self.base_calle = mc
        borde = ~mc
        self.base = m & ~dilatar(borde & ~self.ajeno, 9)

    def x_mirador(self, z, dentro=4.5):
        """La x del mirador en la fila z: la del borde del acantilado (lo mas al este de lo alto) menos `dentro`."""
        j = z - self.Z0
        if not 0 <= j < self.h:
            return None
        xs = np.nonzero(self.base_calle[:, j])[0]
        if len(xs) == 0:
            return None
        return xs.max() + self.X0 - dentro

    def sur_garganta(self, x):
        """La primera z (de norte a sur) de lo alto en la columna x, pasada la garganta."""
        i = x - self.X0
        zs = np.nonzero(self.base_calle[i, :])[0]
        return (zs.min() + self.Z0) if len(zs) else None

    def hacer(self):
        r = self.r
        Zn, Zs = self.Z0 + 10, self.Z1 - 12
        # el mirador por el borde del acantilado
        mir = [(self.x_mirador(z) + 0.5, z + 0.5) for z in range(Zn + 6, Zs - 4, 12) if self.x_mirador(z) is not None]
        mirador = self.calle("mirador", mir, 6, material="losas_puerto", principal=True)
        # la avenida del arbol: del mirador a la plaza
        xm = self.x_mirador(ARBOL[1], 6)
        avenida = self.calle("avenida", [(xm + 0.5, ARBOL[1] + 0.5), (xm - 40, ARBOL[1] + 0.5),
                                         (ARBOL[0] + R_PLAZA + 2.5, ARBOL[1] + 0.5)], 10, principal=True, suave=10)
        # la calle real: del puente nuevo a la puerta del sur, con curvas
        zp = self.sur_garganta(PUENTES[1]) or (Zn + 10)
        real = self.calle("real", [(PUENTES[1] + 0.5, zp + 2), (PUENTES[1] - 6, zp + 50), (10944, -3735), (10952, -3690),
                                   (10950, -3600), (10940, -3540), (10956, -3470), (PUERTA_SUR[0] + 0.5, PUERTA_SUR[1] - 12)],
                          9, principal=True)
        zv = self.sur_garganta(PUENTES[0]) or (Zn + 10)
        viejo = self.calle("viejo", [(PUENTES[0] + 0.5, zv + 2), (PUENTES[0] + 8, zv + 40), (ARBOL[0] - 4, ARBOL[1] - R_PLAZA - 2)],
                           7)
        oeste = self.calle("oeste", [(PUERTA_OESTE[0] + 14, PUERTA_OESTE[1] + 0.5), (10730, -3515), (10775, -3555),
                                     (ARBOL[0] - R_PLAZA * 0.72, ARBOL[1] + R_PLAZA * 0.72)], 7)
        cruce_n = self.calle("cruce_norte", [(10760, -3812), (10820, -3806), (10870, -3800), (10920, -3790), (10990, -3782),
                                             (self.x_mirador(-3775, 6) + 0.5, -3775)], 6)
        noroeste = self.calle("noroeste", [(10712, -3852), (10735, -3800), (10760, -3745), (10790, -3712),
                                           (ARBOL[0] - R_PLAZA * 0.72, ARBOL[1] - R_PLAZA * 0.72)], 6)
        catedral_n = self.calle("catedral_norte", [(10700, -3735), (10740, -3742), (10790, -3755)], 5)
        catedral_s = self.calle("catedral_sur", [(10700, -3580), (10745, -3570), (10790, -3575),
                                                 (ARBOL[0] - R_PLAZA * 0.95, ARBOL[1] + R_PLAZA * 0.3)], 5)
        suroeste = self.calle("suroeste", [(10700, -3455), (10745, -3440), (10790, -3418), (10840, -3405)], 5)
        cruce_s = self.calle("cruce_sur", [(10745, -3520), (10800, -3505), (10870, -3512), (10950, -3520),
                                           (self.x_mirador(-3525, 6) + 0.5, -3525)], 6)
        sudoeste = self.calle("sudoeste", [(ARBOL[0] + 5, ARBOL[1] + R_PLAZA + 2), (10850, -3540), (10840, -3470),
                                           (10870, -3420)], 6)
        callejon = self.calle("callejon", [(10990, -3700), (11010, -3660), (11000, -3600), (11005, -3560)], 5)
        # las plazas: la del arbol (el anillo de losas alrededor del jardin), la del cruce de la avenida con la calle real,
        # la de la puerta del sur y la de llegada del puente nuevo
        yp = int(np.median([self.ter(int(ARBOL[0] + R_JARDIN * math.cos(a)), int(ARBOL[1] + R_JARDIN * math.sin(a)))
                            for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]))
        self.plaza("arbol", ARBOL[0] + 0.5, ARBOL[1] + 0.5, R_PLAZA, R_PLAZA, y=yp, borde=0.0)
        self.plaza("real", 10950.5, -3639.5, 13, 11)
        self.plaza("sur", PUERTA_SUR[0] + 0.5, PUERTA_SUR[1] - 22, 11, 9)
        self.plaza("puente", PUENTES[1] + 0.5 - 4, zp + 14, 9, 8)
        tipos = {"mansion": 24, "familia": 34, "biblioteca": 9, "tienda": 14, "posada": 8, "herreria": 5, "almacen": 6}
        # el lado del mirador que da a tierra (las casas miran al mar)
        lado_m = 1 if mirador.tan[len(mirador.tan) // 2][1] > 0 else -1
        self.parcelas(mirador, lado_m, tipos, anchos=(10, 12, 14), fondos=(12, 14, 16), hueco=(0.4, 0.3, 0.3))
        for c in (avenida, real, viejo, oeste, cruce_n, cruce_s, sudoeste, callejon, noroeste, catedral_n, catedral_s,
                  suroeste):
            for lado in (1, -1):
                self.parcelas(c, lado, tipos, anchos=(10, 12, 14), fondos=(12, 14, 16), hueco=(0.45, 0.3, 0.25), ini=6,
                              fin=6)
        self.construir(estilo_alta)
        self.jardines()
        self.pavimentar()
        self.jardin_arbol(yp)
        self.pretil_mirador(mirador)
        for c in self.casas:
            u = r.random()
            c.ruina = 0 if u < 0.45 else (1 if u < 0.75 else (2 if u < 0.9 else 3))
        self.n_pasadizos = U.pasadizos(self)
        U.cercas(self, prob=0.5)
        U.mobiliario(self)
        self.atalayas(mirador)
        self.mv.volcar()
        G.arruinar(self.o, self.fam, self.casas, self.semilla + 1)
        U.escombros_calle(self)
        # (parte 12c) las calles sin escalones de un bloque y las entradas: el rellano delante y detras de cada puerta y
        # peldanos de uno en uno hasta la calle
        En.suavizar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])
        En.arreglar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])
        # (parte 12b) lo que se ha quedado sin nada debajo se cae: nada flotando
        Fl.asentar(self.o, Fl.cimas_de(self.t, self.o), apoyos=[Fl.obra_de_bin("puerto_muelles")])
        self.o.unir()
        return self

    def jardin_arbol(self, y):
        """La plaza del arbol aureo: el murete alrededor del jardin (a 41, con cuatro entradas), bancos de cara al arbol y
        farolas en el anillo."""
        cx, cz = ARBOL[0] + 0.5, ARBOL[1] + 0.5
        for ang in np.linspace(0, 2 * math.pi, 360, endpoint=False):
            x = int(math.floor(cx + (R_JARDIN + 0.5) * math.cos(ang)))
            z = int(math.floor(cz + (R_JARDIN + 0.5) * math.sin(ang)))
            if min(abs(((ang + math.pi / 4) % (math.pi / 2)) - math.pi / 4), 9) < 0.06:
                continue
            if self.dentro(x, z) and self.uso[x - self.X0, z - self.Z0] == U.PLAZA:
                self.pon(x, y + 1, z, "sillar_puerto_muro")
                self.uso[x - self.X0, z - self.Z0] = U.COSA
        for k in range(16):
            ang = k * 2 * math.pi / 16 + 0.1
            x = int(math.floor(cx + (R_JARDIN + 3) * math.cos(ang)))
            z = int(math.floor(cz + (R_JARDIN + 3) * math.sin(ang)))
            if self.dentro(x, z) and self.uso[x - self.X0, z - self.Z0] == U.PLAZA and self.libre(x, y + 1, z):
                if k % 4 == 1:
                    self.farola(x, z)
                else:
                    self.pon(x, y + 1, z, "banco_roble", facing=U.cardinal(cx - x, cz - z))
                    self.uso[x - self.X0, z - self.Z0] = U.COSA

    def pretil_mirador(self, c):
        """El pretil del mirador: por el lado del acantilado, lo de mas al este de cada fila (con bancos de cara al mar)."""
        r = self.r
        for j in range(self.h):
            z = j + self.Z0
            xs = np.nonzero(self.uso[:, j] == U.CALLE)[0]
            if len(xs) == 0:
                continue
            i = xs.max()
            if self.cid[i, j] != self.calles.index(c):
                continue
            x = i + self.X0
            y = int(self.ysuelo[i, j])
            self.pon(x, y + 1, z, "sillar_puerto_muro")
            self.uso[i, j] = U.COSA
            if r.random() < 0.06 and self.uso[i - 1, j] == U.CALLE and self.libre(x - 1, y + 1, z):
                self.pon(x - 1, y + 1, z, "banco_roble", facing="east")
                self.uso[i - 1, j] = U.COSA

    def atalayas(self, c):
        """Las atalayas del mirador: torres redondas en el borde, de trecho en trecho."""
        from torres import Torre
        r = self.r
        for f in (0.12, 0.38, 0.66, 0.9):
            k = c.en(c.s[-1] * f)
            x, z = c.pts[k]
            x = int(x + 2)
            z = int(z)
            if not self.dentro(x, z):
                continue
            y = int(self.suelo(x, z))
            tw = Torre(self.o, x, z, y, 3.5, int(r.integers(16, 24)), np.random.default_rng(int(r.integers(1 << 30))),
                       techo="cono" if r.random() < 0.6 else "almenas", piedra="sillar_puerto", cimiento=self.ter)
            tw.hacer()


def puntos(hechos):
    """Sitios para las capturas de la prueba del cliente (de la ciudad hecha): plazas, calles, un pasadizo, una casa hundida y
    una sala por dentro."""
    out = {}
    for nombre, u in hechos.items():
        d = {}
        for p in u.plazas:
            d["plaza_" + p["nombre"]] = [p["cx"], p["y"], p["cz"]]
        for c in u.calles:
            if c.nombre == "paseo" or len(c.pts) < 10:
                continue
            k = c.en(c.s[-1] * 0.35)
            x, z = c.pts[k]
            tx, tz = c.tan[k]
            d["calle_" + c.nombre] = [x, int(u.suelo(int(math.floor(x)), int(math.floor(z)))), z, tx, tz]
        for (xz, f, S) in getattr(u, "pasos", [])[:2]:
            d.setdefault("pasadizo", [xz[0], S, xz[1], f])
        for c in u.casas:
            if c.ruina >= 3 and "hundida" not in d:
                x, z = c.xz(c.W // 2, c.F // 2)
                d["hundida"] = [x, c.S, z, c.m.cara]
            if c.ruina == 0 and c.tipo in ("familia", "mansion") and "sala_" + c.tipo not in d:
                q = [q for q in getattr(c, "cuartos", []) if q.k == 0 and q.tipo in ("sala", "salon")]
                if q:
                    x, z = c.xz(1, 1)
                    x2, z2 = c.xz(c.W - 2, c.v_tab - 1)
                    d["sala_" + c.tipo] = [x, c.S + 1, z, x2, z2]
        out[nombre] = d
    return out


def main(guardar=False):
    t = Terreno(TERRENO)
    fam = T.Familia("talla_casas")
    que = os.environ.get("BARRIOS", "gradas,baja,alta").split(",")
    hechos = {}
    if "gradas" in que:
        gr = Gradas(t, fam).hacer()
        print("gradas: casas", len(gr.casas), "pasadizos", gr.n_pasadizos, "piezas", len(fam.piezas))
        hechos["gradas"] = gr
    if "baja" in que:
        baja = Baja(t, fam, gradas=hechos["gradas"].o if "gradas" in hechos else None).hacer()
        print("ciudad baja: casas", len(baja.casas), "pasadizos", baja.n_pasadizos, "piezas", len(fam.piezas))
        hechos["baja"] = baja
    if "alta" in que:
        al = Alta(t, fam).hacer()
        print("ciudad alta: casas", len(al.casas), "pasadizos", al.n_pasadizos, "piezas", len(fam.piezas))
        hechos["alta"] = al
    if guardar:
        for u in hechos.values():
            print("guardada", u.o.guardar())
        print("familia", fam.guardar(), len(fam.piezas), "piezas")
        import json
        try:
            os.makedirs("/tmp/casas", exist_ok=True)
            with open("/tmp/casas/sitios.json", "w") as fh:
                json.dump(puntos(hechos), fh, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
        except Exception as e:  # (solo para elegir las capturas)
            print("sin sitios:", e)
    return t, fam, hechos


if __name__ == "__main__":
    main(guardar="--guardar" in sys.argv)
