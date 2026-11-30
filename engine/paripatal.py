"""A description, not a verdict, for paripāṭal, the mixed meter of Paripāṭal.

Yāpparuṅkalakkārikai and Tolkāppiyam describe paripāṭal as a meter of mixed
parts: veṇpā lines, āciriyam and kali lines, and arākam, runs of short
letters sung fast, put together in one song. There is no single pattern to
test a poem against, so this reports what the lines are made of: the kinds
of feet, the linkages, the arākam lines and the ending.

The text is printed word by word, so the words of each line are joined and
cut into feet the way the āciriyappā scan does it.
"""
from __future__ import annotations

from collections import Counter

from engine.akaval import _ending
from engine.kali import _cut
from engine.yappu import join_words, link_name


def _arakam(st) -> bool:
    """A run of short open letters: ten or more letters, at least 85% of them short and open."""
    real = [L for L in st.letters if L.kind != "s"]
    short = sum(1 for L in real if L.kind == "k" and L.vowel in ("அ", "இ", "உ", "எ", "ஒ"))
    return len(real) >= 10 and short >= 0.85 * len(real)


def scan_paripatal(lines: list[str]) -> dict:
    words = [l.split() for l in lines]
    streams, _ = join_words(words)
    feet_lines, arakam = [], 0
    for st, ws in zip(streams, words):
        if _arakam(st):
            arakam += 1
        options = []
        for n in sorted({4, 3, 2, 1, max(1, min(len(ws), 6))}):
            if n <= len([L for L in st.letters if L.kind not in ("o", "a")]):
                r = _cut(st, n)
                if r:
                    options.append((r[0] + (0 if n == 4 else 4), r[1]))
        feet_lines.append(min(options, key=lambda x: x[0])[1] if options else [])
    counts = [len(fl) for fl in feet_lines]
    feet = [f for fl in feet_lines for f in fl]
    kinds = Counter("iyaṟcīr" if len(f.acai) == 2 else ("veṇcīr (kāy)" if f.ending() == "kāy" else
                    ("kaṉi" if len(f.acai) == 3 else "other")) for f in feet)
    links = Counter(link_name(a, b) for fl in feet_lines for a, b in zip(fl, fl[1:]))
    last = [fl for fl in feet_lines if fl]
    end = _ending(last[-1][-1]) if last else None
    checks = [
        {"name": "lines", "ok": True, "detail": f"{len(lines)} lines"},
        {"name": "feet per line", "ok": True,
         "detail": ", ".join(f"{c}×{k}" for k, c in sorted(Counter(counts).items(), reverse=True)) + " feet"},
        {"name": "foot types", "ok": True, "detail": ", ".join(f"{k} {c}" for k, c in kinds.most_common())},
        {"name": "linkage", "ok": True, "detail": ", ".join(f"{k} {c}" for k, c in links.most_common())},
        {"name": "arākam", "ok": True, "detail": f"{arakam} line{'s' if arakam != 1 else ''} of short letters sung fast" if arakam else "none"},
        {"name": "ending", "ok": True, "detail": f"ends on {end}" if end else "ends otherwise"},
    ]
    return {
        "meter": "paripāṭal, a mixed meter", "ok": True, "checks": checks, "ending": end,
        "lines": [[{"text": f.word, "tr": f.tr, "foot": f.name,
                    "acai": [{"kind": a.kind, "text": a.text, "tr": a.tr} for a in f.acai]} for f in fl]
                  for fl in feet_lines],
    }
