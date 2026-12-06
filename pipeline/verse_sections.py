"""Sections for works made of verses: a few whole verses each, never crossing a part.

    python pipeline/verse_sections.py tiruvacakam [--per 5]

A unit with verse starts (data/build/<text>.json "verses") gets sections of up to --per verses,
cut also where a part (block) begins; units without verses are left for pattu_sections.py.
Writes data/ai/<text>/sections/<n>.json in the same shape.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("text")
    ap.add_argument("--per", type=int, default=5)
    a = ap.parse_args()
    out = ROOT / f"data/ai/{a.text}/sections"
    out.mkdir(parents=True, exist_ok=True)
    made = 0
    for p in json.loads((ROOT / f"data/build/{a.text}.json").read_text()):
        vs = p.get("verses") or []
        if not vs:
            continue
        cuts = {b["start"] for b in p.get("blocks") or []}
        titles = {b["start"]: b.get("title") or "" for b in p.get("blocks") or []}
        secs, group, label = [], [], ""
        for k, v in enumerate(vs):
            if group and (len(group) == a.per or v in cuts):
                secs.append((group, label))
                group = []
            if not group:
                label = titles.get(v, label if v not in cuts else "")
            group.append(k)
        if group:
            secs.append((group, label))
        res = []
        for g, label in secs:
            start = vs[g[0]]
            end = (vs[g[-1] + 1] - 1) if g[-1] + 1 < len(vs) else len(p["lines"])
            span = f"verse {g[0] + 1}" if len(g) == 1 else f"verses {g[0] + 1}–{g[-1] + 1}"
            res.append({"start": start, "end": end, "title": (label + ", " if label else "") + span})
        (out / f"{p['n']}.json").write_text(json.dumps({"sections": res}, ensure_ascii=False, indent=1))
        made += 1
    print(f"{made} units sectioned by verse")


if __name__ == "__main__":
    main()
