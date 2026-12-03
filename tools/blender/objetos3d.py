"""Los objetos redondos de las casas hechos en Blender (parte 12g, 3-12-2026; el formulario de 60, respuesta 60: "quiero que
gastes Blender para hacer las vallas y demas cosas"; el de 40 de la 11b, 21 y 23: "chimeneas y velas derretidas", "comida,
vasijas y barriles", "muebles 3D nuevos"; el estilo de siempre: "basandose en el Minecraft, no ultra realista", con las
texturas del mod a 128 x 128).

Los de la 11b eran cajas (una vela era un prisma cuadrado, un barril una caja con tapas): aqui son redondos de verdad, de
pocas caras (como lo del juego, sin suavizar), con las texturas de siempre. Cada uno mira al norte (el estado lo gira: los que
miran a quien los pone) y ocupa lo mismo que antes (la forma para chocar, `cajas` en `rustico.modelos`, no cambia):
- `velas_derretidas`: el plato de oro con su borde, un charco de cera y tres velas de alturas distintas, con la boca hundida
  por la llama, chorretones de cera por los lados, la mecha y la llama.
- `candelabro_mesa`: el pie abombado, el tallo torneado con sus nudos, dos brazos que salen en curva y suben, los platillos y
  tres velas con su llama.
- `jarra_copas`: la jarra de barro (panza, cuello, boca con el vino dentro y el asa) y dos copas de oro (pie, tallo con su nudo y
  la copa con el vino).
- `vasijas`: tres vasijas de barro (un anfora con asas, una tinaja y un cantaro) con su tapon de corcho.
- `barril_tumbado`: el barril (las duelas que se abomban, los aros de hierro, las tapas metidas en el jable, el tapon y la
  espita) en su burro (dos apoyos con la cuna redonda y dos largueros).
- `comida_mesa`: la tabla de cortar, la hogaza, el queso con su cuna cortada, el cuchillo y dos manzanas.

Uso: `python3 tools/blender/objetos3d.py --guardar [--solo modelo,...]` (escribe `objetos/<modelo>.json`) y
`--codigo <url_base> [--solo ...]` (el codigo para el Blender del usuario: la escena `DC_objetos`, para revisarlos con vistas).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import modelos3d as M3  # noqa: E402

SALIDA = os.path.join(AQUI, "objetos")

# los huecos de textura de cada modelo (las texturas del mod; `bloques.py` las pone en cada modelo)
TEXTURAS = {
    "velas_derretidas": {"cera": "cera_blanca", "mecha": "cera_negra", "llama": "llamita_natural", "plato": "oro_liso"},
    "candelabro_mesa": {"oro": "oro_liso", "cera": "cera_blanca", "mecha": "cera_negra", "llama": "llamita_natural"},
    "jarra_copas": {"barro": "chimenea_barro", "oro": "oro_liso", "vino": "terciopelo_rojo"},
    "vasijas": {"barro": "chimenea_barro", "corcho": "madera_roble"},
    "barril_tumbado": {"duelas": "barril_lado", "tapa": "barril_tapa", "m": "madera_roble", "h": "hierro_forjado"},
    "comida_mesa": {"tabla": "madera_roble", "pan": "pan", "queso": "queso", "acero": "acero", "manzana": "manzana",
                    "m": "madera_negra"},
}

CODIGO_GEOMETRIA = r'''
# ---------------------------------------------------------------- ayudas de los objetos
def escalar(P, centro, k):
    """Las caras de P estiradas desde `centro` (k = (kx, ky, kz))."""
    cx, cy, cz = centro
    Q = Pieza()
    for pts, uvs, h in P.caras:
        Q.caras.append(([Vector((cx + (p.x - cx) * k[0], cy + (p.y - cy) * k[1], cz + (p.z - cz) * k[2])) for p in pts],
                        list(uvs), h))
    return Q

def chorreton(P, cx, cz, r, a, y0, largo, g=0.32, sem=0):
    """Un chorreton de cera por el lado de una vela de radio r en (cx, cz): baja desde y0 por el angulo a, mas gordo abajo
    (la gota); cuatro caras y tres anillos."""
    rr = random.Random(sem)
    eje, radios = [], []
    n = 3
    for i in range(n):
        t = i / (n - 1)
        y = y0 - largo * t
        d = r + g * (0.55 + 0.45 * t)
        ang = a + 0.06 * rr.uniform(-1, 1) * t
        eje.append((cx + d * math.cos(ang), y, cz + d * math.sin(ang)))
        radios.append(g * (0.8 + 0.6 * t))
    tubo(P, eje, radios, 4, math.pi / 4, [0.0] * n, "cera", u0=4.0, v_de=lambda i: 4.0 + i * 1.5, tapa_fin="cera")

def vela(P, cx, cz, y0, alto, r, lados=6, sem=0, llama_alto=3.6, chorretones=1, hueco="cera"):
    """Una vela redonda de pie: el cuerpo, la boca hundida por la llama (el borde algo mas alto), chorretones de cera, la
    mecha y la llama."""
    y1 = y0 + alto
    torno(P, [(r, y0), (r, y1), (r * 0.82, y1 + 0.25), (0.0, y1 - 0.2)], lados, hueco, cx=cx, cz=cz, giro0=sem * 0.37,
          v0=0.5)
    rr = random.Random(sem)
    for k in range(chorretones):
        a = rr.uniform(0, 2 * math.pi)
        chorreton(P, cx, cz, r, a, y1 + 0.1, rr.uniform(0.35, 0.7) * alto, sem=sem * 13 + k)
    caja(P, (cx - 0.18, y1 - 0.2, cz - 0.18), (cx + 0.18, y1 + 0.75, cz + 0.18), "mecha", caras="nsew")
    llama(P, cx, y1 + 0.35, cz, 2.6, llama_alto)

def charco(P, cx, cz, y0, y1, r, lados=8, sem=0, hueco="cera"):
    """Un charco de cera: un disco de borde desigual (radio r con un ruido) y su canto."""
    rr = random.Random(sem)
    fases = [rr.uniform(0, 6.283) for _ in range(3)]
    def rad(a):
        return r * (1 + 0.16 * math.sin(2 * a + fases[0]) + 0.10 * math.sin(3 * a + fases[1]) + 0.06 * math.sin(5 * a + fases[2]))
    pts_arriba, pts_abajo = [], []
    for j in range(lados):
        a = 2 * math.pi * j / lados + 0.3
        rj = rad(a)
        pts_arriba.append(Vector((cx + rj * math.cos(a), y1, cz + rj * math.sin(a))))
        pts_abajo.append(Vector((cx + rj * 1.08 * math.cos(a), y0, cz + rj * 1.08 * math.sin(a))))
    cara_hacia(P, pts_arriba, [(8 + p.x - cx, 8 + p.z - cz) for p in pts_arriba], hueco, (0, 1, 0))
    for j in range(lados):
        j2 = (j + 1) % lados
        m = (pts_arriba[j] + pts_arriba[j2]) / 2
        cara_hacia(P, [pts_abajo[j], pts_abajo[j2], pts_arriba[j2], pts_arriba[j]],
                   [(2 * j, 15.5), (2 * j + 2, 15.5), (2 * j + 2, 15.0), (2 * j, 15.0)], hueco, (m.x - cx, 0, m.z - cz))

def solido_altura(P, zs, altos, x0, x1, hueco, y0=0.0):
    """Un apoyo de madera: de x0 a x1 de grueso, a lo largo de z por `zs` y con la cara de arriba en `altos` (puede ser
    concava: la cuna de un barril); la veta, de arriba abajo en los lados y a lo largo en lo de arriba."""
    n = len(zs)
    for x, s in ((x0, -1), (x1, 1)):
        # el lado entero de una vez, en triangulos desde el medio de abajo (la cuna es concava)
        zm = (zs[0] + zs[-1]) / 2
        for i in range(n - 1):
            za, zb, ya, yb = zs[i], zs[i + 1], altos[i], altos[i + 1]
            cara_hacia(P, [(x, y0, za), (x, y0, zb), (x, yb, zb), (x, ya, za)],
                       [(za, 16 - y0), (zb, 16 - y0), (zb, 16 - yb), (za, 16 - ya)], hueco, (s, 0, 0))
    for i in range(n - 1):
        za, zb, ya, yb = zs[i], zs[i + 1], altos[i], altos[i + 1]
        dz, dy = zb - za, yb - ya
        cara_hacia(P, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)],
                   [(x0, za), (x1, za), (x1, zb), (x0, zb)], hueco, (0, dz, -dy))
    caja(P, (x0, y0, zs[0]), (x1, altos[0], zs[0]), hueco, caras="n")
    caja(P, (x0, y0, zs[-1]), (x1, altos[-1], zs[-1]), hueco, caras="s")

# ---------------------------------------------------------------- las velas derretidas en su plato
def velas_derretidas():
    P = Pieza()
    # el plato: el borde que sube, el ala y el fondo (sin la cara de abajo: va siempre sobre algo)
    torno(P, [(3.9, 0.0), (4.6, 0.8), (3.9, 0.55), (0.0, 0.55)], 10, "plato", cx=8, cz=8)
    charco(P, 8, 8, 0.55, 0.78, 2.9, sem=3)
    vela(P, 6.4, 6.9, 0.78, 5.6, 1.15, sem=1)
    vela(P, 9.7, 7.6, 0.78, 3.6, 1.05, sem=2)
    vela(P, 7.6, 9.9, 0.78, 2.5, 1.0, sem=4, llama_alto=3.2)
    return P

# ---------------------------------------------------------------- el candelabro de mesa
def candelabro_mesa():
    P = Pieza()
    # el pie abombado y el tallo torneado (un anillo y un nudo)
    torno(P, [(3.2, 0.0), (3.2, 0.45), (2.3, 1.0), (1.1, 1.6), (0.6, 2.4), (0.95, 3.2), (0.5, 4.2), (0.45, 6.6),
              (0.85, 7.3), (0.5, 8.0), (0.5, 8.6)], 8, "oro", cx=8, cz=8, giro0=math.pi / 8)
    # los brazos: salen del tallo en curva y suben (en x)
    for s in (-1, 1):
        eje = [(8 + s * 0.3, 8.3, 8), (8 + s * 2.2, 7.85, 8), (8 + s * 4.2, 8.3, 8), (8 + s * 5.1, 9.3, 8),
               (8 + s * 5.25, 9.9, 8)]
        tubo(P, eje, [0.42] * len(eje), 5, 0.0, [0.0] * len(eje), "oro", v_de=lambda i: 2.0 * i, transporte=True)
    # los platillos y las velas (las de los lados mas bajas)
    for (x, y, alto, sem, ch) in ((8 - 5.25, 9.9, 3.4, 5, 0), (8 + 5.25, 9.9, 3.4, 6, 1), (8.0, 8.6, 4.8, 7, 1)):
        torno(P, [(0.0, y - 0.25), (1.3, y + 0.45), (0.7, y + 0.45)], 8, "oro", cx=x, cz=8, giro0=math.pi / 8)
        vela(P, x, 8, y + 0.35, alto, 0.72, lados=6, sem=sem, llama_alto=3.0, chorretones=ch)
    return P

# ---------------------------------------------------------------- la jarra de vino y dos copas
def copa(P, cx, cz, sem=0):
    """Una copa de oro: el pie, el tallo con su nudo, la copa (por fuera y por dentro) y el vino."""
    torno(P, [(1.35, 0.0), (1.35, 0.25), (0.35, 0.8), (0.6, 1.75), (0.3, 2.5), (1.0, 3.1), (1.35, 4.2), (1.38, 5.2),
              (1.15, 5.25)], 6, "oro", cx=cx, cz=cz, giro0=sem)
    torno(P, [(1.0, 4.55), (1.15, 5.25)], 6, "oro", cx=cx, cz=cz, giro0=sem, dentro=True)
    torno(P, [(0.0, 4.55), (1.0, 4.55)], 6, "vino", cx=cx, cz=cz, giro0=sem, dentro=True)

def jarra_copas():
    P = Pieza()
    jx, jz = 5.6, 7.6
    # la panza, el cuello y la boca de la jarra
    torno(P, [(2.2, 0.0), (2.95, 1.2), (3.25, 2.9), (3.1, 4.6), (2.3, 6.3), (1.6, 7.4), (1.6, 8.4), (1.95, 9.1),
              (1.6, 9.15)], 8, "barro", cx=jx, cz=jz, giro0=math.pi / 8)
    torno(P, [(1.35, 8.1), (1.6, 9.15)], 8, "barro", cx=jx, cz=jz, dentro=True, giro0=math.pi / 8)
    torno(P, [(0.0, 8.1), (1.35, 8.1)], 8, "vino", cx=jx, cz=jz, dentro=True, giro0=math.pi / 8)
    # el pico: el borde de la boca que sale hacia el norte
    caja(P, (jx - 0.55, 8.75, jz - 2.45), (jx + 0.55, 9.05, jz - 1.55), "barro", caras="nsewu")
    # el asa, al oeste: del cuello a la panza
    eje = [(jx - 1.55, 8.0, jz), (jx - 3.3, 8.0, jz), (jx - 4.05, 6.2, jz), (jx - 3.7, 4.2, jz), (jx - 2.9, 3.4, jz)]
    tubo(P, eje, [0.5] * len(eje), 4, math.pi / 4, [0.0] * len(eje), "barro", v_de=lambda i: 2.0 * i, transporte=True)
    copa(P, 11.6, 5.6, sem=0.3)
    copa(P, 12.1, 10.9, sem=1.1)
    return P

# ---------------------------------------------------------------- las vasijas
def vasija(P, cx, cz, perfil, tapon, asas=None, giro=0.0, lados=8):
    """Una vasija de barro de `perfil` (de abajo a la boca, que se mete un poco hacia dentro) con su tapon de corcho
    (`tapon`: el radio y la y de la boca) y, si las lleva, dos asas (`asas`: (y de arriba, y de abajo, lo que salen))."""
    torno(P, perfil, lados, "barro", cx=cx, cz=cz, giro0=giro)
    rt, yt = tapon
    torno(P, [(rt * 1.04, yt - 0.2), (rt, yt + 0.6), (0.0, yt + 0.8)], 6, "corcho", cx=cx, cz=cz)
    if asas:
        ya, yb, sale = asas
        for s in (-1, 1):
            ang = giro + (0 if s > 0 else math.pi)
            r0 = [p[0] for p in perfil if p[1] >= ya - 0.01][0]
            r1 = max(p[0] for p in perfil if yb - 1.0 <= p[1] <= yb + 1.0)
            eje = []
            for k in range(4):
                t = k / 3
                d = r0 + (r1 - r0) * t + sale * math.sin(math.pi * t) - 0.15
                y = ya + (yb - ya) * t
                eje.append((cx + d * math.cos(ang), y, cz + d * math.sin(ang)))
            tubo(P, eje, [0.38] * len(eje), 4, math.pi / 4, [0.0] * len(eje), "barro", v_de=lambda i: 1.8 * i,
                 transporte=True)

def vasijas():
    P = Pieza()
    # el anfora (alta, con asas)
    vasija(P, 5.0, 5.0, [(1.3, 0.0), (2.6, 2.2), (3.0, 4.4), (2.7, 6.5), (1.7, 8.1), (1.05, 9.0), (1.45, 10.1),
                         (1.05, 10.2)], (1.0, 9.7), asas=(9.0, 7.0, 0.9), giro=0.4)
    # la tinaja (ancha y baja)
    vasija(P, 11.2, 5.4, [(1.6, 0.0), (2.6, 1.8), (2.7, 3.8), (2.1, 5.9), (1.3, 6.9), (1.55, 7.7), (1.2, 7.75)],
           (1.15, 7.25), giro=1.3)
    # el cantaro (pequeno, de cuello largo)
    vasija(P, 6.6, 11.3, [(1.1, 0.0), (2.05, 1.6), (2.15, 3.1), (1.5, 4.5), (0.85, 5.2), (1.1, 6.55), (0.78, 6.5)],
           (0.74, 6.1), giro=2.2)
    return P

# ---------------------------------------------------------------- el barril tumbado en su burro
def barril_tumbado():
    P = Pieza()
    # el barril de pie (a lo largo de y, de 1 a 15, en (8, 8)): las tapas metidas en el jable y las duelas abombadas
    B = Pieza()
    duelas = [(5.12, 1.0), (5.55, 4.5), (5.7, 8.0), (5.55, 11.5), (5.12, 15.0)]
    torno(B, [(4.75, 1.65)] + duelas + [(4.75, 14.35)], 10, "duelas", cx=8, cz=8, tapa_abajo="tapa", tapa_arriba="tapa")
    # los aros de hierro: una banda que sobresale un poco de las duelas, dos en cada punta
    def r_en(y):
        for (r0, y0), (r1, y1) in zip(duelas, duelas[1:]):
            if y0 <= y <= y1:
                return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
        return 5.12
    for (ya, yb) in ((1.9, 2.9), (4.2, 4.9), (11.1, 11.8), (13.1, 14.1)):
        torno(B, [(r_en(ya) + 0.17, ya), (r_en(yb) + 0.17, yb)], 10, "h", cx=8, cz=8)
    # tumbado: el eje a lo largo de x, a 9,5 de alto
    P.extender(B, Matrix.Translation((0, 1.5, 0)) @ rot("Z", 90, (8, 8, 8)))
    # el tapon (arriba, en medio) y la espita (en la tapa del este, abajo)
    torno(P, [(0.7, 15.1), (0.62, 15.4), (0.0, 15.45)], 6, "m", cx=8, cz=8)
    caja(P, (14.3, 6.3, 7.65), (15.9, 6.95, 8.35), "m", caras="nsewud")
    caja(P, (15.2, 6.95, 7.8), (15.6, 7.6, 8.2), "h", caras="nsewu")
    # el burro: dos apoyos con la cuna redonda (el radio del barril mas un poco) y dos largueros abajo
    zs = [2.2, 3.4, 5.0, 8.0, 11.0, 12.6, 13.8]
    def cuna(z):
        d = 5.85 ** 2 - (z - 8) ** 2
        return min(6.9, 9.5 - math.sqrt(d)) if d > 0 else 6.9
    altos = [cuna(z) for z in zs]
    for x0 in (2.2, 11.8):
        solido_altura(P, zs, altos, x0, x0 + 2.0, "m")
    for z0 in (3.0, 12.0):
        caja(P, (1.6, 0.4, z0), (14.4, 1.6, z0 + 1.0), "m", caras="nsewu")
    return P

# ---------------------------------------------------------------- la comida: pan, queso, cuchillo y manzanas
def comida_mesa():
    P = Pieza()
    # la tabla de cortar
    caja(P, (1.5, 0.0, 3.0), (14.5, 0.8, 13.0), "tabla", caras="nsewu")
    # la hogaza: una cupula alargada en x
    H = Pieza()
    torno(H, [(2.6, 0.8), (2.9, 1.7), (2.55, 2.9), (1.6, 3.75), (0.0, 4.1)], 10, "pan", cx=5.5, cz=7.0)
    P.extender(escalar(H, (5.5, 0.8, 7.0), (1.3, 1.0, 1.0)))
    # el queso: la rueda con su cuna cortada (se ve lo de dentro) y la cuna, al lado
    perfil = [(0.0, 0.8), (2.3, 0.8), (2.5, 1.1), (2.5, 2.55), (2.3, 2.85), (0.0, 2.85)]
    torno(P, perfil[1:], 10, "queso", cx=11.5, cz=6.0, a0=0.5, a1=0.5 + 2 * math.pi - 1.05, cortes="queso",
          tapa_arriba="queso")
    C = Pieza()
    torno(C, perfil[1:], 2, "queso", cx=11.5, cz=6.0, a0=-0.55, a1=0.5, cortes="queso", tapa_arriba="queso")
    P.extender(C, Matrix.Translation((1.4, 0.0, 2.4)))
    # el cuchillo: la hoja y el mango
    caja(P, (8.6, 0.8, 10.3), (12.4, 1.05, 11.0), "acero", caras="nsewu")
    caja(P, (12.4, 0.8, 10.2), (14.2, 1.35, 11.1), "m", caras="nsewu")
    # dos manzanas con su rabito
    for (x, z) in ((4.6, 11.2), (6.9, 11.6)):
        esfera(P, (x, 1.85, z), 1.05, "manzana", lados=6, pisos=4, escala=(1.0, 0.92, 1.0))
        caja(P, (x - 0.1, 2.75, z - 0.1), (x + 0.1, 3.3, z + 0.1), "m", caras="nsew")
    return P

MODELOS = {
    "velas_derretidas": velas_derretidas,
    "candelabro_mesa": candelabro_mesa,
    "jarra_copas": jarra_copas,
    "vasijas": vasijas,
    "barril_tumbado": barril_tumbado,
    "comida_mesa": comida_mesa,
}
'''


def guardar(nombres=None):
    """Escribe `objetos/<modelo>.json` de cada modelo (o de los de `nombres`)."""
    M3.guardar(CODIGO_GEOMETRIA, SALIDA, nombres)


def codigo(url_base, nombres=None):
    """El codigo para el Blender del usuario (la escena `DC_objetos`; las texturas de `url_base` + nombre + .png)."""
    return M3.codigo_blender(CODIGO_GEOMETRIA, "DC_objetos", url_base, TEXTURAS, nombres)


if __name__ == "__main__":
    solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
    if "--guardar" in sys.argv:
        guardar(solo)
    elif "--codigo" in sys.argv:
        print(codigo(sys.argv[sys.argv.index("--codigo") + 1], solo))
