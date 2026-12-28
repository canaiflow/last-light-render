import sys, os, json, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bl_common as B
import anim

args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:])
sid = args["shot"]
out = args["out"]
W, H = int(args.get("w", 360)), int(args.get("h", 640))
spp = int(args.get("spp", 12))
mode = args.get("mode", "seq")
frac = float(args.get("frac", 0.5))
try:
    import shots
    tl = json.load(open("/content/work/timeline.json"))
    t0, t1 = tl["shots"][sid]
    D = t1 - t0
    B.clear()
    B.setup_render(W, H, spp)
    sc = bpy.context.scene
    sc.render.fps = anim.FPS
    anim.LENS_K = getattr(shots, 'WIDEN', {}).get(sid, 1.0)
    opt = shots.SHOTS[sid](D) or {}
    sc.frame_start = 1
    sc.frame_end = anim.fr(D)
    B.bloom(0.9, 8, ghost=bool(opt.get("ghost")))
    os.makedirs(out, exist_ok=True)
    if mode == "still":
        f = anim.fr(D * frac)
        sc.frame_set(f)
        B.render(f"{out}/{sid}.png")
    else:
        sc.render.filepath = out + "/f_"
        sc.render.use_overwrite = False
        sc.render.use_placeholder = False
        bpy.ops.render.render(animation=True)
    print("SHOT DONE", sid, round(D, 2), flush=True)
except Exception:
    traceback.print_exc()
    print("SHOT FAIL", sid, flush=True)
    sys.exit(3)
