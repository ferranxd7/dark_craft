"""El combate de Dark Craft, lo que no es codigo (parte 13a en adelante): los textos de los ajustes y de las teclas en los
ficheros de idioma y los dibujos de la interfaz del combate (el punto de mira y la marca del enemigo fijado).

    python3 tools/combate/combate.py          # los textos (lang) y los dibujos de textures/gui

Los textos se escriben sin tocar lo demas de los ficheros de idioma (los bloques los escribe tools/bloques/bloques.py, los
biomas tools/mapa/exportar.py y los animales tools/fauna/fauna.py): solo las claves que empiezan por "darkcraft.ajustes.",
"key.darkcraft." y "key.categories.darkcraft". No tocar a mano nada de eso.

Los dibujos van suavizados (su .png.mcmeta: "blur"): el juego los dibuja a un tamano fijo de la pantalla (Hud.java), no a la
escala de la interfaz, asi que se pintan grandes (64 x 64) y con los bordes suaves (cuatro muestras por pixel en cada eje).
"""
import json
import os

import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")
GUI = os.path.join(ASSETS, "textures", "gui")

# (espanol, ingles)
TEXTOS = {
    "darkcraft.ajustes.boton": ("Dark Craft…", "Dark Craft…"),
    "darkcraft.ajustes.boton.ayuda": ("La vista (tercera o primera persona), la cámara y el punto de mira.",
                                      "View (third or first person), camera and crosshair."),
    "darkcraft.ajustes.titulo": ("Ajustes de Dark Craft", "Dark Craft Settings"),
    "darkcraft.ajustes.vista": ("Vista", "View"),
    "darkcraft.ajustes.vista.tercera": ("Tercera persona", "Third person"),
    "darkcraft.ajustes.vista.primera": ("Primera persona", "First person"),
    "darkcraft.ajustes.vista.ayuda": (
        "En tercera persona la cámara va detrás del caballero y se gira con el ratón; él se vuelve hacia donde anda. "
        "F5 cambia de una vista a la otra.",
        "In third person the camera follows behind the knight and turns with the mouse; he turns towards where he walks. "
        "F5 switches between the two views."),
    "darkcraft.ajustes.hombro": ("Hombro", "Shoulder"),
    "darkcraft.ajustes.hombro.derecho": ("Derecho", "Right"),
    "darkcraft.ajustes.hombro.izquierdo": ("Izquierdo", "Left"),
    "darkcraft.ajustes.hombro.centro": ("En medio", "Centre"),
    "darkcraft.ajustes.hombro.ayuda": ("Detrás de qué hombro va la cámara en tercera persona.",
                                       "Which shoulder the camera sits behind in third person."),
    "darkcraft.ajustes.distancia": ("Distancia: %s", "Distance: %s"),
    "darkcraft.ajustes.distancia.valor": ("%s bloques", "%s blocks"),
    "darkcraft.ajustes.distancia.ayuda": (
        "Lo lejos que va la cámara en tercera persona (se acerca sola si hay una pared detrás).",
        "How far back the camera sits in third person (it moves in by itself when there is a wall behind)."),
    "darkcraft.ajustes.mira": ("Punto de mira", "Crosshair"),
    "darkcraft.ajustes.mira.siempre": ("Siempre", "Always"),
    "darkcraft.ajustes.mira.al_mirar": ("Al apuntar", "When aiming"),
    "darkcraft.ajustes.mira.nunca": ("Nunca", "Never"),
    "darkcraft.ajustes.mira.ayuda": (
        "Cuándo se ve el punto de mira en tercera persona: siempre, al apuntar (con el arco, al golpear o al mirar a alguien "
        "que está al alcance) o nunca. En primera persona se ve siempre, salvo con «Nunca».",
        "When the crosshair shows in third person: always, when aiming (with a bow, when attacking or when looking at someone "
        "in reach) or never. In first person it always shows, unless set to Never."),
    "darkcraft.ajustes.controles": ("Controles…", "Controls…"),
    "darkcraft.ajustes.controles.ayuda": (
        "Las teclas. Las de fijar al enemigo y rodar están en el apartado «Dark Craft» (por defecto, el botón central del "
        "ratón y Alt izquierdo).",
        "Key bindings. Lock-on and roll are in the “Dark Craft” section (middle mouse button and Left Alt by default)."),
    "key.darkcraft.fijar": ("Fijar al enemigo", "Lock on"),
    "key.darkcraft.rodar": ("Rodar (sin dirección: paso atrás)", "Roll (no direction: backstep)"),
    "key.categories.darkcraft": ("Dark Craft", "Dark Craft"),
}

# las armas y lo del combate (los objetos, el maniqui y la pestana)
TEXTOS.update({
    "item.darkcraft.espada_larga": ("Espada larga", "Longsword"),
    "item.darkcraft.katana": ("Katana", "Katana"),
    "item.darkcraft.daga": ("Daga", "Dagger"),
    "item.darkcraft.mandoble": ("Mandoble", "Zweihänder"),
    "item.darkcraft.lanza": ("Lanza", "Spear"),
    "item.darkcraft.hacha": ("Hacha de guerra", "Bearded Axe"),
    "item.darkcraft.maza": ("Maza de pestañas", "Flanged Mace"),
    "item.darkcraft.escudo": ("Escudo de caballero", "Knight's Shield"),
    "item.darkcraft.cuchilla": ("Cuchilla de carnicero", "Butcher's Cleaver"),
    "item.darkcraft.hoz": ("Hoz", "Sickle"),
    "item.darkcraft.garrote": ("Garrote claveteado", "Nailed Club"),
    "item.darkcraft.antorcha_brea": ("Antorcha de brea", "Pitch Torch"),
    "item.darkcraft.horca": ("Horca", "Pitchfork"),
    "item.darkcraft.ballesta": ("Ballesta", "Crossbow"),
    "item.darkcraft.arco_largo": ("Arco largo", "Longbow"),
    "item.darkcraft.flecha": ("Flecha de guerra", "War Arrow"),
    "item.darkcraft.virote": ("Virote", "Crossbow Bolt"),
    # (parte 13f1) las del verdugo y el carcelero
    "item.darkcraft.hacha_verdugo": ("Hacha de verdugo", "Executioner's Axe"),
    "item.darkcraft.espada_verdugo": ("Espada de verdugo", "Executioner's Sword"),
    "item.darkcraft.porra": ("Porra herrada", "Iron-banded Cudgel"),
    "item.darkcraft.bracamarte": ("Bracamarte", "Falchion"),
    "item.darkcraft.farol_carcelero": ("Farol de carcelero", "Jailer's Lantern"),
    # (parte 13h1) la del caballero gigante
    "item.darkcraft.alabarda": ("Alabarda", "Halberd"),
    "item.darkcraft.guadana": ("Guadaña del Segador", "Reaper's Scythe"),
    "entity.darkcraft.proyectil": ("Flecha", "Arrow"),
    # (parte 13e2) lo que tiran los tiradores: "fue abatido por..."
    "death.attack.darkcraft.disparo": ("%1$s fue abatido por %2$s", "%1$s was shot by %2$s"),
    "death.attack.darkcraft.disparo.item": ("%1$s fue abatido por %2$s con %3$s", "%1$s was shot by %2$s using %3$s"),
    "item.darkcraft.maniqui": ("Maniquí de prácticas", "Training Dummy"),
    "entity.darkcraft.maniqui": ("Maniquí de prácticas", "Training Dummy"),
    "itemGroup.darkcraft.armas": ("Dark Craft · Armas", "Dark Craft · Weapons"),
})

# los danos de los efectos de las armas (parte 13a5): su mensaje de muerte (solo y con quien fue)
DANOS = {
    "hemorragia": (("%1$s se ha desangrado", "%1$s bled out"),
                   ("%1$s se ha desangrado por %2$s", "%1$s was bled out by %2$s")),
    "veneno": (("%1$s ha muerto envenenado", "%1$s was poisoned to death"),
               ("%1$s ha muerto envenenado por %2$s", "%1$s was poisoned to death by %2$s")),
    "congelacion": (("%1$s ha muerto congelado", "%1$s froze to death"),
                    ("%1$s ha muerto congelado por %2$s", "%1$s was frozen to death by %2$s")),
    "quemadura": (("%1$s ha ardido hasta morir", "%1$s burned to death"),
                  ("%1$s ha ardido hasta morir por %2$s", "%1$s was burned to death by %2$s")),
}
for _n, (_solo, _con) in DANOS.items():
    TEXTOS["death.attack.darkcraft." + _n] = _solo
    TEXTOS["death.attack.darkcraft." + _n + ".player"] = _con


def danos():
    """Los tipos de dano de los efectos (`data/darkcraft/damage_type/<nombre>.json`: sin escalar con la dificultad) y en las
    etiquetas del juego que no los para la armadura ni empujan (sin quitar lo que ya hay en ellas: el pantano de sangre)."""
    datos = os.path.join(RAIZ, "src", "main", "resources", "data")
    d = os.path.join(datos, "darkcraft", "damage_type")
    os.makedirs(d, exist_ok=True)
    for n in DANOS:
        with open(os.path.join(d, n + ".json"), "w", encoding="utf-8") as f:
            json.dump({"message_id": "darkcraft." + n, "scaling": "never", "exhaustion": 0.0}, f, indent=2)
            f.write("\n")
    # (parte 13e2) lo que tiran los tiradores: como sus golpes, escala con la dificultad; es un proyectil
    with open(os.path.join(d, "disparo.json"), "w", encoding="utf-8") as f:
        json.dump({"message_id": "darkcraft.disparo", "scaling": "when_caused_by_living_non_player", "exhaustion": 0.1}, f, indent=2)
        f.write("\n")
    ruta = os.path.join(datos, "minecraft", "tags", "damage_type", "is_projectile.json")
    t = {"replace": False, "values": []}
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            t = json.load(f)
    if "darkcraft:disparo" not in t["values"]:
        t["values"].append("darkcraft:disparo")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(t, f, indent=2)
        f.write("\n")
    for etiqueta in ("bypasses_armor", "no_impact"):
        ruta = os.path.join(datos, "minecraft", "tags", "damage_type", etiqueta + ".json")
        t = {"replace": False, "values": []}
        if os.path.exists(ruta):
            with open(ruta, encoding="utf-8") as f:
                t = json.load(f)
        for n in DANOS:
            if "darkcraft:" + n not in t["values"]:
                t["values"].append("darkcraft:" + n)
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(t, f, indent=2)
            f.write("\n")

PREFIJOS = ("darkcraft.ajustes.", "key.darkcraft.", "key.categories.darkcraft", "subtitles.darkcraft.combate.")


def textos(es, en):
    for nombre, d in (("es_es", es), ("en_us", en)):
        ruta = os.path.join(ASSETS, "lang", nombre + ".json")
        viejo = {}
        if os.path.exists(ruta):
            with open(ruta, encoding="utf-8") as f:
                viejo = json.load(f)
        viejo = {k: v for k, v in viejo.items() if not k.startswith(PREFIJOS) and k not in TEXTOS}
        viejo.update(d)
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(viejo.items())), f, indent=2)
            f.write("\n")


# ------------------------------------------------------------------ los dibujos

N = 64          # el tamano del dibujo
SS = 4          # muestras por pixel en cada eje


def _rejilla():
    """Las coordenadas de cada muestra, centradas (en pixeles del dibujo: -32..32)."""
    k = (np.arange(N * SS) + 0.5) / SS - N / 2
    x, y = np.meshgrid(k, k)
    return x, -y


def _reducir(a):
    """De las muestras a los pixeles (la media de cada SS x SS)."""
    return a.reshape(N, SS, N, SS, *a.shape[2:]).mean(axis=(1, 3))


def _capa(fondo, color, alfa):
    """Pone una capa (color y alfa en cada muestra) encima de lo que hay (premultiplicado)."""
    alfa = np.clip(alfa, 0, 1)[..., None]
    return fondo * (1 - alfa) + np.concatenate([np.broadcast_to(np.array(color, float), alfa.shape[:-1] + (3,)) * alfa, alfa], -1)


def _guardar(nombre, premul):
    p = _reducir(premul)
    a = p[..., 3:4]
    rgb = np.where(a > 1e-4, p[..., :3] / np.maximum(a, 1e-4), 0)
    img = np.concatenate([rgb, a], -1)
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(GUI, nombre + ".png"))
    with open(os.path.join(GUI, nombre + ".png.mcmeta"), "w", encoding="utf-8") as f:
        json.dump({"texture": {"blur": True, "clamp": True}}, f, indent=2)
        f.write("\n")


def _suave(d, ancho):
    """1 dentro (d < 0) y 0 fuera, con el borde suave de 'ancho' pixeles."""
    return np.clip(0.5 - d / ancho, 0, 1)


def mira():
    """El punto de mira: un punto blanco y un aro partido en cuatro (los huecos arriba, abajo y a los lados), con un borde
    oscuro y suave para que se vea sobre lo claro."""
    x, y = _rejilla()
    r = np.hypot(x, y)
    ang = np.degrees(np.arctan2(y, x)) % 90
    hueco = np.minimum(ang, 90 - ang) < 16          # a menos de 16 grados de un eje
    aro = np.abs(r - 15.5) - 1.3                    # el aro, de 2,6 de grueso
    aro = np.where(hueco, np.maximum(aro, 0.8), aro)
    punto = r - 2.4
    lo = np.zeros(x.shape + (4,))
    sombra = np.maximum(_suave(np.minimum(aro, punto) - 1.6, 2.2) * 0.42, 0)
    lo = _capa(lo, (0.02, 0.02, 0.03), sombra)
    lo = _capa(lo, (1.0, 0.97, 0.9), _suave(aro, 1.0) * 0.92)
    lo = _capa(lo, (1.0, 0.98, 0.92), _suave(punto, 1.0))
    _guardar("mira", lo)


def fijar():
    """La marca del enemigo fijado (como en Elden Ring): un punto blanco con su brillo alrededor y una sombra suave detras."""
    x, y = _rejilla()
    r = np.hypot(x, y)
    lo = np.zeros(x.shape + (4,))
    lo = _capa(lo, (0.0, 0.0, 0.0), 0.52 * np.exp(-(r / 11.0) ** 2))
    lo = _capa(lo, (1.0, 0.96, 0.86), 0.62 * np.exp(-(np.maximum(r - 4.5, 0) / 7.5) ** 2))
    lo = _capa(lo, (1.0, 0.99, 0.95), _suave(r - 6.0, 1.2))
    # un aro fino y tenue alrededor
    lo = _capa(lo, (1.0, 0.95, 0.85), _suave(np.abs(r - 13.0) - 0.7, 1.0) * 0.5)
    _guardar("fijar", lo)


# ------------------------------------------------------------------ las particulas de la sangre

PART = os.path.join(ASSETS, "textures", "particle")


def particulas():
    """Las gotas de sangre (4 dibujos de 8 x 8: una gota redonda con su brillo, de tamanos distintos) y las manchas del suelo (3
    de 16 x 16: una salpicadura irregular con gotitas alrededor), y sus `particles/*.json`."""
    os.makedirs(PART, exist_ok=True)
    rng = np.random.default_rng(77)
    for k, r in enumerate((1.4, 1.9, 2.4, 3.0)):
        n = 8 * SS
        c = (np.arange(n) + 0.5) / SS - 4
        x, y = np.meshgrid(c, c)
        d = np.hypot(x * (1.0 + 0.15 * k % 2), y)
        a = np.clip(r - d + 0.5, 0, 1)
        lum = 0.55 + 0.25 * np.clip(1 - np.hypot(x + r * 0.35, y + r * 0.35) / (r * 0.55), 0, 1)
        col = np.stack([lum * 0.62, lum * 0.04, lum * 0.05, a], -1)
        img = col.reshape(8, SS, 8, SS, 4).mean(axis=(1, 3))
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(PART, f"sangre_{k}.png"))
    for k in range(3):
        n = 16 * SS
        c = (np.arange(n) + 0.5) / SS - 8
        x, y = np.meshgrid(c, c)
        ang = np.arctan2(y, x)
        borde = 4.2 + 1.2 * np.sin(ang * 3 + k) + 0.8 * np.sin(ang * 7 + 2 * k) + 0.5 * np.sin(ang * 11 + k * 3)
        a = np.clip(borde - np.hypot(x, y) + 0.5, 0, 1)
        for _ in range(7):
            gx, gy, gr = rng.uniform(-7, 7), rng.uniform(-7, 7), rng.uniform(0.4, 1.0)
            a = np.maximum(a, np.clip(gr - np.hypot(x - gx, y - gy) + 0.5, 0, 1))
        lum = 0.45 + 0.12 * np.clip(1 - np.hypot(x, y) / 6, 0, 1)
        col = np.stack([lum * 0.55, lum * 0.03, lum * 0.04, a * 0.92], -1)
        img = col.reshape(16, SS, 16, SS, 4).mean(axis=(1, 3))
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(PART, f"mancha_sangre_{k}.png"))
    # las chispas del metal (8 x 8): un punto blanco amarillento con su halo naranja
    for k, r in enumerate((0.9, 1.3)):
        n = 8 * SS
        c = (np.arange(n) + 0.5) / SS - 4
        x, y = np.meshgrid(c, c)
        d = np.hypot(x, y)
        nucleo = np.clip(r - d + 0.5, 0, 1)
        halo = np.clip(1 - d / (r * 2.6), 0, 1) ** 1.6
        a = np.maximum(nucleo, halo * 0.55)
        col = np.stack([np.full_like(d, 1.0), 0.62 + 0.36 * nucleo, 0.22 + 0.7 * nucleo, a], -1)
        img = col.reshape(8, SS, 8, SS, 4).mean(axis=(1, 3))
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(PART, f"chispa_metal_{k}.png"))
    pj = os.path.join(ASSETS, "particles")
    os.makedirs(pj, exist_ok=True)
    for nombre, tex in (("sangre", [f"darkcraft:sangre_{k}" for k in range(4)]),
                        ("mancha_sangre", [f"darkcraft:mancha_sangre_{k}" for k in range(3)]),
                        ("chispa_metal", [f"darkcraft:chispa_metal_{k}" for k in range(2)])):
        with open(os.path.join(pj, nombre + ".json"), "w", encoding="utf-8") as f:
            json.dump({"textures": tex}, f, indent=2)
            f.write("\n")


# ------------------------------------------------------------------ los sonidos

SR = 44100


def _env(n, ataque, caida):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(ataque, 1e-4)) * np.exp(-np.maximum(0, t - ataque) / caida)


def _banda(y, f0, f1):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [f0, f1], btype="band", fs=SR, output="sos"), y)


def _barrido(rng, dur, f_ini, f_fin, ancho=0.6):
    """Ruido que pasa por un filtro que se mueve de f_ini a f_fin (un silbido: el aire que corta la hoja)."""
    from scipy.signal import butter, sosfilt
    n = int(dur * SR)
    ruido = rng.standard_normal(n)
    out = np.zeros(n)
    trozos = 24
    for k in range(trozos):
        a, b = k * n // trozos, (k + 1) * n // trozos
        f = f_ini * (f_fin / f_ini) ** (k / (trozos - 1))
        sos = butter(2, [f * (1 - ancho / 2), f * (1 + ancho / 2)], btype="band", fs=SR, output="sos")
        out[a:b] = sosfilt(sos, ruido[max(0, a - 2000):b])[-(b - a):]
    return out


def _norma(y, pico=0.85):
    return y / max(1e-9, np.max(np.abs(y))) * pico


def sonido_tajo(rng, fuerte=False):
    dur = 0.42 if fuerte else 0.3
    y = _barrido(rng, dur, 2600 if not fuerte else 1700, 520 if not fuerte else 330)
    n = len(y)
    t = np.arange(n) / SR
    pico = 0.42 if fuerte else 0.38
    env = np.exp(-((t / dur - pico) ** 2) / (2 * (0.16 if fuerte else 0.13) ** 2))
    y = y * env
    if fuerte:
        y += 0.35 * _banda(rng.standard_normal(n), 90, 260) * env
    return _norma(y, 0.8)


def sonido_carne(rng):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    golpe = np.sin(2 * np.pi * (95 - 40 * t) * t) * _env(n, 0.002, 0.07)
    tajo = _banda(rng.standard_normal(n), 400, 3200) * _env(n, 0.001, 0.035)
    chof = _banda(rng.standard_normal(n), 600, 1400) * _env(n, 0.01, 0.12) * (1 + 0.6 * np.sin(2 * np.pi * 23 * t))
    return _norma(golpe * 1.0 + tajo * 0.7 + chof * 0.45, 0.9)


def sonido_madera(rng):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    tono = sum(a * np.sin(2 * np.pi * f * t) * _env(n, 0.001, d) for f, a, d in ((210, 1.0, 0.09), (470, 0.6, 0.06), (930, 0.35, 0.04)))
    paja = _banda(rng.standard_normal(n), 2500, 9000) * _env(n, 0.003, 0.11) * (rng.random(n) < 0.25)
    golpe = _banda(rng.standard_normal(n), 120, 900) * _env(n, 0.001, 0.03)
    return _norma(tono * 0.8 + paja * 0.9 + golpe * 0.6, 0.85)


def _campana(n, parciales, rng, desafina=0.004):
    """Un metal que suena: parciales inarmonicos (frecuencia, fuerza, caida) con un poco de batido."""
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f, a, d in parciales:
        f2 = f * (1 + rng.uniform(-desafina, desafina))
        y += a * np.sin(2 * np.pi * f2 * t + rng.uniform(0, 6.3)) * _env(n, 0.0008, d) * (1 + 0.08 * np.sin(2 * np.pi * 5.5 * t))
    return y


def sonido_bloquear(rng):
    """La espada que para un golpe: el choque (ruido muy corto) y el metal que suena un poco."""
    n = int(0.7 * SR)
    f0 = rng.uniform(480, 560)
    metal = _campana(n, [(f0, 1.0, 0.22), (f0 * 2.63, 0.7, 0.16), (f0 * 4.27, 0.5, 0.09), (f0 * 6.9, 0.35, 0.05)], rng)
    choque = _banda(rng.standard_normal(n), 1500, 9000) * _env(n, 0.0005, 0.012)
    golpe = _banda(rng.standard_normal(n), 100, 700) * _env(n, 0.001, 0.03)
    return _norma(metal * 0.7 + choque * 1.0 + golpe * 0.6, 0.9)


def sonido_desvio(rng):
    """El desvio: un choque seco y un metal claro que suena largo, con el aire de la hoja que aparta el golpe."""
    n = int(1.2 * SR)
    f0 = rng.uniform(1250, 1400)
    metal = _campana(n, [(f0, 1.0, 0.55), (f0 * 2.02, 0.45, 0.32), (f0 * 3.1, 0.3, 0.16), (f0 * 0.5, 0.25, 0.4)], rng, 0.002)
    choque = _banda(rng.standard_normal(n), 2500, 11000) * _env(n, 0.0004, 0.01)
    aire = np.zeros(n)
    a = _barrido(rng, 0.25, 3000, 900)
    aire[:len(a)] = a * np.hanning(len(a))
    return _norma(metal * 0.6 + choque * 1.0 + aire * 0.35, 0.9)


def sonido_guardia_rota(rng):
    """La guardia rota: un golpe grave contra el metal, que cruje y suena grave y sucio."""
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    f0 = rng.uniform(210, 240)
    metal = _campana(n, [(f0, 1.0, 0.3), (f0 * 2.4, 0.8, 0.2), (f0 * 5.1, 0.5, 0.1), (f0 * 7.7, 0.3, 0.06)], rng, 0.01)
    crujido = _banda(rng.standard_normal(n), 300, 4000) * _env(n, 0.001, 0.09) * (rng.random(n) < 0.35)
    golpe = np.sin(2 * np.pi * (70 - 25 * t) * t) * _env(n, 0.002, 0.12)
    return _norma(metal * 0.6 + crujido * 0.8 + golpe * 0.9, 0.95)


def sonido_rodar(rng):
    """Rodar: el roce de la ropa y la cota y dos golpes sordos contra el suelo (los hombros y los pies)."""
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    roce = _banda(rng.standard_normal(n), 900, 5000) * np.exp(-((t - 0.22) ** 2) / (2 * 0.1 ** 2))
    cota = _banda(rng.standard_normal(n), 4000, 11000) * (rng.random(n) < 0.04) * np.exp(-((t - 0.25) ** 2) / (2 * 0.12 ** 2))
    y = roce * 0.5 + cota * 0.6
    for t0, a in ((0.12, 1.0), (0.42, 0.8)):
        k = int(t0 * SR)
        m = n - k
        tt = np.arange(m) / SR
        y[k:] += a * (np.sin(2 * np.pi * (85 - 30 * tt) * tt) * _env(m, 0.003, 0.05)
                      + 0.4 * _banda(rng.standard_normal(m), 150, 900) * _env(m, 0.001, 0.03))
    return _norma(y, 0.75)


def sonido_sangrado(rng):
    """La hemorragia: un golpe sordo y humedo y el chorro (ruido que salpica, con gotas)."""
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    golpe = np.sin(2 * np.pi * (70 - 30 * t) * t) * _env(n, 0.003, 0.09)
    chorro = _banda(rng.standard_normal(n), 500, 3500) * _env(n, 0.01, 0.25) * (1 + 0.5 * np.sin(2 * np.pi * 17 * t))
    gotas = _banda(rng.standard_normal(n), 1500, 6000) * (rng.random(n) < 0.02) * _env(n, 0.05, 0.35)
    return _norma(golpe * 0.9 + chorro * 0.6 + gotas * 0.8, 0.9)


def sonido_veneno(rng):
    """El veneno: un silbido que burbujea."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    silbido = _banda(rng.standard_normal(n), 2500, 7000) * _env(n, 0.05, 0.3)
    burbujas = np.zeros(n)
    for _ in range(14):
        k = int(rng.uniform(0.02, 0.7) * SR)
        m = min(n - k, int(0.04 * SR))
        tt = np.arange(m) / SR
        f = rng.uniform(300, 900)
        burbujas[k:k + m] += np.sin(2 * np.pi * (f + 4000 * tt) * tt) * np.exp(-tt / 0.012)
    return _norma(silbido * 0.5 + burbujas * 0.8, 0.75)


def sonido_paso_atras(rng):
    """El paso atras: el roce de las botas en el suelo y un golpe flojo al caer."""
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    roce = _banda(rng.standard_normal(n), 700, 3500) * np.exp(-((t - 0.12) ** 2) / (2 * 0.05 ** 2))
    y = roce * 0.6
    k = int(0.3 * SR)
    m = n - k
    tt = np.arange(m) / SR
    y[k:] += np.sin(2 * np.pi * (95 - 30 * tt) * tt) * _env(m, 0.002, 0.04) * 0.8
    return _norma(y, 0.6)


def sonido_critico(rng):
    """El golpe critico (parte 13b3): un golpe hondo y pesado, el crujido y la carne que se abre, humedo y largo."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    golpe = np.sin(2 * np.pi * (62 - 24 * t) * t) * _env(n, 0.002, 0.14)
    sub = np.sin(2 * np.pi * 38 * t) * _env(n, 0.004, 0.2)
    crujido = _banda(rng.standard_normal(n), 900, 4200) * _env(n, 0.001, 0.05) * (rng.random(n) < 0.45)
    carne = _banda(rng.standard_normal(n), 300, 1500) * _env(n, 0.012, 0.22) * (1 + 0.7 * np.sin(2 * np.pi * 19 * t))
    gotas = _banda(rng.standard_normal(n), 1400, 5200) * (rng.random(n) < 0.015) * _env(n, 0.08, 0.3)
    return _norma(golpe * 1.0 + sub * 0.6 + crujido * 0.55 + carne * 0.65 + gotas * 0.7, 0.95)


def sonido_desclavar(rng):
    """Sacar la hoja (parte 13b3): el roce humedo de la carne a lo largo de la hoja y el chasquido al salir."""
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    roce = _banda(rng.standard_normal(n), 500, 2600) * np.exp(-((t - 0.16) ** 2) / (2 * 0.07 ** 2)) \
        * (1 + 0.8 * np.sin(2 * np.pi * 27 * t))
    metal = _barrido(rng, 0.6, 3200, 1500, ancho=0.3) * np.exp(-((t - 0.18) ** 2) / (2 * 0.06 ** 2))
    k = int(0.26 * SR)
    m = n - k
    tt = np.arange(m) / SR
    chas = np.zeros(n)
    chas[k:] = _banda(rng.standard_normal(m), 700, 3000) * _env(m, 0.001, 0.05)
    gotas = _banda(rng.standard_normal(n), 1500, 6000) * (rng.random(n) < 0.012) * _env(n, 0.2, 0.25)
    return _norma(roce * 0.8 + metal * 0.25 + chas * 0.6 + gotas * 0.6, 0.85)


def sonido_llamarada(rng):
    """El antorchazo (parte 13d2): la llama que corta el aire, un rugido grave que pasa (ruido que baja de 1.400 a 260 Hz) con
    el chisporroteo de los trapos ardiendo."""
    dur = 0.55
    n = int(dur * SR)
    t = np.arange(n) / SR
    pasa = _barrido(rng, dur, 1400, 260, ancho=0.9) * np.exp(-((t / dur - 0.42) ** 2) / (2 * 0.17 ** 2))
    rugido = _banda(rng.standard_normal(n), 60, 260) * np.exp(-((t / dur - 0.45) ** 2) / (2 * 0.2 ** 2))
    chispas = _banda(rng.standard_normal(n), 2500, 9000) * (rng.random(n) < 0.012) * _env(n, 0.02, 0.4)
    return _norma(pasa * 0.9 + rugido * 0.7 + chispas * 0.9, 0.8)


def sonido_quemadura(rng):
    """Prenderse fuego (parte 13d2): el golpe sordo de la llama que prende ("fuum"), el siseo y el chisporroteo que sigue."""
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    prende = _banda(rng.standard_normal(n), 90, 700) * _env(n, 0.012, 0.16)
    siseo = _banda(rng.standard_normal(n), 3000, 9000) * _env(n, 0.03, 0.35) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
    chispas = _banda(rng.standard_normal(n), 1800, 7000) * (rng.random(n) < 0.02) * _env(n, 0.05, 0.6)
    return _norma(prende * 1.0 + siseo * 0.35 + chispas * 0.8, 0.85)


def sonido_encocar(rng):
    """Coger una flecha de la aljaba y encocarla (parte 13e2; suena al empezar: coge a los 0,38 y encoca a los 0,92): el roce de
    las plumas contra el cuero, los astiles que chocan unos con otros al sacarla y el clic de la culata en la cuerda."""
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    plumas = _banda(rng.standard_normal(n), 1800, 6500) * np.exp(-((t - 0.45) ** 2) / (2 * 0.07 ** 2))
    astiles = np.zeros(n)
    for _ in range(8):
        k = int(rng.uniform(0.36, 0.56) * SR)
        m = min(n - k, int(0.03 * SR))
        tt = np.arange(m) / SR
        astiles[k:k + m] += np.sin(2 * np.pi * rng.uniform(900, 1900) * tt) * np.exp(-tt / 0.005) * rng.uniform(0.4, 1.0)
    k = int(0.91 * SR)
    m = n - k
    clic = np.zeros(n)
    clic[k:] = _banda(rng.standard_normal(m), 1500, 7000) * _env(m, 0.0005, 0.007)
    return _norma(plumas * 0.35 + astiles * 0.7 + clic * 0.9, 0.55)


def sonido_arco_tensar(rng):
    """Tensar el arco largo (parte 13e2): el crujido de la madera de tejo que se dobla (golpecitos cada vez mas seguidos, por las
    resonancias de la madera) y la cuerda que se estira; lo que tarda en tensar del todo (0,8 s) y se queda."""
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    pulsos = np.zeros(n)
    tt = 0.06
    while tt < 0.82:
        pulsos[int(tt * SR)] += rng.uniform(0.4, 1.0)
        tt += 1.0 / (35.0 + 190.0 * (tt / 0.82) ** 1.5)
    crujido = _banda(pulsos, 330, 470) * 1.0 + _banda(pulsos, 820, 1100) * 0.7 + _banda(pulsos, 1900, 2500) * 0.35
    sube = np.clip(t / 0.8, 0, 1) ** 1.3 * np.exp(-np.maximum(0, t - 0.82) / 0.05)
    cuerda = _banda(rng.standard_normal(n), 250, 900) * sube * 0.25
    return _norma(crujido * sube + cuerda, 0.6)


def sonido_arco_soltar(rng):
    """Soltar (parte 13e2): el golpe seco de la cuerda que se para en el arco, su zumbido grave y corto y el aire de la flecha que
    sale."""
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    golpe = np.sin(2 * np.pi * (150 - 60 * t) * t) * _env(n, 0.001, 0.05)
    f0 = rng.uniform(88, 102)
    zumbido = (np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * 2 * f0 * t) + 0.25 * np.sin(2 * np.pi * 3 * f0 * t)) \
        * _env(n, 0.002, 0.11) * (1 + 0.3 * np.sin(2 * np.pi * 12 * t))
    chasquido = _banda(rng.standard_normal(n), 1500, 6000) * _env(n, 0.0005, 0.01)
    aire = np.zeros(n)
    a = _barrido(rng, 0.22, 2600, 900)
    aire[:len(a)] = a * np.hanning(len(a))
    return _norma(golpe * 0.9 + zumbido * 0.6 + chasquido * 0.7 + aire * 0.45, 0.9)


def sonido_flecha_vuelo(rng):
    """Una flecha que pasa cerca (parte 13e2): el silbido que se acerca agudo y se va grave y el aleteo de las plumas."""
    dur = 0.5
    n = int(dur * SR)
    t = np.arange(n) / SR
    pasa = _barrido(rng, dur, rng.uniform(3000, 3600), rng.uniform(900, 1200), ancho=0.5)
    env = np.exp(-((t / dur - 0.4) ** 2) / (2 * 0.13 ** 2))
    plumas = 1 + 0.35 * np.sin(2 * np.pi * rng.uniform(150, 210) * t)
    return _norma(pasa * env * plumas, 0.7)


def sonido_flecha_carne(rng):
    """Una flecha que se clava en carne (parte 13e2): un golpe sordo y corto, el desgarro humedo y el astil que vibra un poco."""
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    golpe = np.sin(2 * np.pi * (115 - 50 * t) * t) * _env(n, 0.001, 0.035)
    humedo = _banda(rng.standard_normal(n), 400, 1800) * _env(n, 0.003, 0.06) * (1 + 0.6 * np.sin(2 * np.pi * 25 * t))
    astil = np.sin(2 * np.pi * rng.uniform(280, 340) * t) * _env(n, 0.002, 0.07) * (1 + 0.5 * np.sin(2 * np.pi * 31 * t))
    return _norma(golpe * 1.0 + humedo * 0.6 + astil * 0.25, 0.9)


def sonido_flecha_madera(rng):
    """Una flecha que se clava en madera o en la tierra (parte 13e2): el golpe seco ("toc") y el astil que se queda vibrando."""
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    toc = sum(a * np.sin(2 * np.pi * f * t) * _env(n, 0.0007, d) for f, a, d in ((rng.uniform(290, 330), 1.0, 0.04),
                                                                                    (rng.uniform(700, 760), 0.6, 0.025),
                                                                                    (1500, 0.3, 0.015)))
    golpe = _banda(rng.standard_normal(n), 200, 2500) * _env(n, 0.0005, 0.01)
    vibra = np.sin(2 * np.pi * rng.uniform(120, 150) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * t)) * _env(n, 0.01, 0.2)
    return _norma(toc * 0.9 + golpe * 0.7 + vibra * 0.45, 0.85)


def sonido_flecha_piedra(rng):
    """Una flecha contra la piedra (parte 13e2): la punta de hierro que pica ("clac"), un poco de metal y el astil que rebota."""
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    clac = _banda(rng.standard_normal(n), 2000, 9500) * _env(n, 0.0004, 0.008)
    f0 = rng.uniform(2300, 2800)
    metal = _campana(n, [(f0, 1.0, 0.05), (f0 * 1.8, 0.5, 0.03)], rng)
    madera = np.zeros(n)
    k = int(rng.uniform(0.05, 0.09) * SR)
    m = n - k
    madera[k:] = _banda(rng.standard_normal(m), 300, 1300) * _env(m, 0.001, 0.02)
    return _norma(clac * 1.0 + metal * 0.25 + madera * 0.5, 0.8)


def sonido_flecha_escudo(rng):
    """Una flecha parada con el escudo o la guardia (parte 13e2): el golpe hueco y la flecha que rebota y cae."""
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    hueco = (np.sin(2 * np.pi * rng.uniform(170, 200) * t) + 0.5 * np.sin(2 * np.pi * rng.uniform(400, 440) * t)) * _env(n, 0.001, 0.06)
    golpe = _banda(rng.standard_normal(n), 150, 2500) * _env(n, 0.0006, 0.015)
    cae = np.zeros(n)
    for t0 in (rng.uniform(0.22, 0.28), rng.uniform(0.34, 0.4)):
        k = int(t0 * SR)
        m = n - k
        cae[k:] += _banda(rng.standard_normal(m), 600, 3000) * _env(m, 0.0006, 0.012) * rng.uniform(0.3, 0.6)
    return _norma(hueco * 0.9 + golpe * 0.8 + cae * 0.6, 0.85)


def sonido_ballesta_disparo(rng):
    """El disparo de la ballesta (parte 13e2b): el golpe seco y fuerte de la verga de acero que se para (mas fuerte y mas agudo que
    el del arco), su zumbido metalico, el chasquido de la nuez que suelta y el aire del virote."""
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    golpe = np.sin(2 * np.pi * (190 - 80 * t) * t) * _env(n, 0.0008, 0.04)
    chasquido = _banda(rng.standard_normal(n), 1800, 8000) * _env(n, 0.0004, 0.008)
    f0 = rng.uniform(420, 470)
    acero = _campana(n, [(f0, 1.0, 0.12), (f0 * 2.31, 0.5, 0.07), (f0 * 3.7, 0.25, 0.04)], rng, 0.003)
    f1 = rng.uniform(70, 82)
    zumbido = (np.sin(2 * np.pi * f1 * t) + 0.4 * np.sin(2 * np.pi * 2 * f1 * t)) * _env(n, 0.002, 0.08) \
        * (1 + 0.4 * np.sin(2 * np.pi * 15 * t))
    aire = np.zeros(n)
    a = _barrido(rng, 0.18, 3200, 1100)
    aire[:len(a)] = a * np.hanning(len(a))
    return _norma(golpe * 1.0 + chasquido * 0.8 + acero * 0.35 + zumbido * 0.5 + aire * 0.4, 0.95)


def sonido_ballesta_tensar(rng):
    """Tirar de la cuerda de la ballesta (parte 13e2b; de los 0,85 a los 1,55 de armarla): la verga de acero que cruje y la
    cuerda que roza por el tablero, a tirones (las manos tiran tres veces), cada vez mas duro."""
    n = int(0.75 * SR)
    t = np.arange(n) / SR
    tirones = np.zeros(n)
    for t0, a in ((0.02, 0.7), (0.24, 0.85), (0.46, 1.0)):
        tirones += a * np.exp(-((t - t0 - 0.09) ** 2) / (2 * 0.06 ** 2))
    roce = _banda(rng.standard_normal(n), 600, 2800) * tirones * (1 + 0.5 * np.sin(2 * np.pi * 37 * t))
    pulsos = np.zeros(n)
    tt = 0.03
    while tt < 0.7:
        pulsos[int(tt * SR)] += rng.uniform(0.3, 1.0)
        tt += 1.0 / (40.0 + 120.0 * tt)
    crujido = (_banda(pulsos, 520, 700) + 0.6 * _banda(pulsos, 1300, 1700)) * tirones
    return _norma(roce * 0.45 + crujido * 0.8, 0.55)


def sonido_ballesta_nuez(rng):
    """La cuerda que queda en la nuez (parte 13e2b): el clac del hueso y el hierro de la llave que se cierra."""
    n = int(0.35 * SR)
    clac = _banda(rng.standard_normal(n), 1200, 6000) * _env(n, 0.0004, 0.01)
    f0 = rng.uniform(1700, 1950)
    hierro = _campana(n, [(f0, 1.0, 0.03), (f0 * 1.6, 0.5, 0.02)], rng)
    golpe = np.sin(2 * np.pi * rng.uniform(260, 300) * np.arange(n) / SR) * _env(n, 0.0006, 0.02)
    return _norma(clac * 0.9 + hierro * 0.4 + golpe * 0.6, 0.7)


def sonido_arrastre(rng):
    """El arma arrastrando por el suelo (parte 13f2a: el arrastre del verdugo): el hierro que rasca la piedra a tirones (se pega
    y salta: el roce agudo con su chirrido) y algun golpe sordo de la cabeza del hacha al botar. Medio segundo; suena cada cuarto
    de segundo mientras arrastra, asi se solapan."""
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    # (a tirones: el roce sube y baja de 18 a 30 veces por segundo, al azar)
    tir = np.zeros(n)
    tt = 0.0
    while tt < 0.5:
        k = int(tt * SR)
        largo = int(rng.uniform(0.018, 0.045) * SR)
        tir[k:k + largo] += rng.uniform(0.5, 1.0) * np.hanning(largo)[:max(0, min(largo, n - k))]
        tt += rng.uniform(0.025, 0.055)
    roce = _banda(rng.standard_normal(n), 1800, 7000) * tir
    f0 = rng.uniform(2300, 2700)
    chirrido = np.sin(2 * np.pi * (f0 + 300 * np.sin(2 * np.pi * 7 * t)) * t) * tir * 0.35
    grave = _banda(rng.standard_normal(n), 120, 600) * tir * 0.6
    bote = np.zeros(n)
    k = int(rng.uniform(0.1, 0.35) * SR)
    m = n - k
    bote[k:] = np.sin(2 * np.pi * rng.uniform(140, 170) * t[:m]) * _env(m, 0.001, 0.03)
    return _norma(roce * 0.7 + chirrido + grave + bote * 0.5, 0.6) * _env(n, 0.02, 0.35)


SONIDOS = {
    "combate.tajo": ("Tajo de espada", "Sword swings", [("tajo_1", lambda r: sonido_tajo(r)), ("tajo_2", lambda r: sonido_tajo(r)),
                                                        ("tajo_3", lambda r: sonido_tajo(r))]),
    "combate.tajo_fuerte": ("Tajo fuerte", "Heavy swing", [("tajo_fuerte_1", lambda r: sonido_tajo(r, True)),
                                                           ("tajo_fuerte_2", lambda r: sonido_tajo(r, True))]),
    "combate.golpe_carne": ("Golpe de espada", "Sword hits", [("golpe_carne_1", sonido_carne), ("golpe_carne_2", sonido_carne),
                                                              ("golpe_carne_3", sonido_carne)]),
    "combate.golpe_madera": ("Golpe al maniquí", "Dummy hit", [("golpe_madera_1", sonido_madera), ("golpe_madera_2", sonido_madera)]),
    "combate.bloquear": ("Golpe parado", "Attack blocked", [("bloquear_1", sonido_bloquear), ("bloquear_2", sonido_bloquear),
                                                           ("bloquear_3", sonido_bloquear)]),
    "combate.desvio": ("Golpe desviado", "Attack parried", [("desvio_1", sonido_desvio), ("desvio_2", sonido_desvio)]),
    "combate.guardia_rota": ("Guardia rota", "Guard broken", [("guardia_rota_1", sonido_guardia_rota)]),
    "combate.rodar": ("Rueda por el suelo", "Rolls", [("rodar_1", sonido_rodar), ("rodar_2", sonido_rodar)]),
    "combate.paso_atras": ("Salta hacia atrás", "Backsteps", [("paso_atras_1", sonido_paso_atras)]),
    "combate.sangrado": ("Hemorragia", "Hemorrhage", [("sangrado_1", sonido_sangrado), ("sangrado_2", sonido_sangrado)]),
    "combate.veneno": ("Envenenado", "Poisoned", [("veneno_1", sonido_veneno)]),
    "combate.critico": ("Golpe crítico", "Critical hit", [("critico_1", sonido_critico), ("critico_2", sonido_critico)]),
    "combate.desclavar": ("Arranca el arma", "Weapon pulled out", [("desclavar_1", sonido_desclavar)]),
    # (parte 13d2: al final, asi los de antes salen con las mismas semillas)
    "combate.llamarada": ("Antorchazo", "Torch swing", [("llamarada_1", sonido_llamarada), ("llamarada_2", sonido_llamarada)]),
    "combate.quemadura": ("Prende fuego", "Set ablaze", [("quemadura_1", sonido_quemadura)]),
    # (parte 13e2: el arco y las flechas; al final, como siempre)
    "combate.encocar": ("Encoca una flecha", "Arrow nocked", [("encocar_1", sonido_encocar), ("encocar_2", sonido_encocar)]),
    "combate.arco_tensar": ("Tensa el arco", "Bow drawn", [("arco_tensar_1", sonido_arco_tensar),
                                                           ("arco_tensar_2", sonido_arco_tensar)]),
    "combate.arco_soltar": ("Dispara una flecha", "Arrow loosed", [("arco_soltar_1", sonido_arco_soltar),
                                                                   ("arco_soltar_2", sonido_arco_soltar)]),
    "combate.flecha_vuelo": ("Pasa una flecha", "Arrow whizzes by", [("flecha_vuelo_1", sonido_flecha_vuelo),
                                                                     ("flecha_vuelo_2", sonido_flecha_vuelo),
                                                                     ("flecha_vuelo_3", sonido_flecha_vuelo)]),
    "combate.flecha_carne": ("Flecha clavada", "Arrow hits", [("flecha_carne_1", sonido_flecha_carne),
                                                              ("flecha_carne_2", sonido_flecha_carne)]),
    "combate.flecha_madera": ("Flecha clavada", "Arrow sticks", [("flecha_madera_1", sonido_flecha_madera),
                                                                 ("flecha_madera_2", sonido_flecha_madera)]),
    "combate.flecha_piedra": ("Flecha contra la piedra", "Arrow clatters", [("flecha_piedra_1", sonido_flecha_piedra),
                                                                            ("flecha_piedra_2", sonido_flecha_piedra)]),
    "combate.flecha_escudo": ("Flecha parada", "Arrow blocked", [("flecha_escudo_1", sonido_flecha_escudo),
                                                                ("flecha_escudo_2", sonido_flecha_escudo)]),
    # (parte 13e2b: la ballesta; al final, como siempre)
    "combate.ballesta_disparo": ("Dispara una ballesta", "Crossbow fires", [("ballesta_disparo_1", sonido_ballesta_disparo),
                                                                            ("ballesta_disparo_2", sonido_ballesta_disparo)]),
    "combate.ballesta_tensar": ("Arma una ballesta", "Crossbow spanned", [("ballesta_tensar_1", sonido_ballesta_tensar),
                                                                          ("ballesta_tensar_2", sonido_ballesta_tensar)]),
    "combate.ballesta_nuez": ("La ballesta queda armada", "Crossbow cocked", [("ballesta_nuez_1", sonido_ballesta_nuez)]),
    # (parte 13f2a: el arrastre del verdugo; al final, como siempre)
    "combate.arrastre": ("Arrastra el arma por el suelo", "Weapon scrapes the ground", [("arrastre_1", sonido_arrastre),
                                                                                        ("arrastre_2", sonido_arrastre)]),
}


def sonidos(es, en):
    import subprocess
    import tempfile
    import wave
    salida = os.path.join(ASSETS, "sounds", "combate")
    os.makedirs(salida, exist_ok=True)
    sj_ruta = os.path.join(ASSETS, "sounds.json")
    sj = {}
    if os.path.exists(sj_ruta):
        with open(sj_ruta, encoding="utf-8") as f:
            sj = {k: v for k, v in json.load(f).items() if k not in SONIDOS}
    semilla = 7700
    for evento, (sub_es, sub_en, ficheros) in SONIDOS.items():
        lista = []
        for nombre, fn in ficheros:
            semilla += 1
            y = fn(np.random.default_rng(semilla))
            with tempfile.TemporaryDirectory() as tmp:
                wav = os.path.join(tmp, "s.wav")
                with wave.open(wav, "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(SR)
                    w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
                # (bitexact: el mismo sonido sale siempre en el mismo fichero)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "5",
                                "-fflags", "+bitexact", "-flags:a", "+bitexact", os.path.join(salida, nombre + ".ogg")],
                               check=True)
            lista.append({"name": "darkcraft:combate/" + nombre, "attenuation_distance": 24})
        clave = "subtitles.darkcraft." + evento
        sj[evento] = {"subtitle": clave, "sounds": lista}
        es[clave], en[clave] = sub_es, sub_en
    with open(sj_ruta, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(sj.items())), f, indent=2)
        f.write("\n")

# ------------------------------------------------------------------ el maniqui de practicas

MODELOS = os.path.join(ASSETS, "models")


def _caja(a, b, lados, tapas=None):
    """Un elemento de a a b (pixeles) con la textura `lados` en los lados y `tapas` arriba y abajo."""
    caras = {}
    for n in ("north", "south", "east", "west"):
        caras[n] = {"texture": "#" + lados}
    for n in ("up", "down"):
        caras[n] = {"texture": "#" + (tapas or lados)}
    return {"from": list(a), "to": list(b), "faces": caras}


def diana():
    """La diana del pecho del maniqui (`textures/block/maniqui_diana.png`, 128 x 128): arpillera con su trama, tres anillos rojos
    y crema pintados encima, gastados y con tajos de los golpes, y el borde deshilachado."""
    n = 128
    rng = np.random.default_rng(4242)
    y, x = np.mgrid[0:n, 0:n].astype(float) + 0.5
    # la arpillera: hilos de 4 pixeles que van por encima y por debajo
    hx, hy = (x // 4).astype(int), (y // 4).astype(int)
    encima = ((hx + hy) % 2 == 0)
    fx, fy = (x % 4) / 4, (y % 4) / 4
    hilo = np.where(encima, np.sin(fy * np.pi), np.sin(fx * np.pi))
    ruido = rng.normal(0, 1, (n // 4 + 1, n // 4 + 1))[hy, hx]
    base = np.array([0.56, 0.45, 0.31])
    col = base[None, None, :] * (0.78 + 0.22 * hilo[..., None] + 0.05 * ruido[..., None])
    # los anillos
    r = np.hypot(x - n / 2, y - n / 2) / (n / 2)
    th = np.arctan2(y - n / 2, x - n / 2)
    r = r + (0.010 * np.sin(th * 3 + 1.0) + 0.006 * np.sin(th * 7 + 2.0)) * (r > 0.1)
    rojo, crema = np.array([0.58, 0.10, 0.08]), np.array([0.86, 0.80, 0.66])
    pintura = np.full((n, n, 3), np.nan)
    for r0, r1, c in ((0, 0.17, rojo), (0.17, 0.35, crema), (0.35, 0.54, rojo), (0.54, 0.72, crema), (0.72, 0.86, rojo)):
        dentro = (r >= r0) & (r < r1)
        pintura[dentro] = c
    pintado = ~np.isnan(pintura[..., 0])
    # gastada: la pintura deja ver la trama y falta a manchas
    gasto = rng.random((n // 8 + 1, n // 8 + 1))[(y // 8).astype(int), (x // 8).astype(int)]
    alfa = np.where(pintado, 0.88 - 0.25 * hilo * (1 - encima) - 0.45 * (gasto > 0.86), 0.0)
    pintura = np.nan_to_num(pintura)
    col = col * (1 - alfa[..., None]) + pintura * alfa[..., None]
    # los tajos de los golpes: rayas finas oscuras con su labio claro
    for _ in range(7):
        cx, cy = rng.uniform(20, 108, 2)
        ang = rng.uniform(-0.9, 0.9) + (np.pi / 2 if rng.random() < 0.3 else 0)
        largo = rng.uniform(14, 34)
        ux, uy = np.cos(ang), np.sin(ang)
        t = (x - cx) * ux + (y - cy) * uy
        d = -(x - cx) * uy + (y - cy) * ux
        en = (np.abs(t) < largo / 2) & (np.abs(d) < 1.2 * (1 - (2 * np.abs(t) / largo) ** 2) + 0.2)
        col[en] *= 0.35
        labio = (np.abs(t) < largo / 2) & (d > 0.8) & (d < 2.2)
        col[labio] = col[labio] * 0.8 + 0.2
    # el borde: deshilachado
    borde = np.minimum(np.minimum(x, n - x), np.minimum(y, n - y))
    fleco = borde < 3 + 3 * rng.random((n, n)) * ((x.astype(int) + y.astype(int)) % 3 == 0)
    col[fleco] *= 0.72
    img = np.dstack([np.clip(col, 0, 1), np.ones((n, n))])
    Image.fromarray((img * 255).astype(np.uint8), "RGBA").save(
        os.path.join(ASSETS, "textures", "block", "maniqui_diana.png"))


def maniqui():
    """El modelo del maniqui de practicas (`models/entity/maniqui.json`, lo dibuja client/combate/DibujoManiqui con la
    entidad; el frente al norte) y el de su objeto (el mismo, pequeno): el poste de roble con los pies en cruz, el cuerpo de
    paja atado con dos cuerdas y un parche de lona roja en el pecho (la diana), el travesano de los brazos con un manojo de paja
    en cada punta y la cabeza de saco atada al cuello. Unos 30 pixeles de alto (1,9 bloques)."""
    import sys
    sys.path.insert(0, os.path.join(RAIZ, "tools", "bloques"))
    import bloques as B
    els = [
        _caja((7.2, 1.5, 7.2), (8.8, 24.5, 8.8), "poste", "poste_tapa"),
        _caja((3.0, 0.0, 7.2), (13.0, 1.5, 8.8), "poste", "poste_tapa"),
        _caja((7.2, 0.0, 3.0), (8.8, 1.5, 13.0), "poste", "poste_tapa"),
        _caja((4.0, 10.0, 5.0), (12.0, 22.0, 11.0), "paja", "paja_tapa"),
        _caja((3.7, 12.6, 4.7), (12.3, 13.6, 11.3), "cuerda"),
        _caja((3.7, 18.6, 4.7), (12.3, 19.6, 11.3), "cuerda"),
        _caja((6.0, 14.0, 4.8), (10.0, 18.0, 5.0), "diana"),
        _caja((-1.5, 19.2, 7.3), (17.5, 20.8, 8.7), "poste", "poste_tapa"),
        _caja((-1.0, 17.0, 6.6), (1.6, 21.6, 9.4), "paja", "paja_tapa"),
        _caja((14.4, 17.0, 6.6), (17.0, 21.6, 9.4), "paja", "paja_tapa"),
        _caja((5.0, 23.0, 5.4), (11.0, 29.0, 10.6), "saco"),
        _caja((5.7, 22.3, 6.1), (10.3, 23.3, 9.9), "cuerda"),
        _caja((7.4, 29.0, 7.4), (8.6, 30.2, 8.6), "poste", "poste_tapa"),
    ]
    # el parche solo por delante (las demas caras quedan tapadas por la paja)
    els[6]["faces"] = {"north": {"texture": "#diana", "uv": [0, 0, 16, 16]}, "east": {"texture": "#diana", "uv": [0, 0, 0.4, 16]},
                       "west": {"texture": "#diana", "uv": [15.6, 0, 16, 16]}, "up": {"texture": "#diana", "uv": [0, 0, 16, 0.4]},
                       "down": {"texture": "#diana", "uv": [0, 15.6, 16, 16]}}
    b = "darkcraft:block/"
    modelo = {"parent": "minecraft:block/block",
              "textures": {"poste": b + "madera_roble_poste", "poste_tapa": b + "madera_roble_poste_tapa",
                           "paja": b + "fardo_paja_lado", "paja_tapa": b + "fardo_paja_tapa", "cuerda": b + "cuerda_trenzada",
                           "diana": b + "maniqui_diana", "saco": b + "saco", "particle": b + "fardo_paja_lado"},
              "elements": els}
    B.j(os.path.join(MODELOS, "entity", "maniqui.json"), modelo)
    objeto = {"parent": "darkcraft:entity/maniqui", "gui_light": "side",
              "display": {"gui": {"rotation": [25, 210, 0], "translation": [0, -3.3, 0], "scale": [0.36, 0.36, 0.36]},
                          "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.22, 0.22, 0.22]},
                          "fixed": {"rotation": [0, 180, 0], "translation": [0, -3.3, 0], "scale": [0.36, 0.36, 0.36]},
                          "thirdperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 1.5, 1.5],
                                                    "scale": [0.22, 0.22, 0.22]},
                          "thirdperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 1.5, 1.5],
                                                   "scale": [0.22, 0.22, 0.22]},
                          "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0],
                                                    "scale": [0.26, 0.26, 0.26]},
                          "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0],
                                                   "scale": [0.26, 0.26, 0.26]}}}
    B.j(os.path.join(MODELOS, "item", "maniqui.json"), objeto)


def main():
    os.makedirs(GUI, exist_ok=True)
    es, en = {}, {}
    sonidos(es, en)
    for k, (a, b) in TEXTOS.items():
        es[k], en[k] = a, b
    textos(es, en)
    mira()
    fijar()
    particulas()
    diana()
    maniqui()
    danos()
    print("combate: %d textos, mira.png, fijar.png, la sangre, el maniqui y %d sonidos" % (len(es), sum(len(v[2]) for v in SONIDOS.values())))


if __name__ == "__main__":
    main()
