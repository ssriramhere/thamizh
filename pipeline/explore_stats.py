"""Counts for the Explore pages, from the poems already in web/data.

Writes web/data/explore/{poets,speakers,tinai,meter,summary}.json.
people.json (the web of shared people) is built separately and kept as it is.

    python pipeline/explore_stats.py
"""
from __future__ import annotations

import collections
import glob
import json
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..", "web", "data")
OUT = os.path.join(ROOT, "explore")
EIGHT = ["narrinai", "kuruntokai", "ainkurunuru", "patirruppattu", "paripatal", "kalittokai", "akananuru", "purananuru"]
AKAM = ["narrinai", "kuruntokai", "ainkurunuru", "akananuru", "kalittokai"]
FIVE = ["kuṟiñci", "mullai", "marutam", "neytal", "pālai"]
TITLE = {"narrinai": "Naṟṟiṇai", "kuruntokai": "Kuṟuntokai", "ainkurunuru": "Aiṅkuṟunūṟu", "patirruppattu": "Patiṟṟuppattu",
         "paripatal": "Paripāṭal", "kalittokai": "Kalittokai", "akananuru": "Akanāṉūṟu", "purananuru": "Puṟanāṉūṟu",
         "pattuppattu": "Pattuppāṭṭu", "kural": "Tirukkuṟaḷ"}


def poems(slug):
    out = []
    for f in glob.glob(os.path.join(ROOT, slug, "*.json")):
        if not re.search(r"/\d+\.json$", f):
            continue
        try:
            d = json.load(open(f))
        except ValueError:
            continue
        if isinstance(d, dict) and "lines" in d:
            out.append(d)
    return sorted(out, key=lambda d: d["n"])


ALL = {t: poems(t) for t in EIGHT}


def dump(name, obj):
    os.makedirs(OUT, exist_ok=True)
    json.dump(obj, open(os.path.join(OUT, name + ".json"), "w"), ensure_ascii=False, separators=(",", ":"))


# ---------------------------------------------------------------- poets
def core(name_ta: str) -> str:
    """The poet's name without the honorific ending, for finding it in the poem."""
    w = name_ta.split()[-1]
    for suf in ("னார்", "யார்", "ார்", "ர்"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: -len(suf)]
    return ""


poets = {}
for t in EIGHT:
    for d in ALL[t]:
        c = d.get("colophon") or {}
        tr, ta = c.get("poet_tr"), c.get("poet_ta")
        if not tr:
            continue
        p = poets.setdefault(tr, {"tr": tr, "ta": ta, "poems": [], "tinai": collections.Counter(), "speaker": collections.Counter(),
                                  "meter": collections.Counter(), "named_by_poem": []})
        p["poems"].append([t, d["n"]])
        if c.get("tinai"):
            p["tinai"][c["tinai"]] += 1
        if c.get("speaker_en"):
            p["speaker"][c["speaker_en"].split(" (")[0]] += 1
        m = (d.get("scan") or {}).get("meter")
        if m:
            p["meter"][m] += 1
        k = core(ta or "")
        joined = "".join(d["lines"]).replace(" ", "")
        if k and len(k) >= 6 and k in joined:
            p["named_by_poem"].append([t, d["n"]])
plist = []
for p in poets.values():
    books = collections.Counter(t for t, _ in p["poems"])
    plist.append({"tr": p["tr"], "ta": p["ta"], "n": len(p["poems"]), "books": books.most_common(), "tinai": p["tinai"].most_common(),
                  "speaker": p["speaker"].most_common(), "meter": p["meter"].most_common(), "poems": p["poems"], "named_by_poem": p["named_by_poem"]})
plist.sort(key=lambda p: (-p["n"], p["tr"]))
attributed = sum(p["n"] for p in plist)
acc, half = 0, 0
for i, p in enumerate(plist):
    acc += p["n"]
    if acc >= attributed / 2:
        half = i + 1
        break
total_poems = sum(len(v) for v in ALL.values())
dump("poets", {"poets": plist, "attributed": attributed, "total": total_poems, "half": half,
               "multi": sum(1 for p in plist if len(p["books"]) > 1), "titles": TITLE})

# ---------------------------------------------------------------- speakers
grid = {ti: collections.Counter() for ti in FIVE}
by_book = collections.Counter()
for t in EIGHT:
    for d in ALL[t]:
        c = d.get("colophon") or {}
        s, ti = c.get("speaker_en"), c.get("tinai")
        if s:
            by_book[t] += 1
        if s and ti in grid:
            grid[ti][s.split(" (")[0]] += 1
speakers = sorted({s for g in grid.values() for s in g}, key=lambda s: -sum(g[s] for g in grid.values()))
dump("speakers", {"tinai": FIVE, "speakers": speakers, "grid": {ti: dict(g) for ti, g in grid.items()},
                  "tagged": sum(by_book.values()), "by_book": by_book.most_common(), "titles": TITLE})

# ---------------------------------------------------------------- tiṇai
# Words matched by their written form in the joined text. Words that begin with a vowel are left out:
# joining changes their first letter (அவுணர் is printed றவுணர்), so a plain match would miss them.
THINGS = [
    ("Deities named in Tolkāppiyam's sūtra 5", [("Murukaṉ", "முருக", "kuṟiñci", "முருகன்"), ("Māyōṉ", "மாயோ", "mullai", "மாயோன்")]),
    ("Flowers and trees", [("kāntaḷ (glory lily)", "காந்த", "kuṟiñci", "காந்தள்"), ("vēṅkai (kino tree; also a name for the tiger)", "வேங்கை", "kuṟiñci"),
                           ("mullai (jasmine)", "முல்லை", "mullai"), ("koṉṟai (laburnum)", "கொன்றை", "mullai"),
                           ("tāmarai (lotus)", "தாமரை", "marutam"), ("vañci (a river creeper)", "வஞ்சி", "marutam"),
                           ("neytal (water lily)", "நெய்தல்", "neytal"), ("puṉṉai (mast-wood tree)", "புன்னை", "neytal"),
                           ("ñāḻal (cassia)", "ஞாழல்", "neytal"), ("kaḷḷi (spurge)", "கள்ளி", "pālai")]),
    ("Beasts and birds", [("yāṉai (elephant)", "யானை", "kuṟiñci"), ("puli (tiger)", "புலி", "kuṟiñci"), ("mayil (peacock)", "மயில்", "kuṟiñci"),
                          ("kaḷiṟu (bull elephant)", "களிறு", "kuṟiñci"), ("nārai (heron)", "நாரை", "neytal"), ("kurukku (stork)", "குருகு", "neytal")]),
    ("Land and water", [("kaṭal (sea)", "கடல்", "neytal"), ("vayal (paddy field)", "வயல்", "marutam"), ("cuṉai (mountain pool)", "சுனை", "kuṟiñci"),
                        ("kāṉam (forest)", "கானம்", "mullai")]),
]
tot = collections.Counter()
hits = collections.defaultdict(lambda: collections.defaultdict(list))
for t in AKAM:
    for d in ALL[t]:
        ti = (d.get("colophon") or {}).get("tinai")
        if ti not in FIVE:
            continue
        tot[ti] += 1
        s = " ".join(d["lines"])
        for _, items in THINGS:
            for item in items:
                label, stem = item[:2]
                if stem in s:
                    hits[label][ti].append([t, d["n"]])
rows = []
for group, items in THINGS:
    for item in items:
        label, stem, home = item[:3]
        rows.append({"group": group, "label": label, "stem": stem, "ta": item[3] if len(item) > 3 else stem, "home": home,
                     "share": {ti: round(100 * len(hits[label][ti]) / tot[ti], 1) for ti in FIVE},
                     "n": {ti: len(hits[label][ti]) for ti in FIVE},
                     "poems": {ti: hits[label][ti][:40] for ti in FIVE}})
dump("tinai", {"tinai": FIVE, "poems": dict(tot), "rows": rows, "books": AKAM, "titles": TITLE})

# ---------------------------------------------------------------- meter
LINK = re.compile(r"(āciriyattaḷai|veṇṭaḷai|kalittaḷai|oṉṟiya vañcittaḷai|oṉṟā vañcittaḷai) (\d+)")
works = []
for t in EIGHT:
    ps = ALL[t]
    meters, links, fails = collections.Counter(), collections.Counter(), []
    for d in ps:
        sc = d.get("scan") or {}
        if not sc:
            continue
        meters[sc.get("meter") or "?"] += 1
        for c in sc.get("checks", []):
            if c.get("name") == "linkage":
                for name, n in LINK.findall(c.get("detail", "")):
                    links[name] += int(n)
        bad = [c["name"] for c in sc.get("checks", []) if not c.get("ok")]
        if bad:
            fails.append([d["n"], d.get("s"), bad])
    works.append({"slug": t, "title": TITLE[t], "poems": len(ps), "meters": meters.most_common(), "links": links.most_common(), "fails": fails})
feet = json.load(open(os.path.join(ROOT, "yappu_stats.json")))["feet"]
dump("meter", {"works": works, "feet": feet})

# ---------------------------------------------------------------- summary for the landing page
dump("summary", {"half": half, "poets": len(plist), "attributed": attributed, "multi": sum(1 for p in plist if len(p["books"]) > 1),
                 "tagged": sum(by_book.values())})
print("poets", len(plist), "half", half, "attributed", attributed, "of", total_poems, "multi", sum(1 for p in plist if len(p["books"]) > 1))
print("named by poem", [(p["tr"], p["named_by_poem"]) for p in plist if p["named_by_poem"]][:40])
print("speakers tagged", sum(by_book.values()), dict(grid["pālai"]))
for r in rows:
    print(r["label"][:24].ljust(24), r["share"])
for w in works:
    print(w["title"], w["poems"], w["meters"][:2], w["links"][:3], "fails", len(w["fails"]))
