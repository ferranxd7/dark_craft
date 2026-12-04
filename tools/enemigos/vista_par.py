"""Dibujos de dos cuerpos juntos sin el juego (parte 13b3): el caballero (el cuerpo del jugador, con la piel de prueba y su arma
como cajas de color) y el soldado hueco (con su textura y sus armas como cajas), cada uno con su animacion, en su sitio y
girado; para revisar los golpes criticos (la mano en el hombro, la hoja que entra por la espalda y sale por el pecho, la patada).

    import vista_par as VP
    VP.tira(mov_jugador, mov_soldado, carpeta, d=0.75, frente=False)    # el soldado a d bloques delante, de espaldas o de cara

Usa el dibujante de `vista_malla` (una textura: la del soldado a la izquierda y la piel de prueba, a 8 x, a la derecha).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))

import cuerpo as C  # noqa: E402
import hueco as H  # noqa: E402
import hueco_mov as HM  # noqa: E402
import malla3d as M  # noqa: E402
import vista_cuerpo as VC  # noqa: E402
import vista_malla as V  # noqa: E402

ESC_J = 0.9375 / 16.0           # pixeles del modelo del jugador a bloques
_CACHE = {}


def _datos():
    if not _CACHE:
        ps, tex_s = H.hacer(("capacete",))
        ps = [p for p in ps if p.grupo is None or p.grupo == "capacete"]
        piel = np.repeat(np.repeat(VC.piel_prueba(), 8, axis=0), 8, axis=1)
        atlas = np.zeros((512, 1024, 4), np.uint8)
        atlas[:, :512] = np.asarray(tex_s, np.uint8)[:512, :512]
        atlas[:, 512:] = piel
        _CACHE.update(esq_j=C.esqueleto_jugador(), malla_j=C.malla_jugador(), esq_s=H.esqueleto(), ps=ps, atlas=atlas)
    return _CACHE


def _caja(P, col):
    """Las caras de una caja (8 puntos, en bloques) de un color (modo 4)."""
    out = []
    for c in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]:
        n = np.cross(P[c[1]] - P[c[0]], P[c[2]] - P[c[0]])
        n = n / max(np.linalg.norm(n), 1e-9)
        for tri in ((c[0], c[1], c[2]), (c[0], c[2], c[3])):
            out.append((P[list(tri)], np.array([n] * 3), [col] * 3, 4))
    return out


def jugador(pose, arma="espada", donde=(0.0, 0.0, 0.0), giro=0.0, escudo=False):
    """Los triangulos del jugador con la pose (en bloques; mira a +z si giro es 0) y su arma (de `vista_cuerpo`)."""
    d = _datos()
    esq = d["esq_j"]
    c, s = math.cos(math.radians(giro)), math.sin(math.radians(giro))
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    o = np.asarray(donde, float)
    out = []
    for nombre, capa, P, UV, caras in C.deformar(esq, d["malla_j"], pose):
        Q = (P * ESC_J) @ R.T + o
        for cara in caras:
            n = np.cross(Q[cara[1]] - Q[cara[0]], Q[cara[2]] - Q[cara[0]])
            if np.linalg.norm(n) < 1e-12 and len(cara) > 3:
                n = np.cross(Q[cara[2]] - Q[cara[0]], Q[cara[3]] - Q[cara[0]])
            n = n / max(np.linalg.norm(n), 1e-12)
            uv = [((512 + UV[i][0] * 8) / 1024.0, UV[i][1] * 8 / 512.0) for i in cara]
            ts = [(0, 1, 2)] if len(cara) == 3 else [(0, 1, 2), (0, 2, 3)]
            for t in ts:
                out.append((Q[[cara[k] for k in t]], np.array([n] * 3), [uv[k] for k in t], 0))
    mundo = esq.mundo(pose)
    cajas = []
    if arma:
        cajas += VC.caras_arma(esq, mundo, arma=VC.ARMAS.get(arma, VC.ESPADA))
    if escudo:
        cajas += VC.caras_arma(esq, mundo, lado="i", arma=VC.ESCUDO)
    for P, caras, col in cajas:
        Q = (P * ESC_J) @ R.T + o
        out += _caja(Q, (col[0] / 255.0, col[1] / 255.0))
    return out


def soldado(pose, donde=(0.0, 0.0, 0.0), giro=0.0):
    """Los triangulos del soldado con la pose (en bloques; mira a +z si giro es 0) y sus armas (cajas)."""
    d = _datos()
    esq = d["esq_s"]
    defo = M.deformar(d["ps"], esq, pose)
    c, s = math.cos(math.radians(giro)), math.sin(math.radians(giro))
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    armas = []
    for P, N, uv, modo in HM.armas(esq, pose):
        armas.append((P @ R.T + np.asarray(donde, float), N @ R.T, uv, modo))
    return V.triangulos(defo, 1024, 512, donde=donde, giro=giro, extra=armas)


# (las camaras, contadas desde el punto entre los dos: z = d / 2)
CAMARAS = {"lado": ((-4.6, 1.2, 0.0), (0.0, 0.9, 0.0)), "otro_lado": ((4.6, 1.2, 0.0), (0.0, 0.9, 0.0)),
           "tres_cuartos": ((-3.2, 1.8, -2.8), (0.0, 0.85, 0.0)), "frente": ((0.8, 1.4, 4.6), (0.0, 0.9, 0.0)),
           "detras": ((0.8, 1.6, -4.4), (0.0, 0.9, 0.0)), "arriba": ((-1.0, 5.0, 0.0), (0.0, 0.5, 0.0))}


def avance_de(clip_avance):
    """Lo que se ha movido el soldado de verdad (bloques, hacia donde mira) a los t segundos, con el `avance` de su clip (desde,
    hasta, bloques; o varios tramos seguidos): el juego lo mueve a ritmo fijo."""
    if not clip_avance:
        return lambda t: 0.0
    tramos = [tuple(clip_avance[k:k + 3]) for k in range(0, len(clip_avance), 3)]
    return lambda t: sum(c * min(1.0, max(0.0, (t - a) / (b - a))) for a, b, c in tramos)


def tira(mj, ms, carpeta, d=0.75, frente=False, arma="espada", escudo=False, n=10, camaras=("lado", "tres_cuartos"),
         nombre=None, tiempos=None, avance=None, avance_j=None):
    """Una tira de n fotogramas por camara: el jugador (`mj`, en el origen mirando a +z) y el soldado (`ms`, a `d` bloques
    delante: de espaldas o, con `frente`, de cara; `avance`: lo que se mueve de verdad, una funcion de t; `avance_j`, lo que se
    mueve el jugador hacia delante). Los dos con el mismo reloj."""
    av = avance or (lambda t: 0.0)
    avj = avance_j or (lambda t: 0.0)
    dd = _datos()
    largo = max(mj.largo, ms.largo)
    ts = tiempos or [largo * k / max(1, n - 1) for k in range(n)]
    filas = []
    for cam_n in camaras:
        cam, mira = CAMARAS[cam_n]
        cam = (cam[0], cam[1], cam[2] + d / 2)
        mira = (mira[0], mira[1], mira[2] + d / 2)
        cuadros = []
        for t in ts:
            pj = mj.pose(min(t, mj.largo), dd["esq_j"])
            pso = ms.pose(min(t, ms.largo), dd["esq_s"])
            dz = d + (-av(t) if frente else av(t))
            tris = V.suelo(r=4.0) + jugador(pj, arma=arma, escudo=escudo, donde=(0.0, 0.0, avj(t))) + \
                soldado(pso, donde=(0.0, 0.0, dz), giro=180.0 if frente else 0.0)
            img = V.dibujar(tris, dd["atlas"], cam, mira, ancho=220, alto=260, fov=40, ss=1)
            ImageDraw.Draw(img).text((4, 246), "%.2f" % t, fill=(255, 255, 255))
            cuadros.append(img)
        fila = Image.new("RGB", (220 * len(ts), 260))
        for k, c in enumerate(cuadros):
            fila.paste(c, (220 * k, 0))
        filas.append(fila)
    out = Image.new("RGB", (220 * len(ts), 260 * len(filas) + 16), (30, 30, 36))
    for k, f in enumerate(filas):
        out.paste(f, (0, 16 + 260 * k))
    nombre = nombre or (mj.nombre + "__" + ms.nombre)
    ImageDraw.Draw(out).text((4, 2), "%s  +  %s  (d %.2f, %s)" % (mj.nombre, ms.nombre, d, "de cara" if frente else "de espaldas"),
                             fill=(255, 255, 255))
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, nombre + ".png")
    out.save(ruta)
    return ruta
