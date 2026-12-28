import json, os, numpy as np, soundfile as sf

W = "/content/work"
lines = json.load(open(W + "/lines.json"))
from kokoro import KPipeline

pipes = {}
out = {}


def merge_words(tokens, off):
    words, cur = [], None
    for tk in tokens:
        txt = tk.text
        ws = getattr(tk, "whitespace", " ")
        if not any(c.isalnum() for c in txt):
            if cur is not None:
                cur["ws"] = ws
            continue
        s, e = getattr(tk, "start_ts", None), getattr(tk, "end_ts", None)
        if s is None or e is None:
            continue
        if cur is not None and cur["ws"] == "":
            cur["w"] += txt
            cur["e"] = off + float(e)
            cur["ws"] = ws
        else:
            if cur is not None:
                words.append(cur)
            cur = dict(w=txt, s=off + float(s), e=off + float(e), ws=ws)
    if cur is not None:
        words.append(cur)
    return [dict(w=x["w"], s=x["s"], e=x["e"]) for x in words]


for L in lines:
    lc = L["voice"][0]
    if lc not in pipes:
        pipes[lc] = KPipeline(lang_code=lc)
    parts, words, off = [], [], 0.0
    for res in pipes[lc](L["text"], voice=L["voice"], speed=L.get("speed", 1.0)):
        a = res.audio
        a = a.detach().cpu().numpy() if hasattr(a, "detach") else np.asarray(a)
        a = a.astype("float32").reshape(-1)
        words += merge_words(getattr(res, "tokens", None) or [], off)
        off += len(a) / 24000.0
        parts.append(a)
    audio = np.concatenate(parts) if parts else np.zeros(2400, "float32")
    sf.write(f"{W}/vo_{L['id']}.wav", audio, 24000)
    out[L["id"]] = {"dur": len(audio) / 24000.0, "words": words}
    print("TTS", L["id"], round(out[L["id"]]["dur"], 2), len(words), flush=True)
json.dump(out, open(W + "/tts.json", "w"))
print("TTS DONE", flush=True)
