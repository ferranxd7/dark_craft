"""Lo de los enemigos que no es su cuerpo (parte 13b): los textos (los nombres en los idiomas), el dibujo del objeto de
invocarlos, los dibujos de las particulas de la ceniza y sus sonidos; y, de paso, el cuerpo y las animaciones de cada uno
(`hueco.py`, `hueco_mov.py`).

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
    "itemGroup.darkcraft.enemigos": ("Dark Craft · Enemigos", "Dark Craft · Enemies"),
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


SONIDOS = {
    "enemigos.ceniza": ("Se deshace en ceniza", "Crumbles to ash", [("ceniza_1", sonido_ceniza), ("ceniza_2", sonido_ceniza)]),
}


def sonidos(es, en):
    salida = os.path.join(ASSETS, "sounds", "enemigos")
    os.makedirs(salida, exist_ok=True)
    sj_ruta = os.path.join(ASSETS, "sounds.json")
    with open(sj_ruta, encoding="utf-8") as f:
        sj = {k: v for k, v in json.load(f).items() if k not in SONIDOS}
    semilla = 9100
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
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "5",
                                "-fflags", "+bitexact", "-flags:a", "+bitexact", os.path.join(salida, nombre + ".ogg")],
                               check=True)
            lista.append({"name": "darkcraft:enemigos/" + nombre, "attenuation_distance": 20})
        clave = "subtitles.darkcraft." + evento
        sj[evento] = {"subtitle": clave, "sounds": lista}
        es[clave], en[clave] = sub_es, sub_en
    with open(sj_ruta, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(sj.items())), f, indent=2)
        f.write("\n")


def main():
    es, en = {}, {}
    if "--textos" not in sys.argv:
        import hueco
        import hueco_mov
        hueco.guardar()
        hueco_mov.guardar()
        icono_hueco()
        particulas()
        sonidos(es, en)
    else:
        for evento, (a, b, _) in SONIDOS.items():
            es["subtitles.darkcraft." + evento], en["subtitles.darkcraft." + evento] = a, b
    textos(es, en)
    print("enemigos: textos, objeto, particulas y sonidos")


if __name__ == "__main__":
    main()
