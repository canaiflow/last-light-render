import json, os, subprocess
r = json.load(open("job/request.json"))
ids = r.get("shots") or ["S%02d" % i for i in range(1, 25)]
with open(os.environ["GITHUB_OUTPUT"], "a") as f:
    f.write("id=%s\n" % r["id"])
    f.write("task=%s\n" % r["task"])
    f.write("shots=%s\n" % json.dumps(ids))
tag = "r-" + r["id"]
subprocess.run(["gh", "release", "create", tag, "--title", tag, "--notes", "render " + r["task"], "-R", os.environ["GITHUB_REPOSITORY"]], check=False)
