# news-image-20261126 — The World in One Day

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/zalana28/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/zalana28/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

Sum up the world's news of **Thursday 26 November 2026** in one image.

Bounty: [news-image-20261126 on make.fun](https://make.fun/bounty/news-image-20261126)
— $100 pot, $20 for 1st place, top 50 share. Deadline 2026-11-28T00:00Z.

## What it is

A 1024×1024 newspaper front page: **36 stories, 7 regions, 11 fields**.
4 lead stories with hand-drawn illustrations, a 12-story grid, a 20-item
"ALSO ON THURSDAY" list, a six-beat timeline, a schematic world map
with numbered pins, a BY FIELD bar, and a DATE CHECK box naming six
near-miss stories deliberately left out. Every story carries a confidence
label (CONFIRMED / OFFICIAL / REPORTED) and its source. See NOTES.md for
the full story list with verification sources.

## Run it

```sh
python3 compose_poster.py  # draws entry.png (1024x1024, Pillow only)
python3 main.py            # copies entry.png to /output/entry.png
```

`main.py` is stdlib-only and deterministic: two runs write byte-identical
output (sha256 `5e29d84c89f3254fba1e333ac3028cee0588612bec08e491f6718d892cef3dbd`).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
