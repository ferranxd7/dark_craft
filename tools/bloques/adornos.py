"""La construccion y la decoracion de la parte 8o, a N x N (los tamanos, en pixeles de diseno de 64 por `E`).

Texturas (las sueltas de los adornos y las recetas de las piedras de construccion nuevas):
- acero(), cuero(), terciopelo(), pergamino(), espejo(), agua_pila(), monedas(), liquido(), saco(), mimbre(),
  manzana(), pluma(), pelaje(), muela(), escudo_armas(): lo que llevan los adornos.
- cuadro(): dos cuadros pintados (un paisaje de las Tierras Veladas con el arbol aureo a lo lejos y un bodegon).
- runica_base() y runas(): la piedra runica (forma 5: las runas relucen).
- cortina(): pliegues que se repiten de arriba abajo (forma g, como los tapices).
- lena_lado(), lena_tapa(), fardo_lado(), fardo_tapa(): la lena apilada y el fardo de paja (columnas).
- osario(): una pared de calaveras y huesos.
- mosaico() y ajedrez(): suelos; tejado_paja(): el tejado de paja.
Los modelos de los adornos estan en `modelos()` (cajas de 0 a 16, mirando al norte: lo de delante en z pequena).
"""
import math

import numpy as np

import pintor as P
from madera import ruido_estirado
from pintor import E, Lienzo, N, ruido


def _c(rampa, v, a=255):
    return np.concatenate([rampa.pintar(np.array([[float(np.clip(v, 0, 1))]]), 0)[0, 0], [a]])


def _xy(n=N):
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    return xs, ys


# ------------------------------------------------------------------ materiales de los adornos (campos de luz 0-1)

def acero(semilla, n=N):
    """Acero pulido: rayado fino a lo largo, una banda de brillo en diagonal y algun aranazo."""
    rng = np.random.default_rng(semilla)
    xs, ys = _xy(n)
    v = 0.55 + 0.06 * (ruido_estirado(semilla + 1, 2, 32, octavas=2) - 0.5) + 0.04 * (ruido(semilla + 2, base=8, octavas=2) - 0.5)
    v += 0.22 * np.exp(-(((xs - ys) / n - 0.1) / 0.12) ** 2)
    for _ in range(10):
        x, y = rng.uniform(0, n, 2)
        a = rng.uniform(-0.4, 0.4)
        for t in range(int(rng.uniform(4, 12) * E)):
            v[int(y + math.sin(a) * t) % n, int(x + math.cos(a) * t) % n] += 0.12
    return v


def cuero(semilla, n=N):
    """Cuero: tono que va y viene, poros, arrugas y una costura alrededor."""
    rng = np.random.default_rng(semilla)
    xs, ys = _xy(n)
    v = 0.5 + 0.08 * (ruido(semilla + 1, base=4, octavas=3) - 0.5) + 0.06 * (ruido(semilla + 2, base=16, octavas=2) - 0.5)
    poros = rng.random((n, n)) < 0.05
    v = np.where(poros, v - 0.08, v)
    borde = np.minimum(np.minimum(xs, n - xs), np.minimum(ys, n - ys))
    costura = (np.abs(borde - 4 * E) < 0.6 * E) & ((np.floor((xs + ys) / (3 * E)) % 2) == 0)
    return np.where(costura, 0.85, np.where(borde < 1.5 * E, v - 0.12, v))


def terciopelo(semilla, n=N):
    """Terciopelo: pliegues blandos (claro y oscuro que se cruzan) y pelusa fina."""
    xs, ys = _xy(n)
    w = ruido(semilla + 1, base=2, octavas=3)
    v = 0.5 + 0.18 * np.sin(2 * np.pi * (xs / (40 * E) + ys / (90 * E) + 1.4 * w)) + 0.05 * (ruido(semilla + 2, base=16, octavas=2) - 0.5)
    return v


def pergamino(semilla, n=N):
    """Pergamino: papel claro con fibras, los bordes tostados y renglones de letra (trazos cortos)."""
    rng = np.random.default_rng(semilla)
    xs, ys = _xy(n)
    v = 0.72 + 0.06 * (ruido(semilla + 1, base=4, octavas=3) - 0.5) + 0.04 * (ruido_estirado(semilla + 2, 16, 2, octavas=2) - 0.5)
    borde = np.minimum(np.minimum(xs, n - xs), np.minimum(ys, n - ys))
    v -= 0.25 * np.clip(1 - borde / (6 * E), 0, 1) ** 2
    for fila in range(9):
        y = int((12 + fila * 12) * E / 2 * 1.0)
        x = 10 * E
        while x < n - 12 * E and y < n - 8 * E:
            largo = int(rng.uniform(3, 9) * E)
            for k in range(largo):
                yy = y + int(E * 0.8 * math.sin(k * 1.7 + fila))
                if 0 <= yy < n:
                    v[yy, x + k] = 0.18
            x += largo + int(rng.uniform(2, 4) * E)
    return v


def espejo(semilla, n=N):
    """El cristal de un espejo: plata azulada mas clara arriba, dos rayas de brillo en diagonal y el borde oscuro."""
    xs, ys = _xy(n)
    v = 0.62 - 0.18 * ys / n + 0.05 * (ruido(semilla + 1, base=4, octavas=2) - 0.5)
    for c, w in ((0.30, 0.05), (0.42, 0.02)):
        v += 0.32 * (np.abs((xs + ys) / (2 * n) - c) < w)
    borde = np.minimum(np.minimum(xs, n - xs), np.minimum(ys, n - ys))
    return np.where(borde < 2 * E, v - 0.2, v)


def agua_pila(semilla, n=N):
    """Agua quieta en una pila o una fuente (vista desde arriba): ondas que se cruzan y brillos."""
    xs, ys = _xy(n)
    v = 0.45 + 0.07 * np.sin(2 * np.pi * (xs / n * 3 + 0.5 * ruido(semilla + 1, base=2, octavas=2)))
    v += 0.07 * np.sin(2 * np.pi * (ys / n * 4 + 0.5 * ruido(semilla + 2, base=2, octavas=2)))
    v = np.where(ruido(semilla + 3, base=16, octavas=1) > 0.84, 0.9, v)
    return v


def monedas(semilla, rampa, n=N):
    """Un monton de monedas visto de cerca (rgb): discos de oro con su canto, su luz y un sello."""
    rng = np.random.default_rng(semilla)
    xs, ys = _xy(n)
    v = np.full((n, n), 0.22)
    for _ in range(70):
        cx, cy = rng.uniform(0, n, 2)
        r = rng.uniform(5, 8) * E
        ex = rng.uniform(0.6, 1.0)
        dx = (xs - cx + n / 2) % n - n / 2
        dy = ((ys - cy + n / 2) % n - n / 2) / ex
        d = np.hypot(dx, dy)
        disco = d < r
        luz = 0.62 - 0.25 * (dx + dy) / (2 * r)
        luz = np.where(d > r - 1.2 * E, luz + 0.18, luz)
        luz = np.where((np.abs(d - r * 0.55) < 0.5 * E), luz - 0.15, luz)
        v = np.where(disco, luz, v)
        v = np.where((d >= r) & (d < r + E) & (dx + dy > 0), v * 0.6, v)
    return rampa.pintar(v, 0.4)


def liquido(semilla, n=N):
    """Un liquido (pocion, vino): el color que va y viene, burbujas claras y un brillo."""
    rng = np.random.default_rng(semilla)
    xs, ys = _xy(n)
    v = 0.5 + 0.1 * (ruido(semilla + 1, base=4, octavas=3) - 0.5)
    for _ in range(26):
        cx, cy = rng.uniform(0, n, 2)
        r = rng.uniform(1, 3) * E
        d = np.hypot(xs - cx, ys - cy)
        v = np.where(d < r, 0.85 - 0.3 * d / r, v)
    return v


def saco(semilla, n=N):
    """Arpillera: el tejido de hilos gruesos (por encima y por debajo) y alguna mancha."""
    xs, ys = _xy(n)
    u = (np.floor(xs / (2 * E)) + np.floor(ys / (2 * E))) % 2
    fx, fy = (xs / (2 * E)) % 1, (ys / (2 * E)) % 1
    v = 0.5 + np.where(u == 0, 0.12 * np.sin(np.pi * fy) - 0.05, 0.12 * np.sin(np.pi * fx) - 0.05)
    v += 0.06 * (ruido(semilla + 1, base=4, octavas=3) - 0.5)
    return np.where(ruido(semilla + 2, base=4, octavas=2) > 0.78, v - 0.1, v)


def mimbre(semilla, n=N):
    """Mimbre: varas que suben y tiras que se entrelazan entre ellas."""
    xs, ys = _xy(n)
    col = np.floor(xs / (8 * E))
    fila = np.floor(ys / (4 * E))
    delante = ((col + fila) % 2) == 0
    fy = (ys / (4 * E)) % 1
    fx = (xs / (8 * E)) % 1
    v = np.where(delante, 0.55 + 0.18 * np.sin(np.pi * fy) - 0.06 * (fx - 0.5) ** 2 * 4, 0.40 + 0.10 * np.sin(np.pi * fx))
    v = np.where(fy < 0.12, v - 0.15, v)
    return v + 0.04 * (ruido(semilla, base=16, octavas=2) - 0.5)


def manzana(semilla, n=N):
    """La piel de una manzana: roja con vetas y un brillo."""
    xs, ys = _xy(n)
    v = 0.5 + 0.12 * (ruido_estirado(semilla + 1, 16, 2, octavas=2) - 0.5) - 0.2 * (ys / n - 0.5)
    v += 0.35 * np.exp(-(((xs - 0.3 * n) ** 2 + (ys - 0.3 * n) ** 2) / (2 * (0.12 * n) ** 2)))
    return v


def pluma(semilla, rampa, n=N):
    """Una pluma (rgba): el canon de abajo arriba y las barbas a los dos lados, mas claras por fuera."""
    img = np.zeros((n, n, 4))
    rng = np.random.default_rng(semilla)
    for y in range(4 * E, n - 2 * E):
        t = (y - 4 * E) / (n - 6 * E)
        cx = n / 2 + 3 * E * math.sin(t * 2.2)
        ancho = (14 * E) * math.sin(math.pi * min(1, t * 1.15)) if t > 0.1 else 0
        for x in range(int(cx - ancho), int(cx + ancho) + 1):
            if 0 <= x < n:
                u = abs(x - cx) / max(ancho, 1)
                img[y, x] = _c(rampa, 0.85 - 0.3 * u + (0.08 if (x + y // E) % 7 == 0 else 0))
        for x in range(int(cx), int(cx) + E):
            img[y, x % n] = _c(rampa, 0.45)
    return img


def pelaje(semilla, n=N):
    """Pelaje: mechones cortos que van en la misma direccion, con la punta clara (se repite por los cuatro lados)."""
    rng = np.random.default_rng(semilla)
    v = np.full((n, n), 0.35) + 0.08 * (ruido(semilla + 1, base=4, octavas=3) - 0.5)
    for _ in range(900 * E):
        x, y = rng.uniform(0, n, 2)
        a = math.pi / 2 + 0.4 * math.sin(x / n * 6) + rng.normal(0, 0.25)
        largo = rng.uniform(3, 7) * E
        tono = rng.uniform(0.3, 0.6)
        for k in range(int(largo)):
            t = k / largo
            v[int(y + math.sin(a) * k) % n, int(x + math.cos(a) * k) % n] = tono + 0.3 * t
    return v


def muela(semilla, n=N):
    """La cara de arriba de una muela de molino: surcos en sectores, el ojo del centro y el grano de la piedra."""
    xs, ys = _xy(n)
    cx = cy = n / 2
    a = np.arctan2(ys - cy, xs - cx)
    d = np.hypot(xs - cx, ys - cy)
    sector = np.floor((a + np.pi) / (2 * np.pi) * 8)
    dentro = ((a + np.pi) / (2 * np.pi) * 8) % 1
    surco = (np.abs(((d / (5 * E)) + dentro * 2) % 1 - 0.5) < 0.12) & (d > 10 * E) & (d < 30 * E)
    v = 0.55 + 0.06 * (ruido(semilla + 1, base=16, octavas=2) - 0.5) + 0.03 * (sector % 2)
    v = np.where(surco, v - 0.16, v)
    v = np.where(d < 7 * E, 0.12, v)
    v = np.where((d >= 7 * E) & (d < 8.5 * E), 0.68, v)
    return v


def escudo_armas(semilla, campo, metal, n=N):
    """Un escudo de armas (rgb): el campo con su bordura de metal y, en medio, el arbol aureo (tronco y copa) de metal."""
    xs, ys = _xy(n)
    v = 0.45 + 0.08 * (ruido(semilla + 1, base=4, octavas=2) - 0.5) - 0.1 * ys / n
    rgb = campo.pintar(v, 0.5)
    borde = np.minimum(np.minimum(xs, n - xs), np.minimum(ys, n - ys))
    m = borde < 4 * E
    copa = np.hypot((xs - n / 2) / 1.15, ys - 0.38 * n) < 14 * E
    tronco = (np.abs(xs - n / 2) < 2 * E) & (ys > 0.38 * n) & (ys < 0.74 * n)
    raices = (ys > 0.68 * n) & (ys < 0.74 * n) & (np.abs(xs - n / 2) < 9 * E - (0.74 * n - ys) * 0.8)
    m |= copa | tronco | raices
    lm = 0.6 + 0.25 * (1 - (xs + ys) / (2 * n)) + 0.06 * (ruido(semilla + 2, base=16, octavas=1) - 0.5)
    lm = np.where(borde < 1.5 * E, lm - 0.25, lm)
    return np.where(m[..., None], metal.pintar(lm, 0.5), rgb)


def cuadro(semilla, tipo, rampas, n=N):
    """Un cuadro pintado (rgb, todo el lienzo). `paisaje`: el cielo de tarde, montes a lo lejos, el lago y el arbol aureo
    en el horizonte; `bodegon`: una jarra, manzanas y una vela sobre una mesa, con la luz de la vela."""
    xs, ys = _xy(n)
    rng = np.random.default_rng(semilla)
    if tipo == "paisaje":
        cielo, monte, prado, oro, agua = (rampas[k] for k in ("cielo", "monte", "prado", "oro", "agua"))
        rgb = cielo.pintar(0.85 - 0.6 * ys / n + 0.04 * (ruido(semilla + 1, base=4, octavas=2) - 0.5), 0.6)
        lejos = 0.48 * n + 10 * E * (ruido(semilla + 2, base=4, octavas=3)[0] - 0.5) - 6 * E * np.sin(xs[0] / n * 5)
        m1 = ys > lejos[None, :]
        rgb = np.where(m1[..., None], monte.pintar(0.55 - 0.3 * (ys - lejos[None, :]) / n, 0.6), rgb)
        # el arbol aureo, a lo lejos: tronco fino y copa ancha de oro
        tx = 0.66 * n
        tronco = (np.abs(xs - tx) < 1.5 * E) & (ys > 0.2 * n) & (ys < 0.52 * n)
        copa = (((xs - tx) / (20 * E)) ** 2 + ((ys - 0.2 * n) / (9 * E)) ** 2) < 1
        rgb = np.where((tronco | copa)[..., None], oro.pintar(0.75 - 0.3 * (ys / n) + 0.1 * (xs < tx), 0.6), rgb)
        cerca = 0.68 * n + 6 * E * (ruido(semilla + 3, base=2, octavas=2)[0] - 0.5)
        m2 = ys > cerca[None, :]
        rgb = np.where(m2[..., None], prado.pintar(0.45 + 0.1 * (ruido(semilla + 4, base=8, octavas=2) - 0.5) - 0.2 * (ys - 0.7 * n) / n, 0.6), rgb)
        lago = ((((xs - 0.35 * n) / (30 * E)) ** 2 + ((ys - 0.8 * n) / (7 * E)) ** 2) < 1)
        rgb = np.where(lago[..., None], agua.pintar(0.55 + 0.25 * (np.sin(ys / E) > 0.6), 0.5), rgb)
        return rgb
    fondo, mesa, jarra, fruta, cera, llama = (rampas[k] for k in ("fondo", "mesa", "jarra", "fruta", "cera", "llama"))
    luzx, luzy = 0.74 * n, 0.36 * n
    alumbra = np.clip(1 - np.hypot(xs - luzx, ys - luzy) / (0.9 * n), 0, 1)
    rgb = fondo.pintar(0.15 + 0.4 * alumbra + 0.03 * (ruido(semilla + 1, base=8, octavas=2) - 0.5), 0.6)
    tabla = ys > 0.72 * n
    rgb = np.where(tabla[..., None], mesa.pintar(0.25 + 0.4 * alumbra - 0.1 * (ys > 0.76 * n), 0.6), rgb)
    jx = 0.3 * n
    perfil = 10 * E * np.sqrt(np.clip(1 - ((ys - 0.58 * n) / (13 * E)) ** 2, 0, 1)) + 3 * E * ((ys > 0.38 * n) & (ys < 0.46 * n))
    cuerpo = (np.abs(xs - jx) < perfil) & (ys > 0.36 * n) & (ys < 0.72 * n)
    rgb = np.where(cuerpo[..., None], jarra.pintar(0.3 + 0.5 * np.clip((xs - jx) / (10 * E) * 0.5 + 0.5, 0, 1) * alumbra * 1.6, 0.5), rgb)
    for (fx, fy, r) in ((0.52, 0.68, 6), (0.62, 0.69, 5.5), (0.57, 0.62, 5)):
        d = np.hypot(xs - fx * n, ys - fy * n)
        m = d < r * E
        rgb = np.where(m[..., None], fruta.pintar(0.3 + 0.55 * np.clip((xs - fx * n + r * E) / (2 * r * E), 0, 1), 0.5), rgb)
    vela = (np.abs(xs - luzx) < 3 * E) & (ys > 0.48 * n) & (ys < 0.72 * n)
    rgb = np.where(vela[..., None], cera.pintar(0.5 + 0.3 * (xs > luzx), 0.4), rgb)
    llam = (((xs - luzx) / (2.2 * E)) ** 2 + ((ys - 0.42 * n) / (5 * E)) ** 2) < 1
    rgb = np.where(llam[..., None], llama.pintar(0.95 - 0.4 * np.clip((ys - 0.38 * n) / (10 * E), 0, 1), 0.3), rgb)
    return rgb


def runica_base(semilla, n=N):
    """La cara de la piedra runica: piedra lisa gris con un marco tallado y los surcos de las runas en sombra."""
    xs, ys = _xy(n)
    v = 0.5 + 0.06 * (ruido(semilla + 1, base=4, octavas=3) - 0.5) + 0.04 * (ruido(semilla + 2, base=16, octavas=2) - 0.5)
    borde = np.minimum(np.minimum(xs, n - xs), np.minimum(ys, n - ys))
    v = np.where(np.abs(borde - 6 * E) < 0.8 * E, 0.25, v)
    v = np.where(np.abs(borde - 7 * E) < 0.5 * E, 0.66, v)
    return v


def runas(semilla, rampa, n=N):
    """Las runas que relucen (rgba; lo demas transparente): tres filas de tres runas de trazos rectos (palo y ramas)."""
    rng = np.random.default_rng(semilla)
    img = np.zeros((n, n, 4))

    def trazo(x0, y0, x1, y1):
        pasos = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(pasos + 1):
            t = k / pasos
            x, y = int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t)
            for a in range(E):
                for b in range(E):
                    if 0 <= x + a < n and 0 <= y + b < n:
                        img[y + b, x + a] = _c(rampa, 0.75 + 0.2 * rng.random())
    for fila in range(3):
        for col in range(3):
            x0 = (14 + col * 13) * E
            y0 = (13 + fila * 13) * E
            alto, ancho = 10 * E, 6 * E
            trazo(x0 + ancho / 2, y0, x0 + ancho / 2, y0 + alto)
            for _ in range(int(rng.integers(1, 4))):
                ya = y0 + rng.uniform(0, alto * 0.7)
                lado = rng.choice([-1, 1])
                trazo(x0 + ancho / 2, ya, x0 + ancho / 2 + lado * ancho / 2, ya + rng.choice([-1, 1]) * alto * 0.3)
    return img


def cortina(semilla, n=N):
    """Una cortina: pliegues verticales (claro el lomo, oscuro el fondo del pliegue) que se repiten de arriba abajo."""
    xs, ys = _xy(n)
    w = ruido(semilla + 1, base=4, octavas=2)
    fase = xs / (16 * E) + 0.3 * (w - 0.5)
    v = 0.5 + 0.22 * np.sin(2 * np.pi * fase) + 0.05 * (ruido(semilla + 2, base=16, octavas=2) - 0.5)
    v = np.where(np.sin(2 * np.pi * fase) < -0.92, v - 0.12, v)
    return v


def lena_lado(semilla, rampa_corteza, n=N):
    """La lena apilada vista de lado: tres troncos tumbados por bloque, con su corteza y la sombra entre ellos."""
    xs, ys = _xy(n)
    alto = n / 3
    fila = np.floor(ys / alto)
    f = (ys % alto) / alto
    v = 0.48 + 0.18 * np.sin(np.pi * f) - 0.1 + 0.08 * (ruido_estirado(semilla + 1, 2, 24, octavas=2) - 0.5)
    v += 0.04 * np.sin(fila * 2.1)
    v = np.where((f < 0.06) | (f > 0.94), 0.06, v)
    grietas = ruido_estirado(semilla + 2, 4, 32, octavas=2) > 0.78
    return rampa_corteza.pintar(np.where(grietas, v - 0.12, v), 0.6)


def lena_tapa(semilla, madera, corteza, n=N):
    """La lena vista de frente: los cortes de los troncos (anillos y su corteza) apretados, y los huecos negros."""
    rng = np.random.default_rng(semilla)
    xs, ys = _xy(n)
    rgb = np.zeros((n, n, 3)) + 8
    for fila in range(3):
        for col in range(3):
            cx = (col + 0.5) * n / 3 + (E * 3 if fila % 2 else 0) + rng.normal(0, E)
            cy = (fila + 0.5) * n / 3 + rng.normal(0, E)
            r = n / 6 - rng.uniform(0.5, 2) * E
            dx = (xs - cx + n / 2) % n - n / 2
            dy = ys - cy
            d = np.hypot(dx, dy)
            m = d < r
            anillos = 0.55 + 0.08 * np.sin(d / (1.6 * E) * 2 * np.pi) - 0.15 * (d / r) ** 4
            cor = d > r - 2 * E
            rgb = np.where((m & ~cor)[..., None], madera.pintar(anillos, 0.5), rgb)
            rgb = np.where((m & cor)[..., None], corteza.pintar(0.35 + 0.1 * (dx + dy < 0), 0.5), rgb)
    return rgb


def fardo_lado(semilla, n=N):
    """El fardo de paja de lado: pajas a lo largo y dos cuerdas que lo atan (oscuras, con su sombra)."""
    rng = np.random.default_rng(semilla)
    xs, ys = _xy(n)
    v = np.full((n, n), 0.45)
    for _ in range(900 * E):
        x, y = rng.uniform(0, n, 2)
        largo = rng.uniform(6, 14) * E
        tono = rng.uniform(0.35, 0.8)
        a = rng.normal(0, 0.08)
        for k in range(int(largo)):
            v[int(y + math.sin(a) * k) % n, int(x + k) % n] = tono
    cuerda = (np.abs(xs - n / 4) < 1.5 * E) | (np.abs(xs - 3 * n / 4) < 1.5 * E)
    return np.where(cuerda, 0.18 + 0.1 * ((ys // E) % 3 == 0), v)


def fardo_tapa(semilla, n=N):
    """El corte del fardo: puntas de paja (trazos cortos en todas direcciones)."""
    rng = np.random.default_rng(semilla)
    v = np.full((n, n), 0.3)
    for _ in range(1500 * E):
        x, y = rng.uniform(0, n, 2)
        a = rng.uniform(0, 2 * math.pi)
        for k in range(int(rng.uniform(1, 3) * E)):
            v[int(y + math.sin(a) * k) % n, int(x + math.cos(a) * k) % n] = rng.uniform(0.4, 0.85)
    return v


def osario(semilla, borde=None, n=N):
    """Una pared de osario: cuatro hileras de cinco calaveras (la cara: frente, cuencas, nariz y dientes) entre hileras de
    huesos tumbados; alguna calavera torcida o sin mandibula (de la variante)."""
    rng = np.random.default_rng(semilla)
    xs, ys = _xy(n)
    v = np.full((n, n), 0.08)
    alto = n / 4
    for fila in range(4):
        y0 = fila * alto
        # los huesos de debajo de cada hilera
        hueso = (ys > y0 + alto * 0.78) & (ys < y0 + alto * 0.96)
        v = np.where(hueso, 0.55 + 0.15 * np.sin((ys - y0 - alto * 0.78) / (alto * 0.18) * np.pi) - 0.1 * ((xs // (n / 5)) % 2), v)
        for col in range(5):
            cx = (col + 0.5) * n / 5 + (n / 10 if fila % 2 else 0)
            cy = y0 + alto * 0.4
            ladeo = rng.normal(0, 0.12)
            dx = (xs - cx + n / 2) % n - n / 2
            dy = ys - cy
            u = dx * math.cos(ladeo) + dy * math.sin(ladeo)
            w = -dx * math.sin(ladeo) + dy * math.cos(ladeo)
            craneo = (u / (n / 12)) ** 2 + (w / (alto * 0.36)) ** 2 < 1
            luz = 0.62 - 0.2 * (u + w) / (n / 6)
            v = np.where(craneo, luz, v)
            for s in (-1, 1):
                cuenca = ((u - s * n / 30) / (n / 48)) ** 2 + ((w + alto * 0.02) / (alto * 0.11)) ** 2 < 1
                v = np.where(craneo & cuenca, 0.06, v)
            nariz = (np.abs(u) < n / 120 + (w - alto * 0.1) * 0.15) & (w > alto * 0.08) & (w < alto * 0.18)
            v = np.where(craneo & nariz, 0.12, v)
            if rng.random() > 0.2:
                dientes = (w > alto * 0.24) & (w < alto * 0.33) & (np.abs(u) < n / 26)
                v = np.where(dientes, np.where((np.floor(u / (1.5 * E)) % 2) == 0, 0.7, 0.3), v)
    return v


def mosaico(semilla, rampas, n=N):
    """Un mosaico de teselas de 4 pixeles de diseno con su junta: un rombo en medio con su flor, el fondo y una greca en el
    borde (de bloque a bloque hace una reticula). `rampas`: fondo, dibujo, borde."""
    rng = np.random.default_rng(semilla)
    xs, ys = _xy(n)
    t = 4 * E
    cx, cy = np.floor(xs / t), np.floor(ys / t)
    k = n // t
    u, w = cx - (k - 1) / 2, cy - (k - 1) / 2
    d1 = np.abs(u) + np.abs(w)
    borde = np.minimum(np.minimum(cx, k - 1 - cx), np.minimum(cy, k - 1 - cy))
    cual = np.where(borde < 1, 2, np.where((d1 > 4) & (d1 < 6.5), 1, np.where(d1 < 2.5, 2, 0)))
    tono = 0.45 + 0.18 * rng.random((k, k))[cy.astype(int), cx.astype(int)]
    rgb = np.zeros((n, n, 3))
    for i, rp in enumerate(rampas):
        rgb = np.where((cual == i)[..., None], rp.pintar(tono, 0.3), rgb)
    junta = ((xs % t) < 1) | ((ys % t) < 1)
    return np.where(junta[..., None], rgb * 0.45, rgb)


def ajedrez(semilla, blanco, negro, n=N):
    """Suelo ajedrezado: cuatro losas de marmol por bloque, blanca y negra alternas, con su veta y la junta fina."""
    xs, ys = _xy(n)
    Lb = P.marmol(semilla, vetas=1, base=0.7)
    Ln = P.marmol(semilla + 1, vetas=1, base=0.55)
    cual = ((xs // (n / 2)) + (ys // (n / 2))) % 2 == 0
    rgb = np.where(cual[..., None], blanco.pintar(Lb.v, 0.4), negro.pintar(Ln.v, 0.4))
    junta = ((xs % (n / 2)) < 1) | ((ys % (n / 2)) < 1)
    return np.where(junta[..., None], rgb * 0.55, rgb)


def tejado_paja(semilla, borde=None, n=N):
    """Tejado de paja: hileras de haces de paja (de la comun: siguen de un bloque al otro) cuyas puntas cuelgan sobre la
    hilera de debajo, con su sombra."""
    comun = semilla if borde is None else borde
    rng = np.random.default_rng(semilla + 3)
    xs, ys = _xy(n)
    alto = 16 * E
    # cada hilera con su borde de abajo ondulado (los haces no acaban todos igual), de la comun
    ond = (ruido(comun + 2, base=8, octavas=2)[0] - 0.5) * 3 * E
    yy = (ys - ond[None, :]) % n
    f = (yy % alto) / alto
    v = 0.36 + 0.30 * f + 0.06 * (ruido_estirado(comun + 1, 32, 2, octavas=2) - 0.5)
    for _ in range(1400 * E):
        x, y = rng.uniform(0, n, 2)
        tono = rng.uniform(-0.14, 0.14)
        for k in range(int(rng.uniform(4, 12) * E)):
            yi = int(y + k) % n
            fi = ((yi - ond[int(x) % n]) % alto) / alto
            v[yi, int(x) % n] = 0.30 + 0.5 * fi + tono
    v = np.where(f > 0.9, v * 0.55, v)
    return v


# ------------------------------------------------------------------ los modelos de los adornos

LUZ_PLENA = {"block_light": 15, "sky_light": 15, "ambient_occlusion": False}


def _brilla(el):
    """Un elemento a plena luz (lo que reluce: liquidos, brasas)."""
    el["shade"] = False
    el["forge_data"] = dict(LUZ_PLENA)
    return el


def modelos(H):
    """Los adornos de la parte 8o: id -> dict(t: texturas —nombre: textura de `darkcraft:block/`—, els: elementos del
    modelo mirando al norte, cajas: la forma —cajas de 0 a 16—, opc: g mira a quien lo pone, p de pared, c cuelga del
    techo, f da fuego —llamas y chispas—, n sin choque; render: el tipo de dibujo si no es el normal). `H`: las ayudas de
    `bloques.py` (caja, vela, llama)."""
    c, vela, llama = H.caja, H.vela, H.llama
    M = {}

    def trono(piedra, marco, cojin):
        t = {"p": piedra, "m": marco, "c": cojin, "particle": piedra}
        els = [c((1, 0, 1), (15, 2, 15), "#p"), c((2, 2, 3), (14, 7, 13), "#p"), c((2.5, 7, 3.5), (13.5, 8.5, 11), "#c"),
               c((2, 7, 11), (14, 26, 14), "#p"), c((3, 8.5, 10.8), (13, 23, 11), "#c", caras=("north",)),
               c((1, 2, 3), (3, 12, 13), "#m"), c((13, 2, 3), (15, 12, 13), "#m"), c((1, 12, 2.5), (3, 13, 13), "#m"),
               c((13, 12, 2.5), (15, 13, 13), "#m"), c((1.5, 7, 11), (3.5, 29, 14.5), "#m"), c((12.5, 7, 11), (14.5, 29, 14.5), "#m"),
               c((1, 29, 11), (4, 31, 15), "#m"), c((12, 29, 11), (15, 31, 15), "#m"), c((4, 26, 11.5), (12, 28, 13.5), "#m"),
               c((6, 28, 11.5), (10, 30, 13.5), "#m"), c((7, 30, 12), (9, 32, 13), "#m")]
        return dict(t=t, els=els, cajas=[(1, 0, 1, 15, 8, 15), (2, 8, 11, 14, 16, 14.5)], opc="g")
    M["trono_piedra"] = trono("estatua_basalto", "hierro_forjado", "terciopelo_rojo")
    M["trono_oro"] = trono("oro_liso", "oro_labrado", "terciopelo_azul")

    def altar(piedra, losa, pano, cera):
        t = {"p": piedra, "l": losa, "pano": pano, "cera": cera, "mecha": "cera_negra", "llama": "llamita_natural",
             "particle": piedra}
        els = [c((1, 0, 3), (15, 2, 13), "#l"), c((2, 2, 4), (14, 11, 12), "#p"), c((0.5, 11, 2.5), (15.5, 13, 13.5), "#l"),
               c((5, 13, 2.5), (11, 13.2, 13.5), "#pano", caras=("up",)),
               c((5, 6, 2.3), (11, 13.2, 2.5), "#pano", caras=("north", "east", "west", "down"))]
        els += vela(2.5, 6.5, 6, 13, 2) + vela(11.5, 7, 5, 13, 2)
        return dict(t=t, els=els, cajas=[(0.5, 0, 2.5, 15.5, 13, 13.5)], opc="g")
    M["altar_piedra"] = altar("estatua_caliza", "sillar_gris", "terciopelo_rojo", "cera_blanca")
    M["altar_oro"] = altar("marmol_blanco", "oro_liso", "tapiz_dorado", "cera_blanca")

    # las armas en la pared: un escudo con dos espadas cruzadas
    t = {"escudo": "escudo_armas", "acero": "acero", "oro": "oro_liso", "cuero": "cuero", "particle": "escudo_armas"}
    els = [c((3, 3, 14.6), (13, 13, 16), "#escudo", uv=[0, 0, 16, 16])]
    for ang in (45, -45):
        r = {"origin": [8, 8, 13.8], "axis": "z", "angle": ang}
        els += [c((7.5, 4, 13.4), (8.5, 15.5, 14.2), "#acero", rot=r), c((5, 3, 13.2), (11, 4, 14.4), "#oro", rot=r),
                c((7.6, 0.8, 13.4), (8.4, 3, 14.2), "#cuero", rot=r), c((7.2, 0, 13.3), (8.8, 0.8, 14.3), "#oro", rot=r)]
    M["espadas_pared"] = dict(t=t, els=els, cajas=[(2, 2, 13, 14, 14, 16)], opc="p")

    t = {"escudo": "escudo_armas", "particle": "escudo_armas"}
    els = [c((3, 7, 14.5), (13, 15, 16), "#escudo"), c((4, 4, 14.5), (12, 7, 16), "#escudo"),
           c((5.5, 2, 14.5), (10.5, 4, 16), "#escudo"), c((7, 1, 14.5), (9, 2, 16), "#escudo")]
    M["escudo_pared"] = dict(t=t, els=els, cajas=[(3, 1, 14.5, 13, 15, 16)], opc="p")

    t = {"m": "madera_roble", "asta": "madera_negra", "acero": "acero", "cuero": "cuero", "oro": "oro_liso",
         "particle": "madera_roble"}
    els = [c((1, 0, 6), (3, 15, 9), "#m"), c((13, 0, 6), (15, 15, 9), "#m"), c((0.5, 0, 4), (3.5, 1, 11), "#m"),
           c((12.5, 0, 4), (15.5, 1, 11), "#m"), c((3, 3, 7), (13, 4, 8.5), "#m"), c((3, 12, 6.5), (13, 13.5, 8.5), "#m")]
    for x in (4.5, 7.5, 11.5):
        els += [c((x, 0.5, 7.2), (x + 0.8, 16, 8), "#asta"), c((x - 0.1, 16, 7.1), (x + 0.9, 19, 8.1), "#acero")]
    els += [c((9.5, 1, 6.6), (10.3, 11, 7.2), "#acero"), c((8.4, 11, 6.5), (11.4, 11.8, 7.3), "#oro"),
            c((9.5, 11.8, 6.6), (10.3, 14, 7.2), "#cuero")]
    M["armero"] = dict(t=t, els=els, cajas=[(0.5, 0, 4, 15.5, 16, 11)], opc="g")

    t = {"m": "madera_roble", "a": "acero", "cuero": "cuero", "oscuro": "cera_negra", "pluma": "terciopelo_rojo",
         "particle": "acero"}
    els = [c((4, 0, 4), (12, 1, 12), "#m"), c((5, 1, 6.5), (7.5, 12, 9.5), "#a"), c((8.5, 1, 6.5), (11, 12, 9.5), "#a"),
           c((4.5, 10, 6), (11.5, 13, 10), "#a"), c((4, 13, 5.5), (12, 22, 10.5), "#a"), c((7.5, 14, 5.2), (8.5, 21, 5.5), "#a"),
           c((2.5, 19, 5.5), (5, 22.5, 10.5), "#a"), c((11, 19, 5.5), (13.5, 22.5, 10.5), "#a"),
           c((2.8, 12, 6.5), (4.5, 19, 9.5), "#a"), c((11.5, 12, 6.5), (13.2, 19, 9.5), "#a"),
           c((2.6, 10.5, 6.5), (4.6, 12, 9.5), "#cuero"), c((11.4, 10.5, 6.5), (13.4, 12, 9.5), "#cuero"),
           c((6.5, 22, 6.5), (9.5, 23, 9.5), "#a"), c((5, 23, 5), (11, 30, 11), "#a"), c((6, 26, 4.9), (10, 26.8, 5), "#oscuro"),
           c((7.5, 29, 5.5), (8.5, 32, 10.5), "#pluma")]
    M["armadura"] = dict(t=t, els=els, cajas=[(4, 0, 4, 12, 16, 12)], opc="g")

    t = {"h": "hierro_forjado", "mango": "madera_roble", "particle": "hierro_forjado"}
    els = [c((3, 0, 4), (13, 3, 12), "#h"), c((4.5, 3, 5.5), (11.5, 5, 10.5), "#h"), c((5.5, 5, 6), (10.5, 9, 10), "#h"),
           c((1.5, 9, 4.5), (13.5, 13, 11.5), "#h"), c((13.5, 10, 6), (15.5, 12.5, 10), "#h"), c((15.5, 10.5, 7), (16, 12, 9), "#h"),
           c((0.5, 10, 5.5), (1.5, 13, 10.5), "#h"), c((4, 13, 8), (7, 15, 9.5), "#h"), c((6.5, 13.5, 8.4), (12, 14.3, 9.1), "#mango")]
    M["yunque"] = dict(t=t, els=els, cajas=[(1.5, 0, 4, 14.5, 13, 12)], opc="g")

    t = {"h": "hierro_forjado", "liq": "liquido_verde", "particle": "hierro_forjado"}
    els = [c((2, 1, 2), (14, 10, 3.5), "#h"), c((2, 1, 12.5), (14, 10, 14), "#h"), c((2, 1, 3.5), (3.5, 10, 12.5), "#h"),
           c((12.5, 1, 3.5), (14, 10, 12.5), "#h"), c((3, 0.5, 3), (13, 2, 13), "#h"),
           c((1.5, 10, 1.5), (14.5, 11, 3), "#h"), c((1.5, 10, 13), (14.5, 11, 14.5), "#h"), c((1.5, 10, 3), (3, 11, 13), "#h"),
           c((13, 10, 3), (14.5, 11, 13), "#h"), c((0.5, 8, 7), (1.5, 9, 9), "#h"), c((14.5, 8, 7), (15.5, 9, 9), "#h")]
    for (x, z) in ((3, 3), (11.5, 3), (3, 11.5), (11.5, 11.5)):
        els.append(c((x, 0, z), (x + 1.5, 0.5, z + 1.5), "#h"))
    els.append(_brilla(c((3.5, 8.5, 3.5), (12.5, 8.6, 12.5), "#liq", caras=("up",))))
    M["caldero"] = dict(t=t, els=els, cajas=[(1.5, 0, 1.5, 14.5, 11, 14.5)], opc="")

    t = {"m": "madera_negra", "vidrio": "vidrio_viejo", "rojo": "liquido_rojo", "azul": "liquido_azul", "verde": "liquido_verde",
         "hojas": "libro_hojas", "tapa": "libro_tapa", "piedra": "estatua_caliza", "particle": "madera_negra"}
    els = [c((0, 12, 1), (16, 14, 15), "#m"), c((1, 3, 2), (15, 4, 14), "#m")]
    for (x, z) in ((1, 2), (13, 2), (1, 12), (13, 12)):
        els.append(c((x, 0, z), (x + 2, 12, z + 2), "#m"))
    els += [c((2.5, 14.2, 4.5), (5.5, 16.5, 7.5), "#rojo"), c((2, 14, 4), (6, 18, 8), "#vidrio"),
            c((3.5, 18, 5.5), (4.5, 20, 6.5), "#vidrio"), c((8.3, 14.2, 3.3), (9.7, 17, 4.7), "#azul"),
            c((8, 14, 3), (10, 20, 5), "#vidrio"), c((9.8, 14, 7.8), (15.2, 14.3, 12.2), "#tapa"),
            c((10, 14.3, 8), (15, 14.8, 12), "#hojas"), c((3, 14, 9), (6, 16, 12), "#piedra"),
            c((4, 16, 10), (5, 18.5, 11), "#piedra"), c((2, 4, 3), (5, 7, 6), "#verde"), c((1.8, 4, 2.8), (5.2, 8, 6.2), "#vidrio")]
    M["mesa_alquimia"] = dict(t=t, els=els, cajas=[(0, 0, 1, 16, 14, 15)], opc="g", render="minecraft:translucent")

    t = {"vidrio": "vidrio_viejo", "rojo": "liquido_rojo", "azul": "liquido_azul", "verde": "liquido_verde",
         "corcho": "madera_roble", "particle": "vidrio_viejo"}
    els = []
    for (x, z, ancho, alto, liq) in ((3, 4, 4, 5, "#rojo"), (8.5, 3, 3, 8, "#azul"), (7, 9, 5, 4, "#verde")):
        els += [c((x + 0.3, 0.2, z + 0.3), (x + ancho - 0.3, alto * 0.65, z + ancho - 0.3), liq),
                c((x, 0, z), (x + ancho, alto, z + ancho), "#vidrio"),
                c((x + ancho / 2 - 0.6, alto, z + ancho / 2 - 0.6), (x + ancho / 2 + 0.6, alto + 2, z + ancho / 2 + 0.6), "#vidrio"),
                c((x + ancho / 2 - 0.7, alto + 2, z + ancho / 2 - 0.7), (x + ancho / 2 + 0.7, alto + 3, z + ancho / 2 + 0.7), "#corcho")]
    M["frascos"] = dict(t=t, els=els, cajas=[(3, 0, 3, 12, 11, 14)], opc="g", render="minecraft:translucent")

    t = {"s": "saco", "cuerda": "cuerda_lado", "particle": "saco"}
    els = [c((1, 0, 6), (8, 9, 13), "#s"), c((3, 9, 8), (6, 10.5, 11), "#s"), c((2.5, 9, 7.5), (6.5, 9.5, 11.5), "#s"),
           c((7, 0, 1.5), (15, 6, 8.5), "#s"), c((9, 0, 10), (14.5, 5, 15), "#s"), c((10.5, 5, 11.5), (13, 6, 13.5), "#s")]
    M["sacos"] = dict(t=t, els=els, cajas=[(1, 0, 1.5, 15, 9, 15)], opc="g")

    t = {"mim": "mimbre", "manzana": "manzana", "particle": "mimbre"}
    els = [c((2, 0, 2), (14, 1, 14), "#mim"), c((2, 1, 2), (14, 7, 3), "#mim"), c((2, 1, 13), (14, 7, 14), "#mim"),
           c((2, 1, 3), (3, 7, 13), "#mim"), c((13, 1, 3), (14, 7, 13), "#mim"),
           c((7.5, 7, 2.5), (8.5, 12, 3.5), "#mim"), c((7.5, 11, 3.5), (8.5, 12, 12.5), "#mim"), c((7.5, 7, 12.5), (8.5, 12, 13.5), "#mim"),
           c((3, 5, 3), (6, 8, 6), "#manzana"), c((6.5, 5.5, 4), (9.5, 8.5, 7), "#manzana"), c((9.5, 5, 8), (12.5, 8, 11), "#manzana"),
           c((4, 5.5, 8.5), (7, 8.5, 11.5), "#manzana")]
    M["cesta"] = dict(t=t, els=els, cajas=[(2, 0, 2, 14, 8, 14)], opc="g")

    t = {"piedra": "roca_gris", "lena": "corteza_roble", "testa": "tronco_roble_tapa", "brasas": "brasas_natural",
         "fuego": "fuego_natural_0", "particle": "roca_gris"}
    els = []
    for k in range(9):
        a = k * 2 * math.pi / 9
        x, z = 8 + 6 * math.cos(a), 8 + 6 * math.sin(a)
        els.append(c((round(x - 1.5, 2), 0, round(z - 1.5, 2)), (round(x + 1.5, 2), 2.5 + (k % 3) * 0.5, round(z + 1.5, 2)), "#piedra"))
    for ang in (45, -45, 0):
        e = c((2.5, 0.5, 6.8), (13.5, 3, 9.2), "#lena", rot={"origin": [8, 1.5, 8], "axis": "y", "angle": ang} if ang else None)
        e["faces"]["east"]["texture"] = "#testa"
        e["faces"]["west"]["texture"] = "#testa"
        els.append(e)
    els.append(_brilla(c((4.5, 0.2, 4.5), (11.5, 1.2, 11.5), "#brasas", caras=("up",))))
    els += llama(8, 1, 8, 10, 12, tex="#fuego")
    M["hoguera"] = dict(t=t, els=els, cajas=[(1, 0, 1, 15, 4, 15)], opc="f")

    t = {"p": "marmol_blanco", "agua": "agua_pila", "particle": "marmol_blanco"}
    els = [c((1, 0, 1), (15, 7, 2.5), "#p"), c((1, 0, 13.5), (15, 7, 15), "#p"), c((1, 0, 2.5), (2.5, 7, 13.5), "#p"),
           c((13.5, 0, 2.5), (15, 7, 13.5), "#p"), c((2.5, 0, 2.5), (13.5, 1, 13.5), "#p"),
           c((2.5, 6, 2.5), (13.5, 6.1, 13.5), "#agua", caras=("up",)), c((6.5, 1, 6.5), (9.5, 12, 9.5), "#p"),
           c((4.5, 12, 4.5), (11.5, 13.5, 11.5), "#p"), c((4.5, 13.5, 4.5), (11.5, 14.5, 5.5), "#p"),
           c((4.5, 13.5, 10.5), (11.5, 14.5, 11.5), "#p"), c((4.5, 13.5, 5.5), (5.5, 14.5, 10.5), "#p"),
           c((10.5, 13.5, 5.5), (11.5, 14.5, 10.5), "#p"), c((5.5, 13.6, 5.5), (10.5, 13.7, 10.5), "#agua", caras=("up",)),
           c((7.5, 14.5, 7.5), (8.5, 16, 8.5), "#p")]
    M["fuente"] = dict(t=t, els=els, cajas=[(1, 0, 1, 15, 7, 15), (6.5, 7, 6.5, 9.5, 14, 9.5)], opc="")

    t = {"p": "marmol_blanco", "agua": "agua_pila", "particle": "marmol_blanco"}
    els = [c((6, 0, 6), (10, 2, 10), "#p"), c((6.5, 2, 6.5), (9.5, 9, 9.5), "#p"), c((3, 9, 3), (13, 11.5, 13), "#p"),
           c((3, 11.5, 3), (13, 12.5, 4), "#p"), c((3, 11.5, 12), (13, 12.5, 13), "#p"), c((3, 11.5, 4), (4, 12.5, 12), "#p"),
           c((12, 11.5, 4), (13, 12.5, 12), "#p"), c((4, 11.6, 4), (12, 11.7, 12), "#agua", caras=("up",))]
    M["pila_agua"] = dict(t=t, els=els, cajas=[(3, 0, 3, 13, 12.5, 13)], opc="")

    t = {"m": "madera_negra", "b": "bronce_liso", "h": "hierro_forjado", "particle": "bronce_liso"}
    els = [c((1, 14, 7), (15, 16, 9), "#m"), c((6, 12, 7.5), (7, 14, 8.5), "#h"), c((9, 12, 7.5), (10, 14, 8.5), "#h"),
           c((5.5, 11, 5.5), (10.5, 12, 10.5), "#b"), c((5, 8, 5), (11, 11, 11), "#b"), c((4.5, 5, 4.5), (11.5, 8, 11.5), "#b"),
           c((4, 3.5, 4), (12, 5, 12), "#b"), c((3.5, 2.5, 3.5), (12.5, 3.5, 12.5), "#b"), c((7.5, 1, 7.5), (8.5, 3, 8.5), "#h")]
    M["campana"] = dict(t=t, els=els, cajas=[(3.5, 2.5, 3.5, 12.5, 16, 12.5)], opc="gc")

    t = {"m": "madera_caoba", "vidrio": "vidrio_viejo", "arena": "arena_palida", "particle": "madera_caoba"}
    els = [c((5, 0, 5), (11, 1, 11), "#m"), c((5, 9, 5), (11, 10, 11), "#m")]
    for (x, z) in ((5, 5), (10, 5), (5, 10), (10, 10)):
        els.append(c((x, 1, z), (x + 1, 9, z + 1), "#m"))
    els += [c((6.6, 1, 6.6), (9.4, 3, 9.4), "#arena"), c((6.9, 6.3, 6.9), (9.1, 8.3, 9.1), "#arena"),
            c((6.3, 1, 6.3), (9.7, 4.5, 9.7), "#vidrio"), c((7.2, 4.5, 7.2), (8.8, 5.5, 8.8), "#vidrio"),
            c((6.3, 5.5, 6.3), (9.7, 9, 9.7), "#vidrio")]
    M["reloj_arena"] = dict(t=t, els=els, cajas=[(5, 0, 5, 11, 10, 11)], opc="", render="minecraft:translucent")

    def cuadro(lienzo, marco):
        t = {"lienzo": lienzo, "marco": marco, "particle": marco}
        els = [c((1, 2, 15), (15, 3.5, 16), "#marco"), c((1, 12.5, 15), (15, 14, 16), "#marco"),
               c((1, 3.5, 15), (2.5, 12.5, 16), "#marco"), c((13.5, 3.5, 15), (15, 12.5, 16), "#marco"),
               c((2.5, 3.5, 15.4), (13.5, 12.5, 16), "#lienzo", caras=("north",), uv=[0, 0, 16, 16])]
        return dict(t=t, els=els, cajas=[(1, 2, 15, 15, 14, 16)], opc="p")
    M["cuadro_paisaje"] = cuadro("cuadro_paisaje", "oro_liso")
    M["cuadro_bodegon"] = cuadro("cuadro_bodegon", "madera_caoba")

    t = {"marco": "oro_liso", "espejo": "espejo", "particle": "oro_liso"}
    els = [c((3, 1, 15), (13, 15, 16), "#marco"), c((4, 2, 14.8), (12, 14, 15), "#espejo", caras=("north",), uv=[0, 0, 16, 16]),
           c((6, 15, 15), (10, 16, 16), "#marco"), c((7, 0, 15), (9, 1, 16), "#marco")]
    M["espejo"] = dict(t=t, els=els, cajas=[(3, 0, 14.8, 13, 16, 16)], opc="p")

    t = {"t": "terciopelo_rojo", "oro": "oro_liso", "particle": "terciopelo_rojo"}
    els = [c((2, 0, 2), (14, 3, 14), "#t"), c((2.5, 3, 2.5), (13.5, 3.5, 13.5), "#t")]
    for (x, z) in ((1.5, 1.5), (13.5, 1.5), (1.5, 13.5), (13.5, 13.5)):
        els.append(c((x, 0.5, z), (x + 1, 2.5, z + 1), "#oro"))
    M["cojin"] = dict(t=t, els=els, cajas=[(2, 0, 2, 14, 3.5, 14)], opc="")

    t = {"oro": "oro_liso", "lab": "oro_labrado", "particle": "oro_labrado"}
    els = [c((3, 0, 5), (13, 1, 11), "#oro"), c((3.5, 1, 5.5), (12.5, 6, 10.5), "#lab"), c((3, 6, 5), (13, 7, 11), "#oro"),
           c((4, 7, 6), (12, 8, 10), "#oro"), c((5, 8, 7), (11, 9, 9), "#oro"), c((7.5, 9, 7.5), (8.5, 13, 8.5), "#oro"),
           c((6.5, 11, 7.5), (9.5, 12, 8.5), "#oro")]
    M["relicario"] = dict(t=t, els=els, cajas=[(3, 0, 5, 13, 9, 11)], opc="g")

    t = {"oro": "oro_liso", "vino": "liquido_rojo", "particle": "oro_liso"}
    els = [c((5.5, 0, 5.5), (10.5, 1, 10.5), "#oro"), c((6.5, 1, 6.5), (9.5, 2, 9.5), "#oro"), c((7.3, 2, 7.3), (8.7, 5, 8.7), "#oro"),
           c((6.8, 3, 6.8), (9.2, 4, 9.2), "#oro"), c((6, 5, 6), (10, 6, 10), "#oro"), c((5.5, 6, 5.5), (10.5, 9, 6.5), "#oro"),
           c((5.5, 6, 9.5), (10.5, 9, 10.5), "#oro"), c((5.5, 6, 6.5), (6.5, 9, 9.5), "#oro"), c((9.5, 6, 6.5), (10.5, 9, 9.5), "#oro"),
           c((6.5, 8, 6.5), (9.5, 8.1, 9.5), "#vino", caras=("up",))]
    M["caliz"] = dict(t=t, els=els, cajas=[(5.5, 0, 5.5, 10.5, 9, 10.5)], opc="")

    t = {"b": "bronce_liso", "cadena": "cadena_oro", "brasas": "brasas_natural", "particle": "bronce_liso"}
    els = [c((7.6, 8.5, 7.6), (8.4, 16, 8.4), "#cadena"), c((6, 1, 6), (10, 2, 10), "#b"), c((5, 2, 5), (11, 6, 11), "#b"),
           c((5.5, 6, 5.5), (10.5, 7.5, 10.5), "#b"), c((7, 7.5, 7), (9, 8.5, 9), "#b"),
           _brilla(c((5.2, 3.5, 4.95), (6.2, 4.5, 5), "#brasas", caras=("north",))),
           _brilla(c((9.8, 3.5, 4.95), (10.8, 4.5, 5), "#brasas", caras=("north",)))]
    M["incensario"] = dict(t=t, els=els, cajas=[(5, 1, 5, 11, 16, 11)], opc="c")

    t = {"mon": "monedas", "particle": "monedas"}
    els = [c((2, 0, 2), (14, 2, 14), "#mon"), c((3.5, 2, 3.5), (12.5, 4, 12.5), "#mon"), c((5, 4, 5), (11, 6, 11), "#mon"),
           c((6.5, 6, 6.5), (9.5, 7, 9.5), "#mon"), c((0.5, 0, 12), (2.5, 0.4, 14), "#mon"), c((13, 0, 1), (15, 0.4, 3), "#mon")]
    M["monedas"] = dict(t=t, els=els, cajas=[(2, 0, 2, 14, 7, 14)], opc="")

    t = {"oro": "oro_liso", "particle": "oro_liso"}
    els = []
    for x in (1.5, 6, 10.5):
        els += [c((x, 0, 4), (x + 4, 1.6, 12), "#oro"), c((x + 0.4, 1.6, 4.4), (x + 3.6, 2.2, 11.6), "#oro")]
    for z in (4.5, 8.5):
        els += [c((3, 2.2, z), (13, 3.8, z + 3.5), "#oro"), c((3.4, 3.8, z + 0.4), (12.6, 4.4, z + 3.1), "#oro")]
    els += [c((6, 4.4, 4.5), (10, 6, 11.5), "#oro"), c((6.4, 6, 4.9), (9.6, 6.6, 11.1), "#oro")]
    M["lingotes"] = dict(t=t, els=els, cajas=[(1.5, 0, 4, 14.5, 6.6, 12)], opc="g")

    t = {"t": "terciopelo_azul", "oro": "oro_liso", "gema": "cristal_rojo", "particle": "oro_liso"}
    els = [c((3, 0, 3), (13, 3, 13), "#t"), c((4.5, 3, 4.5), (11.5, 5, 5.5), "#oro"), c((4.5, 3, 10.5), (11.5, 5, 11.5), "#oro"),
           c((4.5, 3, 5.5), (5.5, 5, 10.5), "#oro"), c((10.5, 3, 5.5), (11.5, 5, 10.5), "#oro")]
    for (x, z) in ((4.5, 4.5), (10.5, 4.5), (4.5, 10.5), (10.5, 10.5)):
        els.append(c((x, 5, z), (x + 1, 7, z + 1), "#oro"))
    for (a, b) in (((7.5, 5, 4.5), (8.5, 7.5, 5.5)), ((7.5, 5, 10.5), (8.5, 7.5, 11.5)), ((4.5, 5, 7.5), (5.5, 7.5, 8.5)),
                   ((10.5, 5, 7.5), (11.5, 7.5, 8.5))):
        els.append(c(a, b, "#oro"))
    els += [c((7.3, 3.5, 4.3), (8.7, 4.5, 4.5), "#gema", caras=("north",)), c((7.3, 3.5, 11.5), (8.7, 4.5, 11.7), "#gema", caras=("south",))]
    M["corona"] = dict(t=t, els=els, cajas=[(3, 0, 3, 13, 7.5, 13)], opc="")

    t = {"p": "roca_liquen", "particle": "roca_liquen"}
    els = [c((4, 0, 4), (12, 10, 12), "#p"), c((4.5, 10, 4.5), (11.5, 20, 11.5), "#p"), c((5, 20, 5.5), (11, 27, 11), "#p"),
           c((6, 27, 6.5), (10.5, 30, 10.5), "#p")]
    M["menhir"] = dict(t=t, els=els, cajas=[(4, 0, 4, 12, 16, 12)], opc="g")

    t = {"m": "madera_negra", "tabla": "madera_roble", "particle": "madera_roble"}
    r1 = {"origin": [8, 12, 8], "axis": "y", "angle": 22.5}
    r2 = {"origin": [8, 7, 8], "axis": "y", "angle": -22.5}
    els = [c((7, 0, 7), (9, 16, 9), "#m"), c((6.5, 16, 6.5), (9.5, 17, 9.5), "#m"),
           c((1, 11, 7.6), (13, 14, 8.4), "#tabla", rot=r1), c((13, 11.5, 7.6), (14.5, 13.5, 8.4), "#tabla", rot=r1),
           c((3, 6, 7.6), (15, 9, 8.4), "#tabla", rot=r2), c((1.5, 6.5, 7.6), (3, 8.5, 8.4), "#tabla", rot=r2)]
    M["poste_camino"] = dict(t=t, els=els, cajas=[(7, 0, 7, 9, 16, 9)], opc="g")

    t = {"h": "hierro_forjado", "vidrio": "vidrio_viejo", "llama": "llamita_natural", "particle": "hierro_forjado"}
    els = [c((5, 0, 5), (11, 2, 11), "#h"), c((6, 2, 6), (10, 3, 10), "#h"), c((7.3, 3, 7.3), (8.7, 25, 8.7), "#h"),
           c((5, 25, 5), (11, 26, 11), "#h"), c((5.5, 26, 5.5), (10.5, 30, 10.5), "#vidrio")]
    for (x, z) in ((5, 5), (10, 5), (5, 10), (10, 10)):
        els.append(c((x, 26, z), (x + 1, 30, z + 1), "#h"))
    els += [c((4.5, 30, 4.5), (11.5, 31, 11.5), "#h"), c((6, 31, 6), (10, 32, 10), "#h")]
    els += llama(8, 26.3, 8, 3, 3.5)
    M["farola"] = dict(t=t, els=els, cajas=[(5, 0, 5, 11, 16, 11)], opc="", render="minecraft:translucent")

    t = {"m": "madera_gris", "h": "hierro_forjado", "oscuro": "cera_negra", "particle": "madera_gris"}
    els = [c((0.5, 0, 6.5), (2.5, 16, 9.5), "#m"), c((13.5, 0, 6.5), (15.5, 16, 9.5), "#m"), c((2.5, 9, 7), (13.5, 11, 9), "#m"),
           c((2.5, 11.6, 7), (13.5, 13.6, 9), "#m"), c((7, 10.6, 6.9), (9, 12, 7), "#oscuro", caras=("north",)),
           c((3.8, 10.8, 6.9), (5, 11.8, 7), "#oscuro", caras=("north",)), c((11, 10.8, 6.9), (12.2, 11.8, 7), "#oscuro", caras=("north",)),
           c((0, 0, 5), (3, 1, 11), "#m"), c((13, 0, 5), (16, 1, 11), "#m"), c((12.5, 11, 6.8), (13.5, 12, 9.2), "#h")]
    M["picota"] = dict(t=t, els=els, cajas=[(0.5, 0, 6.5, 15.5, 16, 9.5)], opc="g")

    t = {"lado": "estatua_caliza", "cara": "muela", "m": "madera_roble", "particle": "estatua_caliza"}
    els = []
    for (a, b) in (((1, 0, 4), (15, 5, 12)), ((4, 0, 1), (12, 5, 15)), ((2, 0, 2.5), (14, 5, 13.5))):
        e = c(a, b, "#lado")
        e["faces"]["up"] = {"texture": "#cara"}
        els.append(e)
    els.append(c((7, 5, 7), (9, 7, 9), "#m"))
    M["rueda_molino"] = dict(t=t, els=els, cajas=[(1, 0, 1, 15, 5, 15)], opc="")

    t = {"h": "hierro_forjado", "m": "madera_negra", "particle": "hierro_forjado"}
    els = [c((7.25, 1, 7.25), (8.75, 15, 8.75), "#h"), c((6.5, 15, 7.5), (9.5, 16, 8.5), "#h"), c((6.5, 16, 7.5), (7.5, 17.5, 8.5), "#h"),
           c((8.5, 16, 7.5), (9.5, 17.5, 8.5), "#h"), c((7.5, 17.5, 7.5), (8.5, 18.5, 8.5), "#h"), c((3, 12, 7.5), (13, 13.2, 8.5), "#m"),
           c((5, 1, 7.25), (11, 2.5, 8.75), "#h"),
           c((8, 1.5, 7.25), (14, 3, 8.75), "#h", rot={"origin": [8, 2, 8], "axis": "z", "angle": 45}),
           c((2, 1.5, 7.25), (8, 3, 8.75), "#h", rot={"origin": [8, 2, 8], "axis": "z", "angle": -45}),
           c((12, 5.5, 7), (14, 8, 9), "#h"), c((2, 5.5, 7), (4, 8, 9), "#h")]
    M["ancla"] = dict(t=t, els=els, cajas=[(2, 0, 7, 14, 16, 9)], opc="g")

    t = {"pap": "pergamino", "m": "madera_roble", "particle": "pergamino"}
    els = [c((2, 0, 3), (14, 2.5, 5.5), "#pap"), c((1, 0.5, 3.6), (2, 2, 4.9), "#m"), c((14, 0.5, 3.6), (15, 2, 4.9), "#m"),
           c((3, 0, 7), (13, 2.5, 9.5), "#pap", rot={"origin": [8, 0, 8], "axis": "y", "angle": 22.5}),
           c((4, 2.5, 4), (12, 5, 6.5), "#pap"), c((5, 0, 10), (14, 0.2, 15), "#pap", caras=("up",))]
    M["pergaminos"] = dict(t=t, els=els, cajas=[(1, 0, 3, 15, 5, 15)], opc="g")

    t = {"tinta": "cera_negra", "pluma": "pluma", "pap": "pergamino", "particle": "pergamino"}
    els = [c((8, 0, 2), (15, 0.2, 9), "#pap", caras=("up",), rot={"origin": [11.5, 0, 5.5], "axis": "y", "angle": 22.5}),
           c((3, 0, 8), (7, 3, 12), "#tinta"), c((4, 3, 9), (6, 4, 11), "#tinta"),
           {"from": [5, 2, 7], "to": [5, 14, 13], "rotation": {"origin": [5, 2, 10], "axis": "z", "angle": -22.5},
            "faces": {"east": {"uv": [0, 0, 16, 16], "texture": "#pluma"}, "west": {"uv": [16, 0, 0, 16], "texture": "#pluma"}}}]
    M["tintero"] = dict(t=t, els=els, cajas=[(3, 0, 2, 15, 4, 13)], opc="g")

    t = {"m": "madera_caoba", "piel": "pelaje", "oscuro": "cera_negra", "asta": "hueso", "particle": "pelaje"}
    els = [c((4.5, 3, 15), (11.5, 13, 16), "#m"), c((6, 5, 12), (10, 10, 15), "#piel"), c((5.5, 7, 8), (10.5, 11.5, 12.5), "#piel"),
           c((6.5, 6, 4.5), (9.5, 9, 8), "#piel"), c((7, 7.5, 4.2), (9, 8.8, 4.5), "#oscuro", caras=("north",)),
           c((5.4, 9.5, 9), (5.5, 10.5, 10), "#oscuro", caras=("west",)), c((10.5, 9.5, 9), (10.6, 10.5, 10), "#oscuro", caras=("east",)),
           c((4, 10.5, 10), (5.5, 12, 11), "#piel"), c((10.5, 10.5, 10), (12, 12, 11), "#piel"),
           c((5.5, 11.5, 10.5), (6.5, 16, 11.5), "#asta", rot={"origin": [6, 11.5, 11], "axis": "z", "angle": 22.5}),
           c((9.5, 11.5, 10.5), (10.5, 16, 11.5), "#asta", rot={"origin": [10, 11.5, 11], "axis": "z", "angle": -22.5}),
           c((3, 14, 10.5), (4, 16.5, 11.5), "#asta"), c((12, 14, 10.5), (13, 16.5, 11.5), "#asta")]
    M["trofeo"] = dict(t=t, els=els, cajas=[(4, 3, 4, 12, 16, 16)], opc="p")

    t = {"hueso": "hueso", "cara": "calavera_cara", "cera": "cera_blanca", "mecha": "cera_negra", "llama": "llamita_natural",
         "particle": "hueso"}
    craneo = c((4.5, 1.5, 5), (11.5, 7.5, 11.5), "#hueso")
    craneo["faces"]["north"] = {"texture": "#cara"}
    els = [craneo, c((5.5, 0, 5.2), (10.5, 1.5, 9.5), "#hueso"), c((6, 7.5, 6.5), (10, 8, 10.5), "#cera")]
    els += vela(7, 7.5, 4, 7.5, 2)
    M["vela_calavera"] = dict(t=t, els=els, cajas=[(4.5, 0, 5, 11.5, 12, 11.5)], opc="g")

    t = {"acero": "acero", "oro": "oro_liso", "cuero": "cuero", "tierra": "tierra", "particle": "acero"}
    r = {"origin": [8, 0, 8], "axis": "x", "angle": 22.5}
    els = [c((5, 0, 5), (11, 0.5, 11), "#tierra", caras=("up", "north", "south", "east", "west")),
           c((7.5, 0, 7.6), (8.5, 12, 8.4), "#acero", rot=r), c((5, 12, 7.3), (11, 13, 8.7), "#oro", rot=r),
           c((7.6, 13, 7.6), (8.4, 16, 8.4), "#cuero", rot=r), c((7.2, 16, 7.2), (8.8, 17, 8.8), "#oro", rot=r)]
    M["espada_clavada"] = dict(t=t, els=els, cajas=[(6, 0, 6, 10, 14, 10)], opc="g")

    t = {"a": "acero", "oscuro": "cera_negra", "particle": "acero"}
    r = {"origin": [8, 0, 8], "axis": "z", "angle": 22.5}
    els = [c((4, 0, 4), (12, 6, 12), "#a", rot=r), c((4.5, 6, 4.5), (11.5, 7.5, 11.5), "#a", rot=r),
           c((4, 0, 3.5), (12, 5, 4), "#a", rot=r), c((5.5, 3, 3.4), (7.5, 3.8, 3.5), "#oscuro", caras=("north",), rot=r),
           c((8.5, 3, 3.4), (10.5, 3.8, 3.5), "#oscuro", caras=("north",), rot=r), c((7.5, 7.5, 5), (8.5, 9, 11), "#a", rot=r)]
    M["yelmo_suelo"] = dict(t=t, els=els, cajas=[(3.5, 0, 3.5, 12.5, 8, 12.5)], opc="g")

    t = {"madera": "madera_roble", "h": "hierro_forjado", "particle": "madera_roble"}
    els = [c((3, 0, 3), (9, 1, 13), "#madera"), c((9, 0, 3), (13, 1, 8), "#madera"), c((6.5, 1, 6.5), (9.5, 2, 9.5), "#h"),
           c((3, 0, 2.5), (13, 1.3, 3), "#h"), c((2.5, 0, 3), (3, 1.3, 13), "#h"), c((3, 0, 13), (9, 1.3, 13.5), "#h"),
           c((10, 0, 10), (14, 0.6, 11.5), "#madera", rot={"origin": [12, 0, 10.75], "axis": "y", "angle": 22.5}),
           c((11.5, 0, 12.5), (14.5, 0.6, 14), "#madera", rot={"origin": [13, 0, 13.25], "axis": "y", "angle": -45})]
    M["escudo_roto"] = dict(t=t, els=els, cajas=[(2.5, 0, 2.5, 13.5, 2, 13.5)], opc="g")

    t = {"m": "madera_negra", "acero": "acero", "tela": "tapiz_rojo", "particle": "madera_negra"}
    r = {"origin": [8, 0, 8], "axis": "x", "angle": -22.5}
    els = [c((7.5, 0, 7.5), (8.5, 28, 8.5), "#m", rot=r), c((7.2, 28, 7.2), (8.8, 31, 8.8), "#acero", rot=r),
           c((7.7, 31, 7.7), (8.3, 32, 8.3), "#acero", rot=r),
           {"from": [8.5, 21, 8], "to": [15, 27, 8], "rotation": dict(r),
            "faces": {"north": {"uv": [0, 2, 8, 10], "texture": "#tela"}, "south": {"uv": [8, 2, 0, 10], "texture": "#tela"}}}]
    M["lanza_clavada"] = dict(t=t, els=els, cajas=[(7, 0, 6, 9, 16, 10)], opc="g")

    t = {"m": "madera_roble", "pluma": "pluma", "particle": "madera_roble"}
    els = []
    for (x, z, eje, ang) in ((3, 4, "x", 22.5), (7, 9, "z", -22.5), (11, 5, "x", -22.5), (5, 12, "z", 22.5), (12, 11, "x", 22.5)):
        rr = {"origin": [x + 0.3, 0, z + 0.3], "axis": eje, "angle": ang}
        els += [c((x, 0, z), (x + 0.6, 9, z + 0.6), "#m", rot=rr),
                {"from": [x - 1, 6.5, z + 0.3], "to": [x + 1.6, 9.5, z + 0.3], "rotation": dict(rr),
                 "faces": {"north": {"uv": [2, 0, 14, 16], "texture": "#pluma"}, "south": {"uv": [14, 0, 2, 16], "texture": "#pluma"}}}]
    M["flechas_clavadas"] = dict(t=t, els=els, cajas=[(2, 0, 3, 14, 9, 14)], opc="gn")
    return M


def dobles(H):
    """Lo que ocupa dos bloques tumbado (forma $): id -> dict(t, pies: elementos del bloque de los pies, cabecera: los
    del de la cabecera —mirando al norte: la cabecera esta al norte de los pies—, caja: la forma de cada mitad)."""
    c = H.caja
    D = {}

    def cama(madera, manta):
        t = {"m": madera, "lino": "lino", "manta": manta, "particle": madera}
        pies = [c((0, 3, 0), (16, 6, 16), "#m"), c((1, 6, 0), (15, 9, 14), "#lino"), c((0.8, 6.5, 0), (15.2, 9.6, 14), "#manta"),
                c((0, 3, 14), (16, 11, 16), "#m"), c((0, 0, 14), (2, 13, 16), "#m"), c((14, 0, 14), (16, 13, 16), "#m"),
                c((0, 0, 0), (2, 3, 2), "#m"), c((14, 0, 0), (16, 3, 2), "#m")]
        cabecera = [c((0, 3, 0), (16, 6, 16), "#m"), c((1, 6, 2), (15, 9, 16), "#lino"), c((0.8, 6.5, 7.5), (15.2, 9.6, 16), "#manta"),
                    c((0.8, 9.6, 6.5), (15.2, 10.1, 8), "#lino"), c((2.5, 9, 2.5), (13.5, 11.5, 6), "#lino"),
                    c((0, 3, 0), (16, 18, 2), "#m"), c((0, 0, 0), (2, 20, 2), "#m"), c((14, 0, 0), (16, 20, 2), "#m"),
                    c((0, 0, 14), (2, 3, 16), "#m"), c((14, 0, 14), (16, 3, 16), "#m")]
        return dict(t=t, pies=pies, cabecera=cabecera, caja=(0, 0, 0, 16, 9, 16))
    D["cama_roble"] = cama("madera_roble", "terciopelo_rojo")
    D["cama_negra"] = cama("madera_negra", "terciopelo_azul")

    t = {"p": "estatua_caliza", "base": "sillar_gris", "particle": "estatua_caliza"}
    pies = [c((1, 0, 0), (15, 1.5, 15), "#base"), c((1.5, 1.5, 0), (14.5, 9, 14.5), "#p"), c((1, 9, 0), (15, 11, 15), "#p"),
            c((4.5, 11, 0), (11.5, 13, 9), "#p"), c((5.5, 11, 9), (7.5, 14, 12), "#p"), c((8.5, 11, 9), (10.5, 14, 12), "#p")]
    cabecera = [c((1, 0, 1), (15, 1.5, 16), "#base"), c((1.5, 1.5, 1.5), (14.5, 9, 16), "#p"), c((1, 9, 1), (15, 11, 16), "#p"),
                c((4, 11, 6.5), (12, 13.5, 16), "#p"), c((6.5, 13.5, 9), (9.5, 14.5, 12), "#p"), c((5.5, 11, 1.8), (10.5, 15, 6.5), "#p"),
                c((4.5, 11, 1.8), (11.5, 12, 6.5), "#p")]
    D["sarcofago"] = dict(t=t, pies=pies, cabecera=cabecera, caja=(1, 0, 0, 15, 11, 16))
    return D
