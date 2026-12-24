# Handover: the council, before part 6

24 December 2026. For the session that goes on from here. Read this, then `PLAN.md`, then `engine/crates/council/README.md`.
$0 spent. All work is on `claude/council-5` (pull request 351), which holds pull requests 331, 333 and 334 too. Only that one gets merged.

## Where it stands

- **Parts 1 to 5 are done.** Part 6, the reading that chooses the version and freezes its settings, hasn't started.
- **It waits for a decision: the version with memory can be fooled.** Whoever acts unlike our file opens the gate and then meets the council without
  a gate, which gives an attacker +14.9 ± 2.7 bb/100 more. Worth over a session: +6.5 ± 1.8 after acting weak for 10 hands, +18.4 ± 4.3 after
  limping at every chance for 5. The line is +5.
- **The first cure isn't enough.** A cap on what one hand may say (`loudest=1`, a switch, off) stops the first, but not somebody who knows it:
  +16.0 ± 4.3 after 20 hands. It costs 2.6 ± 0.5 against weak players.
- **The next idea waits for a word:** a heavier hedge, weights 0.6 and 0.9 (`PLAN.md`, the end of "The cure's result"). `Options.hedge` has no
  name in the agent's options yet. Free seeds: 1,317,118, 1,317,119 and 1,317,123 to 1,317,130.

## What part 6 needs

1. The owner's word on what to do about the attack (above). The settings under 4 and the third version in the runs below follow from it.
2. The three runs below, two to three hours on 4 cores. Then `python3 read.py --choice p6/*.csv`. It tells the rule's verdict twice, as first
   written and with step 1b, for each version with memory that has played.
3. If the average's error is above 0.5: more sessions on fresh tables (1,316,622 and up) and cards (1,317,145 to 1,317,150).
4. **The freeze: one commit that names the settings in full**, pushed. For example
   `council:FILE?tables=DIR&read=never-all-in+near-all-in&map=1&salt=1&home=seat`, 12 models of each kind, set 0, hedge 0.3,
   no time limit, library seed 1.
5. One page for the exam: the agent's name and settings, its cost in core hours for each of the three questions, and what a pass
   says about memory and what it doesn't. If a version with memory is chosen: question 3 then reads our plain file, and only the
   two-step attack says something about the council.
6. `experiments.md`, this page, and pull request 351 out of draft. Then stop.

**Until the freeze is pushed, don't open the branch `claude/new-weak-kind-1` or its pull request**, not in a search either. It holds a new kind of weak player
that this work must not have seen.

## The lab

It lives in the session's container and is gone with it. To make it again, build `blueprint`, `abstraction-build`, `search` and the
council's examples `lab` and `warm` in `engine/`, then:

```
echo 1 > /proc/sys/vm/overcommit_memory; echo never > /sys/kernel/mm/transparent_hugepage/enabled
abstraction-build build --out k200 --buckets 200
abstraction-build build --out kb10 --buckets 10 --seed 1317120 --river-feature equity --turn-histogram equity
blueprint train --spec SPEC --dir RUN --until N --every-minutes 6000 --threads 4
```

The spec, with the abstraction and the seed changed for each file:

```
{"players":6,"stack_bb":100,"menu":"six-lean","abstraction":"k200","training":{"seed":1317115,"threads":4,
 "compact_scale":100.0,"regret_floor":-3100000.0,"linear":[20000,800000],"dense":{},"every_hand":true}}
```

| File | Seed | State |
| --- | --- | --- |
| Our own, 200 card groups (`k200`) | 1,317,115 | 16 million rounds, an hour and a half, 6 GB on the disk. More doesn't fit in 15 GB of memory |
| The stranger, 10 card groups (`kb10`) | 1,317,116 | 6 million rounds, 7 minutes, 0.3 GB |

**Part 6's runs.** `O` is `tables=k200&read=never-all-in+near-all-in&map=1`, `F` our file.

```
A='salt=1&home=seat,salt=1&home=seat&notes=off&gate=off,salt=1&home=seat&loudest=1'
go() { lab --file "$F?$O" --arms "$A" --table "$2" --tables $3 --seed $4 --sessions $5 --hands 300 --price 60 --threads 4 --out p6/$1.csv; }
go formula formula 1316620 1317141 500; go amateur amateur 1316620 1317142 500; go learned learned 1316620 1317143 500
go strangers "file:STRANGER?tables=kb10&read=never-all-in+near-all-in&map=1" 1316620 1317144 200
go change_formula change:formula 1316621 1317151 150; go change_amateur change:amateur 1316621 1317152 150
go change_learned change:learned 1316621 1317153 150
```

## Good to know

- **The readers.** `read.py` for the lab's rows (all versions, `--sets` for part 2, `--choice` for part 6). `attack.py` for LBR6's: a folder of
  strategies on the same deals, `--strikes` and `--short` for the two-step attack.
- **The two-step attack.** `warm` plays the acting hands and writes the councils' notes, `search lbr6 --against` strikes at councils with
  `frozen=NOTES@SESSION@HANDS`, one council a place. The price is what 100 sessions lose. For a player who mostly plays our file, take `--weak file`
  on the same cards off.
- **Notes files written before the cap don't load any more**: a line holds one number more.
- The weak tables: `exam::tables::table(kind, seed, number)`, seeds 1,316,601 to 1,316,700 only.
- `cargo test --release -p council` runs the crate's tests. `cargo test council` is a name filter and skips most of them.
- `tests/common/toy.rs` is the strategy the stored hands were played on. If it changes, they no longer fit.
- One oddity of the prototype is kept: every learned type uses the bet sizes of the first library file.
- Seeds: the table at the end of `PLAN.md`.
