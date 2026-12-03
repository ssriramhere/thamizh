"""Import Caṅkam anthologies from Project Madurai etexts.

    python pipeline/import_pm.py SRC_DIR [TEXT ...]

Reads pm0110.html (Kuṟuntokai), pm0057.html (Puṟanāṉūṟu) and pm0296.html (Naṟṟiṇai) and writes
data/build/<text>.json: one record per poem with its number, lines, tiṇai,
tuṟai or speaker, poet, and (Puṟanāṉūṟu) the person addressed. The modern
titles of the Puṟanāṉūṟu poems and the editor's notes are dropped, and so is
the editorial punctuation, so the poem is shown as the words alone.

The header page of each etext is copied unchanged to
data/sources/projectmadurai/, as Project Madurai's terms ask.
"""
from __future__ import annotations

import html
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TINAI = {"குறிஞ்சி": "kuṟiñci", "முல்லை": "mullai", "மருதம்": "marutam", "நெய்தல்": "neytal", "பாலை": "pālai"}
PURAM = {"வெட்சி": "veṭci", "கரந்தை": "karantai", "வஞ்சி": "vañci", "காஞ்சி": "kāñci", "உழிஞை": "uḻiñai",
         "நொச்சி": "nocci", "தும்பை": "tumpai", "வாகை": "vākai", "பாடாண்": "pāṭāṇ", "பொதுவியல்": "potuviyal",
         "கைக்கிளை": "kaikkiḷai", "பெருந்திணை": "peruntiṇai", "நொட்சி": "nocci", "வஞ்சியும்": "vañci"}


def text_of(path: Path) -> str:
    s = path.read_text(encoding="utf-8-sig", errors="replace")
    s = re.sub(r"<(style|script|head)\b.*?</\1>", "", s, flags=re.I | re.S)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</p>", "\n", s, flags=re.I)
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    s = s.replace("\r\n", "\n").replace("\r", "\n").replace(" ", " ")
    return unicodedata.normalize("NFC", s)


def header(t: str, start: str) -> str:
    return t[: t.find(start)].strip() + "\n"


def bare(line: str) -> str:
    """The words of a line without editorial punctuation."""
    line = line.replace("·", "ஃ")                          # the etext writes āytam as a middle dot
    line = re.sub(r"[`_¨¦¡]", "", line)                     # stray marks from the etext's old encoding
    line = re.sub(r"(?:\.\s*){3,}|\?{3,}", " … ", line)   # gaps in the manuscript
    line = re.sub(r"[;:!?,.\"'“”‘’()\[\]—–-]", " ", line)
    return re.sub(r"\s+", " ", line).strip()


def kuruntokai(t: str) -> list[dict]:
    body = t[t.find("\n1. "):]
    poems = []
    for m in re.finditer(r"\n(\d{1,3})\.\s+(\S+)\s*-\s*([^\n]+?)\s*\n(.*?)\n\s*-\s*([^\n]+?)\s*(?=\n)", body, re.S):
        n, tinai, speaker, verse, poet = m.groups()
        lines = [bare(x) for x in verse.strip().split("\n") if bare(x)]
        poems.append({"n": int(n), "tinai": TINAI.get(tinai, tinai), "tinai_ta": tinai,
                      "speaker_ta": speaker.strip(), "poet_ta": poet.strip().rstrip("."), "lines": lines})
    return poems


KEYS = {"பாடியவர்": "poet_ta", "பாடியவன்": "poet_ta", "பாடியோர்": "poet_ta", "பாடினோர்": "poet_ta",
        "பாடப்பட்டோன்": "addressed_ta", "பாடப்பட்டோர்": "addressed_ta", "திணை": "tinai_ta",
        "துறை": "turai_ta", "சிறப்பு": None, "குறிப்பு": None}
KEY_RE = "|".join(KEYS)


def purananuru(t: str) -> list[dict]:
    body = t[t.find("\n1."):]
    body = body[: body.find("This page was first put up")]
    # Find each number in order, so a number inside a note can't start a poem.
    marks, pos = [], 0
    for n in range(1, 401):
        m = re.compile(r"\n[ \t]*%d[ \t]*\.[^\n]*" % n).search(body, pos)
        if m:
            marks.append((n, m))
            pos = m.end()
    poems = []
    for i, (n, m) in enumerate(marks):
        chunk = body[m.end(): marks[i + 1][1].start() if i + 1 < len(marks) else len(body)]
        rec = {"n": n, "lines": []}
        rows = [x.strip().replace("பாடப் பட்டோ", "பாடப்பட்டோ").replace("பாடப்பாட்டோ", "பாடப்பட்டோ")
                for x in chunk.split("\n")]
        while rows and not rows[0]:
            rows.pop(0)
        first_blank = rows.index("") if "" in rows else len(rows)
        keyline = lambda r: re.match(r"(%s)\s*([:;]|\s+(%s)|\s*$)" % (KEY_RE, KEY_RE), r)
        last_key = max([i for i in range(first_blank) if keyline(rows[i])], default=-1)
        i = last_key + 1
        for r in rows[: last_key + 1]:
            for k, v in re.findall(r"(%s)\s*[:;]\s*(.*?)(?=\s+(?:%s)\s*[:;]|$)" % (KEY_RE, KEY_RE), r):
                if KEYS[k]:
                    rec[KEYS[k]] = re.sub(r"\s+", " ", re.split(r"['‘“(\[]", v)[0]).strip().rstrip(".;").strip()
        cont = last_key >= 0 and not rows[last_key].endswith((".", ")", "]"))
        while i < first_blank and rows[i]:
            r = rows[i]
            if r[0] in "([" or (cont and (len(r.split()) > 7 or "'" in r or "’" in r)):
                cont = not r.endswith((".", ")", "]", ")."))
                i += 1
                continue
            if cont and ". " in r and not r.endswith("."):
                rows[i] = r.rsplit(". ", 1)[1]       # the note ends mid-line and the poem starts after it
            elif cont and r.endswith("."):
                i += 1
                cont = False
                continue
            break
        for r in rows[i:]:
            if bare(r) and not re.fullmatch(r"புறநானூறு முற்றும்\.?", r) and not re.match(r"\d+\s+\d+\s+கிடைத்தில", bare(r)):
                rec["lines"].append(bare(r))
        while rec["lines"] and rec["lines"][-1] == "…":
            rec["lines"].pop()
        if "tinai_ta" in rec:
            first = re.match(r"[஀-௿]+", rec["tinai_ta"])
            first = first.group(0) if first else rec["tinai_ta"]
            rec["tinai"] = PURAM.get(first, first)
        if rec["lines"]:
            poems.append(rec)
    return poems


NARR_KUTRU = re.compile(r"தலைமகன்|தலைமகள்|தலைமக|தலைவன்|தலைவி|தோழி|செவிலி|நற்றாய்|பரத்தை|பாங்க|பாண|கண்டோர்|சொல்லிய|"
                        r"கூறிய|கடாயது|வினை|பொருள்வயின்|வரைவு|செறிப்பு|போக்கு|சிறைப்புற|மனை|கிழத்தி|அறத்தொடு|ஆற்றா|வாயில்|"
                        r"என்பது|நெஞ்சிற்கு|இடைச்சுர|பிரிவு|பிரிந்த|குறி|மலிந்தது|ஆம்$|உரைத்தது|இயது$|யது$")
AKAVAL_END = re.compile(r"(ே|ோ|ீ|ாய்|ை|ென்|ஏ|ஓ|ஈ|ஐ)$")


def narr_line(r: str) -> str:
    """A Naṟṟiṇai line: drop the margin's line number and repair the etext's ௌ for ெளி."""
    r = re.sub(r"\s+\d{1,2}\s*$", "", r).replace("ௌ¢", "ெளி")
    r = re.sub(r"தௌ\s*ளி", "தெள்ளி", r)                                  # தௌளிதின் = தெள்ளிதின்
    r = re.sub(r"ௌ\s+(?=[க-ஹ]்)", "ெளி", r)              # தௌ ர்ப்ப = தெளிர்ப்ப
    r = re.sub(r"தௌ\s+(?=(?:தல்|வே)(?:\s|$))", "தெளி", r)               # தௌ தல் = தெளிதல்
    r = re.sub(r"தௌ(?=[\sவ]|$)", "தெளி", r)                         # தௌ மணி = தெளி மணி
    return bare(r)


def narrinai(t: str) -> list[dict]:
    """Each poem is headed "n tiṇai - poet"; after the poem comes its kūṟṟu (who speaks, and when),
    with no break between them. The poem ends on an āciriyappā ending (ஏ, ஓ ...) at line 8 to 13,
    preferring the place where the next line reads as kūṟṟu."""
    body = t[t.find("\nநூல்\n"):t.find("நற்றிணை முற்றும்")]
    heads = list(re.finditer(r"\n[ \t]*(\d{1,3})[ \t]*[.\-]?[ \t]*(குறிஞ்சி|முல்லை|மருதம்|நெய்தல்|பாலை)[ \t]*(\(\?\))?"
                             r"[ \t]*(?:-[ \t]*([^\n]*))?", body))
    poems = []
    for i, m in enumerate(heads):
        blk = body[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(body)]
        if "\n234" in blk:                       # 234 is lost; the etext offers guesses after 233
            blk = blk[:blk.find("\n234")]
        rows = [r.strip() for r in blk.split("\n") if r.strip()]
        poet = m.group(4).strip().rstrip(".") if m.group(4) and m.group(4).strip() else None
        if rows and rows[0].startswith("="):
            poet = rows.pop(0).lstrip("= ").strip()
        ends = [j for j in range(len(rows)) if AKAVAL_END.search(narr_line(rows[j]))]
        good = [j for j in ends if 7 <= j <= 12 and (j == len(rows) - 1 or NARR_KUTRU.search(rows[j + 1]))]
        end = good[0] if good else ([j for j in ends if 7 <= j <= 12] or [len(rows) - 1])[-1]
        rec = {"n": int(m.group(1)), "tinai": TINAI[m.group(2)], "tinai_ta": m.group(2),
               "lines": [narr_line(r) for r in rows[:end + 1] if narr_line(r)]}
        kutru = " ".join(rows[end + 1:]).strip()
        if kutru:
            rec["speaker_ta"] = kutru
        if poet and poet not in ("(?)", "?"):
            rec["poet_ta"] = poet
        if m.group(3):
            rec["tinai_doubt"] = True
        poems.append(rec)
    return poems



# Kalittokai (pmuni0221): 150 poems in kalippā, an invocation and five sections,
# one per tiṇai, each attributed by tradition to one poet.
KALI_SECTIONS = [(2, 36, "pālai", "பாலை", "பெருங்கடுங்கோன்", "பாலைக்கலி"), (37, 65, "kuṟiñci", "குறிஞ்சி", "கபிலர்", "குறிஞ்சிக்கலி"),
                 (66, 100, "marutam", "மருதம்", "மருதன் இளநாகனார்", "மருதக்கலி"),
                 (101, 117, "mullai", "முல்லை", "சோழன் நல்லுருத்திரன்", "முல்லைக்கலி"),
                 (118, 150, "neytal", "நெய்தல்", "நல்லந்துவனார்", "நெய்தற்கலி")]


def kalittokai(t: str) -> list[dict]:
    body = t[t.find("கடவுள் வாழ்த்து"):]
    body = body[: body.find("கலித்தொகை  முற்றும்")]
    marks, pos = [], 0
    for n in range(1, 151):              # in order, so a stray number inside a poem can't start one
        m = re.compile(r"\n[ \t]*%d[ \t]*\n" % n).search(body, pos)
        marks.append(m)
        pos = m.end()
    poems = []
    for i, m in enumerate(marks):
        chunk = body[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(body)]
        lines = []
        for l in chunk.split("\n"):
            l = l.strip()
            if not l or re.match(r"^(\S+வது\s*:|ஆசிரியர்\s*:)", l) or re.fullmatch(r"\d+", l):
                continue
            l = bare(l)
            if l:
                lines.append(l)
        p = {"n": i + 1, "lines": lines}
        for a, b, tin, tin_ta, poet, sec in KALI_SECTIONS:
            if a <= p["n"] <= b:
                p.update({"tinai": tin, "tinai_ta": tin_ta, "poet_ta": poet, "section_ta": sec})
        if p["n"] == 1:
            p["section_ta"] = "கடவுள் வாழ்த்து"
        poems.append(p)
    return poems



# Paripāṭal (pmuni0087)
PARI_HEADINGS = {   # editor's headings printed in plain type, not italic or bold
    "உருவமும் உணவும் வெளிப்பாடும்", "உலகு உயிர்களின் தோற்றமும் நிலைபேறும் ஒடுக்கமும்",
    "புதுப் புனலாட முற்படும் மகளிரது செயல்", "வையையின் கரை உடைதலும் ஊரார்கிளர்ந்து எழுதலும்",
    "தலைமகன் சூளும் தலைவி விலகலும்", "தாம் செய்யும் பூசையில் யானையின் மிச்சிலை உண்ணுதல்",
    "பரத்தையை நோக்கி உரைத்தல்", "வையை நீர் மலர்களுடன் வந்து கூடல் மதிலின்", "கருங்கை வழியே பாயும் காட்சி", "வடிவு வேற்றுமையும் பெயர் வேற்றுமையும்"}
PARI_JOINS = {(5, "நின் நிழல்")}   # a verse line the etext breaks in two
def paripatal(raw_html: str) -> list[dict]:
    """Paripāṭal (pmuni0087): the 22 surviving songs. The etext sets the editor's section
    headings and notes in italics or bold among the verse; those are left out (a few verse
    lines that are also italic keep their verse punctuation), and the rest are listed above.
    The fragments that follow (Paripāṭal tiraṭṭu) are not imported."""
    def _it(m):   # editor's headings and notes are italic, but a few verse lines are too; those carry verse punctuation
        body=re.sub(r'<[^>]+>','',m.group(1)).strip()
        return m.group(1) if re.search(r'[;!]|,\s*$|-{2}\s*$',body) and '\n' not in body.strip() else '\n'
    s=re.sub(r'<i>((?:(?!</?i>).){0,400}?)</i>',_it,raw_html,flags=re.S|re.I)
    s=re.sub(r'<b>((?:(?!</?b>).){0,400}?)</b>',lambda m: m.group(1) if re.search(r'\d+\.\s*\S',m.group(1)) else '\n',s,flags=re.S|re.I)   # bold headings, except the poem's own
    s=re.sub(r"<(style|script|head)\b.*?</\1>","",s,flags=re.I|re.S)
    s=re.sub(r"<br\s*/?>","\n",s,flags=re.I); s=html.unescape(re.sub(r"<[^>]+>","",s)).replace('\r','')
    hs=list(re.finditer(r'\n[ \t]*(\d{1,2})\.[ \t]*(\S+)[ \t]*\n',s))
    i22=[i for i,h in enumerate(hs) if h.group(1)=='22'][0]
    end=hs[i22+1].start()                       # the fragments (tiraṭṭu) number from 1 again
    heads=hs[:i22+1]
    out=[]
    for k,h in enumerate(heads):
        seg=s[h.end(): heads[k+1].start() if k+1<len(heads) else end].split('\n------')[0]
        col={}; lines=[]; nums=[]; inparen=False
        for l in seg.split('\n'):
            t=l.strip()
            if not t: continue
            if '::' in t:
                a,b=[x.strip() for x in t.split('::',1)]; col[a]=b; continue
            if t.startswith('(') or inparen:
                inparen = not t.rstrip(' .').endswith(')'); continue
            if t in ('கடவுள் வாழ்த்து',): continue
            m=re.search(r'\s(\d{1,3})\s*$',t)
            if m: t=t[:m.start()]
            b=bare(t)
            if b in PARI_HEADINGS: continue
            if b and lines and (int(h.group(1)), lines[-1][0]) in PARI_JOINS:
                lines[-1][0] += ' ' + b; continue
            if b:
                lines.append([b,t,int(m.group(1)) if m else None])
        # plain-text headings left over: between two numbered lines, set aside as many extra
        # lines as the numbering shows, choosing those without punctuation and with fewest words
        idx=[i for i,x in enumerate(lines) if x[2]]
        drop=set()
        def pick(lo,hi,excess):
            cand=[i for i in range(lo,hi) if not lines[i][2] and not re.search(r'[,;:!?‘’\'"_.\-]',lines[i][1])]
            cand.sort(key=lambda i: len(lines[i][0].split()))
            return cand[:max(0,excess)]
        if idx:
            pass
            for a,b in zip(idx,idx[1:]):
                pass
        kept=[x for i,x in enumerate(lines) if i not in drop]
        nums=[(c+1,x[2]) for c,x in enumerate(kept) if x[2]]
        poet = col.get('பாடியவர்')
        rec = {'n': int(h.group(1)), 'lines': [x[0] for x in kept], 'subject_ta': h.group(2)}
        if poet and poet != 'தெரியவில்லை':
            rec['poet_ta'] = poet
        for k_, key in (('இசையமைத்தவர்', 'music_ta'), ('பண்', 'pan_ta')):
            if col.get(k_) and col[k_] not in ('தெரியவில்லை', 'பெயர் அறியப்படவில்லை'):
                rec[key] = re.sub(r'\s*இசை$', '', col[k_])
        out.append(rec)
    return out


# Patiṟṟuppattu (pmuni0038): eight surviving decads (2–9), poems 11–90, each with
# a colophon of title, tuṟai, tūkku and vaṇṇam. The etext writes ரி with letters
# left from its old encoding (புணா஢ for புணரி), and marks letters it restored at a
# word join with parentheses (வளிபாய்ந்(து)); both are undone here. The decad
# prologues (patikam) are later additions and are not imported.
PATT_DECAD = re.compile(r"\n\s*(இ ர ண் டா ம்|மூ ன் றா ம்|நா ன் கா ம்|ஐ ந் தா ம்|ஆ றா ம்|ஏ ழா ம்|எ ட் டா ம்|ஒ ன் ப தா ம்)\s+ப த் து")
PATT_COL = re.compile(r"^\s*(துறை|வண்ணம்|தூக்கு|பெயர்)\s*[-:]")
PATT_KINGS = {"இமையவரம்பன் நெடுஞ்சேரலாதனைக்": "இமையவரம்பன் நெடுஞ்சேரலாதன்",
              "பல்யானைச் செல்கெழு குட்டுவனைப்": "பல்யானைச் செல்கெழு குட்டுவன்",
              "ஆடுகோட் பாட்டுச் சேரலாதனை": "ஆடுகோட் பாட்டுச் சேரலாதன்",
              "செல்வக்கடுங்கோ வாழிஆதனைக்": "செல்வக்கடுங்கோ வாழியாதன்"}


def _ri(t: str) -> str:
    return (t.replace("஡஢", "ரி").replace("ோ஢", "ேரி").replace("ொ஢", "ெரி")
             .replace("ா஢", "ரி").replace("஡ண", "ரீ")
             .replace("ோணஇ", "ேரீஇ").replace("ொணஇ", "ெரீஇ").replace("ாணஇ", "ரீஇ"))   # ரீ written ாண, before the இ of ரீஇ


def _unparen(line: str) -> str:
    return re.sub(r"\(\s*([஀-௿]+)\s*\)", r"\1", line)


def _au(s: str) -> str:
    """ெ + ள written for ௌ (பெளவம் for பௌவம்)."""
    return re.sub(r"ெள(?=[வத])", "ௌ", s)


def patirruppattu(t: str) -> list[dict]:
    t = _ri(t)
    poems = []
    ds = list(PATT_DECAD.finditer(t))
    for di, dm in enumerate(ds):
        seg = t[dm.end(): ds[di + 1].start() if di + 1 < len(ds) else len(t)]
        king = re.search(r"பாடப்பட்டோ\s*ன்:\s*([^\n]+)", seg)
        poet = re.search(r"பாடியவர்:\s*([^\n]+)", seg)
        parts = re.split(r"\n\s*பாட்டு\s*-\s*(\d+)\s*\n", seg)
        for k in range(1, len(parts), 2):
            n, body = int(parts[k]), parts[k + 1].split("\n")
            lines, i = [], 0
            for i, l in enumerate(body):
                l = l.strip()
                if PATT_COL.match(l):
                    break
                if not l or set(l) <= set("~ "):
                    continue
                l = re.sub(r"\s+\d+\s*$", "", l).replace("*", "")
                end = bool(re.search(r"[஀-௿]\.\s*$", l))   # a row of dots is a gap, not the end
                l = _au(bare(_unparen(l)))
                if l:
                    lines.append(l)
                if end:
                    break
            col = "\n".join(body[i:i + 20])

            def cf(key):
                m = re.search(r"(?m)^\s*" + key + r"\s*[-:]\s*([^\n]+)", col)
                return re.sub(r"\s+", " ", _unparen(re.sub(r"\s*\(\s*(?:அடி\s*)?\d+\s*\)\s*$", "", m.group(1)))).strip() if m else None
            k_ = king.group(1).strip() if king else None
            poems.append({"n": n, "lines": lines, "decad": di + 2, "title_ta": cf("பெயர்"), "turai_ta": cf("துறை"),
                          "tukku_ta": cf("தூக்கு"), "vannam_ta": cf("வண்ணம்"),
                          "poet_ta": _au(poet.group(1).strip()) if poet else None,
                          "addressed_ta": PATT_KINGS.get(k_, k_), "tinai_ta": "பாடாண்", "tinai": "pāṭāṇ"})
    return poems


# Pattuppāṭṭu: one etext per poem, in the traditional order. Each has a colophon of
# "key :: value" rows, the poem with a line number every fifth or tenth line, and
# "… முற்றிற்று" at the end. Mullaippāṭṭu comes in U. Vē. Cāminātaiyar's edition with
# Naccināṟkkiniyar's commentary, whose text of the poem is printed in full first.
# Tirumurukāṟṟuppaṭai's six shrine headings are kept as its sections; the editor's
# subheadings within them (முனிவர்:, வேலன்: …) are dropped.
PATTU = [("pmuni0067", "திருமுருகாற்றுப்படை"), ("pmuni0063", "பொருநராற்றுப்படை"), ("pmuni0064", "சிறுபாணாற்றுப்படை"),
         ("pmuni0069", "பெரும்பாணாற்றுப்படை"), ("pmuni0488", "முல்லைப்பாட்டு"), ("pmuni0071", "மதுரைக்காஞ்சி"),
         ("pmuni0070", "நெடுநல்வாடை"), ("pmuni0073", "குறிஞ்சிப்பாட்டு"), ("pmuni0077", "பட்டினப்பாலை"),
         ("pmuni0078", "மலைபடுகடாம்")]
PATTU_KEYS = {"பாடியவர்": "poet_ta", "பாடப்பட்டவன்": "addressed_ta", "திணை": "tinai_ta", "துறை": "turai_ta",
              "பாவகை": "meter_ta", "மொத்த அடிகள்": "total", "மொத்த வரிகள்": "total"}


def pattu_poem(t: str, n: int, title: str) -> dict:
    t = _ri(t)
    rec = {"n": n, "title_ta": title}
    for m in re.finditer(r"(?m)^\s*(?:\S+\s+)*?(பாடியவர்|பாடப்பட்டவன்|திணை|துறை|பாவகை|மொத்த அடிகள்|மொத்த வரிகள்)\s*::\s*(.+?)\s*$", t):
        rec.setdefault(PATTU_KEYS[m.group(1)], m.group(2).strip())
    rec = {k: re.sub(r"ெள(?=[க-ஹ])", "ௌ", re.sub(r"\s+", " ", v)) if isinstance(v, str) else v for k, v in rec.items()}
    total = int(rec.pop("total", 103))   # Mullaippāṭṭu's edition gives no count
    if n == 5:      # its colophon, as the commentary and the tradition give it
        rec.update({"poet_ta": "காவிரிப்பூம்பட்டினத்துப் பொன்வாணிகனார் மகனார் நப்பூதனார்", "tinai_ta": "முல்லை"})
    if n == 5:      # the poem as printed before the commentary
        a = t.index("நனந்தலை")
        body = t[a: t.index("பூண்ட மாவே", a) + len("பூண்ட மாவே.")]
    else:
        a = list(re.finditer(r"(?m)^.*(?:மொத்த அடிகள்|மொத்த வரிகள்).*$", t))[0].end()
        body = t[a: t.index("முற்றிற்று", a)]
        body = body[: body.rfind("\n", 0, len(body))]
    lines, sections = [], []
    for l in body.split("\n"):
        l = l.strip()
        if not l or set(l) <= set("-. "):
            continue
        if re.fullmatch(r"[. ]*[஀-௿]+(?: [஀-௿]+){0,2} ?:[. ]*", l):   # the editor's subheadings
            continue
        h = re.match(r"^(\d)\.\s*([஀-௿ ]+)$", l)
        if h:
            sections.append({"start": len(lines) + 1, "title_ta": h.group(2).strip()})
            continue
        l = re.sub(r"[\s.]*\d+[\s.]*", " ", l)          # line numbers, sometimes inside a row of dots
        l = _au(bare(l.rstrip(",- ")))
        if l:
            lines.append(l)
    assert len(lines) == total, (title, len(lines), total)
    t_ = rec.get("tinai_ta", "").replace("திணை", "").strip()
    rec["tinai_ta"] = t_
    if t_ in TINAI:
        rec["tinai"] = TINAI[t_]
    elif t_ in PURAM:
        rec["tinai"] = PURAM[t_]
    rec["lines"] = lines
    if sections:
        rec["sections"] = sections
    return rec


def main() -> None:
    src = Path(sys.argv[1])
    only = set(sys.argv[2:])          # optional: import just these texts
    out = ROOT / "data/build"
    out.mkdir(parents=True, exist_ok=True)
    hdr = ROOT / "data/sources/projectmadurai"
    hdr.mkdir(parents=True, exist_ok=True)
    for code, name, fn, start in [("pm0110", "kuruntokai", kuruntokai, "\nகுறுந்தொகை\n(எட்டுத்தொகை"),
                                  ("pm0057", "purananuru", purananuru, "\n   புறநானூறு\n"),
                                  ("pm0296", "narrinai", narrinai, "\nநற்றிணை\n\nஇத்தொகை"),
                                  ("pmuni0038", "patirruppattu", patirruppattu, "\n  patiRRuppattu  (one of"),
                                  ("pmuni0221", "kalittokai", kalittokai, "    கடவுள் வாழ்த்து"),
                                  ("pmuni0087", "paripatal", None, "பரிபாடல் - உரைச்சிறப்புப் பாயிரம்")]:
        if only and name not in only:
            continue
        t = text_of(src / f"{code}.html")
        (hdr / f"{code}-header.txt").write_text(header(t, start), encoding="utf-8")
        poems = fn(t) if fn else paripatal((src / f"{code}.html").read_text(encoding="utf-8", errors="replace"))
        sup = ROOT / f"data/sources/{name}_supplement.json"   # poems the etext lacks, from another edition
        if sup.exists():
            have = {p["n"] for p in poems}
            poems = sorted(poems + [p for p in json.loads(sup.read_text()) if p["n"] not in have], key=lambda p: p["n"])
        fixes = json.loads((ROOT / "data/corrections_pm.json").read_text()).get(name, {})
        for p in poems:
            f = fixes.get(str(p["n"]))
            if f:
                if "drop_lines" in f:
                    p["lines"] = [l for i, l in enumerate(p["lines"]) if i not in f["drop_lines"]]
                for a, b in f.get("replace", []):
                    hits = [i for i, l in enumerate(p["lines"]) if a in l]
                    assert len(hits) == 1, (name, p["n"], a)
                    p["lines"][hits[0]] = p["lines"][hits[0]].replace(a, b)
                p.update({k: v for k, v in f.items() if k not in ("drop_lines", "replace", "why", "status", "status_note")})
        (out / f"{name}.json").write_text(json.dumps(poems, ensure_ascii=False, indent=1), encoding="utf-8")
        report(name, poems)
    if only and "pattuppattu" not in only:
        return
    poems = []
    for i, (code, title) in enumerate(PATTU, 1):
        t = text_of(next(f for f in (src / f"{code}.html", src / "pp" / f"{code}.html") if f.exists()))
        start = re.search(r"\n.*(?:பத்துப் பாட்டுக்களில்|பொருநர் ஆற்றுப்படை \()|\n.*நனந்தலை யுலகம்", t)
        (hdr / f"{code}-header.txt").write_text(header(t, start.group(0)), encoding="utf-8")
        poems.append(pattu_poem(t, i, title))
    (out / "pattuppattu.json").write_text(json.dumps(poems, ensure_ascii=False, indent=1), encoding="utf-8")
    report("pattuppattu", poems)


def report(name: str, poems: list[dict]) -> None:
    nums = [p["n"] for p in poems]
    missing = sorted(set(range(1, max(nums) + 1)) - set(nums))
    print(f"{name}: {len(poems)} poems, {sum(len(p['lines']) for p in poems)} lines, missing {missing[:20]}"
          f"{'…' if len(missing) > 20 else ''}, without tiṇai {sum(1 for p in poems if 'tinai_ta' not in p)}")


if __name__ == "__main__":
    main()
