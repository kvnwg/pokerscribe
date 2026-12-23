# Handover: the council, after part 1

23 December 2026. The first session's conversation grew too long, so a fresh one goes on from here. Read this, then
`PLAN.md`, then `engine/crates/council/README.md`. $0 spent.

## Where it stands

- **Part 1 is done** (pull request 328, branch `claude/council-1`). The new crate makes the prototype's exact moves:
  1,675 stored on a small formula strategy, and 5,786 more on a lab file.
- **Nothing has been measured at a table yet.** Parts 2 to 6 are not started. `PLAN.md` has the design for 2 and 4,
  and the rule for the choice between *with* and *without* notes and gate. That rule was written before any run.
  Don't change it after a look at a result.
- The paid test passed: `../council_full_size/RESULTS.md`, on its own branch when this was written.

## The next pull requests

1. **`claude/council-2`: the fixed strategy** (parts 2 and 3).
   - Today three things hang on the hand's seed: the models asked (`Council::asked`), the dealt hands and dice
     (`rule::choose`, `playout::dealt`), and the file's own move (`Seated::act`, `view.pick`).
   - `playout::dealt` and `Reading::table` leave out hands that clash with **our** cards. In the new design they deal as
     if we held nothing, and our cards only throw deals out.
   - Keep the port as it is, behind a switch, as the thing to measure against. Its tests must stay green.
   - Give the plain file the same fixed number for its move in the comparison. Otherwise the two arms differ at every
     mixed move, and the error grows for nothing.
   - Say what size of loss the comparison could have seen.
2. **`claude/council-3`: every hand at once** (part 4). `Strategy::action_prob_for_range` is the function LBR6 calls.
   Test that it equals asking hand by hand, exactly. Then LBR6 fcpa6 and wide-T in small, for the cost in core hours.
3. **`claude/council-4`: the time limit and the decision times** (part 5).
4. **`claude/council-5`: the lab reading** (part 6), the choice by the rule, the frozen settings. Then stop.

## The lab

It lived in the first session's container and is gone with it. To make it again, build `blueprint` and
`abstraction-build` in `engine/`, then:

```
abstraction-build build --out k200 --buckets 200
abstraction-build build --out kb10 --buckets 10 --seed 1317120 --river-feature equity --turn-histogram equity
blueprint train --spec SPEC --dir RUN --until N --every-minutes 600 --threads 4
```

The spec, with the abstraction and the seed changed for each file:

```
{"players":6,"stack_bb":100,"menu":"six-lean","abstraction":"k200","training":{"seed":1317115,"threads":4,
 "compact_scale":100.0,"regret_floor":-3100000.0,"linear":[20000,800000],"dense":{},"every_hand":true}}
```

| File | Seed | State |
| --- | --- | --- |
| The stranger, 10 card groups | 1,317,116 | Trained to 6 million rounds: 12 minutes, 2.8 GB of memory, a file of 0.3 GB |
| Our own, 200 card groups | 1,317,115 | **Not trained.** Only a trial of 60,000 rounds ran |

- **The 200-group file first stopped with "memory allocation of 17179869184 bytes failed".** It reserves 17 GB at once and
  uses less. In a container with 15 GB, `echo 1 > /proc/sys/vm/overcommit_memory` let the trial run, at 11 GB of memory.
  A full training may use more.
- **Its checkpoint takes 35 GB of disk, and each strategy file 6 GB.** A new checkpoint is written beside the old one,
  so a second save needs 70 GB for a moment. Save once, at the end, and take few snapshots.

## Good to know

- An agent's name: `council:FILE?tables=DIR&read=never-all-in+near-all-in&map=1&notes=off&gate=off`.
- The weak tables: `exam::tables::table(kind, seed, number)`, seeds 1,316,601 to 1,316,700 only.
  Sessions: `arena::play_sessions`.
- The prototype again: `python3 prototype/spots.py WORK` builds the audit's program so that it writes its hands down.
  The port on any file: the ignored test in `engine/crates/council/tests/port.rs` (`COUNCIL_FILE`, `COUNCIL_SPOTS`).
- `tests/common/toy.rs` is the strategy the stored hands were played on. If it changes, they no longer fit.
- One oddity of the prototype is kept: every learned type uses the bet sizes of the first library file.
- Seeds used: 1,317,111, 1,317,112, 1,317,115, 1,317,116 and 1,317,120. The rest up to 1,317,200 are free.
