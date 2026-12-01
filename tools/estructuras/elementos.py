"""Las piezas goticas de las obras (la Prision de Carcava y lo que venga), talladas voxel a voxel en un `talla.Lienzo` (16 por
bloque) mirando al norte: ventanas con su moldura y su traceria, el roseton, pinaculos, contrafuertes, cornisas con su
parapeto, tejados empinados, portadas... Cada funcion devuelve el lienzo; `talla.Lienzo.cortar` lo pasa a bloques.

Los materiales del lienzo (las ranuras de `talla.FAMILIAS["talla_carcava"]`): LISA la piedra labrada, SILLAR la de los muros,
MUSGO piedra con musgo, PIZARRA, HIERRO, SUCIA, ESTATUA, BRONCE (las campanas), CHORRO (el agua de la fuente); 0 aire y GUARDA
"no tocar" (lo que ya haya en el mundo).
"""
import math

import numpy as np

import talla as T
from talla import R, Lienzo, alto_arco, arco_apuntado, circulo, lobulado, plano, sdf

LISA, SILLAR, MUSGO, PIZARRA, HIERRO, SUCIA, ESTATUA, BRONCE, CHORRO = 1, 2, 3, 4, 5, 6, 7, 8, 9
# (en la familia de la catedral de la Ciudad Portuaria, `talla_puerto`, la ranura 6 es el oro y de la 10 a la 14 las vidrieras)
ORO = 6
VID_AZUL, VID_ROJA, VID_AMBAR, VID_VIOLETA, VID_VERDE = 10, 11, 12, 13, 14
G = T.GUARDA


def _pon(L, z, mascara, m, solo=None):
    """En la capa z del lienzo, el material m donde la mascara (si `solo`, solo donde ya habia ese material)."""
    capa = L.v[:, :, z]
    if solo is None:
        capa[mascara] = m
    else:
        capa[mascara & (capa == solo)] = m


def musgo_encima(L, prob=0.55, semilla=1, material=MUSGO, de=(LISA, SILLAR)):
    """El musgo de lo que mira hacia arriba: los voxeles de piedra con aire encima pasan a ser de musgo (con ruido: no
    todos)."""
    v = L.v
    arriba = np.zeros_like(v, bool)
    arriba[:, :-1, :] = (v[:, 1:, :] == 0) | (v[:, 1:, :] == G)
    piedra = np.isin(v, de)
    rng = np.random.default_rng(semilla)
    # manchas: un ruido de 16 x 16 x 16 que se repite en cada celda (asi las celdas iguales siguen siendo iguales: no hay
    # mas piezas por el musgo)
    from scipy import ndimage
    g = rng.random((4, 4, 4))
    celda = ndimage.zoom(np.tile(g, (3, 3, 3)), 4, order=1)[16:32, 16:32, 16:32]
    reps = [int(np.ceil(s / 16)) for s in v.shape]
    campo = np.tile(celda, reps)[:v.shape[0], :v.shape[1], :v.shape[2]]
    m = arriba & piedra & (campo < prob)
    v[m] = material
    return L


# ------------------------------------------------------------------------------------------------ vidrieras
def colores_vidriera(U, V, abierto, fondo=VID_AZUL, orla=VID_ROJA, medallon=VID_AMBAR, centro=VID_ROJA, periodo=32, fase=16,
                     orla_ancho=3.0):
    """Los colores de las vidrieras de lo abierto de una ventana (parte 10t; como las de Chartres): en cada luz, el fondo, una
    orla de otro color por dentro del borde y medallones redondos en medio (uno cada `periodo` voxeles: con 32, cada dos
    bloques, y asi las filas del medio de una ventana alta se siguen repitiendo); lo pequeno y redondo (oculos, lobulos), del
    color de los medallones con el centro de otro. Devuelve el material de cada punto del plano (0 donde no hay vidrio)."""
    from scipy import ndimage
    U, V = (np.broadcast_to(a, abierto.shape) for a in (U, V))
    out = np.zeros(abierto.shape, np.uint8)
    lab, n = ndimage.label(abierto)
    sd = sdf(abierto)
    for i in range(1, n + 1):
        m = lab == i
        us, vs = U[m], V[m]
        w = float(us.max() - us.min() + 1)
        h = float(vs.max() - vs.min() + 1)
        cu = (us.min() + us.max()) / 2.0
        if h < 1.6 * w:
            # oculo o lobulo: el color de los medallones, el centro de otro y una orla fina
            cv = (vs.min() + vs.max()) / 2.0
            d = np.hypot(U - cu, V - cv)
            out[m] = medallon
            out[m & (d < max(w, h) * 0.22)] = centro
            out[m & (sd > -2.0)] = orla
            continue
        out[m] = fondo
        r = min(w * 0.36, 11.0)
        if r >= 4:
            dv = ((V - fase) % periodo) - periodo / 2.0
            d = np.hypot(U - cu, dv)
            out[m & (d <= r)] = medallon
            out[m & (d <= r * 0.55)] = centro
        out[m & (sd > -orla_ancho)] = orla
    return out


# ------------------------------------------------------------------------------------------------ ventanas
def perfil_ventana(zz, grosor_vox):
    """Lo que se abre el hueco a la hondura zz (desde la cara de fuera): un chaflan, un bocel, un filete, el plano de la
    traceria (0) y el derrame de dentro."""
    if zz < 4:
        return 12 - zz
    if zz < 10:
        return 8 - math.sqrt(max(0.0, 9 - (zz - 7) ** 2))
    if zz < 13:
        return 3
    if zz < 19:
        return 0
    return (zz - 19) * 0.8


def ventana(ancho, alto, grosor=2, luces=2, alfeizar=4, radio=1.0, frente=1, oculo=True, lobulos=4, perfil=perfil_ventana,
            vidrio=None):
    """Una ventana apuntada de `ancho` x `alto` bloques de hueco en un muro de `grosor` (de sillares), con su moldura de piedra
    labrada, la traceria (`luces`: 1, 2 o 3 vanos con sus arquillos y un oculo lobulado encima) y, si `frente`, el guardapolvo
    que sale del muro en la celda de delante. El lienzo: un bloque de muro a cada lado, uno debajo y uno encima. Con `vidrio`
    (los colores de `colores_vidriera`, un dict), las vidrieras en lo abierto, en el plano de la traceria (parte 10t)."""
    W, H, D = ancho + 2, alto + 2, grosor + frente
    L = Lienzo(W, H, D, fondo=SILLAR)
    z0 = frente * R
    if frente:
        L.v[:, :, :z0] = G
    U, V = plano(W * R, H * R)
    a, b = R, (ancho + 1) * R
    w = b - a
    r = w * radio
    h = alto_arco(w, r)
    arr = (alto + 1) * R - h
    bajo = R + alfeizar
    hueco = arco_apuntado(U, V, a, b, arr, r) & (V >= bajo)
    sd = sdf(hueco)
    # (las molduras, del sillar del muro: asi las celdas de alrededor no se mezclan de dos piedras)
    for z in range(z0, D * R):
        _pon(L, z, sd < perfil(z - z0, grosor * R), 0)
    # el alfeizar de piedra labrada: la cara de abajo del hueco, por fuera
    alf = (V < bajo) & (V >= bajo - 3) & (U >= a - 2) & (U < b + 2)
    for z in range(z0, z0 + 13):
        _pon(L, z, alf & (sd < perfil(z - z0, grosor * R) + 3), LISA)
    # la traceria, en el plano de la traceria (zz 13 a 19)
    if luces > 1:
        cx = (a + b) / 2
        mainel = 5 if luces == 2 else 4
        w_luz = (w - mainel * (luces - 1)) / luces
        abiertos = np.zeros_like(hueco)
        tope = 0
        for i in range(luces):
            xa = a + i * (w_luz + mainel)
            ra = w_luz * radio
            abiertos |= arco_apuntado(U, V, xa, xa + w_luz, arr, ra) & (V >= bajo)
            tope = max(tope, arr + alto_arco(w_luz, ra))
        if oculo:
            apice = arr + h
            r_oc = min((apice - tope) * 0.5, w * 0.30)
            c_oc = tope + (apice - tope) * 0.47
            if r_oc > 5:
                abiertos |= lobulado(U, V, cx, c_oc, r_oc - 2, lobulos, (r_oc - 2) * (0.42 if lobulos == 4 else 0.48),
                                     giro=math.pi / lobulos if lobulos == 4 else 0)
        traceria = hueco & ~abiertos
        sdt = sdf(traceria)
        for z in range(z0 + 13, z0 + 19):
            c = 1.0 if z in (z0 + 13, z0 + 18) else 0.0
            _pon(L, z, (sdt < -c) & hueco, LISA)
    if vidrio is not None:
        # las vidrieras: en lo abierto (todo el hueco si no hay traceria), en medio del plano de la traceria
        abierto = (abiertos & hueco) if luces > 1 else hueco
        col = colores_vidriera(U, V, abierto, **vidrio)
        capa = L.v[:, :, z0 + 15]
        sel = (col > 0) & (capa == 0)
        capa[sel] = col[sel]
    # el guardapolvo: la moldura que sigue el arco por fuera y sale del muro
    if frente:
        capucha = (sd >= 13) & (sd < 17) & (V > arr - 2)
        # los remates del guardapolvo a la altura del arranque: un tope cuadrado
        topes = ((np.abs(U - (a - 15)) < 4) | (np.abs(U - (b + 15)) < 4)) & (V > arr - 8) & (V < arr + 1)
        for z in range(z0 - 3, z0):
            _pon(L, z, capucha | topes, LISA)
    return L


# ------------------------------------------------------------------------------------------------ el roseton
def roseton(diam=11, grosor=2, marco=1, radios=12, frente=1, vidrio=False):
    """Un roseton de piedra (sin vidrio: respuesta 21) de `diam` bloques en un muro de `grosor`, en un lienzo de diam + 2 *
    marco: el anillo de fuera con su moldura honda, `radios` columnillas, arcos apuntados lobulados entre ellas, circulos
    pequenos con cuadrifolios y el oculo del centro con su flor de seis lobulos. Con `vidrio` (parte 10t), las vidrieras en lo
    abierto: los arcos rojos y azules uno si y otro no, los circulos de ambar con el centro rojo y la flor violeta."""
    S = diam + 2 * marco
    D = grosor + frente
    L = Lienzo(S, S, D, fondo=SILLAR)
    z0 = frente * R
    if frente:
        L.v[:, :, :z0] = G
    U, V = plano(S * R, S * R)
    c = S * R / 2
    Rr = diam * R / 2
    dist = np.sqrt((U - c) ** 2 + (V - c) ** 2)
    ang = np.arctan2(U - c, V - c)
    hueco = dist <= Rr - 2
    sd = dist - (Rr - 2)

    def perfil(zz):
        # el marco en la primera celda (anillos que bajan hacia dentro), la traceria en la segunda y detras un cilindro
        if zz < 3:
            return 15 - zz
        if zz < 6:
            return 11
        if zz < 11:
            return 8 - math.sqrt(max(0.0, 6.25 - (zz - 8.5) ** 2)) * 1.2
        if zz < 16:
            return 4
        return 0
    for z in range(z0, D * R):
        _pon(L, z, sd < perfil(z - z0), 0)
    # el anillo del marco, de piedra labrada (solo la primera celda)
    for z in range(z0, z0 + 16):
        _pon(L, z, (sd >= perfil(z - z0)) & (sd < perfil(z - z0) + 3), LISA)
    # la traceria
    r_in = Rr * 0.30          # el oculo del centro
    r_arc = Rr * 0.80         # donde acaban los arcos de los radios
    sector = 2 * math.pi / radios
    # las columnillas: lineas radiales
    a_rel = (ang + sector / 2) % sector - sector / 2           # angulo dentro de su sector (0 en el radio)
    col = (np.abs(dist * np.sin(a_rel)) < 2.6) & (dist > r_in) & (dist < r_arc + 2)
    # los arcos entre columnillas: un arco apuntado en cada sector, de columna a columna, con el apice hacia fuera
    arcos = np.zeros_like(hueco)
    for i in range(radios):
        th = i * sector + sector / 2           # el centro del sector
        # coordenadas locales: t a lo largo del radio (hacia fuera), s a lo ancho
        t = (U - c) * math.sin(th) + (V - c) * math.cos(th)
        s = (U - c) * math.cos(th) - (V - c) * math.sin(th)
        semi = (r_arc * 0.86) * math.sin(sector / 2) - 2.6      # el medio ancho de la luz a la altura del arranque
        arr = r_arc * 0.86 * math.cos(sector / 2)
        # el hueco de cada luz: debajo del arranque, entre las columnas (a lo ancho, lo que deja el sector) y encima el arco
        lado = np.abs(s) <= (t * math.tan(sector / 2) - 2.6 / math.cos(sector / 2))
        luz = lado & (t > r_in + 6) & (t <= arr)
        rr = semi * 2 * 0.95
        ca = (-semi + rr, arr)
        cb = (semi - rr, arr)
        luz |= (t > arr) & ((s - ca[0]) ** 2 + (t - ca[1]) ** 2 <= rr * rr) & ((s - cb[0]) ** 2 + (t - cb[1]) ** 2 <= rr * rr)
        arcos |= luz
    # circulos con cuadrifolio entre los arcos, en el anillo de fuera
    circ = np.zeros_like(hueco)
    for i in range(radios):
        th = i * sector
        cu, cv = c + (Rr * 0.87) * math.sin(th), c + (Rr * 0.87) * math.cos(th)
        rc = Rr * 0.085
        circ |= lobulado(U, V, cu, cv, rc, 4, rc * 0.45, giro=math.pi / 4)
    # el oculo del centro: una flor de seis lobulos y el boton
    flor = lobulado(U, V, c, c, r_in - 4, 6, (r_in - 4) * 0.36) & ~circulo(U, V, c, c, 6)
    abiertos = (arcos | circ | flor) & hueco
    traceria = hueco & ~abiertos
    sdt = sdf(traceria)
    for z in range(z0 + 18, z0 + 26):
        ch = 1.0 if z in (z0 + 18, z0 + 25) else 0.0
        _pon(L, z, (sdt < -ch) & hueco, LISA)
    # el boton del centro sale un poco
    for z in range(z0 + 16, z0 + 18):
        _pon(L, z, circulo(U, V, c, c, 5), LISA)
    if vidrio:
        col = np.zeros(hueco.shape, np.uint8)
        sec = np.floor(ang / sector).astype(int) % radios
        col[arcos & hueco] = np.where((sec % 2 == 0), VID_ROJA, VID_AZUL)[arcos & hueco]
        # (en cada arco, la punta de otro color)
        col[arcos & hueco & (dist > r_arc * 0.86)] = VID_AMBAR
        col[circ & hueco] = VID_AMBAR
        col[circ & hueco & (sdf(circ) < -3.0)] = VID_ROJA
        col[flor & hueco] = VID_VIOLETA
        col[flor & hueco & (dist < (r_in - 4) * 0.55)] = VID_AMBAR
        capa = L.v[:, :, z0 + 21]
        sel = (col > 0) & (capa == 0)
        capa[sel] = col[sel]
    return L


# ------------------------------------------------------------------------------------------------ pinaculos
def pinaculo(ancho=1, fuste=1.0, aguja=2.5, remate=0.9, gabletes=True, base=0):
    """Un pinaculo de `ancho` bloques: el fuste cuadrado con los cantos achaflanados y un arquillo ciego en cada cara, cuatro
    gabletes con su florón, la aguja de cuatro caras con cardinas (bultitos) en las aristas y el remate en cruz. `base`
    bloques de pedestal debajo. Las alturas en bloques."""
    n = ancho * R
    Hb = base + fuste + aguja + remate
    H = int(math.ceil(Hb))
    L = Lienzo(ancho, H, ancho)
    X, Y, Z = L.rejilla()
    c = n / 2
    ax, az = np.abs(X - c), np.abs(Z - c)
    v = np.zeros(L.v.shape, bool)
    y0 = base * R
    if base:
        v |= (ax < c - 0.5) & (az < c - 0.5) & (Y < y0)
    yf = y0 + fuste * R
    s = c * 0.78                       # medio lado del fuste
    fuste_m = (ax < s) & (az < s) & (ax + az < s * 1.7) & (Y >= y0) & (Y < yf)
    # el arquillo ciego en cada cara: un hueco poco hondo
    for (ej, cara) in ((ax, az), (az, ax)):
        pass
    v |= fuste_m
    # arquillos ciegos (1 voxel de hondo) en las cuatro caras
    w_a = s * 1.0
    alto_a = fuste * R * 0.7
    for eje in ("x", "z"):
        lateral = (X - c) if eje == "x" else (Z - c)
        fondo = az if eje == "x" else ax
        u = lateral + w_a / 2
        vv = Y - (y0 + fuste * R * 0.12)
        hueco = arco_apuntado(u, vv, 0, w_a, alto_a - alto_arco(w_a)) & (vv >= 0)
        v &= ~(hueco & (fondo > s - 1.2) & (Y >= y0) & (Y < yf))
    # la cornisa del fuste
    v |= (ax < s + 1) & (az < s + 1) & (Y >= yf - 2) & (Y < yf)
    # los gabletes: un triangulo en cada cara (2:1), con su remate
    if gabletes:
        hg = s * 1.6
        for eje in ("x", "z"):
            lateral = np.abs(X - c) if eje == "x" else np.abs(Z - c)
            fondo = az if eje == "x" else ax
            tri = (Y >= yf) & (Y < yf + hg) & (lateral < (s - (Y - yf) / 2)) & (fondo < s)
            v |= tri
    # la aguja: piramide de lado s * 0.85 a 0, con las aristas marcadas
    ya = yf
    ha = aguja * R
    lado = s * 0.85 * np.clip(1 - (Y - ya) / ha, 0, 1)
    v |= (ax < lado) & (az < lado) & (Y >= ya) & (Y < ya + ha)
    # cardinas: bultitos en las cuatro aristas, cada 5 voxeles
    k = 0
    for yy in np.arange(ya + 4, ya + ha - 3, 5.0):
        ll = s * 0.85 * (1 - (yy - ya) / ha)
        for sx_ in (-1, 1):
            for sz_ in (-1, 1):
                px, pz = c + sx_ * (ll + 0.6), c + sz_ * (ll + 0.6)
                v |= ((X - px) ** 2 + (Y - yy) ** 2 * 1.6 + (Z - pz) ** 2 <= 2.2 ** 2)
        k += 1
    # el remate: un botón, cuatro hojas en cruz y la punta
    yr = ya + ha
    v |= ((X - c) ** 2 + (Y - yr - 1.5) ** 2 + (Z - c) ** 2 <= 2.6 ** 2)
    v |= (((ax < 4.5) & (az < 1.2)) | ((az < 4.5) & (ax < 1.2))) & (Y >= yr + 2) & (Y < yr + 5)
    v |= (ax < 1.3) & (az < 1.3) & (Y >= yr) & (Y < yr + remate * R)
    v |= ((X - c) ** 2 + (Y - (yr + remate * R - 2.5)) ** 2 + (Z - c) ** 2 <= 1.9 ** 2)
    L.v[v] = LISA
    return L


# ------------------------------------------------------------------------------------------------ contrafuertes
def contrafuerte(alto, fondo=3, ancho=2, retallos=(), zocalo=1, impostas=(), remate=None):
    """Un contrafuerte de `ancho` x `fondo` bloques y `alto` (el frente al norte; el muro detras, al sur del lienzo): el zocalo
    que sale 2 voxeles, el cuerpo de sillares, los retallos (a la altura yb (bloques) el fondo baja a p bloques con un talud de
    piedra labrada de 2 de alto por 1 de fondo), impostas (molduras que dan la vuelta) y, si `remate` == "talud", la cara de
    arriba en talud hacia el frente. Lo de fuera del contrafuerte, GUARDA."""
    W, H, D = ancho, alto, fondo
    L = Lienzo(W, H, D, fondo=G)
    X, Y, Z = L.rejilla()
    nx, nz = W * R, D * R
    hz = int(zocalo * R)
    d = np.full(H * R, nz - 2.0)
    talud = np.zeros(H * R, bool)
    for (yb, p) in retallos:
        y_r = int(yb * R)
        nuevo_d = p * R - 2.0
        viejo = d[y_r - 1] if y_r > 0 else nz - 2.0
        sube = int(round((viejo - nuevo_d) * 2))
        for dy in range(sube):
            if y_r + dy < H * R:
                d[y_r + dy] = viejo - (dy + 1) / 2.0
                talud[y_r + dy] = True
        d[y_r + sube:] = nuevo_d
    if remate == "talud":
        sube = int(round(d[-1] * 1.0))
        for dy in range(sube):
            yy = H * R - sube + dy
            d[yy] = min(d[yy], d[-1] - dy)
            talud[yy] = True
    Yi = np.clip(Y.astype(int), 0, H * R - 1)
    dv = d[Yi]
    cuerpo = (Y >= hz) & (Z >= nz - dv) & (X >= 2) & (X < nx - 2)
    base = (Y < hz) & ((Y < hz - 3) | ((Z >= (Y - (hz - 3))) & (X >= (Y - (hz - 3))) & (X < nx - (Y - (hz - 3)))))
    L.v[base] = LISA
    L.v[cuerpo] = SILLAR
    L.v[cuerpo & talud[Yi]] = LISA
    for yi in impostas:
        yv = int(yi * R)
        di = d[min(yv, H * R - 1)]
        m = (Y >= yv) & (Y < yv + 3) & (Z >= nz - di - 1) & (X >= 1) & (X < nx - 1)
        m &= ~((Y >= yv + 2) & ((Z < nz - di) | (X < 2) | (X >= nx - 2)))
        L.v[m] = LISA
    return L


# ------------------------------------------------------------------------------------------------ cornisas y parapetos
def cornisa_parapeto(parapeto=True, cuadrifolios=True):
    """Lo que remata un muro (un bloque de largo, se repite): en la fila de abajo la cornisa que sale del muro (celda de
    delante) con un canecillo cada 8 voxeles, y encima el parapeto calado con un cuadrifolio por bloque. Lienzo 1 x 2 x 2:
    la celda de delante (k = 0) y la del muro (k = 1); lo demas, GUARDA (el tejado de detras se queda)."""
    L = Lienzo(1, 2 if parapeto else 1, 2, fondo=G)
    X, Y, Z = L.rejilla()
    v = L.v
    v[:, :R, R:] = SILLAR
    v[:, :R, :R] = 0
    sal = np.clip((Y - 7) * 1.25, 0, 10)
    gola = (Y >= 7) & (Y < 16) & (Z >= R - sal) & (Z < R)
    v[gola] = LISA
    can = ((X % 8) >= 2.5) & ((X % 8) < 5.5) & (Y >= 2) & (Y < 7) & (Z >= R - (Y - 1) * 1.2) & (Z < R)
    v[can] = LISA
    if parapeto:
        fila = (Y >= R)
        v[fila & (Z < R)] = 0
        par = fila & (Z >= 7) & (Z < 18)
        alb = fila & (Y >= 2 * R - 3) & (Z >= 6) & (Z < 19)
        m = par | alb
        if cuadrifolios:
            hueco = lobulado(X, Y - R, 8, 6.5, 5.5, 4, 2.6, giro=math.pi / 4)
            m &= ~(hueco & (Y < 2 * R - 3))
        v[fila & (Z < 18)] = 0
        v[m] = LISA
    return L


def imposta(salida=4, alto=4):
    """Una moldura corrida (un bloque de largo; celda de delante y la del muro): sale `salida` voxeles con la cara de arriba
    en talud y una garganta debajo."""
    L = Lienzo(1, 1, 2, fondo=G)
    X, Y, Z = L.rejilla()
    L.v[:, :, R:] = SILLAR
    y0 = 8 - alto / 2
    m = (Y >= y0) & (Y < y0 + alto) & (Z >= R - salida + np.clip(Y - (y0 + alto - 2), 0, 2) * 1.5) & (Z < R)
    L.v[m] = LISA
    return L


def zocalo(alto=1, salida=4):
    """El zocalo de los muros (un bloque de largo): la celda de delante con la base que sale `salida` voxeles y un chaflan
    arriba."""
    L = Lienzo(1, alto, 2, fondo=G)
    X, Y, Z = L.rejilla()
    L.v[:, :, R:] = SILLAR
    top = alto * R - 4
    m = (Z >= R - salida) & (Z < R) & ((Y < top) | (Z >= R - salida + (Y - top)))
    L.v[m] = LISA
    return L


# ------------------------------------------------------------------------------------------------ tejados
def tejado(ancho, pendiente=2.0, grosor=1.0, cumbrera=True, largo=1, faldon=None):
    """La seccion de un tejado a dos aguas de `ancho` bloques (de cara de fuera a cara de fuera de los muros) con
    `pendiente` (alto por ancho), `largo` bloques de fondo (z: se repite a lo largo). La cubierta de pizarra de `grosor`
    bloques; por debajo y por encima, GUARDA. Con `faldon` = "este" u "oeste", solo esa mitad (un tejado de una agua)."""
    alto = ancho / 2 * pendiente
    H = int(math.ceil(alto)) + 1
    L = Lienzo(ancho, H, largo, fondo=G)
    X, Y, Z = L.rejilla()
    c = ancho * R / 2
    sup = (c - np.abs(X - c)) * pendiente
    esp = grosor * R * math.sqrt(1 + pendiente ** 2)
    v = (Y < sup) & (Y >= sup - esp)
    if faldon == "este":
        v &= X >= c
    elif faldon == "oeste":
        v &= X < c
    L.v[v] = PIZARRA
    if cumbrera:
        cumb = (np.abs(X - c) < 3) & (Y >= alto * R - 3) & (Y < alto * R + 3)
        L.v[cumb] = LISA
    return L


def tejado_una_agua(ancho, sube, grosor=1.0, largo=1):
    """Un tejado de una sola agua (el de las naves laterales): de `ancho` bloques, que sube `sube` bloques de la x = 0 (lo
    bajo, fuera) a la x = ancho (lo alto, contra el muro de la nave). Lienzo ancho x (sube + 1) x largo; GUARDA alrededor."""
    H = int(math.ceil(sube)) + 1
    L = Lienzo(ancho, H, largo, fondo=G)
    X, Y, Z = L.rejilla()
    pend = sube / ancho
    sup = X * pend
    esp = grosor * R * math.sqrt(1 + pend ** 2)
    L.v[(Y < sup + 4) & (Y >= sup + 4 - esp)] = PIZARRA
    return L


# ------------------------------------------------------------------------------------------------ hastiales
def hastial(ancho, pendiente=2.0, grosor=2, albardilla=True, crochets=True, frente=1):
    """El muro triangular de un hastial (la fachada sobre la nave) con su albardilla de piedra labrada que sobresale y
    cardinas en el borde, de `ancho` bloques; frente al norte con `frente` celdas delante (para lo que sale). Lo de fuera,
    GUARDA."""
    W = ancho
    alto = ancho / 2 * pendiente
    H = int(math.ceil(alto)) + 2
    D = grosor + frente
    L = Lienzo(W, H, D, fondo=G)
    X, Y, Z = L.rejilla()
    c = W * R / 2
    sup = (c - np.abs(X - c)) * pendiente
    z0 = frente * R
    muro = (Y < sup) & (Z >= z0)
    L.v[muro] = SILLAR
    if albardilla:
        # la albardilla: 5 voxeles por encima de la cara del muro, sobresaliendo 3 por delante
        alb = (Y >= sup - 6) & (Y < sup + 4) & (Z >= z0 - 3) & (Z < D * R)
        L.v[alb] = LISA
        if crochets:
            # cardinas en el borde de arriba, una por columna de bloques (en el mismo sitio de cada una: se repiten)
            for xx in np.arange(10, c - 10, 16.0):
                for lado in (-1, 1):
                    px = c + lado * (c - xx)
                    py = xx * pendiente + 4.5
                    for pz in (z0 - 1,):
                        m = ((X - px) ** 2 + (Y - py) ** 2 + ((Z - pz) / 1.5) ** 2) <= 2.4 ** 2
                        L.v[m] = LISA
    return L


# ------------------------------------------------------------------------------------------------ bovedas
def boveda(ancho, alto, grosor=1.0, nervio=None, espinazo=True):
    """La seccion de una boveda de canon apuntado (se repite a lo largo, z) de `ancho` bloques de luz y `alto` de flecha: la
    plementeria de sillares de `grosor` bloques por encima del intrados y, si `nervio`, el arco fajon (un nervio de piedra
    labrada de 6 voxeles de ancho, en medio de la celda, que baja 4 por debajo del intrados con su bocel); el espinazo (el
    nervio de la clave, a lo largo). Lienzo de ancho x (alto + 1) x 1; por encima, GUARDA."""
    W, H = ancho, int(math.ceil(alto)) + 1
    L = Lienzo(W, H, 1, fondo=G)
    X, Y, Z = L.rejilla()
    w = W * R
    h = alto * R
    r = (h * h + (w / 2) ** 2) / w      # el radio del arco apuntado de esa luz y esa flecha
    cx = X - w / 2
    # el intrados: la altura de la boveda en cada x (cada mitad, un arco con el centro al otro lado)
    ii = np.sqrt(np.maximum(0.0, r * r - (np.abs(cx) + (r - w / 2)) ** 2))
    espesor = grosor * R
    L.v[(Y >= ii) & (Y < ii + espesor + 2)] = SILLAR
    if nervio:
        # el arco fajon: en medio de la celda ("centro") o la mitad que cae en esta celda de uno que va entre dos ("sur":
        # el borde de mas z; "norte": el de menos)
        zc = {"centro": 8.0, "sur": 16.0, "norte": 0.0}[nervio]
        banda = np.abs(Z - zc) < 3.5
        rodillo = (Y >= ii - 4) & (Y < ii + 1) & banda
        L.v[rodillo] = LISA
        L.v[(Y >= ii - 5) & (Y < ii - 3) & (np.abs(Z - zc) < 1.6)] = LISA
    if espinazo:
        L.v[(np.abs(cx) < 3.5) & (Y >= h - 3) & (Y < h + 2)] = LISA
    return L


def baqueton(alto, radio=5.0):
    """Un baqueton (la columnilla que sube por el pilar hasta donde arranca la boveda): medio cilindro pegado a la cara del
    muro (el muro al sur del lienzo, la columnilla en la celda de delante), con su basa abajo y su capitel arriba. Lienzo de 1
    x alto x 1 (la celda de delante del muro); lo demas, GUARDA."""
    L = Lienzo(1, alto, 1, fondo=G)
    X, Y, Z = L.rejilla()
    d = np.sqrt((X - 8) ** 2 + (Z - 16) ** 2)
    L.v[d < radio] = LISA
    L.v[(d < radio + 2) & (Y < 6)] = LISA            # la basa
    L.v[(d < radio + 2.5 + (Y - (alto * R - 8)) * 0.5) & (Y >= alto * R - 8)] = LISA   # el capitel
    return L
