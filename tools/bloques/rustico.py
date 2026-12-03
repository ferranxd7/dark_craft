"""Las vallas, las puertas, las ventanas y los muebles de la Ciudad Portuaria rehecha (parte 11b; el formulario de 40 del
2-12-2026, respuestas 15, 16, 21-26: "puertas de madera gruesa con herrajes, con su arco de piedra, dobles en las grandes",
"ventanas pequenas emplomadas, grandes con parteluz y arco, contraventanas bien puestas", "chimeneas y velas derretidas,
libros, pergaminos y mapas, comida, vasijas y barriles, camas con dosel y tapices, armas y armaduras", "nada por el suelo: lo
normal apoyado en algun sitio", "muebles con modelos 3D nuevos", "vallas de troncos torcidos, con cuerdas, clavos y tablas
rotas", "las puertas de las iglesias de madera oscura tallada").

- **Las vallas de troncos** (forma `(` de `bloques.py`: una `FenceBlock` con sus modelos): el poste es un tronco torcido (cajas
  que se van moviendo al subir, con algun nudo y un munon de rama; tres variantes al azar) y cada lado, dos varas torcidas
  atadas con cuerda junto al poste; a veces una tabla clavada (con sus clavos) o una tabla rota que cuelga de un clavo.
- **Las puertas** (forma `)`: una `DoorBlock` con sus modelos): la hoja de tablas de pie de 3 de grueso y por fuera los herrajes
  en relieve (los pernios largos con su punta, los clavos, la cerradura y la aldaba de anilla), por dentro los travesanos y la
  tornapunta; la de la iglesia, de madera oscura tallada (paneles de pergamino plegado) con clavos en reticula y dos anillas.
- **Las ventanas** (adornos `%` que se encienden de noche, opcion v): la pequena emplomada con su marco de piedra, el alfeizar
  y el dintel; la misma con las contraventanas abiertas contra la pared; y la alta de dos bloques con parteluz y arco
  apuntado.
- **Los muebles** (adornos `%` y dobles `$`): la cama con dosel, la silla de respaldo alto, la mesa larga, el escritorio, el
  estante de pared, las velas derretidas, el candelabro de mesa, los libros, el mapa, la comida, la jarra con las copas, las
  vasijas, el barril tumbado en su burro y el soporte de armas.
"""
import math

import numpy as np

import pintor as P
from pintor import N, ruido

# ------------------------------------------------------------------------------------------------------------- las texturas
ROBLE = np.array([118.0, 84.0, 52.0])
NEGRA = np.array([58.0, 44.0, 36.0])
NOGAL = np.array([76.0, 52.0, 37.0])      # el nogal oscuro de las puertas de las iglesias
VERDE = np.array([52.0, 82.0, 58.0])


def tablas_puerta(sem, color, n=N, tablas=4):
    """Las tablas de pie de una puerta (rgb): cada tabla con su tono, la veta a lo largo (de arriba abajo), las juntas
    oscuras con el canto de luz, algun nudo y el gastado de abajo."""
    rng = np.random.default_rng(sem)
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    ancho = n / tablas
    i = np.floor(X / ancho).astype(int)
    dx = X - i * ancho
    tono = rng.uniform(0.86, 1.1, tablas + 1)[np.clip(i, 0, tablas)]
    veta = ruido(sem + 1, base=4, octavas=3, n=n)
    lineas = np.sin((X * 0.9 + 6 * ruido(sem + 2, base=2, octavas=2, n=n)) * 1.7) * 0.5 + 0.5
    luz = tono * (0.82 + 0.12 * veta + 0.1 * lineas)
    col = color[None, None, :] * luz[..., None]
    # los nudos
    for _ in range(3):
        cx, cy, r = rng.uniform(8, n - 8), rng.uniform(8, n - 8), rng.uniform(2.5, 4.5)
        d = np.hypot((X - cx) / 0.7, Y - cy)
        col = np.where((d < r)[..., None], col * (0.55 + 0.25 * (d / r))[..., None], col)
    # las juntas
    col = np.where((dx < 1.5)[..., None], col * 0.38, col)
    col = np.where(((dx >= 1.5) & (dx < 3))[..., None], col * 1.12, col)
    col = np.where((dx > ancho - 2)[..., None], col * 0.82, col)
    # lo gastado de abajo (oscuro)
    col = col * (1 - 0.18 * np.clip((Y - n * 0.85) / (n * 0.15), 0, 1))[..., None]
    col = col * (0.95 + 0.08 * rng.random((n, n)))[..., None]
    return np.clip(col, 0, 255)


def tallada(sem, color=None, n=N):
    """La madera oscura tallada de las puertas de las iglesias (rgb): dos paneles de pergamino plegado (las ondas de arriba
    abajo que se rizan en los extremos) metidos en su marco con la moldura, en relieve con la luz de arriba a la izquierda.
    De nogal oscuro y con el relieve marcado (parte 11i: en la build 125, con la madera negra y el relieve flojo, las puertas
    de las portadas se veian como agujeros negros a la sombra): lo hondo de los pliegues y de la moldura, mas oscuro."""
    color = NOGAL if color is None else color
    rng = np.random.default_rng(sem)
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    alto = np.zeros((n, n))
    hondo = np.zeros((n, n))
    marco = 12
    paneles = [(marco, marco, n / 2 - 5, n - marco), (n / 2 + 5, marco, n - marco, n - marco)]
    dentro = np.zeros((n, n), bool)
    for (x0, y0, x1, y1) in paneles:
        en = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
        dentro |= en
        u = (X - x0) / (x1 - x0)
        v = (Y - y0) / (y1 - y0)
        # los pliegues: cinco ondas de lado a lado; en los extremos se rizan
        pl = np.cos(u * 5 * 2 * math.pi) * 0.5 + 0.5
        borde = np.minimum(v, 1 - v)
        rizo = np.clip(1 - borde / 0.12, 0, 1)
        h = 0.55 + 0.45 * pl * (1 - rizo) + 0.3 * rizo * np.cos(u * 10 * 2 * math.pi + v * 6)
        alto = np.where(en, h * 2.2 - 2.4, alto)
        hondo = np.where(en, 1 - h, hondo)
        # la moldura del marco (un escalon hacia dentro)
        d = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
        alto = np.where(en & (d < 3), -2.6, alto)
        hondo = np.where(en & (d < 3), 0.8, hondo)
    # el marco: liso, con una moldura en medio
    mol = (~dentro) & (np.abs(X - n / 2) < 2.5) & (Y > marco) & (Y < n - marco)
    alto = np.where(mol, 0.8, alto)
    # la luz: de arriba a la izquierda (la derivada de la altura) y lo hondo, en sombra
    gx = np.roll(alto, -1, axis=1) - np.roll(alto, 1, axis=1)
    gy = np.roll(alto, -1, axis=0) - np.roll(alto, 1, axis=0)
    luz = 0.95 - 0.30 * np.clip(gx + gy, -2.5, 2.5) - 0.22 * hondo
    veta = ruido(sem + 1, base=6, octavas=3, n=n)
    col = color[None, None, :] * (luz * (0.88 + 0.2 * veta))[..., None]
    col = col * (0.94 + 0.1 * rng.random((n, n)))[..., None]
    return np.clip(col, 0, 255)


def corteza_torcida(sem, n=N):
    """La corteza de los troncos de las vallas (rgb): gris parda, surcos de arriba abajo que se tuercen, liquen."""
    rng = np.random.default_rng(sem)
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    giro = 10 * ruido(sem + 1, base=2, octavas=2, n=n)
    surco = np.sin((X + giro + 0.18 * Y) * 2 * math.pi / 11) * 0.5 + 0.5
    rugo = ruido(sem + 2, base=8, octavas=3, n=n)
    luz = 0.62 + 0.34 * surco ** 0.6 + 0.18 * rugo
    col = np.array([96.0, 82.0, 66.0])[None, None, :] * luz[..., None]
    liquen = (ruido(sem + 3, base=5, octavas=3, n=n) > 0.66) & (rng.random((n, n)) > 0.3)
    col = np.where(liquen[..., None], np.array([118.0, 128.0, 92.0]) * (0.8 + 0.3 * rugo)[..., None], col)
    return np.clip(col, 0, 255)


def mapa_viejo(sem, n=N):
    """Un mapa viejo (rgb): el pergamino amarillento con manchas y los bordes oscuros, una costa con sus entrantes, montes en
    tinta, un camino de puntos, la rosa de los vientos y una ciudad marcada en rojo."""
    rng = np.random.default_rng(sem)
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    base = np.array([214.0, 192.0, 146.0])
    mancha = ruido(sem + 1, base=4, octavas=3, n=n)
    borde = np.clip(np.minimum(np.minimum(X, n - X), np.minimum(Y, n - Y)) / 14, 0, 1)
    col = base[None, None, :] * (0.78 + 0.2 * mancha)[..., None] * (0.7 + 0.3 * borde)[..., None]
    tinta = np.array([70.0, 52.0, 36.0])
    # la costa: una linea que serpentea de arriba abajo (el mar a la derecha, rayado)
    costa = n * 0.62 + 14 * np.sin(Y / n * 7.0) + 8 * (ruido(sem + 2, base=3, octavas=2, n=n) - 0.5) * 2
    d = np.abs(X - costa)
    col = np.where((d < 1.2)[..., None], tinta, col)
    mar = (X > costa + 3) & ((np.floor(Y) % 6) < 1) & ((np.floor(X + Y * 0.3) % 9) < 5)
    col = np.where(mar[..., None], col * 0.8, col)
    # montes: pequenos triangulos de tinta
    for _ in range(9):
        cx, cy = rng.uniform(12, n * 0.5), rng.uniform(14, n - 14)
        h = rng.uniform(5, 9)
        tri = (Y > cy - h) & (Y < cy) & (np.abs(X - cx) < (Y - (cy - h)) * 0.7) & (np.abs(X - cx) > (Y - (cy - h)) * 0.7 - 1.3)
        col = np.where(tri[..., None], tinta, col)
    # el camino de puntos y la ciudad
    for t in np.linspace(0, 1, 26):
        px, py = n * 0.12 + t * n * 0.44, n * 0.8 - t * n * 0.42 + 6 * math.sin(t * 9)
        dd = np.hypot(X - px, Y - py)
        col = np.where((dd < 0.9)[..., None], tinta, col)
    dd = np.hypot(X - n * 0.56, Y - n * 0.38)
    col = np.where((dd < 3.2)[..., None], np.array([150.0, 30.0, 26.0]), col)
    # la rosa de los vientos
    cx, cy = n * 0.22, n * 0.22
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        largo = 12 if ang % 90 == 0 else 7
        for k in np.linspace(0, largo, 30):
            px, py = cx + math.cos(a) * k, cy + math.sin(a) * k
            col = np.where((np.hypot(X - px, Y - py) < 0.7)[..., None], tinta, col)
    col = col * (0.95 + 0.08 * rng.random((n, n)))[..., None]
    return np.clip(col, 0, 255)


def pan(sem, n=N):
    """La corteza del pan (rgb): dorada con las grietas del horno y la harina."""
    rng = np.random.default_rng(sem)
    r = ruido(sem + 1, base=6, octavas=3, n=n)
    col = np.array([186.0, 122.0, 58.0])[None, None, :] * (0.72 + 0.4 * r)[..., None]
    grieta = np.abs(ruido(sem + 2, base=3, octavas=2, n=n) - 0.5) < 0.025
    col = np.where(grieta[..., None], np.array([236.0, 214.0, 170.0]), col)
    harina = rng.random((n, n)) > 0.985
    col = np.where(harina[..., None], np.array([240.0, 232.0, 214.0]), col)
    return np.clip(col, 0, 255)


def queso(sem, n=N):
    """El queso curado (rgb): la pasta amarilla con sus ojos y la corteza mas oscura en los bordes."""
    rng = np.random.default_rng(sem)
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    r = ruido(sem + 1, base=5, octavas=2, n=n)
    col = np.array([226.0, 188.0, 92.0])[None, None, :] * (0.86 + 0.2 * r)[..., None]
    for _ in range(14):
        cx, cy, rr = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(1.5, 4)
        d = np.hypot(X - cx, Y - cy)
        col = np.where((d < rr)[..., None], col * 0.72, col)
    b = np.minimum(np.minimum(X, n - X), np.minimum(Y, n - Y)) < 7
    col = np.where(b[..., None], np.array([170.0, 116.0, 48.0]) * (0.85 + 0.2 * r)[..., None], col)
    return np.clip(col, 0, 255)


def icono_puerta(tablas, iglesia=False, n=N):
    """El dibujo de la puerta en el inventario (rgba): la puerta de frente (la mitad de ancha que de alta) con sus herrajes."""
    out = np.zeros((n, n, 4))
    w = n // 2
    x0 = (n - w) // 2
    t = tablas[::2, ::2]
    col = np.concatenate([t, t], axis=0)[:n, :w]
    out[:, x0:x0 + w, :3] = col
    out[:, x0:x0 + w, 3] = 255
    hierro = np.array([44.0, 42.0, 40.0])
    for y in (int(n * 0.18), int(n * 0.78)):
        out[y:y + 5, x0:x0 + int(w * 0.85), :3] = hierro
    if iglesia:
        for y in range(10, n - 6, 16):
            for x in range(x0 + 6, x0 + w - 4, 12):
                out[y:y + 3, x:x + 3, :3] = hierro
    out[int(n * 0.46):int(n * 0.56), x0 + int(w * 0.72):x0 + int(w * 0.84), :3] = np.array([92.0, 88.0, 80.0])
    out[:, x0:x0 + 2, :3] *= 0.6
    out[:, x0 + w - 2:x0 + w, :3] *= 0.6
    return np.clip(out, 0, 255)


def sueltas():
    """Las texturas de la parte 11b (y los dibujos de las puertas en el inventario)."""
    out = {"puerta_tablas_roble": tablas_puerta(1101, ROBLE), "puerta_tablas_negra": tablas_puerta(1102, NEGRA),
           "puerta_tablas_verde": tablas_puerta(1103, VERDE), "puerta_tallada": tallada(1104),
           "corteza_valla": corteza_torcida(1105), "mapa_viejo": mapa_viejo(1106), "pan": pan(1107), "queso": queso(1108)}
    for bid, tex, igl in PUERTAS:
        out["item/" + bid] = icono_puerta(out[tex], igl)
    out.update({"telarana_rincon": telarana_rincon(1109), "telarana_hilos": telarana_hilos(1110), "polvo": polvo(1111),
                "rueda_carro": rueda_carro(1112)})
    return out, {}


# ------------------------------------------------------------------------- lo abandonado: telaranas y polvo; y la rueda

def _linea(rgba, x0, y0, x1, y1, color, alfa, grueso=1.0):
    """Una linea fina (con su borde suave) en una imagen rgba."""
    n = rgba.shape[0]
    largo = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for i in range(largo + 1):
        f = i / largo
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                xi, yi = int(round(x)) + dx, int(round(y)) + dy
                if 0 <= xi < n and 0 <= yi < n:
                    d = math.hypot(xi - x, yi - y)
                    a = alfa * max(0.0, min(1.0, grueso + 0.5 - d))
                    if a > rgba[yi, xi, 3]:
                        rgba[yi, xi, :3] = color
                        rgba[yi, xi, 3] = a


def telarana_rincon(sem, n=N):
    """La telarana de un rincon (el triangulo de abajo a la izquierda de la textura): hilos que salen de la esquina de abajo
    a la izquierda hasta la diagonal y, cruzandolos, hilos que cuelgan un poco de uno a otro; alguno roto y con polvo."""
    rng = np.random.default_rng(sem)
    rgba = np.zeros((n, n, 4))
    ax, ay = 1.0, n - 2.0
    angs = np.sort(np.linspace(4, 86, 10) + rng.uniform(-3, 3, 10))
    puntos = []
    for a in angs:
        r = math.radians(a)
        # hasta la diagonal (x = y en pixeles: de (0,0) a (n,n))
        t = (ay - ax) / (math.cos(r) + math.sin(r))
        ex, ey = ax + t * math.cos(r), ay - t * math.sin(r)
        puntos.append((r, t))
        _linea(rgba, ax, ay, ex, ey, (226, 226, 220), 0.9, 0.7 if rng.uniform() < 0.7 else 1.0)
    # los hilos de travesia: a varias distancias, de un radial al siguiente, colgando un poco
    for d in (10, 17, 25, 34, 44, 55, 67, 80, 94, 108, 122, 136, 150):
        for (r0, t0), (r1, t1) in zip(puntos, puntos[1:]):
            if d > min(t0, t1) - 2 or rng.uniform() < 0.12:
                continue
            x0, y0 = ax + d * math.cos(r0), ay - d * math.sin(r0)
            x1, y1 = ax + d * math.cos(r1), ay - d * math.sin(r1)
            mx, my = (x0 + x1) / 2 + 0.8, (y0 + y1) / 2 + 1.5
            _linea(rgba, x0, y0, mx, my, (214, 214, 208), 0.75)
            _linea(rgba, mx, my, x1, y1, (214, 214, 208), 0.75)
    # el polvo en los hilos de cerca de la esquina
    for _ in range(40):
        rr = rng.uniform(4, 40)
        a = math.radians(rng.uniform(5, 85))
        x, y = int(ax + rr * math.cos(a)), int(ay - rr * math.sin(a))
        if 0 <= x < n and 0 <= y < n:
            rgba[y, x, :3] = (180, 176, 168)
            rgba[y, x, 3] = max(rgba[y, x, 3], 0.85)
    out = np.zeros((n, n, 4))
    out[..., :3] = rgba[..., :3]
    out[..., 3] = (rgba[..., 3] > 0.45) * 255
    return out


def telarana_hilos(sem, n=N):
    """Telaranas que cuelgan del techo: unos pocos hilos rotos que bajan ondulando, con grumos de polvo y alguna hebra
    cruzada arriba (rgba)."""
    rng = np.random.default_rng(sem)
    rgba = np.zeros((n, n, 4))
    for k in range(7):
        x0 = rng.uniform(10, n - 10)
        largo = rng.uniform(n * 0.35, n * 0.95)
        fase = rng.uniform(0, 6.28)
        pts = []
        for i in range(0, int(largo), 4):
            pts.append((x0 + 4 * math.sin(i / 18 + fase) + i * rng.uniform(-0.02, 0.02), i))
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            _linea(rgba, xa, ya, xb, yb, (222, 222, 216), 0.85)
        xe, ye = pts[-1]
        for _ in range(3):
            xi, yi = int(xe + rng.uniform(-1.5, 1.5)), int(ye + rng.uniform(-1, 1.5))
            if 0 <= xi < n and 0 <= yi < n:
                rgba[yi, xi, :3] = (176, 172, 164)
                rgba[yi, xi, 3] = 1
    for _ in range(4):
        xa, xb = rng.uniform(0, n), rng.uniform(0, n)
        _linea(rgba, xa, rng.uniform(0, 12), xb, rng.uniform(4, 30), (218, 218, 212), 0.8)
    out = np.zeros((n, n, 4))
    out[..., :3] = rgba[..., :3]
    out[..., 3] = (rgba[..., 3] > 0.45) * 255
    return out


def polvo(sem, n=N):
    """El polvo del suelo de las casas abandonadas (translucido): un velo gris a manchas, mas espeso en unos sitios, con
    pelusas y motas (rgba, con su alfa de verdad)."""
    rng = np.random.default_rng(sem)
    a = ruido(sem, base=6, octavas=4, n=n)
    b = ruido(sem + 1, base=24, octavas=2, n=n)
    alfa = np.clip((a - 0.35) * 0.9 + 0.12 * (b - 0.5), 0, 0.42)
    rgb = np.array([150.0, 144.0, 134.0])[None, None, :] * (0.9 + 0.2 * b[..., None])
    out = np.zeros((n, n, 4))
    out[..., :3] = rgb
    out[..., 3] = alfa * 255
    # pelusas y motas
    for _ in range(26):
        x, y = rng.integers(0, n), rng.integers(0, n)
        out[y, x, :3] = (104, 98, 90) if rng.uniform() < 0.5 else (176, 170, 160)
        out[y, x, 3] = 210
    return out


def rueda_carro(sem, n=N):
    """La rueda de un carro (rgba): la llanta de hierro, las pinas de madera, seis radios y el cubo."""
    rng = np.random.default_rng(sem)
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    c = n / 2
    r = np.hypot(xx - c, yy - c)
    ang = np.arctan2(yy - c, xx - c)
    madera = np.array([104.0, 76.0, 48.0]) * (0.8 + 0.3 * ruido(sem, base=24, octavas=2, n=n))[..., None]
    hierro = np.array([58.0, 58.0, 62.0]) * (0.85 + 0.25 * ruido(sem + 1, base=32, octavas=2, n=n))[..., None]
    out = np.zeros((n, n, 4))
    llanta = (r > 58) & (r <= 63)
    pinas = (r > 48) & (r <= 58)
    cubo = r <= 12
    radio = np.zeros((n, n), bool)
    for k in range(6):
        a = k * math.pi / 3 + 0.1
        d = np.abs(np.sin(ang - a)) * r
        radio |= (d < 3.2) & (np.cos(ang - a) > 0) & (r > 10) & (r <= 50)
    rgb = np.where(llanta[..., None], hierro, madera)
    rgb = np.where((pinas & (np.abs(np.sin(ang * 3)) < 0.05))[..., None], madera * 0.5, rgb)   # las juntas de las pinas
    rgb = np.where(cubo[..., None], madera * 0.8, rgb)
    rgb = np.where((cubo & (r < 4))[..., None], hierro * 0.7, rgb)
    # luz de arriba a la izquierda en la llanta y las pinas
    luz = np.clip(-np.cos(ang + math.pi / 4), -1, 1)
    rgb = rgb * (1 + 0.12 * luz[..., None] * (llanta | pinas)[..., None])
    vis = llanta | pinas | cubo | radio
    out[..., :3] = np.clip(rgb, 0, 255)
    out[..., 3] = vis * 255
    return out


# las puertas de la parte 11b: (id, la textura de la hoja, si es de iglesia)
PUERTAS = (("puerta_herrada", "puerta_tablas_roble", False), ("puerta_herrada_negra", "puerta_tablas_negra", False),
           ("puerta_herrada_verde", "puerta_tablas_verde", False), ("puerta_iglesia", "puerta_tallada", True))
# las vallas de troncos: (id, la corteza, la testa, la tabla)
VALLAS = (("valla_troncos", "corteza_valla", "tronco_roble_tapa", "madera_gris"),
          ("valla_troncos_muerta", "corteza_muerto", "tronco_muerto_tapa", "madera_podrida"))


# --------------------------------------------------------------------------------------------------------------- las vallas
def _e(a, b, tex, rot=None, caras=None, uv=None):
    caras = caras or ("north", "south", "east", "west", "up", "down")
    e = {"from": [round(x, 3) for x in a], "to": [round(x, 3) for x in b], "faces": {}}
    for c in caras:
        f = {"texture": tex}
        if uv is not None:
            f["uv"] = list(uv)
        e["faces"][c] = f
    if rot:
        e["rotation"] = rot
    return e


def poste_torcido(sem, alto=16.0, grueso=4.6):
    """Un tronco torcido de pie: tramos de 2 a 4 de alto que se van moviendo (cada uno algo mas fino o mas gordo), un nudo,
    un munon de rama y la testa arriba (algo inclinada)."""
    rng = np.random.default_rng(sem)
    els = []
    y = 0.0
    cx, cz = 8.0 + rng.uniform(-0.4, 0.4), 8.0 + rng.uniform(-0.4, 0.4)
    while y < alto - 0.01:
        h = min(alto - y, rng.uniform(2.0, 4.0))
        g = grueso * rng.uniform(0.9, 1.08)
        els.append(_e((cx - g / 2, y, cz - g / 2), (cx + g / 2, y + h, cz + g / 2), "#corteza",
                      caras=("north", "south", "east", "west")))
        y += h
        cx += rng.uniform(-0.6, 0.6)
        cz += rng.uniform(-0.6, 0.6)
        cx, cz = min(max(cx, 6.8), 9.2), min(max(cz, 6.8), 9.2)
    # la testa (arriba) y abajo
    g = grueso * 0.96
    els.append(_e((cx - g / 2, alto - 0.6, cz - g / 2), (cx + g / 2, alto + 0.4, cz + g / 2), "#tapa",
                  rot={"origin": [cx, alto, cz], "axis": "x", "angle": 22.5 if rng.random() < 0.5 else -22.5}))
    els.append(_e((7.6 - grueso / 2, 0, 7.6 - grueso / 2), (8.4 + grueso / 2, 0.01, 8.4 + grueso / 2), "#corteza",
                  caras=("down",)))
    # un nudo y un munon de rama
    yk = rng.uniform(4, 11)
    lado = rng.integers(4)
    dx, dz = ((1, 0), (-1, 0), (0, 1), (0, -1))[lado]
    px, pz = 8 + dx * (grueso / 2), 8 + dz * (grueso / 2)
    els.append(_e((px - 0.8 - abs(dz) * 0.4, yk, pz - 0.8 - abs(dx) * 0.4),
                  (px + 0.8 + abs(dz) * 0.4, yk + 1.6, pz + 0.8 + abs(dx) * 0.4), "#corteza"))
    ym = rng.uniform(9, 13)
    lado2 = (lado + 2) % 4
    dx, dz = ((1, 0), (-1, 0), (0, 1), (0, -1))[lado2]
    px, pz = 8 + dx * (grueso / 2 + 1.2), 8 + dz * (grueso / 2 + 1.2)
    els.append(_e((px - 1.1, ym, pz - 1.1), (px + 1.1, ym + 1.8, pz + 1.1), "#corteza",
                  rot={"origin": [px, ym, pz], "axis": "x" if dz else "z", "angle": 22.5 * (1 if dx + dz > 0 else -1)}))
    els.append(_e((px - 1.1, ym + 1.8, pz - 1.1), (px + 1.1, ym + 1.81, pz + 1.1), "#tapa", caras=("up",),
                  rot={"origin": [px, ym, pz], "axis": "x" if dz else "z", "angle": 22.5 * (1 if dx + dz > 0 else -1)}))
    return els


def vara(sem, y, z0=0.0, z1=7.0, g=2.2):
    """Una vara torcida de lado (a lo largo de z, del borde del bloque al poste): tramos que suben y bajan un poco."""
    rng = np.random.default_rng(sem)
    els = []
    z = z0
    x = 8.0 + rng.uniform(-0.5, 0.5)
    yy = y
    while z < z1 - 0.01:
        lz = min(z1 - z, rng.uniform(1.8, 3.0))
        gg = g * rng.uniform(0.85, 1.1)
        els.append(_e((x - gg / 2, yy - gg / 2, z), (x + gg / 2, yy + gg / 2, z + lz), "#corteza",
                      caras=("east", "west", "up", "down")))
        z += lz
        yy += rng.uniform(-0.4, 0.4)
        yy = min(max(yy, y - 0.6), y + 0.6)
        x += rng.uniform(-0.35, 0.35)
    return els


def atadura(y, z, g=2.2):
    """La cuerda atada a una vara junto al poste: tres vueltas."""
    els = []
    for k in range(3):
        zz = z + k * 0.75
        els.append(_e((8 - g / 2 - 0.4, y - g / 2 - 0.4, zz), (8 + g / 2 + 0.4, y + g / 2 + 0.4, zz + 0.55), "#cuerda"))
    return els


def tabla(z0, z1, y0, y1, x0=9.6, x1=10.4, rot=None):
    return [_e((x0, y0, z0), (x1, y1, z1), "#tabla", rot=rot)]


def clavo(x, y, z):
    return [_e((x, y - 0.35, z - 0.35), (x + 0.6, y + 0.35, z + 0.35), "#clavo")]


def lados_valla():
    """Los tres lados de la valla de troncos (mirando al norte: del borde z = 0 al poste): dos varas atadas; dos varas y una
    tabla clavada; una vara y una tabla rota que cuelga de un clavo."""
    L = []
    a = vara(11, 5.5) + vara(12, 12.0) + atadura(5.5, 4.6) + atadura(12.0, 4.6)
    L.append(a)
    b = vara(13, 5.5) + vara(14, 12.0) + atadura(12.0, 4.6) + tabla(0.2, 6.2, 7.0, 10.6) \
        + clavo(10.4, 8.8, 1.6) + clavo(10.4, 8.8, 4.8)
    L.append(b)
    c = vara(15, 12.0) + atadura(12.0, 4.6) + tabla(0.6, 6.0, 4.0, 7.6, rot={"origin": [10, 7.6, 5.4], "axis": "x",
                                                                              "angle": -22.5}) \
        + clavo(10.4, 6.9, 5.2) + vara(16, 4.2, 0.0, 2.4)
    L.append(c)
    return L


def modelos_valla():
    """{sufijo: elementos}: los tres postes (`_poste_0..2`), los tres lados (`_lado_0..2`) y el del inventario."""
    out = {}
    for k in range(3):
        out[f"_poste_{k}"] = poste_torcido(100 + k)
    for k, els in enumerate(lados_valla()):
        out[f"_lado_{k}"] = els
    inv = poste_torcido(100)
    for els in (lados_valla()[0],):
        for e in els:
            e2 = {**e, "from": list(e["from"]), "to": list(e["to"])}
            inv.append(e2)
        for e in els:
            e3 = {**e, "from": [e["from"][0], e["from"][1], 16 - e["to"][2]], "to": [e["to"][0], e["to"][1], 16 - e["from"][2]]}
            if "rotation" in e3:
                r = dict(e3["rotation"])
                r["origin"] = [r["origin"][0], r["origin"][1], 16 - r["origin"][2]]
                r["angle"] = -r["angle"] if r["axis"] == "x" else r["angle"]
                e3["rotation"] = r
            inv.append(e3)
    out["_inventario"] = inv
    return out


# --------------------------------------------------------------------------------------------------------------- las puertas
def _espejo_z(els):
    """Los elementos con z al reves (z -> 16 - z): para la puerta con la bisagra al otro lado."""
    out = []
    for e in els:
        e2 = dict(e)
        e2["from"] = [e["from"][0], e["from"][1], 16 - e["to"][2]]
        e2["to"] = [e["to"][0], e["to"][1], 16 - e["from"][2]]
        if "rotation" in e:
            r = dict(e["rotation"])
            r["origin"] = [r["origin"][0], r["origin"][1], 16 - r["origin"][2]]
            if r["axis"] in ("x", "y"):
                r["angle"] = -r["angle"]
            e2["rotation"] = r
        out.append(e2)
    return out


def hoja_puerta(mitad, iglesia=False):
    """La mitad de una puerta cerrada con la bisagra a la izquierda (z = 0) y la cara de fuera al oeste (x = 0): la hoja de
    tablas (x de 0 a 3) y lo de encima. `mitad`: "abajo" o "arriba" (de y 0 a 16 cada una; la puerta mide 32)."""
    hoja = "#tallada" if iglesia else "#tablas"
    els = [_e((0, 0, 0), (3, 16, 16), hoja, caras=("west", "east")),
           _e((0, 0, 0), (3, 16, 16), "#canto", caras=("north", "south", "up", "down"))]
    hierro = "#hierro"
    abajo = mitad == "abajo"
    # los pernios: bandas de hierro de la bisagra (z = 0) hasta cerca del otro canto, con la punta en flor de lis y clavos
    ys = (3.0,) if abajo else (12.0,)
    for y in ys:
        els.append(_e((-0.6, y, 0), (0, y + 1.4, 12.5), hierro))
        els.append(_e((-0.6, y - 0.7, 12.5), (0, y + 2.1, 13.6), hierro))
        els.append(_e((-0.6, y + 0.1, 13.6), (0, y + 1.3, 14.6), hierro))
        for z in (2.0, 5.0, 8.0, 11.0):
            els.append(_e((-1.1, y + 0.35, z - 0.35), (-0.6, y + 1.05, z + 0.35), hierro))
        # el gozne (el cilindro de la bisagra, por fuera del canto)
        els.append(_e((-0.9, y - 0.4, -0.7), (0.6, y + 1.8, 0.8), hierro))
    if iglesia:
        # los clavos en reticula (cada 4) y la anilla grande en la de arriba
        for y in np.arange(2.0, 16.0, 4.0):
            for z in np.arange(3.0, 16.0, 4.0):
                if abs(y - (3.0 if abajo else 12.0)) < 2:
                    continue
                els.append(_e((-0.8, y - 0.45, z - 0.45), (0, y + 0.45, z + 0.45), hierro))
    if not abajo:
        # la aldaba: la placa, el pasador y la anilla (en el lado de la cerradura, a la altura del pecho)
        els.append(_e((-0.5, 1.5, 11.8), (0, 4.5, 14.0), hierro))
        els.append(_e((-1.2, 3.4, 12.6), (-0.5, 4.0, 13.2), hierro))
        els += [_e((-1.6, 0.0, 12.15), (-1.0, 3.6, 12.75), hierro), _e((-1.6, 0.0, 13.05), (-1.0, 3.6, 13.65), hierro),
                _e((-1.6, -0.6, 12.15), (-1.0, 0.0, 13.65), hierro)]
    else:
        # la cerradura: la placa con el ojo y el tirador
        els.append(_e((-0.5, 13.0, 12.0), (0, 15.6, 14.2), hierro))
        els.append(_e((-0.52, 13.6, 12.9), (-0.4, 14.6, 13.3), "#ojo", caras=("west",)))
    # por dentro: los travesanos y la tornapunta (una tabla en diagonal de un travesano al otro, de la bisagra abajo al canto
    # de arriba)
    if not iglesia:
        y_t = 2.0 if abajo else 11.0
        els.append(_e((3, y_t, 0.5), (4.2, y_t + 2.6, 15.5), "#tablas_dentro"))
        if abajo:
            # de la de abajo (en la bisagra) a la de en medio (en el canto): a 45 grados
            els.append(_e((3, 9.4, -1.3), (4.0, 11.2, 14.7), "#tablas_dentro",
                          rot={"origin": [3.5, 10.3, 6.7], "axis": "x", "angle": -45}))
        else:
            # el travesano de en medio (abajo del todo de la mitad de arriba) y la tornapunta hasta el de arriba
            els.append(_e((3, 0, 0.5), (4.2, 2.6, 15.5), "#tablas_dentro"))
            els.append(_e((3, 5.9, -0.75), (4.0, 7.7, 11.15), "#tablas_dentro",
                          rot={"origin": [3.5, 6.8, 5.2], "axis": "x", "angle": -45}))
    return els


def modelos_puerta(iglesia=False):
    """{sufijo: elementos} de las ocho mitades de la puerta (como las del juego, `door_bottom_left` y las demas: la hoja de
    x 0 a 3; la izquierda cerrada tiene la bisagra en z = 0, la derecha y la izquierda abierta en z = 16, la derecha abierta
    en z = 0; la cara de fuera siempre al oeste)."""
    out = {}
    for mitad in ("abajo", "arriba"):
        izq = hoja_puerta(mitad, iglesia)
        der = _espejo_z(izq)
        out[f"_{mitad}_izq"] = izq
        out[f"_{mitad}_der"] = der
        out[f"_{mitad}_izq_abierta"] = der
        out[f"_{mitad}_der_abierta"] = izq
    return out


# --------------------------------------------------------------------------------------------------------------- las ventanas
def modelos(H):
    """Las ventanas y los muebles de la parte 11b, como los de `adornos.modelos`: id -> dict(t, els, cajas, opc, render)
    (mirando al norte: la cara de fuera de la pared al norte, z = 0; lo de pared, contra la pared del sur)."""
    c = H.caja
    vela = H.vela
    M = {}

    # --- la ventana pequena emplomada: el hueco con su derrame (la piedra que entra en la pared), el vidrio metido en
    # medio de la pared, el alfeizar que sale y el dintel
    def ventana_peq(piedra, postigos=None):
        t = {"vidrio": "ventana_vidrio", "p": piedra, "particle": piedra}
        els = [{"from": [3, 3, 7], "to": [13, 13, 7], "shade": True,
                "faces": {"north": {"uv": [3, 3, 13, 13], "texture": "#vidrio"},
                          "south": {"uv": [3, 3, 13, 13], "texture": "#vidrio"}}},
               # el marco de piedra (de la cara de fuera hasta el vidrio) y la pared de dentro alrededor del hueco
               c((0, 0, 0), (3, 16, 16), "#p"), c((13, 0, 0), (16, 16, 16), "#p"),
               c((3, 0, 0), (13, 3, 16), "#p"), c((3, 13, 0), (13, 16, 16), "#p"),
               # el derrame en bisel: dos cuñas a los lados y arriba (de fuera hacia el vidrio se estrecha)
               c((3, 3, 0), (4, 13, 5), "#p"), c((12, 3, 0), (13, 13, 5), "#p"), c((4, 12, 0), (12, 13, 5), "#p"),
               # el alfeizar: sale por fuera con su goteron
               c((1.5, 1.5, -2.5), (14.5, 3, 0.01), "#p"), c((1.5, 0.8, -2.5), (14.5, 1.5, -1.6), "#p"),
               # el dintel en relieve
               c((1, 13.5, -0.8), (15, 15.5, 0.01), "#p"),
               # el plomo de en medio (una cruz de hierro)
               c((7.6, 3, 6.6), (8.4, 13, 7.4), "#h"), c((3, 7.6, 6.6), (13, 8.4, 7.4), "#h")]
        t["h"] = "hierro_forjado"
        cajas = [(0, 0, 0, 16, 16, 16)]
        if postigos:
            t["pos"] = postigos
            t["bis"] = "hierro_forjado"
            for s in (-1, 1):
                x0, x1 = (-7.0, 0.2) if s < 0 else (15.8, 23.0)
                els += [c((x0, 2.6, -1.2), (x1, 13.4, -0.2), "#pos"),
                        c((x0 + 0.6, 4, -1.5), (x1 - 0.6, 5.2, -1.2), "#bis"),
                        c((x0 + 0.6, 10.8, -1.5), (x1 - 0.6, 12.0, -1.2), "#bis")]
                # las tablas del postigo (una ranura en medio) y el pasador que lo sujeta a la pared
                xm = (x0 + x1) / 2
                els.append(c((xm - 0.2, 2.6, -1.25), (xm + 0.2, 13.4, -1.2), "#bis", caras=("north",)))
                px = x0 + 0.6 if s < 0 else x1 - 1.2
                els.append(c((px, 7.4, -1.6), (px + 0.6, 8.6, -0.2), "#bis"))
        return dict(t=t, els=els, cajas=cajas, opc="gv", render="minecraft:translucent",
                    luz_t={"vidrio": "ventana_vidrio_luz"})
    M["ventana_rombos"] = ventana_peq("sillar_puerto_liso")
    M["ventana_rombos_verde"] = ventana_peq("sillar_puerto_liso", postigos="madera_verde")
    M["ventana_rombos_azul"] = ventana_peq("sillar_puerto_liso", postigos="madera_azul")
    M["ventana_rombos_roja"] = ventana_peq("sillar_puerto_liso", postigos="madera_roja")

    # --- la ventana alta con parteluz y arco apuntado (dos bloques: abajo y arriba). El parteluz de piedra en medio, dos
    # luces con su vidrio emplomado y, arriba, el arco apuntado en escalones de pixel con el oculo entre las dos luces.
    def ventana_alta(piedra, parte):
        t = {"vidrio": "ventana_vidrio", "p": piedra, "particle": piedra}
        els = []
        if parte == "abajo":
            els += [c((0, 0, 0), (2, 16, 16), "#p"), c((14, 0, 0), (16, 16, 16), "#p"), c((2, 0, 0), (14, 2, 16), "#p"),
                    c((7, 2, 3), (9, 16, 9), "#p"),
                    c((1.2, 0.6, -2.4), (14.8, 2, 0.01), "#p"), c((1.2, 0, -2.4), (14.8, 0.6, -1.6), "#p")]
            for (x0, x1) in ((2, 7), (9, 14)):
                els.append({"from": [x0, 2, 6], "to": [x1, 16, 6], "shade": True,
                            "faces": {"north": {"uv": [x0, 0, x1, 14], "texture": "#vidrio"},
                                      "south": {"uv": [x0, 0, x1, 14], "texture": "#vidrio"}}})
            els += [c((2, 2, 0), (3, 16, 4), "#p"), c((13, 2, 0), (14, 16, 4), "#p")]
            cajas = [(0, 0, 0, 16, 16, 16)]
        else:
            # arriba, de pixel en pixel: fuera del arco grande apuntado, la pared (de todo el grueso); dentro, la traceria
            # (metida, de z 3 a 9): el parteluz hasta 6, los arquillos de cada luz, el timpano con el oculo; y el vidrio en lo
            # abierto. El arco grande: dos arcos de 7,08 de radio con el centro en la linea de arranque (y = 9), de 2 a 14.
            def hw_arco(y):
                if y < 9:
                    return 6.0
                d = 7.083 ** 2 - (y - 9) ** 2
                return max(0.0, 8.0 - (9.083 - math.sqrt(max(d, 0.0))))

            def abierto(x, y):
                """Lo que se ve por la ventana (el vidrio), en el pixel (x, y) de la cara."""
                cx_, cy_ = x + 0.5, y + 0.5
                if abs(cx_ - 8) >= hw_arco(cy_) - 0.6:
                    return False
                if cy_ < 9.4:
                    # las dos luces con su arquillo (de 5 a 9)
                    for (x0, x1) in ((2.6, 7.0), (9.0, 13.4)):
                        cxl, w = (x0 + x1) / 2, (x1 - x0) / 2
                        if x0 <= cx_ < x1:
                            if cy_ < 5:
                                return True
                            return abs(cx_ - cxl) < w * math.sqrt(max(0.0, 1 - ((cy_ - 5) / 4.2) ** 2))
                    return False
                # el oculo
                return math.hypot(cx_ - 8, cy_ - 12.0) < 2.3 and cy_ < 15
            def pared(x, y):
                return abs(x + 0.5 - 8) >= hw_arco(y + 0.5) - 0.6
            for y in range(16):
                fila = [("p" if pared(x, y) else ("v" if abierto(x, y) else "t")) for x in range(16)]
                x = 0
                while x < 16:
                    k = fila[x]
                    x1 = x
                    while x1 < 16 and fila[x1] == k:
                        x1 += 1
                    if k == "p":
                        els.append(c((x, y, 0), (x1, y + 1, 16), "#p"))
                    elif k == "t":
                        els.append(c((x, y, 3), (x1, y + 1, 9), "#p"))
                    else:
                        els.append({"from": [x, y, 6], "to": [x1, y + 1, 6], "shade": True,
                                    "faces": {"north": {"uv": [x, 15 - y, x1, 16 - y], "texture": "#vidrio"},
                                              "south": {"uv": [x, 15 - y, x1, 16 - y], "texture": "#vidrio"}}})
                    x = x1
            # el guardapolvo de fuera, siguiendo el arco (un pixel por encima)
            for y in range(9, 17):
                w = hw_arco(y - 0.5) + 0.4
                if w <= 0.6:
                    continue
                els.append(c((8 - w - 1.0, y - 1, -0.8), (8 - w, y, 0.01), "#p"))
                els.append(c((8 + w, y - 1, -0.8), (8 + w + 1.0, y, 0.01), "#p"))
            cajas = [(0, 0, 0, 16, 16, 16)]
        return dict(t=t, els=els, cajas=cajas, opc="gv", render="minecraft:translucent",
                    luz_t={"vidrio": "ventana_vidrio_luz"})
    M["ventana_alta_abajo"] = ventana_alta("sillar_puerto_liso", "abajo")
    M["ventana_alta_arriba"] = ventana_alta("sillar_puerto_liso", "arriba")

    # --- los muebles nuevos ------------------------------------------------------------------------------------------
    # la silla de respaldo alto tallada (con el cojin)
    t = {"m": "madera_negra", "cojin": "terciopelo_rojo", "particle": "madera_negra"}
    els = [c((3, 0, 3), (4.5, 8, 4.5), "#m"), c((11.5, 0, 3), (13, 8, 4.5), "#m"),
           c((3, 0, 11.5), (4.5, 24, 13), "#m"), c((11.5, 0, 11.5), (13, 24, 13), "#m"),
           c((3, 7, 3), (13, 8.5, 13), "#m"), c((3.5, 8.5, 3.5), (12.5, 9.5, 11.5), "#cojin"),
           c((4.5, 2, 3.5), (11.5, 3, 4), "#m"), c((4.5, 2, 12), (11.5, 3, 12.5), "#m"),
           c((4.5, 10, 12), (11.5, 22, 12.6), "#m"), c((5, 11, 11.4), (11, 20, 12), "#cojin"),
           c((2.5, 23.5, 11), (5, 26, 13.5), "#m"), c((11, 23.5, 11), (13.5, 26, 13.5), "#m"),
           c((5, 22, 11.6), (11, 24, 13), "#m"), c((6.5, 24, 11.8), (9.5, 26, 12.8), "#m")]
    M["silla_alta"] = dict(t=t, els=els, cajas=[(3, 0, 3, 13, 9.5, 13), (3, 9.5, 11.5, 13, 16, 13)], opc="g")

    # el escritorio: el tablero con el cajon, las patas torneadas, el atril pequeno, papeles, el tintero con la pluma y una
    # vela derretida
    t = {"m": "madera_roble", "osc": "madera_negra", "papel": "pergamino", "tinta": "cera_negra", "cera": "cera_blanca",
         "mecha": "cera_negra", "llama": "llamita_natural", "pluma": "lino", "particle": "madera_roble"}
    els = [c((0.5, 13, 2), (15.5, 15, 14), "#m"), c((1, 9, 2.5), (15, 13, 13.5), "#m"),
           c((5, 10, 2.3), (11, 12, 2.5), "#osc"), c((7.5, 10.6, 2.0), (8.5, 11.4, 2.3), "#osc")]
    for (x, z) in ((1, 2.5), (13.5, 2.5), (1, 12), (13.5, 12)):
        els += [c((x, 0, z), (x + 1.5, 9, z + 1.5), "#m"), c((x - 0.2, 4, z - 0.2), (x + 1.7, 5.5, z + 1.7), "#osc")]
    els += [c((2, 15, 7), (9, 15.2, 12), "#papel"), c((3, 15.2, 6), (8.5, 15.4, 10.5), "#papel",
                                                         rot={"origin": [5.7, 15.3, 8.2], "axis": "y", "angle": 22.5}),
            c((11, 15, 8), (13, 16.8, 10), "#tinta"), c((11.6, 16.8, 8.6), (12.4, 17.2, 9.4), "#tinta"),
            c((12, 16, 8.8), (12.4, 21, 9.2), "#pluma", rot={"origin": [12.2, 16, 9], "axis": "z", "angle": -22.5})]
    els += vela(12.5, 3, 2.5, 15, 1.6) + vela(13.6, 4.6, 1.5, 15, 1.4)
    M["escritorio"] = dict(t=t, els=els, cajas=[(0.5, 0, 2, 15.5, 15, 14)], opc="g")

    # las velas derretidas en su plato (para poner encima de las mesas, de los estantes, de las chimeneas): tres velas de
    # alturas distintas con la cera que ha caido
    t = {"cera": "cera_blanca", "mecha": "cera_negra", "llama": "llamita_natural", "plato": "oro_liso",
         "particle": "cera_blanca"}
    els = [c((3.5, 0, 3.5), (12.5, 0.6, 12.5), "#plato"), c((4.5, 0.6, 4.5), (11.5, 1.1, 11.5), "#cera")]
    els += vela(5, 5.5, 6, 0.6, 2.2) + vela(8.6, 6.2, 3.4, 0.6, 2.0) + vela(6.4, 8.4, 4.6, 0.6, 1.8)
    els += [c((4.6, 1.1, 5.3), (5.2, 3.4, 5.9), "#cera"), c((10.6, 1.1, 6.8), (11.1, 2.4, 7.4), "#cera"),
            c((6.2, 1.1, 10.2), (6.8, 2.8, 10.6), "#cera")]
    M["velas_derretidas"] = dict(t=t, els=els, cajas=[(3.5, 0, 3.5, 12.5, 7, 12.5)], opc="n")

    # el candelabro de mesa: el pie redondo, el tallo, tres brazos y tres velas
    t = {"oro": "oro_liso", "cera": "cera_blanca", "mecha": "cera_negra", "llama": "llamita_natural", "particle": "oro_liso"}
    els = [c((5, 0, 5), (11, 1, 11), "#oro"), c((6, 1, 6), (10, 2, 10), "#oro"), c((7.3, 2, 7.3), (8.7, 9, 8.7), "#oro"),
           c((2.5, 8.5, 7.4), (13.5, 9.5, 8.6), "#oro"), c((2, 9.5, 7), (4, 10.3, 9), "#oro"),
           c((12, 9.5, 7), (14, 10.3, 9), "#oro"), c((7, 9.5, 7), (9, 10.3, 9), "#oro")]
    els += vela(2.25, 7.25, 3.5, 10.3, 1.5) + vela(12.25, 7.25, 3.5, 10.3, 1.5) + vela(7.25, 7.25, 4.5, 10.3, 1.5)
    M["candelabro_mesa"] = dict(t=t, els=els, cajas=[(2, 0, 7, 14, 14, 9)], opc="gn")

    # los libros de la mesa: una pila tumbada y uno abierto
    t = {"tapa": "libro_tapa", "hojas": "libro_hojas", "cuero": "cuero", "papel": "pergamino", "particle": "libro_tapa"}
    els = [c((2, 0, 3), (8, 1.5, 11), "#tapa"), c((2.3, 1.5, 3.4), (7.6, 2.6, 10.4), "#cuero"),
           c((2.6, 2.6, 4), (7.2, 3.8, 9.8), "#tapa", rot={"origin": [4.9, 3.2, 6.9], "axis": "y", "angle": -22.5}),
           c((9, 0, 4), (15, 0.6, 12), "#cuero"), c((9.2, 0.6, 4.2), (11.9, 1.4, 11.8), "#papel"),
           c((12.1, 0.6, 4.2), (14.8, 1.4, 11.8), "#papel")]
    M["libros_mesa"] = dict(t=t, els=els, cajas=[(2, 0, 3, 15, 4, 12)], opc="gn")

    # el mapa en la mesa: el pergamino desplegado con dos piedras encima y un compas
    t = {"mapa": "mapa_viejo", "piedra": "piedra_rio", "oro": "oro_liso", "particle": "mapa_viejo"}
    els = [c((0.5, 0, 1.5), (15.5, 0.2, 14.5), "#mapa", caras=("up", "north", "south", "east", "west")),
           c((1, 0.2, 1.5), (3, 1.4, 3), "#piedra"), c((13, 0.2, 12.5), (15, 1.2, 14.3), "#piedra"),
           c((9, 0.2, 6), (9.6, 0.6, 11), "#oro", rot={"origin": [9.3, 0.4, 6], "axis": "y", "angle": 22.5}),
           c((9.4, 0.2, 6), (10, 0.6, 11), "#oro", rot={"origin": [9.7, 0.4, 6], "axis": "y", "angle": -22.5})]
    M["mapa_mesa"] = dict(t=t, els=els, cajas=[(0.5, 0, 1.5, 15.5, 1.5, 14.5)], opc="gn")

    # la comida: la tabla con el pan, el queso, el cuchillo y unas manzanas
    t = {"tabla": "madera_roble", "pan": "pan", "queso": "queso", "acero": "acero", "manzana": "manzana",
         "particle": "pan"}
    els = [c((1.5, 0, 3), (14.5, 0.8, 13), "#tabla"), c((2.5, 0.8, 4.5), (8.5, 3.8, 9.5), "#pan"),
           c((3.5, 3.8, 5.5), (7.5, 4.4, 8.5), "#pan"), c((9.5, 0.8, 4), (13.5, 3.2, 8), "#queso"),
           c((9.0, 0.8, 9.5), (14.0, 1.2, 10.3), "#acero"), c((4, 0.8, 10.5), (6, 2.8, 12.5), "#manzana"),
           c((6.5, 0.8, 11), (8.3, 2.6, 12.8), "#manzana")]
    M["comida_mesa"] = dict(t=t, els=els, cajas=[(1.5, 0, 3, 14.5, 4.5, 13)], opc="gn")

    # la jarra de vino con dos copas
    t = {"barro": "chimenea_barro", "oro": "oro_liso", "vino": "terciopelo_rojo", "particle": "chimenea_barro"}
    els = [c((3, 0, 5), (8, 1, 10), "#barro"), c((2.5, 1, 4.5), (8.5, 6, 10.5), "#barro"), c((3, 6, 5), (8, 8, 10), "#barro"),
           c((3.5, 8, 5.5), (7.5, 9, 9.5), "#barro"), c((8.5, 3, 7), (9.8, 7, 8), "#barro"),
           c((7.4, 8.4, 7), (8.6, 9.2, 8), "#barro")]
    for (x, z) in ((10.5, 4.5), (11.5, 10)):
        els += [c((x, 0, z), (x + 2.5, 0.5, z + 2.5), "#oro"), c((x + 1, 0.5, z + 1), (x + 1.5, 3, z + 1.5), "#oro"),
                c((x + 0.2, 3, z + 0.2), (x + 2.3, 5.5, z + 2.3), "#oro"), c((x + 0.6, 5.1, z + 0.6), (x + 1.9, 5.3, z + 1.9),
                                                                              "#vino", caras=("up",))]
    M["jarra_copas"] = dict(t=t, els=els, cajas=[(2.5, 0, 4.5, 14, 9, 12.5)], opc="gn")

    # el estante de pared con vasijas y un libro
    t = {"m": "madera_roble", "barro": "chimenea_barro", "tapa": "libro_tapa", "h": "hierro_forjado", "particle": "madera_roble"}
    els = [c((0, 8, 10), (16, 9.5, 16), "#m"), c((1.5, 4, 14.5), (3, 8, 16), "#h"), c((13, 4, 14.5), (14.5, 8, 16), "#h"),
           c((1.5, 4, 14), (3, 5, 16), "#h"), c((13, 4, 14), (14.5, 5, 16), "#h"),
           c((2, 9.5, 11), (5.5, 14, 14.5), "#barro"), c((2.6, 14, 11.6), (4.9, 15, 13.9), "#barro"),
           c((6.5, 9.5, 11.5), (9, 12.5, 14), "#barro"), c((10, 9.5, 11), (11.6, 15, 15.5), "#tapa"),
           c((11.8, 9.5, 11.2), (13.2, 14.4, 15.3), "#tapa",
             rot={"origin": [12.5, 9.5, 13], "axis": "z", "angle": 22.5})]
    M["estante_pared"] = dict(t=t, els=els, cajas=[(0, 8, 10, 16, 15, 16)], opc="pn")

    # las vasijas (tres, de barro, con su tapa de corcho), para los rincones y las bodegas
    t = {"barro": "chimenea_barro", "corcho": "madera_roble", "particle": "chimenea_barro"}
    els = []
    for (x, z, h, w) in ((2, 2, 11, 6), (9, 3, 8, 5), (4.5, 9.5, 7, 4.5)):
        els += [c((x + 0.6, 0, z + 0.6), (x + w - 0.6, 1, z + w - 0.6), "#barro"),
                c((x, 1, z), (x + w, h * 0.7, z + w), "#barro"),
                c((x + 0.5, h * 0.7, z + 0.5), (x + w - 0.5, h * 0.88, z + w - 0.5), "#barro"),
                c((x + w * 0.3, h * 0.88, z + w * 0.3), (x + w * 0.7, h, z + w * 0.7), "#barro"),
                c((x + w * 0.33, h, z + w * 0.33), (x + w * 0.67, h + 0.8, z + w * 0.67), "#corcho")]
    M["vasijas"] = dict(t=t, els=els, cajas=[(2, 0, 2, 14, 11, 14)], opc="g")

    # el barril tumbado en su burro (la bodega)
    t = {"duelas": "barril_lado", "tapa": "barril_tapa", "m": "madera_roble", "h": "hierro_forjado", "particle": "barril_lado"}
    els = [c((1, 0, 2), (3, 5, 14), "#m"), c((13, 0, 2), (15, 5, 14), "#m"),
           c((1, 4, 1), (15, 15, 15), "#duelas", caras=("north", "south", "up", "down")),
           c((0.5, 5, 2), (1, 14, 14), "#tapa", caras=("west",)), c((15, 5, 2), (15.5, 14, 14), "#tapa", caras=("east",)),
           c((3, 3.8, 0.8), (4, 15.2, 15.2), "#h", caras=("north", "south", "up", "down")),
           c((12, 3.8, 0.8), (13, 15.2, 15.2), "#h", caras=("north", "south", "up", "down")),
           c((7.4, 6.5, 0.2), (8.6, 7.7, 1.0), "#m")]
    M["barril_tumbado"] = dict(t=t, els=els, cajas=[(0.5, 0, 1, 15.5, 15, 15)], opc="g")

    # el soporte de armas de pared: dos espadas y una lanza en sus ganchos
    t = {"m": "madera_negra", "acero": "acero", "cuero": "cuero", "oro": "oro_liso", "particle": "madera_negra"}
    els = [c((0.5, 3, 14.5), (15.5, 5, 16), "#m"), c((0.5, 12, 14.5), (15.5, 14, 16), "#m")]
    for x in (3.5, 8.0):
        els += [c((x, 1, 13.4), (x + 1, 20, 14.2), "#acero"), c((x - 1.6, 1.0, 13.2), (x + 2.6, 2.0, 14.4), "#oro"),
                c((x + 0.1, -3, 13.5), (x + 0.9, 1, 14.1), "#cuero"), c((x - 0.1, -3.8, 13.4), (x + 1.1, -3, 14.2), "#oro")]
    els += [c((12.2, -4, 13.4), (12.9, 26, 14.1), "#m"), c((11.9, 26, 13.2), (13.2, 30, 14.3), "#acero")]
    M["armas_pared"] = dict(t=t, els=els, cajas=[(0.5, 0, 13, 15.5, 16, 16)], opc="pn")

    # --- la telarana del rincon (de arriba, al suroeste mirando al norte: los cuatro giros, los cuatro rincones): un
    # triangulo de la pared del oeste a la del sur bajo el techo y por la arista del rincon, por las dos caras
    a, b, cc = (0.0, 16.0, 5.0), (11.0, 16.0, 16.0), (0.0, 4.0, 16.0)
    uva, uvb, uvc = (0.0, 0.0), (16.0, 16.0), (0.0, 16.0)
    u = np.subtract(b, a)
    v = np.subtract(cc, a)
    nn = np.cross(u, v)
    nn = nn / np.linalg.norm(nn)
    if nn[2] < 0 or nn[0] > 0:   # hacia el cuarto (al noreste del rincon): x creciente o z decreciente
        pass
    caras = []
    for pts, uvs, sgn in (((a, b, cc), (uva, uvb, uvc), 1), ((a, cc, b), (uva, uvc, uvb), -1)):
        q = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
        q = q / np.linalg.norm(q)
        caras.append({"t": "web", "p": [list(pts[0]), list(pts[1]), list(pts[2]), list(pts[2])],
                      "uv": [list(uvs[0]), list(uvs[1]), list(uvs[2]), list(uvs[2])], "n": [round(float(x), 5) for x in q]})
    M["telarana_rincon"] = dict(t={"web": "telarana_rincon", "particle": "telarana_rincon"}, els=[], caras=caras,
                                cajas=[(0, 4, 5, 11, 16, 16)], opc="gn")
    # --- telaranas que cuelgan del techo: dos planos en aspa
    els = [_e((0.8, 2, 8), (15.2, 16, 8), "#web", rot={"origin": [8, 8, 8], "axis": "y", "angle": 45}, caras=("north", "south")),
           _e((8, 2, 0.8), (8, 16, 15.2), "#web", rot={"origin": [8, 8, 8], "axis": "y", "angle": 45}, caras=("east", "west"))]
    for e in els:
        for f in e["faces"].values():
            f["uv"] = [0, 0, 16, 14]
    M["telarana_colgante"] = dict(t={"web": "telarana_hilos", "particle": "telarana_hilos"}, els=els,
                                  cajas=[(2, 2, 2, 14, 16, 14)], opc="n")
    return M


def dobles(H):
    """La cama con dosel (dos bloques tumbados, `$`): los cuatro postes torneados hasta arriba, el cielo con su cenefa, las
    cortinas recogidas a los pies y echadas a la cabecera, las almohadas y la colcha."""
    c = H.caja
    D = {}

    def cama_dosel(madera, tela, colcha):
        t = {"m": madera, "lino": "lino", "colcha": colcha, "tela": tela, "particle": madera}
        poste = lambda x, z: [c((x, 0, z), (x + 2, 32, z + 2), "#m"), c((x - 0.3, 6, z - 0.3), (x + 2.3, 8, z + 2.3), "#m"),
                              c((x - 0.3, 18, z - 0.3), (x + 2.3, 19.5, z + 2.3), "#m")]  # noqa: E731
        pies = [c((0, 3, 0), (16, 6, 16), "#m"), c((1, 6, 0), (15, 9, 14), "#lino"), c((0.8, 6.5, 0), (15.2, 9.6, 14), "#colcha"),
                c((0.8, 3, 13.6), (15.2, 9.6, 14), "#colcha"), c((2, 0, 14), (14, 10, 16), "#m")]
        pies += poste(0, 14) + poste(14, 14)
        # el cielo (a los pies) y las cortinas recogidas en los postes
        pies += [c((0, 30, 0), (16, 32, 16), "#m"), c((0.5, 29.5, 0.5), (15.5, 30, 15.5), "#tela"),
                 c((-0.3, 26, 15.7), (16.3, 30, 16.3), "#tela"), c((15.7, 26, 0), (16.3, 30, 16), "#tela"),
                 c((-0.3, 26, 0), (0.3, 30, 16), "#tela"),
                 c((-0.6, 10, 13.4), (2.6, 28, 14.6), "#tela"), c((13.4, 10, 13.4), (16.6, 28, 14.6), "#tela"),
                 c((-0.8, 14, 13.2), (2.8, 15.2, 14.8), "#m"), c((13.2, 14, 13.2), (16.8, 15.2, 14.8), "#m")]
        cab = [c((0, 3, 0), (16, 6, 16), "#m"), c((1, 6, 2), (15, 9, 16), "#lino"), c((0.8, 6.5, 7.5), (15.2, 9.6, 16), "#colcha"),
               c((2.5, 9, 2.5), (7.5, 11.5, 6.5), "#lino"), c((8.5, 9, 2.5), (13.5, 11.5, 6.5), "#lino"),
               c((0, 3, 0), (16, 22, 2), "#m"), c((2, 10, 1.6), (14, 20, 2), "#tela")]
        cab += poste(0, 0) + poste(14, 0)
        cab += [c((0, 30, 0), (16, 32, 16), "#m"), c((0.5, 29.5, 0.5), (15.5, 30, 15.5), "#tela"),
                c((-0.3, 26, -0.3), (16.3, 30, 0.3), "#tela"), c((15.7, 26, 0), (16.3, 30, 16), "#tela"),
                c((-0.3, 26, 0), (0.3, 30, 16), "#tela"),
                # las cortinas echadas a los lados de la cabecera
                c((-0.4, 6, 0.4), (0.4, 30, 7), "#tela"), c((15.6, 6, 0.4), (16.4, 30, 7), "#tela")]
        return dict(t=t, pies=pies, cabecera=cab, caja=(0, 0, 0, 16, 9.6, 16))
    # el carro (de dos ruedas, viejo): los pies son la caja con las ruedas; la cabecera, lo de delante de la caja y las varas,
    # que bajan hasta el suelo
    def carro():
        t = {"m": "madera_gris", "rueda": "rueda_carro", "h": "hierro_forjado", "particle": "madera_gris"}
        pies = [c((1, 7, 0), (15, 8.5, 14), "#m"), c((1, 8.5, 0), (2.5, 13, 14), "#m"), c((13.5, 8.5, 0), (15, 13, 14), "#m"),
                c((2.5, 8.5, 12.5), (13.5, 12, 14), "#m"), c((1, 5.5, 2), (15, 7, 4), "#m"), c((1, 5.5, 10), (15, 7, 12), "#m"),
                # el eje y las ruedas (la rueda, una tabla fina con su dibujo)
                c((-1.5, 5.4, 7.4), (17.5, 6.6, 8.6), "#h"),
                _e((-1.6, 0, 1.6), (-0.4, 12.8, 14.4), "#rueda", caras=("west", "east"), uv=(0, 0, 16, 16)),
                _e((16.4, 0, 1.6), (17.6, 12.8, 14.4), "#rueda", caras=("west", "east"), uv=(0, 0, 16, 16)),
                # los postes de las esquinas de atras
                c((1, 8.5, 12.5), (2.5, 14, 14), "#m"), c((13.5, 8.5, 12.5), (15, 14, 14), "#m")]
        cab = [c((1, 7, 6), (15, 8.5, 16), "#m"), c((1, 8.5, 6), (2.5, 13, 16), "#m"), c((13.5, 8.5, 6), (15, 13, 16), "#m"),
               c((2.5, 8.5, 6), (13.5, 12, 7.5), "#m"), c((1, 5.5, 8), (15, 7, 10), "#m"),
               # las varas: de la caja hacia delante, bajando hasta el suelo
               _e((2.4, 6.2, 0), (3.6, 7.4, 10), "#m", rot={"origin": [3, 6.8, 10], "axis": "x", "angle": 22.5}),
               _e((12.4, 6.2, 0), (13.6, 7.4, 10), "#m", rot={"origin": [13, 6.8, 10], "axis": "x", "angle": 22.5}),
               _e((2.4, 6.4, 1), (13.6, 7.2, 2), "#m", rot={"origin": [8, 6.8, 10], "axis": "x", "angle": 22.5})]
        return dict(t=t, pies=pies, cabecera=cab, caja=(0, 0, 0, 16, 13, 16))
    D["carro"] = carro()
    D["cama_dosel_roja"] = cama_dosel("madera_negra", "terciopelo_rojo", "terciopelo_rojo")
    D["cama_dosel_azul"] = cama_dosel("madera_roble", "terciopelo_azul", "terciopelo_azul")
    return D
