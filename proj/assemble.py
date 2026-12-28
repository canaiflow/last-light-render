import os, sys, json, subprocess, math, shutil
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
args = dict(a.split("=", 1) for a in sys.argv[1:])
SRC = args["dir"]
OUTF = args["out"]
W, H = int(args["w"]), int(args["h"])
CRF = int(args.get("crf", 20))
WK = "/content/work"
tl = json.load(open(WK + "/timeline.json"))
FIN, FOUT = 15, 30
order = [f"S{i:02d}" for i in range(1, 25)]


def font(sz):
    p = WK + "/LilitaOne.ttf"
    try:
        return ImageFont.truetype(p, sz)
    except Exception:
        return ImageFont.load_default(size=sz)


POP_MAX = 1.02  # largest overshoot of pop_scale below (0.8 + 0.2 * 1.0998)
_CXC = int(W * 0.458)  # same centre as CX further down
# widest word image that still stays inside the safe zone x 90-900 (of 1080) at the largest pop scale
CAP_W = int(2 * min(_CXC - 90 * W / 1080.0, 900 * W / 1080.0 - _CXC) / POP_MAX)


def word_img(txt, yellow, size):
    f = font(size)
    sw = max(2, int(size * 0.10))
    tmp = Image.new("RGBA", (10, 10))
    d = ImageDraw.Draw(tmp)
    bb = d.textbbox((0, 0), txt, font=f, stroke_width=sw)
    w, h = bb[2] - bb[0] + 2 * sw + 8, bb[3] - bb[1] + 2 * sw + 8
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fill = (255, 226, 77, 255) if yellow else (255, 255, 255, 255)
    d.text((w / 2 - (bb[0] + bb[2]) / 2, h / 2 - (bb[1] + bb[3]) / 2), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    if w > CAP_W:  # long words: shrink to the cap (keep aspect) so they stay in the safe zone
        im = im.resize((CAP_W, max(1, int(round(h * CAP_W / float(w))))), Image.LANCZOS)
    return im


size = int(H * 0.062)
WI = []
for wd in tl["words"]:
    WI.append(word_img(wd["w"], wd["y"], size))
part2 = word_img("PART 2?", True, int(H * 0.11))
CX, CY = int(W * 0.458), int(H * 0.672)
s24 = tl["shots"]["S24"][0]


def pop_scale(dt):
    if dt >= 0.12:
        return 1.0
    u = max(0.0, dt / 0.12)
    return 0.8 + 0.2 * (1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2)


def paste(img, ov, cx, cy, sc):
    if sc != 1.0:
        ov = ov.resize((max(1, int(ov.width * sc)), max(1, int(ov.height * sc))), Image.LANCZOS)
    img.alpha_composite(ov, (int(cx - ov.width / 2), int(cy - ov.height / 2)))


def overlay(img, t):
    for i, wd in enumerate(tl["words"]):
        if wd["s"] <= t < wd["e"]:
            paste(img, WI[i], CX, CY, pop_scale(t - wd["s"]))
            break
    if t >= s24 + 0.9:
        paste(img, part2, int(W * 0.458), int(H * 0.42), pop_scale(t - s24 - 0.9))
    return img


# collect frames (15 fps)
frames = []
for s in order:
    t0, t1 = tl["shots"][s]
    nf = int(round((t1 - t0) * FIN))
    last = None
    for i in range(1, nf + 1):
        p = f"{SRC}/{s}/f_{i:04d}.png"
        if os.path.exists(p):
            last = p
        frames.append(last)
print("frames15", len(frames), "missing", sum(1 for f in frames if f is None), flush=True)

tmpv = OUTF + ".noaudio.mp4"
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FOUT), "-i", "-",
       "-c:v", "libx264", "-preset", "medium", "-crf", str(CRF), "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmpv]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
cache = {}
black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
for k in range(len(frames) * 2):
    fp = frames[k // 2]
    if fp not in cache:
        cache.clear()
        cache[fp] = Image.open(fp).convert("RGBA") if fp else black
        if cache[fp].size != (W, H):
            cache[fp] = cache[fp].resize((W, H), Image.LANCZOS)
    im = overlay(cache[fp].copy(), k / FOUT)
    p.stdin.write(im.convert("RGB").tobytes())
p.stdin.close()
p.wait()
print("video encoded rc", p.returncode, flush=True)


def loudnorm(inp, outp):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", inp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rfind("{"):])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", inp, "-af", af, "-ar", "44100", outp])
    r2 = subprocess.run(["ffmpeg", "-hide_banner", "-i", outp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    j2 = json.loads(r2.stderr[r2.stderr.rfind("{"):])
    print("LOUDNESS in %.1f LUFS -> out %.1f LUFS, true peak %.1f dBTP" % (float(j["input_i"]), float(j2["input_i"]), float(j2["input_tp"])), flush=True)


loudnorm(WK + "/mix.wav", WK + "/master.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmpv, "-i", WK + "/master.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUTF])
os.remove(tmpv)
print("ASSEMBLE DONE", OUTF, round(os.path.getsize(OUTF) / 1e6, 1), "MB", flush=True)
