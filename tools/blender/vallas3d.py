"""Las vallas hechas en Blender (parte 12g, 3-12-2026; el formulario de 60, respuesta 60: "quiero que gastes Blender para
hacer las vallas y demas cosas"; el de 40 de la 11b, 24 y 25: "de troncos torcidos", "con cuerdas, clavos y tablas rotas";
y el estilo de siempre: "basandose en el Minecraft, no ultra realista", pintado a 128 x 128).

Lo que se hace aqui se arma en el Blender del usuario (por el MCP): cada modelo es un objeto `dc_<modelo>` de la escena
`DC_vallas`, hecho con bmesh en pixeles del juego (1 unidad de Blender = 1/16 de bloque; los ejes, los del juego: x este, y
arriba, z sur; el objeto va girado 90 grados en x para verlo de pie en Blender) con sus uv (1:1 con las texturas del juego:
16 pixeles del modelo = la textura entera) y un material por cada hueco de textura (`corteza`, `tapa`, `tabla`, `cuerda`,
`clavo`, `madera`, `madera_tapa`; los de ver, con las texturas del repositorio de un commit). Despues se exportan las caras
(`codigo_exportar`: las del objeto ya evaluado —con sus modificadores—, de 3 o 4 puntos —lo de mas, en triangulos—, con
sus uv, su normal y su hueco de textura) y `importar` las guarda en `tools/blender/vallas/<modelo>.json`; `bloques.py` las
pone en los modelos del cargador `darkcraft:poligonos` de cada bloque (cada hueco, con la textura de cada madera).

Los modelos:
- **La valla de troncos** (`troncos_poste_0..2`, `troncos_lado_0..2`): el poste, un tronco redondo de ocho caras torcido
  (el eje se va moviendo y las caras giran con la altura: la corteza da la vuelta), mas gordo abajo, con un nudo, un munon
  de rama y la testa cortada en bisel; los lados, varas redondas de seis caras que se tuercen un poco (en el borde del
  bloque, siempre en el mismo sitio: casan con las del bloque de al lado), atadas al poste con vueltas de cuerda; el lado 1,
  con una tabla clavada (dos clavos por vara) y el 2, con una sola vara, una tabla rota que cuelga de un clavo y el munon
  de la vara de abajo, rota.
- **La valla de tablas** (`tablas_poste_0..1`, `tablas_lado_0..1`, de todas las maderas): el poste cuadrado con los cantos
  matados y la cabeza plana (asi uno encima de otro hacen un palo seguido); dos largueros con los cantos matados, metidos en el poste y sujetos con
  una clavija; el lado 1 con el larguero de abajo algo combado.
- **La cancela** (`cancela`, `cancela_abierta`, `cancela_muro`, `cancela_muro_abierta`): dos postes y dos hojas de tablas
  con su travesano en diagonal, pernios de hierro y el pasador en medio; abierta, cada hoja girada hacia dentro.
Los objetos (el inventario) los arma `bloques.py` con estas piezas.

La geometria es pura (`CODIGO_GEOMETRIA`: solo math, random y Vector / Matrix): en Blender va con los de `mathutils` y
fuera con `_Vector` / `_Matrix` de aqui, asi las caras que se guardan son las mismas que se ven en Blender (se comprobo:
mismas caras que lo exportado de Blender).

Uso: `python3 tools/blender/vallas3d.py --codigo <url_base> > /tmp/x.py` (el codigo para Blender: se ejecuta alli y se
revisa con vistas); `python3 tools/blender/vallas3d.py --guardar [--solo modelo,...]` (escribe `vallas/<modelo>.json` sin
Blender); y si hace falta lo de Blender, `codigo_exportar(modelo)` alli y `--importar <fichero de lo exportado>` aqui.
"""
import base64
import json
import os
import sys
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "vallas")

# las texturas de ver en Blender (los huecos; las de la madera, las del roble viejo)
TEXTURAS_VER = {
    "corteza": "corteza_valla", "tapa": "tronco_roble_tapa", "tabla": "viga_gris_lado", "cuerda": "cuerda_trenzada",
    "clavo": "hierro_forjado", "madera": "viga_roble_lado", "madera_tapa": "viga_roble_tapa",
}

# La geometria (pura: solo math, random y Vector / Matrix de mathutils; fuera de Blender, con `_Vector` / `_Matrix`)
CODIGO_GEOMETRIA = r'''
# ---------------------------------------------------------------- lo que se arma: caras con su hueco y sus uv
class Pieza:
    """Las caras de un modelo, en pixeles del juego (x este, y arriba, z sur): cada una con sus puntos (en el orden que da la
    normal hacia fuera), sus uv (en pixeles de la textura, v hacia abajo, como en el juego) y su hueco."""
    def __init__(self):
        self.caras = []

    def cara(self, pts, uvs, hueco):
        self.caras.append(([Vector(p) for p in pts], [tuple(u) for u in uvs], hueco))

    def extender(self, otra, m=None):
        for pts, uvs, h in otra.caras:
            self.caras.append(([m @ p if m is not None else p.copy() for p in pts], list(uvs), h))

def _normal(pts):
    n = Vector((0, 0, 0))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n.normalized() if n.length > 1e-9 else n

def cara_hacia(P, pts, uvs, hueco, fuera):
    """Una cara con su normal hacia `fuera` (si no, al reves)."""
    if _normal([Vector(p) for p in pts]).dot(Vector(fuera)) < 0:
        pts = list(reversed(pts))
        uvs = list(reversed(uvs))
    P.cara(pts, uvs, hueco)

def ruido1(sem, t):
    """Un ruido suave de una variable (suma de senos con fases de la semilla), de -1 a 1."""
    r = random.Random(sem)
    s = 0.0
    for k in (1.0, 2.3, 4.1):
        s += math.sin(t * k * 0.55 + r.uniform(0, 6.283)) / k
    return s / 1.6

# ---------------------------------------------------------------- un tubo (troncos, varas)
def tubo(P, eje, radios, lados, giro0, giros, hueco, u0=0.0, v_de=None, tapa_ini=None, tapa_fin=None, dir_eje=None,
         uv_tapa=None, mover=None):
    """Un tubo de `lados` caras a lo largo de `eje` (puntos), con `radios[i]` y el giro `giros[i]` (radianes) en cada uno;
    las caras van dando la vuelta con el giro (la corteza se tuerce). `v_de(i)`: la v de cada anillo (en pixeles); la u, la
    vuelta (de u0 en adelante, el ancho de cada cara el de su lado). `tapa_ini` / `tapa_fin`: el hueco de las tapas (o None:
    abierto). Los anillos van en el plano perpendicular a `dir_eje` (si no, al tramo). `mover(i, j, p)`: el punto j del anillo
    i, cambiado (la testa en bisel). La u de la vuelta entera, como mucho de u0 a 16 (el juego no deja salir de la textura).
    Devuelve los anillos."""
    anillos = []
    n = len(eje)
    for i in range(n):
        if dir_eje is not None:
            d = Vector(dir_eje).normalized()
        else:
            a = eje[max(0, i - 1)]
            b = eje[min(n - 1, i + 1)]
            d = (Vector(b) - Vector(a)).normalized()
        ref = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
        e1 = ref.cross(d).normalized()
        e2 = d.cross(e1).normalized()
        c = Vector(eje[i])
        an = []
        for j in range(lados):
            ang = giro0 + giros[i] + 2 * math.pi * j / lados
            q = c + (e1 * math.cos(ang) + e2 * math.sin(ang)) * radios[i]
            an.append(mover(i, j, q) if mover else q)
        anillos.append(an)
    # las caras de los lados: la u de cada lado (el ancho del lado, en el radio de en medio)
    rm = sum(radios) / len(radios)
    w = min(2 * math.pi * rm / lados, (16.0 - u0) / lados)
    for i in range(n - 1):
        va = v_de(i) if v_de else 0.0
        vb = v_de(i + 1) if v_de else 0.0
        for j in range(lados):
            j2 = (j + 1) % lados
            ua, ub = u0 + j * w, u0 + (j + 1) * w
            pts = [anillos[i][j], anillos[i][j2], anillos[i + 1][j2], anillos[i + 1][j]]
            uvs = [(ua, va), (ub, va), (ub, vb), (ua, vb)]
            centro = (Vector(eje[i]) + Vector(eje[i + 1])) / 2
            fuera = (pts[0] + pts[1] + pts[2] + pts[3]) / 4 - centro
            cara_hacia(P, pts, uvs, hueco, fuera)
    for tapa, i, signo in ((tapa_ini, 0, -1), (tapa_fin, n - 1, 1)):
        if tapa is None:
            continue
        c = Vector(eje[i])
        d = (Vector(eje[min(n - 1, i + 1)]) - Vector(eje[max(0, i - 1)])).normalized() * signo
        pts = anillos[i]
        if uv_tapa is not None:
            uvs = [uv_tapa(p, c) for p in pts]
        else:
            uvs = [(8 + (p - c).x, 8 + (p - c).z) for p in pts]
        cara_hacia(P, pts, uvs, tapa, d)
    return anillos

def caja(P, a, b, hueco, caras="nsewud", uvs=None):
    """Una caja de a a b (pixeles) con sus uv como las del juego (las de cada cara, de su sitio en el bloque)."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    if "n" in caras:
        cara_hacia(P, [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)],
                   [(16 - x1, 16 - y0), (16 - x0, 16 - y0), (16 - x0, 16 - y1), (16 - x1, 16 - y1)], hueco, (0, 0, -1))
    if "s" in caras:
        cara_hacia(P, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
                   [(x0, 16 - y0), (x1, 16 - y0), (x1, 16 - y1), (x0, 16 - y1)], hueco, (0, 0, 1))
    if "w" in caras:
        cara_hacia(P, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
                   [(z0, 16 - y0), (z1, 16 - y0), (z1, 16 - y1), (z0, 16 - y1)], hueco, (-1, 0, 0))
    if "e" in caras:
        cara_hacia(P, [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)],
                   [(16 - z1, 16 - y0), (16 - z0, 16 - y0), (16 - z0, 16 - y1), (16 - z1, 16 - y1)], hueco, (1, 0, 0))
    if "u" in caras:
        cara_hacia(P, [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)],
                   [(x0, z1), (x1, z1), (x1, z0), (x0, z0)], hueco, (0, 1, 0))
    if "d" in caras:
        cara_hacia(P, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
                   [(x0, 16 - z0), (x1, 16 - z0), (x1, 16 - z1), (x0, 16 - z1)], hueco, (0, -1, 0))

def girada(P, m):
    Q = Pieza()
    Q.extender(P, m)
    return Q

def rot(eje, grados, centro):
    c = Vector(centro)
    return Matrix.Translation(c) @ Matrix.Rotation(math.radians(grados), 4, eje) @ Matrix.Translation(-c)

# ---------------------------------------------------------------- la valla de troncos
def poste_tronco(sem, alto=16.0, grueso=2.15, lados=8):
    """El poste: un tronco torcido de ocho caras (mas gordo abajo), un nudo, un munon de rama y la testa en bisel."""
    r = random.Random(sem)
    P = Pieza()
    n = 9
    eje, radios, giros = [], [], []
    yk = r.uniform(4.5, 10.5)        # el nudo
    for i in range(n):
        t = i / (n - 1)
        y = alto * t
        dx = 0.55 * ruido1(sem * 7 + 1, y * 0.35)
        dz = 0.55 * ruido1(sem * 7 + 2, y * 0.35)
        eje.append((8 + dx, y, 8 + dz))
        rr = grueso * (1.10 - 0.14 * t) * (1 + 0.04 * ruido1(sem * 7 + 3, y))
        if abs(y - yk) < 1.2:
            rr *= 1.10
        radios.append(rr)
        giros.append(0.075 * y * (1 if sem % 2 else -1))
    # la testa en bisel: el anillo de arriba, mas bajo por un lado (hasta 0,9)
    fi = r.uniform(0, 2 * math.pi)
    ct = Vector(eje[-1])

    def bisel(i, j, p):
        if i != n - 1:
            return p
        d = p - ct
        return Vector((p.x, p.y - 0.9 * (1 + math.cos(math.atan2(d.z, d.x) - fi)) / 2, p.z))
    an = tubo(P, eje, radios, lados, r.uniform(0, 1), giros, "corteza", u0=0.0,
              v_de=lambda i: 16 - eje[i][1], tapa_ini="tapa", tapa_fin=None, dir_eje=(0, 1, 0), mover=bisel)
    tope = an[-1]
    # la testa: el anillo de arriba (en bisel) con la tapa
    cara_hacia(P, list(tope), [(8 + (p - ct).x, 8 + (p - ct).z) for p in tope], "tapa", (0, 1, 0))
    # el munon de rama: un tubo de seis caras que sale hacia arriba, con su testa
    ym = r.uniform(9.5, 12.5)
    a = r.uniform(0, 2 * math.pi)
    base = Vector((8 + math.cos(a) * 1.0, ym, 8 + math.sin(a) * 1.0))
    punta = base + Vector((math.cos(a) * 3.4, 1.9, math.sin(a) * 3.4))
    eje_m = [tuple(base), tuple(base.lerp(punta, 0.5)), tuple(punta)]
    tubo(P, eje_m, [1.05, 0.95, 0.85], 6, 0.3, [0, 0.1, 0.2], "corteza", u0=2.0, v_de=lambda i: (4.0, 6.2, 8.4)[i],
         tapa_fin="tapa")
    return P

def vara(P, sem, y, z1=6.6, g=1.15, lados=6, x=8.0):
    """Una vara redonda de seis caras del borde del bloque (z = 0, siempre en (x, y): casa con la del bloque de al lado) al
    poste (z1, metida en el), que se tuerce un poco por el medio."""
    n = 6
    eje, radios, giros = [], [], []
    for i in range(n):
        t = i / (n - 1)
        z = z1 * t
        m = math.sin(math.pi * t) ** 0.8          # 0 en el borde
        dx = 0.45 * ruido1(sem * 5 + 1, z * 0.6) * m
        dy = 0.35 * ruido1(sem * 5 + 2, z * 0.6) * m
        eje.append((x + dx, y + dy, z))
        radios.append(g * (1 + 0.05 * ruido1(sem * 5 + 3, z) * m))
        giros.append(0.06 * z)
    tubo(P, eje, radios, lados, math.pi / 2, giros, "corteza", u0=0.0, v_de=lambda i: eje[i][2], tapa_ini="tapa",
         dir_eje=(0, 0, 1), uv_tapa=lambda p, c: (8 + (p - c).x, 8 - (p - c).y))
    return eje

def atadura(P, eje_vara, z, g=1.15, vueltas=2):
    """Las vueltas de cuerda de la vara junto al poste (aros de seis caras un poco mas gordos que la vara)."""
    for k in range(vueltas):
        zz = z + k * 0.62
        # el centro de la vara en esa z
        c = None
        for i in range(len(eje_vara) - 1):
            a, b = eje_vara[i], eje_vara[i + 1]
            if a[2] <= zz <= b[2]:
                t = (zz - a[2]) / max(1e-6, b[2] - a[2])
                c = Vector(a).lerp(Vector(b), t)
                break
        if c is None:
            c = Vector(eje_vara[-1])
        eje = [(c.x, c.y, zz - 0.25), (c.x, c.y, zz + 0.25)]
        tubo(P, eje, [g + 0.32, g + 0.32], 6, math.pi / 2 + k * 0.4, [0, 0], "cuerda", u0=k * 3.0,
             v_de=lambda i: (6.0, 6.5)[i], tapa_ini=None, tapa_fin=None, dir_eje=(0, 0, 1))
        # los costados del aro (de la vara al aro): un anillo plano a cada lado
        for zc, s in ((zz - 0.25, -1), (zz + 0.25, 1)):
            for j in range(6):
                a1 = math.pi / 2 + k * 0.4 + 2 * math.pi * j / 6
                a2 = math.pi / 2 + k * 0.4 + 2 * math.pi * (j + 1) / 6
                pi1 = (c.x + math.cos(a1) * g, c.y + math.sin(a1) * g, zc)
                pi2 = (c.x + math.cos(a2) * g, c.y + math.sin(a2) * g, zc)
                po1 = (c.x + math.cos(a1) * (g + 0.32), c.y + math.sin(a1) * (g + 0.32), zc)
                po2 = (c.x + math.cos(a2) * (g + 0.32), c.y + math.sin(a2) * (g + 0.32), zc)
                cara_hacia(P, [pi1, pi2, po2, po1], [(j, 6), (j + 1, 6), (j + 1, 6.32), (j, 6.32)], "cuerda", (0, 0, s))

def tabla(P, x0, x1, y0, y1, z0, z1, m=None, rota=None):
    """Una tabla (una caja con la veta a lo largo de y); `rota`: el contorno roto por abajo (una linea quebrada)."""
    Q = Pieza()
    if rota is None:
        # (la textura de la tabla es la de una viga: la veta de arriba abajo; la de la caja ya va asi)
        caja(Q, (x0, y0, z0), (x1, y1, z1), "tabla")
    else:
        # el contorno en el plano z-y (la tabla va de canto en x): arriba recto, abajo roto
        cont = [(z0, y1), (z1, y1)]
        cont += [(z1 - (z1 - z0) * t, y0 + h) for t, h in rota]
        cont.append((z0, y0 + rota[-1][1]))
        # las dos caras grandes (en x0 y en x1) y los cantos
        for x, s in ((x0, -1), (x1, 1)):
            pts = [(x, yy, zz) for zz, yy in cont]
            uvs = [(zz, 16 - yy) for zz, yy in cont]
            # en triangulos (el contorno no es convexo): un abanico desde el centro de la tabla (se ve todo el contorno)
            cz = (z0 + z1) / 2
            cy = (y1 + y0 + min(h for _, h in rota)) / 2
            for i in range(len(cont)):
                a, b = cont[i], cont[(i + 1) % len(cont)]
                tri = [(x, cy, cz), (x, a[1], a[0]), (x, b[1], b[0])]
                cara_hacia(Q, tri, [(cz, 16 - cy), (a[0], 16 - a[1]), (b[0], 16 - b[1])], "tabla", (s, 0, 0))
        for i in range(len(cont)):
            a, b = cont[i], cont[(i + 1) % len(cont)]
            pts = [(x0, a[1], a[0]), (x1, a[1], a[0]), (x1, b[1], b[0]), (x0, b[1], b[0])]
            medio = Vector(((x0 + x1) / 2, (a[1] + b[1]) / 2, (a[0] + b[0]) / 2))
            centro = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
            largo = math.hypot(b[0] - a[0], b[1] - a[1])
            cara_hacia(Q, pts, [(0, 0), (x1 - x0, 0), (x1 - x0, largo), (0, largo)], "tabla", medio - centro)
    P.extender(Q, m)

def clavo(P, x, y, z, hacia=1, m=None):
    """La cabeza de un clavo (una caja de 0,7 x 0,7 que sale 0,3) en la cara x de algo."""
    Q = Pieza()
    if hacia > 0:
        caja(Q, (x, y - 0.35, z - 0.35), (x + 0.3, y + 0.35, z + 0.35), "clavo", caras="nseud")
    else:
        caja(Q, (x - 0.3, y - 0.35, z - 0.35), (x, y + 0.35, z + 0.35), "clavo", caras="nswud")
    P.extender(Q, m)

def lado_tronco(k):
    """Los tres lados de la valla de troncos (mirando al norte: del borde z = 0 al poste)."""
    P = Pieza()
    if k == 0:
        e1 = vara(P, 11, 5.6)
        e2 = vara(P, 12, 12.2)
        atadura(P, e1, 4.0)
        atadura(P, e2, 4.0)
    elif k == 1:
        e1 = vara(P, 13, 5.6)
        e2 = vara(P, 14, 12.2)
        atadura(P, e2, 4.0)
        tabla(P, 9.25, 10.05, 3.2, 14.4, 0.6, 4.4)
        for yy in (5.6, 12.2):
            for zz in (1.5, 3.5):
                clavo(P, 10.05, yy, zz)
    else:
        e2 = vara(P, 15, 12.2)
        atadura(P, e2, 4.0)
        # la tabla rota que cuelga de un clavo (girada desde el clavo)
        rota = [(0.0, 3.2), (0.22, 2.1), (0.4, 2.9), (0.58, 1.4), (0.78, 2.4), (1.0, 1.8)]
        m = rot("X", -18.0, (9.6, 12.2, 2.5))
        tabla(P, 9.25, 10.05, 4.6, 14.2, 0.7, 4.3, m=m, rota=rota)
        clavo(P, 10.05, 12.2, 2.5)
        # el munon de la vara de abajo, rota junto al poste
        eje = [(8.0, 5.4, 6.6), (8.05, 5.5, 4.8), (8.15, 5.6, 3.6)]
        tubo(P, eje, [1.15, 1.12, 1.08], 6, math.pi / 2, [0, 0.05, 0.1], "corteza", u0=1.0,
             v_de=lambda i: (6.6, 4.8, 3.6)[i], tapa_fin="tapa", dir_eje=(0, 0, -1),
             uv_tapa=lambda p, c: (8 + (p - c).x, 8 - (p - c).y))
    return P

# ---------------------------------------------------------------- la valla de tablas
def poste_tablas(k):
    """El poste cuadrado de 4 (de 6 a 10) con los cantos matados (0,6) y la cabeza plana: los postes de una valla puestos uno
    encima de otro (las espalderas de las vinas, los del pozo, el enrejado de las aspas de los molinos) hacen un palo seguido
    (con la punta de diamante quedaba una muesca en cada junta). `k`: la madera de las caras empieza en otro sitio."""
    P = Pieza()
    c = 0.6
    sec = [(6 + c, 6), (10 - c, 6), (10, 6 + c), (10, 10 - c), (10 - c, 10), (6 + c, 10), (6, 10 - c), (6, 6 + c)]
    u = 1.4 * k
    for i in range(8):
        (xa, za), (xb, zb) = sec[i], sec[(i + 1) % 8]
        w = math.hypot(xb - xa, zb - za)
        fuera = ((xa + xb) / 2 - 8, 0, (za + zb) / 2 - 8)
        cara_hacia(P, [(xa, 0, za), (xb, 0, zb), (xb, 16, zb), (xa, 16, za)],
                   [(u, 16), (u + w, 16), (u + w, 0), (u, 0)], "madera", fuera)
        u += w
    # arriba y abajo (la testa: el juego las quita si hay otro poste encima o debajo)
    cara_hacia(P, [(x, 16, z) for x, z in sec], [(x, z) for x, z in sec], "madera_tapa", (0, 1, 0))
    cara_hacia(P, [(x, 0, z) for x, z in sec], [(x, 16 - z) for x, z in sec], "madera_tapa", (0, -1, 0))
    return P

def larguero(P, y0, y1, z1=6.4, comba=0.0, x0=7.0, x1=9.0, c=0.4):
    """Un larguero de x0 a x1 y de y0 a y1 con los cantos matados, del borde (z = 0) al poste (z1, metido en el); `comba`:
    lo que baja por el medio. Veta a lo largo (v = z)."""
    sec = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    n = 4
    zs = [z1 * i / (n - 1) for i in range(n)]
    def baja(z):
        return comba * math.sin(math.pi * z / (2 * z1)) if comba else 0.0
    u = 0.0
    for i in range(8):
        (xa, ya), (xb, yb) = sec[i], sec[(i + 1) % 8]
        w = math.hypot(xb - xa, yb - ya)
        fuera = ((xa + xb) / 2 - (x0 + x1) / 2, (ya + yb) / 2 - (y0 + y1) / 2, 0)
        for j in range(n - 1):
            za, zb = zs[j], zs[j + 1]
            cara_hacia(P, [(xa, ya - baja(za), za), (xb, yb - baja(za), za), (xb, yb - baja(zb), zb), (xa, ya - baja(zb), zb)],
                       [(u, za), (u + w, za), (u + w, zb), (u, zb)], "madera", fuera)
        u += w
    # la testa en el borde del bloque (casa con la del bloque de al lado: no se ve)
    cara_hacia(P, [(x, y, 0) for x, y in sec], [(x, 16 - y) for x, y in sec], "madera_tapa", (0, 0, -1))

def lado_tablas(k):
    """Los dos largueros (los de la valla del juego: de 6 a 9 y de 12 a 15), del borde al poste; con una clavija de madera en
    el poste (la cabeza, en la cara de fuera del poste: en el lado, por encima de cada larguero no: se ve de lado)."""
    P = Pieza()
    larguero(P, 6.0, 9.0, comba=0.0 if k == 0 else 0.45)
    larguero(P, 12.0, 15.0)
    return P

# ---------------------------------------------------------------- la cancela
def hoja_cancela(P, x_bisagra, x_centro, y0, abierta, muro=False):
    """Una hoja de la cancela de x_bisagra (junto al poste) a x_centro, como las de las fincas: el montante de la bisagra y el
    del cierre (de 1,5), tres largueros (abajo, en medio y arriba) y la tornapunta en diagonal por fuera (del pie de la
    bisagra a lo alto del cierre: asi no se descuelga), los pernios de hierro por fuera en los largueros de arriba y de abajo
    con sus clavos y, en la de la derecha, el pasador; abierta, girada 90 grados hacia dentro (z +) sobre la bisagra."""
    Q = Pieza()
    s = 1 if x_centro > x_bisagra else -1
    xa, xb = min(x_bisagra, x_centro), max(x_bisagra, x_centro)
    za, zb = 7.25, 8.75                      # lo grueso de la hoja
    # los montantes (de 1,5) y los largueros (de 1,5 de alto, entre los montantes)
    caja(Q, (xa, y0 + 1, za), (xa + 1.5, y0 + 10, zb), "madera")
    caja(Q, (xb - 1.5, y0 + 1, za), (xb, y0 + 10, zb), "madera")
    for ya in (y0 + 1.5, y0 + 5.0, y0 + 8.0):
        caja(Q, (xa + 1.5, ya, za + 0.15), (xb - 1.5, ya + 1.5, zb - 0.15), "madera", caras="udns")
    # la tornapunta por fuera (z de 6,6 a 7,25): del pie de la bisagra a lo alto del cierre
    xh = x_bisagra + s * 1.5                 # junto al montante de la bisagra
    xc = x_centro - s * 1.5                  # junto al del cierre
    p0 = (xh, y0 + 2.2)
    p1 = (xc, y0 + 8.8)
    largo = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    medio = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 6.9)
    D = Pieza()
    caja(D, (medio[0] - largo / 2, medio[1] - 0.55, 6.6), (medio[0] + largo / 2, medio[1] + 0.55, za), "madera",
         caras="nudew")
    Q.extender(D, rot("Z", ang, medio))
    # los pernios: tiras de hierro por fuera, en los largueros de abajo y de arriba, desde la bisagra hasta la mitad, con
    # dos clavos
    for ya in (y0 + 2.25, y0 + 8.75):
        if s > 0:
            caja(Q, (xa - 0.3, ya - 0.35, 6.85), (xa + 3.6, ya + 0.35, za), "clavo", caras="nsewud")
        else:
            caja(Q, (xb - 3.6, ya - 0.35, 6.85), (xb + 0.3, ya + 0.35, za), "clavo", caras="nsewud")
    # el pasador (en la hoja de la derecha): una barra de hierro que pasa a la otra hoja
    if s < 0:
        caja(Q, (xa - 1.2, y0 + 5.4, 6.8), (xa + 1.3, y0 + 6.0, za), "clavo")
        caja(Q, (xa + 0.9, y0 + 5.0, 6.6), (xa + 1.3, y0 + 6.4, 6.8), "clavo")
    if abierta:
        m = rot("Y", -90 * s, (x_bisagra, 0, 8))
        Q = girada(Q, m)
    P.extender(Q)

def cancela(abierta, muro):
    """La cancela (como la del juego: los postes de 0 a 2 y de 14 a 16, en z de 7 a 9; las hojas de 2 a 8 y de 8 a 14); en un
    muro, 3 mas abajo."""
    P = Pieza()
    y0 = 5 - (3 if muro else 0)
    for xa in (0, 14):
        c = 0.4
        x0, x1 = xa, xa + 2
        sec = [(x0 + c, 7), (x1 - c, 7), (x1, 7 + c), (x1, 9 - c), (x1 - c, 9), (x0 + c, 9), (x0, 9 - c), (x0, 7 + c)]
        yt = y0 + 11
        u = 0.0
        for i in range(8):
            (xa_, za), (xb_, zb) = sec[i], sec[(i + 1) % 8]
            w = math.hypot(xb_ - xa_, zb - za)
            fuera = ((xa_ + xb_) / 2 - (x0 + x1) / 2, 0, (za + zb) / 2 - 8)
            cara_hacia(P, [(xa_, y0, za), (xb_, y0, zb), (xb_, yt, zb), (xa_, yt, za)],
                       [(u, 16 - y0), (u + w, 16 - y0), (u + w, 16 - yt), (u, 16 - yt)], "madera", fuera)
            u += w
        cara_hacia(P, [(x, yt, z) for x, z in sec], [(x, z) for x, z in sec], "madera_tapa", (0, 1, 0))
        cara_hacia(P, [(x, y0, z) for x, z in sec], [(x, 16 - z) for x, z in sec], "madera_tapa", (0, -1, 0))
    hoja_cancela(P, 2.0, 8.0, y0, abierta)
    hoja_cancela(P, 14.0, 8.0, y0, abierta)
    return P

# ---------------------------------------------------------------- los modelos y los objetos de Blender
MODELOS = {}
for k in range(3):
    MODELOS["troncos_poste_%d" % k] = (lambda k=k: poste_tronco(101 + k))
    MODELOS["troncos_lado_%d" % k] = (lambda k=k: lado_tronco(k))
for k in range(2):
    MODELOS["tablas_poste_%d" % k] = (lambda k=k: poste_tablas(k))
    MODELOS["tablas_lado_%d" % k] = (lambda k=k: lado_tablas(k))
MODELOS["cancela"] = lambda: cancela(False, False)
MODELOS["cancela_abierta"] = lambda: cancela(True, False)
MODELOS["cancela_muro"] = lambda: cancela(False, True)
MODELOS["cancela_muro_abierta"] = lambda: cancela(True, True)

'''

# Lo de Blender: la escena, los materiales (con las texturas de ver) y los objetos
CODIGO_BLENDER = r'''
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
__GEOMETRIA__

ESCENA = "DC_vallas"
if ESCENA not in bpy.data.scenes:
    bpy.data.scenes.new(ESCENA)
esc = bpy.data.scenes[ESCENA]
bpy.context.window.scene = esc

# ---------------------------------------------------------------- los materiales (uno por hueco de textura)
def material(hueco):
    nombre = "dc_" + hueco
    m = bpy.data.materials.get(nombre)
    if m is not None:
        return m
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    # (por el tipo: con Blender en espanol el nodo se llama "BSDF Principista")
    bsdf = next((nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        salida = next((nd for nd in nt.nodes if nd.type == "OUTPUT_MATERIAL"), None) or nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], salida.inputs["Surface"])
    img = None
    if URL and hueco in TEXTURAS:
        nom_img = "dc_tex_" + TEXTURAS[hueco]
        img = bpy.data.images.get(nom_img)
        if img is None:
            try:
                import urllib.request, tempfile, os
                ruta = os.path.join(tempfile.gettempdir(), nom_img + ".png")
                urllib.request.urlretrieve(URL + TEXTURAS[hueco] + ".png", ruta)
                img = bpy.data.images.load(ruta)
                img.name = nom_img
                img.pack()
                os.remove(ruta)
            except Exception as ex:
                print("sin textura", hueco, ex)
                img = None
    if img is not None:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = img
        tx.interpolation = "Closest"
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(tx.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.9
    return m

HUECOS = ["corteza", "tapa", "tabla", "cuerda", "clavo", "madera", "madera_tapa"]

def objeto(nombre, P, donde=(0, 0, 0)):
    """El objeto `dc_<nombre>` con las caras de P (una malla con sus uv y un material por hueco)."""
    on = "dc_" + nombre
    viejo = bpy.data.objects.get(on)
    if viejo is not None:
        bpy.data.objects.remove(viejo, do_unlink=True)
    me = bpy.data.meshes.new(on)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    idx = {h: i for i, h in enumerate(HUECOS)}
    cache = {}
    for pts, uvs, h in P.caras:
        vs = []
        for p in pts:
            key = (round(p.x, 4), round(p.y, 4), round(p.z, 4))
            v = cache.get(key)
            if v is None:
                v = bm.verts.new(key)
                cache[key] = v
            vs.append(v)
        if len(set(vs)) < 3:
            continue
        try:
            f = bm.faces.new(vs)
        except ValueError:
            # la cara ya esta (dos caras con los mismos puntos): una copia con vertices propios
            vs2 = [bm.verts.new(v.co) for v in vs]
            f = bm.faces.new(vs2)
        f.material_index = idx[h]
        for lp, (u, v) in zip(f.loops, uvs):
            lp[uvl].uv = (u / 16.0, 1.0 - v / 16.0)
    bm.to_mesh(me)
    bm.free()
    for h in HUECOS:
        me.materials.append(material(h))
    ob = bpy.data.objects.new(on, me)
    esc.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = donde
    ob["dc_modelo"] = nombre
    return ob

def armar(nombres=None):
    hechos = []
    for i, (nombre, fn) in enumerate(MODELOS.items()):
        if nombres and nombre not in nombres:
            continue
        P = fn()
        col, fila = i % 6, i // 6
        objeto(nombre, P, donde=(col * 24.0, fila * 24.0, 0))
        hechos.append((nombre, len(P.caras)))
    return hechos

def colocar(nombre_obj, bloque, giro_y=0, coleccion=None):
    """Una copia (la misma malla) del modelo `nombre_obj` en el bloque (bx, by, bz) del juego, girada como el `y` de un estado
    (90: lo del norte al este), para ver las piezas juntas como en el juego."""
    base = bpy.data.objects.get("dc_" + nombre_obj)
    ob = bpy.data.objects.new("dc_m_" + nombre_obj + "_%d_%d_%d" % tuple(bloque), base.data)
    (coleccion or esc.collection).objects.link(ob)
    bx, by, bz = bloque
    m = (Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((bx * 16, by * 16, bz * 16))
         @ rot("Y", -giro_y, (8, 0, 8)))
    ob.matrix_world = m
    return ob

def muestra(desde=(0, 0, 6)):
    """Las vallas como en el juego, en una coleccion aparte (dc_muestra): una de troncos de cuatro bloques con su esquina,
    una de tablas con la cancela cerrada y otra con la cancela abierta, y un poste suelto de cada."""
    col = bpy.data.collections.get("dc_muestra")
    if col is not None:
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        col = bpy.data.collections.new("dc_muestra")
        esc.collection.children.link(col)
    x0, y0, z0 = desde
    # la de troncos: cuatro de este a oeste y una esquina hacia el sur
    fila = [(0, ("east",)), (1, ("east", "west")), (2, ("east", "west")), (3, ("west", "south"))]
    for i, (bx, lados) in enumerate(fila):
        b = (x0 + bx, y0, z0)
        colocar("troncos_poste_%d" % (i % 3), b, 0, col)
        for j, lado in enumerate(lados):
            giro = {"north": 0, "east": 90, "south": 180, "west": 270}[lado]
            colocar("troncos_lado_%d" % ((i + j) % 3), b, giro, col)
    b = (x0 + 3, y0, z0 + 1)
    colocar("troncos_poste_1", b, 0, col)
    colocar("troncos_lado_2", b, 0, col)
    # la de tablas con la cancela cerrada
    z1 = z0 + 4
    for bx, lados in ((0, ("east",)), (1, ("east", "west")), (3, ("west", "east")), (4, ("west",))):
        b = (x0 + bx, y0, z1)
        colocar("tablas_poste_%d" % (bx % 2), b, 0, col)
        for j, lado in enumerate(lados):
            giro = {"north": 0, "east": 90, "south": 180, "west": 270}[lado]
            colocar("tablas_lado_%d" % ((bx + j) % 2), b, giro, col)
    colocar("cancela", (x0 + 2, y0, z1), 0, col)
    # y con la cancela abierta (y la de un muro al lado)
    z2 = z0 + 7
    for bx, lados in ((0, ("east",)), (2, ("west",))):
        b = (x0 + bx, y0, z2)
        colocar("tablas_poste_0", b, 0, col)
        for lado in lados:
            colocar("tablas_lado_0", b, {"east": 90, "west": 270}[lado], col)
    colocar("cancela_abierta", (x0 + 1, y0, z2), 0, col)
    colocar("cancela_muro", (x0 + 4, y0, z2), 0, col)
    colocar("cancela_muro_abierta", (x0 + 6, y0, z2), 0, col)
    return len(col.objects)
'''

CODIGO_EXPORTAR = r'''
import bpy, json, zlib, base64
HUECOS = ["corteza", "tapa", "tabla", "cuerda", "clavo", "madera", "madera_tapa"]
out = {}
dg = bpy.context.evaluated_depsgraph_get()
for ob in bpy.data.scenes["DC_vallas"].objects:
    nombre = ob.get("dc_modelo")
    if not nombre or (NOMBRES and nombre not in NOMBRES):
        continue
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    uvl = me.uv_layers.active.data
    caras = []
    for p in me.polygons:
        vs = [me.vertices[me.loops[li].vertex_index].co for li in p.loop_indices]
        uvs = [uvl[li].uv for li in p.loop_indices]
        mat = ob.material_slots[p.material_index].material.name[3:] if ob.material_slots else "madera"
        idx = list(range(len(vs)))
        trozos = [idx] if len(vs) <= 4 else [[0, i, i + 1] for i in range(1, len(vs) - 1)]
        for t in trozos:
            caras.append({"t": mat, "p": [[round(vs[i].x, 4), round(vs[i].y, 4), round(vs[i].z, 4)] for i in t],
                          "uv": [[round(uvs[i].x * 16, 4), round((1 - uvs[i].y) * 16, 4)] for i in t],
                          "n": [round(p.normal.x, 4), round(p.normal.y, 4), round(p.normal.z, 4)]})
    ev.to_mesh_clear()
    out[nombre] = caras
txt = base64.b64encode(zlib.compress(json.dumps(out, separators=(",", ":")).encode(), 9)).decode()
print("DATOS:" + txt)
'''


def codigo(url_base, nombres=None):
    """El codigo para Blender (las texturas de ver, de `url_base` + nombre + .png)."""
    tex = {h: TEXTURAS_VER[h] for h in TEXTURAS_VER}
    return ("URL = " + repr(url_base) + "\nTEXTURAS = " + repr(tex) + "\nNOMBRES = " + repr(nombres) + "\n"
            + CODIGO_BLENDER.replace("__GEOMETRIA__", CODIGO_GEOMETRIA))


# ------------------------------------------------------------------ fuera de Blender: la misma geometria
class _Vector:
    """Lo de `mathutils.Vector` que usa la geometria (para hacer fuera de Blender las mismas caras que se ven en el)."""
    __slots__ = ("x", "y", "z")

    def __init__(self, v=(0.0, 0.0, 0.0)):
        self.x, self.y, self.z = float(v[0]), float(v[1]), float(v[2])

    def __iter__(self):
        return iter((self.x, self.y, self.z))

    def __getitem__(self, i):
        return (self.x, self.y, self.z)[i]

    def __len__(self):
        return 3

    def __add__(self, o):
        return _Vector((self.x + o[0], self.y + o[1], self.z + o[2]))

    def __sub__(self, o):
        return _Vector((self.x - o[0], self.y - o[1], self.z - o[2]))

    def __mul__(self, k):
        return _Vector((self.x * k, self.y * k, self.z * k))

    __rmul__ = __mul__

    def __truediv__(self, k):
        return _Vector((self.x / k, self.y / k, self.z / k))

    def __neg__(self):
        return _Vector((-self.x, -self.y, -self.z))

    def dot(self, o):
        return self.x * o[0] + self.y * o[1] + self.z * o[2]

    def cross(self, o):
        return _Vector((self.y * o[2] - self.z * o[1], self.z * o[0] - self.x * o[2], self.x * o[1] - self.y * o[0]))

    @property
    def length(self):
        return (self.x * self.x + self.y * self.y + self.z * self.z) ** 0.5

    def normalized(self):
        n = self.length
        return _Vector((self.x / n, self.y / n, self.z / n)) if n > 0 else _Vector((0, 0, 0))

    def lerp(self, o, t):
        return _Vector((self.x + (o[0] - self.x) * t, self.y + (o[1] - self.y) * t, self.z + (o[2] - self.z) * t))

    def copy(self):
        return _Vector((self.x, self.y, self.z))


class _Matrix:
    """Lo de `mathutils.Matrix` que usa la geometria: 4 x 4, traslacion, giro por un eje, @ (con otra o con un punto)."""

    def __init__(self, m):
        self.m = m

    @staticmethod
    def Translation(v):
        return _Matrix([[1, 0, 0, v[0]], [0, 1, 0, v[1]], [0, 0, 1, v[2]], [0, 0, 0, 1]])

    @staticmethod
    def Rotation(ang, n, eje):
        import math
        c, s = math.cos(ang), math.sin(ang)
        if eje == "X":
            r = [[1, 0, 0], [0, c, -s], [0, s, c]]
        elif eje == "Y":
            r = [[c, 0, s], [0, 1, 0], [-s, 0, c]]
        else:
            r = [[c, -s, 0], [s, c, 0], [0, 0, 1]]
        return _Matrix([r[0] + [0], r[1] + [0], r[2] + [0], [0, 0, 0, 1]])

    def __matmul__(self, o):
        a = self.m
        if isinstance(o, _Matrix):
            b = o.m
            return _Matrix([[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)])
        x, y, z = o[0], o[1], o[2]
        return _Vector([a[i][0] * x + a[i][1] * y + a[i][2] * z + a[i][3] for i in range(3)])


def geometria():
    """Los modelos (las caras de cada uno, `MODELOS`) hechos con la geometria de Blender fuera de el."""
    ns = {"Vector": _Vector, "Matrix": _Matrix}
    exec("import math, random\n" + CODIGO_GEOMETRIA, ns)
    return ns


def caras_de(P, ns):
    """Las caras de una pieza como las exporta Blender: los puntos redondeados a 4 decimales (como los vertices de la malla),
    las uv, la normal (la de los puntos) y lo de mas de 4 puntos en triangulos; sin las que no tienen 3 puntos distintos."""
    out = []
    for pts, uvs, h in P.caras:
        q = [(round(p.x, 4), round(p.y, 4), round(p.z, 4)) for p in pts]
        if len(set(q)) < 3:
            continue
        n = ns["_normal"]([_Vector(v) for v in q])
        idx = list(range(len(q)))
        trozos = [idx] if len(q) <= 4 else [[0, i, i + 1] for i in range(1, len(q) - 1)]
        for t in trozos:
            c = {"t": h, "p": [list(q[i]) for i in t], "uv": [[round(uvs[i][0], 4), round(uvs[i][1], 4)] for i in t],
                 "n": [round(n.x, 4), round(n.y, 4), round(n.z, 4)]}
            corte = _cara_de_corte(c)
            if corte:
                c["c"] = corte
            out.append(c)
    return out


def guardar(nombres=None):
    """Escribe `vallas/<modelo>.json` de cada modelo (o de los de `nombres`), con la misma geometria que se ve en Blender."""
    ns = geometria()
    os.makedirs(SALIDA, exist_ok=True)
    for nombre, fn in ns["MODELOS"].items():
        if nombres and nombre not in nombres:
            continue
        caras = caras_de(fn(), ns)
        with open(os.path.join(SALIDA, nombre + ".json"), "w") as f:
            json.dump({"modelo": nombre, "caras": caras}, f, separators=(",", ":"))
        print(nombre, len(caras), "caras")


def codigo_exportar(nombres=None):
    return "NOMBRES = " + repr(nombres) + "\n" + CODIGO_EXPORTAR


def _cara_de_corte(c):
    """Si la cara esta en una cara del bloque (todos sus puntos en ella) y mira hacia fuera: su nombre (el juego la quita si
    el vecino la tapa)."""
    p, n = c["p"], c["n"]
    for eje, val, nom, sig in ((0, 0, "west", -1), (0, 16, "east", 1), (1, 0, "down", -1), (1, 16, "up", 1),
                               (2, 0, "north", -1), (2, 16, "south", 1)):
        if all(abs(q[eje] - val) < 1e-3 for q in p) and n[eje] * sig > 0.99:
            return nom
    return None


def importar(texto_o_fichero):
    """Lo exportado de Blender (el texto que empieza por DATOS: o un fichero con el), a `vallas/<modelo>.json`."""
    t = texto_o_fichero
    if os.path.exists(t):
        t = open(t).read()
    t = t.strip()
    if t.startswith("DATOS:"):
        t = t[6:]
    datos = json.loads(zlib.decompress(base64.b64decode(t)).decode())
    os.makedirs(SALIDA, exist_ok=True)
    for nombre, caras in datos.items():
        for c in caras:
            corte = _cara_de_corte(c)
            if corte:
                c["c"] = corte
        with open(os.path.join(SALIDA, nombre + ".json"), "w") as f:
            json.dump({"modelo": nombre, "caras": caras}, f, separators=(",", ":"))
        print(nombre, len(caras), "caras")


def leer(nombre):
    """Las caras de un modelo (lo que guardo `importar`)."""
    with open(os.path.join(SALIDA, nombre + ".json")) as f:
        return json.load(f)["caras"]


if __name__ == "__main__":
    if "--codigo" in sys.argv:
        url = sys.argv[sys.argv.index("--codigo") + 1]
        nombres = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        print(codigo(url, nombres))
    elif "--exportar" in sys.argv:
        nombres = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
        print(codigo_exportar(nombres))
    elif "--importar" in sys.argv:
        importar(sys.argv[sys.argv.index("--importar") + 1])
    elif "--guardar" in sys.argv:
        guardar(sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None)
