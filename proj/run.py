import os, sys, re, time, subprocess, urllib.request, traceback

P = "/content/proj"
OUT = "/content/out"
BL = "/content/blender"
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
STAGES = os.environ.get("STAGES", "assets,turn,hero,sheets").split(",")


def log(*a):
    print("[%6.1fs]" % (time.time() - T0), *a, flush=True)


def sh(cmd, show=1200):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    s = (r.stdout or "") + (r.stderr or "")
    if show:
        print(s[-show:], flush=True)
    return r.returncode, s


KEEP = re.compile(r"RENDERED|rror|Traceback|File \"|DONE|^Time: ", re.I)


def blender(script, *args, env=""):
    log("blender", script, *args, env)
    t = time.time()
    rc, s = sh(f"{env} {BL}/blender -b --factory-startup -noaudio -P {P}/{script} -- {' '.join(args)}", show=0)
    lines = s.splitlines()
    dev = [l for l in lines if "RENDER DEVICE" in l][:1]
    keep = [l for l in lines if KEEP.search(l)]
    ok = rc == 0 and any("DONE" in l for l in lines)
    print("\n".join(dev + (keep[-8:] if ok else keep[-25:] + ["--- tail ---"] + lines[-14:])), flush=True)
    log("  rc=%s ok=%s %.1fs" % (rc, ok, time.time() - t))
    return ok


def ensure_blender():
    if os.path.exists(BL + "/blender"):
        log("blender present")
        return True
    log("installing libs")
    sh("apt-get -qq update >/dev/null 2>&1; DEBIAN_FRONTEND=noninteractive apt-get -qq install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libgl1 libegl1 libglu1-mesa xz-utils >/dev/null 2>&1; echo libs done", 200)
    html = urllib.request.urlopen("https://download.blender.org/release/Blender4.5/", timeout=60).read().decode()
    vers = sorted(set(re.findall(r"blender-(4\.5\.\d+)-linux-x64\.tar\.xz", html)), key=lambda v: tuple(map(int, v.split("."))))
    v = vers[-1]
    log("blender version", v, "downloading")
    sh(f"cd /content && wget -q https://download.blender.org/release/Blender4.5/blender-{v}-linux-x64.tar.xz -O blender.tar.xz && mkdir -p blender && tar -xf blender.tar.xz -C blender --strip-components=1 && rm -f blender.tar.xz && echo extracted", 300)
    rc, s = sh(BL + "/blender --version 2>&1 | head -3", 600)
    return rc == 0


def font(sz):
    from PIL import ImageFont
    try:
        return ImageFont.load_default(size=sz)
    except Exception:
        return ImageFont.load_default()


def make_sheets():
    from PIL import Image, ImageDraw
    sys.path.insert(0, P)
    import specs
    deliver = OUT + "/deliver"
    os.makedirs(deliver, exist_ok=True)
    fb, fs = font(40), font(28)
    for name in ("Pip", "Noa"):
        try:
            tiles = [Image.open(f"{OUT}/{name}_{a:03d}.png").convert("RGB") for a in range(0, 360, 45)]
        except Exception as e:
            log("no tiles for", name, e)
            continue
        tw, th = tiles[0].size
        pad, head, fh = 14, 80, 330
        W = 4 * tw + 5 * pad
        H = head + 2 * th + 3 * pad + fh
        S = Image.new("RGB", (W, H), (30, 26, 44))
        d = ImageDraw.Draw(S)
        d.text((pad + 6, 18), f"{name}: Turntable, 8 Ansichten", font=fb, fill=(255, 236, 200))
        for i, t in enumerate(tiles):
            x = pad + (i % 4) * (tw + pad)
            y = head + pad + (i // 4) * (th + pad)
            S.paste(t, (x, y))
            d.text((x + 10, y + 8), f"{i * 45} Grad", font=fs, fill=(40, 30, 70))
        sp = specs.SPECS[name]
        skin = tuple(int(sp["skin"].lstrip("#")[k:k + 2], 16) for k in (0, 2, 4))
        y0 = head + 2 * th + 3 * pad
        ew = (W - 7 * pad) // 6
        for i, ex in enumerate(specs.EXPRS):
            f = Image.open(f"/content/assets/{name}_face_{ex}.png").convert("RGBA")
            bg = Image.new("RGBA", f.size, skin + (255,))
            bg.alpha_composite(f)
            bg = bg.convert("RGB").resize((ew, int(ew * 0.75)))
            x = pad + i * (ew + pad)
            S.paste(bg, (x, y0))
            d.text((x + 6, y0 + bg.size[1] + 6), ex, font=fs, fill=(255, 236, 200))
        S.save(f"{deliver}/{name}_turntable.jpg", quality=88)
        log("sheet", name, S.size)
    hp = OUT + "/hero.png"
    if os.path.exists(hp):
        Image.open(hp).convert("RGB").save(f"{deliver}/hero_night.jpg", quality=90)
        log("hero ok")


try:
    log("start; stages", STAGES)
    sh("nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv,noheader", 200)
    if not ensure_blender():
        log("FAIL: blender not usable")
    if "assets" in STAGES:
        rc, s = sh(f"cd {P} && python3 assets.py 2>&1", 600)
    if "turn" in STAGES:
        for nm in ("Pip", "Noa"):
            blender("job_turn.py", nm, OUT)
    if "hero" in STAGES:
        blender("job_hero.py", OUT)
        blender("job_hero.py", OUT, env="HERO_W=1080 HERO_H=1920 SAMPLES=32 HERO_NAME=hero_test")
    if "sheets" in STAGES:
        make_sheets()
except Exception:
    traceback.print_exc()
finally:
    sh(f"ls -la {OUT}/deliver 2>&1 | tail -8", 600)
    log("=== DONE ===")
