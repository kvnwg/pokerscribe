# Watching our bots play

25 and 26 December 2026, $0, offline. The owner asked for a page on which he watches his bot play: the others move by themselves, and at every decision
of his bot the page waits until he presses "Next". Since 26 December he chooses at the top who plays and at whose table. The page itself is a private artifact.

| Who plays (place 0) | What it is |
| --- | --- |
| **My best bot** (first choice) | `big-tree` with today's council, the one that passed the third exam |
| **My best bot, thinking ahead** (still in its test) | The same, and where the council plays as the file, the `full` search of `docs/research/runs/search_road/PLAN.md` (branch `claude/search-road-1`) works the move out. Council and search sit in one seat, the way of `both:` in `engine/crates/exam/examples/forks.rs` |
| **The simple bot** | The small bot of the play table (`docs/PLAY_TABLE.md`): 10 card groups, 6 million rounds, no council |

| At whose table (places 1 to 5) | Who they are |
| --- | --- |
| **Five everyday players** (first choice) | One table of the folk (`engine/crates/folk/README.md`): table 0 of the open seed 1,317,860. No sealed seed was touched |
| **Five good bots** | Five copies of the outside bot's file B, played by our own reader (`docs/research/runs/outside_bot/README.md`) |

Everybody has 100 big blinds in every hand, blinds 50 and 100, no rake.

**Nothing is made up or picked.** For each of the six pairs 200 hands in a row from one seed, played as one session, all of them on the page. The council keeps its
notes through the 200. The chances beside a move are the very ones it was drawn with. The hands aren't in this repository; the steps below make the same ones again
(the seconds differ, and a file may only be used by who has it).

**Where a move came from** stands beside it: "from its book" (the file), "it has noticed something about how ... plays" (the council changed the file's
answer; the page then shows what the book would have said), or "worked out at the table" with the seconds it took. A change by less than 1 in 100, or of a bet by
less than 5%, counts as the book. The seconds are those of one core of a free cloud machine with two such games running side by side.

## Steps

```bash
(cd engine && cargo build --release -p play -p outside -p abstraction)            # with claude/search-road-1 merged in for the thinking bot (live-turn, stop)
engine/target/release/small-bot SMALL                                             # about 10 minutes on 4 cores
engine/target/release/abstraction-build build --out K200 --buckets 200            # about 9 minutes on 4 cores
docs/research/runs/outside_bot/download.sh OUTSIDE                                # 28.6 GB
W=engine/target/release/watch-record
READ="read=never-all-in+near-all-in&map=1"
FILE="BIG_TREE/strategy.bps?tables=K200&$READ"
SMALL_BOT="blueprint:SMALL/strategy.bps?tables=SMALL/tables&$READ"
BEST=(--council "council:$FILE&salt=1&home=seat&pays=0.06&credit=7.5" --plain "blueprint:$FILE")
FULL="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2@blueprint:$FILE"
B="plcp:OUTSIDE/weights/B-local-2e10.plcp?tables=OUTSIDE/data/buckets-200"
$W "${BEST[@]}"                  --others folk:1317860/0 --hands 200 --seed 1319421 --out PAGE/best-people.json
$W "${BEST[@]}" --thinks "$FULL" --others folk:1317860/0 --hands 200 --seed 1319421 --out PAGE/thinking-people.json
$W --bot "$SMALL_BOT"            --others folk:1317860/0 --hands 200 --seed 1319421 --out PAGE/simple-people.json
$W "${BEST[@]}"                  --others "$B" --hands 200 --seed 1319422 --out PAGE/best-bots.json
$W "${BEST[@]}" --thinks "$FULL" --others "$B" --hands 200 --seed 1319422 --out PAGE/thinking-bots.json
$W --bot "$SMALL_BOT"            --others "$B" --hands 200 --seed 1318246 --out PAGE/simple-bots.json
for x in PAGE/*.json; do python tools/watch/check.py $x; done                     # the rules, without our engine
cp tools/watch/page/index.html PAGE/
```

The council's short name stands for the whole one in `app/play/bots.py`: 200 practice hands with either came out the same to the last digit.

**Another bot or table:** a line in `WHO` or `TABLE` and its lines in `LONG` in the page, and its hands beside it. Any name the table knows works as `--bot`, if the player can say its chances.


## The 200 hands

All 1,200 pass `tools/watch/check.py` and the test in the browser. Big blinds won in 200 hands, which is mostly luck and measures nothing:

| Who plays | At the everyday players: result; decisions: book, noticed, worked out | At five of B |
| --- | --- | --- |
| Best bot | +339.97; 264, 19, 0 | -139.23; 311, 0, 0 |
| Thinking ahead | +314.21; 233, 13, 39 | -55.47; 222, 3, 88 |
| Small bot | +74.04; 255, 0, 0 | -24.46; 295, 0, 0 |

- **Whose decisions count as "noticed" here:** every one at which the council's chances differ from the file's at all. The page counts the smallest changes as the book.
- **A move worked out took 1.7 seconds in the middle, 11.8 at most** (127 of them).
- **Beside the strong bots the council left the book 3 times** in the thinking bot's hands, never in the best bot's.
- A page with a planted leak (the move shown before the press) was refused by the browser test.

## What each wins in the long run

What the page says beside the 200 hands. bb/100, one standard error, before rake.

| | Everyday players | Five of B |
| --- | --- | --- |
| **Best bot** | **+41.8 ± 2.2** (1,000 tables, 300,000 hands); the house would take about 10.8 of it, so about +31 is left (`../exam/after/RESULTS.md`; the cut on branch `claude/gifted-hypatia-gvgjrh`, its section 4) | -1.3 ± 0.3, "about even" on the page (the same section) |
| **Thinking ahead** | not known, still in its test, and the page says so | the same |
| **Small bot** | **+10.4 ± 2.1**, the same 1,000 tables and cards (`folk play`, seed 1,317,844, sessions 0 to 999, 26 December) | -7.30 ± 0.30, below |

### The small bot among five of B

One small bot among five of B, 1,000,000 deals each played from all six seats (6 million hands), search off, seed 1,318,247. bb/100, one standard error:

| Figure | The small bot |
| --- | --- |
| **All-in luck removed** | **-7.30 ± 0.30** |
| Plain chips | -7.43 ± 0.32 |

No illegal move on either side. Folding every hand loses 25. Our best big file was 1.41 ± 0.15 behind B (`docs/research/runs/outside_bot/full_size/RESULTS.md`). It is a
reading on one small file and one set of deals, not a gate, and nothing is decided on it. The number of hands was fixed before the run. A trial of 18,000 hands on 1,318,248 came first, for the speed only.

Luck alone moves 200 hands there by about 140 big blinds (one standard error, from the plain figure of the 6 million), at the everyday players by about 170.

```bash
engine/target/release/outside-match --strategies "$B,SMALL/strategy.bps?read=never-all-in+near-all-in" --tables SMALL/tables --map on \
  --deals 1000000 --seed 1318247 --aivat off
```

## What is checked

| Check | By |
| --- | --- |
| Every move is legal, whose turn it is, what it costs, who wins, every chip | `tools/watch/check.py`, its own small rule book in Python |
| Every hand's chips add up to zero, and the bot's move had a chance above zero | the same |
| The bot's move is nowhere on the page before the press, at every state the page shows | a small program that pressed "Next" through all 200 hands of all six pairs in a browser, on a phone's and a computer's size. It isn't in this repository: nothing in here may steer another program (`app/tests/test_interact.py`) |
| The chips and the score on the page are the engine's | the same |

## Seeds

1,318,246 to 1,318,255 (`docs/research/seeds.json`, "watch-bot"): 1,318,246 the 200 hands, 1,318,247 the long run, 1,318,248 practice hands of test players
while the page was built and the trial for speed, the rest held. The small bot's own are 1,317,701 and 1,317,702.

1,319,421 to 1,319,430 ("watch-page"): 1,319,421 the cards at the everyday players, the same for all three bots; 1,319,422 the cards of the best bot and of the
thinking one at the five of B; 1,319,424 practice; the rest held. The everyday players themselves: `engine/crates/folk/DECISIONS.md`, "Seeds".
