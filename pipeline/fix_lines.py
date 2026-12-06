"""Give word splits and glosses to the lines the first AI run left unsplit.

A line is "kept as printed" when the model's separated words did not join back to the printed line
(gemini_poem.salvage); its words then have no glosses. This asks again for those lines only,
with the whole poem for context, and checks the answer the same way. A line that still doesn't
join back is given its printed words as they stand, each with a gloss, so no word is left bare.

    python pipeline/fix_lines.py all --workers 12
    python pipeline/fix_lines.py pattuppattu cilappatikaram
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import gemini_poem as G  # noqa: E402

TEXTS = ["kuruntokai", "purananuru", "narrinai", "ainkurunuru", "akananuru", "patirruppattu",
         "kalittokai", "paripatal", "pattuppattu", "cilappatikaram"]

SCHEMA = {"type": "OBJECT", "properties": {"lines": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "line": {"type": "INTEGER"}, "words": {"type": "ARRAY", "items": G.WORD}}, "required": ["line", "words"]}}},
    "required": ["lines"]}

INSTRUCTIONS = """You are a careful scholar of classical Tamil preparing study material for learners.

You are given a poem with numbered lines and asked for the words of some of its lines only. For each line asked for, list its words separated (pada pirippu): each word in its full form as it would stand alone, with any joining undone (a dropped final u restored, a glide letter removed, a doubled consonant undone where it belongs to the join). The text may be printed divided by metrical feet, so a printed group can hold parts of two words. Keep every word and the word order; do not change spelling otherwise. The separated words, joined again by the regular joining rules, must give back the printed line exactly.
For each word give "surface", its parts (each in its own full form; if unsure give the word as a single part), a dictionary form ("lemma") and a short English gloss for each part, and a short English gloss for the whole word. Work only from the text; no commentators.
Return {"lines": [{"line": <number>, "words": [...]}]} for exactly the lines asked for."""

PRINTED = """For each line asked for, gloss its printed words exactly as printed, one entry per printed word, in order: "surface" is the printed word unchanged, "parts" a single part (the printed word, its dictionary form if it is one word, and its gloss), and "gloss" a short English gloss for the printed word in this line, covering every word it holds. Return {"lines": [{"line": <number>, "words": [...]}]}."""


def files(text: str) -> list[Path]:
    base = ROOT / "data/ai" / text
    return sorted(p for p in base.rglob("*.json") if "sections" not in p.parts)


def source_lines(text: str) -> dict:
    """The printed lines behind every AI file, keyed by its path."""
    if text in ("pattuppattu", "cilappatikaram", "manimekalai", "tiruvacakam", "villibharatam"):
        from pattu import units
        return {ROOT / f"data/ai/{text}/{u['poem']}/{u['s']}.json": u["lines"] for u in units(text=text)}
    ps = json.loads((ROOT / f"data/build/{text}.json").read_text())
    return {ROOT / f"data/ai/{text}/{p['n']}.json": p["lines"] for p in ps}


async def ask(client, model, system, prompt, stats):
    from google.genai import types
    for tries in range(6):
        try:
            r = await client.aio.models.generate_content(
                model=model, contents=prompt,
                config=types.GenerateContentConfig(system_instruction=system, response_mime_type="application/json",
                                                   response_schema=SCHEMA, temperature=0.2))
            u = r.usage_metadata
            if u:
                stats["in"] += u.prompt_token_count or 0
                stats["out"] += (u.candidates_token_count or 0) + (getattr(u, "thoughts_token_count", 0) or 0)
            return {x["line"]: x["words"] for x in json.loads(r.text).get("lines", [])}
        except Exception as e:
            if any(x in str(e) for x in ("429", "RESOURCE_EXHAUSTED", "503", "500", "timed out", "Timeout")):
                await asyncio.sleep(min(60, 5 * 2 ** tries))
                continue
            return {}
    return {}


def glossed(ws: list[dict]) -> bool:
    return all(w.get("gloss") for w in ws if G.nfc(w.get("surface")) != G.GAP)


async def fix(client, model, f: Path, lines: list[str], sem, stats):
    async with sem:
        data = json.loads(f.read_text())
        bad = [i for i, ln in enumerate(data["lines"]) if ln.get("as_printed") and not glossed(ln.get("words") or [])]
        if not bad:
            return
        poem = "\n".join(f"{i + 1}. {l}" for i, l in enumerate(lines))
        todo, last = list(bad), ""
        for attempt in range(2):
            got = await ask(client, model, INSTRUCTIONS,
                            f"The poem:\n{poem}\n\nGive the words of lines {', '.join(str(i + 1) for i in todo)}.{last}", stats)
            still = []
            for i in todo:
                ws = got.get(i + 1) or []
                if ws and G.line_ok(lines[i], [w.get("surface", "") for w in ws]) and glossed(ws):
                    for w in ws:
                        if not G.word_ok(w):
                            w["parts"] = [{"text": w["surface"], "lemma": w["surface"], "gloss": w.get("gloss", "")}]
                            w["split_unverified"] = True
                    data["lines"][i] = {"words": ws}
                    stats["split"] += 1
                else:
                    still.append(i)
            todo = still
            if not todo:
                break
            last = (" Your previous words for lines " + ", ".join(str(i + 1) for i in todo) +
                    " did not join back to the printed lines; check the joins.")
        if todo:   # the printed words as they stand, glossed
            got = await ask(client, model, INSTRUCTIONS + "\n\n" + PRINTED,
                            f"The poem:\n{poem}\n\nGloss the printed words of lines {', '.join(str(i + 1) for i in todo)}.", stats)
            for i in todo:
                printed = lines[i].split()
                ws = got.get(i + 1) or []
                if [G.nfc(w.get("surface")) for w in ws] == [G.nfc(x) for x in printed] and glossed(ws):
                    for w in ws:
                        w["parts"] = [{"text": w["surface"], "lemma": (w.get("parts") or [{}])[0].get("lemma") or w["surface"], "gloss": w["gloss"]}]
                        w["split_unverified"] = True
                    data["lines"][i] = {"words": ws, "as_printed": True}
                    stats["printed"] += 1
                else:
                    stats["left"] += 1
        f.write_text(json.dumps(data, ensure_ascii=False, indent=1))
        stats["files"] = stats.get("files", 0) + 1
        if stats["files"] % 25 == 0:
            print(f"{stats['files']} files, about ${stats['in'] / 1e6 * 1.5 + stats['out'] / 1e6 * 9:.2f}", flush=True)


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("texts", nargs="+")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--model", default="gemini-3.5-flash")
    a = ap.parse_args()
    from google import genai
    client = genai.Client(vertexai=True, project=os.environ["GOOGLE_CLOUD_PROJECT"], location=os.environ.get("GOOGLE_CLOUD_LOCATION", "global"))
    texts = TEXTS if a.texts == ["all"] else a.texts
    stats = {"in": 0, "out": 0, "split": 0, "printed": 0, "left": 0}
    sem = asyncio.Semaphore(a.workers)
    jobs = []
    for t in texts:
        src = source_lines(t)
        for f in files(t):
            if f in src and any(ln.get("as_printed") and not glossed(ln.get("words") or []) for ln in json.loads(f.read_text()).get("lines", [])):
                jobs.append(fix(client, a.model, f, src[f], sem, stats))
    print(f"{len(jobs)} files to fix", flush=True)
    await asyncio.gather(*jobs)
    cost = stats["in"] / 1e6 * 1.5 + stats["out"] / 1e6 * 9
    print(f"lines split and glossed {stats['split']}, glossed as printed {stats['printed']}, still bare {stats['left']}; "
          f"{stats['in']:,} in / {stats['out']:,} out tokens, about ${cost:.2f}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
