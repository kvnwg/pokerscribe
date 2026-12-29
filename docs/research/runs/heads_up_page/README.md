# A page to play heads-up against a bot of ours

29 December 2026, $0, offline. The owner asked: "let me play headsup against it". It is a private page of the owner's; play chips only.

**Which bot.** Our best bot's file knows tables of six only: with two players other hands are good, and the button pays the small blind. So this is a heads-up file
made here with the same trainer and the same 200 card groups (`spec.json`): 100 big blinds, the `standard` tree of `abstract_game`, seed 1,320,391. It plays by its
book. No council, no thinking, none of the best bot's file in it. **It is no version of our best bot, and nothing is decided on it.**

**How it runs in a browser.** The card tables have 139 MB, too much for a page. So 10,000 hands are dealt beforehand (seed 1,320,392, none picked) and carry each
player's card group on every street. The page looks up the bot's chances for its own group and draws. The person has the same bet sizes as the tree, so no bet has to be
read as another one. The chances are rounded to 1 in 90. The next hand is always the same step further in the list, from a random start.

**Why it would move so** (the owner's wish, 29 December 2026: a feature "that also explains its choice"). The hint button gives the bot's chances with the person's cards
and a reason in words (`page/why.js`). The book has chances, no reasons, and the page says so. What it says is worked out from the book: every hand the other
player can hold, each as likely as the book makes it after the moves so far; how often the person's hand wins against those; the price of a call; how often they fold
to a bet, and how often the person wins against those that stay. It knows neither the bot's cards nor the cards to come. Before the river, the winning chance is
a sample of 400 boards, good to about 3 points. For this the page also gets the card groups of all hands on every dealt board (25 MB, loaded in pieces).

## Steps

```bash
(cd engine && cargo build --release -p abstraction -p blueprint -p play)
B=engine/target/release
$B/abstraction-build build --out K200 --buckets 200                               # about 9 minutes on 4 cores
$B/blueprint train --spec docs/research/runs/heads_up_page/spec.json --dir RUN --until 64000000 --every-minutes 10     # "abstraction" in the spec: K200
$B/heads-up-page --strategy RUN/strategy-64000000.bps --tables K200 --out PAGE --seed 1320392
cp tools/heads_up/page/* PAGE/
python tools/heads_up/check.py PAGE                                               # the whole tree, all chances and all hands, without our engine
node tools/heads_up/check.js PAGE random 20000 | python tools/heads_up/check.py PAGE -     # the page's own code, to the chip
node tools/heads_up/check.js PAGE why 200 | python tools/heads_up/check.py PAGE why       # the figures behind the reasons, counted once more
node tools/heads_up/check.js PAGE call                                            # must agree with the engine's figure for `call`
$B/heads-up-page --strategy RUN/strategy-64000000.bps --tables K200 --against call,jam,tag,tag-loose,mixed --seed 1320393
$B/heads-up-page --strategy RUN/strategy-64000000.bps --tables K200 --against "blueprint:FIRST.bps?tables=K200" --seed 1320393 --deals 1000000     # FIRST: 12.5M rounds
$B/blueprint lbr --strategy RUN/strategy-64000000.bps --abstraction K200 --hands 20000 --seed 1320393
```

## Results, 29 December 2026

The training took 52 minutes on 4 cores for 64,000,000 rounds. All checks pass: 36,092 decision points, 7,215,672 rows of chances, 10,000 hands with everybody's card
groups, 20,000 played hands to the chip, and the figures behind 200 reasons, recounted by a second program.

Heads-up, 100 big blinds, in bb/100, both seats of every deal:

| Against | The file (64M rounds) |
| --- | --- |
| its own first version (12.5M rounds) | +13.4 ± 0.8 |
| `call`, always calls | +230.0 ± 2.5 (the page's own code: +223.0 ± 11.2) |
| `jam` | +111.9 ± 1.9 |
| `raise` | +224.7 ± 4.6 |
| `tag` | +33.4 ± 1.1 |
| `tag-loose` | +29.3 ± 1.2 |
| `mixed` | +78.4 ± 1.7 |
| LBR (fcpa, rounds 3 and 4), which reads its whole book | -142 ± 12 |

The first line is a win over a relative: it shows that the practice helped and is no claim of strength. The last line says how open it is to somebody who holds its
book. **It hasn't met a strong heads-up player**, and nothing here says how it would do there.
