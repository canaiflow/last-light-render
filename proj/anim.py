import bpy, math
import moth

FPS = 15
PI = math.pi
CAMREF = {}


def fr(t):
    return 1 + int(round(t * FPS))


def samples(t0, t1):
    n = max(1, int(round((t1 - t0) * FPS)))
    return [t0 + (t1 - t0) * i / n for i in range(n + 1)]


def ss(t, a, b):
    if b <= a:
        return 1.0 if t >= b else 0.0
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def mixv(p, q, u):
    return tuple(lerp(p[i], q[i], u) for i in range(len(p)))


def noise(t, seed=0):
    return 0.5 * math.sin(7.1 * t + seed * 1.7) + 0.3 * math.sin(13.7 * t + seed * 2.3 + 1.0) + 0.2 * math.sin(23.9 * t + seed * 3.1 + 2.0)


def key(ob, path, f, idx=-1):
    if idx >= 0:
        ob.keyframe_insert(path, index=idx, frame=f)
    else:
        ob.keyframe_insert(path, frame=f)


def base(t, seed=0, wing=0.55):
    return dict(bodyz=1 + 0.014 * math.sin(2 * PI * 0.55 * t + seed),
                wing=wing + 0.05 * math.sin(2 * PI * 1.3 * t + seed * 2),
                head=(0.0, 0.0, 0.035 * math.sin(2 * PI * 0.4 * t + seed)))


def arms(ch, lant=-0.5, free=0.1, **extra):
    sd = ch["side"]
    o = "L" if sd == "R" else "R"
    d = {"arm" + sd: lant, "arm" + o: free}
    d.update(extra)
    return d


def actor(name, pos=(0, 0, 0), yaw=0.0, face="neutral", **pose_kw):
    ch = moth.build(moth.SPECS[name], pos, yaw)
    moth.pose(ch, face=face, **pose_kw)
    return ch


def act(ch, t0, t1, fn):
    root, body, head = ch["root"], ch["body"], ch["head"]
    for t in samples(t0, t1):
        f = fr(t)
        d = fn(t)
        if "pos" in d:
            root.location = d["pos"]
            key(root, "location", f)
        if "yaw" in d:
            root.rotation_euler[2] = d["yaw"]
            key(root, "rotation_euler", f, 2)
        for nm, k, ax in (("armL", "armL", 0), ("armR", "armR", 0), ("armLy", "armL", 1), ("armRy", "armR", 1), ("armLz", "armL", 2), ("armRz", "armR", 2)):
            if nm in d:
                ch[k].rotation_euler[ax] = d[nm]
                key(ch[k], "rotation_euler", f, ax)
        if "head" in d:
            head.rotation_euler = d["head"]
            key(head, "rotation_euler", f)
        if "wing" in d:
            w = d["wing"]
            ch["wingL"].rotation_euler[2] = w
            ch["wingR"].rotation_euler[2] = -w
            key(ch["wingL"], "rotation_euler", f, 2)
            key(ch["wingR"], "rotation_euler", f, 2)
        if "lean" in d:
            body.rotation_euler[0] = d["lean"]
            key(body, "rotation_euler", f, 0)
        if "bob" in d:
            body.location[2] = 0.30 + d["bob"]
            key(body, "location", f, 2)
        if "bodyz" in d:
            body.scale[2] = d["bodyz"]
            key(body, "scale", f, 2)
        if "legs" in d:
            ph, am = d["legs"]
            s = math.sin(ph) * am
            ch["legL"].rotation_euler[0] = s
            ch["legR"].rotation_euler[0] = -s
            key(ch["legL"], "rotation_euler", f, 0)
            key(ch["legR"], "rotation_euler", f, 0)
        k = "arm" + ch["side"]
        if k in d:
            ch["lantern"].rotation_euler[0] = -d[k]
            key(ch["lantern"], "rotation_euler", f, 0)


def teleport(ch, t, pos, yaw=None):
    r = ch["root"]
    f = fr(t)
    key(r, "location", max(1, f - 1))
    key(r, "rotation_euler", max(1, f - 1), 2)
    r.location = pos
    key(r, "location", f)
    if yaw is not None:
        r.rotation_euler[2] = yaw
    key(r, "rotation_euler", f, 2)


def faces(ch, seq):
    first = seq[0][1]
    for nm, ob in ch["faces"].items():
        h = nm != first
        ob.hide_render = h
        ob.hide_viewport = h
        ob.keyframe_insert("hide_render", frame=1)
    last = first
    for (t, nm) in seq[1:]:
        if nm == last:
            continue
        f = fr(t)
        for k in (last, nm):
            ob = ch["faces"][k]
            ob.hide_render = (k != last)
            ob.keyframe_insert("hide_render", frame=max(1, f - 1))
        for k in (last, nm):
            ob = ch["faces"][k]
            ob.hide_render = (k != nm)
            ob.keyframe_insert("hide_render", frame=f)
        last = nm


def lantern(ch, t0, t1, level=lambda t: 1.0, flick=0.12, seed=0, scale=1.0):
    for t in samples(t0, t1):
        f = fr(t)
        v = max(0.0, level(t)) * max(0.0, 1 + flick * noise(t, seed))
        ch["lamp"].data.energy = ch["spec"].get("lantern_w", 25) * scale * v
        ch["lamp"].data.keyframe_insert("energy", frame=f)
        for s, b in ((ch["glass_es"], 6.0), (ch["flame_es"], 40.0)):
            s.default_value = b * v
            s.keyframe_insert("default_value", frame=f)


def wingglow(ch, t0, t1, fn):
    for t in samples(t0, t1):
        for s in ch["wing_es"]:
            s.default_value = fn(t)
            s.keyframe_insert("default_value", frame=fr(t))


def fade(ch, t0, t1, a0, a1):
    for s, v in ((a0, t0), (a1, t1)):
        pass
    for sock in ch["alpha"]:
        sock.default_value = a0
        sock.keyframe_insert("default_value", frame=fr(t0))
        sock.default_value = a1
        sock.keyframe_insert("default_value", frame=fr(t1))


LENS_K = 1.0


class Cam:
    def __init__(self, lens=40, fstop=None):
        cam = bpy.data.cameras.new("Cam")
        cam.lens = lens * LENS_K
        cam.sensor_width = 36
        self.cam = cam
        self.ob = bpy.data.objects.new("Cam", cam)
        moth.link(self.ob)
        self.tg = bpy.data.objects.new("CamT", None)
        moth.link(self.tg)
        c = self.ob.constraints.new("TRACK_TO")
        c.target = self.tg
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
        bpy.context.scene.camera = self.ob
        self.last = None
        if fstop:
            cam.dof.use_dof = True
            cam.dof.aperture_fstop = fstop
            cam.dof.focus_object = self.tg
        CAMREF["cam"] = self

    def key(self, t, loc, tgt, lens=None):
        f = fr(t)
        self.ob.location = loc
        key(self.ob, "location", f)
        self.tg.location = tgt
        key(self.tg, "location", f)
        if lens is not None:
            self.cam.lens = lens * LENS_K
            self.cam.keyframe_insert("lens", frame=f)
        self.last = (loc, tgt, self.cam.lens)

    def cut(self, t, loc, tgt, lens=None):
        if self.last is not None:
            self.key(max(0.0, t - 1.0 / FPS), *self.last)
        self.key(t, loc, tgt, lens)

    def move(self, t0, t1, loc0, loc1, tgt0, tgt1, lens0=None, lens1=None, ease=True):
        for t in samples(t0, t1):
            u = (t - t0) / max(1e-6, t1 - t0)
            if ease:
                u = u * u * (3 - 2 * u)
            self.key(t, mixv(loc0, loc1, u), mixv(tgt0, tgt1, u), None if lens0 is None else lerp(lens0, lens1, u))


_SPR = {}


def sprite(cam, kind, t, pos, size=0.25, life=1.2, rise=0.3, drift=0.0, strength=3.0):
    if kind not in _SPR:
        _SPR[kind] = moth.tex_mat("spr_" + kind, f"/content/assets/sp_{kind}.png", emit=strength, rough=1.0)
    ob = moth.plane("spr_" + kind, size, size, pos, _SPR[kind])
    ob.visible_shadow = False
    c = ob.constraints.new("TRACK_TO")
    c.target = cam.ob
    c.track_axis = "TRACK_NEGATIVE_Y"
    c.up_axis = "UP_Z"
    f0 = fr(t)
    ob.scale = (0, 0, 0)
    key(ob, "scale", 1)
    key(ob, "scale", f0)
    for dt, s in ((0.12, 1.25), (0.25, 1.0), (life * 0.8, 1.0), (life, 0.0)):
        ob.scale = (s, s, s)
        key(ob, "scale", fr(t + dt))
    ob.location = pos
    key(ob, "location", f0)
    ob.location = (pos[0] + drift, pos[1], pos[2] + rise)
    key(ob, "location", fr(t + life))
    return ob


def board(name, tex, w, h, pos, rot=(0, 0, 0), emit=0.6):
    m = moth.tex_mat(name, f"/content/assets/{tex}.png", emit=emit, rough=0.9)
    ob = moth.plane(name, w, h, pos, m, None, rot)
    ob.visible_shadow = False
    return ob


def appear(ob, t_in, t_out=None, s=(1, 1, 1)):
    z = (0, 0, 0)
    ob.scale = z
    key(ob, "scale", 1)
    key(ob, "scale", fr(t_in))
    ob.scale = tuple(v * 1.12 for v in s)
    key(ob, "scale", fr(t_in + 0.18))
    ob.scale = s
    key(ob, "scale", fr(t_in + 0.3))
    if t_out is not None:
        key(ob, "scale", max(fr(t_in + 0.3), fr(t_out) - 1))
        ob.scale = z
        key(ob, "scale", fr(t_out))


def show(ob, t_in, t_out, s=(1, 1, 1)):
    z = (0, 0, 0)
    ob.scale = z
    key(ob, "scale", 1)
    if fr(t_in) > 2:
        key(ob, "scale", fr(t_in) - 1)
    ob.scale = s
    key(ob, "scale", fr(t_in))
    key(ob, "scale", max(fr(t_in), fr(t_out) - 1))
    ob.scale = z
    key(ob, "scale", fr(t_out))
