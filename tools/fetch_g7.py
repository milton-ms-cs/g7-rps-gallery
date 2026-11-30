"""Find who completed Rock Paper Scissors (any tier) and save their project's text files."""
import asyncio, json, os, sys
from pathlib import Path
sys.path.insert(0, os.environ["CODIO_MCP_DIR"])
from codio_mcp.client import CodioClient
CFG = json.load(open(sys.argv[2]))  # private file: {"course": id, "assignments": {"mild": id, ...}}
COURSE, TIERS = CFG["course"], CFG["assignments"]
out = Path(sys.argv[1])

async def main():
    env = dict(l.strip().split("=", 1) for l in open(os.path.join(os.environ["CODIO_MCP_DIR"], ".env")) if "=" in l and not l.startswith("#"))
    c = CodioClient(env["CODIO_CLIENT_ID"], env["CODIO_CLIENT_SECRET"], env.get("CODIO_DOMAIN", "codio.com"))
    roster = {s["id"]: s for s in await c.list_students(COURSE)}
    people = {}
    for tier, aid in TIERS.items():
        for s in await c.get_class_progress(COURSE, aid):
            sid = s.get("studentId") or s.get("student_id") or s.get("id")
            st = s.get("status")
            p = people.setdefault(sid, {"id": sid, "tiers": {}})
            p["tiers"][tier] = {"status": st, "completed": json.dumps(s.get("completion_date"), sort_keys=True, default=str), "seconds": s.get("seconds_spent") or 0}
    rows = []
    for sid, p in people.items():
        r = roster.get(sid, {})
        email = r.get("email", "")
        if "mstest" in email: continue
        name = r.get("name") or f"{r.get('firstName','')} {r.get('lastName','')}".strip()
        done = [(t, v) for t, v in p["tiers"].items() if v["status"] == "COMPLETED"]
        started = [(t, v) for t, v in p["tiers"].items() if v["status"] not in (None, "NOT_STARTED")]
        pick = max(done, key=lambda tv: tv[1]["completed"] or "")[0] if done else None
        rows.append({"id": sid, "name": name, "tier": pick, "started": [t for t, _ in started]})
    sem = asyncio.Semaphore(4)
    async def dl(r):
        if not r["tier"]: return
        async with sem:
            try:
                files = await c.download_student_project(COURSE, TIERS[r["tier"]], r["id"], max_wait=240.0)
            except Exception as e:
                r["error"] = str(e); return
        d = out / r["id"]; d.mkdir(parents=True, exist_ok=True)
        r["files"] = []
        for path, txt in files.items():
            if path.endswith(".py") and txt != "<binary file>":
                fn = path.replace("/", "__"); (d / fn).write_text(txt); r["files"].append(path)
        print(r["name"], r["tier"], r["files"], flush=True)
    await asyncio.gather(*(dl(r) for r in rows))
    json.dump(rows, open(out / "report.json", "w"), indent=1)
    print("total", len(rows), "completed", sum(1 for r in rows if r["tier"]))
    await c.close()
asyncio.run(main())
