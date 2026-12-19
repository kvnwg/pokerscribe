# Faster matches: where a match's time goes, and AIVAT left out where nobody reads it

18 Dec 2026, $0, a cloud session's container (4 cores). Branch `claude/faster-matches`.

## In plain words

- **A match read on the plain figure is 7 to 10 times faster with AIVAT left out**, on the lab
  blueprints: 100,000 deals on 4 threads took 3.3 s instead of 32.1 s (S, no limps) and 5.2 s
  instead of 36.6 s (M, `limp: merged`). Every plain figure is the same to the bit; tests in CI
  prove it (below).
- Every command that plays matches already had a way to leave AIVAT out except `search match`,
  which now has `--aivat off` (and `runs::head_to_head_scored` behind it). Defaults are
  unchanged everywhere (AIVAT on), so every pinned or running job does exactly what it did.
  New runs that read only the plain figure should pass `--aivat off`; S1b's launch job takes
  it per condition (`aivat: off`).
- **AIVAT costs more than it saves on these files**: it needs 0.47 to 0.52 of the deals, but
  each deal costs 7 to 10 times as much, so the same precision costs 3.6 to 4.5 times the CPU of
  the plain figure. The real files were never timed; a small paid timing check is sized below
  (about $1, cap $3, not launched).
- **AIVAT itself could be 1.6 to 1.75 times faster with the same output to the bit**, but only
  by changing the frozen `aivat.rs`. That is a proposal for Kevin (section 5), not made: a
  prototype in a scratch copy gives every report and test the same to the bit and takes the
  AIVAT match from 9.6 to 5.5 times the plain match's time (S), 7.1 to 4.5 (M). It still
  wouldn't make AIVAT cheaper than the plain figure on the lab files (2.3 to 2.6 times the CPU
  for the same precision). **Applied:** Kevin approved it on 18 Dec 2026, and PR #296 made it,
  with every figure again shown the same to the bit (section 5, "Applied").
- No other bit-identical speed-up outside the frozen files was worth making: the plain match's
  time is the all-in equity (already shared across a deal's replays, about 22 ns a board) and
  the strategy lookups (section 4, "Not made").

## 1. What was measured

Lab blueprints, retrained in this container with the commands of
`../variance/limps/` (the files are not byte-identical to the limps validation's: training
isn't byte-reproducible across machines): S (`six-lean`, seed 1,300,941) and M
(`spec:limp=merged`, seed 1,300,942), 1M, 4M and 16M iterations. The timing lineup of the limps
validation: the 16M file at the first place among five 4M files, 100,000 deals (600,000 hands),
4 threads, seeds 1,300,969 (S) and 1,300,970 (M), `six_max_lab match` with AIVAT on, then off,
each twice. Nothing else ran during a timing. Reports and logs: `timing/`.

| | S | M |
| --- | ---: | ---: |
| Hands adjusted by the all-in equity | 9.4% | 14.9% |
| AIVAT off | 3.34 s | 5.18 s |
| AIVAT on (main) | 32.11 s | 36.62 s |
| On over off | 9.6 | 7.1 |
| AIVAT's SE over the plain SE (the agent) | 0.685 | 0.717 |
| Deals AIVAT needs for the plain figure's SE | 0.469 | 0.515 |
| CPU for the same precision, AIVAT over plain | 4.5 | 3.6 |

The limps validation measured 9.3 (S) and 8.0 (M) on its own files and machine. The two
seconds of each pair differed by under 1%.

## 2. Where the time goes

`six_max_lab profile` (new, `engine/crates/blueprint/examples/six_max_lab.rs`) plays the same
deals three times on one thread: real chips, all-in equity, all-in equity with AIVAT. It times
the strategies' answers to the decisions played and to AIVAT's questions, counts the all-in
runouts, and checks that the three plain figures agree where they must. 20,000 deals, one
thread, the same files and seeds (`split/`):

| Seconds, one thread, 120,000 hands | S | M |
| --- | ---: | ---: |
| Lookups for the decisions played | 0.96 | 1.16 |
| The rest of play (dealing, rules, replays) | 0.09 | 0.10 |
| All-in equity | 1.67 | 2.95 |
| **The plain match** | **2.72** | **4.21** |
| AIVAT's questions (2.7M and 3.4M lookups) | 3.02 | 3.95 |
| AIVAT's boards and corrections | 19.99 | 21.43 |
| **With AIVAT** | **25.73** | **29.59** |

- AIVAT asks the strategies about three times as many questions as the decisions played (what
  the next player would do after each action that wasn't taken), and these cost about the same
  as a played decision each.
- Most of AIVAT's time is its showdown tables (`Outcomes::new` in `aivat.rs`): for each deal,
  each number of board cards face up and each set of players still in, it evaluates the
  sampled boards (2,000 before the flop) and adds up every group of seats' shares on every
  board. Callgrind (300 deals, one thread, main): 6.77 G instructions for the match, AIVAT 90%
  of them and the showdown tables 74%. Instructions aren't time: those loops run fast, and the
  proposal of section 5, which removes most of them, saves 43% of the time (S).
- Without AIVAT, the all-in equity is 61% (S) and 70% (M) of a lab match: these files shove
  often (9 to 15% of hands are adjusted). Per runout it is about 220 microseconds heads-up
  before the flop (10,000 sampled boards, `arena` example `equity_speed`), more with side pots,
  and the same situation is computed once a deal (`luck.rs` shares it across the replays). On
  the real files fewer hands are all in (0.8% to 3.1%: Route L's A, 0.78%; Phase 8's gate,
  3.1%), so lookups are likely a larger share there.

## 3. Who reads AIVAT

| Runs matches | AIVAT | Reads it? | Now |
| --- | --- | --- | --- |
| `arena` binary | on unless `--no-aivat` | when the user does | unchanged |
| `blueprint table-match`, `search table-match` | on unless `--aivat off` | see the jobs below | unchanged |
| `search match` (and `runs::head_to_head*`) | always on | the plan job does (`plan_job.rs`) | `--aivat on\|off`, on by default |
| `six_max_lab match` | on unless `--aivat off` | the limps and variance lab checks | unchanged |
| Python `run_match` (py crate) | on unless `aivat=False` | when the caller does | unchanged |
| `tools/phase8_gate/job.py`, `g4.py` | on | yes | unchanged |
| `tools/variance_cloud/job.py`, `tools/variance.py` | on | yes (refuses a report without AIVAT) | unchanged |
| `tools/calibration/job.py`, `tools/slumbot/job.py` | on | yes | unchanged |
| `tools/b0_arena.py`, `tools/blueprint_eval.py`, `tools/battery.py`, `tools/phase8_checks/job.py` | on | yes, reported beside the plain figure | unchanged |
| `tools/s1a_screen/job.py` | on | yes, and the table-match line's off-tree counts | unchanged |
| `tools/s1b_launch` (table-match conditions) | on | **no** (`read.py`, `figure_of`: the main figure; AIVAT is not for searchers, `PLAN.md`) | `aivat: off` per condition, `make_config --table-match-aivat off`; default on |
| `tools/s1b_bp2` (job, read, final) | on | no | **unchanged: pinned in `route-l.json`, Route L's run** |
| `tools/s1b_b/job.py` | on | its equivalence digest covers AIVAT's values and the off-tree counts | unchanged (pinned) |
| `tools/valuenet` stage 1 harvest (`runs::head_to_head`) | on | saves the report, nobody reads AIVAT | unchanged |
| `limp_alternatives/arena.py`, `a1_build/speed.sh`, `limps/run.sh` timing | off already | | unchanged |
| `tools/compare.py`, `tools/simulate.py`, `tools/gtowizard`, `tools/s1b_r0s`, `s1b_menu`, `s1b_br6`, `tools/n0`, `tools/cloud` | not arena matches (GTO Wizard's AIVAT is its own log's) | | unchanged |

Why no default changed: the readers above take AIVAT from the same commands as the jobs that
don't, and some refuse a report without it; a default turned off would change what they do.
The pinned jobs run the engine at their own build commit anyway (`route-l.json` pins the
source digest at 66f9e0b), so nothing merged here reaches them.

With AIVAT off, a table-match line's per-file decision counts and off-tree shares count only
the decisions played: AIVAT's questions are lookups too and were counted. A job that reads
those counts (S1a's screen, S1b design B's digest) keeps AIVAT on.

## 4. What changed, and the proof

- `search match --aivat on|off` (`runs::head_to_head_scored`); `head_to_head_raked` is
  unchanged and calls it with AIVAT on.
- `tools/s1b_launch`: a table-match condition may carry `aivat: "off"`, and its shards then
  run `--aivat off`; without the key every command is as before. `read.py` reports the AIVAT
  of such a condition as None rather than the rows' zeros. `make_config.py
  --table-match-aivat off` writes the key into every table-match condition (bench, leave-one-out
  arena, gate); default on. A bench run with AIVAT on prices an off launch high, never low.
  Turning it on for S1b's next launch configs is the manager's choice: it changes no figure the
  gate reads.
- Profiling tools: `six_max_lab profile`; `arena` example `equity_speed`.

The proof, in CI (`cargo test --release`, `python -m pytest`):

- `engine/crates/arena/tests/aivat_opt_in.rs` (bots: heads-up, six-max with shared randomness,
  antes, the K1 rake and uneven drawn stacks) and `engine/crates/blueprint/tests/aivat_opt_in.rs`
  (small trained table blueprints: three-handed on 1, 2 and 3 threads, six-max, heads-up raked)
  pin a hash of every figure an AIVAT-on match reports, rows included, taken on main before any
  engine change (commit a2d6f5e); and check that the same match with AIVAT off reports
  everything else equal to the bit, rows included, with fewer decisions counted.
- `engine/crates/arena/tests/equity_golden.rs` pins the all-in equity to the bit over random
  all-in hands of 2 to 6 players, raked and not, sampled and exact, before the flop, on the
  flop and on the turn.
- `engine/crates/search/tests/rake.rs`: `search match`'s report with AIVAT off equals the
  AIVAT-on report less AIVAT, to the bit.
- `tools/s1b_launch/tests`: the option changes only the table-match conditions' key and
  commands; the reading's main figure is unchanged.
- At full size: the 100,000-deal reports of section 1 with AIVAT off equal the AIVAT-on ones
  in every plain figure.

Not made, outside the frozen files (each would need the real files' split first):

- The all-in equity: the same situation is already computed once a deal (`luck.rs`), and its
  inner loop (a sampled board, two or more 7-card ranks) runs at about 22 ns a board. Fewer
  boards would change the figures.
- The blueprint seat rebuilds the table's state from the history at each lookup
  (`seat.rs`, `visible_state`); keeping it between a seat's decisions would save at most about
  a tenth of a plain lab match (the rebuild is about a quarter of a lookup, lookups about a
  third of the match).
- AIVAT's question for the action actually taken repeats the next decision's lookup; caching
  it would save a fraction of the questions (one of the three or so a decision), in the seat
  code but only for AIVAT-on matches.

## 5. Proposal for Kevin: AIVAT's showdown tables, the same output to the bit

**Applied (Kevin approved, 18 Dec 2026; PR #296).** `aivat_lazy_groups.diff` is now `aivat.rs` (sha256
`bb41ce68744361ec365f6aef8dad690c0c51482a1aae1635b5112805aff46d72`; `luck.rs` unchanged), its
code exactly the diff's: only the prototype's comments were rewritten, rustfmt's whitespace and
trailing commas added, and the check's test module renamed `shared_boards`
(`applied/same_code.py`). The identity evidence was run again on the committed file against
main's (`applied/`, `applied/compare.py`, whose output is `applied/compare.txt`):

- `cargo test --release` in `engine/`: 1,084 passed with main's file, 1,085 with the new one
  (the tie-share check added), none failed; the pinned AIVAT-on hashes of
  `arena/tests/aivat_opt_in.rs` and `blueprint/tests/aivat_opt_in.rs` printed the same on both
  (`applied/optin-*.log`).
- The lab blueprints S and M retrained with the limps commands (not byte-identical to the limps
  validation's files, `applied/lab.sha256`), the timing lineup of section 1 with AIVAT on: six
  reports an arm (two of each version, and one more of each saving every hand) all equal in
  every figure (129 a report), and the 600,000 hands' rows (real chips, main, AIVAT and every
  correction) with the same sha256 for both versions.
- Six-max bots on one thread (`tag-loose` against five `tag`; `mixed-loose` against five
  `mixed`): equal reports.
- The tie-share check: 43,639 shares from three-, five- or six-way ties, equal to the old loop's
  to the bit (`applied/tie-new.log`).

Timing, the same deals, 4 threads, nothing else running, alternating versions:

| 100,000 deals, AIVAT on | S | M |
| --- | ---: | ---: |
| Main's `aivat.rs` | 32.32 s, 32.27 s | 36.91 s, 36.76 s |
| The new one | 18.54 s, 18.36 s | 22.88 s, 22.87 s |
| Faster | **1.75 times** | **1.61 times** |

On the six-max bots (one thread), where AIVAT is nearly all the time: 5.1 times faster for
`tag` (AIVAT a hand 133 to 24 µs) and 1.4 times for `mixed` (269 to 187 µs).

Not made: `aivat.rs` is frozen (sha256 `aad5ab6d...`). The change is `aivat_lazy_groups.diff`
(against main's `aivat.rs`), tried only in a scratch copy:

1. The boards that can still come, and every seat's hand rank on each, don't depend on who is
   still in (the deck leaves out every hole card, folded or not), so one set serves every set
   of players still in for a deal and a number of board cards face up; today each set of
   players still in samples and evaluates its own.
2. A group of seats' shares is made only when a pot asks for it, from bitsets of who beats whom
   on each board. Where every share a seat gets is 1, 1/2 or 1/4 the sum is exact in any order;
   a seat that ties three, five or six ways on some board is added up board by board in order,
   as the eager loop does. So every figure is the same to the bit, by construction and by test.

| 100,000 deals, 4 threads | S | M |
| --- | ---: | ---: |
| Main | 32.11 s | 36.62 s |
| Groups made when asked (step 2 alone, counted board by board) | 29.10 s | 34.81 s |
| One set of boards a deal (1 and 2, board by board) | 25.77 s | 31.31 s |
| 1 and 2, with bitsets | 20.26 s | 25.31 s |
| **The proposal (the bitsets built without branches)** | **18.37 s** | **23.23 s** |
| Faster than main | 1.75 times | 1.58 times |
| On over off, main then proposal | 9.6, 5.5 | 7.1, 4.5 |
| CPU for the same precision, main then proposal | 4.5, 2.6 | 3.6, 2.3 |

Evidence that it is the same to the bit: every arena and blueprint test passes with it, the
pinned AIVAT-on hashes above included; all sixteen 100,000-deal reports of the four steps
(two of each arm and step) equal main's in every figure, AIVAT's included; and a check in the
scratch copy (in the diff) compares every group's shares with the eager loop's on 600 deals
of 3 to 6 players at each number of board cards face up, 200 of them built to tie (broadway on
the board, low cards in hand): every share equal to the bit, 43,639 of them from three-, five-
or six-way ties.

What is left after it, on one thread (S, M): AIVAT's boards and corrections 8.7 s and 10.1 s
(from 20.0 and 21.4), its questions 3.0 and 3.8 s, the plain match 2.7 and 4.2 s. In
instructions (callgrind, 300 deals, the step before the last) the showdown work fell from 5.3 G
to 1.8 G; building the bitsets and reading them are most of what is left, and could be
trimmed further by whoever applies it.

Kevin's decision: whether to change the frozen file this way. What it would take is his call
too; a suggestion: the new sha256s in `ROADMAP.md` S0.1 and `variance/README.md` section 4,
the tests above as the proof of identity (no new validation, since no figure changes), and
the real-file timing below run on both versions. Without it, nothing here changes AIVAT.

## 6. What remains on the real files (sized, not launched)

The real files were never timed with AIVAT off. Their lookups cost more (files 7 to 17 times
the lab's, k200 buckets) and fewer hands are all in, so the plain match's share of lookups is
larger there and AIVAT's questions (three lookups for each one played) cost more; Phase 8's
cloud part ran about 4,800 hands a second a vCPU with AIVAT, close to the lab's 4,700, which
suggests AIVAT is most of the time there too.

The check: on one machine, `blueprint table-match --map on` with AIVAT on, then off, then on
with the proposal's binary (timing only, never a figure that decides): L4096 among five L1024,
and Phase 8's 1,024M file among five of itself, 20,000 deals on one thread (as S1b's shards
run) and 300,000 deals on every core. Files already in the bucket (L4096 and L1024, 14.7 GB
each; Phase 8's 1,024M, 5.9 GB). About 0.6 hour (boot and build 20 minutes, copying and
paging in the files 15, the matches under 10) on a c4a-highcpu-64 Spot at $1.579 an hour:
**about $1, a $3 cap**. A new pipeline, so a dry run first; it fits the small-paid-run rule.
It could also ride on the real-file AIVAT check of `../variance/limps/README.md` section 8
(its row T), whose machine loads the same files. Whether and when to run it is Kevin's call.

## Files

- `timing/`: the 100,000-deal reports and logs (`<arm>-<version>-<on|off>-<rep>`; `main`, and
  `proto1` to `proto4` for the proposal's steps, `proto4` the proposal).
- `split/`: `six_max_lab profile` on one thread, main and the proposal (`proto4`).
- `aivat_lazy_groups.diff`: the proposal, against main's `aivat.rs` (applied in PR #296).
- `applied/`: the identity evidence and timing of PR #296 (`run.sh`, `compare.py`,
  `same_code.py`, the reports, logs and test output).
