"""Veṇpā of any length: every line of four feet but the last, which has three; every foot
of two units, or three ending in nēr (veṇcīr), but the last, which is nāḷ, malar, kācu or
pirappu; and every foot joined to the next by veṇṭaḷai, across the line ends too.

Two lines make a kuṟaḷ veṇpā, three a cintiyal veṇpā, four an aḷavaṭi veṇpā, more a
paḵṟoṭai veṇpā. The lines are cut into feet the way that moves fewest word breaks, as in
engine.yappu.scan_kural.
"""
from __future__ import annotations

from itertools import combinations

from engine.tamil import normalize
from engine.yappu import _end_ok, _inner_ok, _segmentations, _cost, join_words, link_name, make_foot

NAMES = {2: "kuṟaḷ veṇpā", 3: "cintiyal veṇpā", 4: "veṇpā of four lines (aḷavaṭi veṇpā)"}
KEEP = 40          # cheapest readings kept per line


def _line_options(st, last: bool):
    n = 3 if last else 4
    out = []
    for segs, cuts in _segmentations(st, n):
        feet = [make_foot(s, last_in_poem=(last and j == n - 1)) for j, s in enumerate(segs)]
        inner = feet[:-1] if last else feet
        if not all(_inner_ok(f) for f in inner):
            continue
        if last and not _end_ok(feet[-1]):
            continue
        if any(link_name(a, b) != "veṇṭaḷai" for a, b in zip(feet, feet[1:])):
            continue
        out.append((feet, _cost(cuts, st)))
    out.sort(key=lambda x: x[1])
    return out[:KEEP]


def _try(raw, **opts):
    streams, notes = join_words(raw, **opts)
    if len(streams) < 2:
        return None, streams, notes
    opts_per_line = [_line_options(st, i == len(streams) - 1) for i, st in enumerate(streams)]
    if any(not o for o in opts_per_line):
        return None, streams, notes
    # best total cost with veṇṭaḷai across each line end
    best = [(c, [k]) for k, (f, c) in enumerate(opts_per_line[0])]
    for i in range(1, len(streams)):
        nxt = []
        for k, (feet, c) in enumerate(opts_per_line[i]):
            cands = [(bc + c, path + [k]) for bc, path in best
                     if link_name(opts_per_line[i - 1][path[-1]][0][-1], feet[0]) == "veṇṭaḷai"]
            if cands:
                nxt.append(min(cands, key=lambda x: x[0]))
        if not nxt:
            return None, streams, notes
        best = nxt
    cost, path = min(best, key=lambda x: x[0])
    return [opts_per_line[i][k][0] for i, k in enumerate(path)], streams, notes


def foot_dict(f) -> dict:
    return {"text": f.word, "tr": f.tr, "foot": f.name, "acai": [{"kind": a.kind, "text": a.text, "tr": a.tr} for a in f.acai]}


def scan_venpa(lines: list[str]) -> dict:
    try:
        return _scan_venpa(lines)
    except (IndexError, ValueError):     # a damaged verse (lost words): no reading
        return {"meter": "veṇpā (damaged in the text; not scanned)", "ok": False, "checks": [], "lines": []}


def _scan_venpa(lines: list[str]) -> dict:
    raw = [normalize(l).split(" ") for l in lines if l.strip()]
    flags = ["u_ikaram", "written_ikaram", "ai_short", "aytam_short"]
    got, streams = None, None
    for n in range(len(flags) + 1):
        for combo in combinations(flags, n):
            got, streams, _ = _try(raw, **{f: True for f in combo})
            if got:
                break
        if got:
            break
    if not got:
        _, streams, _ = _try(raw)
        got = []
        for li, st in enumerate(streams):
            cuts = sorted(st.breaks - {0})
            bounds = [0, *cuts, len(st.letters)]
            segs = [st.letters[bounds[j]:bounds[j + 1]] for j in range(len(bounds) - 1)]
            got.append([make_foot(s, last_in_poem=(li == len(streams) - 1 and j == len(segs) - 1)) for j, s in enumerate(segs)])
        ok = False
    else:
        ok = True
    n = len(got)
    feet = [f for l in got for f in l]
    shape = [len(l) for l in got]
    links = [link_name(a, b) for a, b in zip(feet, feet[1:])]
    name = NAMES.get(n, "paḵṟoṭai veṇpā") if ok else "does not scan as a regular veṇpā"
    checks = [
        {"name": "lines", "ok": n >= 2, "detail": f"{n} lines"},
        {"name": "feet per line", "ok": shape[:-1] == [4] * (n - 1) and shape[-1] == 3,
         "detail": " + ".join(map(str, shape))},
        {"name": "linkage", "ok": all(x == "veṇṭaḷai" for x in links),
         "detail": f"veṇṭaḷai {links.count('veṇṭaḷai')} of {len(links)}"},
        {"name": "ending", "ok": bool(feet) and _end_ok(feet[-1]), "detail": f"last foot {feet[-1].name}" if feet else ""},
    ]
    return {"meter": name, "ok": ok, "checks": checks, "lines": [[foot_dict(f) for f in l] for l in got]}
