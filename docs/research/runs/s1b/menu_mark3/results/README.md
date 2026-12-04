# Mark 3's menu error and card-bucket error: results (4 Dec 2026)

S1b - 1 for Manager Fred. The one cloud job of `../README.md` ran from Kevin's Mac (`../LAUNCH.md`)
and finished complete. It promotes and changes nothing: it places S1b's wider menu (candidate
(c)) and reads whether (d)(ii) is worth building. `summary.md` is the job's
`s1b-menu-summary.md` as the manager relayed it (`&gt;` restored to `>`). `s1b-menu-wide-sizes.md`
and `s1b-menu-tally.md` are the job's two before-the-turn files from `~/s1b-menu/results`, as the
manager relayed them (4 Dec, 13:24 UTC). The rest below is from the manager's relay of Kevin's Mac.

## The run

- **Mark 3**: sha256 `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`, equal
  to the plan's.
- **Complete**: `complete` true. The merge took 300 spots from the shards (100 each of t2, r3
  and r2) and added none, so no spot failed.
- **Three-way rivers**: Mark 3's harvest held 111 candidates (the stand-in's held 58), so `r3=100`
  was filled. The plan expected about 60.
- **Solve times**: the turns took 62.6 core-hours for 100 and the three-way rivers 28.4. The
  stand-in's rates projected 69 and 42 a hundred.
- **Cost**: $2.56, under the $4.80 cap (central estimate $3.6). Total against the $100: $8.08
  (`MANAGER.md`, the manager's branch).
- **Cleanup**: the machine and its disk are deleted. Left: the bucket, 132.32 GB, about $2.65 a
  month.
- **Artifacts**: 712 files, and `sha256.txt` with 712 lines. Both stay on Kevin's Mac
  (`~/s1b-menu`), not in the repo.
- **Not relayed**: the launch and end times, the phase times and the commit.

### Incident: the artifact download crawled

`tools.cloud artifacts --download` fetched every `.jsonl` file again, whatever its size. It
starts gcloud once a file, so with 712 files the download crawled. Kevin switched to
`gcloud storage cp --no-clobber` on the prefix. No data was affected: the tool writes each file
as `.part` and renames it once complete.

Fixed in this PR: only `stages.jsonl`, which the trainer appends to, is always fetched again.
Any other file is skipped when it is there at the same size (`tools/cloud/control.py`,
`artifacts`). The regression test is
`tools/cloud/tests/test_flows.py::test_artifacts_download_skips_other_jsonl_files_already_there`.
It fails on the old rule and passes on the new one. A first download still starts gcloud once a
file.

### One thing to check on the Mac

The relay says `weighted.kept` and `d_reading` are null in `s1b-menu-summary.json`. The job
writes the JSON and `summary.md` from the same dict (`tools/s1b_menu/job.py`, `summarize`), and
`summary.md` prints both. `weighted()` also returns nothing at all without `kept`, yet the
weighted menu and bucket figures are there. So both fields are almost certainly in the file, and
the null is a misreading of it. A look settles it:
`python3 -c "import json; w = json.load(open('s1b-menu-summary.json'))['weighted']; print(w['kept'], w['d_reading'])"`.

## The figures

| | On Mark 3 | Before |
| --- | --- | --- |
| Menu error, weighted (`weighted.menu`) | **0.121 ± 0.027 bb/100** | 0.04 on S0's stand-in |
| Card-bucket error, weighted (`weighted.buckets`) | **0.259 ± 0.064 bb/100** | |
| Bucket check | passed: 5,573 buckets with two hands or more, none played unlike | |
| LBR6-wide-T against Mark 3, 2,000 deals | **+320.3 ± 17.5 bb/100** (all-in equity) | +344.1 ± 3.5 in the screen at 50,000 deals |
| LBR6 fcpa6 against Mark 3 | | +42.0 ± 2.9 (Kevin's Mac, 20,000 deals) |
| BR6 against Mark 3, inside its own abstract game | | +4.7 and +5.3 (`../../br6_mark3/results/`) |

Three-way river references are unsettled, as planned: 68 of 68 first to bet and 26 of 32 facing
a bet. They are reported as such.

**Where Mark 3's turn and river decisions are.** These are decisions a reference can solve, a
million hands against the training set, from the harvest's lines. The on-tree class is sampled
one in 20, so its count is scaled by 20.

| Class | Decisions | Share | A 100 hands | Measured here |
| --- | ---: | ---: | ---: | --- |
| on its tree | about 89,120 | 70% | 8.91 | yes, the menu and bucket errors |
| after a limp read as an open | 24,076 | 19% | 2.41 | no |
| off its tree, facing a bet | 10,412 | 8% | 1.04 | no |
| facing a raise read as the menu's all-in | 3,108 | 2.5% | 0.31 | no |

## Before the turn: the two files

**Where LBR6-wide-T's sizes gain** (`s1b-menu-wide-sizes.md`, the 2,000 deals of +320.3 ± 17.5):
what each of its bets added over the best of fcpa's options at the same decision, by LBR6's local
values, summed by street. One run, so there is no SE by size.

| Street | Bets that gained | Over fcpa, bb/100 | Share | S0's stand-in (16M) |
| --- | ---: | ---: | ---: | ---: |
| preflop | 9,358 | 88.9 | 70% | 53.8 (75%) |
| flop | 1,794 | 18.6 | 15% | 12.5 |
| turn | 673 | 12.9 | 10% | 3.5 |
| river | 264 | 6.0 | 5% | 1.6 |
| **all** | 12,089 | **126.3** | | 71.3 |

The file's rows are rounded, so they sum to 126.4 (the stand-in's to 71.4). Against the
stand-in, Mark 3 is more exposed in three places:
- re-raises of 2 pots before the flop: 34.5 bb/100 against 12.5;
- min bets on the turn: 10.1 against 1.7;
- min bets on the river: 5.1 against 1.3.

**The bots' actions before the turn against Mark 3's menu** (`s1b-menu-tally.md`): 2,080,160
actions, 74.8% off the menu, 4.7% untracked. The pattern is S0's: every class's share of the
actions is within a point of the stand-in's, and its share off the menu within two.

**The pairing, by the rule** (S0's item 4: a size the bots use off the menu that wide-T profits
from on the same street is a candidate before the turn). Wide-T's raises before the flop are
pot fractions: to the bet faced plus the fraction times the pot after calling. The tally bins
re-raises by multiples of the bet faced. The multiples below are for a 3-bet against an open of
2.5 to 3bb with only the blinds in. Larger pots and 4-bets give other multiples, so that pairing
is approximate. On the flop both use the same unit, the raise over the call as a share of the
pot after calling.

| Street | Wide-T's size | In the tally's unit | Over fcpa, bb/100 | The bots' class: share of actions, off the menu | Candidate |
| --- | --- | --- | ---: | --- | --- |
| preflop | re-raise of 2 pots | about 6x | 34.5 | re-raise 4x or more: 1.1%, 94% | yes |
| preflop | re-raise of 1.1 pots | about 3.75 to 3.9x | 25.2 | re-raise 3 to 3.75x: 4.4%, 86% (and 4x or more) | yes |
| preflop | min re-raise | about 1.6 to 1.7x (to 4bb over an open to 2.5bb, 5bb over 3bb) | 15.9 | re-raise under 2x: 3.3%, 98% | yes |
| preflop | open to 5bb | 5bb | 8.7 | open to 4.5bb or more: 2.3%, 100% | yes |
| preflop | open to 2bb | 2bb | 3.8 | open to 2bb or less: 8.0%, 100% | yes |
| preflop | open of 2 pots | 6bb | 0.6 | open to 4.5bb or more | yes, small |
| preflop | open of 1.1 pots | 3.75bb | 0.1 | open to 3.5 to 4bb: 6.9%, 92% | yes, small |
| preflop | re-raise of half a pot | about 2.3x | 0.1 (one decision) | re-raise 2 to 2.75x | yes, small |
| flop | min bet (1bb) | under 0.25 in nearly every pot | 4.9 | bet under 0.25: 4.5%, 94% | yes |
| flop | min-raise | about 0.2 to 0.33 | 3.9 | raise under 0.25 and 0.25 to 0.4: 2.4%, 73% and 82% | yes |
| flop | bet of 1.1 pots | 1.1 | 3.0 | bet 0.9 to 1.25: 6.5%, 88% | yes |
| flop | half-pot bet | 0.5 | 1.4 | bet 0.45 to 0.6: 4.8%, 53% (on the multiway menu, off it heads-up) | yes |
| flop | raise of 1.1 pots | 1.1 | 0.3 | raise 0.9 to 1.25: 3.5%, 88% | yes |
| flop | bet of 0.2 pots | 0.2 | 0.1 | bet under 0.25 | yes, small |
| flop | bet of 2 pots | 2 | 4.6 | none: no bot bets over 1.25 pots on the flop | no |
| flop | raise of 2 pots | 2 | 0.4 | none | no |

The turn and the river (18.9 bb/100) are outside this rule, since the tally stops at the flop.
Most of it is min bets: 10.1 on the turn and 5.1 on the river, 2.5 and 3.1 bb a decision. At
Mark 3's own turn and river decisions the menu error is 0.12. So these 18.9 are its answers to a
tiny bet it reads onto its menu: translation after the flop, which is (b)'s channel.

**What the figures are, and aren't.**
- They are LBR6's local values. They take Mark 3's answers as they are, so they say where Mark 3
  is exposed to sizes off its menu: translation as much as the menu (S0's caveat). A re-raise of
  1.1 pots gains 2.53 bb a decision over a pot-sized one, which a tenth of a pot can hardly be
  worth by itself. The gain is in how Mark 3 reads and answers the size.
- The run was on Mark 3 as built, with no read rule. S1b's read rule N lowered wide-T's whole win
  against Mark 3 by 13.4 ± 3.4 of 344.1 in the screen (`../../../phase8b/s1a/screen/README.md`).
  So at most about a tenth of these figures is the all-in reading N removes.
- A size on this list enters S1b's menu only through (c)'s lab runs (`ROADMAP.md` section 9,
  (c)(ii)). The list places the candidates; it chooses nothing.

## The readings, fixed before the run

- **(d)**: 0.259 ± 0.064 bb/100 is under 1, so **(d) ranks on its prior and (d)(ii) is not
  built**. The bucket check passed, so the reading stands. The job printed it itself.
- **(c), the turn and the river**: the menu error is 0.121 ± 0.027 bb/100, three times S0's 0.04
  and still small. The sizes it credits:
  - over all spots: bet 0.33 pot 17%, bet 2 pots 15%, raise 0.5 13%, raise 1 12%, raise 0.33 12%;
  - in the most frequent group (turn, two players, first to bet, 5.5 decisions a 100 hands):
    bet 0.33 33%, bet 0.75 27%, bet 0.5 20%;
  - none from the out-of-distribution list.

  By the rule they are candidates. All of them together are worth about 0.12 bb/100 on the
  turn and river.
- **(c), before the turn: done** (the next section). By the rule, the candidates are the sizes
  below that the bots use off the menu and that LBR6-wide-T profits from on the same street:
  - before the flop, all eight of wide-T's profitable sizes: re-raises of about 2 pots, 1.1 pots
    and the minimum (75.6 bb/100 together), opens to 5bb and 2bb (12.5), and three small ones
    (0.8);
  - on the flop, six: the min bet, the min-raise, a bet of 1.1 pots, a half-pot bet heads-up, a
    raise of 1.1 pots and a bet of 0.2 pots (13.6 together).
  - Not candidates: flop bets and raises of 2 pots (5.0). The bots never bet or raise over 1.25
    pots on the flop.
  - None of them is on the out-of-distribution list. Two of the bots' classes hold a size on it
    (0.15 pots among bets under a quarter pot, 0.9 pots among bets near the pot). The candidates
    are wide-T's own sizes (the min bet, 1.1 pots), never those.

## What it means for S1b.0's ranking (my reading, not a fixed rule)

The evidence on Mark 3 lines up as follows:
- Inside its own abstract game, a best response wins about 5 bb/100 (BR6).
- At its own turn and river decisions on its tree, sizes cost 0.12 bb/100 and buckets 0.26,
  measured at the decision.
- LBR6 with fold, call, pot and all in wins 42.
- The same exploiter with LBR6-wide-T's sizes wins about 320.

The step from 42 to 320 comes with the sizes alone, so most of Mark 3's measured exploitability
enters where an opponent's bet leaves its tree. That is how it reads a size off its menu
(translation), and how it plays the hand after that. It is not the sizes of its own bets, and not
its buckets at the decision.

S0's stand-in points the same way (`../../s0/menu_error.md`, "Before the turn: what LBR6-wide-T
gains with sizes off the menu"). There, three quarters of what wide-T's sizes add over fcpa's
options came before the flop: re-raises of 1.1 and 2 pots, min re-raises, and opens to 5bb and
2bb.

The manager's reading (preflop, the flop, or off-tree translation) fits all of this. For the
candidates:
- **(c), more bet sizes**: its channel through Mark 3's own turn and river bets is worth about
  0.12 bb/100, a low ceiling. Its other channel is that a wider menu puts more opponent sizes on
  the tree, so fewer are translated. Nothing has measured that channel yet. The two files place
  it (above): before the turn, the bots' off-menu sizes that wide-T profits from carry 102.5 of
  its 126.3 bb/100 over fcpa, 88.9 of them before the flop. Whether putting them on the tree
  removes that exposure is a lab question (next steps).
- **(d), better card abstraction**: on its prior, by the fixed rule. Nothing here argues for
  raising it.
- **(b), search**: it adds an opponent's real off-menu bet to its subgame and solves the street
  again (`engine/crates/search/README.md`). That meets the postflop part of translation directly.
  - (b)'s arm searches after the flop only. Preflop search is built but off by default
    (`Settings::preflop`), so (b) as registered leaves preflop translation as it is.
  - (b)'s condition E, LBR6-wide-T De, measures exactly this channel. It is running.
- **(a), the limp route**: decisions after a limp read as an open are 19% of the solvable turn and
  river decisions, 2.4 a 100 hands. How often is not what it costs, and their cost isn't measured.
- **N with near-all-in** covers the all-in reads, 0.31 a 100 hands on the turn and river.

## What to test next, $0 first

1. **The run's own before-the-turn files: done** (4 Dec). Preflop carries 88.9 of the 126.3
   bb/100, 70% (the stand-in's 75%), so step 3 applies.
2. **The same table on the lab R0, with S1b's read rules, free.** (b)'s condition E against R is
   LBR6-wide-T against the lab R0 at 12,000 deals, with N and near-all-in.
   - Its report carries `stats.by_size`. Once that condition is merged,
     `../../s0/menu_error/lbr6_sizes.py` on it gives the table.
   - It is reported only. It reads nothing of (b): De needs E against S too, days away.
   - It shows whether the preflop share holds with N on and at lab scale. It is also the
     baseline for step 3's checks, which play the same deals.
3. **Two lab checks of preflop translation**, each pre-registered, at $0. Both are read like the
   screen: LBR6-wide-T on step 2's deals, paired, with the table by size, and the seven training
   tables against the lab R0. Pre-registered on 4 Dec as `../../preflop/PREREG.md`, with three
   changes it explains: (b) is two menus (all the candidates on one need 19.7 GB, over the
   container's 15), the baseline is the P check's lab file (the same spec), and (a) plays
   `pfsearch:` (`search6` has no preflop search).
   - **(a) Preflop search on.** The lab R0 played by `search6` with search before the flop
     (`Settings::preflop`, built, off by default): after an opponent's off-menu raise it solves
     the rest of the preflop with the real size. It needs preflop leaf tables built from the
     lab file. A 200-deal pilot first, to time it. If the preflop rows fall, (b) with preflop
     search on is a variant worth registering.
   - **(b) The preflop candidates on the tree**, (c)(ii) before the flop alone. The lab R0
     trained again at 64M iterations, about 1.5 container-hours, on six-lean plus the
     candidates above: the min re-raise (about 1.6x the bet faced), re-raises of 1.1 and 2
     pots (about 3.75 to 3.9x and 6x), and opens to 2bb and 5bb.
     Training on that menu needs a new menu name in `abstract_game` (a small build with tests,
     $0). If the preflop rows fall and the tables don't lose, the sizes are worth (c)'s budget.
   - Flop candidates (13.6) wait for these results. Turn and river min bets (15.2) are (b)'s E.
4. **A turn and river translation error, measured like (c)'s and (d)'s**: the EV loss of Mark 3's
   recorded play on a sample of its off-tree, limp-read and all-in-read decisions, weighted by
   how often they occur (1.04, 2.41 and 0.31 a 100 hands).
   - The harvest's candidate files already hold the spots.
   - The bank solves and scores such spots (`bank build`), but keeps only the mistakes, so it
     needs a small option to score a random sample ($0 to build here, with tests).
   - Rivers first, on the Mac at $0.
   - Last in this list. Most of the leak is before the turn, where no reference solver reaches.
     Wide-T's turn and river min bets (15.2 bb/100) are this kind of spot.
