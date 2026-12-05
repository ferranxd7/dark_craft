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
                      "cuero": "arma_cuero_puno"},
            "hacha": {"hoja": "arma_acero_hoja", "hierro": "arma_acero_oscuro", "asta": "arma_asta_fresno",
                      "cuero": "arma_cuero_puno"},
            "maza": {"hierro": "arma_acero_oscuro", "hoja": "arma_acero_hoja", "cuero": "arma_cuero_puno"},
            "escudo": {"cara": "arma_escudo", "dorso": "arma_escudo_dorso", "hierro": "arma_acero_oscuro",
                       "cuero": "arma_cuero_puno"},
            # (las del pueblo, parte 13d1)
            "cuchilla": {"hoja": "arma_acero_viejo", "madera": "arma_madera_vieja", "laton": "oro_gastado",
                         "hierro": "arma_acero_oscuro"},
            "hoz": {"hoja": "arma_acero_viejo", "madera": "arma_madera_vieja", "hierro": "arma_acero_oscuro"},
            "garrote": {"nudosa": "arma_garrote", "hierro": "arma_acero_oscuro"},
            "antorcha_brea": {"madera": "arma_madera_vieja", "trapo": "antorcha_trapo", "llama": "arma_llamarada"},
            "horca": {"asta": "arma_madera_vieja", "hierro": "arma_acero_viejo"},
            # (las de los tiradores, parte 13e1)
            "ballesta": {"madera": "arma_nogal", "hierro": "arma_acero_oscuro", "hueso": "hueso", "cuerda": "cuerda_trenzada"},
            "ballesta_armada": {"madera": "arma_nogal", "hierro": "arma_acero_oscuro", "hueso": "hueso",
                                "cuerda": "cuerda_trenzada", "asta": "arma_asta_fresno", "punta": "arma_acero_viejo",
                                "aleta": "arma_cuero_puno"},
            "arco_largo": {"madera": "arma_tejo", "hueso": "hueso", "cuero": "arma_cuero_puno", "cuerda": "cuerda_trenzada"}}
_BALLESTA = {"madera": "arma_nogal", "hierro": "arma_acero_oscuro", "hueso": "hueso", "cuerda": "cuerda_trenzada"}
_ARCO = {"madera": "arma_tejo", "hueso": "hueso", "cuero": "arma_cuero_puno", "cuerda": "cuerda_trenzada"}
TEXTURAS.update({
    # (parte 13e2) armar la ballesta, el arco tensado, la flecha y el virote
    "ballesta_tensando": dict(_BALLESTA), "ballesta_cebada": dict(_BALLESTA),
    "arco_largo_0": dict(_ARCO), "arco_largo_1": dict(_ARCO), "arco_largo_2": dict(_ARCO), "arco_largo_3": dict(_ARCO),
    "flecha": {"asta": "arma_asta_fresno", "hueso": "hueso", "pluma": "arma_plumas", "punta": "arma_acero_viejo"},
    "virote": {"asta": "arma_asta_fresno", "punta": "arma_acero_viejo", "aleta": "arma_cuero_puno"},
    # (parte 13f1) las del verdugo y el carcelero
    "hacha_verdugo": {"hoja": "arma_acero_viejo", "hierro": "arma_acero_oscuro", "asta": "arma_madera_vieja",
                      "cuero": "arma_cuero_puno"},
    "espada_verdugo": {"hoja": "arma_hoja_verdugo", "guarda": "arma_acero_oscuro", "cuero": "arma_cuero_puno",
                       "pomo": "arma_acero_oscuro"},
    "porra": {"madera": "arma_madera_vieja", "hierro": "arma_acero_oscuro", "cuero": "arma_cuero_puno"},
    "bracamarte": {"hoja": "arma_acero_viejo", "guarda": "arma_acero_oscuro", "cuero": "arma_cuero_puno",
                   "pomo": "arma_acero_oscuro"},
    "farol_carcelero": {"hierro": "arma_acero_oscuro", "cuerno": "arma_cuerno"},
    # (parte 13h1) la alabarda del caballero gigante
    "alabarda": {"hoja": "arma_acero_viejo", "hierro": "arma_acero_oscuro", "asta": "arma_asta_fresno",
                 "cuero": "arma_cuero_puno"},
    # (parte 13i1) la guadana del Segador
    "guadana": {"hoja": "arma_acero_viejo", "hierro": "arma_acero_oscuro", "asta": "arma_madera_vieja",
                "cuero": "arma_cuero_puno"},
})
# (los que no salen en la pestana ni se pueden coger: los otros dibujos de un arma, para las "overrides")
VARIANTES = {"ballesta_armada", "ballesta_tensando", "ballesta_cebada", "arco_largo_0", "arco_largo_1", "arco_largo_2",
             "arco_largo_3"}
# (las que se dibujan recortadas: la llama de la antorcha)
RECORTADAS = {"antorcha_brea"}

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

def hoja_hacha(P, borde, hondo, grueso, cx=8.0, cy=8.0, hueco="hoja", filas=7, cols=6):
    """La hoja del hacha hacia -y: `borde(u)` da (z de abajo, z de arriba) a cada hondura u (0 junto al ojo, 1 en el filo); la
    hondura llega a `hondo` del eje en medio del filo y algo menos en las puntas (el filo curvo) y el grueso baja hasta el filo
    (los biseles: la v de la textura de la hoja, de 4 junto al ojo a 16 en el filo)."""
    def punto(i, j, lado):
        u, w = i / filas, j / cols
        za, zb = borde(u)
        z = za + (zb - za) * w
        prof = 0.86 + 0.14 * math.sin(math.pi * w)
        y = cy - 0.6 - (hondo - 0.6) * u * (prof if u > 0 else 1.0)
        t = grueso * (1.0 - 0.85 * u ** 1.4)
        return Vector((cx + lado * t, y, z))
    zs = [z for i in range(filas + 1) for z in borde(i / filas)]
    z_min, z_max = min(zs), max(zs)
    def uv(p, i):
        return (16.0 * (p.z - z_min) / (z_max - z_min), 4.0 + 12.0 * i / filas)
    for i in range(filas):
        for j in range(cols):
            for lado in (-1, 1):
                pts = [punto(i, j, lado), punto(i, j + 1, lado), punto(i + 1, j + 1, lado), punto(i + 1, j, lado)]
                cara_hacia(P, pts, [uv(pts[0], i), uv(pts[1], i), uv(pts[2], i + 1), uv(pts[3], i + 1)], hueco, (lado, 0, 0))
        # el canto de abajo (la barba) y el de arriba
        for j, signo in ((0, -1), (cols, 1)):
            pts = [punto(i, j, -1), punto(i, j, 1), punto(i + 1, j, 1), punto(i + 1, j, -1)]
            cara_hacia(P, pts, [(0.5, 4.0 + 12.0 * i / filas), (1.5, 4.0 + 12.0 * i / filas),
                                (1.5, 4.0 + 12.0 * (i + 1) / filas), (0.5, 4.0 + 12.0 * (i + 1) / filas)], hueco, (0, 0, signo))
    # el filo
    for j in range(cols):
        pts = [punto(filas, j, -1), punto(filas, j, 1), punto(filas, j + 1, 1), punto(filas, j + 1, -1)]
        cara_hacia(P, pts, [(16.0 * j / cols, 15.6), (16.0 * j / cols, 16.0), (16.0 * (j + 1) / cols, 16.0),
                            (16.0 * (j + 1) / cols, 15.6)], hueco, (0, -1, 0))

def hacha():
    """El hacha de guerra barbuda (de una mano): el mango de fresno con el puno de cuero y el remate, el ojo de hierro con su
    cuna, la hoja con la barba que baja por el mango (el filo curvo, en bisel) y el pico de atras."""
    P = Pieza()
    torno_z(P, [(3.2, 0.3), (3.5, 0.62), (4.0, 0.58), (4.3, 0.5)], 8, "hierro", tapa_ini="hierro")
    torno_z(P, [(4.3, 0.5), (12.0, 0.5), (19.0, 0.46), (22.6, 0.43)], 8, "asta", tapa_fin="asta")
    puno(P, 4.6, 11.0, 0.52, 0.56, hueco="cuero")
    # el ojo (alrededor del mango) y la cuna de arriba
    bloque(P, (8.0, 8.1, 20.9), (1.3, 1.7, 2.8), "hierro")
    bloque(P, (8.0, 8.0, 22.45), (0.5, 0.5, 0.3), "hierro")
    # la hoja: arriba casi recta y la punta de arriba que sube un poco; abajo la barba, que baja junto al filo (curva)
    def borde(u):
        return (19.6 - 3.6 * u ** 2.2, 22.1 + 1.4 * u ** 2.0)
    hoja_hacha(P, borde, 4.8, 0.36)
    # el pico de atras
    tubo(P, [(8.0, 8.9, 20.9), (8.0, 9.9, 20.8), (8.0, 10.9, 20.5)], [0.5, 0.32, 0.06], 6, math.pi / 6, [0.0] * 3, "hierro",
         v_de=lambda q: 4.0 * q, tapa_ini="hierro")
    return P

def maza():
    """La maza de pestanas (de una mano): el mango de hierro con el puno de cuero y el pomo, el collar y la cabeza de seis
    pestanas en punta con el remate de arriba."""
    P = Pieza()
    torno_z(P, [(2.6, 0.3), (2.9, 0.68), (3.4, 0.6), (3.7, 0.45)], 8, "hierro", tapa_ini="hierro")
    torno_z(P, [(3.7, 0.45), (12.0, 0.45), (17.2, 0.42)], 8, "hierro")
    puno(P, 4.4, 11.0, 0.5, 0.55, hueco="cuero")
    torno_z(P, [(16.4, 0.5), (16.7, 0.8), (17.3, 0.8), (17.6, 0.55)], 8, "hierro", tapa_ini="hierro", tapa_fin="hierro")
    # el alma de la cabeza
    torno_z(P, [(17.4, 0.62), (19.5, 0.7), (21.8, 0.6)], 8, "hierro", tapa_fin="hierro")
    # las seis pestanas: cada una un perfil (radio, z) de grueso 0,36, girada alrededor del eje
    perfil = [(0.5, 17.2), (1.6, 17.9), (2.35, 18.9), (2.35, 20.4), (1.7, 21.6), (0.5, 22.1)]
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6
        ca, sa = math.cos(a), math.sin(a)
        # el plano de la pestana: radial (ca, sa) y z; el grueso hacia (-sa, ca)
        for lado in (-1, 1):
            pts = [Vector((8.0 + r * ca - lado * 0.18 * sa, 8.0 + r * sa + lado * 0.18 * ca, z)) for r, z in perfil]
            uvs = [(4.0 + r * 4.0, (z - 17.2) * 3.2) for r, z in perfil]
            for t in range(1, len(pts) - 1):
                cara_hacia(P, [pts[0], pts[t], pts[t + 1]], [uvs[0], uvs[t], uvs[t + 1]], "hoja", (-lado * sa, lado * ca, 0))
        # el canto de la pestana
        for (r0, z0), (r1, z1) in zip(perfil, perfil[1:]):
            q = [Vector((8.0 + r0 * ca + l * 0.18 * sa, 8.0 + r0 * sa - l * 0.18 * ca, z0)) for l in (1, -1)] + \
                [Vector((8.0 + r1 * ca - l * 0.18 * sa, 8.0 + r1 * sa + l * 0.18 * ca, z1)) for l in (1, -1)]
            fuera = Vector((ca * (z1 - z0), sa * (z1 - z0), -(r1 - r0)))
            cara_hacia(P, [q[0], q[1], q[2], q[3]], [(14.0, z0 * 0.5 % 16), (16.0, z0 * 0.5 % 16), (16.0, z1 * 0.5 % 16),
                                                     (14.0, z1 * 0.5 % 16)], "hoja", fuera)
    torno_z(P, [(21.8, 0.55), (22.4, 0.62), (23.2, 0.35), (23.6, 0.05)], 8, "hierro")
    return P

def escudo():
    """El escudo de caballero (en el brazo izquierdo: su cara hacia el +x de la mano, su arriba hacia el +z, a lo largo del
    antebrazo el y): las tablas abombadas con la cara pintada (el campo, la bordura y el arbol aureo) y el dorso de madera, el
    canto, el reborde de hierro y las dos correas que lo sujetan al antebrazo."""
    P = Pieza()
    x0, grueso, bulto = 10.3, 0.55, 0.8
    yc, ancho, z_arriba, z_recto, z_punta = 10.0, 5.6, 14.2, 8.6, 0.4
    def media(z):
        if z >= z_recto:
            return ancho
        q = (z_recto - z) / (z_recto - z_punta)
        return ancho * math.sqrt(max(0.0, 1.0 - q * q))
    def abombado(y, z):
        a = (y - yc) / ancho
        b = (z - (z_arriba + z_punta) / 2) / ((z_arriba - z_punta) / 2)
        return bulto * max(0.0, 1.0 - 0.55 * a * a - 0.45 * b * b)
    filas, cols = 12, 8
    zs = [z_punta + (z_arriba - z_punta) * i / filas for i in range(filas + 1)]
    def punto(i, j, cara):
        z = zs[i]
        w = media(z)
        y = yc - w + 2 * w * j / cols
        x = x0 + abombado(y, z) + (grueso if cara else 0.0)
        return Vector((x, y, z))
    def uv(p):
        return (16.0 * (p.y - (yc - ancho)) / (2 * ancho), 16.0 * (z_arriba - p.z) / (z_arriba - z_punta))
    for i in range(filas):
        for j in range(cols):
            for cara, hueco, signo in ((True, "cara", 1), (False, "dorso", -1)):
                pts = [punto(i, j, cara), punto(i, j + 1, cara), punto(i + 1, j + 1, cara), punto(i + 1, j, cara)]
                if (pts[0] - pts[1]).length < 1e-4:
                    pts = [pts[0], pts[2], pts[3]]
                uvs = [uv(p) for p in pts]
                if not cara:
                    uvs = [(16.0 - u, v) for u, v in uvs]
                cara_hacia(P, pts, uvs, hueco, (signo, 0, 0))
    # el canto (de la cara al dorso) por todo el contorno
    contorno = [(i, 0) for i in range(filas, -1, -1)] + [(0, j) for j in range(1, cols + 1)] + \
        [(i, cols) for i in range(1, filas + 1)] + [(filas, j) for j in range(cols - 1, 0, -1)]
    for (i0, j0), (i1, j1) in zip(contorno, contorno[1:] + contorno[:1]):
        a, b = punto(i0, j0, True), punto(i1, j1, True)
        c, d = punto(i1, j1, False), punto(i0, j0, False)
        if (a - b).length < 1e-4:
            continue
        medio = (a + b) / 2
        fuera = Vector((0.0, medio.y - yc, medio.z - (z_arriba + z_punta) / 2))
        cara_hacia(P, [a, b, c, d], [(0.0, 0.0), (2.0, 0.0), (2.0, 1.0), (0.0, 1.0)], "dorso", fuera)
    # el reborde de hierro (un tubo por el contorno de la cara)
    eje = []
    for (i, j) in contorno + contorno[:1]:
        p = punto(i, j, True)
        eje.append((p.x - grueso * 0.45, p.y, p.z))
    tubo(P, eje, [0.36] * len(eje), 5, 0.0, [0.0] * len(eje), "hierro", v_de=lambda q: 16.0 * q / len(eje), transporte=True)
    # las correas del antebrazo (por dentro)
    for y in (7.4, 12.0):
        bloque(P, (x0 - 0.15, y, 8.0), (0.3, 1.1, 5.2), "cuero")
    return P


# ---------------------------------------------------------------- las del pueblo (parte 13d1: las del aldeano enloquecido)
def hoja_plana(P, z0, z1, y_lomo, y_filo, grueso, hueco="hoja", filas=6, cols=6, cx=8.0, cy=8.0, punta=0.0):
    """Una hoja plana y ancha (la de la cuchilla): del lomo (y_lomo, recto y gordo) al filo (y_filo: el bisel en el ultimo
    tercio, afilado), de z0 a z1; `punta`: lo que se recorta la esquina de abajo del final (en diagonal)."""
    def punto(i, j, lado):
        u, w = i / filas, j / cols
        y = y_lomo + (y_filo - y_lomo) * u
        z = z0 + (z1 - z0) * w
        if punta and w > 0.5:
            z -= punta * max(0.0, u - 0.3) / 0.7 * (w - 0.5) * 2
        t = grueso * (1.0 if u < 0.62 else max(0.05, 1.0 - (u - 0.62) / 0.38))
        return Vector((cx + lado * t, y, z))
    def uv(i, j):
        return (16.0 * j / cols, 4.0 + 12.0 * i / filas)
    for i in range(filas):
        for j in range(cols):
            for lado in (-1, 1):
                pts = [punto(i, j, lado), punto(i, j + 1, lado), punto(i + 1, j + 1, lado), punto(i + 1, j, lado)]
                cara_hacia(P, pts, [uv(i, j), uv(i, j + 1), uv(i + 1, j + 1), uv(i + 1, j)], hueco, (lado, 0, 0))
    for j in range(cols):
        for i, signo, v0, v1 in ((0, 1, 0.5, 1.5), (filas, -1, 15.6, 16.0)):
            pts = [punto(i, j, -1), punto(i, j, 1), punto(i, j + 1, 1), punto(i, j + 1, -1)]
            cara_hacia(P, pts, [(16.0 * j / cols, v0), (16.0 * j / cols, v1), (16.0 * (j + 1) / cols, v1),
                                (16.0 * (j + 1) / cols, v0)], hueco, (0, signo, 0))
    for i in range(filas):
        for j, signo in ((0, -1), (cols, 1)):
            pts = [punto(i, j, -1), punto(i, j, 1), punto(i + 1, j, 1), punto(i + 1, j, -1)]
            cara_hacia(P, pts, [(0.5, 4.0 + 12.0 * i / filas), (1.5, 4.0 + 12.0 * i / filas),
                                (1.5, 4.0 + 12.0 * (i + 1) / filas), (0.5, 4.0 + 12.0 * (i + 1) / filas)], hueco, (0, 0, signo))

def cuchilla():
    """La cuchilla de carnicero: el mango de madera vieja con tres remaches de laton, la virola y la hoja ancha y rectangular
    (el lomo recto y gordo, el filo en bisel abajo y la esquina de la punta algo comida), vieja, manchada y con oxido."""
    P = Pieza()
    torno_z(P, [(4.0, 0.36), (4.3, 0.5), (6.0, 0.52), (8.0, 0.55), (10.0, 0.52), (10.6, 0.48)], 8, "madera", tapa_ini="madera")
    for z in (5.4, 7.5, 9.6):
        bloque(P, (8.0, 8.0, z), (1.18, 0.32, 0.32), "laton")
    torno_z(P, [(10.4, 0.6), (11.1, 0.58)], 8, "hierro", tapa_ini="hierro", tapa_fin="hierro")
    hoja_plana(P, 10.9, 19.8, 8.75, 3.6, 0.24, punta=0.9)
    return P

def hoz():
    """La hoz: el mango de madera vieja, la virola y la hoja en media luna en el plano del mango (sube del mango, se curva
    hacia un lado y vuelve con la punta hacia abajo; el filo, por dentro de la curva, y el lomo por fuera)."""
    P = Pieza()
    torno_z(P, [(3.6, 0.42), (4.0, 0.52), (8.0, 0.56), (10.8, 0.5), (11.2, 0.46)], 8, "madera", tapa_ini="madera")
    torno_z(P, [(11.0, 0.55), (12.0, 0.5)], 8, "hierro", tapa_ini="hierro", tapa_fin="hierro")
    yc, zc, R = 8.0 - 3.3, 12.6, 3.45
    n = 12
    th0, th1 = math.radians(-8), math.radians(222)
    def borde(k, lado, filo):
        th = th0 + (th1 - th0) * k / n
        f = k / n
        w = 1.2 * (1.0 - f) ** 0.8 + 0.04
        r = R + (-0.75 * w if filo else 0.25 * w)
        t = (0.03 if filo else 0.17 * (1.0 - 0.5 * f))
        return Vector((8.0 + lado * t, yc + r * math.cos(th), zc + r * math.sin(th)))
    for k in range(n):
        u0, u1 = 16.0 * k / n, 16.0 * (k + 1) / n
        for lado in (-1, 1):
            pts = [borde(k, lado, False), borde(k + 1, lado, False), borde(k + 1, lado, True), borde(k, lado, True)]
            cara_hacia(P, pts, [(u0, 4.0), (u1, 4.0), (u1, 16.0), (u0, 16.0)], "hoja", (lado, 0, 0))
        for filo, v0, v1 in ((False, 0.5, 1.5), (True, 15.6, 16.0)):
            pts = [borde(k, -1, filo), borde(k, 1, filo), borde(k + 1, 1, filo), borde(k + 1, -1, filo)]
            th = th0 + (th1 - th0) * (k + 0.5) / n
            fuera = (0, math.cos(th) * (-1 if filo else 1), math.sin(th) * (-1 if filo else 1))
            cara_hacia(P, pts, [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], "hoja", fuera)
    return P

def _radio_en(perfil, z):
    for (za, ra), (zb, rb) in zip(perfil, perfil[1:]):
        if za <= z <= zb:
            return ra + (rb - ra) * (z - za) / (zb - za)
    return perfil[-1][1]

def garrote():
    """El garrote: un palo nudoso de roble que engorda hacia la cabeza, con nudos y clavos de hierro clavados en lo gordo."""
    P = Pieza()
    perfil = [(2.6, 0.3), (3.0, 0.62), (3.5, 0.6), (4.0, 0.5), (8.0, 0.55), (11.5, 0.66), (13.5, 0.85), (15.5, 1.08),
              (17.0, 1.25), (18.5, 1.36), (20.0, 1.42), (21.2, 1.36), (22.0, 1.12), (22.5, 0.7), (22.75, 0.2)]
    torno_z(P, perfil, 9, "nudosa", tapa_ini="nudosa")
    # los nudos (bultos) y los clavos
    for z, a, nudo in ((12.6, 40, True), (16.2, 200, True), (19.4, 310, True), (15.2, 20, False), (16.6, 140, False),
                       (17.8, 260, False), (18.9, 60, False), (19.6, 200, False), (20.4, 320, False), (17.2, 330, False),
                       (19.1, 110, False), (21.0, 240, False), (14.4, 280, False)):
        r = _radio_en(perfil, z)
        ang = math.radians(a)
        ca, sa = math.cos(ang), math.sin(ang)
        if nudo:
            tubo(P, [(8.0 + (r - 0.25) * ca, 8.0 + (r - 0.25) * sa, z - 0.4), (8.0 + (r + 0.12) * ca, 8.0 + (r + 0.12) * sa, z),
                     (8.0 + (r - 0.25) * ca, 8.0 + (r - 0.25) * sa, z + 0.4)], [0.2, 0.42, 0.2], 6, 0.0, [0.0] * 3, "nudosa",
                 v_de=lambda q: 4.0 * q, tapa_ini="nudosa", tapa_fin="nudosa")
        else:
            tubo(P, [(8.0 + (r - 0.1) * ca, 8.0 + (r - 0.1) * sa, z), (8.0 + (r + 0.6) * ca, 8.0 + (r + 0.6) * sa, z + 0.08)],
                 [0.11, 0.03], 4, 0.0, [0.0, 0.0], "hierro", v_de=lambda q: 4.0 * q, tapa_ini="hierro")
            bloque(P, (8.0 + (r + 0.02) * ca, 8.0 + (r + 0.02) * sa, z), (0.3, 0.3, 0.3), "hierro")
    return P

def llama_z(P, cx, cy, z0, ancho, alto, hueco="llama"):
    """Una llama a lo largo de z (la de la antorcha): tres planos que se cruzan, por las dos caras (sin sombra, a plena luz)."""
    w = ancho / 2
    for ang in (0, 60, 120):
        a = math.radians(ang)
        dx, dy = w * math.cos(a), w * math.sin(a)
        pts = [(cx - dx, cy - dy, z0), (cx + dx, cy + dy, z0), (cx + dx, cy + dy, z0 + alto), (cx - dx, cy - dy, z0 + alto)]
        uvs = [(0, 16), (16, 16), (16, 0), (0, 0)]
        n = (-math.sin(a), math.cos(a), 0)
        cara_hacia(P, pts, uvs, hueco, n)
        cara_hacia(P, list(reversed(pts)), list(reversed(uvs)), hueco, (-n[0], -n[1], 0))

def antorcha():
    """La antorcha: un palo de madera vieja, la cabeza de trapos con brea (gorda e irregular) y la llama."""
    P = Pieza()
    torno_z(P, [(2.8, 0.36), (3.1, 0.48), (9.0, 0.5), (14.0, 0.54), (15.4, 0.56)], 8, "madera", tapa_ini="madera")
    torno_z(P, [(14.6, 0.62), (15.2, 0.92), (16.4, 1.04), (17.6, 1.0), (18.6, 0.86), (19.1, 0.5)], 9, "trapo",
            tapa_fin="trapo")
    for z, a in ((15.6, 30), (17.0, 160), (18.1, 280)):
        ang = math.radians(a)
        bloque(P, (8.0 + 0.95 * math.cos(ang), 8.0 + 0.95 * math.sin(ang), z), (0.4, 0.4, 0.5), "trapo")
    llama_z(P, 8.0, 8.0, 15.4, 4.6, 10.5)
    return P

def horca():
    """La horca de aventar: el palo largo de madera vieja, la virola, el travesano y los tres dientes de hierro (los de los lados
    salen de las puntas del travesano), viejos y con oxido."""
    P = Pieza()
    torno_z(P, [(-2.0, 0.3), (-1.8, 0.48), (8.0, 0.5), (16.0, 0.48), (23.4, 0.46)], 8, "asta", tapa_ini="asta")
    torno_z(P, [(22.8, 0.58), (24.6, 0.52), (25.2, 0.44)], 8, "hierro", tapa_ini="hierro")
    # (los dientes, de lado a lado en la x del objeto: con las manos como las de la lanza —los antebrazos hacia abajo— quedan
    # tumbados, uno al lado de otro)
    tubo(P, [(6.05, 8.0, 25.7), (7.0, 8.0, 25.3), (8.0, 8.0, 25.15), (9.0, 8.0, 25.3), (9.95, 8.0, 25.7)], [0.24] * 5, 6, 0.0,
         [0.0] * 5, "hierro", v_de=lambda q: 4.0 * q, tapa_ini="hierro", tapa_fin="hierro")
    for dy in (-1.95, 0.0, 1.95):
        eje = [(8.0 + dy, 8.0, 25.3 if dy == 0 else 25.6), (8.0 + dy * 1.02, 8.1, 28.0), (8.0 + dy * 1.03, 8.25, 30.5),
               (8.0 + dy * 1.02, 8.4, 32.6), (8.0 + dy, 8.5, 33.7)]
        tubo(P, eje, [0.22, 0.19, 0.16, 0.12, 0.02], 5, 0.0, [0.0] * 5, "hierro", v_de=lambda q: 4.0 * q,
             tapa_ini="hierro")
    return P

# ---------------------------------------------------------------- los de los tiradores (parte 13e1)
def cinta(P, eje, lateral, anchos, gruesos, hueco, chaflan=0.3, tapa_ini=True, tapa_fin=True, v0=0.0, v_escala=1.0, u_escala=2.0):
    """Una tira de seccion rectangular con los cantos matados (ocho caras) a lo largo de `eje`: lo ancho (`anchos`) a lo largo de
    `lateral` (fijo; se quita lo que va a lo largo del tramo) y lo grueso (`gruesos`) en la otra direccion (tramo x lateral). La
    veta a lo largo: la v, lo que mide (por `v_escala`, desde v0); la u, la vuelta (por `u_escala`)."""
    n = len(eje)
    L = Vector(lateral).normalized()
    largos = [0.0]
    for i in range(1, n):
        largos.append(largos[-1] + (Vector(eje[i]) - Vector(eje[i - 1])).length)
    anillos = []
    for i in range(n):
        a, b = Vector(eje[max(0, i - 1)]), Vector(eje[min(n - 1, i + 1)])
        t = (b - a).normalized()
        lat = (L - t * L.dot(t)).normalized()
        g = t.cross(lat).normalized()
        c = Vector(eje[i])
        w, h, k = anchos[i] / 2, gruesos[i] / 2, chaflan
        pts2 = [(w, -h * (1 - k)), (w, h * (1 - k)), (w * (1 - k), h), (-w * (1 - k), h), (-w, h * (1 - k)), (-w, -h * (1 - k)),
                (-w * (1 - k), -h), (w * (1 - k), -h)]
        anillos.append([c + lat * px + g * py for px, py in pts2])
    for i in range(n - 1):
        va, vb = v0 + largos[i] * v_escala, v0 + largos[i + 1] * v_escala
        u = 0.0
        for j in range(8):
            j2 = (j + 1) % 8
            pts = [anillos[i][j], anillos[i][j2], anillos[i + 1][j2], anillos[i + 1][j]]
            du = max(0.05, (pts[1] - pts[0]).length * u_escala)
            ua = u % 16.0
            if ua + du > 16.0:
                ua = 0.0
            centro = (Vector(eje[i]) + Vector(eje[i + 1])) / 2
            cara_hacia(P, pts, [(ua, va), (ua + du, va), (ua + du, vb), (ua, vb)], hueco,
                       (pts[0] + pts[1] + pts[2] + pts[3]) / 4 - centro)
            u += du
    for cual, i, s in ((tapa_ini, 0, -1), (tapa_fin, n - 1, 1)):
        if not cual:
            continue
        a, b = Vector(eje[max(0, i - 1)]), Vector(eje[min(n - 1, i + 1)])
        d = (b - a).normalized() * s
        pts = anillos[i]
        c = Vector(eje[i])
        uvs = [(8 + (p - c).x * 4 + (p - c).z * 4, 8 + (p - c).y * 4) for p in pts]
        for k in range(1, 7):
            cara_hacia(P, [pts[0], pts[k], pts[k + 1]], [uvs[0], uvs[k], uvs[k + 1]], hueco, d)

def cuerda(P, a, b, r=0.075, hueco="cuerda"):
    """La cuerda de un arco: un tubo fino y recto de a a b (la textura de la cuerda trenzada a lo largo)."""
    largo = (Vector(b) - Vector(a)).length
    tubo(P, [a, b], [r, r], 5, 0.0, [0.0, 0.0], hueco, v_de=lambda q: min(16.0, largo) * q)

# la ballesta: el agarre (la mano derecha) en (8, 8, 8), hacia delante +z (hacia la verga y el estribo), arriba +y (la tabla por
# donde corre el virote); la verga, de lado a lado en x. La nuez de hueso en z 10,6; la verga en z 14,25
BALLESTA_NUEZ = (8.0, 8.3, 10.6)
BALLESTA_VERGA_Z, BALLESTA_VERGA_Y, BALLESTA_MEDIO = 14.25, 8.45, 6.2

def verga_puntos(armada):
    """La verga (de acero) de punta a punta: en reposo, las puntas 0,7 hacia atras; armada, 1,6 (y algo mas cerca del centro); a
    medias (`armada` un numero de 0 a 1), entre las dos."""
    k = 1.0 if armada is True else 0.0 if armada is False else float(armada)
    pts = []
    for i in range(13):
        s = -1.0 + 2.0 * i / 12
        x = 8.0 + BALLESTA_MEDIO * s * (1.0 - 0.015 * k) * (1.0 - 0.04 * k * s * s)
        z = BALLESTA_VERGA_Z - (0.7 + 0.9 * k) * s * s
        pts.append((x, BALLESTA_VERGA_Y, z))
    return pts

def ballesta_estado(estado):
    """La ballesta en cada momento de armarla: "tensando" (la verga a medio doblar y sin la cuerda: la dibuja el juego hasta las
    manos), "cebada" (armada sin el virote)."""
    if estado == "tensando":
        return ballesta(armada=0.5, virote=False, cuerda_si=False)
    return ballesta(armada=True, virote=False)

def ballesta(armada=False, virote=False, cuerda_si=True):
    """La ballesta de acero: la cureña de nogal (el codillo de atras mas hondo, el tablero por donde corre el virote, la cabeza
    donde entra la verga), la nuez de hueso con las cachas de hueso de los lados y la tira de hueso del tablero, la llave (la
    palanca larga de hierro de debajo), la verga de acero atada a la cabeza con su atadura de cuerda, el estribo de hierro y la
    cuerda: en reposo, recta de punta a punta por encima del tablero; armada, de las puntas a la nuez (y el virote encima)."""
    P = Pieza()
    cx, cy = 8.0, 8.0
    # la cureña: (z, de, hasta —en y desde cy—, ancho)
    secs = [(3.35, -0.95, 0.34, 0.56), (3.6, -1.05, 0.38, 0.62), (4.8, -1.0, 0.4, 0.62), (5.9, -0.7, 0.42, 0.6),
            (6.6, -0.42, 0.42, 0.58), (9.4, -0.4, 0.42, 0.6), (12.6, -0.42, 0.42, 0.58), (13.3, -0.62, 0.42, 0.68),
            (15.0, -0.62, 0.42, 0.66), (15.3, -0.5, 0.36, 0.56)]
    eje = [(cx, cy + (a + b) / 2, z) for z, a, b, w in secs]
    cinta(P, eje, (1, 0, 0), [w for z, a, b, w in secs], [b - a for z, a, b, w in secs], "madera", chaflan=0.32,
          v_escala=1.3, u_escala=2.5)
    # la nuez de hueso (un cilindro de lado a lado, medio metido en el tablero)
    nx, ny, nz = BALLESTA_NUEZ
    tubo(P, [(nx - 0.36, ny, nz), (nx + 0.36, ny, nz)], [0.4, 0.4], 10, 0.0, [0.0, 0.0], "hueso", v_de=lambda q: 3.0 * q,
         tapa_ini="hueso", tapa_fin="hueso", dir_eje=(1, 0, 0), uv_tapa=lambda p, c: (8 + (p - c).y * 6, 8 + (p - c).z * 6))
    # las cachas de hueso de los lados (alrededor de la nuez) y la tira del tablero
    for s, cara in ((1, "e"), (-1, "w")):
        x = cx + s * 0.305
        caja(P, (min(x, x + s * 0.02), 7.75, 9.3), (max(x, x + s * 0.02), 8.34, 11.9), "hueso", caras=cara)
    caja(P, (7.8, 8.42, 11.05), (8.2, 8.445, 13.3), "hueso", caras="u")
    # la llave: la palanca de hierro de debajo (del eje, bajo la nuez, hacia atras, colgando)
    cinta(P, [(cx, 7.5, 10.4), (cx, 7.28, 9.0), (cx, 7.05, 7.4), (cx, 6.92, 6.3)], (1, 0, 0), [0.2, 0.2, 0.19, 0.18],
          [0.3, 0.27, 0.24, 0.2], "hierro", chaflan=0.35)
    bloque(P, (cx, 7.62, 10.4), (0.7, 0.16, 0.16), "hierro")
    # la verga de acero
    vp = verga_puntos(armada)
    n = len(vp)
    anchos = [0.58 - 0.24 * abs(-1.0 + 2.0 * i / (n - 1)) ** 1.4 for i in range(n)]
    gruesos = [0.36 - 0.13 * abs(-1.0 + 2.0 * i / (n - 1)) ** 1.4 for i in range(n)]
    cinta(P, vp, (0, 1, 0), anchos, gruesos, "hierro", chaflan=0.3, v_escala=1.2)
    # las gazas de la cuerda en las puntas
    for p in (vp[0], vp[-1]):
        bloque(P, (p[0], p[1], p[2] - 0.05), (0.26, 0.42, 0.34), "cuerda")
    # la atadura: la cuerda que ata la verga a la cabeza (dos vueltas a cada lado y las de en medio)
    for dz in (-0.32, 0.32):
        for s in (-1, 1):
            anillo(P, (cx + s * 0.55, BALLESTA_VERGA_Y - 0.12, BALLESTA_VERGA_Z + dz * 0.4), 0.48, 0.07, "yz", "cuerda", n=10,
                   lados=4)
    # el estribo de hierro (delante, en el plano de la verga)
    est = [(7.35, 7.9, 15.0), (7.0, 7.9, 15.7), (6.95, 7.9, 16.6), (7.35, 7.9, 17.3), (8.0, 7.9, 17.48), (8.65, 7.9, 17.3),
           (9.05, 7.9, 16.6), (9.0, 7.9, 15.7), (8.65, 7.9, 15.0)]
    tubo(P, est, [0.13] * len(est), 5, 0.0, [0.0] * len(est), "hierro", v_de=lambda q: 1.6 * q, transporte=True)
    # la cuerda
    if not cuerda_si:
        pass
    elif armada is True:
        ga, gb = vp[0], vp[-1]
        nudo = (nx, ny + 0.28, nz + 0.12)
        cuerda(P, (ga[0], ga[1], ga[2] - 0.12), nudo)
        cuerda(P, nudo, (gb[0], gb[1], gb[2] - 0.12))
    else:
        ga, gb = vp[0], vp[-1]
        cuerda(P, (ga[0], ga[1] + 0.06, ga[2] - 0.12), (gb[0], gb[1] + 0.06, gb[2] - 0.12))
    # el virote (armada: encima del tablero, de la nuez hacia delante)
    if virote:
        virote_en(P, (cx, 8.42 + 0.13, nz + 0.38), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0))
    return P

def virote_en(P, culo, d, arriba, largo=5.4):
    """Un virote de ballesta desde `culo` hacia `d`: el astil de fresno, la punta de hierro de cuatro caras (el cuadrillo) y las
    dos aletas de cuero (a los lados, con `arriba` hacia arriba: no tocan el tablero)."""
    c, d, up = Vector(culo), Vector(d).normalized(), Vector(arriba).normalized()
    lado = d.cross(up).normalized()
    up = lado.cross(d).normalized()
    fin = c + d * (largo - 0.9)
    tubo(P, [tuple(c), tuple(fin)], [0.11, 0.12], 6, 0.0, [0.0, 0.0], "asta", v_de=lambda q: (largo - 0.9) * 2.0 * q,
         tapa_ini="asta", dir_eje=tuple(d))
    # la punta (cuadrillo): de una seccion cuadrada a la punta
    base = fin
    tip = c + d * largo
    r = 0.2
    esq = [base + (lado * math.cos(a) + up * math.sin(a)) * r for a in (0.785, 2.356, 3.927, 5.498)]
    for k in range(4):
        a, b = esq[k], esq[(k + 1) % 4]
        cara_hacia(P, [a, b, tip], [(0.0, 0.0), (4.0, 0.0), (2.0, 6.0)], "punta", (a + b) / 2 - base)
    cara_hacia(P, esq[::-1], [(0, 0), (2, 0), (2, 2), (0, 2)], "punta", -d)
    # las aletas: dos a los lados, del culo hacia delante (un trapecio de cuero por cada cara)
    for s in (-1, 1):
        n = lado * s
        a0, a1 = c + d * 0.15 + n * 0.11, c + d * 1.45 + n * 0.11
        b0, b1 = c + d * 0.35 + n * 0.46, c + d * 1.15 + n * 0.42
        pts = [a0, a1, b1, b0]
        uvs = [(0.0, 0.0), (6.0, 0.0), (5.0, 2.0), (1.0, 2.0)]
        cara_hacia(P, pts, uvs, "aleta", up)
        cara_hacia(P, pts[::-1], uvs[::-1], "aleta", -up)

# el arco largo: el agarre (la mano izquierda) en (8, 8, 8); la pala de arriba hacia +z, la cuerda hacia -y (hacia el arquero);
# la madera de tejo, las puntas de hueso (las culatas) y el puno forrado de cuero
ARCO_PALA, ARCO_FLECHA = 14.2, 0.9

def arco_palas(tension=0.0):
    """El eje del arco de punta a punta (de abajo arriba): las palas se doblan hacia la cuerda (-y) mas en las puntas; tensado
    (`tension` de 0 a 1), mas y las puntas algo mas cerca del agarre."""
    pts = []
    for i in range(21):
        s = -1.0 + 2.0 * i / 20
        a = abs(s)
        dobla = 2.35 + 2.4 * tension
        y = 8.0 - dobla * a ** 1.85
        z = 8.0 + s * ARCO_PALA * (1.0 - (0.035 + 0.07 * tension) * a ** 2.4)
        pts.append((8.0, y, z))
    return pts

def arco_largo(tension=0.0, con_cuerda=True):
    """El arco largo de tejo (como el de los arqueros ingleses: casi tan alto como el arquero): las palas de seccion en D (la
    espalda plana hacia fuera, la panza redonda hacia la cuerda; mas finas hacia las puntas), el puno forrado de cuero con la
    repisa de la flecha, las culatas de hueso en las puntas y la cuerda (recta de culata a culata, si se pide)."""
    P = Pieza()
    eje = arco_palas(tension)
    n = len(eje)
    a = [abs(-1.0 + 2.0 * i / (n - 1)) for i in range(n)]
    anchos = [0.5 - 0.3 * q ** 1.3 for q in a]
    gruesos = [0.62 - 0.36 * q ** 1.2 for q in a]
    mitad = n // 2
    cinta(P, eje[:mitad + 1], (1, 0, 0), anchos[:mitad + 1], gruesos[:mitad + 1], "madera", chaflan=0.4, tapa_ini=False,
          tapa_fin=False, v_escala=1.1)
    cinta(P, eje[mitad:], (1, 0, 0), anchos[mitad:], gruesos[mitad:], "madera", chaflan=0.4, tapa_ini=False, tapa_fin=False,
          v_escala=1.1)
    # el puno de cuero (de 6,6 a 9,4, algo mas gordo) y la repisa de la flecha
    pun = [(8.0, 8.0, 6.6), (8.0, 8.0, 7.2), (8.0, 8.0, 8.0), (8.0, 8.0, 8.8), (8.0, 8.0, 9.4)]
    cinta(P, pun, (1, 0, 0), [0.62, 0.66, 0.68, 0.66, 0.62], [0.76, 0.8, 0.82, 0.8, 0.76], "cuero", chaflan=0.45,
          v_escala=2.0, u_escala=3.0)
    bloque(P, (8.0, 7.86, 9.55), (0.5, 0.5, 0.3), "cuero")
    # las culatas de hueso
    culatas = []
    for i, j in ((0, 1), (n - 1, n - 2)):
        p, q = Vector(eje[i]), Vector(eje[j])
        d = (p - q).normalized()
        a0 = p - d * 0.55
        tubo(P, [tuple(a0), tuple(p + d * 0.12)], [0.15, 0.08], 6, 0.0, [0.0, 0.0], "hueso", v_de=lambda k: 2.0 * k,
             tapa_fin="hueso")
        culatas.append(p - d * 0.3 + Vector((0.0, -0.1, 0.0)))
    if con_cuerda:
        cuerda(P, tuple(culatas[0]), tuple(culatas[1]), r=0.065)
    return P

def flecha():
    """La flecha de guerra (la del arco largo: 12,5 de largo, centrada en el agarre, la punta hacia +z): el astil de fresno, la
    culata de hueso con su muesca, las tres plumas de ganso (gris y blanca) y la punta de hierro de lengueta (plana, de dos
    filos, con su cubo)."""
    P = Pieza()
    z0, z1 = 1.75, 14.25
    tubo(P, [(8.0, 8.0, z0 + 0.35), (8.0, 8.0, z1 - 1.35)], [0.095, 0.1], 6, 0.0, [0.0, 0.0], "asta",
         v_de=lambda q: (z1 - z0 - 1.7) * 1.2 * q, dir_eje=(0, 0, 1))
    # la culata (la muesca: dos dientes)
    tubo(P, [(8.0, 8.0, z0 + 0.05), (8.0, 8.0, z0 + 0.42)], [0.12, 0.11], 6, 0.0, [0.0, 0.0], "hueso", v_de=lambda q: 2.0 * q,
         dir_eje=(0, 0, 1), tapa_ini="hueso")
    for s in (-1, 1):
        bloque(P, (8.0 + s * 0.07, 8.0, z0 - 0.04), (0.06, 0.2, 0.2), "hueso")
    # las plumas: tres, a 120 grados (una arriba); cada una un trapecio por las dos caras
    for k in range(3):
        a = math.radians(90 + 120 * k)
        n = Vector((math.cos(a), math.sin(a), 0.0))
        lado = Vector((-math.sin(a), math.cos(a), 0.0))
        b0, b1 = Vector((8.0, 8.0, z0 + 0.55)), Vector((8.0, 8.0, z0 + 3.05))
        pts = [b0 + n * 0.09, b1 + n * 0.09, b1 + n * 0.32 - Vector((0, 0, 0.35)), b0 + n * 0.48 + Vector((0, 0, 0.35))]
        uvs = [(0.0, 0.0), (16.0, 0.0), (13.0, 5.0), (2.5, 7.0)]
        cara_hacia(P, pts, uvs, "pluma", lado)
        cara_hacia(P, pts[::-1], uvs[::-1], "pluma", -lado)
    # la punta: el cubo y la hoja plana (de lado a lado en x)
    torno_z(P, [(z1 - 1.55, 0.12), (z1 - 1.3, 0.16), (z1 - 0.9, 0.13)], 6, "punta", tapa_ini="punta")
    base, tip = z1 - 1.25, z1
    for s, signo in ((0.05, 1), (-0.05, -1)):
        pts = [Vector((8.0 - 0.4, 8.0 + s, base)), Vector((8.0 + 0.4, 8.0 + s, base)), Vector((8.0, 8.0 + s, tip))]
        uvs = [(0.0, 16.0), (8.0, 16.0), (4.0, 0.0)]
        if signo > 0:
            cara_hacia(P, pts, uvs, "punta", (0, 1, 0))
        else:
            cara_hacia(P, pts[::-1], uvs[::-1], "punta", (0, -1, 0))
    # (los filos: los cantos de la hoja)
    for s in (-1, 1):
        a = Vector((8.0 + s * 0.4, 8.05, base))
        b = Vector((8.0, 8.05, tip))
        c = Vector((8.0, 7.95, tip))
        d = Vector((8.0 + s * 0.4, 7.95, base))
        cara_hacia(P, [a, b, c, d], [(0, 0), (4, 0), (4, 1), (0, 1)], "punta", (s, 0, 0.3))
    return P

def virote():
    """El virote de la ballesta, suelto (centrado en el agarre, la punta hacia +z)."""
    P = Pieza()
    virote_en(P, (8.0, 8.0, 8.0 - 2.7), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0))
    return P

# ---------------------------------------------------------------- los del verdugo y el carcelero (parte 13f1)
def hoja_roma(P, z0, z1, ancho, grueso, vaceo_z=None, hondo=0.1, cx=8.0, cy=8.0, hueco="hoja"):
    """La hoja de la espada de verdugo: ancha, de filos casi paralelos, la punta roma (redonda: un cuarto de circulo a cada
    lado, del radio del ancho) y la acanaladura del primer tercio."""
    estaciones = [z0, z0 + 0.5]
    if vaceo_z:
        estaciones += [vaceo_z[0], vaceo_z[0] + 0.7, vaceo_z[1] - 0.7, vaceo_z[1]]
    zr = z1 - ancho
    estaciones += [zr - 1.2, zr]
    estaciones += [zr + ancho * (1.0 - math.cos(math.pi / 2 * k / 6)) for k in range(1, 6)]
    estaciones = sorted(set(round(z, 4) for z in estaciones if z0 <= z < z1))
    secciones = []
    for z in estaciones:
        f = (z - z0) / (z1 - z0)
        w = ancho * (1.0 - 0.06 * f)
        t = grueso * (1.0 - 0.25 * f)
        if z > zr:
            q = (z - zr) / ancho
            r = math.sqrt(max(0.0, 1.0 - q * q))
            w *= max(0.08, r)
            t *= max(0.3, r)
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
            pts = [Vector((cx + sa[j][0], cy + sa[j][1], za)), Vector((cx + sa[j2][0], cy + sa[j2][1], za)),
                   Vector((cx + sb[j2][0], cy + sb[j2][1], zb)), Vector((cx + sb[j][0], cy + sb[j][1], zb))]
            v0, v1 = V_SECCION[j]
            uvs = [(u_de(za), v0), (u_de(za), v1), (u_de(zb), v1), (u_de(zb), v0)]
            cara_hacia(P, pts, uvs, hueco, (pts[0] + pts[1] + pts[2] + pts[3]) / 4 - Vector((cx, cy, (za + zb) / 2)))
    zf, sf = secciones[-1]
    tip = Vector((cx, cy, z1))
    n = len(sf)
    for j in range(n):
        j2 = (j + 1) % n
        a = Vector((cx + sf[j][0], cy + sf[j][1], zf))
        b = Vector((cx + sf[j2][0], cy + sf[j2][1], zf))
        v0, v1 = V_SECCION[j]
        cara_hacia(P, [a, b, tip], [(u_de(zf), v0), (u_de(zf), v1), (16.0, (v0 + v1) / 2)], hueco,
                   (a + b) / 2 - Vector((cx, cy, zf)) + Vector((0, 0, 0.3)))
    z, s0 = secciones[0]
    cara_hacia(P, [Vector((cx + x, cy + y, z)) for x, y in s0], [(0.2 + (x + 0.5), 8 + y) for x, y in s0], hueco, (0, 0, -1))

def espada_verdugo():
    """La espada de verdugo (como las de los verdugos de las ciudades: para cortar, no para pinchar): la hoja ancha de filos
    paralelos con la punta roma y la acanaladura del primer tercio (grabada: la leyenda y la horca, en su textura), la guarda en
    cruz corta y recta, el puno largo de cuero para las dos manos y el pomo de pera."""
    P = Pieza()
    hoja_roma(P, 10.15, 24.0, 1.32, 0.3, vaceo_z=(10.9, 15.2), hondo=0.1)
    guarda_cruz(P, 9.85, 2.6, 0.38, 1.3, 0.0)
    puno(P, 5.0, 9.6, 0.5, 0.58)
    torno_z(P, [(3.7, 0.38), (3.95, 0.74), (4.3, 0.9), (4.7, 0.84), (5.0, 0.6), (5.15, 0.5)], 10, "pomo",
            tapa_ini="pomo", tapa_fin="pomo")
    bloque(P, (8.0, 8.0, 3.6), (0.46, 0.46, 0.3), "pomo")
    return P

def hacha_verdugo():
    """El hacha de verdugo (a dos manos): el mango de fresno viejo con el regaton de hierro abajo y el puno de cuero para las dos
    manos, las dos tiras de hierro que bajan de la cabeza por el mango, el ojo y la hoja grande en media luna (el filo curvo de
    arriba abajo, la punta de arriba que sube algo y la barba que baja), el talon plano por detras y el remate de arriba."""
    P = Pieza()
    torno_z(P, [(4.6, 0.3), (4.8, 0.6), (5.3, 0.58), (5.5, 0.5)], 8, "hierro", tapa_ini="hierro")
    torno_z(P, [(5.5, 0.52), (12.0, 0.54), (18.0, 0.5), (23.1, 0.47)], 8, "asta", tapa_fin="asta")
    puno(P, 5.5, 10.2, 0.56, 0.6, hueco="cuero")
    # las tiras de hierro (las "langets") a los dos lados del mango, bajo el ojo, con sus clavos
    for lado in (-1, 1):
        bloque(P, (8.0 + lado * 0.55, 8.0, 16.6), (0.1, 0.58, 3.8), "hierro")
        for z in (15.2, 16.6, 18.0):
            bloque(P, (8.0 + lado * 0.62, 8.0, z), (0.12, 0.24, 0.24), "hierro")
    # el ojo y el talon
    bloque(P, (8.0, 8.1, 20.75), (1.36, 1.8, 4.5), "hierro")
    bloque(P, (8.0, 9.25, 20.75), (1.08, 0.62, 3.0), "hierro")
    # la hoja (hacia -y): abajo la barba, que baja junto al filo; arriba la punta, que sube algo
    def borde(u):
        return (18.7 - 3.3 * u ** 1.6, 22.7 + 1.3 * u ** 1.8)
    hoja_hacha(P, borde, 5.9, 0.42, filas=8, cols=8)
    torno_z(P, [(22.95, 0.5), (23.25, 0.42), (23.4, 0.2)], 8, "hierro", tapa_fin="hierro")
    return P

def porra():
    """La porra herrada del carcelero: el puno de cuero con el boton y la tira para la muneca, el palo de roble que engorda
    hacia la cabeza, tres zunchos de hierro con sus puntas y el casquete de arriba con su pincho."""
    P = Pieza()
    torno_z(P, [(5.3, 0.3), (5.5, 0.64), (5.95, 0.6), (6.25, 0.48)], 8, "hierro", tapa_ini="hierro")
    perfil = [(6.25, 0.5), (8.0, 0.52), (10.4, 0.56), (12.5, 0.72), (14.5, 0.92), (16.5, 1.06), (18.5, 1.12), (20.4, 1.1),
              (21.2, 0.96)]
    torno_z(P, perfil, 10, "madera")
    puno(P, 6.3, 10.0, 0.56, 0.6, hueco="cuero")
    # la tira de cuero para la muneca (un lazo que cuelga del boton)
    anillo(P, (8.0, 8.0, 4.6), 0.7, 0.09, "yz", "cuero", n=10, lados=4)
    # los zunchos, con sus puntas (pequenas piramides de cuatro caras)
    for z in (13.6, 16.6, 19.6):
        r = _radio_en(perfil, z)
        torno_z(P, [(z - 0.32, r + 0.1), (z + 0.32, r + 0.1)], 12, "hierro", tapa_ini="hierro", tapa_fin="hierro")
        for k in range(6):
            a = 2 * math.pi * (k + (0.5 if z == 16.6 else 0.0)) / 6
            ca, sa = math.cos(a), math.sin(a)
            tubo(P, [(8.0 + (r + 0.08) * ca, 8.0 + (r + 0.08) * sa, z), (8.0 + (r + 0.55) * ca, 8.0 + (r + 0.55) * sa, z)],
                 [0.22, 0.02], 4, math.pi / 4, [0.0, 0.0], "hierro", v_de=lambda q: 4.0 * q, tapa_ini="hierro")
    torno_z(P, [(21.0, 1.04), (21.5, 0.98), (21.95, 0.7), (22.15, 0.3)], 10, "hierro")
    tubo(P, [(8.0, 8.0, 22.1), (8.0, 8.0, 23.0)], [0.26, 0.02], 4, math.pi / 4, [0.0, 0.0], "hierro", v_de=lambda q: 4.0 * q)
    return P

def hoja_falcata(P, z0, z1, y_lomo, ancho, grueso, hueco="hoja", filas=6, cols=10, cx=8.0, cy=8.0):
    """La hoja del bracamarte (de un filo): el lomo recto (y_lomo) de la base a la punta y el filo hacia -y que se ensancha hacia
    la punta (`ancho(f)`: lo ancho a cada f de 0 a 1 a lo largo) y vuelve en curva a la punta, que esta en el lomo (la punta
    recortada); el grueso, en el lomo, y el bisel hasta el filo."""
    def punto(i, j, lado):
        u, w = i / filas, j / cols
        z = z0 + (z1 - z0) * w
        a = ancho(w)
        y = cy + y_lomo - a * u
        t = grueso * (1.0 if u < 0.55 else max(0.05, 1.0 - (u - 0.55) / 0.45)) * (0.4 + 0.6 * min(1.0, a / 0.9))
        return Vector((cx + lado * t, y, z))
    def uv(i, j):
        return (16.0 * j / cols, 4.0 + 12.0 * i / filas)
    for i in range(filas):
        for j in range(cols):
            for lado in (-1, 1):
                pts = [punto(i, j, lado), punto(i, j + 1, lado), punto(i + 1, j + 1, lado), punto(i + 1, j, lado)]
                cara_hacia(P, pts, [uv(i, j), uv(i, j + 1), uv(i + 1, j + 1), uv(i + 1, j)], hueco, (lado, 0, 0))
    for j in range(cols):
        for i, signo, v0, v1 in ((0, 1, 0.5, 1.5), (filas, -1, 15.6, 16.0)):
            pts = [punto(i, j, -1), punto(i, j, 1), punto(i, j + 1, 1), punto(i, j + 1, -1)]
            fuera = (0, signo, 0.0 if signo > 0 else 0.4 * (j / cols) ** 3)
            cara_hacia(P, pts, [(16.0 * j / cols, v0), (16.0 * j / cols, v1), (16.0 * (j + 1) / cols, v1),
                                (16.0 * (j + 1) / cols, v0)], hueco, fuera)
    for i in range(filas):
        for j, signo in ((0, -1), (cols, 1)):
            pts = [punto(i, j, -1), punto(i, j, 1), punto(i + 1, j, 1), punto(i + 1, j, -1)]
            cara_hacia(P, pts, [(0.5, 4.0 + 12.0 * i / filas), (1.5, 4.0 + 12.0 * i / filas),
                                (1.5, 4.0 + 12.0 * (i + 1) / filas), (0.5, 4.0 + 12.0 * (i + 1) / filas)], hueco, (0, 0, signo))

def bracamarte():
    """El bracamarte (el alfanje de los carceleros): la hoja de un filo, mas ancha hacia la punta y con la punta recortada en
    curva hasta el lomo, la guarda en cruz con los gavilanes caidos hacia el puno, el puno de cuero y el pomo de rueda."""
    P = Pieza()
    def ancho(f):
        a = 1.25 + 1.2 * f ** 1.3
        if f > 0.78:
            q = (f - 0.78) / 0.22
            a *= max(0.06, math.sqrt(max(0.0, 1.0 - q ** 2.2)))
        return a
    hoja_falcata(P, 9.75, 21.8, 0.55, ancho, 0.24)
    guarda_cruz(P, 9.45, 2.4, 0.3, 1.1, -0.55)
    puno(P, 4.6, 9.05, 0.46, 0.54)
    pomo_rueda(P, 3.75, 0.82, 0.3)
    return P

def farol():
    """El farol del carcelero (se lleva colgando del aro: el agarre en el aro, el puno metido por el, y el farol hacia -z): el aro
    de arriba, el tejadillo en piramide con su chimenea, el marco de hierro (la base y la tapa y los cuatro postes) y las cuatro
    ventanas de cuerno con su reja en cruz, que relucen con la vela de dentro (a plena luz)."""
    P = Pieza()
    a = 1.25                         # medio ancho
    z_base, z_tapa = 0.0, 4.0        # (de abajo arriba, en los ejes del farol; luego se sube: el aro, en el agarre)
    r_aro = 0.82
    sube = 7.55 - (z_tapa + 2.0 + r_aro)       # el centro del aro un poco por debajo del agarre (el puno, por dentro)
    def Z(z):
        return z + sube
    bloque(P, (8.0, 8.0, Z(z_base - 0.16)), (2 * a + 0.34, 2 * a + 0.34, 0.32), "hierro")
    bloque(P, (8.0, 8.0, Z(z_tapa + 0.14)), (2 * a + 0.28, 2 * a + 0.28, 0.28), "hierro")
    for sx in (-1, 1):
        for sy in (-1, 1):
            bloque(P, (8.0 + sx * a, 8.0 + sy * a, Z((z_base + z_tapa) / 2)), (0.32, 0.32, z_tapa - z_base), "hierro")
    for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d = a - 0.06
        if nx:
            pts = [Vector((8.0 + nx * d, 8.0 - nx * a, Z(z_base))), Vector((8.0 + nx * d, 8.0 + nx * a, Z(z_base))),
                   Vector((8.0 + nx * d, 8.0 + nx * a, Z(z_tapa))), Vector((8.0 + nx * d, 8.0 - nx * a, Z(z_tapa)))]
        else:
            pts = [Vector((8.0 + ny * a, 8.0 + ny * d, Z(z_base))), Vector((8.0 - ny * a, 8.0 + ny * d, Z(z_base))),
                   Vector((8.0 - ny * a, 8.0 + ny * d, Z(z_tapa))), Vector((8.0 + ny * a, 8.0 + ny * d, Z(z_tapa)))]
        cara_hacia(P, pts, [(0, 16), (16, 16), (16, 0), (0, 0)], "cuerno", (nx, ny, 0))
        c = (pts[0] + pts[2]) / 2
        if nx:
            bloque(P, (c.x + nx * 0.07, c.y, c.z), (0.12, 2 * a, 0.18), "hierro")
            bloque(P, (c.x + nx * 0.07, c.y, c.z), (0.12, 0.18, z_tapa - z_base), "hierro")
        else:
            bloque(P, (c.x, c.y + ny * 0.07, c.z), (2 * a, 0.12, 0.18), "hierro")
            bloque(P, (c.x, c.y + ny * 0.07, c.z), (0.18, 0.12, z_tapa - z_base), "hierro")
    vert = Vector((8.0, 8.0, Z(z_tapa + 1.45)))
    esq = [Vector((8.0 + sx * (a + 0.22), 8.0 + sy * (a + 0.22), Z(z_tapa + 0.28))) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for k in range(4):
        p0, p1 = esq[k], esq[(k + 1) % 4]
        cara_hacia(P, [p0, p1, vert], [(0, 16), (16, 16), (8, 0)], "hierro", (p0 + p1) / 2 - Vector((8.0, 8.0, Z(z_tapa))))
    torno_z(P, [(Z(z_tapa + 1.1), 0.36), (Z(z_tapa + 1.95), 0.34)], 8, "hierro", tapa_fin="hierro")
    anillo(P, (8.0, 8.0, Z(z_tapa + 2.0 + r_aro)), r_aro, 0.11, "yz", "hierro", n=14, lados=5)
    return P

def alabarda():
    """La alabarda (parte 13h1; la del caballero gigante, y tambien del jugador): el asta de fresno con el regaton (15 por
    debajo del agarre: de pie, con la mano abajo, apoya en el suelo), el puno de cuero de la mano derecha y otro mas arriba (el
    de la izquierda, 7 mas arriba), el anillo y las dos tiras de hierro (las "langets") que bajan del cubo por el asta con sus
    clavos, el cubo de hierro, la hoja de hacha hacia un lado (alta, el filo curvo, la barba abajo), el pico curvo del otro lado
    (el gancho de desmontar) y la punta de arriba, larga y estrecha."""
    P = Pieza()
    torno_z(P, [(-7.2, 0.18), (-6.95, 0.46), (-6.3, 0.6), (-5.9, 0.6)], 8, "hierro", tapa_ini="hierro")
    torno_z(P, [(-5.9, 0.55), (8.0, 0.56), (15.0, 0.54), (19.4, 0.51)], 8, "asta")
    puno(P, 5.6, 10.4, 0.6, 0.62, hueco="cuero")
    puno(P, 13.6, 16.4, 0.58, 0.6, hueco="cuero")
    torno_z(P, [(16.55, 0.66), (16.85, 0.68)], 8, "hierro", tapa_ini="hierro", tapa_fin="hierro")
    # las tiras de hierro (a los dos lados de la hoja) con sus clavos
    for lado in (-1, 1):
        bloque(P, (8.0 + lado * 0.55, 8.0, 18.4), (0.1, 0.56, 3.1), "hierro")
        for z in (17.4, 18.4, 19.4):
            bloque(P, (8.0 + lado * 0.62, 8.0, z), (0.12, 0.24, 0.24), "hierro")
    # el cubo (alrededor del asta) y el collar de arriba
    bloque(P, (8.0, 8.0, 20.6), (1.3, 1.4, 3.2), "hierro")
    torno_z(P, [(22.2, 0.72), (22.45, 0.62), (22.7, 0.44)], 8, "hierro", tapa_ini="hierro")
    # la hoja de hacha (hacia -y): la barba baja junto al filo; arriba casi recta
    def borde(u):
        return (19.1 - 1.7 * u ** 1.6, 22.3 + 0.9 * u ** 1.8)
    hoja_hacha(P, borde, 5.1, 0.4, filas=8, cols=7)
    # el pico (hacia +y): sale recto del cubo y se curva hacia abajo
    tubo(P, [(8.0, 8.65, 21.0), (8.0, 9.9, 20.95), (8.0, 11.0, 20.55), (8.0, 11.85, 19.8), (8.0, 12.35, 18.9)],
         [0.42, 0.36, 0.27, 0.16, 0.03], 6, math.pi / 6, [0.0] * 5, "hierro", v_de=lambda q: 4.0 * q, tapa_ini="hierro")
    # la punta de arriba
    hoja_lanza(P, 22.6, 30.2, 0.66, 0.32)
    return P

# ---------------------------------------------------------------- la del Segador (parte 13i1)
GUADANA_TALON = (8.0, 7.62, 24.05)     # donde nace la hoja (el talon, en lo alto del astil)
GUADANA_LARGO = 14.2                   # lo que mide la hoja (del talon a la punta, hacia -y)
GUADANA_CAE = 3.4                      # lo que baja la punta (hacia las manos: -z)

def guadana_hoja_punto(s):
    """El centro de la hoja a lo largo (s de 0, el talon, a 1, la punta) y su normal en el plano y-z hacia el lomo (+z)."""
    x0, y0, z0 = GUADANA_TALON
    y = y0 - GUADANA_LARGO * s
    z = z0 + 0.35 * math.sin(math.pi * min(1.0, s * 1.6)) * (1.0 - s) - GUADANA_CAE * s ** 1.8
    dy = -GUADANA_LARGO
    dz = 0.35 * math.pi * 1.6 * math.cos(math.pi * min(1.0, s * 1.6)) * (1.0 - s) * (1.0 if s < 1 / 1.6 else 0.0) \
        - 0.35 * math.sin(math.pi * min(1.0, s * 1.6)) - GUADANA_CAE * 1.8 * max(s, 1e-6) ** 0.8
    l = math.hypot(dy, dz)
    ty, tz = dy / l, dz / l
    # la normal (girada 90 grados hacia +z)
    ny, nz = -tz, ty
    if nz < 0:
        ny, nz = -ny, -nz
    return Vector((x0, y, z)), Vector((0.0, ny, nz))

def guadana():
    """La guadana del Segador (y del jugador): el astil de fresno viejo (recto, con el cuello que se dobla un poco hacia la hoja
    arriba), dos punos de cuero (el de la mano derecha, el agarre, y el de la izquierda, 7 mas abajo, junto al regaton), el
    regaton de hierro; arriba, las dos abrazaderas y la cuna de la hoja, la espiga y el clavo de la hierba (la riostra de hierro del
    astil al lomo); y la hoja, larga y curva, perpendicular al astil (hacia -y) y en su plano, con el lomo grueso por fuera de la
    curva (+z) y el filo por dentro (hacia las manos), que se estrecha hasta la punta."""
    P = Pieza()
    # el regaton y el astil (en dos tramos: la veta de la madera sin estirar)
    torno_z(P, [(-1.7, 0.22), (-1.5, 0.5), (-0.9, 0.55), (-0.7, 0.52)], 8, "hierro", tapa_ini="hierro")
    torno_z(P, [(-0.8, 0.48), (6.0, 0.5), (12.0, 0.49)], 8, "asta", v0=0.0, v1=12.8)
    eje = [(8.0, 8.0, 12.0), (8.0, 8.0, 16.0), (8.0, 7.96, 19.0), (8.0, 7.86, 21.0), (8.0, 7.72, 22.8), (8.0, 7.62, 24.5)]
    tubo(P, eje, [0.49, 0.48, 0.47, 0.47, 0.46, 0.45], 8, math.pi / 8, [0.0] * 6, "asta",
         v_de=lambda i: [0.0, 4.0, 7.0, 9.0, 10.8, 12.5][i], tapa_fin="asta",
         uv_tapa=lambda p, c: (8 + (p - c).x * 4, 8 + (p - c).y * 4))
    # los punos de cuero (la mano derecha en el agarre; la izquierda, 7 mas abajo)
    puno(P, 5.7, 10.3, 0.53, 0.53, hueco="cuero")
    puno(P, -0.5, 3.4, 0.53, 0.53, hueco="cuero")
    # las abrazaderas y la cuna de la hoja
    for z0, z1 in ((20.9, 21.6), (23.3, 24.2)):
        yc = 8.0 - 0.38 * (z0 - 19.0) / 5.5
        torno_z(P, [(z0, 0.6), (z0 + 0.1, 0.66), (z1 - 0.1, 0.66), (z1, 0.6)], 8, "hierro", cy=yc, tapa_ini="hierro",
                tapa_fin="hierro")
    bloque(P, (8.0, 7.12, 22.6), (0.36, 0.42, 3.2), "hierro")
    bloque(P, (8.0, 7.62, 24.7), (0.9, 0.9, 0.45), "hierro")
    # la hoja: el lomo (+z), el bisel y el filo (hacia las manos), por las dos caras (x)
    n = 14
    def ancho(s):
        return 2.35 * (1.0 - s) ** 0.72 + 0.06
    def borde(k, lado, donde):
        s = k / n
        c, nn = guadana_hoja_punto(s)
        w = ancho(s)
        if donde == 0:          # el lomo
            q, t = c + nn * (0.36 * w), 0.2 * (1.0 - 0.55 * s) + 0.02
        elif donde == 1:        # donde empieza el bisel
            q, t = c - nn * (0.18 * w), 0.13 * (1.0 - 0.5 * s) + 0.015
        else:                   # el filo
            q, t = c - nn * (0.64 * w), 0.018
        return Vector((q.x + lado * t, q.y, q.z))
    for k in range(n):
        u0, u1 = 16.0 * k / n, 16.0 * (k + 1) / n
        for lado in (-1, 1):
            for d0, d1, v0, v1 in ((0, 1, 0.5, 10.5), (1, 2, 10.5, 16.0)):
                pts = [borde(k, lado, d0), borde(k + 1, lado, d0), borde(k + 1, lado, d1), borde(k, lado, d1)]
                cara_hacia(P, pts, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], "hoja", (lado, 0, 0))
        # el lomo y el filo (las tiras de los bordes)
        for donde, v0, v1 in ((0, 0.0, 0.5), (2, 15.6, 16.0)):
            pts = [borde(k, -1, donde), borde(k, 1, donde), borde(k + 1, 1, donde), borde(k + 1, -1, donde)]
            c, nn = guadana_hoja_punto((k + 0.5) / n)
            cara_hacia(P, pts, [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], "hoja", tuple(nn if donde == 0 else -nn))
    # el talon (la tapa del principio de la hoja)
    pts = [borde(0, -1, 0), borde(0, 1, 0), borde(0, 1, 1), borde(0, 1, 2), borde(0, -1, 2), borde(0, -1, 1)]
    cara_hacia(P, [pts[0], pts[1], pts[2], pts[5]], [(0, 0), (1, 0), (1, 10), (0, 10)], "hoja", (0, 1, 0))
    cara_hacia(P, [pts[5], pts[2], pts[3], pts[4]], [(0, 10), (1, 10), (1, 16), (0, 16)], "hoja", (0, 1, 0))
    # la riostra (el clavo de la hierba): del astil, bajo las abrazaderas, al lomo de la hoja
    c, nn = guadana_hoja_punto(0.24)
    lomo = c + nn * (0.36 * ancho(0.24))
    tubo(P, [(8.0, 7.6, 20.4), (8.0, 7.0, 20.9), (8.0, lomo.y + 0.25, lomo.z - 0.15)], [0.13, 0.12, 0.11], 5, 0.0, [0.0] * 3,
         "hierro", v_de=lambda q: 4.0 * q, tapa_ini="hierro", tapa_fin="hierro")
    return P

MODELOS = {"espada_larga": espada_larga, "katana": katana, "daga": daga, "mandoble": mandoble, "lanza": lanza, "hacha": hacha,
           "maza": maza, "escudo": escudo, "cuchilla": cuchilla, "hoz": hoz, "garrote": garrote, "antorcha_brea": antorcha,
           "horca": horca, "ballesta": ballesta, "ballesta_armada": lambda: ballesta(armada=True, virote=True),
           "arco_largo": arco_largo,
           # (parte 13e2) armar la ballesta, el arco tensado (sin la cuerda: la dibuja el juego hasta la mano), la flecha y el virote
           "ballesta_tensando": lambda: ballesta_estado("tensando"), "ballesta_cebada": lambda: ballesta_estado("cebada"),
           "arco_largo_0": lambda: arco_largo(0.0, False), "arco_largo_1": lambda: arco_largo(0.33, False), "arco_largo_2": lambda: arco_largo(0.66, False),
           "arco_largo_3": lambda: arco_largo(1.0, False), "flecha": flecha, "virote": virote,
           # (parte 13f1) las del verdugo y el carcelero
           "hacha_verdugo": hacha_verdugo, "espada_verdugo": espada_verdugo, "porra": porra, "bracamarte": bracamarte,
           "farol_carcelero": farol,
           # (parte 13h1) la del caballero gigante
           "alabarda": alabarda,
           # (parte 13i1) la del Segador
           "guadana": guadana}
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


def tex_acero_viejo():
    """El acero viejo de las armas del pueblo (la cuchilla, la hoz, los dientes de la horca): oscuro y sin pulir, con las rayas
    del uso a lo largo (la u), la patina a manchas grandes, el oxido que se come el lomo y sale a rodales (granulado, con
    picaduras), la sangre seca en regueros que bajan hacia el filo y el filo afinado de la piedra (de la v 104 en adelante: lo
    que va del lomo, en la v 32, al filo, en la 128; mas claro y con mellas). Lo de encima de la v 32 (los dientes de la horca, la
    virola), el mismo acero sin filo."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    lum = 0.31 + 0.03 * (_ruido(70, N, N, 40, 1.3) - 0.5) + 0.018 * (_ruido(69, N, N, 12, 0.9) - 0.5)
    lum = lum - 0.07 * np.clip((_ruido(71, N, N, 56, 30) - 0.35) * 1.6, 0, 1)
    # el filo afinado: el bisel mas claro y la raya brillante del final, con mellas (sin brillo y oscuras)
    bisel = np.clip((v - 104) / 10.0, 0, 1)
    lum = lum + 0.08 * bisel + 0.09 * (v >= 124)
    mella_col = _ruido(75, N, 1, 5, 1)[0] > 0.7
    mella = (v >= 120) & mella_col[None, :] & (v >= 128 - 4 * _ruido(76, N, 1, 2, 1)[0][None, :] - 1)
    lum = np.where(mella, lum * 0.55, lum)
    col = np.stack([lum * 0.97, lum * 0.99, lum * 1.04], -1)
    # el oxido: el lomo comido y rodales (granulado; nunca en lo afinado)
    lomo = np.clip(1.0 - np.abs(v - 34) / 10.0, 0, 1) * (v >= 26)
    rod = np.clip((_ruido(72, N, N, 22, 16) - 0.6) * 3.2, 0, 1)
    grano = _ruido(73, N, N, 1.6, 1.6)
    oxi = np.clip(np.maximum(lomo * (0.55 + 0.6 * _ruido(74, N, N, 6, 4)), rod) * (1.0 - bisel) + (v < 26) * rod * 0.8, 0, 1)
    oxi = oxi * (0.75 + 0.25 * grano)
    tono = 0.5 + 0.5 * _ruido(77, N, N, 5, 5)
    oxc = np.stack([0.3 + 0.16 * tono, 0.16 + 0.08 * tono, 0.09 + 0.03 * tono], -1)
    col = col * (1 - oxi[..., None]) + oxc * oxi[..., None]
    pic = (grano > 0.86) & (oxi > 0.35)
    col = np.where(pic[..., None], col * 0.62, col)
    # la sangre seca: regueros que bajan hacia el filo (y alguna mancha), parda
    r = np.random.default_rng(78)
    san = np.zeros((N, N))
    for _ in range(5):
        # un reguero que nace fino de una salpicadura, se tuerce un poco, engorda al bajar y acaba en su gota
        x0, y0 = r.uniform(0, N), r.uniform(50, 92)
        largo, ancho = r.uniform(12, 30), r.uniform(1.1, 1.8)
        du = (u - x0 + N / 2) % N - N / 2
        t = (v - y0) / largo
        tc = np.clip(t, 0, 1)
        x = du - 1.1 * np.sin(tc * 5.0 + x0) * tc
        w = ancho * (0.4 + 0.45 * tc)
        san = np.maximum(san, 0.85 * np.clip(1.0 - np.abs(x) / w, 0, 1) ** 0.5 * (t > 0) * (t < 1))
        gx = 1.1 * np.sin(5.0 + x0)
        san = np.maximum(san, np.clip(1.0 - np.sqrt((du - gx) ** 2 + (v - y0 - largo) ** 2) / (ancho * 1.05), 0, 1) ** 0.4)
        salp = np.clip(1.0 - np.sqrt((du / 9.0) ** 2 + ((v - y0) / 5.0) ** 2), 0, 1)
        san = np.maximum(san, 0.8 * np.clip(salp * 2.0 - 1.4 * _ruido(int(x0) + 300, N, N, 2.5, 2.5), 0, 1) ** 0.6)
    san = np.maximum(san, 0.7 * np.clip((_ruido(79, N, N, 9, 7) - 0.74) * 4, 0, 1) * (v > 60))
    san = np.clip(san, 0, 1) * (0.62 + 0.25 * _ruido(80, N, N, 4, 4))
    col = col * (1 - san[..., None]) + np.array([0.24, 0.05, 0.04]) * san[..., None]
    return np.clip(col, 0, 1)


def tex_llamarada(fotogramas=32):
    """La llama de la antorcha de brea (parte 13d1): sale apretada de los trapos (abajo, la mitad del ancho), se hincha hasta
    casi todo el ancho a un tercio de alto (envuelve la cabeza) y sube estrechandose en tres o cuatro lenguas que ondean y
    parpadean; el ruido sube un numero entero de vueltas en la animacion (se repite sin salto), el corazon blanco y amarillo
    abajo y en medio, los bordes naranjas y las puntas rojas, y alguna chispa suelta. Color seguido (no la rampa de los
    bloques) y la transparencia recortada. Devuelve la tira rgba (fotogramas * N, N, 4)."""
    sys.path.insert(0, os.path.join(RAIZ, "tools", "bloques"))
    from pintor import ruido as _rr
    n = N
    rng = np.random.default_rng(130)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    y = (n - ys) / n                 # 0 abajo, 1 arriba
    x = (xs - n / 2) / (n / 2)       # -1..1
    turb = _rr(131, base=4, octavas=3, n=n)
    turb2 = _rr(132, base=8, octavas=2, n=n)
    turb3 = _rr(133, base=16, octavas=2, n=n)
    lenguas = [dict(cx=rng.uniform(-0.45, 0.45), alto=rng.uniform(0.72, 0.97), ancho=rng.uniform(0.16, 0.26),
                    parpadeo=int(rng.integers(1, 4)), fase=rng.uniform(0, 2 * math.pi), olas=int(rng.integers(1, 3)),
                    ola=rng.uniform(0.06, 0.14)) for _ in range(4)]
    chispas = [dict(x=rng.uniform(-0.6, 0.6), y0=rng.uniform(0, 1), vel=int(rng.integers(1, 3)), fase=rng.uniform(0, 6.28))
               for _ in range(7)]
    fuego = np.array([[0.0, 0.86, 0.3, 0.05], [0.25, 0.98, 0.46, 0.08], [0.5, 1.0, 0.64, 0.18], [0.72, 1.0, 0.8, 0.36],
                      [0.88, 1.0, 0.92, 0.6], [1.0, 1.0, 0.98, 0.86]])
    tira = np.zeros((fotogramas * n, n, 4), np.uint8)
    for t in range(fotogramas):
        f = t / fotogramas
        off = int(round(f * n * 2)) % n
        T = np.roll(turb, -off, axis=0)
        T2 = np.roll(turb2, -(2 * off) % n, axis=0)
        T3 = np.roll(turb3, -(3 * off) % n, axis=0)
        # el cuerpo: apretado abajo, hinchado a un tercio, que se cierra arriba (con su vaiven)
        vaiven = 0.07 * np.sin(2 * math.pi * (f * 2 + y * 0.9)) * y
        r = np.where(y < 0.32, 0.5 + 0.38 * np.sin(np.clip(y / 0.32, 0, 1) * math.pi / 2),
                     0.88 * np.clip(1.0 - (y - 0.32) / 0.5, 0, 1) ** 0.85)
        dx = np.abs(x - vaiven)
        cuerpo = np.clip(1.0 - dx / (r + 1e-6), 0, 1) ** 0.6 * (r > 0)
        inten = cuerpo * (0.75 + 0.25 * np.clip(1.0 - y / 0.6, 0, 1))
        for L in lenguas:
            h = L["alto"] * (0.82 + 0.18 * math.sin(2 * math.pi * L["parpadeo"] * f + L["fase"]))
            sw = L["ola"] * np.sin(2 * math.pi * (L["olas"] * f + y * 1.2) + L["fase"]) * y
            d = np.abs(x - L["cx"] * np.clip(y / 0.5, 0.3, 1.0) - sw)
            perfil = np.clip(1.0 - (y - 0.25) / (h - 0.25 + 1e-6), 0, 1) ** 0.55 * (y > 0.25)
            e = np.clip(1.0 - d / (L["ancho"] * perfil + 1e-6), 0, 1) ** 0.7 * (y < h)
            inten = np.maximum(inten, e * (0.55 + 0.45 * np.clip(1.0 - y / h, 0, 1)))
        v = inten * (0.5 + 0.62 * T + 0.25 * (T2 - 0.5)) - 0.1 * y + 0.2 * (T3 - 0.5) * np.clip(y * 2.0, 0.3, 1.0)
        m = v > 0.25
        luz = np.clip((v - 0.25) / 0.5 + 0.5 * np.clip(1.0 - y / 0.5, 0, 1) * np.clip(1.0 - dx / 0.6, 0, 1), 0, 1)
        col = np.stack([np.interp(luz, fuego[:, 0], fuego[:, k]) for k in (1, 2, 3)], -1)
        img = np.zeros((n, n, 4))
        img[..., :3] = col
        img[..., 3] = np.where(m, 1.0, 0.0)
        for c in chispas:
            cy = (c["y0"] + f * c["vel"]) % 1.0
            if cy < 0.55:
                continue
            cx = c["x"] + 0.05 * math.sin(2 * math.pi * f * 3 + c["fase"])
            px, py = int((cx + 1) * n / 2), int((1 - cy) * n)
            if 0 <= px < n - 1 and 0 <= py < n - 1:
                img[py:py + 2, px:px + 2, :3] = (1.0, 0.86, 0.5)
                img[py:py + 2, px:px + 2, 3] = 1.0
        tira[t * n:(t + 1) * n] = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    return tira


def tex_madera_vieja():
    """La madera vieja de los mangos y los palos: la del asta, oscura, sucia de manos y de hollin, con grietas a lo largo."""
    col = tex_asta() * np.array([0.62, 0.58, 0.55])
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    mug = np.clip((_ruido(81, N, N, 18, 30) - 0.45) * 1.6, 0, 1)[..., None]
    col = col * (1 - 0.4 * mug) + np.array([0.08, 0.06, 0.05]) * 0.4 * mug
    gri = (np.abs(_ruido(82, N, N, 3, 90) - 0.5) < 0.02)[..., None]
    col = np.where(gri, col * 0.45, col)
    return np.clip(col, 0, 1)


def tex_garrote():
    """La madera del garrote: roble basto con la veta retorcida, nudos oscuros con sus anillos, golpes y manchas de sangre."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    torc = (u + 0.35 * v) % N
    veta = 0.08 * (_ruido(91, N, N, 2.0, 40) - 0.5) + 0.05 * (_ruido(92, N, N, 1.0, 12) - 0.5)
    lum = 0.36 + veta + 0.05 * (_ruido(93, N, N, 20, 20) - 0.5) + 0.03 * np.sin(torc / N * 2 * np.pi * 6)
    r = np.random.default_rng(94)
    for _ in range(5):
        cu, cv = r.uniform(0, N), r.uniform(0, N)
        d = np.sqrt(((u - cu + N / 2) % N - N / 2) ** 2 * 2.5 + ((v - cv + N / 2) % N - N / 2) ** 2)
        lum = lum - 0.16 * np.exp(-(d / 3.0) ** 2) + 0.05 * np.cos(d * 1.4) * np.exp(-(d / 7) ** 2)
    col = np.stack([lum * 1.1, lum * 0.86, lum * 0.62], -1)
    san = np.clip((_ruido(95, N, N, 9, 9) - 0.64) * 4, 0, 1)[..., None] * (v > 48)[..., None]
    col = col * (1 - 0.7 * san) + np.array([0.22, 0.04, 0.03]) * 0.7 * san
    return np.clip(col, 0, 1)


def tex_tejo():
    """El tejo del arco largo: la veta muy fina y apretada a lo largo (la v), del naranja tostado del duramen con vetas mas
    oscuras, algun nudo pequeno con su ojo, brunido (un brillo a lo largo) y lo gastado por las manos mas oscuro."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    veta = 0.07 * (_ruido(101, N, N, 1.2, 70) - 0.5) + 0.04 * (_ruido(102, N, N, 0.6, 24) - 0.5)
    lum = 0.5 + veta + 0.04 * (_ruido(103, N, N, 20, 30) - 0.5)
    r = np.random.default_rng(104)
    for _ in range(4):
        cu, cv = r.uniform(0, N), r.uniform(0, N)
        d = np.sqrt(((u - cu + N / 2) % N - N / 2) ** 2 * 3 + ((v - cv + N / 2) % N - N / 2) ** 2)
        lum = lum - 0.14 * np.exp(-(d / 1.8) ** 2) + 0.04 * np.cos(d * 1.8) * np.exp(-(d / 4.5) ** 2)
    brillo = 0.06 * np.exp(-((u % 32 - 16) / 5.0) ** 2)
    lum = lum + brillo
    col = np.stack([lum * 1.3, lum * 0.82, lum * 0.5], -1)
    # (la albura, mas clara, en franjas finas a trozos)
    alb = np.clip((_ruido(105, N, N, 6, 50) - 0.62) * 3, 0, 1)[..., None]
    col = col * (1 - 0.35 * alb) + np.array([0.86, 0.72, 0.5]) * 0.35 * alb
    return np.clip(col, 0, 1)


def tex_nogal():
    """El nogal de la cureña de la ballesta: oscuro y calido, la veta larga con sus aguas (ondas suaves), poros, el barniz
    gastado (mas claro y mate donde se coge) y algun golpe."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    aguas = 0.05 * np.sin((u + 9.0 * np.sin(v / N * 2 * np.pi * 3 + u / 20.0)) / N * 2 * np.pi * 7)
    veta = 0.08 * (_ruido(111, N, N, 1.5, 55) - 0.5) + 0.04 * (_ruido(112, N, N, 0.7, 16) - 0.5)
    lum = 0.34 + veta + aguas + 0.03 * (_ruido(113, N, N, 18, 18) - 0.5)
    poros = (np.random.default_rng(114).random((N, N)) < 0.025)
    lum = np.where(poros, lum * 0.7, lum)
    gas = np.clip((_ruido(115, N, N, 14, 22) - 0.55) * 2.2, 0, 1)
    lum = lum * (1 + 0.18 * gas)
    col = np.stack([lum * 1.2, lum * 0.86, lum * 0.6], -1)
    golpe = np.clip((_ruido(116, N, N, 3, 3) - 0.86) * 6, 0, 1)[..., None]
    col = col * (1 - 0.5 * golpe)
    return np.clip(col, 0, 1)


def tex_plumas():
    """Las plumas de ganso de la flecha (la u a lo largo de la pluma, la v de la cana hacia fuera): gris y blanca a trozos, las
    barbas en diagonal desde la cana, la cana clara y el borde algo roido."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    barbas = 0.5 + 0.5 * np.sin((u * 0.9 + v * 1.6) / 2.2)
    gris = np.clip((_ruido(121, N, N, 30, 128) - 0.45) * 3.0, 0, 1)
    lum = 0.78 - 0.32 * gris + 0.08 * (barbas - 0.5) + 0.04 * (_ruido(122, N, N, 3, 3) - 0.5)
    cana = v < 6
    lum = np.where(cana, 0.88, lum)
    col = np.stack([lum * 1.0, lum * 0.98, lum * 0.94], -1)
    return np.clip(col, 0, 1)


def tex_hoja_verdugo():
    """La hoja de la espada de verdugo: el acero pulido de las espadas (`tex_hoja`) con la leyenda grabada en la acanaladura (una
    fila de letras goticas, de trazos oscuros, en el primer tercio), una cenefa de rombos grabada en lo plano de los dos lados y
    la sangre que se le queda cerca de la punta (manchas y regueros secos, que no se han limpiado del todo)."""
    col = tex_hoja()
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    lum = np.ones((N, N))
    # la leyenda: letras de 5 texeles de ancho (trazos verticales con su remate) en la acanaladura (v de 37 a 51), de u 6 a 62
    r = np.random.default_rng(91)
    banda = (v >= 39) & (v <= 49)
    x = 6
    while x < 62:
        ancho = int(r.integers(3, 6))
        trazos = r.integers(1, 3)
        for k in range(int(trazos)):
            xx = x + (0 if k == 0 else ancho - 1)
            lum[(banda) & (u == xx)] = 0.45
        if r.random() < 0.7:
            lum[(v == 39) & (u >= x) & (u < x + ancho)] = 0.55
        if r.random() < 0.5:
            lum[(v == 49) & (u >= x) & (u < x + ancho)] = 0.55
        x += ancho + int(r.integers(2, 4))
    # la cenefa: rombos grabados en lo plano (v de 70 a 82 y su simetrica), de u 4 a 70
    for v0 in (70.0,):
        d = np.abs(((u - 4) % 8) - 4) + np.abs(v - (v0 + 6))
        cen = (np.abs(d - 4) < 0.6) & (u >= 4) & (u < 70)
        lum[cen] = 0.6
    col = col * lum[..., None]
    # la sangre cerca de la punta
    san = np.clip((_ruido(93, N, N, 14, 9) - 0.6) * 3.5, 0, 1) * np.clip((u - 70) / 30.0, 0, 1)
    # (algun reguero a lo largo de la hoja, hacia la guarda)
    reg = (np.abs(((v + 5 * _ruido(94, N, N, 20, 30)) % 29) - 14) < 0.8) & (u > 64) & (_ruido(95, N, N, 30, 6) > 0.55)
    san = np.maximum(san, reg * 0.7) * (0.6 + 0.3 * _ruido(96, N, N, 4, 4))
    col = col * (1 - san[..., None]) + np.array([0.26, 0.05, 0.04]) * san[..., None]
    return np.clip(col, 0, 1)


def tex_cuerno():
    """Las ventanas de cuerno del farol, con la vela encendida detras (se dibujan a plena luz): el cuerno amarillento, mas claro
    y calido en medio (donde da la llama) y oscuro por los bordes, con sus vetas (las capas del cuerno, onduladas, de arriba
    abajo) y el hollin de arriba."""
    v = np.arange(N)[:, None] * np.ones((1, N))
    u = np.ones((N, 1)) * np.arange(N)[None, :]
    dx, dy = (u - 64) / 64.0, (v - 74) / 64.0
    luz = np.clip(1.0 - (dx ** 2 * 1.1 + dy ** 2 * 0.8), 0, 1) ** 0.8
    vetas = 0.85 + 0.15 * np.sin(u / 5.0 + 6.0 * _ruido(101, N, N, 40, 20)) + 0.08 * (_ruido(102, N, N, 3, 30) - 0.5)
    lum = (0.28 + 0.78 * luz) * vetas
    hollin = np.clip((22 - v) / 22.0, 0, 1) * 0.6 + 0.25 * np.clip((_ruido(103, N, N, 18, 10) - 0.6) * 3, 0, 1)
    lum = lum * (1 - hollin)
    col = np.stack([np.clip(lum * 1.08, 0, 1), np.clip(lum * 0.74, 0, 1), np.clip(lum * 0.3, 0, 1)], -1)
    # el corazon blanco donde da la llama
    corazon = np.clip(1.0 - np.hypot(dx * 2.6, (dy - 0.05) * 1.8), 0, 1) ** 1.5
    col = col + corazon[..., None] * np.array([0.25, 0.22, 0.12])
    return np.clip(col, 0, 1)


def _arbol(X, Y, cx, cy, s):
    """El arbol aureo (mascara): el de los estandartes de la ciudad (`tools/bloques/ciudad.py`)."""
    sys.path.insert(0, os.path.join(RAIZ, "tools", "bloques"))
    import ciudad
    return ciudad._arbol_emblema(X, Y, cx, cy, s)


def tex_escudo():
    """La cara del escudo: el campo azul hondo pintado sobre las tablas (se adivinan las juntas), la bordura de oro siguiendo
    el contorno (arriba recto, los lados rectos hasta media altura y en curva hasta la punta) y el arbol aureo en medio; la
    pintura gastada (rayones, golpes que dejan ver la madera y algun corte), con mugre en los bordes."""
    Y, X = np.mgrid[0:N, 0:N].astype(float) + 0.5
    u, v = X / N * 16, Y / N * 16
    # el contorno en la textura: arriba v=0; los lados rectos hasta v_recto; la curva hasta la punta (u=8, v=16)
    v_recto = 16.0 * (14.2 - 8.6) / (14.2 - 0.4)
    q = np.clip((v - v_recto) / (16.0 - v_recto), 0, 1)
    media = np.where(v < v_recto, 8.0, 8.0 * np.sqrt(np.clip(1 - q * q, 0, 1)))
    d_lado = media - np.abs(u - 8.0)                       # lo lejos del borde de los lados
    d = np.minimum(d_lado, v)                               # y de arriba
    madera = 0.42 + 0.05 * (_ruido(71, N, N, 3, 70) - 0.5) - 0.06 * (np.abs(((u + 0.3) % 3.2) - 1.6) < 0.08)
    madera_rgb = np.stack([madera * 1.15, madera * 0.88, madera * 0.6], -1)
    azul = np.array([0.12, 0.2, 0.42]) * (0.9 + 0.2 * (_ruido(72, N, N, 30, 30)[..., None] - 0.5))
    oro = np.array([0.78, 0.6, 0.22]) * (0.88 + 0.25 * (_ruido(73, N, N, 6, 6)[..., None] - 0.5))
    col = np.where(((d > 0.55) & (d < 1.45))[..., None], oro, azul)
    arbol = _arbol(X, Y, N / 2, N * 0.5, 4.4)
    col = np.where((arbol & (d > 1.6))[..., None], oro, col)
    # la luz del abombado (mas claro arriba a la izquierda)
    luz = 1.0 + 0.12 * (1 - (u + v) / 32) - 0.1 * np.clip((1.4 - d) / 1.4, 0, 1) * (d < 0.55)
    col = col * luz[..., None]
    # lo gastado: rayones, desconchones que dejan ver la madera y un corte
    r = np.random.default_rng(74)
    gasto = _ruido(75, N, N, 4, 4) > 0.9
    for _ in range(9):
        x0, y0 = r.uniform(0, N), r.uniform(0, N)
        largo, ang = r.uniform(6, 20), r.uniform(0, np.pi)
        t = np.clip(((X - x0) * np.cos(ang) + (Y - y0) * np.sin(ang)) / largo, 0, 1)
        dist = np.hypot(X - (x0 + t * largo * np.cos(ang)), Y - (y0 + t * largo * np.sin(ang)))
        gasto |= dist < 0.5
    col = np.where(gasto[..., None], madera_rgb * 0.9, col)
    mugre = np.clip((2.2 - d) / 2.2, 0, 1) * 0.25 + 0.08 * (_ruido(76, N, N, 12, 12) - 0.5)
    col = col * (1 - mugre[..., None])
    return np.clip(col, 0, 1)


def tex_escudo_dorso():
    """El dorso del escudo: las tablas (de arriba abajo) con su veta, las juntas y los clavos de las correas."""
    Y, X = np.mgrid[0:N, 0:N].astype(float) + 0.5
    tabla = (X // 26).astype(int)
    tono = 0.4 + 0.05 * np.sin(tabla * 2.3)
    veta = 0.05 * (_ruido(81, N, N, 2.2, 60) - 0.5) + 0.025 * (_ruido(82, N, N, 0.9, 14) - 0.5)
    lum = tono + veta
    lum = np.where((X % 26) < 1.2, lum - 0.12, lum)
    for cy in (0.22, 0.78):
        for cx in np.arange(13, N, 26):
            lum = np.where(np.hypot(X - cx, Y - cy * N) < 1.6, 0.25, lum)
    col = np.stack([lum * 1.12, lum * 0.86, lum * 0.58], -1)
    return np.clip(col, 0, 1)


def texturas():
    d = os.path.join(ASSETS, "textures", "block")
    for nombre, f in (("arma_acero_hoja", tex_hoja), ("arma_acero_oscuro", tex_acero_oscuro), ("arma_cuero_puno", tex_cuero),
                      ("arma_katana_hoja", tex_katana), ("arma_tsuka_ito", tex_tsuka), ("arma_asta_fresno", tex_asta),
                      ("arma_escudo", tex_escudo), ("arma_escudo_dorso", tex_escudo_dorso),
                      ("arma_acero_viejo", tex_acero_viejo), ("arma_madera_vieja", tex_madera_vieja),
                      ("arma_garrote", tex_garrote), ("arma_tejo", tex_tejo), ("arma_nogal", tex_nogal),
                      ("arma_plumas", tex_plumas), ("arma_hoja_verdugo", tex_hoja_verdugo), ("arma_cuerno", tex_cuerno)):
        a = (f() * 255 + 0.5).astype(np.uint8)
        Image.fromarray(a, "RGB").convert("RGBA").save(os.path.join(d, nombre + ".png"))
    # (la llama de la antorcha, animada: un tick por fotograma, como el fuego de los bloques)
    Image.fromarray(tex_llamarada(), "RGBA").save(os.path.join(d, "arma_llamarada.png"))
    with open(os.path.join(d, "arma_llamarada.png.mcmeta"), "w", encoding="utf-8") as fh:
        json.dump({"animation": {"frametime": 1}}, fh)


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


def display_escudo(puntos):
    """Como se ve el escudo: en el inventario y en un marco de cara (la cara pintada al frente, lo de arriba arriba); en primera
    persona, en la mano izquierda delante y de cara; en el suelo, tumbado boca arriba."""
    Rg = _vista((0, 1, 0), (0, 0, 1))
    Rs = _vista((0, 0, -1), (0, 1, 0))
    Rp = _vista((0.15, 1.0, 0.1), (0.3, 0.0, 1.0))
    gui, suelo, primera = _euler_xyz(Rg), _euler_xyz(Rs), _euler_xyz(Rp)
    alto = float(np.ptp(np.asarray(puntos, float)[:, 2]))
    eg = round(14.5 / alto, 3)
    return {
        "gui": {"rotation": gui, "translation": _centrado(puntos, Rg, eg), "scale": [eg, eg, eg]},
        "fixed": {"rotation": gui, "translation": _centrado(puntos, Rg, eg), "scale": [eg, eg, eg]},
        "ground": {"rotation": suelo, "translation": _centrado(puntos, Rs, 0.5, sube=1.0), "scale": [0.5, 0.5, 0.5]},
        "firstperson_lefthand": {"rotation": primera, "translation": [-2.0, -2.0, -4.0], "scale": [0.6, 0.6, 0.6]},
        "firstperson_righthand": {"rotation": primera, "translation": [-2.0, -2.0, -4.0], "scale": [0.6, 0.6, 0.6]},
        "thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
        "thirdperson_lefthand": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
    }


def display_ballesta(puntos):
    """La ballesta en el inventario y en un marco: desde arriba (el tablero de cara, la verga de lado a lado), en diagonal (la
    verga arriba a la derecha); en el suelo, tumbada; en primera persona, hacia delante."""
    Rg = _vista((0.7071, 0.7071, 0.0), (-0.7071, 0.7071, 0.0))
    Rs = _vista((1.0, 0.0, 0.0), (0, 0, -1))
    gui, suelo = _euler_xyz(Rg), _euler_xyz(Rs)
    q = (Rg @ (np.asarray(puntos, float) - 8.0).T).T
    eg = round(15.0 / max(float(np.ptp(q[:, 0])), float(np.ptp(q[:, 1]))), 3)
    d = display(puntos)
    d["gui"] = {"rotation": gui, "translation": _centrado(puntos, Rg, eg), "scale": [eg, eg, eg]}
    d["fixed"] = {"rotation": gui, "translation": _centrado(puntos, Rg, eg), "scale": [eg, eg, eg]}
    d["ground"] = {"rotation": suelo, "translation": _centrado(puntos, Rs, 0.5, sube=1.0), "scale": [0.5, 0.5, 0.5]}
    return d


def display_farol(puntos):
    """El farol en el inventario y en un marco: de pie (el aro arriba) y algo girado; en el suelo, de pie; en primera persona,
    colgando delante."""
    Rg = _vista((0.0, 1.0, 0.0), (0.6, 0.0, 0.8))
    Rs = _vista((0.0, 1.0, 0.0), (1.0, 0.0, 0.0))
    gui, suelo = _euler_xyz(Rg), _euler_xyz(Rs)
    q = (Rg @ (np.asarray(puntos, float) - 8.0).T).T
    eg = round(14.0 / max(float(np.ptp(q[:, 0])), float(np.ptp(q[:, 1]))), 3)
    d = display(puntos)
    d["gui"] = {"rotation": gui, "translation": _centrado(puntos, Rg, eg), "scale": [eg, eg, eg]}
    d["fixed"] = {"rotation": gui, "translation": _centrado(puntos, Rg, eg), "scale": [eg, eg, eg]}
    d["ground"] = {"rotation": suelo, "translation": _centrado(puntos, Rs, 0.5, sube=1.0), "scale": [0.5, 0.5, 0.5]}
    primera = _euler_xyz(_vista((0.0, 1.0, 0.0), (1.0, 0.0, 0.0)))
    d["firstperson_righthand"] = {"rotation": primera, "translation": [1.0, -3.0, -1.0], "scale": [0.7, 0.7, 0.7]}
    d["firstperson_lefthand"] = {"rotation": primera, "translation": [1.0, -3.0, -1.0], "scale": [0.7, 0.7, 0.7]}
    return d


# los otros dibujos de un arma segun lo que hace (las "overrides" del modelo: la propiedad del objeto y su valor)
# (la ballesta: 0 en reposo, 0,25 tensandola, 0,5 armada sin el virote, 1 armada; el arco: 0 si la mano no tiene la cuerda —el
# dibujo con su cuerda— y, si la tiene, lo tensado (de 0,05 a 1: el dibujo sin cuerda, la dibuja el juego hasta la mano); el juego
# coge la ultima que vale)
OVERRIDES = {"ballesta": [("darkcraft:armada", 0.25, "ballesta_tensando"), ("darkcraft:armada", 0.5, "ballesta_cebada"),
                          ("darkcraft:armada", 1, "ballesta_armada")],
             "arco_largo": [("darkcraft:tension", 0.05, "arco_largo_0"), ("darkcraft:tension", 0.25, "arco_largo_1"),
                            ("darkcraft:tension", 0.5, "arco_largo_2"), ("darkcraft:tension", 0.8, "arco_largo_3")]}
DISPLAYS = {"escudo": display_escudo, "ballesta": display_ballesta, "ballesta_armada": display_ballesta,
            "ballesta_tensando": display_ballesta, "ballesta_cebada": display_ballesta, "farol_carcelero": display_farol}


def modelos():
    os.makedirs(SALIDA, exist_ok=True)
    M3.guardar(CODIGO_GEOMETRIA, SALIDA)
    for nombre, huecos in TEXTURAS.items():
        caras = json.load(open(os.path.join(SALIDA, nombre + ".json")))["caras"]
        puntos = [p[:3] for c in caras for p in c["p"]]
        t = {k: "darkcraft:block/" + v for k, v in huecos.items()}
        t["particle"] = t["hoja"] if "hoja" in t else next(iter(t.values()))
        m = {"loader": "darkcraft:poligonos", "render_type": "minecraft:cutout" if nombre in RECORTADAS else "minecraft:solid",
             "textures": t, "caras": caras,
             "gui_light": "front", "display": DISPLAYS.get(nombre, display)(puntos)}
        if nombre in OVERRIDES:
            m["overrides"] = [{"predicate": {p: v}, "model": "darkcraft:item/" + otro} for p, v, otro in OVERRIDES[nombre]]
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
