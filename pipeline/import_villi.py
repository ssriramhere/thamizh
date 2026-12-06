"""Import Villi Bhāratam from the Tamil Virtual Academy library (tamilvu.org/slet/l3800).

    python pipeline/import_villi.py CACHE_DIR

The library prints the work in four volumes (pākam) of sarukkams, after the ciṟappup pāyiram;
each verse is numbered within its sarukkam. The added verses (mikaip pāṭalkaḷ) are left out.
Writes data/build/villibharatam.json: the pāyiram as n = 0, then the 46 sarukkams, each with its
lines, the line each verse starts on, and its volume.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from import_pm import bare  # noqa: E402
from import_tvu_lib import BASE, get, txt  # noqa: E402


def verses(page: str) -> list[dict]:
    """Villi Bhāratam's pages, read as text: verse lines run until a verse number (standing alone
    or at the end of the last line); centred paragraphs are headings."""
    page = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", "", page, flags=re.S | re.I)
    page = re.sub(r"<div[^>]*center[^>]*>(.*?)</div>", lambda m: "\n§H " + txt(re.sub(r"<br\s*/?>", " | ", m.group(1))) + "\n", page, flags=re.S | re.I)
    page = re.sub(r"<p[^>]*center[^>]*>(.*?)</p>", lambda m: "\n§H " + txt(m.group(1)) + "\n", page, flags=re.S | re.I)
    page = re.sub(r"<br\s*/?>|</p>|</td>|</tr>|<p[^>]*>", "\n", page, flags=re.I)
    rows = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip() for x in page.split("\n")]
    out, cur, head = [], [], ""
    for r in rows:
        if not r or r in ("உரை", "மேல்-->", "தொடக்கம்") or r.startswith("மேல்"):
            continue
        if r.startswith("§H"):
            for h in r[2:].split("|"):
                h = h.strip()
                if h and not re.match(r"^\d+\.", h):
                    head = h
            continue
        m = re.fullmatch(r"(\d{1,3})", r) or re.search(r"(?<=[\u0B80-\u0BFF.!?;,'’”])\s*(\d{1,3})$", r)
        if m:
            rest = r[:m.start()].strip() if not re.fullmatch(r"\d{1,3}", r) else ""
            if rest:
                cur.append(bare(rest))
            cur = [c for c in cur if c]
            if cur:
                out.append({"num": int(m.group(1)), "head": head, "lines": cur})
            cur, head = [], ""
            continue
        if re.search(r"[\u0B80-\u0BFF]", r):
            cur.append(bare(r))
    return out


VOLS = {"முதற் பாகம்": 1, "இரண்டாம் பாகம்": 2, "மூன்றாம் பாகம்": 3, "நான்காம் பாகம்": 4}


def main() -> None:
    cache = Path(sys.argv[1])
    cache.mkdir(parents=True, exist_ok=True)
    s = get(f"{BASE}/l3800/l3800lft.jsp", cache)
    s = re.sub(r'<a[^>]*href="[^"]*son\.jsp\?subid=(\d+)"[^>]*>(.*?)</a>', lambda m: f"\n@@{m.group(1)}@@{m.group(2)}\n", s, flags=re.S)
    items, vol = [], 0
    for l in html.unescape(re.sub(r"<[^>]+>", "\n", s)).split("\n"):
        l = re.sub(r"\s+", " ", l).strip()
        if l in VOLS:
            vol = VOLS[l]
        m = re.match(r"@@(\d+)@@(.+)", l)
        if m and "மிகைப்" not in m.group(2):
            items.append((int(m.group(1)), m.group(2).strip(), vol))
    units = []
    for k, (sub, title, vol) in enumerate(items):
        vs = verses(get(f"{BASE}/l3800/l3800son.jsp?subid={sub}", cache))
        lines, starts, heads = [], [], []
        for v in vs:
            starts.append(len(lines) + 1)
            if v["head"]:
                heads.append({"start": len(lines) + 1, "title": v["head"]})
            lines += v["lines"]
        units.append({"n": k, "title_ta": title, "vol": vol, "lines": lines, "verses": starts, "heads": heads,
                      "blocks": [{"start": 1, "kind": "", "title": ""}]})
        print(f"{k:2} {title[:34]:34} vol {vol} verses {len(starts):4} lines {len(lines)}", flush=True)
    (ROOT / "data/build/villibharatam.json").write_text(json.dumps(units, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(units)} parts, {sum(len(u['verses']) for u in units)} verses, {sum(len(u['lines']) for u in units)} lines")


if __name__ == "__main__":
    main()
