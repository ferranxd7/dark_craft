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
    for sg in (1, -1):
        lado = "fuera" if sg == 1 else "dentro"
        prev = s0
        for k in range(1, largo + 1):
            X, Z = x + dx * sg * k, z + dz * sg * k
            s = m.superficie(X, Z, prev, abajo=3.5, arriba=1.6)
            if s is None:
                mal.append(("agujero %s" % lado, (X, y, Z), "a %d de la puerta; debajo: %s" % (k, m.que(X, y - 1, Z))))
                break
            dif = s - prev
            if k == 1 and abs(dif) > 0.13:
                mal.append(("sin rellano %s" % lado, (X, int(np.floor(s)), Z),
                            "%+.2f respecto al umbral (%s)" % (dif, m.que(X, int(np.floor(s - 0.01)), Z))))
                break
            if dif > 0.55:
                hacia = (dx * sg, dz * sg)
                if not (dif <= 1.01 and escalon_bueno(m, X, int(np.floor(s - 0.01)), Z, hacia)):
                    mal.append(("escalon %s" % lado, (X, int(np.floor(s)), Z), "sube %.2f a %d de la puerta (%s)" %
                                (dif, k, m.que(X, int(np.floor(s - 0.01)), Z))))
                    break
            elif dif < -0.55:
                hacia = (-dx * sg, -dz * sg)
                ant = (x + dx * sg * (k - 1), z + dz * sg * (k - 1))
                if not (dif >= -1.01 and escalon_bueno(m, ant[0], int(np.floor(prev - 0.01)), ant[1], hacia)):
                    mal.append(("bache %s" % lado, (X, int(np.floor(s)), Z), "baja %.2f a %d de la puerta (%s)" %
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
    for (nom, x, y, z, eje) in pasos:
        d = (1, 0) if eje == "x" else (0, 1)
        for p in mirar_paso(m, x, y, z, d, largo=6):
            problemas.append(p + (nom,))
    cuenta = Counter(p[0] for p in problemas)
    lin = ["%s: puertas %d, problemas %d %s" % (nombre, len(ps), len(problemas), dict(cuenta))]
    for p in (problemas if todo else problemas[:maximo]):
        lin.append("   %-18s en %s: %s [%s]" % p)
    return problemas, "\n".join(lin)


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
