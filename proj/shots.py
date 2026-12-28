import random
import bpy
import moth, bl_common as B, sets
from specs import col
from anim import *

E = 1.0 / FPS


def swap(ch, side):
    moth.swap_lantern(ch, side)


def walk_dict(ch, t, pos, yaw, f=1.8, amp=0.5, lant=-0.5, seed=0, go=True):
    p = 2 * PI * f * t
    a = amp if go else 0.0
    return dict(base(t, seed), pos=pos, yaw=yaw, legs=(p, a), bob=0.012 * abs(math.sin(p)) * (1 if go else 0),
                **arms(ch, lant, 0.3 * math.sin(p + PI) * (1 if go else 0) + 0.1))


def honey(name):
    return moth.sphere(name, 0.045, (0, 0, -5), moth.mat(name + "m", "#FFB020", .2, "#FFB020", 0.7), None, 12)


def blackout(cam, a0, a1, t0, t1):
    m = moth.mat("blk", "#000000", 1.0)
    sock = m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
    pl = moth.plane("blackout", 9, 14, (0, 0, -0.45), m, cam.ob, (PI / 2, 0, 0))
    pl.visible_shadow = False
    for t, a in ((0.0, a0), (t0, a0), (t1, a1)):
        sock.default_value = a
        sock.keyframe_insert("default_value", frame=fr(t))


def keyloc(ob, t, p):
    ob.location = p
    key(ob, "location", fr(t))


def S01(D):
    sets.street("alley", lit=False, camloc=(0, -1.6, 0.3))
    sets.night_lights(face_key=False, moon=0.6, rim=0)
    noa = actor("Noa", (0, 14.0, 0), 0.0, "worried")
    cam = Cam(35)
    act(noa, 0, D, lambda t: walk_dict(noa, t, (0, lerp(14.0, 6.5, t / D), 0), 0.0, 1.7, 0.5, -0.5, 1))
    faces(noa, [(0, "worried")])
    lantern(noa, 0, D, lambda t: 0.8 + 0.3 * noise(t, 3), flick=0.3, seed=2, scale=4.0)
    cam.move(0, D, (0, -1.6, 0.30), (0, 0.6, 0.34), (0, 10, 0.7), (0, 7, 0.7), 35, 35, ease=False)


def S02(D):
    sets.street("alley", lit=False, camloc=(0.5, -1.0, 0.5))
    sets.night_lights(face_key=True, moon=0.6, rim=0, key=18)
    noa = actor("Noa", (0, 0, 0), 0.3, "sad")
    cam = Cam(40, fstop=9)
    act(noa, 0, D, lambda t: dict(base(t, 2), **arms(noa, -0.9 + 0.03 * math.sin(6 * t), 0.1), head=(0.05, 0.0, 0.1 * ss(t, 0, D))))
    faces(noa, [(0, "sad")])
    lantern(noa, 0, D, lambda t: 1 - 0.85 * ss(t, D * 0.15, D * 0.6) + 0.5 * ss(t, D * 0.82, D), flick=0.4, seed=5, scale=3.0)
    cam.move(0, D, (0.5, -2.0, 0.8), (0.4, -1.65, 0.8), (0.1, -0.1, 0.72), (0.1, -0.1, 0.72), 40, 44)


def S03(D):
    sets.street("plaza")
    sets.night_lights()
    pip = actor("Pip", (0, 0, 0), -0.2, "happy")
    cam = Cam(45)
    act(pip, 0, D, lambda t: dict(base(t, 2), **arms(pip, -0.5, 0.12 + 0.05 * math.sin(3 * t))))
    faces(pip, [(0, "happy")])
    lantern(pip, 0, D, lambda t: 1.0, flick=0.06, seed=1)
    cam.move(0, D, (0.7, -2.4, 0.62), (0.4, -1.95, 0.64), (0, 0, 0.62), (0, 0, 0.62), 45, 45)
    sprite(cam, "sparkle", 0.3, (-0.45, -0.4, 0.45), 0.18, 1.0, 0.25)
    sprite(cam, "sparkle", 0.7, (0.25, -0.25, 0.95), 0.14, 1.0, 0.25)


def S04(D):
    sets.street("plaza")
    sets.night_lights()
    yaw = 0.84
    u = (math.sin(yaw), -math.cos(yaw))
    n = (math.cos(yaw), math.sin(yaw))
    P0, L = (-1.1, 1.8), 2.69
    pos = lambda t, k: (P0[0] + L * (t / D) * u[0] + k * 0.36 * n[0], P0[1] + L * (t / D) * u[1] + k * 0.36 * n[1], 0)
    pip = actor("Pip", pos(0, -1), yaw, "happy")
    noa = actor("Noa", pos(0, 1), yaw, "worried")
    moth.box("signpost", (0.08, 0.08, 1.3), (-0.75, 2.3, 0.65), moth.mat("spost", "#4A3A5A", .8), None, 0.01)
    board("sign", "sign_mon", 0.6, 0.3, (-0.75, 2.23, 1.25), emit=0.5)
    cam = Cam(30)
    act(pip, 0, D, lambda t: walk_dict(pip, t, pos(t, -1), yaw, 1.8, 0.5, -0.5, 1))
    act(noa, 0, D, lambda t: walk_dict(noa, t, pos(t, 1), yaw, 1.8, 0.45, -0.5, 2))
    faces(pip, [(0, "happy"), (D * 0.5, "worried")])
    faces(noa, [(0, "worried")])
    lantern(pip, 0, D, lambda t: 1.0, flick=0.06, seed=1)
    lantern(noa, 0, D, lambda t: 0.55 + 0.45 * abs(noise(t, 4)) * (1 if t > D * 0.35 else 0.3), flick=0.35, seed=3)
    cam.move(0, D, (0.5, -3.4, 0.62), (0.3, -3.0, 0.62), (0.0, 0.8, 0.6), (0.2, 0.4, 0.6), 30, 30, ease=False)


def S05(D):
    sets.street("plaza")
    sets.night_lights()
    ari = actor("Ari", (-0.7, 0.6, 0), 0.15, "neutral")
    bo = actor("Bo", (0.7, 0.6, 0), -0.15, "neutral")
    noa = actor("Noa", (0, -0.5, 0), 0.0, "sad", wing=1.3)
    pip = actor("Pip", (1.25, 1.3, 0), -1.0, "worried")
    moth.box("post", (0.14, 0.14, 1.5), (0.98, 1.2, 0.75), moth.mat("postm", "#4A3A5A", .8), None, 0.02)
    cam = Cam(28)
    act(ari, 0, D, lambda t: dict(base(t, 3), **arms(ari, -0.5, 0.1), head=(0, 0, 0.25 * ss(t, 0.5, 1.0))))
    act(bo, 0, D, lambda t: dict(base(t, 4), **arms(bo, -0.5, 0.1), head=(0, 0, -0.25 * ss(t, 0.6, 1.1))))
    act(noa, 0, D, lambda t: dict(base(t, 5, wing=1.3), **arms(noa, -0.4, 0.1), head=(0.3, 0, 0)))
    act(pip, 0, D, lambda t: dict(base(t, 6), **arms(pip, -0.5, 0.1), head=(0, 0, 0.3 * ss(t, 1.0, 1.6))))
    for ch, f in ((ari, "neutral"), (bo, "neutral"), (noa, "sad"), (pip, "worried")):
        faces(ch, [(0, f)])
    lantern(noa, 0, D, lambda t: 0.5 + 0.5 * abs(noise(t, 4)), flick=0.4, seed=3)
    for ch in (ari, bo, pip):
        lantern(ch, 0, D, lambda t: 1.0, flick=0.05, seed=1)
    b = board("bubble", "bubble_who", 0.8, 0.44, (-0.7, 0.35, 1.5))
    appear(b, 0.8)
    sprite(cam, "q", 1.8, (0.7, 0.35, 1.45), 0.25, 1.2, 0.2)
    cam.move(0, D, (0, -3.5, 0.9), (0, -2.9, 0.85), (0, 0.2, 0.7), (0, 0.2, 0.7), 28, 28)


def S06(D):
    sets.street("plaza")
    sets.night_lights()
    noa = actor("Noa", (0.6, 0.0, 0), -1.0, "sad", wing=1.2)
    pip = actor("Pip", (-1.5, 0.8, 0), 0.9, "determined")
    cam = Cam(26)
    act(noa, 0, D, lambda t: dict(base(t, 2, wing=1.2), **arms(noa, -0.4, 0.1), head=(0.3, 0, 0)))
    lantern(noa, 0, D, lambda t: 0.5 + 0.5 * abs(noise(t, 4)), flick=0.4, seed=3)
    faces(noa, [(0, "sad")])
    act(pip, 0, D, lambda t: walk_dict(pip, t, (lerp(-1.5, -0.3, ss(t, 0, D)), lerp(0.8, 0.05, ss(t, 0, D)), 0), 0.9, 1.9, 0.5,
                                       lerp(-0.5, -1.3, ss(t, 0.2, 1.0)), 4))
    faces(pip, [(0, "determined")])
    lantern(pip, 0, D, lambda t: 1.0, flick=0.05, seed=1, scale=1.3)
    cam.move(0, D, (-0.3, -3.3, 0.7), (0.0, -2.8, 0.72), (-0.4, 0.3, 0.65), (0.1, 0.1, 0.65), 26, 26)


def S07(D):
    sets.street("plaza")
    sets.night_lights()
    pip = actor("Pip", (-0.3, 0, 0), 0.1, "happy")
    noa = actor("Noa", (0.3, 0, 0), -0.1, "happy")
    cam = Cam(32)
    a, b = D / 3, 2 * D / 3
    act(pip, 0, D, lambda t: dict(base(t, 1), **arms(pip, lerp(-0.5, -2.4, ss(t, b, b + 0.4)),
                                                     lerp(0.1, -1.25, ss(t, a + 0.1, a + 0.45)) * (1 - ss(t, a + 1.0, a + 1.3)) + 0.1 * ss(t, a + 1.0, a + 1.3))))
    act(noa, 0, D, lambda t: dict(base(t, 2), **arms(noa, lerp(-0.5, -2.0, ss(t, b, b + 0.5)), 0.1)))
    faces(pip, [(0, "happy"), (b, "love")])
    faces(noa, [(0, "happy"), (a, "blink"), (a + 0.3, "happy"), (b, "love")])
    lantern(pip, 0, D, lambda t: 1.0, flick=0.06, seed=1)
    lantern(noa, 0, D, lambda t: 1.0, flick=0.06, seed=2)
    scarf = moth.torus("scarfloop", 0.62, 0.045, (0, 0, 0.585), moth.mat("scarfL", "#C8553D", .9), None, scale=(1, 0.42, 1))
    appear(scarf, 0.2, a - E, (1, 0.42, 1))
    drop = honey("drop")
    drop.scale = (0, 0, 0)
    key(drop, "scale", 1)
    key(drop, "scale", fr(a + 0.4))
    drop.scale = (1, 1, 1)
    key(drop, "scale", fr(a + 0.45))
    key(drop, "scale", fr(a + 1.15))
    drop.scale = (0, 0, 0)
    key(drop, "scale", fr(a + 1.2))
    keyloc(drop, a + 0.45, (-0.06, -0.30, 0.58))
    keyloc(drop, a + 1.1, (0.28, -0.14, 0.86))
    cam.move(0, a - E, (0, -2.3, 0.7), (0, -2.0, 0.7), (0, 0, 0.65), (0, 0, 0.65), 32, 32)
    cam.cut(a, (1.7, -1.5, 0.6), (0, 0, 0.68), 32)
    cam.move(a, b - E, (1.7, -1.5, 0.6), (1.35, -1.4, 0.62), (0, 0, 0.68), (0, 0, 0.7), 32, 32)
    cam.cut(b, (-1.1, -1.7, 0.3), (0, 0, 0.95), 30)
    cam.move(b, D, (-1.1, -1.7, 0.3), (-0.8, -1.9, 0.4), (0, 0, 0.95), (0, 0, 1.0), 30, 30)
    sprite(cam, "heart", 0.7, (0.0, -0.3, 1.0), 0.2, 1.2, 0.3)
    sprite(cam, "sparkle", a + 1.15, (0.3, -0.2, 1.0), 0.2, 0.9, 0.2)
    for k in range(4):
        sprite(cam, "heart", b + 0.4 + 0.3 * k, (-0.25 + 0.17 * k, -0.2, 1.25), 0.16, 1.2, 0.35, 0.05)


def S08(D):
    sets.street("plaza")
    sets.night_lights()
    noa = actor("Noa", (0.3, 0, 0), -0.8, "happy", wing=0.6)
    pip = actor("Pip", (-0.4, -0.25, 0), 0.9, "happy")
    cam = Cam(32)
    act(noa, 0, D, lambda t: dict(base(t, 2, wing=0.7), **arms(noa, -0.4, 0.1), head=(0, 0, -0.25)))
    act(pip, 0, D, lambda t: dict(base(t, 1), **arms(pip, -0.5, lerp(0.1, -1.35, ss(t, 0.2, 0.7)) + 0.07 * math.sin(7 * t)), head=(0, 0, 0.2)))
    faces(noa, [(0, "happy"), (D * 0.6, "blink"), (D * 0.6 + 0.25, "happy")])
    faces(pip, [(0, "happy")])
    lantern(noa, 0, D, lambda t: 1.0, flick=0.06, seed=2)
    lantern(pip, 0, D, lambda t: 1.0, flick=0.06, seed=1)
    for k in range(5):
        sprite(cam, "star", 0.8 + 0.6 * k, (0.5 + 0.06 * (k % 3), 0.1, 0.55 + 0.1 * k), 0.16, 0.9, 0.12)
    sprite(cam, "heart", D * 0.6, (0.3, -0.3, 1.15), 0.18, 1.2, 0.3)
    cam.move(0, D, (0.1, -1.8, 0.72), (0.0, -1.55, 0.74), (-0.05, 0, 0.7), (-0.05, 0, 0.72), 32, 32)


def S09(D):
    sets.street("plaza")
    sets.night_lights(moon=1.0)
    pip = actor("Pip", (0, 0, 0), 0.0, "neutral")
    paper = moth.plane("paper", 0.15, 0.19, (0, -0.05, -0.27), moth.tex_mat("paper_s", "/content/assets/paper_small.png", 0.4), pip["armL"], (1.5, 0, 0))
    appear(paper, 1.2)
    cam = Cam(40)

    def fa(t):
        if t < 1.0:
            return lerp(0.1, 0.55, ss(t, 0.2, 0.7))
        return lerp(0.55, -1.5, ss(t, 1.0, 1.8))
    act(pip, 0, D, lambda t: dict(base(t, 3), **arms(pip, -0.5, fa(t)), head=(0.1 * ss(t, 1.4, 2.0), 0, 0)))
    faces(pip, [(0, "neutral"), (1.5, "worried")])
    lantern(pip, 0, D, lambda t: 1.0, flick=0.1, seed=1)
    cam.move(0, D, (0.15, -1.65, 0.75), (0.02, -1.4, 0.78), (0.06, 0, 0.72), (0.06, 0, 0.74), 40, 40)


def S10(D):
    B.set_world((0.012, 0.010, 0.02), 1.0)
    note = board("note", "note_main", 0.56, 0.70, (0, 0, 0.62), emit=0.0)
    note.rotation_euler = (0.0, 0.04, 0.05)
    B.light("NoteKey", "AREA", (0.4, -0.9, 1.1), 9, (1.0, 0.85, 0.6), 0.6, (0, 0, 0.62))
    cam = Cam(36)
    cam.move(0, D, (0, -1.4, 0.62), (0.02, -1.05, 0.6), (0, 0, 0.62), (0, 0, 0.60), 36, 36)
    rnd = random.Random(2)
    for k in range(5):
        sprite(cam, "sparkle", 0.2 + 0.3 * k, (rnd.uniform(-0.3, 0.3), -0.1, rnd.uniform(0.35, 0.9)), 0.05, 1.0, 0.1)


def S11(D):
    sets.street("plaza")
    sets.night_lights()
    pip = actor("Pip", (0, 0, 0), 0.0, "shock")
    moth.plane("paper", 0.15, 0.19, (0, -0.05, -0.27), moth.tex_mat("paper_s", "/content/assets/paper_small.png", 0.4), pip["armL"], (1.2, 0, 0))
    cam = Cam(30)
    act(pip, 0, D, lambda t: dict(base(t, 5), **arms(pip, -0.5, -1.2 + 0.03 * math.sin(9 * t)), head=(0.05, 0, 0)))
    faces(pip, [(0, "shock")])
    lantern(pip, 0, D, lambda t: 1.0, flick=0.08, seed=1)
    for t in samples(0, D):
        u = ss(t, 0.3, D - 0.4)
        d = lerp(1.6, 3.8, u)
        cam.key(t, (0, -d, 0.8), (0, 0, 0.8), 30 * d / 1.6)
    b47 = board("b47", "fortyseven", 0.5, 0.25, (0.0, -0.15, 1.36), emit=1.2)
    appear(b47, 1.3)


def S12(D):
    sets.room(False)
    bx = sets.note_box((0, 0.2, 0.0))
    cam = Cam(32)
    cam.move(0, D, (0, -1.0, 1.8), (0, -0.7, 1.6), (0, 0.2, 0.2), (0, 0.2, 0.3), 32, 32)
    lid = bx["lid"]
    lid.rotation_euler = (0, 0, 0)
    key(lid, "rotation_euler", 1)
    key(lid, "rotation_euler", fr(0.35))
    lid.rotation_euler = (-1.95, 0, 0)
    key(lid, "rotation_euler", fr(1.05))
    glow = B.light("BoxGlow", "POINT", (0, 0.2, 0.3), 0, col("#FFD27A"), 0.1)
    for t, e in ((0.0, 0), (0.5, 0), (1.3, 7)):
        glow.data.energy = e
        glow.data.keyframe_insert("energy", frame=fr(t))
    rnd = random.Random(12)
    for k in range(8):
        n = board(f"nt{k}", f"drawing_{k}", 0.2, 0.26, (0, 0.2, 0.12), (-PI / 2, 0, 0), emit=0.2)
        t_in = 0.95 + 0.2 * k
        appear(n, t_in)
        keyloc(n, t_in, (0, 0.2, 0.12))
        keyloc(n, t_in + 1.5, (rnd.uniform(-0.35, 0.35), 0.2 + rnd.uniform(-0.25, 0.2), 0.5 + 0.1 * k))
        n.rotation_euler = (-PI / 2, 0, 0)
        key(n, "rotation_euler", fr(t_in))
        n.rotation_euler = (-PI / 2 + rnd.uniform(-0.3, 0.3), 0, rnd.uniform(-1.4, 1.4))
        key(n, "rotation_euler", fr(t_in + 1.5))
    for k in range(6):
        sprite(cam, "sparkle", 1.1 + 0.25 * k, (rnd.uniform(-0.3, 0.3), 0.2 + rnd.uniform(-0.15, 0.15), 0.35 + 0.1 * k), 0.14, 1.0, 0.3)


def S13(D):
    sets.room(False)
    cam = Cam(50)
    rnd = random.Random(5)
    n = 14
    step = D / n
    for k in range(n):
        p = board(f"pg{k}", f"drawing_{k % 8}", 0.34, 0.43, (rnd.uniform(-0.04, 0.04), 1.0, 0.9 + rnd.uniform(-0.03, 0.03)),
                  (0, 0, rnd.uniform(-0.12, 0.12)), emit=0.0)
        show(p, k * step, (k + 1) * step)
    B.light("PgKey", "AREA", (0.3, 0.2, 1.4), 6, (1.0, 0.85, 0.65), 0.8, (0, 1.0, 0.9))
    cam.move(0, D, (0, 0.05, 0.92), (0.03, 0.2, 0.9), (0, 1.0, 0.9), (0, 1.0, 0.9), 50, 50)


def S14(D):
    sets.street("plaza")
    sets.night_lights()
    pip = actor("Pip", (-1.7, 0, 0), PI / 2, "happy")
    noa = actor("Noa", (1.7, 0, 0), -PI / 2, "happy")
    cam = Cam(30)
    a, b = D / 3, 2 * D / 3
    xa = lambda t, s: s * lerp(1.7, 0.25, ss(t, 0.0, 1.3))
    act(pip, 0, a - E, lambda t: walk_dict(pip, t, (xa(t, -1), 0, 0), PI / 2, 1.8, 0.5, -0.5, 1, go=t < 1.3)
        | dict(lean=-0.2 * ss(t, 1.4, 1.6)))
    act(noa, 0, a - E, lambda t: walk_dict(noa, t, (xa(t, 1), 0, 0), -PI / 2, 1.8, 0.5, -0.5, 2, go=t < 1.3)
        | dict(lean=-0.2 * ss(t, 1.4, 1.6)))
    cam.key(0, (0, -3.4, 0.7), (0, 0, 0.6), 30)
    cam.key(a - E, (0, -3.4, 0.7), (0, 0, 0.6), 30)
    sprite(cam, "excl", 1.4, (-0.3, -0.3, 1.35), 0.22, 1.0, 0.1)
    sprite(cam, "excl", 1.45, (0.3, -0.3, 1.4), 0.22, 1.0, 0.1)
    teleport(pip, a, (-0.3, 0, 0), 0.1)
    teleport(noa, a, (0.3, 0, 0), -0.1)
    act(pip, a, b - E, lambda t: dict(base(t, 1), **arms(pip, -0.5, lerp(0.1, -1.25, ss(t, a + 0.3, a + 0.6)) * (1 - ss(t, a + 1.2, a + 1.5)) + 0.1 * ss(t, a + 1.2, a + 1.5))))
    act(noa, a, b - E, lambda t: dict(base(t, 2), **arms(noa, -0.5, 0.1)))
    drop = honey("drop")
    drop.scale = (0, 0, 0)
    key(drop, "scale", 1)
    key(drop, "scale", fr(a + 0.55))
    drop.scale = (1, 1, 1)
    key(drop, "scale", fr(a + 0.6))
    key(drop, "scale", fr(a + 1.35))
    drop.scale = (0, 0, 0)
    key(drop, "scale", fr(a + 1.4))
    keyloc(drop, a + 0.6, (-0.06, -0.30, 0.58))
    keyloc(drop, a + 1.3, (0.28, -0.14, 0.86))
    cam.cut(a, (1.3, -2.3, 0.62), (0, 0, 0.68), 32)
    cam.key(b - E, (1.3, -2.3, 0.62), (0, 0, 0.68), 32)
    sprite(cam, "sparkle", a + 1.35, (0.3, -0.2, 0.95), 0.2, 0.9, 0.2)
    act(pip, b, D, lambda t: dict(base(t, 1), **arms(pip, -0.5, 0.1), head=(0, 0, 0.05)))
    act(noa, b, D, lambda t: dict(base(t, 2), **arms(noa, -0.5, 0.1)))
    cam.cut(b, (-0.1, -1.3, 0.84), (-0.3, 0, 0.84), 40)
    cam.move(b, D, (-0.1, -1.3, 0.84), (-0.2, -1.15, 0.84), (-0.3, 0, 0.84), (-0.3, 0, 0.84), 40, 40)
    faces(pip, [(0, "happy"), (1.4, "shock"), (2.0, "happy"), (b, "cry"), (b + 1.5, "happy")])
    faces(noa, [(0, "happy"), (1.4, "shock"), (2.0, "happy")])
    lantern(pip, 0, D, lambda t: 1.0, flick=0.06, seed=1)
    lantern(noa, 0, D, lambda t: 1.0, flick=0.06, seed=2)
    for k in range(3):
        sprite(cam, "heart", b + 0.6 + 0.4 * k, (-0.45 + 0.2 * k, -0.4, 1.15), 0.16, 1.2, 0.3)
    return {"ghost": True}


def S15(D):
    sets.street("plaza")
    sets.night_lights()
    pip = actor("Pip", (-0.55, 0, 0), 1.1, "worried")
    noa = actor("Noa", (0.55, 0, 0), -1.1, "sad")
    swap(pip, "L")
    swap(noa, "R")
    cam = Cam(32)
    act(pip, 0, D, lambda t: dict(base(t, 1), **arms(pip, -0.6, lerp(0.1, -1.3, ss(t, 1.8, 2.3)))))
    act(noa, 0, D, lambda t: dict(base(t, 2, wing=lerp(0.55, 1.4, ss(t, 0.6, 2.0))), **arms(noa, lerp(-0.5, -0.2, ss(t, 0.5, 1.2)), 0.1), head=(0.35 * ss(t, 0.5, 1.2), 0, 0)))
    lantern(pip, 0, D, lambda t: 1.0, flick=0.06, seed=1)
    lantern(noa, 0, D, lambda t: 1 - ss(t, 0.5, 1.2), flick=0.3, seed=3)
    fade(noa, 1.2, 2.6, 1.0, 0.5)
    faces(pip, [(0, "worried"), (1.5, "shock")])
    faces(noa, [(0, "sad")])
    cam.move(0, D, (0, -3.6, 0.9), (0, -3.0, 0.85), (0, 0, 0.62), (0, 0, 0.62), 32, 32)


def S16(D):
    sets.street("plaza")
    sets.night_lights()
    pip = actor("Pip", (-0.3, 0, 0), 0.15, "cry")
    noa = actor("Noa", (0.3, 0, 0), -0.15, "sad", wing=1.2)
    swap(pip, "L")
    fade(noa, 0, 0.1, 0.5, 0.5)
    cam = Cam(32)
    act(pip, 0, D, lambda t: dict(base(t, 1), **arms(pip, -0.6, 0.1), head=(0.1, 0, 0)))
    act(noa, 0, D, lambda t: dict(base(t, 2, wing=1.2), **arms(noa, -0.3, lerp(0.1, -1.25, ss(t, 1.0, 1.8)), armRy=0.45 * ss(t, 1.0, 1.8)), head=(0.25, 0, 0)))
    lantern(pip, 0, D, lambda t: 1.0, flick=0.06, seed=1)
    lantern(noa, 0, D, lambda t: 0.08, flick=0.3, seed=3)
    faces(pip, [(0, "cry")])
    faces(noa, [(0, "sad")])
    cam.move(0, D, (0, -1.95, 0.8), (0, -1.65, 0.8), (0, 0, 0.78), (0, 0, 0.8), 32, 32)
    sprite(cam, "heart", 2.0, (0.0, -0.3, 1.3), 0.16, 1.5, 0.2)


def S17(D):
    sets.street("plaza")
    sets.night_lights()
    pip = actor("Pip", (-0.55, 0, 0), 0.9, "determined")
    noa = actor("Noa", (0.55, 0, 0), -0.9, "sad", wing=1.2)
    swap(pip, "L")
    swap(noa, "R")
    fade(noa, 0, 0.1, 0.5, 0.5)
    tf = D - 0.9
    cam = Cam(50)
    act(pip, 0, D, lambda t: dict(base(t, 1), pos=(lerp(-0.55, -0.3, ss(t, 0.7, tf - 0.2)), 0, 0), yaw=lerp(0.9, 0.35, ss(t, 0.7, tf - 0.2)),
                                  **arms(pip, lerp(-0.6, -1.0, ss(t, tf - 1.2, tf - 0.15)), 0.1, armLy=-0.38 * ss(t, tf - 1.2, tf - 0.15)),
                                  head=(0, 0, 0)))
    act(noa, 0, D, lambda t: dict(base(t, 2, wing=1.2), pos=(lerp(0.55, 0.3, ss(t, tf - 1.0, tf - 0.2)), 0, 0), yaw=lerp(-0.9, -0.35, ss(t, tf - 1.0, tf - 0.2)),
                                  **arms(noa, lerp(-0.3, -1.0, ss(t, tf - 1.2, tf - 0.15)), 0.1, armRy=0.38 * ss(t, tf - 1.2, tf - 0.15))))
    lantern(pip, 0, D, lambda t: 1.0 + 5.0 * ss(t, tf - E, tf), flick=0.06, seed=1)
    lantern(noa, 0, D, lambda t: 0.08 + 0.92 * ss(t, tf - 0.2, tf), flick=0.2, seed=3)
    faces(pip, [(0, "determined"), (0.45, "shock"), (1.4, "determined")])
    faces(noa, [(0, "sad"), (0.5, "shock"), (1.4, "sad"), (tf, "happy")])
    cam.move(0, 0.4, (-0.45, -1.55, 0.85), (-0.5, -1.5, 0.85), (-0.55, 0, 0.82), (-0.55, 0, 0.82), 50, 55)
    cam.move(0.4, 0.55, (-0.5, -1.5, 0.85), (-0.5, -1.5, 0.85), (-0.55, 0, 0.82), (-0.55, 0, 0.82), 55, 85, ease=False)
    cam.cut(0.9, (0, -3.0, 0.8), (0, 0, 0.65), 30)
    cam.move(0.9, tf, (0, -3.0, 0.8), (0, -2.3, 0.78), (0, 0, 0.65), (0, 0, 0.7), 30, 34)
    w = bpy.context.scene.world.node_tree.nodes["Background"]
    for t, c, s in ((0, (0.010, 0.016, 0.045), 1.0), (tf - E, (0.010, 0.016, 0.045), 1.0), (tf, (1, 1, 1), 8.0), (tf + 0.4, (1, 1, 1), 2.0)):
        w.inputs[0].default_value = (*c, 1)
        w.inputs[1].default_value = s
        w.inputs[0].keyframe_insert("default_value", frame=fr(t))
        w.inputs[1].keyframe_insert("default_value", frame=fr(t))
    blackout(cam, 0.0, 1.0, tf + 0.25, D - 0.05)


def S18(D):
    B.set_world((0, 0, 0), 0.0)
    cam = Cam(40)
    cam.key(0, (0, -3, 1), (0, 0, 1), 40)


def glow_lights():
    for nm, loc, e in (("GlowBack", (0, 0.6, 0.9), 70), ("GlowFront", (0, -1.2, 0.9), 24)):
        B.light(nm, "POINT", loc, e, col("#FFD27A"), 0.2)


def S19(D):
    sets.street("plaza", lit=False)
    sets.night_lights(face_key=False, moon=0.12, rim=0)
    pip = actor("Pip", (-0.3, 0, 0), 0.35, "happy")
    noa = actor("Noa", (0.3, 0, 0), -0.35, "happy")
    swap(pip, "L")
    swap(noa, "R")
    cam = Cam(30)
    for ch, s in ((pip, 1), (noa, 2)):
        ex = {"armLy": -0.38} if ch is pip else {"armRy": 0.38}
        act(ch, 0, D, lambda t, ch=ch, s=s, ex=ex: dict(base(t, s, wing=lerp(0.95, 0.35, ss(t, 0.3, 1.3))), **arms(ch, -1.0, 0.1, **ex)))
        wingglow(ch, 0, D, lambda t: 0.1 + 5.0 * ss(t, 0.3, 1.3))
        lantern(ch, 0, D, lambda t: 1.0, flick=0.1, seed=s, scale=3.0)
    faces(pip, [(0, "happy")])
    faces(noa, [(0, "happy")])
    for nm, loc, e in (("GlowBack", (0, 0.5, 0.8), 70), ("GlowFront", (0, -0.9, 0.9), 22)):
        L = B.light(nm, "POINT", loc, 0, col("#FFD27A"), 0.2)
        for t, v in ((0.0, 0), (0.3, 0), (1.3, e)):
            L.data.energy = v
            L.data.keyframe_insert("energy", frame=fr(t))
    rnd = random.Random(19)
    for k in range(16):
        sprite(cam, rnd.choice(["sparkle", "star"]), 0.6 + k * (D - 1.2) / 16, (rnd.uniform(-0.9, 0.9), rnd.uniform(-0.4, 0.4), rnd.uniform(0.2, 1.3)),
               rnd.uniform(0.1, 0.2), 1.3, 0.35)
    cam.move(0, D, (0, -2.3, 0.45), (0.1, -2.8, 1.1), (0, 0, 0.7), (0, 0, 0.75), 30, 30)
    blackout(cam, 1.0, 0.0, 0.0, 0.4)


def S20(D):
    sets.street("plaza", lit=False)
    sets.night_lights(face_key=False, moon=0.12, rim=0)
    pip = actor("Pip", (-0.6, 0, 0), PI / 2, "happy")
    noa = actor("Noa", (0.6, 0, 0), -PI / 2, "happy")
    cam = Cam(30)
    tb = D * 0.55
    px = lambda t, s: s * (lerp(0.6, 0.23, ss(t, 0.2, tb - 0.15)) + 0.08 * ss(t, tb + 0.2, tb + 0.6))
    lean = lambda t: 0.3 * ss(t, tb - 0.15, tb) - 0.42 * ss(t, tb + 0.02, tb + 0.3) + 0.12 * ss(t, tb + 0.5, tb + 0.9)
    for ch, s, yaw, sd in ((pip, -1, PI / 2, 1), (noa, 1, -PI / 2, 2)):
        act(ch, 0, D, lambda t, ch=ch, s=s, yaw=yaw, sd=sd: walk_dict(ch, t, (px(t, s), 0, 0), yaw, 1.8, 0.45, -0.5, sd, go=t < tb - 0.15) | dict(lean=lean(t), head=(0.15 * lean(t), 0, 0)))
        wingglow(ch, 0, D, lambda t: 5.0)
        lantern(ch, 0, D, lambda t: 1.0, flick=0.1, seed=sd, scale=3.0)
    faces(pip, [(0, "happy"), (tb, "shock"), (tb + 0.6, "happy")])
    faces(noa, [(0, "happy"), (tb, "shock"), (tb + 0.6, "happy")])
    glow_lights()
    sprite(cam, "burst", tb, (0, -0.35, 1.0), 0.45, 0.9, 0.1)
    for k in range(3):
        sprite(cam, "star", tb + 0.1 + 0.1 * k, (-0.15 + 0.15 * k, -0.35, 1.2), 0.14, 1.0, 0.3)
    sprite(cam, "heart", tb + 0.9, (0, -0.3, 1.2), 0.2, 1.2, 0.3)
    cam.move(0, D, (0, -2.7, 0.75), (0, -2.3, 0.75), (0, 0, 0.75), (0, 0, 0.78), 30, 30)


def S21(D):
    sets.street("plaza", lit=False)
    sets.night_lights(face_key=False, moon=0.12, rim=0)
    pip = actor("Pip", (-0.3, 0, 0), 0.4, "love")
    noa = actor("Noa", (0.3, 0, 0), -0.4, "love")
    swap(pip, "L")
    swap(noa, "R")
    cam = Cam(32)
    act(pip, 0, D, lambda t: dict(base(t, 1, wing=0.4), **arms(pip, -1.2, -0.7, armLy=-0.38), head=(0, 0, 0.12)))
    act(noa, 0, D, lambda t: dict(base(t, 2, wing=0.4), **arms(noa, -1.2, -0.7, armRy=0.38), head=(0, 0, -0.12)))
    for ch, s in ((pip, 1), (noa, 2)):
        wingglow(ch, 0, D, lambda t: 5.0)
        lantern(ch, 0, D, lambda t: 1.0, flick=0.1, seed=s, scale=3.0)
    faces(pip, [(0, "love")])
    faces(noa, [(0, "love")])
    glow_lights()
    for t in samples(0, D):
        th = lerp(-0.45, 0.45, t / D)
        R = 2.4
        cam.key(t, (R * math.sin(th), -R * math.cos(th), 0.78), (0, 0, 0.72), 32)
    for k in range(6):
        sprite(cam, "heart", 0.3 + 0.45 * k, (-0.4 + 0.16 * k, -0.2, 1.1), 0.16, 1.4, 0.4, 0.05)


def S22(D):
    sets.room(True)
    pip = actor("Pip", (-0.45, 0.5, 0), 0.2, "sleepy")
    noa = actor("Noa", (0.4, 0.5, 0), -0.2, "shock")
    cam = Cam(30)
    act(pip, 0, D, lambda t: dict(base(t, 1), **arms(pip, -0.4, 0.1), head=(0.1, 0, 0.15 * ss(t, 0.5, 1.1))))
    act(noa, 0, D, lambda t: dict(base(t, 2), **arms(noa, -0.4, 0.1), head=(0, 0, -0.08)))
    faces(pip, [(0, "sleepy"), (0.6, "worried")])
    faces(noa, [(0, "shock"), (D * 0.6, "sad")])
    lantern(pip, 0, D, lambda t: 0.15, flick=0.1, seed=1)
    lantern(noa, 0, D, lambda t: 0.15, flick=0.1, seed=2)
    sprite(cam, "q", 0.9, (-0.45, 0.4, 1.45), 0.28, 1.4, 0.2)
    cam.move(0, D, (-0.3, -2.6, 0.8), (-0.1, -2.2, 0.8), (-0.05, 0.5, 0.7), (-0.05, 0.5, 0.72), 30, 30)


def S23(D):
    sets.room(True)
    pip = actor("Pip", (-0.35, 0.5, 0), 0.15, "smug")
    noa = actor("Noa", (0.15, 0.5, 0), -0.25, "shock")
    d = honey("drop2")
    d.parent = pip["armL"]
    d.location = (0, -0.07, -0.31)
    cam = Cam(46)
    act(pip, 0, D, lambda t: dict(base(t, 1), **arms(pip, -0.4, lerp(0.1, -1.3, ss(t, 0.5, 0.9))), head=(0, 0, 0.05)))
    act(noa, 0, D, lambda t: dict(base(t, 2), **arms(noa, -0.4, 0.1), head=(0, 0, -0.08)))
    faces(pip, [(0, "smug"), (0.5, "grin")])
    faces(noa, [(0, "shock"), (0.6, "happy")])
    lantern(pip, 0, D, lambda t: 0.15, flick=0.1, seed=1)
    lantern(noa, 0, D, lambda t: 0.15, flick=0.1, seed=2)
    sprite(cam, "sparkle", 0.7, (-0.2, 0.2, 1.0), 0.18, 1.0, 0.2)
    sprite(cam, "heart", 0.9, (0.2, 0.2, 1.2), 0.16, 1.2, 0.25)
    cam.move(0, D, (-0.2, -1.6, 0.86), (-0.1, -1.4, 0.86), (-0.1, 0.5, 0.84), (-0.1, 0.5, 0.84), 46, 46)


def S24(D):
    sets.room(True)
    lt = moth.make_lantern("tbl", None, (-0.85, 1.95, 0.74), "#FFB64D", 3.0)
    ch = dict(lamp=lt["lamp"], glass_es=lt["glass_es"], flame_es=lt["flame_es"], spec={"lantern_w": 3.0})
    lantern(ch, 0, D, lambda t: 1.0 - 0.75 * ss(t, 0.5, D - 0.2), flick=0.5, seed=4, scale=1.0)
    cam = Cam(50)
    cam.move(0, D, (-0.5, 0.95, 0.95), (-0.72, 1.4, 0.86), (-0.85, 1.95, 0.76), (-0.85, 1.95, 0.76), 50, 50)


SHOTS = {f"S{i:02d}": globals()[f"S{i:02d}"] for i in range(1, 25)}


WIDEN = {"S04": 0.8, "S05": 0.72, "S06": 0.75, "S07": 0.8, "S08": 0.55, "S09": 0.85, "S11": 0.85,
         "S16": 0.72, "S17": 0.75, "S19": 0.9, "S20": 0.8, "S23": 0.55}
