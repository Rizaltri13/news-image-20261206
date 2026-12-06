# The World Today — Sunday 6 December 2026 in one image

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/Rizaltri13/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/Rizaltri13/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

Entry for the [make.fun](https://make.fun) bounty
[**news-image-20261206: Sum up 6 December's world news in one
image**](https://make.fun/bounty/news-image-20261206).

A Python 3.13 program (standard library only, no network) that draws a
newspaper front page — masthead, hero story, six more stories and a news
ticker — and writes one 1024x1024 PNG to `/output/entry.png`.

## The day's news

- **Hero: Missile hits Red Sea port.** A Houthi ballistic missile
  hits a Saudi Red Sea port pier as a tanker is struck off the UAE;
  the coalition vows a decisive response and bombs Sanaa. Brent
  crude climbs past $95. (Reuters / news reports, 5–6 Dec)
- **Tunnel fire kills 26.** A truck catches fire in a Fujian
  expressway tunnel, trapping a bus behind it in thick smoke. Five
  people are detained. (CCTV / Xinhua / AFP)
- **Eight killed at Pakistan mine.** Militants attack a copper-gold
  mine in Balochistan; three of the dead are foreigners. No group
  claims it yet. (BBC)
- **MI6 warns of Russia.** Britain's spy chief accuses Moscow of
  sabotage, assassinations and cyber attacks in a speech in Doha.
  (BBC)
- **Gambia goes to the polls.** President Barrow seeks a third term
  as voters weigh jobs and the boats to Europe. (Reuters)
- **Forest for the Duke.** Trump renames California's San Bernardino
  forest after film star John Wayne, whose name left a nearby
  airport. (BBC)
- **Mangione seeks 25-year max.** Lawyers for Luigi Mangione ask a
  judge to cap his sentence at 25 years if he is convicted in New
  York. (BBC)

Ticker: France to halve Russian tourist visas in 2027 · Rebels near
Uvira as DRC fears a new takeover · OpenAI and Anthropic say their
find sparked the US encryption warning · King and Queen reveal their
Christmas card.

## How it works

`main.py` is written from scratch in this session: its own PNG reader
and writer (all five filters, adaptive per-row filtering), its own 5x10
bitmap font (upper + lower + digits + punctuation, with descenders
drawn so `p`, `g` and `y` stay distinct from `P`, `9` and `Y`), and
six hand-drawn pictograms. The hero picture is an AI-generated
illustration (`hero.png`, downscaled in-repo) that the program
cover-crops into the front-page picture box.

Run it with:

```
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Three runs after the final polish produce byte-identical output
(sha256 `45a29cfe706aceddd9e4e27a81547cce0429c600d6ca825df007d06957ae2f92`,
406,577 bytes, 1024x1024, under the 1 MiB limit).
