# AIVAT for limp menus: the validation, pre-registered (18 Dec 2026)

Brief (the manager session, for Kevin's decision): Kevin approved AIVAT on 2 Dec 2026 as a
deciding figure in promotion gates, only in the configurations it was validated on, and named a
menu with limps as outside that scope until it is validated separately (`ROADMAP.md`, S0.1,
"AIVAT approved"; `../README.md`, section 4). Route L (`runs/s1b/blueprint2/route_l/`) trains
`six-lean` with `limp: merged`, and the next run will very likely have limps too, so today every
gate on such a bot reads the plain figure, which needs about 2.3 times the deals. This is the
separate validation, at $0 in one container, on lab blueprints, mirroring the local part of the
validation of 2 Dec 2026 (`../README.md`, section 3; `../local.json`, `../validate.py`,
`../validate_local.sh`) as closely as it can. Written and committed before any of its training
and before any of its hands.

## 1. What is validated

The arena's AIVAT exactly as frozen: check-down values, minimum-defense, the answers of agents
that give them, 2,000 boards before the flop, at commit b3ac14b:

| File | sha256 |
| --- | --- |
| `engine/crates/arena/src/aivat.rs` | `aad5ab6d868c57a6b0a15883cd65263ee759a40e2d4d5b358b9d3a1bea4c8d63` |
| `engine/crates/arena/src/luck.rs` | `3f2d9f6393ea1d33660bed587a1befef9a822c58e1b94745551f6519d33cf715` |

Both checked on main at d8c92fd (18 Dec 2026) before this was written; `run.sh` checks them
again before training and before playing, and stops if either differs. Neither file is changed
here. If AIVAT cannot run on a limp menu as frozen, that arm stops, the reason is recorded and
reported, and no estimator change is made (one would be a new estimator, needing its own
validation and Kevin's approval).

On duplicate play, for blueprint agents of our trainer seated as `blueprint table-match` seats
them (`blueprint::seat::answering_agent`, through the lab's `six_max_lab match`, as the local
part did), the measured agent first in the lineup, shared randomness off and on. Six-max,
`six-lean`, 100 big blinds, in three arms that differ only in who may limp:

| Arm | Menu (`six_max_lab --menu`) | Who may limp | Decision points (lab tree) | Information sets (lab buckets) |
| --- | --- | --- | ---: | ---: |
| S, the control | `six-lean` | the small blind only (the rule validated on 2 Dec) | 6,929,570 | 68.6M |
| M | `spec:limp=merged` | everyone; limp lines share one postflop tree per flop start (Route L's rule, a graph) | 16,716,906 | 196.7M |
| E | `spec:limp=all` | everyone, limp lines unmerged | 50,386,482 | 499.7M |

(Counts from `blueprint size --players 6 --stack 100 --menu six-lean --limp RULE --buckets 9`:
169 buckets before the flop and 9 after, the lab's. MCCFR stores only what it visits.)

### What limps change, and why it should not matter

Nothing in the estimator reads the abstract tree: it sees the real hand (cards, actions, chips)
and the chances each agent reports. Its corrections average 0 for any value function, given
that the reported chances are the ones the action was drawn from and that an agent's answers
depend only on what it can see (`aivat.rs`, module notes). Both hold for a merged tree: the
agent's strategy at a merged flop node forgets the order of the limp lines before the flop
(imperfect recall), but it is still a function of the view, drawn with `View::pick` from the
probabilities it reports. What limps do change is which situations the estimator meets:

- limps and over-limps before the flop, the big blind checking an unraised pot with several
  limpers in, raises after limps;
- many more flops, and more multiway flops, so more `Outcomes::Many` showdown tables and more
  side-pot levels in the check-down values;
- in arm M, flop starts reached by different preflop orders that the strategy treats as one;
- in arm E, a tree of 50.4M decision points (the lab's cap was 2^24; it is raised, section 7).

So the check is empirical, as the original was: the same rules, on lab files that limp often.

## 2. The lab blueprints

`six_max_lab train` (the local part's lab, `engine/crates/blueprint/examples/six_max_lab.rs`):
the real `six-lean` betting tree at 100bb with the arm's limp rule, coarse buckets (the 169
starting hands, then the category of the best hand, 9 a street), external-sampling MCCFR on 4
threads, files at 1M, 4M and 16M iterations, as the local part's six-max files. One training
per arm, from its own seed:

| Arm | Training seed | Command (`run.sh train`) |
| --- | ---: | --- |
| S | 1,300,941 | `six_max_lab train --out $LAB/S --menu six-lean --stages 1000000,4000000,16000000 --threads 4 --seed 1300941` |
| M | 1,300,942 | the same with `--out $LAB/M --menu spec:limp=merged --seed 1300942` |
| E | 1,300,943 | the same with `--out $LAB/E --menu spec:limp=all --seed 1300943` |

Training on several threads doesn't repeat bit for bit, so `files.sha256` records the files
played. It is written by `run.sh train` and committed before `run.sh play` plays any hand, and
`run.sh play` stops if a file differs from it. The training logs (seconds, peak memory) go to
`train/`.

## 3. The matches

Each arm plays the local part's six-max set (`../local.json`, L1 to L3r) on its own files
(`plan-S.json`, `plan-M.json`, `plan-E.json`; `run.sh play`):

| # | Check | Match | Shared randomness | Deals |
| --- | --- | --- | --- | ---: |
| X1 | Identical | 16M among five 16M | off | 500,000 |
| X2 | Agreement | 16M among five 4M | off | 1,000,000 |
| X3 | Agreement | 16M among five 4M | on | 1,000,000 |
| X1r, X2r, X3r | Repeats on fresh seeds | as X1 to X3 | as X1 to X3 | as X1 to X3 |

With identical agents and shared randomness every replay of a deal is the same hand, so the
identical checks are played without it, as before. 15 million deals in all, 90 million hands;
every hand of the measured agent is saved (`--rows`) for `validate.py`.

Beside them, per arm, two things that change no score and decide nothing by themselves:

- **Limp counts** (`six_max_lab coverage`, new, section 7): 100,000 deals of the agreement
  lineup and 100,000 of the identical lineup, without AIVAT, counting hands with a limp the
  small-blind rule doesn't allow, how many of them reach a flop (in arm M, the flop starts the
  limp lines share), are raised after the limp, or reach a flop three or more ways; the small
  blind's completes; flops and multiway flops.
- **AIVAT's cost** (`six_max_lab match --aivat on|off`, new): the agreement match, 100,000
  deals, shared randomness off, 4 threads, nothing else running, once with AIVAT and once
  without, on one seed per arm. Hands a second each way.

## 4. Seeds

A new allocation in `docs/research/seeds.json`, `s0-1-aivat-limps`, 1,300,941 to 1,300,980 (in
S0's part: this extends S0.1's AIVAT validation), registered with this pre-registration and
used by nothing else:

| Use | S | M | E |
| --- | ---: | ---: | ---: |
| Training | 1,300,941 | 1,300,942 | 1,300,943 |
| X1, X2, X3 | 1,300,951 to 1,300,953 | 1,300,957 to 1,300,959 | 1,300,963 to 1,300,965 |
| X1r, X2r, X3r | 1,300,954 to 1,300,956 | 1,300,960 to 1,300,962 | 1,300,966 to 1,300,968 |
| Timing (on and off) | 1,300,969 | 1,300,970 | 1,300,971 |
| Limp counts, agreement lineup | 1,300,972 | 1,300,973 | 1,300,974 |
| Limp counts, identical lineup | 1,300,975 | 1,300,976 | 1,300,977 |

1,300,944 to 1,300,950 and 1,300,978 to 1,300,980 are held for a step that cannot be run as
planned. A step that stops before writing its report (a crash, or the container reclaimed
mid-step) is run again from its start on its own seed: nothing of it was written or read. A
match that finished is never played again.
None of these seeds was used before (the local part used 9501 to 9533, the cloud part 9601 to
9690, the exploration 9101 to 9199).

## 5. The rules

Judged by `../validate.py` exactly as committed on 1 Dec 2026 (unchanged; `run.sh` runs it on
each arm's plan), per match:

| Check | Passes if |
| --- | --- |
| Played as planned | Seed, deals, shared randomness, table size and stack as in the plan (`validate.py`); the files by their sha256 (`run.sh`) |
| Identical agents (X1, X1r) | AIVAT within 3 SE of 0, and AIVAT minus main within 3 SE of 0 |
| Agreement (X2, X3, X2r, X3r) | AIVAT minus main and AIVAT minus the real chips, deal by deal, each within 3 SE of 0 |
| The SEs | The z of AIVAT minus main over 40 equal batches of deals, in order, have a mean square from 0.45 to 1.84 (the chi-squared 99.8% band) |
| Decisions | No unexplained decision; no unknown decision for any agent (all are blueprints) |
| Repeat | Each check passes again on fresh seeds (X1r to X3r are checks of their own) |

And one rule of this validation's own, that the arms test what they are meant to test, from the
limp counts (both lineups):

| Check | Passes if |
| --- | --- |
| Limps reached (arms M and E) | At least 5% of hands have a limp the small-blind rule doesn't allow, and at least 2% have one and reach a flop |
| The control has none (arm S) | No hand has such a limp (else the counter or the menu is wrong: stop and report) |

**Verdicts, arm by arm.** An arm **passes** when every rule of its six matches passes and its
limp counts pass. A limp arm whose counts miss the 5% and 2% bars is **inconclusive**: it did
not test limps enough to say, whatever its matches show. If an arm fails, AIVAT stays reported
only for that menu, the cause is looked for, and nothing is changed and run again on these
seeds. The control S is judged by the same rules and reported; its verdict is not part of the
limp arms', but a failed control is reported beside them and its cause looked for before the
result is used.

### Error rates and what the checks can see

Each z rule fails an unbiased AIVAT 0.27% of the time, each SE rule 0.2%. Per arm (12 z rules
and 6 SE rules) at most about 4.4%, less as a match's two z rules are correlated; over arms M
and E together at most about 8.6%. That is the local part's rate over its 12 matches, on the
same number of matches.

From the local part (`../validation/result.md`), a 1M-deal six-max agreement match had an SE of
AIVAT minus main of 0.27 to 0.31 bb/100, so one match at 3 SE catches a bias of about 0.9
bb/100 half the time, and the 4 agreement matches of an arm pooled have an SE of about 0.15.
The limp arms' SEs are measured, not assumed: the summary reports them, the pooled bound
|d| + 3 SE, and the smallest bias confined to hands with a limp that the pooled figure would
show (3 SE over the share of such hands).

## 6. Reported, not judged

`summarize.py` (new, tested in `app/tests/test_aivat_limps.py`), beside the rules:

- per match, AIVAT minus main, and the share of main's deals AIVAT needs for the same SE
  ((SE AIVAT / SE main) squared, from the match itself), and its wall-clock;
- per arm, AIVAT minus main pooled over the 4 agreement matches and over all 6, each with
  |d| + 3 SE (the bias bound; the 0.3 bb/100 bar of 2 Dec was the cloud part's, on 36M deals,
  and is not this lab part's);
- the limp counts;
- AIVAT's cost: hands a second with AIVAT on and off, and the time ratio.

## 7. Harness changes (none to the estimator)

All in the lab example `engine/crates/blueprint/examples/six_max_lab.rs`, which only the
variance work and LBR6's lab use:

- the lab's cap on a tree's decision points goes from 2^24 to 2^26, so arm E's 50.4M fits; a
  game under the old cap is built exactly as before;
- `match --aivat off` plays the same match without AIVAT, for the timing (with `--rows`
  refused); `--aivat on`, the default, is the old command, the same config built in the same
  order;
- `coverage`, the limp counts: the `match` seating and config without AIVAT, a scorer that
  changes no score and counts limps from each hand's moves. The classifier has unit tests,
  run with the crate's (`[[example]] test = true` in `blueprint`'s Cargo.toml).

Not changed: `aivat.rs`, `luck.rs`, the arena, `blueprint::seat`, `table_play`, `validate.py`,
`tools/variance.py`, any gate, rule, B0, `tools/s1b_bp2/`, any `route_l/*.json`.

## 8. Feasibility trials before this was written (disclosed)

To know whether arm E fits in this container (4 cores, 15 GB), I trained throwaway lab files
on seed 1 (outside the block, the trainer's default): merged limps to 2M iterations (111 s,
3.1 GB peak) and limps for everyone to 500,000 iterations (29 s, 4.9 GB; its files are 2.1 GB
each), and played on those discarded files one 5,000-deal match of the two `everyone` files
(8.5 GB peak, about 1,400 deals a second) and two 20,000-deal matches of the merged files
(AIVAT on 10.2 s, off 2.5 s), with every report sent to /dev/null and only the time kept, plus
one 5,000-deal limp count of the merged files (40% of hands with a limp outside the small
blind, 16% reaching a flop). Then `run.sh`'s dry run (`DRY=1`) played every step of `play` at
2,000 deals on seed 1 on those trial files (and a `six-lean` trial file trained to 200,000
iterations on seed 1), to test the script end to end; its outputs were checked for form only
(every file written, every table complete, the scripts' exit codes), not for their figures. No
AIVAT figure of any trial was read. The trial files are deleted before the training; nothing
from them is used.

## 9. What a result leads to (stated before it)

- **An arm passes** (every rule, its limp counts too): I recommend Kevin extend AIVAT's scope to
  lab blueprints with that limp rule (six-max, `six-lean`, 100bb, duplicate, shared randomness
  off or on, agent first). By the precedent of 2 Dec (`../README.md`, section 3: the local part
  "lets the cloud part go ahead; it doesn't by itself let a gate read AIVAT"), that does not
  by itself cover Route L's real files: a check on Route L's own file (the analogue of the cloud
  part, a small paid run, sized and costed in `README.md`, not launched) would be needed before
  Route L's gates decide on AIVAT, unless Kevin judges the lab result enough. That is his call.
- **AIVAT valid but no saving**: if an arm passes but AIVAT needs more than 0.9 of main's deals
  on average over its agreement matches, I recommend the plain figure for that menu anyway.
- **An arm fails**: no extension for that menu; AIVAT stays reported only there; the cause is
  looked for and reported; no estimator change without a new validation and Kevin's approval.
- **Inconclusive** (limps not reached): no extension; a new pre-registration with files that
  limp more would be needed.

## 10. Not covered

The real Route L files (k200 buckets, 14.6 GB at 4,096M; not reachable from this container);
search agents, B0 and value networks; other stacks, rakes or antes; heads-up (its menus already
let the small blind complete, the validated case); the `limited` limp rules; other bet menus.
Each stays outside the scope until validated, as the approval says.

## Files

- `limps.json`: the arms, training, timing and counts, and the frozen hashes; `plan-S.json`,
  `plan-M.json`, `plan-E.json`: each arm's matches, in `validate.py`'s format.
- `run.sh`: `train` (then `files.sha256` is committed), then `play` (matches, counts, timing,
  the rules, the summary).
- `summarize.py`: the reported figures. Tests: `app/tests/test_aivat_limps.py` (the plans,
  the seeds, the hashes, the summary's figures) and the classifier's tests in the lab example.
- After the run: `files.sha256`, `train/`, `validation/` (each match's report and log),
  `coverage/`, `timing/`, `result-S.md`, `result-M.md`, `result-E.md`, `summary.md`,
  `README.md`.
