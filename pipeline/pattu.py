"""The long works, Pattuppāṭṭu and Cilappatikāram, as sections: the units the site, the
recitation and the timings work on.

A poem (or a kātai of the epic) is read, recited and translated one section at a time. Each
section is a unit numbered n × 100 + s (poem 2, section 3 is 203; the epic's patikam is n = 0,
so its sections are 1, 2, …), so it fits everywhere a poem number goes:
data/ai/<text>/<n>/<s>.json, the audio file <unit>.mp3, the timings, and the keys of reviews
and approvals.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EN = {1: "Tirumurukāṟṟuppaṭai", 2: "Poruṉarāṟṟuppaṭai", 3: "Ciṟupāṇāṟṟuppaṭai", 4: "Perumpāṇāṟṟuppaṭai",
      5: "Mullaippāṭṭu", 6: "Maturaikkāñci", 7: "Neṭunalvāṭai", 8: "Kuṟiñcippāṭṭu", 9: "Paṭṭiṉappālai", 10: "Malaipaṭukaṭām"}
CIL = ["Patikam", "Maṅkala vāḻttup pāṭal", "Maṉaiyaṟam paṭutta kātai", "Araṅkēṟṟu kātai",
       "Antimālaic ciṟappucey kātai", "Intira viḻavūr eṭutta kātai", "Kaṭalāṭu kātai", "Kāṉal vari",
       "Vēṉiṟ kātai", "Kaṉāttiṟam uraitta kātai", "Nāṭukāṇ kātai", "Kāṭukāṇ kātai", "Vēṭṭuva vari",
       "Puṟañcēri iṟutta kātai", "Ūrkāṇ kātai", "Aṭaikkalak kātai", "Kolaikkaḷak kātai", "Āycciyar kuravai",
       "Tuṉpa mālai", "Ūrcūḻ vari", "Vaḻakkurai kātai", "Vañciṉa mālai", "Aḻaṟpaṭu kātai", "Kaṭṭurai kātai",
       "Kuṉṟak kuravai", "Kāṭcik kātai", "Kālkōṭ kātai", "Nīrppaṭaik kātai", "Naṭukaṟ kātai", "Vāḻttuk kātai",
       "Varantaru kātai"]
MANI = ["Patikam", "Viḻāvaṟai kātai", "Ūralar uraitta kātai", "Malarvaṉam pukka kātai", "Paḷikkaṟai pukka kātai",
        "Maṇimēkalā teyvam vantu tōṉṟiya kātai", "Cakkaravāḷak kōṭṭam uraitta kātai", "Tuyileḻuppiya kātai",
        "Maṇipallavattut tuyaruṟṟa kātai", "Paḻampiṟappu uṇarnta kātai", "Mantiram koṭutta kātai", "Pāttiram peṟṟa kātai",
        "Aṟavaṇart toḻuta kātai", "Āputtiraṉ tiṟam aṟivitta kātai", "Āputtiraṉ kai pāttiram eytiya kātai",
        "Pāttiram koṇṭu piccai pukka kātai", "Ātirai piccaiyiṭṭa kātai", "Ulaka aṟavi pukka kātai",
        "Utayakumaraṉ ampalam pukka kātai", "Ciṟaikkōṭṭam aṟakkōṭṭam ākkiya kātai", "Utayakumaraṉaik Kāñcaṉaṉ vāḷāl eṟinta kātai",
        "Kantiṟpāvai varuvatu uraitta kātai", "Ciṟai cey kātai", "Ciṟai viṭu kātai", "Āputtiraṉ nāṭu aṭainta kātai",
        "Āputtiraṉōṭu Maṇipallavam aṭainta kātai", "Vañci mānakar pukka kātai", "Camayak kaṇakkar tam tiṟam kēṭṭa kātai",
        "Kacci mānakar pukka kātai", "Tavattiṟam pūṇṭu tarumam kēṭṭa kātai", "Pavattiṟam aṟukeṉap pāvai nōṟṟa kātai"]
KANTAM = {1: "Pukārk kāṇṭam", 2: "Maturaik kāṇṭam", 3: "Vañcik kāṇṭam"}
LONG = {
    "pattuppattu": {"title": "Pattuppāṭṭu", "ta": "பத்துப்பாட்டு", "en": EN, "part": "poem"},
    "manimekalai": {"title": "Maṇimēkalai", "ta": "மணிமேகலை", "en": dict(enumerate(MANI)), "part": "kātai",
                    "poet_ta": "சீத்தலைச் சாத்தனார்"},
    "tiruvacakam": {"title": "Tiruvācakam", "ta": "திருவாசகம்", "en": {}, "part": "patikam", "poet_ta": "மாணிக்கவாசகர்"},
    "villibharatam": {"title": "Villi Bhāratam", "ta": "வில்லி பாரதம்", "en": {}, "part": "sarukkam", "poet_ta": "வில்லிபுத்தூரார்"},
    "cilappatikaram": {"title": "Cilappatikāram", "ta": "சிலப்பதிகாரம்", "en": dict(enumerate(CIL)), "part": "kātai",
                       "poet_ta": "இளங்கோ அடிகள்"},
}


def _names() -> None:
    """English (transliterated) names for the works whose part titles are only in Tamil."""
    import sys
    sys.path.insert(0, str(ROOT))
    from engine.tamil import translit
    for text in ("tiruvacakam", "villibharatam"):
        f = ROOT / f"data/build/{text}.json"
        if f.exists():
            for p in json.loads(f.read_text()):
                t = translit(p["title_ta"].split(" - ")[0]).strip()
                LONG[text]["en"][p["n"]] = t[:1].upper() + t[1:]


_names()


def poems(text: str = "pattuppattu") -> list[dict]:
    return json.loads((ROOT / f"data/build/{text}.json").read_text())


def sections(n: int, text: str = "pattuppattu") -> list[dict]:
    f = ROOT / f"data/ai/{text}/sections/{n}.json"
    return json.loads(f.read_text())["sections"] if f.exists() else []


def units(ps: list[dict] | None = None, text: str = "pattuppattu") -> list[dict]:
    """Every section of every poem, with its lines, as a poem-like record."""
    ps = ps or poems(text)
    out = []
    for p in ps:
        for k, s in enumerate(sections(p["n"], text), 1):
            out.append({"n": p["n"] * 100 + k, "poem": p["n"], "s": k, "start": s["start"], "end": s["end"],
                        "title": s["title"], "lines": p["lines"][s["start"] - 1: s["end"]]})
    return out


def block_of(p: dict, line: int) -> dict | None:
    """The block (meter or kind) a line of the epic stands in."""
    got = None
    for b in p.get("blocks") or []:
        if b["start"] <= line:
            got = b
    return got
