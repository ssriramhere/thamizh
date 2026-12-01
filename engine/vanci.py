"""Scansion for the long poems of Pattuppāṭṭu: āciriyappā, with passages of vañci lines.

Most of the ten poems are āciriyappā throughout. Maturaikkāñci and Paṭṭiṉappālai
run for long stretches in vañci lines: short lines of two feet (kuṟaḷaṭi), the
feet mostly of three units (vañcicīr, kaṉi feet), against the four two-unit feet
of an āciriyam line. The poem is scanned as āciriyappā first; then the vañci
passages are found and their lines cut again into two feet.

How a vañci line is told apart, from the units (acai) of the whole line: two
feet of three units make six, an āciriyam line of four feet makes eight or more.
A line of six units or fewer is taken as vañci, eight or more as āciriyam, and a
line of seven goes with its neighbours. Three or more vañci lines in a row make
a passage; a single short line among āciriyam lines stays a short āciriyam line.
What is reported is description, not a verdict on the poem's kind: the passages,
how many lines they hold, and the foot types in them.
"""
from __future__ import annotations

from collections import Counter

from engine.akaval import scan_akaval
from engine.yappu import _cost, _segmentations, join_words, make_foot

MIN_RUN = 3


def _cut2(st):
    best = None
    for segs, cuts in _segmentations(st, 2):
        feet = [make_foot(s) for s in segs]
        score = sum(0 if len(f.acai) == 3 else 1 if len(f.acai) == 2 else 3 for f in feet) * 3 + _cost(cuts, st)
        if best is None or score < best[0]:
            best = (score, feet)
    return best[1] if best else None


def vanci_lines(lines: list[str]) -> tuple[list[bool], list]:
    streams, _ = join_words([l.split() for l in lines])
    units = [len(make_foot(st.letters).acai) for st in streams]
    mark = ["v" if u <= 6 else "a" if u >= 8 else "?" for u in units]
    for i, m in enumerate(mark):            # a seven-unit line goes with its neighbours
        if m == "?":
            near = [mark[j] for j in (i - 1, i + 1) if 0 <= j < len(mark) and mark[j] != "?"]
            mark[i] = "v" if near and all(x == "v" for x in near) else "a"
    out = [False] * len(lines)
    i = 0
    while i < len(mark):
        j = i
        while j < len(mark) and mark[j] == "v":
            j += 1
        if j - i >= MIN_RUN:
            out[i:j] = [True] * (j - i)
        i = max(j, i + 1)
    return out, streams


def scan_long(lines: list[str]) -> dict:
    s = scan_akaval(lines, False)
    vl, streams = vanci_lines(lines)
    n_v = sum(vl)
    if not n_v:
        return s
    kinds = Counter()
    for i, (is_v, st) in enumerate(zip(vl, streams)):
        if not is_v:
            continue
        feet = _cut2(st)
        if feet:
            s["lines"][i] = [{"text": f.word, "tr": f.tr, "foot": f.name,
                              "acai": [{"kind": a.kind, "text": a.text, "tr": a.tr} for a in f.acai]} for f in feet]
            kinds.update("vañcicīr" if len(f.acai) == 3 and f.ending() != "kāy" else
                         "veṇcīr" if len(f.acai) == 3 else "iyaṟcīr" if len(f.acai) == 2 else "other" for f in feet)
    runs, i = [], 0
    while i < len(vl):
        if vl[i]:
            j = i
            while j + 1 < len(vl) and vl[j + 1]:
                j += 1
            runs.append((i + 1, j + 1))
            i = j + 1
        else:
            i += 1
    share = n_v / len(lines)
    s["meter"] = "āciriyappā with vañci passages"
    s["vanci"] = [list(r) for r in runs]
    s["checks"].append({"name": "vañci passages", "ok": True,
                        "detail": f"{n_v} of {len(lines)} lines ({share:.0%}) in {len(runs)} passage{'s' if len(runs) != 1 else ''}: "
                                  + ", ".join(f"{a}–{b}" for a, b in runs)})
    s["checks"].append({"name": "feet in vañci lines", "ok": True,
                        "detail": ", ".join(f"{k} {c}" for k, c in kinds.most_common())})
    # the āciriyam checks are about the āciriyam lines only
    rest = [len(fl) for fl, v in zip(s["lines"], vl) if not v]
    for c in s["checks"]:
        if c["name"] == "feet per line":
            c["ok"] = rest.count(4) >= 0.5 * max(1, len(rest))
            c["detail"] = "āciriyam lines: " + ", ".join(f"{k}×{n}" for n, k in sorted(Counter(rest).items(), reverse=True)) + " feet"
    s["ok"] = all(c["ok"] for c in s["checks"])
    return s
