"""El castillo de la Ciudad Portuaria por debajo (parte 12h4; el plano en `PLAN.md`): los dos sotanos del cuerpo principal —el
primero (el suelo a 289) con las bodegas, los almacenes y el aljibe de pilares bajo el claustro; el segundo (a 281) con las
mazmorras (el pasillo con las celdas de reja, jergones, cadenas y huesos) y la sala del verdugo—, la cripta de la capilla (a
289, con los sarcofagos y las lapidas), las catacumbas en la roca del cerro (a 273: galerias de osarios con nichos de velas
y calaveras, que unen la cripta con las mazmorras) y los atajos que se abren desde un lado (puertas de reja que dan de lo de
abajo a lo de arriba). Los caracoles de las torres de las esquinas bajan hasta el segundo sotano.

Todo lo que se excava lleva su forro de piedra alrededor (`forrar`): paredes, suelos y techos de sillar viejo y de Carcava.

Lo llama `castillo.Castillo.hacer()` despues del anejo (`sotanos(c)`).
"""
import math

import castillo as C
import castillo_dentro as D
from torres import hacia

P, L = C.P, C.L
S = C.S
S1, S2, CAT = 289, 281, 273          # los suelos: el primer sotano, el segundo y las catacumbas


class Excavado:
    """Lo que se excava (las celdas de aire de los sotanos), para forrarlo al final."""

    def __init__(self, c):
        self.c = c
        self.aire = set()

    def hueco(self, xa, ya, za, xb, yb, zb, suelo=None):
        for x in range(min(xa, xb), max(xa, xb) + 1):
            for z in range(min(za, zb), max(za, zb) + 1):
                if suelo:
                    self.c.pon(x, min(ya, yb) - 1, z, suelo)
                for y in range(min(ya, yb), max(ya, yb) + 1):
                    self.c.pon(x, y, z, "minecraft:air")
                    self.aire.add((x, y, z))

    def forrar(self):
        """Pone piedra en todo lo de alrededor de lo excavado que no tenga nada de la obra (lo que era roca del cerro)."""
        c = self.c
        for (x, y, z) in list(self.aire):
            for (dx, dy, dz) in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                q = (x + dx, y + dy, z + dz)
                if q in self.aire:
                    continue
                if c.get(*q) == "#nada" and q[1] <= c.cima(q[0], q[2]):
                    u = C.ruido(*q)
                    c.pon(q[0], q[1], q[2], "carcava_sucia" if u < 0.2 else ("carcava" if u < 0.45 else
                                                                           ("sillar_puerto_musgoso" if u < 0.55 else P)))


def escalera(e, x0, z0, d, ancho, y_arriba, y_abajo, alto=4):
    """Una escalera recta que baja de y_arriba (donde se anda arriba) a y_abajo hacia d: el primer peldano junto a (x0, z0)."""
    c = e.c
    ux, uz = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[d]
    lx, lz = -uz, ux
    hw = ancho // 2
    sube = {"east": "west", "west": "east", "south": "north", "north": "south"}[d]
    n = y_arriba - y_abajo
    for k in range(n):
        y = y_arriba - 1 - k                        # el bloque del peldano (se anda a y + 1... baja de uno en uno)
        for l in range(-hw, hw + 1):
            x, z = x0 + ux * k + lx * l, z0 + uz * k + lz * l
            c.pon(x, y - 1, z, "losas_puerto_escalera", facing=sube, half="bottom", shape="straight")
            e.hueco(x, y, z, x, y + alto - 1, z)
    return x0 + ux * n, z0 + uz * n


def sotano1(e):
    """El primer sotano (el suelo a 289, de 7 de alto): las bodegas y los almacenes en las alas (sin muros, abovedados con
    pilares), el aljibe de pilares bajo la mitad sur del claustro (el agua a 287-288 y un andador alrededor) y la camara del
    tesoro bajo la tesoreria."""
    c = e.c
    x0, x1, z0, z1 = C.CUERPO
    c0, c1, d0, d1 = C.CLAUSTRO
    y0, y1 = S1 + 1, S1 + 6
    # las alas: un anillo de 9 de ancho bajo las alas de arriba
    for (xa, za, xb, zb) in ((x0 + 3, z0 + 3, x1 - 3, d0 - 1), (x0 + 3, d1 + 1, x1 - 3, z1 - 3),
                             (x0 + 3, d0, c0 - 1, d1), (c1 + 1, d0, x1 - 3, d1)):
        e.hueco(xa, y0, za, xb, y1, zb, suelo="losas_puerto")
        # pilares cada 6 (de piedra labrada) que sostienen el suelo de arriba
        for x in range(xa + 3, xb - 1, 6):
            for z in range(za + 3, zb - 1, 6):
                for y in range(y0, y1 + 1):
                    c.pon(x, y, z, L)
                    e.aire.discard((x, y, z))
    # las bodegas (ala del norte) y los almacenes (ala del sur): barriles y sacos contra las paredes
    for x in range(x0 + 5, x1 - 4, 2):
        for z in (z0 + 3, d0 - 1):
            if (x, y0, z) in e.aire:
                c.pon(x, y0, z, "barril", axis="x")
                if C.ruido(x, 3, z) < 0.5:
                    c.pon(x, y0 + 1, z, "barril", axis="x")
                    e.aire.discard((x, y0 + 1, z))
                e.aire.discard((x, y0, z))
        for z in (d1 + 1, z1 - 3):
            if (x, y0, z) in e.aire:
                if C.ruido(x, 4, z) < 0.6:
                    c.pon(x, y0, z, "sacos", facing="north" if z == d1 + 1 else "south")
                else:
                    c.pon(x, y0, z, "caja")
                e.aire.discard((x, y0, z))
    # el aljibe: bajo la mitad sur del claustro, el agua dos por debajo del suelo, pilares cada 4 y el andador alrededor
    za, zb = -4227, d1
    e.hueco(c0, y0, za, c1, y1, zb)
    for x in range(c0, c1 + 1):
        for z in range(za, zb + 1):
            borde = x in (c0, c1) or z in (za, zb)
            if borde:
                c.pon(x, S1, z, "losas_puerto")
            else:
                c.pon(x, S1 - 2, z, "grava")
                c.pon(x, S1 - 1, z, "minecraft:water")
                c.pon(x, S1, z, "minecraft:water")
            if (x - c0) % 4 == 2 and (z - za) % 4 == 2 and not borde:
                for y in range(S1 - 1, y1 + 1):
                    c.pon(x, y, z, "columna_gris", axis="y")
                    e.aire.discard((x, y, z))
    # el pretil del andador y las antorchas en las paredes
    for x in range(c0 + 1, c1):
        for z in (za + 1, zb - 1):
            pass
    for x in range(c0 + 2, c1 - 1, 5):
        c.pon(x, y0 + 2, za, "antorcha_pared", facing="south")
        c.pon(x, y0 + 2, zb, "antorcha_pared", facing="north")
    # el paso del aljibe al anillo (en el lado del oeste) y antorchas en el anillo
    e.hueco(c0 - 3, y0, -4216, c0 - 1, y0 + 2, -4214, suelo="losas_puerto")
    for x in range(x0 + 6, x1 - 5, 8):
        for z in (z0 + 3,):
            if (x, y0 + 2, z) in e.aire:
                c.pon(x, y0 + 2, z, "antorcha_pared", facing="south")
                e.aire.discard((x, y0 + 2, z))
    # la camara del tesoro bajo la tesoreria: tras una reja, arcones del tesoro
    xa, xb, za2, zb2 = 10835, 10839, -4247, -4241
    for z in (za2 + 1, za2 + 3, za2 + 5):
        c.pon(xb, y0, z, "arcon_oro", facing="west", abierto="false", brilla="true")
        e.aire.discard((xb, y0, z))
    c.sitios["aljibe"] = (c0 + 1, y0, za + 1)
    c.sitios["bodegas"] = (x0 + 8, y0, z0 + 6)


def sotano2(e):
    """El segundo sotano (el suelo a 281): el anillo de pasillos de 3 bajo las alas (al que dan los caracoles de las cuatro
    torres), las mazmorras a los dos lados del pasillo del norte (celdas de 4 x 4 con su puerta de reja entre barrotes, el
    jergon, cadenas colgadas, huesos y alguna calavera) y la sala del verdugo junto al pasillo del oeste."""
    c = e.c
    y0, y1 = S2 + 1, S2 + 4
    XA, XB, ZA, ZB = 10788, 10836, -4262, -4194
    for (xa, za, xb, zb) in ((XA, ZA, XB, ZA + 2), (XA, ZB - 2, XB, ZB), (XA, ZA, XA + 2, ZB), (XB - 2, ZA, XB, ZB)):
        e.hueco(xa, y0, za, xb, y1, zb, suelo="losas_puerto")
    celdas = 0
    for x in range(XA + 4, XB - 6, 5):
        for lado in (-1, 1):
            zf = (ZA - 1) if lado < 0 else (ZA + 3)       # la fila de la reja
            za, zb = ((ZA - 5, ZA - 2) if lado < 0 else (ZA + 4, ZA + 7))
            e.hueco(x, y0, za, x + 3, y0 + 3, zb, suelo="losas_puerto")
            cara = "north" if lado < 0 else "south"
            for xx in (x, x + 2, x + 3):
                c.pon(xx, y0, zf, "barrotes")
                c.pon(xx, y0 + 1, zf, "barrotes")
                e.aire.discard((xx, y0, zf))
                e.aire.discard((xx, y0 + 1, zf))
            c.pon(x + 1, y0, zf, "puerta_reja", facing=cara, half="lower", hinge="left", open="false")
            c.pon(x + 1, y0 + 1, zf, "puerta_reja", facing=cara, half="upper", hinge="left", open="false")
            e.aire.discard((x + 1, y0, zf))
            e.aire.discard((x + 1, y0 + 1, zf))
            for xx in (x, x + 1, x + 2, x + 3):
                c.pon(xx, y0 + 2, zf, P)
            # dentro: el jergon junto al fondo, la cadena colgada, huesos y alguna calavera
            zfo = za if lado < 0 else zb
            cosas = [((x, y0, zfo), ("jergon", {"facing": "south" if lado < 0 else "north"})),
                     ((x + 3, y0 + 3, zfo), ("cadena_hierro", {"axis": "y"})),
                     ((x + 3, y0 + 2, zfo), ("cadena_hierro", {"axis": "y"}))]
            if C.ruido(x, 5, zfo) < 0.6:
                cosas.append(((x + 2, y0, zfo), ("monton_huesos", {})))
            if C.ruido(x, 6, zfo) < 0.35:
                cosas.append(((x + 3, y0, zfo - lado), ("calavera", {"facing": cara})))
            for (q, (b, pr)) in cosas:
                c.pon(q[0], q[1], q[2], b, **pr)
                e.aire.discard(q)
            celdas += 1
    # antorchas en los pasillos
    for x in range(XA + 6, XB - 3, 8):
        for (z, f) in ((ZA, "south"), (ZB, "north")):
            q = (x, y0 + 2, z)
            if q in e.aire and c.get(x, y0 + 2, z) == "minecraft:air":
                c.pon(x, y0 + 2, z, "antorcha_pared", facing=f)
                e.aire.discard(q)
    for z in range(ZA + 6, ZB - 3, 8):
        for (x, f) in ((XA, "east"), (XB, "west")):
            q = (x, y0 + 2, z)
            if q in e.aire and c.get(x, y0 + 2, z) == "minecraft:air":
                c.pon(x, y0 + 2, z, "antorcha_pared", facing=f)
                e.aire.discard(q)
    # la sala del verdugo, al este del pasillo del oeste (con su puerta), con la picota, el yunque, cadenas y el brasero
    vx0, vz0, vx1, vz1 = XA + 4, -4228, XA + 12, -4210
    e.hueco(vx0, y0, vz0, vx1, y1, vz1, suelo="losas_puerto")
    for z in range(vz0, vz1 + 1):
        c.pon(XA + 3, y0, z, P) if z != -4219 else None
        c.pon(XA + 3, y0 + 1, z, P) if z != -4219 else None
        for y in range(y0 + 2, y1 + 1):
            c.pon(XA + 3, y, z, P)
    e.hueco(XA + 3, y0, -4219, XA + 3, y0 + 1, -4219)
    for (q, b, pr) in (((vx0 + 3, y0, vz0 + 4), "picota", {"facing": "east"}), ((vx0 + 5, y0, vz0 + 9), "brasero", {}),
                       ((vx0 + 2, y0, vz0 + 13), "yunque", {"facing": "east"})):
        c.pon(q[0], q[1], q[2], b, **pr)
        e.aire.discard(q)
    for z in range(vz0 + 2, vz1 - 1, 5):
        for y in (y1, y1 - 1):
            c.pon(vx1, y, z, "cadena_hierro", axis="y")
            e.aire.discard((vx1, y, z))
    c.sitios["mazmorras"] = (XA + 6, y0, ZA + 1)
    c.sitios["verdugo"] = (vx0 + 2, y0, -4219)
    return celdas


def caracoles(e):
    """Los caracoles de las torres de las esquinas bajan hasta el segundo sotano, con el paso de cada sotano al cuerpo."""
    c = e.c
    x0, x1, z0, z1 = C.CUERPO
    for (cx, cz, k) in ((x0, z0, 1), (x1, z0, 3), (x0, z1, 7), (x1, z1, 5)):
        D.caracol(c, cx, cz, 4.0, S2, S + 7, k_puerta=k, tope=False)
        a = k * math.pi / 4
        ux, uz = math.cos(a), math.sin(a)
        for F in (S2, S1):
            for t in range(0, 11):
                for w in (-1, 0, 1):
                    x = int(math.floor(cx + 0.5 + ux * t - uz * w))
                    z = int(math.floor(cz + 0.5 + uz * t + ux * w))
                    r = math.hypot(x + 0.5 - cx - 0.5, z + 0.5 - cz - 0.5)
                    if r >= 4.0:
                        e.hueco(x, F + 1, z, x, F + 3, z, suelo="losas_puerto")
                    elif t >= 1:
                        pass
        # el anillo de la torre por debajo del suelo: aire (lo forra el forro) para que el caracol tenga hueco
        for dx in range(-6, 7):
            for dz in range(-6, 7):
                r = math.hypot(dx, dz)
                if r < 4.0:
                    for y in range(S2, S + 1):
                        e.aire.add((cx + dx, y, cz + dz)) if c.get(cx + dx, y, cz + dz) == "minecraft:air" else None


def cripta(e):
    """La cripta de la capilla (el suelo a 289): la escalera que baja del presbiterio, la sala abovedada de pilares con los
    sarcofagos en dos filas, lapidas en las paredes, velas y la bajada a las catacumbas."""
    c = e.c
    xa, xb, za, zb = 10733, 10766, -4137, -4127
    y0 = S1 + 1
    e.hueco(xa, y0, za, xb, y0 + 5, zb, suelo="losas_puerto")
    for x in range(xa + 3, xb - 1, 5):
        for z in (za + 3, zb - 3):
            for y in range(y0, y0 + 6):
                c.pon(x, y, z, L)
                e.aire.discard((x, y, z))
    # los sarcofagos (de dos: los pies y la cabecera) en dos filas, mirando al este
    for x in range(xa + 5, xb - 4, 5):
        for z in (za + 1, zb - 1):
            c.pon(x, y0, z, "sarcofago", facing="east", part="foot")
            c.pon(x + 1, y0, z, "sarcofago", facing="east", part="head")
            e.aire.discard((x, y0, z))
            e.aire.discard((x + 1, y0, z))
    for x in range(xa + 2, xb - 1, 4):
        for z, f in ((za, "south"), (zb, "north")):
            pass
    for x in range(xa + 4, xb, 8):
        c.pon(x, y0, (za + zb) // 2, "vela_blanca", velas="3")
        e.aire.discard((x, y0, (za + zb) // 2))
    # la escalera que baja del presbiterio de la capilla (por el lado del sur de la nave, junto a la pared)
    xe, ze = 10760, -4126
    escalera(e, xe, ze, "west", 1, S + 1, y0)
    c.sitios["cripta"] = (xa + 2, y0, (za + zb) // 2)
    return xa, za, zb


def catacumbas(e, cripta_x):
    """Las catacumbas (el suelo a 273): de la cripta (baja por una escalera) a las mazmorras (sube otra), galerias de 3 de ancho
    y 4 de alto con las paredes de osario, nichos con velas y calaveras y salas de cruce."""
    c = e.c
    y0 = CAT + 1
    x0, x1, z0, z1 = C.CUERPO
    # la bajada de la cripta: de su punta del oeste hacia el norte, de 289 a 273
    xb, zb = escalera(e, cripta_x + 1, -4138, "north", 3, S1 + 1, y0)
    # las galerias: hacia el norte y despues al este, hasta debajo del ala del oeste del cuerpo
    pts = [(cripta_x + 1, zb), (cripta_x + 1, -4200), (10793, -4200), (10793, -4232)]
    for (a, b) in zip(pts[:-1], pts[1:]):
        xa_, xb_ = sorted((a[0], b[0]))
        za_, zb_ = sorted((a[1], b[1]))
        e.hueco(xa_ - 1, y0, za_ - 1, xb_ + 1, y0 + 3, zb_ + 1, suelo="losas_puerto")
    # salas de cruce y ramales sin salida con nichos
    for (sx, sz) in ((cripta_x + 1, -4170), (cripta_x + 1, -4200), (10765, -4200)):
        e.hueco(sx - 3, y0, sz - 3, sx + 3, y0 + 4, sz + 3, suelo="losas_puerto")
    for (sx, sz, ex, ez) in ((cripta_x - 2, -4170, cripta_x - 12, -4170), (10765, -4203, 10765, -4214)):
        xa_, xb_ = sorted((sx, ex))
        za_, zb_ = sorted((sz, ez))
        e.hueco(xa_ - 1, y0, za_ - 1, xb_ + 1, y0 + 3, zb_ + 1, suelo="losas_puerto")
    # las paredes de osario: la piedra de las paredes de las galerias, a trechos, es un osario; nichos con velas y calaveras
    osario = []
    for (x, y, z) in list(e.aire):
        if y < y0 or y > y0 + 3:
            continue
        for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y, z + dz)
            if q not in e.aire and c.get(*q) == "#nada" and y <= y0 + 2:
                osario.append(q)
    for q in osario:
        if C.ruido(q[0], q[1] + 11, q[2]) < 0.55:
            c.pon(q[0], q[1], q[2], "osario")
    for (x, y, z) in list(e.aire):
        if y == y0 and C.ruido(x, 21, z) < 0.035:
            c.pon(x, y, z, "vela_blanca", velas=str(1 + int(C.ruido(x, 22, z) * 3)))
            e.aire.discard((x, y, z))
        elif y == y0 and C.ruido(x, 23, z) < 0.02:
            c.pon(x, y, z, "calavera", facing=("north", "south", "east", "west")[int(C.ruido(x, 24, z) * 4) % 4])
            e.aire.discard((x, y, z))
    # la subida al segundo sotano: del final de la galeria hacia el norte (la escalera baja hacia el sur desde lo alto, en
    # z -4241, a la galeria, en -4232) y el rellano de arriba, que da al pasillo del oeste
    escalera(e, 10793, -4240, "south", 3, S2 + 1, y0)
    e.hueco(10791, S2 + 1, -4243, 10794, S2 + 3, -4241, suelo="losas_puerto")
    c.sitios["catacumbas"] = (cripta_x + 1, y0, -4185)


def atajos(e):
    """Los atajos que se abren desde un lado: la puerta de reja entre el rellano de la subida de las catacumbas y el pasillo del
    oeste del segundo sotano."""
    c = e.c
    for (y, h) in ((S2 + 1, "lower"), (S2 + 2, "upper")):
        c.pon(10791, y, -4242, "puerta_reja", facing="east", half=h, hinge="left", open="false")
        e.aire.discard((10791, y, -4242))
    for z in (-4243, -4241):
        for y in (S2 + 1, S2 + 2):
            c.pon(10791, y, z, P)
            e.aire.discard((10791, y, z))


def sotanos(c):
    e = Excavado(c)
    sotano1(e)
    sotano2(e)
    caracoles(e)
    cx, za, zb = cripta(e)
    catacumbas(e, cx)
    atajos(e)
    e.forrar()
