"""Los muebles nuevos del castillo hechos en Blender (parte 12h5, 4-12-2026; el plano del castillo en `PLAN.md`: "los muebles
nuevos hechos en Blender (tronos, aranas, candelabros...)"; el formulario de 60, respuesta 60: "quiero que gastes Blender para
hacer las vallas y demas cosas"; el estilo de siempre: "basandose en el Minecraft, no ultra realista", con las texturas del
mod a 128 x 128).

Como los objetos de la parte 12g (`objetos3d.py`): geometria pura (las ayudas de `modelos3d.BASE`), que en el Blender del
usuario se arma para verla y aqui se guarda en `objetos/<modelo>.json` (`rustico.modelos` pone esas caras en lugar de las
cajas; la forma para chocar es la de `cajas`). Todo mira al norte (el estado lo gira) y en pixeles del juego (x este, y
arriba, z sur); los modelos pueden salir del bloque (de -16 a 32: un trono de dos de alto, una arana de tres de ancho).
- `trono_real`: el trono de la sala del trono (Leyndell y Stormveil): la peana, el asiento con el cojin de terciopelo, los
  brazos con sus bolas de oro, el respaldo alto con el panel de terciopelo y el remate apuntado, los pinaculos de los lados y
  el medallon del arbol aureo arriba (dos bloques de alto).
- `arana_grande` y `arana_grande_oro`: la arana grande de las salas (tres bloques de ancho): el eje torneado del que cuelga,
  dos aros (el de fuera, con doce velas; el de dentro, con seis), los radios y las cadenas que suben del aro al eje.
- `candelabro_pie` y `candelabro_pie_oro`: el candelabro de pie (dos bloques de alto): el pie de tres patas, el fuste
  torneado con sus nudos, cuatro brazos en curva y cinco velas.
- `esfera_armilar`: la esfera armilar de la biblioteca: el pie torneado, el meridiano, el ecuador y la ecliptica (inclinada),
  y el globo en medio.

Uso: `python3 tools/blender/muebles3d.py --guardar [--solo modelo,...]` y `--codigo <url_base> [--solo ...]` (la escena
`DC_muebles` del Blender del usuario).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import modelos3d as M3  # noqa: E402

SALIDA = os.path.join(AQUI, "objetos")

TEXTURAS = {
    "trono_real": {"oro": "oro_liso", "labrado": "oro_labrado", "m": "madera_negra", "tela": "terciopelo_rojo",
                   "piedra": "marmol_negro"},
    "arana_grande": {"h": "hierro_forjado", "cera": "cera_blanca", "mecha": "cera_negra", "llama": "llamita_natural"},
    "arana_grande_oro": {"h": "oro_liso", "cera": "cera_blanca", "mecha": "cera_negra", "llama": "llamita_natural"},
    "candelabro_pie": {"h": "hierro_forjado", "cera": "cera_blanca", "mecha": "cera_negra", "llama": "llamita_natural"},
    "candelabro_pie_oro": {"h": "oro_liso", "cera": "cera_blanca", "mecha": "cera_negra", "llama": "llamita_natural"},
    "esfera_armilar": {"oro": "oro_liso", "m": "madera_negra", "globo": "bronce_liso"},
}

CODIGO_GEOMETRIA = r'''
# ---------------------------------------------------------------- ayudas
def vela_simple(P, cx, cz, y0, alto, r, sem=0, llama_alto=3.2):
    """Una vela de pie (el cuerpo, la boca algo hundida, un chorreton), la mecha y la llama."""
    y1 = y0 + alto
    torno(P, [(r, y0), (r, y1), (r * 0.8, y1 + 0.2), (0.0, y1 - 0.15)], 6, "cera", cx=cx, cz=cz, giro0=sem * 0.41, v0=0.5)
    rr = random.Random(sem)
    a = rr.uniform(0, 2 * math.pi)
    eje = [(cx + (r + 0.2) * math.cos(a), y1, cz + (r + 0.2) * math.sin(a)),
           (cx + (r + 0.3) * math.cos(a), y1 - alto * 0.45, cz + (r + 0.3) * math.sin(a))]
    tubo(P, eje, [0.28, 0.4], 4, math.pi / 4, [0.0, 0.0], "cera", u0=4.0, v_de=lambda i: 4.0 + 2.0 * i, tapa_fin="cera")
    caja(P, (cx - 0.16, y1 - 0.15, cz - 0.16), (cx + 0.16, y1 + 0.7, cz + 0.16), "mecha", caras="nsew")
    llama(P, cx, y1 + 0.3, cz, 2.4, llama_alto)

def vela_baja(P, cx, cz, y0, alto, r, llama_alto=2.8):
    """Una vela sencilla (la de las aranas, que se ven de abajo y de lejos): el cuerpo de seis caras con su tapa, la mecha y
    la llama."""
    y1 = y0 + alto
    torno(P, [(r, y0), (r, y1), (0.0, y1)], 6, "cera", cx=cx, cz=cz, v0=0.5)
    caja(P, (cx - 0.16, y1, cz - 0.16), (cx + 0.16, y1 + 0.6, cz + 0.16), "mecha", caras="nsew")
    llama(P, cx, y1 + 0.25, cz, 2.2, llama_alto)

def aro(P, cx, cy, cz, R, r, n, hueco, inclina=0.0, eje_giro="X", vertical=False):
    """Un aro (un tubo cerrado de n tramos) de radio R y grueso r alrededor de (cx, cy, cz): tumbado (en el plano y = cy), de
    pie (en el plano x-y, `vertical`) o inclinado `inclina` grados por el eje `eje_giro`."""
    pts = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        if vertical:
            p = Vector((R * math.cos(a), R * math.sin(a), 0.0))
        else:
            p = Vector((R * math.cos(a), 0.0, R * math.sin(a)))
        if inclina:
            p = Matrix.Rotation(math.radians(inclina), 4, eje_giro) @ p
        pts.append((cx + p.x, cy + p.y, cz + p.z))
    tubo(P, pts, [r] * len(pts), 4, math.pi / 4, [0.0] * len(pts), hueco, v_de=lambda i: (i * 2.0) % 16.0, transporte=True)

def cadena_fina(P, a, b, hueco):
    """Un tramo de cadena fina (un palo de 0,4 de grueso con eslabones marcados: tres bultos)."""
    a, b = Vector(a), Vector(b)
    tubo(P, [a, b], [0.22, 0.22], 4, math.pi / 4, [0.0, 0.0], hueco, v_de=lambda i: 6.0 * i)
    for t in (0.33, 0.66):
        p = a.lerp(b, t)
        caja(P, (p.x - 0.35, p.y - 0.6, p.z - 0.35), (p.x + 0.35, p.y + 0.6, p.z + 0.35), hueco, caras="nsew")

# ---------------------------------------------------------------- el trono real
def trono_real():
    P = Pieza()
    # la peana: un escalon de marmol negro con su moldura de oro
    caja(P, (-1.0, 0.0, -0.5), (17.0, 1.5, 16.0), "piedra", caras="nsewu")
    caja(P, (-1.3, 1.5, -0.8), (17.3, 2.0, 16.0), "oro", caras="nsewu")
    # el cuerpo del asiento: el frente labrado de oro, los lados de madera negra y el asiento
    caja(P, (1.0, 2.0, 1.0), (15.0, 7.5, 2.0), "labrado", caras="nsewu")
    for x0 in (1.0, 14.0):
        caja(P, (x0, 2.0, 2.0), (x0 + 1.0, 7.5, 14.0), "m", caras="nsewu")
    caja(P, (2.0, 2.0, 2.0), (14.0, 7.0, 14.0), "m", caras="u")
    caja(P, (1.0, 7.5, 1.0), (15.0, 8.5, 14.0), "oro", caras="nsewud")
    # el cojin de terciopelo, abombado (dos cajas) con su ribete
    caja(P, (2.0, 8.5, 1.6), (14.0, 9.8, 12.8), "tela", caras="nsewu")
    caja(P, (3.0, 9.8, 2.6), (13.0, 10.4, 11.8), "tela", caras="nsewu")
    # los brazos: dos apoyos torneados y el brazo, con la bola de oro delante
    for xc in (0.9, 15.1):
        torno(P, [(1.0, 8.5), (1.0, 9.2), (0.6, 9.9), (0.8, 11.0), (0.55, 12.0), (0.9, 12.6)], 6, "oro", cx=xc, cz=2.6)
        caja(P, (xc - 1.2, 12.6, 1.4), (xc + 1.2, 13.8, 13.5), "m", caras="nsewud")
        caja(P, (xc - 1.35, 13.8, 1.4), (xc + 1.35, 14.2, 13.5), "oro", caras="nsewu")
        esfera(P, (xc, 14.9, 1.9), 1.15, "oro", lados=6, pisos=4)
    # el respaldo alto: el bastidor de madera negra, el panel de terciopelo y las molduras de oro, de 8,5 a 26
    caja(P, (1.0, 8.5, 13.0), (15.0, 26.0, 15.6), "m", caras="nsewu")
    caja(P, (3.0, 10.0, 12.7), (13.0, 24.5, 13.0), "tela", caras="n")
    for (a, b) in (((2.4, 9.4, 12.6), (13.6, 10.0, 13.0)), ((2.4, 24.5, 12.6), (13.6, 25.1, 13.0)),
                   ((2.4, 10.0, 12.6), (3.0, 24.5, 13.0)), ((13.0, 10.0, 12.6), (13.6, 24.5, 13.0))):
        caja(P, a, b, "oro", caras="nsewu")
    # el remate apuntado del respaldo (un hastial de madera con su borde de oro) de 26 a 31
    prisma(P, [(1.0, 26.0), (15.0, 26.0), (8.0, 31.0)], 13.0, 15.6, "m")
    prisma(P, [(0.6, 25.6), (1.6, 25.6), (8.0, 30.2), (8.0, 31.6)], 12.7, 13.0, "oro")
    prisma(P, [(14.4, 25.6), (15.4, 25.6), (8.0, 31.6), (8.0, 30.2)], 12.7, 13.0, "oro")
    # el medallon del arbol aureo: un disco de oro labrado con el borde, en el remate
    D = Pieza()
    torno(D, [(0.0, 0.0), (2.6, 0.0), (2.9, 0.5), (2.6, 0.9), (0.0, 0.9)], 10, "labrado", cx=0, cz=0)
    P.extender(D, Matrix.Translation((8.0, 27.3, 12.4)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    # los pinaculos de los lados del respaldo: el fuste cuadrado de oro con su anillo y la aguja
    for xc in (0.6, 15.4):
        caja(P, (xc - 0.9, 8.5, 13.2), (xc + 0.9, 27.0, 15.0), "oro", caras="nsewu")
        caja(P, (xc - 1.2, 17.0, 12.9), (xc + 1.2, 17.8, 15.3), "oro", caras="nsewud")
        torno(P, [(1.25, 27.0), (0.0, 31.5)], 4, "oro", cx=xc, cz=14.1, giro0=math.pi / 4)
    return P

# ---------------------------------------------------------------- la arana grande
def arana_grande():
    P = Pieza()
    # el eje: torneado, del aro de abajo al gancho de arriba (que toca la cadena del bloque de encima)
    torno(P, [(0.0, -3.5), (1.6, -1.6), (2.2, 0.2), (1.2, 1.8), (1.0, 4.5), (1.8, 5.6), (1.0, 6.6), (0.8, 12.5),
              (1.4, 13.2), (0.6, 14.0), (0.6, 16.0)], 6, "h", cx=8, cz=8, giro0=math.pi / 6)
    # los dos aros (el de fuera, ancho, y el de dentro) y sus radios
    aro(P, 8, 2.2, 8, 19.0, 0.7, 18, "h")
    aro(P, 8, 4.2, 8, 9.5, 0.55, 12, "h")
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 12
        tubo(P, [(8 + 2.0 * math.cos(a), 0.8, 8 + 2.0 * math.sin(a)), (8 + 9.5 * math.cos(a), 4.2, 8 + 9.5 * math.sin(a)),
                 (8 + 19.0 * math.cos(a), 2.2, 8 + 19.0 * math.sin(a))], [0.45, 0.45, 0.45], 4, math.pi / 4,
             [0.0, 0.0, 0.0], "h", v_de=lambda i: 4.0 * i, transporte=True)
    # las cadenas: del aro de fuera al eje (cuatro)
    for k in range(4):
        a = 2 * math.pi * k / 4 + math.pi / 4
        cadena_fina(P, (8 + 18.5 * math.cos(a), 2.6, 8 + 18.5 * math.sin(a)), (8 + 0.9 * math.cos(a), 13.0,
                                                                              8 + 0.9 * math.sin(a)), "h")
    # las velas: doce en el aro de fuera y seis en el de dentro, cada una en su platillo
    for (R, n, y, alto, sem0) in ((19.0, 12, 2.2, 3.4, 0), (9.5, 6, 4.2, 4.2, 40)):
        for k in range(n):
            a = 2 * math.pi * k / n
            x, z = 8 + R * math.cos(a), 8 + R * math.sin(a)
            torno(P, [(0.0, y - 0.1), (1.2, y + 0.5)], 6, "h", cx=x, cz=z, tapa_arriba="h")
            vela_baja(P, x, z, y + 0.5, alto + (k % 3) * 0.4, 0.62)
    return P

def arana_grande_oro():
    return arana_grande()

# ---------------------------------------------------------------- el candelabro de pie
def candelabro_pie():
    P = Pieza()
    # las tres patas: salen del pie del fuste y bajan en curva hasta el suelo, con su garra
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        eje = [(8 + 0.6 * math.cos(a), 4.6, 8 + 0.6 * math.sin(a)), (8 + 3.0 * math.cos(a), 3.2, 8 + 3.0 * math.sin(a)),
               (8 + 5.0 * math.cos(a), 1.2, 8 + 5.0 * math.sin(a)), (8 + 5.6 * math.cos(a), 0.0, 8 + 5.6 * math.sin(a))]
        tubo(P, eje, [0.75, 0.7, 0.6, 0.55], 4, math.pi / 4, [0.0] * 4, "h", v_de=lambda i: 3.0 * i, transporte=True)
        esfera(P, (8 + 5.7 * math.cos(a), 0.55, 8 + 5.7 * math.sin(a)), 0.7, "h", lados=6, pisos=3)
    # el fuste torneado con sus nudos y el plato de arriba
    torno(P, [(1.8, 3.6), (1.9, 4.6), (1.1, 5.4), (0.7, 7.0), (1.3, 8.0), (0.7, 9.0), (0.6, 15.0), (1.1, 15.8),
              (0.6, 16.6), (0.55, 21.0), (1.2, 21.6), (1.6, 22.4), (0.0, 22.6)], 8, "h", cx=8, cz=8, giro0=math.pi / 8)
    # los cuatro brazos en curva (hacia los lados y arriba) y la vela de en medio
    for k in range(4):
        a = 2 * math.pi * k / 4 + math.pi / 4
        eje = [(8 + 0.6 * math.cos(a), 21.0, 8 + 0.6 * math.sin(a)), (8 + 3.0 * math.cos(a), 20.6, 8 + 3.0 * math.sin(a)),
               (8 + 4.8 * math.cos(a), 21.8, 8 + 4.8 * math.sin(a)), (8 + 5.2 * math.cos(a), 23.2, 8 + 5.2 * math.sin(a))]
        tubo(P, eje, [0.42] * 4, 4, math.pi / 4, [0.0] * 4, "h", v_de=lambda i: 2.0 * i, transporte=True)
        x, z = 8 + 5.2 * math.cos(a), 8 + 5.2 * math.sin(a)
        torno(P, [(0.0, 23.0), (1.15, 23.6), (0.7, 23.7)], 6, "h", cx=x, cz=z)
        vela_simple(P, x, z, 23.6, 3.6, 0.6, sem=k, llama_alto=2.8)
    vela_simple(P, 8, 8, 22.6, 4.6, 0.7, sem=9, llama_alto=3.0)
    return P

def candelabro_pie_oro():
    return candelabro_pie()

# ---------------------------------------------------------------- la esfera armilar
def esfera_armilar():
    P = Pieza()
    # el pie torneado de madera negra y el soporte de oro
    torno(P, [(4.2, 0.0), (4.2, 0.8), (3.4, 1.4), (1.6, 2.2), (1.0, 3.4), (1.5, 4.0), (0.8, 4.6), (0.8, 5.5)], 8, "m",
          cx=8, cz=8, giro0=math.pi / 8, tapa_arriba="m")
    caja(P, (7.6, 5.5, 7.6), (8.4, 6.8, 8.4), "oro", caras="nsewu")
    # el meridiano (de pie, a lo largo de x), el ecuador y la ecliptica (inclinada 23 grados)
    aro(P, 8, 12.5, 8, 6.0, 0.35, 20, "oro", vertical=True)
    aro(P, 8, 12.5, 8, 6.0, 0.35, 20, "oro")
    aro(P, 8, 12.5, 8, 5.4, 0.3, 20, "oro", inclina=23.0, eje_giro="X")
    # el eje del mundo (inclinado) y el globo
    tubo(P, [(8, 6.1, 8 - 2.6), (8, 18.9, 8 + 2.6)], [0.25, 0.25], 4, math.pi / 4, [0.0, 0.0], "oro", v_de=lambda i: 8.0 * i)
    esfera(P, (8, 12.5, 8), 2.2, "globo", lados=8, pisos=5)
    return P

MODELOS = {
    "trono_real": trono_real,
    "arana_grande": arana_grande,
    "arana_grande_oro": arana_grande_oro,
    "candelabro_pie": candelabro_pie,
    "candelabro_pie_oro": candelabro_pie_oro,
    "esfera_armilar": esfera_armilar,
}
'''


def guardar(nombres=None):
    """Escribe `objetos/<modelo>.json` de cada modelo (o de los de `nombres`)."""
    M3.guardar(CODIGO_GEOMETRIA, SALIDA, nombres)


def codigo(url_base, nombres=None):
    """El codigo para el Blender del usuario (la escena `DC_muebles`; las texturas de `url_base` + nombre + .png)."""
    return M3.codigo_blender(CODIGO_GEOMETRIA, "DC_muebles", url_base, TEXTURAS, nombres)


if __name__ == "__main__":
    solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
    if "--guardar" in sys.argv:
        guardar(solo)
    elif "--codigo" in sys.argv:
        print(codigo(sys.argv[sys.argv.index("--codigo") + 1], solo))
