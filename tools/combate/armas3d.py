"""Las armas de Dark Craft hechas en Blender (parte 13a3; el formulario de los enemigos: "armas muy muy realistas, que no sean
del Minecraft"). Cada arma es una geometria pura (como las de `tools/blender`: `modelos3d.BASE` y lo de aqui, solo math, random y
Vector / Matrix): en el Blender del usuario se arma con `mathutils` para revisarla con vistas, y aqui se escriben sus caras en un
modelo del cargador `darkcraft:poligonos` (el objeto: `models/item/<arma>.json`) con sus texturas pintadas a 128 x 128.

Todas en los ejes del agarre: el centro del puno en (8, 8, 8) (el juego dibuja el objeto movido medio bloque: asi el agarre queda
en el origen), la hoja hacia +z, el filo hacia -y (y el otro filo, +y), el plano de la hoja hacia +-x; en pixeles del modelo (la
mano del caballero los dibuja 1:1 con los suyos: `client/cuerpo/DibujoCuerpo`).

La espada larga: la hoja de seccion de rombo achatado (los biseles hasta los filos) con su acanaladura (el vaceo de los dos
lados, en los dos tercios de arriba de la hoja) que se estrecha poco a poco y acaba en punta; la guarda en cruz (los gavilanes un
poco curvados hacia la hoja, con su remate y el escudete del centro); el puno forrado de cuero (ocho caras, mas gordo en medio) y
el pomo de rueda (el disco con su boton y el remache de la espiga).

    python3 tools/combate/armas3d.py              # los modelos (item) y sus texturas
    python3 tools/combate/armas3d.py --codigo URL  # el codigo que las arma en Blender (para revisarlas)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "tools", "blender"))
import modelos3d as M3  # noqa: E402

ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")
SALIDA = os.path.join(AQUI, "armas")

# los huecos de textura de cada arma (texturas de aqui: textures/block/<nombre>.png)
TEXTURAS = {"espada_larga": {"hoja": "arma_acero_hoja", "guarda": "arma_acero_oscuro", "cuero": "arma_cuero_puno",
                             "pomo": "arma_acero_oscuro"},
            "katana": {"hoja": "arma_katana_hoja", "tsuba": "arma_acero_oscuro", "ito": "arma_tsuka_ito", "oro": "oro_gastado"},
            "daga": {"hoja": "arma_acero_hoja", "guarda": "arma_acero_oscuro", "cuero": "arma_cuero_puno",
                     "pomo": "arma_acero_oscuro"},
            "mandoble": {"hoja": "arma_acero_hoja", "guarda": "arma_acero_oscuro", "cuero": "arma_cuero_puno",
                         "pomo": "arma_acero_oscuro"},
            "lanza": {"hoja": "arma_acero_hoja", "hierro": "arma_acero_oscuro", "asta": "arma_asta_fresno",
                      "cuero": "arma_cuero_puno"}}

CODIGO_GEOMETRIA = r'''
# ---------------------------------------------------------------- las armas
def seccion_hoja(w, t, vaceo, ancho_vaceo=0.36):
    """La seccion de la hoja (en el plano x-y): rombo achatado con biseles hasta los dos filos y, si vaceo > 0, la acanaladura
    en los dos lados (de esa hondura). Diez puntos, de un filo (-y) al otro por +x y de vuelta por -x."""
    b = 0.42 * w            # donde empieza el bisel
    a = ancho_vaceo * w     # lo ancho de la acanaladura
    return [(0.0, -w), (t * 0.92, -b), (t, -a), (t - vaceo, -a * 0.45), (t - vaceo, a * 0.45), (t, a), (t * 0.92, b), (0.0, w),
            (-t * 0.92, b), (-t, a), (-t + vaceo, a * 0.45), (-t + vaceo, -a * 0.45), (-t, -a), (-t * 0.92, -b)]

# la v de cada tramo de la seccion en la textura de la hoja: los biseles (claros, el filo afilado) y lo plano
V_SECCION = [(10.5, 16.0), (8.5, 10.5), (6.5, 8.5), (4.5, 6.5), (6.5, 8.5), (8.5, 10.5), (10.5, 16.0),
             (10.5, 16.0), (8.5, 10.5), (6.5, 8.5), (4.5, 6.5), (6.5, 8.5), (8.5, 10.5), (10.5, 16.0)]

def hoja(P, z0, z1, ancho, grueso, vaceo_z=None, hondo=0.1, punta=3.2, cx=8.0, cy=8.0):
    """La hoja: secciones a lo largo de z (de z0 a z1), cada vez mas estrecha, la acanaladura entre vaceo_z (z_a, z_b) y la
    punta en los ultimos `punta` pixeles."""
    estaciones = [z0, z0 + 0.5]
    if vaceo_z:
        estaciones += [vaceo_z[0], vaceo_z[0] + 0.7, vaceo_z[1] - 0.7, vaceo_z[1]]
    estaciones += [z1 - punta, z1 - punta * 0.45]
    estaciones = sorted(set(round(z, 4) for z in estaciones if z0 <= z <= z1 - punta * 0.45))
    secciones = []
    for z in estaciones:
        f = (z - z0) / (z1 - z0)
        w = ancho * (1.0 - 0.22 * f)                     # se estrecha poco a poco
        if z > z1 - punta:
            s = (z1 - z) / punta
            w *= 0.25 + 0.75 * s
        t = grueso * (1.0 - 0.3 * f)
        v = 0.0
        if vaceo_z and vaceo_z[0] <= z <= vaceo_z[1]:
            v = hondo * min(1.0, (z - vaceo_z[0]) / 0.7, (vaceo_z[1] - z) / 0.7)
        secciones.append((z, seccion_hoja(w, t, v)))
    def u_de(z):
        return 16.0 * (z - z0) / (z1 - z0)
    for (za, sa), (zb, sb) in zip(secciones, secciones[1:]):
        n = len(sa)
        for j in range(n):
            j2 = (j + 1) % n
            pa = [Vector((cx + sa[j][0], cy + sa[j][1], za)), Vector((cx + sa[j2][0], cy + sa[j2][1], za))]
            pb = [Vector((cx + sb[j2][0], cy + sb[j2][1], zb)), Vector((cx + sb[j][0], cy + sb[j][1], zb))]
            v0, v1 = V_SECCION[j]
            pts = [pa[0], pa[1], pb[0], pb[1]]
            uvs = [(u_de(za), v0), (u_de(za), v1), (u_de(zb), v1), (u_de(zb), v0)]
            centro = Vector((cx, cy, (za + zb) / 2))
            cara_hacia(P, pts, uvs, "hoja", (pts[0] + pts[1] + pts[2] + pts[3]) / 4 - centro)
    # la punta: de la ultima seccion a un punto
    zf, sf = secciones[-1]
    tip = Vector((cx, cy, z1))
    n = len(sf)
    for j in range(n):
        j2 = (j + 1) % n
        a = Vector((cx + sf[j][0], cy + sf[j][1], zf))
        b = Vector((cx + sf[j2][0], cy + sf[j2][1], zf))
        v0, v1 = V_SECCION[j]
        cara_hacia(P, [a, b, tip], [(u_de(zf), v0), (u_de(zf), v1), (16.0, (v0 + v1) / 2)], "hoja",
                   (a + b) / 2 - Vector((cx, cy, zf)))
    # la base (contra la guarda)
    z, s = secciones[0]
    cara_hacia(P, [Vector((cx + x, cy + y, z)) for x, y in s], [(0.2 + (x + 0.5), 8 + y) for x, y in s], "hoja",
               (0, 0, -1))

def bloque(P, c, tam, hueco, giro=None):
    """Una caja centrada en c de tam (x, y, z), con las uv de su sitio (16 = la textura); girada `giro` (eje, grados) en c."""
    (cx, cy, cz), (sx, sy, sz) = c, tam
    Q = Pieza()
    caja(Q, (cx - sx / 2, cy - sy / 2, cz - sz / 2), (cx + sx / 2, cy + sy / 2, cz + sz / 2), hueco)
    if giro:
        Q = girada(Q, rot(giro[0], giro[1], c))
    P.extender(Q)

def guarda_cruz(P, z, largo, grueso, ancho, curva, cx=8.0, cy=8.0, hueco="guarda"):
    """La guarda en cruz: los dos gavilanes (a lo largo de y) que se curvan un poco hacia la hoja al final, su remate y el
    escudete del centro (mas ancho en x)."""
    tramos = 5
    for lado in (-1, 1):
        eje = []
        for i in range(tramos + 1):
            s = i / tramos
            y = cy + lado * (0.6 + s * (largo - 0.6))
            eje.append((cx, y, z + curva * s * s))
        radios = [grueso * (1.0 - 0.18 * i / tramos) for i in range(tramos + 1)]
        tubo(P, eje, radios, 6, math.pi / 6, [0.0] * (tramos + 1), hueco,
             v_de=lambda i, t=tramos: 16.0 * i / t, tapa_fin=hueco)
        # el remate de la punta del gavilan
        fy, fz = cy + lado * largo, z + curva
        bloque(P, (cx, fy + lado * 0.15, fz), (grueso * 2.1, 0.5, grueso * 2.1), hueco)
    # el escudete
    bloque(P, (cx, cy, z), (ancho, 1.6, grueso * 2.2), hueco)

def puno(P, z0, z1, rx, ry, cx=8.0, cy=8.0, hueco="cuero"):
    """El puno forrado: ocho caras, mas gordo en medio, de z0 a z1 (la textura del cuero da la vuelta dos veces)."""
    n = 6
    eje = [(cx, cy, z0 + (z1 - z0) * i / n) for i in range(n + 1)]
    gordo = [1.0 + 0.12 * math.sin(math.pi * i / n) for i in range(n + 1)]
    anillos = []
    for i, c in enumerate(eje):
        an = []
        for j in range(8):
            a = 2 * math.pi * (j + 0.5) / 8
            an.append(Vector((c[0] + rx * gordo[i] * math.cos(a), c[1] + ry * gordo[i] * math.sin(a), c[2])))
        anillos.append(an)
    for i in range(n):
        for j in range(8):
            j2 = (j + 1) % 8
            pts = [anillos[i][j], anillos[i][j2], anillos[i + 1][j2], anillos[i + 1][j]]
            ua, ub = (j % 4) * 4.0, (j % 4 + 1) * 4.0
            va, vb = 16.0 * i / n, 16.0 * (i + 1) / n
            cara_hacia(P, pts, [(ua, va), (ub, va), (ub, vb), (ua, vb)], hueco,
                       (pts[0] + pts[1] + pts[2] + pts[3]) / 4 - Vector(eje[i]))

def pomo_rueda(P, z, r, grueso, cx=8.0, cy=8.0, hueco="pomo"):
    """El pomo de rueda: un disco (sus caras planas hacia +-x) con el boton del centro y el remache de la espiga."""
    lados = 12
    def disco(radio, g, hueco_):
        eje = [(cx - g, cy, z), (cx + g, cy, z)]
        tubo(P, eje, [radio, radio], lados, 0.0, [0.0, 0.0], hueco_, v_de=lambda i: 6.0 * i, tapa_ini=hueco_, tapa_fin=hueco_,
             dir_eje=(1, 0, 0), uv_tapa=lambda p, c: (8 + (p - c).y * 4, 8 + (p - c).z * 4))
    disco(r, grueso, hueco)
    disco(r * 0.48, grueso * 1.35, hueco)
    # el remache de la espiga (por detras del pomo)
    bloque(P, (cx, cy, z - r - 0.25), (0.55, 0.55, 0.5), hueco)

def espada_larga():
    """La espada larga: hoja de 16,4 con su acanaladura, guarda en cruz, puno de cuero y pomo de rueda."""
    P = Pieza()
    hoja(P, 9.9, 26.4, 0.95, 0.28, vaceo_z=(10.6, 20.6), hondo=0.11, punta=3.4)
    guarda_cruz(P, 9.55, 3.25, 0.36, 1.2, 0.45)
    puno(P, 5.0, 9.2, 0.5, 0.58)
    pomo_rueda(P, 4.1, 1.0, 0.36)
    return P

# la v de cada punto de la seccion de la katana (el filo, la hira, la shinogi, el shinogi-ji y el mune; y por el otro lado)
V_KATANA = [16.0, 12.0, 8.0, 4.0, 0.0, 4.0, 8.0, 12.0]

def hoja_katana(P, z0, z1, ancho, grueso, sori, kissaki, cx=8.0, cy=8.0, hueco="hoja"):
    """La hoja de la katana: la seccion shinogi-zukuri (ocho puntos: el filo, la hira con el hamon, la shinogi, el shinogi-ji y el
    mune en pico; y lo mismo por el otro lado), de z0 a z1, curvada hacia el lomo (+y) `sori` pixeles en la punta, y el kissaki:
    en los ultimos `kissaki` pixeles la seccion se encoge hacia el lomo en un cuarto de circulo (el filo sube en curva hasta la
    punta, que queda en la linea del lomo)."""
    def seccion(w, t):
        s = 0.35 * w
        return [(0.0, -w), (t * 0.55, -0.45 * w), (t, s), (t * 0.62, 0.84 * w), (0.0, w),
                (-t * 0.62, 0.84 * w), (-t, s), (-t * 0.55, -0.45 * w)]
    estaciones = [z0 + (z1 - kissaki - z0) * i / 8 for i in range(9)]
    estaciones += [z1 - kissaki + kissaki * k / 6 for k in range(1, 6)]
    secciones = []
    for z in estaciones:
        f = (z - z0) / (z1 - z0)
        w = ancho * (1.0 - 0.18 * min(1.0, (z - z0) / (z1 - kissaki - z0)))
        t = grueso * (1.0 - 0.28 * f)
        sec = seccion(w, t)
        if z > z1 - kissaki:
            q = (z - (z1 - kissaki)) / kissaki
            k = math.sqrt(max(0.0, 1.0 - q * q))
            sec = [(x * k, w + (y - w) * k) for x, y in sec]
        yc = cy + sori * f * f
        secciones.append((z, [(cx + x, yc + y) for x, y in sec]))
    def u_de(z):
        return 16.0 * (z - z0) / (z1 - z0)
    for (za, sa), (zb, sb) in zip(secciones, secciones[1:]):
        n = len(sa)
        for j in range(n):
            j2 = (j + 1) % n
            pts = [Vector((sa[j][0], sa[j][1], za)), Vector((sa[j2][0], sa[j2][1], za)),
                   Vector((sb[j2][0], sb[j2][1], zb)), Vector((sb[j][0], sb[j][1], zb))]
            uvs = [(u_de(za), V_KATANA[j]), (u_de(za), V_KATANA[j2]), (u_de(zb), V_KATANA[j2]), (u_de(zb), V_KATANA[j])]
            cm = Vector((sum(p[0] for p in sa) / n, sum(p[1] for p in sa) / n, (za + zb) / 2))
            cara_hacia(P, pts, uvs, hueco, (pts[0] + pts[1] + pts[2] + pts[3]) / 4 - cm)
    # la punta
    zf, sf = secciones[-1]
    yt = cy + sori + ancho * (1.0 - 0.18)
    tip = Vector((cx, yt, z1))
    n = len(sf)
    for j in range(n):
        j2 = (j + 1) % n
        a = Vector((sf[j][0], sf[j][1], zf))
        b = Vector((sf[j2][0], sf[j2][1], zf))
        cara_hacia(P, [a, b, tip], [(u_de(zf), V_KATANA[j]), (u_de(zf), V_KATANA[j2]), (16.0, 2.0)], hueco,
                   (a + b) / 2 - Vector((cx, (sum(p[1] for p in sf) / n), zf)))
    # la base (contra el habaki)
    z, s0 = secciones[0]
    cara_hacia(P, [Vector((x, y, z)) for x, y in s0], [(8 + (x - cx) * 2, 8 + (y - cy) * 2) for x, y in s0], hueco,
               (0, 0, -1))

def tsuba(P, z, rx, ry, grueso, cx=8.0, cy=8.0, hueco="tsuba"):
    """La tsuba: un disco ovalado (de canto a lo largo de la hoja) con su borde (seppa: una lamina dorada a cada lado)."""
    lados = 14
    def disco(a, b, g, z_, h):
        eje = [(cx, cy, z_ - g), (cx, cy, z_ + g)]
        tubo(P, eje, [1.0, 1.0], lados, 0.0, [0.0, 0.0], h, v_de=lambda i: 4.0 * i, tapa_ini=h, tapa_fin=h, dir_eje=(0, 0, 1),
             mover=lambda i, j, q: Vector((cx + (q.x - cx) * a, cy + (q.y - cy) * b, q.z)),
             uv_tapa=lambda p, c: (8 + (p - c).x * 3, 8 + (p - c).y * 3))
    disco(rx, ry, grueso, z, hueco)
    disco(rx * 0.62, ry * 0.62, grueso * 1.6, z, "oro")

def katana():
    """La katana: la hoja curva de 12,5 con su hamon y el kissaki, el habaki dorado, la tsuba ovalada, el fuchi, la tsuka
    forrada de ito (para las dos manos) y el kashira."""
    P = Pieza()
    hoja_katana(P, 9.7, 22.4, 0.62, 0.24, 0.9, 1.9)
    bloque(P, (8.0, 8.05, 10.05), (0.75, 1.5, 0.9), "oro")              # el habaki
    tsuba(P, 9.4, 1.35, 1.2, 0.17)
    bloque(P, (8.0, 8.0, 8.9), (1.08, 1.32, 0.6), "oro")                # el fuchi
    puno(P, 3.8, 8.6, 0.46, 0.58, hueco="ito")
    bloque(P, (8.0, 8.0, 3.55), (1.02, 1.26, 0.5), "oro")               # el kashira
    return P

def daga():
    """La daga: la hoja de 5,2 en rombo, la guarda corta, el puno de cuero y un pomo pequeno."""
    P = Pieza()
    hoja(P, 9.5, 14.7, 0.5, 0.2, punta=1.7)
    guarda_cruz(P, 9.2, 1.55, 0.26, 0.85, 0.18)
    puno(P, 6.2, 9.0, 0.4, 0.46)
    pomo_rueda(P, 5.55, 0.62, 0.26)
    return P

def anillo(P, c, r, grueso, plano, hueco, n=12, lados=5):
    """Un aro (de `grueso` de radio) de radio r alrededor de c, en el plano de los dos ejes de `plano` (p. ej. "xz")."""
    i, j = {"x": 0, "y": 1, "z": 2}[plano[0]], {"x": 0, "y": 1, "z": 2}[plano[1]]
    eje = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        p = list(c)
        p[i] += r * math.cos(a)
        p[j] += r * math.sin(a)
        eje.append(tuple(p))
    tubo(P, eje, [grueso] * (n + 1), lados, 0.0, [0.0] * (n + 1), hueco, v_de=lambda q: 16.0 * q / n, transporte=True)

def torno_z(P, perfil, lados, hueco, cx=8.0, cy=8.0, tapa_ini=None, tapa_fin=None, v0=0.0, v1=16.0):
    """Lo redondo a lo largo de z: el perfil [(z, radio), ...] dando la vuelta alrededor del eje (cx, cy)."""
    eje = [(cx, cy, z) for z, _ in perfil]
    radios = [r for _, r in perfil]
    z0, z1 = perfil[0][0], perfil[-1][0]
    tubo(P, eje, radios, lados, math.pi / lados, [0.0] * len(perfil), hueco, dir_eje=(0, 0, 1),
         v_de=lambda q: v0 + (v1 - v0) * (perfil[q][0] - z0) / (z1 - z0), tapa_ini=tapa_ini, tapa_fin=tapa_fin,
         uv_tapa=lambda p, c: (8 + (p - c).x * 4, 8 + (p - c).y * 4))

def mandoble():
    """El mandoble (como los de los lansquenetes): la hoja larga y ancha de 15 con su acanaladura en la primera mitad, los
    ganchos de parar, el ricasso forrado de cuero, la guarda grande en cruz con los gavilanes curvados y los dos aros de los
    lados, el puno largo de cuero (para las dos manos) y el pomo de pera."""
    P = Pieza()
    hoja(P, 15.2, 30.4, 1.2, 0.3, vaceo_z=(15.9, 24.0), hondo=0.12, punta=3.0)
    # los ganchos (de la base de la hoja hacia fuera y un poco hacia atras)
    for lado in (-1, 1):
        tubo(P, [(8.0, 8.0 + lado * 0.9, 15.1), (8.0, 8.0 + lado * 1.7, 14.95), (8.0, 8.0 + lado * 2.35, 14.55)],
             [0.3, 0.2, 0.06], 6, 0.0, [0.0, 0.0, 0.0], "guarda", v_de=lambda q: 4.0 * q, tapa_ini="guarda")
    bloque(P, (8.0, 8.0, 15.05), (0.72, 2.0, 0.3), "guarda")
    # el ricasso, forrado
    puno(P, 11.5, 15.0, 0.42, 0.98, hueco="cuero")
    # la guarda y sus aros
    guarda_cruz(P, 11.05, 5.0, 0.44, 1.6, 0.9)
    for lado in (-1, 1):
        anillo(P, (8.0 + lado * 1.15, 8.0, 11.75), 0.95, 0.19, "xz", "guarda")
    # el puno (las dos manos) y el pomo de pera
    puno(P, 1.6, 10.7, 0.5, 0.6)
    torno_z(P, [(-0.1, 0.42), (0.2, 0.78), (0.6, 1.0), (1.0, 0.95), (1.35, 0.7), (1.6, 0.55)], 10, "pomo",
            tapa_ini="pomo", tapa_fin="pomo")
    bloque(P, (8.0, 8.0, -0.22), (0.5, 0.5, 0.3), "pomo")
    return P

def hoja_lanza(P, z0, z1, ancho, grueso, cx=8.0, cy=8.0, hueco="hoja"):
    """La hoja de la lanza en forma de hoja de laurel: estrecha junto al cubo, lo mas ancho a un tercio y en punta; la seccion
    en rombo (el nervio en medio y los biseles hasta los filos)."""
    fs = [0.0, 0.08, 0.18, 0.3, 0.42, 0.55, 0.68, 0.8, 0.9]
    secciones = []
    for f in fs:
        z = z0 + (z1 - z0) * f
        w = ancho * max(0.4 * (1 - f), math.sin(math.pi * min(1.0, f ** 0.62)) ** 0.8)
        w = max(w, 0.12)
        t = grueso * (1.0 - 0.55 * f)
        secciones.append((z, seccion_hoja(w, t, 0.0)))
    def u_de(z):
        return 16.0 * (z - z0) / (z1 - z0)
    for (za, sa), (zb, sb) in zip(secciones, secciones[1:]):
        k = len(sa)
        for j in range(k):
            j2 = (j + 1) % k
            pts = [Vector((cx + sa[j][0], cy + sa[j][1], za)), Vector((cx + sa[j2][0], cy + sa[j2][1], za)),
                   Vector((cx + sb[j2][0], cy + sb[j2][1], zb)), Vector((cx + sb[j][0], cy + sb[j][1], zb))]
            v0, v1 = V_SECCION[j]
            uvs = [(u_de(za), v0), (u_de(za), v1), (u_de(zb), v1), (u_de(zb), v0)]
            cara_hacia(P, pts, uvs, hueco, (pts[0] + pts[1] + pts[2] + pts[3]) / 4 - Vector((cx, cy, (za + zb) / 2)))
    zf, sf = secciones[-1]
    tip = Vector((cx, cy, z1))
    k = len(sf)
    for j in range(k):
        j2 = (j + 1) % k
        a = Vector((cx + sf[j][0], cy + sf[j][1], zf))
        b = Vector((cx + sf[j2][0], cy + sf[j2][1], zf))
        v0, v1 = V_SECCION[j]
        cara_hacia(P, [a, b, tip], [(u_de(zf), v0), (u_de(zf), v1), (16.0, (v0 + v1) / 2)], hueco,
                   (a + b) / 2 - Vector((cx, cy, zf)))
    z, s0 = secciones[0]
    cara_hacia(P, [Vector((cx + x, cy + y, z)) for x, y in s0], [(8 + x * 2, 8 + y * 2) for x, y in s0], hueco, (0, 0, -1))

def lanza():
    """La lanza de guerra (unos dos metros): el asta de fresno, el regaton de hierro detras, la atadura de cuero bajo el cubo,
    el cubo de hierro con sus dos anillos y el clavo, y la hoja de laurel con su nervio."""
    P = Pieza()
    torno_z(P, [(-2.5, 0.16), (-2.2, 0.42), (-1.6, 0.6), (-1.25, 0.62)], 8, "hierro", tapa_ini="hierro")
    torno_z(P, [(-1.25, 0.56), (8.0, 0.55), (16.0, 0.53), (24.5, 0.5)], 8, "asta")
    puno(P, 22.3, 24.5, 0.6, 0.6, hueco="cuero")
    torno_z(P, [(24.4, 0.64), (25.6, 0.56), (26.8, 0.44), (27.0, 0.3)], 8, "hierro", tapa_ini="hierro")
    for z in (24.65, 25.6):
        torno_z(P, [(z - 0.18, 0.7), (z + 0.18, 0.7)], 8, "hierro", tapa_ini="hierro", tapa_fin="hierro")
    bloque(P, (8.62, 8.0, 25.1), (0.24, 0.36, 0.36), "hierro")
    hoja_lanza(P, 26.9, 33.7, 1.18, 0.34)
    return P

MODELOS = {"espada_larga": espada_larga, "katana": katana, "daga": daga, "mandoble": mandoble, "lanza": lanza}
'''

# ------------------------------------------------------------------ las texturas (128 x 128)

N = 128


def _ruido(sem, ancho, alto, escala_x, escala_y):
    """Ruido suave (bilineal de una rejilla al azar, que se repite)."""
    r = np.random.default_rng(sem)
    gx, gy = max(1, int(ancho / escala_x)), max(1, int(alto / escala_y))
    g = r.random((gy, gx))
    ys = np.arange(alto) * gy / alto
    xs = np.arange(ancho) * gx / ancho
    y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
    fy, fx = ys - y0, xs - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0 % gy][:, x0 % gx]
    b = g[y0 % gy][:, (x0 + 1) % gx]
    c = g[(y0 + 1) % gy][:, x0 % gx]
    d = g[(y0 + 1) % gy][:, (x0 + 1) % gx]
    return (a * (1 - fx) + b * fx) * (1 - fy[:, None]) + (c * (1 - fx) + d * fx) * fy[:, None]


def tex_hoja():
    """El acero de la hoja: pulido a lo largo (rayas finas que siguen la hoja: la u), mas claro en los biseles del filo (de la v
    85 en adelante: lo afilado, con el filo brillante), algo mas oscuro en la acanaladura (de 36 a 52), con rayones y alguna
    mancha de oxido apenas."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    base = 0.62 + 0.05 * (_ruido(11, N, N, 64, 8) - 0.5)
    rayas = 0.045 * (_ruido(12, N, N, 96, 1.2) - 0.5) + 0.025 * (_ruido(13, N, N, 24, 0.8) - 0.5)
    lum = base + rayas
    # los tramos de la seccion (v en pixeles de 128: 16 = 128)
    vv = v / 8.0
    bisel = vv >= 10.5
    plano = (vv >= 6.5) & (vv < 10.5)
    vaceo = (vv >= 4.5) & (vv < 6.5)
    lum = np.where(bisel, lum + 0.10 + 0.10 * ((vv - 10.5) / 5.5) ** 2, lum)
    lum = np.where(vaceo, lum - 0.09, lum)
    lum = np.where(plano & (vv < 8.0), lum - 0.03, lum)
    # el filo: una linea brillante al final del bisel
    lum = np.where(vv > 15.4, lum + 0.12, lum)
    # rayones: lineas cortas en diagonal
    r = np.random.default_rng(14)
    for _ in range(26):
        x0, y0 = r.integers(0, N), r.integers(0, N)
        largo, ang = r.integers(4, 14), r.uniform(-0.4, 0.4)
        for k in range(largo):
            x, y = int(x0 + k * math.cos(ang)) % N, int(y0 + k * math.sin(ang)) % N
            lum[y, x] += 0.07
    col = np.stack([lum * 0.96, lum * 0.99, lum * 1.05], -1)
    # el oxido, apenas
    oxi = np.clip((_ruido(15, N, N, 20, 20) - 0.82) * 6, 0, 1)[..., None] * 0.35
    col = col * (1 - oxi) + np.array([0.42, 0.27, 0.16]) * oxi
    return np.clip(col, 0, 1)


def tex_acero_oscuro():
    """El acero de la guarda y el pomo: forjado, mas oscuro, con picaduras y los cantos gastados (mas claros)."""
    base = 0.34 + 0.08 * (_ruido(21, N, N, 32, 32) - 0.5) + 0.05 * (_ruido(22, N, N, 6, 6) - 0.5)
    pic = (_ruido(23, N, N, 3, 3) > 0.83) * -0.07
    lum = base + pic
    col = np.stack([lum * 0.98, lum * 1.0, lum * 1.06], -1)
    return np.clip(col, 0, 1)


def tex_cuero():
    """El cuero del puno: tiras enrolladas en diagonal (cada 16 pixeles una costura oscura), con su grano y lo gastado (mas
    claro) en medio de cada tira."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    d = (v + u * 0.45) % 16.0
    tira = np.sin(np.pi * d / 16.0)
    lum = 0.20 + 0.07 * tira + 0.03 * (_ruido(31, N, N, 4, 4) - 0.5) + 0.02 * (_ruido(32, N, N, 40, 40) - 0.5)
    lum = np.where(d < 1.2, lum - 0.07, lum)
    col = np.stack([lum * 1.25, lum * 0.86, lum * 0.62], -1)
    return np.clip(col, 0, 1)


def tex_katana():
    """La hoja de la katana (la v: de 0 a 32 el mune, de 32 a 64 el shinogi-ji, de 64 a 96 la hira y de 96 a 128 lo de cerca del
    filo): el acero pulido azulado con su grano (hada) a lo largo, el shinogi-ji bruñido mas oscuro, el mune claro y el hamon: la
    linea ondulada (midare) entre el acero y el filo templado, blanco y como de escarcha (nie y nioi), que llega al filo
    brillante."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    hada = 0.035 * (_ruido(41, N, N, 40, 1.5) - 0.5) + 0.02 * (_ruido(42, N, N, 9, 0.8) - 0.5)
    lum = 0.6 + hada
    col = np.stack([lum * 0.93, lum * 0.98, lum * 1.06], -1)
    # el mune (lo de arriba) y el shinogi-ji (bruñido, oscuro)
    mune = v < 32
    shin = (v >= 32) & (v < 64)
    col = np.where(mune[..., None], col * 0.9 + 0.05, col)
    col = np.where(shin[..., None], col * 0.62, col)
    # el hamon: la linea, ondulada a lo largo (dos ondas y ruido) entre la hira y el filo
    linea = 100 + 7 * np.sin(u / N * 2 * np.pi * 5) + 4 * np.sin(u / N * 2 * np.pi * 13 + 1.3) + 6 * (_ruido(43, N, N, 10, 128)[0][None, :] - 0.5)
    d = v - linea
    templado = np.clip(d / 3.0 + 0.5, 0, 1)
    nioi = np.exp(-(d / 2.2) ** 2) * 0.22                     # la neblina blanca de la linea
    nie = (_ruido(44, N, N, 1.2, 1.2) > 0.86) * np.exp(-(d / 4.0) ** 2) * 0.25
    blanco = np.array([0.86, 0.88, 0.9])
    hoja_ = (v >= 64)[..., None]
    mezcla = templado[..., None] * 0.55
    col = np.where(hoja_, col * (1 - mezcla) + blanco * mezcla + (nioi + nie)[..., None], col)
    # el filo: brillante en la ultima fila
    col = np.where((v >= 124)[..., None], np.minimum(1.0, col + 0.15), col)
    return np.clip(col, 0, 1)


def tex_tsuka():
    """El ito de la tsuka: la cinta de seda negra azulada cruzada en rombos sobre la piel de raya (samegawa: blanca con
    granitos), cada cinta con su brillo y su sombra donde pasa por debajo de la otra."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    a = (u + v) % 32.0
    b = (u - v) % 32.0
    cinta_a = np.abs(a - 16) < 9.5
    cinta_b = np.abs(b - 16) < 9.5
    same = 0.78 + 0.08 * (_ruido(51, N, N, 1.5, 1.5) - 0.5) + 0.06 * ((_ruido(52, N, N, 2.2, 2.2) > 0.7) * 1.0)
    col = np.stack([same * 0.97, same * 0.95, same * 0.86], -1)
    for cinta, q, enc in ((cinta_a, a, (v // 16) % 2 == 0), (cinta_b, b, (v // 16) % 2 == 1)):
        brillo = 0.13 + 0.07 * np.cos((q - 16) / 9.5 * np.pi / 2) ** 2 + 0.02 * (_ruido(53, N, N, 3, 3) - 0.5)
        seda = np.stack([brillo * 0.8, brillo * 0.86, brillo * 1.25], -1)
        col = np.where((cinta & enc)[..., None], seda, col)
    # donde se cruzan y la otra va encima, la de debajo con su sombra
    for cinta, enc in ((cinta_a, (v // 16) % 2 == 1), (cinta_b, (v // 16) % 2 == 0)):
        sombra = np.stack([np.full((N, N), 0.09), np.full((N, N), 0.1), np.full((N, N), 0.15)], -1)
        col = np.where((cinta & enc & ~(cinta_a & cinta_b))[..., None], sombra * 1.3, col)
    return np.clip(col, 0, 1)


def tex_asta():
    """El asta de fresno: madera clara con la veta larga a lo largo (la v), algun nudo pequeno, lo gastado por las manos mas
    oscuro y brunido en dos sitios."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    veta = 0.06 * (_ruido(61, N, N, 1.6, 60) - 0.5) + 0.03 * (_ruido(62, N, N, 0.8, 18) - 0.5)
    lum = 0.55 + veta + 0.03 * (_ruido(63, N, N, 24, 24) - 0.5)
    # nudos
    r = np.random.default_rng(64)
    for _ in range(3):
        cu, cv = r.uniform(0, N), r.uniform(0, N)
        d = np.sqrt(((u - cu + N / 2) % N - N / 2) ** 2 * 4 + ((v - cv + N / 2) % N - N / 2) ** 2)
        lum = lum - 0.12 * np.exp(-(d / 2.2) ** 2) + 0.03 * np.cos(d * 1.6) * np.exp(-(d / 5) ** 2)
    # lo gastado por las manos (dos franjas a lo largo)
    for c in (0.25, 0.48):
        lum = lum - 0.06 * np.exp(-((v / N - c) / 0.06) ** 2)
    col = np.stack([lum * 1.12, lum * 0.92, lum * 0.66], -1)
    return np.clip(col, 0, 1)


def texturas():
    d = os.path.join(ASSETS, "textures", "block")
    for nombre, f in (("arma_acero_hoja", tex_hoja), ("arma_acero_oscuro", tex_acero_oscuro), ("arma_cuero_puno", tex_cuero),
                      ("arma_katana_hoja", tex_katana), ("arma_tsuka_ito", tex_tsuka), ("arma_asta_fresno", tex_asta)):
        a = (f() * 255 + 0.5).astype(np.uint8)
        Image.fromarray(a, "RGB").convert("RGBA").save(os.path.join(d, nombre + ".png"))


# ------------------------------------------------------------------ los modelos

def _euler_xyz(R):
    """Los angulos (grados) de R = Rx Ry Rz (el orden de los giros de "display" del juego)."""
    from scipy.spatial.transform import Rotation as Rot
    return [round(float(a), 2) for a in Rot.from_matrix(R).as_euler("XYZ", degrees=True)]


def _vista(hoja, plano):
    """El giro que lleva la hoja (+z del modelo) hacia `hoja` y el plano (+x) hacia `plano`."""
    z = np.asarray(hoja, float)
    z /= np.linalg.norm(z)
    x = np.asarray(plano, float) - z * np.dot(plano, z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return np.column_stack([x, y, z])


def _centrado(puntos, R, escala, sube=0.0):
    """La traslacion (pixeles) que deja en el centro lo que ocupa el modelo girado con R y a esa escala (y `sube` mas arriba)."""
    q = (R @ ((np.asarray(puntos, float) - 8.0) * escala).T).T
    c = (q.min(axis=0) + q.max(axis=0)) / 2
    return [round(float(-c[0]), 2), round(float(-c[1] + sube), 2), 0.0]


def display(puntos):
    """Como se ve en cada sitio: en el inventario en diagonal (la punta arriba a la derecha, de rincon a rincon) con el plano de
    cara; en la mano en primera persona, hacia delante y arriba; en el suelo, tumbada de plano; en un marco, como en el
    inventario. Lo que ocupa, en el centro (`puntos`: los del modelo)."""
    Rg = _vista((0.7, 0.7, 0.0), (0, 0, 1))
    Rs = _vista((1.0, 0.0, 0.0), (0, 1, 0))
    gui, suelo = _euler_xyz(Rg), _euler_xyz(Rs)
    primera = _euler_xyz(_vista((-0.25, 0.55, -0.8), (1, 0.2, 0.1)))
    largo = float(np.ptp(np.asarray(puntos, float)[:, 2]))
    eg = round(14.0 / (largo * 0.7071), 3)     # de rincon a rincon del hueco (de -7 a 7, como las espadas del juego)
    ef = eg
    ep = round(min(0.68, 17.0 / largo), 3)     # en primera persona (las largas, mas pequenas: si no, tapan la vista)
    return {
        "gui": {"rotation": gui, "translation": _centrado(puntos, Rg, eg), "scale": [eg, eg, eg]},
        "fixed": {"rotation": gui, "translation": _centrado(puntos, Rg, ef), "scale": [ef, ef, ef]},
        "ground": {"rotation": suelo, "translation": _centrado(puntos, Rs, 0.5, sube=1.0), "scale": [0.5, 0.5, 0.5]},
        "firstperson_righthand": {"rotation": primera, "translation": [1.5, 1.0, -1.0], "scale": [ep, ep, ep]},
        "firstperson_lefthand": {"rotation": primera, "translation": [1.5, 1.0, -1.0], "scale": [ep, ep, ep]},
        "thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
        "thirdperson_lefthand": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
    }


def modelos():
    os.makedirs(SALIDA, exist_ok=True)
    M3.guardar(CODIGO_GEOMETRIA, SALIDA)
    for nombre, huecos in TEXTURAS.items():
        caras = json.load(open(os.path.join(SALIDA, nombre + ".json")))["caras"]
        puntos = [p[:3] for c in caras for p in c["p"]]
        t = {k: "darkcraft:block/" + v for k, v in huecos.items()}
        t["particle"] = t["hoja"] if "hoja" in t else next(iter(t.values()))
        m = {"loader": "darkcraft:poligonos", "render_type": "minecraft:solid", "textures": t, "caras": caras,
             "gui_light": "front", "display": display(puntos)}
        with open(os.path.join(ASSETS, "models", "item", nombre + ".json"), "w", encoding="utf-8") as f:
            json.dump(m, f, separators=(",", ":"))
            f.write("\n")
        print("arma %s: %d caras" % (nombre, len(caras)))


if __name__ == "__main__":
    if "--codigo" in sys.argv:
        url = sys.argv[sys.argv.index("--codigo") + 1]
        print(M3.codigo_blender(CODIGO_GEOMETRIA, "DC_armas", url, TEXTURAS))
    else:
        texturas()
        modelos()
