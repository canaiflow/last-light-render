import json, os, re, math
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt
import script as SC

W = "/content/work"
SR = 44100
rng = np.random.default_rng(7)
tts = json.load(open(f"{W}/tts.json")) if os.path.exists(f"{W}/tts.json") else {}


def est(text):
    return max(0.7, len(text.split()) / 2.3)


# ---------------- timeline
t = 0.0
shots, lines = {}, []
for it in SC.SEQ:
    pre, post = it.get("pre", 0.0), it.get("post", 0.2)
    s0 = t
    start = t + pre
    d = it["gap"] if "gap" in it else (tts.get(it["id"], {}).get("dur") or est(it["text"]))
    end = start + d
    t = end + post
    sh = shots.setdefault(it["shot"], [s0, t])
    sh[1] = t
    lines.append(dict(id=it["id"], shot=it["shot"], start=start, end=end, text=it.get("text", ""), gap=("gap" in it),
                      gain=it.get("gain", 0.0), voice=it.get("voice")))
total = t


def clean(w):
    return re.sub(r"[^A-Za-z0-9\-?!']", "", w)


words = []
for L in lines:
    if L["gap"]:
        continue
    sw = L["text"].split()
    tw = tts.get(L["id"], {}).get("words") or []
    if tw and len(tw) == len(sw):
        times = [(L["start"] + x["s"], L["start"] + x["e"]) for x in tw]
    else:
        lens = [max(2, len(w)) for w in sw]
        tot, acc, times = sum(lens), 0, []
        dur = L["end"] - L["start"]
        for ln in lens:
            times.append((L["start"] + dur * acc / tot, L["start"] + dur * (acc + ln) / tot))
            acc += ln
    for i, (w, (a, b)) in enumerate(zip(sw, times)):
        nxt = times[i + 1][0] if i + 1 < len(times) else L["end"] + 0.12
        words.append(dict(w=clean(w).upper(), s=a, e=max(b, nxt), y=(re.sub(r"[^a-z0-9\-]", "", w.lower()) in SC.YEL), line=L["id"]))

json.dump(dict(shots=shots, lines=lines, words=words, total=total), open(f"{W}/timeline.json", "w"))
print("TIMELINE total=%.1fs" % total, " ".join(f"{k}:{v[1] - v[0]:.1f}" for k, v in shots.items()), flush=True)

n = int((total + 1.0) * SR)


def place(buf, sig, tt, g=1.0):
    i = int(tt * SR)
    if i < 0 or i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * g


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)


def tv(d):
    return np.arange(int(d * SR)) / SR


# ---------------- voice
voice = np.zeros(n, np.float32)
for L in lines:
    if L["gap"]:
        continue
    p = f"{W}/vo_{L['id']}.wav"
    if not os.path.exists(p):
        continue
    sr, x = wavfile.read(p)
    x = x.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(1)
    x = resample_poly(x, SR, sr)
    x = x / (np.abs(x).max() + 1e-6) * 0.7 * 10 ** (L["gain"] / 20)
    place(voice, x.astype(np.float32), L["start"])
print("voice peak", float(np.abs(voice).max()), flush=True)


# ---------------- music
def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


_nc = {}


def note(m, dur=1.6):
    k = (m, dur)
    if k not in _nc:
        tt = tv(dur)
        f = mtof(m)
        s = (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3.0) + 0.45 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 5.0)
             + 0.22 * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt * 8.0) + 0.1 * np.sin(2 * np.pi * 5.4 * f * tt) * np.exp(-tt * 14.0))
        _nc[k] = (s * (1 - np.exp(-tt * 800))).astype(np.float32)
    return _nc[k]


MAJ = [[60, 64, 67, 72, 67, 64, 67, 64], [57, 60, 64, 69, 64, 60, 64, 60], [53, 57, 60, 65, 60, 57, 60, 57], [55, 59, 62, 67, 62, 59, 62, 59]]
MIN = [[57, 60, 64, 69, 64, 60, 64, 60], [53, 57, 60, 65, 60, 57, 60, 57], [50, 53, 57, 62, 57, 53, 57, 53], [52, 56, 59, 64, 59, 56, 59, 56]]
MEL = [[(0, 79), (1.5, 76), (2.5, 74)], [(0, 72), (1.5, 76), (3, 79)], [(0, 77), (1.5, 74), (2.5, 72)], [(0, 74), (2, 71), (3, 74)]]
beat = 60.0 / 80
bar = 4 * beat


def arp(prog, melody=True, sparse=False):
    buf = np.zeros(n, np.float32)
    for b in range(int(total / bar) + 2):
        pat = prog[b % 4]
        for k, m in enumerate(pat):
            if sparse and k % 2:
                continue
            place(buf, note(m + (12 if k % 4 == 2 else 0)), b * bar + k * beat / 2, 0.5 + 0.2 * (k % 4 == 0))
        if melody:
            for bt, m in MEL[b % 4]:
                place(buf, note(m, 2.2), b * bar + bt * beat, 0.5)
    return buf


MUS = {"S01": "sparse", "S02": "sparse", "S03": "major", "S04": "minor", "S05": "minor", "S06": "major", "S07": "major", "S08": "major",
       "S09": "drone", "S10": "drone", "S11": "drone", "S12": "soft", "S13": "soft", "S14": "major", "S15": "minor", "S16": "minor",
       "S17": "minor", "S18": "off", "S19": "swell", "S20": "major", "S21": "major", "S22": "off", "S23": "off", "S24": "drone"}
GAIN = {"sparse": 0.55, "major": 1.0, "minor": 0.8, "drone": 1.0, "soft": 0.6, "swell": 1.0}
tracks = {"major": arp(MAJ), "sparse": arp(MAJ, True, True), "minor": arp(MIN, False), "soft": arp(MAJ, False, True)}
tt = tv(total + 1.0)
drone = ((np.sin(2 * np.pi * 55 * tt) + 0.6 * np.sin(2 * np.pi * 82.4 * tt) + 0.3 * np.sin(2 * np.pi * 110 * tt)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.15 * tt))).astype(np.float32)[:n] * 0.35
pad = ((np.sin(2 * np.pi * 261.6 * tt) + np.sin(2 * np.pi * 329.6 * tt) + np.sin(2 * np.pi * 392.0 * tt) + 0.5 * np.sin(2 * np.pi * 523.2 * tt))
       * (0.8 + 0.2 * np.sin(2 * np.pi * 5.0 * tt))).astype(np.float32)[:n] * 0.18
tracks["drone"], tracks["swell"] = drone, pad
sm = int(0.25 * SR)
music = np.zeros(n, np.float32)
for tr, buf in tracks.items():
    env = np.zeros(n, np.float32)
    for sid, mode in MUS.items():
        if mode == tr or (tr == "soft" and mode == "soft"):
            a, b = shots[sid]
            env[int(a * SR):int(b * SR)] = GAIN[mode]
    if tr == "swell":
        a, b = shots["S19"]
        ia, ib = int(a * SR), int(b * SR)
        env[ia:ib] *= np.linspace(0.05, 1.0, ib - ia) ** 1.5
    env = np.convolve(env, np.ones(sm) / sm, "same")
    music += buf * env
music += (rng.normal(size=n) * 0.0025).astype(np.float32)
music = lp(music, 4200).astype(np.float32)
music = music / (np.abs(music).max() + 1e-6) * 0.5
# ducking
venv = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
duck = 1 - 0.55 * np.clip(venv / 0.07, 0, 1)
duck = np.convolve(duck, np.ones(int(0.2 * SR)) / int(0.2 * SR), "same")
music *= duck.astype(np.float32)


# ---------------- sfx
def pop():
    t_ = tv(0.14)
    f = 900 * np.exp(-t_ * 25) + 200
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ * 30)


def sparkle():
    out = np.zeros(int(0.9 * SR))
    for k in range(5):
        f = rng.choice([1568, 1976, 2349, 2637, 3136])
        st = int(rng.uniform(0, 0.3) * SR)
        t_ = tv(0.5)
        s = np.sin(2 * np.pi * f * t_) * np.exp(-t_ * 7) * 0.4
        out[st:st + len(s)] += s[:len(out) - st]
    return out


def bonk():
    t_ = tv(0.28)
    f = 180 * np.exp(-t_ * 12) + 70
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ * 14) + 0.2 * lp(rng.normal(size=len(t_)), 600) * np.exp(-t_ * 30)


def whoosh(d=0.6):
    t_ = tv(d)
    return bp(rng.normal(size=len(t_)), 300, 4000) * np.sin(np.pi * t_ / d) ** 2 * 0.8


def rustle(d=0.8):
    m = int(d * 30)
    env = np.interp(np.arange(int(d * SR)), np.linspace(0, d * SR, m), rng.random(m)) ** 2
    return bp(rng.normal(size=int(d * SR)), 1500, 6000) * env * 0.6


def thump():
    t_ = tv(0.3)
    return np.sin(2 * np.pi * 55 * t_) * np.exp(-t_ * 18)


def heartbeat():
    out = np.zeros(int(0.6 * SR))
    th = thump()
    out[:len(th)] += th
    out[int(0.2 * SR):int(0.2 * SR) + len(th)] += th * 0.7
    return out


def tick():
    t_ = tv(0.1)
    return lp(rng.normal(size=len(t_)), 3000) * np.exp(-t_ * 200) + np.sin(2 * np.pi * 1200 * t_) * np.exp(-t_ * 90) * 0.5


def clink():
    t_ = tv(0.8)
    return (np.sin(2 * np.pi * 2200 * t_) + 0.6 * np.sin(2 * np.pi * 3300 * t_)) * np.exp(-t_ * 9) * 0.5


def flame_out():
    t_ = tv(0.6)
    return lp(rng.normal(size=len(t_)), 2200) * np.exp(-t_ * 7) * 0.7


def flick():
    t_ = tv(0.4)
    x = np.zeros(len(t_))
    idx = rng.integers(0, len(t_), 14)
    x[idx] = rng.normal(size=14)
    return lp(x, 3500) * 3.0


def wind(d):
    x = lp(rng.normal(size=int(d * SR)), 500)
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tv(d))) * 0.9


def step():
    t_ = tv(0.1)
    return lp(rng.normal(size=len(t_)), 700) * np.exp(-t_ * 40) + np.sin(2 * np.pi * 90 * t_) * np.exp(-t_ * 30) * 0.6


def creak():
    t_ = tv(0.9)
    f = 120 + 60 * np.sin(2 * np.pi * 3 * t_)
    return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 900) * np.exp(-t_ * 2.5) * 0.5


def page():
    t_ = tv(0.12)
    return bp(rng.normal(size=len(t_)), 2000, 6000) * np.exp(-t_ * 30) * np.minimum(1, t_ * 400)


def stinger():
    t_ = tv(1.8)
    return (np.sin(2 * np.pi * 55 * t_) + 0.6 * np.sin(2 * np.pi * 82.4 * t_)) * np.exp(-t_ * 2.0) * 0.6


def boom():
    t_ = tv(1.2)
    return np.sin(2 * np.pi * 70 * t_) * np.exp(-t_ * 3) + lp(rng.normal(size=len(t_)), 1500) * np.exp(-t_ * 6) * 0.5


def bird():
    out = np.zeros(int(0.7 * SR))
    for k in range(3):
        t_ = tv(0.09)
        f = np.linspace(3000, 4500, len(t_))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t_ / 0.09)
        st = int((0.0 + 0.15 * k) * SR)
        out[st:st + len(s)] += s * 0.4
    return out


sfx = np.zeros(n, np.float32)


def Dsh(s):
    return shots[s][1] - shots[s][0]


def E(sh, off, sig, g=0.4):
    place(sfx, np.asarray(sig, np.float32), shots[sh][0] + off, g)


E("S01", 0, wind(Dsh("S01")), 0.25)
for k in range(4):
    E("S01", 0.3 + 0.7 * k, flick(), 0.25)
E("S02", 0, wind(Dsh("S02")), 0.2)
E("S02", Dsh("S02") * 0.55, flame_out(), 0.5)
E("S02", Dsh("S02") * 0.85, pop(), 0.35)
E("S03", 0.3, sparkle(), 0.4)
for k in range(int(Dsh("S04") * 3.6)):
    E("S04", k / 3.6, step(), 0.22)
for k in range(3):
    E("S04", 0.8 + 0.7 * k, flick(), 0.25)
E("S05", 0.8, pop(), 0.45)
E("S05", 1.8, pop(), 0.3)
for k in range(int(Dsh("S06") * 3.8)):
    E("S06", k / 3.8, step(), 0.22)
E("S07", 0.2, rustle(0.6), 0.4)
E("S07", Dsh("S07") / 3 + 1.1, pop(), 0.45)
E("S07", Dsh("S07") / 3 + 1.15, sparkle(), 0.4)
E("S07", Dsh("S07") * 2 / 3 + 0.4, sparkle(), 0.4)
for k in range(5):
    E("S08", 0.8 + 0.6 * k, sparkle(), 0.35)
E("S09", 1.0, rustle(0.7), 0.5)
for k in range(int(Dsh("S10"))):
    E("S10", 0.1 + k, tick(), 0.5)
E("S11", 0.1, stinger(), 0.5)
for k in range(int(Dsh("S11") / 0.8)):
    E("S11", 0.5 + 0.8 * k, heartbeat(), 0.6)
E("S11", 1.3, pop(), 0.5)
E("S12", 0.3, creak(), 0.5)
for k in range(8):
    E("S12", 1.0 + 0.2 * k, sparkle(), 0.3)
E("S12", 1.0, rustle(1.8), 0.3)
for k in range(14):
    E("S13", k * Dsh("S13") / 14, page(), 0.5)
E("S14", 1.4, bonk(), 0.5)
E("S14", Dsh("S14") / 3 + 1.4, pop(), 0.4)
for k in range(3):
    E("S14", Dsh("S14") * 2 / 3 + 0.6 + 0.4 * k, pop(), 0.3)
E("S15", 0.9, flame_out(), 0.5)
E("S15", 1.6, whoosh(1.2), 0.3)
E("S16", 1.0, whoosh(0.5), 0.15)
tf17 = Dsh("S17") - 0.9
E("S17", 0.4, whoosh(0.35), 0.35)
E("S17", tf17 - 0.1, clink(), 0.6)
E("S17", tf17, boom(), 0.8)
for k in range(18):
    E("S19", 0.3 + 0.2 * k, sparkle(), 0.25)
E("S19", 0.3, whoosh(1.2), 0.3)
E("S20", Dsh("S20") * 0.55, bonk(), 0.7)
E("S20", Dsh("S20") * 0.55 + 0.05, pop(), 0.4)
for k in range(5):
    E("S21", 0.3 + 0.55 * k, sparkle(), 0.25)
for k in range(3):
    E("S22", 0.1 + 0.6 * k, bird(), 0.25)
E("S23", 0.5, pop(), 0.4)
E("S23", 0.55, sparkle(), 0.35)
E("S24", 0.2, wind(Dsh("S24")), 0.15)
for k in range(5):
    E("S24", 0.3 + 0.3 * k, flick(), 0.25)
E("S24", 1.0, stinger(), 0.45)

mix = voice * 1.0 + music * 0.55 + sfx * 0.9
mix = mix / max(1.0, np.abs(mix).max() / 0.95)
st = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
wavfile.write(f"{W}/mix.wav", SR, st)
print("AUDIO DONE", round(len(mix) / SR, 1), "s", flush=True)
