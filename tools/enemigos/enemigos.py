"""Lo de los enemigos que no es su cuerpo (partes 13b y 13c): los textos (los nombres en los idiomas y el mensaje de muerte), el
dibujo de los objetos de invocarlos, los dibujos de las particulas de la ceniza, el tipo de dano de sus golpes, el dibujo de las
runas (la moneda) y sus sonidos (la ceniza, los pasos con la cota de malla y con las placas); y, de paso, el cuerpo y las
animaciones de cada uno (el soldado hueco: `hueco.py`, `hueco_mov.py`, `hueco_pelea.py`; el caballero acorazado: `caballero.py`,
`caballero_mov.py`; el aldeano enloquecido: `aldeano.py`, `aldeano_mov.py`; los tiradores: `tirador.py`, `tirador_mov.py`; el
verdugo y el carcelero: `verdugo.py`, `verdugo_mov.py`, `carcelero.py`, `carcelero_mov.py`; el perro de guerra: `perro.py`,
`perro_mov.py`, y sus ruidos, que se hacen con lo de `tools/fauna/fauna.py`).

    python3 tools/enemigos/enemigos.py            # todo
    python3 tools/enemigos/enemigos.py --textos   # solo los textos
"""
import json
import math
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")
sys.path.insert(0, AQUI)

TEXTOS = {
    "entity.darkcraft.soldado_hueco": ("Soldado hueco", "Hollow Soldier"),
    "item.darkcraft.invocar_soldado_hueco": ("Invocar un soldado hueco", "Summon a Hollow Soldier"),
    "entity.darkcraft.caballero_acorazado": ("Caballero acorazado", "Armored Knight"),
    "entity.darkcraft.caballero_acorazado.capitan": ("Capitán de los caballeros", "Knight Captain"),
    "item.darkcraft.invocar_caballero_acorazado": ("Invocar un caballero acorazado", "Summon an Armored Knight"),
    "entity.darkcraft.aldeano_enloquecido": ("Aldeano enloquecido", "Maddened Villager"),
    "item.darkcraft.invocar_aldeano_enloquecido": ("Invocar un aldeano enloquecido", "Summon a Maddened Villager"),
    "entity.darkcraft.ballestero_hueco": ("Ballestero hueco", "Hollow Crossbowman"),
    "item.darkcraft.invocar_ballestero_hueco": ("Invocar un ballestero hueco", "Summon a Hollow Crossbowman"),
    "entity.darkcraft.arquero_hueco": ("Arquero hueco", "Hollow Archer"),
    "item.darkcraft.invocar_arquero_hueco": ("Invocar un arquero hueco", "Summon a Hollow Archer"),
    "entity.darkcraft.verdugo": ("Verdugo", "Executioner"),
    "item.darkcraft.invocar_verdugo": ("Invocar un verdugo", "Summon an Executioner"),
    "entity.darkcraft.carcelero": ("Carcelero", "Jailer"),
    "item.darkcraft.invocar_carcelero": ("Invocar un carcelero", "Summon a Jailer"),
    "entity.darkcraft.perro_guerra": ("Perro de guerra", "War Hound"),
    "item.darkcraft.invocar_perro_guerra": ("Invocar un perro de guerra", "Summon a War Hound"),
    "entity.darkcraft.caballero_gigante": ("Caballero gigante", "Giant Knight"),
    "item.darkcraft.invocar_caballero_gigante": ("Invocar un caballero gigante", "Summon a Giant Knight"),
    # (parte 13i1) los minijefes: el Segador
    "entity.darkcraft.segador": ("El Segador", "The Reaper"),
    "item.darkcraft.invocar_segador": ("Invocar al Segador", "Summon the Reaper"),
    "itemGroup.darkcraft.enemigos": ("Dark Craft · Enemigos", "Dark Craft · Enemies"),
    # el mensaje de muerte de los golpes de los enemigos (parte 13b2: "el nombre y todo del mod")
    "death.attack.darkcraft.enemigo": ("%1$s cayó ante %2$s", "%1$s fell to %2$s"),
    "death.attack.darkcraft.enemigo.item": ("%1$s cayó ante %2$s y su %3$s", "%1$s fell to %2$s and their %3$s"),
}
PREFIJOS = ("subtitles.darkcraft.enemigos.",)


def textos(es, en):
    for k, (a, b) in TEXTOS.items():
        es[k], en[k] = a, b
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


# ------------------------------------------------------------------ el objeto de invocar

def icono_hueco():
    """El dibujo del objeto (32 x 32): la cabeza del soldado hueco, el capacete con su ala, la cofia de malla y los ojos que
    brillan en la sombra."""
    n = 32
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    img = np.zeros((n, n, 4))
    cx = 16.0
    # la cofia (malla): una cabeza ovalada y los hombros
    cab = ((X - cx) / 7.2) ** 2 + ((Y - 17.5) / 8.0) ** 2 < 1
    hom = (Y > 24) & (np.abs(X - cx) < 4 + (Y - 24) * 1.6)
    malla = cab | hom
    anillo = ((np.floor(X / 2) + np.floor(Y / 2)) % 2 == 0)
    base = np.where(anillo[..., None], [88, 90, 95], [58, 60, 64])
    img[malla, :3] = base[malla]
    img[malla, 3] = 255
    # la cara hundida (oscura) y los ojos
    cara = ((X - cx) / 4.6) ** 2 + ((Y - 18.5) / 5.0) ** 2 < 1
    img[cara, :3] = [40, 33, 28]
    for ox in (-2.4, 2.4):
        d = np.hypot((X - cx - ox) / 1.4, (Y - 17.6) / 0.8)
        o = d < 1.0
        img[o, :3] = np.where((d[o] < 0.55)[..., None], [255, 236, 170], [236, 128, 30])
    boca = (np.abs(X - cx) < 2.2) & (np.abs(Y - 21.6) < 0.6)
    img[boca, :3] = [150, 138, 110]
    img[boca & (np.floor(X) % 2 == 0), :3] = [60, 40, 34]
    # el capacete: la copa y el ala
    copa = ((X - cx) / 7.6) ** 2 + ((Y - 13.2) / 7.5) ** 2 < 1
    copa &= Y < 13.2
    ala = (np.abs(X - cx) < 15.0 - np.abs(Y - 13.3) * 3) & (np.abs(Y - 13.8) < 1.3)
    casco = copa | ala
    luz = np.clip(1.15 - (X - 9) / 20 - (Y - 6) / 30, 0.6, 1.25)
    img[casco, :3] = (np.array([84, 87, 92])[None, :] * luz[casco][:, None])
    img[casco, 3] = 255
    oxido = casco & (((X * 7 + Y * 13) % 11) < 2)
    img[oxido, :3] = [110, 62, 34]
    canto = ala & (Y > 14.2)
    img[canto, :3] = [46, 47, 50]
    # el borde oscuro de todo
    from scipy import ndimage
    dentro = img[..., 3] > 0
    borde = ndimage.binary_dilation(dentro) & ~dentro
    img[borde, :3] = [20, 18, 18]
    img[borde, 3] = 255
    ruta = os.path.join(ASSETS, "textures", "item", "invocar_soldado_hueco.png")
    Image.fromarray(img.astype(np.uint8), "RGBA").save(ruta)
    modelo = {"parent": "minecraft:item/generated", "textures": {"layer0": "darkcraft:item/invocar_soldado_hueco"}}
    with open(os.path.join(ASSETS, "models", "item", "invocar_soldado_hueco.json"), "w", encoding="utf-8") as f:
        json.dump(modelo, f, indent=2)
        f.write("\n")


def icono_caballero():
    """El dibujo del objeto de invocar al caballero acorazado (32 x 32): el almete de frente (la cupula de acero con su arista, la
    vista en dos rendijas con los ojos que brillan detras, el ventalle con sus agujeros, el gorjal) y el penacho rojo del capitan."""
    n = 32
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    img = np.zeros((n, n, 4))
    cx = 16.0
    # el yelmo: una cupula y la parte de abajo que se estrecha hacia la barbilla
    cup = ((X - cx) / 8.6) ** 2 + ((Y - 15.0) / 9.6) ** 2 < 1
    cup &= Y < 22.0
    bar = (np.abs(X - cx) < 8.6 - (Y - 15.0) * 0.55) & (Y >= 15.0) & (Y < 25.0)
    gor = (np.abs(X - cx) < 9.5 + (Y - 25.0) * 1.5) & (Y >= 24.5) & (Y < 30.0)
    yelmo = cup | bar
    luz = np.clip(1.25 - (X - 10.0) / 16.0 - (Y - 8.0) / 34.0, 0.55, 1.35)
    acero = np.array([112, 118, 126])
    img[yelmo, :3] = acero[None, :] * luz[yelmo][:, None]
    img[yelmo, 3] = 255
    # el brillo de la cupula (arriba a la izquierda: suave) y la arista del medio
    brillo = np.exp(-(((X - 12.0) / 2.6) ** 2 + ((Y - 9.6) / 3.6) ** 2)) * yelmo
    img[..., :3] += brillo[..., None] * np.array([70.0, 72.0, 74.0])
    arista = yelmo & (np.abs(X - cx) < 0.6) & (Y < 15.5)
    img[arista, :3] = [168, 173, 180]
    # la vista: dos rendijas oscuras con los ojos que brillan
    for y0 in (14.2, 16.6):
        r = yelmo & (np.abs(Y - y0) < 0.7) & (np.abs(X - cx) < 6.4) & (np.abs(X - cx) > 0.6)
        img[r, :3] = [18, 16, 16]
    for ox in (-2.8, 2.8):
        d = np.hypot((X - cx - ox) / 1.2, (Y - 15.4) / 0.6)
        o = yelmo & (d < 1.0)
        img[o, :3] = np.where((d[o] < 0.5)[..., None], [255, 236, 170], [236, 128, 30])
    # el ventalle: los agujeros de respirar
    for k in range(-3, 4):
        for fila, y0 in enumerate((19.6, 21.6)):
            if fila == 1 and abs(k) > 2:
                continue
            h = yelmo & (np.hypot(X - cx - k * 1.7, Y - y0) < 0.55)
            img[h, :3] = [26, 24, 24]
    # el gorjal (dos launas)
    img[gor, :3] = np.where(((Y[gor] - 24.5) % 2.6 < 0.6)[..., None], [62, 64, 70], [96, 100, 108])
    img[gor, 3] = 255
    # el penacho: las crines rojas que salen del tubo de laton de lo alto y caen hacia un lado
    tubo = (np.abs(X - cx) < 1.1) & (Y >= 4.6) & (Y < 6.6)
    img[tubo, :3] = [176, 140, 64]
    img[tubo, 3] = 255
    for k in range(7):
        for j in range(40):
            t = j / 39.0
            x = cx + 0.3 * (k - 3) + 9.0 * t ** 1.6 + 0.35 * (k - 3) * t
            y = 4.6 - 3.2 * math.sin(math.pi * min(1.0, t * 1.6)) + 9.0 * t ** 2.2 + 0.25 * k * t
            xi, yi = int(x), int(y)
            if 0 <= xi < n and 0 <= yi < n and not yelmo[yi, xi]:
                img[yi, xi, :3] = [128 + 22 * (k % 3), 18 + 6 * (k % 2), 22]
                img[yi, xi, 3] = 255
    from scipy import ndimage
    dentro = img[..., 3] > 0
    borde = ndimage.binary_dilation(dentro) & ~dentro
    img[borde, :3] = [16, 14, 14]
    img[borde, 3] = 255
    ruta = os.path.join(ASSETS, "textures", "item", "invocar_caballero_acorazado.png")
    Image.fromarray(img.astype(np.uint8), "RGBA").save(ruta)
    modelo = {"parent": "minecraft:item/generated", "textures": {"layer0": "darkcraft:item/invocar_caballero_acorazado"}}
    with open(os.path.join(ASSETS, "models", "item", "invocar_caballero_acorazado.json"), "w", encoding="utf-8") as f:
        json.dump(modelo, f, indent=2)
        f.write("\n")


def _guardar_icono(img, nombre):
    from scipy import ndimage
    dentro = img[..., 3] > 0
    borde = ndimage.binary_dilation(dentro) & ~dentro
    img[borde, :3] = [16, 12, 10]
    img[borde, 3] = 255
    ruta = os.path.join(ASSETS, "textures", "item", nombre + ".png")
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA").save(ruta)
    modelo = {"parent": "minecraft:item/generated", "textures": {"layer0": "darkcraft:item/" + nombre}}
    with open(os.path.join(ASSETS, "models", "item", nombre + ".json"), "w", encoding="utf-8") as f:
        json.dump(modelo, f, indent=2)
        f.write("\n")


def _cara_hueca(img, X, Y, cx, cy, rx, ry):
    """La cara seca y oscura de un hueco con los ojos que brillan (en el hueco de la cofia o la capucha)."""
    cara = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 < 1
    piel = np.array([92, 78, 66]) * np.clip(1.1 - (X - cx + 3.0) / 14.0, 0.55, 1.1)[..., None]
    img[cara, :3] = piel[cara]
    img[cara, 3] = 255
    for ox in (-1.8, 1.8):
        cu = cara & (((X - cx - ox) / 1.4) ** 2 + ((Y - cy + 0.9) / 1.0) ** 2 < 1)
        img[cu, :3] = [26, 18, 14]
        o = cara & (((X - cx - ox) / 0.8) ** 2 + ((Y - cy + 0.9) / 0.55) ** 2 < 1)
        img[o, :3] = [255, 170, 40]
    boca = cara & (np.abs(X - cx) < 1.6) & (np.abs(Y - (cy + 2.6)) < 0.5)
    img[boca, :3] = [30, 16, 12]
    return cara


def icono_ballestero():
    """El dibujo del objeto de invocar al ballestero hueco (32 x 32): la cabeza con el bacinete en punta sobre la cofia de malla,
    la cara seca con los ojos que brillan y la ballesta cruzada delante."""
    n = 32
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    img = np.zeros((n, n, 4))
    cx, cy = 13.0, 15.5
    luz = np.clip(1.25 - (X - 8.0) / 18.0 - (Y - 8.0) / 40.0, 0.5, 1.3)
    # la cofia de malla (cabeza y esclavina) con su trama de anillos
    cof = ((X - cx) / 7.4) ** 2 + ((Y - cy - 1.0) / 8.4) ** 2 < 1
    cof |= (np.abs(X - cx) < 7.5 + (Y - 21.0) * 0.8) & (Y >= 21.0) & (Y < 28.5)
    malla = np.where(((X.astype(int) + 2 * Y.astype(int)) % 3) == 0, 0.7, 1.0)
    img[cof, :3] = (np.array([118, 120, 124])[None, :] * (luz * malla)[cof][:, None])
    img[cof, 3] = 255
    # el hueco de la cara y la cara
    hueco = ((X - cx) / 4.0) ** 2 + ((Y - 16.8) / 4.8) ** 2 < 1
    img[hueco & cof, :3] = [18, 14, 12]
    _cara_hueca(img, X, Y, cx, 16.9, 3.3, 4.0)
    # el bacinete: la cupula en punta
    cas = (Y < 13.0) & (Y > 2.0) & (np.abs(X - cx) < 7.6 * np.clip((Y - 2.0) / 9.0, 0, 1) ** 0.62)
    img[cas, :3] = np.array([92, 96, 104])[None, :] * luz[cas][:, None]
    img[cas, 3] = 255
    brillo = cas & (np.abs(X - (cx - 2.6 + (Y - 6.0) * 0.12)) < 0.7)
    img[brillo, :3] = [176, 182, 190]
    canto = cas & (Y > 12.0)
    img[canto, :3] = [140, 144, 150]
    oxido = cas & (((X - 16.5) / 1.6) ** 2 + ((Y - 9.5) / 1.2) ** 2 < 1)
    img[oxido, :3] = [128, 70, 36]
    # la ballesta: el tablero en diagonal y la verga de acero curvada
    tab = (np.abs((X - 18.0) - (Y - 24.0) * -1.0) < 1.3) & (X > 10.0) & (X < 29.5) & (Y > 14.0) & (Y < 31.0)
    img[tab, :3] = [112, 72, 40]
    img[tab, 3] = 255
    verga = np.abs(((X - 24.5) + (Y - 20.5)) / 1.4142 - 0.06 * (((X - 24.5) - (Y - 20.5)) / 1.4142) ** 2) < 0.9
    verga &= np.abs(((X - 24.5) - (Y - 20.5)) / 1.4142) < 8.0
    img[verga, :3] = [70, 74, 82]
    img[verga, 3] = 255
    nuez = ((X - 16.5) / 1.0) ** 2 + ((Y - 25.5) / 1.0) ** 2 < 1
    img[nuez, :3] = [214, 200, 170]
    _guardar_icono(img, "invocar_ballestero_hueco")


def icono_arquero():
    """El dibujo del objeto de invocar al arquero hueco (32 x 32): la cabeza en la capucha verde con la esclavina a picos, la cara
    seca con los ojos que brillan y el arco largo a un lado."""
    n = 32
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    img = np.zeros((n, n, 4))
    cx, cy = 13.0, 15.5
    luz = np.clip(1.25 - (X - 8.0) / 18.0 - (Y - 8.0) / 40.0, 0.5, 1.3)
    cap = ((X - cx) / 8.4) ** 2 + ((Y - cy) / 9.6) ** 2 < 1
    picos = 27.5 + 1.6 * np.abs(((X / 2.2) % 1.0) - 0.5)
    cap |= (np.abs(X - cx) < 8.8 + (Y - 21.0) * 0.9) & (Y >= 21.0) & (Y < picos)
    img[cap, :3] = np.array([58, 82, 48])[None, :] * luz[cap][:, None]
    img[cap, 3] = 255
    tr = cap & (((X.astype(int) + Y.astype(int)) % 3) == 0)
    img[tr, :3] *= 0.85
    hueco = ((X - cx) / 4.6) ** 2 + ((Y - 16.4) / 5.8) ** 2 < 1
    img[hueco & cap, :3] = [16, 14, 12]
    _cara_hueca(img, X, Y, cx, 16.8, 3.6, 4.6)
    # el arco largo: un arco de tejo de arriba abajo a la derecha, con su cuerda
    r = np.sqrt((X - 13.0) ** 2 + (Y - 16.0) ** 2)
    arco = (np.abs(r - 15.0) < 0.95) & (X > 24.0) & (Y > 1.5) & (Y < 30.5)
    img[arco, :3] = [150, 92, 46]
    img[arco, 3] = 255
    cuerda = (np.abs(X - 25.4) < 0.45) & (Y > 3.0) & (Y < 29.0)
    img[cuerda & ~arco, :3] = [200, 186, 150]
    img[cuerda & ~arco, 3] = 255
    puno = arco & (np.abs(Y - 16.0) < 1.8)
    img[puno, :3] = [70, 46, 30]
    _guardar_icono(img, "invocar_arquero_hueco")


def icono_aldeano():
    """El dibujo del objeto de invocar al aldeano enloquecido (32 x 32): la cabeza con la capucha roja, la cara palida y
    consumida con los ojos que brillan amarillos y la boca abierta gritando, y la antorcha encendida a un lado."""
    n = 32
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    img = np.zeros((n, n, 4))
    cx, cy = 13.5, 16.5
    # la capucha: una gota redonda con la esclavina que se abre abajo
    cap = ((X - cx) / 9.0) ** 2 + ((Y - cy) / 10.0) ** 2 < 1
    cap |= (np.abs(X - cx) < 9.5 + (Y - 22.0) * 0.9) & (Y >= 22.0) & (Y < 29.5)
    luz = np.clip(1.25 - (X - 8.0) / 18.0 - (Y - 8.0) / 40.0, 0.5, 1.3)
    tela = np.array([118, 46, 34])
    img[cap, :3] = tela[None, :] * luz[cap][:, None]
    img[cap, 3] = 255
    # la trama de la lana
    tr = cap & (((X.astype(int) + Y.astype(int)) % 3) == 0)
    img[tr, :3] *= 0.86
    # el hueco de la cara y la cara (palida, hundida)
    hueco = ((X - cx) / 5.2) ** 2 + ((Y - 17.2) / 6.6) ** 2 < 1
    img[hueco & cap, :3] = [20, 14, 12]
    cara = ((X - cx) / 4.4) ** 2 + ((Y - 17.6) / 5.8) ** 2 < 1
    piel = np.array([176, 150, 122]) * np.clip(1.15 - (X - 10.0) / 16.0, 0.6, 1.15)[..., None]
    img[cara, :3] = piel[cara]
    # las cuencas oscuras y los ojos que brillan
    for ox in (-2.0, 2.0):
        cu = cara & (((X - cx - ox) / 1.6) ** 2 + ((Y - 15.6) / 1.2) ** 2 < 1)
        img[cu, :3] = [60, 40, 34]
        o = cara & (((X - cx - ox) / 0.95) ** 2 + ((Y - 15.6) / 0.7) ** 2 < 1)
        img[o, :3] = [255, 214, 72]
    # la boca abierta (gritando), con los dientes de arriba
    boca = cara & (((X - cx) / 1.7) ** 2 + ((Y - 20.6) / 1.4) ** 2 < 1)
    img[boca, :3] = [34, 8, 8]
    dientes = boca & (Y < 19.9)
    img[dientes, :3] = [196, 180, 150]
    # la sangre de la comisura
    s_ = cara & (np.abs(X - (cx + 1.3)) < 0.5) & (Y > 21.0) & (Y < 23.0)
    img[s_, :3] = [120, 14, 14]
    # la antorcha: el palo, la cabeza de trapos y la llama
    palo = (np.abs(X - 26.5 + (Y - 30.0) * 0.12) < 0.9) & (Y > 13.0) & (Y < 31.0)
    img[palo, :3] = [92, 62, 38]
    img[palo, 3] = 255
    cabeza = ((X - 26.0) / 1.9) ** 2 + ((Y - 12.4) / 2.4) ** 2 < 1
    img[cabeza, :3] = [40, 30, 24]
    img[cabeza, 3] = 255
    llama = ((X - 26.0) / 3.0) ** 2 + ((Y - 7.0) / 5.4) ** 2 < 1
    llama &= ~cabeza
    nucleo = ((X - 26.0) / 1.6) ** 2 + ((Y - 8.2) / 3.0) ** 2 < 1
    img[llama, :3] = [236, 110, 24]
    img[llama & (Y > 6.5), :3] = [252, 168, 42]
    img[nucleo & llama, :3] = [255, 236, 150]
    img[llama, 3] = 255
    from scipy import ndimage
    dentro = img[..., 3] > 0
    borde = ndimage.binary_dilation(dentro) & ~dentro
    img[borde, :3] = [16, 12, 10]
    img[borde, 3] = 255
    ruta = os.path.join(ASSETS, "textures", "item", "invocar_aldeano_enloquecido.png")
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA").save(ruta)
    modelo = {"parent": "minecraft:item/generated", "textures": {"layer0": "darkcraft:item/invocar_aldeano_enloquecido"}}
    with open(os.path.join(ASSETS, "models", "item", "invocar_aldeano_enloquecido.json"), "w", encoding="utf-8") as f:
        json.dump(modelo, f, indent=2)
        f.write("\n")


def icono_verdugo():
    """El dibujo del objeto de invocar al verdugo (32 x 32): la capucha negra en punta con los dos agujeros donde arden los ojos, la
    esclavina rota sobre los hombros desnudos y la cabeza del hacha a un lado."""
    n = 32
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    img = np.zeros((n, n, 4))
    cx = 13.0
    luz = np.clip(1.25 - (X - 8.0) / 18.0 - (Y - 6.0) / 40.0, 0.5, 1.3)
    # los hombros desnudos
    hom = (np.abs(X - cx) < 10.5) & (Y > 24.0) & (((X - cx) / 11.0) ** 2 + ((Y - 33.0) / 9.5) ** 2 < 1)
    img[hom, :3] = np.array([150, 132, 112])[None, :] * luz[hom][:, None]
    img[hom, 3] = 255
    # la capucha: en punta arriba (algo echada atras) y redonda abajo, con la esclavina
    alto = (Y > 1.5) & (Y < 20.0)
    ancho = 7.6 * np.clip((Y - 1.5) / 11.0, 0, 1) ** 0.7
    cap = alto & (np.abs(X - cx - 0.6 * np.clip((10.0 - Y) / 8.0, 0, 1)) < ancho)
    jir = 26.0 + 1.4 * np.abs(np.sin(X * 1.7)) + 0.8 * np.sin(X * 0.9)
    esc = (np.abs(X - cx) < 7.8 + (Y - 18.0) * 1.1) & (Y >= 17.0) & (Y < jir)
    tela = cap | esc
    img[tela, :3] = np.array([42, 36, 36])[None, :] * luz[tela][:, None]
    img[tela, 3] = 255
    tr = tela & (((X.astype(int) + Y.astype(int)) % 3) == 0)
    img[tr, :3] *= 0.8
    # la costura de delante y la sangre
    cos = cap & (np.abs(X - cx) < 0.5) & (Y < 9.0)
    img[cos, :3] = [24, 20, 20]
    san = tela & (((X - 9.5) / 2.0) ** 2 + ((Y - 22.0) / 1.5) ** 2 < 1)
    img[san, :3] = [70, 14, 12]
    # los agujeros y los ojos que arden
    for ox in (-2.3, 2.3):
        h = cap & (((X - cx - ox) / 1.6) ** 2 + ((Y - 13.0 + 0.25 * ox * (X - cx - ox)) / 0.9) ** 2 < 1)
        img[h, :3] = [10, 6, 6]
        o = cap & (((X - cx - ox) / 0.9) ** 2 + ((Y - 13.0) / 0.55) ** 2 < 1)
        img[o, :3] = [255, 120, 30]
        o2 = cap & (((X - cx - ox) / 0.45) ** 2 + ((Y - 13.0) / 0.3) ** 2 < 1)
        img[o2, :3] = [255, 230, 160]
    # la cabeza del hacha (la hoja en media luna) a la derecha y el mango
    mango = (np.abs(X - 27.2) < 0.8) & (Y > 3.0) & (Y < 31.0)
    img[mango, :3] = [96, 66, 40]
    img[mango, 3] = 255
    hoja = (((X - 27.5) / 5.2) ** 2 + ((Y - 9.0) / 7.0) ** 2 < 1) & (X < 27.0) & (X > 21.0)
    img[hoja, :3] = np.array([150, 152, 158])[None, :] * luz[hoja][:, None]
    img[hoja, 3] = 255
    filo = hoja & (((X - 27.5) / 5.2) ** 2 + ((Y - 9.0) / 7.0) ** 2 > 0.72)
    img[filo, :3] = [205, 208, 214]
    san2 = hoja & (((X - 24.0) / 1.6) ** 2 + ((Y - 12.0) / 2.0) ** 2 < 1)
    img[san2, :3] = [110, 18, 14]
    _guardar_icono(img, "invocar_verdugo")


def icono_carcelero():
    """El dibujo del objeto de invocar al carcelero (32 x 32): la cofia de cuero con la cara seca y los ojos que brillan, y el farol
    encendido colgando a un lado."""
    n = 32
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    img = np.zeros((n, n, 4))
    cx, cy = 12.5, 15.5
    luz = np.clip(1.25 - (X - 8.0) / 18.0 - (Y - 8.0) / 40.0, 0.5, 1.3)
    cof = ((X - cx) / 7.6) ** 2 + ((Y - cy) / 8.8) ** 2 < 1
    cof |= (np.abs(X - cx) < 8.0 + (Y - 21.0) * 1.0) & (Y >= 21.0) & (Y < 28.5 + 0.8 * np.abs(np.sin(X * 1.3)))
    img[cof, :3] = np.array([112, 76, 48])[None, :] * luz[cof][:, None]
    img[cof, 3] = 255
    cos = cof & ((np.abs(X - cx) < 0.45) & (Y < 9.0) | (np.abs(Y - 24.2) < 0.45))
    img[cos, :3] = [60, 40, 26]
    tach = cof & (np.abs(Y - 26.0) < 0.6) & ((X.astype(int) % 3) == 0)
    img[tach, :3] = [200, 170, 90]
    hueco = ((X - cx) / 4.2) ** 2 + ((Y - 16.4) / 5.2) ** 2 < 1
    img[hueco & cof, :3] = [18, 14, 12]
    _cara_hueca(img, X, Y, cx, 16.6, 3.5, 4.3)
    # el farol: el aro, el tejadillo, las ventanas de cuerno encendidas y la reja
    aro = (np.abs(np.hypot(X - 26.0, Y - 9.6) - 1.4) < 0.5) & (Y < 10.0)
    img[aro, :3] = [70, 70, 76]
    img[aro, 3] = 255
    tej = (Y > 10.5) & (Y < 13.0) & (np.abs(X - 26.0) < (Y - 10.5) * 1.5 + 0.6)
    img[tej, :3] = [60, 60, 66]
    img[tej, 3] = 255
    cuerpo = (np.abs(X - 26.0) < 3.4) & (Y >= 13.0) & (Y < 22.0)
    img[cuerpo, :3] = [56, 56, 62]
    img[cuerpo, 3] = 255
    vent = (np.abs(X - 26.0) < 2.5) & (Y >= 14.0) & (Y < 21.0)
    g = np.clip(1.0 - np.hypot((X - 26.0) / 3.0, (Y - 17.6) / 4.5), 0, 1)
    img[vent, :3] = (np.array([200, 120, 40])[None, :] + np.array([55, 110, 120])[None, :] * g[vent][:, None])
    reja = vent & ((np.abs(X - 26.0) < 0.4) | (np.abs(Y - 17.5) < 0.4))
    img[reja, :3] = [48, 44, 44]
    base = (np.abs(X - 26.0) < 3.8) & (Y >= 22.0) & (Y < 23.2)
    img[base, :3] = [46, 46, 52]
    img[base, 3] = 255
    _guardar_icono(img, "invocar_carcelero")


def icono_perro():
    """El dibujo del objeto de invocar al perro de guerra (32 x 32): la cabeza de mastin de lado (atigrada, la cara negra, el ojo
    que brilla amarillo verdoso, los colmillos y la baba) y el collar con pinchos."""
    n = 32
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    img = np.zeros((n, n, 4))
    luz = np.clip(1.25 - (X - 6.0) / 22.0 - (Y - 6.0) / 30.0, 0.55, 1.3)
    # el cuello (abajo a la izquierda) y el craneo
    cuello = ((X - 9.0) / 7.5) ** 2 + ((Y - 24.0) / 8.0) ** 2 < 1
    craneo = ((X - 13.0) / 8.0) ** 2 + ((Y - 13.0) / 7.0) ** 2 < 1
    morro = (X > 16.0) & (X < 28.5) & (Y > 11.0) & (Y < 21.0) & (((X - 22.0) / 7.0) ** 4 + ((Y - 16.0) / 5.0) ** 4 < 1)
    oreja = ((X - 10.5) / 3.0) ** 2 + ((Y - 9.5 - 0.6 * (X - 10.5)) / 4.6) ** 2 < 1
    pelo = cuello | craneo | morro
    base = np.array([96, 74, 52])
    img[pelo, :3] = base[None, :] * luz[pelo][:, None]
    img[pelo, 3] = 255
    # el atigrado
    rayas = pelo & (np.sin(X * 1.3 + Y * 0.45) > 0.55)
    img[rayas, :3] *= 0.55
    # la cara negra (el morro) y la oreja
    careta = morro | (pelo & (X > 17.0))
    img[careta, :3] = np.array([34, 28, 24])[None, :] * luz[careta][:, None]
    img[oreja, :3] = [40, 32, 28]
    img[oreja, 3] = 255
    # la trufa, la boca abierta con los colmillos y la baba
    trufa = ((X - 28.0) / 1.6) ** 2 + ((Y - 13.5) / 1.4) ** 2 < 1
    img[trufa, :3] = [12, 10, 10]
    img[trufa, 3] = 255
    boca = (X > 18.5) & (X < 28.0) & (np.abs(Y - 18.6 - 0.1 * (X - 18.5)) < 1.1)
    img[boca, :3] = [90, 22, 20]
    for cx in (25.5, 21.5):
        col = (np.abs(X - cx) < 0.6) & (Y > 16.8) & (Y < 19.8)
        img[col, :3] = [225, 214, 180]
    baba = (np.abs(X - 23.5) < 0.5) & (Y > 20.0) & (Y < 24.0)
    img[baba, :3] = [150, 175, 60]
    img[baba, 3] = 255
    # el ojo que brilla
    ojo = ((X - 18.0) / 1.5) ** 2 + ((Y - 12.0) / 1.0) ** 2 < 1
    img[ojo, :3] = [190, 230, 60]
    ojo2 = ((X - 18.0) / 0.7) ** 2 + ((Y - 12.0) / 0.5) ** 2 < 1
    img[ojo2, :3] = [250, 255, 200]
    # el collar con pinchos
    collar = (np.abs(X - 9.0 - 0.18 * (Y - 22.0)) < 1.3) & (Y > 16.0) & (Y < 31.0)
    img[collar, :3] = [58, 40, 30]
    img[collar, 3] = 255
    for py in (18.5, 23.0, 27.5):
        pin = (np.abs(Y - py) < 0.7 * (1 - (X - 6.0) / 3.5)) & (X > 3.5) & (X < 7.5)
        img[pin, :3] = [150, 150, 156]
        img[pin, 3] = 255
    _guardar_icono(img, "invocar_perro_guerra")


def icono_segador():
    """El dibujo del objeto de invocar al Segador (32 x 32): el sombrero de paja de frente (la copa y el ala ancha), debajo el saco
    de arpillera con los dos ojos que arden y la boca cosida, y la hoja de la guadana que asoma por encima, a un lado."""
    n = 32
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    img = np.zeros((n, n, 4))
    cx = 16.0
    luz = np.clip(1.25 - (X - 8.0) / 20.0 - (Y - 6.0) / 34.0, 0.55, 1.3)
    # la hoja de la guadana (detras, arriba a la derecha: un arco que baja hacia la izquierda)
    r = np.hypot(X - 8.0, Y - 26.0)
    ang = np.degrees(np.arctan2(-(Y - 26.0), X - 8.0))
    hoja = (r > 18.0) & (r < 21.0 - 2.4 * np.clip((ang - 20.0) / 60.0, 0, 1)) & (ang > 18.0) & (ang < 82.0)
    img[hoja, :3] = np.array([118, 116, 110])[None, :] * luz[hoja][:, None]
    img[hoja & (r > 20.2 - 2.4 * np.clip((ang - 20.0) / 60.0, 0, 1))] = [190, 188, 180, 255]
    img[hoja, 3] = 255
    # el saco (la cabeza): la arpillera con su trama
    saco = ((X - cx) / 6.2) ** 2 + ((Y - 20.5) / 7.6) ** 2 < 1
    trama = (((X.astype(int) + Y.astype(int)) % 2) == 0)
    c_saco = np.where(trama[..., None], np.array([142, 116, 74]), np.array([112, 90, 56]))
    img[saco, :3] = c_saco[saco] * luz[saco][:, None]
    img[saco, 3] = 255
    # la sombra del ala sobre el saco
    sombra = saco & (Y < 17.5)
    img[sombra, :3] *= 0.45
    # los ojos que arden y su resplandor
    for ox in (cx - 2.6, cx + 2.6):
        d = np.hypot((X - ox) / 1.5, (Y - 17.0) / 1.2)
        res = saco & (d < 2.4)
        img[res, :3] = img[res, :3] * 0.6 + np.array([180, 70, 10]) * 0.4
        img[d < 1.0, :3] = [255, 150, 40]
        img[d < 0.55, :3] = [255, 236, 170]
        img[d < 1.0, 3] = 255
        # la sangre que cae
        reg = (np.abs(X - ox) < 0.5) & (Y > 18.0) & (Y < 22.5 + (ox > cx) * 1.5)
        img[reg & saco, :3] = [70, 10, 8]
    # la boca cosida
    boca = saco & (np.abs(Y - 23.6) < 0.5) & (np.abs(X - cx) < 3.2)
    img[boca, :3] = [30, 20, 12]
    for k in range(-3, 4, 2):
        pun = saco & (np.abs(X - cx - k) < 0.5) & (np.abs(Y - 23.6) < 1.3)
        img[pun, :3] = [200, 180, 130]
    # la cuerda del cuello
    cue = (np.abs(Y - 27.6) < 0.8) & (np.abs(X - cx) < 4.6)
    img[cue, :3] = [128, 108, 70]
    img[cue, 3] = 255
    # el sombrero de paja: la copa y el ala (la trenza en bandas) y la cinta
    copa = (np.abs(X - cx) < 4.2 - 0.25 * np.clip(9.0 - Y, 0, 9)) & (Y > 4.0) & (Y < 14.0)
    ala = (((X - cx) / 15.0) ** 2 + ((Y - 14.2) / 2.6) ** 2 < 1)
    paja = copa | ala
    banda = (np.floor(Y * 1.6) % 2 == 0)
    c_paja = np.where(banda[..., None], np.array([206, 176, 108]), np.array([176, 146, 84]))
    img[paja, :3] = c_paja[paja] * luz[paja][:, None]
    img[paja, 3] = 255
    cinta = copa & (Y > 11.0) & (Y < 13.0)
    img[cinta, :3] = [64, 26, 20]
    roto = ala & (((X - cx) / 15.0) ** 2 + ((Y - 14.2) / 2.6) ** 2 > 0.8) & ((X.astype(int) * 7 + Y.astype(int) * 3) % 5 == 0)
    img[roto, 3] = 0
    _guardar_icono(img, "invocar_segador")


def icono_gigante():
    """El dibujo del objeto de invocar al caballero gigante (32 x 32): el gran yelmo de frente (de cubo, la tapa plana, el hierro
    ennegrecido con la cruz de refuerzo, las dos rendijas con los ojos que brillan y los respiraderos, la banda de bronce de abajo)
    con la corona de puntas de bronce encima, y la punta de la alabarda que asoma por detras."""
    n = 32
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    img = np.zeros((n, n, 4))
    cx = 15.0
    luz = np.clip(1.25 - (X - 8.0) / 18.0 - (Y - 8.0) / 36.0, 0.55, 1.3)
    # la alabarda por detras (la punta y la hoja de hacha a la derecha)
    asta = (np.abs(X - 27.0) < 0.8) & (Y > 3.0)
    img[asta, :3] = [120, 92, 58]
    img[asta, 3] = 255
    punta = (np.abs(X - 27.0) < 1.3 * np.clip((Y - 0.5) / 4.0, 0, 1)) & (Y < 6.0) & (Y > 0.5)
    hacha = (X > 27.5) & (X < 31.5) & (Y > 6.0 - (X - 27.5) * 0.4) & (Y < 11.0 + (X - 27.5) * 0.5)
    img[punta | hacha, :3] = [150, 152, 158]
    img[punta | hacha, 3] = 255
    # el yelmo: de cubo, algo mas ancho abajo
    yelmo = (np.abs(X - cx) < 9.0 + 0.04 * (Y - 9.0)) & (Y > 9.0) & (Y < 29.5)
    acero = np.array([66, 66, 64])
    img[yelmo, :3] = acero[None, :] * luz[yelmo][:, None]
    img[yelmo, 3] = 255
    brillo = np.exp(-(((X - 10.0) / 2.4) ** 2 + ((Y - 16.0) / 6.0) ** 2)) * yelmo
    img[..., :3] += brillo[..., None] * np.array([40.0, 41.0, 42.0])
    # la cruz (la banda de en medio y la de encima de la vista)
    cruz = yelmo & (((np.abs(X - cx) < 1.1) & (Y > 11.0) & (Y < 27.0)) | ((Y > 15.0) & (Y < 16.6)))
    img[cruz, :3] = [112, 112, 108]
    # la vista y los ojos
    vista = yelmo & (np.abs(Y - 17.6) < 0.8) & (np.abs(X - cx) > 1.1) & (np.abs(X - cx) < 7.6)
    img[vista, :3] = [14, 12, 12]
    for ox in (-3.6, 3.6):
        d = np.hypot((X - cx - ox) / 1.4, (Y - 17.6) / 0.6)
        o = yelmo & (d < 1.0)
        img[o, :3] = np.where((d[o] < 0.5)[..., None], [255, 236, 170], [236, 128, 30])
    # los respiraderos
    for s_ in (-1, 1):
        for fila in range(3):
            for col in range(3):
                h = yelmo & (np.hypot(X - cx - s_ * (2.6 + 1.6 * col + 0.8 * (fila % 2)), Y - (20.8 + 1.7 * fila)) < 0.5)
                img[h, :3] = [20, 18, 18]
    # la banda de bronce de abajo y la corona con sus puntas
    banda = yelmo & (Y > 27.4)
    img[banda, :3] = [132, 98, 48]
    aro = (np.abs(X - cx) < 9.7) & (Y > 7.4) & (Y < 10.4)
    img[aro, :3] = np.where(((Y[aro] - 7.4) < 1.0)[..., None], [196, 156, 84], [150, 112, 56])
    img[aro, 3] = 255
    for k, px in enumerate((6.6, 10.8, 15.0, 19.2, 23.4)):
        alto = 6.0 if k % 2 == 0 else 4.0
        pu = (np.abs(X - px) < 1.4 * np.clip((Y - (7.5 - alto)) / alto, 0, 1)) & (Y < 7.6) & (Y > 7.5 - alto)
        img[pu, :3] = [170, 130, 64]
        img[pu, 3] = 255
    _guardar_icono(img, "invocar_caballero_gigante")


def resplandor_farol():
    """El brillo del farol del carcelero (64 x 64; se suma: lo negro no hace nada): calido, fuerte en medio y que se apaga suave."""
    n = 64
    Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
    r = np.hypot(X - n / 2, Y - n / 2) / (n / 2)
    g = np.clip(1.0 - r, 0, 1) ** 2.2
    nucleo = np.clip(1.0 - r / 0.25, 0, 1) ** 2
    img = np.zeros((n, n, 4))
    img[..., 0] = 255 * np.clip(0.62 * g + 0.3 * nucleo, 0, 1)
    img[..., 1] = 255 * np.clip(0.36 * g + 0.25 * nucleo, 0, 1)
    img[..., 2] = 255 * np.clip(0.12 * g + 0.15 * nucleo, 0, 1)
    img[..., 3] = 255
    Image.fromarray(img.astype(np.uint8), "RGBA").save(os.path.join(ASSETS, "textures", "entity", "resplandor_farol.png"))


# ------------------------------------------------------------------ el dano de sus golpes y la runa

def danos():
    """El tipo de dano de los golpes de los enemigos (`data/darkcraft/damage_type/golpe_enemigo.json`: como el de los monstruos
    del juego, escala con la dificultad, con su mensaje de muerte)."""
    d = os.path.join(RAIZ, "src", "main", "resources", "data", "darkcraft", "damage_type")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "golpe_enemigo.json"), "w", encoding="utf-8") as f:
        json.dump({"message_id": "darkcraft.enemigo", "scaling": "when_caused_by_living_non_player", "exhaustion": 0.1}, f,
                  indent=2)
        f.write("\n")


def runa():
    """El dibujo de las runas (la moneda: abajo a la derecha, 64 x 64 suavizado, `textures/gui/runa.png`): un trazo de oro que
    brilla, como una runa escrita a pincel (un arco, el palo que lo cruza y dos trazos cortos), con su halo."""
    n, ss = 64, 4
    m = n * ss
    Y, X = (np.mgrid[0:m, 0:m].astype(float) + 0.5) / ss
    c = 32.0

    def trazo(x0, y0, x1, y1, g0, g1):
        # un trazo de pincel: de grueso g0 a g1 (la distancia al segmento menor que el grueso de ese punto)
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(X - (x0 + t * dx), Y - (y0 + t * dy))
        return d - (g0 + (g1 - g0) * t)

    r = np.hypot(X - c, Y - c - 2)
    ang = np.arctan2(Y - c - 2, X - c)
    arco = np.abs(r - 17) - (2.6 - 1.4 * np.abs(np.sin(ang * 0.5)))
    arco = np.where((ang > -2.6) & (ang < 0.9), 99.0, arco)
    palo = trazo(c + 2, 8, c - 3, 57, 3.4, 1.6)
    corto1 = trazo(c - 13, 20, c - 3, 27, 1.2, 2.6)
    corto2 = trazo(c + 6, 34, c + 15, 41, 2.6, 1.1)
    d = np.minimum.reduce([arco, palo, corto1, corto2])
    lleno = np.clip(0.5 - d, 0, 1)
    halo = np.exp(-np.maximum(d, 0) / 4.5) * 0.55
    # el oro: claro en el centro del trazo, mas oscuro en el borde
    cen = np.clip(-d / 2.5, 0, 1)
    rr = 196 + 59 * cen
    gg = 140 + 92 * cen
    bb = 58 + 110 * cen ** 2
    a = np.clip(lleno + halo * (1 - lleno), 0, 1)
    col = np.stack([np.where(lleno > 0, rr, 255), np.where(lleno > 0, gg, 214), np.where(lleno > 0, bb, 120)], -1)
    img = np.concatenate([col * a[..., None], a[..., None]], -1)
    img = img.reshape(n, ss, n, ss, 4).mean(axis=(1, 3))
    rgb = img[..., :3] / np.maximum(img[..., 3:], 1e-6)
    out = np.concatenate([rgb, img[..., 3:] * 255], -1)
    gui = os.path.join(ASSETS, "textures", "gui")
    os.makedirs(gui, exist_ok=True)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(gui, "runa.png"))
    with open(os.path.join(gui, "runa.png.mcmeta"), "w", encoding="utf-8") as f:
        json.dump({"texture": {"blur": True}}, f, indent=2)
        f.write("\n")


# ------------------------------------------------------------------ las particulas de la ceniza

def particulas():
    """Los copos de ceniza (4 dibujos de 8 x 8: escamas grises de bordes rotos) y las brasas (2 de 4 x 4)."""
    sal = os.path.join(ASSETS, "textures", "particle")
    rng = np.random.default_rng(1313)
    for k in range(4):
        n = 8
        Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
        ang = np.arctan2(Y - 4, X - 4)
        r = 2.4 + 0.9 * np.sin(3 * ang + k) + 0.5 * rng.standard_normal((n, n)) * 0.3
        d = np.hypot(X - 4, Y - 4)
        m = d < r
        img = np.zeros((n, n, 4))
        g = 175 + 50 * rng.random((n, n))
        img[..., 0] = g
        img[..., 1] = g * 0.97
        img[..., 2] = g * 0.92
        img[..., 3] = np.where(m, 255, 0)
        Image.fromarray(img.astype(np.uint8), "RGBA").save(os.path.join(sal, "ceniza_hueco_%d.png" % k))
    for k in range(2):
        n = 4
        img = np.zeros((n, n, 4))
        Y, X = np.mgrid[0:n, 0:n].astype(float) + 0.5
        d = np.hypot(X - 2, Y - 2)
        img[..., :3] = 255
        img[..., 3] = np.clip(255 * (1.6 + 0.2 * k - d), 0, 255)
        Image.fromarray(img.astype(np.uint8), "RGBA").save(os.path.join(sal, "brasa_hueco_%d.png" % k))
    for nombre, tex in (("ceniza_hueco", ["darkcraft:ceniza_hueco_%d" % k for k in range(4)]),
                        ("brasa_hueco", ["darkcraft:brasa_hueco_%d" % k for k in range(2)])):
        with open(os.path.join(ASSETS, "particles", nombre + ".json"), "w", encoding="utf-8") as f:
            json.dump({"textures": tex}, f, indent=2)
            f.write("\n")


# ------------------------------------------------------------------ los sonidos

SR = 44100


def sonido_ceniza(rng):
    """Deshacerse en ceniza (2,2 s): un soplo que sube y baja, un crujir de brasas (chasquidos pequenos) y la arena que cae."""
    from scipy.signal import butter, sosfilt
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.clip(t / 0.25, 0, 1) * np.exp(-np.maximum(0, t - 0.5) / 0.7)
    soplo = sosfilt(butter(2, [180, 1400], btype="band", fs=SR, output="sos"), rng.standard_normal(n)) * env * 0.5
    arena = sosfilt(butter(2, [2500, 9000], btype="band", fs=SR, output="sos"), rng.standard_normal(n))
    arena *= np.clip(t / 0.4, 0, 1) * np.exp(-np.maximum(0, t - 0.8) / 0.6) * (0.5 + 0.5 * np.abs(np.sin(t * 23)))
    cruje = np.zeros(n)
    for _ in range(140):
        t0 = rng.random() ** 1.6 * 1.8
        i = int(t0 * SR)
        largo = int(SR * (0.002 + rng.random() * 0.008))
        if i + largo >= n:
            continue
        f = 1500 + rng.random() * 5000
        cruje[i:i + largo] += np.sin(2 * np.pi * f * np.arange(largo) / SR) * np.exp(-np.arange(largo) / (largo / 4)) * \
            (0.3 + rng.random() * 0.7)
    y = soplo + arena * 0.35 + cruje * 0.5
    return y / max(1e-9, np.max(np.abs(y))) * 0.8


def sonido_pasos_malla(rng):
    """Los pasos del soldado (0,5 s): la cota de malla que tintinea con el golpe del paso (muchos anillos que chocan: chasquidos
    agudos y cortos que se juntan y se apagan) y el roce del cuero."""
    from scipy.signal import butter, sosfilt
    dur = 0.5
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    # los anillos: chasquidos metalicos (dos o tres parciales inarmonicos), mas al principio
    for _ in range(70):
        t0 = 0.01 + rng.gamma(1.6, 0.045)
        i = int(t0 * SR)
        if i >= n - 400:
            continue
        largo = int(SR * (0.006 + rng.random() * 0.02))
        largo = min(largo, n - i)
        k = np.arange(largo) / SR
        f = 3200 + rng.random() * 5200
        golpe = (np.sin(2 * np.pi * f * k) + 0.6 * np.sin(2 * np.pi * f * 2.76 * k + 1.1) + 0.35 * np.sin(2 * np.pi * f * 5.4 * k))
        y[i:i + largo] += golpe * np.exp(-k / (0.002 + rng.random() * 0.006)) * (0.25 + rng.random() * 0.75) * np.exp(-t0 / 0.18)
    # el roce del cuero y el golpe sordo del pie
    roce = sosfilt(butter(2, [400, 2400], btype="band", fs=SR, output="sos"), rng.standard_normal(n))
    roce *= np.exp(-t / 0.08) * 0.18
    sordo = np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.035) * 0.5
    y = y * 0.22 + roce + sordo
    return y / max(1e-9, np.max(np.abs(y))) * 0.7


def sonido_pasos_placas(rng):
    """Los pasos del caballero acorazado (0,6 s): el golpe sordo y pesado del pie, las placas que chocan (las grebas con los
    escarpes, las escarcelas con los quijotes: golpes de metal grueso, mas graves y largos que los anillos, con sus parciales
    inarmonicos que suenan un rato), un par de rebotes y debajo la cota de malla, floja."""
    from scipy.signal import butter, sosfilt
    dur = 0.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    # el golpe del pie: grave y sordo
    sordo = np.sin(2 * np.pi * 58 * t + 1.2 * np.exp(-t / 0.03)) * np.exp(-t / 0.05)
    sordo += sosfilt(butter(2, [80, 400], btype="band", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.03) * 0.6
    # las placas: tres o cuatro golpes de metal grueso (el primero con el paso, los demas, rebotes)
    golpes = [0.004, 0.03 + rng.random() * 0.03, 0.09 + rng.random() * 0.06]
    if rng.random() < 0.6:
        golpes.append(0.17 + rng.random() * 0.08)
    for g, t0 in enumerate(golpes):
        i = int(t0 * SR)
        k = np.arange(n - i) / SR
        f = 520 + rng.random() * 480
        parc = [(1.0, 1.0), (2.41, 0.6), (3.87, 0.42), (5.3, 0.25), (7.1, 0.12)]
        golpe = sum(a * np.sin(2 * np.pi * f * m * k + rng.random() * 6.28) * np.exp(-k / (0.09 / m ** 0.5)) for m, a in parc)
        golpe += sosfilt(butter(2, [1500, 6000], btype="band", fs=SR, output="sos"), rng.standard_normal(n - i)) * \
            np.exp(-k / 0.006) * 0.8
        y[i:] += golpe * (1.0 if g == 0 else 0.55 / g) * (0.7 + rng.random() * 0.3)
    # la cota de malla de debajo, floja
    malla = np.zeros(n)
    for _ in range(30):
        t0 = 0.01 + rng.gamma(1.6, 0.05)
        i = int(t0 * SR)
        if i >= n - 400:
            continue
        largo = min(int(SR * (0.005 + rng.random() * 0.015)), n - i)
        k = np.arange(largo) / SR
        f = 3500 + rng.random() * 4500
        malla[i:i + largo] += np.sin(2 * np.pi * f * k) * np.exp(-k / 0.004) * (0.3 + rng.random() * 0.7) * np.exp(-t0 / 0.2)
    y = sordo * 0.9 + y * 0.32 + malla * 0.12
    return y / max(1e-9, np.max(np.abs(y))) * 0.75


def sonido_pasos_pesados(rng):
    """Los pasos del verdugo (0,5 s): el golpe hondo y sordo de un pie grande y pesado (y el cuero de las botas que cruje)."""
    from scipy.signal import butter, sosfilt
    dur = 0.5
    n = int(dur * SR)
    t = np.arange(n) / SR
    sordo = np.sin(2 * np.pi * (46 + 10 * rng.random()) * t + 1.5 * np.exp(-t / 0.025)) * np.exp(-t / 0.07)
    sordo += sosfilt(butter(2, [60, 300], btype="band", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.04) * 0.7
    cruje = sosfilt(butter(2, [700, 2600], btype="band", fs=SR, output="sos"), rng.standard_normal(n))
    cruje *= np.exp(-np.maximum(0, t - 0.03) / 0.05) * np.clip(t / 0.02, 0, 1) * 0.22
    y = sordo + cruje
    return y / max(1e-9, np.max(np.abs(y))) * 0.8


def sonido_llaves(rng):
    """Las llaves del carcelero al andar (0,45 s): unas llaves grandes de hierro que chocan entre si y con el aro (golpecitos
    metalicos con sus parciales, que suenan un poco) y algun roce."""
    dur = 0.45
    n = int(dur * SR)
    y = np.zeros(n)
    for _ in range(7 + int(rng.integers(0, 5))):
        t0 = 0.005 + rng.gamma(1.5, 0.05)
        i = int(t0 * SR)
        if i >= n - 200:
            continue
        k = np.arange(n - i) / SR
        f = 1700 + rng.random() * 2600
        parc = [(1.0, 1.0), (2.32, 0.55), (3.91, 0.32), (5.6, 0.18)]
        g = sum(a * np.sin(2 * np.pi * f * m * k + rng.random() * 6.28) * np.exp(-k / (0.045 / m ** 0.6)) for m, a in parc)
        y[i:] += g * (0.35 + rng.random() * 0.65) * np.exp(-t0 / 0.25)
    return y / max(1e-9, np.max(np.abs(y))) * 0.6


# ------------------------------------------------------------------ el perro de guerra (parte 13g1)

def _fauna():
    sys.path.insert(0, os.path.join(AQUI, "..", "fauna"))
    import fauna
    return fauna


def _grunido_perro(F, rng, dur, f=95, fuerza=1.0, sube=0.0):
    """El gruñido de un mastin: una nota muy grave y rota (temblor, subarmonicos y los golpes de la voz, unos 14 por segundo), con
    la boca casi cerrada (los formantes bajos) y el aire por la nariz; `sube`: al final se abre la boca (el gruñido que enseña los
    dientes)."""
    f0 = F.contorno([(0, f * 0.92), (0.25, f * 1.06), (0.6, f * 0.98), (1, f * (0.9 + 0.25 * sube))], dur)
    n = len(f0)
    abre = F.contorno([(0, 0.0), (0.6, 0.0), (1, sube)], dur)
    forma = F.Formantes([(330 + 260 * abre, 140, 1.0), (880 + 300 * abre, 240, 0.6), (2100, 460, 0.28)], suelo=0.012,
                        ceros=[(700, 110, 0.45)], caida=3200)
    v = F.voz(f0, forma, rng, jitter=0.07, jitter_rapido=110, shimmer=0.28, subarm=0.55, nmax=90)
    v = v / (np.abs(v).max() + 1e-9)
    t = np.arange(n) / F.SR
    golpes = 0.62 + 0.38 * np.abs(np.sin(np.pi * 14.0 * t + 0.6 * F.ruido_suave(n, 6, rng)))
    a = F.aire(n, lambda fr, tt: F.Formantes([(450, 260, 1.0), (1300, 450, 0.45)], suelo=0.02, caida=2600)(fr), rng)
    env = F.envolvente([(0, 0), (0.1, 0.75), (0.35, 1.0), (0.8, 0.85), (1, 0)], dur)
    return (v * golpes + 0.2 * a) * env * fuerza


def sonido_perro_grunido(rng):
    F = _fauna()
    d = 1.0 + rng.random() * 0.6
    y = _grunido_perro(F, rng, d, 88 + rng.random() * 18, 1.0, sube=rng.random() * 0.7)
    return F.norma(y, 0.8)


def _ladrido(F, rng, dur=0.26, f=300, fuerza=1.0):
    """Un ladrido de mastin ("¡guau!", grave y ronco): el golpe de aire al empezar, la nota que sube y cae, la boca que se abre y
    se cierra (los formantes suben y bajan) y el final soplado."""
    f0 = F.contorno([(0, f * 0.85), (0.18, f * 1.18), (0.55, f * 1.05), (1, f * 0.7)], dur)
    n = len(f0)
    abre = F.contorno([(0, 0.2), (0.25, 1.0), (0.7, 0.8), (1, 0.3)], dur)
    forma = F.Formantes([(420 + 260 * abre, 180, 1.0), (1050 + 450 * abre, 300, 0.7), (2400 + 300 * abre, 520, 0.35),
                         (3600, 700, 0.12)], suelo=0.02, caida=4200)
    v = F.voz(f0, forma, rng, jitter=0.045, jitter_rapido=150, shimmer=0.25, subarm=0.4, nmax=70)
    v = v / (np.abs(v).max() + 1e-9)
    a = F.aire(n, lambda fr, tt: F.Formantes([(700, 400, 1.0), (1700, 600, 0.6), (3000, 800, 0.3)], suelo=0.03)(fr), rng)
    golpe = F.envolvente([(0, 0), (0.03, 1.0), (0.12, 0.2), (1, 0.0)], dur)
    env = F.envolvente([(0, 0), (0.06, 1.0), (0.45, 0.85), (0.8, 0.4), (1, 0)], dur)
    return (v * env + a * (0.35 * golpe + 0.12 * env)) * fuerza


def sonido_perro_ladrido(rng):
    F = _fauna()
    f = 270 + rng.random() * 70
    if rng.random() < 0.5:
        y = _ladrido(F, rng, 0.24 + rng.random() * 0.06, f)
    else:
        y = F.junta(_ladrido(F, rng, 0.22, f), F.silencio(0.11 + rng.random() * 0.05), _ladrido(F, rng, 0.25, f * 0.95, 0.9))
    return F.norma(y, 0.85)


def sonido_perro_ganido(rng):
    """El gañido al recibir un golpe: agudo, corto, que sube y cae (y a veces otro mas flojo)."""
    F = _fauna()
    dur = 0.2 + rng.random() * 0.08
    f = 820 + rng.random() * 200
    f0 = F.contorno([(0, f * 0.85), (0.25, f * 1.3), (1, f * 0.7)], dur)
    n = len(f0)
    forma = F.Formantes([(1100, 380, 1.0), (2300, 600, 0.55), (3600, 800, 0.2)], suelo=0.03, caida=5200)
    v = F.voz(f0, forma, rng, jitter=0.025, jitter_rapido=120, shimmer=0.15, subarm=0.18)
    v = v / (np.abs(v).max() + 1e-9)
    y = v * F.envolvente([(0, 0), (0.08, 1.0), (0.6, 0.8), (1, 0)], dur)
    if rng.random() < 0.6:
        d2 = 0.14
        f0b = F.contorno([(0, f * 0.95), (0.3, f * 1.1), (1, f * 0.65)], d2)
        v2 = F.voz(f0b, forma, rng, jitter=0.03, jitter_rapido=120, shimmer=0.15, subarm=0.2)
        v2 = v2 / (np.abs(v2).max() + 1e-9) * F.envolvente([(0, 0), (0.1, 0.7), (1, 0)], d2)
        y = F.junta(y, F.silencio(0.05), v2)
    return F.norma(y, 0.8)


def sonido_perro_muerte(rng):
    """Al morir: un gemido largo que se apaga (baja y tiembla) y el ultimo aliento."""
    F = _fauna()
    dur = 0.85 + rng.random() * 0.25
    f = 640 + rng.random() * 120
    f0 = F.contorno([(0, f * 1.1), (0.2, f), (0.7, f * 0.7), (1, f * 0.45)], dur)
    n = len(f0)
    forma = F.Formantes([(900, 340, 1.0), (2000, 520, 0.45), (3200, 700, 0.15)], suelo=0.03, caida=4500)
    v = F.voz(f0, forma, rng, jitter=0.04, jitter_rapido=60, shimmer=0.3, subarm=0.25)
    v = v / (np.abs(v).max() + 1e-9)
    t = np.arange(n) / F.SR
    v *= 0.75 + 0.25 * np.sin(2 * np.pi * 7.0 * t)
    y = v * F.envolvente([(0, 0), (0.05, 1.0), (0.5, 0.7), (1, 0)], dur)
    n2 = F.muestras(0.45)
    a = F.aire(n2, lambda fr, tt: F.Formantes([(600, 400, 1.0), (1500, 600, 0.4)], suelo=0.02, caida=2500)(fr), rng)
    a = a * F.envolvente([(0, 0), (0.2, 0.5), (1, 0)], 0.45)
    return F.norma(F.junta(y, F.silencio(0.08), a), 0.75)


def sonido_perro_pasos(rng):
    """Los pasos del perro (0,16 s): el golpe blando de la pata y las unas que chascan en la piedra."""
    from scipy.signal import butter, sosfilt
    dur = 0.16
    n = int(dur * SR)
    t = np.arange(n) / SR
    blando = sosfilt(butter(2, [80, 700], btype="band", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.018)
    y = blando
    for _ in range(2 + int(rng.integers(0, 3))):
        t0 = rng.random() * 0.05
        i = int(t0 * SR)
        k = np.arange(n - i) / SR
        f = 2600 + rng.random() * 3000
        y[i:] += np.sin(2 * np.pi * f * k) * np.exp(-k / 0.0025) * (0.25 + rng.random() * 0.35)
    return y / max(1e-9, np.max(np.abs(y))) * 0.6


def sonido_perro_mordisco(rng):
    """El mordisco (0,4 s; parte 13g2): un rugido corto con la boca que se abre y, al cerrarla, el chasquido de los dientes (dos
    golpes secos de hueso contra hueso) y el resoplido."""
    from scipy.signal import butter, sosfilt
    F = _fauna()
    d1 = 0.2 + rng.random() * 0.05
    rugido = _grunido_perro(F, rng, d1, 112 + rng.random() * 20, 1.0, sube=1.0)
    n = int(0.2 * SR)
    t = np.arange(n) / SR
    cl = np.zeros(n)
    for t0, g in ((0.0, 1.0), (0.012 + rng.random() * 0.008, 0.55)):
        i = int(t0 * SR)
        k = np.arange(n - i) / SR
        ruido = sosfilt(butter(2, [1400, 6500], btype="band", fs=SR, output="sos"), rng.standard_normal(n - i))
        cl[i:] += (ruido * 1.4 + np.sin(2 * np.pi * (780 + rng.random() * 220) * k) * 0.9) * np.exp(-k / 0.006) * g
    a = F.aire(n, lambda fr, tt: F.Formantes([(600, 400, 1.0), (1600, 600, 0.5)], suelo=0.02, caida=2600)(fr), rng)
    a = a * np.exp(-t / 0.06) * 0.25
    y = F.junta(rugido * 0.8, cl / max(1e-9, np.max(np.abs(cl))) + a)
    return F.norma(y, 0.85)


def sonido_perro_salto(rng):
    """Al saltar (0,7 s; parte 13g2): el rugido de ataque, con la boca abierta del todo, que sube y acaba en un ladrido ronco."""
    F = _fauna()
    d = 0.42 + rng.random() * 0.1
    f = 118 + rng.random() * 20
    r = _grunido_perro(F, rng, d, f, 1.0, sube=1.0)
    r = r * F.envolvente([(0, 0.2), (0.5, 0.8), (1, 1.0)], d)
    y = F.junta(r, _ladrido(F, rng, 0.22, 250 + rng.random() * 40, 0.9))
    return F.norma(y, 0.9)


def sonido_gigante_paso(rng):
    """Los pasos del caballero gigante (0,9 s): el golpe hondo de un pie enorme que retumba en el suelo (muy grave, con su cola),
    la tierra que cruje y suelta piedrecitas y las placas grandes que chocan con un sonido mas grave y largo que las del
    caballero."""
    from scipy.signal import butter, sosfilt
    dur = 0.9
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = 34 + 8 * rng.random()
    golpe = np.sin(2 * np.pi * f0 * t + 2.2 * np.exp(-t / 0.03)) * np.exp(-t / 0.16)
    golpe += np.sin(2 * np.pi * f0 * 1.9 * t) * np.exp(-t / 0.07) * 0.4
    golpe += sosfilt(butter(2, [40, 220], btype="band", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.09) * 0.9
    tierra = sosfilt(butter(2, [300, 2200], btype="band", fs=SR, output="sos"), rng.standard_normal(n))
    tierra *= np.exp(-np.maximum(0, t - 0.01) / 0.07) * np.clip(t / 0.005, 0, 1) * 0.35
    piedras = np.zeros(n)
    for _ in range(10):
        t0 = 0.03 + rng.random() * 0.35
        i = int(t0 * SR)
        largo = min(int(SR * 0.012), n - i)
        k = np.arange(largo) / SR
        piedras[i:i + largo] += np.sin(2 * np.pi * (1400 + rng.random() * 2600) * k) * np.exp(-k / 0.002) * (0.3 + rng.random() * 0.7)
    placas = np.zeros(n)
    for g, t0 in enumerate((0.012, 0.06 + rng.random() * 0.04, 0.16 + rng.random() * 0.08)):
        i = int(t0 * SR)
        k = np.arange(n - i) / SR
        f = 300 + rng.random() * 220
        parc = [(1.0, 1.0), (2.37, 0.6), (3.92, 0.4), (5.4, 0.22)]
        placas[i:] += sum(a * np.sin(2 * np.pi * f * m * k + rng.random() * 6.28) * np.exp(-k / (0.16 / m ** 0.5))
                          for m, a in parc) * (1.0 if g == 0 else 0.5 / g)
    y = golpe * 1.0 + tierra + piedras * 0.12 + placas * 0.22
    return y / max(1e-9, np.max(np.abs(y))) * 0.9


def sonido_gigante_caida(rng):
    """El caballero gigante da contra el suelo con todo el cuerpo (2,4 s): el golpe enorme y sordo con su retumbo, la armadura
    entera que se estrella (muchas placas que chocan y rebotan), la tierra y las piedras que saltan y el polvo que cae."""
    from scipy.signal import butter, sosfilt
    dur = 2.4
    n = int(dur * SR)
    t = np.arange(n) / SR
    golpe = np.sin(2 * np.pi * 30 * t + 3.0 * np.exp(-t / 0.04)) * np.exp(-t / 0.45)
    golpe += sosfilt(butter(2, [25, 160], btype="band", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.35) * 1.1
    retumbo = sosfilt(butter(2, [20, 90], btype="band", fs=SR, output="sos"), rng.standard_normal(n)) * \
        np.clip(t / 0.08, 0, 1) * np.exp(-t / 0.9) * 0.8
    placas = np.zeros(n)
    for g in range(9):
        t0 = 0.008 + rng.gamma(1.4, 0.09)
        i = int(t0 * SR)
        if i >= n - 1000:
            continue
        k = np.arange(n - i) / SR
        f = 240 + rng.random() * 420
        parc = [(1.0, 1.0), (2.41, 0.6), (3.87, 0.42), (5.3, 0.25), (7.1, 0.12)]
        placas[i:] += sum(a * np.sin(2 * np.pi * f * m * k + rng.random() * 6.28) * np.exp(-k / (0.22 / m ** 0.5))
                          for m, a in parc) * (0.4 + 0.6 * rng.random()) * np.exp(-t0 / 0.4)
    tierra = sosfilt(butter(2, [200, 3000], btype="band", fs=SR, output="sos"), rng.standard_normal(n))
    tierra *= np.clip(t / 0.01, 0, 1) * np.exp(-t / 0.3) * 0.5
    polvo = sosfilt(butter(2, [1500, 7000], btype="band", fs=SR, output="sos"), rng.standard_normal(n))
    polvo *= np.clip((t - 0.15) / 0.3, 0, 1) * np.exp(-np.maximum(0, t - 0.4) / 0.7) * 0.12
    y = golpe + retumbo + placas * 0.18 + tierra + polvo
    return y / max(1e-9, np.max(np.abs(y))) * 0.95


def sonido_gigante_pisoton(rng):
    """El caballero gigante pisa con todo su peso (1,6 s; parte 13h2): el golpe sordo y hondo que baja de tono, la tierra que se
    agrieta con un chasquido, las placas de la armadura que suenan con el golpe, las piedrecitas que saltan y el retumbo que se va."""
    from scipy.signal import butter, sosfilt
    dur = 1.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = 42 + 30 * np.exp(-t / 0.05)
    golpe = np.sin(2 * np.pi * np.cumsum(f0) / SR) * np.exp(-t / 0.32)
    golpe += sosfilt(butter(2, [30, 200], btype="band", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.18) * 1.2
    grieta = sosfilt(butter(2, [400, 2600], btype="band", fs=SR, output="sos"), rng.standard_normal(n))
    grieta *= np.clip(t / 0.004, 0, 1) * np.exp(-t / 0.06) * 0.9
    placas = np.zeros(n)
    for g in range(5):
        t0 = 0.01 + rng.gamma(1.3, 0.05)
        i = int(t0 * SR)
        if i >= n - 1000:
            continue
        k = np.arange(n - i) / SR
        f = 260 + rng.random() * 380
        placas[i:] += sum(a * np.sin(2 * np.pi * f * m * k + rng.random() * 6.28) * np.exp(-k / (0.16 / m ** 0.5))
                          for m, a in ((1.0, 1.0), (2.43, 0.55), (3.9, 0.35), (5.4, 0.2))) * (0.5 + 0.5 * rng.random())
    piedras = np.zeros(n)
    for g in range(14):
        i = int((0.05 + rng.gamma(1.6, 0.09)) * SR)
        if i >= n - 600:
            continue
        L = 500
        piedras[i:i + L] += rng.standard_normal(L) * np.exp(-np.arange(L) / 70.0) * (0.2 + 0.4 * rng.random())
    piedras = sosfilt(butter(2, [1200, 6000], btype="band", fs=SR, output="sos"), piedras)
    retumbo = sosfilt(butter(2, [18, 70], btype="band", fs=SR, output="sos"), rng.standard_normal(n)) * \
        np.clip(t / 0.05, 0, 1) * np.exp(-t / 0.7) * 0.7
    y = golpe + grieta + placas * 0.12 + piedras * 0.5 + retumbo
    return y / max(1e-9, np.max(np.abs(y))) * 0.95


def sonido_paja(rng):
    """Los pasos del Segador (0,55 s): la coroza de paja que cruje y roza (muchas pajas secas que se doblan y chocan: chasquidos
    cortos y secos en tandas, sobre un siseo de roce que sube y se apaga) y el golpe sordo del pie."""
    from scipy.signal import butter, sosfilt
    dur = 0.55
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    # el roce de las pajas: ruido filtrado (agudo y seco) que sube con el paso y se apaga
    roce = sosfilt(butter(2, [1800, 7000], btype="band", fs=SR, output="sos"), rng.standard_normal(n))
    env = (1 - np.exp(-t / 0.02)) * np.exp(-t / 0.16)
    y += roce * env * 0.35
    # los crujidos: chasquidos secos (impulsos filtrados), en dos tandas
    for tanda, t0b in ((0, 0.015), (1, 0.12 + rng.random() * 0.06)):
        for _ in range(26 if tanda == 0 else 14):
            t0 = t0b + rng.gamma(1.4, 0.03)
            i = int(t0 * SR)
            if i >= n - 300:
                continue
            largo = min(n - i, int(SR * (0.002 + rng.random() * 0.006)))
            k = np.arange(largo) / SR
            ch = rng.standard_normal(largo) * np.exp(-k / (0.0008 + rng.random() * 0.002))
            y[i:i + largo] += ch * (0.3 + rng.random() * 0.7) * (1.0 if tanda == 0 else 0.55)
    y = sosfilt(butter(2, 900, btype="high", fs=SR, output="sos"), y)
    # el golpe sordo del pie
    sordo = np.sin(2 * np.pi * 72 * t) * np.exp(-t / 0.03) * 0.35
    y = y + sordo
    return y / max(1e-9, np.max(np.abs(y))) * 0.62


SONIDOS = {
    "enemigos.ceniza": ("Se deshace en ceniza", "Crumbles to ash", [("ceniza_1", sonido_ceniza), ("ceniza_2", sonido_ceniza)]),
    "enemigos.pasos_malla": ("Pasos con cota de malla", "Chainmail footsteps",
                             [("malla_%d" % k, sonido_pasos_malla) for k in range(1, 5)]),
    "enemigos.pasos_placas": ("Pasos con armadura de placas", "Plate armor footsteps",
                              [("placas_%d" % k, sonido_pasos_placas) for k in range(1, 5)]),
    # (parte 13f1) los pasos pesados del verdugo y las llaves del carcelero
    "enemigos.pasos_pesados": ("Pasos pesados", "Heavy footsteps", [("pesados_%d" % k, sonido_pasos_pesados) for k in range(1, 4)]),
    "enemigos.llaves": ("Tintineo de llaves", "Keys jingle", [("llaves_%d" % k, sonido_llaves) for k in range(1, 4)]),
    # (parte 13g1) el perro de guerra (al final: asi los de antes salen con las mismas semillas)
    "enemigos.perro_grunido": ("Gruñe un perro", "Dog growls", [("perro_grunido_%d" % k, sonido_perro_grunido) for k in range(1, 4)]),
    "enemigos.perro_ladrido": ("Ladra un perro", "Dog barks", [("perro_ladrido_%d" % k, sonido_perro_ladrido) for k in range(1, 5)]),
    "enemigos.perro_ganido": ("Un perro gañe", "Dog yelps", [("perro_ganido_%d" % k, sonido_perro_ganido) for k in range(1, 4)]),
    "enemigos.perro_muerte": ("Muere un perro", "Dog dies", [("perro_muerte_%d" % k, sonido_perro_muerte) for k in range(1, 3)]),
    "enemigos.perro_pasos": ("Pasos de un perro", "Dog footsteps", [("perro_pasos_%d" % k, sonido_perro_pasos) for k in range(1, 5)]),
    # (parte 13g2) el mordisco y el salto del perro
    "enemigos.perro_mordisco": ("Muerde un perro", "Dog bites", [("perro_mordisco_%d" % k, sonido_perro_mordisco) for k in range(1, 4)]),
    "enemigos.perro_salto": ("Un perro se lanza", "Dog lunges", [("perro_salto_%d" % k, sonido_perro_salto) for k in range(1, 3)]),
    # (parte 13h1) el caballero gigante: sus pasos y cuando da contra el suelo (se oyen desde lejos)
    "enemigos.gigante_paso": ("Pasos de un gigante", "Giant footsteps",
                              [("gigante_paso_%d" % k, sonido_gigante_paso) for k in range(1, 5)], 40),
    "enemigos.gigante_caida": ("Algo enorme cae al suelo", "Something huge hits the ground",
                               [("gigante_caida_%d" % k, sonido_gigante_caida) for k in range(1, 3)], 56),
    # (parte 13h2) el pisoton del gigante
    "enemigos.gigante_pisoton": ("Un gigante pisa con fuerza", "Giant stomps",
                                 [("gigante_pisoton_%d" % k, sonido_gigante_pisoton) for k in range(1, 3)], 48),
    # (parte 13i1) los pasos del Segador: la coroza de paja que cruje
    "enemigos.paja": ("Cruje la paja", "Straw rustles", [("paja_%d" % k, sonido_paja) for k in range(1, 5)]),
}


def sonidos(es, en):
    salida = os.path.join(ASSETS, "sounds", "enemigos")
    os.makedirs(salida, exist_ok=True)
    sj_ruta = os.path.join(ASSETS, "sounds.json")
    with open(sj_ruta, encoding="utf-8") as f:
        sj = {k: v for k, v in json.load(f).items() if k not in SONIDOS}
    semilla = 9100
    for evento, datos in SONIDOS.items():
        sub_es, sub_en, ficheros = datos[:3]
        lejos = datos[3] if len(datos) > 3 else 20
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
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "5",
                                "-fflags", "+bitexact", "-flags:a", "+bitexact", os.path.join(salida, nombre + ".ogg")],
                               check=True)
            lista.append({"name": "darkcraft:enemigos/" + nombre, "attenuation_distance": lejos})
        clave = "subtitles.darkcraft." + evento
        sj[evento] = {"subtitle": clave, "sounds": lista}
        es[clave], en[clave] = sub_es, sub_en
    with open(sj_ruta, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(sj.items())), f, indent=2)
        f.write("\n")


def main():
    es, en = {}, {}
    if "--textos" not in sys.argv:
        import aldeano
        import aldeano_mov
        import caballero
        import caballero_mov
        import hueco
        import hueco_mov
        hueco.guardar()
        hueco_mov.guardar()
        caballero.guardar()
        caballero_mov.guardar()
        aldeano.guardar()
        aldeano_mov.guardar()
        import tirador
        import tirador_mov
        tirador.guardar()
        tirador_mov.guardar()
        import carcelero
        import carcelero_mov
        import verdugo
        import verdugo_mov
        verdugo.guardar()
        verdugo_mov.guardar()
        carcelero.guardar()
        carcelero_mov.guardar()
        import perro
        import perro_mov
        perro.guardar()
        perro_mov.guardar()
        import gigante
        import gigante_mov
        gigante.guardar()
        gigante_mov.guardar()
        import segador
        import segador_mov
        segador.guardar()
        segador_mov.guardar()
        icono_segador()
        icono_gigante()
        icono_verdugo()
        icono_carcelero()
        icono_perro()
        resplandor_farol()
        icono_hueco()
        icono_caballero()
        icono_aldeano()
        icono_ballestero()
        icono_arquero()
        particulas()
        danos()
        runa()
        sonidos(es, en)
    else:
        for evento, datos in SONIDOS.items():
            es["subtitles.darkcraft." + evento], en["subtitles.darkcraft." + evento] = datos[0], datos[1]
    textos(es, en)
    print("enemigos: textos, objeto, particulas y sonidos")


if __name__ == "__main__":
    main()
