# S1a: limps in the tree, built (2 Dec 2026)

ROADMAP 4.1 item 1 (`docs/research/ROADMAP.md`), for Manager Fred. $0, this container (4 cores,
15 GB). A setting, off by default. Built and proved exact; nothing trained with it but the
tests, and no strategy compared: a setting that changes the strategy waits for Kevin's gate
approval (ROADMAP 4.1, "Sub-steps"), so the lab comparison with and without limps (S1b.0's
candidate (a), cheap version) is not run here.

## The choice for Kevin, in plain words

Today only the small blind may limp in the blueprint's tree; any other limp is read as the
smallest open. Allowing every seat to limp makes the tree 7.3 times bigger (10.07 billion
information sets at k200 instead of 1.385 billion), so it needs a retrain (R1) and a decision on
memory. The options, costs from ROADMAP 2.5 (Spot: the 128 GB machine about $1.50 an hour, the
512 GB one $2.25):

| Option | Memory in training (k200) | Money | What it buys or risks |
| --- | --- | --- | --- |
| **A. Leave limps out** (today) | As Mark 3 | $0 | Limped pots stay read as opens (27% to 71% of the 6M file's hands at the tables had one). The loss there is unknown, at most about 12 bb/100 at a table of limpers; none in the arena |
| **B. Limps in, Mark 3's own layout** (the index) | Unknown until a calibration; about 77 GB if play meets the same share of sets as Mark 3 (an estimate) | R1's training $16 to $72, central $34, plus its calibration $4 to $10 (ROADMAP 4.3) | The same training algorithm as Mark 3. Fits the 128 GB machine if the estimate holds; the 43 GB strategy file written beside it may need the 512 GB one |
| **C. Limps in, the new layout as built** (snapshot mean after the flop) | 88 GB | As B, a little less from the faster iterations | Not recommended: the snapshot mean was 15 to 39 bb/100 more exploitable than the full average in the S1a free check (BR6, lab scale, `NO_WORSE.md`) |
| **D. Limps in, the new layout with the full average everywhere** | 258 GB: the 512 GB machine | As B at $0.035 a core-hour instead of $0.024, so about 1.5 times; plus a small build and its $0 proof | Play as B's, bit for bit; only speed and memory differ |

Proposed: **A for now**, then the $0 lab comparison with and without limps (S1b.0 (a)'s cheap
version, about an hour a run here) once Kevin approves the gate, to see whether limps gain
anything; if they do, **B**, with the calibration measuring the memory first; D only if B's
calibration doesn't fit 128 GB. C is ruled out unless a better average than the snapshot mean is
found.

## What was built

- **`limp` in a table spec** (`engine/crates/blueprint/src/spec.rs`): `"nobody"`,
  `"small_blind"` or `"everyone"`, in place of the menu's own rule (`six-lean`: the small blind
  only). Left out, it is left out of the JSON. `LimpRule`, `with_limp`; `TableSpec::menus`
  applies it, so the trainer, the cloud trainer, `export`, the file's header and play all get
  it from the spec. `blueprint size --players N --limp RULE` counts the game with it, and
  `bench` carries a table spec's rule.
- **Nothing else needed a change.** `abstract_game` already had `Limp::Everyone` (Phase 8's
  sizes came from it), the dense layout is laid out from whatever tree the menus make, and
  `TableBlueprint` reads a real call before any raise as the tree's call when the tree has one
  (as the smallest open only when it has none), in play and in the range reading alike.

## The proof

| Asked | Shown by |
| --- | --- |
| Off, nothing changes | `spec.rs`, `the_limp_rule_is_off_by_default_and_only_then_out_of_the_json`: a spec without the rule writes no `limp`, an older spec's JSON reads to it, and its menus are the menu's own (so the same game); naming the menu's own rule (`small_blind` on `six-lean`) gives the same menus too. Every existing test passes unchanged, among them `tests/rake.rs`'s pinned file hashes and `tests/dense.rs`'s bit-for-bit runs |
| On, only limps are added | `tests/limps.rs`, `every_seat_may_limp_and_hands_without_a_limp_are_the_menus_own_tree`: walking both trees together at 2, 3, 4 and 6 seats, every decision point of the menu's own tree is in the limp tree with the same seat, street and actions, the only difference a call where the own tree has none, and every ending equal. Heads-up the trees are the same. The first to act may limp, the next limp behind, and with everyone in the big blind may check or raise; the size counter counts the larger tree exactly |
| The trainer, both layouts | `the_dense_layout_trains_it_as_the_index_does_where_the_algorithm_is_the_same`: the cloud trainer's settings scaled down (integer regrets, the floor, linear weighting, pruning), three seats: every regret and every preflop strategy sum of the dense run equal the index run's bit for bit, the traversal counters too; the sets behind a limp are trained, and the average strategy limps (more than 100 of 169 hands with some weight at 6,000 iterations) |
| Play | `play_reads_a_limp_as_the_limp_and_plays_the_stored_strategy`: a real limp reaches the tree's decision point after the limp, the reading's line is the call, and the range reading gives the limp's share of the stored strategy; over 300 random hands with more than 200 limps, play gives the stored strategy at every decision and never leaves the tree |
| The run and the file | The ignored `a_table_run_with_limps_trains_saves_and_plays_them`, run here on k10 (passes): `TableRun` trains a spec with limps, the file's header records the rule and plays it, and a run directory refuses a spec with the other rule, both ways |

## The size (`blueprint size --players 6 --stack 100 --menu six-lean`, with `--limp everyone`)

| | `six-lean` | with limps | Ratio |
| --- | ---: | ---: | ---: |
| Decision points | 6,929,570 | 50,386,482 | 7.27 |
| Information sets, k200 | 1.385 billion | 10.07 billion | 7.27 |
| Regret slots, k200 | 2.94 billion | 21.5 billion | 7.32 |
| Betting nodes an iteration, uniform play | 144 | 188 | 1.31 |
| Dense layout as built, in training, k200 | 12.0 GB | 88.1 GB | |
| The full average everywhere (12 bytes a slot), k200 | 35.3 GB | 258.3 GB | |
| Strategy file, k200 | 5.9 GB | 43.1 GB | |
| Dense checkpoint, k200 | 11.9 GB | 86.9 GB | |
| k10 lab: dense in training; the full average | 0.92 GB; 1.92 GB | 6.75 GB; 14.1 GB | |

The index's memory depends on the sets play meets: Mark 3 met 10.5% of `six-lean`'s (10.57 GB
in training, about 73 bytes a set met); at the same share the tree with limps would take about
77 GB (an estimate: the share for this tree is not known). The lines are in `limps_size.jsonl`.

## Trade-offs (safeguard 1)

| Trade-off | Saves or costs | Estimated effect on play | How it would be measured | Status |
| --- | --- | --- | --- | --- |
| Limps on (R1, S1b) | Costs 7.3 times the memory and more training | Gain only where opponents limp: 0 to about +12 bb/100 at a table of limpers (G4, the 6M file at `switchers`: hands with a limp read as an open lost 66.6 bb/100 against 40.5 for hands with neither problem, in 47% of its hands, so 0.47 x 26 = 12 if the whole gap were the reading; confounded, as those are also pots against loose bots). None in the arena among blueprints or against B0, where nobody but the small blind limps (G4 (e): no limp read) | S1b.0 (a): a lab `six-lean` with and without limps at equal core-hours, on the training tables (`stations` and `mixed` limp most) and LBR6-wide-T (it limps) | to Kevin (unknown) |
| Equal core-hours | 1.31 times the betting nodes an iteration (uniform play): 0.39 fewer doublings at equal core-hours | About -0.3 to -0.7 bb/100 on hands without a limp (Phase 8's curve near the stop stage: +3.5 for the quadrupling to 1,024M, about +1.4 for the next, so 0.7 to 1.75 a doubling, times 0.39). Unknown: whether the limped subtrees (7.3 times the sets) converge by the same stop rule | The stop rule's readings and the doubling curve of the lab comparison | to Kevin (unknown part) |
| Which memory layout carries it | The dense layout as built fits the 128 GB machine (88 GB); the full average everywhere needs the 512 GB machine (258 GB); the index's need is unknown (about 77 GB at Mark 3's share) | The dense layout's snapshot mean failed BR6 at lab scale (+33 to +39 bb/100 more exploitable than the full average, S1a's free check, `NO_WORSE.md` on its branch), so the 88 GB route costs that unless the average after the flop is fixed | BR6 on the lab file of each layout | to Kevin |
| Leaving limps off (today) | Saves all of the above | The loss above stays at limping tables; preflop search (item 2c) covers limps only with four or fewer players left, so six-way limped pots stay read as opens | As the first row | ROADMAP 4.1 "Alternatives" |

Pluribus's blueprint found limping a mistake for every seat but the small blind, so most of the
gain is expected from reading opponents' limps at the right pot, not from limping itself.

## Not run

- The lab comparison with and without limps (S1b.0 (a)'s cheap version): it changes the
  strategy, so it waits for Kevin's approval of the gate. On this container: a k10 lab with
  limps takes 6.75 GB in the dense layout (14.1 GB with the full average, near this container's
  15 GB) and at 1.31 times the nodes an iteration at least 55 minutes to 64M iterations in the dense
  layout, alone on the 4 cores (the k10 lab without limps took 42).
- No seeds were used (the tests' seeds are fixed in the code, outside the registry's block).
