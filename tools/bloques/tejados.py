"""Los tejados lisos (parte 11b; 2-12-2026, respuesta 17 del formulario de 40: "los tejados, lisos, sin escalones, con
buhardillas y chimeneas y torrecillas y chapiteles").

Un tejado liso es una placa de pizarra inclinada: 2 de alto por 1 de ancho (como los tejados empinados del gotico) y medio
bloque de grueso en vertical, con el envigado de madera por debajo (lo que se ve desde el desvan). Cada columna de la placa
ocupa tres celdas (los niveles: k = -1, 0 y 1 respecto del pie de la columna); las caras son planos de verdad (nada de
escalones), con sus esquinas de fuera (limatesas) y de dentro (limahoyas). Donde la placa pasa por encima de un muro (el
hastial y el alero), la celda lleva tambien el muro por debajo de la placa (el `relleno`: piedra de Carcava, sillar claro,
cal o tablas), asi el muro llega justo a la placa sin huecos. El chapitel (las agujas de las torrecillas) es macizo y mas
empinado: 4 por 1.

Sin girar (mirando al este) la placa sube hacia el este; en las esquinas, hacia el este y hacia el sur. La altura de la placa
en (x, z) es T = s * w - k, con w = x (recta), max(x, z) (interior, la limahoya) o min(x, z) (exterior, la limatesa); el
envigado, B = T - t. Todo sale de recortar regiones convexas por bandas de w: las caras de arriba (la pizarra), las de abajo
(el envigado), los lados (el canto de la placa y el muro del relleno) y las caras de las juntas entre celdas (y = 0 y y = 1,
que el juego quita cuando las tapa la de al lado). Las uv de la cuesta: u de lado, v a lo largo de la cuesta (m veces la
textura por columna: con 2 por 1, cada vez 1,12 bloques de cuesta); las de los lados, como las de un bloque (uvlock).

Lo escribe `bloques.py` (formas `<` tejado y `>` chapitel) como modelos del cargador `darkcraft:poligonos`
(`client/bloques/ModeloPoligonos`): cada estado, su modelo ya girado. La forma para chocar la calcula `bloques/Tejado` con
las mismas cuentas.
"""
import math

import numpy as np

from pintor import N, ruido
import gotico as G

S_TEJADO, T_TEJADO = 2, 0.5
S_CHAPITEL = 4
NIVELES_TEJADO = (-1, 0, 1)
NIVELES_CHAPITEL = (0, 1, 2, 3)
FORMAS_TEJADO = ("recta", "interior", "exterior")
RELLENOS = ("no", "macizo", "carcava", "sillar", "cal", "madera")
TEX_RELLENO = {"carcava": "darkcraft:block/carcava", "sillar": "darkcraft:block/sillar_puerto",
               "cal": "darkcraft:block/enlucido_puerto", "madera": "darkcraft:block/madera_negra"}
# lo que es en la lejania cada relleno (Lejanos.lejano)
BLOQUE_RELLENO = {"carcava": "carcava", "sillar": "sillar_puerto", "cal": "enlucido_puerto", "madera": "madera_negra"}
FACINGS = ("east", "south", "west", "north")
CW = {"east": "south", "south": "west", "west": "north", "north": "east"}
OPUESTO = {"east": "west", "west": "east", "north": "south", "south": "north", "up": "down", "down": "up"}
EPS = 1e-7


def repeticiones(s):
    """Cuantas veces la textura a lo largo de la cuesta de una columna: lo mas cerca del largo de la cuesta (raiz de 1+s^2)."""
    return max(1, round(math.sqrt(1 + s * s)))


# ------------------------------------------------------------------------------------------------ la geometria (sin girar)

def mitades(forma):
    """Las regiones convexas (en x, z) en las que w es una sola coordenada: (poligono, eje de w)."""
    cuadrado = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    x_mayor = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)]   # x >= z
    z_mayor = [(0.0, 0.0), (1.0, 1.0), (0.0, 1.0)]   # z >= x
    if forma == "recta":
        return [(cuadrado, "x")]
    if forma == "interior":
        return [(x_mayor, "x"), (z_mayor, "z")]
    return [(z_mayor, "x"), (x_mayor, "z")]


def w_de(forma, x, z):
    return x if forma == "recta" else (max(x, z) if forma == "interior" else min(x, z))


def _recortar(pol, eje, c, mayor):
    """Lo de `pol` con w >= c (mayor) o w <= c (w: la coordenada `eje`)."""
    i = 0 if eje == "x" else 1

    def d(p):
        return (p[i] - c) if mayor else (c - p[i])
    out = []
    n = len(pol)
    for a in range(n):
        p, q = pol[a], pol[(a + 1) % n]
        dp, dq = d(p), d(q)
        if dq >= -EPS:
            if dp < -EPS:
                f = dp / (dp - dq)
                out.append((p[0] + f * (q[0] - p[0]), p[1] + f * (q[1] - p[1])))
            out.append(q)
        elif dp >= -EPS:
            f = dp / (dp - dq)
            out.append((p[0] + f * (q[0] - p[0]), p[1] + f * (q[1] - p[1])))
    # sin puntos repetidos
    limpio = []
    for p in out:
        if not limpio or abs(p[0] - limpio[-1][0]) > 1e-9 or abs(p[1] - limpio[-1][1]) > 1e-9:
            limpio.append(p)
    if len(limpio) > 1 and abs(limpio[0][0] - limpio[-1][0]) <= 1e-9 and abs(limpio[0][1] - limpio[-1][1]) <= 1e-9:
        limpio.pop()
    return limpio


def _area(pol):
    a = 0.0
    for i in range(len(pol)):
        x0, z0 = pol[i]
        x1, z1 = pol[(i + 1) % len(pol)]
        a += x0 * z1 - x1 * z0
    return abs(a) / 2


def banda(pol, eje, lo, hi):
    """La parte de `pol` con lo <= w <= hi (convexa), o None si no queda nada."""
    if hi - lo <= 1e-9:
        return None
    p = _recortar(pol, eje, lo, True)
    if len(p) >= 3:
        p = _recortar(p, eje, hi, False)
    if len(p) < 3 or _area(p) < 1e-7:
        return None
    return _sin_alineados(p)


def _sin_alineados(pol):
    """Sin los puntos que estan en la recta de sus vecinos."""
    out = list(pol)
    cambio = True
    while cambio and len(out) > 3:
        cambio = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) < 1e-9:
                out.pop(i)
                cambio = True
                break
    return out


def caras_pieza(s, t, forma, k, relleno):
    """Las caras de una pieza sin girar: (textura, puntos 3D, normal, cara de corte o None, uv) con uv = ("cuesta", eje, j)
    para la cuesta y el envigado (u de lado, v a lo largo de la cuesta, en la repeticion j) o "mundo" (como un bloque)."""
    m = repeticiones(s)
    lleno = relleno != "no"
    tex_relleno = "canto" if relleno in ("no", "macizo") else "relleno"
    out = []
    for pol, eje in mitades(forma):
        def w3(p, y):
            return (p[0], y, p[1])
        # la pizarra: 0 < T < 1
        for jj in range(m):
            b = banda(pol, eje, max(k / s, jj / m), min((k + 1) / s, (jj + 1) / m))
            if b:
                pts = [w3(p, s * (p[0] if eje == "x" else p[1]) - k) for p in b]
                nrm = (-s, 1, 0) if eje == "x" else (0, 1, -s)
                out.append(("arriba", pts, nrm, None, ("cuesta", eje, jj)))
        # el envigado (la placa): 0 < B < 1
        if not lleno:
            for jj in range(m):
                b = banda(pol, eje, max((k + t) / s, jj / m), min((k + 1 + t) / s, (jj + 1) / m))
                if b:
                    pts = [w3(p, s * (p[0] if eje == "x" else p[1]) - k - t) for p in b]
                    nrm = (s, -1, 0) if eje == "x" else (0, -1, s)
                    out.append(("abajo", pts, nrm, None, ("cuesta", eje, jj)))
        # las juntas con la celda de abajo (y = 0): donde lo macizo llega abajo
        if lleno:
            # (abajo de todo: donde B <= 0 la placa, donde B > 0 el relleno)
            for lo, hi, tx in ((k / s, (k + t) / s, "canto"), ((k + t) / s, 1.0, tex_relleno)):
                b = banda(pol, eje, max(lo, 0.0), min(hi, 1.0))
                if b:
                    out.append((tx, [w3(p, 0.0) for p in b], (0, -1, 0), "down", "mundo"))
        else:
            b = banda(pol, eje, max(k / s, 0.0), min((k + t) / s, 1.0))
            if b:
                out.append(("canto", [w3(p, 0.0) for p in b], (0, -1, 0), "down", "mundo"))
        # y con la de arriba (y = 1): donde T >= 1 (y B < 1, la placa; B >= 1, el relleno)
        for lo, hi, tx in (((k + 1) / s, (k + 1 + t) / s, "canto"), ((k + 1 + t) / s, 1.0, tex_relleno if lleno else None)):
            if tx is None:
                continue
            b = banda(pol, eje, max(lo, 0.0), min(hi, 1.0))
            if b:
                out.append((tx, [w3(p, 1.0) for p in b], (0, 1, 0), "up", "mundo"))
    # los cuatro lados: el canto de la placa (y, con relleno, el muro de debajo)
    lados = {"north": ((0, 0), (1, 0), (0, 0, -1)), "south": ((0, 1), (1, 1), (0, 0, 1)),
             "west": ((0, 0), (0, 1), (-1, 0, 0)), "east": ((1, 0), (1, 1), (1, 0, 0))}
    for nombre, (a, b, nrm) in lados.items():
        wa, wb = w_de(forma, *a), w_de(forma, *b)

        def punto(e, y, a=a, b=b):
            return (a[0] + (b[0] - a[0]) * e, y, a[1] + (b[1] - a[1]) * e)
        cortes = {0.0, 1.0}
        if abs(wb - wa) > 1e-9:
            for c in (k, k + 1, k + t, k + 1 + t):
                e = (c / s - wa) / (wb - wa)
                if 0 < e < 1:
                    cortes.add(e)
        cortes = sorted(cortes)

        def T(e):
            return s * (wa + (wb - wa) * e) - k

        def cl(v):
            return min(1.0, max(0.0, v))
        trozos = []   # (textura, e0, e1, abajo0, abajo1, arriba0, arriba1)
        for e0, e1 in zip(cortes, cortes[1:]):
            h0, h1 = cl(T(e0)), cl(T(e1))
            b0, b1 = cl(T(e0) - t), cl(T(e1) - t)
            if lleno:
                if max(b0, b1) > 1e-9:
                    trozos.append((tex_relleno, e0, e1, 0.0, 0.0, b0, b1))
                if max(h0 - b0, h1 - b1) > 1e-9:
                    trozos.append(("canto", e0, e1, b0, b1, h0, h1))
            elif max(h0 - b0, h1 - b1) > 1e-9:
                trozos.append(("canto", e0, e1, b0, b1, h0, h1))
        # juntar los trozos seguidos de la misma textura con los bordes en linea
        juntos = []
        for tr in trozos:
            if juntos:
                p = juntos[-1]
                if p[0] == tr[0] and abs(p[2] - tr[1]) < 1e-9:
                    def recta(y0, y1, z0, z1, e0, e1, e2):
                        # el punto de en medio en la recta de los extremos
                        return abs((y0 + (z1 - y0) * (e1 - e0) / (e2 - e0)) - y1) < 1e-7
                    if (recta(p[3], p[4], 0, tr[4], p[1], p[2], tr[2]) and recta(p[5], p[6], 0, tr[6], p[1], p[2], tr[2])
                            and abs(p[4] - tr[3]) < 1e-9 and abs(p[6] - tr[5]) < 1e-9):
                        juntos[-1] = (p[0], p[1], tr[2], p[3], tr[4], p[5], tr[6])
                        continue
            juntos.append(tr)
        for tx, e0, e1, lo0, lo1, hi0, hi1 in juntos:
            pts = [punto(e0, lo0), punto(e1, lo1), punto(e1, hi1), punto(e0, hi0)]
            # (sin los puntos repetidos: los triangulos)
            limpio = []
            for q in pts:
                if not limpio or max(abs(q[i] - limpio[-1][i]) for i in range(3)) > 1e-9:
                    limpio.append(q)
            if len(limpio) > 1 and max(abs(limpio[0][i] - limpio[-1][i]) for i in range(3)) <= 1e-9:
                limpio.pop()
            if len(limpio) >= 3:
                out.append((tx, limpio, nrm, nombre, "mundo"))
    return out


# ------------------------------------------------------------------------------------------------ girar, uv y el modelo

def girar_punto(p, facing):
    x, y, z = p
    if facing == "east":
        return (x, y, z)
    if facing == "south":
        return (1 - z, y, x)
    if facing == "west":
        return (1 - x, y, 1 - z)
    return (z, y, 1 - x)


def girar_dir(n, facing):
    x, y, z = n
    if facing == "east":
        return (x, y, z)
    if facing == "south":
        return (-z, y, x)
    if facing == "west":
        return (-x, y, -z)
    return (z, y, -x)


def girar_cara(cara, facing):
    """La cara de corte en el mundo: el este sin girar es hacia donde mira; el sur, el siguiente en el sentido del reloj."""
    if cara in (None, "up", "down"):
        return cara
    return {"east": facing, "south": CW[facing], "west": OPUESTO[facing], "north": OPUESTO[CW[facing]]}[cara]


def _uv_cuesta(p, eje, jj, m):
    """u de lado (a la derecha de quien mira cuesta arriba) y v a lo largo de la cuesta, sin girar."""
    if eje == "x":
        u, a = p[2], p[0]
    else:
        u, a = 1 - p[0], p[2]
    v = ((1 - a) * m - (m - jj - 1)) * 16
    return (u * 16, v)


def _uv_mundo(p, n):
    if abs(n[1]) > 0.5:
        return (p[0] * 16, (p[2] if n[1] > 0 else 1 - p[2]) * 16)
    if abs(n[0]) > abs(n[2]):
        return ((1 - p[2] if n[0] > 0 else p[2]) * 16, (1 - p[1]) * 16)
    return ((p[0] if n[2] > 0 else 1 - p[0]) * 16, (1 - p[1]) * 16)


def _cruz(a, b, c):
    u = np.subtract(b, a)
    v = np.subtract(c, a)
    return np.cross(u, v)


def caras_modelo(s, t, forma, k, relleno, facing):
    """Las caras para el JSON del modelo (girado): [{"t", "p", "uv", "n", "c"}] en unidades de 1/16."""
    m = repeticiones(s)
    out = []
    for tx, pts, nrm, cara, uv in caras_pieza(s, t, forma, k, relleno):
        if uv == "mundo":
            P = [girar_punto(p, facing) for p in pts]
            Nn = np.array(girar_dir(nrm, facing), float)
            UV = [_uv_mundo(p, Nn) for p in P]
        else:
            UV = [_uv_cuesta(p, uv[1], uv[2], m) for p in pts]
            P = [girar_punto(p, facing) for p in pts]
            Nn = np.array(girar_dir(nrm, facing), float)
        Nn = Nn / np.linalg.norm(Nn)
        # el orden de los puntos: hacia fuera (como el juego: (p1-p0) x (p2-p0) hacia la normal)
        if np.dot(_cruz(P[0], P[1], P[2]), Nn) < 0:
            P = P[::-1]
            UV = UV[::-1]
        c = girar_cara(cara, facing)
        # en cuadrilateros (los de mas de cuatro puntos, en abanico)
        trozos = [list(range(len(P)))] if len(P) <= 4 else \
            [[0] + list(range(i, min(i + 3, len(P)))) for i in range(1, len(P) - 1, 2)]
        for idx in trozos:
            if len(idx) < 3:
                continue
            q = [P[i] for i in idx]
            quv = [UV[i] for i in idx]
            if len(q) == 3:
                q.append(q[2])
                quv.append(quv[2])
            d = {"t": tx, "p": [[round(c_ * 16, 4) for c_ in pt] for pt in q], "uv": [[round(a, 4), round(b, 4)] for a, b in quv],
                 "n": [round(float(v), 5) for v in Nn]}
            if c:
                d["c"] = c
            out.append(d)
    return out


def modelo(s, t, forma, k, relleno, facing, texturas):
    return {"parent": "minecraft:block/block", "loader": "darkcraft:poligonos", "render_type": "minecraft:solid",
            "textures": texturas, "caras": caras_modelo(s, t, forma, k, relleno, facing)}


def solido(s, t, forma, k, relleno, facing, x, y, z):
    """Si el punto (x, y, z) de la celda (0-1, en el mundo) esta dentro de la pieza (como `Tejado.llena` en Java)."""
    # del mundo al modelo sin girar
    e = {"east": (1, 0), "south": (0, 1), "west": (-1, 0), "north": (0, -1)}
    fx, fz = e[facing]
    cx, cz = e[CW[facing]]
    lx = 0.5 + (x - 0.5) * fx + (z - 0.5) * fz
    lz = 0.5 + (x - 0.5) * cx + (z - 0.5) * cz
    T = s * w_de(forma, lx, lz) - k
    return y < T and (relleno != "no" or y > T - t)


# ------------------------------------------------------------------------------------------------ las texturas

NEGRA = (np.array([46.0, 48.0, 54.0]), np.array([40.0, 42.0, 50.0]), np.array([66.0, 66.0, 68.0]), np.array([14.0, 15.0, 18.0]))


def t_pizarra_negra(s, b):
    """La pizarra negra (la de los tejados mas sombrios): como la azul, de gris oscuro casi negro."""
    import ciudad as Ci
    return Ci.pizarra_azul(s, b, colores=NEGRA)


def t_pizarra_musgo(s, b):
    """La pizarra azul vieja, con musgo: matas oscuras con puntas claras, sobre todo en las juntas entre pieza y pieza."""
    import ciudad as Ci
    rgb = Ci.pizarra_azul(s, b)
    w = G._peso(N)
    # a manchas: en unos sitios mucho y en otros nada
    manchas = G._mezcla(ruido(b + 41, base=3, octavas=2, n=N), ruido(s + 41, base=3, octavas=2, n=N), w) > 0.56
    con = G.musgo(rgb, s, b, N, cuanto=0.46, juntas=rgb.mean(axis=2) < 40)
    poco = G.musgo(rgb, s + 7, b + 7, N, cuanto=0.12, juntas=rgb.mean(axis=2) < 40)
    return np.where(manchas[..., None], con, poco)


def canto(rgb_pizarra):
    """El canto de la placa (lo que se ve en el hastial y en el alero): las pizarras de canto, finas y oscuras. Sale del tono
    de la pizarra: mas oscura, con rayas finas de lado (cada pizarra) y el grano."""
    n = N
    base = np.asarray(rgb_pizarra, float).reshape(-1, 3).mean(axis=0)
    r = ruido(4401, base=24, octavas=3, n=n)
    filas = np.arange(n)[:, None] * np.ones((1, n))
    k = 0.55 + 0.22 * r
    out = base[None, None, :] * k[..., None]
    rayas = (filas % 8 == 0)
    out = np.where(rayas[..., None], out * 1.3, out)
    sombra = (filas % 8 == 1)
    out = np.where(sombra[..., None], out * 0.8, out)
    return np.clip(out, 0, 255)


def envigado(n=N):
    """Lo de debajo de la placa (el techo del desvan): tablas viejas de lado (cuatro por bloque, cada una con su tono y su
    veta) y un cabrio a lo largo de la cuesta en medio, con un poco de polvo."""
    filas = np.arange(n)[:, None] * np.ones((1, n))
    cols = np.ones((n, 1)) * np.arange(n)[None, :]
    rng = np.random.default_rng(4411)
    tono = rng.uniform(0.82, 1.12, size=4)
    tabla = (filas // 32).astype(int)
    veta = ruido(4415, base=96, octavas=3, n=n)
    grano = ruido(4413, base=24, octavas=2, n=n)
    base = np.array([70.0, 52.0, 37.0])
    k = tono[tabla] * (0.82 + 0.18 * np.sin(filas * 0.7 + veta * 9) * 0.5 + 0.18 * grano)
    out = base[None, None, :] * k[..., None]
    junta = (filas % 32 == 0) | (filas % 32 == 31)
    out = np.where(junta[..., None], out * 0.4, out)
    luz = (filas % 32 == 1)
    out = np.where(luz[..., None], out * 1.2, out)
    # el cabrio: una banda de 22 en medio (la veta a lo largo), mas oscura, con su luz y su sombra
    cab = (cols >= 53) & (cols < 75)
    veta2 = ruido(4419, base=96, octavas=2, n=n).T
    madera = base * 0.72 * (0.85 + 0.25 * np.sin(cols * 0.8 + veta2 * 9)[..., None] * 0.5)
    out = np.where(cab[..., None], madera, out)
    out = np.where((cols == 53)[..., None], out * 1.35, out)
    out = np.where(((cols == 74) | (cols == 75))[..., None], out * 0.55, out)
    # algo de polvo (gris), poco
    polvo = np.clip((ruido(4417, base=10, octavas=3, n=n) - 0.62) * 1.4, 0, 0.22)
    out = out * (1 - polvo[..., None]) + np.array([140.0, 136.0, 128.0]) * polvo[..., None]
    return np.clip(out, 0, 255)


def sueltas():
    """Las texturas que no son de un material: el envigado (lo de debajo de la placa de todos los tejados)."""
    return {"tejado_envigado": envigado()}
