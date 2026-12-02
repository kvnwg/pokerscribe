# G4 diagnosis: where the six-max blueprint loses to B0 at the tables (1 Dec 2026)

The scripts behind "G4: the diagnosis" in `docs/research/experiments.md`, run here at $0 with
the 6M-iteration `six-lean` file (the 1,024M file is on Kevin's Mac and in the bucket only). They
need Python bindings with `Strategy.reading`, a diagnostic binding of
`TableBlueprint::reading` (in the engine, with a test in `engine/crates/blueprint/tests/table_play.rs`).
The binding itself is not in the engine: a meaningful Python test needs a table strategy file and
its bucket tables, minutes and about 3 GB to build. It is `reading_binding.patch` here:

```
git apply docs/research/runs/phase8/g4_diagnosis/reading_binding.patch
cd engine && cargo build --release -p py --features python
cp target/release/libpokerscribe_engine.so <dir>/pokerscribe_engine.abi3.so
git apply -R ../docs/research/runs/phase8/g4_diagnosis/reading_binding.patch
```

`reading_binding.patch` applies to the engine before Phase 10's F0 (#82). Since F0 gave `Strategy`
the ante it was trained with, use `reading_binding_after_f0.patch` instead (the same binding,
merged with the ante; written for the Phase 8 checks' free small version, `../checks_free/`, 2 Dec
2026, and applies to main at `b3ac14b`).

Since A4 (#92, memory-mapped blueprints) and Phase 8b's S1 and S2 (#87, #91) changed the same
files, neither applies: use
`reading_binding_after_a4.patch`, and for the counterfactual `no_all_in_reads_after_a4.patch` on
top of it (the same changes, refreshed for main at `d63baad`; written for S0's Mac brief,
`../../s0/MAC_MARK3.md`, whose script `../../s0/mac_mark3/mark3.py` builds both with
`pip install --target` and runs everything below on Mark 3's file, 2 Dec 2026).

Since S1a's read rules (#139) changed both files again, use `reading_binding_after_s1a.patch`
(the same binding, with the table's read rules kept), and for the counterfactual no patch: main
has it as a read rule, `read=never-all-in` in the strategy's name before `map=`
(`blueprint:<file>?tables=<dir>&read=never-all-in&map=1`), the same rule as
`no_all_in_reads.patch`. The Mac brief uses these; on the stand-in, a small split gives the same
hands, as built and in the counterfactual, as the patches before #139 did.

For the counterfactual, apply `no_all_in_reads.patch` as well and build into another directory.

Run from the repository's root, with `PYTHONPATH=<dir>:.`.

| File | What it does |
| --- | --- |
| `diag.py AGENT TABLE SEED HANDS JOBS OUT` | `tools/compare.py`'s paired comparison as G4 runs it (B0 the base, AGENT the other, duplicate deals, replays from the split, 6 replays, 100bb even stacks), recording every decision AGENT makes in its own plays and how its abstract game read the hand (`OUT/dec-*.jsonl`), and, in B0's first plays, B0's move and the blueprint's at each decision up to where they part (`OUT/split-*.jsonl`); the per-hand figures in `OUT/run.json` |
| `analyze.py OUT [OUT ...]` | Per table: the "replayed 6 times" figure, the share of decisions off the tree (by street, and why), raises read as all in, limps read as opens, what the blueprint does facing a bet by how the bet was read, and each hand's figure put down to the first decision where B0 and the blueprint part. `BYHAND=1` adds the hands by what the blueprint met; `DRAWS=1` checks the moves played against the strategy's chances on fresh draws |
| `threebet.py OUT` | The hands where B0 folds before the flop and the blueprint raises: its raise, the price, the position, its later decisions |
| `paired.py R_DIR N_DIR` | The counterfactual against the agent as built, hand by hand (the same hands and draws): the difference and its SE |
| `arena_rec.py OUT.jsonl -- <b0_arena.py arguments>` | Plays `tools/b0_arena.py` and records each B0 decision's public hand |
| `arena_read.py AGENT OUT.jsonl` | Reads those hands with the blueprint (`Strategy.reading`): raises read as all in, limps read as opens, its own decisions off the tree |
| `reading_binding.patch` | `Strategy.reading(state)` for the Python bindings (`engine/crates/py/src/strategy.rs`): the decision point reached, or None off the tree, and the abstract move taken for each real one; None for a strategy that isn't a table blueprint |
| `reading_binding_after_f0.patch` | The same binding for the engine after F0 (`named` also returns the ante the file was trained with) |
| `reading_binding_after_a4.patch`, `no_all_in_reads_after_a4.patch` | Both for main after A4, S1 and S2 (`d63baad`); the second on top of the first |
| `reading_binding_after_s1a.patch` | The binding for main after S1a's read rules (#139); the counterfactual is then `read=never-all-in` |
| `no_all_in_reads.patch` | The counterfactual's engine change (not committed): with `PS_NO_ALL_IN_READS` set, a raise that isn't all in is never read as the menu's all-in where the menu has another size. `git apply`, build the bindings into another directory, run `diag.py` with the variable set |

Commands as run (seed 8501, 3,000 hands a table, 4 workers; about 3 minutes a table on 4 cores):

```
python docs/research/runs/phase8/g4_diagnosis/diag.py blueprint:<strategy-6000000.bps> heldout 8501 3000 4 r-heldout
PS_NO_ALL_IN_READS=1 PYTHONPATH=<patched>:. python .../diag.py blueprint:<...> heldout 8501 3000 4 n-heldout
BYHAND=1 DRAWS=1 python .../analyze.py r-heldout n-heldout
python .../paired.py r-heldout n-heldout
python .../arena_rec.py arena.jsonl -- blueprint:<...> --players 6 --deals 300 --seed 8301 --processes 1
python .../arena_read.py blueprint:<...> arena.jsonl
```

`output/` holds what they printed (`as-built-*.txt` and `no-all-in-*.txt` from `analyze.py`,
`threebet-*.txt`, `arena.txt`, and the runs' own lines). `records.tar.xz` holds the raw records
(each run's `dec-*.jsonl`, `split-*.jsonl` and `run.json`, and the arena's `arena.jsonl`).
