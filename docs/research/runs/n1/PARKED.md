# The neural ladder, parked (23 Dec 2026)

The plan is `docs/research/ROADMAP.md`, sections 5.0 to 5.8. The project is paused by Kevin's
decision of 23 Dec 2026, passed on by the manager session: nothing in the next two months uses it.

## Where it stands

- **N0, toy poker** (`../n0/RESULTS.md`): three of four games pass: 2- and 3-player Kuhn and
  2-player Leduc. **3-player Leduc fails**: 0.341 against a target of 0.0688. No fix tried since
  reached the target; the best development run got to 0.124 before getting worse again.
- **N1, short stacks heads-up** (`RESULTS.md`): push-or-fold passes at 20bb and 10bb, and the full
  game passes at 20bb with 3 of 3 seeds. The full game at 10bb was not run.
- **N1b, N2, N3** (deep stacks, three and six players): not started. No money was spent.

## What is proven, and what isn't

- Proven: with two players, a small network that only plays itself learns sound play. It
  plays push-or-fold within 3.2 thousandths of a big blind of perfect, and loses 4.8 bb/100 to our
  table solver at 20bb, inside the allowed 10.
- Not proven: that it beats a table at anything. It loses to the 20bb table, which took about
  24 minutes of computing to train, against 16 hours for each network.
- Not proven: that it is hard to exploit. One exploiter (LBR) wins little; that is a lower limit.
- Not proven, and the main worry: that it works with three or more players. 3-player Leduc is the
  warning. Rare situations learn too slowly from self-play samples (`../n0/RESULTS.md`).

## What would restart it

One follow-up is planned: a $0 side bet after 15 January 2027, 3-player Leduc with the newer
self-play methods. Stop if it doesn't beat the table solver at equal computing. **If it does, the
ladder restarts.** If the new method also changes how two-player games are trained, N1 is rerun
with it before anything relies on N1 (`PREREG.md`, section 1). Leduc's code is `tools/n0` (`README.md` there); write a new addendum to
`../n0/PREREG.md` first, with fresh seeds in `docs/research/seeds.json`.

## Picking up the 10bb game (about 21 hours on 4 cores, $0)

Branch `claude/n1-hu10` has the script and the finished speed run; `claude/n1-weights` has the
trained 20bb networks and both reference strategies (a store, never merge it). Install as
`.github/workflows/python.yml` does, then:

```bash
git checkout claude/n1-hu10 && git merge origin/main
(cd engine && cargo build --release --bin abstraction-build --bin blueprint --bin policynet)
engine/target/release/abstraction-build build --out /root/abstraction/k200 --buckets 200
tools/n1/hu10_dev.sh docs/research/runs/n1/results/chain     # safety run, about 1.6 h; writes plan.json
# commit Addendum 4 to PREREG.md: the 10bb length, alpha_end and exploiter hands from plan.json
python -m tools.n1.read pilot --game hu10 --form ff
# commit Addendum 5: Te from the pilot, before any gate hand
python -m tools.n1.queue gate --game hu10 --form ff --workers 3     # about 17 h; resumes if stopped
for r in gate-h2h gate-lbr gate; do python -m tools.n1.read $r --game hu10 --form ff; done   # about 3 h
```
