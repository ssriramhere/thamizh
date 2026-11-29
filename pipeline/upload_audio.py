"""Upload recitation audio to the public bucket the site plays from.

    python pipeline/upload_audio.py DIR [DIR ...]

Each DIR holds <text>/<voice>/<n>.mp3 (or letters/<file>.mp3); files go to
gs://thamizh-ai-audio/audio/<same path>. A file already in the bucket with the
same size is skipped, so the script can be run again after new recitations.
"""
from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from google.cloud import storage

BUCKET = "thamizh-ai-audio"


def main() -> None:
    bucket = storage.Client().bucket(BUCKET)
    have = {b.name: b.size for b in bucket.list_blobs(prefix="audio/")}
    todo = []
    for d in map(Path, sys.argv[1:]):
        for f in sorted(d.rglob("*.mp3")):
            name = "audio/" + f.relative_to(d).as_posix()
            if have.get(name) != f.stat().st_size:
                todo.append((f, name))

    def put(job):
        f, name = job
        blob = bucket.blob(name)
        blob.cache_control = "public, max-age=31536000"
        blob.upload_from_filename(str(f), content_type="audio/mpeg")

    with ThreadPoolExecutor(16) as ex:
        list(ex.map(put, todo))
    print(f"uploaded {len(todo)}, already there {sum(1 for _ in have)}")


if __name__ == "__main__":
    main()
