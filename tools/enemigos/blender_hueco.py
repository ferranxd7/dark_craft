"""Los enemigos en Blender (partes 13b1 y 13c1): arma en el Blender del usuario (por el MCP) un enemigo entero tal como lo dibuja
el juego, para verlo y revisarlo alli: la malla de cada parte con sus uv, sus normales y su textura (bajada del repositorio, de
un commit, y metida en el .blend: nada se guarda en el ordenador), el esqueleto (un hueso por cada uno del cuerpo, todos hacia +y
y sin roll: asi el giro de cada hueso en Blender es el del juego), los pesos (un grupo de vertices por hueso y el modificador
de esqueleto), los ojos que brillan (emision), lo que lleva en las manos (los modelos de los objetos del juego) y sus
animaciones como acciones (una por cada una: "dc_hueco_quieto", "dc_hueco_andar"...). En la escena "DC_enemigos", con un suelo,
luces y una camara. Los enemigos (`ENEMIGOS`): el soldado hueco (la espada y el escudo con el capacete), el caballero acorazado
(el mandoble, el almete y la capa) y su capitan (el almete con el penacho, la capa con el arbol aureo y los filos dorados) y el
aldeano enloquecido (parte 13d1: el de la cuchilla y la antorcha, con el sombrero y el mandil, y el de la horca) y los tiradores
(parte 13e1: el ballestero con la ballesta armada y el arquero con el arco largo) y el verdugo y el carcelero (parte 13f1: el
verdugo con el hacha o la espada de verdugo y el carcelero con la porra o el bracamarte y el farol, que cuelga del puno a plomo:
`COLGADOS`) y los perros de guerra (parte 13g1: el pardo con el jaco y la cadena, el gris y el negro con el jaco; sin faldones
ni nada en las manos), uno al lado del otro; la capa, donde la deja el juego quieto (a plomo, o pegada a la espalda si el pecho se inclina
hacia delante) (y la coroza de paja del Segador, parte 13i1, que cuelga de los mismos huesos). El arma suelta de las manos (parte 13e2b: la ballesta al armarla, la pista "arma" de las animaciones) va en un
hueso "arma" que copia la mano derecha salvo en esas.

    python3 tools/enemigos/blender_hueco.py <commit> [soldado|caballero|capitan|aldeano|aldeano_horca|ballestero|arquero|
                                                      verdugo|verdugo_espada|carcelero|carcelero_bracamarte|perro|
                                                      perro_gris|perro_negro|gigante|segador]
                                                    # el codigo en /tmp/dc_blender_<enemigo>.py

Ejes: los del juego (x a la izquierda del personaje, y arriba, z delante; pixeles) a los de Blender (metros: 1 bloque, 1 m):
X = x / 16, Y = -z / 16, Z = y / 16 (el soldado mira hacia -Y, como en la vista de frente de Blender).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))

PNG = r'''
def _png(data):
    import zlib, struct
    pos, idat = 8, b""
    while pos < len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        t, c = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if t == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", c[:10])
        elif t == b"IDAT":
            idat += c
        elif t == b"IEND":
            break
    bpp = {6: 4, 2: 3, 0: 1, 4: 2}[ct]
    st = w * bpp
    raw = zlib.decompress(idat)
    filas, prev, i = [], bytearray(st), 0
    for y in range(h):
        f = raw[i]
        ln = bytearray(raw[i + 1:i + 1 + st])
        i += 1 + st
        if f == 1:
            for x in range(bpp, st):
                ln[x] = (ln[x] + ln[x - bpp]) & 255
        elif f == 2:
            for x in range(st):
                ln[x] = (ln[x] + prev[x]) & 255
        elif f == 3:
            for x in range(st):
                a = ln[x - bpp] if x >= bpp else 0
                ln[x] = (ln[x] + (a + prev[x]) // 2) & 255
        elif f == 4:
            for x in range(st):
                a = ln[x - bpp] if x >= bpp else 0
                b, cc = prev[x], (prev[x - bpp] if x >= bpp else 0)
                p = a + b - cc
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - cc)
                ln[x] = (ln[x] + (a if pa <= pb and pa <= pc else (b if pb <= pc else cc))) & 255
        filas.append(ln)
        prev = ln
    if h > w and h % w == 0:
        filas, h = filas[:w], w
    px = []
    for ln in reversed(filas):
        if ct == 6:
            px.extend(v / 255.0 for v in ln)
        else:
            for x in range(w):
                if ct == 2:
                    r, g, b = ln[3 * x:3 * x + 3]
                    a = 255
                elif ct == 4:
                    r = g = b = ln[2 * x]
                    a = ln[2 * x + 1]
                else:
                    r = g = b = ln[x]
                    a = 255
                px.extend((r / 255.0, g / 255.0, b / 255.0, a / 255.0))
    return w, h, px
'''

CODIGO = r'''
import bpy, json, math, urllib.request
from mathutils import Vector, Quaternion, Matrix

def bajar(ruta):
    return urllib.request.urlopen(BASE + ruta, timeout=60).read()

NOMBRE, PREF, TEXTURA, OCULTAR, OBJETOS, X0 = DC_ENEMIGO

__PNG__

HECHAS = {}

def imagen(ruta):
    # (cada vez, la del commit que se pide: la de antes, fuera)
    nombre = "dc_tex_" + ruta.split("/")[-1][:-4]
    if nombre in HECHAS:
        return HECHAS[nombre]
    vieja = bpy.data.images.get(nombre)
    if vieja is not None:
        bpy.data.images.remove(vieja)
    w, h, px = _png(bajar(ruta))
    img = bpy.data.images.new(nombre, w, h, alpha=True)
    img.pixels.foreach_set(px)
    img.pack()
    HECHAS[nombre] = img
    return img

def material(nombre, img, emision=False):
    m = bpy.data.materials.get(nombre) or bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    ti.interpolation = "Closest"
    if emision:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 6.0
        nt.links.new(ti.outputs["Color"], em.inputs["Color"])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(ti.outputs["Alpha"], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    else:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
        bsdf.inputs["Roughness"].default_value = 0.78
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    try:
        m.blend_method = "CLIP"
    except Exception:
        pass
    # (las caras de atras no se ven, como en el juego: si no, el forro de la cofia del carcelero, que mira hacia dentro, le tapaba
    # la cara)
    m.use_backface_culling = True
    return m

def B(x, y, z):
    return Vector((x / 16.0, -z / 16.0, y / 16.0))

# la escena
esc = bpy.data.scenes.get("DC_enemigos") or bpy.data.scenes.new("DC_enemigos")
# (la escena de antes, para volver a ella: dc_volver())
if bpy.context.window.scene != esc:
    esc["anterior"] = bpy.context.window.scene.name
bpy.context.window.scene = esc
for o in list(esc.objects):
    if o.name.startswith(PREF + "_") and not o.name.startswith(("dc_hueco_suelo", "dc_hueco_sol", "dc_hueco_luz", "dc_hueco_camara")):
        bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions):
    if a.name.startswith(PREF + "_"):
        bpy.data.actions.remove(a)
col = esc.collection

cuerpo = json.loads(bajar("cuerpos/" + NOMBRE + ".json"))
anims = json.loads(bajar("animaciones/" + NOMBRE + ".json"))
var = cuerpo["variantes"]["base"]
TW, TH = cuerpo["textura"]
nombres = [h["n"] for h in var["huesos"]]

# el esqueleto (todos hacia +y, sin roll)
arm = bpy.data.armatures.new(PREF + "_esqueleto")
rig = bpy.data.objects.new(PREF + "_esqueleto", arm)
col.objects.link(rig)
rig.location = (X0, 0, 0)
# (parte 13h1: los grandes, a su escala: el caballero gigante, al doble)
_k = cuerpo.get("escala", 1 / 16.0) * 16.0
rig.scale = (_k, _k, _k)
vl = esc.view_layers[0]
vl.objects.active = rig
rig.select_set(True, view_layer=vl)
with bpy.context.temp_override(scene=esc, view_layer=vl, active_object=rig, object=rig, selected_objects=[rig]):
    bpy.ops.object.mode_set(mode="EDIT")
eb = []
for h in var["huesos"]:
    b = arm.edit_bones.new(h["n"])
    p = B(*h["pivote"])
    b.head = p
    b.tail = p + Vector((0, 0.06, 0))
    b.roll = 0
    eb.append(b)
for i, h in enumerate(var["huesos"]):
    if h["padre"] >= 0:
        eb[i].parent = eb[h["padre"]]
        eb[i].use_connect = False
# (parte 13e2b) el arma suelta de las manos (la ballesta al armarla): un hueso "arma" en el sitio de la mano derecha, que la
# copia ("mano", Copy Transforms) salvo en las animaciones con la pista "arma", donde va por su cuenta
ARMA_LIBRE = any("arma" in c for c in anims["clips"].values())
if ARMA_LIBRE:
    hd = var["huesos"][nombres.index("mano_d")]
    b = arm.edit_bones.new("arma")
    b.head = B(*hd["pivote"])
    b.tail = b.head + Vector((0, 0.06, 0))
    b.roll = 0
with bpy.context.temp_override(scene=esc, view_layer=vl, active_object=rig, object=rig, selected_objects=[rig]):
    bpy.ops.object.mode_set(mode="OBJECT")
rig.show_in_front = True
if ARMA_LIBRE:
    cm = rig.pose.bones["arma"].constraints.new("COPY_TRANSFORMS")
    cm.name = "mano"
    cm.target = rig
    cm.subtarget = "mano_d"

img = imagen(TEXTURA)
mat = material(PREF, img)
mat_ojos = material(PREF + "_ojos", img, emision=True)

# las partes de la malla (lo que no lleva, escondido: el soldado, el yelmo de nasal; el caballero, la celada...)
for parte in var["partes"]:
    v = parte["v"]
    n = len(v) // 8
    verts = [B(v[i * 8], v[i * 8 + 1], v[i * 8 + 2]) for i in range(n)]
    q, t = parte["q"], parte.get("t", [])
    caras = [q[k:k + 4] for k in range(0, len(q), 4)] + [t[k:k + 3] for k in range(0, len(t), 3)]
    nom = PREF + "_" + parte["nombre"] + ("_" + parte["grupo"] if parte.get("grupo") else "")
    me = bpy.data.meshes.new(nom)
    me.from_pydata(verts, [], caras)
    uvl = me.uv_layers.new(name="UV")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uvl.data[li].uv = (v[vi * 8 + 3] / TW, 1.0 - v[vi * 8 + 4] / TH)
    for poly in me.polygons:
        poly.use_smooth = True
    if "n" in parte:
        nn = parte["n"]
        try:
            me.normals_split_custom_set_from_vertices([(nn[i * 3], -nn[i * 3 + 2], nn[i * 3 + 1]) for i in range(n)])
        except Exception as ex:
            print("sin normales", ex)
    me.materials.append(mat_ojos if parte.get("modo") in ("brilla", "suma") else mat)
    ob = bpy.data.objects.new(nom, me)
    col.objects.link(ob)
    grupos = {}
    for i in range(n):
        a, b, w = int(v[i * 8 + 5]), int(v[i * 8 + 6]), float(v[i * 8 + 7])
        for hueso, peso in ((a, w), (b, 1.0 - w)):
            if peso <= 1e-4:
                continue
            g = grupos.get(hueso)
            if g is None:
                g = grupos[hueso] = ob.vertex_groups.new(name=nombres[hueso])
            g.add([i], peso, "ADD")
    md = ob.modifiers.new("esqueleto", "ARMATURE")
    md.object = rig
    ob.parent = rig
    if parte.get("grupo") in OCULTAR or parte.get("modo") == "suma":
        ob.hide_render = True
        ob.hide_viewport = True

# (parte 13f1) lo que cuelga del puno a plomo (el farol del carcelero: en el juego se mece como un pendulo, FarolCarcelero): sus
# puntos desde el aro, con su +z hacia arriba, y el objeto sigue el sitio del agarre (un vacio colgado de la mano) sin girar con ella
COLGADOS = ("farol_carcelero",)

# la espada y el escudo (los modelos de los objetos del juego), en el agarre de cada mano
def objeto(item, lado):
    m = json.loads(bajar("models/item/" + item + ".json"))
    mats = {}
    for k, tex in m["textures"].items():
        if k == "particle":
            continue
        ruta = "textures/" + tex.split(":")[1] + ".png"
        mats[k] = material("dc_" + tex.split("/")[-1], imagen(ruta))
    g = var["agarres"][lado]
    colgado = item in COLGADOS
    verts, caras, uvs, mi = [], [], [], []
    claves = list(mats.keys())
    for c in m["caras"]:
        idx = []
        for p, uv in zip(c["p"], c["uv"]):
            if colgado:
                # (colgado del aro: el +z del objeto hacia arriba, Z, y su +x hacia X; desde el agarre)
                verts.append(Vector(((p[0] - 8) / 16.0, (p[1] - 8) / 16.0, (p[2] - 8) / 16.0)))
            else:
                verts.append(B(g[0] + p[0] - 8, g[1] + p[1] - 8, g[2] + p[2] - 8))
            uvs.append((uv[0] / 16.0, 1.0 - uv[1] / 16.0))
            idx.append(len(verts) - 1)
        caras.append(idx)
        mi.append(claves.index(c["t"]) if c["t"] in claves else 0)
    me = bpy.data.meshes.new(PREF + "_" + item)
    me.from_pydata(verts, [], caras)
    uvl = me.uv_layers.new(name="UV")
    for poly in me.polygons:
        poly.material_index = mi[poly.index]
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    for k in claves:
        me.materials.append(mats[k])
    ob = bpy.data.objects.new(PREF + "_" + item, me)
    col.objects.link(ob)
    hueso = "arma" if ARMA_LIBRE and lado == "d" else "mano_" + lado
    if colgado:
        # el vacio en el agarre, colgado de la mano; el farol va donde el (sin girar)
        emp = bpy.data.objects.new(PREF + "_agarre_" + item, None)
        col.objects.link(emp)
        emp.empty_display_size = 0.03
        emp.parent = rig
        emp.parent_type = "BONE"
        emp.parent_bone = hueso
        emp.location = B(*g)
        vl.update()
        hb = rig.pose.bones[hueso]
        emp.matrix_parent_inverse = (hb.matrix @ Matrix.Translation((0, hb.length, 0))).inverted()
        cl = ob.constraints.new("COPY_LOCATION")
        cl.target = emp
        return
    ob.parent = rig
    ob.parent_type = "BONE"
    ob.parent_bone = hueso
    vl.update()
    # (colgado del hueso: que se quede donde esta; sus puntos ya van en los ejes del esqueleto, que puede estar movido)
    hb = rig.pose.bones[hueso]
    ob.matrix_parent_inverse = (hb.matrix @ Matrix.Translation((0, hb.length, 0))).inverted()

for item, lado in OBJETOS:
    objeto(item, lado)

# las animaciones: una accion por cada una (a 30 por segundo; las de andar y correr, una vuelta)
esc.render.fps = 30
for pb in rig.pose.bones:
    pb.rotation_mode = "QUATERNION"
if rig.animation_data is None:
    rig.animation_data_create()
hs = anims["huesos"]

def _q(q, i):
    return Quaternion((q[i * 4], q[i * 4 + 1], q[i * 4 + 2], q[i * 4 + 3]))

def faldones(q):
    # los faldones (en el juego los mueve una tela; aqui, donde se quedan quietos): a plomo aunque la cadera se incline, el
    # de delante por delante del muslo que avanza y el de atras por detras del que va atras (grados; + hacia atras)
    qc = _q(q, hs.index("cadera"))
    arriba = qc @ Vector((0, 1, 0))
    inc = math.degrees(math.atan2(arriba.z, arriba.y))
    def muslo(n):
        d = _q(q, hs.index(n)) @ Vector((0, -1, 0))
        return math.degrees(math.atan2(-d.z, -d.y))
    md, mi = muslo("muslo_d"), muslo("muslo_i")
    delante = min(-inc, min(md, mi) * 0.92 + 3.0)
    atras = max(-inc * 0.85, max(md, mi) * 0.92 - 3.0)
    return delante, atras

def capa(q):
    # la capa (en el juego la mueve una tela; aqui, donde la deja quieta): a plomo, salvo que el pecho se incline hacia delante
    # (entonces va pegada a la espalda): el giro del primer trozo (grados; + hacia atras)
    qp = Quaternion((1, 0, 0, 0))
    for n in ("raiz", "cadera", "cintura", "pecho"):
        if n in hs:
            qp = qp @ _q(q, hs.index(n))
    arriba = qp @ Vector((0, 1, 0))
    inc = math.degrees(math.atan2(arriba.z, arriba.y))
    return max(-inc, 0.0)

CON_CAPA = "capa_1" in hs
# (parte 13g1: el perro no tiene faldones)
CON_FALDONES = "faldon_d1" in hs
REPARTO = (0.15, 0.45, 0.4)
for nombre, c in anims["clips"].items():
    act = bpy.data.actions.new(PREF + "_" + nombre)
    act.use_fake_user = True
    rig.animation_data.action = act
    usados = [hs.index(x) for x in c["huesos"]]
    nf = len(c["q"])
    paso = 2 if nf > 40 else 1
    muerte = nombre == "muerte"
    for f in list(range(0, nf, paso)) + ([nf - 1] if (nf - 1) % paso else []):
        q, p = c["q"][f], c["p"][f]
        for i in usados:
            pb = rig.pose.bones[hs[i]]
            w, x, y, z = q[i * 4:i * 4 + 4]
            pb.rotation_quaternion = Quaternion((w, x, -z, y))
            px, py, pz = p[i * 3:i * 3 + 3]
            pb.location = (px / 16.0, -pz / 16.0, py / 16.0)
            pb.keyframe_insert("rotation_quaternion", frame=f + 1)
            pb.keyframe_insert("location", frame=f + 1)
        d, a = faldones(q) if CON_FALDONES and not muerte else (0.0, 0.0)
        for pref, ang in (("faldon_d", d), ("faldon_a", a)) if CON_FALDONES else ():
            for k in range(3):
                pb = rig.pose.bones[pref + str(k + 1)]
                r = math.radians(ang * REPARTO[k])
                # (el giro en x del juego: en Blender, en X)
                pb.rotation_quaternion = Quaternion((math.cos(r / 2), math.sin(r / 2), 0, 0))
                pb.keyframe_insert("rotation_quaternion", frame=f + 1)
        if CON_CAPA:
            r = math.radians(capa(q) if not muerte else 0.0)
            pb = rig.pose.bones["capa_1"]
            pb.rotation_quaternion = Quaternion((math.cos(r / 2), math.sin(r / 2), 0, 0))
            pb.keyframe_insert("rotation_quaternion", frame=f + 1)
        if ARMA_LIBRE and "arma" in c:
            # el arma suelta: su agarre (g) y su giro en los ejes del cuerpo; el hueso, sin padre y sin giro en reposo, en el sitio
            # de la mano: loc = g - h - R (agarre en reposo - h)
            a = c["arma"][f]
            pb = rig.pose.bones["arma"]
            qb = Quaternion((a[3], a[4], -a[6], a[5]))
            h = B(*var["huesos"][nombres.index("mano_d")]["pivote"])
            ag = B(*var["agarres"]["d"])
            pb.rotation_quaternion = qb
            pb.location = B(a[0], a[1], a[2]) - h - qb @ (ag - h)
            pb.keyframe_insert("rotation_quaternion", frame=f + 1)
            pb.keyframe_insert("location", frame=f + 1)
    if ARMA_LIBRE:
        # (la ballesta en la mano salvo en las de la pista "arma")
        cm = rig.pose.bones["arma"].constraints["mano"]
        cm.influence = 0.0 if "arma" in c else 1.0
        cm.keyframe_insert("influence", frame=1)
    act["largo"] = c["largo"]
    act["bucle"] = c["bucle"]
    try:
        act.use_frame_range = True
        act.frame_range = (1, nf)
    except Exception:
        pass
# (de pie: "quieto"; el verdugo, que siempre lleva el arma a dos manos, no tiene mas que "dos_quieto")
QUIETO = "quieto" if "quieto" in anims["clips"] else "dos_quieto"
rig.animation_data.action = bpy.data.actions[PREF + "_" + QUIETO]
esc.frame_start, esc.frame_end = 1, len(anims["clips"][QUIETO]["q"])

# el suelo (de lado a lado de todos: de -8 a 21 en X), las luces y la camara
SUELO = [(-8, -6, 0), (24, -6, 0), (24, 6, 0), (-8, 6, 0)]
if "dc_hueco_suelo" not in bpy.data.objects:
    me = bpy.data.meshes.new("dc_hueco_suelo")
    me.from_pydata(SUELO, [], [(0, 1, 2, 3)])
    s = bpy.data.objects.new("dc_hueco_suelo", me)
    col.objects.link(s)
    ms = bpy.data.materials.new("dc_hueco_suelo")
    ms.use_nodes = True
    pb_ = next((nd for nd in ms.node_tree.nodes if nd.type == "BSDF_PRINCIPLED"), None)
    if pb_ is not None:
        pb_.inputs["Base Color"].default_value = (0.16, 0.155, 0.15, 1)
    me.materials.append(ms)
else:
    me = bpy.data.objects["dc_hueco_suelo"].data
    if len(me.vertices) == 4:
        for v_, p_ in zip(me.vertices, SUELO):
            v_.co = p_
        me.update()
for nom, tipo, en, rot, fuerza in (("dc_hueco_sol", "SUN", (0, 0, 6), (math.radians(48), 0, math.radians(-35)), 3.2),
                                   ("dc_hueco_luz", "AREA", (2.5, -3, 3), (math.radians(55), 0, math.radians(38)), 260)):
    if nom in bpy.data.objects:
        continue
    ld = bpy.data.lights.new(nom, tipo)
    ld.energy = fuerza
    if tipo == "AREA":
        ld.size = 3
    lo = bpy.data.objects.new(nom, ld)
    lo.location = en
    lo.rotation_euler = rot
    col.objects.link(lo)
if "dc_hueco_camara" not in bpy.data.objects:
    cd = bpy.data.cameras.new("dc_hueco_camara")
    cd.lens = 50
    co = bpy.data.objects.new("dc_hueco_camara", cd)
    col.objects.link(co)
    co.location = (2.25, -6.3, 1.35)
    co.rotation_euler = (math.radians(86), 0, math.radians(19.6))
    esc.camera = co
if esc.world is None:
    esc.world = bpy.data.worlds.new("dc_hueco_cielo")
esc.world.use_nodes = True
bg = next((nd for nd in esc.world.node_tree.nodes if nd.type == "BACKGROUND"), None)
if bg:
    bg.inputs[0].default_value = (0.32, 0.34, 0.38, 1)
    bg.inputs[1].default_value = 0.6
esc.frame_set(1)
print(PREF, "armado: partes", len(var["partes"]), "huesos", len(nombres), "acciones", len(anims["clips"]))
'''


# (cuerpo y animaciones, el prefijo de los nombres en Blender, la textura, los grupos de la malla que no lleva, lo que lleva en las
# manos y donde se pone, en metros a lo largo de X)
ENEMIGOS = {
    "soldado": ("soldado_hueco", "dc_hueco", "textures/entity/soldado_hueco.png", ("nasal",),
                (("espada_larga", "d"), ("escudo", "i")), 0.0),
    "caballero": ("caballero_acorazado", "dc_caballero", "textures/entity/caballero_acorazado.png", ("cimera", "penacho"),
                  (("mandoble", "d"),), -1.4),
    "capitan": ("caballero_acorazado", "dc_capitan", "textures/entity/caballero_acorazado_capitan.png", ("cimera",),
                (("mandoble", "d"),), 1.4),
    # (parte 13d1) el aldeano enloquecido: el de la cuchilla y la antorcha con el sombrero y el mandil, y el de la horca
    "aldeano": ("aldeano_enloquecido", "dc_aldeano", "textures/entity/aldeano_enloquecido.png", (),
                (("cuchilla", "d"), ("antorcha_brea", "i")), 2.8),
    "aldeano_horca": ("aldeano_enloquecido", "dc_aldeano_horca", "textures/entity/aldeano_enloquecido_gris.png", ("sombrero", "mandil"),
                      (("horca", "d"),), 4.2),
    # (parte 13e1) los tiradores huecos: el ballestero (la ballesta armada en la derecha) y el arquero (el arco en la izquierda)
    "ballestero": ("tirador_hueco", "dc_ballestero", "textures/entity/tirador_hueco_ballestero.png", ("capucha", "aljaba_flechas"),
                   (("ballesta_armada", "d"),), 5.6),
    "arquero": ("tirador_hueco", "dc_arquero", "textures/entity/tirador_hueco_arquero.png",
                ("cofia", "bacinete", "brigantina", "aljaba_virotes"), (("arco_largo", "i"),), 7.0),
    # (parte 13f1) el verdugo (el hacha a dos manos con la capucha negra, la espada con la roja) y el carcelero (la porra o el
    # bracamarte y el farol colgado; el cuero pardo o el negro). (Los prefijos, que ninguno empiece por otro: al volver a armar
    # uno se borra lo que empieza por el suyo.)
    "verdugo": ("verdugo", "dc_verdugo_negro", "textures/entity/verdugo.png", (), (("hacha_verdugo", "d"),), 8.6),
    "verdugo_espada": ("verdugo", "dc_verdugo_rojo", "textures/entity/verdugo_rojo.png", (), (("espada_verdugo", "d"),), 10.2),
    "carcelero": ("carcelero", "dc_carcelero_pardo", "textures/entity/carcelero.png", (),
                  (("porra", "d"), ("farol_carcelero", "i")), 11.8),
    "carcelero_bracamarte": ("carcelero", "dc_carcelero_negro", "textures/entity/carcelero_negro.png", (),
                             (("bracamarte", "d"), ("farol_carcelero", "i")), 13.4),
    # (parte 13g1) los perros de guerra: el pardo atigrado con el jaco y la cadena, el gris sin nada y el negro con el jaco
    "perro": ("perro_guerra", "dc_perro_pardo", "textures/entity/perro_guerra.png", (), (), 15.0),
    "perro_gris": ("perro_guerra", "dc_perro_gris", "textures/entity/perro_guerra_gris.png", ("jaco", "cadena"), (), 16.2),
    "perro_negro": ("perro_guerra", "dc_perro_negro", "textures/entity/perro_guerra_negro.png", ("cadena",), (), 17.4),
    # (parte 13h1) el caballero gigante (al doble) con la alabarda
    "gigante": ("caballero_gigante", "dc_gigante", "textures/entity/caballero_gigante.png", (), (("alabarda", "d"),), 20.0),
    # (parte 13i1) los minijefes: el Segador con la guadana
    "segador": ("segador", "dc_segador", "textures/entity/segador.png", (), (("guadana", "d"),), 23.0),
}


def codigo(commit, enemigo="soldado"):
    base = "https://raw.githubusercontent.com/ferranxd7/dark_craft/%s/src/main/resources/assets/darkcraft/" % commit
    return "BASE = %r\nDC_ENEMIGO = %r\n" % (base, ENEMIGOS[enemigo]) + CODIGO.replace("__PNG__", PNG)


if __name__ == "__main__":
    enemigo = sys.argv[2] if len(sys.argv) > 2 else "soldado"
    ruta = "/tmp/dc_blender_%s.py" % enemigo
    with open(ruta, "w") as f:
        f.write(codigo(sys.argv[1], enemigo))
    print("codigo ->", ruta)
