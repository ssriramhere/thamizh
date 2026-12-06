"""The AI layers for Pattuppāṭṭu, made section by section.

    python pipeline/pattu_ai.py 2              # Poruṉarāṟṟuppaṭai, every section not yet made
    python pipeline/pattu_ai.py all --workers 8
    python pipeline/pattu_ai.py all --text cilappatikaram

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
from pattu import KANTAM, LONG, block_of  # noqa: E402


def units(poem: dict, text: str = "pattuppattu") -> list[dict]:
    secs = json.loads((ROOT / f"data/ai/{text}/sections/{poem['n']}.json").read_text())["sections"]
    en = LONG[text]["en"][poem["n"]]
    out = []
    for k, s in enumerate(secs, 1):
        if text == "pattuppattu":
            prev = f"; the section before it: {secs[k - 2]['title']}" if k > 1 else "; it opens the poem"
            head = f"Pattuppāṭṭu {poem['n']}, {en} ({poem['title_ta']}), {len(poem['lines'])} lines"
            whole = "the poem"
        else:
            prev = f"; the section before it: {secs[k - 2]['title']}" if k > 1 else f"; it opens the {LONG[text]['part']}"
            b = block_of(poem, s["start"])
            kind = f"; this part of the kātai is in {b['kind']}" if b and b["kind"] else ""
            if text == "villibharatam":
                vols = {0: "", 1: "first volume", 2: "second volume", 3: "third volume", 4: "fourth volume"}
                head = (f"Villi Bhāratam, Villiputtūrār's Tamil Mahābhārata, " + (f"{vols[poem['vol']]}, " if poem.get("vol") else "")
                        + ("the ciṟappup pāyiram (preface)" if poem["n"] == 0 else f"sarukkam {poem['n']}, {en}")
                        + f" ({poem['title_ta']}), {len(poem['lines'])} lines")
                work = None
            elif text == "tiruvacakam":
                b = block_of(poem, s["start"])
                kind = f"; in {b['kind']}" if b and b["kind"] else ""
                head = (f"Tiruvācakam of Māṇikkavācakar, patikam {poem['n']}, {en} ({poem['title_ta']}), {len(poem['lines'])} lines{kind}"
                        + (f"; sung {poem['notes'][0]}" if poem.get("notes") else ""))
                work = None
            else:
                work = ("Maṇimēkalai, the Tamil epic of Cīttalaic Cāttaṉār, " if text == "manimekalai" else
                    f"Cilappatikāram, the Tamil epic of Iḷaṅkō Aṭikaḷ, {KANTAM[poem['kantam']]}, ")
            if work:
                head = (work + ("the patikam (prologue)" if poem["n"] == 0 else f"kātai {poem['n']}, {en}")
                        + f" ({poem['title_ta']}), {len(poem['lines'])} lines{kind}")
            whole = ("the patikam" if text == "tiruvacakam" else "the sarukkam and in the story of the Mahābhārata" if text == "villibharatam"
                     else "the kātai and in the story of the epic")
        out.append({**{x: poem.get(x) for x in ("tinai_ta", "turai_ta", "poet_ta", "addressed_ta")},
                    **({"poet_ta": LONG[text]["poet_ta"]} if LONG[text].get("poet_ta") else {}),
                    "n": k, "lines": poem["lines"][s["start"] - 1: s["end"]],
                    "label": (f"{head}. "
                              f"Section {k} of {len(secs)}, lines {s['start']}–{s['end']}, about: {s['title']}{prev}. "
                              "Give the translation, literal, modern and explanation for this section only; "
                              f"the explanation says where this section stands in {whole}")})
    return out


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("poems", nargs="+")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--model", default="gemini-3.5-flash")
    ap.add_argument("--text", default="pattuppattu")
    a = ap.parse_args()
    poems = json.loads((ROOT / f"data/build/{a.text}.json").read_text())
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
        if not (ROOT / f"data/ai/{a.text}/sections/{p['n']}.json").exists():
            print(f"{p['n']}: no sections yet, skipped")
            continue
        out = ROOT / f"data/ai/{a.text}/{p['n']}"
        jobs += [G.one(client, a.model, a.text, u, out, sem, stats) for u in units(p, a.text) if not (out / f"{u['n']}.json").exists()]
    await asyncio.gather(*jobs)
    cost = stats["in"] / 1e6 * 1.5 + stats["out"] / 1e6 * 9
    print(f"{stats['ok']} sections saved ({stats['salvaged']} salvaged), {len(stats['failed'])} failed, "
          f"{stats['in']:,} in, {stats['out']:,} out, about ${cost:.2f}, {time.time() - t:.0f}s")
    for f in stats["failed"]:
        print("  failed", f)


if __name__ == "__main__":
    asyncio.run(main())
