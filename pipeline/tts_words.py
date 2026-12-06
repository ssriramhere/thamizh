"""Record every word the word cards show, said on its own, in both voices.

    python pipeline/tts_words.py OUT_DIR [--workers 16]

The words are the separated words of the word-by-word cards: the kuṟaḷs' separated readings and
the AI words of every poem and section. Each distinct word is said once per voice and saved as
OUT_DIR/words/<voice>/<key>.mp3, key = word_key(word): the first 16 hex digits of the SHA-1 of the
word in NFC. web/assets/listen.js computes the same key to find a word's file.

The service allows only a few requests a second, so words are said in batches of up to 40,
each followed by a full stop and a blank line, which gives a pause of half a second or more;
the pauses are found (ffmpeg silencedetect) and the batch cut into one file per word. A batch
whose pauses don't number one fewer than its words is halved and tried again, down to one word.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import subprocess
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOICES = {"male": "Orus", "female": "Aoede"}


def word_key(w: str) -> str:
    return hashlib.sha1(unicodedata.normalize("NFC", w).encode("utf-8")).hexdigest()[:16]


def all_words() -> set[str]:
    out = set()
    for f in glob.glob(str(ROOT / "web/data/*/[0-9]*.json")):
        p = json.loads(Path(f).read_text())
        if "kurals" in p:
            for k in p["kurals"]:
                for line in k["reading"]["lines"]:
                    out.update(unicodedata.normalize("NFC", w["ta"]) for w in line)
            continue
        for line in ((p.get("ai") or {}).get("lines") or []):
            out.update(unicodedata.normalize("NFC", w["surface"]) for w in line.get("words", []) if w.get("surface") and w["surface"] != "…")
    return {w for w in out if w.strip()}


def main() -> None:
    from google.cloud import texttospeech as tts
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    words = sorted(all_words())
    client = tts.TextToSpeechClient(transport="rest")
    todo = [(w, v) for w in words for v in VOICES if not (Path(a.out) / "words" / v / f"{word_key(w)}.mp3").exists()]
    print(f"{len(words)} distinct words; {len(todo)} recordings to make, {sum(len(w) for w, _ in todo):,} characters", flush=True)
    done = [0]
    import re
    import tempfile
    from collections import defaultdict

    def synth(text, v):
        for k in range(8):
            try:
                return client.synthesize_speech(
                    input=tts.SynthesisInput(text=text),
                    voice=tts.VoiceSelectionParams(language_code="ta-IN", name=f"ta-IN-Chirp3-HD-{VOICES[v]}"),
                    audio_config=tts.AudioConfig(audio_encoding=tts.AudioEncoding.LINEAR16, sample_rate_hertz=24000)).audio_content
            except Exception:
                time.sleep(3 * (k + 1))
        return None

    def cut(wav: bytes, words: list[str], v: str) -> bool:
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "b.wav"
            src.write_bytes(wav)
            o = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", "silencedetect=n=-38dB:d=0.35", "-f", "null", "-"],
                               capture_output=True, text=True).stderr
            starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", o)]
            ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", o)]
            gaps = [(x, y) for x, y in zip(starts, ends) if x > 0.05]
            if len(gaps) != len(words) - 1:
                return False
            lead = ends[0] if starts and starts[0] <= 0.05 and ends else 0.0
            bounds = [lead] + [x for g in gaps for x in g] + [None]
            for i, w in enumerate(words):
                x, y = bounds[2 * i], bounds[2 * i + 1]
                dest = Path(a.out) / "words" / v / f"{word_key(w)}.mp3"
                dest.parent.mkdir(parents=True, exist_ok=True)
                cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ss", f"{max(0, x - 0.05):.3f}"]
                if y is not None:
                    cmd += ["-to", f"{y + 0.08:.3f}"]
                cmd += ["-codec:a", "libmp3lame", "-b:a", "48k", str(dest)]
                subprocess.run(cmd, check=True)
        return True

    def batch(job):
        v, words = job
        stack = [words]
        while stack:
            ws = stack.pop()
            wav = synth(".\n\n".join(ws) + ".", v)
            if wav and cut(wav, ws, v):
                done[0] += len(ws)
                if done[0] // 2000 != (done[0] - len(ws)) // 2000:
                    print(f"{done[0]} done", flush=True)
            elif len(ws) > 1:
                stack += [ws[:len(ws) // 2], ws[len(ws) // 2:]]

    by_voice = defaultdict(list)
    for w, v in todo:
        by_voice[v].append(w)
    jobs = [(v, ws[i:i + 40]) for v, ws in by_voice.items() for i in range(0, len(ws), 40)]
    print(f"{len(jobs)} batches", flush=True)

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(batch, jobs))
    print("finished", flush=True)


if __name__ == "__main__":
    main()
