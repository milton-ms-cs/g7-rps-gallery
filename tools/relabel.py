"""Relabel a gallery's projects.json with preferred first names (keys unchanged), re-sort A to Z."""
import json, sys
from collections import Counter
site_json, report, prefs = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
extra = sys.argv[5:]  # extra full names not in the report
fulls = [r["name"] for r in json.load(open(report)) if r.get("name")] + extra
def old_label_map(names):
    c = Counter(n.split()[0] for n in names)
    return {(f"{n.split()[0]} {n.split()[-1][0]}." if c[n.split()[0]] > 1 else n.split()[0]): n for n in names}
OVERRIDE = json.load(open(sys.argv[4]))  # private file: {"Full Name": "Nickname"}; {} if none
def preferred(full):
    if full in OVERRIDE: return OVERRIDE[full]
    p = (prefs.get(full) or {}).get("pref", "").strip()
    return p.split()[0] if p else full.split()[0]
items = json.load(open(site_json))
labels = [i["name"] for i in items]
# Old labels were built only from the names in this gallery.
amap = old_label_map(fulls)
amap_alt = old_label_map([amap[l] for l in labels if l in amap] + [n for n in fulls if n not in amap.values()])
for i in items:
    full = amap.get(i["name"]) or amap_alt.get(i["name"])
    assert full, i["name"]
    i["_full"] = full
in_gallery = [i["_full"] for i in items]
c = Counter(preferred(f) for f in in_gallery)
for i in items:
    p = preferred(i["_full"])
    i["name"] = f"{p} {i['_full'].split()[-1][0]}." if c[p] > 1 else p
    del i["_full"]
items.sort(key=lambda i: i["name"].lower())
json.dump(items, open(site_json, "w"), indent=1)
print([i["name"] for i in items])
