"""Import Tiruvācakam from the Project Madurai etexts (pmuni0003_01, pmuni0003_02).

    python pipeline/import_tiru.py SRC_DIR

Fifty-one patikams. Each opens with "N. title" and a note in brackets on where it was sung and
in what meter; Tiruccatakam and others are divided into named tens, each with its meter. Verses
end on their running number (1–661); the first four patikams, in āciriyam, number their lines
instead. Writes data/build/tiruvacakam.json with, for each patikam, its lines, its parts (blocks,
by meter) and, where it has verses, the line each verse starts on.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from import_pm import bare, text_of  # noqa: E402

SKIP = ("திருச்சிற்றம்பலம்", "Back", "திருவாசகம் முற்றிற்று", "Etext", "The TSCII", "This Unicode", "This unicode", "Please send")
NUM = re.compile(r"\s*(\d{1,3})\s*$")
AKAVAL = {1, 2, 3, 4}


def meter_of(note: str) -> str:
    inner = note.strip("() ")
    for sep in (" - ", "- ", " -", "/", "-"):
        if sep in inner:
            return inner.split(sep, 1)[1].strip()
    return inner if not inner.endswith("அருளியது") else ""


def main() -> None:
    src = Path(sys.argv[1])
    lines = []
    for f in ("pmuni0003_01.html", "pmuni0003_02.html"):
        t = [l.strip() for l in text_of(src / f).split("\n") if l.strip()]
        body = next(i for i, l in enumerate(t) if re.match(r"^\d{1,2}\.\s*\S", l) and "மின்பதிப்பு" not in l
                    and i + 1 < len(t) and t[i + 1].startswith("("))
        lines += t[body:]
    units, cur, want, note = [], None, 1, None
    for i, l in enumerate(lines):
        if l.startswith(SKIP):
            continue
        m = re.match(r"^(\d{1,2})\.\s*(.+?)\s*$", l)
        if m and int(m.group(1)) == want and len(l) < 90 and not NUM.search(l) and any(x.startswith("(") for x in lines[i + 1:i + 3]):
            cur = {"n": want, "title_ta": m.group(2), "lines": [], "blocks": [], "verses": [], "notes": []}
            note = None
            units.append(cur)
            want += 1
            continue
        if cur is None:
            continue
        if note is not None or (l.startswith("(") and not cur["lines"]) or (l.startswith("(") and l.endswith(")")):
            note = (note or "") + " " + l
            if not l.endswith(")"):
                continue
            l, note = note.strip(), None
            cur["notes"].append(l.strip("() "))
            mt = meter_of(l)
            if mt and not cur["lines"]:
                cur["blocks"] = [{"start": 1, "kind": mt, "title": ""}]
            continue
        sub = re.match(r"^\d{1,2}\.\s*(.+?)\s*\((.+)\)\s*$", l)
        if sub and cur["n"] not in AKAVAL:
            cur["blocks"].append({"start": len(cur["lines"]) + 1, "kind": sub.group(2).strip(), "title": sub.group(1)})
            continue
        n = NUM.search(l)
        text = bare(NUM.sub("", l)) if n else bare(l)
        if not text:
            continue
        if cur["n"] not in AKAVAL and (not cur["verses"] or cur.get("_closed")):
            cur["verses"].append(len(cur["lines"]) + 1)
            cur["_closed"] = False
        cur["lines"].append(text)
        if n and cur["n"] not in AKAVAL:
            cur["_closed"] = True
    for u in units:
        u.pop("_closed", None)
        if not u["blocks"]:
            u["blocks"] = [{"start": 1, "kind": "", "title": ""}]
    out = ROOT / "data/build/tiruvacakam.json"
    out.write_text(json.dumps(units, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(units)} patikams, {sum(len(u['lines']) for u in units)} lines, {sum(len(u['verses']) for u in units)} verses")
    for u in units:
        print(f"  {u['n']:2} {u['title_ta'][:30]:30} lines {len(u['lines']):4} verses {len(u['verses']):3} parts {len(u['blocks'])}")


if __name__ == "__main__":
    main()
