# Phase 7: the Slumbot match and the bundled checks, ready to fill in and launch

Phase 7's gate has three conditions (`docs/research/README.md`, the roadmap): the search agent
beats the blueprint by 2.5 SE, a luck-adjusted Slumbot match, and the GTO Wizard Benchmark. The
first passed on 29 Nov 2026 (`experiments.md`, "Phase 7: the gate run at 200 big blinds"). This
folder is the plan and the runbook for the second, with three checks of new code that the same
setup can judge:

- **Phase 7 - 6**: preflop search of off-menu raises (an option, off by default).
- **Phase 7 - 7**: a faster side-by-side leaf table layout (to be bit-identical), and f16 leaf
  values (an option, off by default).

Their places in the job are **slots**: each is left empty (`null`) in `checks.json` and is
filled from its PR once merged, before the launch ("Filling the slots"). A slot left empty is
skipped. Phase 7 - 6 (PR #58) merged while this was written (29 Nov 2026), so its slot is
filled in `checks.json`: its option, the preflop leaf tables it needs, and the checks it
pre-registers in `docs/research/runs/phase7_preflop/README.md`, which are the ones here.
Phase 7 - 7 had no PR, so its two slots are planned from its description and left empty.

The plan is pre-registered in `docs/research/experiments.md`, "Phase 7: the Slumbot match and
the bundled checks, the plan (29 Nov 2026)", and is binding as written there. Kevin decided the
Slumbot match's bar and size and the preflop checks on 29 Nov 2026; they are marked
**(Kevin, 29 Nov 2026)** below and written into the files. Left for him at the launch: the
caps, and asking Eric Jackson (his step). Nothing has been run, launched or rented. No request to Slumbot has
been made for this plan. Rule 4: Slumbot's API is offered for testing bots (`tools/slumbot/README.md`,
"Terms and permission"), and everything else is against our own agents.

| File | What it is |
| --- | --- |
| `checks.json` | The checks run's `--config`: the leaf table, the gate agent, the reproduction, and the three slots |
| `slumbot.json` | The Slumbot run's `--config`: the pilot, the match, the rate limit and the outage rule |
| `cloud-checks.env.example`, `cloud-slumbot.env.example` | The `tools/cloud` settings of the two runs, without a project or bucket |
| `slumbot_gate.py` | Reads both runs' downloaded results, works every decision out again from the raw files, and writes `summary.md` and `summary.json` |

## Two runs, one plan

The leaf tables are 22.2 GB in memory (40.3 GB peak in Phase 7's run), so neither run fits
Kevin's Mac. Both reuse the 34 leaf table parts Phase 7 left in the bucket
(`runs/hu-phase7-512m/artifacts/`, 43 GB): `tools/cloud` puts them on the new disk before the
job starts (`REUSE_ARTIFACTS`), and the job only puts the table file together from them (about
5 minutes). It never builds one of them: if a part is missing or doesn't match, the job ends.
The one table built is new: the preflop search's (PR #58), 1.9 GB, in the checks run.

1. **The checks** on c4a-highcpu-64 (64 cores, as Phase 7): about 12.3 hours, about $18, with
   every slot filled. They need the cores (a 2,000-deal chunk is 21 minutes on 64 cores, the
   preflop tables about 3.1 hours) and end with `decision.json`, which says what the Slumbot
   run plays.
2. **The Slumbot match** on c4a-highmem-8 (8 cores, 64 GB): about 74 hours, about $23. Slumbot
   takes one request a second, so the match waits on the API, not the cores: a 64-core machine
   would cost about $110 for the same hands and finish no sooner. The search agent's turn
   solves use the 8 cores.

One job (`tools/slumbot/job.py`) runs both, with the stage named in its config. It is a Python
trainer for `tools/cloud` (`TRAINER_PYTHON_MODULE=tools.slumbot.job`): the machine builds the
`search` binary as usual and the job runs it as its engine (`search match`, `search lbr`,
`search compare`, and `search serve` for Slumbot). The Slumbot run starts only once the checks
run is done and its `decision.json` says the reproduction passed.

## The checks, in order

Each check is a file in the job's folder and is found again after a restart, so nothing done is
played again. They are ordered so that a failure stops what depends on it and the checks that
decide the Slumbot match come before the one that doesn't.

| # | Check | What is played | Passes when | If it fails |
| --- | --- | --- | --- | --- |
| 1 | Reproduce | The gate agent against the blueprint, Phase 7's first gate chunk: 2,000 deals, seed 7601 (`match-reproduce.json`) | The same play as Phase 7's `match-01.json` (the rule below) | The job ends. No other check, and no Slumbot match |
| 2 | Layout (slot) | The same chunk with the layout option (`match-layout.json`) | The same play as check 1; the speed-up is reported | The Slumbot match keeps the old layout |
| 3 | Preflop tables (slot) | The preflop search's leaf tables built from it512M as PR #58 sets them: flop starts, 16M deals, seed 7, 16 lanes (`<strategy>.pfleaf`, 1.9 GB, about 3.1 hours); each part kept as an artifact (`preflop-part-K.leafpart`) | Built | The run stops with an error (a build that fails is a bug) |
| 3a | Preflop, no harm (slot) | The same chunk with preflop search on (`match-preflop.json`) | The same play as check 1: the blueprint never raises off its menu, so nothing may change | 3b and 3c are skipped; the Slumbot match plays without it |
| 3b | Preflop, LBR | LBR `b56_14`, 20 runs of 1,000 hands (seeds 7401 to 7420), against the gate agent and against it with preflop search, the same deals (`lbr-gate-*`, `lbr-preflop-*`), paired (`compare-preflop-SEED.json`) and pooled with equal weights | LBR's win drops: z of (with minus without) at most -2.5 | 3c is skipped; no preflop search for Slumbot |
| 3c | Preflop, repeat | The same on fresh seeds 7421 to 7440 | z at most -2.5 again | No preflop search for Slumbot |
| 4 | `decision.json` | Written here | | |
| 5 | f16 (slot) | The gate agent (f32) against itself with f16 values, 4 chunks of 2,000 deals, seeds 8001 to 8004 (`match-f16-NN.json`) | Not worse: f16's z above -2.5, and its lower bound (bb/100 minus 2.5 SE) above -5 bb/100 | Reported. It decides nothing for the Slumbot match, which stays on f32 |

**The same-play rule** (checks 1, 2 and 3a). A re-solve after a cache is cleared can differ in
the last bits: the parallel flop solver adds in a different order (measured here: 1e-16 in a
chance). The play itself doesn't change. So everything that follows from the actions played
must be the same: the deals, the seed, each agent's hands and illegal actions, the plain and
all-in-equity figures and their SEs, overall and by seat (to 1e-9, for rounding), and AIVAT's
decision counts. The AIVAT figures, which sum the agents' chances, must agree to 1e-6 bb/100.
`tools/slumbot/job.py`, `same_play`.

**The same play, not bit for bit.** The preflop check Kevin approved (PR #58, from this
session's proposal) says "bit for bit". That word was written before the last-bit differences
above were measured: AIVAT sums the agents' chances, so a reproduction that plays every action
the same can still differ in AIVAT's last digits, and a bit-for-bit rule would then fail check 1
itself and stop every check. So checks 1, 2 and 3a use the same-play rule, which keeps the
intent of what Kevin approved (nothing played differently); the manager session settled this on
29 Nov 2026 and tells Kevin. It is `"no_harm_rule": "same_play"` in `checks.json` (`"exact"`
would ask for every figure equal). Each result also says whether it was bit for bit the same
(`bit_identical`), and the reader prints it.

Why preflop search is judged by LBR and not head to head (rule 1's usual test): neither the gate
agent nor the blueprint raises off the menu before the flop, so the option is never used in
their matches and the two agents play alike. LBR `b56_14` raises at 56 sizes, so it is where the
option shows. The option replaces nothing on a pass: it is used against Slumbot, and Phase 7's
later work decides whether it becomes the default.

Bonus, reported only: the gate agent's LBR runs on seeds 7401 to 7410 are Phase 7's own
`lbr-search-b56_14-1` to `-10` and should come out the same (`slumbot_gate.py` compares them).

## The Slumbot match

- **The agent:** the gate agent (`checks.json`, `agent`: leaf choice both, play average, the
  Settings::default() caps), plus the layout option if check 2 passed and preflop search if 3a
  to 3c passed. `decision.json`, `slumbot_agent`, has the exact options, and the job uses them
  as they are; `slumbot_slots` names the slots whose tables (and `prepare`) it needs, and the
  run puts those tables together from the checks run's parts (`REUSE_ARTIFACTS`), never
  building one on 8 cores. Its turn solves use the machine's 8 threads (`slumbot.threads`).
- **Off-menu sizes.** Slumbot bets sizes the blueprint doesn't have. After the flop the search
  re-solves with Slumbot's size in the tree (the re-solving Phase 7's LBR runs measured). Before
  the flop the blueprint maps the size onto its menu (pseudo-harmonic mapping), unless preflop
  search passed its checks. The agent answers every legal action; if it ever chose one Slumbot
  would refuse, the bot fixes it (a raise to the nearest bound, a check for a call) and counts
  it in `fixed_actions`. None is expected: the engine plays nlhe's rules, which are Slumbot's.
- **The draw.** The engine gives the agent's chances; the bot draws the action with a number
  fixed by the seed, the hand and the decision (`seed` 9100 for the pilot, 9101 for the match).
  The log keeps each decision's chances and draw, so a reader can check what was played.
- **The rate limit.** At most one request a second (`min_interval`), one hand at a time, one
  session. A request that fails is retried 4 times with backoff (2, 4, 8 and 16 s, honouring
  `Retry-After`), as `tools/slumbot` always does.
- **Time per hand.** Slumbot's API took 1.0 s a request in the first run (5.69 requests a hand
  with check/call, 5.68 s a hand; `docs/research/runs/slumbot/checkcall_200.jsonl`). The search
  agent folds more, so about 3.9 requests a hand. Its thinking adds about 2.4 s a hand (flop
  median 1.6 s and turn 4.9 s on 4 threads in Phase 7's bench, a little less on 8; river 0.1 s;
  about 1.5 decisions a hand after the flop). About 6.3 s a hand, so about 570 hands an hour.
- **Luck adjustment.** AIVAT needs Slumbot's strategy and its cards in every hand, and we have
  neither. Four measures can be computed (`tools/slumbot/luck.py`), each unbiased:
  - raw chips;
  - all-in equity: a hand whose betting ended all in before the river, with both hands shown,
    counts each seat's equity over the boards still to come (`search serve`'s `equity`, the
    arena's plain figure);
  - Slumbot's baseline (`baseline_winnings`): our result minus what Slumbot won playing itself
    with our cards in our seat; over both seats Slumbot against itself wins nothing, so its mean
    is our edge;
  - both: baseline plus (all-in equity minus raw).

  Every figure is seat-balanced: the mean of the big blind's and the small blind's bb/100, with
  SE 0.5 x sqrt(SE_BB^2 + SE_SB^2).
- **The pilot:** 2,000 hands first (`slumbot-pilot-*.jsonl`), never pooled with the match. It
  picks the measure with the smallest SE (`pilot.json`, `chosen`); a measure that some hand
  lacks can't be chosen.
- **The match: 40,000 hands (Kevin, 29 Nov 2026)** (`slumbot-main-*.jsonl`, 200 hands a file so
  each upload stays small), judged on the pilot's measure; the other three are reported beside
  it.
- **The pass criterion (Kevin, 29 Nov 2026): not behind Slumbot.** The match passes if z is
  above -2.5 on the pilot's measure (`slumbot.json`, `"pass_if_z_above": -2.5`). The bb/100 and
  its SE are always reported, and so is whether the agent is also ahead (z at least 2.5). Power:
  with a seat-balanced sd of 8 to 16 bb a hand (Phase 7's all-in-equity figure had 16; Slumbot's
  baseline should cut it), 40,000 hands give an SE of 4 to 8 bb/100. So the match fails only if
  the agent loses by more than about 10 to 20 bb/100, and shows it ahead only if it wins by
  about that much. Published results against Slumbot: Modicum +1.1 bb/100 (AIVAT), Supremus
  +17.6, GTO Wizard AI +19.4 (`BENCHMARKS.md`). The pilot says which sd we have, and the reader
  prints the edge the match can detect.
- **API errors.** A rejected action, a hand the server and we disagree on (`Desync`), or a reply
  we can't parse aborts that hand (`aborted` in the log, never in the figures). Three hands in a
  row aborted end the match (`end.json`). A refused token gets a new server session (up to 3
  times). A network failure after the client's retries waits 1, 2, 4, 8, then 15 minutes between
  tries; after 2 hours without a finished hand the job writes `paused.json` and exits 0, which
  powers the machine off. Start it again with `launch --force` once Slumbot answers: it goes on
  from the hands done.
- **A stop** (Spot preemption, the cap, `stop`): the hand being played is given up and noted
  (`hand_cut_off`) on the restart; the hands before it are in the bucket.
- **The token** is in `slumbot.token` on the machine's disk (owner only). It is never an
  artifact and never in a log or a progress line. No login: the hands don't count toward
  Slumbot's leaderboards, and no password goes near the machine.

## Filling the slots (before the launch)

Each slot is filled from its PR once merged, with the options it adds to `search`'s command
line (`settings()` in `engine/crates/search/src/bin/search.rs`). `search` ignores an option it
doesn't know, so check each name against the PR's code: a misspelt option would "pass" the
same-play checks and change nothing. (PR #58 refuses any other option starting with
`--preflop`, so its switch can't be misspelt.)

```json
"layout":  {"args": ["--<the layout option>", "<value>"], "prepare": null},
"preflop": {"args": ["--preflop", "on"], "prepare": null, "pass_z": -2.5,
            "leaf_tables": {"start": "flop", "deals": 16000000, "seed": 7, "lanes": 16,
                            "part_nodes": 256},
            "lbr": {"setting": "b56_14", "hands": 1000,
                    "seeds": [7401, 20], "repeat_seeds": [7421, 20]}},
"f16":     {"args": ["--<the f16 option>", "on"], "prepare": null, "deals": 2000,
            "chunks": 4, "seed": 8000, "z": -2.5, "margin_bb_per_100": 5}
```

The preflop slot is filled in `checks.json` as above, from PR #58 as merged: its `--preflop on`,
and the tables its agent refuses to load without, built as its README says.

- `args` are added to the gate agent's options. For f16 they are side B's in
  `search match --against search` (the job writes them as `--b-<name>`).
- `leaf_tables` (optional) is a leaf job with flop starts (`search::leaf_job::JobConfig`'s
  `start`, deals, seed, lanes, part_nodes): the job builds it in `tables-<slot>/`, keeps each
  part at the top as `<slot>-part-K.leafpart` (an artifact; a new machine and the Slumbot run
  get them back), and links the table beside the strategy file as `<strategy>.pfleaf`, where
  the agent looks for it.
- **The tables beside the strategy file.** Every command gets `--strategy leaf/<strategy file
  name>` (a link to the bundle's file) with the gate's tables beside it as `<name>.leaf` and
  the preflop tables as `<name>.pfleaf`, so `search` loads them as it does by itself. A slot
  that names other turn tables with `--leaf FILE` still gets the preflop tables from
  `<strategy>.pfleaf`: `--leaf` loads through the same code (`SearchAgent::with_leaf_file`),
  which refuses to load with `--preflop on` and no preflop tables.
- `prepare` (optional) is a `search` command run once before the check, for an option that needs
  a file made first (a table in the new layout, say). `{engine}`, `{strategy}`, `{tables}`,
  `{table}` (the f32 table file) and `{dir}` (the job's folder) are filled in; a file it makes is
  named in `args` the same way (`"--leaf", "{dir}/leaf/gate-f16.leaf"`). Big files go under
  `{dir}/leaf/`, which is never uploaded. Add its size to `DISK_SIZE_GB`.
- The sizes and seeds above are the pre-registered ones; the PRs may set their own if they
  judge their option differently, and then they replace these here and in `experiments.md`
  before the launch.

## The runs, step by step

On Kevin's Mac, from the repo root, after `git pull`. Nothing is built or played on the Mac.

1. **Fill the slots** (above), or leave them `null`. Commit `checks.json`.
2. **The settings:** copy both examples to `~/.config/pokerscribe/`, fill in `PROJECT`, `BUCKET`
   and `SERVICE_ACCOUNT` (Phase 7's), and read today's Spot prices into `SPOT_PRICE_PER_HOUR`.
   `TRAINER_FILES` names the strategy file, the bucket tables and Phase 7's `match-01.json`.
3. **The checks run** (about 12.3 hours with every slot filled, cap $26):

   ```
   S=$HOME/.config/pokerscribe/cloud-phase7-checks.env
   python -m tools.cloud --settings "$S" check
   python -m tools.cloud --settings "$S" launch --dry-run
   python -m tools.cloud --settings "$S" launch
   caffeinate -i python -m tools.cloud --settings "$S" recover    # second terminal
   python -m tools.cloud --settings "$S" watch --every 60
   ```

   Then download and read it:

   ```
   python -m tools.cloud --settings "$S" artifacts --download ~/phase7s/checks --only '*.json'
   python3 docs/research/runs/phase7_slumbot/slumbot_gate.py --checks ~/phase7s/checks
   ```

   If the reproduction failed, stop here and tell the manager session: the Slumbot run would
   refuse to start anyway.
4. **The Slumbot run** (about 74 hours, cap $35): the same commands with
   `S=$HOME/.config/pokerscribe/cloud-phase7-slumbot.env`. It reuses the checks run's
   `decision.json` and its preflop tables' parts (`REUSE_ARTIFACTS`). `watch` shows hands played out of 42,000 (the pilot's
   2,000, then the match's 40,000).
5. **If it stops early:**
   - `paused.json` (Slumbot unreachable for 2 hours): once the site answers again,
     `python -m tools.cloud --settings "$S" launch --force`. The hands done are kept.
   - The cap ("budget"): don't raise it on your own. Download what is there and ask Kevin; an
     unfinished match is not judged.
   - `end.json` says `refused`: three hands in a row failed, or a check is missing. Download and
     tell the manager session.
6. **The results:**

   ```
   python -m tools.cloud --settings "$S" artifacts --download ~/phase7s/slumbot --only '*.json*'
   python3 docs/research/runs/phase7_slumbot/slumbot_gate.py --checks ~/phase7s/checks --slumbot ~/phase7s/slumbot
   ```

   The reader works out every decision again from the raw files (the reports, the comparisons,
   every hand of the log), says so and exits 1 if one differs from the job's, and writes
   `summary.md` and `summary.json` in the last folder named.
7. **Clean up:** `cleanup`, then `leftovers` (only the bucket) for each settings file. The parts
   stay in the bucket for the GTO Wizard Benchmark (about $0.86 a month for 43 GB).
8. **To the manager session:** both folders, for the write-up in `experiments.md`. The hand
   logs have no token and no name; check them anyway before they go into the repo.

## Sizes and costs

Spot prices in us-central1 as read on 27 Nov 2026 (c4a-highcpu-64 $1.4459 an hour; c4a-highmem-8
about $0.28, from the same per-core and per-GB prices); read them again before the launch. Disks
are Hyperdisk Balanced at 400 MiB/s; the IP is $0.0025 an hour.

**The checks run**, c4a-highcpu-64, 160 GB disk: $1.480 an hour.

| Step | Time | Cost |
| --- | --- | --- |
| Boot, Rust build, 43 GB of parts from the bucket, the table put together | 0.5 h | $0.74 |
| 1. Reproduce (2,000 deals, 21 min in Phase 7) | 0.4 h | $0.59 |
| 2. Layout (2,000 deals, at most as long) | 0.4 h | $0.59 |
| 3. Preflop tables (1.29 times the turn build's 2.4 h, PR #58's ratio; 1.9 GB) | 3.1 h | $4.59 |
| 3a. Preflop, no harm (2,000 deals) | 0.4 h | $0.59 |
| 3b. Preflop LBR, 20 runs of 1,000 hands against each agent (against the gate agent 94 s a run in Phase 7; against the preflop search up to 3 times that, PR #58's bound) | 2.3 h | $3.40 |
| 3c. Preflop LBR repeat, the same (only after 3b passes) | 2.3 h | $3.40 |
| 5. f16, 4 chunks of 2,000 deals, search on both sides (twice the solves) | 2.9 h | $4.29 |
| **All of it** | **12.3 h** | **$18.2** |

**Cap: $26** (about 17.3 hours after the 15-minute margin). With only the preflop slot filled
(Phase 7 - 7 not ready): about 9.0 hours, $13.3. With every slot empty the run is the first two
rows: about 0.9 hours, $1.33.

**The Slumbot run**, c4a-highmem-8, 120 GB disk: about $0.31 an hour.

| Step | Time | Cost |
| --- | --- | --- |
| Boot, Rust build on 8 cores, parts, tables, loading | 0.6 h | $0.19 |
| Pilot, 2,000 hands at about 6.3 s | 3.5 h | $1.09 |
| Match, 40,000 hands | 70 h | $21.7 |
| **All of it** | **74 h** | **$23.0** |

**Cap: $35** (about 112 hours, so the pilot and the match fit at up to 9.6 s a hand on average;
Kevin sees the caps at the launch). For comparison, the sizes not chosen: 20,000 hands, about 39
hours and $12; 100,000 hands, about 179 hours (7.5 days) and $56. Memory: the table (22.2 GB), the blueprint and a solve at a time,
about 30 GB of the machine's 64, and about 36 GB with the preflop search's tables and cache
(c4a-standard-8, 32 GB, is too tight). The preflop search's solves (0.05 to 1.24 s on 4 threads
in PR #58, each line cached) add little to the 6.3 s a hand, which the cap covers up to 9.6 s.

**Asking Eric Jackson is Kevin's step.** Slumbot publishes no rate limits, and its site says to
be polite and to ask before a large run (`BENCHMARKS.md`, "Access, terms and rate limits").
42,000 hands at one request a second is about 160,000 requests over three days. No session
contacts anyone; Kevin decides whether to write first.

## How it was tested here

No real Slumbot request, no engine on a real blueprint for the job, no cloud machine.

- `tools/slumbot/tests/test_job.py`: the whole job against a fake `search` binary
  (`fake_engine.py`: the leaf job, match, LBR, compare and serve, with numbers drawn from the
  seed and the options) and a fake Slumbot (`fake_slumbot.py`, which deals, plays check/call with
  off-menu raises, and scores hands with an evaluator checked against treys). It covers every
  check passing, a failed reproduction, a preflop option that changes play, empty slots, parts
  missing or not matching, the preflop tables (refused by the fake engine without them, built
  once with their parts kept, put back from the parts on a new disk, put together by the
  Slumbot run and never built there), the exact rule
  against the same-play rule, SIGTERM in a check and in a hand (exit 75, then the restart),
  the pilot and match with their files, the token kept out of every artifact, an outage that
  waits then pauses and goes on, and three aborted hands in a row.
- `engine/crates/search`: `search serve` against the agent itself (the same chances as
  `action_probs`, the errors, the all-in equity), and the nightly cloud test runs `serve`,
  `--leaf` (also with `--preflop on`: refused without the preflop tables, played with them)
  and `match --against search` with side B's options through the binary.
- `tools/cloud/tests`: `REUSE_ARTIFACTS` (restored, never uploaded, logged when missing), the
  Python trainer's settings checks, its bundle, and the startup script that makes the built
  binary its engine.
