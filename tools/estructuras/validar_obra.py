"""Mira que los estados de la paleta de una obra existan (bloque, propiedades y valores) en los blockstates del mod.

Uso: python3 tools/estructuras/validar_obra.py src/main/resources/darkcraft/estructuras/<obra>.bin [...]
(el agua del juego vale; las propiedades que faltan las pone el juego por defecto al leer la obra: "pisada" de las plantas,
por ejemplo, sale como aviso y no pasa nada).
"""
import json, os, sys, gzip, struct
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
BS = os.path.join(RAIZ, "src/main/resources/assets/darkcraft/blockstates")
def props_de(bid):
    f = os.path.join(BS, bid + ".json")
    if not os.path.exists(f):
        return None
    d = json.load(open(f))
    out = {}
    if "variants" in d:
        for k in d["variants"]:
            if not k:
                continue
            for kv in k.split(","):
                a, b = kv.split("=")
                out.setdefault(a, set()).add(b)
    else:
        if not any("when" in p for p in d["multipart"]):
            return None if False else {"*": set()}     # (un multipart sin condiciones: vale cualquier propiedad)
        for p in d["multipart"]:
            w = p.get("when", {})
            ws = w.get("OR", [w]) if "OR" in w else [w]
            for ww in ws:
                for a, b in ww.items():
                    for v in str(b).split("|"):
                        out.setdefault(a, set()).add(v)
    return out
def leer_paleta(ruta):
    d = gzip.decompress(open(ruta, "rb").read())
    p = 4
    n = struct.unpack(">H", d[p:p+2])[0]; p += 2 + n
    p += 24
    k = struct.unpack(">i", d[p:p+4])[0]; p += 4
    pal = []
    for _ in range(k):
        n = struct.unpack(">H", d[p:p+2])[0]; p += 2
        pal.append(d[p:p+n].decode()); p += n
    return pal
IGNORAR = {"powered", "waterlogged", "pisada"}
malos = 0
for ruta in sys.argv[1:]:
    for e in leer_paleta(ruta):
        if e in ("#nada", "minecraft:air") or e.startswith("minecraft:water"):
            continue
        b, _, resto = e.partition("[")
        ns, _, bid = b.partition(":")
        if ns != "darkcraft":
            print("NO ES DEL MOD:", e); malos += 1; continue
        pr = props_de(bid)
        if pr is None:
            print("FALTA EL BLOQUE:", e); malos += 1; continue
        if "*" in pr:
            continue
        if resto:
            for kv in resto.rstrip("]").split(","):
                a, v = kv.split("=")
                if a in IGNORAR:
                    continue
                if a not in pr:
                    print("PROPIEDAD DE MAS:", e, a); malos += 1
                elif v not in pr[a] and not (v in ("none", "false") and a in ("north", "south", "east", "west", "up")):
                    print("VALOR RARO:", e, a, v); malos += 1
        # propiedades que faltan (las de las variantes)
        dadas = set(kv.split("=")[0] for kv in resto.rstrip("]").split(",") if kv) if resto else set()
        falta = set(pr) - dadas - {"north", "south", "east", "west", "up", "down"} - IGNORAR
        if falta:
            print("FALTAN PROPIEDADES:", os.path.basename(ruta), e, sorted(falta)); malos += 1
print("estados malos:", malos)
