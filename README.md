# news-26-b101-numbers — The World in One Page

[![make.fun bounty](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b101-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b101-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

Entry for the make.fun bounty **news-image-20261126** — "Sum up 26
November's world news in one image". Repository:
https://github.com/akbare12/news-26-b101-numbers

## The image

One front page for **Thursday 26 November 2026**: 50 stories across
10 regions. Layout V97 — masthead + DATE CHECK bar, a tall world map
on the left (12 pins + PIN INDEX), and on the right three stacked hero
bands, a 2x5 card grid, a 4-column ALSO brief, a timeline strip and a
footer.

Heroes of the day:

1. **Macy's 100th Thanksgiving Parade postponed** — the first weather
   postponement in the parade's history; rescheduled to Sat 28 Nov.
2. **Hormuz: IRGC claims mines hit 2 tankers** — one a supertanker
   carrying 2M+ barrels; the claim is unverified.
3. **Trump tariffs: global markets rebound** — STOXX +1.6% as the US
   tariff salvo on 14 partners looks less harsh than feared.

Every story carries a literal `[C]` (confirmed), `[R]` (reported) or
`[CL]` (claim) tag. The DATE CHECK bar names the stories deliberately
left out because they are not 26 November news (COP31, Shenzhou-24,
the Cairo tanker, the Cartagena hostages, and more).

## How it is built

- `gen.py` — build-time renderer (Pillow). Draws `entry.png`
  (1024x1024, under 1 MiB) with geometry assertions: pins 18 px apart,
  label chips clear of every dot, artwork inside its art box, every
  card and ALSO item tagged, and the single-mention rules enforced.
- `main.py` — the submitted program. Stdlib only (`os`, `shutil`):
  it copies the pre-rendered `entry.png` into
  `$MAKEFUN_OUTPUT_DIR/entry.png`, byte for byte, on every run.
- `entry.png` — the pre-rendered front page, committed in the repo.
  Deterministic: re-running `gen.py` produces identical bytes.

## Run it

```sh
python3 gen.py          # re-render entry.png (needs Pillow)
python3 main.py         # copy entry.png to $MAKEFUN_OUTPUT_DIR
```

## Sources

Reuters, AP, BBC, CNN, NPR, UKMTO, ONS, KCNA, FCC. Facts follow the
26 November 2026 canon: events that happened, or were first reported,
on that day. Anything from 25 November is tagged `[CL] 25 Nov` or
listed in the DATE CHECK bar, never presented as 26 November news.

## License

MIT — see `LICENSE`.
