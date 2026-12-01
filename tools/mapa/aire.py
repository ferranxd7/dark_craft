"""Las particulas del aire de cada region (fase 2, parte 9e): lo que va por el aire y se ve con cualquier shader (las
particulas llegan a todos). Escribe sus dibujos (16 x 16, como las del fuego) en
`assets/darkcraft/textures/particle/aire_*.png` y que dibujos usa cada una en `assets/darkcraft/particles/<nombre>.json`.
Las particulas las registra `mapa/Aire.java` y las mueve `client/mapa/ParticulasAire.java`.

    python3 tools/mapa/aire.py

- hoja_aurea: hojas de oro que caen del arbol (Corazon Aureo, y algunas en el Altiplano)
- hoja_otono: hojas de otono (Altiplano de Orvanne)
- ceniza: copos de ceniza que caen despacio (Monte Fragua y Yermo de Ceniza)
- brasa: brasas que suben y parpadean (Monte Fragua)
- espora: esporas rojas que flotan (Paramo Carmesi)
- luciernaga: luciernagas que vagan y laten (de noche en los prados y bosques; siempre en Vael, violetas)
- fatuo: fuegos fatuos verdeazulados (Cienaga de Morvos)
- polvo_diamante: brillos de hielo que titilan (Campos de Escarcha)
- copo: copos de nieve con viento (Cumbres de Nevermar y los Dientes)
- bruma: la bruma que levantan las cascadas (parte 9h): una nube blanda que crece y se deshace
- espuma: las gotas que salpican al pie de las cascadas (parte 9h)
- rompiente: la espuma de las olas que rompen en la costa (fase 3)
- anillo: las ondas que hacen la lluvia y los pasos en el agua y en el suelo encharcado (parte 9k; 32 x 32, tumbado)
- niebla_baja: la niebla a ras de suelo de la cienaga sin shaders (parte 9k; 64 x 64, blanda); sus dibujos los usa tambien
  bruma_alta, la bruma en lo alto de los muros y de los pilares de la Cienaga de Morvos (parte 10n)
- arena: la tormenta de arena del Yermo de Ceniza (30-11-2026): granos que vuelan con el viento (tres rayitas) y rachas de
  polvo grandes y blandas (la cuarta, 64 x 32)
- gaviota: las gaviotas de la Ciudad Portuaria (parte 10o): cuatro dibujos de 32 x 32 del aleteo (las alas arriba, en
  "M", abajo y en "M" otra vez; la "M", tambien para planear), de frente o desde abajo (la silueta de las gaviotas: vale
  desde cualquier lado): el cuerpo blanco, el pico amarillo, las alas blancas con el borde gris y las puntas negras
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(RAIZ, "tools", "bloques"))
import pintor as P  # noqa: E402

ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")
n = 16

RAMPAS = {
    "oro": ["#5a3a06", "#76500a", "#94680e", "#b28214", "#cc9c1e", "#e0b42c", "#eec840", "#f6d85c", "#fbe684", "#fef2b4"],
    "otono": ["#3e1a08", "#602d0e", "#824417", "#a35d24", "#c2702a", "#d8862e", "#e6a03a", "#efb956", "#f6d07a", "#fbe4a6"],
    "ceniza": ["#2a2826", "#3a3734", "#4b4743", "#5c5853", "#6e6964", "#807a75", "#928c86", "#a59f99", "#b8b2ab", "#cbc5be"],
    "brasa": ["#3a0a02", "#6a1504", "#9a2606", "#c73d08", "#e85c0c", "#f8821a", "#ffa832", "#ffc957", "#ffe48a", "#fff6cf"],
    "espora": ["#2a0204", "#4c0408", "#70080e", "#960e16", "#b81a1e", "#d42e26", "#e84a36", "#f47456", "#fca48a", "#ffd8cc"],
    "luciernaga": ["#1e2a04", "#36480a", "#566c10", "#7a9018", "#9eb424", "#c0d238", "#d8e656", "#eaf27e", "#f6faae", "#fdfee0"],
    "violeta": ["#22063a", "#3a0a62", "#55128c", "#7420b4", "#9334d2", "#ae52e6", "#c678f2", "#dca2f8", "#eecbfc", "#faf0ff"],
    "fatuo": ["#04201e", "#083a36", "#0e5650", "#167468", "#22927e", "#36b094", "#56caa8", "#82dec0", "#b4eed8", "#e4fbf2"],
    "hielo": ["#1a2a3a", "#2a4458", "#3e6078", "#58809a", "#78a2b8", "#9cc2d2", "#bedbe6", "#dcedf3", "#f0f8fb", "#ffffff"],
    "nieve": ["#7c8796", "#8d98a6", "#9fa9b6", "#b1bac5", "#c3cbd4", "#d4dbe2", "#e3e8ee", "#f0f3f6", "#fafcfd", "#ffffff"],
}
RAMPAS = {k: P.Rampa(v) for k, v in RAMPAS.items()}
ys, xs = np.mgrid[0:n, 0:n] + 0.5


def hoja(semilla, rampa, k):
    """Una hoja en cuatro posturas (k): punta, nervio oscuro, un lado con luz y el rabito."""
    rng = np.random.default_rng(semilla + 13 * k)
    ang = k * np.pi / 4 + rng.uniform(-0.25, 0.25)
    c, s = np.cos(ang), np.sin(ang)
    u = (xs - 8) * c + (ys - 8) * s
    v = -(xs - 8) * s + (ys - 8) * c
    largo, ancho = 5.6 - 0.5 * (k % 2), 2.7 + 0.3 * (k % 3 == 0)
    t = np.clip(1 - (u / largo) ** 2, 0, 1)
    borde = ancho * t ** 0.75 * (1 - 0.25 * np.clip(u / largo, 0, 1))
    dentro = (np.abs(v) < borde) & (np.abs(u) < largo)
    luz = 0.62 + 0.28 * np.where(v < 0, 1, -1) * (1 - np.abs(v) / (ancho + 0.1)) + 0.1 * rng.random((n, n))
    luz = np.where(np.abs(v) < 0.55, luz - 0.3, luz)
    rabo = (np.abs(v) < 0.6) & (u < -largo + 0.2) & (u > -largo - 1.8)
    img = np.zeros((n, n, 4))
    img[..., :3] = rampa.pintar(np.clip(luz, 0, 1), 0.5)
    img[..., :3] = np.where(rabo[..., None], rampa.pintar(np.full((n, n), 0.25), 0.0), img[..., :3])
    img[..., 3] = np.where(dentro | rabo, 255, 0)
    return img


def copo_ceniza(semilla, rampa, k):
    """Un copo de ceniza: un trocito irregular gris con un borde mas claro."""
    rng = np.random.default_rng(semilla + 17 * k)
    r = 3.4 + 0.8 * (k % 2)
    d = np.hypot(xs - 8, ys - 8)
    a = np.arctan2(ys - 8, xs - 8)
    forma = r * (1 + 0.35 * np.sin(3 * a + rng.uniform(0, 6)) + 0.2 * np.sin(5 * a + rng.uniform(0, 6)))
    dentro = d < forma
    luz = 0.35 + 0.4 * (1 - d / (forma + 0.01)) + 0.15 * rng.random((n, n))
    img = np.zeros((n, n, 4))
    img[..., :3] = rampa.pintar(np.clip(luz, 0, 1), 0.4)
    img[..., 3] = np.where(dentro, 235, 0)
    return img


def brillo(rampa, k, radio=3.0, nucleo=1.2):
    """Una luz que reluce: el centro claro y un halo que se apaga (transparente)."""
    r = radio - 0.8 * k
    d = np.hypot(xs - 8, ys - 8)
    v = np.clip(1 - d / r, 0, 1)
    img = np.zeros((n, n, 4))
    img[..., :3] = rampa.pintar(np.clip(0.45 + 0.6 * v + 0.3 * (d < nucleo), 0, 1), 0.2)
    img[..., 3] = np.clip(230 * (v ** 1.8) + 255 * (d < nucleo), 0, 255)
    return img


def destello(rampa, k):
    """Un brillo de hielo: una cruz de cuatro rayos finos y el centro blanco (dos tamanos)."""
    img = np.zeros((n, n, 4))
    largo = 6 - 2 * k
    for dx in range(-largo, largo + 1):
        for dy in range(-largo, largo + 1):
            if dx != 0 and dy != 0:
                continue
            e = max(abs(dx), abs(dy))
            img[8 + dy, 8 + dx, :3] = rampa.pintar(np.array([[1.0 - 0.12 * e]]), 0.0)[0, 0]
            img[8 + dy, 8 + dx, 3] = 255 - 30 * e
    return img


def copo_nieve(rampa, k):
    """Un copo: una estrellita de seis puntas (o un punto blando, el mas pequeno)."""
    img = np.zeros((n, n, 4))
    if k == 2:
        return brillo(rampa, 0, radio=3.0, nucleo=1.2)
    largo = 5 - 2 * k
    for i in range(6):
        a = i * np.pi / 3
        for t in np.linspace(0, largo, 12):
            x, y = int(round(8 + np.cos(a) * t - 0.5)), int(round(8 + np.sin(a) * t - 0.5))
            img[y, x, :3] = rampa.pintar(np.array([[0.95 - 0.1 * t]]), 0.0)[0, 0]
            img[y, x, 3] = 255
    return img


def bruma(semilla, rampa, k):
    """Una nube blanda de bruma: un borron redondo con el borde deshilachado (tres formas)."""
    r = np.random.default_rng(semilla + k)
    img = np.zeros((n, n, 4))
    d = np.hypot(xs - 8, ys - 8) / 7.2
    ruido = np.zeros((n, n))
    for _ in range(6):
        cx, cy, rr = r.uniform(4, 12), r.uniform(4, 12), r.uniform(2.5, 4.5)
        ruido += np.exp(-((xs - cx) ** 2 + (ys - cy) ** 2) / (2 * rr * rr))
    ruido = ruido / ruido.max()
    v = np.clip(1 - d, 0, 1) ** 1.4 * (0.55 + 0.45 * ruido)
    img[..., :3] = rampa.pintar(np.clip(0.75 + 0.25 * v, 0, 1), 0.1)
    img[..., 3] = np.clip(255 * v, 0, 255)
    return img


def gota(rampa, k):
    """Una gota de espuma: un punto blanco con un borde algo mas oscuro (dos tamanos)."""
    img = np.zeros((n, n, 4))
    d = np.hypot(xs - 8, ys - 8)
    r = 2.6 - 0.9 * k
    v = np.clip(1 - d / r, 0, 1)
    img[..., :3] = rampa.pintar(np.clip(0.7 + 0.3 * v, 0, 1), 0.0)
    img[..., 3] = np.clip(255 * np.minimum(1, v * 2.2), 0, 255)
    return img


def salpicon(semilla, rampa, k, lado=32):
    """La espuma de una ola que rompe (fase 3, las olas de la costa): un borbollon de espuma (unos borrones blandos que se
    juntan, con el centro mas blanco y la sombra abajo) y gotas sueltas alrededor (tres formas)."""
    r = np.random.default_rng(semilla + k)
    yy, xx = np.mgrid[0:lado, 0:lado] + 0.5
    v = np.zeros((lado, lado))
    for _ in range(7):
        cx, cy = r.uniform(lado * 0.3, lado * 0.7), r.uniform(lado * 0.35, lado * 0.72)
        rr = r.uniform(lado * 0.08, lado * 0.16)
        v = np.maximum(v, np.clip(1 - np.hypot(xx - cx, yy - cy) / rr, 0, 1) ** 0.6)
    gotas = np.zeros((lado, lado))
    for _ in range(14):
        a = r.uniform(0, 2 * np.pi)
        d = r.uniform(lado * 0.25, lado * 0.46)
        cx, cy = lado / 2 + np.cos(a) * d, lado / 2 + np.sin(a) * d * 0.8 - lado * 0.06
        gotas = np.maximum(gotas, np.clip(1 - np.hypot(xx - cx, yy - cy) / r.uniform(0.8, 1.6), 0, 1))
    luz = np.clip(0.62 + 0.38 * (1 - (yy / lado)) + 0.2 * v, 0, 1)
    alfa = np.clip(np.maximum(v * 1.5, gotas * 1.2), 0, 1)
    img = np.zeros((lado, lado, 4))
    img[..., :3] = rampa.pintar(luz, 0.0)
    img[..., 3] = np.clip(255 * alfa, 0, 255)
    return img


def anillo(k, lado=32):
    """Una onda en el agua (parte 9k): un aro fino y blando (k = 1: dos aros, el de dentro mas flojo). Blanco: el color lo
    pone la particula."""
    yy, xx = np.mgrid[0:lado, 0:lado] + 0.5
    d = np.hypot(xx - lado / 2, yy - lado / 2)
    v = np.clip(1 - np.abs(d - lado * 0.42) / 1.3, 0, 1)
    if k == 1:
        v = np.maximum(v, 0.55 * np.clip(1 - np.abs(d - lado * 0.27) / 1.1, 0, 1))
    img = np.zeros((lado, lado, 4))
    img[..., :3] = 235
    img[..., 3] = np.clip(255 * v, 0, 255)
    return img


def niebla_baja(semilla, k, lado=64):
    """Un jiron de niebla a ras de suelo (parte 9k): un borron grande y blando con el borde que se deshace (tres formas).
    La particula lo estira a lo ancho (una banda tendida sobre el suelo). Gris claro: la particula le pone el color y la
    luz."""
    r = np.random.default_rng(semilla + k)
    yy, xx = np.mgrid[0:lado, 0:lado] + 0.5
    v = np.zeros((lado, lado))
    for _ in range(12):
        cx, cy = r.uniform(lado * 0.22, lado * 0.78), r.uniform(lado * 0.32, lado * 0.68)
        rx, ry = r.uniform(lado * 0.09, lado * 0.17), r.uniform(lado * 0.1, lado * 0.17)
        v += r.uniform(0.5, 1.0) * np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) / 2)
    v = v / v.max()
    borde = np.clip(1 - np.hypot((xx - lado / 2) / (lado * 0.5), (yy - lado / 2) / (lado * 0.5)), 0, 1)
    v = np.clip(v * borde * 1.5, 0, 1) ** 1.3
    img = np.zeros((lado, lado, 4))
    img[..., :3] = 225
    img[..., 3] = np.clip(255 * v, 0, 255)
    return img


def arena(semilla, k):
    """La tormenta de arena (30-11-2026): k = 0, 1, 2, un grano que vuela (una rayita blanda tumbada, con algun grano mas
    suelto detras); k = 3, una racha de polvo (un borron largo y blando, 64 x 32). Gris claro: la particula le pone el color
    de la ceniza y la luz."""
    r = np.random.default_rng(semilla + k)
    if k < 3:
        lado = n
        yy, xx = np.mgrid[0:lado, 0:lado] + 0.5
        largo, grueso = r.uniform(4.5, 6.5), r.uniform(0.7, 1.1)
        u = (xx - lado / 2) / largo
        v = (yy - lado / 2 - r.uniform(-1, 1)) / grueso
        a = np.clip(1 - u * u - v * v, 0, 1) ** 0.8 * np.clip(0.55 + 0.45 * (u + 1), 0, 1)
        for _ in range(3):
            cx, cy = lado / 2 - r.uniform(2, 7), lado / 2 + r.uniform(-2.5, 2.5)
            a = np.maximum(a, 0.7 * np.clip(1 - np.hypot(xx - cx, yy - cy) / r.uniform(0.7, 1.2), 0, 1))
        img = np.zeros((lado, lado, 4))
        img[..., :3] = 232
        img[..., 3] = np.clip(255 * a, 0, 255)
        return img
    an, al = 64, 32
    yy, xx = np.mgrid[0:al, 0:an] + 0.5
    v = np.zeros((al, an))
    for _ in range(14):
        cx, cy = r.uniform(an * 0.15, an * 0.85), r.uniform(al * 0.3, al * 0.7)
        rx, ry = r.uniform(an * 0.08, an * 0.18), r.uniform(al * 0.1, al * 0.2)
        v += r.uniform(0.5, 1.0) * np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) / 2)
    v = v / v.max()
    borde = np.clip(1 - np.hypot((xx - an / 2) / (an * 0.5), (yy - al / 2) / (al * 0.5)), 0, 1)
    v = np.clip(v * borde * 1.6, 0, 1) ** 1.2
    img = np.zeros((al, an, 4))
    img[..., :3] = 225
    img[..., 3] = np.clip(255 * v, 0, 255)
    return img


def gaviota(k, lado=32):
    """Una gaviota volando, de frente o desde abajo (la silueta en "M" de las gaviotas: asi vale desde cualquier lado): el
    cuerpo blanco en medio con la cabeza arriba y el pico amarillo, las alas a los lados, blancas por debajo con el borde de
    delante gris y las puntas negras con una mota blanca. k = 0 alas arriba, 1 y 3 en "M" (tambien para planear), 2 abajo."""
    S = lado
    yy, xx = np.mgrid[0:S, 0:S] + 0.5
    col = np.zeros((S, S, 3))
    alfa = np.zeros((S, S))

    def pinta(m, c):
        col[m] = c
        alfa[m] = 1

    def segmento(ax, ay, bx, by, grosor):
        vx, vy = bx - ax, by - ay
        t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        d = np.hypot(xx - (ax + t * vx), yy - (ay + t * vy))
        return d < grosor, t, (xx - ax) * vy - (yy - ay) * vx

    muneca, punta = {0: ((9.0, 8.5), (3.0, 3.5)), 1: ((8.5, 13.2), (1.6, 16.8)), 2: ((9.0, 19.5), (3.0, 24.5)),
                     3: ((8.5, 13.2), (1.6, 16.8))}[k]
    for lado_ala in (-1, 1):
        def X(v):
            return 16 + lado_ala * (16 - v)
        hx, hy = X(13.6), 16.2
        mx, my = X(muneca[0]), muneca[1]
        px, py = X(punta[0]), punta[1]
        m1, t1, c1 = segmento(hx, hy, mx, my, 1.9)
        m2, t2, c2 = segmento(mx, my, px, py, 1.45)
        blanco = np.array([238, 240, 243])
        gris = np.array([148, 156, 168])
        # el borde de delante (el de arriba), gris; lo demas, blanco
        pinta(m1, blanco)
        pinta(m1 & (c1 * lado_ala > 0.9 * np.hypot(mx - hx, my - hy)), gris)
        pinta(m2, blanco)
        pinta(m2 & (c2 * lado_ala > 0.7 * np.hypot(px - mx, py - my)), gris)
        pinta(m2 & (t2 > 0.58), np.array([30, 30, 33]))
        pinta(m2 & (np.abs(t2 - 0.82) < 0.06), np.array([214, 214, 216]))
    # el cuerpo, la cola, la cabeza, el pico y los ojos
    cuerpo = ((xx - 16) / 2.6) ** 2 + ((yy - 17.0) / 4.2) ** 2 < 1
    pinta(cuerpo, np.array([246, 247, 248]))
    pinta(cuerpo & (xx > 16.9), np.array([214, 218, 224]))
    cola = (np.abs(xx - 16) < 1.6 - (yy - 20.5) * 0.15) & (yy > 20.5) & (yy < 23.2)
    pinta(cola, np.array([232, 234, 238]))
    cabeza = (xx - 16) ** 2 + (yy - 12.4) ** 2 < 2.2 ** 2
    pinta(cabeza, np.array([250, 250, 250]))
    pinta((np.abs(xx - 16) < 0.6) & (yy > 9.0) & (yy < 11.0), np.array([236, 182, 40]))
    pinta((np.abs(xx - 14.9) < 0.5) & (np.abs(yy - 12.2) < 0.5), np.array([24, 24, 24]))
    pinta((np.abs(xx - 17.1) < 0.5) & (np.abs(yy - 12.2) < 0.5), np.array([24, 24, 24]))
    img = np.zeros((S, S, 4))
    img[..., :3] = col
    img[..., 3] = alfa * 255
    return img


def escribir():
    tdir = os.path.join(ASSETS, "textures", "particle")
    pdir = os.path.join(ASSETS, "particles")
    os.makedirs(tdir, exist_ok=True)
    os.makedirs(pdir, exist_ok=True)
    dibujos = {
        "hoja_aurea": [hoja(9101, RAMPAS["oro"], k) for k in range(4)],
        "hoja_otono": [hoja(9111, RAMPAS["otono"], k) for k in range(4)],
        "ceniza": [copo_ceniza(9121, RAMPAS["ceniza"], k) for k in range(3)],
        "brasa": [brillo(RAMPAS["brasa"], k, radio=4.5, nucleo=1.4) for k in range(2)],
        "espora": [brillo(RAMPAS["espora"], k, radio=5.0, nucleo=1.5) for k in range(2)],
        "luciernaga": [brillo(RAMPAS["luciernaga"], k, radio=7.0, nucleo=1.6) for k in range(2)],
        "luciernaga_violeta": [brillo(RAMPAS["violeta"], k, radio=7.0, nucleo=1.6) for k in range(2)],
        "fatuo": [brillo(RAMPAS["fatuo"], k, radio=7.5, nucleo=2.2) for k in range(2)],
        "polvo_diamante": [destello(RAMPAS["hielo"], k) for k in range(2)],
        "copo": [copo_nieve(RAMPAS["nieve"], k) for k in range(3)],
        "bruma": [bruma(9131, RAMPAS["nieve"], k) for k in range(3)],
        "espuma": [gota(RAMPAS["nieve"], k) for k in range(2)],
        "anillo": [anillo(k) for k in range(2)],
        "rompiente": [salpicon(9151, RAMPAS["nieve"], k) for k in range(3)],
        "niebla_baja": [niebla_baja(9141, k) for k in range(3)],
        "arena": [arena(9161, k) for k in range(4)],
        "gaviota": [gaviota(k) for k in range(4)],
    }
    for nombre, imgs in dibujos.items():
        texturas = []
        for k, img in enumerate(imgs):
            P.imagen(img[..., :3], img[..., 3]).save(os.path.join(tdir, f"aire_{nombre}_{k}.png"))
            texturas.append(f"darkcraft:aire_{nombre}_{k}")
        with open(os.path.join(pdir, f"{nombre}.json"), "w", encoding="utf-8") as f:
            json.dump({"textures": texturas}, f, indent=2)
    # (parte 10n) la bruma en lo alto de los muros y de los pilares de la Cienaga de Morvos: los dibujos de la niebla baja
    with open(os.path.join(pdir, "bruma_alta.json"), "w", encoding="utf-8") as f:
        json.dump({"textures": [f"darkcraft:aire_niebla_baja_{k}" for k in range(3)]}, f, indent=2)
    print(f"{len(dibujos) + 1} particulas del aire")
    return dibujos


if __name__ == "__main__":
    escribir()
