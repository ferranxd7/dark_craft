"""Las cuentas de las animaciones del cuerpo (parte 13a2): cuaterniones, curvas con claves como las de Blender (Bezier con las
asas automaticas y recortadas: cubicas de Hermite con la pendiente de los vecinos, plana en los maximos y los minimos) e IK de
dos huesos (la pierna y el brazo: donde va el pie o la mano y hacia donde apunta la rodilla o el codo).

Ejes (los del cuerpo, en pixeles del modelo): x a la izquierda del personaje, y arriba (0 en los pies), z hacia delante. Los
giros son cuaterniones (w, x, y, z); los de las claves, angulos en grados (x, y, z) que se aplican primero x, luego y y luego z
(en los ejes del padre: como `Quaternionf.rotationZYX(z, y, x)` de JOML, el de los ModelPart del juego). Con la pierna o el
brazo colgando (hacia -y), un giro positivo en x lo lleva hacia atras; en z, hacia la izquierda del personaje.
"""
import math

import numpy as np


# ------------------------------------------------------------------ cuaterniones

def q_eje(eje, grados):
    a = math.radians(grados) / 2
    e = np.asarray(eje, float)
    e = e / np.linalg.norm(e)
    return np.array([math.cos(a), *(e * math.sin(a))])


def q_mul(a, b):
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return np.array([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
                     w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
                     w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2])


def q_conj(q):
    return np.array([q[0], -q[1], -q[2], -q[3]])


def q_rot(q, v):
    """Gira el vector v con q."""
    p = np.array([0.0, *v])
    return q_mul(q_mul(q, p), q_conj(q))[1:]


def q_euler(gx, gy, gz):
    """Primero x, luego y, luego z (en los ejes del padre): qz * qy * qx."""
    return q_mul(q_eje((0, 0, 1), gz), q_mul(q_eje((0, 1, 0), gy), q_eje((1, 0, 0), gx)))


def q_matriz(m):
    """De una matriz de giro (columnas: los ejes) al cuaternion."""
    m = np.asarray(m, float)
    t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q = [0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = [(m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s]
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = [(m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s]
    else:
        s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = [(m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def q_a_matriz(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def q_norm(q):
    return q / np.linalg.norm(q)


def q_slerp(a, b, t):
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        return q_norm(a + (b - a) * t)
    th = math.acos(d)
    return (a * math.sin((1 - t) * th) + b * math.sin(t * th)) / math.sin(th)


# ------------------------------------------------------------------ curvas

class Curva:
    """Unas claves (tiempo en segundos, valor: un numero o un vector) y, entre ellas, cubicas de Hermite con la pendiente
    automatica de Blender (la de los vecinos, plana en los maximos y los minimos de cada componente). Una clave puede llevar su
    pendiente (por segundo) a mano: `(t, valor, pendiente)`. En bucle, la ultima clave tiene que ser igual a la primera y el
    tiempo da la vuelta."""

    def __init__(self, claves, bucle=False):
        claves = sorted(claves, key=lambda c: c[0])
        self.t = np.array([float(c[0]) for c in claves])
        self.v = np.array([np.atleast_1d(np.asarray(c[1], float)) for c in claves])
        self.bucle = bucle
        n = len(claves)
        m = np.zeros_like(self.v)
        for i in range(n):
            if len(claves[i]) > 2 and claves[i][2] is not None:
                m[i] = np.atleast_1d(np.asarray(claves[i][2], float))
                continue
            if n == 1:
                continue
            if bucle and (i == 0 or i == n - 1):
                largo = self.t[-1] - self.t[0]
                tp, vp = self.t[-2] - largo, self.v[-2]
                ts, vs = self.t[1] + largo, self.v[1]
                ti, vi = self.t[0], self.v[0]
            elif i == 0 or i == n - 1:
                continue
            else:
                tp, vp, ts, vs, ti, vi = self.t[i - 1], self.v[i - 1], self.t[i + 1], self.v[i + 1], self.t[i], self.v[i]
            p = (vs - vp) / (ts - tp)
            # plana donde el valor es un maximo o un minimo (como las asas "auto clamped")
            ext = ((vi >= vp) & (vi >= vs)) | ((vi <= vp) & (vi <= vs))
            m[i] = np.where(ext, 0.0, p)
        self.m = m

    def __call__(self, t):
        t = float(t)
        if self.bucle and len(self.t) > 1:
            t = self.t[0] + (t - self.t[0]) % (self.t[-1] - self.t[0])
        if t <= self.t[0]:
            return self._salida(self.v[0])
        if t >= self.t[-1]:
            return self._salida(self.v[-1])
        i = int(np.searchsorted(self.t, t, side="right") - 1)
        h = self.t[i + 1] - self.t[i]
        s = (t - self.t[i]) / h
        h00, h10, h01, h11 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
        return self._salida(h00 * self.v[i] + h10 * h * self.m[i] + h01 * self.v[i + 1] + h11 * h * self.m[i + 1])

    @staticmethod
    def _salida(v):
        return float(v[0]) if v.shape == (1,) else v.copy()


def suave(s):
    """0..1 -> 0..1, despacio al empezar y al acabar."""
    s = min(1.0, max(0.0, s))
    return s * s * (3 - 2 * s)


# ------------------------------------------------------------------ IK

def ik_dos(a, objetivo, l1, l2, polo):
    """IK de dos huesos (la pierna: de la cadera a la rodilla y de la rodilla al pie; el brazo: del hombro al codo y de ahi a la
    mano), en los ejes del cuerpo. Devuelve el punto del medio (la rodilla o el codo) y el objetivo que se alcanza (si esta
    demasiado lejos, lo mas cerca que se llega en esa direccion). `polo`: hacia donde apunta la rodilla o el codo."""
    a = np.asarray(a, float)
    t = np.asarray(objetivo, float)
    d = t - a
    dist = float(np.linalg.norm(d))
    dist = min(max(dist, abs(l1 - l2) + 1e-4), (l1 + l2) * 0.9999)
    eje = d / max(np.linalg.norm(d), 1e-9)
    t = a + eje * dist
    # el codo/la rodilla: en el plano del eje y el polo
    p = np.asarray(polo, float)
    p = p - eje * np.dot(p, eje)
    if np.linalg.norm(p) < 1e-6:
        p = np.array([0.0, 0.0, 1.0]) - eje * eje[2]
    p = p / np.linalg.norm(p)
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - x * x, 0.0))
    medio = a + eje * x + p * h
    return medio, t


def marco_hueso(direccion, delante):
    """El giro (en los ejes del cuerpo) de un hueso que en reposo cuelga hacia -y con su delante hacia +z, para que cuelgue hacia
    `direccion` con su delante lo mas cerca de `delante`."""
    y = -np.asarray(direccion, float)
    y = y / np.linalg.norm(y)
    z = np.asarray(delante, float)
    z = z - y * np.dot(z, y)
    if np.linalg.norm(z) < 1e-6:
        z = np.array([0.0, 0.0, 1.0]) - y * y[2]
    z = z / np.linalg.norm(z)
    x = np.cross(y, z)
    return q_matriz(np.column_stack([x, y, z]))


def giro_hueso(reposo, direccion, delante_reposo=(0, 0, 1), delante=(0, 0, 1)):
    """El giro (en los ejes del padre comun) que lleva un hueso de su direccion en reposo (`reposo`: de su pivote al de su hijo)
    a `direccion`, con lo que en reposo mira hacia `delante_reposo` lo mas cerca de `delante` (el giro sobre si mismo)."""
    def marco(d, z):
        y = -np.asarray(d, float)
        y = y / np.linalg.norm(y)
        z = np.asarray(z, float) - y * np.dot(z, y)
        if np.linalg.norm(z) < 1e-6:
            z = np.array([0.0, 0.0, 1.0]) - y * y[2]
            if np.linalg.norm(z) < 1e-6:
                z = np.array([1.0, 0.0, 0.0]) - y * y[0]
        z = z / np.linalg.norm(z)
        return np.column_stack([np.cross(y, z), y, z])
    return q_matriz(marco(direccion, delante) @ marco(reposo, delante_reposo).T)
