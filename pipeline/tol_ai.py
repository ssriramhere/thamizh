"""Translation, explanation and an example for each Tolkāppiyam sūtra.

    python pipeline/tol_ai.py pilot          # 30 sūtras across the three books
    python pipeline/tol_ai.py all --workers 16

Writes data/ai/tolkappiyam/<iyal>/<n>.json. The example is either a line from a poem on the
site, which is checked against that poem's text (the quoted words must stand in the line
given), or an illustration: Tamil made up to show the rule, labelled as such. A cited line
that fails the check is replaced by asking for an illustration.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import random
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/ai/tolkappiyam"
TEXTS = {"kuruntokai": "Kuṟuntokai", "narrinai": "Naṟṟiṇai", "ainkurunuru": "Aiṅkuṟunūṟu", "akananuru": "Akanāṉūṟu",
         "purananuru": "Puṟanāṉūṟu", "patirruppattu": "Patiṟṟuppattu", "kalittokai": "Kalittokai", "paripatal": "Paripāṭal"}

SCHEMA = {"type": "OBJECT", "properties": {
    "translation": {"type": "STRING"},
    "explanation": {"type": "STRING"},
    "example": {"type": "OBJECT", "properties": {
        "kind": {"type": "STRING", "enum": ["poem", "illustration"]},
        "text": {"type": "STRING"}, "n": {"type": "INTEGER"}, "line": {"type": "INTEGER"},
        "tamil": {"type": "STRING"}, "note": {"type": "STRING"}},
        "required": ["kind", "tamil", "note"]}},
    "required": ["translation", "explanation", "example"]}

INSTRUCTIONS = """You are a careful scholar of Tamil grammar preparing study material on the Tolkāppiyam for learners who read English.

For the sūtra given, return JSON with:
- translation: a plain English rendering of the sūtra, close to its words, with any term left in Tamil glossed in brackets once.
- explanation: two or three sentences on what the rule says and what it governs, for a learner. Work from the sūtra itself and the sūtras around it; do not name or quote commentators, and where the sense is disputed say only that it is read in more than one way.
- example: one example of the rule at work, with kind "illustration": tamil (a short Tamil example made to show the rule: for letters, sounds, joining and word forms a form such as மரம் + கிளை = மரக்கிளை; for rules on poetry, a short phrase or the terms the rule names) and note (one or two sentences, in English, on how it shows the rule; for rules on poetry, describe the kind of poem or situation the rule covers). Do not quote lines from poems: quotations cannot be checked here.
"""


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "").replace(" ", "").strip()


_CORPUS = None


def corpus() -> list[tuple[str, int, int, str]]:
    global _CORPUS
    if _CORPUS is None:
        _CORPUS = []
        for t in TEXTS:
            for p in json.loads((ROOT / f"data/build/{t}.json").read_text()):
                for i, l in enumerate(p["lines"]):
                    _CORPUS.append((t, p["n"], i + 1, nfc(l)))
    return _CORPUS


def find_anywhere(ex: dict) -> bool:
    """The quoted words may stand in another line or poem than the one given: cite where they are."""
    q = nfc(ex.get("tamil"))
    if len(q) < 8:
        return False
    hits = [(t, n, i) for t, n, i, l in corpus() if q in l]
    if len(hits) != 1:
        return False
    ex["text"], ex["n"], ex["line"] = hits[0]
    return True


def check_poem(ex: dict) -> str | None:
    """None if the quoted words stand in that line of that poem; otherwise why not."""
    t, n, ln = ex.get("text"), ex.get("n"), ex.get("line")
    if t not in TEXTS or not n or not ln:
        return "the citation is incomplete"
    f = ROOT / f"web/data/{t}/{n}.json"
    if not f.exists():
        return f"{TEXTS[t]} has no poem {n} on the site"
    lines = json.loads(f.read_text())["lines"]
    if not 1 <= ln <= len(lines):
        return f"{TEXTS[t]} {n} has {len(lines)} lines"
    q, have = nfc(ex.get("tamil")), nfc(lines[ln - 1])
    if not q or q not in have:
        near = [i + 1 for i, l in enumerate(lines) if q and q in nfc(l)]
        if near:
            ex["line"] = near[0]
            return None
        return "the words are not in that line"
    return None


async def ask(client, model, prompt, stats):
    from google.genai import types
    for tries in range(6):
        try:
            r = await client.aio.models.generate_content(
                model=model, contents=prompt,
                config=types.GenerateContentConfig(system_instruction=INSTRUCTIONS, response_mime_type="application/json",
                                                   response_schema=SCHEMA, temperature=0.2))
            u = r.usage_metadata
            if u:
                stats["in"] += u.prompt_token_count or 0
                stats["out"] += (u.candidates_token_count or 0) + (getattr(u, "thoughts_token_count", 0) or 0)
            return json.loads(r.text)
        except Exception as e:
            if any(x in str(e) for x in ("429", "RESOURCE_EXHAUSTED", "503", "500", "timed out", "Timeout")):
                await asyncio.sleep(min(60, 5 * 2 ** tries))
                continue
            return None
    return None


async def one(client, model, chap, k, sem, stats):
    s = chap["sutras"][k]
    out = OUT / str(chap["iyal"]) / f"{s['n']}.json"
    if out.exists():
        return
    async with sem:
        around = lambda j: " / ".join(chap["sutras"][j]["lines"]) if 0 <= j < len(chap["sutras"]) else ""
        prompt = (f"Tolkāppiyam, {chap['book_tr']} ({chap['book_en']}), chapter {chap['n']}: {chap['tr']} ({chap['ta']}, {chap['en']}).\n"
                  + (f"The sūtra before it: {around(k - 1)}\n" if k else "")
                  + f"\nThe sūtra, number {s['n']}:\n" + "\n".join(s["lines"]) + "\n"
                  + (f"\nThe sūtra after it: {around(k + 1)}\n" if around(k + 1) else ""))
        data = await ask(client, model, prompt, stats)
        if not data:
            stats["failed"] += 1
            return
        ex = data.get("example") or {}
        if ex.get("kind") == "poem":
            why = check_poem(ex)
            if why and find_anywhere(ex):
                why = None
            if why:
                stats.setdefault("missed", []).append(ex.get("tamil"))
                stats["recheck"] += 1
                again = await ask(client, model, prompt + f"\nYour example line could not be found ({why}). Give an illustration instead.", stats)
                if again and (again.get("example") or {}).get("kind") == "illustration":
                    data["example"] = again["example"]
                else:
                    data["example"] = None
            else:
                stats["cited"] += 1
        data["model"] = model
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, ensure_ascii=False, indent=1))
        stats["ok"] += 1


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=["pilot", "all"])
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--model", default="gemini-3.5-flash")
    a = ap.parse_args()
    from google import genai
    client = genai.Client(vertexai=True, project=os.environ["GOOGLE_CLOUD_PROJECT"], location=os.environ.get("GOOGLE_CLOUD_LOCATION", "global"))
    chaps = json.loads((ROOT / "data/build/tolkappiyam.json").read_text())
    jobs = [(c, k) for c in chaps for k in range(len(c["sutras"]))]
    if a.which == "pilot":
        random.seed(7)
        jobs = [j for b in ("eluttu", "col", "porul") for j in random.sample([x for x in jobs if x[0]["book"] == b], 10)]
    stats = {"in": 0, "out": 0, "ok": 0, "failed": 0, "cited": 0, "recheck": 0}
    sem = asyncio.Semaphore(a.workers)
    await asyncio.gather(*[one(client, a.model, c, k, sem, stats) for c, k in jobs])
    cost = stats["in"] / 1e6 * 1.5 + stats["out"] / 1e6 * 9
    for m in stats.get("missed", [])[:10]:
        print("  not found:", m)
    print(f"{stats['ok']} written, {stats['failed']} failed; poem lines cited and checked {stats['cited']}, "
          f"citations replaced {stats['recheck']}; about ${cost:.2f} (${cost / max(1, len(jobs)):.4f} a sūtra)", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
