# (b)'s budgets at lab scale: results (3 Dec 2026, $0, this container's 4 cores, one used)

Search6 on the purified lab R0 (sha256 bafa2857...), its leaf tables (d6f783b0...), one
thread, guard 60 s (no fallback in any run), the `search` binary ed42c913... (0eb230f).
Solving decisions are those over 50 ms; medians in ms.

| Run | Set | Options after `read=never-all-in` | flop 2p | turn 2p | river 2p | flop mw | turn mw | mean a decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| step 1 | 60 deals, seed 900 (141 decisions) | `multi=average&miters=4096/4096/4096` | 268 (34) | 3,745 (35) | 97 (4) | 584 (6) | none | 1,261 |
| step 3 | the same | `iters=400/80/1000&multi=average&miters=6976/4096/4096` | 239 (37) | 3,758 (34) | 68 (5) | 1,090 (6) | none | 1,036 |
| step 3b | 300 deals, seed 901 (755 decisions) | the same | 303 (210) | 3,855 (188) | 95 (35) | 1,036 (33) | 121 (6) | 1,156 |
| probe | step 1's set | `iters=400/20/1000&multi=average&miters=6976/4096/4096` | 237 (36) | 1,325 (33) | 128 (4) | 1,239 (6) | none | 416 |

(In brackets: solving decisions. No multiway river in either set.)

Counts (step 3b): 755 decisions, 709 searched (54 multiway), 637 solves, no fallback, no
failed solve, 42 pruned hands, 4 unmet, `past_leaf` 0 (0.0% of decisions), nothing capped or
stopped by the clock.

Decision rule: not met. Of the kinds with at least 10 solving decisions in step 3, the
two-player flop is under the band (0.24 s: the gate's cap of 400 bounds it, and the plan never
raises a count above the gate's) and the two-player turn over it (3.76 s). The turn's cap
doesn't set its time: its solves stop on the 2% exploitability target at about 55 to 60
iterations (about 65 ms an iteration on one core), so 80 and 300 take the same time, and only
a cap under that point (20: 1.3 s) cuts it, by stopping solves short of the target.

The multiway flop is in the band at 6,976 iterations (1.04 s over 33 solves in step 3b). The
multiway turn takes 0.12 s at 4,096 (6 solves): 33,984 would be about 1 s by the same rule.
