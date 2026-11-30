"""Scansion for kalippā, the meter of Kalittokai.

What is checked:
  - feet: kalippā is built on three-unit feet ending in nēr (kāy feet,
    veṇcīr) more than any other meter; two-unit feet (iyaṟcīr) also occur,
    and three-unit feet ending in nirai (kaṉi feet) are avoided
  - linkage: kalittaḷai, a kāy foot followed by a foot that begins with
    nirai, is this meter's own linkage
  - lines: four feet (aḷavaṭi) as the rule
  - sections: a kalippā is built of parts (taravu, tāḻicai, curitakam) that
    are joined by a short linking word, the taṉiccol (என ஆங்கு, ஆங்கு,
    அதனால் …); these one- or two-word lines are found and set apart
  - ending: the closing part (curitakam) ends like an āciriyappā or a
    veṇpā, usually on ē

The texts are printed word by word, so the words of each line are joined
and cut into feet the way the āciriyappā scan does it.
"""
from __future__ import annotations

from collections import Counter

from engine.akaval import _ending
from engine.yappu import _cost, _segmentations, join_words, link_name, make_foot

LINKS = ("என", "ஆங்கு", "எனவாங்கு", "அதனால்", "ஆயின்", "அவனை", "எனவும்", "அவரை", "அதுவே", "எல்லா", "தோழி")


def _is_taniccol(words: list[str]) -> bool:
    return len(words) == 1 or (len(words) == 2 and words[0] in LINKS)


def _score(f) -> int:
    """The same preferences as the āciriyappā scan, so kāy feet are found only
    where the letters call for them, never pushed by the cutting."""
    n = len(f.acai)
    if n == 2:
        return 0
    if n == 3:
        return 1 if f.ending() == "kāy" else 2
    return 4


def _cut(stream, n):
    best = None
    for segs, cuts in _segmentations(stream, n):
        feet = [make_foot(s) for s in segs]
        sc = sum(_score(f) for f in feet) * 3 + _cost(cuts, stream)
        if best is None or sc < best[0]:
            best = (sc, feet)
    return best


def scan_kali(lines: list[str]) -> dict:
    words = [l.split() for l in lines]
    streams, _ = join_words(words)
    feet_lines, tan = [], []
    for st, ws in zip(streams, words):
        if _is_taniccol(ws):
            tan.append(True)
            r = _cut(st, len(ws)) if len([L for L in st.letters if L.kind not in ("o", "a")]) >= len(ws) else None
            feet_lines.append(r[1] if r else [])
            continue
        tan.append(False)
        options = []
        for n in sorted({4, 3, 2, max(2, min(len(ws), 6))}):
            if n <= len([L for L in st.letters if L.kind not in ("o", "a")]):
                r = _cut(st, n)
                if r:
                    options.append((r[0] + (0 if n == 4 else 4), r[1]))
        feet_lines.append(min(options, key=lambda x: x[0])[1] if options else [])
    body = [fl for fl, t in zip(feet_lines, tan) if not t]
    counts = [len(fl) for fl in body]
    feet = [f for fl in body for f in fl]
    kinds = Counter("iyaṟcīr" if len(f.acai) == 2 else ("veṇcīr (kāy)" if f.ending() == "kāy" else
                    ("kaṉi" if len(f.acai) == 3 else "other")) for f in feet)
    links = Counter(link_name(a, b) for fl in body for a, b in zip(fl, fl[1:]))
    nl = max(1, sum(links.values()))
    last = [fl for fl in feet_lines if fl]
    end = _ending(last[-1][-1]) if last else None
    n_tan = sum(tan)
    kay = kinds.get("veṇcīr (kāy)", 0)
    checks = [
        {"name": "lines", "ok": len(counts) >= 4, "detail": f"{len(lines)} lines"},
        {"name": "feet per line", "ok": counts.count(4) >= 0.5 * max(1, len(counts)),
         "detail": ", ".join(f"{c}×{k}" for k, c in sorted(Counter(counts).items(), reverse=True)) + " feet"},
        # 95% of Kalittokai's poems have at least 8% kāy feet; the median Akanāṉūṟu poem has 4%
        {"name": "foot types", "ok": kay >= 0.08 * max(1, len(feet)),
         "detail": ", ".join(f"{k} {c}" for k, c in kinds.most_common())},
        {"name": "linkage", "ok": links.get("kalittaḷai", 0) >= 1,
         "detail": ", ".join(f"{k} {c}" for k, c in links.most_common())},
        {"name": "linking words (taṉiccol)", "ok": True,
         "detail": (f"{n_tan} line{'s' if n_tan != 1 else ''} set apart: " + " · ".join(" ".join(w) for w, t in zip(words, tan) if t))
         if n_tan else "none found"},
        # the closing part may end like an āciriyappā (usually on ē) or like a veṇpā, so this is noted, not required
        {"name": "ending", "ok": True, "detail": f"ends on {end}" if end else "ends otherwise, as a closing part in veṇpā style may"},
    ]
    ok = all(c["ok"] for c in checks)
    return {
        "meter": "kalippā" if ok else "kalippā, loosely kept", "ok": ok, "checks": checks, "ending": end,
        "stats": {"kay": kay, "feet": len(feet), "kalittalai": links.get("kalittaḷai", 0), "links": nl},
        "lines": [[{"text": f.word, "tr": f.tr, "foot": f.name,
                    "acai": [{"kind": a.kind, "text": a.text, "tr": a.tr} for a in f.acai]} for f in fl]
                  for fl in feet_lines],
    }
