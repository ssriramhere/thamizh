"""The AI layers for Pattuppāṭṭu, made section by section.

    python pipeline/pattu_ai.py 2              # Poruṉarāṟṟuppaṭai, every section not yet made
    python pipeline/pattu_ai.py all --workers 8

Each section of data/ai/pattuppattu/sections/<n>.json is sent as one unit, with the
same instructions, schema and checks as the other Caṅkam poems (gemini_poem.py),
told which poem it comes from, which section it is and what the section before it
was about. Writes data/ai/pattuppattu/<n>/<section>.json.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import gemini_poem as G  # noqa: E402

EN = {1: "Tirumurukāṟṟuppaṭai", 2: "Poruṉarāṟṟuppaṭai", 3: "Ciṟupāṇāṟṟuppaṭai", 4: "Perumpāṇāṟṟuppaṭai",
      5: "Mullaippāṭṭu", 6: "Maturaikkāñci", 7: "Neṭunalvāṭai", 8: "Kuṟiñcippāṭṭu", 9: "Paṭṭiṉappālai", 10: "Malaipaṭukaṭām"}


def units(poem: dict) -> list[dict]:
    secs = json.loads((ROOT / f"data/ai/pattuppattu/sections/{poem['n']}.json").read_text())["sections"]
    out = []
    for k, s in enumerate(secs, 1):
        prev = f"; the section before it: {secs[k - 2]['title']}" if k > 1 else "; it opens the poem"
        out.append({**{x: poem.get(x) for x in ("tinai_ta", "turai_ta", "poet_ta", "addressed_ta")},
                    "n": k, "lines": poem["lines"][s["start"] - 1: s["end"]],
                    "label": (f"Pattuppāṭṭu {poem['n']}, {EN[poem['n']]} ({poem['title_ta']}), {len(poem['lines'])} lines. "
                              f"Section {k} of {len(secs)}, lines {s['start']}–{s['end']} of the poem, about: {s['title']}{prev}. "
                              "Give the translation, literal, modern and explanation for this section only; "
                              "the explanation says where this section stands in the poem")})
    return out


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("poems", nargs="+")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--model", default="gemini-3.5-flash")
    a = ap.parse_args()
    poems = json.loads((ROOT / "data/build/pattuppattu.json").read_text())
    want = [p for p in poems if "all" in a.poems or str(p["n"]) in a.poems]
    from google import genai
    from google.genai import types as _t
    client = genai.Client(vertexai=True, project=os.environ["GOOGLE_CLOUD_PROJECT"],
                          location=os.environ.get("GOOGLE_CLOUD_LOCATION", "global"), http_options=_t.HttpOptions(timeout=300_000))
    stats = {"ok": 0, "failed": [], "in": 0, "out": 0, "salvaged": 0}
    sem = asyncio.Semaphore(a.workers)
    t = time.time()
    jobs = []
    for p in want:
        out = ROOT / f"data/ai/pattuppattu/{p['n']}"
        jobs += [G.one(client, a.model, "pattuppattu", u, out, sem, stats) for u in units(p) if not (out / f"{u['n']}.json").exists()]
    await asyncio.gather(*jobs)
    cost = stats["in"] / 1e6 * 1.5 + stats["out"] / 1e6 * 9
    print(f"{stats['ok']} sections saved ({stats['salvaged']} salvaged), {len(stats['failed'])} failed, "
          f"{stats['in']:,} in, {stats['out']:,} out, about ${cost:.2f}, {time.time() - t:.0f}s")
    for f in stats["failed"]:
        print("  failed", f)


if __name__ == "__main__":
    asyncio.run(main())
