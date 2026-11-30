"""Pick projects, compute card previews (output before the first input), write projects.json + code/pXX.py."""
import json, subprocess, sys, ast
from collections import Counter
from pathlib import Path
raw, site = Path(sys.argv[1]), Path(sys.argv[2])
rep = [r for r in json.load(open(raw / "report.json")) if r["name"]]
def ok(r):
    if not r.get("tier") or not r.get("files"): return False
    try: ast.parse((raw / r["id"] / "main.py").read_text()); return True
    except SyntaxError: return False
for r in rep: r["play"] = ok(r)
firsts = Counter(r["name"].split()[0] for r in rep)
def label(r):
    f = r["name"].split()
    return f"{f[0]} {f[-1][0]}." if firsts[f[0]] > 1 else f[0]
rows = sorted(rep, key=lambda r: label(r).lower())
out, n = [], 0
for r in rows:
    if not r["play"]:
        out.append({"name": label(r), "key": None}); continue
    n += 1; key = f"p{n:02d}"
    code = (raw / r["id"] / "main.py").read_text()
    (site / "code" / f"{key}.py").write_text(code)
    try:
        res = subprocess.run([sys.executable, "-I", "-c", code], input="", capture_output=True, text=True, timeout=5)
        prev = res.stdout
    except subprocess.TimeoutExpired as e:
        prev = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
    prev = "\n".join(l.rstrip() for l in prev.splitlines() if l.strip())[:600]
    out.append({"name": label(r), "key": key, "preview": prev})
(site / "projects.json").write_text(json.dumps(out, indent=1))
print(n, "playable;", [o["name"] for o in out if not o["key"]], "coming soon")
