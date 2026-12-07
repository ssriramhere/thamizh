"""Tiruppāvai and Tiruvempāvai, the Mārkaḻi songs, one verse to a page.

    python pipeline/import_markali.py SRC.html

Tiruppāvai: Āṇṭāḷ's thirty pāsurams, from the Project Madurai etext pmuni0005_02, where they are
numbered 474–503 in the Nālāyira Divya Prabandham's running count. Tiruvempāvai: the twenty
verses of Tiruvācakam's seventh patikam, from data/build/tiruvacakam.json.
Writes data/build/tiruppavai.json and data/build/tiruvempavai.json.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from import_pm import bare, text_of  # noqa: E402


def main() -> None:
    t = [l.strip() for l in text_of(Path(sys.argv[1])).split("\n") if l.strip()]
    verses, cur = [], None
    for l in t:
        m = re.match(r"^(\d{3}):$", l)
        if m:
            k = int(m.group(1))
            if 474 <= k <= 503:
                cur = {"n": k - 473, "pasuram": k, "lines": []}
                verses.append(cur)
                continue
            cur = None
            continue
        if cur is not None and len(cur["lines"]) < 8:
            text = bare(re.sub(r"\(\d+\)|\s\d+\s*$", "", l))
            if text:
                cur["lines"].append(text)
    for v in verses:
        v["poet_ta"] = "ஆண்டாள்"
    (ROOT / "data/build/tiruppavai.json").write_text(json.dumps(verses, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"tiruppavai: {len(verses)} pāsurams, lines {sorted({len(v['lines']) for v in verses})}")
    p = next(u for u in json.loads((ROOT / "data/build/tiruvacakam.json").read_text()) if u["n"] == 7)
    starts = p["verses"] + [len(p["lines"]) + 1]
    tv = [{"n": i + 1, "lines": p["lines"][a - 1:b - 1], "poet_ta": "மாணிக்கவாசகர்"} for i, (a, b) in enumerate(zip(starts, starts[1:]))]
    (ROOT / "data/build/tiruvempavai.json").write_text(json.dumps(tv, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"tiruvempavai: {len(tv)} verses, lines {sorted({len(v['lines']) for v in tv})}")


if __name__ == "__main__":
    main()
