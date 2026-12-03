"""Las entradas, bien hechas (parte 12c, 3-12-2026: "no quiero que lo hagas mal las entradas, es como si fueras y haya un
bache y te caes"; ver la regla 6 de `CLAUDE.md`): toda puerta, portada o paso se cruza andando sin baches, sin huecos y sin
caerse, con un rellano delante y detras.

Junta las obras en el orden del generador sobre el terreno (como `flotantes.py`) y, para cada puerta (la mitad de abajo de
cada bloque de puerta) y para los pasos que se le dan (`PASOS`: las puertas de las murallas y del castillo, que son anchas y
sin puerta en medio), mira a lo largo del paso, hacia los dos lados:

- **el umbral**: debajo de la puerta, suelo;
- **el rellano**: la celda de delante y la de detras, al mismo nivel que el umbral (como mucho 1/8 de diferencia: una
  alfombra), sin agujero debajo y con dos de alto libres encima;
- **lo de despues** (hasta 3 celdas): se sigue andando sin saltar (cada paso, como mucho medio bloque: una losa o un peldano
  de escalera; o una escalera de bloques de escalera bien puesta) y sin caer mas de medio bloque;
- **el hueco**: dos de alto libres en la puerta.

Uso: `python3 tools/estructuras/entradas.py [obra ...] [--max 30]` (sin obras, todas). Devuelve 1 si encuentra algo.
"""
import os
import re
import sys
from collections import Counter

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, "..", "bloques"))
import flotantes as Fl  # noqa: E402

DIR = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}

# lo que no choca (se pasa a traves): plantas, lo que cuelga, luces pequenas, la telarana, las puertas (se abren), el ancla
# invisible de los barcos...
SIN_CHOQUE = re.compile(
    r"^minecraft:(air|water|cave_air)|^darkcraft:(hierba_alta|helecho|matorral|flores|hongos|juncos|eneas|espigas|brezo|"
    r"aulaga|trebol|cardo|espino|arbusto|lino|vid_|trigo|cebada|amapola|telarana|liana|hiedra|glicinia|musgo_colgante|"
    r"barba|lloros|raices_colgantes|carambano|estalactita|antorcha|vela|fuego|cuerda|red_|estandarte|tapiz|letrero|"
    r"gallardete|charco|nenufar|lenteja|barco\b|barco\[|aplique|farol_pared|escudo_pared|espadas_cruzadas|cuadro|espejo|"
    r"jardinera|ventana_puerto|.*_puerta\b|.*_puerta\[|puerta_|porton_|escalera_mano|flechas_clavadas)")
# lo fino que se pisa (alfombras y capas): su alto
FINO = re.compile(r"^darkcraft:(alfombra|hojarasca|polvo|serrin|lona|piel_oso|capa_)")
# lo que no es suelo sino algo puesto encima (muebles, vallas, cosas): mas alla del rellano se rodea; en el rellano, tapa
COSA = re.compile(r"^(?!darkcraft:(alfombra|polvo|hojarasca|serrin|lona|piel_oso))(?:" + Fl.DE_PIE.pattern +
                  r"|^darkcraft:(?:.*_valla|valla_.*|.*_cancela|.*_muro|farola|poste|banco|mesa|silla|taburete|fardo|"
                  r"almiar|caldero|yunque|armadura|armero|diana|maniqui|pila_agua|altar|estatua|cruz_piedra|lapida|noray|"
                  r"rollo_cuerda|ancla|cepo|rueda|carro|hoguera|brasero|candelabro|barril|caja|sacos|cesta|jarron|urna|"
                  r"maceta)(?=_|\[|$))")

_ALTO = {}


def alto_de(e):
    """El choque de un estado en su celda: (abajo, arriba) en bloques (0 a 1,5) o None si no choca."""
    if e in _ALTO:
        return _ALTO[e]
    r = _alto(e)
    _ALTO[e] = r
    return r


def _alto(e):
    if e.startswith("#") or SIN_CHOQUE.match(e):
        return None
    if FINO.match(e):
        return (0.0, 0.0625)
    b = e.split("[")[0]
    props = {}
    if "[" in e:
        for kv in e[e.index("[") + 1:-1].split(","):
            if "=" in kv:
                k, v = kv.split("=", 1)
                props[k] = v
    nombre = b.split(":")[-1]
    if nombre.endswith("_losa") or nombre == "casco_losa":
        t = props.get("type", "bottom")
        return (0.0, 0.5) if t == "bottom" else ((0.5, 1.0) if t == "top" else (0.0, 1.0))
    if nombre.endswith("_escalera") or nombre == "casco_escalera":
        return (0.0, 1.0)
    if nombre.endswith("_muro") or nombre.endswith("_valla") or nombre.startswith("valla_") or nombre.endswith("_cancela"):
        return (0.0, 1.5)
    if nombre.endswith("_trampilla"):
        if props.get("open") == "true":
            return None
        return (0.0, 0.1875) if props.get("half", "bottom") == "bottom" else (0.8125, 1.0)
    if nombre.startswith("talla_") or nombre in ("casco", "casco_luz"):
        return (0.0, 1.0)
    if nombre.startswith("capa_nieve") or "nieve" in nombre and "layers" in props:
        return (0.0, int(props.get("layers", 1)) / 8.0)
    # lo demas, de su modelo (la caja de todos sus elementos)
    try:
        import ver_modelo as V
        modelos = V.estado(b, props)
        lo, hi = 16.0, 0.0
        for m in modelos:
            ref, rx = m[0], (m[1] if len(m) > 1 else 0)
            elementos, _ = V.modelo(ref)
            for el in elementos:
                y0, y1 = el["from"][1], el["to"][1]
                if rx == 180:
                    y0, y1 = 16 - y1, 16 - y0
                elif rx in (90, 270):
                    y0, y1 = 0.0, 16.0
                lo, hi = min(lo, y0), max(hi, y1)
        if hi <= lo:
            return None
        return (max(0.0, lo / 16.0), min(1.5, hi / 16.0))
    except Exception:
        return (0.0, 1.0)


class Mundo:
    """Un trozo del mundo juntado (las obras sobre el terreno) para andar por el."""

    def __init__(self, caja, orden):
        (self.x0, self.y0, self.z0, self.sx, self.sy, self.sz), self.lista, self.v, self.dueno = \
            Fl.mundo(caja, margen=4, orden=orden)
        self.h = Fl.Terreno().cimas(self.x0, self.z0, self.sx, self.sz)
        self.altos = [alto_de(e) for e in self.lista]
        self.cosas = [bool(COSA.match(e)) for e in self.lista]
        self.sin_cosas = False

    def es_cosa(self, x, y, z):
        i, j, k = x - self.x0, y - self.y0, z - self.z0
        if not (0 <= i < self.sx and 0 <= j < self.sy and 0 <= k < self.sz):
            return False
        w = self.v[i, j, k]
        return w >= 0 and self.cosas[w]

    def techado(self, x, y, z, alto=60):
        """Si hay algo encima (un techo; las copas de los arboles no cuentan) en los `alto` de encima."""
        for j in range(y + 2, y + alto):
            c = self.celda(x, j, z)
            if c is not None and not Fl.VEGETAL.match(self._estado_de(x, j, z)):
                return True
        return False

    def _estado_de(self, x, y, z):
        i, j, k = x - self.x0, y - self.y0, z - self.z0
        if not (0 <= i < self.sx and 0 <= j < self.sy and 0 <= k < self.sz):
            return "#"
        w = self.v[i, j, k]
        return "#" if w < 0 else self.lista[w]

    def fuera(self, x, y, z, d, sg):
        """Si el lado sg de la puerta da afuera (alguna de las 4 celdas de ese lado ve el cielo)."""
        return any(not self.techado(x + d[0] * sg * k, y, z + d[1] * sg * k) for k in range(1, 5))

    def celda(self, x, y, z):
        """El choque de la celda (x, y, z) del mundo: (abajo, arriba) o None."""
        i, j, k = x - self.x0, y - self.y0, z - self.z0
        if not (0 <= i < self.sx and 0 <= k < self.sz):
            return None
        if j < 0:
            return (0.0, 1.0)
        if j >= self.sy:
            return None
        w = self.v[i, j, k]
        if w < 0:
            return (0.0, 1.0) if y <= self.h[i, k] else None
        if self.sin_cosas and self.cosas[w]:
            return None
        return self.altos[w]

    def que(self, x, y, z):
        i, j, k = x - self.x0, y - self.y0, z - self.z0
        if not (0 <= i < self.sx and 0 <= j < self.sy and 0 <= k < self.sz):
            return "?"
        w = self.v[i, j, k]
        if w < 0:
            return "terreno" if y <= self.h[i, k] else "aire"
        return self.lista[w].replace("darkcraft:", "")

    def libre_de(self, x, z, s, alto=1.8):
        """Si hay `alto` libre encima de una superficie a la altura s en la columna (x, z)."""
        y = int(np.floor(s))
        while y < s + alto:
            c = self.celda(x, y, z)
            if c is not None:
                lo, hi = y + c[0], y + c[1]
                if hi > s + 1e-6 and lo < s + alto - 1e-6:
                    return False
            y += 1
        return True

    def piso(self, x, z, ref, abajo=4):
        """Si hay suelo (algo que choca) en la columna de ref + 1 a ref - abajo (para distinguir un agujero de un estorbo)."""
        y = int(np.floor(ref + 1))
        while y >= ref - abajo - 1:
            if self.celda(x, y, z) is not None:
                return True
            y -= 1
        return False

    def superficie(self, x, z, ref, abajo=4, arriba=1.6):
        """La superficie donde se pisa en la columna (x, z) cerca de la altura `ref` (de ref + arriba a ref - abajo): la
        mas alta con sitio encima; None si no hay (un agujero)."""
        mejor = None
        y = int(np.floor(ref + arriba))
        while y >= ref - abajo - 1:
            c = self.celda(x, y, z)
            if c is not None:
                s = y + c[1]
                if s <= ref + arriba and s >= ref - abajo and self.libre_de(x, z, s):
                    mejor = s
                    break
            y -= 1
        return mejor


def escalon_bueno(m, x, y, z, hacia):
    """Si la celda (x, y, z) es un peldano de escalera que sube en la direccion `hacia` (asi un desnivel de un bloque se
    sube andando)."""
    e = m.que(x, y, z)
    if "_escalera[" not in e or "half=bottom" not in e:
        return False
    f = re.search(r"facing=(\w+)", e).group(1)
    return DIR[f] == hacia


def mirar_paso(m, x, y, z, d, ancho=1, nombre="puerta", largo=3):
    """Los problemas de un paso por (x, y, z) (la celda de los pies en la puerta) a lo largo de d, hacia los dos lados."""
    mal = []
    dx, dz = d
    s0 = m.superficie(x, z, y, abajo=1.2, arriba=0.3)
    if s0 is None:
        return [("sin umbral", (x, y, z), "debajo: %s" % m.que(x, y - 1, z))]
    if not m.libre_de(x, z, s0, 1.8):
        mal.append(("hueco bajo", (x, y, z), "encima: %s" % m.que(x, int(np.floor(s0 + 1.8)), z)))
    lados = {sg: m.fuera(x, y, z, d, sg) for sg in (1, -1)}
    exterior = any(lados.values())
    for sg in (1, -1):
        lado = ("fuera" if lados[sg] else "dentro") + ("+" if sg == 1 else "-")
        prev = s0
        # (por dentro: el rellano y que no haya un agujero justo detras; por fuera, hasta `largo`)
        for k in range(1, (largo if lados[sg] else 2) + 1):
            X, Z = x + dx * sg * k, z + dz * sg * k
            if k == 1:
                for yy in (y, y + 1):
                    if m.es_cosa(X, yy, Z):
                        mal.append(("tapada %s" % lado[:-1], (X, yy, Z), m.que(X, yy, Z)))
                        break
            m.sin_cosas = k >= 2
            s = m.superficie(X, Z, prev, abajo=3.5, arriba=1.6)
            m.sin_cosas = False
            lado_ = lado[:-1]
            if s is None:
                if k >= 2 and m.piso(X, Z, prev):
                    break        # (un estorbo, no un agujero: se rodea)
                mal.append(("agujero %s" % lado_, (X, y, Z), "a %d de la puerta; debajo: %s" % (k, m.que(X, y - 1, Z))))
                break
            dif = s - prev
            if k == 1 and abs(dif) > 0.13:
                mal.append(("sin rellano %s" % lado_, (X, int(np.floor(s)), Z),
                            "%+.2f respecto al umbral (%s)" % (dif, m.que(X, int(np.floor(s - 0.01)), Z))))
                break
            if dif > 0.55:
                hacia = (dx * sg, dz * sg)
                if not (dif <= 1.01 and escalon_bueno(m, X, int(np.floor(s - 0.01)), Z, hacia)):
                    mal.append(("escalon %s" % lado_, (X, int(np.floor(s)), Z), "sube %.2f a %d de la puerta (%s)" %
                                (dif, k, m.que(X, int(np.floor(s - 0.01)), Z))))
                    break
            elif dif < -0.55:
                # (bajando: la celda de antes es un peldano con lo alto hacia la puerta y lo bajo hacia esta: se baja de medio
                # en medio; si el peldano esta en esta celda con lo alto un bloque por debajo, al bajar se cae uno y al subir
                # hay que saltar)
                hacia = (-dx * sg, -dz * sg)
                ant = (x + dx * sg * (k - 1), z + dz * sg * (k - 1))
                if not (dif >= -1.01 and escalon_bueno(m, ant[0], int(np.floor(prev - 0.01)), ant[1], hacia)):
                    mal.append(("bache %s" % lado_, (X, int(np.floor(s)), Z), "baja %.2f a %d de la puerta (%s)" %
                                (-dif, k, m.que(X, int(np.floor(s - 0.01)), Z))))
                    break
            prev = s
    return mal


def puertas(m, propia):
    """Las celdas de abajo de las puertas (x, y, z, facing) de la obra."""
    out = []
    for i, e in enumerate(m.lista):
        b = e.split("[")[0]
        if ("_puerta" in b or "puerta_" in b or "porton" in b) and "half=lower" in e:
            f = re.search(r"facing=(\w+)", e).group(1)
            for (a, j, k) in np.argwhere((m.v == i) & propia):
                out.append((int(a + m.x0), int(j + m.y0), int(k + m.z0), f, b.replace("darkcraft:", ""), "open=true" in e))
    return out


def mirar(nombre, maximo=30, todo=False, pasos=()):
    orden = Fl.zona(nombre)
    caja, _, _ = Fl.cache(nombre)
    m = Mundo(caja, orden)
    ox, oy, oz = caja[0] - m.x0, caja[1] - m.y0, caja[2] - m.z0
    propia = np.zeros(m.v.shape, bool)
    propia[ox:ox + caja[3], oy:oy + caja[4], oz:oz + caja[5]] = True
    propia &= m.dueno == orden.index(nombre)
    problemas = []
    ps = puertas(m, propia)
    for (x, y, z, f, b, abierta) in ps:
        for p in mirar_paso(m, x, y, z, DIR[f]):
            problemas.append(p + (b + (" (abierta)" if abierta else ""),))
    # los pasos de las puertas grandes (las de las murallas y del castillo): dos hojas abiertas a los lados de un paso ancho;
    # se mira por el medio del paso, de 14 por fuera a 14 por dentro
    abiertas = [(x, y, z, f) for (x, y, z, f, b, ab) in ps if ab and b.endswith("negra_puerta")]
    vistos = set()
    for (x, y, z, f) in abiertas:
        d = DIR[f]
        lat = (d[1], d[0])
        for w in (3, 4, 5):
            otra = (x + lat[0] * w, y, z + lat[1] * w, f)
            if otra in abiertas:
                cx, cz = (x + otra[0]) / 2.0, (z + otra[2]) / 2.0
                if (round(cx), round(cz)) in vistos:
                    continue
                vistos.add((round(cx), round(cz)))
                for p in mirar_paso(m, int(round(cx)), y, int(round(cz)), d, largo=14):
                    problemas.append(p + ("paso de la puerta grande",))
    for (nom, x, y, z, eje) in pasos:
        d = (1, 0) if eje == "x" else (0, 1)
        for p in mirar_paso(m, x, y, z, d, largo=6):
            problemas.append(p + (nom,))
    cuenta = Counter(p[0] for p in problemas)
    lin = ["%s: puertas %d, problemas %d %s" % (nombre, len(ps), len(problemas), dict(cuenta))]
    for p in (problemas if todo else problemas[:maximo]):
        lin.append("   %-18s en %s: %s [%s]" % p)
    return problemas, "\n".join(lin)


class EnObra:
    """Lo mismo que `Mundo` pero sobre una obra en memoria (`obra.Obra`) con el terreno y otras obras de apoyo, para
    arreglarla: lo que se pone va a la obra."""

    def __init__(self, o, cimas, apoyos=()):
        self.o = o
        self.h = np.asarray(cimas)
        self.apoyos = apoyos
        self.sin_cosas = False
        self._altos = {}
        self._cosas = {}

    def _estado(self, x, y, z):
        o = self.o
        if o.dentro(x, y, z):
            w = int(o.v[x - o.x0, y - o.y0, z - o.z0])
            if w != 0:
                return o.paleta[w]
        for ap in self.apoyos:
            if ap.dentro(x, y, z):
                w = int(ap.v[x - ap.x0, y - ap.y0, z - ap.z0])
                if w != 0:
                    return ap.paleta[w]
        i, k = x - o.x0, z - o.z0
        if 0 <= i < o.sx and 0 <= k < o.sz and y <= self.h[i, k]:
            return "#terreno"
        return "#aire"

    def celda(self, x, y, z):
        e = self._estado(x, y, z)
        if e == "#terreno":
            return (0.0, 1.0)
        if e == "#aire":
            return None
        if self.sin_cosas and self.es_cosa_e(e):
            return None
        return alto_de(e)

    def es_cosa_e(self, e):
        if e not in self._cosas:
            self._cosas[e] = bool(COSA.match(e))
        return self._cosas[e]

    def es_cosa(self, x, y, z):
        return self.es_cosa_e(self._estado(x, y, z))

    def que(self, x, y, z):
        e = self._estado(x, y, z)
        return {"#terreno": "terreno", "#aire": "aire"}.get(e, e.replace("darkcraft:", ""))

    def poner(self, x, y, z, b, **p):
        self.o.poner(x, y, z, b, **p)

    libre_de = Mundo.libre_de
    superficie = Mundo.superficie
    piso = Mundo.piso

    def _estado_de(self, x, y, z):
        return self._estado(x, y, z)
    techado = Mundo.techado
    fuera = Mundo.fuera


SUELO_DE_PASO = "losas_puerto"
# lo que es suelo (se puede cavar para hacer un peldano): el terreno y los pavimentos
SUELO = re.compile(r"^#terreno|^darkcraft:(adoquin|losas|tierra|hierba|grava|piedra_rio|musgo|arena|barro|enlosado|turba|"
                   r"lodo|camino|roca|caliza)")


def _material_suelo(m, x, y, z):
    """El bloque del suelo de debajo de una puerta (para poner otro igual en el rellano)."""
    e = m._estado(x, y, z)
    if e.startswith("#") or alto_de(e) != (0.0, 1.0) or "talla_" in e:
        return "darkcraft:" + SUELO_DE_PASO
    return e


def _poner_estado(m, x, y, z, e):
    from obra import leer_texto
    b, props = leer_texto(e)
    m.poner(x, y, z, b, **props)


# los pavimentos de calles y caminos que se suavizan (los escalones de un bloque, con un peldano o una losa)
SUAVIZABLE = ("adoquin_puerto", "adoquin", "losas_puerto", "piedra_rio", "grava", "losas_pizarra")


def suavizar(o, cimas, apoyos=(), log=print, materiales=SUAVIZABLE):
    """Las calles y los caminos sin escalones de un bloque (parte 12c: "como si fueras y haya un bache"): donde una celda del
    pavimento queda un bloque por debajo de otra de al lado (tambien de pavimento), encima de la de abajo un peldano de su
    material con lo alto hacia la de arriba (si da a una sola) o una losa (si da a mas de una), con dos de alto libres. Asi se
    sube y se baja de medio en medio. Devuelve cuantos."""
    hecho = Counter()
    m = EnObra(o, cimas, apoyos)
    mats = {"darkcraft:" + b for b in materiales}
    sx, sz = o.sx, o.sz
    # la cima de cada columna de la obra con pavimento: (y del bloque, material)
    T = np.full((sx, sz), -9999, np.int32)
    M = {}
    pal = o.paleta
    es_mat = np.array([e in mats for e in pal])
    vacio = np.array([i == 1 or e.startswith("minecraft:air") for i, e in enumerate(pal)])
    for (i, k) in np.argwhere(es_mat[o.v].any(axis=1)):
        col = o.v[i, :, k]
        js = np.nonzero(es_mat[col])[0]
        j = int(js[-1])
        # (con dos libres encima y al aire libre: las calles, no los suelos de dentro de las casas)
        if j + 2 < o.sy and (vacio[col[j + 1]] or col[j + 1] == 0) and (vacio[col[j + 2]] or col[j + 2] == 0) and \
                not (~vacio[col[j + 1:]] & (col[j + 1:] != 0)).any():
            T[i, k] = j
            M[(i, k)] = pal[col[j]]
    nuevos = []
    for (i, k), mat in M.items():
        j = T[i, k]
        arriba, abajo = [], []
        for (di, dk), nombre in (((1, 0), "east"), ((-1, 0), "west"), ((0, 1), "south"), ((0, -1), "north")):
            ii, kk = i + di, k + dk
            if not (0 <= ii < sx and 0 <= kk < sz) or (ii, kk) not in M:
                continue
            if T[ii, kk] == j + 1:
                arriba.append(nombre)
            elif T[ii, kk] == j - 1:
                abajo.append(nombre)
        if not arriba:
            continue
        b = mat.split("[")[0].replace("darkcraft:", "")
        if len(arriba) == 1:
            nuevos.append((i, j + 1, k, b + "_escalera", dict(facing=arriba[0], half="bottom", shape="straight",
                                                              waterlogged="false")))
        else:
            nuevos.append((i, j + 1, k, b + "_losa", dict(type="bottom", waterlogged="false")))
    for (i, j, k, b, props) in nuevos:
        o.v[i, j, k] = o.estado(b, **props)
        hecho["peldano" if "escalera" in b else "losa"] += 1
    if log and hecho:
        log("suavizar %s: %s" % (o.nombre, dict(hecho)))
    return hecho


def _hacia(v):
    return [n for n, w in DIR.items() if w == v][0]


def arreglar(o, cimas, apoyos=(), log=print, largo=3, piedra="sillar_puerto"):
    """Arregla las entradas de una obra en memoria (ver el principio del fichero): para cada puerta, delante y detras, el
    rellano a la altura del umbral (sin nada encima que estorbe: muebles, vallas, cosas) y, por el lado de fuera, si el
    suelo de despues queda mas bajo o mas alto, peldanos de escalera de uno en uno hasta el (con su relleno debajo). Lo que
    no se puede arreglar (una puerta que da contra una pared) se cuenta. Devuelve {que: cuantos}."""
    hecho = Counter()
    m = EnObra(o, cimas, apoyos)
    idx = [i for i, e in enumerate(o.paleta) if ("_puerta" in e.split("[")[0] or "puerta_" in e.split("[")[0]
                                                or "porton" in e) and "half=lower" in e]
    if not idx:
        return hecho
    for (i, j, k) in np.argwhere(np.isin(o.v, idx)):
        x, y, z = int(i + o.x0), int(j + o.y0), int(k + o.z0)
        e = o.paleta[o.v[i, j, k]]
        if "half=lower" not in e:
            continue
        d = DIR[re.search(r"facing=(\w+)", e).group(1)]
        dx, dz = d
        umbral = m.superficie(x, z, y, abajo=1.2, arriba=0.3)
        if umbral is None:
            m.poner(x, y - 1, z, SUELO_DE_PASO)
            hecho["umbral puesto"] += 1
            umbral = float(y)
        suelo_b = _material_suelo(m, x, y - 1, z)
        lados = {sg: m.fuera(x, y, z, d, sg) for sg in (1, -1)}
        for sg in (1, -1):
            X, Z = x + dx * sg, z + dz * sg
            # 1. lo que estorba en el rellano (muebles, vallas, cosas, escombros, lo colgado a la altura de la cabeza, ramas y
            # hojas de un arbol, telaranas): todo lo que no es un bloque entero de la obra
            for yy in (y, y + 1, y + 2):
                e_ = m._estado(X, yy, Z)
                if e_.startswith("#") or e_ == "minecraft:air":
                    continue
                c_ = alto_de(e_)
                quita = Fl.VEGETAL.match(e_) or (yy < y + 2 and (m.es_cosa(X, yy, Z) or (c_ is not None and c_ != (0.0, 1.0))
                                                                 or "telarana" in e_ or "viga_" in e_))
                if quita and "_puerta" not in e_ and "puerta_" not in e_:
                    m.poner(X, yy, Z, "minecraft:air")
                    hecho["rellano despejado"] += 1
            # 2. el rellano a la altura del umbral (llano: un peldano no es rellano)
            s1 = m.superficie(X, Z, umbral, abajo=3.5, arriba=1.6)
            escalon = s1 is not None and "_escalera" in m._estado(X, int(np.floor(s1 - 0.01)), Z)
            if s1 is None or abs(s1 - umbral) > 0.13 or escalon:
                pared = [yy for yy in (y, y + 1) if Fl.entero_de(m._estado(X, yy, Z)) and not m.es_cosa(X, yy, Z)
                         and not SUELO.match(m._estado(X, yy, Z))]
                if pared:
                    hecho["da contra una pared"] += 1
                    continue
                for yy in (y, y + 1):
                    m.poner(X, yy, Z, "minecraft:air")
                _poner_estado(m, X, y - 1, Z, suelo_b)
                if lados[sg]:
                    # (por fuera, el relleno hasta el suelo; por dentro no: no se hacen pilares en el cuarto de abajo)
                    for yy in range(y - 2, y - 12, -1):
                        if m.celda(X, yy, Z) is not None:
                            break
                        m.poner(X, yy, Z, piedra)
                hecho["rellano hecho"] += 1
            if not lados[sg]:
                continue
            # 3. lo de despues, por fuera: peldanos de uno en uno hasta el suelo. Solo se empieza un tramo en lo que mira
            # `mirar_paso` (`largo`, 3: mas alla ya no es la entrada; un tramo empezado alli bajaba por el borde de una
            # escalinata que tiene la suya de lado), pero el que se empieza se acaba, aunque pase de `largo` (hasta 8)
            prev = umbral
            en_tramo = False
            for kk in range(2, 9):
                if kk > largo and not en_tramo:
                    break
                X, Z = x + dx * sg * kk, z + dz * sg * kk
                for yy in range(int(round(prev)), int(round(prev)) + 3):
                    if Fl.VEGETAL.match(m._estado(X, yy, Z)):
                        m.poner(X, yy, Z, "minecraft:air")
                m.sin_cosas = True
                s = m.superficie(X, Z, prev, abajo=6, arriba=2.2)
                m.sin_cosas = False
                if s is not None:
                    dif = s - prev
                    Xa, Za = x + dx * sg * (kk - 1), z + dz * sg * (kk - 1)
                    bien = abs(dif) <= 0.55
                    # (como en `mirar_paso`: bajando, si la de antes es un peldano con lo alto hacia la puerta; subiendo, si
                    # esta lo es con lo alto hacia fuera)
                    bien = bien or (-1.01 <= dif < 0 and escalon_bueno(m, Xa, int(np.floor(prev - 0.01)), Za,
                                                                        (-dx * sg, -dz * sg)))
                    bien = bien or (0 < dif <= 1.01 and escalon_bueno(m, X, int(np.floor(s - 0.01)), Z, (dx * sg, dz * sg)))
                    if bien:
                        prev = s
                        en_tramo = False
                        continue
                if s is None and m.piso(X, Z, prev, abajo=6):
                    break           # (un estorbo: se rodea)
                yb = int(round(prev)) - 1          # la celda del suelo a la altura prev
                Xa, Za = x + dx * sg * (kk - 1), z + dz * sg * (kk - 1)
                sigue = escalon_bueno(m, Xa, int(np.floor(prev - 0.01)), Za, (-dx * sg, -dz * sg))
                if (s is None or s < prev) and sigue:
                    # (la de antes ya es un peldano: este, uno mas abajo)
                    yb -= 1
                    prev = prev - 1.0
                if s is None or s < prev:
                    # baja: un peldano (lo alto hacia la puerta) a la altura del suelo de antes, y relleno debajo (en lugar de
                    # una losa o un peldano de la calle o de una planta; no de un bloque entero que no sea suelo)
                    e_b = m._estado(X, yb, Z)
                    if (Fl.entero_de(e_b) and not SUELO.match(e_b) and not m.es_cosa(X, yb, Z)
                            and not Fl.VEGETAL.match(e_b)):
                        hecho["no se puede (baja)"] += 1
                        break
                    for yy in (yb + 1, yb + 2):
                        e_ = m._estado(X, yy, Z)
                        if m.es_cosa(X, yy, Z) or Fl.VEGETAL.match(e_):
                            m.poner(X, yy, Z, "minecraft:air")
                    m.poner(X, yb, Z, piedra + "_escalera", facing=_hacia((-dx * sg, -dz * sg)), half="bottom",
                            shape="straight", waterlogged="false")
                    # (el relleno de debajo, hasta el suelo: tambien en lugar de plantas, vallas y cosas)
                    for yy in range(yb - 1, yb - 14, -1):
                        e_ = m._estado(X, yy, Z)
                        if m.celda(X, yy, Z) is not None and not (m.es_cosa(X, yy, Z) or Fl.VEGETAL.match(e_)):
                            break
                        m.poner(X, yy, Z, piedra)
                    hecho["peldano (baja)"] += 1
                    en_tramo = True
                else:
                    # sube: un peldano (lo alto hacia fuera) en lugar del suelo de delante
                    if s - prev > 1.05:
                        hecho["no se puede (sube mas de uno)"] += 1
                        break
                    estorba = [yy for yy in (yb + 2, yb + 3) if m.celda(X, yy, Z) is not None and not m.es_cosa(X, yy, Z)
                               and not SUELO.match(m._estado(X, yy, Z))]
                    if estorba or not (SUELO.match(m._estado(X, yb + 1, Z)) or m.es_cosa(X, yb + 1, Z)
                                       or Fl.VEGETAL.match(m._estado(X, yb + 1, Z))):
                        hecho["no se puede (sube)"] += 1
                        break
                    m.poner(X, yb + 1, Z, piedra + "_escalera", facing=_hacia((dx * sg, dz * sg)), half="bottom",
                            shape="straight", waterlogged="false")
                    for yy in (yb + 2, yb + 3):
                        if m.celda(X, yy, Z) is not None or Fl.VEGETAL.match(m._estado(X, yy, Z)):
                            m.poner(X, yy, Z, "minecraft:air")
                    hecho["peldano (sube)"] += 1
                    prev = prev + 1.0
                    en_tramo = True
    if log and hecho:
        log("entradas %s: %s" % (o.nombre, ", ".join("%s %d" % kv for kv in sorted(hecho.items(), key=lambda kv: -kv[1]))))
    return hecho


def main():
    args = sys.argv[1:]
    maximo = 30
    if "--max" in args:
        maximo = int(args[args.index("--max") + 1])
        del args[args.index("--max"):args.index("--max") + 2]
    todo = "--todo" in args
    nombres = [a for a in args if not a.startswith("--")] or (Fl.CARCAVA + Fl.ORDEN)
    malos = 0
    for n in nombres:
        probs, inf = mirar(n, maximo, todo)
        print(inf, flush=True)
        malos += len(probs)
    print("entradas mal, en total:", malos)
    return 1 if malos else 0


if __name__ == "__main__":
    sys.exit(main())
