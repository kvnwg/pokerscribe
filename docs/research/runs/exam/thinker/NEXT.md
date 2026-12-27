# The exam after `five`'s: today's best bot with every small part that has passed its own test

**What it waits for (the manager, 27 December, 15:31 UTC): the exam isn't played for the guess alone now.** `claude/shared-tree-1` reads the long practice at 19:00 UTC. Yes: a training of four times the length, that file's rented exam, then this exam with the new file, its own mend and the guess together. No: the guess goes alone, after Tuesday 29 December, 18:00 UTC. The keys come when the version is fixed, and the ten minutes on two machines ("Once more, with the mend") are played then.

**Status, 27 December 2026, 15:30 UTC: today's best is settled, nothing counted is played.** Our best bot stands on `five` with its own mend since 13:52 UTC (the owner's yes, [`FROZEN_FIVE.md`](FROZEN_FIVE.md)). So the choice of the day is `base=five guess=yes leaning=no mend=both:53f720e7... plain=no`, and with it "today's best" here is that bot to the letter (a test holds the two pages together). One part is left, the council's guess. By the finer ruler it would pass alone about 9 times in 10. **When it starts is the manager's decision:** with the next file, or alone after 29 December. **Still missing:** a stranger's reading of the program (claude/exam-thinker-review-1, since 13:24 UTC), and the mend's file on every machine.

**Like you're five.** Our best bot gets a few small improvements. Each one passed a little test of its own. This exam asks: with all of them in at once, is the bot really better, and does nothing break? The improvements are small, so we don't let two bots play side by side and compare their money. We put both in one chair and look only at the moments where they disagree.

## What sits in it

**Who:** our best bot (`five` with its mend, today's council and `D`'s thinking), plus each part below that has passed by then. **Against:** today's best at that moment, which is the same bot without the parts.

| Part | In the settings | Its own test | State, 13:35 UTC |
| --- | --- | --- | --- |
| **The council's guess** of the others' hands, on the last card | `guess=yes` | +0.24 ± 0.03 at five weak kinds (about +0.13 ± 0.04 at the exam's three), +0.00 ± 0.03 among strong strangers | **Passed, its safety test too** (`claude/cheaper-safety-1`, 03:11 UTC) |
| **`B`, the leaning search,** on the last card | `leaning=river` | **-0.39 ± 0.10 at the weak tables under the council** (`formula` -0.33 ± 0.16, `amateur` -0.84 ± 0.14, `learned` -0.01 ± 0.21); +0.31 ± 0.09 at the outside bot | **Out** (`claude/anchored-1`, 13:00 UTC). On every street it was out before. The word stays in the kit, off |
| **The plain file's answers** to very big raises, where the council is open | `plain=8` | +0.18 ± 0.08 at the weak tables, 2.2 errors where 2.5 were asked | **Out** (`claude/trainer-average-1`, part 9, 10:10 UTC). It is safe with at most 8 such hands a player, but it wins too little. The word stays in the kit, off |

**In both bots or in neither, and there may come a third form:** `claude/trainer-average-1` tests whether the mend may stay silent under 2 times our largest raise (part 10). If that passes, its cost and its word (`patch from`) change here in both bots.

**In both bots: `five`'s own mend** for very big raises (`mend=both:SHA256`). It is protection, not a win: a learner of a million hands wins 31 ± 13 from `five` with it and 115 ± 8 without, but under the council it costs 0.22 ± 0.21, 0.87 ± 0.32 and 1.03 ± 0.28 at the weak tables. It is part of today's best, so both have it. Its locked file is in the private storage (`five-big-raise-patch`, since 14:00 UTC) and goes to `~/bots/five/big.patch`. What it costs is taken off `five`'s lead over the fixed file, where the limits use it. (`mend=no` is still there, should a machine not get the file: then both go without.)

**On the day no code changes:** one command writes the choice and everything that follows from it, a second deals the parts out, and both files are one commit:

```text
python3 docs/research/runs/exam/thinker/kit/next_version.py choose base=five guess=yes leaning=no mend=both:53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b plain=no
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

**The guess alone, with the mend in both bots or in neither.** 50,000 hands a test at each strong table and in the other seating; at the weak ones:

| Hands at each weak table (`amateur` twice) | Error of one test there | Worth what its test said (+0.13) | Only as sure as that test is | Half of it | Nothing | On 16 machines |
| --- | --- | --- | --- | --- | --- | --- |
| 100,000 | 0.036 | 78 | 69 | 7 | 0 | 6 hours |
| **200,000, as planned** | **0.025** | **98** (0 / 100 / 98) | **89** (1 / 91 / 98) | 31 (0 / 32 / 98) | 0 | **8.5 hours, dealt** |
| 400,000 | 0.018 | 98 | 96 | 79 | 0 | about 12 hours |

- **So the exam sees the guess: about 9 chances in 10.** But it is a small thing, +0.13 bb/100 at the weak tables and nothing among strong files, so it waits for something to ride with.
- **Among strong files the guess does almost nothing,** because the council is rarely open there. 50,000 hands are enough to hold the limits.
- **The other seating is calm:** in 1,800 practice hands with five of each, the two bots differed by exactly nothing.
- **400,000 hands** would buy 7 chances in 100 for 4 more hours on sixteen machines. I left it at 200,000. One number in `next_version.py` (`HANDS`) changes it.

**If `B` comes in,** the same command changes the sizes: 200,000 hands at every strong and weak table, about 11 hours. `B` on every street has lost its own test.

| In the new version | Worth what the tests said | Only as sure as those tests are | Half of it | Nothing |
| --- | --- | --- | --- | --- |
| The guess and `B`, if `B` is worth +0.31 everywhere | 99 | **99** | 64 | 0 |
| The guess and `B`, if it loses at the weak tables as feared below | 3 | **25** | 3 | 0 |

**A bot that is no better never got a yes, in 10,000 tries of each.**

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

**Settled at 13:00 UTC: it does, and it is out.** What stands below is how the doubt came up.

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

## Questions to the manager, all answered

| Question | Answer |
| --- | --- |
| Who gets the mend? | Both bots if its file is in the private storage by then, else neither. Never one alone (05:38 UTC) |
| Is the exam played for the guess alone? | No (04:45 UTC). At 11:23 UTC: the manager decides it anew after `B`'s reading, with the finer ruler |
| May a part that wins hide one that harms? | The page prints the lead by street, and each part has its own test. The mend can't hide anything any more |

## The practice: two machines, the same last digit

**Played, and the two agree (13:18 UTC):** 7 kinds, 28 sessions, 8,400 hands on each machine, and not one session differs (`kit.told`, single hands included). No odd hand, the same commit, engine, settings and files in every head. The second machine is claude/exam-thinker-review-1. Only times and agreement are taken from it. It was played before this machine's own changes of 13:30 UTC, which touch no word that the engine gets (`next_version.py`, a constant and a sentence).

| Core seconds a hand | `big-tree` | `formula` | `amateur` | `learned` | Other seating | `check-direct` | `tiny` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| claude/exam-thinker-1 | 0.33 | 0.50 | 0.43 | 0.40 | 0.91 | 0.33 | 0.44 |
| claude/exam-thinker-review-1 | 0.32 | 0.45 | 0.42 | 0.36 | 0.86 | 0.27 | 0.49 |

The commands, on seeds that never count, with a made-up choice (`five`, the guess, no mend):

```text
C=dc1bc4557; git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/next-practice $C && cd ~/next-practice
mkdir -p ~/thinker-exam/cards ~/next-practice-rows && ln -sfn ~/thinker-exam/cards ~/next-practice-rows/cards && export EXAM=NEXT PRACTICE=1 SMALL=4 W=~/next-practice-rows
K=docs/research/runs/exam/thinker/kit/kit.sh
PART="formula-1 amateur-1 learned-1 tiny" bash $K                    # needs five at ~/bots/five/strategy.bps
PART="big-tree-1 alone-big-tree-1 check-direct" bash $K              # needs five and big-tree
```

Compare with both machines' archives in one folder: `EXAM=NEXT PRACTICE=1 SMALL=4 python3 docs/research/runs/exam/thinker/kit/kit.py times` stops if a session came out different.

### Once more, with the mend

**Not played yet, it needs the mend's file.** The practice above was without the mend, and now it sits in both bots. So two machines play two sessions of four kinds more, about ten minutes and the building. The engine is the same but for the crate of the learned exploiter, which isn't in the exam's program.

```text
C=8920fe11d; git fetch origin claude/exam-thinker-1 && git worktree add --detach ~/next-mended $C && cd ~/next-mended        # needs five, big-tree, and the mend at ~/bots/five/big.patch
python3 docs/research/runs/exam/thinker/kit/next_version.py choose base=five guess=yes leaning=no mend=both:53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b plain=no
mkdir -p ~/thinker-exam/cards ~/next-mended-rows && ln -sfn ~/thinker-exam/cards ~/next-mended-rows/cards && export EXAM=NEXT PRACTICE=1 SMALL=2 W=~/next-mended-rows
PART="amateur-1 learned-1 big-tree-1 alone-big-tree-1" bash docs/research/runs/exam/thinker/kit/kit.sh
```

## Start

Only on the manager's word, once today's best is settled and the program has been read by a stranger. Nothing else runs beside it. `N` is the machine's number in `kit/next_machines.json`, `C` the commit with the day's choice.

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
