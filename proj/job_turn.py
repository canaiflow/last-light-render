import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bl_common as B
import moth

args = sys.argv[sys.argv.index("--") + 1:]
name, out = args[0], args[1]
os.makedirs(out, exist_ok=True)
B.clear()
B.setup_render(540, 720, samples=int(os.environ.get("SAMPLES", "40")))
B.studio((0, 0, 0.62))
ch = moth.build(moth.SPECS[name])
moth.pose(ch, arm_lantern=-0.5, arm_free=0.12, wing=0.55, face="neutral")
B.make_camera((0, -2.9, 0.64), (0, 0, 0.64), lens=50)
for i in range(8):
    ch["root"].rotation_euler[2] = math.radians(i * 45)
    B.render(f"{out}/{name}_{i * 45:03d}.png")
print("TURN DONE", name, flush=True)
