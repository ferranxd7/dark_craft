"""Lo de los animales de la Ciudad Portuaria (parte 11h) que no es el modelo (el modelo, las texturas y las animaciones salen de
Blender: tools/blender/animales3d.py): sus sonidos ("sonidos realistas"), sus nombres y lo que sueltan.

Los sonidos: la gaviota (los graznidos —el "kiau", el doble y la llamada larga que parece una risa—, el chillido al hacerle
dano y el de morir), el aleteo al levantar el vuelo, el aguila (el grito largo y ronco que baja, los "kip-kip" cortos, el dano
y la muerte) y el jabali (los gruñidos, el chillido, la muerte, el bufido de la carga y los chillidos de las crias). Todo
sintetizado como lo hace un animal: una fuente (los armonicos de una nota que sube y baja, con su temblor —jitter y shimmer— y
algo de subarmonicos, que lo hace ronco) que pasa por un filtro de formantes que cambian con el tiempo (la boca y el pico),
mas el aire (ruido con la misma forma). Se escriben en OGG (mono, 44,1 kHz) con ffmpeg y libvorbis.

    python3 tools/fauna/fauna.py              # sounds/fauna/*.ogg, sounds.json, los nombres (lang) y el botin
    python3 tools/fauna/fauna.py --vista DIR  # ademas, el espectrograma de cada sonido (para revisarlos sin oirlos)
"""
import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from scipy.signal import butter, sosfilt, stft, istft

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
ASSETS = os.path.join(RAIZ, "src", "main", "resources", "assets", "darkcraft")
SR = 44100


# ------------------------------------------------------------------ las piezas

def muestras(dur):
    return max(1, int(round(dur * SR)))


def suavizar(v, ventana):
    if ventana < 2:
        return v
    k = np.hanning(ventana)
    k /= k.sum()
    pad = ventana // 2
    return np.convolve(np.pad(v, (pad, pad), mode="edge"), k, mode="same")[pad:pad + len(v)]


def contorno(puntos, dur, suave=0.008):
    """Una curva (la nota, un formante...) por puntos (t de 0 a 1, valor), suavizada."""
    n = muestras(dur)
    t = np.linspace(0, 1, n)
    xs, ys = zip(*puntos)
    return suavizar(np.interp(t, xs, ys), int(suave * SR))


def ruido_suave(n, corte, rng):
    """Ruido que cambia despacio (pasa bajos en corte Hz), con desviacion 1."""
    w = rng.standard_normal(n + 2048)
    sos = butter(2, min(corte / (SR / 2), 0.99), "low", output="sos")
    y = sosfilt(sos, w)[2048:]
    return y / (y.std() + 1e-9)


def envolvente(puntos, dur):
    """La fuerza del sonido por puntos (t de 0 a 1, valor), sin suavizar (los ataques son rapidos)."""
    n = muestras(dur)
    t = np.linspace(0, 1, n)
    xs, ys = zip(*puntos)
    return np.interp(t, xs, ys)


class Formantes:
    """El filtro de la boca: picos (centro —un numero o una curva—, ancho, fuerza), un suelo, ceros (centro, ancho, hondo) y
    la caida de los agudos por encima de `caida` Hz."""

    def __init__(self, picos, suelo=0.02, ceros=(), caida=7000):
        self.picos = picos
        self.suelo = suelo
        self.ceros = ceros
        self.caida = caida

    def __call__(self, f, i=None):
        g = np.full(np.shape(f), self.suelo, dtype=np.float64)
        for centro, ancho, fuerza in self.picos:
            c = centro if np.isscalar(centro) else (centro if i is None else centro[i])
            g = g + fuerza / (1 + ((f - c) / ancho) ** 2)
        for centro, ancho, hondo in self.ceros:
            g = g * (1 - hondo / (1 + ((f - centro) / ancho) ** 2))
        g = g / (1 + (np.maximum(f - self.caida, 0) / 2500) ** 2)
        return g


def voz(f0, forma, rng, jitter=0.01, jitter_rapido=40, shimmer=0.06, subarm=0.0, nmax=60):
    """Los armonicos de la nota f0 (una curva en Hz) pasados por los formantes: cada armonico con la fuerza del filtro en su
    frecuencia de cada momento. jitter: lo que tiembla la nota; subarm: los medios armonicos (la voz rota, ronca)."""
    n = len(f0)
    f = f0 * (1 + jitter * ruido_suave(n, jitter_rapido, rng))
    fase = 2 * np.pi * np.cumsum(f) / SR
    out = np.zeros(n)
    for k in range(1, nmax + 1):
        fk = k * f
        if fk.min() > 0.45 * SR:
            break
        a = forma(fk) * (1 + shimmer * ruido_suave(n, 70, rng))
        a[fk > 0.45 * SR] = 0
        out += a * np.sin(k * fase + rng.uniform(0, 2 * np.pi))
    if subarm > 0:
        mod = np.clip(0.6 + 0.6 * ruido_suave(n, 25, rng), 0, 1.5)
        for k in range(1, nmax + 1):
            fk = (k - 0.5) * f
            if fk.min() > 0.45 * SR:
                break
            a = subarm * forma(fk) * mod
            a[fk > 0.45 * SR] = 0
            out += a * np.sin((k - 0.5) * fase + rng.uniform(0, 2 * np.pi))
    return out


def aire(n, forma, rng, nperseg=1024):
    """Ruido con la forma del filtro (que puede cambiar con el tiempo: la forma recibe la frecuencia y el momento 0..1)."""
    w = rng.standard_normal(n + nperseg)
    fr, tt, Z = stft(w, SR, nperseg=nperseg)
    tt = np.clip(tt / ((n + nperseg) / SR), 0, 1)
    for j, t in enumerate(tt):
        Z[:, j] *= forma(fr, t)
    _, y = istft(Z, SR, nperseg=nperseg)
    y = y[:n]
    return y / (np.abs(y).max() + 1e-9)


def pasa(y, lo=None, hi=None, orden=4):
    if lo and hi:
        sos = butter(orden, [lo / (SR / 2), hi / (SR / 2)], "band", output="sos")
    elif lo:
        sos = butter(orden, lo / (SR / 2), "high", output="sos")
    else:
        sos = butter(orden, hi / (SR / 2), "low", output="sos")
    return sosfilt(sos, y)


def silencio(dur):
    return np.zeros(muestras(dur))


def junta(*trozos):
    """Une trozos: (senal, en_segundos) o senales seguidas."""
    fin = 0
    for t in trozos:
        if isinstance(t, tuple):
            fin = max(fin, muestras(t[1]) + len(t[0]))
        else:
            fin += len(t)
    out = np.zeros(fin)
    pos = 0
    for t in trozos:
        if isinstance(t, tuple):
            s, a = t
            i = muestras(a)
            out[i:i + len(s)] += s
        else:
            out[pos:pos + len(t)] += t
            pos += len(t)
    return out


def norma(y, pico=0.85):
    y = y - np.mean(y)
    # un poco de reverberacion corta de campo abierto (primeras reflexiones del suelo): asi no suena "seco" de sintetizador
    eco = np.zeros_like(y)
    for retraso, fuerza in ((0.011, 0.18), (0.023, 0.10), (0.041, 0.05)):
        i = muestras(retraso)
        eco[i:] += fuerza * y[:-i]
    y = y + pasa(eco, hi=5000, orden=2)
    m = np.abs(y).max()
    y = y / (m + 1e-9) * pico
    # sin chasquidos al principio ni al final
    k = muestras(0.004)
    y[:k] *= np.linspace(0, 1, k)
    y[-k:] *= np.linspace(1, 0, k)
    return y


# ------------------------------------------------------------------ la gaviota

def kiau(rng, dur=0.34, f_ini=950, f_pico=1350, f_fin=720, ronco=0.08, fuerza=1.0):
    """El "kiau" de la gaviota: la nota sube rapido y baja larga; el pico abierto (los formantes bajan: de "i" a "au")."""
    f0 = contorno([(0, f_ini), (0.12, f_pico), (0.35, f_pico * 0.95), (1, f_fin)], dur)
    n = len(f0)
    F1 = contorno([(0, 1900), (0.15, 1650), (1, 1250)], dur, 0.02)
    F2 = contorno([(0, 3700), (0.12, 3200), (1, 2400)], dur, 0.02)
    forma = Formantes([(F1, 520, 1.0), (F2, 750, 0.65), (4800, 1300, 0.22)], suelo=0.03)
    idx = np.arange(n)
    s = voz(f0, lambda fk: forma(fk, idx), rng, jitter=0.012, shimmer=0.08, subarm=ronco)
    s = s / (np.abs(s).max() + 1e-9)
    a = aire(n, lambda fr, t: Formantes([(1600 - 300 * t, 700, 1.0), (3200 - 700 * t, 900, 0.6)], suelo=0.01)(fr), rng)
    env = envolvente([(0, 0), (0.04, 1.0), (0.3, 0.92), (0.7, 0.75), (1, 0)], dur)
    return (s + 0.07 * a) * env * fuerza


def ja(rng, dur=0.12, f=1050, fuerza=1.0):
    """Una nota corta de la llamada larga ("ja")."""
    f0 = contorno([(0, f * 0.97), (0.3, f * 1.04), (1, f * 0.9)], dur)
    n = len(f0)
    forma = Formantes([(1350, 480, 1.0), (2700, 700, 0.6), (4500, 1200, 0.2)], suelo=0.03)
    s = voz(f0, forma, rng, jitter=0.012, shimmer=0.08, subarm=0.1)
    s = s / (np.abs(s).max() + 1e-9)
    a = aire(n, lambda fr, t: Formantes([(1400, 700, 1.0), (2800, 900, 0.5)])(fr), rng)
    env = envolvente([(0, 0), (0.1, 1.0), (0.55, 0.8), (1, 0)], dur)
    return (s + 0.08 * a) * env * fuerza


def gaviota_grito1(rng):
    return kiau(rng)


def gaviota_grito2(rng):
    return junta(kiau(rng, 0.3, 980, 1400, 760), silencio(0.1), kiau(rng, 0.32, 930, 1320, 700, fuerza=0.9))


def gaviota_grito3(rng):
    """La llamada larga: un "kiaaau" largo y la risa: notas cortas que bajan y se apagan."""
    trozos = [kiau(rng, 0.55, 1000, 1320, 860), silencio(0.16)]
    for i in range(7):
        trozos.append(ja(rng, 0.13 - 0.004 * i, 1150 - 40 * i, 1.0 - 0.06 * i))
        trozos.append(silencio(0.055 + 0.004 * i))
    return junta(*trozos)


def gaviota_grito4(rng):
    """Tres "kiau" cortos de alarma."""
    return junta(kiau(rng, 0.2, 1100, 1500, 950), silencio(0.07), kiau(rng, 0.2, 1080, 1480, 930, fuerza=0.95),
                 silencio(0.07), kiau(rng, 0.22, 1050, 1450, 880, fuerza=0.9))


def gaviota_dano(rng):
    """El chillido corto y roto de cuando le dan ("kek")."""
    dur = 0.2
    f0 = contorno([(0, 1500), (0.2, 1750), (1, 1250)], dur)
    n = len(f0)
    forma = Formantes([(2100, 700, 1.0), (3900, 900, 0.6)], suelo=0.04)
    s = voz(f0, forma, rng, jitter=0.03, jitter_rapido=150, shimmer=0.15, subarm=0.35)
    s = s / (np.abs(s).max() + 1e-9)
    a = aire(n, lambda fr, t: Formantes([(2200, 900, 1.0), (4000, 1200, 0.6)])(fr), rng)
    env = envolvente([(0, 0), (0.06, 1), (0.5, 0.8), (1, 0)], dur)
    return (s + 0.25 * a) * env


def gaviota_muerte(rng):
    dur = 0.5
    f0 = contorno([(0, 1300), (0.15, 1400), (1, 600)], dur)
    n = len(f0)
    forma = Formantes([(1700, 600, 1.0), (3300, 800, 0.5)], suelo=0.03)
    s = voz(f0, forma, rng, jitter=0.03, jitter_rapido=120, shimmer=0.15, subarm=0.3)
    s = s / (np.abs(s).max() + 1e-9)
    a = aire(n, lambda fr, t: Formantes([(1800 - 600 * t, 800, 1.0)])(fr), rng)
    env = envolvente([(0, 0), (0.05, 1), (0.4, 0.7), (1, 0)], dur)
    return (s + 0.2 * a) * env


def aletazo(rng, fuerza=1.0, dur=0.1):
    """Un aletazo: el golpe sordo del aire (ruido grave) y el siseo de las plumas."""
    n = muestras(dur)
    t = np.arange(n) / SR
    golpe = pasa(rng.standard_normal(n), 60, 320) * np.exp(-t / 0.022)
    plumas = pasa(rng.standard_normal(n), 500, 2600) * np.exp(-t / 0.035)
    ataque = np.clip(t / 0.006, 0, 1)
    return (golpe / (np.abs(golpe).max() + 1e-9) + 0.45 * plumas / (np.abs(plumas).max() + 1e-9)) * ataque * fuerza


def aleteo1(rng):
    return junta((aletazo(rng, 1.0), 0), (aletazo(rng, 0.9), 0.13), (aletazo(rng, 0.85), 0.25), (aletazo(rng, 0.7), 0.37),
                 (aletazo(rng, 0.5), 0.5))


def aleteo2(rng):
    return junta((aletazo(rng, 0.95, 0.12), 0), (aletazo(rng, 1.0, 0.12), 0.15), (aletazo(rng, 0.8, 0.11), 0.29),
                 (aletazo(rng, 0.6), 0.42))


# ------------------------------------------------------------------ el aguila

def chillido(rng, dur, puntos, ronco=0.25, aire_=0.35, forma=None, jit=0.025):
    """El grito ronco de una rapaz: la nota alta con mucho temblor rapido, subarmonicos y aire alrededor de la nota."""
    f0 = contorno(puntos, dur)
    n = len(f0)
    forma = forma or Formantes([(2900, 900, 1.0), (5600, 1500, 0.45)], suelo=0.03, caida=9000)
    s = voz(f0, forma, rng, jitter=jit, jitter_rapido=220, shimmer=0.18, subarm=ronco)
    s = s / (np.abs(s).max() + 1e-9)
    idx_t = np.linspace(0, 1, n)

    def forma_aire(fr, t):
        c = np.interp(t, idx_t, f0)
        return 1 / (1 + ((fr - c) / 450) ** 2) + 0.5 / (1 + ((fr - 2 * c) / 800) ** 2)
    a = aire(n, forma_aire, rng)
    return s + aire_ * a


def aguila_grito1(rng):
    """El grito largo: "kii-iiii-arr", ronco, que sube un poco y baja (el de las rapaces que se oye de lejos)."""
    dur = 1.35
    s = chillido(rng, dur, [(0, 2300), (0.06, 2950), (0.25, 2850), (0.7, 2450), (1, 1850)])
    trem = 1 + 0.1 * np.sin(2 * np.pi * 21 * np.arange(len(s)) / SR)
    env = envolvente([(0, 0), (0.03, 0.8), (0.08, 1.0), (0.55, 0.85), (0.85, 0.5), (1, 0)], dur)
    return s * env * trem


def aguila_grito2(rng):
    """Los "kip-kip" cortos del aguila real."""
    trozos = []
    for i in range(4):
        d = 0.11
        f = 2050 + 60 * (i % 2)
        s = chillido(rng, d, [(0, f * 0.92), (0.35, f * 1.12), (1, f * 0.85)], ronco=0.08, aire_=0.15, jit=0.01,
                     forma=Formantes([(2300, 700, 1.0), (4600, 1200, 0.4)], suelo=0.03))
        trozos.append(s * envolvente([(0, 0), (0.12, 1), (0.6, 0.8), (1, 0)], d) * (1 - 0.08 * i))
        trozos.append(silencio(0.095))
    return junta(*trozos)


def aguila_dano(rng):
    dur = 0.38
    s = chillido(rng, dur, [(0, 2600), (0.2, 3050), (1, 2150)], ronco=0.4, aire_=0.45)
    return s * envolvente([(0, 0), (0.05, 1), (0.6, 0.8), (1, 0)], dur)


def aguila_muerte(rng):
    dur = 0.85
    s = chillido(rng, dur, [(0, 2700), (0.1, 2900), (1, 1300)], ronco=0.45, aire_=0.45)
    return s * envolvente([(0, 0), (0.05, 1), (0.5, 0.6), (1, 0)], dur)


# ------------------------------------------------------------------ el jabali

def gruñido(rng, dur=0.3, f=110, fuerza=1.0):
    """Un gruñido: una nota grave y rota (mucho temblor y subarmonicos), por la nariz (un cero hacia 800 Hz), y el resoplido."""
    f0 = contorno([(0, f * 0.9), (0.3, f * 1.08), (1, f * 0.78)], dur)
    n = len(f0)
    forma = Formantes([(420, 170, 1.0), (1150, 320, 0.55), (2400, 520, 0.2)], suelo=0.015, ceros=[(800, 120, 0.6)],
                      caida=3500)
    s = voz(f0, forma, rng, jitter=0.06, jitter_rapido=90, shimmer=0.22, subarm=0.35, nmax=80)
    s = s / (np.abs(s).max() + 1e-9)
    a = aire(n, lambda fr, t: Formantes([(500, 300, 1.0), (1300, 500, 0.5)], suelo=0.02, caida=2500)(fr), rng)
    env = envolvente([(0, 0), (0.08, 0.8), (0.3, 1.0), (0.75, 0.6), (1, 0)], dur)
    return (s + 0.16 * a) * env * fuerza


def jabali_grunido1(rng):
    return gruñido(rng, 0.32, 112)


def jabali_grunido2(rng):
    return junta(gruñido(rng, 0.2, 120), silencio(0.07), gruñido(rng, 0.26, 105, 0.9))


def jabali_grunido3(rng):
    return junta(gruñido(rng, 0.13, 92), silencio(0.07), gruñido(rng, 0.13, 88, 0.95), silencio(0.07),
                 gruñido(rng, 0.16, 84, 0.9))


def jabali_grunido4(rng):
    return junta(gruñido(rng, 0.45, 98), silencio(0.12), gruñido(rng, 0.18, 104, 0.7))


def chillido_cerdo(rng, dur, puntos, ronco=0.35):
    f0 = contorno(puntos, dur)
    n = len(f0)
    forma = Formantes([(1200, 500, 1.0), (2600, 700, 0.7), (4000, 1000, 0.3)], suelo=0.03, caida=6000)
    s = voz(f0, forma, rng, jitter=0.03, jitter_rapido=160, shimmer=0.2, subarm=ronco)
    s = s / (np.abs(s).max() + 1e-9)
    a = aire(n, lambda fr, t: Formantes([(1300, 700, 1.0), (2800, 900, 0.6)])(fr), rng)
    return s + 0.3 * a


def jabali_dano(rng):
    dur = 0.55
    s = chillido_cerdo(rng, dur, [(0, 650), (0.2, 1050), (0.6, 1000), (1, 760)])
    return s * envolvente([(0, 0), (0.05, 1), (0.7, 0.85), (1, 0)], dur)


def jabali_dano2(rng):
    dur = 0.38
    s = chillido_cerdo(rng, dur, [(0, 720), (0.25, 1150), (1, 820)], ronco=0.45)
    return s * envolvente([(0, 0), (0.06, 1), (0.6, 0.8), (1, 0)], dur)


def jabali_muerte(rng):
    dur = 1.0
    s = chillido_cerdo(rng, dur, [(0, 950), (0.15, 1050), (1, 420)], ronco=0.5)
    s = s * envolvente([(0, 0), (0.04, 1), (0.5, 0.7), (1, 0)], dur)
    return junta(s, silencio(0.05), gruñido(rng, 0.3, 80, 0.6))


def bufido(rng, dur=0.26):
    """El resoplido por la nariz antes de embestir."""
    n = muestras(dur)
    a = aire(n, lambda fr, t: Formantes([(1200, 600, 1.0), (450, 250, 0.6), (2500, 700, 0.3)], suelo=0.02)(fr), rng)
    rugoso = 1 + 0.35 * np.sin(2 * np.pi * 38 * np.arange(n) / SR)
    return a * rugoso * envolvente([(0, 0), (0.08, 1), (0.5, 0.75), (1, 0)], dur)


def jabali_carga(rng):
    return junta(bufido(rng), silencio(0.05), gruñido(rng, 0.14, 95), silencio(0.05), gruñido(rng, 0.14, 100, 0.95),
                 silencio(0.05), gruñido(rng, 0.18, 92, 0.9))


def jabali_carga2(rng):
    return junta(bufido(rng, 0.32), silencio(0.06), gruñido(rng, 0.3, 90))


def chillidito(rng, dur=0.14, f=1250, fuerza=1.0):
    f0 = contorno([(0, f * 0.88), (0.35, f * 1.18), (1, f * 0.95)], dur)
    n = len(f0)
    forma = Formantes([(1800, 600, 1.0), (3500, 800, 0.5)], suelo=0.03)
    s = voz(f0, forma, rng, jitter=0.015, jitter_rapido=80, shimmer=0.1, subarm=0.12)
    s = s / (np.abs(s).max() + 1e-9)
    return s * envolvente([(0, 0), (0.12, 1), (0.6, 0.8), (1, 0)], dur) * fuerza


def jabali_cria1(rng):
    return junta(chillidito(rng), silencio(0.08), chillidito(rng, 0.12, 1350, 0.85))


def jabali_cria2(rng):
    return junta(chillidito(rng, 0.16, 1150), silencio(0.06), chillidito(rng, 0.1, 1300, 0.8), silencio(0.06),
                 chillidito(rng, 0.12, 1220, 0.75))


# ------------------------------------------------------------------ al juego

SONIDOS = {
    # evento: (subtitulo es, subtitulo en, distancia a la que se deja de oir, [(fichero, funcion, peso)])
    "gaviota.grito": ("Grazna una gaviota", "Seagull squawks", 32, [
        ("gaviota_grito1", gaviota_grito1, 3), ("gaviota_grito2", gaviota_grito2, 2), ("gaviota_grito3", gaviota_grito3, 1),
        ("gaviota_grito4", gaviota_grito4, 1)]),
    "gaviota.dano": ("Gaviota herida", "Seagull hurts", 16, [("gaviota_dano", gaviota_dano, 1)]),
    "gaviota.muerte": ("Muere una gaviota", "Seagull dies", 16, [("gaviota_muerte", gaviota_muerte, 1)]),
    "ave.aleteo": ("Aleteo", "Wings flap", 16, [("aleteo1", aleteo1, 1), ("aleteo2", aleteo2, 1)]),
    "aguila.grito": ("Grita un águila", "Eagle screams", 72, [
        ("aguila_grito1", aguila_grito1, 3), ("aguila_grito2", aguila_grito2, 2)]),
    "aguila.dano": ("Águila herida", "Eagle hurts", 24, [("aguila_dano", aguila_dano, 1)]),
    "aguila.muerte": ("Muere un águila", "Eagle dies", 24, [("aguila_muerte", aguila_muerte, 1)]),
    "jabali.grunido": ("Gruñe un jabalí", "Boar grunts", 16, [
        ("jabali_grunido1", jabali_grunido1, 1), ("jabali_grunido2", jabali_grunido2, 1),
        ("jabali_grunido3", jabali_grunido3, 1), ("jabali_grunido4", jabali_grunido4, 1)]),
    "jabali.dano": ("Jabalí herido", "Boar hurts", 20, [("jabali_dano", jabali_dano, 1), ("jabali_dano2", jabali_dano2, 1)]),
    "jabali.muerte": ("Muere un jabalí", "Boar dies", 20, [("jabali_muerte", jabali_muerte, 1)]),
    "jabali.carga": ("Un jabalí embiste", "Boar charges", 24, [("jabali_carga", jabali_carga, 1),
                                                                ("jabali_carga2", jabali_carga2, 1)]),
    "jabali.cria": ("Chilla un jabato", "Boarlet squeals", 12, [("jabali_cria1", jabali_cria1, 1),
                                                                 ("jabali_cria2", jabali_cria2, 1)]),
}


def escribir_ogg(y, ruta):
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, "s.wav")
        with wave.open(w, "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(SR)
            f.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-c:a", "libvorbis", "-q:a", "5", "-ac", "1",
                        "-fflags", "+bitexact", "-flags:a", "+bitexact", ruta], check=True)


def espectrograma(y, ruta, titulo):
    from PIL import Image, ImageDraw
    f, t, Z = stft(y, SR, nperseg=1024, noverlap=896)
    S = 20 * np.log10(np.abs(Z) + 1e-6)
    S = np.clip((S - S.max() + 70) / 70, 0, 1)
    S = S[f <= 8000][::-1]
    img = Image.fromarray((S * 255).astype(np.uint8)).resize((max(200, S.shape[1] * 2), 300))
    img = img.convert("RGB")
    ImageDraw.Draw(img).text((4, 4), titulo, fill=(255, 200, 0))
    img.save(ruta)


def escribir(vista=None):
    salida = os.path.join(ASSETS, "sounds", "fauna")
    os.makedirs(salida, exist_ok=True)
    sj_ruta = os.path.join(ASSETS, "sounds.json")
    sj = {}
    if os.path.exists(sj_ruta):
        with open(sj_ruta, encoding="utf-8") as f:
            sj = {k: v for k, v in json.load(f).items() if k not in SONIDOS}
    es, en = {}, {}
    semilla = 1100
    for evento, (sub_es, sub_en, dist, ficheros) in SONIDOS.items():
        lista = []
        for nombre, fn, peso in ficheros:
            semilla += 1
            y = norma(fn(np.random.default_rng(semilla)))
            escribir_ogg(y, os.path.join(salida, nombre + ".ogg"))
            if vista:
                os.makedirs(vista, exist_ok=True)
                espectrograma(y, os.path.join(vista, nombre + ".png"), f"{nombre} {len(y) / SR:.2f} s")
            e = {"name": "darkcraft:fauna/" + nombre, "attenuation_distance": dist}
            if peso != 1:
                e["weight"] = peso
            lista.append(e)
        clave = "subtitles.darkcraft." + evento
        sj[evento] = {"subtitle": clave, "sounds": lista}
        es[clave], en[clave] = sub_es, sub_en
    with open(sj_ruta, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(sj.items())), f, indent=2)
        f.write("\n")
    return es, en


NOMBRES = {"gaviota": ("Gaviota", "Seagull"), "aguila": ("Águila", "Eagle"), "jabali": ("Jabalí", "Wild Boar")}


def textos(es, en):
    """Los nombres de los animales y los subtitulos de sus sonidos en los ficheros de idioma, sin tocar lo demas (los bloques
    los escribe tools/bloques/bloques.py y los biomas tools/mapa/exportar.py)."""
    for n, (a, b) in NOMBRES.items():
        es["entity.darkcraft." + n] = a
        en["entity.darkcraft." + n] = b
    for nombre, d in (("es_es", es), ("en_us", en)):
        ruta = os.path.join(ASSETS, "lang", nombre + ".json")
        viejo = {}
        if os.path.exists(ruta):
            with open(ruta, encoding="utf-8") as f:
                viejo = json.load(f)
        # (solo lo de los animales: el maniqui y los sonidos del combate son de tools/combate)
        suyos = {"entity.darkcraft." + n for n in NOMBRES} | {"subtitles.darkcraft." + ev for ev in SONIDOS}
        viejo = {k: v for k, v in viejo.items() if k not in suyos}
        viejo.update(d)
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(viejo.items())), f, indent=2)
            f.write("\n")


def _cuenta(cosa, minimo, maximo, saqueo=1, asado=None):
    """Una entrada del botin: el objeto, cuantos (min..max), uno mas por nivel de saqueo y, si se dice, asado si ardia."""
    f = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": minimo, "max": maximo}}]
    if asado:
        f.append({"function": "minecraft:furnace_smelt", "conditions": [{"condition": "minecraft:entity_properties",
                                                                         "entity": "this",
                                                                         "predicate": {"flags": {"is_on_fire": True}}}]})
    f.append({"function": "minecraft:looting_enchant", "count": {"type": "minecraft:uniform", "min": 0, "max": saqueo}})
    return {"rolls": 1, "entries": [{"type": "minecraft:item", "name": cosa, "functions": f}]}


# lo que sueltan (objetos del juego de momento, como lo de los jarrones: cuando el mod tenga los suyos, van aqui)
BOTIN = {
    "gaviota": [_cuenta("minecraft:feather", 0, 2)],
    "aguila": [_cuenta("minecraft:feather", 1, 3)],
    "jabali": [_cuenta("minecraft:porkchop", 1, 3, asado=True), _cuenta("minecraft:leather", 0, 2)],
    "jabali_viejo": [_cuenta("minecraft:porkchop", 2, 4, asado=True), _cuenta("minecraft:leather", 1, 3)],
}


def botin():
    d = os.path.join(RAIZ, "src", "main", "resources", "data", "darkcraft", "loot_tables", "entities")
    os.makedirs(d, exist_ok=True)
    for n, pools in BOTIN.items():
        with open(os.path.join(d, n + ".json"), "w", encoding="utf-8") as f:
            json.dump({"type": "minecraft:entity", "pools": pools}, f, indent=2)
            f.write("\n")


if __name__ == "__main__":
    a = sys.argv[1:]
    vista = a[a.index("--vista") + 1] if "--vista" in a else None
    es, en = escribir(vista)
    textos(es, en)
    botin()
    print("sonidos:", sum(len(v[3]) for v in SONIDOS.values()), "eventos:", len(SONIDOS))
