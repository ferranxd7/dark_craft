"""El castillo de la Ciudad Portuaria por dentro (parte 12h2; el plano en `PLAN.md`, "La parte 12h2"): el cuerpo principal
—la sala del trono en la mitad norte del claustro (de la planta 1 a 344, con su galeria, los pilares, el estrado y el trono),
la cripta de pilares de debajo, abierta al claustro; en las alas, en cada piso, el pasillo del lado del claustro con antorchas
y los cuartos del lado de fuera con sus puertas herradas; el gran salon de banquetes (ala del norte, plantas 1 y 2), la
biblioteca (ala del sur, plantas 3 y 4, con su galeria), la tesoreria (ala del este, planta 1, tras una reja) y la sala de
guardia (ala del oeste, planta baja)—, las escaleras de caracol de las cuatro torres de las esquinas y de la gran torre, la
escalera grande del vestibulo a la planta 1 y tres puentes cubiertos entre torres.

Lo llama `castillo.Castillo.hacer()` despues del cuerpo y de la gran torre (`dentro(c)`).
"""
import math

import castillo as C
from torres import OPUESTO, hacia

P, L = C.P, C.L
S = C.S
PUERTA = "puerta_herrada_negra"


def puerta(c, x, y, z, cara, b=PUERTA, bis="left"):
    """Una puerta (las dos mitades) en (x, y, z), el suelo en y - 1; `cara`: hacia donde mira."""
    c.pon(x, y, z, b, facing=cara, half="lower", hinge=bis, open="false", powered="false")
    c.pon(x, y + 1, z, b, facing=cara, half="upper", hinge=bis, open="false", powered="false")


def caracol(c, cx, cz, R, y0, y1, k_puerta=0, tope=True):
    """Una escalera de caracol en (cx, cz) (en medio del bloque): el machon de piedra en medio (r < 1,5) y los peldanos en el
    anillo de 1,5 a R, ocho por vuelta (una vuelta por piso de 8: cada piso tiene su rellano en el mismo lado, el sector
    `k_puerta`, de 45 grados: 0 este, 2 sur, 4 oeste, 6 norte), de y0 (el suelo de abajo) a y1 (el de arriba)."""
    fx, fz = cx + 0.5, cz + 0.5
    Ri = int(math.ceil(R)) + 1
    for dx in range(-Ri, Ri + 1):
        for dz in range(-Ri, Ri + 1):
            x, z = cx + dx, cz + dz
            r = math.hypot(x + 0.5 - fx, z + 0.5 - fz)
            if r >= R:
                continue
            if r < 1.5:
                for y in range(y0, y1 + 1):
                    c.pon(x, y, z, L if (y - y0) % 8 == 0 else P)
                continue
            ang = math.atan2(z + 0.5 - fz, x + 0.5 - fx) % (2 * math.pi)
            k = int(((ang + math.pi / 8) % (2 * math.pi)) / (2 * math.pi) * 8) % 8
            sube = (k - k_puerta) % 8                 # cuantos peldanos por encima del rellano de su piso
            # hacia donde se sube: la tangente (al reves de las agujas del reloj, visto desde arriba: la de angulos crecientes)
            a = (k * math.pi / 4) + math.pi / 2
            cara = hacia(math.cos(a), math.sin(a))
            for t in range((y1 - y0) // 8 + 1):
                ys = y0 + 8 * t + sube
                if ys > y1:
                    break
                if sube == 0:
                    c.pon(x, ys, z, "losas_puerto")
                else:
                    c.pon(x, ys, z, "losas_puerto_escalera", facing=cara, half="bottom", shape="straight")
                for y in range(ys + 1, min(ys + 8, y1 + (4 if tope else 0))):
                    if y > y1 and not tope:
                        break
                    c.pon(x, y, z, "minecraft:air")


def hueco(c, x0, y0, z0, x1, y1, z1, suelo=None):
    """Abre un hueco (de pared a pared) con su suelo debajo."""
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            if suelo:
                c.pon(x, y0 - 1, z, suelo)
            for y in range(y0, y1 + 1):
                c.pon(x, y, z, "minecraft:air")


def puente_cubierto(c, xa, za, xb, zb, fl, eje):
    """Un puente cubierto corto entre dos torres (de (xa, za) a (xb, zb), lo de dentro de 3 de ancho): el suelo a fl, los
    muros con ventanas altas, el tejado en azotea con su pretil almenado y los matacanes, la cornisa por debajo y los huecos
    de las dos puertas."""
    if eje == "x":
        cells = [(x, z) for x in range(min(xa, xb), max(xa, xb) + 1) for z in range(za - 2, za + 3)]
    else:
        cells = [(x, z) for z in range(min(za, zb), max(za, zb) + 1) for x in range(xa - 2, xa + 3)]
    for (x, z) in cells:
        lado = abs(z - za) if eje == "x" else abs(x - xa)
        a = x if eje == "x" else z
        for y in range(fl - 3, fl):
            c.pon(x, y, z, P if y > fl - 3 else L)
        c.pon(x, fl, z, "losas_puerto" if lado <= 1 else P)
        for y in range(fl + 1, fl + 6):
            if lado <= 1:
                c.pon(x, y, z, "minecraft:air")
            else:
                c.pon(x, y, z, L if y in (fl + 1, fl + 5) else P)
        c.pon(x, fl + 6, z, "losas_puerto" if lado <= 1 else P)
        if lado == 2:
            if a % 4 == 0:
                cara = (("north" if z < za else "south") if eje == "x" else ("west" if x < xa else "east"))
                c.pon(x, fl + 2, z, "ventana_alta_abajo", facing=cara, encendida="false")
                c.pon(x, fl + 3, z, "ventana_alta_arriba", facing=cara, encendida="false")
    # el pretil de la azotea y los matacanes, y la cornisa de abajo
    for (x, z) in cells:
        lado = abs(z - za) if eje == "x" else abs(x - xa)
        if lado != 2:
            continue
        vx, vz = ((0, 1 if z > za else -1) if eje == "x" else (1 if x > xa else -1, 0))
        ox, oz = x + vx, z + vz
        cara = hacia(vx, vz)
        c.pon(ox, fl + 5, oz, f"{L}_cornisa", facing=cara)
        c.pon(ox, fl + 6, oz, P)
        if (ox + oz) % 2 == 0:
            c.pon(ox, fl + 7, oz, P)
            c.pon(ox, fl + 8, oz, f"{L}_losa", type="bottom")
        c.pon(ox, fl - 1, oz, f"{L}_cornisa", facing=cara)


def sala_trono(c):
    """La sala del trono (jefe 2) en la mitad norte del claustro: el muro nuevo del sur (de arriba abajo, con las ventanas
    altas al claustro y, abajo, los arcos de la cripta), el suelo a 305, el techo a 345 con el desvan y la azotea encima,
    dos filas de pilares, la galeria del norte (a 321, con su baranda), el estrado y el trono al este, la alfombra, las
    aranas colgadas de cadenas, estandartes detras del trono y la entrada grande del oeste (desde el pasillo de la planta 1)."""
    c0, c1, d0, d1 = C.CLAUSTRO
    zs = -4231                                  # lo ultimo de la sala (al sur); el muro, de -4230 a -4228
    Ya = C.Y_AZOTEA
    # el muro del sur, el suelo, el techo, el desvan y la azotea
    for x in range(c0 - 3, c1 + 4):
        for z in range(zs + 1, zs + 4):
            for y in range(S + 1, Ya):
                c.pon(x, y, z, L if (y - S) % 8 == 0 else P)
            c.pon(x, Ya, z, "losas_puerto")
    for x in range(c0, c1 + 1):
        for z in range(d0, zs + 1):
            c.pon(x, S, z, "losas_puerto")
            for y in range(S + 1, 305):
                c.pon(x, y, z, "minecraft:air")
            c.pon(x, 305, z, "suelo_ajedrez")
            for y in range(306, 345):
                c.pon(x, y, z, "minecraft:air")
            c.pon(x, 345, z, "losas_puerto")
            for y in range(346, 361):
                c.pon(x, y, z, "minecraft:air")
            c.pon(x, 361, z, "losas_puerto")
            for y in range(362, Ya):
                c.pon(x, y, z, "minecraft:air")
            c.pon(x, Ya, z, "losas_puerto")
            for y in range(Ya + 1, Ya + 4):
                c.pon(x, y, z, "minecraft:air")
    # el pretil del claustro: ahora va por el borde del tejado de la sala (sobre el muro del sur), no alrededor de su mitad
    for x in range(c0, c1 + 1):
        c.pon(x, Ya + 1, d0 - 1, "minecraft:air")
        c.pon(x, Ya + 1, zs + 3, f"{L}_muro")
    for z in range(d0, zs + 1):
        for x in (c0 - 1, c1 + 1):
            c.pon(x, Ya + 1, z, "minecraft:air")
    # la cripta de debajo: pilares cada 6 y los arcos del muro del sur abiertos al claustro (al jardin)
    for x in range(c0 + 2, c1 - 1, 6):
        for z in range(d0 + 3, zs - 1, 6):
            for y in range(S + 1, 305):
                c.pon(x, y, z, L)
                c.pon(x + 1, y, z, L)
    for x0 in range(c0 + 1, c1 - 2, 6):
        for x in range(x0, x0 + 3):
            for z in range(zs + 1, zs + 4):
                for y in range(S + 1, S + 5):
                    c.pon(x, y, z, "minecraft:air")
                c.pon(x, S + 5, z, f"{L}_escalera", facing="west" if x == x0 else "east", half="top", shape="straight") \
                    if x != x0 + 1 else c.pon(x, S + 5, z, "minecraft:air")
    # dos filas de pilares (columnas de marmol palido con su capitel) y la galeria del norte a 321 sobre la fila del norte
    filas = (d0 + 6, zs - 6)
    for x in range(c0 + 4, c1 - 5, 6):
        for z in filas:
            for dx in (0, 1):
                for dz in (0, 1):
                    for y in range(306, 344):
                        c.pon(x + dx, y, z + dz, "columna_palida", axis="y")
                    c.pon(x + dx, 344, z + dz, L)
    for x in range(c0, c1 + 1):
        for z in range(d0, filas[0] + 3):
            c.pon(x, 321, z, "losas_puerto")
            for y in range(322, 325):
                if c.get(x, y, z) != "darkcraft:columna_palida[axis=y]":
                    c.pon(x, y, z, "minecraft:air")
        if not (c0 + 4 <= x <= c1 - 6 and (x - c0 - 4) % 6 in (0, 1)):
            c.pon(x, 322, filas[0] + 2, f"{L}_muro")
        c.pon(x, 320, filas[0] + 2, f"{L}_cornisa", facing="south")
    # la galeria se entra desde el pasillo del ala del norte (planta 3)
    hueco(c, 10810, 322, d0 - 3, 10812, 324, d0 - 1, suelo="losas_puerto")
    # las ventanas altas del muro del sur (al claustro): de dos pisos de alto, de tres luces
    for f in (305, 321):
        for cx in range(c0 + 4, c1 - 3, 6):
            for a in (cx - 1, cx, cx + 1):
                luz = a != cx
                for y in range(f + 3, f + 13):
                    c.pon(a, y, zs + 3, "vidrio_emplomado_panel" if luz else L)
                    c.pon(a, y, zs + 2, "minecraft:air")
                    c.pon(a, y, zs + 1, "minecraft:air")
                c.pon(a, f + 13, zs + 3, f"{L}_arco", facing="south") if luz else c.pon(a, f + 13, zs + 3, L)
    # el estrado al este (tres gradas) con el trono, y los estandartes detras
    zc = (d0 + zs) // 2
    for k, x0 in enumerate((c1 - 7, c1 - 6, c1 - 5)):
        for z in range(zc - 4 + k, zc + 5 - k):
            for x in range(x0, c1 + 1):
                c.pon(x, 306 + k, z, f"{L}_escalera" if x == x0 else L, **({"facing": "east", "half": "bottom",
                                                                               "shape": "straight"} if x == x0 else {}))
    c.pon(c1 - 1, 309, zc, "trono_oro", facing="west")
    for dz in (-4, 4):
        c.pon(c1 - 7, 307, zc + dz, "brasero")
    for dz in (-3, 3):
        c.pon(c1, 316, zc + dz, "estandarte_puerto", facing="west")
    for z in (zc - 1, zc, zc + 1):
        for x in range(c0, c1 - 7):
            c.pon(x, 306, z, "alfombra_roja")
    # las aranas, colgadas de cadenas del techo
    for x in range(c0 + 7, c1 - 5, 9):
        for y in range(339, 345):
            c.pon(x, y, zc, "cadena_hierro", axis="y")
        c.pon(x, 338, zc, "arana_oro")
    # la entrada grande del oeste, desde el pasillo de la planta 1: 5 de ancho y 8 de alto con su arco de escalones
    for z in range(zc - 2, zc + 3):
        for x in range(c0 - 3, c0):
            c.pon(x, 305, z, "losas_puerto")
            alto = 312 if abs(z - zc) <= 1 else 311
            for y in range(306, alto + 1):
                c.pon(x, y, z, "minecraft:air")
            if abs(z - zc) == 2:
                c.pon(x, 312, z, f"{L}_escalera", facing="north" if z < zc else "south", half="top", shape="straight")
    c.sitios["sala_trono"] = (c0 + 3, 306, zc)


def alas(c):
    """Las alas del cuerpo, piso a piso: el pasillo de 3 del lado del claustro (con antorchas) y los cuartos de 5 del lado de
    fuera (cada 8, con su puerta herrada); las salas grandes (de todo el ancho y dos pisos) y las esquinas abiertas (los
    vestibulos de las torres)."""
    x0, x1, z0, z1 = C.CUERPO
    c0, c1, d0, d1 = C.CLAUSTRO
    t0, t1, u0, u1 = C.TORRE
    pisos = [S + 8 * k for k in range(9)]
    # las salas grandes: (ala, desde el piso, cuantos pisos, a0, a1)
    grandes = {("N", 305): 2, ("N", 313): 0, ("S", 321): 2, ("S", 329): 0}
    for F in pisos:
        # ala del norte y del sur (a lo largo de x): el muro de entre el pasillo y los cuartos, los cuartos y sus puertas
        for ala, zm, zr0, zr1, zp, cara_p in (("N", -4260, -4265, -4261, -4259, "south"), ("S", -4196, -4195, -4191, -4197, "north")):
            g = grandes.get((ala, F))
            if g == 0:
                continue
            if g == 2:
                # la sala grande: todo el ancho (cuartos y pasillo) y dos pisos (sin el suelo de en medio), entre los muros
                # de los vestibulos de las esquinas
                xa, xb = c0 - 2, c1 + 2
                za, zb = (z0 + 3, d0 - 4) if ala == "N" else (d1 + 4, z1 - 3)
                for x in range(xa, xb + 1):
                    for z in range(za, zb + 1):
                        if ala == "S" and z >= z1 - 5:
                            c.pon(x, F + 8, z, "losas_puerto")             # la galeria de la biblioteca
                            for y in range(F + 1, F + 8):
                                c.pon(x, y, z, "minecraft:air")
                            for y in range(F + 9, F + 16):
                                c.pon(x, y, z, "minecraft:air")
                        else:
                            for y in range(F + 1, F + 16):
                                c.pon(x, y, z, "minecraft:air")
                    if ala == "S" and not xa + 6 <= x <= xa + 9:
                        c.pon(x, F + 9, z1 - 5, f"{L}_muro")
                    if ala == "S":
                        c.pon(x, F + 7, z1 - 5, f"{L}_cornisa", facing="north")
                # las puertas de las dos puntas (del pasillo que sigue)
                for xm in (xa - 1, xb + 1):
                    for z in range(za, zb + 1):
                        for y in range(F + 1, F + 16):
                            c.pon(xm, y, z, L)
                    zpm = -4258 if ala == "N" else -4198          # el medio del pasillo
                    for z in (zpm - 1, zpm, zpm + 1):
                        c.pon(xm, F, z, "losas_puerto")
                        for y in range(F + 1, F + 4):
                            c.pon(xm, y, z, "minecraft:air")
                    c.pon(xm, F + 4, zpm, L)
                # una galeria con escalera para subir a la de la biblioteca (al oeste, contra el muro)
                if ala == "S":
                    # la escalera de la galeria, pegada a ella (sube hacia el este hasta su borde)
                    for k in range(8):
                        x = xa + 1 + k
                        c.pon(x, F + 1 + k, z1 - 6, "losas_puerto_escalera", facing="east", half="bottom", shape="straight")
                        for y in range(F + 1, F + 1 + k):
                            c.pon(x, y, z1 - 6, P)
                # las aranas del techo (doradas en el salon, de hierro en la biblioteca)
                zl = (za + zb) // 2 if ala == "N" else za + 2
                for xl in range(xa + 5, xb - 3, 9):
                    c.pon(xl, F + 15, zl, "cadena_hierro", axis="y")
                    c.pon(xl, F + 14, zl, "arana_oro" if ala == "N" else "arana")
                c.sitios["gran_salon" if ala == "N" else "biblioteca"] = ((xa + xb) // 2, F + 1, (za + zb) // 2)
                continue
            for x in range(c0 - 3, c1 + 4):
                for y in range(F + 1, F + 8):
                    c.pon(x, y, zm, P if (x - c0) % 8 else L)
            # los cuartos: muros cada 8 y la puerta de cada uno, en medio
            for xw in range(c0 - 3, c1 + 4, 9):
                for z in range(zr0, zr1 + 1):
                    for y in range(F + 1, F + 8):
                        c.pon(xw, y, z, P)
                xd = xw + 4
                if xd <= c1 + 3:
                    # la tesoreria y la sala de guardia van en las otras alas; aqui, todas iguales
                    puerta(c, xd, F + 1, zm, cara_p)
            # antorchas en el pasillo, cada 8, en el muro de los cuartos
            for x in range(c0 + 1, c1, 8):
                c.pon(x, F + 3, zp, "antorcha_pared", facing=cara_p)
        # ala del oeste y del este (a lo largo de z)
        for ala, xm, xr0, xr1, xp, cara_p in (("W", 10790, 10785, 10789, 10791, "east"), ("E", 10834, 10835, 10839, 10833, "west")):
            for z in range(d0 - 3, d1 + 4):
                if ala == "W" and u0 - 1 <= z <= u1 + 1:
                    continue
                for y in range(F + 1, F + 8):
                    c.pon(xm, y, z, P if (z - d0) % 8 else L)
            for zw in range(d0 - 3, d1 + 4, 8):
                if ala == "W" and u0 - 2 <= zw <= u1 + 2:
                    continue
                for x in range(xr0, xr1 + 1):
                    for y in range(F + 1, F + 8):
                        c.pon(x, y, zw, P)
                zd = zw + 4
                if zd > d1 + 3 or (ala == "W" and u0 - 2 <= zd <= u1 + 2):
                    continue
                if ala == "E" and F == 305 and zd == -4244:
                    puerta(c, xm, F + 1, zd, cara_p, b="puerta_reja")       # la tesoreria
                    c.sitios["tesoreria"] = (xr0 + 2, F + 1, zd)
                elif ala == "W" and F == S and zd in (-4252, -4244):
                    if zd == -4252:
                        puerta(c, xm, F + 1, zd, cara_p)                       # la sala de guardia (dos cuartos juntos)
                    c.sitios["guardia"] = (xr0 + 2, F + 1, -4248)
                else:
                    puerta(c, xm, F + 1, zd, cara_p)
            if ala == "W" and F == S:
                # la sala de guardia: sin el muro de entre sus dos cuartos
                for x in range(xr0, xr1 + 1):
                    for y in range(F + 1, F + 8):
                        c.pon(x, y, -4248, "minecraft:air")
            for z in range(d0 + 1, d1, 8):
                if ala == "W" and u0 - 2 <= z <= u1 + 2:
                    continue
                c.pon(xp, F + 3, z, "antorcha_pared", facing=cara_p)


def escalera_grande(c):
    """La escalera grande del vestibulo (la planta baja de la gran torre) a la planta 1: la puerta de la gran torre al ala del
    oeste y, en el ala, ocho peldanos de 4 de ancho que suben hacia el norte junto al pasillo (que sigue al lado, de 3) hasta la
    planta 1, con el hueco del suelo de encima y su baranda."""
    t0, t1, u0, u1 = C.TORRE
    zc = (u0 + u1) // 2
    # la puerta del vestibulo al ala (en el muro del este de la gran torre)
    hueco(c, t1 - 2, S + 1, zc - 1, t1, S + 4, zc + 1, suelo="losas_puerto")
    xa, xb = t1 + 1, t1 + 4
    for k in range(8):
        z = zc - 2 - k
        for x in range(xa, xb + 1):
            for y in range(S + 1, S + 1 + k):
                c.pon(x, y, z, P)
            c.pon(x, S + 1 + k, z, "losas_puerto_escalera", facing="north", half="bottom", shape="straight")
            for y in range(S + 2 + k, S + 6 + k):
                c.pon(x, y, z, "minecraft:air")
    # antorchas en el muro de la gran torre, junto a los peldanos
    for k in (1, 5):
        c.pon(xa, S + 3 + k, zc - 2 - k, "antorcha_pared", facing="east")
    # la baranda del hueco en la planta 1: por el lado del pasillo y al sur
    for k in range(4, 7):
        c.pon(xb + 1, 306, zc - 2 - k, f"{L}_muro")
    for x in range(xa, xb + 2):
        c.pon(x, 306, zc - 5, f"{L}_muro") if x <= xb else None
    c.sitios["escalera_grande"] = (xa + 1, S + 1, zc - 1)


def postigo(c):
    """El postigo de la sala de guardia (parte 12h4, un atajo): una puerta en el muro del oeste del cuerpo, entre dos
    contrafuertes, que da al patio y solo se abre desde dentro."""
    x0 = C.CUERPO[0]
    z = -4248
    for x in range(x0, x0 + 3):
        c.pon(x, S, z, "losas_puerto")
        for y in (S + 1, S + 2):
            c.pon(x, y, z, "minecraft:air")
    for (y, h) in ((S + 1, "lower"), (S + 2, "upper")):
        c.pon(x0, y, z, "puerta_atajo_negra", facing="west", half=h, hinge="left", open="false")
    c.sitios["postigo"] = (x0 - 2, S + 1, z)


def torres_cuerpo(c):
    """Las escaleras de caracol de las torres de las esquinas (con el rellano de cada piso hacia el cuerpo y la puerta al
    vestibulo de la esquina) y de la gran torre (de abajo a la azotea de arriba)."""
    x0, x1, z0, z1 = C.CUERPO
    Ya = C.Y_AZOTEA
    for (cx, cz, k) in ((x0, z0, 1), (x1, z0, 3), (x0, z1, 7), (x1, z1, 5)):
        caracol(c, cx, cz, 4.0, S, Ya + 24, k_puerta=k)
        # el rellano de cada piso sale del caracol al anillo de la torre y la puerta, hacia el cuerpo, al vestibulo
        a = k * math.pi / 4
        ux, uz = math.cos(a), math.sin(a)
        for F in [S + 8 * m for m in range(10)]:
            for t in range(4, 11):
                for w in (-1, 0, 1):
                    x = int(math.floor(cx + 0.5 + ux * t - uz * w))
                    z = int(math.floor(cz + 0.5 + uz * t + ux * w))
                    if t >= 5:
                        c.pon(x, F, z, "losas_puerto")
                    for y in range(F + 1, F + 4):
                        c.pon(x, y, z, "minecraft:air")
    t0, t1, u0, u1 = C.TORRE
    caracol(c, (t0 + t1) // 2, (u0 + u1) // 2, 4.5, S, 505, k_puerta=0, tope=False)
    # (12h5) las antorchas de los caracoles de las esquinas, en el muro de la torre: dos por vuelta, a la altura de la cabeza
    # de quien sube (en el sector a dos peldanos del rellano y en el que queda a seis)
    for (cx, cz, k) in ((x0, z0, 1), (x1, z0, 3), (x0, z1, 7), (x1, z1, 5)):
        for F in [S + 8 * m for m in range(12)]:
            for (s_, dy) in ((2, 4), (6, 7)):
                antorcha_muro(c, cx, cz, (k + s_) % 8, F + dy, Ya + 24)


def antorcha_muro(c, cx, cz, k, y, ymax):
    """Una antorcha en el muro de una torre redonda, por fuera de su caracol: hacia el sector k (de 45 grados) desde el
    centro, en la celda de aire (a 4 o mas del centro) pegada al primer bloque del muro."""
    if y > ymax:
        return False
    a = k * math.pi / 4
    ux, uz = math.cos(a), math.sin(a)
    prev = None
    t = 3.6
    while t < 8.0:
        x = int(math.floor(cx + 0.5 + ux * t))
        z = int(math.floor(cz + 0.5 + uz * t))
        e = c.get(x, y, z)
        if e not in ("minecraft:air", "#nada"):
            if prev is None:
                return False
            px, pz = prev
            # la celda de aire pegada al muro (de lado, no en diagonal): la de antes o una de las dos de la esquina
            for (qx, qz) in ((px, pz), (x, pz), (px, z)):
                if abs(qx - x) + abs(qz - z) != 1 or c.get(qx, y, qz) != "minecraft:air":
                    continue
                if math.hypot(qx - cx, qz - cz) < 4.0:
                    continue
                dx, dz = qx - x, qz - z
                cara = "east" if dx > 0 else "west" if dx < 0 else "south" if dz > 0 else "north"
                c.pon(qx, y, qz, "antorcha_pared", facing=cara)
                return True
            return False
        prev = (x, z)
        t += 0.25
    return False


def puentes_torres(c):
    """Los tres puentes cubiertos entre torres: de la torre del nordeste del cuerpo a la del nordeste de la muralla de dentro
    (a 337), y de la gran torre a las torres del noroeste y del suroeste del cuerpo (a 385, por encima de la azotea)."""
    x0, x1, z0, z1 = C.CUERPO
    t0, t1, u0, u1 = C.TORRE
    def puerta(xa, ya, za, xb, yb, zb):
        hueco(c, xa, ya, za, xb, yb, zb, suelo="losas_puerto")
        # (si la puerta corta una ventana alta de la torre, la mitad de arriba se vuelve piedra: el dintel)
        for x in range(xa, xb + 1):
            for z in range(za, zb + 1):
                if "ventana_alta_arriba" in c.get(x, yb + 1, z):
                    c.pon(x, yb + 1, z, P)
    puente_cubierto(c, 10848, -4264, 10861, -4264, 337, "x")
    puerta(10845, 338, -4265, 10848, 340, -4263)
    puerta(10862, 338, -4265, 10864, 340, -4263)
    # (el segundo cuerpo de la gran torre va de u0 + 1 a u1 - 1: su muro, dos de grueso)
    puente_cubierto(c, x0, u0, x0, z0 + 7, 385, "z")
    puente_cubierto(c, x0, u1, x0, z1 - 7, 385, "z")
    for (za, zb) in ((u0 + 1, u0 + 3), (z0 + 3, z0 + 6), (u1 - 3, u1 - 1), (z1 - 6, z1 - 3)):
        puerta(x0 - 1, 386, za, x0 + 1, 388, zb)
    c.sitios["puente_torres"] = (x0, 386, (u0 + z0 + 7) // 2)


def dentro(c):
    sala_trono(c)
    alas(c)
    escalera_grande(c)
    torres_cuerpo(c)
    puentes_torres(c)
    postigo(c)
