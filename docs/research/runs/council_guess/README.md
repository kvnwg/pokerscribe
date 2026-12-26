# Does our thinker get better if the council tells it what the others hold?

**Status, 26 December 2026, 21:30 UTC: the river question is played from commit `0a038f91c`, unread: `amateur`, `folk` and `formula` 3,100 to 3,199 are here; `formula` 3,000 to 3,099, `learned` and `gut` are missing. The rule below was written first. The second step is written and tested, but not played.** $0, offline, our own programs only. It adopts nothing.

## Like you're five

Our bot has two helpers. The **thinker** stops on a card and works the hand through anew. To do that it must guess which cards the other player has, and it guesses "you play like me, or
maybe you have anything". The **council** has watched that player all evening and has a good idea what sort of player this is. So: **what if the council whispers its guess to the thinker?**

We tried that before with an older thinker, and it helped a little (`../council_river/README.md`). Since then the thinker has learnt manners: it never makes a move that our own file almost never
makes (`known=0.01`). That made it much better. **The two were never tried together.** The council may whisper only about players it is sure of. About everybody else the thinker guesses as today.

First on the last card only, because there we can work out the answer without the luck of the cards. If that says no, we stop.

## The question

| | On rivers of two, under today's council |
| --- | --- |
| **Today's** (`council+guess`) | The council's own move where it has one. Elsewhere river search with `known=0.01`, which reads the other player by our file and thinks "it may be anything" a fifth of the time |
| **New** (`council+posterior`) | The same. But where the council is open, the search starts from the hands that the council's models give this player |

`posterior`: a kind of model counts by how well it has foretold this player. It was chosen on practice in the old test, so nothing is chosen here.

**What was known before** (bb/100; the first line from 600 sessions of the river instrument, the second from `../council_river/README.md`, "Search under the council"):

| | `formula` | `amateur` | `learned` | Mean |
| --- | ---: | ---: | ---: | ---: |
| The council's guess, in the thinker without manners | +0.41 ± 0.11 | +0.86 ± 0.15 | -0.02 ± 0.05 | +0.41 ± 0.06 |
| The manners, with today's guess, more than the council alone | +0.67 ± 0.14 | +0.47 ± 0.14 | +1.11 ± 0.14 | +0.75 ± 0.08 |

## Who sits there

| Five of | What they are | The council's kinds that sit out |
| --- | --- | --- |
| `formula`, `amateur`, `learned` | The exam's three weak kinds, tuning people (1,316,671) | G; R; T and D: those that were made from the same thing |
| `gut` | People who go by feeling, written blind (`engine/crates/gut`). Nobody opens their strategies: they are only asked, from outside. Table seed 1,317,350, never used before | none |
| `folk` | Single real people learnt by a network (`engine/crates/folk`), open seeds only (1,317,849) | none |

At the first three the council's models are nearly at home. **`gut` and `folk` are the honest half: no model was made from them.**

**One hint from outside** (26 December, `claude/one-bot-1`, "REAL STRONG PLAYERS"): in recorded hands of real strong players, at the 309 rivers where the council was open, its guess of their cards was better than today's guess with 20%, by
0.48 ± 0.13 bits. That is about guessing, not yet about winning.

## The rule, written before any row

200 sessions of 300 hands at each of the five tables (3,000 to 3,199; no earlier study used them), fresh cards. The figure is new less today's, by session, in bb/100. It is read once, when all of it is there
(`read.py rule` refuses before).

- **Yes:** the mean of the five kinds is at least 2.5 errors above zero, and no kind is 2 errors behind. Then it goes on to every street, below.
- **No:** anything else. Then it stops here, and the page says what the council's models lack.
- **No answer:** more than 1 river in 100 at a table couldn't be worked out.

**Beside it, deciding nothing:** today's search with 35% "any hand" in place of 20% (`council+35`, asked for by the manager before any row: among recorded real strong players 35% guesses river cards better, and this says whether it
costs anything at weak tables; its line is "not behind by 2 errors at the mean of the five"); the same guess with a fifth that may be anything (`posterior+0.2`); the search that is told the player's true chances (`council+truth`: is there anything to win at all?); how open the
council was; the gain by thirds of the session.

**How much it can see:** the old rows spread by 1.6, 2.1 and 0.7 a session. If these do too and the two new kinds are like `amateur`, the mean's error is about 0.06, so a gain from about 0.15 shows.

**What the figures count:** big blinds per 100 hands dealt at that table, over all hands of a session, also those without a river. So the answer stands beside the +0.75 that the rule against rare moves wins on the last card, and beside the
+1.7 that thinking on every street wins under the council.

## How it is measured

The instrument is `../council_river`'s (`engine/crates/exam/examples/council_river.rs`): the plain file (`big-tree`, read as our best bot reads it today, `never-all-in+near-all-in+tiny-first`) plays in the seat, the council sits behind the
chair with its notes and accounts, and every river of two is worked out over all hands of both, once for each way. New in it are the two tables with moods:

- **Moods last from hand to hand, as at any table.** Within a hand every decision is made by a copy as it was when the hand began. So the one who is asked "what would you do with these cards?" is the very one who
  plays. A real `gut` player also keeps one picture of the others from street to street. The rows count how often one who does would have done the same.
- **Their bets tell their cards.** The exam's three kinds bet the same sizes with every hand, so the instrument put all sizes together. These two don't, so for them each hand has its own shares of up to three groups of sizes.
- `gut` is asked 64 times with every hand, as the three old kinds are. The folk say their chances themselves (`Person::says`), so nothing is drawn.

For the three old kinds nothing changed: the check sessions of `../council_river/known` come out the same to the last digit (64 rivers).

## What each choice may cost, and how that shows

| Choice | What it may hide or cost |
| --- | --- |
| Rivers of two only, reached by the plain file | A gain or loss on earlier streets, and at tables of three. The second step looks there |
| Copies without the hand's memory at `gut` | They are a little simpler than the real ones. The rows count it |
| The council's models of the hands, not of the habits | The search still thinks that the others play on as our file does |
| The weak kinds are programs | Nothing here is about people at real tables |

## If it says yes

### 1. Every street

**The word is built:** `both:hands=posterior:COUNCIL|SEARCHER` (`engine/crates/search/src/both.rs`, `council_river::Word`, `over::Helper`). Off unless named; no bot of ours has it.

- At each decision that is searched, the searcher asks: is the council open here? If yes, the solve starts from the hands that the council's models give the other player at the round's start, by the notes as they were when the hand began. If no,
  it is today's searcher.
- Our own hands are read as ever, each move by the solve it was really played from. If the council opens in the middle of a round, the earlier move stays as it was played.
- As long as the council was shut in a hand, today's searcher itself plays, with the solves it already has. So the word costs time only where it counts.

| Test | |
| --- | --- |
| Without the word every decision is the same | The old names build the old bot; all tests of the two-in-one bot, the forks and the searcher pass unchanged |
| With the word and a council that nobody paid, every decision is the same to the last digit | `in_its_chair_it_plays_what_it_says`: 40 hands, turn and river searched |
| On the river the word is the way that is measured here, to nine digits | `the_word_is_the_way_that_was_measured`: open and shut, first and second decision |
| In its chair the bot plays what it says when it is laid open | the same test, 60 hands |
| Heard on the last card only (`posterior@river`), every decision before it is the same to the last digit | the same test, 60 hands more |

**How it will be measured:** `forks` (`engine/crates/exam/examples/forks.rs`) with **two bots in one chair** (`more:A than B`): `D` under the council with the word, and the same without it. `every.sh` plays, `every.py` reads.

- **One chair.** A coin at the start of each hand says which of the two plays. Both are asked at every decision and both keep notes, so they always know the same. Where they would play alike nothing is counted, and where they wouldn't, the
  difference is worked out by playing on. The first try had each bot in a chair of its own: one session's figure then went up and down by 32 bb/100 at `gut`, most of it luck with big pots on the last card. In one chair it is 2.
- **The flop and the turn count, at the five weak kinds.** The last card of two is the first question, and the page above has it from many more hands. So there the hand is played on without a look at the river.
- **Who sits there:** the five kinds of the river question, the same people, fresh cards, sessions from 3,200 on. **And one table of strong strangers beside them** (five of the outside bot's file), where the river counts too: the council's
  credit lets it open there as well, in 4 to 7 of 100 hands of real strong players, and then the guess would be a weak player's.
- **The others' cards are averaged too** (`--ways all`): what a player would have done with every other hand is asked, so the luck of who held what goes. For `gut` that is new: it is asked 64 times with each hand, as it was when the hand began.

**The rule**, written before any row of it. Read once, when all of it is there:

- **Every street stays** if the mean of the five weak kinds is at least 2.5 errors above zero and no table, the strangers' included, is 2 errors behind.
- **Otherwise the last card alone stays** (`both:hands=posterior@river:COUNCIL|SEARCHER`, the same word, silent before the last card), because the first question said yes to that, unless the strangers are 2 errors behind on the river. Then nothing stays.
- What stays goes to the safety test below.

**The size**, from practice sessions (their spread and their time; nobody looked at a gain). `every.py rule` refuses before all of it is there:

| Five of | A practice session's figure spreads by | Sessions that count, from 3,200 on | So its error is about | Shares, a machine with four cores each |
| --- | ---: | ---: | ---: | --- |
| `formula` | 1.4 | 300 | 0.08 | 3200 to 3350, 3350 to 3500: 1.5 hours each |
| `amateur` | 3.5 | 500 | 0.16 | 3200 to 3325, 3325 to 3450, 3450 to 3575, 3575 to 3700: 1.5 hours each |
| `learned` | 0.5 | 100 | 0.05 | 3200 to 3300: 1 hour |
| `gut` | 1.6 | 300 | 0.09 | 3200 to 3300, 3300 to 3400, 3400 to 3500: 2 hours each |
| `folk` | 1.1 | 300 | 0.06 | 3200 to 3350, 3350 to 3500: 2 hours each |
| Strong strangers (the outside bot) | 0.6, at another strong file | 200 | 0.05 | 3200 to 3400: 2 hours |

So the mean of the five has an error of about 0.045, and a gain from about 0.13 shows. All of it is about 20 hours of one machine, or 2 on thirteen.

| The choice | What it may hide |
| --- | --- |
| Play-outs with the plain file, not with `D` | What a move changes later in the hand for a bot that goes on thinking. The same for both |
| The river of the weak kinds is left out | Hands that the word plays otherwise on the flop or the turn come to other rivers, with other pots. What the word wins *there* is in neither question. The play-outs count those rivers as the plain file plays them |
| Our own hand and the others' averaged | Nothing, it only takes luck away. For `gut` a real one keeps one picture of the others from street to street, and the ones who are asked don't (counted in the river question) |
| Pots under 20 big blinds at the flop are looked at less often and count more | Nothing on average, a little more noise |
| Eight practice sessions a table for the spread | A few big pots make most of it, so the real errors may be a third larger |

### 2. Safety, before anybody calls it good

Whoever fakes a weak player knows that we now think with a wrong guess about them. `../one_bot/FOOLED.md` (on `claude/one-bot-1`) measures what that brings: the attackers `trap6` and `fcpa6` against five bots whose notes were fooled, 40 sets of notes. `D`
passed there on 26 December. The word gets the same test on the same notes with fresh cards (`safe.sh`, `safe.py`: 40 sets of notes, 6 tables of 25 hands each, for each attacker, as `D` had; `HOW=posterior@river` if only the last card stayed), and one figure more:

- **W:** what the attacker wins more a hand from five fooled `D` with the word than from five fooled `D` without it. It fails if 8 x (W - 1.645 errors) is above 5 bb/100 or if any of the three lines of `FOOLED.md` breaks. It passes if those three
  lines hold and 8 x (W + 1.645 errors) is below 5. Anything else stays open. (8: of 100 hands at most 8 are open in a planned session.)

## Start

```text
PART=gut bash docs/research/runs/council_guess/helper.sh                        # one table, on a free machine: builds, checks itself against the first machine, plays, packs unread
PART=gut FROM=3000 TO=3100 bash docs/research/runs/council_guess/helper.sh      # half of it
python3 docs/research/runs/council_guess/read.py rule docs/research/runs/council_guess/rows
```

On another machine, from your own checkout (the rows land there, in `docs/research/runs/council_guess/rows/`):

```text
git fetch origin claude/cheaper-safety-1 && git worktree add --detach ~/council-guess 0a038f91c
PART=formula setsid nohup bash ~/council-guess/docs/research/runs/council_guess/helper.sh > ~/council-guess.txt 2>&1 < /dev/null &
```

`PART` is `formula`, `amateur`, `learned`, `gut` or `folk`. The first start needs the bot's file in `~/bots/big-tree/`, 10 minutes to build and one practice session. The same command goes on after a stop. **Commit `rows/` unread.**

Every street, only after a yes on the river (`COMMIT` is named here with that yes; the shares stand under "The size"). The rows land, unread, in `docs/research/runs/council_guess/every/` of your own checkout: commit that folder.

```text
git fetch origin claude/cheaper-safety-1 && git worktree add --detach ~/council-guess-every COMMIT
PART=formula FROM=3200 TO=3350 setsid nohup bash ~/council-guess-every/docs/research/runs/council_guess/every.sh > ~/council-guess-every.txt 2>&1 < /dev/null &
```

`PART=strangers` needs the outside bot's file too (`STRANGER=.../B-small.plcp STRANGER_CARDS=.../buckets-200`), which only a few machines have.

**How long the river question takes, on four cores** (from one practice session a table on a machine that was busy with the exam, so rather too much): `formula` 1.1 hours, `amateur` 1.4, `learned` 1.1, `gut` 1.2, `folk` 1.0. All on one machine: about 6 hours.

## Seeds

Block "council-guess", 1,319,883 to 1,319,912 (`docs/research/seeds.json`).

| | |
| --- | --- |
| Cards of the river question | 1,319,883 `formula`, 884 `amateur`, 885 `learned`, 886 `gut`, 887 `folk` |
| The same five tables with every street, if the river says yes | 1,319,888 to 1,319,892; five strong strangers 1,319,893 |
| Strikes at fooled notes | 1,319,894 and 1,319,895, their practice 1,319,896 |
| Practice and speed, never counted | 1,319,911 and 1,319,912; and 1,319,200 of "council-river", whose session 2,990 every machine checks itself against |
| Who sits there | the exam's tuning people of 1,316,671; `gut`'s 1,317,350; `folk`'s open people of 1,317,849 |

No held-out table, no sealed people, no judging seed.
