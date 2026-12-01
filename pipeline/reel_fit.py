"""Which poems can be a Today's reel: the whole poem, read in under a minute.

A reel is the hook, the poem recited, the translation read in English, one word and
the link. Measured on the first 38 Sangam reels, its length is close to
    16.3 s + 1.09 x recitation + 0.30 s per word of translation + 0.32 s per word of hook
(worst miss 3.4 s). A poem qualifies when it has at most MAX_LINES lines and, in the
slower voice and with a 12-word hook, that comes to under LIMIT seconds; make_reel.py
still refuses any reel that runs to 60 s.
"""
MAX_LINES = 6
LIMIT = 56.5      # 60 s less the worst miss


def predict(recitation: float, translation_words: int, hook_words: int = 12) -> float:
    return 16.31 + 1.09 * recitation + 0.30 * translation_words + 0.32 * hook_words


def fits(lines: list[str], translation: str | None, timing: dict | None) -> bool:
    if len(lines) > MAX_LINES or not translation or not timing:
        return False
    rec = max(t[-1][1] for t in timing.values() if t)
    return predict(rec, len(translation.split())) < LIMIT
