"""El pintor de lo de las casas de la ciudad baja (parte 10q; respuestas 25, 27, 32 y 45 del formulario de 50: "casas de entramado
amuebladas por dentro", "glicinias y flores en las ventanas", "chimeneas con humo", "faroles y ventanas encendidas de noche",
"letreros de las tiendas"; y "con un nivel de detalle extremo"). Con color continuo, como el resto de la ciudad (`ciudad.py`):

- el vidrio de las ventanas (rombos de plomo; apagado, verdoso y con reflejos; encendido, ambar con la luz de dentro y las
  cortinas a los lados);
- las flores de las jardineras (geranios rojos y petunias rosas, moradas y blancas que cuelgan);
- la glicinia: los racimos que cuelgan (el de en medio y la punta), las hojas con racimos y la que trepa por las paredes;
- el barro de las chimeneas y el hollin;
- los letreros de las tiendas (taberna, pescaderia, panaderia y herreria).
"""
import math

import numpy as np

import arboles as A
import pintor as P
from pintor import N, E, ruido

# ------------------------------------------------------------------------------------------------ el vidrio de las ventanas
PLOMO = np.array([44.0, 46.0, 50.0])
VIDRIO = np.array([146.0, 166.0, 158.0])     # el vidrio viejo, verdoso
CALIDO = np.array([255.0, 194.0, 108.0])     # la luz de las velas de dentro
CORTINA = np.array([176.0, 70.0, 40.0])


def _rombos(n, paso):
    """La red de rombos de plomo: la distancia (en pixeles) a la linea de plomo mas cercana y el numero de cada rombo."""
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    u, v = (X + Y) / paso, (X - Y) / paso
    fu, fv = u - np.floor(u), v - np.floor(v)
    d = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) * paso / math.sqrt(2)
    return X, Y, d, np.floor(u).astype(int), np.floor(v).astype(int)


def vidrio_ventana(sem, encendida=False, n=N):
    """El vidrio emplomado de las ventanas de las casas (rgba): rombos de unos 20 pixeles con su plomo (oscuro, con el canto
    de luz arriba a la izquierda). Apagado: vidrio viejo verdoso que deja ver dentro (medio transparente), cada rombo con su
    tono, ondas del vidrio soplado y dos reflejos en diagonal. Encendido: la luz de dentro, ambar y mas fuerte en medio y
    abajo (las velas), cada rombo algo distinto y a los lados las cortinas rojas con sus pliegues."""
    rng = np.random.default_rng(sem)
    X, Y, d, iu, iv = _rombos(n, 20.0)
    tabla = rng.random((64, 64))
    t = tabla[iu % 64, iv % 64]
    onda = ruido(sem + 3, base=6, octavas=2, n=n)
    if not encendida:
        col = VIDRIO * (0.84 + 0.26 * t)[..., None] * (0.9 + 0.2 * onda)[..., None]
        diag = X - 0.6 * Y
        refl = (np.clip(1 - np.abs(diag - n * 0.32) / 11, 0, 1) * 0.42 + np.clip(1 - np.abs(diag - n * 0.52) / 5, 0, 1) * 0.3)
        col = col + (255 - col) * refl[..., None]
        alfa = 112 + 44 * t + 90 * refl
    else:
        r = np.hypot((X - n * 0.5) / n, (Y - n * 0.62) / n)
        col = CALIDO * np.clip(1.08 - 0.62 * r, 0.55, 1.1)[..., None] * (0.9 + 0.16 * t)[..., None]
        col = col * (0.94 + 0.1 * onda)[..., None]
        rojo = t > 0.9
        col = np.where(rojo[..., None], col * np.array([1.0, 0.78, 0.62]), col)
        # las cortinas a los lados (pliegues), recogidas abajo
        for lado in (0, 1):
            dx = X if lado == 0 else n - X
            ancho = n * (0.16 + 0.06 * np.clip((Y - n * 0.55) / (n * 0.45), 0, 1) * -1 + 0.06)
            en = dx < ancho
            pliegue = 0.72 + 0.28 * np.sin(dx * 0.9 + Y * 0.04) ** 2
            c = CORTINA * pliegue[..., None] * (0.75 + 0.35 * np.clip(dx / np.maximum(ancho, 1), 0, 1))[..., None]
            col = np.where(en[..., None], c * 0.55 + col * 0.45, col)
        alfa = np.full((n, n), 238.0) + 14 * t
    # el plomo: oscuro, con el canto de luz
    plomo = d < 1.35
    luz = d < 0.55
    cp = PLOMO * (0.9 + 0.2 * rng.random((n, n)))[..., None]
    col = np.where(plomo[..., None], cp, col)
    col = np.where((plomo & luz & ((X + Y) % 7 < 3))[..., None], cp * 1.55, col)
    alfa = np.where(plomo, 255, alfa)
    # junto al plomo, el vidrio algo mas oscuro (la masilla)
    junto = (d >= 1.35) & (d < 2.4)
    col = np.where(junto[..., None], col * 0.86, col)
    return np.dstack([np.clip(col, 0, 255), np.clip(alfa, 0, 255)])


# ------------------------------------------------------------------------------------------------ las flores de las jardineras
VERDE_HOJA = np.array([62.0, 112.0, 48.0])
VERDE_OSCURO = np.array([30.0, 58.0, 26.0])
VERDE_CLARO = np.array([118.0, 164.0, 78.0])
FLORES = {
    "geranios": [np.array([206.0, 34.0, 42.0]), np.array([224.0, 58.0, 52.0]), np.array([186.0, 26.0, 50.0])],
    "petunias": [np.array([214.0, 92.0, 168.0]), np.array([150.0, 62.0, 170.0]), np.array([238.0, 232.0, 240.0]),
                 np.array([226.0, 130.0, 190.0])],
}


def _disco(img, cx, cy, r, col, luz=0.25, n=N, alfa=255):
    """Un disco con la luz de arriba a la izquierda (se repite de lado a lado)."""
    x0, x1 = int(cx - r - 1), int(cx + r + 2)
    y0, y1 = max(0, int(cy - r - 1)), min(n, int(cy + r + 2))
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            q = (dx * dx + dy * dy) / (r * r)
            if q <= 1:
                l = 1 + luz * (-(dx + dy) / (2 * r)) - 0.18 * (q > 0.62)
                img[y, x % n, :3] = np.clip(col * l, 0, 255)
                img[y, x % n, 3] = alfa


def _linea(img, x0, y0, x1, y1, col, grueso=1.0, n=N):
    pasos = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for k in range(pasos + 1):
        f = k / pasos
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        for a in range(int(-grueso), int(grueso) + 1):
            yy = int(y)
            if 0 <= yy < n:
                img[yy, int(x + a * 0.6) % n, :3] = col
                img[yy, int(x + a * 0.6) % n, 3] = 255


def flores(sem, tipo="geranios", n=N):
    """Las plantas de una jardinera (rgba, crecen desde abajo): hojas redondas (los geranios con su anillo mas oscuro) en
    la mitad de abajo, tallos y encima las flores: los geranios en bolas de florecillas rojas; las petunias, trompetas rosas,
    moradas y blancas, y algunas que cuelgan por delante de la caja (por abajo del todo)."""
    rng = np.random.default_rng(sem)
    img = np.zeros((n, n, 4))
    # las hojas: de atras (oscuras) a delante (claras)
    for capa in range(3):
        for _ in range(26):
            cx = rng.uniform(4, n - 4)
            cy = rng.uniform(n * 0.66, n - 4) - capa * 4
            r = rng.uniform(5.5, 9.0)
            col = VERDE_OSCURO * (1 - capa / 2) + VERDE_HOJA * (capa / 2) * rng.uniform(0.9, 1.12)
            _disco(img, cx, cy, r, col, n=n)
            if tipo == "geranios" and capa > 0:
                # el anillo mas oscuro de la hoja del geranio
                for a in np.linspace(0, 2 * math.pi, 22, endpoint=False):
                    x, y = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
                    if 0 <= int(y) < n:
                        img[int(y), int(x) % n, :3] = img[int(y), int(x) % n, :3] * 0.78
    cols = FLORES[tipo]
    if tipo == "geranios":
        for _ in range(9):
            cx, cy = rng.uniform(10, n - 10), rng.uniform(n * 0.4, n * 0.62)
            _linea(img, cx, cy + 6, cx + rng.uniform(-6, 6), n * 0.75, VERDE_HOJA * 0.8, 0.6, n)
            col = cols[int(rng.integers(0, len(cols)))]
            R = rng.uniform(8.5, 12.0)
            for _ in range(int(R * 2.2)):
                a, rr = rng.uniform(0, 2 * math.pi), R * math.sqrt(rng.random())
                fx, fy = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.85
                l = 1.0 + 0.28 * (-(fx - cx + fy - cy) / (2 * R))
                _disco(img, fx, fy, rng.uniform(2.2, 3.2), col * l, luz=0.35, n=n)
                if rng.random() < 0.5:
                    img[int(fy) % n, int(fx) % n, :3] = np.clip(col * 1.35, 0, 255)
    else:
        for _ in range(26):
            cx, cy = rng.uniform(6, n - 6), rng.uniform(n * 0.42, n * 0.8)
            col = cols[int(rng.integers(0, len(cols)))]
            r = rng.uniform(4.5, 6.5)
            _disco(img, cx, cy, r, col, luz=0.3, n=n)
            # la garganta de la trompeta, mas oscura, y las rayas
            _disco(img, cx + 0.5, cy + 0.5, r * 0.35, col * 0.55, luz=0.0, n=n)
            for a in np.linspace(0, 2 * math.pi, 5, endpoint=False):
                for k in range(1, int(r)):
                    x, y = cx + math.cos(a) * k, cy + math.sin(a) * k
                    if 0 <= int(y) < n:
                        img[int(y), int(x) % n, :3] = np.clip(img[int(y), int(x) % n, :3] * 0.88, 0, 255)
        # las que cuelgan por delante de la caja
        for _ in range(7):
            x = rng.uniform(8, n - 8)
            y = n * 0.86
            largo = rng.uniform(n * 0.1, n * 0.14)
            _linea(img, x, y, x + rng.uniform(-5, 5), y + largo, VERDE_HOJA * 0.9, 0.6, n)
            _disco(img, x + rng.uniform(-5, 5), min(n - 4, y + largo), rng.uniform(3.5, 4.5),
                   cols[int(rng.integers(0, len(cols)))], n=n)
    return img


# ------------------------------------------------------------------------------------------------ la glicinia
LILA = np.array([168.0, 132.0, 214.0])
VIOLETA = np.array([112.0, 72.0, 170.0])
LILA_CLARO = np.array([214.0, 196.0, 238.0])
CAPULLO = np.array([170.0, 178.0, 150.0])
TALLO = np.array([96.0, 80.0, 62.0])


def _racimo(img, cx, y0, largo, ancho, rng, n=N, envolver=True):
    """Un racimo de glicinia que cuelga desde (cx, y0): un cono de florecillas, violetas arriba y lilas cada vez mas claras
    hacia abajo, y la punta de capullos verdosos; el rabillo arriba. `envolver`: si se sale por abajo entra por arriba."""
    _linea(img, cx, y0 - 3, cx + rng.uniform(-1, 1), y0 + 2, TALLO, 0.6, n)
    flores = int(largo * ancho * 0.22) + 8
    for _ in range(flores):
        f = rng.random() ** 0.8                      # mas flores arriba
        y = y0 + f * largo
        w = ancho * (1 - f * 0.82) * 0.5
        x = cx + rng.uniform(-w, w) + math.sin(f * 3.0) * 1.2
        if not envolver and y > n - 3:
            continue
        col = VIOLETA * (1 - f) + LILA * f if f < 0.75 else LILA * (1 - (f - 0.75) * 2) + LILA_CLARO * ((f - 0.75) * 2)
        if f > 0.92:
            col = CAPULLO
        col = col * rng.uniform(0.86, 1.1)
        r = 2.6 * (1 - f * 0.45)
        yy = y % n if envolver else y
        _disco(img, x, yy, r, col, luz=0.4, n=n)


def glicinia(sem, punta=False, n=N):
    """Lo que cuelga de la glicinia (rgba; la forma G): tres o cuatro tallos finos que bajan con hojitas y de ellos los
    racimos de flores. El de en medio se repite de arriba abajo (los tallos y los racimos que salen por abajo entran por
    arriba); en la punta los tallos acaban a su largo y los racimos dentro del dibujo."""
    rng = np.random.default_rng(sem)
    img = np.zeros((n, n, 4))
    datos = []
    for k in range(4):
        x = (k + rng.uniform(0.2, 0.8)) * n / 4
        fase = rng.uniform(0, 2 * math.pi)
        fin = rng.uniform(n * 0.3, n * 0.62) if punta else n
        datos.append((x, fase, fin))
    for (x, fase, fin) in datos:
        for y in range(int(fin)):
            xx = x + 2.5 * E * math.sin(2 * math.pi * y / n + fase)
            img[y, int(xx) % n] = np.concatenate([TALLO, [255]])
            img[y, int(xx + 1) % n] = np.concatenate([TALLO * 0.7, [255]])
        for y in range(0, int(fin), 9):
            if rng.random() < 0.6:
                xx = x + 2.5 * E * math.sin(2 * math.pi * y / n + fase)
                lado = 1 if (y // 9) % 2 else -1
                A._hoja(img, xx + lado * 2.2 * E, y + 2, (0.6 if lado > 0 else math.pi - 0.6), 2.6, 1.1,
                        A_RAMPA_HOJA, rng.uniform(0.45, 0.8), n)
    for (x, fase, fin) in datos:
        cuantos = 2 if punta else 3
        for c in range(cuantos):
            if punta:
                y0 = rng.uniform(fin * 0.4, fin * 0.9)
                largo = min(rng.uniform(n * 0.32, n * 0.5), n - 6 - y0 - 3)
                if largo < 14:
                    continue
            else:
                y0 = rng.uniform(0, n)
                largo = rng.uniform(n * 0.3, n * 0.48)
            xx = x + 2.5 * E * math.sin(2 * math.pi * y0 / n + fase) + rng.uniform(-3, 3)
            _racimo(img, xx, y0, largo, rng.uniform(11, 15), rng, n, envolver=not punta)
    return img


A_RAMPA_HOJA = P.Rampa(["#1d3214", "#28431b", "#335423", "#3f652b", "#4b7634", "#58873e", "#669849", "#76a956"])


def hojas_glicinia(sem, borde, n=N):
    """Las hojas de la glicinia con sus racimos (rgba; la forma O): las hojitas pequenas (las del juego de hojas, que casan
    por los bordes) y por encima racimos que cuelgan, solo dentro (nunca a menos de 9 del borde: asi las variantes casan)."""
    img = A.hojas(sem, A_RAMPA_HOJA, borde=borde, cuantas=460, tam=(2.4, 3.4), ancho=(1.0, 1.5), huecos=0.32, n=n)
    rng = np.random.default_rng(sem + 77)
    for _ in range(6):
        cx = rng.uniform(16, n - 16)
        y0 = rng.uniform(12, n * 0.45)
        largo = min(rng.uniform(n * 0.28, n * 0.42), n - 12 - y0)
        sub = np.zeros_like(img)
        _racimo(sub, cx, y0, largo, rng.uniform(10, 14), rng, n, envolver=False)
        m = sub[..., 3] > 0
        m[:9, :] = False
        m[-9:, :] = False
        m[:, :9] = False
        m[:, -9:] = False
        img[m] = sub[m]
    return img


def glicinia_pared(sem, n=N):
    """La glicinia que trepa por las paredes (rgba; la forma Y, como la liana): tallos que suben serpenteando con hojitas y
    racimos que cuelgan de ellos (se repite de arriba abajo)."""
    tallo = P.Rampa(["#2c2219", "#3b2e22", "#4b3b2c", "#5c4a38", "#6e5a46"])
    img = A.liana(sem, tallo, A_RAMPA_HOJA, None, n)
    rng = np.random.default_rng(sem + 5)
    for _ in range(7):
        cx = rng.uniform(6, n - 6)
        y0 = rng.uniform(0, n)
        _racimo(img, cx, y0, rng.uniform(n * 0.26, n * 0.4), rng.uniform(10, 13), rng, n, envolver=True)
    return img


# ------------------------------------------------------------------------------------------------ las chimeneas
BARRO = np.array([170.0, 92.0, 60.0])


def barro_chimenea(sem, n=N):
    """El barro cocido de los cañones de las chimeneas (rgb): anillos del torno, manchas de cal y el hollin que lo
    ennegrece hacia arriba (con chorretones)."""
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    r1 = ruido(sem + 1, base=8, octavas=3, n=n)
    col = BARRO * (0.86 + 0.24 * r1)[..., None]
    anillos = 0.92 + 0.08 * np.sin(Y * 0.9 + 2.0 * r1)
    col = col * anillos[..., None]
    cal = ruido(sem + 2, base=14, octavas=2, n=n) > 0.82
    col = np.where(cal[..., None], col * 0.4 + np.array([210.0, 200.0, 182.0]) * 0.6, col)
    hollin = np.clip(1 - Y / (n * 0.55), 0, 1) ** 1.4
    rng = np.random.default_rng(sem)
    for _ in range(9):
        x = rng.uniform(0, n)
        largo = rng.uniform(n * 0.35, n * 0.8)
        w = rng.uniform(2, 5)
        hollin = np.maximum(hollin, np.clip(1 - np.abs(X - x) / w, 0, 1) * np.clip(1 - Y / largo, 0, 1) * 0.8)
    col = col * (1 - 0.82 * hollin[..., None]) + np.array([22.0, 18.0, 16.0]) * 0.82 * hollin[..., None] * 0.3
    return np.clip(col, 0, 255)


def hollin(sem, n=N):
    """Lo de dentro de un cañon de chimenea: casi negro, con grano."""
    r = ruido(sem, base=12, octavas=2, n=n)
    col = np.array([30.0, 25.0, 22.0]) * (0.7 + 0.5 * r)[..., None]
    return np.clip(col, 0, 255)


# ------------------------------------------------------------------------------------------------ los letreros
FONDOS = {"taberna": np.array([108.0, 32.0, 28.0]), "pescaderia": np.array([34.0, 62.0, 118.0]),
          "panaderia": np.array([46.0, 86.0, 52.0]), "herreria": np.array([36.0, 36.0, 40.0])}
ORO = np.array([222.0, 176.0, 74.0])
CREMA = np.array([236.0, 222.0, 190.0])


def _poligono(X, Y, pts):
    """Los pixeles dentro de un poligono (regla par-impar)."""
    dentro = np.zeros(X.shape, bool)
    k = len(pts)
    for i in range(k):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % k]
        cruza = ((y1 > Y) != (y2 > Y)) & (X < (x2 - x1) * (Y - y1) / (y2 - y1 + 1e-9) + x1)
        dentro ^= cruza
    return dentro


def letrero(sem, emblema, n=N):
    """El letrero colgado de una tienda (rgb): la tabla de madera pintada del color de la tienda, con su moldura dorada y el
    emblema en crema y oro: una jarra con espuma (la taberna), un pez (la pescaderia), una hogaza con una espiga (la
    panaderia) o un yunque con un martillo (la herreria); la pintura gastada en los cantos (se ve la madera). La tabla que se
    ve en el modelo va de x 24 a 112 y de y 28 a 104."""
    rng = np.random.default_rng(sem)
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    # la madera (vetas a lo largo) y la pintura encima
    veta = ruido(sem + 1, base=3, octavas=3, n=n)
    madera = np.array([104.0, 72.0, 44.0]) * (0.8 + 0.35 * np.sin(Y * 0.35 + veta * 9) ** 2)[..., None]
    fondo = FONDOS[emblema] * (0.88 + 0.2 * ruido(sem + 2, base=8, octavas=2, n=n))[..., None]
    gasto = ruido(sem + 3, base=10, octavas=3, n=n)
    x0, x1, y0, y1 = 24, 112, 28, 104
    dist = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
    col = np.where(((gasto > 0.72) | (dist < 2.5 + 3 * gasto))[..., None], madera, fondo)
    # la moldura dorada
    moldura = (dist > 4.5) & (dist < 7.5)
    col = np.where(moldura[..., None], ORO * (0.82 + 0.3 * (gasto > 0.5))[..., None], col)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    em = np.zeros((n, n), bool)
    luz = np.zeros((n, n), bool)
    if emblema == "taberna":
        jarra = (np.abs(X - cx + 4) < 14) & (Y > cy - 12) & (Y < cy + 22)
        asa = (np.hypot(X - (cx + 14), Y - (cy + 5)) < 10) & (np.hypot(X - (cx + 14), Y - (cy + 5)) > 5.5) & (X > cx + 9)
        espuma = np.hypot((X - cx + 4) / 16.0, (Y - (cy - 13)) / 7.0) < 1
        for k in range(4):
            espuma |= np.hypot(X - (cx - 14 + 9 * k), Y - (cy - 15 + (k % 2) * 3)) < 5.5
        em = jarra | asa
        luz = espuma
        aros = jarra & ((np.abs(Y - (cy - 5)) < 1.5) | (np.abs(Y - (cy + 15)) < 1.5))
        col = np.where(em[..., None], ORO, col)
        col = np.where(aros[..., None], ORO * 0.62, col)
        col = np.where(luz[..., None], CREMA, col)
    elif emblema == "pescaderia":
        u, v = (X - cx + 4) / 26.0, (Y - cy) / 12.0
        cuerpo = (u * u + v * v * (1 + 0.5 * u)) < 1
        cola = _poligono(X, Y, [(cx + 18, cy), (cx + 36, cy - 14), (cx + 32, cy), (cx + 36, cy + 14)])
        aleta = _poligono(X, Y, [(cx - 8, cy - 9), (cx + 6, cy - 19), (cx + 8, cy - 8)])
        em = cuerpo | cola | aleta
        col = np.where(em[..., None], CREMA, col)
        escamas = cuerpo & (np.sin(X * 0.8) * np.sin(Y * 0.8) > 0.55)
        col = np.where(escamas[..., None], CREMA * 0.82, col)
        ojo = np.hypot(X - (cx - 20), Y - (cy - 2)) < 2.6
        col = np.where(ojo[..., None], FONDOS[emblema] * 0.6, col)
        agallas = cuerpo & (np.abs(np.hypot(X - (cx - 26), Y - cy) - 12) < 1.0) & (X > cx - 18)
        col = np.where(agallas[..., None], ORO, col)
    elif emblema == "panaderia":
        hogaza = np.hypot((X - cx) / 30.0, (Y - (cy + 6)) / 15.0) < 1
        col = np.where(hogaza[..., None], np.array([214.0, 156.0, 80.0]), col)
        corte = hogaza & False
        for k in (-14, 0, 14):
            corte |= hogaza & (np.abs((X - cx - k) - (Y - cy - 6) * 0.5) < 2.0) & (np.abs(Y - cy - 6) < 9)
        col = np.where(corte[..., None], CREMA, col)
        brillo = hogaza & (np.hypot((X - cx + 10) / 18.0, (Y - cy + 2) / 6.0) < 1)
        col = np.where(brillo[..., None], np.array([236.0, 188.0, 112.0]), col)
        # la espiga encima
        tallo = (np.abs(X - cx) < 1.2) & (Y > cy - 30) & (Y < cy - 8)
        grano = np.zeros((n, n), bool)
        for k in range(5):
            yy = cy - 28 + k * 4.5
            grano |= np.hypot((X - cx - 4) / 3.4, (Y - yy) / 2.0) < 1
            grano |= np.hypot((X - cx + 4) / 3.4, (Y - yy) / 2.0) < 1
        col = np.where((tallo | grano)[..., None], ORO, col)
    else:
        yunque = (_poligono(X, Y, [(cx - 30, cy - 6), (cx + 22, cy - 6), (cx + 22, cy + 4), (cx + 10, cy + 6),
                                    (cx + 6, cy + 14), (cx + 16, cy + 22), (cx - 16, cy + 22), (cx - 6, cy + 14),
                                    (cx - 10, cy + 6), (cx - 18, cy + 4)]))
        col = np.where(yunque[..., None], np.array([150.0, 150.0, 158.0]), col)
        canto = yunque & (Y < cy - 3)
        col = np.where(canto[..., None], np.array([206.0, 206.0, 214.0]), col)
        mango = _poligono(X, Y, [(cx - 4, cy - 34), (cx, cy - 36), (cx + 22, cy - 12), (cx + 18, cy - 10)])
        cabeza = _poligono(X, Y, [(cx - 16, cy - 30), (cx - 6, cy - 40), (cx + 4, cy - 30), (cx - 6, cy - 20)])
        col = np.where(mango[..., None], np.array([150.0, 104.0, 60.0]), col)
        col = np.where(cabeza[..., None], ORO, col)
    # el sombreado: la luz de arriba a la izquierda en la tabla y la sombra de la moldura
    col = col * (1.04 - 0.1 * ((X - x0) + (Y - y0)) / (x1 - x0 + y1 - y0))[..., None]
    col = col * (0.92 + 0.12 * rng.random((n, n)))[..., None]
    return np.clip(col, 0, 255)


# ------------------------------------------------------------------------------------------------ las texturas y los modelos
LETREROS = ("taberna", "pescaderia", "panaderia", "herreria")


def sueltas():
    """Las texturas de los adornos de las casas: el vidrio de las ventanas (apagado y encendido), las flores de las
    jardineras, el barro y el hollin de las chimeneas y los letreros."""
    out = {"ventana_vidrio": vidrio_ventana(2001), "ventana_vidrio_luz": vidrio_ventana(2001, encendida=True),
           "jardinera_geranios": flores(2002, "geranios"), "jardinera_petunias": flores(2003, "petunias"),
           "chimenea_barro": barro_chimenea(2004), "chimenea_hollin": hollin(2005)}
    for i, e in enumerate(LETREROS):
        out["letrero_" + e] = letrero(2006 + i, e)
    return out, {}


def modelos(H):
    """Los adornos de las casas (como los de `ciudad.modelos`: elementos mirando al norte —lo de pared, con la pared al sur—,
    la forma en cajas de 0 a 16 y las opciones: g mira a quien lo pone, p de pared, n sin choque, h echa humo, v ventana que
    se enciende de noche)."""
    c = H.caja
    M = {}
    # la ventana: el vidrio emplomado metido 3,5 en la pared (por fuera, el norte), el marco de roble con su parteluz y el
    # alfeizar de madera que sale un poco; por dentro, el hueco de la pared (se ven los bloques de al lado)
    t = {"vidrio": "ventana_vidrio", "marco": "madera_roble", "particle": "madera_roble"}
    els = [{"from": [1.5, 1.5, 3.5], "to": [14.5, 14.5, 3.5], "shade": True,
            "faces": {"north": {"uv": [1.5, 1.5, 14.5, 14.5], "texture": "#vidrio"},
                      "south": {"uv": [1.5, 1.5, 14.5, 14.5], "texture": "#vidrio"}}},
           c((0, 0, 2), (1.5, 16, 5), "#marco"), c((14.5, 0, 2), (16, 16, 5), "#marco"),
           c((1.5, 0, 0.5), (14.5, 1.5, 5), "#marco"), c((1.5, 14.5, 2), (14.5, 16, 5), "#marco"),
           c((7.4, 1.5, 3), (8.6, 14.5, 4.2), "#marco")]
    M["ventana_puerto"] = dict(t=t, els=els, cajas=[(0, 0, 0, 16, 16, 5)], opc="gv", render="minecraft:translucent",
                               luz_t={"vidrio": "ventana_vidrio_luz"})
    # las jardineras: la caja pintada colgada de la pared por debajo de la ventana (de y -3 a 2, sobre dos escuadras de
    # hierro), la tierra y las flores en cuatro planos (dos a lo largo y dos un poco girados)
    for flor, madera in (("geranios", "madera_azul"), ("petunias", "madera_verde")):
        t = {"caja": madera, "tierra": "tierra", "flor": "jardinera_" + flor, "h": "hierro_forjado", "particle": madera}
        els = [c((1, -3, 10), (15, 2, 11), "#caja"), c((1, -3, 15), (15, 2, 16), "#caja"),
               c((1, -3, 11), (2, 2, 15), "#caja"), c((14, -3, 11), (15, 2, 15), "#caja"),
               c((2, -3, 11), (14, -2, 15), "#caja"), c((2, 1, 11), (14, 1.6, 15), "#tierra", caras=("up",)),
               c((3, -5, 14), (4, -3, 16), "#h"), c((12, -5, 14), (13, -3, 16), "#h")]
        for (z, rot, uv) in ((12.2, None, [0, 7, 13, 16]), (14.0, None, [3, 7, 16, 16]),
                             (13.1, 22.5, [1.5, 7, 14.5, 16]), (13.1, -22.5, [2.5, 7, 15.5, 16])):
            e = {"from": [1.5, 1.2, z], "to": [14.5, 8.4, z], "shade": True,
                 "faces": {"north": {"uv": uv, "texture": "#flor"}, "south": {"uv": uv, "texture": "#flor"}}}
            if rot:
                e["rotation"] = {"origin": [8, 1.2, z], "axis": "y", "angle": rot}
            els.append(e)
        M["jardinera_" + flor] = dict(t=t, els=els, cajas=[(1, 0, 10, 15, 2, 16)], opc="p", render="minecraft:cutout")
    # el remate de la chimenea: la losa de piedra y dos cañones de barro con su boca de hollin (echan humo)
    t = {"piedra": "sillar_puerto", "barro": "chimenea_barro", "hollin": "chimenea_hollin", "particle": "sillar_puerto"}
    els = [c((0, 0, 0), (16, 2.5, 16), "#piedra"), c((1, 2.5, 1), (15, 4, 15), "#piedra")]
    for (x0, z0, lado, alto) in ((3.5, 4.5, 4.0, 12.0), (9.0, 7.5, 4.0, 10.0)):
        x1, z1 = x0 + lado, z0 + lado
        els += [c((x0, 4, z0), (x1, alto, z1), "#barro", caras=("north", "south", "east", "west")),
                c((x0 - 0.5, alto, z0 - 0.5), (x1 + 0.5, alto + 1.5, z0 + 0.3), "#barro"),
                c((x0 - 0.5, alto, z1 - 0.3), (x1 + 0.5, alto + 1.5, z1 + 0.5), "#barro"),
                c((x0 - 0.5, alto, z0 + 0.3), (x0 + 0.3, alto + 1.5, z1 - 0.3), "#barro"),
                c((x1 - 0.3, alto, z0 + 0.3), (x1 + 0.5, alto + 1.5, z1 - 0.3), "#barro"),
                c((x0 + 0.3, alto + 0.6, z0 + 0.3), (x1 - 0.3, alto + 0.6, z1 - 0.3), "#hollin", caras=("up",))]
    M["remate_chimenea"] = dict(t=t, els=els, cajas=[(0, 0, 0, 16, 4, 16), (3, 4, 4, 8, 13.5, 9), (8.5, 4, 7, 13.5, 11.5, 12)],
                                opc="h", render="minecraft:solid")
    # el farol de pared: la placa, el brazo de hierro con su tornapunta y el farol que cuelga del gancho, con la llama
    t = {"h": "hierro_forjado", "vidrio": "vidrio_viejo", "llama": "llamita_natural", "particle": "hierro_forjado"}
    els = [c((6.5, 8, 15), (9.5, 15, 16), "#h"), c((7.4, 13, 5), (8.6, 14, 15), "#h"),
           c((7.5, 7.0, 11.4), (8.5, 13.6, 12.4), "#h", rot={"origin": [8, 10.3, 11.9], "axis": "x", "angle": -45}),
           c((7.6, 11, 5.6), (8.4, 13, 6.4), "#h"),
           c((5, 10, 3.5), (11, 11, 8.5), "#h"), c((6.5, 11, 4.8), (9.5, 11.6, 7.2), "#h"),
           c((5.5, 4, 4), (10.5, 10, 8), "#vidrio"), c((5, 3, 3.5), (11, 4, 8.5), "#h")]
    for (x, z) in ((5.1, 3.6), (9.9, 3.6), (5.1, 7.4), (9.9, 7.4)):
        els.append(c((x, 4, z), (x + 1, 10, z + 1), "#h"))
    els += H.llama(8, 4.2, 6, 2.6, 3.6)
    M["farol_pared"] = dict(t=t, els=els, cajas=[(5, 3, 3.5, 11, 15, 16)], opc="pn", render="minecraft:translucent")
    # los letreros: la placa y el brazo de hierro que sale de la pared y la tabla colgada de dos anillas (de lado a la pared:
    # se ve desde la calle)
    for e in LETREROS:
        t = {"h": "hierro_forjado", "tabla": "letrero_" + e, "particle": "letrero_" + e}
        els = [c((7, 12.5, 15), (9, 16, 16), "#h"), c((7.5, 14.5, 2), (8.5, 15.5, 15), "#h"),
               c((7.4, 13.4, 1.5), (8.6, 15.6, 2.5), "#h"),
               c((7.6, 12.5, 3.8), (8.4, 14.5, 4.6), "#h"), c((7.6, 12.5, 12.4), (8.4, 14.5, 13.2), "#h"),
               {"from": [7.4, 3, 3], "to": [8.6, 12.5, 14], "shade": True,
                "faces": {"east": {"uv": [3, 3.5, 14, 13], "texture": "#tabla"},
                          "west": {"uv": [3, 3.5, 14, 13], "texture": "#tabla"},
                          "north": {"uv": [3, 3.5, 4.2, 13], "texture": "#tabla"},
                          "south": {"uv": [3, 3.5, 4.2, 13], "texture": "#tabla"},
                          "up": {"uv": [3, 3.5, 4.2, 14.5], "texture": "#tabla"},
                          "down": {"uv": [3, 3.5, 4.2, 14.5], "texture": "#tabla"}}}]
        M["letrero_" + e] = dict(t=t, els=els, cajas=[(7, 3, 1.5, 9, 16, 16)], opc="pn", render="minecraft:solid")
    return M


# ------------------------------------------------------------------------------------------------ las recetas
def t_glicinia(s, b):
    return {"": glicinia(s), "punta": glicinia(s, punta=True)}


def t_hojas_glicinia(s, b):
    return hojas_glicinia(s, b)


def t_glicinia_pared(s, b):
    return glicinia_pared(s)
