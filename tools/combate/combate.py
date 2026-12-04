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
    "darkcraft.ajustes.distancia": ("Distancia de la cámara: %s", "Camera distance: %s"),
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
        "Las teclas. La de fijar al enemigo está en el apartado «Dark Craft» (por defecto, el botón central del ratón).",
        "Key bindings. Lock-on is in the “Dark Craft” section (middle mouse button by default)."),
    "key.darkcraft.fijar": ("Fijar al enemigo", "Lock on"),
    "key.categories.darkcraft": ("Dark Craft", "Dark Craft"),
}

PREFIJOS = ("darkcraft.ajustes.", "key.darkcraft.", "key.categories.darkcraft")


def textos():
    for i, nombre in enumerate(("es_es", "en_us")):
        ruta = os.path.join(ASSETS, "lang", nombre + ".json")
        viejo = {}
        if os.path.exists(ruta):
            with open(ruta, encoding="utf-8") as f:
                viejo = json.load(f)
        viejo = {k: v for k, v in viejo.items() if not k.startswith(PREFIJOS)}
        viejo.update({k: v[i] for k, v in TEXTOS.items()})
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


def main():
    os.makedirs(GUI, exist_ok=True)
    textos()
    mira()
    fijar()
    print("combate: %d textos, mira.png y fijar.png" % len(TEXTOS))


if __name__ == "__main__":
    main()
