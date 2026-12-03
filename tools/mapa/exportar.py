"""Del diseno del continente (`continente.py`) a lo que lee el juego (fase 2, parte 9a).

    python3 tools/mapa/exportar.py

Escribe:
- `src/main/resources/darkcraft/mapa/continente.bin`: los mapas del generador del terreno (gzip; ver `escribir_mapas`):
  la altura de cada sitio cada 10 bloques (sin el cauce de los rios: lo talla el juego bloque a bloque), lo que es tierra,
  los Dientes, los cantiles, los lagos, la distancia a la costa, el desvio de los bordes de las regiones (cada 40 bloques)
  y, como lineas, los rios (con su ancho y el nivel del agua en cada punto) y los rios de lava;
- `src/main/java/com/darkcraft/mapa/DatosContinente.java`: las regiones (sus semillas, relieve, costa...), los lagos y
  lo demas que es pequeno;
- los biomas (uno por region, el mar y los Dientes: el color del cielo, de la niebla y del agua, si llueve o nieva), el tipo
  de dimension (de -64 a 2.031), el mundo por defecto (`minecraft:normal` = las Tierras Veladas) y sus nombres.
No tocar a mano nada de eso: se cambia el diseno (o esto) y se vuelve a pasar.
"""
import gzip
import json
import os
import struct
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import continente as C  # noqa: E402

RAIZ = os.path.normpath(os.path.join(AQUI, "..", ".."))
RES = os.path.join(RAIZ, "src", "main", "resources")
BIN = os.path.join(RES, "darkcraft", "mapa", "continente.bin")
JAVA = os.path.join(RAIZ, "src", "main", "java", "com", "darkcraft", "mapa", "DatosContinente.java")
DATA = os.path.join(RES, "data")
LANG = os.path.join(RES, "assets", "darkcraft", "lang")

N = 2400          # 10 bloques por pixel
NW = 600          # el desvio de los bordes: 40 bloques por pixel (es suave)
ALTO_MIN, ALTO = -64, 2096      # el mundo: de -64 a 2.031

# El cielo de cada region (parte 9a: el color del cielo, de la niebla y del agua que llegan a cualquier shader; ver
# PLAN.md, "Los cielos de cada region"): cielo, niebla, niebla bajo el agua, temperatura (por debajo de 0,15 nieva),
# cuanto llueve y si llueve (o nieva) alguna vez.
CLIMA = {
    # (30-11-2026: el cielo de la cienaga, "bastante mas claro"; parte 12f, 3-12-2026: los Prados, "tarde dorada": el cielo
    # azul calido y la niebla dorada de la tarde —el 30-11 se oscurecio: "bastante mas oscuro"—)
    "prados":    dict(cielo=0x7898c8, niebla=0xe6c48e, agua_niebla=0x0e1a22, temp=0.7, lluvia=0.5),
    "hondaraiz": dict(cielo=0x7fa0b4, niebla=0x9cb496, agua_niebla=0x0b1612, temp=0.6, lluvia=0.9),
    "ecos":      dict(cielo=0xa6b0b8, niebla=0xc8c8c0, agua_niebla=0x10161c, temp=0.6, lluvia=0.4),
    "aurelia":   dict(cielo=0x7fb0e8, niebla=0xb8d0e8, agua_niebla=0x0c1c2a, temp=0.7, lluvia=0.6),
    "sauceluto": dict(cielo=0x9aa8b0, niebla=0xb0b8b8, agua_niebla=0x0e181c, temp=0.6, lluvia=0.9),
    "cefiro":    dict(cielo=0x9cc4e4, niebla=0xdeeaf0, agua_niebla=0x12202a, temp=0.6, lluvia=0.7),
    "altiplano": dict(cielo=0x8ab0e0, niebla=0xeed6a0, agua_niebla=0x10181c, temp=0.55, lluvia=0.3),
    "corazon":   dict(cielo=0xa8c0e0, niebla=0xffdf9e, agua_niebla=0x181c14, temp=0.8, lluvia=0.0, llueve=False),
    "lithar":    dict(cielo=0xb0c0d0, niebla=0xd8dce0, agua_niebla=0x141820, temp=0.4, lluvia=0.1),
    "fragua":    dict(cielo=0x6a4a44, niebla=0x8a5040, agua_niebla=0x140c0c, temp=1.2, lluvia=0.0, llueve=False),
    # (parte 10h: el Yermo de Arena, con mucha luz: el cielo de un azul blanquecino y la niebla de la calima, dorada)
    "yermo":     dict(cielo=0x9cb8d8, niebla=0xe6cc98, agua_niebla=0x14201c, temp=2.0, lluvia=0.0, llueve=False),
    "ferrogris": dict(cielo=0x8a96a4, niebla=0xa0a8b0, agua_niebla=0x10141a, temp=0.3, lluvia=0.5),
    "cumbres":   dict(cielo=0xb4cce8, niebla=0xe8f0f8, agua_niebla=0x182230, temp=-0.3, lluvia=0.8),
    "escarcha":  dict(cielo=0x90b8e8, niebla=0xc8dcf0, agua_niebla=0x162230, temp=-0.5, lluvia=0.5),
    # (parte 10m, 1-12-2026: "la luz roja mucho menos intensa", el cielo "rojo mas suave" y "que no llueva")
    "paramo":    dict(cielo=0xa87870, niebla=0xc29884, agua_niebla=0x1c0c0a, temp=0.9, lluvia=0.0, llueve=False),
    # (parte 10o) la Ciudad Portuaria (desde la parte 12e, 3-12-2026: "nubes gris oscuro de tormenta", "sin niebla"): el cielo
    # gris oscuro y la niebla gris; el juego no llueve alli nunca: la llovizna, la mitad del rato, la pinta Dark Craft con su hora
    # propia (Tormentas.llovizna)
    "puerto":    dict(cielo=0x5a616a, niebla=0x878e96, agua_niebla=0x0c3040, temp=1.0, lluvia=0.0, llueve=False),
    "vael":      dict(cielo=0x5a4a8a, niebla=0x6a5a90, agua_niebla=0x0c0c1c, temp=0.5, lluvia=0.4),
    "cienaga":   dict(cielo=0x9eac8e, niebla=0xb2ba9a, agua_niebla=0x101808, temp=0.9, lluvia=0.95),
    "brezales":  dict(cielo=0x9a90a8, niebla=0xb8a8b8, agua_niebla=0x12121a, temp=0.5, lluvia=0.7),
}
# los dos biomas que no son regiones: el mar y los Dientes del Mundo
MAR = dict(id="mar", nombre="Mar de la Bruma", en="Sea of Mist", agua=0x2f4a5e,
           cielo=0x8aa8c8, niebla=0xb0c0c8, agua_niebla=0x0a141c, temp=0.6, lluvia=0.6)
DIENTES = dict(id="dientes", nombre="Los Dientes del Mundo", en="The Teeth of the World", agua=0x506a80,
               cielo=0xa8b8c8, niebla=0xd0d8e0, agua_niebla=0x182230, temp=-0.8, lluvia=0.7)
# el pantano de sangre del Paramo Carmesi (parte 10j): el agua roja de sangre (con cualquier shader: el color del agua del
# bioma) y la niebla de debajo del agua, roja oscura
SANGRE_B = dict(id="pantano_sangre", nombre="Pantano de Sangre", en="Blood Mire", agua=0x7a0c0c,
                cielo=0xa47068, niebla=0xbe8a76, agua_niebla=0x3a0606, temp=0.9, lluvia=0.0, llueve=False)
# las cascadas de la Cienaga de Morvos (parte 10n; bioma en 3D: solo en el aire de alrededor de cada cascada, de la poza para
# arriba): como la cienaga (su cielo, su niebla, su lluvia), pero con el agua blanca de espuma (el agua que cae se tine con el
# color del agua del bioma: con el de la cienaga, oscuro, no se veia)
CASCADA_B = dict(id="cascada", nombre="Cascada", en="Waterfall", agua=0xdcebf0,
                 cielo=0x9eac8e, niebla=0xb2ba9a, agua_niebla=0x101808, temp=0.9, lluvia=0.95)
# (parte 10o) el mar de delante de la Ciudad Portuaria (respuestas 39 y 40: "turquesa en la orilla, azul intenso lejos",
# "limpio hasta el horizonte, sin niebla"): la bahia (hasta 230 de la costa) y, mas afuera, su mar; para el cielo y el tiempo
# son de la ciudad (sin la bruma del Mar de la Bruma; desde la parte 12e, su cielo gris de tormenta) y el juego no llueve
BAHIA_B = dict(id="bahia", nombre="Bahía del Puerto", en="Harbour Bay", agua=0x2fc4c8,
               cielo=0x5a616a, niebla=0x878e96, agua_niebla=0x0e5560, temp=1.0, lluvia=0.0, llueve=False)
ALTAMAR_B = dict(id="altamar", nombre="Mar del Puerto", en="Port Sea", agua=0x1f6fd0,
                 cielo=0x5a616a, niebla=0x878e96, agua_niebla=0x0a3060, temp=1.0, lluvia=0.0, llueve=False)
# (parte 10o) el aire de alrededor de las cascadas de la Ciudad Portuaria (en 3D, como las de la cienaga): el agua que cae,
# blanca (como en la imagen), con el cielo de la ciudad
CASCADA_PUERTO_B = dict(id="cascada_puerto", nombre="Cascada", en="Waterfall", agua=0xe4f2f4,
                        cielo=0x5a616a, niebla=0x878e96, agua_niebla=0x0e5560, temp=1.0, lluvia=0.0, llueve=False)
# las cuevas de las Simas de Umbria (bioma en 3D: solo dentro de las cuevas): niebla oscura azulada
SIMAS_B = dict(id="simas", nombre="Simas de Umbría", en="Umbria Chasms", agua=0x1a2a3a,
               cielo=0x101828, niebla=0x141a2c, agua_niebla=0x060a12, temp=0.5, lluvia=0.0, llueve=False)


def _j(ruta, d):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")


def _delta16(a):
    """Cada fila, como diferencias con el de su izquierda (uint16 con vuelta): asi se comprime mucho mejor."""
    a = a.astype(np.int64)
    d = np.diff(a, axis=1, prepend=0)
    return (d % 65536).astype(">u2")


def escribir_mapas(c):
    """El fichero de los mapas (todo big-endian, dentro de un gzip):
    "DCMAPA01", int n, int lado, int nw,
    altura   n*n uint16: (h + 64) * 16, por filas (z) y en cada fila como diferencias (ver _delta16),
    banderas n*n uint8: 1 tierra, 2 Dientes, 4 cantil, 8 lava, 16*k el lago k (1..7, con 30 bloques de orilla), 128 rio,
    costa    n*n int8: la distancia a la costa / 8 (+ en tierra),
    desvio_x, desvio_z  nw*nw int16: el desvio de los bordes de las regiones * 8 (como diferencias),
    int rios; por rio: UTF nombre, int puntos, float[] x, z, ancho, nivel,
    int lavas; por lava: int puntos, float[] x, z, ancho.
    """
    n = c.n
    alt = np.clip(np.round((c.altura - ALTO_MIN) * 16), 0, 65535).astype(np.int64)
    fl = np.zeros((n, n), np.uint8)
    fl |= c.tierra.astype(np.uint8)
    fl |= c.dientes.astype(np.uint8) * 2
    fl |= c.cantil.astype(np.uint8) * 4
    fl |= c.lava.astype(np.uint8) * 8
    for k, sd in enumerate(c.lagos_sd):
        m = sd > -30
        fl[m] = (fl[m] & 0x8F) | np.uint8((k + 1) << 4)
    fl |= c.rio.astype(np.uint8) * 128
    costa = np.clip(np.round(c.sdf / 8), -127, 127).astype(np.int8)
    k = n // NW
    dx = np.round(c.desvio_x.reshape(NW, k, NW, k).mean(axis=(1, 3)) * 8).astype(np.int64)
    dz = np.round(c.desvio_z.reshape(NW, k, NW, k).mean(axis=(1, 3)) * 8).astype(np.int64)
    os.makedirs(os.path.dirname(BIN), exist_ok=True)
    with gzip.GzipFile(BIN, "wb", 9, mtime=0) as f:
        f.write(b"DCMAPA01")
        f.write(struct.pack(">iii", n, C.LADO, NW))
        f.write(_delta16(alt).tobytes())
        f.write(fl.tobytes())
        f.write(costa.tobytes())
        f.write(_delta16(dx).tobytes())
        f.write(_delta16(dz).tobytes())
        f.write(struct.pack(">i", len(c.rios)))
        for rio in c.rios:
            nombre = rio["nombre"].encode("utf-8")
            f.write(struct.pack(">H", len(nombre)) + nombre)
            q = rio["q"]
            f.write(struct.pack(">i", len(q)))
            for arr in (q[:, 0], q[:, 1], rio["ancho"], rio["nivel"]):
                f.write(np.asarray(arr, ">f4").tobytes())
        f.write(struct.pack(">i", len(c.lavas)))
        for q, ancho in c.lavas:
            f.write(struct.pack(">i", len(q)))
            for arr in (q[:, 0], q[:, 1], ancho):
                f.write(np.asarray(arr, ">f4").tobytes())
    return os.path.getsize(BIN)


def _js(s):
    return json.dumps(s, ensure_ascii=False)


def escribir_java(c):
    regs = []
    for r in C.REGIONES:
        sem = ", ".join("{%d, %d, %d}" % t for t in r["semillas"])
        regs.append('        new Region(%s, %s, %s, new int[][]{%s}, %s, %d, %d, %sF, %s, 0x%06x)' % (
            _js(r["id"]), _js(r["nombre"]), _js(r["en"]), sem, _js(r["relieve"]), r["alto"][0], r["alto"][1],
            repr(float(r["bosque"])), _js(r["costa"]), r["agua"]))
    lagos = []
    for lg in C.LAGOS:
        lagos.append('        new Lago(%s, %d, %s)' % (_js(lg["nombre"]), int(round(c.lagos_nivel[lg["nombre"]])),
                                                       "true" if lg.get("helado") else "false"))
    sub = []
    for (nombre, a, b, ancho) in C.SUBIDAS:
        sub.append('        new Subida(%s, %d, %d, %d, %d, %d)' % (_js(nombre), a[0], a[1], b[0], b[1], ancho))
    cam = []
    for pts in C.CAMINOS:
        cam.append("        {" + ", ".join("%d, %d" % p for p in pts) + "}")
    sim = C.suavizar(C.SIMAS["contorno"], cerrada=True, pasos=14)
    simas_contorno = ", ".join("%d, %d" % (int(round(x)), int(round(z))) for x, z in sim)
    simas_pozos = ", ".join("{%d, %d, %d}" % p for p in C.SIMAS["pozos"])
    rio = C.suavizar(C.SIMAS["rio"], pasos=10)
    simas_rio = ", ".join("%d, %d" % (int(round(x)), int(round(z))) for x, z in rio)
    grieta = ", ".join("%d, %d" % p for p in C.GRIETA["eje"])
    grieta_paramo = ", ".join("%d, %d" % p for p in C.GRIETA_PARAMO["eje"])
    cas = []
    for nombre, (x, z), caida in c.cascadas:
        cas.append('        new Cascada(%s, %d, %d, %d)' % (_js(nombre), int(x), int(z), int(caida)))
    texto = f"""package com.darkcraft.mapa;

/**
 * El diseno del continente (las Tierras Veladas) que no va en los mapas: lo escribe {{@code tools/mapa/exportar.py}} desde
 * {{@code tools/mapa/continente.py}}. NO TOCAR A MANO: se cambia el diseno y se vuelve a pasar.
 */
public final class DatosContinente {{
    private DatosContinente() {{}}

    /** Bloques de lado (de -LADO/2 a LADO/2), el mar (el agua llega hasta y = MAR - 1) y el mundo (de MIN_Y a MIN_Y + ALTO - 1). */
    public static final int LADO = {C.LADO}, MAR = {C.MAR}, MIN_Y = {ALTO_MIN}, ALTO = {ALTO};
    /** Al norte de esto, los Dientes del Mundo. */
    public static final int DIENTES_Z = {C.DIENTES_Z};
    public static final int ARBOL_X = {C.ARBOL[0]}, ARBOL_Z = {C.ARBOL[1]};
    public static final int PRISION_X = {C.PRISION[0]}, PRISION_Z = {C.PRISION[1]};

    /** semillas: x, z y radio extra (cada sitio es de la semilla mas cercana, restando su radio). */
    public record Region(String id, String nombre, String en, int[][] semillas, String relieve, int base, int cima,
                         float bosque, String costa, int agua) {{}}

    public static final Region[] REGIONES = {{
{(","+chr(10)).join(regs)}
    }};

    /** El nivel del agua de cada lago (el agua llega hasta nivel - 1) y si es de hielo. */
    public record Lago(String nombre, int nivel, boolean helado) {{}}

    public static final Lago[] LAGOS = {{
{(","+chr(10)).join(lagos)}
    }};

    /** Las subidas a la meseta: de (x0, z0) a (x1, z1). */
    public record Subida(String nombre, int x0, int z0, int x1, int z1, int ancho) {{}}

    public static final Subida[] SUBIDAS = {{
{(","+chr(10)).join(sub)}
    }};

    /** Los pocos caminos: x, z, x, z... */
    public static final int[][] CAMINOS = {{
{(","+chr(10)).join(cam)}
    }};

    /** Las Simas de Umbria (la region de abajo): el contorno (x, z, x, z...), los pozos (x, z, radio) y el rio de abajo. */
    public static final String SIMAS_NOMBRE = {_js(C.SIMAS["nombre"])}, SIMAS_EN = {_js(C.SIMAS["en"])};
    public static final int[] SIMAS_CONTORNO = {{{simas_contorno}}};
    public static final int[][] SIMAS_POZOS = {{{simas_pozos}}};
    public static final int[] SIMAS_RIO = {{{simas_rio}}};
    public static final int SIMAS_RIO_ARRIBA = {C.SIMAS["rio_niveles"][0]}, SIMAS_RIO_ABAJO = {C.SIMAS["rio_niveles"][1]};

    /** La Grieta de Nevermar (parte 10g): el eje (x, z, x, z...; lo suaviza y lo talla {{@code Grieta}}) y el sitio del puente. */
    public static final String GRIETA_NOMBRE = {_js(C.GRIETA["nombre"])}, GRIETA_EN = {_js(C.GRIETA["en"])};
    public static final int[] GRIETA = {{{grieta}}};
    public static final int GRIETA_PUENTE_X = {C.GRIETA["puente"][0]}, GRIETA_PUENTE_Z = {C.GRIETA["puente"][1]};

    /** La Herida del Paramo Carmesi (parte 10j): otra grieta, de decoracion (el eje, como el de la Grieta de Nevermar). */
    public static final String GRIETA_PARAMO_NOMBRE = {_js(C.GRIETA_PARAMO["nombre"])}, GRIETA_PARAMO_EN = {_js(C.GRIETA_PARAMO["en"])};
    public static final int[] GRIETA_PARAMO = {{{grieta_paramo}}};

    /** El pantano de sangre del Paramo Carmesi (parte 10j): el centro (x, z), los radios (a lo largo y de lado) y el giro en grados. */
    public static final String SANGRE_NOMBRE = {_js(C.PANTANO_SANGRE["nombre"])}, SANGRE_EN = {_js(C.PANTANO_SANGRE["en"])};
    public static final int[] SANGRE = {{{C.PANTANO_SANGRE["centro"][0]}, {C.PANTANO_SANGRE["centro"][1]}, {C.PANTANO_SANGRE["radios"][0]}, {C.PANTANO_SANGRE["radios"][1]}, {C.PANTANO_SANGRE["giro"]}}};

    /** Donde el agua de un rio baja de golpe (la caida en bloques). */
    public record Cascada(String rio, int x, int z, int caida) {{}}

    public static final Cascada[] CASCADAS = {{
{(","+chr(10)).join(cas)}
    }};
}}
"""
    os.makedirs(os.path.dirname(JAVA), exist_ok=True)
    with open(JAVA, "w", encoding="utf-8") as f:
        f.write(texto)


# La linea de las nieves de cada region (la de mapa/Terreno.java: por encima, el suelo es de nieve). El juego baja la
# temperatura con la altura (por encima de 80, 0,05 cada 40 bloques) y nieva por debajo de 0,15: la temperatura de cada
# bioma se saca de su linea para que nieve justo donde el suelo es de nieve y llueva por debajo (si no, en el altiplano, a
# 400, nevaba y se helaban los rios). None: siempre nieva (Escarcha) o nunca (lo que no llueve).
LINEA_NIEVE = {"cumbres": 980, "dientes": 980, "ferrogris": 960, "escarcha": None, "lithar": 1250, "altiplano": 1250,
               "puerto": 1250, "paramo": 1250, "pantano_sangre": 1250}


def _temperatura(id_, clima):
    if id_ in LINEA_NIEVE and LINEA_NIEVE[id_] is None:
        return clima["temp"]
    linea = LINEA_NIEVE.get(id_, 1350)
    return round(0.15 + (linea - 80) / 800.0, 4)


def _bioma(clima, agua, id_):
    llueve = clima.get("llueve", True)
    return {
        "has_precipitation": llueve,
        "temperature": _temperatura(id_, clima) if llueve else clima["temp"],
        "downfall": clima["lluvia"],
        "effects": {
            "sky_color": clima["cielo"],
            "fog_color": clima["niebla"],
            "water_color": agua,
            "water_fog_color": clima["agua_niebla"],
            "mood_sound": {"sound": "minecraft:ambient.cave", "tick_delay": 6000, "block_search_extent": 8,
                           "offset": 2.0},
        },
        "spawners": {},
        "spawn_costs": {},
        "carvers": {},
        "features": [],
    }


def escribir_datos():
    """Los biomas, el tipo de dimension, el mundo por defecto y sus nombres."""
    es, en = {}, {}
    biomas = []
    for r in C.REGIONES:
        _j(os.path.join(DATA, "darkcraft", "worldgen", "biome", r["id"] + ".json"), _bioma(CLIMA[r["id"]], r["agua"], r["id"]))
        es["biome.darkcraft." + r["id"]] = r["nombre"]
        en["biome.darkcraft." + r["id"]] = r["en"]
        biomas.append(r["id"])
    for b in (MAR, DIENTES, SIMAS_B, SANGRE_B, CASCADA_B, BAHIA_B, ALTAMAR_B, CASCADA_PUERTO_B):
        _j(os.path.join(DATA, "darkcraft", "worldgen", "biome", b["id"] + ".json"), _bioma(b, b["agua"], b["id"]))
        es["biome.darkcraft." + b["id"]] = b["nombre"]
        en["biome.darkcraft." + b["id"]] = b["en"]
        biomas.append(b["id"])
    # el tipo de dimension del mundo de siempre (minecraft:overworld), cambiado: de -64 a 2.031 y con nuestro cielo. Se cambia
    # el de Minecraft en vez de hacer uno nuevo porque con uno nuevo el juego tiene el mundo por "experimental" y pregunta
    # antes de abrirlo
    vieja = os.path.join(DATA, "darkcraft", "dimension_type", "tierras_veladas.json")
    if os.path.exists(vieja):
        os.remove(vieja)
        try:
            os.rmdir(os.path.dirname(vieja))
        except OSError:
            pass
    _j(os.path.join(DATA, "minecraft", "dimension_type", "overworld.json"), {
        "ultrawarm": False, "natural": True, "piglin_safe": False, "respawn_anchor_works": False, "bed_works": True,
        "has_raids": True, "has_skylight": True, "has_ceiling": False, "coordinate_scale": 1.0, "ambient_light": 0.0,
        "logical_height": ALTO, "effects": "darkcraft:tierras_veladas", "infiniburn": "#minecraft:infiniburn_overworld",
        "min_y": ALTO_MIN, "height": ALTO, "monster_spawn_light_level": {"type": "minecraft:uniform", "value": {
            "min_inclusive": 0, "max_inclusive": 7}}, "monster_spawn_block_light_limit": 0})
    # el mundo por defecto: el continente (el Nether y el End, como siempre: no se llega a ellos)
    _j(os.path.join(DATA, "minecraft", "worldgen", "world_preset", "normal.json"), {"dimensions": {
        "minecraft:overworld": {"type": "minecraft:overworld", "generator": {
            "type": "darkcraft:continente", "biome_source": {"type": "darkcraft:regiones"}}},
        "minecraft:the_nether": {"type": "minecraft:the_nether", "generator": {
            "type": "minecraft:noise", "settings": "minecraft:nether",
            "biome_source": {"type": "minecraft:multi_noise", "preset": "minecraft:nether"}}},
        "minecraft:the_end": {"type": "minecraft:the_end", "generator": {
            "type": "minecraft:noise", "settings": "minecraft:end", "biome_source": {"type": "minecraft:the_end"}}}}})
    # en la pantalla de crear un mundo, solo el nuestro
    _j(os.path.join(DATA, "minecraft", "tags", "worldgen", "world_preset", "normal.json"),
       {"replace": True, "values": ["minecraft:normal"]})
    es["generator.minecraft.normal"] = "Tierras Veladas"
    en["generator.minecraft.normal"] = "The Veiled Lands"
    # el dano del agua del pantano de sangre (parte 10j: mapa/PantanoSangre)
    es["death.attack.darkcraft.sangre"] = "%1$s se ha ahogado en sangre"
    en["death.attack.darkcraft.sangre"] = "%1$s drowned in blood"
    es["death.attack.darkcraft.sangre.player"] = "%1$s se ha ahogado en sangre huyendo de %2$s"
    en["death.attack.darkcraft.sangre.player"] = "%1$s drowned in blood while fleeing %2$s"
    _lang("es_es", es)
    _lang("en_us", en)
    return biomas


def _lang(nombre, d):
    """Mete estos nombres en el fichero de idioma sin tocar los de los bloques (los escribe bloques.py)."""
    ruta = os.path.join(LANG, nombre + ".json")
    viejo = {}
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            viejo = json.load(f)
    viejo = {k: v for k, v in viejo.items() if not k.startswith(("biome.darkcraft.", "generator.", "death.attack.darkcraft."))}
    viejo.update(d)
    # como los escribe bloques.py (con \u para las tildes): asi no cambia todo el fichero cada vez que pasa uno u otro
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(viejo.items())), f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    c = C.Continente(N, cauces=False)
    tam = escribir_mapas(c)
    escribir_java(c)
    biomas = escribir_datos()
    print("mapas: %s (%.1f MB)" % (os.path.relpath(BIN, RAIZ), tam / 1e6))
    print("biomas:", len(biomas), "| lagos:", {k: round(v) for k, v in c.lagos_nivel.items()})
    print("rios:", [(r["nombre"], len(r["q"])) for r in c.rios], "| cascadas:", len(c.cascadas))
