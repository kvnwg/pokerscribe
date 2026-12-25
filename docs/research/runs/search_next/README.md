# Search, made ready for the next base file: what was found

The plan and its bars are in `PLAN.md`, written before anything ran. $0, one free machine with 4 cores, lab files of `six-mwi`
with 10 card groups. Nothing here adopts a version. ± is one standard error.

## What this means for R4

R4 became the base file on 24 December, while this work ran. These lab files differ from it in two ways: they have a bigger tree
(`six-mwi`, every seat may limp), and they come from the new trainer. So:

- **Run the page on R4 before search on it is paid for.** One command, about 20 minutes. The bars stay.
- **The two repairs that worked go with it**: 32,768 iterations on rivers of three, and 20% blind guess. Neither hangs on the tree.
- **The card reading may come out better or worse on R4**: how badly a file reads weak players depends on the file.
- **"Limps: nothing to repair" doesn't hold for R4.** Its tree has no limps from most seats, so it still reads them as raises, as the audit
  found on R+. Check B counts them.
- **May search on R4 use R+'s leaf tables?** Being tested in the lab (`old_tables/PLAN.md`). No answer yet.
- **Which street brings search's gain?** On paper the flop is the biggest part: 43% among strong opponents, the river 37%, the turn 20% (`streets/PAPER.md`).
  That is about 1.9 ± 0.8 bb/100 of the +4.3 that search won in the lab. It doesn't settle whether a file that can't be searched on the flop is good
  enough. A match for ten free machines is ready and waits (`streets/PLAN.md`).
- **Search on the river passed its match on our lab files, big pots too** (`river/RESULTS.md`, 12,000 sessions, read once): +1.9 ± 0.3 among strangers with other card groups, +2.1 ± 0.4 at
  the three weak kinds. **On the outside bot's file the same search failed**: it won among copies only. **Our lab file's searcher also gains among five of the outside bot, +2.2 ± 0.5**
  (`river/AMONG_B.md`), so different opponents alone don't undo it. Whether R4 gains is open: its river is finer than a lab file's. **How much a wrong guess of the others' hands costs is measured** (`river/truth/RESULTS.md`): 0.6 to 5.2 bb/100. Even without it, search would win only 0.2 to 1.3 on the outside bot's file
  at the two tables that decide, but 1.1 to 6.0 on our lab file. What the exam needs: `river/FOR_THE_EXAM.md`. Why big pots can't sit there today, and what would lift that: `river/BAN.md`.
- **Flop and river without the turn** would bring four fifths of the gain on paper for a sixth of the computing (`streets=flop+river`).
- **One bot with both, the council and search on the river: not shown** (`both/RESULTS.md`, 5,880 sessions, read once). Among strangers it is +1.8 ± 0.3 ahead of the council alone, but at `amateur` a loss of 1 bb/100 isn't ruled out.
  Its code isn't in main.
- **Where all this stands, and what is open:** `HANDOVER.md`.

## Step 6.1: one page that says whether a searcher is any good

`search quality --agent NAME` runs three checks on a searcher and prints one page (`engine/crates/search/src/quality/`).

### First, the known faults: both fail bar A

This was read before any other result (24 December, 02:27 UTC). 20 real rivers with three players, at a table of stations, the same
rivers for both. What the played move gives up, in % of the pot:

| Searcher | It gives up | The file on the same spots | Bar A |
| --- | --- | --- | --- |
| The one judged on 13 December: exact hands, no focus | 76.4 ± 15.5 | 7.4 ± 0.9 | **fails** |
| The repaired one, 4,096 iterations on the river | 14.2 ± 2.8 | 8.7 ± 1.8 | **fails** |

The audit's own program found 61.5 ± 17.4 and 12.6 ± 5.3 on another file. So the check sees what it has to see, and it wasn't
changed. (`results/faults-1.md`)

### Then, the whole page for today's searcher

The searcher is the repaired one, 4,096 iterations on the river (`results/page-today-1.md`). 20 spots of each kind.

**A. What the played move gives up**, in % of the pot. It must give up less than the file by 2 errors, and at most 5%.

| Spots | The file | The searcher | Bar A |
| --- | --- | --- | --- |
| River, two players | 3.3 ± 0.5 | 0.3 ± 0.0 | passes |
| Turn, two players | 1.9 ± 0.6 | 0.4 ± 0.0 | passes |
| Flop, two players | 1.8 ± 0.3 | 0.6 ± 0.0 | passes |
| River, three players | 8.7 ± 1.8 | 14.2 ± 2.8 | **fails** |

So search in pots of two does its job on every street, and the fault is where the audit said it is.

**B. How well it guesses the others' cards**, in bits over a blind guess. Below 0 is worse than knowing nothing.

| Table | Flop | Turn | River | Bar B |
| --- | --- | --- | --- | --- |
| Copies of the file | +2.03 ± 0.09 | +2.23 ± 0.19 | +2.36 ± 0.53 | passes |
| Nits | +0.13 ± 0.23 | -0.65 ± 0.43 | -0.07 ± 0.84 | passes |
| Tags | +0.01 ± 0.25 | -1.19 ± 0.52 | -2.15 ± 1.24 | **fails** |
| Lags | -3.09 ± 0.33 | -3.57 ± 0.54 | -3.73 ± 1.02 | **fails** |
| Mixed | -3.52 ± 0.33 | -4.04 ± 0.57 | -4.27 ± 1.18 | **fails** |
| Fish | -3.99 ± 0.28 | -4.41 ± 0.42 | -4.42 ± 0.77 | **fails** |
| Stations | -5.12 ± 0.24 | -5.30 ± 0.36 | -4.75 ± 0.81 | **fails** |
| Maniacs | -5.64 ± 0.32 | -5.19 ± 0.61 | -6.15 ± 1.08 | **fails** |

- **This is much worse than the audit found** (stations -1.4 to -2.3 bits, on an older kind of file). At the tables of stations and
  maniacs, more than half of the real hands have so little weight that the solve leaves them out: the searcher is sure that the
  player can't have what they have.
- One likely reason: this file comes from the new trainer, whose moves before the flop are much purer. A pure file is
  surer of what a move means, and so more wrong about players who don't play like it. Not tested.
- **So these figures belong to the lab file.** The next full-size files come from today's trainer after all
  (`../fast_trainer/full_size/RESULTS.md`), and may read players better or worse. The page has to be run again on the real base file.

**C. Thin rows and all-ins**, over its own decisions.

| | Found | Bar C | |
| --- | --- | --- | --- |
| Rows with under 50 updates, three or more players | 2.0% of 102 | under 10% | passes |
| All in, pots of two | 2.6% of 162, the file 0.5% | at most 2.1% | **fails**, by a hair |
| All in, pots of three or more | 2.5% of 102, the file 2.5% | at most 6.1% | passes |

The all-in line hangs on a few hands: with 162 decisions its error is about 1 point. The page now prints that error.

**Time.** The whole page took 29 minutes on 4 cores for the repaired searcher, not the 20 that were planned: 16 for A, 3 for B, 10 for C.
Its solves are longer (see the end of step 6.2). `--spots 12 --decisions 60` would bring it near 20, with wider errors.

## Step 6.2: the four repairs

File 1 chooses, file 2 confirms, each on fresh spots. Every repair is a setting that is off unless a searcher's name asks for it.
Without them nothing changed: today's searchers (pots of two alone, the repaired setting at stations and among copies, and the exact-hand
setting of 13 December) play the same hands to the last digit on the build from before this work and on the newest one.

### Repair 1, more work on rivers with three players: 32,768 iterations

20 rivers of three at the table of stations, the same rivers for every setting (`results/river-1.md`):

| Iterations | It gives up, % of the pot | Bar A | Big blinds a round | Gained by the step | Seconds a solve |
| --- | --- | --- | --- | --- | --- |
| The plain file | 6.0 ± 1.2 | | | | |
| 4,096, today | 16.1 ± 4.4 | fails | 0.71 | | 0.06 |
| **32,768** | **3.3 ± 0.7** | **passes** | 0.19 | 0.52 ± 0.12 | 0.45 |
| 65,536 | 2.4 ± 0.5 | passes | 0.14 | 0.05 ± 0.01 | 0.83 |
| 131,072 | 1.8 ± 0.5 | passes | 0.10 | 0.04 ± 0.01 | 1.40 |
| 200,000 | 1.6 ± 0.5 | passes | 0.10 | 0.00 ± 0.01 | 1.95 |

- The plan's rule stops where the next step gains under 0.1 big blinds a round. That is at 32,768.
- It gives up 12.8 ± 4.1% of the pot less than today's setting, 3.1 errors.
- It costs 0.4 seconds more on a river of three, on one core.
- **Confirmed on file 2**, on 20 fresh rivers: 4.3 ± 0.9% of the pot instead of 13.0 ± 2.8%, 4.2 errors apart. The file gives up
  6.6 ± 1.0% there, so bar A is passed again (`results/river-2.md`).

### Repair 2, a share of blind guess: no fixed share passes, 20% is the best of them

A searcher mixes some "I don't know" into what it thinks the others hold. All six runs read the same hands. The figure is the mean over
the seven tables and three streets, in bits over a blind guess (`results/blind-1.md` has every table):

| Share | The seven tables | Kept among copies: flop, turn, river | Clearly worse than blind | Bar B |
| --- | --- | --- | --- | --- |
| None, today | -3.29 ± 0.25 | 100, 97, 94% | at 14 of 21 places | fails |
| 5% | -1.13 ± 0.15 | 98, 85, 66% | 13 | fails |
| 10% | -0.74 ± 0.13 | 96, 92, 92% | 12 | fails |
| **20%** | **-0.29 ± 0.11** | 91, 89, 82% | 8 | fails |
| 30% | -0.10 ± 0.09 | 85, 81, 76% | 6 | fails |
| 50% | +0.16 ± 0.07 | 71, 71, 70% | 4 | fails |

- **No fixed share passes bar B.** The handover said this could happen. A share that is big enough for stations and maniacs costs too much
  among copies, who really do play like the file.
- **The rule's choice is 20%**: the biggest one that keeps 80% among copies on every street. It gains 3.00 ± 0.16 bits over no share.
- **Confirmed on file 2**, on fresh hands: the average goes from -3.51 ± 0.23 to -0.42 ± 0.10, a gain of 3.09 ± 0.15 bits. It keeps 90, 83
  and 93% among copies. Bar B still fails there, at 12 of 21 places instead of 18 (`results/blind-2.md`).

### Repair 2's second idea, a share that grows: very close, but it doesn't pass either

The share starts low and grows for a player who keeps doing what our file would rarely do (formula and settings in `PLAN.md`,
written before any share was read). 600 hands a table in two sessions, every hand looked at, on file 1 (`results/grow-1.md`):

| Start, and how many hands it counts for | The seven tables | Kept among copies: flop, turn, river | Clearly worse than blind | Bar B |
| --- | --- | --- | --- | --- |
| No share | -3.50 ± 0.25 | 100, 82, 87% | at 15 of 21 places | fails |
| **0.1, 10 hands** | +0.13 ± 0.08 | 91, **79**, 83% | 3: river at stations, lags, fish | fails |
| 0.1, 30 hands | +0.08 ± 0.08 | 90, 78, 81% | 4 | fails |
| 0.3, 10 hands | +0.19 ± 0.06 | 81, 71, 82% | 3 | fails |
| 0.3, 30 hands | +0.20 ± 0.06 | 78, 68, 77% | 2 | fails |

- **None passes, and none keeps 80% among copies on all three streets.** So by the plan nothing is kept, and there is nothing to choose.
- **It is clearly the better idea all the same.** It is the only one that beats a blind guess on average and still keeps about
  80% or more among copies. The nearest setting misses by 1 point on the copies' turn and by 0.3 to 0.9 bits at three rivers.
- Among copies the turn loses 18% even without any share. That part comes from the solves of big pots, which read the others from
  the flop on, and not from the share.
- **File 2, read for the record** (nothing could be kept any more): the nearest setting keeps 91, 84 and 82% among copies there and fails at
  one place only, the river at the fish table, by 0.06 bits. On the same hands it is 0.42 ± 0.05 bits better than the 20% share
  (+0.14 ± 0.08 against -0.28 ± 0.10; `results/grow-2.md`). It stays a switch, off: the first thing to try again.

### Repair 3, limps read as limps: nothing to repair

The first question was how many limps the plain reading still takes for raises. **None of 4,077** on file 1 and none
of 4,123 on file 2, over all eight tables. The new tree knows limps, so no switch was built.

### Repair 4, turns of three cut off at the river card: no clear gain, so it stays off

20 real turns with three players at the table of stations, 6 hands each. The judge solves every hand at once over all 48 river
cards, with a small menu and 150 hands a player. It takes 158 seconds a turn, so it's no standing check (`results/turn-1.md`).

| The play on the turn | Gives up, % of the pot | Seconds a solve |
| --- | --- | --- |
| The plain file | 5.8 ± 1.5 | |
| Search to the end of the hand, today | 4.6 ± 1.0 | 0.8 |
| Search cut off at the river card | 3.3 ± 1.0 | 6.7 |
| The judge's own play, to the end | 0.6 ± 0.1 | 158 |

- **The judge is settled**: its own play gives up less than the 1% the plan asks for.
- **The cut gains 1.3 ± 1.3%**, one error. The plan asks for two, so file 2 wasn't read.
- In big blinds it is nothing: 0.02 ± 0.07 a turn. And it costs 6 seconds more a solve.
- **Worth knowing:** on these turns search isn't clearly better than the plain file either way: 1.2 ± 1.8% less to the end of the hand,
  2.5 ± 1.8% less with the cut. The page has no spots of this kind. The lab match is what tests it.

### The two kept repairs together: the whole page again

32,768 iterations on rivers of three and 20% blind guess, on file 1 (`results/page-repaired-1.md`):

| | Today's searcher | The repaired one |
| --- | --- | --- |
| A, river with two players, % of the pot given up | 0.3 passes | 0.3 passes |
| A, turn with two | 0.4 passes | 0.3 passes |
| A, flop with two | 0.6 passes | 0.5 passes |
| A, river with three | 14.2 ± 2.8 **fails** | **4.3 ± 0.6 passes** |
| B, tables that pass, of 8 | 2: copies, nits | 3: copies, nits, tags |
| B, real hands left out of the solve at the stations | 54 to 58% | none |
| C, thin rows | 2.0% passes | 1.9% passes |
| C, all in, pots of two | 2.6% of 162 **fails** | 3.2 ± 1.4% of 113 **fails** |
| C, all in, pots of three or more | 2.5% passes | 2.1% passes |

- **Nothing that passed before fails now**, so both repairs stay by the plan's rule.
- **Search still goes all in more often than the file in pots of two**, by about one error each time. Its play there gives up only 0.3 to 0.5% of the
  pot against a full solve, so this needn't be a mistake. It is worth a look in the real exam.
- **The blind share costs time**, since no hand is left out any more. Mean seconds a solve on one core:

| | Today | With the share |
| --- | --- | --- |
| River, two players | 0.07 | 0.18 |
| Turn, two players | 16 (longest 44) | 31 (longest 65) |
| Flop, two players | 1.7 | 2.4 |
| River, three players | 0.04 | 0.35 (from the iterations) |

  So a paid test of search with the share costs up to twice as much as one without. That belongs in its price.

## Step 6.3: the lab match

`MATCH.md` has the plan, written before the match: the repaired search against the plain file in hands whose flop three or more players see,
at five tables. **It wasn't run, so its default holds: big pots stay with the plain file.** Ten free machines for a night would find a gain of
2 bb/100, but the audit's guess is about 1, so the likeliest answer was "not clear". The script is ready.
