import json, shlex
r = json.load(open("job/request.json"))
d = {"ID": r["id"], "TASK": r["task"], "AUDIO_TAG": r.get("audio_tag", ""),
     "RW": r.get("rw", 1080), "RH": r.get("rh", 1920), "SPP": r.get("spp", 24),
     "BENCH": 1 if r.get("bench") else 0}
for k, v in d.items():
    print("export %s=%s" % (k, shlex.quote(str(v))))
