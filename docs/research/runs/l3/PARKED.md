# L3 (adapting to opponents): parked on 23 December 2026

Paused by the owner. **His reason:** L3 acts only in two-player pots after the flop, about a tenth of the
money at the calling-station table, and the test that stopped it ran last instead of first. (That test
takes 3 CPU-hours. The four before it took 245.)

## Where it stands

L3 learns how each opponent differs from equilibrium play and uses it within a risk budget. It is built,
tested and off by default. "X" is the lab bot with L3, "S" the same bot without it.

The free check stopped at test FC-A: against five copies of the bot's own strategy, which have no leaks, X
adjusted in 24.9% of its spots (limit 5%). It was reacting to chance. `PREREG_FC.md`'s Amendment 2 proposes
the remedy. **It has not run**: its pilot was stopped after six minutes, with nothing finished or read.

## Proven, on the small lab bot against our own bots

- No harm was measured, and a small gain: +0.92 ± 0.33 bb/100 over the seven training tables.
- Our strongest attacker won no more from X than from S within the noise (+0.7 ± 6.7 bb/100), also when L3
  was first fed misleading play (one of those three books changed nothing, so it tested nothing). An extra
  loss of up to about 15 can't be ruled out; the limit was 20.
- With no notes yet, X plays exactly as S does.
- L3 credited opponents with too many "gifts": about 30% of the credit was an accounting error. It is
  fixed in both solvers, with tests.

The first two were measured **before** that fix, with the old settings: they need measuring again.
## Not proven

- That the higher bar stops the false alarms in play. Only development data says so (20.4% to 0.5%).
- That a gain is left with it. It uses fewer real leaks of the maniacs, at a cost of about 1.7 bb/100 at
  most, though up to 3.9 can't be ruled out.
- That L3 closes the big gap: the old rule engine beats X by 70 bb/100 at the calling-station table, and S by 69.
- False alarms against other equilibrium-like bots (FC-A2), the notes' quality (FC-M), speed (FC-S), the
  full-size bot, real people.

## Picking it up again

- Read `DESIGN.md`, `PREREG_FC.md` (rules, seeds, Amendment 2) and `RESULTS_FC.md`. Code: `oppmodel` and
  `search/src/adapt.rs` in `engine/crates`. Settings: `l3.json`, which holds Amendment 2's untested values.
- Needed: lab_n.bps with its two leaf files, and lab_t.bps (`PREREG_FC.md`, "Files"; Kevin has the key),
  and the k10 tables in `/root/abstraction/k10`. The `build` step checks
  them; write the sha256s it prints into `PREREG_FC.md` before the pilot.

```
(cd engine && cargo build --release --bin search --bin blueprint --bin abstraction-build)
(cd engine && maturin build --release -m crates/py/Cargo.toml -o WHEELS)   # unzip its .so into BIN, with the 3 binaries
python docs/research/runs/l3/fc/run_fc.py STEP --repo . --engine BIN/search --pe BIN --play LAB --out OUT
```

- STEP, in order: `build`, `pilot`, **`a`** (the test that stopped it), `a2train`, `a2`, then `dev`, `t`, `b`,
  `e1`, `e2`, `m`, `s`, `k`. A stop exits 1; finished commands are skipped on a rerun. After `a` and `a2`, replay
  the gifts (`fc/diag/gifts.py`; build its copy with `fc/diag/gifts.patch`).
- Seeds: treat 1,311,001 to 1,311,300 as used, and 7 to 9 (development). 1,311,301 to 1,311,310 were
  started, nothing finished or read. 1,311,401 to 1,312,000 are free; Amendment 2 assigns them up to 1,311,603.

## What would restart it (a suggestion; the owner decides)

First, a $0 count of what a perfect exploiter could win at each training table inside L3's spots, and with
preflop and three-player pots added. Restart if either is large next to the 70 bb/100 gap above, and build
L3 for the spots where the money is. Then run FC-A first: it has to pass, but isn't a reason on its own.
