"""El continente de Dark Craft (fase 2): las Tierras Veladas.

Un continente de 24.000 x 24.000 bloques DISENADO A MANO (como el de Elden Ring, pero a lo grande): aqui estan, como
datos, la costa, las 20 regiones (sus semillas, su relieve, su luz, su clima y el color de su agua), los rios, los lagos,
los caminos, las subidas a la meseta, el arbol aureo y la prision donde se empieza. De estos datos salen:
- el dibujo del mapa para que el usuario lo apruebe: `python3 tools/mapa/continente.py --dibujo mapa.png`;
- (despues) los mapas que leera el generador del terreno (alturas, regiones, agua).
Coordenadas en bloques con el 0,0 en el centro: x hacia el este, z hacia el sur (como en Minecraft; el norte, arriba).
Las alturas, en bloques; el mar a 64.
"""
import argparse
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd

LADO = 24000          # bloques de lado (de -12.000 a 12.000)
MAR = 64              # el nivel del mar
AQUI = os.path.dirname(os.path.abspath(__file__))


def R(id, nombre, en, semillas, relieve, alto, **k):
    d = dict(id=id, nombre=nombre, en=en, semillas=semillas, relieve=relieve, alto=alto, bosque=0.0,
             costa="acantilado")
    d.update(k)
    return d


# ------------------------------------------------------------------ la costa (a mano), de noroeste en sentido horario
COSTA = [(-9800, -11800), (-6000, -11950), (0, -11950), (6000, -11950), (9500, -11750), (10800, -10500),
         (11000, -8000), (10100, -6600), (10900, -4800), (11200, -2600), (10500, -600), (11100, 1500),
         (10300, 3500), (10800, 5200), (9900, 7000), (8800, 8400), (7200, 9400), (5600, 9900), (4100, 9200),
         (2700, 9700), (1900, 10600), (1500, 11300), (600, 11650), (-600, 11450), (-1400, 10800),
         (-1800, 9800), (-2600, 9200), (-4000, 9600), (-5600, 9300), (-7200, 8700), (-8300, 7600),
         (-9200, 6200), (-9000, 4800), (-9900, 3600), (-10900, 2400), (-10600, 800), (-11200, -600),
         (-11000, -2400), (-11400, -4200), (-10800, -6000), (-11300, -7800), (-10900, -9600)]
DIENTES_Z = -10500    # al norte de esto, los Dientes del Mundo: la muralla de montanas que cierra el continente

# ------------------------------------------------------------------ las 20 regiones
# semillas: (x, z, radio extra): cada sitio es de la semilla mas cercana, restando su radio (las de radio grande se comen
# mas). relieve: el tipo de terreno; alto: (base, cima) en bloques. bosque: cuanto bosque (0-1). costa: como acaba en el
# mar. luz, clima y agua (el color del agua de su bioma): para el generador y los efectos.
REGIONES = [
    R("prados", "Prados de Velmora", "Velmora Meadows", [(-4200, 5000, 1300), (-6800, 6400, 800), (-2200, 6800, 500)],
      "colinas", (72, 150), color=(146, 160, 96), bosque=0.14, arboles=(78, 112, 58),
      luz="dorada de tarde, suave", clima="templado: lluvia de primavera y niebla al amanecer", agua=0x3a5a6e,
      que="Prados verdes con lomas, arboledas, ruinas y molinos. Aquí empieza el caballero."),
    R("hondaraiz", "Bosque de Hondaraíz", "Hondaraiz Forest", [(100, 9900, 900), (-1100, 8700, 300), (1300, 8900, 400)],
      "colinas", (70, 190), color=(78, 108, 64), bosque=0.30, arboles=(48, 78, 46),
      luz="verde, tamizada por las copas", clima="lluvia casi siempre y niebla entre los troncos", agua=0x2f4f45,
      que="Una península de bosque viejo: árboles de 60 a 100 bloques, raíces enormes y musgo."),
    R("ecos", "Valle de los Ecos", "Vale of Echoes", [(-4700, 2500, 450)],
      "valle", (80, 300), color=(150, 150, 130), bosque=0.08, arboles=(96, 100, 80), rio="Río Hondo",
      luz="pálida, sin sombras", clima="niebla baja y silencio; el viento trae voces", agua=0x3d4f5c,
      que="El valle de una batalla antigua: espadas clavadas, túmulos y un fuerte en el paso."),
    R("aurelia", "Lago de Aurelia", "Aurelia Lake", [(-7600, -400, 1500), (-8800, 2000, 500), (-5600, 1300, 400)],
      "lago", (74, 130), color=(124, 152, 132), bosque=0.11, arboles=(70, 104, 80), costa="playa",
      luz="limpia y azulada; el agua refleja el cielo", clima="brisa y tormentas de verano", agua=0x2f5f7e,
      que="Un lago inmenso de agua clara con islas; en la grande irá una academia."),
    R("sauceluto", "Riberas de Sauceluto", "Willowlute Banks", [(-8900, -4600, 600), (-7100, -5300, 300)],
      "valle", (70, 320), color=(112, 138, 108), bosque=0.32, arboles=(84, 118, 76), costa="playa", rio="Río Sauceluto",
      luz="gris y tranquila", clima="llovizna constante", agua=0x34525a,
      que="El valle del río Sauceluto, lleno de sauces que lloran sobre el agua."),
    R("cefiro", "Agujas de Céfiro", "Zephyr Spires", [(-10200, 3500, 450)],
      "agujas", (70, 700), color=(130, 146, 128), bosque=0.11, arboles=(80, 104, 80),
      luz="blanca, de espuma", clima="viento del mar y nubes de agua de las cascadas", agua=0x4a7080,
      que="Torres de roca altísimas junto al mar, de las que caen cascadas."),
    R("altiplano", "Altiplano de Orvanne", "Orvanne Plateau",
      [(-1400, -2600, 1100), (1600, -3800, 600), (-3400, -800, 600), (1200, 400, 500)],
      "meseta", (350, 480), color=(190, 164, 92), bosque=0.32, arboles=(178, 120, 50),
      luz="dorada de otoño, alta y clara", clima="otoño eterno: viento y hojas que vuelan", agua=0x3f5a66,
      que="Una meseta alta de otoño dorado, rodeada de cantiles de casi 300 bloques."),
    R("corazon", "Corazón Áureo", "Golden Heart", [(600, -1800, 650)],
      "otero", (440, 560), color=(212, 178, 88), bosque=0.0,
      luz="dorada, la del árbol", clima="nunca llueve: caen hojas de oro", agua=0x5a6a5a,
      que="La loma entre las raíces del árbol áureo, donde irá la capital."),
    R("lithar", "Bosque Petrificado de Lithar", "Lithar Petrified Wood", [(-3900, -4400, 420)],
      "meseta_alta", (410, 500), color=(150, 146, 138), bosque=0.48, arboles=(120, 118, 114),
      luz="fría y blanca", clima="seco; el viento silba entre los troncos de piedra", agua=0x4a5560,
      que="Un bosque de árboles de piedra en lo alto de la meseta."),
    R("fragua", "Monte Fragua", "Mount Forge", [(-6000, -7600, 900)],
      "volcan", (200, 1400), color=(96, 80, 74),
      luz="rojiza, la del cráter", clima="humo, lluvia de ceniza y temblores", agua=0x3a3030,
      que="Un volcán vivo con ríos de lava y un cráter de fuego."),
    # (parte 10h, 30-11-2026: "el desierto, desierto de verdad"; se llamaba Yermo de Ceniza)
    R("yermo", "Yermo de Arena", "Sand Waste", [(-9400, -7800, 600), (-8600, -10000, 400)],
      "dunas", (80, 200), color=(214, 178, 116), costa="playa",
      luz="dorada y cegadora, con calima", clima="calor seco y, a ratos, tormentas de arena", agua=0x3a5a5c,
      que="Un desierto de arena dorada con dunas grandes, huesos de gigantes y un oasis."),
    R("ferrogris", "Montes de Ferrogrís", "Irongrey Mountains", [(-1000, -6000, 700), (-2400, -8000, 500)],
      "montanas", (420, 1100), color=(112, 114, 120), bosque=0.12, arboles=(70, 84, 76),
      luz="gris de hierro", clima="frío y nublado", agua=0x3a4450,
      que="Montes de roca gris llenos de minas: el paso de la meseta a las cumbres."),
    R("cumbres", "Cumbres de Nevermar", "Nevermar Peaks", [(2600, -7400, 1400), (5000, -6000, 700), (400, -9600, 700)],
      "montanas", (700, 2000), color=(196, 202, 210), bosque=0.05, arboles=(60, 80, 76),
      luz="blanca y cegadora", clima="nieve y ventiscas", agua=0x506a80,
      que="Las montañas más altas, hasta 2.000 bloques, con glaciares."),
    R("escarcha", "Campos de Escarcha", "Rimefields", [(7800, -8800, 900), (5400, -10000, 400), (9800, -7200, 300)],
      "tundra", (220, 330), color=(184, 200, 210), bosque=0.1, arboles=(70, 92, 90),
      luz="azul, con auroras de noche", clima="helado: la nieve se acumula", agua=0x4a6a80,
      que="Una llanura helada escondida tras las cumbres, con un lago de hielo."),
    R("paramo", "Páramo Carmesí", "Crimson Moor", [(6600, 1800, 1300), (9000, -400, 600), (4400, 3200, 400)],
      "colinas", (90, 230), color=(156, 82, 64), bosque=0.045, arboles=(110, 40, 36),
      luz="roja, con el cielo color de herida", clima="aire pesado y lluvia roja", agua=0x5a2a28,
      que="Una tierra enferma y rota: cañones, montes cortados, árboles retorcidos, piedras y un pantano de sangre."),
    # (parte 10o, 1-12-2026: en lugar de las Gargantas de Hiel, "una zona llamada Ciudad Portuaria" como la de la imagen; la
    # misma base que la de antes: las mismas semillas)
    R("puerto", "Ciudad Portuaria", "Port City", [(7600, -3600, 1000), (9800, -5000, 400)],
      "puerto", (150, 250), color=(146, 158, 98), bosque=0.06, arboles=(92, 118, 66),
      luz="clara de mar, con el cielo despejado y cúmulos blancos", clima="nunca llueve: brisa del mar", agua=0x2fc4c8,
      que="Una ciudad enorme junto al mar: el puerto al pie de los acantilados, la ciudad que sube y el castillo de "
          "muchas torres; detrás, colinas, campos y aldeas."),
    R("vael", "Penumbra de Vael", "Vael Twilight", [(3800, -1400, 700), (4200, -4200, 400)],
      "colinas", (150, 330), color=(92, 86, 122), bosque=0.28, arboles=(58, 52, 92),
      luz="siempre anocheciendo, violeta", clima="calma, frío y luciérnagas", agua=0x2a2a4a,
      que="Un bosque donde nunca acaba de anochecer."),
    R("cienaga", "Ciénaga de Morvos", "Morvos Mire", [(7400, 6800, 1100), (9200, 4600, 400), (5600, 8600, 400)],
      "cienaga", (56, 70), color=(108, 114, 78), bosque=0.025, arboles=(66, 76, 46), costa="marisma",
      luz="verdosa y clara", clima="bochorno, niebla baja y tormentas", agua=0x3a4a2a,
      que="Barro y charcos de agua quieta, juncos y algún ciprés suelto de raíces al aire."),
    R("brezales", "Brezales de los Túmulos", "Barrow Heaths", [(1800, 5400, 900), (3400, 7600, 400)],
      "brezal", (90, 230), color=(136, 108, 116), bosque=0.08, arboles=(88, 70, 80),
      luz="malva, de niebla", clima="niebla y viento frío", agua=0x3a3a4a,
      que="Landas de brezo con túmulos y círculos de piedra; catacumbas debajo."),
]
# la region 20, bajo tierra (en el dibujo, con raya)
SIMAS = dict(id="simas", nombre="Simas de Umbría", en="Umbria Chasms",
             contorno=[(-9000, -1200), (-6000, -2300), (-3700, -500), (-3100, 3000), (-4200, 6400), (-6600, 7000),
                       (-8800, 4700)],
             luz="ninguna: cristales y hongos que brillan", clima="humedad y goteo", agua=0x1a2a3a,
             que="Cuevas inmensas bajo el lago y los prados, con ríos subterráneos y cristales que brillan.",
             # las simas que dan nombre a la region: pozos que bajan desde los prados hasta las cuevas (x, z, radio)
             pozos=[(-4300, 3600, 34), (-6400, 4300, 26), (-7600, 3200, 30), (-5600, 5800, 40), (-4600, 300, 24),
                    (-6500, 2500, 22)],
             # el rio de abajo: entra por el noroeste (bajo el lago) y sale hacia el sur (de -38 a -50)
             rio=[(-8700, 300), (-7600, 1500), (-6500, 2500), (-5300, 3200), (-4500, 4500), (-5200, 5800),
                  (-6300, 6600)],
             rio_niveles=(-38, -50))
DIENTES = dict(nombre="Los Dientes del Mundo", que="La muralla de montañas que cierra el norte: no se puede pasar.")
MAR_NOMBRE = "Mar de la Bruma"

ARBOL = (600, -1800)             # el arbol aureo: tronco de 240 de ancho, copa hasta unos 2.020 (por encima de todo)
PRISION = (-8250, 8250)          # la Prision de Carcava: en un farallon frente a la costa (aqui se empieza)

# los rios: (nombre, puntos, ancho al nacer, ancho al final). El agua baja sola: su nivel sale del terreno.
RIOS = [
    ("Río Áureo", [(-500, -8500), (-1000, -7300), (-1500, -6100), (-1900, -5050), (-2500, -4050), (-3200, -3250),
                   (-4000, -2550), (-4700, -1950), (-5300, -1300)], 20, 60),
    ("Río Sauceluto", [(-7800, -9000), (-8300, -7600), (-8900, -6000), (-8800, -4500), (-8400, -3100),
                       (-8000, -2200)], 15, 50),
    ("Río Hondo", [(-5400, 1150), (-4900, 2200), (-4500, 3400), (-4800, 4800), (-4300, 6200), (-3500, 7500),
                   (-3100, 8700), (-3000, 9700)], 50, 95),
    # (parte 10o: el que bajaba de las Gargantas de Hiel al Paramo y a la Cienaga, el mismo, es ahora el Rio de Morvos; el de
    # Hiel, al final de la lista: cruza la Ciudad Portuaria)
    ("Río de Morvos", [(9300, -5700), (8500, -4100), (7700, -2500), (7100, -700), (6600, 1200), (6800, 3200),
                       (7400, 5000), (8400, 6400), (9700, 7500)], 15, 70),
    ("Río Lamento", [(1700, 900), (2100, 2600), (2400, 4400), (3000, 6200), (3600, 7800), (4100, 9500)], 15, 45),
    ("Río Helado", [(5600, -7000), (6500, -8100), (7300, -8600)], 10, 30),
    # (parte 10o) el Rio de Hiel: baja de las colinas de detras de la Ciudad Portuaria y llega al puerto por en medio de ella
    # (al final de la lista: asi los demas rios no cambian); los ultimos 1.000, sin meandros (cruza la ciudad: la garganta, la
    # cascada y el canal los hace el juego, mapa/Puerto.java)
    ("Río de Hiel", [(9650, -5380), (10000, -5080), (10300, -4760), (10560, -4470), (10600, -4250), (10700, -4020),
                     (10900, -3920), (11120, -3885), (11240, -3880)], 10, 22, dict(recto=1000)),
]
# los lagos: el de Aurelia, dibujado a mano (con sus bahias); los otros, elipses. nivel: el del agua (0: lo que haya en la
# orilla); helado: de hielo.
LAGOS = [
    dict(nombre="Lago de Aurelia", nivel=72, etiqueta=(-7400, 700),
         contorno=[(-8200, -2300), (-7200, -2100), (-6500, -2400), (-5600, -1900), (-5000, -1400), (-5250, -700),
                   (-4850, -100), (-5050, 600), (-5500, 950), (-5450, 1300), (-6100, 1150), (-6700, 1600),
                   (-7400, 1250), (-8000, 1500), (-8700, 1050), (-9300, 1300), (-9900, 750), (-9750, 0),
                   (-10150, -700), (-9650, -1300), (-9300, -1950), (-8800, -2050)]),
    dict(nombre="Lago Helado", elipse=(7700, -8800, 900, 600, 15), helado=True, etiqueta=(7700, -7920)),
    dict(nombre="Ojo de Hondaraíz", elipse=(1000, 9200, 420, 330, 0), etiqueta=(1000, 9760)),
    dict(nombre="Lago Velado", elipse=(-5900, 6700, 380, 280, 30), etiqueta=(-5900, 7230)),
]
ISLAS = [(-7200, -600, 480), (-8600, 200, 260), (-6000, -1300, 200), (-8300, -1500, 160), (-6600, 600, 140)]
# las subidas a la meseta (rampas talladas en el cantil): (nombre, desde, hasta, ancho)
SUBIDAS = [
    ("Subida de los Ecos", (-4300, 1700), (-3300, 500), 160),
    ("Escalera de Vael", (3100, 300), (2100, -500), 140),
    ("Paso de Ferrogrís", (-700, -4750), (-600, -5700), 140),
]
# los pocos caminos
CAMINOS = [
    [(-8000, 8050), (-7000, 7300), (-5600, 6000), (-4700, 4300), (-4500, 2700), (-4300, 1700), (-3300, 500),
     (-2100, -500), (-600, -1200), (300, -1500)],
    # (parte 11g: sigue por el Paramo hasta la puerta del sur de la muralla de la Ciudad Portuaria, la cruza y llega a la aldea
    # del sur, por la punta de abajo de su calle)
    [(-4700, 4300), (-2600, 4100), (-200, 3700), (2000, 4300), (4200, 3500), (6300, 2400), (8400, 1600),
     (8430, 900), (8510, 0), (8560, -800), (8540, -1300), (8498, -1546), (8480, -1582), (8452, -1635), (8424, -1688),
     (8406, -1724), (8330, -1800), (8240, -1870), (8205, -1905), (8200, -1932)],
    # (parte 10g: sigue por el valle de las Cumbres hasta el borde de la Grieta de Nevermar, donde ira el puente del castillo)
    [(300, -1500), (-1200, -2400), (-1300, -3600), (-700, -4750), (-600, -5700), (200, -6800), (1800, -7600),
     (2350, -7950), (2700, -8350), (2880, -8800), (3000, -9120), (3070, -9345)],
    [(-4500, 2700), (-6200, 2900), (-8000, 2300), (-9200, 1000)],
    # (parte 11g) los caminos de la Ciudad Portuaria, de tierra con grava, de las puertas de la muralla de la region a la
    # ciudad: de la puerta del sur de la ciudad a la aldea del sur (por su calle del este)...
    [(10950, -3364), (10940, -3300), (10800, -3150), (10350, -2880), (9750, -2620), (9150, -2420), (8700, -2200),
     (8460, -2110), (8368, -2100)],
    # ... de ahi a la aldea del oeste (por su calle del este)...
    [(9750, -2620), (9350, -2900), (8800, -3150), (8200, -3330), (7600, -3420), (7300, -3405), (7168, -3400)],
    # ... de la aldea del oeste (por la punta de abajo de su calle) a la puerta de Vael y fuera...
    [(7000, -3232), (6985, -3170), (6700, -3120), (6250, -3095), (5900, -3090), (5792, -3105), (5754, -3118),
     (5697, -3137), (5640, -3156), (5602, -3169), (5520, -3200)],
    # ... del camino del oeste a la aldea del vado (por la punta de abajo de su calle)...
    [(8800, -3150), (8700, -3500), (8500, -3900), (8330, -4150), (8300, -4232)],
    # ... de la aldea del vado a la aldea alta (de punta a punta de sus calles)...
    [(8300, -4568), (8320, -4650), (8600, -4950), (9100, -5250), (9500, -5420), (9600, -5481)],
    # ... y de la aldea alta a la puerta del norte y fuera
    [(9600, -5819), (9590, -5900), (9300, -6100), (8900, -6250), (8681, -6313), (8683, -6353), (8686, -6413),
     (8689, -6473), (8691, -6513), (8700, -6600)],
]
# la Grieta de Nevermar (parte 10g): una grieta de unos 100 de ancho que cruza las Cumbres de oeste a este, con dos paredes
# frente a frente y sin fondo que se vea (baja casi hasta el fondo del mundo); el camino del valle llega a su borde: alli ira el
# puente del castillo. El eje (x, z): la talla el juego (mapa/Grieta.java); aqui solo se dibuja.
GRIETA = dict(nombre="Grieta de Nevermar", en="Nevermar Rift",
              eje=[(1000, -9300), (1450, -9385), (1950, -9440), (2500, -9462), (3050, -9425), (3450, -9370),
                   (3700, -9330)],
              puente=(3075, -9405))
# la Herida del Paramo Carmesi (parte 10j: "precipicios como el de la nieve, pero de decoracion"): otra grieta, mas estrecha
# (unos 70) y menos honda, en lo alto del oeste del paramo, de suroeste a nordeste... (la talla mapa/Grieta, como la de Nevermar)
GRIETA_PARAMO = dict(nombre="La Herida", en="The Wound",
                     eje=[(4300, 1900), (4750, 1520), (5200, 1210), (5650, 860), (6100, 450)])
# el pantano de sangre del Paramo (parte 10j: "aguas de sangre con pantanos de sangre"; "uno grande"): una elipse girada con
# el borde desigual (centro, radios y giro en grados); el agua, a 4 bloques por debajo del diseno en el centro
PANTANO_SANGRE = dict(nombre="Pantano de Sangre", en="Blood Mire", centro=(9350, 850), radios=(340, 220), giro=25)
# la lava del volcan (desde el crater)
LAVA = [[(-6000, -7600), (-6900, -6900), (-7700, -6200), (-8400, -5900)],
        [(-6000, -7600), (-5400, -6800), (-5100, -5900)]]


# ------------------------------------------------------------------ utilidades

def suavizar(pts, cerrada=False, pasos=8):
    """Catmull-Rom: una curva suave que pasa por los puntos."""
    P = [np.array(p, dtype=np.float64) for p in pts]
    P = ([P[-1]] + P + [P[0], P[1]]) if cerrada else ([P[0]] + P + [P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, pasos, endpoint=False):
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not cerrada:
        out.append(P[-2])
    return np.array(out)


def meandros(pts, ancho, semilla, recto=0):
    """Una linea suave con meandros (el rio): se aparta de la linea a un lado y al otro, mas cuanto mas ancho; recto: los
    bloques del final sin meandros (parte 10o: el Rio de Hiel cruza la Ciudad Portuaria recto)."""
    q = suavizar(pts, pasos=24)
    seg = np.diff(q, axis=0)
    largo = np.concatenate([[0], np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))])
    tang = np.gradient(q, axis=0)
    tang /= np.maximum(np.hypot(tang[:, 0], tang[:, 1]), 1e-6)[:, None]
    normal = np.stack([-tang[:, 1], tang[:, 0]], 1)
    rng = np.random.default_rng(semilla)
    off = np.zeros(len(q))
    for onda, amp in ((1800, 1.0), (700, 0.4), (380, 0.1)):
        f = rng.uniform(0, 2 * math.pi)
        off += amp * np.sin(largo / onda * 2 * math.pi + f + 0.6 * np.sin(largo / (onda * 2.7) + f * 1.3))
    t = largo / largo[-1]
    a = ancho[0] + (ancho[1] - ancho[0]) * t
    env = np.clip(np.minimum(t, 1 - t) * 12, 0, 1)      # sin meandros en las puntas
    if recto > 0:
        env = env * smooth(recto, recto + 500, largo[-1] - largo)
    off *= (120 + 3 * a) * env
    return q + normal * off[:, None], t


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Ruidos:
    """Ruido fractal en [-1, 1] sobre la rejilla, con la onda en bloques (sale igual a cualquier resolucion)."""

    def __init__(self, n):
        self.n = n

    def fbm(self, semilla, onda, octavas=5, persist=0.5):
        rng = np.random.default_rng(semilla)
        total = np.zeros((self.n, self.n), np.float32)
        amp, suma = 1.0, 0.0
        for o in range(octavas):
            k = int(round(LADO / onda * 2 ** o)) + 2
            r = rng.random((k, k)).astype(np.float32)
            if k > self.n:
                break
            im = Image.fromarray(r, "F").resize((self.n, self.n), Image.BICUBIC)
            total += amp * (np.asarray(im) * 2 - 1)
            suma += amp
            amp *= persist
        return total / suma

    def crestas(self, semilla, onda, octavas=5):
        """Crestas de montana (0-1): afiladas arriba, valles en V."""
        rng = np.random.default_rng(semilla)
        total = np.zeros((self.n, self.n), np.float32)
        peso = np.ones((self.n, self.n), np.float32)
        amp, suma = 1.0, 0.0
        for o in range(octavas):
            k = int(round(LADO / onda * 2 ** o)) + 2
            r = rng.random((k, k)).astype(np.float32)
            if k > self.n:
                break
            v = np.asarray(Image.fromarray(r, "F").resize((self.n, self.n), Image.BICUBIC)) * 2 - 1
            s = np.clip(1 - np.abs(v) * 1.25, 0, 1) ** 2 * peso
            peso = np.clip(s * 1.6, 0, 1)
            total += amp * s
            suma += amp
            amp *= 0.5
        return np.clip(total / suma * 1.5, 0, 1)


# ------------------------------------------------------------------ el continente

class Continente:
    def __init__(self, n=1200, cauces=True):
        """cauces=False: sin tallar el cauce de los rios (para el generador del juego, que lo talla bloque a bloque)."""
        self.n = n
        self.cauces = cauces
        self.esc = LADO / n
        c = ((np.arange(n) + 0.5) * self.esc - LADO / 2).astype(np.float32)
        self.X, self.Z = np.meshgrid(c, c)
        self.R = Ruidos(n)
        R = self.R
        # un banco de ruidos que comparten las regiones (estan en sitios distintos: no se nota)
        self.N = dict(grande=R.fbm(101, 4200, 5), medio=R.fbm(102, 1500, 4), fino=R.fbm(103, 500, 3),
                      fino2=R.fbm(107, 320, 2), cr_grande=R.crestas(104, 3800, 6), cr_medio=R.crestas(105, 1300, 5))
        self._costa()
        self._regiones()
        self._alturas()

    def px(self, x, z, s=1.0):
        return ((x + LADO / 2) / self.esc * s, (z + LADO / 2) / self.esc * s)

    # -------------------------------------------------------------- la costa
    def _costa(self):
        pts = suavizar(COSTA, cerrada=True, pasos=10)
        im = Image.new("L", (self.n, self.n), 0)
        ImageDraw.Draw(im).polygon([self.px(x, z) for x, z in pts], fill=255)
        m = np.asarray(im) > 127
        sdf = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) * self.esc
        sdf = sdf + 520 * self.R.fbm(11, 2600, 4) + 140 * self.R.fbm(12, 600, 3)
        self.sdf = sdf.astype(np.float32)        # > 0 en tierra: lo lejos que esta del mar
        self.tierra = self.sdf > 0
        self.dientes = self.tierra & (self.Z < DIENTES_Z + 450 * self.R.fbm(13, 3000, 3))

    # -------------------------------------------------------------- las regiones
    def _regiones(self):
        self.desvio_x = 700 * self.R.fbm(21, 3200, 4)        # el desvio de los bordes (lo usa tambien el juego)
        self.desvio_z = 700 * self.R.fbm(22, 3200, 4)
        wx = self.X + self.desvio_x
        wz = self.Z + self.desvio_z
        P = np.empty((len(REGIONES), self.n, self.n), np.float32)
        for k, reg in enumerate(REGIONES):
            s = np.full((self.n, self.n), 1e9, np.float32)
            for (sx, sz, rr) in reg["semillas"]:
                s = np.minimum(s, np.hypot(wx - sx, wz - sz) - rr)
            P[k] = s
        self.P = P
        self.region = np.argmin(P, axis=0)
        self.minimo = P.min(axis=0)

    # -------------------------------------------------------------- el relieve de cada tipo
    def _relieve(self, reg):
        X, Z, N = self.X, self.Z, self.N
        b, c = reg["alto"]
        t = reg["relieve"]
        sx, sz, sr = reg["semillas"][0]
        if t == "colinas":
            v = 0.5 + 0.5 * (0.62 * N["grande"] + 0.38 * N["medio"])
            return b + (c - b) * np.clip(v, 0, 1) ** 1.25 + 7 * N["fino"]
        if t == "brezal":
            v = 0.5 + 0.5 * (0.45 * N["grande"] + 0.55 * N["medio"])
            tors = np.clip((N["fino2"] - 0.72) * 9, 0, 1) * 12
            return b + (c - b) * np.clip(v, 0, 1) + tors
        if t == "valle":
            d = self.d_rio[reg["rio"]]
            v = np.clip((d - 200) / 1700, 0, 1) ** 1.4
            return b + (c - b) * v * (0.75 + 0.25 * N["medio"]) + 12 * N["fino"]
        if t == "lago":
            v = np.clip(0.5 + 0.5 * N["grande"], 0, 1) ** 1.6
            return b + (c - b) * v + 5 * N["fino"]
        if t == "meseta":
            v = 0.5 + 0.5 * (0.4 * N["grande"] + 0.6 * N["medio"])
            return b + (c - b) * np.clip(v, 0, 1) ** 1.2 + 10 * N["fino"]
        if t == "meseta_alta":
            v = 0.5 + 0.5 * (0.3 * N["grande"] + 0.7 * N["medio"])
            return b + (c - b) * np.clip(v, 0, 1) + 14 * N["fino"]
        if t == "otero":
            d = np.hypot(X - ARBOL[0], Z - ARBOL[1])
            a = np.arctan2(Z - ARBOL[1], X - ARBOL[0])
            domo = np.clip(1 - d / 2400, 0, 1) ** 0.9
            raices = np.maximum(0, np.cos(7 * (a + 0.25 * N["medio"]))) ** 6 * np.clip(1 - d / 2600, 0, 1) * 40
            return b + (c - b) * domo + raices + 5 * N["fino"]
        if t == "volcan":
            d = np.hypot(X - sx + 380 * N["medio"], Z - sz + 380 * self.R.fbm(108, 1500, 3))
            a = np.arctan2(Z - sz, X - sx)
            cono = b + (c - b) * np.clip(1 - d / 3300, 0, 1) ** 1.6
            surcos = np.maximum(0, np.sin(9 * a + 7 * N["medio"] + d / 900)) ** 3
            cono *= 1 - 0.05 * surcos * np.clip(d / 700, 0, 1) * (0.6 + 0.4 * N["fino"])
            crater = (c - 190) + 150 * np.clip(d / 420, 0, 1) ** 2
            h = np.where(d < 420, np.minimum(cono, crater), cono)
            return h + 18 * N["fino"]
        if t == "dunas":
            ondas = np.sin((X * 0.7 + Z * 0.71) / 170 + 5 * N["medio"])
            return b + (c - b) * np.clip(0.45 + 0.22 * ondas * (0.6 + 0.4 * N["grande"]) + 0.3 * N["grande"], 0, 1)
        if t == "puerto":
            # (parte 10o) la Ciudad Portuaria: colinas suaves (los acantilados de la costa y la ciudad los hace el juego)
            v = np.clip(0.5 + 0.5 * (0.6 * N["grande"] + 0.4 * N["medio"]), 0, 1)
            return b + (c - b) * v + 5 * N["fino"]
        if t == "tundra":
            v = np.clip(0.5 + 0.5 * N["grande"], 0, 1) ** 1.2
            return b + (c - b) * v + 8 * N["fino"]
        if t == "agujas":
            return b + 40 * np.clip(0.5 + 0.5 * N["medio"], 0, 1) + 6 * N["fino"]
        if t == "cienaga":
            v = 0.5 + 0.5 * (0.45 * N["medio"] + 0.55 * N["fino"])
            return b + (c - b) * np.clip(v, 0, 1)
        if t == "montanas":
            cr = 0.45 * N["cr_grande"] + 0.55 * N["cr_medio"]
            return b + (c - b) * np.clip(0.1 * (0.5 + 0.5 * N["grande"]) + 1.05 * cr ** 1.25, 0, 1)
        raise ValueError(t)

    # -------------------------------------------------------------- las alturas
    def _lineas_de_rio(self):
        """Cada rio, una linea con meandros; su distancia a todo el mapa y por donde va."""
        self.rios = []
        self.d_rio = {}
        for k, (nombre, pts, a0, a1, *mas) in enumerate(RIOS):
            q, t = meandros(pts, (a0, a1), 300 + k, **(mas[0] if mas else {}))
            self.rios.append(dict(nombre=nombre, q=q, t=t, ancho=a0 + (a1 - a0) * t))
            m = np.zeros((self.n, self.n), bool)
            ix = np.clip(((q[:, 0] + LADO / 2) / self.esc).astype(int), 0, self.n - 1)
            iz = np.clip(((q[:, 1] + LADO / 2) / self.esc).astype(int), 0, self.n - 1)
            # la linea entera (los puntos estan a menos de un pixel, casi siempre)
            m[iz, ix] = True
            self.d_rio[nombre] = (nd.distance_transform_edt(~m) * self.esc).astype(np.float32)

    def _alturas(self):
        self._lineas_de_rio()
        tau = 240.0
        n = self.n
        sb = np.zeros((n, n), np.float32)
        shb = np.zeros((n, n), np.float32)
        sa = np.zeros((n, n), np.float32)
        sha = np.zeros((n, n), np.float32)
        scol = np.zeros((n, n, 3), np.float32)
        sw = np.zeros((n, n), np.float32)
        playa = np.zeros((n, n), np.float32)
        arena = np.zeros((n, n), np.float32)
        self.bosque = np.zeros((n, n), np.float32)
        self.arboles_col = np.zeros((n, n, 3), np.float32)
        for k, reg in enumerate(REGIONES):
            w = np.exp(-(self.P[k] - self.minimo) / tau)
            w[w < 1e-4] = 0
            if not w.any():
                continue
            h = self._relieve(reg).astype(np.float32)
            if reg["relieve"] in ("meseta", "meseta_alta", "otero"):
                sa += w
                sha += w * h
            else:
                sb += w
                shb += w * h
            sw += w
            scol += w[..., None] * np.array(reg["color"], np.float32)
            playa += w * (1.0 if reg["costa"] in ("playa", "marisma") else 0.0)
            arena += w * (1.0 if reg["costa"] == "playa" else 0.0)
            self.bosque += w * reg["bosque"]
            self.arboles_col += w[..., None] * np.array(reg.get("arboles", reg["color"]), np.float32)
        bajo = shb / np.maximum(sb, 1e-6)
        alto = sha / np.maximum(sa, 1e-6)
        peso_alto = sa / np.maximum(sa + sb, 1e-6)
        # los cantiles de la meseta: lo bajo pasa a lo alto en muy poco (con algo de ruido en el borde)
        cantil = smooth(0.40, 0.60, peso_alto + 0.06 * self.N["fino"])
        h = np.where(sa > 0, bajo * (1 - cantil) + alto * cantil, bajo)
        h = np.where(sb > 0, h, alto)
        self.color = scol / np.maximum(sw, 1e-6)[..., None]
        self.playa = playa / np.maximum(sw, 1e-6)
        self.arena = arena / np.maximum(sw, 1e-6)
        self.bosque /= np.maximum(sw, 1e-6)
        self.arboles_col /= np.maximum(sw, 1e-6)[..., None]
        self.cantil = (cantil > 0.08) & (cantil < 0.92)
        # los Dientes del Mundo: suben hacia el norte
        d = smooth(DIENTES_Z + 1300, DIENTES_Z - 700, self.Z + 500 * self.R.fbm(14, 2600, 3))
        muralla = 1300 + 700 * self.R.crestas(206, 1600, 5) + 100 * self.N["medio"]
        h = h * (1 - d) + np.maximum(h, muralla) * d
        # las cimas se aplastan suave (sin mesetas) hacia 1.880: el arbol aureo (hasta ~2.020) queda por encima de todas
        alto = h > 1500
        h = np.where(alto, 1500 + 380 * np.tanh((h - 1500) / 380), h)
        # la costa: playas que bajan despacio o acantilados que caen de golpe
        s = self.sdf
        h_playa = MAR + 1 + (h - MAR - 1) * smooth(0, 700, s)
        h_acant = MAR - 2 + (h - MAR + 2) * np.clip(s / 60, 0, 1) ** 0.5
        h = np.where(s > 0, h_playa * self.playa + h_acant * (1 - self.playa), h)
        fondo = MAR - np.clip(4 + (-s) * 0.035, 0, 70)
        h = np.where(s > 0, h, np.minimum(h, fondo))
        # los lagos: la distancia a su orilla (en bloques, + dentro), el fondo y las orillas que suben suave
        self.lago = np.zeros((n, n), bool)
        self.helado = np.zeros((n, n), bool)
        self.lagos_nivel = {}
        self.lagos_sd = []                 # la distancia a la orilla de cada lago (en bloques, + dentro)
        self.nivel_agua = np.full((n, n), -1e9, np.float32)
        for k, lg in enumerate(LAGOS):
            if "contorno" in lg:
                pts = suavizar(lg["contorno"], cerrada=True, pasos=10)
                im = Image.new("L", (n, n), 0)
                ImageDraw.Draw(im).polygon([self.px(x, z) for x, z in pts], fill=255)
                m = np.asarray(im) > 127
                sd = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) * self.esc
                sd = sd + 260 * self.R.fbm(310 + k, 1400, 3)
            else:
                lx, lz, rx, rz, giro = lg["elipse"]
                a = math.radians(giro)
                dx, dz = self.X - lx, self.Z - lz
                u = (dx * math.cos(a) + dz * math.sin(a)) / rx
                v = (-dx * math.sin(a) + dz * math.cos(a)) / rz
                r = np.sqrt(u * u + v * v) + 0.18 * self.R.fbm(310 + k, max(rx, rz) * 0.9, 3)
                sd = (1 - r) * min(rx, rz)
            dentro = sd > 0
            self.lagos_sd.append(sd.astype(np.float32))
            nivel = lg.get("nivel") or float(np.percentile(h[(sd < 0) & (sd > -160)], 15)) - 1
            self.lagos_nivel[lg["nombre"]] = nivel
            fondo = nivel - 4 - np.clip(sd * 0.05, 0, 45)
            orilla = nivel + 1 + (np.clip(-sd, 0, None) / 350) ** 2 * 420
            h = np.where(dentro, np.minimum(h, fondo), np.minimum(h, orilla))
            h = np.where(~dentro & (sd > -60), np.maximum(h, nivel + 1), h)
            self.nivel_agua = np.where(dentro, nivel, self.nivel_agua)
            self.lago |= dentro
            if lg.get("helado"):
                self.helado |= dentro
        for (ix, iz, ir) in ISLAS:
            d = np.hypot(self.X - ix, self.Z - iz) / (ir * (1 + 0.35 * self.N["fino"]))
            isla = d < 1
            h = np.where(isla, np.maximum(h, 74 + 26 * np.clip(1 - d, 0, 1) ** 0.6 + 6 * self.N["fino"]), h)
            self.lago &= ~isla
        # el farallon de la prision
        d = np.hypot(self.X - PRISION[0], self.Z - PRISION[1])
        h = np.where(d < 160, np.maximum(h, 150 - 30 * (d / 160) ** 4), h)
        # los rios: el agua baja sola (nunca sube): su nivel es el minimo de lo que ha pasado
        self.rio = np.zeros((n, n), bool)
        self.nivel_rio = np.full((n, n), -1e9, np.float32)
        self.cascadas = []
        for rio in self.rios:
            q, anchos = rio["q"], rio["ancho"]
            ix = np.clip(((q[:, 0] + LADO / 2) / self.esc).astype(int), 0, n - 1)
            iz = np.clip(((q[:, 1] + LADO / 2) / self.esc).astype(int), 0, n - 1)
            suelo = nd.minimum_filter(h, size=3)[iz, ix]
            en_lago = self.nivel_agua[iz, ix]
            suelo = np.where(en_lago > -1e8, en_lago + 2, suelo)
            nivel = np.minimum.accumulate(suelo - 2)
            nivel = np.maximum(nivel, MAR)
            rio["nivel"] = nivel
            # las cascadas: donde baja mucho en poco
            caida = nivel[:-6] - nivel[6:]
            i = 0
            while i < len(caida):
                if caida[i] > 18:
                    j = i
                    while j < len(caida) and caida[j] > 4:
                        j += 1
                    self.cascadas.append((rio["nombre"], q[min(i + 3, len(q) - 1)], float(nivel[i] - nivel[min(j + 6, len(nivel) - 1)])))
                    i = j + 6
                else:
                    i += 1
            # tallar el cauce y las orillas
            m = np.zeros((n, n), np.int32) - 1
            m[iz, ix] = np.arange(len(q))
            dist, (jz, jx) = nd.distance_transform_edt(m < 0, return_indices=True)
            dist = dist * self.esc
            idx = m[jz, jx]
            L = nivel[idx]
            w = anchos[idx]
            cauce = dist < w / 2
            hondo = L - 2 - 6 * np.clip(1 - (2 * dist / np.maximum(w, 1)) ** 2, 0, 1)
            orilla = L + 1 + np.clip(dist - w / 2, 0, None) * 0.3
            f = smooth(w / 2 + 1300, w / 2 + 120, dist)
            h = h * (1 - f) + np.minimum(h, orilla) * f
            if self.cauces:
                h = np.where(cauce, np.minimum(h, hondo), h)
            self.rio |= cauce
            self.nivel_rio = np.where(cauce, np.maximum(self.nivel_rio, L), self.nivel_rio)
        # las subidas a la meseta: rampas de pendiente pareja
        for (nombre, a, b, ancho) in SUBIDAS:
            ax, az = a
            bx, bz = b
            vx, vz = bx - ax, bz - az
            L2 = vx * vx + vz * vz
            t = np.clip(((self.X - ax) * vx + (self.Z - az) * vz) / L2, 0, 1)
            d = np.hypot(self.X - (ax + t * vx), self.Z - (az + t * vz))
            i0 = self._en(ax, az)
            i1 = self._en(bx, bz)
            h0, h1 = h[i0], h[i1]
            rampa = h0 + (h1 - h0) * t
            f = smooth(ancho * 1.6, ancho * 0.5, d) * ((t > 0) & (t < 1) | (d < ancho))
            h = h * (1 - f) + rampa * f
        # las agujas de Cefiro (tambien en el mar, frente a la costa)
        reg = next(r for r in REGIONES if r["id"] == "cefiro")
        sx, sz, sr = reg["semillas"][0]
        rng = np.random.default_rng(170)
        self.agujas = []
        for _ in range(34):
            a, dd = rng.uniform(0, 2 * math.pi), rng.uniform(0, 1) ** 0.6 * (sr + 900)
            px, pz = sx + math.cos(a) * dd, sz + math.sin(a) * dd
            radio, alto = rng.uniform(50, 170), rng.uniform(220, 700)
            d = np.hypot(self.X - px, self.Z - pz)
            torre = alto * np.clip(1 - d / radio, 0, 1) ** 0.55
            h = np.maximum(h, np.where(d < radio, torre, -1e9))
            self.agujas.append((px, pz, radio, alto))
        self.altura = h
        self.mar = ~self.tierra & (h < MAR)
        self.charcas = self.tierra & (h < MAR) & ~self.lago & ~self.rio
        self.agua = self.mar | self.lago | self.rio | self.charcas
        # la superficie: el suelo o, donde hay agua, el agua (para las vistas)
        sup = np.where(self.mar | self.charcas, float(MAR), h)
        sup = np.where(self.lago, np.maximum(self.nivel_agua, h), sup)
        self.superficie = np.where(self.rio, np.maximum(self.nivel_rio, h), sup).astype(np.float32)
        # la lava
        self.lava = np.zeros((n, n), bool)
        sx, sz, _ = next(r for r in REGIONES if r["id"] == "fragua")["semillas"][0]
        self.lava |= np.hypot(self.X - sx, self.Z - sz) < 300 + 40 * self.N["fino"]
        self.lavas = []                    # los rios de lava: (puntos, ancho en cada punto)
        for k, pts in enumerate(LAVA):
            q, t = meandros(pts, (60, 20), 900 + k)
            self.lavas.append((q, 60 + (20 - 60) * t))
            mm = np.zeros((n, n), bool)
            ix = np.clip(((q[:, 0] + LADO / 2) / self.esc).astype(int), 0, n - 1)
            iz = np.clip(((q[:, 1] + LADO / 2) / self.esc).astype(int), 0, n - 1)
            mm[iz, ix] = True
            self.lava |= nd.distance_transform_edt(~mm) * self.esc < 32

    def _en(self, x, z):
        i = int(np.clip((z + LADO / 2) / self.esc, 0, self.n - 1))
        j = int(np.clip((x + LADO / 2) / self.esc, 0, self.n - 1))
        return (i, j)

    def areas(self):
        """Lo que mide cada region en tierra (km2)."""
        out = {}
        tierra = self.tierra & ~self.dientes & ~self.lago
        for k, reg in enumerate(REGIONES):
            out[reg["id"]] = float(((self.region == k) & tierra).sum() * self.esc * self.esc / 1e6)
        return out


# ------------------------------------------------------------------ el dibujo

TINTA = (52, 38, 28)
PAPEL = np.array([228, 214, 180], np.float32)
AGUA_TINTA = (44, 78, 92)
CAMINO = (112, 60, 30)
MORADO = (88, 48, 120)

# las cascadas con nombre: la detectada mas cerca de cada punto
CASCADAS = [("Cascada de Orvanne", (-4600, -2200)), ("Salto del Lamento", (1900, 2200))]
# donde va el nombre de cada region (en bloques) y en cuantas lineas
ETIQUETAS = {"prados": (-5600, 5300), "hondaraiz": (-500, 10450), "ecos": (-5900, 3350), "aurelia": (-7400, 650),
             "sauceluto": (-8700, -5000), "cefiro": (-10100, 4800), "altiplano": (-2700, -2150), "corazon": (1500, -650),
             "lithar": (-4150, -4450), "fragua": (-6000, -9150), "yermo": (-9350, -9500), "ferrogris": (-1600, -7300),
             "cumbres": (3600, -8350), "escarcha": (8100, -9900), "paramo": (7000, 1500), "puerto": (8400, -3500),
             "vael": (3950, -2050), "cienaga": (7600, 7150), "brezales": (2300, 6050)}
PARTIR = {"lithar": ("Bosque Petrificado", "de Lithar"), "brezales": ("Brezales", "de los Túmulos"),
          "hondaraiz": ("Bosque de", "Hondaraíz"), "sauceluto": ("Riberas de", "Sauceluto"), "corazon": ("Corazón", "Áureo"),
          "cefiro": ("Agujas", "de Céfiro"), "ecos": ("Valle de", "los Ecos"), "puerto": ("Ciudad", "Portuaria"),
          "fragua": ("Monte", "Fragua"), "yermo": ("Yermo", "de Arena"), "vael": ("Penumbra", "de Vael"),
          "ferrogris": ("Montes de", "Ferrogrís"), "escarcha": ("Campos de", "Escarcha"), "paramo": ("Páramo", "Carmesí"),
          "cienaga": ("Ciénaga", "de Morvos"), "prados": ("Prados", "de Velmora"), "cumbres": ("Cumbres", "de Nevermar"),
          "altiplano": ("Altiplano", "de Orvanne")}
# los nombres de los rios: (x, z, giro)
ETQ_RIOS = {"Río Áureo": (-2350, -3200, 52), "Río Sauceluto": (-9400, -6900, 80), "Río Hondo": (-3900, 5200, -82),
            "Río de Hiel": (10250, -5050, -35), "Río de Morvos": (7800, -1500, -75), "Río Lamento": (2900, 3300, -75),
            "Río Helado": (6100, -7350, -48)}


def _fuente(nombre, tam):
    return ImageFont.truetype(os.path.join(AQUI, "fuentes", nombre), int(tam))


def _sc(t):
    return _fuente("IMFeENsc28P.ttf", t)


def _it(t):
    return _fuente("IMFeENit28P.ttf", t)


def _texto(dib, xy, texto, fuente, color, halo=(230, 218, 186), ancho_halo=3, ancla="mm", espacio=0.0, alfa=255):
    if espacio:
        # letras separadas (los nombres de las regiones)
        anchos = [dib.textlength(ch, font=fuente) for ch in texto]
        total = sum(anchos) + espacio * (len(texto) - 1)
        x = xy[0] - total / 2
        for ch, a in zip(texto, anchos):
            if ch != " ":
                dib.text((x + a / 2, xy[1]), ch, font=fuente, fill=color + (alfa,), anchor="mm",
                         stroke_width=ancho_halo, stroke_fill=halo + (int(alfa * 0.8),))
            x += a + espacio
        return total
    dib.text(xy, texto, font=fuente, fill=color + (alfa,), anchor=ancla, stroke_width=ancho_halo,
             stroke_fill=halo + (int(alfa * 0.8),))
    return dib.textlength(texto, font=fuente)


def _texto_girado(capa, xy, texto, fuente, color, giro, halo=(230, 218, 186), ancho_halo=3):
    dd = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(dd.textlength(texto, font=fuente)) + 4 * ancho_halo + 8
    hgt = int(fuente.size * 1.6) + 4 * ancho_halo
    im = Image.new("RGBA", (w, hgt), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((w / 2, hgt / 2), texto, font=fuente, fill=color + (255,), anchor="mm",
                            stroke_width=ancho_halo, stroke_fill=halo + (210,))
    im = im.rotate(giro, resample=Image.BICUBIC, expand=True)
    capa.alpha_composite(im, (int(xy[0] - im.width / 2), int(xy[1] - im.height / 2)))


def _sombreado(h, esc):
    """La luz de cada sitio (1 en lo llano) con el sol del noroeste; el relieve pequeno, exagerado."""
    det = h - nd.gaussian_filter(h, 10)
    hs = h + 2.0 * det
    gz, gx = np.gradient(hs, esc)
    e = 1.6
    nx, nz, ny = -gx * e, -gz * e, np.ones_like(h)
    L = np.array([-0.62, -0.62, 0.48])
    L /= np.linalg.norm(L)
    nn = np.sqrt(nx * nx + nz * nz + ny * ny)
    return (nx * L[0] + nz * L[1] + ny * L[2]) / nn / L[2]


def _sombras(h, esc, elev=32.0):
    """Las sombras que echan las montanas, las torres y los cantiles (sol del noroeste): 0 sin sombra, 1 en sombra."""
    n = h.shape[0]
    paso = esc * math.sqrt(2) * math.tan(math.radians(elev))
    exceso = np.zeros_like(h)
    rango = int((h.max() - h.min()) / paso) + 2
    for k in range(1, min(rango, 400)):
        sub = h[:n - k, :n - k] - k * paso     # lo que hay k pasos hacia el sol, bajado a la altura del rayo
        ex = sub - h[k:, k:]
        np.maximum(exceso[k:, k:], ex, out=exceso[k:, k:])
    return np.clip(exceso / 40, 0, 1)


def _arbol_aureo(capa, cx, cy, e):
    """El arbol aureo: raices, un tronco grueso y retorcido, ramas y una copa en cupula de oro que brilla."""
    alto = 130 * e                     # el tronco
    ccx, ccy = cx, cy - alto - 55 * e  # el centro de la copa
    rx, ry = 185 * e, 98 * e           # sus radios
    glow = Image.new("RGBA", capa.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for k in range(26, 0, -1):
        r = k / 26
        gd.ellipse([ccx - rx * (0.6 + 1.1 * r), ccy - ry * (0.6 + 1.2 * r), ccx + rx * (0.6 + 1.1 * r), ccy + ry * (0.6 + 1.2 * r)],
                   fill=(255, 222, 130, int(6 + 120 * (1 - r) ** 2)))
    glow = glow.filter(ImageFilter.GaussianBlur(22 * e))
    capa.alpha_composite(glow)
    dib = ImageDraw.Draw(capa, "RGBA")
    rng = np.random.default_rng(11)
    t_o, t_m, t_c = (96, 60, 20), (164, 112, 38), (226, 180, 88)
    # las raices
    for k in range(16):
        lado = -1 if k % 2 else 1
        a = (rng.uniform(0.02, 0.42) if lado > 0 else rng.uniform(0.58, 0.98)) * math.pi
        largo = rng.uniform(70, 150) * e
        pts = [(cx + lado * rng.uniform(6, 22) * e, cy - 6 * e)]
        for i in range(1, 10):
            t = i / 9
            pts.append((cx + lado * 18 * e * (1 - t) + math.cos(a) * largo * t + math.sin(t * 4 + k) * 5 * e,
                        cy + math.sin(a) * largo * t * 0.36))
        for i in range(9):
            w = max(1, int((17 - 15 * i / 9) * e))
            dib.line([pts[i], pts[i + 1]], fill=t_o + (255,), width=w + int(2.5 * e))
        for i in range(9):
            w = max(1, int((17 - 15 * i / 9) * e))
            dib.line([pts[i], pts[i + 1]], fill=t_m + (255,), width=w)
    # el tronco: ancho abajo, se estrecha y se abre arriba en las ramas
    pts_i = [(cx - (30 - 14 * (t ** 0.7)) * e + math.sin(t * 6) * 3 * e, cy - t * alto) for t in np.linspace(0, 1, 20)]
    pts_d = [(cx + (30 - 14 * (t ** 0.7)) * e + math.sin(t * 6 + 1) * 3 * e, cy - t * alto) for t in np.linspace(0, 1, 20)]
    dib.polygon(pts_i + pts_d[::-1], fill=t_o + (255,))
    pts_i2 = [(x + 3 * e, y) for x, y in pts_i]
    pts_d2 = [(x - 8 * e, y) for x, y in pts_d]
    dib.polygon(pts_i2 + pts_d2[::-1], fill=t_m + (255,))
    for i in range(22):           # las hebras retorcidas
        t = i / 22
        y = cy - t * alto
        w = (26 - 13 * t) * e
        dib.line([(cx - w, y + 5 * e), (cx + w * 0.55, y - 9 * e)], fill=t_c + (150,), width=max(1, int(2.6 * e)))
    # las ramas
    puntas = []

    def rama(x, y, ang, largo, grueso, nivel):
        x2, y2 = x + math.cos(ang) * largo, y + math.sin(ang) * largo
        dib.line([(x, y), (x2, y2)], fill=t_o + (255,), width=max(1, int(grueso + 1.6 * e)))
        dib.line([(x, y), (x2, y2)], fill=t_m + (255,), width=max(1, int(grueso)))
        if nivel == 0:
            puntas.append((x2, y2))
            return
        for i in range(2):
            signo = 1 if i % 2 == 0 else -1
            rama(x2, y2, ang + signo * rng.uniform(0.3, 0.6), largo * rng.uniform(0.66, 0.78), grueso * 0.64, nivel - 1)

    for a in (-2.55, -2.15, -1.8, -1.57, -1.34, -0.99, -0.59):
        rama(cx, cy - alto + 8 * e, a, rng.uniform(58, 74) * e, 13 * e, 4)
    # la copa: masas de hojas en una cupula (las de abajo y a la derecha, en sombra; arriba a la izquierda, la luz)
    def masa(nn, rmin, rmax, color, sube=0.0, luz=False):
        for _ in range(nn):
            while True:
                u, v = rng.uniform(-1, 1), rng.uniform(-1, 0.75)
                if u * u + v * v < 1:
                    break
            x = ccx + u * rx * 0.9
            y = ccy + v * ry * 0.9 - sube * e
            r = rng.uniform(rmin, rmax) * e
            if luz:
                x -= r * 0.25
                y -= r * 0.35
            f = 1 + 0.12 * v - 0.08 * u      # abajo a la derecha, mas oscuro
            col = tuple(int(np.clip(c / f, 0, 255)) for c in color)
            dib.ellipse([x - r, y - r * 0.85, x + r, y + r * 0.85], fill=col + (245,))
    masa(70, 26, 44, (132, 88, 24))
    masa(150, 18, 32, (196, 142, 44), sube=4)
    masa(160, 10, 20, (232, 182, 70), sube=8, luz=True)
    masa(120, 4, 9, (252, 226, 140), sube=12, luz=True)
    for k in range(26):                    # lobulos en el borde: la copa no es un huevo
        a = math.pi * (1.0 + k / 25)
        x = ccx + math.cos(a) * rx * 0.97
        y = ccy + math.sin(a) * ry * 0.92
        r = rng.uniform(14, 24) * e
        dib.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=(214, 160, 52, 245))
        dib.ellipse([x - r * 0.7 - 4 * e, y - r * 0.7 - 4 * e, x + r * 0.3, y + r * 0.1], fill=(244, 210, 110, 230))
    for (px, py) in puntas[::3]:          # alguna punta de rama asoma por debajo
        if py > ccy + ry * 0.3:
            r = 6 * e
            dib.ellipse([px - r, py - r, px + r, py + r], fill=(206, 154, 50, 235))
    for _ in range(90):                    # hojas que caen
        x = ccx + rng.normal(0, 0.7) * rx
        y = ccy + rng.uniform(0.6, 2.2) * ry
        r = rng.uniform(1.6, 3.2) * e
        dib.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(240, 200, 90, 220))


def dibujar(c, salida, ancho_final=None, escala=1, rejilla=False):
    n = c.n
    esc = c.esc
    h = c.altura
    N = c.N
    tierra = ~c.agua
    # ----------------------------------------------------------------- el color del suelo
    col = c.color * 0.78 + np.array([140, 132, 112]) * 0.22
    col = col * (0.93 + 0.14 * np.clip(0.5 + 0.5 * c.R.fbm(540, 420, 3), 0, 1))[..., None]
    pend = np.hypot(*np.gradient(h, esc))
    roca = smooth(0.5, 1.2, pend)[..., None]
    col = col * (1 - roca) + np.array([132, 126, 118]) * roca
    nieve = smooth(1000, 1250, h + 150 * N["fino"])[..., None] * (1 - 0.35 * roca)
    col = col * (1 - nieve) + np.array([238, 240, 244]) * nieve
    bosque = np.clip(c.bosque * 1.15 + 0.35 * N["fino2"] - 0.1, 0, 1) * tierra * (1 - nieve[..., 0])
    col = col * (1 - 0.3 * bosque[..., None]) + c.arboles_col * 0.3 * bosque[..., None]
    arena = (c.arena > 0.5) & (h < MAR + 5) & (c.sdf > 0) & (c.sdf < 500)
    col = np.where(arena[..., None], np.array([214, 198, 154]), col)
    # la luz
    s = _sombreado(h, esc)
    sombra = _sombras(h, esc)
    luz = np.clip(0.66 + 0.4 * s, 0.4, 1.25) * (1 - 0.28 * sombra)
    ao = np.clip((nd.gaussian_filter(h, 6) - h) / 160, 0, 0.16)
    rgb = col * (luz * (1 - ao))[..., None]
    rgb = np.where(c.dientes[..., None], rgb * np.array([0.82, 0.84, 0.9]), rgb)
    # ----------------------------------------------------------------- el agua
    d_costa = nd.distance_transform_edt(c.agua) * esc
    hondo = np.clip(d_costa / 1200, 0, 1)[..., None] ** 0.7
    agua_c = np.array([128, 162, 166]) * (1 - hondo) + np.array([76, 108, 124]) * hondo
    agua_c = agua_c * (0.96 + 0.04 * N["fino2"][..., None]) * (1 - 0.18 * sombra[..., None])
    rgb = np.where(c.agua[..., None], agua_c, rgb)
    rgb = np.where(c.helado[..., None], np.array([214, 228, 234]) * (0.95 + 0.05 * N["fino"][..., None]), rgb)
    lava = np.array([222, 92, 30]) * (0.8 + 0.4 * np.clip(0.5 + 0.5 * N["fino2"], 0, 1))[..., None]
    rgb = np.where(c.lava[..., None], lava, rgb)
    d_px = nd.distance_transform_edt(c.agua & ~c.rio)
    olas = np.zeros((n, n), np.float32)
    for k, a in ((3.0, 0.5), (7.0, 0.32), (12.0, 0.2), (19.0, 0.11)):
        olas = np.maximum(olas, a * np.clip(1 - np.abs(d_px - k) / 0.8, 0, 1))
    olas *= (c.mar | c.lago) & ~c.helado
    rgb = rgb * (1 - olas[..., None]) + np.array(AGUA_TINTA) * olas[..., None]
    orilla = c.agua & ~nd.binary_erosion(c.agua)
    orilla = np.clip(nd.gaussian_filter(orilla.astype(np.float32), 0.7) * 1.5, 0, 0.85)
    rgb = rgb * (1 - orilla[..., None]) + np.array(TINTA) * orilla[..., None]
    papel = 0.94 + 0.04 * N["grande"][..., None] + 0.025 * c.R.fbm(520, 160, 3)[..., None]
    rgb = rgb * papel * (PAPEL / 228.0)
    base = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")
    c.base_rgb = rgb / (papel * (PAPEL / 228.0))      # sin el papel: los colores del suelo con su luz
    c.bosque_dib = bosque

    # ----------------------------------------------------------------- lo de encima, al doble (y luego se reduce)
    # con escala K > 1 el fondo se agranda (el diseno es de 10 bloques por pixel a 2400) y lo de encima —nombres, rios,
    # caminos, arboles, simbolos— se dibuja ya a ese tamano: sale nitido; los tamanos de todo, por K
    K = max(1, int(escala))
    nK = n * K
    if K > 1:
        base = base.resize((nK, nK), Image.LANCZOS)
    S = 2
    SK = S * K
    capa = Image.new("RGBA", (nK * S, nK * S), (0, 0, 0, 0))
    dib = ImageDraw.Draw(capa, "RGBA")

    def P(x, z):
        return c.px(x, z, SK)

    # la rejilla de las coordenadas (cada 2.000 bloques), muy suave: para buscar sitios
    if rejilla:
        for v in range(-10000, 10001, 2000):
            a = (v + LADO / 2) / esc * SK
            fuerte = v % 4000 == 0
            col = TINTA + (46 if fuerte else 26,)
            for k in range(0, nK * S, int(14 * SK)):
                dib.line([(a, k), (a, k + 7 * SK)], fill=col, width=max(1, int(1.1 * SK)))
                dib.line([(k, a), (k + 7 * SK, a)], fill=col, width=max(1, int(1.1 * SK)))
    # las fronteras de las regiones: puntitos
    reg = np.where(c.tierra & ~c.dientes, c.region, -1)
    fr = (reg != np.roll(reg, 1, 0)) | (reg != np.roll(reg, 1, 1))
    fr &= (reg >= 0) & (np.roll(reg, 1, 0) >= 0) & (np.roll(reg, 1, 1) >= 0) & ~c.agua
    ys, xs = np.nonzero(fr)
    rp = 1.7 * K
    for y, x in zip(ys, xs):
        if (x // 3 + y // 3) % 3 == 0:
            dib.ellipse([x * SK - rp, y * SK - rp, x * SK + rp, y * SK + rp], fill=(112, 36, 30, 165))
    # los arboles de los bosques
    rng = np.random.default_rng(5)
    paso = 7
    for gy in range(0, n, paso):
        for gx in range(0, n, paso):
            y = gy + int(rng.integers(0, paso))
            x = gx + int(rng.integers(0, paso))
            if y >= n or x >= n:
                continue
            b = bosque[y, x]
            if b <= 0.05 or rng.random() > b * 0.9 or c.agua[y, x] or roca[y, x, 0] > 0.6:
                continue
            ac = c.arboles_col[y, x] * (0.82 + 0.25 * rng.random()) * (1 - 0.25 * sombra[y, x])
            r = (2.4 + 1.5 * rng.random()) * SK
            X0, Y0 = x * SK, y * SK
            dib.ellipse([X0 - r + 1.6 * SK, Y0 - r + 1.6 * SK, X0 + r + 1.6 * SK, Y0 + r + 1.6 * SK], fill=(28, 24, 18, 80))
            dib.ellipse([X0 - r, Y0 - r, X0 + r, Y0 + r], fill=tuple(int(v) for v in np.clip(ac, 0, 255)) + (235,))
            cl = np.clip(ac * 1.3 + 22, 0, 255)
            dib.ellipse([X0 - r * 0.6, Y0 - r * 0.65, X0 - r * 0.05, Y0 - r * 0.1], fill=tuple(int(v) for v in cl) + (190,))
    # los rios: tinta por fuera, agua por dentro
    for rio in c.rios:
        pts = [P(x, z) for x, z in rio["q"]]
        anchos = [max(2.4 * SK, a / esc * SK * 1.15) for a in rio["ancho"]]
        for i in range(len(pts) - 1):
            dib.line([pts[i], pts[i + 1]], fill=AGUA_TINTA + (255,), width=int(anchos[i] + 2 * SK))
        for i in range(len(pts) - 1):
            dib.line([pts[i], pts[i + 1]], fill=(140, 172, 170, 255), width=max(1, int(anchos[i] - 1.2 * SK)))
    # los caminos: rayas
    for camino in CAMINOS:
        q = suavizar(camino, pasos=20)
        pts = [P(x, z) for x, z in q]
        acum = 0.0
        for p0, p1 in zip(pts[:-1], pts[1:]):
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            if (acum // (10 * SK)) % 2 == 0:
                dib.line([p0, p1], fill=(236, 222, 190, 210), width=int(5.6 * SK))
                dib.line([p0, p1], fill=CAMINO + (250,), width=int(3.4 * SK))
            acum += L
    # las subidas a la meseta: peldanos
    for (nombre, a, b, ancho) in SUBIDAS:
        pa, pb = P(*a), P(*b)
        vx, vy = pb[0] - pa[0], pb[1] - pa[1]
        L = math.hypot(vx, vy)
        nx, ny = -vy / L * 8 * SK, vx / L * 8 * SK
        for k in range(8):
            t = (k + 0.5) / 8
            x, y = pa[0] + vx * t, pa[1] + vy * t
            dib.line([(x - nx, y - ny), (x + nx, y + ny)], fill=(236, 222, 190, 220), width=int(4.4 * SK))
            dib.line([(x - nx, y - ny), (x + nx, y + ny)], fill=TINTA + (240,), width=int(2.2 * SK))
    # las Simas de Umbria: raya morada
    pts = [P(x, z) for x, z in suavizar(SIMAS["contorno"], cerrada=True, pasos=14)]
    pts.append(pts[0])
    acum = 0.0
    for p0, p1 in zip(pts[:-1], pts[1:]):
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if (acum // (14 * SK)) % 2 == 0:
            dib.line([p0, p1], fill=(236, 222, 200, 150), width=int(5.6 * SK))
            dib.line([p0, p1], fill=MORADO + (235,), width=int(3.4 * SK))
        acum += L
    # los pozos de las simas (bajan de la superficie a las cuevas): un agujero negro con su anillo morado
    if K > 1:
        for (x, z, radio) in SIMAS["pozos"]:
            X0, Y0 = P(x, z)
            r = max(radio / esc * SK, 6 * SK)
            dib.ellipse([X0 - r - 2.4 * SK, Y0 - r - 2.4 * SK, X0 + r + 2.4 * SK, Y0 + r + 2.4 * SK], fill=MORADO + (235,))
            dib.ellipse([X0 - r, Y0 - r, X0 + r, Y0 + r], fill=(14, 10, 18, 255))
    # la Grieta de Nevermar: una raya negra que se estrecha en las puntas, con el borde claro (la nieve)
    q = suavizar(GRIETA["eje"], pasos=24)
    largo = sum(math.hypot(q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]) for i in range(len(q) - 1))
    acum = 0.0
    for i in range(len(q) - 1):
        t = (acum + 0.5 * math.hypot(q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1])) / largo
        acum += math.hypot(q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1])
        an = 100 * min(1.0, t / 0.16, (1 - t) / 0.16) ** 0.7
        w = max(1.5 * SK, an / esc * SK * 1.5)
        dib.line([P(*q[i]), P(*q[i + 1])], fill=(236, 240, 246, 255), width=int(w + 3.2 * SK))
    for i in range(len(q) - 1):
        t = (i + 0.5) / (len(q) - 1)
        an = 100 * min(1.0, t / 0.16, (1 - t) / 0.16) ** 0.7
        w = max(1.0 * SK, an / esc * SK * 1.5)
        dib.line([P(*q[i]), P(*q[i + 1])], fill=(18, 20, 28, 255), width=int(w))
    # el pantano de sangre (parte 10j): una mancha roja oscura con el borde desigual
    cx_, cz_ = PANTANO_SANGRE["centro"]
    ra_, rb_ = PANTANO_SANGRE["radios"]
    g_ = math.radians(PANTANO_SANGRE["giro"])
    borde_ = []
    for k in range(96):
        a = 2 * math.pi * k / 96
        rr = 1 + 0.16 * math.sin(3 * a + 1.1) + 0.09 * math.sin(5 * a + 2.3)
        u, v = ra_ * rr * math.cos(a), rb_ * rr * math.sin(a)
        borde_.append(P(cx_ + u * math.cos(g_) - v * math.sin(g_), cz_ + u * math.sin(g_) + v * math.cos(g_)))
    dib.polygon(borde_, fill=(120, 16, 14, 235), outline=(60, 8, 8, 255))
    # la Herida del Paramo (parte 10j): igual, con el borde rojo
    q = suavizar(GRIETA_PARAMO["eje"], pasos=24)
    for i in range(len(q) - 1):
        t = (i + 0.5) / (len(q) - 1)
        an = 70 * min(1.0, t / 0.14, (1 - t) / 0.14) ** 0.7
        w = max(1.2 * SK, an / esc * SK * 1.5)
        dib.line([P(*q[i]), P(*q[i + 1])], fill=(176, 60, 46, 255), width=int(w + 3.0 * SK))
    for i in range(len(q) - 1):
        t = (i + 0.5) / (len(q) - 1)
        an = 70 * min(1.0, t / 0.14, (1 - t) / 0.14) ** 0.7
        w = max(1.0 * SK, an / esc * SK * 1.5)
        dib.line([P(*q[i]), P(*q[i + 1])], fill=(22, 12, 12, 255), width=int(w))
    # las cascadas (las que caen de verdad: mas de 30 bloques)
    for (nombre, (x, z), caida) in c.cascadas:
        if caida < 30:
            continue
        X0, Y0 = P(x, z)
        r = (8 + min(8, caida / 50)) * SK
        dib.ellipse([X0 - r, Y0 - r, X0 + r, Y0 + r], fill=(240, 246, 246, 240), outline=AGUA_TINTA + (255,), width=int(2 * SK))
        for k in (-1, 0, 1):
            dib.line([(X0 + k * r * 0.42, Y0 - r * 0.55), (X0 + k * r * 0.42, Y0 + r * 0.55)], fill=AGUA_TINTA + (255,),
                     width=int(1.7 * SK))
    # la prision: una torre en su farallon, con el puente a la costa
    X0, Y0 = P(*PRISION)
    e = SK
    pc = P(PRISION[0] + 430, PRISION[1] - 330)
    dib.line([(X0, Y0), pc], fill=TINTA + (255,), width=int(4 * e))
    dib.line([(X0, Y0), pc], fill=(150, 140, 128, 255), width=int(2 * e))
    dib.rectangle([X0 - 10 * e, Y0 - 34 * e, X0 + 10 * e, Y0 + 6 * e], fill=(80, 72, 68, 255), outline=TINTA + (255,),
                  width=int(2 * e))
    for k in range(3):
        dib.rectangle([X0 - 10 * e + k * 8 * e, Y0 - 41 * e, X0 - 6 * e + k * 8 * e, Y0 - 34 * e], fill=(80, 72, 68, 255),
                      outline=TINTA + (255,), width=int(1 * e))
    dib.rectangle([X0 - 2.5 * e, Y0 - 24 * e, X0 + 2.5 * e, Y0 - 14 * e], fill=(240, 196, 92, 255))
    # el arbol aureo
    ax, ay = P(*ARBOL)
    _arbol_aureo(capa, ax, ay, 1.0 * SK)
    dib = ImageDraw.Draw(capa, "RGBA")
    # ----------------------------------------------------------------- los nombres
    areas = c.areas()
    for reg in REGIONES:
        a = areas[reg["id"]]
        tam = float(np.clip(14 + math.sqrt(a) * 4.4, 28, 60)) * SK
        X0, Y0 = P(*ETIQUETAS[reg["id"]])
        lineas = PARTIR.get(reg["id"], (reg["nombre"],))
        blanco = reg["id"] in ("cumbres", "aurelia")
        color = (244, 244, 240) if blanco else TINTA
        halo = (58, 66, 80) if blanco else (234, 222, 192)
        for i, linea in enumerate(lineas):
            yy = Y0 + (i - (len(lineas) - 1) / 2) * tam * 1.02
            _texto(dib, (X0, yy), linea.upper(), _sc(tam), color, halo=halo, ancho_halo=int(3.4 * SK), espacio=tam * 0.12)
    for nombre, (x, z, giro) in ETQ_RIOS.items():
        _texto_girado(capa, P(x, z), nombre, _it(30 * SK), AGUA_TINTA, giro, halo=(222, 228, 214), ancho_halo=int(2.6 * SK))
    dib = ImageDraw.Draw(capa, "RGBA")
    for lg in LAGOS:
        if lg["nombre"] == "Lago de Aurelia":
            continue
        _texto(dib, P(*lg["etiqueta"]), lg["nombre"], _it(28 * SK), AGUA_TINTA, halo=(222, 228, 214), ancho_halo=int(2.6 * SK))
    _texto(dib, P(ARBOL[0], ARBOL[1] - 3450), "EL  ÁRBOL  ÁUREO", _sc(46 * SK), (116, 72, 6), halo=(252, 238, 200),
           ancho_halo=int(4 * SK), espacio=4 * SK)
    X0, Y0 = P(*PRISION)
    _texto(dib, (X0 + 4 * SK, Y0 + 36 * SK), "Prisión de Cárcava", _it(31 * SK), TINTA, ancho_halo=int(3 * SK))
    _texto(dib, (X0 + 4 * SK, Y0 + 66 * SK), "(aquí empiezas)", _it(27 * SK), TINTA, ancho_halo=int(3 * SK))
    _texto(dib, P(2350, -9700), GRIETA["nombre"], _it(30 * SK), TINTA, halo=(236, 240, 246), ancho_halo=int(3 * SK))
    _texto(dib, P(5000, 1700), GRIETA_PARAMO["nombre"], _it(30 * SK), TINTA, ancho_halo=int(3 * SK))
    _texto(dib, P(9350, 1330), PANTANO_SANGRE["nombre"], _it(28 * SK), TINTA, ancho_halo=int(3 * SK))
    _texto(dib, P(-7300, 3650), "Simas de Umbría", _it(32 * SK), MORADO, ancho_halo=int(3 * SK))
    _texto(dib, P(-7300, 4000), "(bajo tierra)", _it(26 * SK), MORADO, ancho_halo=int(3 * SK))
    SUB = {"Subida de los Ecos": (-5600, 1250), "Escalera de Vael": (3700, 450), "Paso de Ferrogrís": (-650, -6250)}
    for (nombre, a, b, ancho) in SUBIDAS:
        _texto(dib, P(*SUB[nombre]), nombre, _it(26 * SK), TINTA, ancho_halo=int(2.6 * SK))
    usadas = set()
    for nombre, (qx, qz) in CASCADAS:
        cand = [(math.hypot(x - qx, z - qz), (x, z)) for (_, (x, z), cd) in c.cascadas if cd >= 30]
        if not cand:
            continue
        dmin, (x, z) = min(cand)
        if dmin > 2000 or (round(x), round(z)) in usadas:
            continue
        usadas.add((round(x), round(z)))
        X0, Y0 = P(x, z)
        _texto(dib, (X0, Y0 + 30 * SK), nombre, _it(26 * SK), AGUA_TINTA, halo=(226, 232, 216), ancho_halo=int(2.6 * SK))
    _texto(dib, P(-8600, 10900), "MAR DE LA BRUMA", _sc(36 * SK), (64, 92, 102), halo=(150, 176, 174),
           ancho_halo=int(2 * SK), espacio=4 * SK)
    _texto(dib, P(-600, -11500), "LOS  DIENTES  DEL  MUNDO", _sc(46 * SK), (244, 244, 246), halo=(58, 60, 70),
           ancho_halo=int(3.4 * SK), espacio=6 * SK)
    # ----------------------------------------------------------------- juntar
    capa = capa.resize((nK, nK), Image.LANCZOS)
    mapa = Image.alpha_composite(base.convert("RGBA"), capa).convert("RGB")
    del capa
    arr = np.asarray(mapa).astype(np.float32)
    yy, xx = np.mgrid[0:nK, 0:nK]
    d = np.minimum.reduce([xx, yy, nK - 1 - xx, nK - 1 - yy]).astype(np.float32)
    del yy, xx
    arr *= 1 - 0.25 * np.clip(1 - d / (90 * K), 0, 1)[..., None] ** 2
    mapa = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    del arr, d
    # ----------------------------------------------------------------- la hoja: marco, titulo, rosa, escala y leyenda
    # en el grande, el margen de arriba algo mayor: el subtitulo pisaba las coordenadas de arriba
    M, T, B = 110 * K, (200 + (34 if K > 1 else 0)) * K, (240 + (62 if K > 1 else 0)) * K
    W, H = nK + 2 * M, T + nK + B
    rr = Ruidos(max(W, H))
    arr = np.ones((H, W, 3), np.float32) * PAPEL * (0.95 + 0.05 * rr.fbm(530, 2400, 4)[:H, :W, None])
    hoja = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    del arr
    hoja.paste(mapa, (M, T))
    d = ImageDraw.Draw(hoja, "RGBA")
    d.rectangle([M - 6 * K, T - 6 * K, M + nK + 5 * K, T + nK + 5 * K], outline=TINTA, width=5 * K)
    d.rectangle([M - 16 * K, T - 16 * K, M + nK + 15 * K, T + nK + 15 * K], outline=TINTA + (170,), width=2 * K)
    d.rectangle([12 * K, 12 * K, W - 13 * K, H - 13 * K], outline=TINTA, width=4 * K)
    for v in range(-12000, 12001, 2000 if K > 1 else 4000):
        x = M + (v + LADO / 2) / esc * K
        y = T + (v + LADO / 2) / esc * K
        largo = 20 if v % 4000 == 0 else 11
        for (p0, p1) in (((x, T - 6 * K), (x, T - (6 + largo) * K)), ((x, T + nK + 5 * K), (x, T + nK + (5 + largo) * K)),
                         ((M - 6 * K, y), (M - (6 + largo) * K, y)), ((M + nK + 5 * K, y), (M + nK + (5 + largo) * K, y))):
            d.line([p0, p1], fill=TINTA, width=3 * K)
        etq = f"{v:,}".replace(",", ".")
        _texto(d, (x, T - 42 * K), etq, _it(24 * K), TINTA, ancho_halo=0)
        _texto(d, (x, T + nK + 42 * K), etq, _it(24 * K), TINTA, ancho_halo=0)
        _texto(d, (M - 32 * K, y), etq, _it(22 * K), TINTA, ancho_halo=0, ancla="rm")
        _texto(d, (M + nK + 32 * K, y), etq, _it(22 * K), TINTA, ancho_halo=0, ancla="lm")
    _texto(d, (W / 2, 84 * K), "LAS  TIERRAS  VELADAS", _sc(90 * K), TINTA, ancho_halo=0, espacio=6 * K)
    _texto(d, (W / 2, 152 * K), "Dark Craft · el continente · 24.000 × 24.000 bloques · un solo mapa, sin portales",
           _it(36 * K), TINTA, ancho_halo=0)
    # la rosa de los vientos, en el mar del sureste
    rx, ry = M + c.px(10350, 10500, K)[0], T + c.px(10350, 10500, K)[1]
    for ang, largo in ((0, 105), (90, 62), (180, 62), (270, 62), (45, 36), (135, 36), (225, 36), (315, 36)):
        t = math.radians(ang - 90)
        largo *= K
        pts = [(rx + math.cos(t) * largo, ry + math.sin(t) * largo),
               (rx + math.cos(t + 1.57) * 10 * K, ry + math.sin(t + 1.57) * 10 * K),
               (rx - math.cos(t) * 7 * K, ry - math.sin(t) * 7 * K),
               (rx + math.cos(t - 1.57) * 10 * K, ry + math.sin(t - 1.57) * 10 * K)]
        d.polygon(pts, fill=TINTA + (235,))
        d.polygon([pts[0], pts[1], (rx, ry)], fill=(214, 200, 166, 235))
    d.ellipse([rx - 40 * K, ry - 40 * K, rx + 40 * K, ry + 40 * K], outline=TINTA, width=3 * K)
    _texto(d, (rx, ry - 132 * K), "N", _sc(50 * K), TINTA, halo=(170, 192, 186), ancho_halo=3 * K)
    # la escala
    ex, ey = W - M - 640 * K, T + nK + 122 * K
    paso = 2000 / esc * K
    for k in range(3):
        d.rectangle([ex + k * paso, ey, ex + (k + 1) * paso, ey + 16 * K],
                    fill=TINTA if k % 2 == 0 else tuple(int(v) for v in PAPEL), outline=TINTA, width=2 * K)
    for k in range(4):
        _texto(d, (ex + k * paso, ey + 42 * K), f"{k * 2}.000" if k else "0", _it(26 * K), TINTA, ancho_halo=0)
    _texto(d, (ex + 1.5 * paso, ey - 30 * K), "bloques", _it(28 * K), TINTA, ancho_halo=0)
    # la leyenda
    lx, ly = M + 10 * K, T + nK + 84 * K
    f28 = _it(28 * K)
    for k in range(3):
        d.line([(lx + k * 20 * K, ly), (lx + (k * 20 + 11) * K, ly)], fill=CAMINO, width=6 * K)
    _texto(d, (lx + 66 * K, ly), "camino", f28, TINTA, ancho_halo=0, ancla="lm")
    for k in range(4):
        d.ellipse([lx + (210 + k * 13) * K, ly - 3 * K, lx + (216 + k * 13) * K, ly + 3 * K], fill=(112, 36, 30, 220))
    _texto(d, (lx + 280 * K, ly), "límite de región", f28, TINTA, ancho_halo=0, ancla="lm")
    d.ellipse([lx + 510 * K, ly - 15 * K, lx + 540 * K, ly + 15 * K], fill=(240, 246, 246), outline=AGUA_TINTA, width=3 * K)
    for k in (-1, 0, 1):
        d.line([(lx + (525 + k * 6) * K, ly - 8 * K), (lx + (525 + k * 6) * K, ly + 8 * K)], fill=AGUA_TINTA, width=2 * K)
    _texto(d, (lx + 554 * K, ly), "cascada", f28, TINTA, ancho_halo=0, ancla="lm")
    for k in range(4):
        d.line([(lx + 720 * K, ly + (k * 8 - 12) * K), (lx + 752 * K, ly + (k * 8 - 12) * K)], fill=TINTA, width=3 * K)
    _texto(d, (lx + 766 * K, ly), "subida a la meseta", f28, TINTA, ancho_halo=0, ancla="lm")
    for k in range(3):
        d.line([(lx + k * 22 * K, ly + 62 * K), (lx + (k * 22 + 13) * K, ly + 62 * K)], fill=MORADO, width=6 * K)
    _texto(d, (lx + 66 * K, ly + 62 * K), "región bajo tierra", f28, TINTA, ancho_halo=0, ancla="lm")
    _texto(d, (lx + 330 * K, ly + 62 * K),
           "Alturas: el mar a 64 · los prados a 70-150 · la meseta a 350-480 · las cumbres a 1.880 · el árbol, 2.000",
           f28, TINTA, ancho_halo=0, ancla="lm")
    if K > 1:
        # lo que solo sale en el grande: los pozos de las simas y la rejilla de las coordenadas
        yl = ly + 124 * K
        d.ellipse([lx + 2 * K, yl - 13 * K, lx + 28 * K, yl + 13 * K], fill=MORADO)
        d.ellipse([lx + 7 * K, yl - 8 * K, lx + 23 * K, yl + 8 * K], fill=(14, 10, 18))
        _texto(d, (lx + 66 * K, yl), "sima: pozo que baja a las cuevas", f28, TINTA, ancho_halo=0, ancla="lm")
        if rejilla:
            for k in range(4):
                d.line([(lx + (520 + k * 14) * K, yl), (lx + (527 + k * 14) * K, yl)], fill=TINTA + (120,), width=2 * K)
            _texto(d, (lx + 590 * K, yl), "rejilla cada 2.000 bloques (las coordenadas, en los bordes: x arriba y abajo, z a los lados)",
                   f28, TINTA, ancho_halo=0, ancla="lm")
    if ancho_final and ancho_final != W:
        hoja = hoja.resize((ancho_final, int(H * ancho_final / W)), Image.LANCZOS)
    if salida.endswith(".jpg"):
        hoja.save(salida, quality=92)
    else:
        hoja.save(salida)
    return hoja


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dibujo", default="/tmp/mapa.png")
    ap.add_argument("--n", type=int, default=2400, help="pixeles de lado de la rejilla (2400 = 10 bloques por pixel)")
    ap.add_argument("--ancho", type=int, default=0)
    ap.add_argument("--escala", type=int, default=1, help="el dibujo K veces mas grande (los nombres y simbolos, nitidos)")
    ap.add_argument("--rejilla", action="store_true", help="la rejilla de las coordenadas cada 2.000 bloques")
    a = ap.parse_args()
    c = Continente(a.n)
    dibujar(c, a.dibujo, a.ancho or None, a.escala, a.rejilla)
    ar = c.areas()
    print("regiones (km2):", {k: round(v, 1) for k, v in ar.items()}, "total", round(sum(ar.values()), 1))
    print("altura: min", int(c.altura.min()), "max", int(c.altura.max()))
    print("lagos:", {k: round(v) for k, v in c.lagos_nivel.items()})
    print("cascadas:", [(nm, int(x), int(z), int(cd)) for nm, (x, z), cd in c.cascadas])
