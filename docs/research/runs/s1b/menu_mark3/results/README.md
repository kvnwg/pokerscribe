# Mark 3's menu error and card-bucket error: results (4 Dec 2026)

S1b - 1 for Manager Fred. The one cloud job of `../README.md` ran from Kevin's Mac (`../LAUNCH.md`)
and finished complete. It promotes and changes nothing: it places S1b's wider menu (candidate
(c)) and reads whether (d)(ii) is worth building. `summary.md` is the job's
`s1b-menu-summary.md` as the manager relayed it (`&gt;` restored to `>`). The rest below is from
the manager's relay of Kevin's Mac.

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
- **(c), before the turn: pending**. The rule also reads the bots' sizes off the menu
  (`s1b-menu-tally.md`) and LBR6-wide-T's gain by street and size (`s1b-menu-wide-sizes.md`).
  Both files are among the 712 on Kevin's Mac. The relayed summary doesn't include them.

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
  the tree, so fewer are translated. Nothing has measured that channel yet. Whether the sizes
  LBR6 wins with are ones a wider menu would add is what `s1b-menu-wide-sizes.md` shows.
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

1. **The run's own before-the-turn files** (minutes, $0). Kevin sends `s1b-menu-wide-sizes.md`
   and `s1b-menu-tally.md` from `~/s1b-menu/results`, and they go into this folder.
   - They finish (c)'s fixed reading.
   - They give Mark 3's version of S0's table: where by street and size the 320 comes from.
2. **The same table on the lab R0 at six times the deals, free.** (b)'s condition E against R is
   LBR6-wide-T against the lab R0 at 12,000 deals. The lab R0 has Mark 3's menu and Amendment 3's
   read rules.
   - The report always carries `stats.by_size`.
   - Once that condition is merged, `../../s0/menu_error/lbr6_sizes.py` on its reports gives the
     table.
   - It is reported only. It reads nothing of (b): its figure De needs E against S too, days
     away.
3. **If preflop carries most of it, as on the stand-in**: two lab checks of preflop translation,
   each pre-registered, at $0 in the worker's container after (b)'s runs.
   - The lab R0 with preflop search on, against LBR6-wide-T.
   - The lab R0 retrained with the preflop sizes the tables credit (outside the
     out-of-distribution list), about 1.5 container-hours at 64M. This is (c)(ii) on preflop
     alone.
4. **A turn and river translation error, measured like (c)'s and (d)'s**: the EV loss of Mark 3's
   recorded play on a sample of its off-tree, limp-read and all-in-read decisions, weighted by
   how often they occur (1.04, 2.41 and 0.31 a 100 hands).
   - The harvest's candidate files already hold the spots.
   - The bank solves and scores such spots (`bank build`), but keeps only the mistakes, so it
     needs a small option to score a random sample ($0 to build here, with tests).
   - Rivers first, on the Mac at $0.
   - Last in this list: if the stand-in's pattern holds, most of the leak is before the turn,
     where no reference solver reaches.
