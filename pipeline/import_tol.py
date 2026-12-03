"""Import Tolkāppiyam's sūtras from the Project Madurai etext (pmuni0100).

    python pipeline/import_tol.py SRC.html

The grammar has three books (atikāram) of nine chapters (iyal) each. The etext prints each
iyal's heading as "N. name", often with the first line of its first sūtra on the same line,
and closes each sūtra with its number within the iyal. Sūtras are numbered as the etext
numbers them, and every iyal's numbers are checked to run 1, 2, 3 … without gaps.
Writes data/build/tolkappiyam.json.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from import_pm import bare, text_of  # noqa: E402

BOOKS = [("eluttu", "எழுத்ததிகாரம்", "Eḻuttatikāram", "Letters"),
         ("col", "சொல்லதிகாரம்", "Collatikāram", "Words"),
         ("porul", "பொருளதிகாரம்", "Poruḷatikāram", "Subject matter")]
IYAL = [
    ("நூல் மரபு", "Nūl marapu", "The letters"), ("மொழி மரபு", "Moḻi marapu", "Letters in words"),
    ("பிறப்பியல்", "Piṟappiyal", "How sounds are made"), ("புணரியல்", "Puṇariyal", "Joining"),
    ("தொகைமரபு", "Tokai marapu", "Joining in compounds"), ("உருபியல்", "Urupiyal", "Case endings in joining"),
    ("உயிர்மயங்கியல்", "Uyirmayaṅkiyal", "Words ending in vowels"), ("புள்ளிமயங்கியல்", "Puḷḷimayaṅkiyal", "Words ending in consonants"),
    ("குற்றியலுகரப்புணரியல்", "Kuṟṟiyalukarappuṇariyal", "Words ending in the short u"),
    ("கிளவியாக்கம்", "Kiḷaviyākkam", "Making sentences"), ("வேற்றுமையியல்", "Vēṟṟumaiyiyal", "The cases"),
    ("வேற்றுமைமயங்கியல்", "Vēṟṟumaimayaṅkiyal", "Cases standing for one another"), ("விளிமரபு", "Viḷi marapu", "The vocative"),
    ("பெயரியல்", "Peyariyal", "Nouns"), ("வினையியல்", "Viṉaiyiyal", "Verbs"), ("இடையியல்", "Iṭaiyiyal", "Particles"),
    ("உரியியல்", "Uriyiyal", "Qualifying words"), ("எச்சவியல்", "Eccaviyal", "Remaining matters"),
    ("அகத்திணையியல்", "Akattiṇaiyiyal", "The tiṇais of love"), ("புறத்திணையியல்", "Puṟattiṇaiyiyal", "The tiṇais of war and public life"),
    ("களவியல்", "Kaḷaviyal", "Secret love"), ("கற்பியல்", "Kaṟpiyal", "Wedded love"), ("பொருளியல்", "Poruḷiyal", "General rules of subject matter"),
    ("மெய்ப்பாட்டியல்", "Meyppāṭṭiyal", "The expression of feeling"), ("உவமயியல்", "Uvamaiyiyal", "Comparison"),
    ("செய்யுளியல்", "Ceyyuḷiyal", "Verse and meter"), ("மரபியல்", "Marapiyal", "Usage"),
]
# Ceyyuḷiyal: the etext runs 40, 42. Its "42" holds the first line of sūtra 41 and then the two lines
# of 42; the rest of 41 and its number are missing. 41 is kept as the line there is, marked incomplete.
SPLIT = {("Ceyyuḷiyal", 42): 1}
END_NUM = re.compile(r"(?:[\s.;,]+|(?<=[஀-௿]))(\d{1,3})\s*$")


def nospace(s: str) -> str:
    return re.sub(r"\s+", "", s)


def split_head(line: str, name: str) -> str:
    """What follows the iyal's name on its heading line (the start of the first sūtra), if anything."""
    line = re.sub(r"^.*?\d\.\s*", "", line, count=1)
    want, k = nospace(name), 0
    for i, ch in enumerate(line):
        if not ch.isspace():
            k += 1
        if k == len(want):
            assert nospace(line[:i + 1]) == want, (line, name)
            return line[i + 1:].strip()
    return ""


def main() -> None:
    lines = [l.strip() for l in text_of(Path(sys.argv[1])).split("\n") if l.strip()]
    start = next(i for i, l in enumerate(lines) if "எழுத்ததிகாரம்1." in nospace(l))
    heads, k = [], 0
    for i in range(start, len(lines)):
        name = IYAL[k][0] if k < len(IYAL) else None
        if name and re.match(rf"^(?:.*திகாரம்)?\s*{(k % 9) + 1}\s*\.", lines[i]) and nospace(re.sub(r"^.*?\d\.", "", lines[i], count=1)).startswith(nospace(name)):
            heads.append(i)
            k += 1
    assert len(heads) == 27, len(heads)
    end = next((i for i in range(heads[-1], len(lines)) if "முற்றிற்று" in lines[i]), len(lines))
    out, problems = [], []
    for j, h in enumerate(heads):
        ta, tr, en = IYAL[j]
        book = BOOKS[j // 9]
        seg = [split_head(lines[h], ta)] + lines[h + 1: heads[j + 1] if j + 1 < 27 else end]
        sutras, cur = [], []
        for raw in seg:
            if not raw:
                continue
            m = END_NUM.search(raw)
            text = bare(END_NUM.sub("", raw)) if m else bare(raw)
            if re.search(r"[A-Za-z]", raw):
                continue
            if text:
                cur.append(text)
            if m:
                n = int(m.group(1))
                k = SPLIT.get((tr, n))
                if k:
                    sutras.append({"n": n - 1, "lines": cur[:k], "note": "incomplete in the etext: its other line and its number are missing"})
                    cur = cur[k:]
                sutras.append({"n": n, "lines": cur})
                cur = []
        if cur and not any("திகாரம்" in c or "முற்றிற்று" in c for c in cur):
            problems.append(f"{tr}: {len(cur)} lines after the last numbered sūtra: {cur[:2]}")
        nums = [s["n"] for s in sutras]
        if nums != list(range(1, len(nums) + 1)):
            bad = [(a, b) for a, b in zip(nums, nums[1:]) if b != a + 1]
            problems.append(f"{tr}: numbers break at {bad[:6]}")
        out.append({"iyal": j + 1, "book": book[0], "book_ta": book[1], "book_tr": book[2], "book_en": book[3],
                    "n": (j % 9) + 1, "ta": ta, "tr": tr, "en": en, "sutras": sutras})
    dest = ROOT / "data/build/tolkappiyam.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{sum(len(x['sutras']) for x in out)} sūtras in 27 iyals")
    for x in out:
        print(f"  {x['book_tr']} {x['n']} {x['tr']}: {len(x['sutras'])}")
    for p in problems:
        print("  !", p)


if __name__ == "__main__":
    main()
