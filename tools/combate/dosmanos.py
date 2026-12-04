"""Lo comun de las armas a dos manos (parte 13a5: el mandoble y la lanza). Las manos van en los ejes del pecho (`Mov.arma` con
`marco="pecho"`: como si el cuerpo estuviera derecho, los hombros en (+-5, 22, 0)) y los brazos del juego son cortos: cada
agarre se ajusta (`cabe`) para que lleguen las dos munecas a sus hombros (metidos un poco hacia dentro y hacia delante,
`Mov.dos_manos`) y para que los punos no se metan en el pecho. Las direcciones que tienen que ir hacia un sitio del mundo (la
lanza hacia delante aunque el cuerpo este de lado) se pasan del cuerpo al pecho con lo torcido del cuerpo en esa clave
(`al_pecho`).

Ejes: x a la izquierda, y arriba, z delante (pixeles).
"""
import numpy as np

import animar as A

LLEGA = 6.8                     # lo que llega el brazo (del hombro a la muneca; el del juego, 7,12)


def hombros_de(hombros):
    """Los dos hombros (sus pivotes) en los ejes del pecho, con lo que se meten."""
    h = np.asarray(hombros, float)
    return np.array([-5.0 + h[0], 22.0 + h[1], h[2]]), np.array([5.0 - h[0], 22.0 + h[1], h[2]])


def filo_de(h, f):
    """El filo, perpendicular a la hoja."""
    h = np.asarray(h, float) / np.linalg.norm(h)
    f = np.asarray(f, float)
    f = f - h * np.dot(f, h)
    return f / np.linalg.norm(f)


def munecas(G, h, f, dist):
    """Las munecas de las dos manos para el agarre G (la derecha), la hoja h y el filo f (en los ejes del pecho): la izquierda
    coge `dist` mas abajo del puno (negativo: mas arriba, hacia la punta)."""
    hn = np.asarray(h, float) / np.linalg.norm(h)
    fn = filo_de(h, f)
    G = np.asarray(G, float)
    return G - 1.5 * fn, G - hn * dist - 1.5 * fn


def cabe(G, h, f, dist, hombros, delante=3.6, llega=LLEGA):
    """El agarre G (los ejes del pecho) movido lo justo para que las dos manos lleguen (las munecas a menos de `llega` de sus
    hombros) y los punos no se metan en el pecho: cada agarre, `delante` o mas por delante, salvo por encima de los hombros o
    junto al costado (los que se piden ahi se quedan ahi: fuera del pecho de lado)."""
    from scipy.optimize import minimize
    sd, si = hombros_de(hombros)
    G0 = np.asarray(G, float)
    hn = np.asarray(h, float) / np.linalg.norm(h)

    # lo que no se mete en el pecho, segun donde se pide cada mano
    def fuera(g0):
        if g0[1] >= 22.5:
            return None
        if abs(g0[0]) >= 5.0:
            s = 1.0 if g0[0] > 0 else -1.0
            return lambda g, s=s: s * g[0] - 5.6
        return lambda g: g[2] - delante

    reglas = [fuera(G0), fuera(G0 - hn * dist)]

    def restr(x):
        wd, wi = munecas(x, h, f, dist)
        gi = x - hn * dist
        out = [llega - np.linalg.norm(wd - sd), llega - np.linalg.norm(wi - si)]
        for g, r in zip((x, gi), reglas):
            if r is not None:
                out.append(r(g))
        return np.array(out)

    if np.all(restr(G0) >= 0):
        return tuple(round(float(v), 3) for v in G0)
    r = minimize(lambda x: float(np.sum((x - G0) ** 2)), G0, constraints=[{"type": "ineq", "fun": restr}], method="SLSQP")
    return tuple(round(float(v), 3) for v in r.x)


def n(v):
    v = np.asarray(v, float)
    return tuple(round(float(x), 4) for x in v / np.linalg.norm(v))


def giro_pecho(giros, inclinaciones):
    """El giro del pecho (matriz) para lo torcido de la cadera, la cintura y el pecho (como `espada._torso`: cada hueso
    (inclinacion, giro, 0))."""
    R = np.eye(3)
    for g, i in zip(giros, inclinaciones):
        R = R @ A.q_a_matriz(A.q_euler(i, g, 0.0))
    return R


def al_pecho(v, giros, inclinaciones):
    """Una direccion del cuerpo (hacia delante, arriba...) en los ejes del pecho con el cuerpo asi torcido."""
    return tuple(giro_pecho(giros, inclinaciones).T @ np.asarray(v, float))


def _dist_de(dist):
    if not isinstance(dist, (list, tuple)):
        return lambda t: float(dist)
    cv = A.Curva([(c[0], (float(c[1]),)) for c in dist])
    return lambda t: float(np.ravel(cv(t))[0])


def ajustar_claves(claves, dist, hombros, llega=LLEGA, pasadas=3):
    """Las claves (t, agarre, hoja, filo, codo) con cada agarre ajustado (`cabe`) y, entre dos claves, otra en medio si a medio
    camino las manos no llegarian (lo de en medio de dos sitios que llegan puede no llegar)."""
    dist_de = _dist_de(dist)
    out = [(t, cabe(G, h, f, dist_de(t), hombros, llega=llega), n(h), n(f), n(c)) for t, G, h, f, c in claves]
    for _ in range(pasadas):
        nuevas = [out[0]]
        for a, b in zip(out, out[1:]):
            tm = (a[0] + b[0]) / 2
            G = (np.asarray(a[1]) + np.asarray(b[1])) / 2
            h, f, c = (n(np.asarray(a[k]) + np.asarray(b[k])) for k in (2, 3, 4))
            G2 = cabe(G, h, f, dist_de(tm), hombros, llega=llega)
            if np.linalg.norm(np.asarray(G2) - G) > 0.12 and b[0] - a[0] > 0.03:
                nuevas.append((tm, G2, h, f, c))
            nuevas.append(b)
        if len(nuevas) == len(out):
            break
        out = nuevas
    return out


def golpe(m, claves, dist, hombros, vista, llega=LLEGA):
    """Las manos por claves (t, agarre, hoja, filo, codo) en los ejes del pecho, cada agarre ajustado para que lleguen las dos;
    `dist`, un numero o claves [(t, numero)] (el asta que corre por la mano de delante)."""
    aj = ajustar_claves(claves, dist, hombros, llega)
    ms = [(t, G) for t, G, _, _, _ in aj]
    hs = [(t, h) for t, _, h, _, _ in aj]
    fs = [(t, f) for t, _, _, f, _ in aj]
    cs = [(t, c) for t, _, _, _, c in aj]
    m.arma("d", ms, hs, fs, cs, marco="pecho")
    m.dos_manos(dist, hombros)
    m.vista = vista
    m.espada = True


# ------------------------------------------------------------------ las de una mano en los ejes del pecho (el hacha, la maza)

def cabe1(G, h, f, llega=LLEGA):
    """El agarre de la mano derecha (sola) movido lo justo para que llegue (la muneca a menos de `llega` del hombro, sin meterse
    en el pecho si se pide delante)."""
    from scipy.optimize import minimize
    sd = np.array([-5.0, 22.0, 0.0])
    G0 = np.asarray(G, float)
    regla = None
    if G0[1] < 22.5 and abs(G0[0]) < 5.0:
        regla = lambda g: g[2] - 3.4  # noqa: E731

    def restr(x):
        w = x - 1.5 * filo_de(h, f)
        out = [llega - np.linalg.norm(w - sd)]
        if regla is not None:
            out.append(regla(x))
        return np.array(out)

    if np.all(restr(G0) >= 0):
        return tuple(round(float(v), 3) for v in G0)
    r = minimize(lambda x: float(np.sum((x - G0) ** 2)), G0, constraints=[{"type": "ineq", "fun": restr}], method="SLSQP")
    return tuple(round(float(v), 3) for v in r.x)


def golpe1(m, claves, vista, llega=LLEGA):
    """La mano derecha por claves (t, agarre, hoja, filo, codo) en los ejes del pecho, cada agarre ajustado para que llegue (y
    otra clave en medio donde a medio camino no llegaria)."""
    out = [(t, cabe1(G, h, f, llega), n(h), n(f), n(c)) for t, G, h, f, c in claves]
    for _ in range(3):
        nuevas = [out[0]]
        for a, b in zip(out, out[1:]):
            tm = (a[0] + b[0]) / 2
            G = (np.asarray(a[1]) + np.asarray(b[1])) / 2
            h, f, c = (n(np.asarray(a[k]) + np.asarray(b[k])) for k in (2, 3, 4))
            G2 = cabe1(G, h, f, llega)
            if np.linalg.norm(np.asarray(G2) - G) > 0.12 and b[0] - a[0] > 0.03:
                nuevas.append((tm, G2, h, f, c))
            nuevas.append(b)
        if len(nuevas) == len(out):
            break
        out = nuevas
    m.arma("d", [(t, G) for t, G, _, _, _ in out], [(t, h) for t, _, h, _, _ in out], [(t, f) for t, _, _, f, _ in out],
           [(t, c) for t, _, _, _, c in out], marco="pecho")
    m.vista = vista
    m.espada = True
