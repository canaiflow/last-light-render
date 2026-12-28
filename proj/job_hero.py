import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from specs import col
import bl_common as B
import moth

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
HW, HH = int(os.environ.get("HERO_W", "810")), int(os.environ.get("HERO_H", "1440"))
NAME = os.environ.get("HERO_NAME", "hero")
B.clear()
B.setup_render(HW, HH, samples=int(os.environ.get("SAMPLES", "96")))
B.set_world((0.010, 0.016, 0.045), 1.0)
rnd = random.Random(7)

B.ground(60, B.brick_mat("cobble", "#2A2540", "#352E52", "#15122A", 3.0))

houses = [(-4.2, 6.5, 2.6, 2.4, "#4B3F6B"), (-1.2, 7.5, 2.8, 3.0, "#3E4C78"),
          (2.2, 6.8, 2.6, 2.2, "#5A4470"), (5.2, 7.2, 2.6, 2.8, "#40557E")]
win = moth.mat("win", "#FFD08A", 1.0, "#FFB85A", 3.0)
roofm = moth.mat("roof", "#2B2447", 0.9)
for i, (x, y, w, h, c) in enumerate(houses):
    moth.box(f"house{i}", (w, 2.2, h), (x, y, h / 2), moth.mat(f"hm{i}", c, 0.9), None, 0.04)
    moth.cyl(f"roof{i}", w * 0.80, 0.02, 0.7, (x, y, h + 0.35), roofm, None, (0, 0, math.pi / 4), 4)
    for k in range(3):
        moth.plane(f"win{i}{k}", 0.42, 0.55, (x + (k - 1) * 0.8, y - 1.105, h * 0.5), win)

moth.box("pole", (0.07, 0.07, 2.1), (-1.7, 2.0, 1.05), moth.mat("pole", "#2A2230", 0.6), None, 0.01)
lampm = moth.mat("lamphead", "#FFD08A", 0.3, "#FFC060", 15.0)
moth.sphere("lamphead", 0.12, (-1.7, 2.0, 2.15), lampm, None, 14)
B.light("PostLight", "POINT", (-1.7, 2.0, 2.1), 150, col("#FFC878"), 0.1)

palette = ["#FFC060", "#FF9EB5", "#9EE8C8", "#C7B4FF", "#FFD98A"]
for i in range(15):
    x = -3.6 + 7.2 * i / 14
    z = 2.75 - 0.55 * (1 - (x / 3.6) ** 2)
    moth.sphere(f"bulb{i}", 0.05, (x, 3.2, z), moth.mat(f"bulb{i}", palette[i % 5], 0.3, palette[i % 5], 25.0), None, 10)

camloc = (0, -3.0, 0.65)
for i in range(40):
    a = math.radians(rnd.uniform(-14, 14))
    e = math.radians(rnd.uniform(5, 23))
    d = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
    p = tuple(camloc[k] + 40 * d[k] for k in range(3))
    moth.sphere(f"star{i}", rnd.uniform(0.04, 0.09), p, moth.mat(f"star{i}", "#FFFFFF", 0.3, "#FFF6D8", 60.0), None, 6)
a, e = math.radians(-7), math.radians(20)
mp = tuple(camloc[k] + 38 * (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))[k] for k in range(3))
moth.sphere("moon", 1.5, mp, moth.mat("moon", "#FFF4D0", 0.3, "#FFF4D0", 3.0), None, 16)

pip = moth.build(moth.SPECS["Pip"], pos=(-0.30, 0, 0), yaw=0.40)
noa = moth.build(moth.SPECS["Noa"], pos=(0.30, 0, 0), yaw=-0.40)
moth.pose(pip, arm_lantern=-0.55, arm_free=0.25, wing=0.95, face="happy")
moth.pose(noa, arm_lantern=-0.45, arm_free=0.25, wing=0.95, face="worried")
pip["lamp"].data.energy = 12.0
noa["lamp"].data.energy = 5.0

B.light("Moon", "SUN", (-4, 6, 7), 1.5, (0.55, 0.65, 1.0), 0.05, (0, 0, 0.6))
B.light("Rim", "AREA", (1.6, 2.8, 1.9), 160, (0.55, 0.5, 1.0), 1.6, (0, 0, 0.7))
B.light("FaceKey", "AREA", (-1.2, -2.2, 1.9), 60, (1.0, 0.82, 0.65), 1.5, (0, 0, 0.8))
B.make_camera(camloc, (0, 0, 0.65), lens=40, fstop=2.0, focus=3.0)
B.bloom(0.9, 8)
B.render(out + "/" + NAME + ".png")
print("HERO DONE", flush=True)
