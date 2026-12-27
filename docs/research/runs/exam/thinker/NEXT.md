# The exam after `five`'s: today's best bot with every small part that has passed its own test

**Status, 27 December 2026, 05:50 UTC: being prepared, nothing counted is played.** The kit, its reader, the deal, the finer ruler and their tests are written. $0. It starts only by the manager's word.

**Like you're five.** Our best bot gets a few small improvements. Each one passed a little test of its own. This exam asks: with all of them in at once, is the bot really better, and does nothing break? The improvements are small, so we don't let two bots play side by side and compare their money. We put both in one chair and look only at the moments where they disagree.

## What sits in it

**Who:** the winner of `five`'s exam, plus each part below that has passed by then. If `five` fails, the same on `big-tree` with `D`'s thinking. **Against:** today's best at that moment, which is the same bot without the parts.

| Part | In the settings | Its own test | State, 05:30 UTC |
| --- | --- | --- | --- |
| **The council's guess** of the others' hands, on the last card | `guess=yes` | +0.24 ± 0.03 at five weak kinds (about +0.13 ± 0.04 at the exam's three), +0.00 ± 0.03 among strong strangers | **Passed, its safety test too** (`claude/cheaper-safety-1`, 03:11 UTC) |
| **`B`, the leaning search,** on the last card or on every street | `leaning=river` or `every` | +0.31 ± 0.09 over today's rule at the outside bot | **Off until it holds against today's best** under the council: no weak kind 2 errors behind, no attacker wins more (the manager, 03:21 UTC). Playing at `claude/anchored-1`. [Why](#a-question-before-b-goes-in-it-may-lose-at-the-weak-tables) |
| **`five`'s own mend** for very big raises | `mend=both:SHA256` or `new:SHA256` | A learner of a million hands wins 31 ± 13 from `five` with it, 115 ± 8 without. **Under the council it costs** 0.22 ± 0.21, 0.87 ± 0.32 and 1.03 ± 0.28 at the weak tables | **Passed** (`claude/trainer-average-1`, 04:41 UTC). Its file lies on that machine alone. [Who should have it?](#the-mend-belongs-in-both-bots-or-in-neither) |

**On the day no code changes:** one command writes the choice and everything that follows from it, a second deals the parts out, and both files are one commit:

```text
python3 docs/research/runs/exam/thinker/kit/next_version.py choose base=five guess=yes leaning=no mend=no          # or mend=both:SHA256
python3 docs/research/runs/exam/thinker/kit/deal_next.py
```

Until then the kit refuses every counted hand (`"open"` in `kit/settings-NEXT.json` isn't empty).

## The rule: not one word is new

The owner's nine lines for bots that think (`PLAN.md`, "The rule") stand as they are: 2.5 errors in test 1 and again in test 2 on fresh cards, among strong files (with the strangers alone at least 2) or at the weak tables; no weak kind over 2, strong files in both seatings within 0.75, fcpa6 within 5, wide-T within 20, errors included; the exam's look at itself.

**Every limit holds against three bots,** as in `D`'s and `five`'s exams: today's best, the same bot without its thinking, and the fixed file R+. Otherwise three small steps down would pass one after the other.

## How the lead is measured: both in one chair

- **At each hand's start a coin says which of the two plays.** Both are asked at every decision and both keep their notes. Only where they differ is the move priced, by playing the hand on. Where they agree nothing is counted, so there is no luck in it.
- **A last card of two players is worked out whole,** over every hand of both, as the guess's and `B`'s own tests did ([why](#why-last-cards-are-worked-out-whole)). Everything before it, and last cards of three and more, are priced by playing on, as before.
- **The exam tests this new ruler on itself** (`check-direct`): it measures something that is there for certain, `D`'s thinking over no thinking, in one chair and beside it by the two counts of before. Both have to agree within 3 errors, and the first has to see it. If not, the exam says nothing.
- **Not in one chair:** the other seating (one strong file among five of ours) and the attackers. The engine can't do it there, so they are counted as before.

## The sizes, and the chances

`python3 next_sizes.py`, 10,000 made-up exams a cell. In brackets: how often there is a clear win among strong files / at the weak tables / how often no limit breaks.

**The guess alone, whoever has the mend as long as both have it or neither.** 50,000 hands a test at each strong table and in the other seating; at the weak ones:

| Hands at each weak table (`amateur` twice) | Error of one test there | Worth what its test said (+0.13) | Only as sure as that test is | Half of it | Nothing | On 16 machines |
| --- | --- | --- | --- | --- | --- | --- |
| 100,000 | 0.036 | 78 | 69 | 7 | 0 | 6 hours |
| **200,000, as planned** | **0.025** | **98** (0 / 100 / 98) | **89** (1 / 91 / 98) | 31 (0 / 32 / 98) | 0 | **8.5 hours, dealt** |
| 400,000 | 0.018 | 98 | 96 | 79 | 0 | about 12 hours |

- **So the exam is worth playing for the guess alone: about 9 chances in 10.** The bar was one in two. But it is a small thing: +0.13 bb/100 at the weak tables and nothing among strong files.
- **Among strong files the guess does almost nothing,** because the council is rarely open there. 50,000 hands are enough to hold the limits.
- **The other seating is calm:** in 1,800 practice hands with five of each, the two bots differed by exactly nothing.
- **400,000 hands** would buy 7 chances in 100 for 4 more hours on sixteen machines. I left it at 200,000. One number in `next_version.py` (`HANDS`) changes it.

**If `B` comes in,** the same command changes the sizes: 200,000 hands at every strong and weak table, about 11 hours. `B` on every street hasn't been measured with this ruler, so for that the figures are a guess.

| In the new version | Worth what the tests said | Only as sure as those tests are | Half of it | Nothing |
| --- | --- | --- | --- | --- |
| The guess and `B`, if `B` is worth +0.31 everywhere | 99 | **99** | 64 | 0 |
| The guess and `B`, if it loses at the weak tables as feared below | 3 | **25** | 3 | 0 |

**A bot that is no better never got a yes, in 10,000 tries of each.**

## The mend belongs in both bots, or in neither

| Who has it | Chance to pass, only as sure as the tests | What the exam then says |
| --- | --- | --- |
| **Both** (`mend=both:SHA256`) | **89** | Whether the guess helps. The mend's own test has judged the mend |
| Neither (`mend=no`) | **89** | The same, about a bot that is still open to very big raises |
| The new one alone (`mend=new:SHA256`) | **10** | "Don't adopt", about always: the mend costs 0.7 at the weak tables on average, the guess wins 0.13 back |

- **I would give it to both.** Its rule said beforehand what its yes means: the mended file may stand where the plain one stands in exams (`runs/preflop_search`, part 8). `big-tree`'s mend came in the same way, by its own test and the owner's word, without an exam.
- **Then its price isn't hidden:** what it costs at the weak tables is taken off `five`'s lead over the fixed file, where the limits use it.
- **If the mend gets cheaper** (`patch-open=plain`, its part 9, being tested now): that is a word more in the same command, `'mend=both:SHA256&patch-open=plain'`, once its engine is on main.
- **What this needs first:** the owner's word that the mend is in our best bot, and its file on sixteen machines (18 MB). It may not leave its own machine yet.

## Why last cards are worked out whole

**Found on practice hands, 27 December, 04:00 UTC.** Playing a last card on means the whole pot or nothing. At `amateur` one hand was off by about 2.6 big blinds, and **one big pot on one last card made 99% of it.** `D`'s own rows say the same: off by 1.6 to 4.2 at the weak tables on the last card. By that ruler nobody sees a guess worth +0.13, not in ten million hands. (The first chances on this page, 52 and 82 of 100, came from a noise of 0.5. That was wrong.)

**So both bots' last card is now worked out over every hand they and the other could hold** (`--rivers whole`, `exam::forks::Job::rivers`; the arithmetic is the truth test's, `search::quality::rest`). Only the ruler changed, no rule and no limit.

| Does it say the same as the old one? | The old way | The new way | Apart |
| --- | ---: | ---: | ---: |
| Five of our file, alike before the river | 610 | 598 | -12 ± 22 |
| Five of our file, on two ways | -107 | -112 | -6 ± 8 |
| `formula`, alike | 1,216 | 1,165 | -52 ± 27 |
| `formula`, on two ways | -298 | -295 | +3 ± 12 |
| `amateur`, alike | -1,484 | -1,481 | +3 ± 29 |
| `amateur`, on two ways | 569 | 564 | -5 ± 17 |
| `learned`, alike | 1,462 | 1,508 | **+46 ± 16** |
| `learned`, on two ways | -108 | -103 | +5 ± 10 |

(1,600 tables of 50 hands each, by hand with `RIVERS=1600`; chips a table on the last card. "Alike": one of the two bets everything, but only from the river on. "On two ways": they come there with different hands.) **At `learned` the new way says 3% more, and that is probably no luck (2.9 errors).** I think it is the sorting of bets described below, but I haven't shown it. Three in a hundred of a lead of 0.13 is nothing.

Two equal bots leave exactly nothing, and it gives what plain chips give (`engine/crates/exam/tests/forks.rs`).

**What isn't exact in it:** a weak player can't tell his chances, so he is asked 64 times with each hand, and his bets are sorted into at most three sizes. Lines that come up less than twice in a thousand are played on by our file. All of it is as in the guess's own test, and both bots are priced against the same answers.

**The noise that is left** comes from saving time: a hand with a small pot on the flop is looked at only sometimes, and counts up to ten times then (`python3 next_spread.py`, from the 12,192 rivers of the guess's own test; big blinds a hand):

| Five of | Every hand looked at | **As the exam does it** | The ten largest rivers of 60,000 hands hold |
| --- | ---: | ---: | ---: |
| `formula` | 0.18 | **0.24** | 44 of 100 |
| `amateur` | 0.18 | **0.32** | 68 of 100 |
| `learned` | 0.05 | **0.07** | 49 of 100 |

Looking at every hand takes 2.6 times as long and needs about half as many hands, so nothing is won and the exam's way stays. **A few big pots still make most of the noise,** so a short practice says little about it (8 sessions of `amateur` can show anything from 0.1 to 3). That is why the sizes stand on 60,000 hands a table.

## May `five`'s rows serve again?

| Where | Answer |
| --- | --- |
| **For the win** | **No.** The lead over today's best comes from fresh cards alone |
| **For the limits against today's best** | **No.** Fresh cards too |
| **For the limits against the bot without thinking and against R+** | **Yes, as a known distance:** how far today's best stood over those two, with its error added. `D`'s exam did the same with the exam of 25 December |

**Is that the same luck twice?** Yes, in one small way, and it can't make a win. If `five` got past a limit by luck, that luck is still in the distance here. A weak kind that truly stands at -2 gets past one exam 2.5 times in 100; with fresh rows it would have to be lucky a second time. But whatever the new parts themselves break is measured fresh, against today's best. Playing the distance again would cost about as much as this whole exam.

## A question before `B` goes in: it may lose at the weak tables

**Answered by the manager, 03:21 UTC: `B` stays off until `claude/anchored-1` shows that it holds against today's best, `known=0.01` included, under the council.** `river d` and `every d` play at the three weak tables now.

`B` (the leaning search on the last card) was held against the plain file and against the older river search. **What it would replace is another one:** today's best bot already plays the last card by `known=0.01` (`C`'s rule). Both were held against the same older search, on rivers of their own, so one can be taken from the other (`runs/anchored`, `results/judge-known.txt` and `results/choose-ab.txt`; bb/100, no council on top):

| Five of | `C` over the older search | `B` over the older search | **So `B` over `C`, about** |
| --- | ---: | ---: | ---: |
| The outside bot | | | +0.31 ± 0.09 (on the same rivers) |
| Our own small stranger | +2.08 ± 0.21 | +1.79 ± 0.21 | -0.29 ± 0.30 |
| Copies | -0.33 ± 0.30 | +2.36 ± 0.22 | +2.69 ± 0.37 |
| `formula` | +1.15 ± 0.29 | +0.38 ± 0.34 | -0.77 ± 0.45 |
| `amateur` | +2.72 ± 0.36 | +0.38 ± 0.40 | **-2.34 ± 0.54** |
| `learned` | +0.42 ± 0.21 | -0.16 ± 0.29 | -0.58 ± 0.36 |
| **The three weak tables** | | | **-1.23 ± 0.26** |

- **What speaks against reading too much into it:** other cards, and no council. In our bot the council plays most of those rivers itself (it is open on 83 to 86 of 100 at `formula` and `amateur`, 44 at `learned`), so what is left of it may be a quarter.
- **What can settle it for nothing:** `claude/anchored-1` plays `C` beside `B` on the same rivers at the five other tables now, so `B` less `C` is in those rows. And its program can play `ARMS="river d"` at `amateur` under the council: what would really change in our bot. Its rule for "every street" asks about weak tables too, but against `B` on the river, not against today's best.

## Questions to the manager. Nothing is built on them

1. **Both bots with the mend, or neither?** I would say both ([above](#the-mend-belongs-in-both-bots-or-in-neither)). It needs the owner's word and the file on every machine. Without them the exam starts with `mend=no`, and the mend stays a step of its own.
2. **Is +0.13 at the weak tables worth 8.5 hours of sixteen machines?** It would pass about 9 times in 10. If something bigger may come in the next days, the guess can wait and ride along.

Settled: whether a good mend could carry a `B` that does harm (it can't, if both have it), and the error of 0.09 (it came from the truth test's ruler, which the exam has now).

## The practice: two machines, the same last digit

**Not played yet.** Both rows go to `docs/research/runs/exam/thinker/kit/rows-practice-NEXT/` of the machine's own checkout, then onto its own branch. Seeds that never count, a made-up choice (`five`, the guess, no mend). Four cores: about half an hour each and the building. This machine can't do it now: beside the exam of `five` it takes too much from it (below).

```text
C=8f2b1f98d; git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/next-practice $C && cd ~/next-practice
mkdir -p ~/thinker-exam/cards ~/next-practice-rows && ln -sfn ~/thinker-exam/cards ~/next-practice-rows/cards && export EXAM=NEXT PRACTICE=1 SMALL=4 W=~/next-practice-rows
K=docs/research/runs/exam/thinker/kit/kit.sh
PART="formula-1 amateur-1 learned-1 tiny" bash $K                    # needs five at ~/bots/five/strategy.bps
PART="big-tree-1 alone-big-tree-1 check-direct" bash $K              # needs five and big-tree
```

Compare with both machines' archives in one folder: `EXAM=NEXT PRACTICE=1 SMALL=4 python3 docs/research/runs/exam/thinker/kit/kit.py times` stops if a session came out different.

## Start

Only on the manager's word, after `five`'s reading. Nothing else runs beside it. `N` is the machine's number in `kit/next_machines.json`, `C` the commit with the day's choice.

```text
C=...; N=...
export EXAM=NEXT W=~/next-exam-rows
git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/next-exam $C && cd ~/next-exam
mkdir -p ~/thinker-exam/cards $W && ln -sfn ~/thinker-exam/cards $W/cards; [ -d ~/thinker-exam/B ] && ln -sfn ~/thinker-exam/B $W/B
setsid nohup bash docs/research/runs/exam/thinker/kit/next.sh $N > ~/next-exam.txt 2>&1 < /dev/null &
```

## What it could cost us (quality safeguard 1)

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| All parts at once: one that harms a little can hide behind one that helps | About as much as the best part brings, 0.1 to 0.3 | Partly the table by street. Each part's own test |
| A part worth nothing gets in because the others win | 0, and some seconds a move | Nobody needs to |
| Parts that each passed alone may disturb each other | Unknown, small | This exam: it plays them together |
| A true loss of up to about 1 at one weak kind can pass | That much there | The limit of 2 with the error in it |
| **Holes that only the new thinking opens** | **Unknown** | The hole finder on this very bot, before it is adopted. The page says "not to be adopted yet" until then |

**What each part meets:** strong files with four other ways of betting or sorting cards, one of them somebody else's bot; three kinds of weak players, new ones every 300 hands; two attackers with bets off the menu. No real people.

## Seeds

Deals 1,320,021 to 1,320,060, weak players 1,316,731 and 1,316,732, registered as `exam-next-version` in `docs/research/seeds.json`. Practice: 1,318,966 to 1,318,969, never counted.
