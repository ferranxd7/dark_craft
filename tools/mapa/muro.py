"""La muralla de la Ciudad Portuaria (parte 11f; el formulario de 40 del 2-12-2026, respuestas 29 a 35: "por todo el borde de
tierra de la region", "enorme, de 25 a 35 de alto", "torres redondas y cuadradas mezcladas", "cada 200, mas grandes en las
esquinas", "puertas pocas y enormes", "vieja, con algun tramo roto", "los caminos de sus puertas a la ciudad, de tierra con
grava").

La linea: el borde de la region con las de tierra (las Cumbres, Escarcha, Vael y el Paramo), 55 bloques hacia dentro (la
curva de nivel de la distancia a lo que es de otra region, en el mapa del diseno de `continente.py`), de la costa del sur a
la del norte, simplificada en tramos rectos (Douglas-Peucker a 35) y alargada 90 por cada punta (la muralla acaba donde el
terreno cae al mar: lo mira el juego). En cada vertice con giro, una torre grande; en los tramos, torres cada ~200, redondas y
cuadradas una y una; tres puertas (al Paramo, a Vael y al norte, de donde salen los caminos a la ciudad: `CAMINOS` de
`continente.py`) y cinco tramos rotos.

    python3 tools/mapa/muro.py

Escribe `src/main/java/com/darkcraft/mapa/DatosMuro.java` (no tocar a mano).
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, AQUI)

D_DENTRO = 55.0
TOLERANCIA = 35.0
CADA = 200.0
# las puertas (cerca de estos puntos: donde el terreno de los dos lados esta a la misma altura y es llano, buscados con el
# terreno de verdad) y lo que sale de ellas (a que pueblo y a la ciudad: ver CAMINOS de continente.py)
PUERTAS = ((8452, -1635), (5697, -3137), (8686, -6413))
SEMILLA = 2026


def linea():
    """La linea de la muralla (de la costa del sur a la del norte), en el mundo."""
    from scipy import ndimage as nd
    from skimage import measure
    import continente as C
    c = C.Continente(1200)
    ids = [r["id"] for r in C.REGIONES]
    k = ids.index("puerto")
    m = (c.region == k) & c.tierra
    esc = c.esc
    otra = c.tierra & ~m
    dist = nd.distance_transform_edt(~otra)
    dmar = nd.distance_transform_edt(c.tierra)
    f = np.where(m, dist, 0.0)
    D = D_DENTRO / esc
    cc = sorted(measure.find_contours(f, D), key=len, reverse=True)[0]
    ok = np.array([dmar[int(round(a)), int(round(b))] > D + 4 for a, b in cc])
    n = len(ok)
    okk = np.concatenate([ok, ok])
    best, ini = (0, 0), None
    for i in range(2 * n):
        if okk[i]:
            if ini is None:
                ini = i
            if i - ini + 1 > best[1] - best[0] and i - ini + 1 <= n:
                best = (ini, i + 1)
        else:
            ini = None
    cc = cc[[i % n for i in range(best[0], best[1])]]
    pts = np.array([((b + 0.5) * esc - C.LADO / 2, (a + 0.5) * esc - C.LADO / 2) for a, b in cc])
    return pts


# donde la cruza el agua de verdad (el Rio de Morvos con sus meandros: no donde lo dice el diseno), buscado con el terreno del
# juego a lo largo de la linea (las columnas con cauce)
CRUCES_RIOS = ((7000, -932),)


def proyectar(simp, s_v, px, pz):
    """Lo largo (s) del punto de la linea mas cercano a (px, pz)."""
    seg = np.diff(simp, axis=0)
    largos = np.hypot(seg[:, 0], seg[:, 1])
    mejor = (1e9, 0.0)
    for i in range(len(seg)):
        a = simp[i].astype(float)
        u = seg[i] / largos[i]
        t = float(np.clip(np.dot(np.array([px, pz]) - a, u), 0, largos[i]))
        dd = float(np.hypot(*(a + u * t - np.array([px, pz]))))
        if dd < mejor[0]:
            mejor = (dd, float(s_v[i] + t))
    return mejor[1]


def cruces_rios(simp, s_v):
    """Lo largo (s) de la muralla donde la cruza el agua."""
    return [proyectar(simp, s_v, px, pz) for px, pz in CRUCES_RIOS]


def main():
    from skimage.measure import approximate_polygon
    pts = linea()
    simp = approximate_polygon(pts, tolerance=TOLERANCIA)
    # alargar las puntas 90 (hasta el mar: el juego corta donde no hay tierra)
    for i0, i1 in ((0, 1), (-1, -2)):
        d = simp[i0] - simp[i1]
        simp[i0] = simp[i0] + d / np.linalg.norm(d) * 90
    simp = np.round(simp).astype(int)
    seg = np.diff(simp, axis=0)
    largos = np.hypot(seg[:, 0], seg[:, 1])
    s_v = np.concatenate([[0], np.cumsum(largos)])
    total = s_v[-1]
    rng = np.random.default_rng(SEMILLA)
    # las puertas: lo mas cerca de cada punto
    puertas = []
    for (px, pz) in PUERTAS:
        mejor = (1e9, 0)
        for i in range(len(seg)):
            a = simp[i].astype(float)
            u = seg[i] / largos[i]
            t = np.clip(np.dot(np.array([px, pz]) - a, u), 0, largos[i])
            q = a + u * t
            dd = np.hypot(*(q - np.array([px, pz])))
            if dd < mejor[0]:
                mejor = (dd, s_v[i] + t)
        puertas.append(round(float(mejor[1])))
    # las torres: en cada vertice con giro (grandes) y en los tramos cada ~200 (redondas y cuadradas una y una)
    torres = []
    for i in range(1, len(simp) - 1):
        a = seg[i - 1] / largos[i - 1]
        b = seg[i] / largos[i]
        giro = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))
        if giro > 12:
            torres.append([round(float(s_v[i])), 0 if len(torres) % 2 == 0 else 1, 1])
    tramos = [0.0] + [float(t[0]) for t in torres] + [total]
    for a, b in zip(tramos[:-1], tramos[1:]):
        n = int(round((b - a) / CADA))
        for k in range(1, n):
            s = a + (b - a) * k / n
            torres.append([round(s), 0, 0])
    torres.sort()
    # donde la cruza un rio (el agua pasa por debajo de un arco): ni torres ni tramos rotos cerca
    rios = cruces_rios(simp, s_v)
    # (fuera las de muy cerca de una puerta: la puerta tiene sus torres, y de un rio) y redondas y cuadradas una y una
    torres = [t for t in torres if all(abs(t[0] - p) > 60 for p in puertas) and all(abs(t[0] - r) > 55 for r in rios)
              and 40 < t[0] < total - 40]
    for k, t in enumerate(torres):
        if t[2] == 0:
            t[1] = k % 2
    # los tramos rotos: cinco, de 25 a 70, lejos de puertas y torres
    rotos = []
    intentos = 0
    while len(rotos) < 5 and intentos < 500:
        intentos += 1
        s0 = float(rng.uniform(150, total - 150))
        ln = float(rng.uniform(25, 70))
        if any(abs(s0 + ln / 2 - p) < 150 for p in puertas):
            continue
        if any(t[0] > s0 - 25 and t[0] < s0 + ln + 25 for t in torres):
            continue
        if any(r > s0 - 80 and r < s0 + ln + 80 for r in rios):
            continue
        if any(not (s0 + ln < r0 - 300 or s0 > r1 + 300) for (r0, r1) in rotos):
            continue
        rotos.append((round(s0), round(s0 + ln)))
    rotos.sort()
    # el punto de cada puerta (para los caminos)
    def punto(s):
        i = int(np.searchsorted(s_v, s, side="right")) - 1
        i = min(max(i, 0), len(seg) - 1)
        t = s - s_v[i]
        q = simp[i] + seg[i] / largos[i] * t
        return int(round(q[0])), int(round(q[1]))
    print("largo", round(total), "vertices", len(simp), "torres", len(torres), "puertas", puertas,
          [punto(p) for p in puertas], "rotos", rotos, "rios", [round(r) for r in rios])
    ruta = os.path.join(RAIZ, "src", "main", "java", "com", "darkcraft", "mapa", "DatosMuro.java")
    with open(ruta, "w") as f:
        f.write("package com.darkcraft.mapa;\n\n")
        f.write("/** La muralla de la Ciudad Portuaria (parte 11f): la escribe tools/mapa/muro.py; no tocar a mano. */\n")
        f.write("public final class DatosMuro {\n    private DatosMuro() {}\n\n")
        f.write("    /** La linea (x, z), de la costa del sur a la del norte. */\n")
        f.write("    public static final int[] LINEA = {" + ", ".join(f"{int(p[0])}, {int(p[1])}" for p in simp) + "};\n")
        f.write("    /** Las torres: s (a lo largo), tipo (0 redonda, 1 cuadrada), grande (1 en las esquinas). */\n")
        f.write("    public static final int[] TORRES = {" + ", ".join(f"{t[0]}, {t[1]}, {t[2]}" for t in torres) + "};\n")
        f.write("    /** Las puertas: s del medio. */\n")
        f.write("    public static final int[] PUERTAS = {" + ", ".join(str(p) for p in puertas) + "};\n")
        f.write("    /** Donde la cruza un rio: s. */\n")
        f.write("    public static final int[] RIOS = {" + ", ".join(str(round(r)) for r in rios) + "};\n")
        f.write("    /** Los tramos rotos: s0, s1. */\n")
        f.write("    public static final int[] ROTOS = {" + ", ".join(f"{a}, {b}" for a, b in rotos) + "};\n")
        f.write("}\n")
    print(ruta)
    return simp, torres, puertas, rotos


if __name__ == "__main__":
    main()
