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

XX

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
   output), then `bank menu --summary menu.jsonl`. At the stand-in's solve times (below) the 300
   spots are XX core-hours.
4. **Reading**: the menu error by group and the sizes it credits place S1b's wider menu (ROADMAP
   section 9, (c)(i)): a size credited with a large share of a frequent group's error is a
   candidate; sizes the bots use that are off the menu and that LBR6-wide-T profits from at the
   same street are candidates before the turn. Sizes in the out-of-distribution list (0.15, 0.9
   and 2.5 pots; opens of 2.75 and 7 times) are never chosen from these figures, even where the
   random bot's uniform sizes cover them.

