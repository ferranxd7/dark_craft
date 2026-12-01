"""Las piezas de roca tallada pixel a pixel (parte 10j, el Paramo Carmesi: "montones de piedras con detalles pixel a pixel"):
la familia `talla_roca`. Cada pieza es lo que queda dentro de un bloque cuando la roca pasa por el: de sus ocho esquinas, las
que estan dentro (un numero de 8 bits: la esquina (cx, cy, cz) es el bit cx + 2 cy + 4 cz) y, por dentro, lo que da la
interpolacion trilineal de +1 (dentro) y -1 (fuera) en cada voxel (16 x 16 x 16): asi las piedras salen redondeadas, con
cuestas de 45 grados y aristas romas, como los "marching cubes". 254 piezas por ranura (la 0 es aire y la 255 el bloque
entero): ranura 1, roca carmesi; ranura 2, arenisca. La pieza de (ranura, esquinas) es (ranura - 1) * 254 + esquinas - 1
(lo mismo en `mapa/Rocas.java`). La familia (sus texturas) esta en `talla.FAMILIAS`.

    python3 tools/estructuras/rocas.py      (y despues tools/bloques/bloques.py, que escribe los modelos)
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import talla as T  # noqa: E402

RANURAS = len(T.FAMILIAS["talla_roca"]["texturas"])


def pieza(esquinas, ranura, r=16):
    """Los voxeles de una pieza: dentro donde la interpolacion trilineal de las esquinas es > 0."""
    c = (np.arange(r) + 0.5) / r
    X, Y, Z = np.meshgrid(c, c, c, indexing="ij")
    v = np.zeros((r, r, r))
    for k in range(8):
        cx, cy, cz = k & 1, (k >> 1) & 1, (k >> 2) & 1
        s = 1.0 if (esquinas >> k) & 1 else -1.0
        v += s * (X if cx else 1 - X) * (Y if cy else 1 - Y) * (Z if cz else 1 - Z)
    return np.where(v > 0, ranura, 0).astype(np.uint8)


def main():
    fam = T.Familia("talla_roca")
    for ranura in range(1, RANURAS + 1):
        for e in range(1, 255):
            i = fam.pieza(pieza(e, ranura))
            assert i == (ranura - 1) * 254 + e - 1 or fam.piezas[i].any(), (ranura, e, i)
    # (alguna pieza puede salir igual a otra: entonces el indice no seria el que espera Java; se comprueba)
    if len(fam.piezas) != RANURAS * 254:
        raise SystemExit(f"piezas repetidas: {len(fam.piezas)} en vez de {RANURAS * 254}")
    ruta = fam.guardar()
    print(ruta, len(fam.piezas), "piezas")


if __name__ == "__main__":
    main()
