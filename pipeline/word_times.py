"""Times in the recitation for the words a page shows one by one.

The recitation's timings are for the printed words. The word cards show the words as
separated (இயல்புடைய becomes இயல்பு and உடைய), so each shown word is matched to the
printed letters it came from, and given the span of those letters: a printed word's span is
shared among its letters evenly. The result, per voice, is [start, end] for every shown word,
in order, for playing that stretch of the recording.
"""
from __future__ import annotations

import difflib


def word_times(printed_lines: list[str], shown: list[list[str]], timing: dict) -> dict:
    pw = [w for l in printed_lines for w in l.split() if w != "…"]
    sw = [w for line in shown for w in line if w and w != "…"]
    ps, ss = "".join(pw), "".join(sw)
    m = {}
    for a, b, n in difflib.SequenceMatcher(None, ss, ps, autojunk=False).get_matching_blocks():
        for k in range(n):
            m[a + k] = b + k
    word_of, at = [], 0                       # for each printed letter: its word and place in it
    for i, w in enumerate(pw):
        word_of += [(i, k, len(w)) for k in range(len(w))]
    out = {}
    for v, tm in timing.items():
        if not tm or len(tm) != len(pw):
            continue
        def t_of(pi: int, end: bool) -> float:
            i, k, n = word_of[pi]
            s, e = tm[i][0], tm[i][1]
            return s + (e - s) * ((k + (1 if end else 0)) / n)
        res, pos = [], 0
        for w in sw:
            hit = [m[j] for j in range(pos, pos + len(w)) if j in m]
            pos += len(w)
            res.append([round(t_of(min(hit), False), 2), round(t_of(max(hit), True), 2)] if hit else None)
        # a word that matched no letters takes the gap between its neighbours
        for i, r in enumerate(res):
            if r is None:
                a = next((x[1] for x in reversed(res[:i]) if x), 0.0)
                b = next((x[0] for x in res[i + 1:] if x), a + 0.5)
                res[i] = [a, b]
        out[v] = res
    return out
