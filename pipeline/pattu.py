"""Pattuppāṭṭu's sections as the units the site, the recitation and the timings work on.

A poem is read, recited and translated one section at a time. Each section is a unit
numbered n × 100 + s (poem 2, section 3 is 203), so it fits everywhere a poem number
goes: data/ai/pattuppattu/<n>/<s>.json, the audio file <unit>.mp3, the timings, and the
keys of reviews and approvals.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EN = {1: "Tirumurukāṟṟuppaṭai", 2: "Poruṉarāṟṟuppaṭai", 3: "Ciṟupāṇāṟṟuppaṭai", 4: "Perumpāṇāṟṟuppaṭai",
      5: "Mullaippāṭṭu", 6: "Maturaikkāñci", 7: "Neṭunalvāṭai", 8: "Kuṟiñcippāṭṭu", 9: "Paṭṭiṉappālai", 10: "Malaipaṭukaṭām"}


def sections(n: int) -> list[dict]:
    f = ROOT / f"data/ai/pattuppattu/sections/{n}.json"
    return json.loads(f.read_text())["sections"] if f.exists() else []


def units(poems: list[dict] | None = None) -> list[dict]:
    """Every section of every poem, with its lines, as a poem-like record."""
    poems = poems or json.loads((ROOT / "data/build/pattuppattu.json").read_text())
    out = []
    for p in poems:
        for k, s in enumerate(sections(p["n"]), 1):
            out.append({"n": p["n"] * 100 + k, "poem": p["n"], "s": k, "start": s["start"], "end": s["end"],
                        "title": s["title"], "lines": p["lines"][s["start"] - 1: s["end"]]})
    return out
