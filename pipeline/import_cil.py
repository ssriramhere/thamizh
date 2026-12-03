"""Import Cilappatikāram from the Project Madurai etexts (pmuni0046, pmuni0111_01, pmuni0111_02).

    python pipeline/import_cil.py SRC_DIR

The epic is kept as 31 units read one section at a time like Pattuppāṭṭu: the patikam (n = 0)
and the 30 kātais (n = 1–30). Each kāṇṭam's closing kaṭṭurai goes with its last kātai. Within a
kātai the etext marks its parts by meter or kind, "(நிலைமண்டில ஆசிரியப்பா)", "வெண்பா",
"உரைப்பாட்டு மடை", "கட்டுரை"; those become blocks that sections may not cross. Line numbers
the etext prints, "(5)" or a number after tabs, are dropped, and each block's last printed
number is checked against the lines kept.
Writes data/build/cilappatikaram.json.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from import_pm import bare, text_of  # noqa: E402

FILES = [("pmuni0046", 1), ("pmuni0111_01", 2), ("pmuni0111_02", 3)]
KANTAM = {1: "புகார்க் காண்டம்", 2: "மதுரைக் காண்டம்", 3: "வஞ்சிக் காண்டம்"}
HEAD = re.compile(r"^(\d{1,2})\.\s*(\S.*?(?:காதை|வரி|குரவை|மாலை|பாடல்))\s*$")
LABEL = re.compile(r"^\((.+)\)$")
BARE_LABELS = {"வெண்பா", "உரைப்பாட்டு மடை", "கட்டுரை", "நூற் கட்டுரை"}
# The editor's notes, in English for the page.
NOTE_EN = {22: "Many commentators take lines 17–33, 37–50, 67–84, 89–96 and line 111 of this kātai to be later additions."}
NUM = re.compile(r"[\s;,]*\((\d+)\)\s*$|(?:[\s;,]+|(?<=[\u0B80-\u0BFF]))(\d+)\s*>?\s*$|^(\d+)$")


def parse(t: str, kantam: int) -> list[dict]:
    lines = [l.rstrip() for l in re.sub(r"\r", "", t).split("\n")]
    heads = {}
    for i, l in enumerate(lines):
        m = HEAD.match(l.strip())
        if m:
            heads[int(m.group(1))] = (i, re.sub(r"\s+", " ", m.group(2)))   # the last one wins: past the contents list
    order = sorted(heads.items(), key=lambda x: x[1][0])
    end_all = next((i for i, l in enumerate(lines) if "முற்றிற்று" in l and i > order[-1][1][0]), len(lines))
    out = []
    if kantam == 1:   # the patikam comes before the first kātai
        a = next(i for i, l in enumerate(lines) if l.strip() == "பதிகம்")
        out.append(body(0, "பதிகம்", lines[a + 1: next(i for i, l in enumerate(lines) if l.strip() == "1. புகார்க் காண்டம்" and i > a)], kantam))
    for j, (n, (i, title)) in enumerate(order):
        stop = order[j + 1][1][0] if j + 1 < len(order) else end_all
        seg = lines[i + 1: stop]
        if n == 1 and kantam == 1:
            pass
        out.append(body(n, title, seg, kantam))
    return out


def body(n: int, title: str, seg: list[str], kantam: int) -> dict:
    rec = {"n": n, "title_ta": title, "kantam": kantam, "kantam_ta": KANTAM[kantam], "lines": [], "blocks": [], "checks": []}
    last_num, block_start = None, 0
    def close():
        if last_num and rec["blocks"]:
            got = len(rec["lines"]) - rec["blocks"][-1]["start"] + 1
            rec["checks"].append([rec["blocks"][-1]["kind"], last_num, got])
    for k, raw in enumerate(seg):
        s = raw.strip()
        if s.lstrip("[").startswith("இக்காதையின்"):   # the editor's note on lines held to be later additions
            rec["note_ta"] = " ".join(x.strip() for x in seg[k:] if x.strip()).strip("[] ")
            rec["note_en"] = NOTE_EN.get(n, "")
            break
        if not s or set(s) <= set("-*. "):
            continue
        if s.startswith("1. புகார்க் காண்டம்"):
            continue
        m = LABEL.match(s)
        if m and not re.search(r"\d", m.group(1)) and len(s) < 40:
            close(); last_num = None
            rec["blocks"].append({"start": len(rec["lines"]) + 1, "kind": m.group(1).strip()})
            continue
        if s in BARE_LABELS:
            close(); last_num = None
            rec["blocks"].append({"start": len(rec["lines"]) + 1, "kind": s})
            continue
        nm = NUM.search(s)
        if nm:
            last_num = int(nm.group(1) or nm.group(2) or nm.group(3))
            s = NUM.sub("", s).strip()
        s = bare(s)
        if s:
            if not rec["blocks"]:
                rec["blocks"].append({"start": 1, "kind": ""})
            rec["lines"].append(s)
    close()
    return rec


def main() -> None:
    src = Path(sys.argv[1])
    allp = []
    for code, k in FILES:
        allp += parse(text_of(src / f"{code}.html"), k)
    # each kāṇṭam's closing kaṭṭurai, if it came out as its own heading-less tail, stays with the last kātai
    out = ROOT / "data/build/cilappatikaram.json"
    out.write_text(json.dumps(allp, ensure_ascii=False, indent=1), encoding="utf-8")
    bad = [(p["n"], c) for p in allp for c in p["checks"] if c[1] != c[2]]
    print(f"{len(allp)} units, {sum(len(p['lines']) for p in allp)} lines; blocks whose printed count differs: {len(bad)}")
    for p in allp:
        print(f"  {p['n']:>2} {p['title_ta']}: {len(p['lines'])} lines, blocks " + ", ".join(f"{b['kind'] or '—'}@{b['start']}" for b in p['blocks']))
    for b in bad[:30]:
        print("  differs", b)


if __name__ == "__main__":
    main()
