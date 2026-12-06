[![make.fun bounty](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/queenxaz/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/queenxaz/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

# THE WORLD TODAY — Sunday 6 December 2026

One image that sums up the world's news of Sunday 6 December 2026: **50 stories,
7 regions, date-checked**. Three big illustrated leads — Israel kills Hamas's
military chief in Gaza, eight hostages killed at the Reko Diq mine, five tankers
on fire off Hormuz — plus 12 more drawn stories, a dotted world map with numbered
pins, a "THE DAY IN UTC" timeline, a day-in-numbers strip, Friday's market
closes, and a DATE CHECK box proving what was left out (first reported 5 Dec or
earlier) and what had not happened yet.

Every story here happened, or was first reported, on 6 December 2026 (UTC).
Sources: Horizon, Apprised, TRT World, Reuters, Al Jazeera, The Hindu, Straits
Times, ABC News Australia, Le Monde, SCMP, Politico Europe, Jeune Afrique,
The Guardian, Japan Times, Nikkei Asia, Yonhap, The National, Xinhua.
Original drawings.

## How it is built

`render.py` draws the whole front page from scratch with PIL (no network, no
external assets) at 1024×1024. `main.py` runs it and writes `/output/entry.png`;
if drawing ever fails it falls back to copying the pre-rendered `entry.jpg`
(a JPEG, which the rules allow under the `entry.png` name) and still exits 0.
The draw is deterministic: two runs produce byte-identical output.

## Files

- `render.py` — the front-page renderer (all 50 stories, map, date check)
- `main.py` — entrypoint: render, or fall back to `entry.jpg`
- `entry.jpg` — pre-rendered front page (fallback for `main.py`)
- `research-6dec-pm.md` — the dated research: all 50 stories, UTC timeline,
  day in numbers, markets, date-check lists, sources
- `BUILD-NOTE.md` — build and verification notes
