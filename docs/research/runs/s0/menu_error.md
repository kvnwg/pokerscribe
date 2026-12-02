# S0.3: the menu error, a minimal targeted analysis on a lab stand-in (2 Dec 2026)

Written by worker session S0 - 2 for Manager Fred. ROADMAP S0-min item 5 (PR #118's
`docs/research/ROADMAP.md`, sections 3 and 4.0, S0.3; section 9, candidate (c)(i)). Everything
here ran at $0 in this container (4 cores): no cloud, no launch, no download. No agent, rule or
gate changed, and nothing was tuned. The code is `engine/crates/bank` (`bank::menu`, the
harvest's sampling and tally; its README) and `engine/crates/lbr6` (the tally by size); the
scripts and logs are in `menu_error/` next to this file. It builds on the spot bank
(`spot_bank.md`), whose references it uses.

**Only the training set.** Every opponent here is in ROADMAP 2.6's training set (the arena's
`random`, `minraise`, `raise`, `mixed` and `tag`, and LBR6-wide-T); choosing sizes is tuning, so
no development, sealed or out-of-distribution opponent was used, and LBR6-wide-H was not run.

**A stand-in, not Mark 3.** Mark 3's file is not in this container (the pilot that needs it waits
for Kevin). The lab's 16M file has Mark 3's menu (`six-lean`) at 100 big blinds with coarse lab
buckets and 16M iterations (`runs/s0/lbr6.md`, "The lab files"). So the menu and the method are
Mark 3's and the numbers are the stand-in's; the steps for Mark 3 are at the end.

**In short.** At the turn and river the menu costs little where it can be measured: on
two-player spots 0.02% to 0.06% of the pot on average (none of 42 over 0.5%), about 0.04 bb/100
over the three kinds measured; three-way rivers aren't measured (their references don't settle).
What the menu lacks there is small first bets, a quarter to a third of the pot. Before the turn
the bots' actions are mostly off the menu (74.5%), most of it their own style (limps,
min-raises, odd opens), which reaches the blueprint through the translation (S1a); LBR6-wide-T's
sizes off fcpa's add 71 of its 306 bb/100, three quarters of it before the flop, the same
exposure seen from the exploiter's side.

## What is measured

ROADMAP S0.3 lists the bet menu among the abstraction errors to measure as EV loss: "the spot
solved with the blueprint's menu, against the rich reference menu". The minimal version here:

- **Turn and river** (two players on the turn, two or three on the river): one in 20 of the
  blueprint's decisions on its tree, sampled as it played the training set's bots (harvest
  `--sample 20`, class `on-tree`: not one of G4's mistakes), each stored with the real actions of
  the blueprint's menu there (`TableBlueprint::menu_at`). The reference (the spot bank's) values
  every action of a rich menu at the decision (raises of 0.33, 0.5, 0.75, 1, 1.5 and 2 pots after
  calling, and all in) and every action of the blueprint's menu as itself (not read as the
  nearest). For each hand of the hero's range, with chance p and action values q:

  gap = max over the reference's actions of q - max over the menu's actions of q,
  menu error = the sum of p x gap, in big blinds and over the pot.

  It is what the hero would gain at that decision, against the reference's play everywhere else
  (its own later decisions included), if its menu there had the reference's sizes and it played
  them as the reference does. Heads-up the spot is zero-sum, and the hero's value in the game
  where it keeps only its menu at this decision (the opponent adapting) is at most its value with
  the menu's best action against the reference's unadapted play: the menu error is at most the
  equilibrium loss of dropping those sizes there, a lower bound on what the sizes are worth in
  the abstract game. It is also more than training would deliver with the sizes added (a bigger
  tree converges less in the same time): section 9's "(i) an upper bound, not what training
  delivers". Its error bar is twice the reference's value drift. Each hand's gap is credited to
  the action it would take instead, labelled by its size over the pot after calling, which says
  where the missing sizes are worth most.
- **Before the turn**, where there is no reference solver: (1) every bot action before the turn
  tallied against the blueprint's menu at that moment, the share off it (a passive action the
  menu lacks, or a raise further than the reading's tolerance, 1% of the pot after calling, from
  every menu raise) and how far (`bank harvest --tally`); (2) LBR6-wide-T against the blueprint,
  with its local decisions tallied by street and bet taken, and what each bet adds over the best
  of fcpa's options (fold, check or call, pot, all in) at the same decision (`lbr6`'s
  `stats.by_size`).

What it does not measure (ROADMAP's trade-off T25): the menu's cost before the turn as EV loss
(only the off-menu shares and LBR6-wide-T's gains), multiway turns, the opponents' side of the
menu (the blueprint's answers to sizes off its menu are the translation error, S0-later and S1a),
and anything training would do differently with a bigger menu.

## Results

### Before the turn: the bots' sizes against the menu

The harvest (`menu_error/harvest.sh`, the five lineups, 200,000 hands each, seeds 11 to 15,
`menu_error/harvest.log`) tallied 2,032,692 bot actions before the turn: 74.5% off the menu at
that moment, 4.7% untracked (the hand already off the blueprint's tree). By kind, with each
kind's share of the bots' actions, and how far its off-menu actions are from the nearest menu
size (big blinds for opens, times the bet faced for raises before the flop, pots after calling
on the flop; `menu_error/tally.py M*.tally.json`):

| Street | Bot action | Share of actions | Off the menu | Untracked | Mean distance to the menu |
| --- | --- | ---: | ---: | ---: | ---: |
| preflop | limp | 25.5% | 66% | 0% |  |
| preflop | open to 2.5 to 3bb | 12.8% | 62% | 0% | 0.40bb |
| preflop | open to 2bb or less | 8.4% | 100% | 0% | 0.96bb |
| preflop | open to 3.5 to 4bb | 7.3% | 92% | 0% | 0.84bb |
| preflop | re-raise 3 to 3.75x | 4.3% | 87% | 2% | 1.05x |
| preflop | re-raise under 2x | 3.1% | 98% | 2% | 3.03x |
| preflop | open to 4.5bb or more | 2.4% | 100% | 0% | 1.06bb |
| preflop | re-raise 2 to 2.75x | 2.3% | 90% | 2% | 1.71x |
| preflop | all-in | 1.3% | 19% | 15% |  |
| preflop | re-raise 4x or more | 1.0% | 94% | 6% | 1.88x |
| flop | bet 0.9 to 1.25 | 6.2% | 86% | 14% | 0.33 pots |
| flop | bet 0.45 to 0.6 | 4.6% | 52% | 4% | 0.14 pots |
| flop | bet under 0.25 | 4.0% | 93% | 7% | 0.20 pots |
| flop | raise 0.9 to 1.25 | 3.5% | 89% | 11% | 1.77 pots |
| flop | raise 0.45 to 0.6 | 2.9% | 87% | 13% | 2.61 pots |
| flop | raise all-in | 2.9% | 25% | 42% |  |
| flop | bet 0.65 to 0.85 | 2.5% | 53% | 3% | 0.16 pots |
| flop | raise 0.25 to 0.4 | 2.3% | 82% | 18% | 2.15 pots |
| flop | bet all-in | 1.6% | 0% | 23% |  |
| flop | bet 0.25 to 0.4 | 1.0% | 98% | 2% | 0.08 pots |
| flop | raise 0.65 to 0.85 | 0.2% | 87% | 11% | 2.05 pots |
| flop | raise under 0.25 | 0.1% | 73% | 27% | 1.26 pots |

Most of it is the bots' own style rather than sizes a strong player needs: limps (a quarter of
the actions; the menu has the small blind's completion only), min-raises and opens of 2bb or
less, opens of 4.5bb or more. Those reach the blueprint through its reading of off-menu sizes
(the translation, S1a), which this item does not measure. Two kinds are close to sizes a menu
could hold for itself: flop bets near the pot (0.9 to 1.25 pots, 6.2% of the actions, 86% off:
the multiway flop has half the pot or all in, heads-up a third, three quarters, one and a half
or all in) and flop raises, 1.3 to 2.6 pots on average from the nearest menu raise (multiway
the only raise is all in).

### Before the turn: what LBR6-wide-T gains with sizes off the menu

LBR6-wide-T against the 16M file, 2,000 deals (12,000 hands), seed 6, one thread, 946 seconds
(`menu_error/wide_t_16M_s6.json`): +305.5 ± 20.1 bb/100 on all-in equity (A6 +315.7 ±
14.7). Its local decisions by street and bet, with what each bet added over the best of fcpa's
options at the same decision (`menu_error/lbr6_sizes.py`; bets with no gain left out):

| Street, bet | Decisions | Over fcpa, bb/100 | Over fcpa, bb a decision |
| --- | ---: | ---: | ---: |
| preflop raise pot 1.1 | 886 | 16.8 | 2.27 |
| preflop raise min | 1,832 | 13.8 | 0.90 |
| preflop raise pot 2 | 1,179 | 12.5 | 1.27 |
| preflop open to 5bb | 1,515 | 5.9 | 0.47 |
| preflop open to 2bb | 3,230 | 4.6 | 0.17 |
| flop raise min | 206 | 4.5 | 2.63 |
| flop bet pot 2 | 356 | 3.2 | 1.07 |
| turn bet min | 105 | 1.7 | 1.93 |
| flop bet pot 1.1 | 189 | 1.4 | 0.92 |
| river bet min | 40 | 1.3 | 3.78 |
| flop bet min | 114 | 1.1 | 1.16 |
| flop raise pot 2 | 60 | 1.1 | 2.19 |
| flop raise pot 1.1 | 45 | 0.8 | 2.25 |
| turn bet pot 2 | 46 | 0.7 | 1.89 |
| turn raise min | 26 | 0.6 | 2.61 |
| flop bet pot 0.5 | 86 | 0.4 | 0.55 |
| turn bet pot 1.1 | 28 | 0.2 | 0.88 |
| preflop open pot 2 | 198 | 0.2 | 0.11 |
| river bet pot 1.1 | 8 | 0.1 | 2.02 |
| river bet pot 2 | 12 | 0.1 | 0.90 |
| river raise min | 1 | 0.1 | 9.17 |
| turn raise pot 2 | 5 | 0.1 | 1.56 |
| turn raise pot 0.5 | 4 | 0.1 | 1.90 |
| turn raise pot 1.1 | 4 | 0.1 | 1.71 |
| turn bet pot 0.5 | 8 | 0.0 | 0.57 |
| preflop open pot 1.1 | 55 | 0.0 | 0.03 |
| river raise pot 0.5 | 1 | 0.0 | 1.01 |
| river bet pot 0.5 | 3 | 0.0 | 0.30 |

Over fcpa's own options its bets add 71.3 bb/100 of the 305.5, three quarters of it before the
flop: re-raises of 1.1 and 2 pots and min re-raises (43.1 bb/100 together), opens to 5bb and to
2bb (10.5), then flop min-raises and bets of 2 pots (7.7). These are LBR6's local values, which
take the blueprint's answers as they are: a re-raise of 1.1 pots gains 2.27 bb a decision over
the best of fold, call, a pot-sized raise and all in, which a tenth of a pot more can hardly be
worth by itself; the gain is in how the blueprint reads and answers the size (neither is on its
menu). They say where the blueprint is exposed to sizes
off its menu, which is the translation's side (S1a) as much as the menu's; a size whose gain
survives S1a's repair is a candidate for the menu.

### Turn and river: the menu error

The harvest also kept one in 20 of the blueprint's decisions on its tree on the turn and the
river (`menu_error/harvest.sh`, `--sample 20 --classes on-tree`): 2,575 with a reference, 1,690
two-player turns, 827 two-player rivers and 58 three-way rivers. `bank menu` solved a sample of
each kind, 54 spots: 30 two-player rivers, 12 two-player turns and 12 three-way rivers, each
kind's candidates in an order fixed by the seed (a hash of each spot's id with seed 1). Results
in `menu_error/menu.jsonl`, the summary in `menu_error/summary.txt`. By group: the menu error
over the pot (the mean over the spots, with its standard error), the mean of each spot's error
bar (twice the value drift), the error in big blinds a decision, the spots over 0.5% of the pot,
how often the reference plays an action the menu lacks, and the spots whose error bar is over
0.5% of the pot ("unsettled"):

| Group | Spots | Menu error, % of the pot | Error bar, % | bb a decision | Over 0.5% | Reference off the menu | Unsettled |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| turn, 2 players, first to bet | 10 | 0.025 ± 0.014 | 0.30 | 0.009 ± 0.006 | 0 | 38.0% | 1 |
| turn, 2 players, facing a bet | 2 | 0.056 ± 0.056 | 0.56 | 0.012 ± 0.012 | 0 | 5.9% | 1 |
| river, 2 players, first to bet | 25 | 0.023 ± 0.014 | 0.62 | 0.002 ± 0.001 | 0 | 19.6% | 2 |
| river, 2 players, facing a bet | 5 | 0.032 ± 0.024 | 0.18 | 0.003 ± 0.002 | 0 | 8.4% | 0 |
| river, 3 players, first to bet | 10 | 0.111 ± 0.045 | 6.97 | 0.021 ± 0.008 | 0 | 29.9% | 10 |
| river, 3 players, facing a bet | 2 | 0.022 ± 0.022 | 12.41 | 0.004 ± 0.004 | 0 | 2.4% | 2 |
| all | 54 | 0.042 ± 0.012 | 2.13 | 0.007 ± 0.002 | 0 | 22.7% | 16 |

**Small where it is measured.** On two-player turns and rivers the menu error is 0.02% to 0.06%
of the pot on average, a hundredth of a big blind a decision or less; the largest spot is 0.34%
of a 4-big-blind river pot (error bar 0.12%), and none is over 0.5% of the pot, the bank's
smallest tolerance. The reference plays sizes the menu lacks often (a fifth to two fifths of its
play first to bet), but they are worth little more than the menu's best: the gap is what a hand
gains with the size, not how often it would use it. Weighted by how often the blueprint meets
each kind (its on-tree decisions with a reference, a hundred hands: 3.38 two-player turns, 1.65
two-player rivers, 0.12 three-way rivers, from the harvest's counts), the three kinds come to
about 0.04 bb/100 together (`menu_error/merge.py`), against 25 to 73 bb/100 lost to B0 at G4's
tables by Mark 3 itself.

**Not measured on three-way rivers.** Their references (`search::multi`, the bank's three-way
river solver) end with value drifts of 0.3% to 10.2% of the pot, so all 12 are unsettled: their
menu errors (0.11% of the pot on average first to bet) sit inside error bars of 0.6% to 20%. The
drift covers every action, those far below a hand's best too, so it overstates the menu error's
own error, but this sample can say only that the error there is small or hidden by the solver's
noise. A sharper three-way reference (more iterations at the decision, which the bank's marginal
spots need too) would settle it; at 0.12 decisions a hundred hands, even a large error there
would weigh little.

**Where the gap would close**, by the size each hand's gap is credited to (each group's gap in
big blinds): first to bet on the turn, a third of the pot (96%; the turn's menu starts at half
the pot); first to bet on the river, a quarter (84%) and a third (7%) (the river's also starts at
half); facing a bet on the river, raises of 2, 1 and 1.5 pots after calling (56%, 29%, 14%; the
menu raises three quarters of the pot or all in); three-way, first to bet, a third (56%) and a
half (16%) (the menu has two thirds or all in). So the menu lacks small first bets, a quarter to
a third of the pot, and on this evidence they are worth about a hundredth of a big blind a
decision: section 9's upper bound for (c)(i) at the turn and river is small, and by itself no
reason for a bigger tree there.

**The runs.** Two processes of `bank menu` on the same sample. The first (one thread,
`menu_error/menu_1_r2.log` and `menu_1_t2.log`) solved the 30 two-player rivers in 0 to 174
seconds each (median 55), then the first five turns, the fifth in 12,567 seconds (a limped pot
of 2 big blinds with both ranges nearly full, the kind the spot bank left out). To use the other
three cores, the rest went to a second process with three threads (`menu_error/menu_2.log`): its
candidates without that turn spot (the sample's order is a hash of each id with the seed, so
dropping one spot keeps every other spot's place) and its output seeded with the first's 34
results. The first was stopped after its fifth turn; `merge.py` merged the two by id. Turns took
3 to 12,567 seconds (median 658), three-way rivers 229 to 821 seconds on three threads, about 2
hours 46 minutes for the second process. Counting the first process's seconds once and the
second's three times, 100 spots of each kind would take about 69 core-hours (turns), 2
(two-player rivers) and 42 (three-way rivers).

```bash
cd engine   # with the harvest's M1.jsonl to M5.jsonl (menu_error/harvest.sh)
# The first process: the rivers, then (resuming: it skips the spots in its output) the rest,
# stopped by hand after its fifth turn spot
target/release/bank menu --candidates M1.jsonl,M2.jsonl,M3.jsonl,M4.jsonl,M5.jsonl --per r2=30 \
    --seed 1 --threads 1 --out menu.jsonl --solved solved.jsonl
target/release/bank menu --candidates M1.jsonl,M2.jsonl,M3.jsonl,M4.jsonl,M5.jsonl \
    --per r2=30,t2=12,r3=12 --seed 1 --threads 1 --out menu.jsonl --solved solved.jsonl
# The second: the candidates without on-tree-t2-15-150860-8, its output a copy of the first's
mkdir b && for i in 1 2 3 4 5; do grep -v '"id":"on-tree-t2-15-150860-8"' M$i.jsonl > b/M$i.jsonl; done
head -34 menu.jsonl > b/menu_b.jsonl && cd b
../target/release/bank menu --candidates M1.jsonl,M2.jsonl,M3.jsonl,M4.jsonl,M5.jsonl \
    --per r2=30,t2=11,r3=12 --seed 1 --threads 3 --out menu_b.jsonl --solved solved_b.jsonl
cd .. && python3 ../docs/research/runs/s0/menu_error/merge.py menu.jsonl b/menu_b.jsonl merged.jsonl
target/release/bank menu --summary merged.jsonl
```

## On Mark 3 (written, not run)

ROADMAP item 5 asks for about 300 spots from Mark 3's play against the training set. With
Mark 3's file and its k200 bucket tables (the download or cloud decision is Kevin's):

1. **Harvest**, per lineup of the training set (the five above, seeds allocated first in S0's
   part of the seed registry, `tools/seeds.py`): `bank harvest --agent MARK3/strategy.bps
   --tables K200 --load map --hands 200000 --seed S --bots LINEUP --sample 20 --classes on-tree
   --tally L.tally.json --out L.jsonl`. Minutes a lineup.
2. **Before the turn**: `python docs/research/runs/s0/menu_error/tally.py L*.tally.json`, and
   LBR6-wide-T against Mark 3 with its tally by size (`lbr6 --against blueprint:MARK3 --tables
   K200 --load map --settings wide-t --deals 2000 --seed S --out wide.json`; about 10 hands a
   second a thread projected, `runs/s0/lbr6.md`: 12,000 hands in about 20 minutes on 1 thread).
3. **Turn and river**: `bank menu --candidates L1.jsonl,...,L5.jsonl --per t2=100,r2=100,r3=100
   --threads 4 --out menu.jsonl --solved solved.jsonl` (resumable: it skips spots already in its
   output), then `bank menu --summary menu.jsonl`. At the stand-in's solve times ("The runs") the 300
   spots are about 110 core-hours (69 for the turns, most of it their long tail of
   limped pots; 42 for the three-way rivers; 2 for the two-player rivers): about 28 hours of
   4 cores, here or on Kevin's Mac, or a few dollars of the 64-core machine run as many
   processes. Mark 3's finer buckets change its ranges, so its times may differ. Three-way
   rivers need a sharper reference to be measured at all (above): more iterations at the
   decision, which adds to their 42.
4. **Reading**: the menu error by group and the sizes it credits place S1b's wider menu (ROADMAP
   section 9, (c)(i)): a size credited with a large share of a frequent group's error is a
   candidate; sizes the bots use that are off the menu and that LBR6-wide-T profits from at the
   same street are candidates before the turn. Sizes in the out-of-distribution list (0.15, 0.9
   and 2.5 pots; opens of 2.75 and 7 times) are never chosen from these figures, even where the
   random bot's uniform sizes cover them.

