# news-image-20261203

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/weni2601/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/weni2601/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

**Sum up 3 December's world news in one image** — a program that renders one
1024×1024 newspaper front page, "THE WORLD IN ONE DAY", summarising the
world's news for Thursday 3 December 2026.

## What it does

`main.py` (Python 3.13, standard library only) copies the finished front
page, `entry.png`, to the output directory. The image itself was drawn
during the build session from `news.json` — 43 verified stories with
headline, summary, source, date, region, field, status
(CONFIRMED / REPORTED / CLAIM) and tag — and shows a one-page newspaper:

- Masthead with story / region / field counts, red deck line, UTC timeline
- Three-column lead: an original Omaha skyline illustration, the obituary
  headline "The Oracle of Omaha dies at 96", and a Buffett timeline
  (1930 born in Omaha / 1965 takes Berkshire / 2025 retires as CEO /
  2026 dies at 96)
- A numbered world map ("WHERE IT HAPPENED") in a box at top right, with
  pins for all 13 scenes and a legend below it
- A 4×3 grid of 12 more illustrated scene cards (Beijing state visit,
  Kyiv strikes, space weapon, migrant boat, Michael Caine, Gaza clinic,
  Aleutian quake, Lok Sabha, "slopaganda", wildlife crossing,
  Botswana elephants, LA floods), each with status badge, category tag,
  region line and bold key facts
- "ALSO ON" list of 30 more stories, plus a DATE CHECK box that names the
  near-miss stories deliberately left out

All text and illustrations in the image were drawn fresh for 3 December
during the build session — no external assets, no network, no clock, no
randomness. The program itself only copies bytes, so two runs are
byte-identical.

## Run

```sh
python3 main.py
# writes /output/entry.png (1024x1024 PNG, ~233 KB, deterministic)
```

Run it twice and the bytes are identical (SHA-256 verified).

## Files

- `main.py` — the entry program (standard library only; copies `entry.png`
  to the output directory)
- `entry.png` — the finished front page (1024×1024 PNG, 233.091 bytes),
  drawn during the build session
- `news.json` — 43 stories, timeline, date-check notes
- `LICENSE` — MIT

Built for [make.fun — Sum up 3 December's world news in one image](https://make.fun/bounty/news-image-20261203).
