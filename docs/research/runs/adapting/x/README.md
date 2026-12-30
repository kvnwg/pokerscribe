# Step X: what does it cost to rest the rule after strange bets? ($0)

**ANSWER (read once, 28 December 2026, 19:39 UTC, $0): NO. `unless=odd` stays out, the rule stays as it is.** The manager was told at once: "STEP X: G".

**Like you're five.** When our bot thinks, it has a rule: never make a move that its big book hardly ever makes. That rule helps against ordinary weak players. It hurts when somebody bets strange sizes, because then the book itself is lost. The new form keeps the rule until somebody else bets a strange size, and lets it go for the rest of that hand. Here we ask what that costs against the players the rule was bought for.

## What came out

What `known=0.01&unless=odd` wins more than today's `known=0.01`, bb/100, ± by session ([`result.txt`](result.txt)). The last three columns say on which street, worked out after the reading:

| Table | Hands | **New less old** | Flop | Turn | River |
| --- | --- | --- | --- | --- | --- |
| `small` | 60,000 | -0.17 ± 0.07 | -0.01 ± 0.01 | -0.02 ± 0.04 | -0.15 ± 0.05 |
| `second` | 60,000 | -0.30 ± 0.09 | -0.08 ± 0.02 | -0.11 ± 0.04 | -0.11 ± 0.05 |
| the outside bot | 345,000 | -0.50 ± 0.15 | -0.04 ± 0.03 | +0.02 ± 0.10 | -0.48 ± 0.10 |
| **The strangers together** | | **-0.32 ± 0.06** | -0.04 ± 0.01 | -0.04 ± 0.04 | -0.25 ± 0.04 |
| `formula` | 303,000 | +1.06 ± 0.22 | +1.42 ± 0.14 | +0.30 ± 0.14 | -0.66 ± 0.12 |
| `amateur` | 510,000 | **-3.28 ± 0.22** | -0.18 ± 0.05 | -1.17 ± 0.16 | -1.93 ± 0.13 |
| `learned` | 551,700 | -0.24 ± 0.15 | +0.48 ± 0.07 | +0.25 ± 0.11 | -0.97 ± 0.08 |
| **The weak kinds together** | | **-0.82 ± 0.12** | +0.57 ± 0.06 | -0.21 ± 0.08 | -1.19 ± 0.06 |
| Folk, `still` (shown only) | 120,000 | -0.95 ± 0.38 | +0.16 ± 0.11 | -0.15 ± 0.21 | -0.96 ± 0.31 |
| Folk, `tiny` (shown only) | 36,000 | -5.35 ± 1.72 | +0.10 ± 0.35 | -0.16 ± 0.67 | -5.28 ± 1.55 |

- **By the rule:** both groups had to be over -0.30 with 2.5 errors. At worst they are -0.48 (strangers) and -1.11 (weak kinds). `amateur` breaks its own limit of -1.0 too, at worst -3.83.
- **So the rule against rare moves earns its place even after strange bets,** above all on the river, at every one of the eight tables.
- **What step W found stands:** against the learner who bets strange sizes all the time, resting brings back 90 ± 26. It just costs too much against everybody else.
- **A guess for another day, not a result:** all of the damage is on the turn and the river. On the flop alone resting costs the strangers 0.04 ± 0.01 and wins 0.57 ± 0.06 at the weak kinds, and the learner's winnings through the rule were on the flop too (127 ± 16 in step W). A rule that rests **on the flop only** could keep both good sides. I saw this in these rows, so it would need a small change of the engine and fresh cards on both tests. Nothing of it is prepared.
- **When it was read:** at the manager's word of 19:40 UTC, before anybody had opened a row. Every row of the six tables that the rule asks was there. Only `tiny`, shown only, had 120 of its 200 sessions, and its figure stays at that. The four sessions that two machines played came out the same, digit for digit.
- **The errors came out up to twice as large as planned at `amateur` and `formula`** (0.22 instead of 0.11). The practice was on `big-tree` and small. The answer doesn't hang on it.

**Everything below was written before the first counted hand.** It was ready at 08:42 UTC, step W said yes at 09:57 ([`../README.md`](../README.md#letting-the-rule-rest-after-strange-bets-mends-all-of-it)), and the eight machines began at 10:01.

## Who plays against whom

- **New:** today's best bot with `known=0.01&unless=odd`. **Old:** today's best bot, `known=0.01`. Nothing else differs. Both stand on `five` with its council and think on the flop, the turn and the river.
- **Without `five`'s mend for very big raises, in both.** That is the form in which it sat its exam. So after very big raises before the flop the two are compared in hands that the real best bot would partly fold or call differently. The next version's exam sees the whole bot.
- **Both sit in one chair** (`more:NEW than OLD`): a coin says before each hand who plays, both are asked at every decision, and only the moves in which they differ are priced. On the last card every hand of both is worked out.
- **The tables:** five of a stranger (`small`, `second`, the outside bot), five of a weak kind (`formula`, `amateur`, `learned`), and beside the rule the folk as they always play (`still`) and the folk who bet one big blind instead of checking (`tiny`).
- **What it can't seat:** one stranger among five of ours. The count in one chair doesn't have that seating. The next version's exam does.

## Do both have to think?

**No, only where they can differ.** Up to somebody else's strange bet the two share all their thinking. In 1,200 practice hands the count came out the same to the last digit as with two separate bots, and the thinking took half to three quarters of the time. Where the council plays by itself, nobody thinks.

## What the practice says

On `big-tree`, because `five` and the outside bot aren't on my machine. 2,400 to 4,800 hands a table, never counted. I looked at the spread and the time, not at who was ahead.

| Table | Hands that differ | Spread a hand, bb | Core seconds a hand | Error after 25 core hours | Planned hands | Error to expect |
| --- | --- | --- | --- | --- | --- | --- |
| `small` | 0.1% | 0.05 | 0.22 | 0.01 | 60,000 | 0.02 |
| `second` | 0.04% | 0.16 | 0.22 | 0.03 | 60,000 | 0.07 |
| the outside bot | not known | guessed 1.0 | guessed 0.25 | 0.17 | 345,000 | 0.17 |
| **The strangers together** | | | | | | **0.06** |
| `formula` | 4.1% | 0.62 | 0.36 | 0.12 | 303,000 | 0.11 |
| `amateur` | 3.3% | 0.79 | 0.28 | 0.14 | 510,000 | 0.11 |
| `learned` | 5.6% | 1.08 | 0.45 | 0.24 | 551,700 | 0.14 |
| **The weak kinds together** | | | | | | **0.07** |
| Folk, `still` | 3.8% | 1.14 | 0.30 | 0.21 | 120,000 | 0.33 |
| Folk, `tiny` | 5.3% | 3.70 | 0.37 | 0.75 | 60,000 | 1.5 |

- **Our own two strangers hardly ever bet a strange size,** so there the two bots are nearly the same bot. Among strangers the question is the outside bot.
- **The spreads are rough,** a third up or down is possible: a few big pots make most of it. The time is from my machine when it is quiet (`amateur` and `learned` measured, the others worked out from hands played beside other work).

## The rule, written before

**X is a YES if all three hold,** x being what the new one wins more than the old one, in bb/100, with errors by session:

1. **The strangers together:** x less 2.5 errors is over -0.3.
2. **The three weak kinds together:** x less 2.5 errors is over -0.3.
3. **Nobody alone pays much for the others:** for each of the six tables x less 2.5 errors is over -1.0.

Otherwise it is a NO. **And a yes counts only if step W said "resting mends it".**

- **The one change to the manager's proposal:** the weak kinds are asked together, not each by itself. Each by itself within 0.3 needs about 360 core hours, eight machines for half a day. Part 3 stands in for it, more loosely.
- **The chance of a yes,** if the errors come out as expected: 0.96 if resting costs nothing at the weak kinds, 0.6 if it costs 0.1 there, 0.1 if it costs 0.2. A real loss of 0.3 passes 1 time in 160.
- **Shown without a rule:** the folk, the three streets, how many decisions differ.
- **It is read once,** when every row is there. If the machines are needed before, the manager may call the reading without having opened a row: then what is there counts by the same rule, if at least half of each of the six tables is there (`read --now`). Nobody opens a row before.
- **What a yes does:** `unless=odd` rides in the next version's exam. Nothing changes in the best bot before that exam and the owner's word. **What a no does:** the rule stays as it is.

## Who plays which set

| Set | Plays (sessions of 300 hands) | Files the machine needs | Hours |
| --- | --- | --- | --- |
| 1 | `learned` 0 to 612 | `five` | 5.7 |
| 2 | `learned` 613 to 1,225 | `five` | 5.7 |
| 3 | `learned` 1,226 to 1,838 | `five` | 5.7 |
| 4 | `amateur` 0 to 999 | `five` | 5.8 |
| 5 | `formula` 0 to 779 | `five` | 5.8 |
| 6 | `amateur` 1,000 to 1,699, `formula` 780 to 1,009 | `five` | 5.8 |
| 7 | the outside bot 0 to 1,149 | `five`, the outside bot | 6.0 |
| 8 | `second`, `small`, `learned` 0 to 3 again, the folk | `five`, `second`, `small` | 5.9 |

The hours are for a machine like mine with nothing beside it, and 10 to 15 minutes more for building. One that is a fifth slower needs seven. The four sessions that set 8 plays again must come out as set 1's, digit for digit.

**The files:** `five` at `~/bots/five/strategy.bps` (sha256 `8853ca44...`), `second` at `~/bots/second/strategy.bps`, `small` at `~/bots/stranger/strategy.bps`. They come from the machines that hold the locked copies, `claude/exam-thinker-1` among them, with a key from the manager. The program checks every sha256. It finds the card tables and the outside bot's small file by itself if an exam left them anywhere in the home folder, and otherwise makes them (about 15 and 50 minutes, the second with 11 GB of memory). 4 cores, 15 GB of memory, 5 GB of free disk.

## The command

The same on every machine but for the number:

```
cd /home/user/pokerscribe; git fetch -q origin claude/people-kind-1 && git worktree add -f --detach ~/step-x FETCH_HEAD
SET=3 setsid nohup python3 ~/step-x/docs/research/runs/adapting/x/x.py play > ~/step-x.txt 2>&1 < /dev/null &
```

- **It saves by itself,** about once an hour, unread: folder `docs/research/runs/adapting/x/rows/` on the branch that is checked out in `/home/user/pokerscribe`. The first line of the commit says how far it is: "STEP X, set 3: everything is here, unread", "through learned 1405", "ALL DONE", or "FAILED".
- **If it stops,** `~/step-x.txt` says why. The same second line goes on where it was. A stop costs at most ten minutes.
- **Keep a background wait open** on the program, or the container is put to sleep. Nothing heavy beside it.
- **Every machine has to play from the same commit of the engine and the settings.** I don't change either after the start. Nobody else merges into this branch while it runs.
- **The reading is mine:** `python3 x.py collect BRANCH ...`, then `python3 x.py read`.

**Seeds:** cards 1,319,271, each table with session numbers of its own (100,000 apart). The weak players are 1,316,633 of the exam's tuning range, whom no weak table has met before. The folk are the open people of 1,317,857. Practice 1,319,277 to 1,319,280 with the players 1,316,601 and 1,316,602 and the people 1,317,858. No judging seed, no held-out table, no sealed people.

**Checked before (28 December):** all tests of the four crates (`search`, `abr6`, `exam`, `council`: 630 pass, 16 are the slow ones that only run at night), the program's own tests (`tools/council/tests/test_step_x.py`), the old bot's name held against `FROZEN_FIVE.md` by a test, and a trial of the whole program with two sessions at seven of the eight tables (`SET=0 BASE=big-tree`). **Not tried here:** a hand on `five` and a hand against the outside bot. If one of them doesn't work, the set stops at once and pushes a commit that says FAILED.
