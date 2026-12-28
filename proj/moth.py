import bpy, bmesh, math
from mathutils import Vector
from specs import col, SPECS, EXPRS

ASSETS = "/content/assets"
_REG = []


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.04
    link(e)
    e.location = loc
    e.rotation_euler = rot
    if parent:
        e.parent = parent
    return e


def _spec(b, v):
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = v
            break


def mat(name, hexcol, rough=0.75, emit=None, estr=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col(hexcol), 1)
    b.inputs["Roughness"].default_value = rough
    _spec(b, 0.2)
    if emit:
        b.inputs["Emission Color"].default_value = (*col(emit), 1)
        b.inputs["Emission Strength"].default_value = estr
    _REG.append(b.inputs["Alpha"])
    return m


def emis(m):
    return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


def tex_mat(name, path, emit=0.0, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    t.image.alpha_mode = "STRAIGHT"
    t.extension = "CLIP"
    fade = nt.nodes.new("ShaderNodeMath")
    fade.operation = "MULTIPLY"
    fade.inputs[1].default_value = 1.0
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Alpha"], fade.inputs[0])
    nt.links.new(fade.outputs["Value"], b.inputs["Alpha"])
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = rough
    _spec(b, 0.1)
    _REG.append(fade.inputs[1])
    return m


def mk(name, me, parent, loc, rot, m, smooth=True):
    ob = bpy.data.objects.new(name, me)
    link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    if m:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob


def box(name, size, loc, m, parent=None, bevel=0.015, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = mk(name, me, parent, loc, rot, m)
    bw = min(bevel, min(size) * 0.4)
    if bw > 0.001:
        md = ob.modifiers.new("Bevel", "BEVEL")
        md.width = bw
        md.segments = 3
        md.limit_method = "NONE"
        try:
            md.harden_normals = True
        except Exception:
            pass
    return ob


def cyl(name, r1, r2, depth, loc, m, parent=None, rot=(0, 0, 0), seg=20):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=depth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return mk(name, me, parent, loc, rot, m)


def sphere(name, r, loc, m, parent=None, seg=18):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return mk(name, me, parent, loc, (0, 0, 0), m)


def torus(name, R, r, loc, m, parent=None, rot=(0, 0, 0), n=28, k=10, scale=(1, 1, 1)):
    verts, faces = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        for j in range(k):
            b = 2 * math.pi * j / k
            verts.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(n):
        for j in range(k):
            a0 = i * k + j
            a1 = i * k + (j + 1) % k
            b0 = ((i + 1) % n) * k + j
            b1 = ((i + 1) % n) * k + (j + 1) % k
            faces.append((a0, a1, b1, b0))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = mk(name, me, parent, loc, rot, m)
    ob.scale = scale
    return ob


def plane(name, w, h, loc, m, parent=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for li, uvc in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = uvc
    return mk(name, me, parent, loc, rot, m, smooth=False)


def grid(name, nx, ny, posf, uvf, parent, loc, rot, m):
    verts, uvs = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            verts.append(posf(u, v))
            uvs.append(uvf(u, v))
    faces = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
             for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li in p.loop_indices:
            uv.data[li].uv = uvs[me.loops[li].vertex_index]
    return mk(name, me, parent, loc, rot, m)


def point_light(name, parent, loc, energy, rgb, radius=0.02):
    L = bpy.data.lights.new(name, "POINT")
    L.energy = energy
    L.color = rgb
    L.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, L)
    link(ob)
    if parent:
        ob.parent = parent
    ob.location = loc
    return ob


def make_lantern(n, parent, loc, lc, energy, brass=None):
    lp = empty(n + "_lantern", parent, loc)
    brass = brass or mat(n + "_brass2", "#6E4F26", .35)
    glass = mat(n + "_glass", lc, .3, lc, 6.0)
    flamem = mat(n + "_flame", "#FFF2D0", .2, "#FFD27A", 40.0)
    torus(n + "_ring", 0.03, 0.0065, (0, 0, 0), brass, lp, rot=(math.pi / 2, 0, 0))
    cyl(n + "_cap", 0.052, 0.014, 0.045, (0, 0, -0.055), brass, lp)
    g = cyl(n + "_glassm", 0.040, 0.040, 0.10, (0, 0, -0.12), glass, lp)
    g.visible_shadow = False
    cyl(n + "_base", 0.046, 0.046, 0.022, (0, 0, -0.181), brass, lp)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        box(f"{n}_bar{k}", (0.008, 0.008, 0.10), (0.043 * math.cos(a), 0.043 * math.sin(a), -0.12), brass, lp, 0)
    fl = sphere(n + "_flamem", 0.02, (0, 0, -0.12), flamem, lp, 12)
    fl.visible_shadow = False
    lamp = point_light(n + "_lamp", lp, (0, 0, -0.12), energy, col(lc))
    return dict(pivot=lp, lamp=lamp, glass=g, flame=fl, glass_es=emis(glass), flame_es=emis(flamem))


def build(spec, pos=(0, 0, 0), yaw=0.0):
    _REG.clear()
    n = spec["name"]
    A = ASSETS
    root = empty(n + "_root", None, pos, (0, 0, yaw))
    root.scale = (spec["scale"],) * 3
    M = dict(skin=mat(n + "_skin", spec["skin"], .8), hair=mat(n + "_hair", spec["hair"], .6),
             top=mat(n + "_top", spec["top"], .9), trim=mat(n + "_trim", spec["trim"], .9),
             pants=mat(n + "_pants", spec["pants"], .9), shoes=mat(n + "_shoes", spec["shoes"], .7),
             brass=mat(n + "_brass", "#6E4F26", .35), scarf=mat(n + "_scarf", "#C8553D", .9))
    card = spec["outfit"] == "cardigan"

    legs = {}
    for side, sx in (("L", 0.085), ("R", -0.085)):
        p = empty(f"{n}_leg{side}", root, (sx, 0, 0.30))
        if card:
            box(f"{n}_short{side}", (0.16, 0.16, 0.10), (0, 0, -0.05), M["pants"], p, 0.025)
            box(f"{n}_knee{side}", (0.125, 0.125, 0.05), (0, 0, -0.125), M["skin"], p, 0.015)
            box(f"{n}_sock{side}", (0.14, 0.14, 0.08), (0, 0, -0.19), M["trim"], p, 0.02)
        else:
            box(f"{n}_legm{side}", (0.14, 0.14, 0.22), (0, 0, -0.11), M["pants"], p, 0.025)
        box(f"{n}_boot{side}", (0.15, 0.19, 0.09), (0, -0.02, -0.255), M["shoes"], p, 0.03)
        legs[side] = p

    body = empty(n + "_body", root, (0, 0, 0.30))
    box(n + "_torso", (0.34, 0.20, 0.34), (0, 0, 0.17), M["top"], body, 0.04)
    if card:
        box(n + "_collar", (0.30, 0.215, 0.05), (0, 0, 0.325), M["trim"], body, 0.02)
        for z in (0.06, 0.15, 0.24):
            sphere(f"{n}_btn{z}", 0.016, (0, -0.103, z), M["trim"], body, 10)
        torus(n + "_scarf", 0.145, 0.04, (0, 0, 0.335), M["scarf"], body, scale=(1, 0.85, 1))
        box(n + "_scarftail", (0.065, 0.035, 0.20), (0.075, -0.118, 0.21), M["scarf"], body, 0.015, (0.05, 0, 0.1))
    else:
        box(n + "_hood", (0.30, 0.11, 0.14), (0, 0.115, 0.31), M["top"], body, 0.04)
        box(n + "_pocket", (0.20, 0.03, 0.08), (0, -0.108, 0.07), M["trim"], body, 0.012)
        plane(n + "_moon", 0.13, 0.13, (0, -0.1015, 0.20), tex_mat(n + "_moonm", f"{A}/moon.png"), body)
        for sx in (-1, 1):
            box(f"{n}_string{sx}", (0.012, 0.012, 0.10), (sx * 0.05, -0.106, 0.27), M["trim"], body, 0.004)

    arms = {}
    for side, sx in (("L", 0.235), ("R", -0.235)):
        p = empty(f"{n}_arm{side}", body, (sx, 0, 0.30))
        box(f"{n}_sleeve{side}", (0.105, 0.105, 0.20), (0, 0, -0.10), M["top"], p, 0.025)
        box(f"{n}_hand{side}", (0.09, 0.09, 0.08), (0, 0, -0.24), M["skin"], p, 0.03)
        arms[side] = p

    headp = empty(n + "_head", body, (0, 0, 0.34))
    box(n + "_headm", (0.40, 0.38, 0.36), (0, 0, 0.18), M["skin"], headp, 0.05)
    faces = {}
    for ex in EXPRS:
        fm = tex_mat(f"{n}_f_{ex}", f"{A}/{n}_face_{ex}.png", 0.0, 0.9)
        pl = plane(f"{n}_face_{ex}", 0.31, 0.2325, (0, -0.1915, 0.165), fm, headp)
        pl.hide_render = (ex != "neutral")
        pl.hide_viewport = pl.hide_render
        faces[ex] = pl

    hm = M["hair"]
    box(n + "_hair_top", (0.45, 0.43, 0.13), (0, 0.005, 0.385), hm, headp, 0.04)
    box(n + "_hair_back", (0.45, 0.11, 0.30), (0, 0.185, 0.20), hm, headp, 0.04)
    for sx in (-1, 1):
        box(f"{n}_hair_side{sx}", (0.055, 0.30, 0.20), (sx * 0.2275, 0.03, 0.26), hm, headp, 0.02)
    if spec["hairstyle"] == "messy":
        for k, (x, r) in enumerate([(-0.15, 0.18), (-0.05, -0.12), (0.06, 0.14), (0.16, -0.2)]):
            box(f"{n}_bang{k}", (0.105, 0.07, 0.115), (x, -0.20, 0.325), hm, headp, 0.02, (-0.1, r, 0))
        box(n + "_ahoge", (0.045, 0.045, 0.13), (0.03, -0.01, 0.50), hm, headp, 0.015, (0.0, 0.35, 0))
    else:
        box(n + "_swoop", (0.30, 0.07, 0.14), (0.06, -0.205, 0.33), hm, headp, 0.03, (0, -0.12, 0))
        box(n + "_swoop2", (0.10, 0.07, 0.19), (-0.14, -0.20, 0.27), hm, headp, 0.03, (0, 0.2, 0))
        box(n + "_tuft", (0.07, 0.06, 0.12), (-0.10, -0.01, 0.50), hm, headp, 0.02, (0, -0.3, 0))

    antm = tex_mat(n + "_antm", f"{A}/{n}_ant.png", 0.15, 0.9)
    for side, s in (("L", 1), ("R", -1)):
        P0, P1, P2 = Vector((s * 0.07, -0.06, 0.355)), Vector((s * 0.13, -0.10, 0.50)), Vector((s * 0.23, -0.03, 0.62))
        for k, axv in enumerate((Vector((0, 1, 0)), Vector((1, 0, 0)))):
            def posf(u, v, axv=axv, P0=P0, P1=P1, P2=P2):
                c = (1 - v) ** 2 * P0 + 2 * (1 - v) * v * P1 + v ** 2 * P2
                T = (2 * (1 - v) * (P1 - P0) + 2 * v * (P2 - P1)).normalized()
                w = T.cross(axv)
                w.normalize()
                return tuple(c + w * (u - 0.5) * 0.11)
            grid(f"{n}_ant{side}{k}", 3, 12, posf, lambda u, v: (u, v), headp, (0, 0, 0), (0, 0, 0), antm)

    wings, wingmats = {}, []
    for side, s in (("L", 1), ("R", -1)):
        wp = empty(f"{n}_wing{side}", body, (s * 0.06, 0.115, 0.22), (0, 0, s * 0.6))
        for kind, Lw, dy in (("fw", 0.58, 0.0), ("hw", 0.50, 0.006)):
            wm = tex_mat(f"{n}_{kind}{side}", f"{A}/{n}_{kind}.png", 0.18, 0.9)
            wingmats.append(wm)

            def posf(u, v, Lw=Lw, s=s):
                return (s * u * Lw, 0.05 * u * u * Lw, (v - 0.5) * Lw)
            grid(f"{n}_{kind}{side}", 10, 10, posf, lambda u, v: (u, v), wp, (0, dy, 0), (0, 0, 0), wm)
        wings[side] = wp

    alpha = list(_REG)
    side = spec["lantern_side"]
    lt = make_lantern(n, arms[side], (0, -0.02, -0.26), spec["lantern_col"], spec.get("lantern_w", 25), M["brass"])

    return dict(root=root, body=body, head=headp, armL=arms["L"], armR=arms["R"], legL=legs["L"], legR=legs["R"],
                wingL=wings["L"], wingR=wings["R"], lantern=lt["pivot"], lamp=lt["lamp"], side=side, faces=faces,
                wingmats=wingmats, wing_es=[emis(w) for w in wingmats], spec=spec, flame=lt["flame"], glass=lt["glass"],
                glass_es=lt["glass_es"], flame_es=lt["flame_es"], alpha=alpha, arms=arms)


def swap_lantern(ch, side):
    if side == ch["side"]:
        return
    ch["lantern"].parent = ch["arms"][side]
    ch["side"] = side


def set_face(ch, name):
    for k, ob in ch["faces"].items():
        h = (k != name)
        ob.hide_render = h
        ob.hide_viewport = h


def pose(ch, arm_lantern=-0.5, arm_free=0.12, wing=0.55, face="neutral", head=(0, 0, 0), lean=0.0):
    side = ch["side"]
    other = "L" if side == "R" else "R"
    out_l = -0.08 if side == "L" else 0.08
    out_o = -0.08 if other == "L" else 0.08
    ch["arm" + side].rotation_euler = (arm_lantern, out_l, 0)
    ch["arm" + other].rotation_euler = (arm_free, out_o, 0)
    ch["lantern"].rotation_euler = (-arm_lantern, 0, 0)
    ch["wingL"].rotation_euler[2] = wing
    ch["wingR"].rotation_euler[2] = -wing
    ch["head"].rotation_euler = head
    ch["body"].rotation_euler[0] = lean
    set_face(ch, face)
