"""Import works from the Tamil Virtual Academy library (tamilvu.org/slet/<id>).

    python pipeline/import_tvu_lib.py CACHE_DIR [SLUG ...]

Each work's left menu (<id>lft.jsp) lists its pages (<id>son.jsp?subid=…). A page holds numbered
verses: the number in a "pno" cell, the verse in a "poem" cell, its lines split by <br>, sometimes
headed by a bold line (a tuṟai, a kolu, a heading). The library prints the words separated and
punctuated; the punctuation is dropped (import_pm.bare).

Writes data/build/<slug>.json: one record per verse, with the menu title of its page as "chapter".
"""
from __future__ import annotations

import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_pm import bare  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://www.tamilvu.org/slet"
TINAI_TA = {"குறிஞ்சி": "kuṟiñci", "முல்லை": "mullai", "மருதம்": "marutam", "நெய்தல்": "neytal", "பாலை": "pālai"}

# slug: (library id, English title, Tamil title, poet, tiṇai for the whole work)
WORKS = {
    "naladiyar": ("l2800", "Nālaṭiyār", "நாலடியார்", "சமண முனிவர்கள்", None),
    "nanmanikkatikai": ("l2900", "Nāṉmaṇikkaṭikai", "நான்மணிக்கடிகை", "விளம்பிநாகனார்", None),
    "inna_narpatu": ("l2400", "Iṉṉā nāṟpatu", "இன்னா நாற்பது", "கபிலர்", None),
    "iniyavai_narpatu": ("l2500", "Iṉiyavai nāṟpatu", "இனியவை நாற்பது", "பூதஞ்சேந்தனார்", None),
    "kar_narpatu": ("l2700", "Kār nāṟpatu", "கார் நாற்பது", "மதுரைக் கண்ணங்கூத்தனார்", "mullai"),
    "kalavali_narpatu": ("l2600", "Kaḷavaḻi nāṟpatu", "களவழி நாற்பது", "பொய்கையார்", None),
    "aintinai_aimpatu": ("l2C00", "Aintiṇai aimpatu", "ஐந்திணை ஐம்பது", "மாறன் பொறையனார்", None),
    "aintinai_elupatu": ("l2D00", "Aintiṇai eḻupatu", "ஐந்திணை எழுபது", "மூவாதியார்", None),
    "tinaimoli_aimpatu": ("l2E00", "Tiṇaimoḻi aimpatu", "திணைமொழி ஐம்பது", "கண்ணன் சேந்தனார்", None),
    "tinaimalai": ("l2F00", "Tiṇaimālai nūṟṟaimpatu", "திணைமாலை நூற்றைம்பது", "கணிமேதாவியார்", None),
    "kainnilai": ("l2I00", "Kainnilai", "கைந்நிலை", "புல்லங்காடனார்", None),
    "tirikatukam": ("l2200", "Tirikaṭukam", "திரிகடுகம்", "நல்லாதனார்", None),
    "acarakkovai": ("l2H00", "Ācārakkōvai", "ஆசாரக் கோவை", "பெருவாயின் முள்ளியார்", None),
    "palamoli": ("l2A00", "Paḻamoḻi nāṉūṟu", "பழமொழி நானூறு", "முன்றுறை அரையனார்", None),
    "sirupanchamulam": ("l2B00", "Ciṟupañcamūlam", "சிறுபஞ்ச மூலம்", "காரியாசான்", None),
    "mudumoli_kanchi": ("l2300", "Mutumoḻikkāñci", "முதுமொழிக் காஞ்சி", "மதுரைக் கூடலூர் கிழார்", None),
    "elati": ("l2G00", "Elāti", "ஏலாதி", "கணிமேதாவியார்", None),
}


def get(url: str, cache: Path) -> str:
    f = cache / re.sub(r"[^A-Za-z0-9=_.-]+", "_", url.split("/slet/")[-1])
    if f.exists() and f.stat().st_size > 500 and "SQLException" not in f.read_text(encoding="utf-8", errors="replace"):
        return f.read_text(encoding="utf-8", errors="replace")
    for k in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (thamizh.ai importer)"})
            s = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", errors="replace")
            if "SQLException" in s:
                raise RuntimeError("server error page")
            f.write_text(s, encoding="utf-8")
            time.sleep(0.4)
            return s
        except Exception:
            time.sleep(3 * (k + 1))
    raise RuntimeError(url)


def txt(x: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def menu(lib: str, cache: Path) -> list[tuple[str, str]]:
    s = get(f"{BASE}/{lib}/{lib}lft.jsp", cache)
    return [(f"{BASE}/{lib}/{a}", txt(b)) for a, b in re.findall(r'href="([^"]*son\.jsp\?subid=\d+)"[^>]*>(.*?)</a>', s, re.S)]


def verses(page: str) -> list[dict]:
    """The numbered verses of a page, in order, each with its heading if it has one."""
    out = []
    page = re.sub(r"<(script|style)\b.*?</\1>", "", page, flags=re.S | re.I)
    for num, body in re.findall(r'class=[\'"]pno[\'"][^>]*>\s*(\d+)[^<]*</td>\s*<td[^>]*class=[\'"]poem[\'"][^>]*>(.*?)</td>', page, re.S):
        m = re.search(r"\d+", num)
        if not m:
            continue
        head = ""
        hm = re.match(r"\s*<p>\s*<b>(.*?)</b>.*?</p>", body, re.S | re.I)
        if hm:
            head = txt(hm.group(1))
            body = body[hm.end():]
        lines = [bare(txt(x)) for x in re.split(r"<br\s*/?>|</?p>", body, flags=re.I)]
        lines = [l for l in lines if l]
        if lines:
            out.append({"num": int(m.group()), "head": head, "lines": lines})
    return out


def build(slug: str, cache: Path) -> list[dict]:
    lib, en, ta, poet, tinai = WORKS[slug]
    recs, n = [], 0
    for url, title in menu(lib, cache):
        page_tinai = TINAI_TA.get(title.split()[0]) if title else None
        for v in verses(get(url, cache)):
            n += 1
            rec = {"n": n, "num": v["num"], "lines": v["lines"], "chapter": title, "poet_ta": poet}
            if v["head"]:
                rec["turai_ta"] = v["head"]
            t = page_tinai or tinai
            if t:
                rec["tinai"] = t
                rec["tinai_ta"] = next(k for k, x in TINAI_TA.items() if x == t)
            recs.append(rec)
    return recs


def main() -> None:
    cache = Path(sys.argv[1])
    cache.mkdir(parents=True, exist_ok=True)
    slugs = sys.argv[2:] or list(WORKS)
    for slug in slugs:
        recs = build(slug, cache)
        (ROOT / f"data/build/{slug}.json").write_text(json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8")
        lines = sum(len(r["lines"]) for r in recs)
        odd = [r["n"] for r in recs if not 1 <= len(r["lines"]) <= 8]
        print(f"{slug}: {len(recs)} verses, {lines} lines" + (f"; unusual length: {odd[:8]}" if odd else ""), flush=True)


if __name__ == "__main__":
    main()
