"""Import Maṇimēkalai from the Project Madurai etext (pmuni0141).

    python pipeline/import_mani.py SRC.html

The etext gives the patikam and thirty kātais; every tenth line carries a tag "kk-nnn"
(kātai, line), and the last line of each part carries its final count. A part ends on its
tagged last line; the line after it is the next part's heading. The patikam is n = 0.
Writes data/build/manimekalai.json.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from import_pm import bare, text_of  # noqa: E402

TAG = re.compile(r"\s*(\d{2})-(\d{3})\s*>?\s*$")


def main() -> None:
    lines = [l.strip() for l in text_of(Path(sys.argv[1])).split("\n") if l.strip()]
    first = next(i for i, l in enumerate(lines) if TAG.search(l) and TAG.search(l).group(1) == "00")
    start = max(i for i in range(first) if "சீத்தலைச்சாத்தனார்" in lines[i])
    units, cur = [], {"n": 0, "title_ta": "பதிகம்", "lines": [], "printed": 0}
    prev_tagged = False
    for l in lines[start + 1:]:
        if l.startswith("This file was last revised"):
            break
        if prev_tagged and not TAG.search(l) and re.search(r"(காதை|கதை)\s*$", l) and len(l) < 80 and cur["lines"] and cur.get("closed"):
            units.append(cur)
            cur = {"n": cur["n"] + 1, "title_ta": re.sub(r"^\d{1,2}\s*\.\s*", "", l).strip(), "lines": [], "printed": 0}
            prev_tagged = False
            continue
        m = TAG.search(l)
        text = bare(TAG.sub("", l)) if m else bare(l)
        if text:
            cur["lines"].append(text)
        prev_tagged = bool(m)
        if m:
            cur["printed"] = int(m.group(2))
            cur["closed"] = int(m.group(2)) % 10 != 0 or True
    units.append(cur)
    for u in units:
        u.pop("closed", None)
    out = ROOT / "data/build/manimekalai.json"
    out.write_text(json.dumps(units, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(units)} parts, {sum(len(u['lines']) for u in units)} lines")
    for u in units:
        if len(u["lines"]) != u["printed"]:
            print(f"  {u['n']} {u['title_ta']}: {len(u['lines'])} lines, printed count {u['printed']}")


if __name__ == "__main__":
    main()
