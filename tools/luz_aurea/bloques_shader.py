"""Los bloques de Dark Craft en Luz Aurea (fase 2, parte 9l): escribe en `luz_aurea/shaders/block.properties` (el fichero
de Photon que dice a que familia pertenece cada bloque: agua, plantas que se mecen, hojas, luces de cada color, vidrios
que tinen la luz, metales...) los ids de los bloques del mod, sacados del catalogo de `tools/bloques/bloques.py`. Sin esto
el shader los trata a todos como piedra: ni las hojas ni las plantas se mecen, los fuegos no dan luz de su color y la
lamina de agua de la cienaga no es agua.

    python3 tools/luz_aurea/bloques_shader.py

Se puede pasar las veces que haga falta: primero quita los ids `darkcraft:` que hubiera y luego pone los de ahora.
"""
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "tools", "bloques"))
import bloques as B  # noqa: E402

FICHERO = os.path.join(RAIZ, "luz_aurea", "shaders", "block.properties")

# las familias de Photon (block.properties: los numeros, con su comentario)
AGUA_ENCHARCADA = 10031   # nueva de Luz Aurea: la lamina de agua del suelo encharcado
COPA_AUREA = 10110        # nueva: las hojas del arbol aureo (como las hojas, pero sin sombra)
MADERA_AUREA = 10111      # nueva: la madera del arbol aureo (como la madera, pero sin sombra)
HOJAS_DE_LUZ = 10112      # nueva: las hojas de luz de los arboles aureos pequenos (translucidas; relucen, mas de noche)
# (parte 10o) el agua que cae (las cascadas; en el juego, el agua con `level` de 8 a 15): espuma blanca casi opaca, no el agua
# transparente de Photon; la familia del agua (10001) se queda con el agua quieta y la que corre de lado (de 0 a 7)
AGUA_QUE_CAE = 10113
AGUA_QUIETA = "block.10001 = " + " ".join(f"water:level={k}" for k in range(8))
CASCADAS = (f"\n# Luz Aurea (Dark Craft): el agua que cae (las cascadas): espuma blanca\nblock.{AGUA_QUE_CAE} = "
            + " ".join(f"water:level={k}" for k in range(8, 16)) + "\n")
NUEVAS = {AGUA_ENCHARCADA: "la lamina de agua del suelo encharcado",
          COPA_AUREA: "las hojas del arbol aureo (hojas sin sombra: la copa dejaba a oscuras el Corazon Aureo)",
          MADERA_AUREA: "la madera del arbol aureo (madera sin sombra)",
          HOJAS_DE_LUZ: "las hojas de luz de los arboles aureos pequenos (relucen un poco de dia y mucho de noche)"}
PLANTAS = 10002
HOJAS = 10005
ARENA = 10007
HIELO = 10008
METALES = 10012
SSS_FUERTE = 10014
SSS_DEBIL = 10015
METAL_HUECO = 10018
MADERA = 10029
MADERA_HUECA = 10030
LUZ_DORADA_FUERTE = 10035
LUZ_DORADA = 10036
LUZ_NARANJA = 10040
LUZ_ALMAS = 10043
VELAS = 10050
CRISTALES = 10055
COLORES = {"natural": LUZ_NARANJA, "almas": LUZ_ALMAS, "veneno": 10073, "arcano": 10077, "sangre": 10069,
           "sagrado": 10071, "escarcha": 10075}
TRANSPARENTE = 10080
VIDRIERAS = {"roja": 10081, "ambar": 10082, "verde": 10085, "azul": 10087, "violeta": 10090}


def ids(m):
    """Los ids de todos los bloques de un material."""
    out = []
    for f in m["formas"]:
        bid = m["id"] + ("" if f in B.SIN_SUFIJO else B.FORMAS[f])
        out.append(bid)
        if f == "t":
            out.append(bid + "_pared")
    return out


def familias():
    fam = {}

    def pon(n, bid):
        fam.setdefault(n, []).append("darkcraft:" + bid)

    for m in B.MATERIALES:
        f, i = m["formas"], m["id"]
        todos = ids(m)
        if f == "@":
            pon(AGUA_ENCHARCADA, i)
        elif i in ("ventana_puerto", "ventana_rombos", "ventana_rombos_verde", "ventana_rombos_azul", "ventana_rombos_roja",
                   "ventana_alta_abajo", "ventana_alta_arriba"):
            # (parte 10q) la ventana de las casas: encendida, el vidrio ambar da luz naranja; apagada, vidrio transparente
            pon(LUZ_NARANJA, i + ":encendida=true")
            pon(TRANSPARENTE, i + ":encendida=false")
        elif i in ("farola", "farol_pared"):
            pon(LUZ_DORADA, i)
        elif "aureo" in i and f in ("O", "K"):
            pon(COPA_AUREA, i)
        elif i in ("corteza_aureo", "tronco_aureo", "rama_aureo", "ramita_aureo", "rama_gruesa_aureo"):
            for b in todos:
                pon(MADERA_AUREA, b)
        elif f == "X":
            pon(PLANTAS, i)
        elif f in ("O", "K"):
            pon(HOJAS, i)
        elif f in ("Y",) or (f == "G" and not any(k in i for k in ("carambano", "estalactita"))):
            pon(SSS_FUERTE, i)
        elif f == "u":
            pon(SSS_DEBIL, i)
        elif f in ("f", "s"):
            color = i.split("_")[-1] if "_" in i else "natural"
            pon(COLORES.get(color, LUZ_NARANJA), i)
        elif f in ("v", "c", "p", "a"):
            pon(VELAS, i)
        elif f == "l":
            pon(LUZ_ALMAS if "almas" in i else LUZ_DORADA_FUERTE, i)
        elif f == "t":
            for b in todos:
                pon(LUZ_ALMAS if "almas" in i else LUZ_DORADA, b)
        elif f == "4":
            pon(CRISTALES, i)
        elif f == "H":
            pon(HIELO, i)
        elif i == "hojas_aureo_velo":
            # las hojas de luz de los arboles aureos pequenos relucen (de noche se ven de lejos); con la luz dorada fuerte
            # (10035) de dia la copa se quemaba de blanco (build 67)
            pon(HOJAS_DE_LUZ, i)
        elif "W" in f:
            for b in todos:
                color = next((c for c in VIDRIERAS if i.endswith(c)), None)
                pon(VIDRIERAS[color] if color and i.startswith("vidriera") else TRANSPARENTE, b)
        elif f in ("I", "Z"):
            pon(METAL_HUECO, i)
        elif m.get("sonido") == "METAL" and any(k in f for k in "BELM"):
            for b in todos:
                pon(METALES, b)
        elif m.get("herramienta") == "axe" and any(k in f for k in "BELMC") and m.get("sonido") == "WOOD" \
                and not i.startswith(("corteza_", "rama")):
            for b, k in zip(todos, [k for k in f]):
                pon(MADERA_HUECA if k in "VPDT" else MADERA, b)
        elif i.startswith("arena") and "B" in f:
            for b in todos:
                pon(ARENA, b)
    return fam


def escribir():
    texto = open(FICHERO, encoding="utf-8").read()
    # fuera lo de antes
    texto = re.sub(r"[ \t]+darkcraft:[a-z0-9_]+(:[a-z0-9_=,]+)?", "", texto)
    texto = re.sub(r"\n# Luz Aurea \(Dark Craft\): [^\n]*\nblock\.10(031|110|111|112|113) =[^\n]*\n", "", texto)
    texto = re.sub(r"(?m)^block\.10001 =[^\n]*$", AGUA_QUIETA, texto)
    fam = familias()
    lineas = texto.split("\n")
    puestos = 0
    for n, lista in sorted(fam.items()):
        if n in NUEVAS:
            continue
        clave = f"block.{n} ="
        for k, l in enumerate(lineas):
            if l.startswith(clave):
                lineas[k] = l.rstrip() + " " + " ".join(lista)
                puestos += len(lista)
                break
        else:
            raise SystemExit(f"no esta {clave} en block.properties")
    texto = "\n".join(lineas)
    # las nuevas: despues de la del agua
    nueva = "".join(f"\n# Luz Aurea (Dark Craft): {que}\nblock.{n} = " + " ".join(fam.get(n, [])) + "\n"
                    for n, que in NUEVAS.items())
    texto = texto.replace(AGUA_QUIETA + "\n", AGUA_QUIETA + "\n" + nueva + CASCADAS, 1)
    # sin lineas en blanco de mas (antes cada pasada dejaba tres mas)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    puestos += sum(len(fam.get(n, [])) for n in NUEVAS)
    open(FICHERO, "w", encoding="utf-8").write(texto)
    print(f"block.properties: {puestos} bloques de Dark Craft en {len(fam)} familias")
    for n, lista in sorted(fam.items()):
        print(f"  {n}: {len(lista)}")


if __name__ == "__main__":
    escribir()
