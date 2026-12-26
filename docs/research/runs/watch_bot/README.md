# Watching the small bot play

25 December 2026, $0, offline. The owner asked for a page on which he watches the small bot of the play table (`docs/PLAY_TABLE.md`) among good
players: they move by themselves, and at every decision of his bot the page waits until he presses "Next". The page itself is a private artifact.

**At the table.** Place 0: the small bot alone (10 card groups, 6 million rounds), without the council. Places 1 to 5: the outside bot's file B, played by
our own reader (`docs/research/runs/outside_bot/README.md`). Everybody has 100 big blinds in every hand, blinds 50 and 100.

**Nothing is made up or picked.** 200 hands in a row from one seed, all of them on the page. The chances beside a move are the very ones it was
drawn with. The hands aren't in this repository; the steps below make the same ones again.

## Steps

```bash
(cd engine && cargo build --release -p play -p outside)
engine/target/release/small-bot SMALL                                             # about 10 minutes on 4 cores
docs/research/runs/outside_bot/download.sh OUTSIDE                                # 28.6 GB
BOT="blueprint:SMALL/strategy.bps?tables=SMALL/tables&read=never-all-in+near-all-in&map=1"
B="plcp:OUTSIDE/weights/B-local-2e10.plcp?tables=OUTSIDE/data/buckets-200"
engine/target/release/watch-record --bot "$BOT" --others "$B" --hands 200 --seed 1318246 --out PAGE/hands.json
python tools/watch/check.py PAGE/hands.json                                       # the rules, without our engine
cp tools/watch/page/index.html PAGE/
```

**Another bot**, the big one for example: give its name as `--bot`, and change the texts between the marks `WHO` and `LONG` in the page. Any name the table
knows works, if the player can say its chances.

## What the small bot wins there in the long run

One small bot among five of B, 1,000,000 deals each played from all six seats (6 million hands), search off, seed 1,318,247. bb/100, one standard error:

| Figure | The small bot |
| --- | --- |
| **All-in luck removed** | **-7.30 ± 0.30** |
| Plain chips | -7.43 ± 0.32 |

No illegal move on either side. Folding every hand loses 25. Our best big file was 1.41 ± 0.15 behind B (`docs/research/runs/outside_bot/full_size/RESULTS.md`). It is a
reading on one small file and one set of deals, not a gate, and nothing is decided on it. The number of hands was fixed before the run. A trial of 18,000 hands on 1,318,248 came first, for the speed only.

The 200 hands on the page end at -24.46 big blinds. Luck alone moves 200 hands by about 140 (one standard error, from the plain figure of the 6 million).

```bash
engine/target/release/outside-match --strategies "$B,SMALL/strategy.bps?read=never-all-in+near-all-in" --tables SMALL/tables --map on \
  --deals 1000000 --seed 1318247 --aivat off
```

## What is checked

| Check | By |
| --- | --- |
| Every move is legal, whose turn it is, what it costs, who wins, every chip | `tools/watch/check.py`, its own small rule book in Python |
| Every hand's chips add up to zero, and the bot's move had a chance above zero | the same |
| The bot's move is nowhere on the page before the press, at every state the page shows | a small program that pressed "Next" through all 200 hands in a browser, on a phone's and a computer's size. It isn't in this repository: nothing in here may steer another program (`app/tests/test_interact.py`) |
| The chips and the score on the page are the engine's | the same |

## Seeds

1,318,246 to 1,318,255 (`docs/research/seeds.json`, "watch-bot"): 1,318,246 the 200 hands, 1,318,247 the long run, 1,318,248 practice hands of test players
while the page was built and the trial for speed, the rest held. The small bot's own are 1,317,701 and 1,317,702.
