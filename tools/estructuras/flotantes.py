"""Lo que flota en las obras (parte 12b, 3-12-2026: "los tejados estan muy mal, hay cosas levitando; en un juego a este nivel no
puede ser asi"; ver la regla 7 de `CLAUDE.md`).

Junta las obras de la Ciudad Portuaria en el orden en que las pone el generador (`ObrasDatos.NOMBRES`: la de despues pisa a
la de antes donde no es "#nada") sobre el terreno de verdad (la cima de cada columna, de los `*_terreno.npz` que sacan los
scripts de `ProbarTerreno puerto`) y busca:

- **trozos sueltos**: los bloques de una obra que no se tocan (por las caras) con nada que llegue al suelo: un trozo de
  tejado en el aire, una chimenea sin casa debajo, lo que queda de una ruina...;
- **tejados rotos**: las columnas de los tejados lisos (forma `<`: cada columna ocupa tres celdas, `nivel` 0, 1 y 2) a las que
  les falta alguna de sus celdas (se ve una tira fina o un borde suelto) y las piezas de tejado sin tejado al lado;
- **lo que se apoya en nada**: lo que va de pie (mesas, sillas, plantas, velas...) con aire debajo.

Uso: `python3 tools/estructuras/flotantes.py [obra ...] [--max 20] [--todo]` (sin obras, todas las del puerto). Cada trozo
sale con su caja y lo que tiene; con `--todo`, todos (si no, los mas grandes). Devuelve 1 si encuentra algo (para la CI de
las obras: tiene que dar 0 antes de publicar).
"""
import glob
import gzip
import os
import re
import struct
import sys
from collections import Counter

import numpy as np
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, "..", ".."))
OBRAS = os.path.join(RAIZ, "src/main/resources/darkcraft/estructuras")
CARCAVA = ["prision_carcava", "puente_carcava"]
ORDEN = ["puerto_muelles", "puerto_ciudad", "puerto_gradas", "puerto_alta", "puerto_catedral", "puerto_castillo",
         "puerto_murallas", "puerto_barcos", "puerto_astillero", "puerto_campos_oeste", "puerto_campos_molinos",
         "puerto_campos_norte", "puerto_campos_aldea_vado", "puerto_campos_aldea_oeste", "puerto_campos_aldea_sur",
         "puerto_campos_aldea_alta"]


RUTAS = {}     # (para probar: otra ruta para el fichero de una obra)


def leer(nombre):
    """(caja, paleta, voxeles) de una obra guardada (DCE1)."""
    with open(RUTAS.get(nombre, os.path.join(OBRAS, nombre + ".bin")), "rb") as f:
        d = gzip.decompress(f.read())
    p = 4
    n = struct.unpack(">H", d[p:p + 2])[0]
    p += 2 + n
    x0, y0, z0, sx, sy, sz = struct.unpack(">6i", d[p:p + 24])
    p += 24
    k = struct.unpack(">i", d[p:p + 4])[0]
    p += 4
    pal = []
    for _ in range(k):
        n = struct.unpack(">H", d[p:p + 2])[0]
        pal.append(d[p + 2:p + 2 + n].decode("utf-8"))
        p += 2 + n
    v = np.zeros((sx, sy, sz), np.uint16)
    for x in range(sx):
        for z in range(sz):
            nt = struct.unpack(">H", d[p:p + 2])[0]
            p += 2
            y = 0
            for _ in range(nt):
                ln, s = struct.unpack(">HH", d[p:p + 4])
                p += 4
                if s:
                    v[x, y:y + ln, z] = s
                y += ln
    return (x0, y0, z0, sx, sy, sz), pal, v


class Terreno:
    """La cima de cada columna (el bloque de arriba del suelo) de los terrenos que guardan los scripts del puerto."""

    def __init__(self):
        self.trozos = []
        for f in ("castillo_terreno", "astillero_terreno", "campos_terreno", "alto_terreno", "puerto_terreno"):
            d = np.load(os.path.join(AQUI, f + ".npz"))
            self.trozos.append((int(d["origen"][0]), int(d["origen"][1]), d["y"]))
        d = np.load(os.path.join(AQUI, "aldeas_terreno.npz"))
        for i in range(4):
            self.trozos.append((int(d["origen%d" % i][0]), int(d["origen%d" % i][1]), d["y%d" % i]))
        # la isla de Carcava y el fondo del puente (filas de z, columnas de x; "a": agua encima)
        for f, ox, oz in (("islas.txt", -8430, 8070), ("puente_fondo.txt", -8300, 7590)):
            filas = [linea.split() for linea in open(os.path.join(AQUI, f))]
            h = np.array([[int(t.rstrip("a")) for t in r] for r in filas], np.int32)
            self.trozos.append((ox, oz, h.T.copy()))

    def cimas(self, x0, z0, sx, sz):
        """La cima de cada columna de la caja (sin datos: -9999)."""
        h = np.full((sx, sz), -9999, np.int32)
        for (ox, oz, y) in self.trozos:
            a0, a1 = max(x0, ox), min(x0 + sx, ox + y.shape[0])
            b0, b1 = max(z0, oz), min(z0 + sz, oz + y.shape[1])
            if a0 >= a1 or b0 >= b1:
                continue
            trozo = y[a0 - ox:a1 - ox, b0 - oz:b1 - oz]
            dest = h[a0 - x0:a1 - x0, b0 - z0:b1 - z0]
            np.copyto(dest, trozo, where=dest == -9999)
        return h


# lo que no cuenta: lo invisible de los barcos (va en el agua o en el aire a proposito)
NO_CUENTA = re.compile(r"^darkcraft:(casco|barco)")
VACIO = re.compile(r"^(minecraft:air|minecraft:water|minecraft:cave_air)")
# lo que va de pie sobre algo (con aire debajo, se ve flotando)
DE_PIE = re.compile(r"^darkcraft:(mesa|silla|banco|taburete|alacena|estanteria|jergon|pila_libros|atril|barril|caja|velas|"
                    r"candelabro|brasero|farola|estatua|cama|cofre|arcon|trono|altar|armadura|yunque|caldero|sacos|cesta|"
                    r"hoguera|fuente|pila_agua|reloj|cojin|caliz|monedas|lingotes|corona|menhir|poste|cepo|rueda|ancla|"
                    r"pergaminos|tintero|calavera|monton_huesos|lapida|cruz|ataud|busto|jarron|urna|escritorio|mapa|pan|"
                    r"jarra|vasijas|carro|fardo|lena|rollo_cuerda|noray|caja_pescado|toldo_puesto|alfombra|polvo|piel_oso|"
                    r"hojarasca|serrin|lona|libros|velas_derretidas|candelabro_mesa|copas|queso|armas)(?=_|\[|$)")
# lo que cuelga (de una cadena o del techo): si se queda sin nada encima, la cadena sube hasta el techo
COLGANTE = re.compile(r"^darkcraft:(cadena|arana|jaula|campana|incensario)(?=_|\[|$)|^darkcraft:farol\[.*hanging=true")
CADENA = re.compile(r"^darkcraft:cadena")
# lo que es de las plantas y los arboles (se tocan tambien por las aristas: un racimo en diagonal con las hojas se ve unido)
VEGETAL = re.compile(r"^darkcraft:(hojas|racimo|rama|ramita|tronco|corteza|lloros|liana|musgo_colgante|barba|glicinia|"
                     r"hiedra|helecho|hierba_alta|flores|hongos|juncos|eneas|espigas|matorral|brezo|aulaga|trebol|cardo|"
                     r"datiles)")


def zona(nombre):
    return CARCAVA if nombre in CARCAVA else ORDEN


def mundo(caja, margen=2, orden=ORDEN):
    """Las obras del puerto juntas en una caja (x0, y0, z0, sx, sy, sz) con un margen: (paleta global, voxeles con -1 donde
    ninguna pone nada)."""
    x0, y0, z0, sx, sy, sz = caja
    x0, y0, z0 = x0 - margen, y0 - margen, z0 - margen
    sx, sy, sz = sx + 2 * margen, sy + 2 * margen, sz + 2 * margen
    pal = {}
    lista = []
    v = np.full((sx, sy, sz), -1, np.int32)
    dueno = np.full((sx, sy, sz), -1, np.int8)
    for io, n in enumerate(orden):
        if not os.path.exists(os.path.join(OBRAS, n + ".bin")):
            continue
        (a0, b0, c0, asx, asy, asz), p, w = cache(n)
        ax0, ax1 = max(x0, a0), min(x0 + sx, a0 + asx)
        ay0, ay1 = max(y0, b0), min(y0 + sy, b0 + asy)
        az0, az1 = max(z0, c0), min(z0 + sz, c0 + asz)
        if ax0 >= ax1 or ay0 >= ay1 or az0 >= az1:
            continue
        idx = np.empty(len(p), np.int32)
        for i, e in enumerate(p):
            if e == "#nada":
                idx[i] = -1
            else:
                if e not in pal:
                    pal[e] = len(lista)
                    lista.append(e)
                idx[i] = pal[e]
        trozo = idx[w[ax0 - a0:ax1 - a0, ay0 - b0:ay1 - b0, az0 - c0:az1 - c0]]
        dest = v[ax0 - x0:ax1 - x0, ay0 - y0:ay1 - y0, az0 - z0:az1 - z0]
        np.copyto(dest, trozo, where=trozo >= 0)
        dd = dueno[ax0 - x0:ax1 - x0, ay0 - y0:ay1 - y0, az0 - z0:az1 - z0]
        np.copyto(dd, np.int8(io), where=trozo >= 0)
    return (x0, y0, z0, sx, sy, sz), lista, v, dueno


_CACHE = {}

# lo que no es un bloque entero (por el nombre)
PARCIAL = re.compile(r"(_losa|_escalera|_muro|_valla|_cancela|_puerta|_trampilla|_panel|_rampa|_tejado|_chapitel|_arco|"
                     r"_cornisa|_barrotes|_reja|_cadena|_pared|_colgante)(\[|$)|^darkcraft:(talla_|ventana|farol|vela|toldo|"
                     r"telarana|polvo|alfombra|hojarasca|hiedra|liana|glicinia|estandarte|tapiz|letrero|jardinera|cuerda|"
                     r"red_|gallardete|escalera_|barco|casco)|^minecraft:")


def entero_de(e):
    """Si el estado es un bloque entero que tapa (para saber si un trozo de tejado se mete en el)."""
    if e.startswith("#") or VACIO.match(e):
        return False
    return not PARCIAL.search(e)


def cache(n):
    if n not in _CACHE:
        _CACHE[n] = leer(n)
    return _CACHE[n]


def mirar(nombre, ter, maximo=20, todo=False):
    """Lo que flota en una obra: (trozos sueltos, celdas de tejado rotas, cosas sin apoyo) y el informe."""
    caja, _, _ = cache(nombre)
    orden = zona(nombre)
    (x0, y0, z0, sx, sy, sz), lista, v, dueno = mundo(caja, orden=orden)
    h = ter.cimas(x0, z0, sx, sz)
    sin_terreno = int((h[2:-2, 2:-2] == -9999).sum())
    ys = (np.arange(sy) + y0)[None, :, None]
    bajo_suelo = ys <= h[:, None, :]
    estados = np.array(lista + ["#"], dtype=object)
    vacio = np.array([bool(VACIO.match(e)) for e in lista] + [True])
    nocuenta = np.array([bool(NO_CUENTA.match(e)) for e in lista] + [True])
    lleno = (v >= 0) & ~vacio[v]
    suelo = (v < 0) & bajo_suelo                     # el terreno que queda (donde ninguna obra pone nada)
    # lo que toca el suelo: lo que esta en el suelo o tiene el suelo al lado
    toca = lleno & (bajo_suelo | ndimage.binary_dilation(suelo, structure=ndimage.generate_binary_structure(3, 1)))
    etiquetas, n = ndimage.label(lleno, structure=ndimage.generate_binary_structure(3, 1))
    con_suelo = np.unique(etiquetas[toca])
    sueltos = np.setdiff1d(np.arange(1, n + 1), con_suelo)
    # lo vegetal suelto que toca por una arista o un pico lo que llega al suelo (un racimo en el borde de una copa)
    vegetal = np.array([bool(VEGETAL.match(e)) for e in lista] + [False])
    if len(sueltos):
        apoyado = np.isin(etiquetas, con_suelo) & (etiquetas > 0)
        cerca = ndimage.binary_dilation(apoyado, structure=ndimage.generate_binary_structure(3, 3))
        quedan = []
        objs0 = ndimage.find_objects(etiquetas)
        for et in sueltos:
            sl = objs0[et - 1]
            m = etiquetas[sl] == et
            if vegetal[v[sl][m]].all() and (cerca[sl] & m).any():
                continue
            quedan.append(et)
        sueltos = np.array(quedan, dtype=np.int64)
    # solo los trozos que tienen algo de esta obra (los de las otras salen en su informe)
    ox, oy, oz = caja[0] - x0, caja[1] - y0, caja[2] - z0
    propia = np.zeros_like(lleno)
    propia[ox:ox + caja[3], oy:oy + caja[4], oz:oz + caja[5]] = True
    propia &= dueno == orden.index(nombre)
    trozos = []
    if len(sueltos):
        objs = ndimage.find_objects(etiquetas)
        for et in sueltos:
            sl = objs[et - 1]
            m = etiquetas[sl] == et
            if (m & propia[sl]).sum() * 2 < m.sum():
                continue
            if nocuenta[v[sl][m]].all():
                continue
            cel = int(m.sum())
            que = Counter(estados[v[sl][m]].tolist())
            trozos.append((cel, (sl[0].start + x0, sl[1].start + y0, sl[2].start + z0,
                                 sl[0].stop - 1 + x0, sl[1].stop - 1 + y0, sl[2].stop - 1 + z0), que))
    trozos.sort(key=lambda t: -t[0])
    # los tejados lisos: cada columna, sus tres celdas (nivel 0, 1, 2 de abajo arriba, con el mismo facing y forma)
    rotos = []
    tejado = np.array([("_tejado[" in e) for e in lista] + [False])
    nivel = np.full(len(lista) + 1, -1)
    for i, e in enumerate(lista):
        m = re.search(r"nivel=(\d)", e)
        if "_tejado[" in e and m:
            nivel[i] = int(m.group(1))
    t = tejado[v] & propia
    entero = np.array([entero_de(e) for e in lista] + [False])

    def falta(x, y, z, nv):
        """Si la celda (x, y, z) no es la del nivel nv de esa columna del tejado ni un bloque entero que la tape: lo que hay."""
        if y < 0 or y >= sy:
            return None
        w = v[x, y, z]
        if nivel[w] == nv:
            return None
        if w >= 0 and entero[w]:
            return None
        if w < 0 and bajo_suelo[x, y, z]:
            return None
        return "aire" if w < 0 else estados[w]
    for (x, y, z) in np.argwhere(t):
        nv = nivel[v[x, y, z]]
        if nv < 0:
            continue
        for k in range(3):
            if k == nv:
                continue
            q = falta(x, y + k - nv, z, k)
            if q is not None:
                rotos.append((int(x + x0), int(y + y0), int(z + z0), estados[v[x, y, z]],
                              "en el nivel %d hay %s" % (k, q.replace("darkcraft:", ""))))
                break
    # lo de dos bloques partido
    pr = parejas_rotas(v, lista) & propia
    for (x, y, z) in np.argwhere(pr):
        rotos.append((int(x + x0), int(y + y0), int(z + z0), estados[v[x, y, z]], "le falta su otra mitad"))
    # lo que va de pie, con aire debajo
    depie = np.array([bool(DE_PIE.match(e)) and "colgad" not in e and "hanging=true" not in e and "_pared" not in e
                      for e in lista] + [False])
    sinapoyo = []
    dp = depie[v] & propia
    dp[:, 0, :] = False
    debajo = np.roll(v, 1, axis=1)
    aire_debajo = (debajo >= 0) & vacio[debajo] & ~bajo_suelo
    aire_debajo |= (debajo < 0) & ~np.roll(bajo_suelo, 1, axis=1)
    cuelga_de = np.array([("cuerda_tendida" in e and "axis=y" in e) or e.startswith("darkcraft:cadena") for e in lista]
                         + [False])
    arriba_c = np.zeros_like(dp)
    arriba_c[:, :-1, :] = cuelga_de[v[:, 1:, :]]
    for (x, y, z) in np.argwhere(dp & aire_debajo & ~arriba_c):
        sinapoyo.append((int(x + x0), int(y + y0), int(z + z0), estados[v[x, y, z]]))
    # el informe
    lin = ["%s: trozos sueltos %d (%d celdas), tejados rotos %d, sin apoyo %d%s" % (
        nombre, len(trozos), sum(t[0] for t in trozos), len(rotos), len(sinapoyo),
        (", columnas sin terreno %d" % sin_terreno) if sin_terreno else "")]
    for (cel, bb, que) in (trozos if todo else trozos[:maximo]):
        lin.append("   suelto %4d celdas en %s: %s" % (cel, bb, ", ".join("%s x%d" % (k.replace("darkcraft:", ""), c)
                                                                         for k, c in que.most_common(4))))
    for r in (rotos if todo else rotos[:maximo]):
        lin.append("   tejado roto en %s: %s (%s)" % (r[:3], r[3].replace("darkcraft:", ""), r[4]))
    for r in (sinapoyo if todo else sinapoyo[:maximo]):
        lin.append("   sin apoyo en %s: %s" % (r[:3], r[3].replace("darkcraft:", "")))
    return trozos, rotos, sinapoyo, "\n".join(lin)


DIRV = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0)}


def parejas_rotas(v, pal):
    """Lo de dos bloques al que le falta su otra mitad (una puerta sin la de arriba o la de abajo, una ventana alta partida,
    una cama sin la cabecera): mascara de lo que sobra."""
    sx, sy, sz = v.shape
    out = np.zeros(v.shape, bool)
    n = len(pal)
    base = [e.split("[")[0] for e in pal]
    props = []
    for e in pal:
        d = {}
        if "[" in e:
            for kv in e[e.index("[") + 1:-1].split(","):
                if "=" in kv:
                    k_, w_ = kv.split("=", 1)
                    d[k_] = w_
        props.append(d)
    # (lo de arriba y lo de abajo)
    abajo = np.zeros(n, bool)
    arriba = np.zeros(n, bool)
    for i in range(n):
        b, d = base[i], props[i]
        if d.get("half") == "lower" and "puerta" in b or b.endswith("_porton") or b.endswith("ventana_alta_abajo"):
            abajo[i] = d.get("half", "lower") == "lower"
        if d.get("half") == "upper" and "puerta" in b or b.endswith("ventana_alta_arriba"):
            arriba[i] = True
    pareja_arriba = np.zeros((n, n), bool)
    for i in np.nonzero(abajo)[0]:
        for j in np.nonzero(arriba)[0]:
            bi, bj = base[i], base[j]
            if bi.endswith("ventana_alta_abajo"):
                pareja_arriba[i, j] = bj.endswith("ventana_alta_arriba")
            else:
                pareja_arriba[i, j] = bi == bj
    vv = v.astype(np.int64)
    vv = np.where(vv < 0, n, vv)
    pa = np.zeros((n + 1, n + 1), bool)
    pa[:n, :n] = pareja_arriba
    ab = np.append(abajo, False)
    ar = np.append(arriba, False)
    enc = np.full(v.shape, n, np.int64)
    enc[:, :-1, :] = vv[:, 1:, :]
    deb = np.full(v.shape, n, np.int64)
    deb[:, 1:, :] = vv[:, :-1, :]
    out |= ab[vv] & ~pa[vv, enc]
    out |= ar[vv] & ~pa[deb, vv]
    # las camas (y lo de dos tumbado): la cabecera hacia el facing de los pies
    for i in range(n):
        d = props[i]
        if d.get("part") in ("foot", "head") and "facing" in d:
            dx, _, dz = DIRV[d["facing"]]
            s_ = 1 if d["part"] == "foot" else -1
            otra = "head" if d["part"] == "foot" else "foot"
            sel = np.argwhere(v == i)
            for (x, y, z) in sel:
                X, Z = x + dx * s_, z + dz * s_
                ok = 0 <= X < sx and 0 <= Z < sz and v[X, y, Z] >= 0 and base[v[X, y, Z]] == base[i] and \
                    props[v[X, y, Z]].get("part") == otra
                if not ok:
                    out[x, y, z] = True
    return out


def obra_de_bin(nombre):
    """Una obra guardada, como `obra.Obra` (para usarla de apoyo en `asentar`)."""
    from obra import Obra
    (x0, y0, z0, sx, sy, sz), pal, v = leer(nombre)
    o = Obra(nombre, x0, y0, z0, sx, sy, sz)
    o.paleta = list(pal)
    o.indice = {e: i for i, e in enumerate(pal)}
    o.v = v.astype(np.uint16)
    return o


def cimas_de(t, o, fuera=-9999):
    """La cima del terreno `t` (con `y`, `x0`, `z0` y `dentro`, como `puerto.Terreno`) en cada columna de la caja de `o`."""
    h = np.full((o.sx, o.sz), fuera, np.int32)
    a0, a1 = max(o.x0, t.x0), min(o.x0 + o.sx, t.x0 + t.y.shape[0])
    b0, b1 = max(o.z0, t.z0), min(o.z0 + o.sz, t.z0 + t.y.shape[1])
    if a0 < a1 and b0 < b1:
        h[a0 - o.x0:a1 - o.x0, b0 - o.z0:b1 - o.z0] = t.y[a0 - t.x0:a1 - t.x0, b0 - t.z0:b1 - t.z0]
    return h


def cimas_rejilla(hzx, ox, oz, o, fuera=-9999):
    """Como `cimas_de`, de una rejilla [z][x] con su esquina (ox, oz) (`islas.txt`, `puente_fondo.txt`)."""
    class _T:
        pass
    t = _T()
    t.x0, t.z0, t.y = ox, oz, np.asarray(hzx).T
    return cimas_de(t, o, fuera)


def asentar(o, cimas, apoyos=(), log=print, max_cadena=24):
    """Lo que no se sostiene en una obra en memoria (`obra.Obra`) se cae, como en una ruina de verdad: los trozos de tejado
    liso a los que les falta parte de su columna, lo que no toca nada que llegue al suelo (trozos sueltos) y lo que va de
    pie sin nada debajo se quitan; lo que cuelga de una cadena que se ha quedado sin techo sube con la cadena hasta lo
    primero que haya encima (si hay algo a menos de `max_cadena`). `cimas`: la cima del terreno de cada columna de la caja
    (sx, sz); `apoyos`: obras ya puestas antes (en memoria) que sostienen lo de esta donde esta no pone nada. Devuelve lo
    que ha hecho {que: cuantos}."""
    from collections import Counter as _C
    hecho = _C()
    sx, sy, sz = o.v.shape
    ys = (np.arange(sy) + o.y0)[None, :, None]
    bajo = ys <= np.asarray(cimas)[:, None, :]
    apoyo = np.zeros((sx, sy, sz), bool)
    for ap in apoyos:
        ax0, ax1 = max(o.x0, ap.x0), min(o.x0 + sx, ap.x0 + ap.sx)
        ay0, ay1 = max(o.y0, ap.y0), min(o.y0 + sy, ap.y0 + ap.sy)
        az0, az1 = max(o.z0, ap.z0), min(o.z0 + sz, ap.z0 + ap.sz)
        if ax0 >= ax1 or ay0 >= ay1 or az0 >= az1:
            continue
        pal = ap.paleta
        firme = np.array([i > 1 and not VACIO.match(e) for i, e in enumerate(pal)])
        trozo = firme[ap.v[ax0 - ap.x0:ax1 - ap.x0, ay0 - ap.y0:ay1 - ap.y0, az0 - ap.z0:az1 - ap.z0]]
        apoyo[ax0 - o.x0:ax1 - o.x0, ay0 - o.y0:ay1 - o.y0, az0 - o.z0:az1 - o.z0] |= trozo
    AIRE = o.estado("minecraft:air")
    cruz = ndimage.generate_binary_structure(3, 1)
    for vuelta in range(12):
        pal = o.paleta
        n = len(pal)
        vacio = np.array([i == 1 or VACIO.match(e) is not None for i, e in enumerate(pal)])
        vacio[0] = False
        entero = np.array([i > 1 and entero_de(e) for i, e in enumerate(pal)])
        nivel = np.full(n, -1, np.int8)
        for i, e in enumerate(pal):
            if "_tejado[" in e:
                m = re.search(r"nivel=(\d)", e)
                if m:
                    nivel[i] = int(m.group(1))
        v = o.v
        nada = v == 0
        suelo = nada & (bajo | apoyo)
        lleno = (v > 1) & ~vacio[v]
        cambios = 0
        # 1. los tejados lisos: cada celda, con las otras dos de su columna (o un bloque entero que las tape, o el suelo)
        nv = nivel[v]
        tej = nv >= 0
        if tej.any():
            ok_de = entero[v] | suelo
            roto = np.zeros_like(tej)
            for k in range(3):
                for n_ in range(3):
                    if k == n_:
                        continue
                    d = k - n_
                    sel = tej & (nv == n_)
                    if not sel.any():
                        continue
                    otro_ok = np.zeros_like(tej)
                    if d > 0:
                        otro_ok[:, :-d, :] = (nv[:, d:, :] == k) | ok_de[:, d:, :]
                    else:
                        otro_ok[:, -d:, :] = (nv[:, :d, :] == k) | ok_de[:, :d, :]
                    roto |= sel & ~otro_ok
            c = int(roto.sum())
            if c:
                v[roto] = AIRE
                hecho["tejado roto"] += c
                cambios += c
                lleno &= ~roto
        # 1b. lo de dos bloques partido (una puerta o una ventana alta sin su otra mitad, una cama sin la cabecera)
        pr = parejas_rotas(np.where(v == 0, -1, v.astype(np.int64)), pal)
        c = int(pr.sum())
        if c:
            for i in np.unique(v[pr]):
                hecho["mitad sola (%s)" % pal[i].split("[")[0].replace("darkcraft:", "")] += int((v[pr] == i).sum())
            if os.environ.get("ASENTAR_VER"):
                for (X, Y, Z) in np.argwhere(pr)[:20]:
                    log("   quito la mitad sola %s en %s" % (pal[v[X, Y, Z]], (X + o.x0, Y + o.y0, Z + o.z0)))
            v[pr] = AIRE
            cambios += c
            lleno &= ~pr
        # 2. los trozos que no tocan nada que llegue al suelo
        toca = lleno & (bajo | ndimage.binary_dilation(suelo, structure=cruz))
        et, ne = ndimage.label(lleno, structure=cruz)
        if ne:
            buenos = np.zeros(ne + 1, bool)
            buenos[np.unique(et[toca])] = True
            buenos[0] = True
            sueltos = ~buenos[et]
            if sueltos.any():
                vegetal = np.array([bool(VEGETAL.match(e)) for e in pal])
                colg = np.array([bool(COLGANTE.match(e)) for e in pal])
                nocuenta_ = np.array([bool(NO_CUENTA.match(e)) for e in pal])
                cerca = ndimage.binary_dilation(buenos[et] & lleno, structure=ndimage.generate_binary_structure(3, 3))
                objs = ndimage.find_objects(et)
                for k in np.unique(et[sueltos]):
                    sl = objs[k - 1]
                    m = et[sl] == k
                    vs = v[sl][m]
                    if vegetal[vs].all() and (cerca[sl] & m).any():
                        continue
                    if nocuenta_[vs].any():
                        continue          # (los barcos: los dibuja el cliente y flotan en el agua)
                    # lo que cuelga: la cadena hasta el techo
                    if colg[vs].any() and m.sum() <= 40:
                        pos = np.argwhere(m)
                        top = pos[pos[:, 1].argmax()]
                        X, Y, Z = top[0] + sl[0].start, top[1] + sl[1].start, top[2] + sl[2].start
                        cad = None
                        for j in range(Y + 1, min(sy, Y + 1 + max_cadena)):
                            w = v[X, j, Z]
                            if suelo[X, j, Z] or (w > 1 and not vacio[w]):
                                cad = j
                                break
                            if w == 0 and not (bajo[X, j, Z] or apoyo[X, j, Z]):
                                continue
                        if cad is not None:
                            nombre_c = "cadena_oro" if any("_oro" in pal[i] for i in np.unique(vs)) else "cadena_hierro"
                            ic = o.estado(nombre_c, axis="y")
                            v[X, Y + 1:cad, Z] = ic
                            hecho["cadena alargada"] += 1
                            cambios += 1
                            continue
                    sub = v[sl]
                    sub[m] = AIRE
                    que_ = pal[np.bincount(vs).argmax()].split("[")[0].replace("darkcraft:", "")
                    hecho["suelto (%s)" % que_] += int(m.sum())
                    if os.environ.get("ASENTAR_VER"):
                        log("   quito %s x%d en %s" % (que_, int(m.sum()), (sl[0].start + o.x0, sl[1].start + o.y0,
                                                                         sl[2].start + o.z0)))
                    cambios += int(m.sum())
        # 3. lo que va de pie sin nada debajo
        depie = np.array([bool(DE_PIE.match(e)) and "hanging=true" not in e and "_pared" not in e for e in o.paleta])
        dp = depie[o.v]
        dp[:, 0, :] = False
        deb = np.zeros_like(dp)
        vac = np.array([i == 1 or VACIO.match(e) is not None for i, e in enumerate(o.paleta)])
        deb[:, 1:, :] = (vac[o.v[:, :-1, :]] & (o.v[:, :-1, :] != 0)) | ((o.v[:, :-1, :] == 0) & ~(bajo | apoyo)[:, :-1, :])
        # (lo que cuelga de una cuerda o de una cadena, como la carga de una grua, no va de pie)
        cuelga_de = np.array([("cuerda_tendida" in e and "axis=y" in e) or e.startswith("darkcraft:cadena")
                              for e in o.paleta])
        arriba_c = np.zeros_like(dp)
        arriba_c[:, :-1, :] = cuelga_de[o.v[:, 1:, :]]
        sin = dp & deb & ~arriba_c
        c = int(sin.sum())
        if c:
            for i in np.unique(o.v[sin]):
                hecho["sin apoyo (%s)" % o.paleta[i].split("[")[0].replace("darkcraft:", "")] += int((o.v[sin] == i).sum())
            o.v[sin] = AIRE
            cambios += c
        if not cambios:
            break
    if log and hecho:
        log("asentar %s: %s" % (o.nombre, ", ".join("%s %d" % kv for kv in sorted(hecho.items(), key=lambda kv: -kv[1])[:25])))
    return hecho


def main():
    args = sys.argv[1:]
    maximo = 20
    if "--max" in args:
        maximo = int(args[args.index("--max") + 1])
        del args[args.index("--max"):args.index("--max") + 2]
    todo = "--todo" in args
    for a in list(args):
        if a.startswith("--ruta="):
            n_, r_ = a[len("--ruta="):].split("=", 1)
            RUTAS[n_] = r_
            args.remove(a)
    nombres = [a for a in args if not a.startswith("--")] or (CARCAVA + ORDEN)
    ter = Terreno()
    malos = 0
    for n in nombres:
        trozos, rotos, sinapoyo, inf = mirar(n, ter, maximo, todo)
        print(inf, flush=True)
        malos += len(trozos) + len(rotos) + len(sinapoyo)
    print("lo que flota, en total:", malos)
    return 1 if malos else 0


if __name__ == "__main__":
    sys.exit(main())
