"""Revisa sin abrir el juego lo que escribe `bloques.py`: que cada estado tenga sus modelos, que cada modelo tenga sus
texturas (todas definidas, de N de ancho y fotogramas de N: 128), que los elementos esten en rango (-16..32) con angulos
validos (-45, -22,5, 0, 22,5, 45) y que cada bloque tenga su botin. Uso: python3 tools/bloques/validar.py (desde la raiz)."""
import json, os, sys, zipfile
from PIL import Image
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
A = os.path.join(RAIZ, "src/main/resources/assets/darkcraft")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bloques as B
import pintor as P
malos = []
vistos = set()
jar = zipfile.ZipFile("/tmp/cp/cpjars/client-extra.jar")
def leer(ref):
    ns, path = ref.split(":") if ":" in ref else ("minecraft", ref)
    if ns == "darkcraft":
        f = f"{A}/models/{path}.json"
        return json.load(open(f)) if os.path.exists(f) else None
    try: return json.loads(jar.read(f"assets/minecraft/models/{path}.json"))
    except KeyError: return None
def texs(ref):
    out = {}
    while ref and not ref.startswith("builtin"):
        m = leer(ref)
        if m is None: break
        for k, v in m.get("textures", {}).items(): out.setdefault(k, v)
        ref = m.get("parent")
    return out
def elementos(ref):
    while ref and not ref.startswith("builtin"):
        m = leer(ref)
        if m is None: return []
        if "elements" in m: return m["elements"]
        ref = m.get("parent")
    return []
def resolver(t, T, prof=0):
    while t.startswith("#") and prof < 10:
        t = T.get(t[1:], "?"); prof += 1
    return t
def textura(ref):
    ns, path = ref.split(":") if ":" in ref else ("minecraft", ref)
    if ns != "darkcraft": return
    f = f"{A}/textures/{path}.png"
    if not os.path.exists(f): malos.append("falta textura " + ref); return
    w, h = Image.open(f).size
    if w != P.N or h % P.N: malos.append(f"textura {ref} {w}x{h}")
def rev(ref):
    """Un modelo usado por un estado: sus texturas (todas definidas) y sus elementos (en rango, angulos validos)."""
    if ref in vistos: return
    vistos.add(ref)
    if leer(ref) is None: malos.append("falta modelo " + ref); return
    T = texs(ref)
    for k, v in T.items():
        if not v.startswith("#"): textura(v)
    # las rampas (parte 10a): el modelo lo hace el cliente; solo tienen que estar sus texturas
    if leer(ref).get("loader") == "darkcraft:rampa":
        for k in ("arriba", "lado", "abajo"):
            if k not in T: malos.append(f"rampa sin textura {k}: {ref}")
    # los de caras sueltas (parte 11b: los tejados lisos): cada cara con su textura definida, 3 o 4 puntos dentro de -16..32,
    # uv en 0..16 y la normal hacia fuera (con el orden de los puntos)
    if leer(ref).get("loader") == "darkcraft:poligonos":
        for c in leer(ref).get("caras", []):
            t = resolver("#" + c["t"], T)
            if t == "?" or t.startswith("#"): malos.append(f"textura sin definir {ref} {c['t']}")
            if len(c["p"]) not in (3, 4) or len(c["uv"]) != len(c["p"]): malos.append(f"cara mal {ref}")
            if any(x < -16 or x > 32 for q in c["p"] for x in q): malos.append(f"fuera de rango {ref}")
            if any(v < -1e-6 or v > 16 + 1e-6 for q in c["uv"] for v in q): malos.append(f"uv fuera de 0..16 {ref} {c['uv']}")
            a, b, d = c["p"][0], c["p"][1], c["p"][2]
            u = [b[i] - a[i] for i in range(3)]
            v = [d[i] - a[i] for i in range(3)]
            cr = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            if sum(cr[i] * c["n"][i] for i in range(3)) <= 0: malos.append(f"cara del reves {ref}")
        return
    for el in elementos(ref):
        for c in ("from", "to"):
            if any(x < -16 or x > 32 for x in el[c]): malos.append(f"fuera de rango {ref} {el[c]}")
        r = el.get("rotation")
        if r and r["angle"] not in (-45, -22.5, 0, 22.5, 45): malos.append(f"angulo {ref} {r['angle']}")
        for cara, fc in el["faces"].items():
            uv = fc.get("uv") or B.uv_auto(cara, el["from"], el["to"])
            if any(v < 0 or v > 16 for v in uv): malos.append(f"uv fuera de 0..16 {ref} {cara} {uv}")
            t = resolver(fc["texture"], T)
            if t == "?" or t.startswith("#"): malos.append(f"textura sin definir {ref} {fc['texture']}")
n = 0
for m in B.MATERIALES:
    for f in m["formas"]:
        bid = m["id"] + ("" if f in B.SIN_SUFIJO else B.FORMAS[f])
        for b in [bid] + ([bid + "_pared"] if f == "t" else []):
            n += 1
            bs = json.load(open(f"{A}/blockstates/{b}.json"))
            refs = [e["model"] for v in bs.get("variants", {}).values() for e in (v if isinstance(v, list) else [v])] + \
                   [e["model"] for p in bs.get("multipart", []) for e in (p["apply"] if isinstance(p["apply"], list) else [p["apply"]])]
            for r in refs: rev(r)
            assert os.path.exists(os.path.join(RAIZ, f"src/main/resources/data/darkcraft/loot_tables/blocks/{b}.json")), b
        it = json.load(open(f"{A}/models/item/{bid}.json"))
        if "parent" in it and not it["parent"].endswith("generated"): rev(it["parent"])
        for k, v in it.get("textures", {}).items(): textura(v)
        # los elementos del objeto, tambien en rango (los de las camas con dosel se salian y su objeto no se cargaba: build 149)
        for el in it.get("elements", []):
            for c in ("from", "to"):
                if any(x < -16 or x > 32 for x in el[c]): malos.append(f"fuera de rango item/{bid} {el[c]}")
# el botin solo puede soltar objetos que existen: los del mod (de momento, solo sus bloques) o los del juego
ids_mod = set()
for m in B.MATERIALES:
    for f in m["formas"]:
        ids_mod.add(m["id"] + ("" if f in B.SIN_SUFIJO else B.FORMAS[f]))
lt = os.path.join(RAIZ, "src/main/resources/data/darkcraft/loot_tables/blocks")


def nombres(o):
    if isinstance(o, dict):
        if o.get("type") == "minecraft:item" and "name" in o:
            yield o["name"]
        for v in o.values():
            yield from nombres(v)
    elif isinstance(o, list):
        for v in o:
            yield from nombres(v)


for fn in sorted(os.listdir(lt)):
    for nombre in nombres(json.load(open(os.path.join(lt, fn)))):
        if nombre.startswith("darkcraft:") and nombre[len("darkcraft:"):] not in ids_mod:
            malos.append(f"el botin de {fn} suelta {nombre}, que no existe")
if len(malos) > 10:
    import collections
    print("problemas por modelo:", collections.Counter(m.split()[4] if "uv fuera" in m else m for m in malos).most_common(40))
print(n, "bloques;", len(vistos), "modelos;", "problemas:", malos[:10], len(malos))
sys.exit(1 if malos else 0)
