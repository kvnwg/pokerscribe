# Does S_fix train its model of the opponents at 200 buckets? (23 Dec 2026, $0)

**Yes, by the bar below: S_fix stays in the paid run, in the arena only.** On Mark 3's own menu 64% of the
opponents' flop rows and 80% of their turn rows get 10 or more regret updates. That is less than the lab's 10
buckets gave (77% and 89%), so S_fix at 200 buckets is somewhat weaker trained than the searcher the lab checked.

Finding 4 of the independent review (`../REVIEW.md`). S_fix's `mkeys=bucket` pools the opponents' hands by
bucket while it solves a pot of three or more. The lab that validated it had 10 buckets a street; Mark 3 has
200, so its pools are smaller and learn less. The review counted it with 200 stand-in classes of equal size and
found 7% of the rows trained. This counts it on the **real** tables, k10 and k200, both built here
(`abstraction-build`; 15 minutes for k200, whose three files have the sha256s of the k200 tables pinned in
`../../blueprint2/a0r/a0r.json`).

**The bar, written before the k200 result was seen** (the manager's, from the fix's own M1): S_fix stays in
the paid run only if **more than half** of the opponents' rows, at their first decision of the round (at most
two actions in), get **10 or more** regret updates, on the flop and on the turn, at S_fix's budgets (6,976 and
33,984 iterations). Every live hand counts once; eight deals (11 to 18) pooled.

**Set-up.** The engine's own test spot (`engine/crates/search/tests/multi_focus.rs`): four players at 20 big
blinds, a limped pot of three, a small blueprint for the ranges and the continuations, `mfocus=on`, one thread.
Only the pooling differs between the rows. It isn't Mark 3's game: deeper stacks and more bet sizes have more
decisions to share the same iterations, so Mark 3's counts should be no higher.

**Added on 23 Dec, after the first k200 result was seen (it passed) and before this second count was run.** The
paragraph above means that a pass on that small spot can't settle it: only a fail could have. So the same count
is taken on **Mark 3's own menu**, six players at 100 big blinds, in a raised pot of three, with the free check's
lab file for the ranges and continuations and the k200 tables for the pooling. Same bar, same eight deals, same
budgets. S_fix is back in the paid run only if **both** spots pass; a fail on either keeps it out.

## Results

Every deal passes the bar on its own, in all four k200 rows. Outputs: `rows_probe.txt`.

| Spot | Pooling | Flop: rows with 10 or more updates | Median, over the eight deals | Turn: 10 or more | Median |
| --- | --- | --- | --- | --- | --- |
| The engine's test spot | exact hands (S's own) | 0% | 0 | | |
| | 10 buckets (the lab) | 89% | 43 to 102 | 90% | 82 to 231 |
| | **200 buckets (Mark 3)** | **74%** | 19 to 29 | **84%** | 35 to 80 |
| Mark 3's menu, 100 big blinds | exact hands | 1% | 1 | | |
| | 10 buckets | 77% | 29 to 52 | 89% | 128 to 315 |
| | **200 buckets** | **64%** | 15 to 23 | **80%** | 47 to 93 |

**Why the stand-in said otherwise.** The 200 buckets of a street cover every board. On one flop the live hands
fall in only 18 to 33 of them (11 to 39 on one turn), and unevenly, so a pool holds far more hands than the 5 or
6 of 200 equal classes.

**What it doesn't show.** That S_fix plays well at 200 buckets, or that 10 updates are enough: only that its
opponents are no longer untrained, by the bar the fix was judged on. The ranges are a lab file's, one line of
play a street, one seat. The deals (11 to 18) and the solver's seed (5) are the engine test's own and not
registered ones: no result of a hand is read here. If S_fix reads flat in the arena, that says this setting at
this budget gains nothing there. It says nothing about multiway search in general.

To run it again: copy `rows_probe.rs` to `engine/crates/search/tests/` (its folder names are this session's) and
`cargo test --release -p search --test rows_probe -- --nocapture`.
