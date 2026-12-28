import math, random
import bpy
from specs import col
import moth, bl_common as B

PAL = ["#FFC060", "#FF9EB5", "#9EE8C8", "#C7B4FF", "#FFD98A"]


def moon_stars(camloc=(0, -3.0, 0.65), nstars=40, az=-7, el=20, seed=7):
    rnd = random.Random(seed)
    for i in range(nstars):
        a = math.radians(rnd.uniform(-14, 14))
        e = math.radians(rnd.uniform(5, 23))
        d = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
        p = tuple(camloc[k] + 40 * d[k] for k in range(3))
        moth.sphere(f"star{i}", rnd.uniform(0.04, 0.09), p, moth.mat(f"star{i}", "#FFFFFF", 0.3, "#FFF6D8", 60.0), None, 6)
    a, e = math.radians(az), math.radians(el)
    d = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
    mp = tuple(camloc[k] + 38 * d[k] for k in range(3))
    moth.sphere("moon", 1.5, mp, moth.mat("moon", "#FFF4D0", 0.3, "#FFF4D0", 3.0), None, 32)


def house(name, x, y, w, d, h, color, roofm, winm, face="front"):
    moth.box(f"house{name}", (w, d, h), (x, y, h / 2), moth.mat(f"hm{name}", color, 0.9), None, 0.04)
    moth.cyl(f"roof{name}", max(w, d) * 0.80, 0.02, 0.7, (x, y, h + 0.35), roofm, None, (0, 0, math.pi / 4), 4)
    for k in range(3):
        if face == "front":
            moth.plane(f"win{name}{k}", 0.42, 0.55, (x + (k - 1) * 0.8, y - d / 2 - 0.005, h * 0.5), winm)
        else:
            s = 1 if face == "right" else -1   # face right = window faces +X
            rot = (0, 0, math.pi / 2) if s == 1 else (0, 0, -math.pi / 2)
            moth.plane(f"win{name}{k}", 0.42, 0.55, (x + s * (w / 2 + 0.005), y + (k - 1) * 0.8, h * 0.5), winm, None, rot)


def street(kind="plaza", lit=True, camloc=(0, -3.0, 0.65)):
    B.set_world((0.010, 0.016, 0.045), 1.0)
    B.ground(100, B.brick_mat("cobble", "#2A2540", "#352E52", "#15122A", 3.0))
    win = moth.mat("win", "#FFD08A", 1.0, "#FFB85A", 3.0 if lit else 0.0)
    dark = moth.mat("winoff", "#1B1830", 0.5)
    roofm = moth.mat("roof", "#2B2447", 0.9)
    cols = ["#4B3F6B", "#3E4C78", "#5A4470", "#40557E", "#4A4A7A"]
    if kind == "plaza":
        hs = [(-4.2, 6.5, 2.6, 2.4, "#4B3F6B"), (-1.2, 7.5, 2.8, 3.0, "#3E4C78"), (2.2, 6.8, 2.6, 2.2, "#5A4470"), (5.2, 7.2, 2.6, 2.8, "#40557E")]
        for i, (x, y, w, h, c) in enumerate(hs):
            house(i, x, y, w, 2.2, h, c, roofm, win if lit else dark)
        if lit:
            moth.box("pole", (0.07, 0.07, 2.1), (-1.7, 2.0, 1.05), moth.mat("pole", "#2A2230", 0.6), None, 0.01)
            moth.sphere("lamphead", 0.12, (-1.7, 2.0, 2.15), moth.mat("lamphead", "#FFD08A", 0.3, "#FFC060", 15.0), None, 14)
            B.light("PostLight", "POINT", (-1.7, 2.0, 2.1), 150, col("#FFC878"), 0.1)
            for i in range(15):
                x = -3.6 + 7.2 * i / 14
                z = 2.75 - 0.55 * (1 - (x / 3.6) ** 2)
                moth.sphere(f"bulb{i}", 0.05, (x, 3.2, z), moth.mat(f"bulb{i}", PAL[i % 5], 0.3, PAL[i % 5], 25.0), None, 10)
    else:
        rnd = random.Random(3)
        for sd in (-1, 1):
            for j in range(14):
                y = 3 + j * 3.4
                h = rnd.uniform(2.4, 3.6)
                house(f"a{sd}{j}", sd * 3.2, y, 2.8, 3.0, h, rnd.choice(cols), roofm, win if (lit and rnd.random() < 0.4) else dark,
                      "right" if sd < 0 else "left")
    moon_stars(camloc)


def night_lights(face_key=True, moon=1.5, rim=160, key=60):
    B.light("Moon", "SUN", (-4, 6, 7), moon, (0.55, 0.65, 1.0), 0.05, (0, 0, 0.6))
    if rim:
        B.light("Rim", "AREA", (1.6, 2.8, 1.9), rim, (0.55, 0.5, 1.0), 1.6, (0, 0, 0.7))
    if face_key:
        B.light("FaceKey", "AREA", (-1.2, -2.2, 1.9), key, (1.0, 0.82, 0.65), 1.5, (0, 0, 0.8))


def room(morning=False):
    if morning:
        B.set_world((0.30, 0.26, 0.22), 1.0)
    else:
        B.set_world((0.02, 0.025, 0.05), 1.0)
    B.ground(10, moth.mat("wood", "#8B6A4F", 0.7))
    wall = moth.mat("wall", "#D9C6E8" if morning else "#8E86B8", 0.9)
    moth.box("wallB", (9, 0.1, 3.4), (0, 2.3, 1.7), wall, None, 0.0)
    moth.box("wallL", (0.1, 9, 3.4), (-3.4, 0, 1.7), wall, None, 0.0)
    moth.box("wallR", (0.1, 9, 3.4), (3.4, 0, 1.7), wall, None, 0.0)
    wm = moth.mat("window", "#FFE9B0" if morning else "#CFE3FF", 1.0, "#FFE29A" if morning else "#9FC0FF", 3.0 if morning else 2.5)
    moth.plane("window", 1.1, 1.4, (1.3, 2.24, 1.55), wm)
    fm = moth.mat("winframe", "#F2EAD8", 0.7)
    moth.box("wfT", (1.25, 0.06, 0.07), (1.3, 2.22, 2.27), fm, None, 0.01)
    moth.box("wfB", (1.25, 0.06, 0.07), (1.3, 2.22, 0.83), fm, None, 0.01)
    moth.box("wfL", (0.07, 0.06, 1.45), (0.72, 2.22, 1.55), fm, None, 0.01)
    moth.box("wfR", (0.07, 0.06, 1.45), (1.88, 2.22, 1.55), fm, None, 0.01)
    moth.box("wfM", (0.05, 0.06, 1.4), (1.3, 2.22, 1.55), fm, None, 0.01)
    moth.box("bed", (1.6, 2.0, 0.35), (-2.1, 1.2, 0.175), moth.mat("bedb", "#6B4B38", 0.7), None, 0.02)
    moth.box("mattress", (1.5, 1.9, 0.16), (-2.1, 1.2, 0.43), moth.mat("matt", "#F2E6D8", 0.9), None, 0.04)
    moth.box("pillow", (0.55, 0.35, 0.13), (-2.1, 2.0, 0.58), moth.mat("pill", "#FFFFFF", 0.9), None, 0.05)
    moth.box("blanket", (1.52, 1.1, 0.14), (-2.1, 0.75, 0.52), moth.mat("blank", "#6B7FD6", 0.9), None, 0.05)
    moth.box("table", (0.5, 0.5, 0.55), (-0.85, 2.0, 0.275), moth.mat("tabl", "#7A5A44", 0.7), None, 0.02)
    moth.box("rug", (1.6, 1.2, 0.02), (0.4, -0.2, 0.01), moth.mat("rug", "#C57A8E", 0.95), None, 0.005)
    if morning:
        B.light("WinLight", "AREA", (1.3, 1.8, 1.6), 260, (1.0, 0.88, 0.65), 1.4, (0, 0, 0.6))
        B.light("Fill", "AREA", (-1, -2.5, 2.2), 110, (1, 0.95, 0.9), 3, (0, 0, 0.6))
    else:
        B.light("WinLight", "AREA", (1.3, 1.8, 1.6), 90, (0.6, 0.7, 1.0), 1.4, (0, 0, 0.6))
        B.light("Fill", "AREA", (-1, -2.5, 2.2), 45, (0.8, 0.85, 1.0), 3, (0, 0, 0.6))


def note_box(pos):
    x, y, z = pos
    wood = moth.mat("nbox", "#9A6B3F", 0.6)
    W, Dd, Hh = 0.5, 0.36, 0.2
    moth.box("nb_bottom", (W, Dd, 0.03), (x, y, z + 0.015), wood, None, 0.01)
    moth.box("nb_front", (W, 0.03, Hh), (x, y - Dd / 2, z + Hh / 2), wood, None, 0.01)
    moth.box("nb_back", (W, 0.03, Hh), (x, y + Dd / 2, z + Hh / 2), wood, None, 0.01)
    moth.box("nb_left", (0.03, Dd, Hh), (x - W / 2, y, z + Hh / 2), wood, None, 0.01)
    moth.box("nb_right", (0.03, Dd, Hh), (x + W / 2, y, z + Hh / 2), wood, None, 0.01)
    piv = moth.empty("nb_lidp", None, (x, y + Dd / 2, z + Hh))
    moth.box("nb_lid", (W + 0.02, Dd + 0.02, 0.035), (0, -Dd / 2, 0.0175), moth.mat("nlid", "#B07A48", 0.6), piv, 0.01)
    return dict(lid=piv)
