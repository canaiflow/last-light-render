import os, sys, re, time, json, subprocess, traceback

P = "/content/proj"
OUT = "/content/out"
BL = "/content/blender"
WK = "/content/work"
VENV = "/content/k312"
for d in (OUT, WK, OUT + "/deliver", "/content/assets"):
    os.makedirs(d, exist_ok=True)
T0 = time.time()
STAGES = os.environ.get("STAGES", "assets,tts,audio,stills").split(",")
ONLY = [s for s in os.environ.get("ONLY", "").split(",") if s]


def log(*a):
    print("[%6.1fs]" % (time.time() - T0), *a, flush=True)


def sh(cmd, show=800):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    s = (r.stdout or "") + (r.stderr or "")
    if show:
        print(s[-show:], flush=True)
    return r.returncode, s


def blender(script, *args):
    rc, s = sh(f"{BL}/blender -b --factory-startup -noaudio -P {P}/{script} -- {' '.join(args)}", show=0)
    lines = s.splitlines()
    ok = rc == 0 and any(("SHOT DONE" in l) or ("DONE" in l) for l in lines)
    if not ok:
        keep = [l for l in lines if re.search(r"Traceback|File \"/content/proj|Error|SHOT FAIL", l)]
        print("\n".join(keep[-12:] + ["--- tail ---"] + lines[-6:]), flush=True)
    return ok


def shot_ids():
    ids = [f"S{i:02d}" for i in range(1, 25)]
    return [s for s in ids if (not ONLY or s in ONLY)]


def stage_setup():
    import urllib.request
    if os.path.exists(BL + "/blender"):
        log("blender present")
        return
    log("installing blender libs")
    sh("apt-get -qq update >/dev/null 2>&1; DEBIAN_FRONTEND=noninteractive apt-get -qq install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libgl1 libegl1 libglu1-mesa xz-utils >/dev/null 2>&1; echo libs done", 200)
    html = urllib.request.urlopen("https://download.blender.org/release/Blender4.5/", timeout=60).read().decode()
    vers = sorted(set(re.findall(r"blender-(4\.5\.\d+)-linux-x64\.tar\.xz", html)), key=lambda v: tuple(map(int, v.split("."))))
    v = vers[-1]
    log("blender", v)
    sh(f"cd /content && wget -q https://download.blender.org/release/Blender4.5/blender-{v}-linux-x64.tar.xz -O blender.tar.xz && mkdir -p blender && tar -xf blender.tar.xz -C blender --strip-components=1 && rm -f blender.tar.xz && echo extracted", 300)
    sh(BL + "/blender --version 2>&1 | head -2", 300)


def stage_assets():
    for k in range(3):
        sh("python3 %s/assets.py" % P, 300)
        sh("python3 %s/assets2.py" % P, 300)
        ok = all(os.path.exists(WK + "/" + f) and os.path.getsize(WK + "/" + f) > 20000 for f in ("PatrickHand.ttf", "LilitaOne.ttf"))
        log("fonts ok" if ok else "fonts MISSING, retry")
        if ok:
            break
        time.sleep(10)


def stage_tts():
    sys.path.insert(0, P)
    import script as SC
    lines = [dict(id=x["id"], voice=x["voice"], text=x["text"], speed=x["speed"]) for x in SC.SEQ if "text" in x]
    json.dump(lines, open(WK + "/lines.json", "w"))
    if not os.path.exists(VENV + "/bin/python"):
        log("kokoro env: create")
        sh("pip install -q uv 2>&1 | tail -1; uv venv %s --python 3.12 --seed 2>&1 | tail -2" % VENV, 600)
        sh("uv pip install --python %s/bin/python torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu 2>&1 | tail -2" % VENV, 600)
        sh("uv pip install --python %s/bin/python kokoro soundfile numpy 2>&1 | tail -3" % VENV, 800)
        sh("apt-get -qq install -y espeak-ng libsndfile1 >/dev/null 2>&1; echo apt ok", 100)
    tchk = "%s/bin/python -c \"import torch,sys; sys.exit(0 if hasattr(torch.jit,'script') else 1)\"" % VENV
    if sh(tchk, 0)[0] != 0:
        sh("uv pip install --python %s/bin/python torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu 2>&1 | tail -2" % VENV, 400)
    chk = "%s/bin/python -c \"import spacy,sys; sys.exit(0 if spacy.util.is_package('en_core_web_sm') else 1)\"" % VENV
    if sh(chk, 0)[0] != 0:
        for url in ("https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl",
                    "https://huggingface.co/spacy/en_core_web_sm/resolve/main/en_core_web_sm-any-py3-none-any.whl"):
            sh("uv pip install --python %s/bin/python en_core_web_sm@%s 2>&1 | tail -2" % (VENV, url), 400)
            if sh(chk, 0)[0] == 0:
                break
    log("tts run")
    rc, s = sh("cd %s && HF_HUB_DISABLE_TELEMETRY=1 %s/bin/python %s/tts.py 2>&1 | grep -v Warning | tail -40" % (WK, VENV, P), 3000)
    if not os.path.exists(WK + "/tts.json"):
        log("TTS FAILED - timeline will use estimates")


def stage_audio():
    rc, s = sh("cd %s && python3 %s/audio.py 2>&1 | tail -15" % (P, P), 2500)


def render_all(tag, w, h, spp, mode):
    t = time.time()
    fails = []
    for sid in shot_ids():
        t1 = time.time()
        extra = "frac=0.55" if mode == "still" else ""
        out = f"{OUT}/{tag}" if mode == "still" else f"{OUT}/{tag}/{sid}"
        ok = blender("job_shot.py", f"shot={sid}", f"out={out}", f"w={w}", f"h={h}", f"spp={spp}", f"mode={mode}", extra)
        log(f"{sid} {'ok' if ok else 'FAIL'} {time.time() - t1:.1f}s")
        if not ok:
            fails.append(sid)
    log(f"render {tag} done in {time.time() - t:.0f}s fails={fails}")
    return fails


def contact_sheet():
    from PIL import Image, ImageDraw, ImageFont
    tl = json.load(open(WK + "/timeline.json"))
    ids = [f"S{i:02d}" for i in range(1, 25)]
    tw, th = 270, 480
    cols, rows = 8, 3
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), (20, 18, 30))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.load_default(size=18)
    for i, sid in enumerate(ids):
        x, y = (i % cols) * tw, (i // cols) * (th + 26)
        p = f"{OUT}/stills/{sid}.png"
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB").resize((tw, th)), (x, y + 26))
        t0, t1 = tl["shots"][sid]
        d.text((x + 6, y + 3), f"{sid}  {t0:.1f}-{t1:.1f}s", font=f, fill=(255, 240, 200))
    sheet.save(OUT + "/deliver/animatic_stills.jpg", quality=88)
    log("contact sheet saved")


def stage_stills():
    render_all("stills", 270, 480, 10, "still")
    contact_sheet()


def stage_animatic():
    render_all("anim", 360, 640, 8, "seq")


def stage_asm_animatic():
    rc, s = sh(f"python3 {P}/assemble.py dir={OUT}/anim out={OUT}/deliver/animatic.mp4 w=360 h=640 crf=24 2>&1 | tail -8", 1500)


def stage_final():
    render_all("final", int(os.environ.get("RW", "1080")), int(os.environ.get("RH", "1920")), int(os.environ.get("SPP", "32")), "seq")


def stage_asm_final():
    rc, s = sh(f"python3 {P}/assemble.py dir={OUT}/final out={OUT}/deliver/the_last_light.mp4 w=1080 h=1920 crf=18 2>&1 | tail -8", 1500)


FN = dict(setup=stage_setup, assets=stage_assets, tts=stage_tts, audio=stage_audio, stills=stage_stills, animatic=stage_animatic,
          asm_animatic=stage_asm_animatic, final=stage_final, asm_final=stage_asm_final)
rc, s = sh(f"ls {BL}/blender >/dev/null 2>&1 && echo blender ok; which ffmpeg || (apt-get -qq install -y ffmpeg >/dev/null 2>&1; echo ffmpeg installed)", 200)
for st in STAGES:
    log("== stage", st)
    try:
        FN[st]()
    except Exception:
        traceback.print_exc()
log("stages", STAGES)
print("=== DONE ===", flush=True)
