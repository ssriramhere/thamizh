"""Build the site's data for the Tolkāppiyam, the grammar the poem pages cite.

    python pipeline/build_tol.py

From data/build/tolkappiyam.json writes web/data/tolkappiyam/index.json (the three books and
their 27 iyals) and web/data/tolkappiyam/<iyal>.json (its sūtras, each with its lines and
their transliteration).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.tamil import translit  # noqa: E402


def main() -> None:
    iyals = json.loads((ROOT / "data/build/tolkappiyam.json").read_text())
    out = ROOT / "web/data/tolkappiyam"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for x in iyals:
        head = {k: x[k] for k in ("iyal", "book", "book_ta", "book_tr", "book_en", "n", "ta", "tr", "en")}
        def ai(n):
            f = ROOT / f"data/ai/tolkappiyam/{x['iyal']}/{n}.json"
            if not f.exists():
                return {}
            d = json.loads(f.read_text())
            return {"ai": {k: d.get(k) for k in ("translation", "explanation", "example", "model") if d.get(k)}}
        sutras = [{"n": s["n"], "lines": s["lines"], "tr": [translit(l) for l in s["lines"]], **({"note": s["note"]} if s.get("note") else {}),
                   **ai(s["n"])} for s in x["sutras"]]
        (out / f"{x['iyal']}.json").write_text(json.dumps({**head, "sutras": sutras}, ensure_ascii=False, separators=(",", ":")))
        rows.append({**head, "count": len(sutras), "first": sutras[0]["lines"][0] if sutras else ""})
    (out / "index.json").write_text(json.dumps({"iyals": rows, "count": sum(r["count"] for r in rows)}, ensure_ascii=False, separators=(",", ":")))
    print(f"tolkappiyam: {len(rows)} iyals, {sum(r['count'] for r in rows)} sūtras")


if __name__ == "__main__":
    main()
