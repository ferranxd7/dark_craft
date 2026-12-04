"""Dibujos del cuerpo del caballero sin el juego (parte 13a2): la malla deformada con una pose, con su textura (una piel de
prueba que deja ver donde va cada cara: la cara delante, la espalda con una franja, la izquierda con una banda roja), luz y
sombra, el suelo con su cuadricula (para ver que los pies no se meten ni resbalan). Para revisar las animaciones: tiras de
fotogramas desde el lado y desde tres cuartos.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

import cuerpo as C


def piel_prueba():
    """Una piel de 64 x 64 (la plantilla del juego) para las pruebas."""
    t = np.zeros((64, 64, 4), np.uint8)

    def caja(u, v, w, h, d, col_lados, col_arriba=None, col_abajo=None):
        t[v + d:v + d + h, u:u + 2 * (w + d)] = col_lados
        t[v:v + d, u + d:u + d + w] = col_arriba if col_arriba is not None else col_lados
        t[v:v + d, u + d + w:u + d + 2 * w] = col_abajo if col_abajo is not None else col_lados

    piel = (214, 170, 130, 255)
    pelo = (70, 45, 30, 255)
    tunica = (60, 80, 140, 255)
    calzas = (90, 70, 50, 255)
    botas = (45, 32, 25, 255)
    # la cabeza: pelo arriba y detras, la cara delante
    caja(0, 0, 8, 8, 8, piel, pelo, piel)
    t[8:16, 24:32] = pelo                       # la nuca
    t[8:11, 0:8] = pelo                          # el pelo de los lados
    t[8:11, 16:24] = pelo
    t[8:10, 8:16] = pelo                         # el flequillo
    t[11:13, 9:11] = (255, 255, 255, 255)        # los ojos
    t[11:13, 13:15] = (255, 255, 255, 255)
    t[12, 10] = (30, 60, 140, 255)
    t[12, 13] = (30, 60, 140, 255)
    t[14, 10:14] = (150, 90, 80, 255)            # la boca
    # el cuerpo: la tunica, el cinturon en la cintura y una franja en la espalda
    caja(16, 16, 8, 12, 4, tunica)
    t[16 + 4 + 6, 16:40] = (40, 25, 15, 255)
    t[20:32, 32 + 3:32 + 5] = (200, 180, 60, 255)
    t[20:22, 20:28] = (120, 140, 200, 255)       # el cuello por delante
    # los brazos: manga y mano; el izquierdo con una banda roja (para distinguirlos)
    for (u, v) in ((40, 16), (32, 48)):
        caja(u, v, 4, 12, 4, tunica)
        t[v + 4 + 9:v + 4 + 12, u:u + 16] = piel
        t[v:v + 4, u + 8:u + 12] = piel
    t[48 + 4 + 3:48 + 4 + 5, 32:48] = (190, 30, 30, 255)
    # las piernas: calzas y botas
    for (u, v) in ((0, 16), (16, 48)):
        caja(u, v, 4, 12, 4, calzas, calzas, botas)
        t[v + 4 + 8:v + 4 + 12, u:u + 16] = botas
    return t


# la espada larga de las pruebas (en los ejes de la mano: el agarre en el origen, la hoja hacia +z, el filo hacia -y)
ESPADA = [((-0.8, -0.8, -3.6), (0.8, 0.8, -2.6), (160, 130, 60)),      # el pomo
          ((-0.5, -0.6, -2.6), (0.5, 0.6, 1.2), (60, 40, 30)),          # el puno
          ((-0.6, -3.0, 1.2), (0.6, 3.0, 2.0), (160, 130, 60)),         # la guarda
          ((-0.25, -0.85, 2.0), (0.25, 0.85, 17.0), (195, 200, 210)),   # la hoja
          ((-0.2, -0.5, 17.0), (0.2, 0.5, 18.2), (195, 200, 210))]      # la punta

# el mandoble (parte 13a5: las dos manos en el puno largo, la derecha en el agarre y la izquierda 3,8 mas abajo)
MANDOBLE = [((-0.9, -0.9, -8.4), (0.9, 0.9, -6.5), (90, 90, 100)),          # el pomo
            ((-0.55, -0.6, -6.5), (0.55, 0.6, 2.6), (60, 40, 30)),          # el puno
            ((-0.5, -5.2, 2.6), (0.5, 5.2, 3.4), (90, 90, 100)),            # la guarda
            ((-0.35, -0.95, 3.4), (0.35, 0.95, 6.9), (70, 50, 35)),         # el ricasso (con cuero)
            ((-0.3, -2.0, 6.9), (0.3, 2.0, 7.4), (90, 90, 100)),            # los ganchos
            ((-0.3, -1.25, 7.4), (0.3, 1.25, 20.8), (195, 200, 210)),       # la hoja
            ((-0.2, -0.7, 20.8), (0.2, 0.7, 22.4), (195, 200, 210))]        # la punta

# la lanza (la derecha detras, en el agarre; la izquierda 7 mas adelante)
LANZA = [((-0.6, -0.6, -10.5), (0.6, 0.6, -9.3), (90, 90, 100)),           # el regaton
         ((-0.5, -0.5, -9.3), (0.5, 0.5, 16.4), (120, 85, 50)),             # el asta
         ((-0.65, -0.65, 16.4), (0.65, 0.65, 18.4), (90, 90, 100)),         # el cubo
         ((-0.25, -1.15, 18.4), (0.25, 1.15, 23.5), (195, 200, 210)),       # la hoja
         ((-0.15, -0.6, 23.5), (0.15, 0.6, 25.6), (195, 200, 210))]         # la punta

# el hacha (el mango y la cabeza con el filo hacia -y) y la maza (el mango y la cabeza de pestanas)
HACHA = [((-0.45, -0.45, -4.2), (0.45, 0.45, 16.0), (120, 85, 50)),        # el mango
         ((-0.3, -4.4, 9.4), (0.3, 0.0, 15.6), (180, 185, 195)),            # la hoja (con su barba)
         ((-0.6, -0.6, 11.4), (0.6, 1.6, 14.4), (90, 90, 100))]             # el ojo y el pico de atras
MAZA = [((-0.45, -0.45, -4.2), (0.45, 0.45, 10.0), (90, 90, 100)),          # el mango
        ((-2.0, -2.0, 9.0), (2.0, 2.0, 14.0), (150, 150, 160)),             # la cabeza de pestanas
        ((-0.6, -0.6, 14.0), (0.6, 0.6, 15.2), (150, 150, 160))]            # el remate

# el escudo (en la mano izquierda: su cara hacia el +x de la mano, lo de arriba hacia el +z)
ESCUDO = [((2.3, -3.6, -7.6), (2.9, 7.6, 6.2), (40, 60, 120)),
          ((2.9, -1.0, -3.0), (3.1, 5.0, 3.0), (190, 150, 60))]

ARMAS = {"espada": ESPADA, "mandoble": MANDOBLE, "lanza": LANZA, "hacha": HACHA, "maza": MAZA}


def caras_arma(esq, mundo, lado="d", arma=ESPADA, mano=None):
    """Las caras de un arma en la mano (para dibujar): cajas en los ejes de la mano."""
    import animar as A
    if mano is None:
        mano = C.agarres_jugador()[lado]
    m = mundo["mano_" + lado]
    origen = (m @ np.array([*mano, 1.0]))[:3]
    R = m[:3, :3]
    out = []
    for (a, b, col) in arma:
        x0, y0, z0 = a
        x1, y1, z1 = b
        P = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
        P = (R @ P.T).T + origen
        caras = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
        out.append((P, caras, col))
    return out


def _proyectar(P, cam, mira, f, ancho, alto):
    z = mira - cam
    z = z / np.linalg.norm(z)
    x = np.cross(z, np.array([0.0, 1.0, 0.0]))
    x = x / np.linalg.norm(x)
    y = np.cross(x, z)
    d = P - cam
    cx, cy, cz = d @ x, d @ y, d @ z
    sx = ancho / 2 + f * cx / cz
    sy = alto / 2 - f * cy / cz
    return np.stack([sx, sy, cz], -1)


def dibujar(partes, tex, cam, mira, ancho=256, alto=320, f=480.0, suelo=True, luz=(0.4, 0.8, 0.45), cajas=()):
    img = np.zeros((alto, ancho, 3), np.float32)
    img[:] = (0.80, 0.84, 0.90)
    zbuf = np.full((alto, ancho), np.inf, np.float32)
    luz = np.asarray(luz, float)
    luz = luz / np.linalg.norm(luz)
    tris = []
    # las cajas de color (el arma): como caras de una parte con una textura de un color
    for P, caras, col in cajas:
        S = _proyectar(P, cam, mira, f, ancho, alto)
        for c in caras:
            n = np.cross(P[c[1]] - P[c[0]], P[c[2]] - P[c[0]])
            nn = n / max(np.linalg.norm(n), 1e-9)
            sh = 0.55 + 0.45 * abs(float(nn @ luz))
            for tri in ((c[0], c[1], c[2]), (c[0], c[2], c[3])):
                tris.append((S[list(tri)], None, sh, col))
    for nombre, capa, P, UV, caras in partes:
        S = _proyectar(P, cam, mira, f, ancho, alto)
        for c in caras:
            n = np.cross(P[c[1]] - P[c[0]], P[c[2]] - P[c[0]])
            if np.linalg.norm(n) < 1e-9:
                n = np.cross(P[c[2]] - P[c[0]], P[c[3]] - P[c[0]])
            nn = n / max(np.linalg.norm(n), 1e-9)
            sh = 0.55 + 0.45 * max(0.0, float(nn @ luz))
            for tri in ((c[0], c[1], c[2]), (c[0], c[2], c[3])):
                tris.append((S[list(tri)], UV[list(tri)], sh, None))
    for s, uv, sh, color in tris:
        if np.any(s[:, 2] <= 0.1):
            continue
        x0, x1 = int(max(0, np.floor(s[:, 0].min()))), int(min(ancho - 1, np.ceil(s[:, 0].max())))
        y0, y1 = int(max(0, np.floor(s[:, 1].min()))), int(min(alto - 1, np.ceil(s[:, 1].max())))
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx_, cy_) = s[0, :2], s[1, :2], s[2, :2]
        den = (by - cy_) * (ax - cx_) + (cx_ - bx) * (ay - cy_)
        if abs(den) < 1e-9:
            continue
        l1 = ((by - cy_) * (xs - cx_) + (cx_ - bx) * (ys - cy_)) / den
        l2 = ((cy_ - ay) * (xs - cx_) + (ax - cx_) * (ys - cy_)) / den
        l3 = 1 - l1 - l2
        dentro = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        if not dentro.any():
            continue
        # perspectiva correcta: 1/z
        iz = l1 / s[0, 2] + l2 / s[1, 2] + l3 / s[2, 2]
        z = 1 / iz
        if color is None:
            u = (l1 * uv[0, 0] / s[0, 2] + l2 * uv[1, 0] / s[1, 2] + l3 * uv[2, 0] / s[2, 2]) * z
            v = (l1 * uv[0, 1] / s[0, 2] + l2 * uv[1, 1] / s[1, 2] + l3 * uv[2, 1] / s[2, 2]) * z
            ui = np.clip(u.astype(int), 0, 63)
            vi = np.clip(v.astype(int), 0, 63)
            col = tex[vi, ui]
        else:
            col = np.empty(z.shape + (4,), np.uint8)
            col[...] = (*color, 255)
        ok = dentro & (col[..., 3] > 127)
        zz = zbuf[y0:y1 + 1, x0:x1 + 1]
        ok &= z < zz
        if not ok.any():
            continue
        zz[ok] = z[ok]
        img[y0:y1 + 1, x0:x1 + 1][ok] = col[ok][:, :3] / 255.0 * sh
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if suelo:
        dr = ImageDraw.Draw(out)
        for k in range(-48, 49, 8):
            for (a, b) in (((k, 0, -48), (k, 0, 48)), ((-48, 0, k), (48, 0, k))):
                pa = _proyectar(np.array([a], float), cam, mira, f, ancho, alto)[0]
                pb = _proyectar(np.array([b], float), cam, mira, f, ancho, alto)[0]
                if pa[2] > 0.1 and pb[2] > 0.1:
                    dr.line([(pa[0], pa[1]), (pb[0], pb[1])], fill=(150, 150, 160), width=1)
        # lo de delante del suelo tapa las lineas: se vuelve a poner el cuerpo encima
        arr = np.array(out)
        cuerpo = np.isfinite(zbuf)
        arr[cuerpo] = (np.clip(img, 0, 1)[cuerpo] * 255).astype(np.uint8)
        out = Image.fromarray(arr)
    return out


def tira(m, esq, malla, tex, n=8, vistas=("lado", "tres_cuartos")):
    """Una tira de n fotogramas de la animacion, en una fila por vista."""
    camaras = {"lado": (np.array([-70.0, 18.0, 0.0]), np.array([0.0, 14.0, 0.0])),
               "tres_cuartos": (np.array([-48.0, 26.0, 52.0]), np.array([0.0, 14.0, 0.0])),
               "frente": (np.array([0.0, 18.0, 70.0]), np.array([0.0, 14.0, 0.0])),
               "detras": (np.array([20.0, 30.0, -66.0]), np.array([0.0, 14.0, 0.0]))}
    filas = []
    for v in vistas:
        cam, mira = camaras[v]
        cuadros = []
        for k in range(n):
            t = m.largo * k / (n if m.bucle else max(1, n - 1))
            pose = m.pose(t, esq)
            partes = C.deformar(esq, malla, pose)
            if getattr(m, "vista", None) == "escudo":
                cajas = caras_arma(esq, esq.mundo(pose), lado="i", arma=ESCUDO)
            else:
                cajas = caras_arma(esq, esq.mundo(pose), arma=ARMAS.get(getattr(m, "vista", "espada"), ESPADA)) \
                    if getattr(m, "espada", False) else ()
            cuadros.append(dibujar(partes, tex, cam, mira, ancho=180, alto=240, f=340.0, cajas=cajas))
        fila = Image.new("RGB", (180 * n, 240))
        for k, c in enumerate(cuadros):
            fila.paste(c, (180 * k, 0))
        filas.append(fila)
    out = Image.new("RGB", (180 * n, 240 * len(filas) + 18), (40, 40, 48))
    for k, f in enumerate(filas):
        out.paste(f, (0, 18 + 240 * k))
    ImageDraw.Draw(out).text((6, 3), "%s  (%.2f s%s)" % (m.nombre, m.largo, ", bucle" if m.bucle else ""), fill=(255, 255, 255))
    return out


def vistas(carpeta, movs, solo=None, vistas_=("lado", "tres_cuartos"), n=8):
    os.makedirs(carpeta, exist_ok=True)
    esq = C.esqueleto_jugador()
    malla = C.malla_jugador()
    tex = piel_prueba()
    for m in movs:
        if solo and not any(s in m.nombre for s in solo):
            continue
        tira(m, esq, malla, tex, n=n, vistas=vistas_).save(os.path.join(carpeta, m.nombre + ".png"))
        print("vista", m.nombre)
