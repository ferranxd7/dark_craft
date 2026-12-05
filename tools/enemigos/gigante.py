"""El caballero gigante (parte 13h1; el formulario de los enemigos de la Ciudad Portuaria: "enemigos grandes: un caballero
gigante"): uno de los centinelas del castillo, el doble de alto que un hombre (unos 3,9 bloques), que se ha quedado hueco como
los demas y sigue de guardia con su alabarda. El mismo esqueleto y las mismas placas que el caballero acorazado (`caballero.py`:
asi valen sus herramientas y lo que le pasa), a escala 2/16 en el juego, pero con lo suyo: el hierro ennegrecido y gastado con
las bandas de bronce por los cantos de las placas grandes, **el gran yelmo** (de cubo: la tapa plana, dos ranuras de vista, la
cruz de refuerzo remachada, los respiraderos redondos y las bandas de bronce) con **la corona de puntas** de bronce encima, y la
capa roja gastada con su cenefa de bronce. Los ojos brillan por las ranuras.

    python3 tools/enemigos/gigante.py               # cuerpos/caballero_gigante.json y su textura
    python3 tools/enemigos/gigante.py --vistas DIR  # dibujos sin el juego
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "combate"))
sys.path.insert(0, os.path.join(AQUI, "..", "bloques"))

import caballero as K  # noqa: E402
import hueco as H  # noqa: E402
import malla3d as M  # noqa: E402
import pintura as T  # noqa: E402

RAIZ = H.RAIZ
ASSETS = H.ASSETS
D = M.DENS
NOMBRE = "caballero_gigante"
ATLAS = 1024
# el doble que un hombre (en el juego: pixeles del modelo a bloques)
ESCALA = 2.0
GRUPOS = ("yelmo_gigante", "capa")


def esqueleto():
    """El del caballero acorazado (los del soldado, la capa y la cimera: los mismos huesos en el mismo orden)."""
    return K.esqueleto()


# ------------------------------------------------------------------ el gran yelmo y la corona

# el gran yelmo (de cubo): y, medio ancho, delante, detras, el centro en z (la tapa casi plana; la cara algo adelantada)
GRAN_YELMO = [(32.45, 0.14, 0.14, 0.14, 0.0), (32.43, 1.05, 1.12, 1.08, 0.0), (32.37, 1.82, 1.95, 1.86, 0.0),
              (32.2, 2.19, 2.38, 2.19, 0.0), (31.8, 2.3, 2.52, 2.3, 0.0), (31.0, 2.32, 2.56, 2.32, 0.0),
              (30.0, 2.32, 2.58, 2.32, 0.0), (29.0, 2.32, 2.59, 2.32, 0.0), (28.0, 2.32, 2.59, 2.32, -0.01),
              (27.2, 2.33, 2.57, 2.33, -0.03), (26.6, 2.36, 2.57, 2.36, -0.04), (26.25, 2.42, 2.62, 2.42, -0.04)]


def _cruz(x, y):
    """La banda de en medio de la cruz de refuerzo, levantada (una arista: con los lados del yelmo, de medio pixel)."""
    if 26.8 < y < 31.6 and abs(x) < 0.45:
        return 0.13 * max(0.0, 1 - abs(x) / 0.45) * min(1.0, (y - 26.8) / 0.3, (31.6 - y) / 0.3)
    return 0.0


def pintar_bronce(pz, pos, nor, den):
    """El bronce de la corona: dos lineas grabadas por el aro, una fila de remaches entre ellas y el verdin en lo hundido."""
    img = T.acero(pz, pos, nor, den, sem=223, base="#7a5a2c", oxido=0.1, golpes=0.35)
    rgb = img[..., :3].astype(float)
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    y0, y1 = CORONA_Y
    aro = (y > y0 - 0.02) & (y < y1 + 0.02) & (np.hypot(x, z) > 2.2)
    lin = aro & ((np.abs(y - (y0 + 0.13)) < 0.035) | (np.abs(y - (y1 - 0.13)) < 0.035))
    rgb[lin] *= 0.5
    ang = np.arctan2(x, z)
    paso = 2 * math.pi / 24
    fase = ((ang / paso) % 1.0 - 0.5) * paso * 2.5
    rem = aro & (fase ** 2 + (y - (y0 + y1) / 2) ** 2 < 0.085 ** 2)
    luz = np.clip(0.5 + (y - (y0 + y1) / 2) * 5, 0, 1)
    rgb[rem] = T.rampa(luz[rem], ["#3d2a14", "#9a7438", "#e0bf7a"])
    verdin = np.clip((T.ruido3(pos, 0.6, 227, 3) - 0.62) * 3.5, 0, 1) * lin.astype(float)
    rgb = rgb * (1 - 0.6 * verdin[..., None]) + T.col("#3f6b55") * 0.6 * verdin[..., None]
    img[..., :3] = np.clip(rgb, 0, 255).astype(img.dtype)
    return img


CORONA_Y = (31.7, 32.38)           # de abajo arriba
CORONA_FUERA = (2.42, 2.66, 2.42)  # medio ancho, delante, detras (por fuera del yelmo, con su forma)
CORONA_GRUESO = 0.17


def _corona_forma(mas=0.0):
    rx, zf, zb = CORONA_FUERA
    return M.superelipse(rx + mas, rx + mas, zf + mas, zb + mas, 2.25)


def pieza_corona():
    """La corona de puntas sobre el gran yelmo: el aro de bronce (con la forma del yelmo, algo por fuera: lo de dentro, el canto
    de arriba, lo de fuera y lo de abajo) y ocho puntas encima (piramides de cuatro caras; las de delante, detras y los lados,
    mas altas), algo echadas hacia fuera."""
    pz = M.Pieza("corona", 14.0 * D, 3.0 * D, pintor=pintar_bronce, parte="yelmo_gigante", grupo="yelmo_gigante")
    hb = lambda p, k: ("cabeza", "cabeza", 1.0)  # noqa: E731
    y0, y1 = CORONA_Y
    g = CORONA_GRUESO
    # (las secciones, en el orden en que las caras miran hacia fuera: lo de dentro sube, el canto va hacia fuera, lo de fuera
    # baja y lo de abajo vuelve hacia dentro)
    secs = [((0.0, y1 - 0.22, 0.0), (1.0, 0, 0), (0, 0, 1), _corona_forma(-g)),
            ((0.0, y1, 0.0), (1.0, 0, 0), (0, 0, 1), _corona_forma(-g)),
            ((0.0, y1, 0.0), (1.0, 0, 0), (0, 0, 1), _corona_forma(0.0)),
            ((0.0, y0, 0.0), (1.0, 0, 0), (0, 0, 1), _corona_forma(0.0)),
            ((0.0, y0, 0.0), (1.0, 0, 0), (0, 0, 1), _corona_forma(-0.16))]
    # (el tubo hace las caras hacia fuera si el camino baja: aqui sube y baja, asi que cada tramo se hace por separado)
    for k in range(len(secs) - 1):
        a, b = secs[k], secs[k + 1]
        baja = b[0][1] < a[0][1] - 1e-6
        sube = b[0][1] > a[0][1] + 1e-6
        if baja:
            M.tubo(pz, [a, b], 40, hb, v0=0.0, v1=0.5)
        elif sube:
            M.tubo(pz, [b, a], 40, hb, v0=0.5, v1=0.6, invertir=True)
        else:
            # (en la misma altura: si va hacia fuera, la cara mira arriba —el canto—; si vuelve hacia dentro, abajo)
            M.tubo(pz, [a, b], 40, hb, v0=0.6, v1=0.7)
    # las puntas
    forma = _corona_forma(-g / 2)
    for k in range(8):
        th = 2 * math.pi * k / 8
        a_, b_ = forma(th)
        cen = np.array([a_, y1, b_])
        a2, b2 = forma(th + 1e-3)
        t = np.array([a2 - a_, 0.0, b2 - b_])
        t /= np.linalg.norm(t)
        n = np.cross(np.array([0.0, 1.0, 0.0]), t)          # hacia fuera
        alto = 1.15 if k % 2 == 0 else 0.74
        w = 0.3 if k % 2 == 0 else 0.24
        punta = cen + np.array([0.0, alto, 0.0]) + n * 0.16
        base = [cen + t * w + n * g / 2, cen - t * w + n * g / 2, cen - t * w - n * g / 2, cen + t * w - n * g / 2]
        u0 = (0.04 + 0.115 * k) * pz.w
        pi = pz.punto(punta, (u0 + 0.05 * pz.w, pz.h * 0.72), hb(None, 0))
        bi = [pz.punto(p, (u0 + (0.0, 0.1, 0.1, 0.0)[j] * pz.w, pz.h * 0.99), hb(None, 0)) for j, p in enumerate(base)]
        for j in range(4):
            pz.cara(bi[j], bi[(j + 1) % 4], pi)
    return [pz]


# ------------------------------------------------------------------ todo

def piezas(con=GRUPOS):
    ps = []
    # lo de debajo (del soldado): la cota, la falda de malla, el gambeson y las calzas
    ps += [H.pieza_tronco(), K.pieza_falda_malla("d"), K.pieza_falda_malla("i")]
    for lado in ("d", "i"):
        g = H.pieza_gambeson(lado)
        g.pintor = H.pintar_cota
        ps += [g, H.pieza_pierna(lado)]
    # las placas (las del caballero acorazado)
    ps.append(K.pieza_coraza())
    ps += K.pieza_faldar() + K.pieza_culete() + K.pieza_gorjal()
    for lado in ("d", "i"):
        ps += K.pieza_escarcela(lado) + K.pieza_hombrera(lado) + K.pieza_brazales(lado) + K.pieza_codal(lado)
        ps += K.pieza_guantelete(lado)
        ps += [K.pieza_quijote(lado)] + K.pieza_rodillera(lado) + [K.pieza_greba(lado), K.pieza_escarpe(lado)]
    if "yelmo_gigante" in con:
        ps += K.pieza_yelmo(GRAN_YELMO, "yelmo_gigante", _cruz)
        ps += pieza_corona()
    ps += K.pieza_ojos()
    if "capa" in con:
        ps += K.pieza_capa()
    return ps


def hacer(con=GRUPOS):
    K.GIGANTE = True
    try:
        ps = piezas(con)
        for p in ps:
            p.normales()
        alto = M.empaquetar(ps, ATLAS)
        tex = M.pintar_atlas(ps, ATLAS, alto)
    finally:
        K.GIGANTE = False
    return ps, tex


def guardar():
    esq = esqueleto()
    ps, tex = hacer()
    nombres = [h.nombre for h in esq.huesos]
    var = {"huesos": [{"n": h.nombre, "padre": esq.i[h.padre] if h.padre else -1, "pivote": [round(float(v), 4) for v in h.pivote]}
                      for h in esq.huesos],
           "partes": M.a_json(ps, nombres, tex.shape[1], tex.shape[0]),
           "manos": {"d": [-H.MUNECA[0], 13.5, H.MUNECA[2]], "i": [H.MUNECA[0], 13.5, H.MUNECA[2]]},
           "agarres": {"d": [-H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]],
                       "i": [H.MUNECA[0], H.MUNECA[1] + H.AGARRE[1], H.MUNECA[2]]}}
    d = {"formato": 2, "textura": [tex.shape[1], tex.shape[0]], "escala": ESCALA / 16.0, "variantes": {"base": var}}
    ruta = os.path.join(ASSETS, "cuerpos", NOMBRE + ".json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
        f.write("\n")
    Image.fromarray(tex, "RGBA").save(os.path.join(ASSETS, "textures", "entity", NOMBRE + ".png"), optimize=True)
    n = sum(len(p.P) for p in ps)
    print("caballero gigante: %d piezas, %d puntos, %d caras, textura %dx%d -> %s" % (
        len(ps), n, sum(len(p.caras) for p in ps), tex.shape[1], tex.shape[0], os.path.relpath(ruta, RAIZ)))


CAMARAS = {"frente": ((0.3, 1.35, 3.6), (0, 1.05, 0), 38), "lado": ((-3.6, 1.3, 0.2), (0, 1.05, 0), 38),
           "tres_cuartos": ((-2.5, 1.6, 2.8), (0, 1.1, 0), 38), "espalda": ((1.1, 1.5, -3.4), (0, 1.05, 0), 38),
           "cara": ((0.45, 2.0, 1.35), (0, 1.86, 0.05), 26)}


def vistas(carpeta, pose=None, nombre="gigante", con=GRUPOS, noche=False, camaras=None):
    import vista_malla as V
    os.makedirs(carpeta, exist_ok=True)
    esq = esqueleto()
    ps, tex = hacer(GRUPOS)
    ps = [p for p in ps if p.grupo is None or p.grupo in con]
    defo = M.deformar(ps, esq, pose or {})
    tris = V.triangulos(defo, tex.shape[1], tex.shape[0], extra=V.suelo())
    for k in (camaras or CAMARAS):
        cam, mira, fov = CAMARAS[k]
        img = V.dibujar(tris, tex, cam, mira, ancho=480, alto=640, fov=fov, noche=noche)
        img.save(os.path.join(carpeta, "%s_%s%s.png" % (nombre, k, "_noche" if noche else "")))
    Image.fromarray(tex, "RGBA").save(os.path.join(carpeta, nombre + "_textura.png"))


if __name__ == "__main__":
    if "--vistas" in sys.argv:
        vistas(sys.argv[sys.argv.index("--vistas") + 1])
    else:
        guardar()
