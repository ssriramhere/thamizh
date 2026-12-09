"""Counts for the yāppu page: foot shapes by group of works, and meters by work.

Reads the scans already in web/data; writes web/data/yappu_stats.json.
"""
import collections, glob, json, os

ROOT = os.path.join(os.path.dirname(__file__), "..", "web", "data")
GROUPS = {
    "Eṭṭuttokai": ["narrinai", "kuruntokai", "ainkurunuru", "patirruppattu", "paripatal", "kalittokai", "akananuru", "purananuru"],
    "Pattuppāṭṭu": ["pattuppattu"],
    "Tirukkuṟaḷ": ["kural"],
    "Patiṉeṇkīḻkkaṇakku (other 17)": ["naladiyar", "nanmanikkatikai", "inna_narpatu", "iniyavai_narpatu", "kar_narpatu", "kalavali_narpatu",
                                     "aintinai_aimpatu", "aintinai_elupatu", "tinaimoli_aimpatu", "tinaimalai", "tirikatukam", "acarakkovai",
                                     "palamoli", "sirupanchamulam", "mudumoli_kanchi", "elati", "kainnilai"],
    "Cilappatikāram and Maṇimēkalai": ["cilappatikaram", "manimekalai"],
}
SHAPE = {"tēmā": "tēmā", "puḷimā": "puḷimā", "karuviḷam": "karuviḷam", "kūviḷam": "kūviḷam"}


def items(slug):
    for f in glob.glob(os.path.join(ROOT, slug, "*.json")):
        try:
            d = json.load(open(f))
        except ValueError:
            continue
        if isinstance(d, dict) and "kurals" in d:
            yield from d["kurals"]
        elif isinstance(d, dict) and "scan" in d:
            yield d


def group_of(foot):
    if foot in SHAPE:
        return foot
    if foot.endswith("kāy"):
        return "kāy (three units, ending nēr)"
    if foot.endswith("kaṉi"):
        return "kaṉi (three units, ending nirai)"
    if foot in ("nāḷ", "malar", "kācu", "piṟappu"):
        return "one unit (nāḷ, malar, kācu, piṟappu)"
    return "other"


feet, meters = {}, collections.defaultdict(collections.Counter)
for g, slugs in GROUPS.items():
    c = collections.Counter()
    for s in slugs:
        for it in items(s):
            sc = it.get("scan") or {}
            for line in sc.get("lines", []):
                for f in line:
                    if f.get("foot"):
                        c[group_of(f["foot"])] += 1
    feet[g] = {"total": sum(c.values()), "shares": c.most_common()}
for d in sorted(os.listdir(ROOT)):
    if os.path.isdir(os.path.join(ROOT, d)):
        for it in items(d):
            sc = it.get("scan") or {}
            if sc.get("meter") and sc.get("ok"):
                meters[sc["meter"]][d] += 1
out = {"feet": feet, "meters": {m: {"total": sum(c.values()), "works": c.most_common()} for m, c in meters.items()}}
json.dump(out, open(os.path.join(ROOT, "yappu_stats.json"), "w"), ensure_ascii=False, indent=0)
for g, v in feet.items():
    print(g, v["total"], [(k, round(100 * n / v["total"], 1)) for k, n in v["shares"][:6]])
for m, v in sorted(out["meters"].items(), key=lambda x: -x[1]["total"]):
    print(m, v["total"], v["works"][:3])
