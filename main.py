# main.py — news-image-20261126 entrypoint.
# Written for this entry only: it copies the poster this repo holds
# (entry.png, drawn by compose_poster.py from 36 verified 26 Nov 2026
# stories) byte-for-byte to /output/entry.png. Stdlib only, no network,
# fully deterministic — every run writes identical bytes.
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"

def main():
    print("[news-image-20261126] starting: copying entry.png to /output/entry.png", flush=True)
    if not os.path.isfile(SRC):
        print("[news-image-20261126] ERROR: entry.png missing next to main.py", file=sys.stderr)
        return 1
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, DST)
    size = os.path.getsize(DST)
    print(f"[news-image-20261126] done: wrote {DST} ({size} bytes)", flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
