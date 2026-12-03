"""El castillo de la Ciudad Portuaria: el patio de armas, la capilla, el coliseo y el anejo por dentro (parte 12h3; el plano en
`PLAN.md`): **el patio de armas** (jefe 1) delante de la gran torre, enlosado, con la estatua del caballero sobre su pedestal en
medio, braseros y estandartes en la cara de dentro de la muralla; **la capilla** al sur del patio (la nave con contrafuertes,
ventanas de vidrieras, la portada con su puerta tallada, el abside, la azotea almenada con la espadana y la campana; dentro
los bancos, la alfombra, el altar con sus velas, el atril y las aranas); y en el anejo, **el coliseo** (jefe 3: la arena de
arena dorada, el podio con estandartes y braseros, las gradas, el anillo de arcos de fuera en tres pisos, las cuatro entradas,
el palco del norte), **los cuarteles** (dos naves de dos plantas con literas, arcones y armeros), **las cuadras**, **la sala de
guardia** de la puerta del este, el patio de practicas (dianas y armaduras) y los caminos.

Lo llama `castillo.Castillo.hacer()` despues de lo de dentro del cuerpo (`patio(c)`).
"""
import math

import castillo as C
from torres import OPUESTO, hacia

P, L = C.P, C.L
S = C.S


def adoquinar(c, xa, za, xb, zb, y, mat="adoquin_puerto", borde="losas_puerto", solo_libre=True):
    """El suelo enlosado de un rectangulo a la altura y (el bloque), con el borde de losas, sin pisar lo que ya hay."""
    for x in range(xa, xb + 1):
        for z in range(za, zb + 1):
            if solo_libre and c.get(x, y + 1, z) not in ("#nada", "minecraft:air"):
                continue
            g = c.cima(x, z)
            for yy in range(g + 1, y):
                c.pon(x, yy, z, P)
            b = borde if x in (xa, xb) or z in (za, zb) else mat
            c.pon(x, y, z, b)
            for yy in range(y + 1, max(y + 3, g + 1) + 1):
                if c.get(x, yy, z) in ("#nada",):
                    c.pon(x, yy, z, "minecraft:air")


def patio_armas(c):
    """El patio de armas (jefe 1): de la puerta del oeste a la gran torre, enlosado de adoquines con bandas de losas, la estatua
    del caballero sobre su pedestal en medio (con braseros en las esquinas), braseros sobre pedestales alrededor y estandartes
    en la cara de dentro de las torres de la puerta."""
    xa, xb, za, zb = 10724, 10764, -4258, -4150
    for x in range(xa, xb + 1):
        for z in range(za, zb + 1):
            if c.get(x, S + 1, z) not in ("#nada", "minecraft:air"):
                continue
            banda = (x - xa) % 10 == 0 or (z - za) % 12 == 0
            c.pon(x, S, z, "losas_puerto" if banda else "adoquin_puerto")
    t0, t1, u0, u1 = C.TORRE
    zc = (u0 + u1) // 2
    for x in range(xa, t0):
        for z in range(zc - 3, zc + 4):
            if c.get(x, S + 1, z) in ("#nada", "minecraft:air"):
                c.pon(x, S, z, "losas_puerto")
    for z in range(C.PM_Z - 3, zc + 1):
        for x in range(xa - 6, xa + 4):
            if c.get(x, S + 1, z) in ("#nada", "minecraft:air") and c.cima(x, z) <= S:
                c.pon(x, S, z, "losas_puerto")
    # la estatua en medio, sobre su pedestal de tres gradas, con braseros en las esquinas
    sx, sz = 10744, -4200
    for k, r in enumerate((3, 2, 1)):
        for x in range(sx - r, sx + r + 1):
            for z in range(sz - r, sz + r + 1):
                c.pon(x, S + 1 + k, z, L if k < 2 else "sillar_puerto_liso")
    c.pon(sx, S + 4, sz, "estatua_caballero", facing="west")
    for (dx, dz) in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        c.pon(sx + dx, S + 2, sz + dz, "brasero")
    # braseros sobre pedestales alrededor del patio
    for x in range(xa + 4, xb, 12):
        for z in (za + 2, zb - 2):
            c.pon(x, S + 1, z, L)
            c.pon(x, S + 2, z, "brasero")
    c.sitios["patio_armas"] = (sx - 14, S + 1, sz)


def capilla(c):
    """La capilla del castillo, al sur del patio: la nave de 13 x 38 por dentro y 16 de alto, de piedra labrada en las
    esquinas, con contrafuertes, ventanas altas de vidriera de tres luces entre ellos, la portada del oeste (la puerta tallada
    doble con su arco, el escudo y dos estandartes), el abside del este de tres lados, la azotea almenada con la espadana y la
    campana; dentro el suelo ajedrezado, los bancos a los dos lados de la alfombra, el presbiterio de dos gradas con el altar,
    las velas, el atril y el tapiz, y las aranas."""
    xa, xb, za, zb = 10730, 10771, -4140, -4124     # por fuera (los muros de 2)
    H = S + 17
    zc = (za + zb) // 2
    for x in range(xa, xb + 1):
        for z in range(za, zb + 1):
            muro = x in (xa, xa + 1, xb - 1, xb) or z in (za, za + 1, zb - 1, zb)
            g = c.cima(x, z)
            for y in range(g + 1, S):
                c.pon(x, y, z, P)
            c.pon(x, S, z, L if muro else "suelo_ajedrez")
            for y in range(S + 1, H):
                esq = x in (xa, xb) and z in (za, zb)
                c.pon(x, y, z, (L if (esq or y in (S + 1, H - 1)) else P) if muro else "minecraft:air")
            c.pon(x, H, z, P if muro else "losas_puerto")
            if not muro:
                for y in range(H + 1, H + 4):
                    c.pon(x, y, z, "minecraft:air")
    c.azotea(xa, xb, za, zb, H)
    # contrafuertes cada 6 en los lados largos y ventanas de tres luces entre ellos
    for x in range(xa + 4, xb - 6, 7):
        for z, cara in ((za, "north"), (zb, "south")):
            vz = -1 if cara == "north" else 1
            for d in (1, 2):
                for y in range(c.cima(x, z + vz * d) + 1, H - 2 - 4 * (d - 1)):
                    c.pon(x, y, z + vz * d, P)
                c.pon(x, H - 2 - 4 * (d - 1), z + vz * d, f"{L}_escalera", facing=OPUESTO[cara], half="bottom",
                      shape="straight")
            wx = x + 3
            if wx < xb - 3:
                for a in (wx - 1, wx, wx + 1):
                    luz = a != wx
                    for y in range(S + 5, S + 13):
                        c.pon(a, y, z, ("vidriera_azul_panel" if a == wx - 1 else "vidriera_roja_panel") if luz else L)
                        c.pon(a, y, z - vz, "minecraft:air")
                    c.pon(a, S + 13, z, f"{L}_arco" if luz else L, **({"facing": cara} if luz else {}))
    # el abside del este: tres lados (un trapecio) con una ventana en cada uno
    for x in range(xb + 1, xb + 5):
        k = x - xb
        for z in range(za + k, zb - k + 1):
            borde = z in (za + k, zb - k) or x == xb + 4
            for y in range(c.cima(x, z) + 1, S):
                c.pon(x, y, z, P)
            c.pon(x, S, z, L if borde else "suelo_ajedrez")
            for y in range(S + 1, H):
                c.pon(x, y, z, P if borde else "minecraft:air")
            c.pon(x, H, z, P if borde else "losas_puerto")
    for z in range(za + 2, zb - 1):
        for y in range(S + 1, H):
            c.pon(xb, y, z, "minecraft:air") if za + 3 <= z <= zb - 3 else None
            c.pon(xb - 1, y, z, "minecraft:air") if za + 3 <= z <= zb - 3 else None
    for y in range(S + 5, S + 13):
        c.pon(xb + 4, y, zc, "vidriera_ambar_panel")
    c.pon(xb + 4, S + 13, zc, f"{L}_arco", facing="east")
    # la portada del oeste: la puerta doble tallada, las jambas, el arco, el escudo y dos estandartes
    for z in (zc - 2, zc + 2):
        for dy in range(1, 6):
            c.pon(xa, S + dy, z, L)
    for z, bis in ((zc - 1, "left"), (zc + 1, "right")):
        for dy, mitad in ((1, "lower"), (2, "upper")):
            c.pon(xa, S + dy, z, "puerta_iglesia", facing="east", half=mitad, hinge=bis, open="false", powered="false")
            c.pon(xa + 1, S + dy, z, "minecraft:air")
    c.pon(xa, S + 1, zc, L)
    c.pon(xa, S + 2, zc, L)
    c.pon(xa + 1, S + 1, zc, "minecraft:air")
    c.pon(xa + 1, S + 2, zc, "minecraft:air")
    for z in (zc - 1, zc, zc + 1):
        c.pon(xa, S + 3, z, L)
    c.pon(xa, S + 4, zc - 1, f"{L}_escalera", facing="north", half="top", shape="straight")
    c.pon(xa, S + 4, zc + 1, f"{L}_escalera", facing="south", half="top", shape="straight")
    c.pon(xa - 1, S + 7, zc, "escudo_pared", facing="west")
    for dz in (-4, 4):
        c.pon(xa - 1, S + 9, zc + dz, "estandarte_puerto", facing="west")
    # el rellano de delante de la puerta
    for x in range(xa - 3, xa):
        for z in range(zc - 2, zc + 3):
            for y in range(c.cima(x, z) + 1, S):
                c.pon(x, y, z, P)
            c.pon(x, S, z, "losas_puerto")
    # la espadana con su campana sobre el hastial del oeste
    for z in range(zc - 2, zc + 3):
        for y in range(H + 1, H + 9):
            hueco = abs(z - zc) <= 0 and H + 3 <= y <= H + 6
            c.pon(xa, y, z, "minecraft:air" if hueco else L)
    c.pon(xa, H + 6, zc, "cadena_hierro", axis="y")
    c.pon(xa, H + 4, zc, "minecraft:air")
    c.pon(xa, H + 9, zc, "sillar_puerto_liso_muro")
    # dentro: los bancos, la alfombra, las gradas del presbiterio con el altar, las velas, el atril, el tapiz y las aranas
    for x in range(xa + 4, xb - 7, 2):
        for z in range(za + 3, zb - 2):
            if abs(z - zc) <= 1:
                continue
            c.pon(x, S + 1, z, "banco_roble", facing="west")
    for x in range(xa + 2, xb - 5):
        for z in (zc - 1, zc, zc + 1):
            c.pon(x, S + 1, z, "alfombra_roja")
    for k in (0, 1):
        for x in range(xb - 5 + k, xb - 1):
            for z in range(za + 2, zb - 1):
                c.pon(x, S + 1 + k, z, f"{L}_losa" if k == 0 else L, **({"type": "bottom"} if k == 0 else {}))
    for x in range(xb - 5, xb - 1):
        for z in range(za + 2, zb - 1):
            c.pon(x, S + 1, z, L)
    for x in range(xb - 4, xb - 1):
        for z in range(za + 2, zb - 1):
            c.pon(x, S + 2, z, L)
    c.pon(xb - 3, S + 3, zc, "altar_piedra", facing="west")
    for dz in (-2, 2):
        c.pon(xb - 3, S + 3, zc + dz, "candelabro_oro", facing="west")
    c.pon(xb - 5, S + 2, zc + 3, "atril", facing="west")
    for z in range(zc - 1, zc + 2):
        c.pon(xb + 3, S + 8, z, "tapiz_dorado", facing="west")
    for x in range(xa + 8, xb - 4, 10):
        c.pon(x, H - 1, zc, "cadena_hierro", axis="y")
        c.pon(x, H - 2, zc, "arana_oro")
    c.sitios["capilla"] = (xa + 3, S + 1, zc)


def coliseo(c):
    """El coliseo del anejo (jefe 3): elipses de 24 x 16 (la arena) y 42 x 28 (el muro de fuera), el suelo de arena dorada a
    G, el podio de 5 con su pretil, estandartes y braseros, las gradas (escalones que suben hacia fuera hasta 20), el anillo de
    fuera con los arcos de la planta baja (dan a la galeria de debajo de las gradas), arcos ciegos en la segunda y el atico
    con canecillos y almenas, cuatro entradas en los ejes y el palco del norte."""
    cx, cz = 10507, -4262
    G = 254
    ax, bz = 24.0, 16.0
    U_POD, U_GRA, U_FUE = 1.0, 1.08, 1.72
    U_MAX = 1.80
    TOP = G + 24
    for x in range(int(cx - ax * U_MAX) - 2, int(cx + ax * U_MAX) + 3):
        for z in range(int(cz - bz * U_MAX) - 2, int(cz + bz * U_MAX) + 3):
            dx, dz = x + 0.5 - cx, z + 0.5 - cz
            u = math.hypot(dx / ax, dz / bz)
            if u > U_MAX:
                continue
            g = c.cima(x, z)
            ang = math.atan2(dz / bz, dx / ax)
            fuera = hacia(dx / (ax * ax), dz / (bz * bz))
            eje = abs(dx) <= 2.5 or abs(dz) <= 2.5
            for y in range(g + 1, G):
                c.pon(x, y, z, P)
            if u <= U_POD:
                c.pon(x, G, z, "arena_dorada")
                for y in range(G + 1, G + 6):
                    c.pon(x, y, z, "minecraft:air")
                continue
            if u <= U_GRA:
                # el podio: 5 de alto, de piedra labrada arriba, con su pretil
                for y in range(G, G + 5):
                    c.pon(x, y, z, L if y == G + 4 else P)
                c.pon(x, G + 5, z, f"{L}_muro")
                if eje:
                    for y in range(G + 1, G + 7):
                        c.pon(x, y, z, "minecraft:air")
                    c.pon(x, G, z, "arena_dorada")
                continue
            if u <= U_FUE:
                # las gradas: un escalon por cada paso hacia fuera, de G + 5 a G + 19 (con la galeria por debajo, de fuera)
                t = (u - U_GRA) / (U_FUE - U_GRA)
                yt = G + 5 + int(t * 14)
                galeria = u > U_FUE - 0.12
                for y in range(G, yt):
                    c.pon(x, y, z, "minecraft:air" if (galeria and G + 1 <= y <= G + 6) else P)
                if galeria:
                    c.pon(x, G, z, "losas_puerto")
                c.pon(x, yt, z, "sillar_puerto_escalera", facing=fuera, half="bottom", shape="straight")
                for y in range(yt + 1, yt + 4):
                    c.pon(x, y, z, "minecraft:air")
                if eje:
                    # la entrada: un paso de 5 x 6 por debajo de las gradas hasta la arena
                    c.pon(x, G, z, "losas_puerto")
                    for y in range(G + 1, G + 7):
                        c.pon(x, y, z, "minecraft:air")
                    if yt <= G + 7:
                        c.pon(x, G + 7, z, P)
                continue
            # el anillo de fuera: tres pisos (arcos abiertos abajo, arcos ciegos en medio, el atico con canecillos)
            borde = u > U_MAX - 0.05
            for y in range(G, TOP):
                c.pon(x, y, z, L if (y in (G + 8, G + 16) or y == TOP - 1) else P)
            # los arcos: cada 5 a lo largo del anillo (por el angulo), 3 de ancho
            per = ang / (2 * math.pi) * 64
            k = per - math.floor(per)
            if k < 0.45:
                for y in range(G + 1, G + 6 + (1 if k < 0.3 else 0)):
                    c.pon(x, y, z, "minecraft:air")
                c.pon(x, G, z, "losas_puerto")
                if borde:
                    for y in range(G + 10, G + 14):
                        c.pon(x, y, z, "sillar_puerto_musgoso" if y % 2 else "carcava")
            if eje:
                for y in range(G + 1, G + 7):
                    c.pon(x, y, z, "minecraft:air")
                c.pon(x, G, z, "losas_puerto")
            for y in range(TOP, TOP + 3):
                c.pon(x, y, z, "minecraft:air")
            c.pon(x, TOP - 1, z, "losas_puerto" if not borde else P)
            if borde:
                c.pon(x, TOP - 2, z, P)
                if int(per * 2) % 2 == 0:
                    c.pon(x, TOP, z, P)
                    c.pon(x, TOP + 1, z, f"{L}_losa", type="bottom")
    # el anillo enlosado de alrededor (a G: se llega andando a los arcos)
    for x in range(int(cx - ax * 2.1) - 1, int(cx + ax * 2.1) + 2):
        for z in range(int(cz - bz * 2.1) - 1, int(cz + bz * 2.1) + 2):
            dx, dz = x + 0.5 - cx, z + 0.5 - cz
            u = math.hypot(dx / ax, dz / bz)
            if U_MAX < u <= 2.02:
                g = c.cima(x, z)
                for y in range(g + 1, G):
                    c.pon(x, y, z, P)
                c.pon(x, G, z, "losas_puerto" if u > 1.98 else "adoquin_puerto")
                for y in range(G + 1, max(G + 3, g + 1) + 1):
                    if c.get(x, y, z) == "#nada":
                        c.pon(x, y, z, "minecraft:air")
    # los canecillos del atico (la cornisa por fuera)
    for x in range(int(cx - ax * U_MAX) - 3, int(cx + ax * U_MAX) + 4):
        for z in range(int(cz - bz * U_MAX) - 3, int(cz + bz * U_MAX) + 4):
            dx, dz = x + 0.5 - cx, z + 0.5 - cz
            u = math.hypot(dx / ax, dz / bz)
            if U_MAX < u <= U_MAX + 0.05 and c.vacio(x, TOP - 3, z):
                c.pon(x, TOP - 3, z, f"{L}_cornisa", facing=hacia(dx / (ax * ax), dz / (bz * bz)))
    # estandartes en el podio, mirando a la arena, y braseros en su pretil
    for k in range(24):
        a = 2 * math.pi * (k + 0.5) / 24
        x = int(math.floor(cx + math.cos(a) * ax * (U_POD - 0.02)))
        z = int(math.floor(cz + math.sin(a) * bz * (U_POD - 0.02)))
        if abs(x + 0.5 - cx) <= 3 or abs(z + 0.5 - cz) <= 3:
            continue
        hacia_arena = hacia(-math.cos(a), -math.sin(a))
        if k % 2 == 0 and c.vacio(x, G + 4, z) and c.vacio(x, G + 3, z):
            c.pon(x, G + 4, z, "estandarte_puerto", facing=hacia_arena)
        xb_ = int(math.floor(cx + math.cos(a) * ax * (U_POD + 0.04)))
        zb_ = int(math.floor(cz + math.sin(a) * bz * (U_POD + 0.04)))
        if k % 3 == 1:
            c.pon(xb_, G + 5, zb_, L)
            c.pon(xb_, G + 6, zb_, "brasero")
    # el palco del norte: una tribuna sobre las gradas con su dosel de piedra y dos estandartes
    pz = int(cz - bz * 1.45)
    for x in range(cx - 4, cx + 5):
        for z in range(pz - 2, pz + 2):
            for y in range(c.cima(x, z) + 1, G + 13):
                c.pon(x, y, z, P)
            c.pon(x, G + 13, z, "losas_puerto")
            for y in range(G + 14, G + 18):
                c.pon(x, y, z, "minecraft:air")
            c.pon(x, G + 17, z, L)
            c.pon(x, G + 18, z, L)
        c.pon(x, G + 14, pz + 2, f"{L}_muro")
    for x in (cx - 4, cx + 4):
        for z in (pz - 2, pz + 1):
            for y in range(G + 14, G + 17):
                c.pon(x, y, z, "columna_palida", axis="y")
    c.pon(cx, G + 14, pz - 1, "trono_piedra", facing="south")
    for dx in (-2, 2):
        c.pon(cx + dx, G + 17, pz + 2, "estandarte_puerto", facing="south")
    c.sitios["coliseo"] = (cx, G + 1, int(cz + bz * 0.6))
    c.sitios["coliseo_fuera"] = (cx, G + 1, int(cz + bz * 2.2))
    return cx, cz, G


def nave(c, xa, za, xb, zb, base, pisos=2, eje="x", puertas=(), muebles="cuartel"):
    """Una nave de piedra (cuarteles, cuadras, la sala de guardia): los muros de 1, pisos de 6, ventanas de barrotes, el
    suelo de tablas en lo de arriba (con su escalera de mano), la azotea almenada y por dentro sus muebles."""
    H = base + 6 * pisos + 1
    for x in range(xa, xb + 1):
        for z in range(za, zb + 1):
            muro = x in (xa, xb) or z in (za, zb)
            g = c.cima(x, z)
            for y in range(g + 1, base):
                c.pon(x, y, z, P)
            c.pon(x, base, z, L if muro else "losas_puerto")
            for y in range(base + 1, H):
                if muro:
                    esq = x in (xa, xb) and z in (za, zb)
                    c.pon(x, y, z, L if (esq or (y - base) % 6 == 0) else P)
                else:
                    c.pon(x, y, z, "madera_negra" if (y - base) % 6 == 0 else "minecraft:air")
            c.pon(x, H, z, P if muro else "losas_puerto")
            if not muro:
                for y in range(H + 1, H + 4):
                    c.pon(x, y, z, "minecraft:air")
    c.azotea(xa, xb, za, zb, H)
    # las ventanas de barrotes, cada 4, en cada piso
    largo = xb - xa if eje == "x" else zb - za
    for p in range(pisos):
        y = base + 6 * p + 3
        for t in range(3, largo - 2, 4):
            for (x, z) in (((xa + t, za), (xa + t, zb)) if eje == "x" else ((xa, za + t), (xb, za + t))):
                if c.get(x, y, z).startswith("darkcraft:puerta"):
                    continue
                c.pon(x, y, z, "barrotes")
                c.pon(x, y + 1, z, "barrotes")
    # las puertas (herradas) y la escalera de mano a los pisos de arriba
    for (x, z, cara) in puertas:
        c.pon(x, base + 1, z, "puerta_herrada_negra", facing=cara, half="lower", hinge="left", open="false", powered="false")
        c.pon(x, base + 2, z, "puerta_herrada_negra", facing=cara, half="upper", hinge="left", open="false", powered="false")
    lx, lz = (xb - 1, za + 1)
    for y in range(base + 1, H + 1):
        c.pon(lx, y, lz, "escalera_mano_roble", facing="west")
    # los muebles de cada piso
    for p in range(pisos):
        y = base + 6 * p + 1
        if muebles == "cuartel":
            # literas (jergones) contra los muros largos, un arcon a los pies de cada una, una mesa con bancos en medio
            for t in range(2, largo - 2, 3):
                for (x, z, cara) in (((xa + t, za + 1, "south"), (xa + t, zb - 1, "north")) if eje == "x" else
                                     ((xa + 1, za + t, "east"), (xb - 1, za + t, "west"))):
                    if c.vacio(x, y, z) and c.vacio(x, y + 1, z):
                        c.pon(x, y, z, "jergon", facing=cara)
            for t in range(4, largo - 4, 9):
                mx, mz = ((xa + t, (za + zb) // 2) if eje == "x" else ((xa + xb) // 2, za + t))
                c.pon(mx, y, mz, "mesa_roble")
                c.pon(mx + (1 if eje == "x" else 0), y, mz + (0 if eje == "x" else 1), "mesa_roble")
            c.pon(xa + 1, y, (za + zb) // 2 if eje == "x" else zb - 2, "armero", facing="east") if eje == "x" else None
        elif muebles == "cuadras":
            for t in range(2, largo - 1, 3):
                for (x, z) in (((xa + t, za + 1), (xa + t, zb - 1)) if eje == "x" else ((xa + 1, za + t), (xb - 1, za + t))):
                    if c.vacio(x, y, z):
                        c.pon(x, y, z, "fardo_paja", axis="y")
        elif muebles == "guardia":
            mx, mz = (xa + xb) // 2, (za + zb) // 2
            c.pon(mx, y, mz, "mesa_roble")
            for (dx, dz, f) in ((-1, 0, "east"), (1, 0, "west")):
                c.pon(mx + dx, y, mz + dz, "silla_roble", facing=f)
            c.pon(xa + 1, y, za + 1, "armero", facing="south")
            c.pon(xb - 1, y, zb - 1, "barril", axis="y")
    return H


def anejo_dentro(c):
    """El anejo por dentro: el coliseo, los cuarteles al sur, las cuadras junto a la Gran Puerta, la sala de guardia junto a la
    puerta del este, el patio de practicas (dianas y armaduras) y los caminos de adoquines entre las puertas y el coliseo."""
    cx, cz, G = coliseo(c)
    # los cuarteles: dos naves de dos plantas contra la muralla del sur
    nave(c, 10456, -4112, 10518, -4100, G, 2, "x", puertas=((10472, -4112, "north"), (10500, -4112, "north")))
    nave(c, 10526, -4112, 10596, -4100, G, 2, "x", puertas=((10544, -4112, "north"), (10576, -4112, "north")))
    # las cuadras, junto a la Gran Puerta (al norte del camino), con fardos
    nave(c, 10456, -4160, 10476, -4134, G, 1, "z", puertas=((10476, -4146, "east"),), muebles="cuadras")
    # la sala de guardia de la puerta del este
    nave(c, 10560, -4176, 10576, -4160, C.DECK - 1, 1, "z", puertas=((10568, -4176, "north"),), muebles="guardia")
    # el patio de practicas: dianas (fardos con su escudo) y armaduras de madera, al sur del coliseo
    adoquinar(c, 10537, -4225, 10567, -4211, G, mat="tierra", borde="losas_puerto")
    for k, x in enumerate(range(10540, 10566, 5)):
        c.pon(x, G + 1, -4222, "armadura", facing="north")
        c.pon(x, G + 1, -4214, "fardo_paja", axis="y")
        c.pon(x, G + 2, -4214, "fardo_paja", axis="y")
        c.pon(x, G + 2, -4215, "escudo_roto", facing="north")
    # los caminos: de la Gran Puerta al coliseo y a la puerta del este, de adoquines con borde de losas
    c.camino([(10453.5, C.GRAN_PUERTA_Z + 0.5), (10507.5, C.GRAN_PUERTA_Z + 0.5), (10507.5, cz + 16 * 1.8 + 1)], 5, y=G + 1)
    c.camino([(10507.5, C.GRAN_PUERTA_Z + 0.5), (10560.5, -4192.5), (10575.5, C.PM_Z + 0.5)], 5, y=G + 1)
    c.camino([(10507.5, C.GRAN_PUERTA_Z + 0.5), (10507.5, -4113.5)], 5, y=G + 1)


def patio(c):
    patio_armas(c)
    capilla(c)
    anejo_dentro(c)
