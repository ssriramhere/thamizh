"""Cut each Pattuppāṭṭu poem into sections for reading, recitation and translation.

    python pipeline/pattu_sections.py            # all ten; keeps sections already made
    python pipeline/pattu_sections.py 2 6 --redo
    python pipeline/pattu_sections.py --text cilappatikaram

One Gemini request per poem proposes where the poem turns (a new scene, a new
stage of the journey, a new speaker or subject), with each section 20 to 70 lines,
ending where a sentence ends, and a short English title. Tirumurukāṟṟuppaṭai keeps
its six traditional shrine sections and only gets English titles. The sections are
checked (they must cover the poem in order, without gaps or overlaps, within the
length limits) and written to data/ai/pattuppattu/sections/<n>.json, where they can
be edited before the translation is made section by section.

For Cilappatikāram each kātai is cut the same way, and the parts the edition marks by meter
or kind (a run of āciriyam, the closing veṇpās, a kaṭṭurai, the songs) are boundaries no
section may cross; a part shorter than 20 lines is a section of its own.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIN, MAX = 20, 70

SCHEMA = {"type": "OBJECT", "properties": {"sections": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "start": {"type": "INTEGER"}, "end": {"type": "INTEGER"}, "title": {"type": "STRING"}},
    "required": ["start", "end", "title"]}}}, "required": ["sections"]}

INSTRUCTIONS = """You are a careful scholar of classical Tamil. You are given {what}, its lines numbered.
Divide it into sections for readers who will read, hear and study it one section at a time.
- Cut where the poem turns: a new scene, a new stage of the journey, a new subject of description, a new speaker.
- A section must end where a sentence or a clear unit of sense ends, never in the middle of a phrase that runs on.
- Each section is between 20 and 70 lines; aim for 30 to 50.
- The sections cover every line, in order, with no gaps and no overlaps: the first starts at 1, each next one starts after the last ends, the last ends at the final line.
- title: a short plain English title of two to five words, saying what the section is about (for example "The bard's lute", "Reaching the king's gate"). Sentence case, no quotation marks.
Work only from the Tamil text; do not follow any commentator."""


def check(sec: list[dict], n_lines: int, fixed: list[dict] | None, cuts: list[int] | None = None) -> list[str]:
    p = []
    if not sec:
        return ["no sections"]
    if sec[0]["start"] != 1 or sec[-1]["end"] != n_lines:
        p.append(f"the sections must run from line 1 to line {n_lines}")
    for a, b in zip(sec, sec[1:]):
        if b["start"] != a["end"] + 1:
            p.append(f"section starting at {b['start']} must start at {a['end'] + 1}")
    cuts = cuts or []
    starts = {s["start"] for s in sec}
    for c in cuts:
        if c not in starts:
            p.append(f"a section must start at line {c}, where a new part begins")
    for s in sec:
        k = s["end"] - s["start"] + 1
        whole = (s["start"] in cuts or s["start"] == 1) and (s["end"] + 1 in cuts or s["end"] == n_lines)
        if not fixed and not (MIN <= k <= MAX) and s is not sec[-1] and not (whole and k < MIN):
            p.append(f"section {s['start']}–{s['end']} has {k} lines; keep each between {MIN} and {MAX}")
        if not s.get("title", "").strip():
            p.append(f"section {s['start']}–{s['end']} has no title")
    if fixed and [s["start"] for s in sec] != [s["start"] for s in fixed]:
        p.append("keep the given sections exactly; only add titles")
    return p


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("poems", nargs="*", type=int)
    ap.add_argument("--redo", action="store_true")
    ap.add_argument("--text", default="pattuppattu")
    a = ap.parse_args()
    OUT = ROOT / f"data/ai/{a.text}/sections"
    poems = json.loads((ROOT / f"data/build/{a.text}.json").read_text())
    what = ("one long Caṅkam poem from Pattuppāṭṭu" if a.text == "pattuppattu" else
            "one kātai (canto) of Maṇimēkalai, the Tamil epic of Cīttalaic Cāttaṉār" if a.text == "manimekalai" else
            "one kātai (canto) of Cilappatikāram, the Tamil epic of Iḷaṅkō Aṭikaḷ")
    instructions = INSTRUCTIONS.replace("{what}", what)
    from google import genai
    from google.genai import types
    client = genai.Client(vertexai=True, project=os.environ["GOOGLE_CLOUD_PROJECT"],
                          location=os.environ.get("GOOGLE_CLOUD_LOCATION", "global"))
    OUT.mkdir(parents=True, exist_ok=True)
    tin = tout = 0
    for p in poems:
        if a.poems and p["n"] not in a.poems:
            continue
        f = OUT / f"{p['n']}.json"
        if f.exists() and not a.redo:
            continue
        n_lines = len(p["lines"])
        fixed = None
        if p.get("sections"):   # the edition's own sections: keep them, add titles
            st = [s["start"] for s in p["sections"]]
            fixed = [{"start": s, "end": (st[i + 1] - 1 if i + 1 < len(st) else n_lines)} for i, s in enumerate(st)]
        text = "\n".join(f"{i + 1}. {l}" for i, l in enumerate(p["lines"]))
        ask = f"{p['title_ta']}, {n_lines} lines.\n\n{text}\n"
        cuts = [b["start"] for b in p.get("blocks") or [] if b["start"] > 1]
        if cuts:
            parts = p["blocks"]
            ask += ("\nThe edition marks these parts, by meter or kind; a section must not cross from one part into the next, "
                    "and a part shorter than 20 lines is one section by itself: "
                    + "; ".join(f"lines {b['start']}–{(parts[i + 1]['start'] - 1) if i + 1 < len(parts) else n_lines}"
                                + (f" ({b['kind']})" if b["kind"] else "") for i, b in enumerate(parts)))
        if fixed:
            ask += ("\nThis edition already divides the poem into these sections; keep them exactly and give each an English title: "
                    + "; ".join(f"{s['start']}–{s['end']} ({t['title_ta']})" for s, t in zip(fixed, p["sections"])))
        last, got = [], None
        for attempt in range(4):
            for tries in range(6):
                try:
                    r = client.models.generate_content(
                        model="gemini-3.5-flash", contents=ask + (f"\nFix these problems in your previous answer: {last}" if last else ""),
                        config=types.GenerateContentConfig(system_instruction=instructions, response_mime_type="application/json",
                                                           response_schema=SCHEMA, temperature=0.2))
                    break
                except Exception as e:
                    if "429" not in str(e) and "503" not in str(e) or tries == 5:
                        raise
                    time.sleep(10 * 2 ** tries)
            u = r.usage_metadata
            tin += u.prompt_token_count or 0
            tout += (u.candidates_token_count or 0) + (getattr(u, "thoughts_token_count", 0) or 0)
            got = json.loads(r.text)["sections"]
            last = check(got, n_lines, fixed, cuts)
            if not last:
                break
        if last:
            print(f"{p['n']} {p['title_ta']}: not saved, {last[:3]}")
            continue
        if fixed:
            for s, t in zip(got, p["sections"]):
                s["title_ta"] = t["title_ta"]
        f.write_text(json.dumps({"n": p["n"], "sections": got, "model": "gemini-3.5-flash"}, ensure_ascii=False, indent=1))
        print(f"{p['n']} {p['title_ta']}: {len(got)} sections · " + " | ".join(f"{s['start']}–{s['end']} {s['title']}" for s in got))
    print(f"{tin:,} tokens in, {tout:,} out")


if __name__ == "__main__":
    main()
