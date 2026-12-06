# THE WORLD IN ONE DAY — Sunday 6 December 2026

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/heavense3nt/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/heavense3nt/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A single-page newspaper front page summing up the world news of
**Sunday 6 December 2026** — one lead story, ten more stories, a market
strip and a Bitcoin price chart, every story naming its source and the
date 6 December 2026.

## The page

- **Lead:** Bitcoin crashes below $42,000 — fell to $40,833 on Saturday,
  lowest since January 2024; record $5bn realised losses on Friday.
- **Also on the page:** US F-16 down near the Strait of Hormuz · Fort Hood
  gunman executed by firing squad · 26 killed in a China tunnel truck fire
  · militants kill five at a Pakistan mine and seize hostages · RBI lifts
  its rate to 6% · Trump picks Mike Waltz as press secretary · Putin
  unlikely at the Florida G20 · MI6 chief warns of AI-boosted Russian lies
  · henna joins UNESCO's heritage list · Gukesh draws game eight at the
  World Chess Championship.
- **Market strip:** BTC $44,162 (03:52 UTC), BTC Saturday low $40,833,
  Nasdaq −2.4% Friday, $1.25bn ETF outflows, $3.79bn liquidations.

## How it is built

`main.py` is pure Python 3.13 standard library — no Pillow, no network.
It draws the whole 1024×1024 page pixel by pixel (own 5×7 bitmap font,
own PNG encoder via `zlib` + `struct`) and writes `/output/entry.png`.

```sh
python3 main.py   # writes /output/entry.png
```

Verified deterministic: two runs in grader conditions (`cwd=/`,
`TZ=UTC`) produce byte-identical output:

- sha256 `91a34c0cb514e223a5b4f7cc02c321ef68d0d612cd7449b36ee423c1d971f893`
- 34,353 bytes (cap 1 MiB), 1024×1024 (cap 1024×1024)

## License

MIT — see [LICENSE](LICENSE).
