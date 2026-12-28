import bpy, bmesh, math, sys, os
from mathutils import Vector
from specs import col
import moth


def clear():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for x in list(blk):
            blk.remove(x)


def setup_render(w, h, samples=48):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    c = sc.cycles
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.use_denoising = True
    try:
        c.denoiser = "OPENIMAGEDENOISE"
    except Exception as e:
        print("denoiser:", e)
    try:
        c.denoising_use_gpu = True
    except Exception:
        pass
    c.max_bounces = 6
    c.diffuse_bounces = 3
    c.glossy_bounces = 2
    c.transmission_bounces = 2
    c.volume_bounces = 0
    c.transparent_max_bounces = 16
    try:
        c.sample_clamp_indirect = 8.0
    except Exception:
        pass
    sc.view_settings.view_transform = "Standard"
    try:
        sc.view_settings.look = "None"
    except Exception:
        pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    dev = "CPU"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        for dt in ("OPTIX", "CUDA"):
            try:
                pr.compute_device_type = dt
                try:
                    pr.refresh_devices()
                except Exception:
                    pr.get_devices()
                gpus = [d for d in pr.devices if d.type == dt]
                if gpus:
                    for d in pr.devices:
                        d.use = (d.type == dt)
                    c.device = "GPU"
                    dev = dt
                    break
            except Exception as e:
                print("DEVICE try failed", dt, e)
    except Exception as e:
        print("DEVICE prefs failed:", e)
    print("RENDER DEVICE:", dev, flush=True)
    return dev


def set_world(rgb, strength=1.0):
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*rgb, 1)
    bg.inputs[1].default_value = strength
    bpy.context.scene.world = w


def aim(ob, target):
    if isinstance(target, (tuple, list, Vector)):
        t = bpy.data.objects.new("T_" + ob.name, None)
        moth.link(t)
        t.location = target
        target = t
    c = ob.constraints.new("TRACK_TO")
    c.target = target
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"


def make_camera(loc, target, lens=50, fstop=None, focus=None):
    cam = bpy.data.cameras.new("Cam")
    cam.lens = lens
    cam.sensor_width = 36
    ob = bpy.data.objects.new("Cam", cam)
    moth.link(ob)
    ob.location = loc
    aim(ob, target)
    bpy.context.scene.camera = ob
    if fstop:
        cam.dof.use_dof = True
        cam.dof.aperture_fstop = fstop
        cam.dof.focus_distance = focus or (Vector(loc) - Vector(target)).length
    return ob


def light(name, kind, loc, energy, rgb=(1, 1, 1), size=0.1, target=None):
    L = bpy.data.lights.new(name, kind)
    L.energy = energy
    L.color = rgb
    if kind == "AREA":
        L.size = size
    elif kind == "POINT":
        L.shadow_soft_size = size
    elif kind == "SUN":
        L.angle = size
    ob = bpy.data.objects.new(name, L)
    moth.link(ob)
    ob.location = loc
    if target is not None:
        aim(ob, target)
    return ob


def ground(size, m, z=0.0):
    s = size / 2
    me = bpy.data.meshes.new("Ground")
    me.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [(0, 1, 2, 3)])
    me.update()
    ob = bpy.data.objects.new("Ground", me)
    moth.link(ob)
    me.materials.append(m)
    return ob


def brick_mat(name, c1, c2, mortar, scale=3.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br.inputs["Color1"].default_value = (*col(c1), 1)
    br.inputs["Color2"].default_value = (*col(c2), 1)
    br.inputs["Mortar"].default_value = (*col(mortar), 1)
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.025
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    return m


def cyclorama(m):
    prof = [(-9.0, 0.0), (1.0, 0.0)]
    for i in range(1, 15):
        a = -math.pi / 2 + (math.pi / 2) * i / 14
        prof.append((1.0 + 2.0 * math.cos(a), 2.0 + 2.0 * math.sin(a)))
    prof.append((3.0, 12.0))
    verts, faces = [], []
    for (y, z) in prof:
        verts += [(-14.0, y, z), (14.0, y, z)]
    for k in range(len(prof) - 1):
        a = 2 * k
        faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new("Cyc")
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("Cyc", me)
    moth.link(ob)
    me.materials.append(m)
    return ob


def studio(target):
    set_world((0.33, 0.28, 0.60), 1.0)
    cyclorama(moth.mat("Cyc", "#B9A6E8", 0.9))
    bpy.context.scene.view_settings.exposure = -1.2
    light("Key", "AREA", (-2.4, -2.6, 2.8), 350, (1.0, 0.93, 0.85), 2.0, target)
    light("Fill", "AREA", (2.8, -2.2, 1.2), 120, (0.8, 0.85, 1.0), 3.0, target)
    light("Rim", "AREA", (0.6, 2.8, 2.4), 300, (1.0, 0.9, 1.0), 1.5, target)


def bloom(threshold=1.0, size=7, ghost=False):
    sc = bpy.context.scene
    sc.use_nodes = True
    nt = sc.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    co = nt.nodes.new("CompositorNodeComposite")
    gl.glare_type = "FOG_GLOW"
    try:
        gl.quality = "MEDIUM"
    except Exception:
        pass
    gl.threshold = threshold
    gl.size = size
    gl.mix = 0.0
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    if ghost:
        hs = nt.nodes.new("CompositorNodeHueSat")
        hs.inputs["Saturation"].default_value = 0.55
        hs.inputs["Value"].default_value = 1.08
        nt.links.new(gl.outputs["Image"], hs.inputs["Image"])
        nt.links.new(hs.outputs["Image"], co.inputs["Image"])
    else:
        nt.links.new(gl.outputs["Image"], co.inputs["Image"])


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path, flush=True)
