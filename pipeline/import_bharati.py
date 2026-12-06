"""Import a hundred of Subramania Bharati's songs from the Project Madurai etexts.

    python pipeline/import_bharati.py SRC_DIR

The national songs (pmuni0012_01) and Kaṇṇaṉ pāṭṭu (pmuni0049, up to Kuyil pāṭṭu),
and the devotional songs listed in PICK (pmuni0012_02), leaving out songs over MAX_LINES lines. A song begins at "N. title", N one more
than the last song's (some numbers are skipped in the etext). Lines naming the rāga, tāḷa or the
parts of a song (pallavi, caraṇam) are kept as notes. Writes data/build/bharatiyar.json.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from import_pm import bare, text_of  # noqa: E402

PICK = {2, 3, 4, 7, 12, 14, 18, 19, 20, 21, 29, 30, 35, 40, 44, 45, 46, 48, 49, 61, 62, 67, 69, 70, 73, 74, 77, 78}
MAX_LINES = 120     # longer songs (Cattirapati Civāji, Kuru Kōvintar and others) are left for another time
NOTE = re.compile(r"^(ராகம்|தாளம்|பல்லவி|அநுபல்லவி|அனுபல்லவி|சரணம்|சரணங்கள்|மெட்டு|கண்ணிகள்|\(|ராகம்|ஸ்வரம்)")
STOP = ("This file was last", "Please send", "Etext", "குயில் பாட்டு")


def songs(path: Path, start_title: str, section: str, pick=None, stop_at=None) -> list[dict]:
    t = [l.strip() for l in text_of(path).split("\n") if l.strip()]
    i = next(k for k, l in enumerate(t) if re.match(r"^1\s*\.\s*" + re.escape(start_title), l) and k > 10)
    out, cur, last = [], None, 0
    for l in t[i:]:
        if stop_at and l.startswith(stop_at) and cur:
            break
        if l.startswith(STOP[:3]):
            break
        m = re.match(r"^(\d{1,3})\s*\.\s*(.+?)\s*$", l)
        if m and last < int(m.group(1)) <= last + 3 and len(l) < 60:
            last = int(m.group(1))
            cur = {"num": last, "title_ta": m.group(2).strip(), "lines": [], "notes": [], "section": section}
            out.append(cur)
            continue
        if cur is None:
            continue
        if NOTE.match(l):
            cur["notes"].append(l)
            continue
        text = bare(re.sub(r"\s+\d{1,3}\s*$", "", l))
        if text:
            cur["lines"].append(text)
    return [s for s in out if s["lines"] and len(s["lines"]) <= MAX_LINES and (pick is None or s["num"] in pick)]


def main() -> None:
    src = Path(sys.argv[1])
    allsongs = (songs(src / "pmuni0012_01.html", "வந்தே மாதரம்", "Songs of the nation (tēciya kītaṅkaḷ)")
                + songs(src / "pmuni0049.html", "கண்ணன்", "Kaṇṇaṉ pāṭṭu", stop_at="குயில்")
                + songs(src / "pmuni0012_02.html", "விநாயகர்", "Devotional songs (teyvap pāṭalkaḷ)", pick=PICK))
    for n, s in enumerate(allsongs, 1):
        s["n"] = n
        s["poet_ta"] = "சுப்பிரமணிய பாரதியார்"
    (ROOT / "data/build/bharatiyar.json").write_text(json.dumps(allsongs, ensure_ascii=False, indent=1), encoding="utf-8")
    by = {}
    for s in allsongs:
        by[s["section"]] = by.get(s["section"], 0) + 1
    print(f"{len(allsongs)} songs, {sum(len(s['lines']) for s in allsongs)} lines", by)
    long = [(s["n"], s["title_ta"], len(s["lines"])) for s in allsongs if len(s["lines"]) > 60]
    print("long:", long)


if __name__ == "__main__":
    main()
