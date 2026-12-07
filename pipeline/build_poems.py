"""Build the site's data for the Caṅkam anthologies.

    python pipeline/build_poems.py [TEXT ...]

For each text in data/build/<text>.json writes:
  web/data/<text>/index.json   one row per poem: number, first line, poet,
                               tiṇai, speaker or tuṟai (for the list page)
  web/data/<text>/<n>.json     the poem: lines, transliteration, colophon,
                               āciriyappā scan and the AI layers if present
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import reel_fit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.akaval import scan_akaval  # noqa: E402
from engine.kali import scan_kali  # noqa: E402
from engine.paripatal import scan_paripatal  # noqa: E402
from engine.vanci import scan_long  # noqa: E402
from engine.venpa import scan_venpa  # noqa: E402
from engine.tamil import translit  # noqa: E402

TEXTS = {
    "kuruntokai": {"title": "Kuṟuntokai", "ta": "குறுந்தொகை", "printed_feet": True},
    "purananuru": {"title": "Puṟanāṉūṟu", "ta": "புறநானூறு", "printed_feet": False},
    "narrinai": {"title": "Naṟṟiṇai", "ta": "நற்றிணை", "printed_feet": False},
    "ainkurunuru": {"title": "Aiṅkuṟunūṟu", "ta": "ஐங்குறுநூறு", "printed_feet": False},
    "akananuru": {"title": "Akanāṉūṟu", "ta": "அகநானூறு", "printed_feet": False},
    "patirruppattu": {"title": "Patiṟṟuppattu", "ta": "பதிற்றுப்பத்து", "printed_feet": False},
    "kalittokai": {"title": "Kalittokai", "ta": "கலித்தொகை", "printed_feet": False, "meter": "kali"},
    "paripatal": {"title": "Paripāṭal", "ta": "பரிபாடல்", "printed_feet": False, "meter": "pari"},
}
TEXTS["tiruppavai"] = {"title": "Tiruppāvai", "ta": "திருப்பாவை", "printed_feet": False, "meter": "named",
                      "meter_label": "eight-line verses in kalippā rhythm; the etext names no meter"}
TEXTS["tiruvempavai"] = {"title": "Tiruvempāvai", "ta": "திருவெம்பாவை", "printed_feet": False, "meter": "named",
                        "meter_label": "koccakak kalippā in veṇṭaḷai, as the etext's note names it (வெண்டளையான் வந்த இயற்றவிணை கொச்சகக் கலிப்பா)"}
TEXTS["bharatiyar"] = {"title": "Bhāratiyār", "ta": "பாரதியார் பாடல்கள்", "printed_feet": False, "meter": "song"}
# Patiṉeṇkīḻkkaṇakku: the eighteen shorter works, in veṇpā (pipeline/import_tvu_lib.py)
sys.path.insert(0, str(ROOT / "pipeline"))
from import_tvu_lib import WORKS as _KK  # noqa: E402
for _slug, (_lib, _en, _ta, _poet, _t) in _KK.items():
    TEXTS[_slug] = {"title": _en, "ta": _ta, "printed_feet": False, "meter": "kanchi" if _slug == "mudumoli_kanchi" else "venpa"}
# Speakers of the akam poems, as the colophons name them.
SPEAKERS = {
    "தலைவி": "the heroine (talaivi)", "தலைமகள்": "the heroine (talaivi)", "தலைவன்": "the hero (talaivaṉ)",
    "தலைமகன்": "the hero (talaivaṉ)", "தலைன்": "the hero (talaivaṉ)", "தோழி": "her friend (tōḻi)",
    "செவிலி": "the foster-mother (cevili)", "நற்றாய்": "the mother (naṟṟāy)", "பரத்தை": "the courtesan (parattai)",
    "பாங்கன்": "the hero's companion (pāṅkaṉ)", "கண்டோர்": "onlookers (kaṇṭōr)", "பாணன்": "the bard (pāṇaṉ)",
    "அறிவர்": "the wise ones (aṟivar)", "காமக்கிழத்தி": "the concubine (kāmakkiḻatti)",
}


def speaker_en(sp: str) -> str | None:
    for k, v in SPEAKERS.items():
        if sp.startswith(k):
            return v
    return None


def gloss_sync(lines: list[str], ai_lines: list[dict]) -> list[list[list[str]]]:
    """For each printed word (in recitation order, gaps skipped), the AI words it holds,
    as [surface, gloss] pairs. Printed groups and separated words are matched by letters."""
    import difflib
    out = []
    for printed, al in zip(lines, ai_lines):
        pw = [w for w in printed.split() if w != "…"]
        aw = [w for w in al.get("words", []) if w.get("surface") and w["surface"] != "…"]
        ps, as_ = "".join(pw), "".join(w["surface"] for w in aw)
        owner = []                       # which AI word each letter of as_ belongs to
        for i, w in enumerate(aw):
            owner += [i] * len(w["surface"])
        m = {}
        for a, b, n in difflib.SequenceMatcher(None, ps, as_, autojunk=False).get_matching_blocks():
            for k in range(n):
                m[a + k] = b + k
        pos = 0
        for w in pw:
            hit = sorted({owner[m[i]] for i in range(pos, pos + len(w)) if i in m})
            pos += len(w)
            out.append([[aw[i]["surface"], aw[i].get("gloss", "")] for i in hit])
    return out


def cap(s: str) -> str:
    return " ".join(w[:1].upper() + w[1:] for w in s.split())


def first_text(s: str | None) -> str:
    return (s or "").split(";")[0].strip()


# The meters and kinds Cilappatikāram's etext marks on its parts, as the meter tab names them.
CIL_KIND = {
    "நிலைமண்டில ஆசிரியப்பா": "nilaimaṇṭila āciriyappā: every line of four feet",
    "இணைக்குறள் ஆசிரியப்பா": "iṇaikkuṟaḷ āciriyappā: āciriyam with some shorter lines between the first and the last",
    "சிந்தியல் வெண்பாக்கள்": "cintiyal veṇpās: veṇpās of three lines",
    "மயங்கிசைக் கொச்சகக் கலிப்பா": "mayaṅkicaik koccakak kalippā: kali in stanzas of mixed rhythm",
    "கலி வெண்பா": "kaliveṇpā: a long run in veṇpā rhythm",
    "வெண்பா": "veṇpā",
    "கட்டுரை": "kaṭṭurai: the closing summary",
    "நூற் கட்டுரை": "nūṟ kaṭṭurai: the summary that closes the epic",
    "உரைப்பாட்டு மடை": "uraippāṭṭu maṭai: the prose passage that links the songs",
    "கானல் வரி": "kāṉal vari: the songs of the seashore",
}


def long_meter(p: dict, start: int, scan: dict, text: str = "cilappatikaram") -> dict:
    """Cilappatikāram: the meter tab names the part's meter as the etext marks it; the feet are the scanner's
    division of each line, with no checks, since the parts are in different meters."""
    from pattu import block_of
    b = block_of(p, start)
    kind = b["kind"] if b else ""
    if text == "villibharatam":
        name, detail = "viruttam", "verses in viruttam; the library marks no meter by verse"
    elif kind:
        name = CIL_KIND.get(kind, kind)
        detail = f"the etext marks this part as {kind}"
    elif p["title_ta"].endswith("காதை"):
        name, detail = "āciriyappā", "the etext marks no meter here; the kātais are in āciriyam"
    else:
        name, detail = "songs", "the etext marks no meter here"
    return {"meter": name, "checks": [{"name": "meter", "ok": True, "detail": detail}], "lines": scan["lines"]}


def build_long(text: str = "pattuppattu") -> None:
    """A long work, Pattuppāṭṭu or Cilappatikāram: one file per section (unit n × 100 + s, see
    pipeline/pattu.py), each shaped like a poem so the poem page can show it, with the poem's sections
    listed in every file; and an index with one row per poem or kātai."""
    from pattu import KANTAM, LONG, units
    L = LONG[text]
    src = ROOT / f"data/build/{text}.json"
    if not src.exists():
        return
    poems = json.loads(src.read_text())
    tf = ROOT / f"data/build/{text}_timings.json"
    timings = json.loads(tf.read_text()) if tf.exists() else {}
    out = ROOT / f"web/data/{text}"
    out.mkdir(parents=True, exist_ok=True)
    rows, by_poem = [], {}
    for u in units(poems, text):
        by_poem.setdefault(u["poem"], []).append(u)
    for p in poems:
        us = by_poem.get(p["n"], [])
        if not us:
            continue
        epic = text != "pattuppattu"
        try:
            if text in ("tiruvacakam", "villibharatam"):     # verses in many meters: named per part, not scanned
                raise IndexError
            scan = scan_akaval(p["lines"], text == "manimekalai") if epic else scan_long(p["lines"])   # the whole poem, so vañci passages are seen whole
        except IndexError:      # a line the scanner can't cut (a stray mark): show the lines without feet
            scan = {"meter": "", "ok": False, "checks": [], "lines": [[] for _ in p["lines"]]}
        scan.pop("stats", None)
        col = {k: p.get(k) for k in ("tinai", "tinai_ta", "turai_ta", "poet_ta", "addressed_ta", "kantam_ta") if p.get(k)}
        if L.get("poet_ta"):
            col["poet_ta"] = L["poet_ta"]
        if col.get("poet_ta"):
            col["poet_tr"] = cap(translit(first_text(col["poet_ta"])))
        col["title_ta"] = p["title_ta"]
        if epic and p.get("kantam"):
            col["kantam"] = KANTAM[p["kantam"]]
            if p.get("note_ta"):
                col["note_ta"], col["note_en"] = p["note_ta"], p.get("note_en", "")
        secs = [{"s": u["s"], "u": u["n"], "start": u["start"], "end": u["end"], "title": u["title"],
                 "ai": (ROOT / f"data/ai/{text}/{p['n']}/{u['s']}.json").exists()} for u in us]
        head = {"n": p["n"], "title": L["en"][p["n"]], "title_ta": p["title_ta"], "lines": len(p["lines"]), "sections": secs}
        for u in us:
            ai_f = ROOT / f"data/ai/{text}/{p['n']}/{u['s']}.json"
            ai = json.loads(ai_f.read_text()) if ai_f.exists() else None
            if ai:
                ai = {k: ai[k] for k in ("lines", "literal", "translation", "modern", "explanation", "model") if k in ai}
            sl = slice(u["start"] - 1, u["end"])
            part = {"lines": scan["lines"][sl]}
            sc = (long_meter(p, u["start"], part, text) if epic else
                  {**{k: v for k, v in scan.items() if k != "lines"}, "lines": scan["lines"][sl]})
            rec = {"text": text, "n": u["n"], "poem": head, "s": u["s"], "start": u["start"], "title": u["title"],
                   "lines": u["lines"], "tr": [translit(l) for l in u["lines"]], "colophon": col, "scan": sc, "ai": ai}
            t = timings.get(str(u["n"]), {})
            ws = [w for l in u["lines"] for w in l.split() if w != "…"]
            if t.get("male") and t.get("female") and len(t["male"]) == len(ws) == len(t["female"]):
                from timing_fix import smooth
                rec["timing"] = {v: smooth(ws, t[v]) for v in ("male", "female")}
                if ai and len(ai.get("lines", [])) == len(u["lines"]):
                    rec["sync"] = gloss_sync(u["lines"], ai["lines"])
            (out / f"{u['n']}.json").write_text(json.dumps(rec, ensure_ascii=False, separators=(",", ":")))
        rows.append({"n": p["n"], "first": p["title_ta"], "title": L["en"][p["n"]], "poet": col.get("poet_tr", ""),
                     "tinai": p.get("tinai", ""), "tinai_ta": p.get("tinai_ta", ""), "speaker": "",
                     "turai": f"{len(p['lines'])} lines · {len(secs)} sections", "lines": len(p["lines"]),
                     "meter": scan["meter"] if not epic else "", "ai": all(s["ai"] for s in secs), "reel": False,
                     "sections": secs, **({"kantam": KANTAM[p["kantam"]]} if epic and p.get("kantam") else {})})
    (out / "index.json").write_text(json.dumps({"text": text, "title": L["title"], "ta": L["ta"],
                                                "count": len(rows), "poems": rows}, ensure_ascii=False, separators=(",", ":")))
    print(f"{text}: {len(rows)} poems, {sum(len(r['sections']) for r in rows)} sections, "
          f"{sum(s['ai'] for r in rows for s in r['sections'])} with AI layers")


def main() -> None:
    only = set(sys.argv[1:])          # optional: build just these texts
    for text in ("pattuppattu", "cilappatikaram", "manimekalai", "tiruvacakam", "villibharatam"):
        if not only or text in only:
            build_long(text)
    for slug, meta in TEXTS.items():
        if only and slug not in only:
            continue
        src = ROOT / f"data/build/{slug}.json"
        if not src.exists():
            continue
        poems = json.loads(src.read_text())
        tf = ROOT / f"data/build/{slug}_timings.json"
        timings = json.loads(tf.read_text()) if tf.exists() else {}
        out = ROOT / "web/data" / slug
        out.mkdir(parents=True, exist_ok=True)
        rows, with_ai = [], 0
        for p in poems:
            scan = (scan_venpa(p["lines"]) if meta.get("meter") == "venpa" else
                    {"meter": "kuṟaḷ veṇceṉtuṟai, one-line sayings", "ok": True, "checks": [], "lines": []} if meta.get("meter") == "kanchi" else
                    {"meter": "song (icaip pāṭal), sung to a tune rather than scanned by feet", "ok": True, "checks": [], "lines": []} if meta.get("meter") == "song" else
                    {"meter": meta.get("meter_label", ""), "ok": True, "checks": [], "lines": []} if meta.get("meter") == "named" else
                    scan_kali(p["lines"]) if meta.get("meter") == "kali" else
                    scan_paripatal(p["lines"]) if meta.get("meter") == "pari" else scan_akaval(p["lines"], meta["printed_feet"]))
            scan.pop("stats", None)
            ai_f = ROOT / "data/ai" / slug / f"{p['n']}.json"
            ai = json.loads(ai_f.read_text()) if ai_f.exists() else None
            if ai:
                with_ai += 1
                ai = {k: ai[k] for k in ("lines", "literal", "translation", "modern", "explanation", "model") if k in ai}
            col = {k: p.get(k) for k in ("tinai", "tinai_ta", "chapter", "section", "notes", "decad", "section_ta", "subject_ta", "music_ta", "pan_ta", "title_ta", "speaker_ta", "turai_ta", "tukku_ta", "vannam_ta", "poet_ta", "addressed_ta") if p.get(k)}
            if p.get("speaker_ta"):
                col["speaker_en"] = speaker_en(p["speaker_ta"])
            if p.get("poet_ta"):
                col["poet_tr"] = cap(translit(first_text(p["poet_ta"])))
            rec = {"text": slug, "n": p["n"], "lines": p["lines"], "tr": [translit(l) for l in p["lines"]],
                   "colophon": col, "scan": scan, "ai": ai}
            if p.get("source"):
                rec["source"] = p["source"]
            t = timings.get(str(p["n"]), {})
            nwords = sum(1 for l in p["lines"] for w in l.split() if w != "…")
            if t.get("male") and t.get("female") and len(t["male"]) == nwords == len(t["female"]):
                from timing_fix import smooth
                ws = [w for l in p["lines"] for w in l.split() if w != "…"]
                rec["timing"] = {v: smooth(ws, t[v]) for v in ("male", "female")}
                if ai and len(ai.get("lines", [])) == len(p["lines"]):
                    rec["sync"] = gloss_sync(p["lines"], ai["lines"])
            (out / f"{p['n']}.json").write_text(json.dumps(rec, ensure_ascii=False, separators=(",", ":")))
            rows.append({"n": p["n"], "first": p["lines"][0], **({"title_ta": p["title_ta"], "section": p.get("section", "")} if slug == "bharatiyar" else {}), "poet": col.get("poet_tr", ""), "tinai": p.get("tinai", ""),
                         "tinai_ta": p.get("tinai_ta", ""), "speaker": col.get("speaker_en") or translit(p.get("speaker_ta", "")) or "",
                         "turai": cap(translit(first_text(p.get("turai_ta")))) if p.get("turai_ta") else
                                  cap(translit(p["subject_ta"])) if p.get("subject_ta") else
                                  f"{len(p['lines'])} lines" if slug in _KK or slug in ("bharatiyar", "tiruppavai", "tiruvempavai") else "",
                         "lines": len(p["lines"]), "meter": scan["meter"], "ai": bool(ai),
                         **({"chapter": p["chapter"]} if p.get("chapter") and not re.match(r"\d", p["chapter"]) else {}),
                         "reel": reel_fit.fits(p["lines"], (ai or {}).get("translation"), rec.get("timing"))})
        (out / "index.json").write_text(json.dumps({"text": slug, "title": meta["title"], "ta": meta["ta"],
                                                    "count": len(rows), "poems": rows}, ensure_ascii=False, separators=(",", ":")))
        print(f"{slug}: {len(rows)} poems, {with_ai} with AI layers")


if __name__ == "__main__":
    main()
