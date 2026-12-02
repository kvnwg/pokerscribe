# Phase 7: the Slumbot match and the bundled checks, ready to fill in and launch

Phase 7's gate has three conditions (`docs/research/README.md`, the roadmap): the search agent
beats the blueprint by 2.5 SE, a luck-adjusted Slumbot match, and the GTO Wizard Benchmark. The
first passed on 29 Nov 2026 (`experiments.md`, "Phase 7: the gate run at 200 big blinds"). This
folder is the plan and the runbook for the second, with three checks of new code that the same
setup can judge:

- **Phase 7 - 6**: preflop search of off-menu raises (an option, off by default).
- **Phase 7 - 7** (PR #60, open): the leaf tables' new layout (a cell's lanes side by side; in
  the binary, not an option; the same results bit for bit by its tests) and f16 leaf values (an
  option, off by default). Its cloud check has two parts, pre-registered in its experiments.md
  entry ("Phase 7: the leaf tables' layout and f16"): Part A replays the gate run's bench, pilot
  and first chunk; Part B is f16 against f32 on Kevin's no-worse bar.

Their places in the job are **slots**: each is left empty (`null`) in `checks.json` and is
filled from its PR once merged, before the launch ("Filling the slots"). A slot left empty is
skipped. Phase 7 - 6 (PR #58) merged while this was written (29 Nov 2026), so its slot is
filled in `checks.json`: its option, the preflop leaf tables it needs, and the checks it
pre-registers in `docs/research/runs/phase7_preflop/README.md`, which are the ones here.
PR #60's two parts are wired in as the `layout` slot (Part A) and the `f16` slot (Part B), by
its rules. #60 merged on 29 Nov 2026, so both are filled in `checks.json` with the values in
`pr60_slots.json`, Part B's own seeds moved out of Phase 8's ranges before any run (below). A
build without #60 can't pass them (below).

The plan is pre-registered in `docs/research/experiments.md`, "Phase 7: the Slumbot match and
the bundled checks, the plan (29 Nov 2026)", and is binding as written there. Kevin decided the
Slumbot match's bar and size and the preflop checks on 29 Nov 2026; they are marked
**(Kevin, 29 Nov 2026)** below and written into the files, as are the caps he approved the
same day: $26 for the checks run and $35 for the Slumbot run. Left for him: asking Eric
Jackson (his step). `LAUNCH.md` here is the launch brief for a Claude Code session on his
Mac. Nothing has been run, launched or rented. No request to Slumbot has
been made for this plan. Rule 4: Slumbot's API is offered for testing bots (`tools/slumbot/README.md`,
"Terms and permission"), and everything else is against our own agents.

| File | What it is |
| --- | --- |
| `checks.json` | The checks run's `--config`: the leaf table, the gate agent, the reproduction, and the three slots |
| `pr60_slots.json` | PR #60's two slots, `layout` (Part A) and `f16` (Part B), as copied into `checks.json` when #60 merged; a test keeps the two the same |
| `slumbot.json` | The Slumbot run's `--config`: the pilot, the match, the rate limit and the outage rule |
| `cloud-checks.env.example`, `cloud-slumbot.env.example` | The `tools/cloud` settings of the two runs, without a project or bucket |
| `LAUNCH.md` | The two launch briefs for a Claude Code session on Kevin's Mac, one run at a time |
| `slumbot_gate.py` | Reads both runs' downloaded results, works every decision out again from the raw files, and writes `summary.md` and `summary.json` |

## Three runs, one plan

The leaf tables are 22.2 GB in memory (40.3 GB peak in Phase 7's run), so none of the runs fits
Kevin's Mac. The first two reuse the 34 leaf table parts Phase 7 left in the bucket
(`runs/hu-phase7-512m/artifacts/`, 43 GB): `tools/cloud` puts them on the new disk before the
job starts (`REUSE_ARTIFACTS`), and the job only puts the table file together from them (about
5 minutes). It never builds one of them: if a part is missing or doesn't match, the job ends.
The one table built is new: the preflop search's (PR #58), 1.9 GB, in the checks run.

1. **The checks** on c4a-highcpu-64 (64 cores, as Phase 7): about 9.0 hours ($13) with the
   preflop slot alone, and 14.7 to 29.3 hours ($22 to $43) with PR #60's two as well (the f16
   match's size comes from its pilot). They need the cores (a 2,000-deal chunk is 21 minutes on
   64 cores, the preflop tables about 3.1 hours) and write `decision.json`, which says what the
   Slumbot run plays, before the f16 check, which decides nothing for it.
2. **The Slumbot match** on c4a-highmem-8 (8 cores, 64 GB): about 74 hours, about $23. Slumbot
   takes one request a second, so the match waits on the API, not the cores: a 64-core machine
   would cost about $110 for the same hands and finish no sooner. The search agent's turn
   solves use the 8 cores.
3. **The GTO Wizard Benchmark**, later and on its own: a short run of the agent the checks
   chose, once Kevin has an API key ("The GTO Wizard Benchmark", below; `../phase7_gtowizard/`).

One job (`tools/slumbot/job.py`) runs the first two, with the stage named in its config. It is a Python
trainer for `tools/cloud` (`TRAINER_PYTHON_MODULE=tools.slumbot.job`): the machine builds the
`search` binary as usual and the job runs it as its engine (`search match`, `search bench`,
`search lbr`, `search compare`, and `search serve` for Slumbot). The Slumbot run starts only once the checks
run is done and its `decision.json` says the reproduction passed.

## The checks, in order

Each check is a file in the job's folder and is found again after a restart, so nothing done is
played again. They are ordered so that a failure stops what depends on it and the checks that
decide the Slumbot match come before the one that doesn't.

| # | Check | What is played | Passes when | If it fails |
| --- | --- | --- | --- | --- |
| 0 | Inputs | Nothing is played: the files the checks read are looked for (Phase 7's `match-01.json`, and with PR #60's slots its `bench.json` and `pilot.json`, from `TRAINER_FILES`). Phase 7's LBR deals against the gate agent (`lbr-search-SETTING-K.deals`, from `REUSE_ARTIFACTS`) are looked for too, and the log says which are missing: check 5 then plays LBR against L itself | All there | The job ends at once (`end.json`, refused), before the hours of play |
| 1 | Reproduce | The gate agent against the blueprint, Phase 7's first gate chunk: 2,000 deals, seed 7601 (`match-reproduce.json`) | The same play as Phase 7's `match-01.json` (the rule below) | The job ends. No other check, and no Slumbot match |
| 2 | Layout, PR #60's Part A (slot) | The gate agent's bench (200 hands, seed 7581, 4 threads: `bench.json`) and Phase 7's pilot (2,000 deals, seed 7501: `match-pilot.json`), played again on a build with the new layout. With check 1, they are the three steps of Phase 7's run that Part A replays | Each the same play as Phase 7's file (`bench.json`, `pilot.json`, `match-01.json`; the rule below). This is PR #60's `layout_check.py` reading as amended (exit 3, the same play). Reported, not judged: whether each is the same to the last digit (its exit 0), the decision times per street beside Phase 7's, the matches' hands a second, the peak memory (`check-layout.json`) | The job ends as for check 1: this build doesn't play as the gate agent did. No other check, and no Slumbot match |
| 3 | Preflop tables (slot) | The preflop search's leaf tables built from it512M as PR #58 sets them: flop starts, 16M deals, seed 7, 16 lanes (`<strategy>.pfleaf`, 1.9 GB, about 3.1 hours); each part kept as an artifact (`preflop-part-K.leafpart`) | Built | The run stops with an error (a build that fails is a bug) |
| 3a | Preflop, no harm (slot) | The same chunk with preflop search on (`match-preflop.json`) | The same play as check 1: the blueprint never raises off its menu, so nothing may change | 3b and 3c are skipped; the Slumbot match plays without it |
| 3b | Preflop, LBR | LBR `b56_14`, 20 runs of 1,000 hands (seeds 7401 to 7420), against the gate agent and against it with preflop search, the same deals (`lbr-gate-*`, `lbr-preflop-*`), paired (`compare-preflop-SEED.json`) and pooled with equal weights | LBR's win drops: z of (with minus without) at most -2.5 | 3c is skipped; no preflop search for Slumbot |
| 3c | Preflop, repeat | The same on fresh seeds 7421 to 7440 | z at most -2.5 again | No preflop search for Slumbot |
| 4 | `decision.json` | Written here | | |
| 5 | f16, PR #60's Part B (slot) | H, the gate agent with f16 values (`--leaf-values f16`, side B), against L, the gate agent in f32 (side A), on duplicate deals with shared randomness (`--shared-randomness 1`). In order: H's bench (seed 7581, `bench-f16.json`); a pilot of 2,000 deals (seed 6801), whose sd a deal gives N = (3.34 x sd / 2.0)^2 deals, rounded up to a multiple of 2,000, from 4,000 to 30,000; the match, chunk k on seed 6810 + k (`match-f16-NN.json`); if it passes, the repeat, chunk k on 6850 + k (`match-f16-repeat-NN.json`); LBR `fcpa14` and `b56_14` against H, 10 runs of 1,000 hands each on Phase 7's LBR seeds (7301 to 7310, 7401 to 7410), paired with Phase 7's LBR against the gate agent (`compare-f16-SETTING-K.json`), or, for a run whose file is missing or was not played on the same deals (`search compare` refuses it), with LBR against L played here on the same seed (PR #60's fallback: `lbr-gate-SETTING-SEED`, `compare-f16-fresh-SETTING-K.json`, and the reason in `f16-fallback.json` and the report); one chunk of H against the blueprint (seed 6891), for H's memory alone | Kevin's no-worse bar (29 Nov 2026): H's bb/100 minus 2.5 SE above -2.0 in the match and again in the repeat (read on AIVAT, or the plain figure when a decision is unexplained), and LBR winning more against H at z +2.5 or more on neither setting (`check-f16.json`) | Reported. It decides nothing for the Slumbot match, which stays on f32 |
| 6 | No-worse checks (`no_worse`, one a name) | Check 5's design for other options, for a change that only saves time or memory (Kevin's bar, CLAUDE.md, 29 Nov 2026): H is the gate agent with the check's `args`. Its files are named after it (`bench-NAME.json`, `match-NAME-pilot.json`, `match-NAME-NN.json`, `match-NAME-repeat-NN.json`, `lbr-NAME-*`, `compare-NAME-*`, `match-NAME-blueprint.json`, `check-NAME.json`), so a name is a lower-case letter, then lower-case letters, digits or `_`, and not one of another step's files (`f16`, `preflop`, `pilot`, ...: the job refuses it before anything is played). H's bench must show what the options ask for (`bench.expect`), and its times are put beside `bench.json`'s when check 2 played it | As check 5 (`check-NAME.json`) | Reported. It decides nothing for the Slumbot match |

**The same-play rule** (checks 1, 2 and 3a). A re-solve after a cache is cleared can differ in
the last bits (seen once here: 1e-16 in a chance, below; PR #60's session could not make it
happen again, so its cause is not known). The play itself doesn't change. So everything that follows from the actions played
must be the same: every field of the report but the times (the deals, the seed, each agent's
hands and illegal actions, the plain and all-in-equity figures and their SEs, overall and by
seat, a bench's counts and means, to 1e-9 for rounding; whole numbers, names and switches
exactly). The figures that sum the agents' chances may move in their last bits: AIVAT's must
agree to 1e-6 bb/100, a solve's mean exploitability (in a bench) to 1e-6 of itself. A bench's
three fields that PR #60 added (`leaf_values`, `leaf_value_bytes`, `peak_resident_bytes`) are
left out when Phase 7's file lacks them, as in PR #60's `layout_check.py`, and so are the two
that A3 of IDEAS.md added (`method`, the turn and river solves' update rule, since #102, and
`precision`, their storage).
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

**Part A by the same play (settled, 29 Nov 2026).** PR #60 first pre-registered Part A as
"every figure but the times the same to the last digit". Before any run, it amended that to
this rule (commit 328cebd on its branch): its `layout_check.py` now exits 0 when every figure
is bit-identical, 3 when the play is the same (floats within 1e-9 of their size, AIVAT within
1e-6 bb/100, counts, strings and switches equal) and 1 when it differs. So the job and the
standalone check give the same verdict, and the job records the last-digit reading beside it
(`bit_identical`, file by file and overall), which the reader prints. Why the rule allows the
last bits: in `engine/crates/search/tests/agent.rs`, a first solve here once gave a chance of
0.9088006156072111 where every later solve gives ...113. PR #60's session re-solved it 10
times out of 10 bit for bit, with `flop_parallel` on and off, so the cause is not known (other
tests running at once in the same binary, or the machine). If the checks run shows the last
digits moving, that is a finding to report, not a failure.

Why preflop search is judged by LBR and not head to head (rule 1's usual test): neither the gate
agent nor the blueprint raises off the menu before the flop, so the option is never used in
their matches and the two agents play alike. LBR `b56_14` raises at 56 sizes, so it is where the
option shows. The option replaces nothing on a pass: it is used against Slumbot, and Phase 7's
later work decides whether it becomes the default.

Bonus, reported only: the gate agent's LBR runs on seeds 7401 to 7410 are Phase 7's own
`lbr-search-b56_14-1` to `-10` and should come out the same (`slumbot_gate.py` compares them).

## The Slumbot match

- **The agent:** the gate agent (`checks.json`, `agent`: leaf choice both, play average, the
  Settings::default() caps), plus preflop search if 3a to 3c passed. The new layout is not an
  option: a build with PR #60 has it, and check 2 says it plays as the gate agent did. `decision.json`, `slumbot_agent`, has the exact options, and the job uses them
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

Each slot is filled from its PR once merged. `search` ignores an option it doesn't know, so a
slot must not be able to pass on a build that lacks its PR: a misspelt option would "pass" the
same-play checks and change nothing.

- **`preflop`** (PR #58, merged): filled in `checks.json`. Its `--preflop on` can't be
  misspelt (PR #58 refuses any other option starting with `--preflop`), and its agent refuses
  to load without the preflop tables.
- **`layout` and `f16`** (PR #60, merged): filled in `checks.json` from `pr60_slots.json`. A
  test (`tools/slumbot/tests/test_job.py`) checks that `pr60_slots.json` holds PR #60's
  pre-registered values, as amended, and that `checks.json`'s two slots are the same.
  **Amended before any run (29 Nov 2026, the manager session):** Part B's own seeds move out
  of Phase 8's ranges (8001 on, 8101 on, 8201 on): the pilot 8001 to 6801, the match's chunk k
  8010 + k to 6810 + k, the repeat's 8100 + k to 6850 + k, the chunk against the blueprint 8201
  to 6891. No plan, config or code in the repo uses a 68xx seed. H's bench (7581) and the LBR
  seeds stay the gate run's on purpose. The note is in #60's `experiments.md` entry too. Neither can pass on a build without #60: the layout check stops
  the job if the bench doesn't say `leaf_values` `f32` (a bench from before #60 has no such
  field), and the f16 check records an error and passes nothing if H's bench doesn't say `f16`
  or the pilot wasn't played with shared randomness.

```json
"preflop": {"args": ["--preflop", "on"], "prepare": null, "pass_z": -2.5,
            "leaf_tables": {"start": "flop", "deals": 16000000, "seed": 7, "lanes": 16,
                            "part_nodes": 256},
            "lbr": {"setting": "b56_14", "hands": 1000,
                    "seeds": [7401, 20], "repeat_seeds": [7421, 20]}},
"layout":  {"bench": {"hands": 200, "seed": 7581, "threads": 4,
                      "reference": "/opt/pscloud/bundle/files/bench.json"},
            "pilot": {"deals": 2000, "seed": 7501,
                      "reference": "/opt/pscloud/bundle/files/pilot.json"}},
"f16":     {"args": ["--leaf-values", "f16"],
            "bench": {"hands": 200, "seed": 7581, "threads": 4},
            "pilot": {"deals": 2000, "seed": 6801},
            "size": {"z": 3.34, "step": 2000, "min": 4000, "max": 30000},
            "seed": 6810, "repeat_seed": 6850, "margin_bb_per_100": 2.0,
            "lbr": {"hands": 1000, "chunks": 10, "z": 2.5,
                    "settings": {"fcpa14": 7300, "b56_14": 7400}},
            "blueprint": {"deals": 2000, "seed": 6891}}
```

- `args` are added to the gate agent's options. For f16 they are H's: side B's in
  `search match --against search` (the job writes them as `--b-<name>`), and the agent's own in
  H's bench, LBR and chunk against the blueprint.
- `layout`: the gate run's bench and pilot, with the files they must match (`TRAINER_FILES`
  puts Phase 7's `bench.json` and `pilot.json` there). The chunk is check 1's.
- `f16`: `size` is N's rule (`z` is 2.5 + 0.84, an 80% chance to pass if f16 changes nothing,
  over `margin_bb_per_100`, Kevin's 2.0); chunk k of the match is on `seed` + k and of the
  repeat on `repeat_seed` + k; LBR run k of a setting is on its seed + k, paired with Phase 7's
  `lbr-search-SETTING-K.deals`; H fails LBR at z of `lbr.z` or more.
- `leaf_tables` (optional) is a leaf job with flop starts (`search::leaf_job::JobConfig`'s
  `start`, deals, seed, lanes, part_nodes): the job builds it in `tables-<slot>/`, keeps each
  part at the top as `<slot>-part-K.leafpart` (an artifact; a new machine and the Slumbot run
  get them back), and links the table beside the strategy file as `<strategy>.pfleaf`, where
  the agent looks for it.
- **The tables beside the strategy file.** Every command gets `--strategy leaf/<strategy file
  name>` (a link to the bundle's file) with the gate's tables beside it as `<name>.leaf` and
  the preflop tables as `<name>.pfleaf`, so `search` loads them as it does by itself. f16 needs
  no file of its own: the tables are rounded to f16 as they load. A slot that names other turn
  tables with `--leaf FILE` still gets the preflop tables from `<strategy>.pfleaf`: `--leaf`
  loads through the same code (`SearchAgent::with_leaf_file`), which refuses to load with
  `--preflop on` and no preflop tables.
- `prepare` (optional) is a `search` command run once before the check, for an option that needs
  a file made first. `{engine}`, `{strategy}`, `{tables}`, `{table}` (the f32 table file) and
  `{dir}` (the job's folder) are filled in; a file it makes is named in `args` the same way.
  Big files go under `{dir}/leaf/`, which is never uploaded. Add its size to `DISK_SIZE_GB`.
- **`no_worse`** (optional): `{"NAME": slot, ...}`, each slot as `f16`'s, with
  `bench.expect`: the fields H's bench must show and their values (a dict's keys only those
  given: `{"method": {"family": "dcfr+"}}`). `search` ignores an option it doesn't know, so
  without `expect` a check could "pass" on a build that lacks the option. A check whose bench
  doesn't show it records an error, passes nothing and stops after the bench. A3's check
  (DCFR+ and f32 storage) is pre-registered in `runs/a3_solver/no_worse_slot.json`, its own
  seeds in a 69xx block. Not run: at 200bb its size runs to the 30,000-deal cap with little
  chance to pass (`experiments.md`, A3); running it is Kevin's call.
- The sizes and seeds above are the pre-registered ones. If a PR changes how its option is
  judged, its values replace these here, in `pr60_slots.json` and in `experiments.md` before
  the launch.

## The runs, step by step

On Kevin's Mac, from the repo root, after `git pull`. Nothing is built or played on the Mac.
`LAUNCH.md` turns these steps into two briefs, one for each run, with the checks before each
launch; where the two differ, the brief wins.

1. **The slots** are filled in `checks.json` (above), and main is pulled with nothing changed.
2. **The settings:** copy both examples to `~/.config/pokerscribe/`, fill in `PROJECT`, `BUCKET`
   and `SERVICE_ACCOUNT` (Phase 7's), and read today's Spot prices into `SPOT_PRICE_PER_HOUR`.
   `TRAINER_FILES` names the strategy file, the bucket tables and Phase 7's `match-01.json`,
   `bench.json` and `pilot.json`; `REUSE_ARTIFACTS` names Phase 7's leaf table parts and its
   LBR deals. `BUDGET_USD` is Kevin's: 26 and 35 (29 Nov 2026), as the examples have it.
3. **The checks run** (about 9.0 hours with the preflop slot alone; 14.7 to 29.3 hours with PR
   #60's slots too):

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

   If the reproduction or the layout check failed, stop here and tell the manager session: the
   Slumbot run would refuse to start anyway. The reader takes Phase 7's own files (the
   reproduction's `match-01.json`, the layout check's `bench.json` and `pilot.json`) from
   `docs/research/runs/phase7/results/` in the repo.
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
   stay in the bucket for the GTO Wizard Benchmark (about $0.86 a month for 43 GB), and the
   preflop tables' parts in the checks run's artifacts (1.9 GB).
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
| 2. Layout, Part A: the bench (778 s in Phase 7, about 20% less expected) and the pilot (2,000 deals, 19 min in Phase 7), each with the table's load | 0.6 h | $0.89 |
| 3. Preflop tables (1.29 times the turn build's 2.4 h, PR #58's ratio; 1.9 GB) | 3.1 h | $4.59 |
| 3a. Preflop, no harm (2,000 deals) | 0.4 h | $0.59 |
| 3b. Preflop LBR, 20 runs of 1,000 hands against each agent (against the gate agent 100 s a run in Phase 7; against the preflop search up to 3 times that, PR #58's bound) | 2.3 h | $3.40 |
| 3c. Preflop LBR repeat, the same (only after 3b passes) | 2.3 h | $3.40 |
| 5. f16, Part B, the fixed part: H's bench 0.25 h, the pilot 0.56 h, LBR against H 1.75 h (Phase 7's against the gate agent took 1.31 h; here each of the 20 runs also loads the f16 tables, about 80 s), H against the blueprint 0.35 h | 2.9 h | $4.29 |
| 5. f16, the match: 0.56 h each 2,000 deals (two searchers, about 0.95 s a deal by PR #60's estimate, and both tables' loads), N from 4,000 to 30,000, and as much again for the repeat after a pass | 1.1 to 16.8 h | $1.66 to $24.9 |
| 5. f16, the fallback, only for LBR runs whose Phase 7 deals are missing or not the same deals: LBR against L, up to 20 runs (Phase 7's took 1.31 h; the `b56_14` runs on 7401 to 7410 are check 3b's when it ran) | up to 1.3 h | up to $1.94 |
| **Without PR #60's slots** (the boot, 1 and 3 to 3c) | **9.0 h** | **$13.3** |
| **With them, N = 4,000, with the repeat** | **14.7 h** | **$21.8** |
| **With them, N = 8,000, with the repeat** | **17.0 h** | **$25.2** |
| **With them, N = 30,000, with the repeat** | **29.3 h** | **$43.4** |

N comes from the f16 pilot's sd a deal. At 20bb (PR #60's match, shared randomness) it was 21 on
AIVAT, which gives the floor of 4,000; N reaches its cap of 30,000 from an sd of 104.

**The cap: $26 (Kevin, 29 Nov 2026).** It buys 17.3 hours after the 15-minute margin (the
machine's `--max-run-duration` is 63,236 s, 17 h 33 min, at $1.4802 an hour). That holds
everything up to `decision.json`, all the Slumbot run needs (about 9.6 hours, $14.2), and
PR #60's Part A. Part B fits in full if its pilot gives N of at most 8,000 deals (17.0 hours,
$25.2), which is an sd of at most about 53 a deal on AIVAT (21 at 20bb in PR #60's own match);
if its main match fails, the repeat isn't played and N up to 16,000 fits. A larger N runs out
in Part B's match or repeat, before its LBR: Part B is then not judged (the reader says it is
not finished), and nothing before it is lost. So does the whole LBR fallback on top of N =
8,000 (1.3 hours more). Going on from the chunks done needs a raised cap, which is Kevin's
call; $50 would cover N = 30,000 with the repeat (29.3 hours, $43.4), and $46 that with the
whole fallback. Memory: the f16 match holds both tables (f32
and f16, 33.3 GB), about 52 GB at its peak, inside the 70 GB `TRAINER_MEMORY_GB` of 128.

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

## The GTO Wizard Benchmark: a separate short run, later

Phase 7's gate's third condition. The agent plays GTO Wizard AI through its Benchmark API
(`tools/gtowizard`), in the game Slumbot plays (200 big blinds, blinds 50 and 100), and GTO
Wizard scores it with its own AIVAT (it has GTO Wizard AI's strategy): bb/100 and an SE.

- **The final exam.** It plays the agent the checks chose (`decision.json`, `slumbot_agent`)
  and nothing else. It runs only once the paired checks have chosen that agent; its score never
  chooses between versions, options or settings; and its hands are never training data, nor
  observations for the agent (`tools/gtowizard/README.md`, "THE TERMS"). Its log lines carry
  `"use": "benchmark_only"`, and its run folder is never reused by another run.
- **A separate run, not the job's last step**, for four reasons:
  1. It needs an API key, which Kevin doesn't have yet. The checks and the Slumbot match don't
     wait for it.
  2. The caps (10,000 hands a day, 25,000 a week, 50,000 a month, by UTC) make any real size
     take more than a day, and the first run must be tiny: every hand is public under a
     permanent bot name, and there are no practice hands.
  3. The key is ours alone ("No sharing, no public repository, no client-side code"). It would
     reach the machine through Google Secret Manager, never through the repo, the bundle, a
     settings file, a log or a chat. `tools/cloud` can't do that yet (the follow-up below).
  4. It stays fenced off from every run that trains or tunes anything: its own run folder, its
     own stage.

  It comes after the checks run and needs nothing from the Slumbot match, so the two can run in
  the same days.
- **Kevin's steps first.** Ask for the key (`tools/gtowizard/README.md`, "Getting access"; the
  bot name is public and permanent). Then, on his Mac, the harness's first real run with
  `--bot checkcall`, which needs no agent and fits the Mac ("The first real run": `limits`, 2
  hands, `stats`, the log read, `limits` again, then 20 hands). If the log shows the small
  blind acting first after the flop, stop and tell the manager session: that is a different
  game from the one the blueprint plays.
- **The size (proposed; Kevin decides):** 20,000 hands, an SE of about 1.8 bb/100 (2 at 16,000
  hands on the leaderboard, `BENCHMARKS.md`), two UTC days of the daily cap. 10,000 hands (one
  day) give about 2.5; a month's 50,000, about 1.1, over three weeks of weekly caps.
- **The bar is Kevin's.** The run reports the AIVAT bb/100, its SE and the 95% interval the
  leaderboard ranks by, and nothing is decided by it here.
- **Time and cost**, on c4a-highmem-8 as the Slumbot run (the agent needs about 30 GB, which
  doesn't fit the Mac even in f16): about 6.3 s a hand, as against Slumbot (at least 0.5 s
  between requests and about 4 requests a hand, and the agent's 2.4 s), so 10,000 hands in about
  17.5 hours, inside a UTC day if started at midnight UTC.

  | Size | Time | Cost |
  | --- | --- | --- |
  | 10,000 hands | 18 h | $5.6 |
  | 20,000 hands, with up to 6.5 h waiting for the day's reset | about 42 h | about $13 |

  Cap, proposed: $20 for 20,000 hands.
- **The code stage is built (30 Nov 2026):** `../phase7_gtowizard/` (the runbook and the
  launch brief) and `tools/gtowizard/job.py`. What was planned: a `gtowizard` stage, with
  `search serve` running `decision.json`'s agent behind `SearchBot` (which fits
  `tools.slumbot.bots.Bot`, the interface `tools/gtowizard` plays), `tools.gtowizard.session`
  for the hands, its ledger and lock on the machine's disk, a stop at the day's cap that powers
  the machine off (as `paused.json` does), and the key from Secret Manager into an owner-only
  file at boot (a new `tools/cloud` setting), never an artifact. Tested against
  `tools/gtowizard`'s mock server, as the Slumbot stage is against the fake Slumbot. Built as
  planned, except that the day's cap is waited out on the machine (at this pace its reset is
  at most about 6.5 hours away, cheaper than a new machine) and a later cap powers it off.

## All the runs

| Run | When | Time | Cost | Cap |
| --- | --- | --- | --- | --- |
| Checks, with PR #60's slots | First | 14.7 to 29.3 h | $21.8 to $43.4 | $26 (Kevin, 29 Nov 2026): Part B in full up to N = 8,000 |
| Slumbot match, 40,000 hands (Kevin) | After the checks | 74 h | $23.0 | $35 (Kevin, 29 Nov 2026) |
| GTO Wizard Benchmark, 20,000 hands | After the checks, once the key exists | about 42 h | about $13 | $20, proposed |
| **In all** | | | **$58 to $62 within the caps** | **$81** |

## How it was tested here

No real Slumbot request, no engine on a real blueprint for the job, no cloud machine.

- `tools/slumbot/tests/test_job.py`: the whole job against a fake `search` binary
  (`fake_engine.py`: the leaf job, match, LBR, compare and serve, with numbers drawn from the
  seed and the options) and a fake Slumbot (`fake_slumbot.py`, which deals, plays check/call with
  off-menu raises, and scores hands with an evaluator checked against treys). The fake engine
  also plays the bench, PR #60's f16 values on side B and shared randomness, and a build without
  PR #60. It covers every check passing, a failed reproduction, a missing input, PR #60's Part A
  (passing by the same play and not to the last digit, a bench that plays differently, which
  ends the checks, and a build without #60, which is refused) and Part B (the size from the
  pilot, its floor and its cap, a pass, a match that loses too much, LBR that wins more against
  H, the repeat played only after a pass, an error on a build without #60, and PR #60's LBR
  fallback when Phase 7's deals are missing or on other deals, with its reason kept over a
  resume and read by the reader), the slot values
  in `pr60_slots.json` against PR #60's pre-registration, a preflop option that changes play,
  empty slots, parts missing or not matching, the preflop tables (refused by the fake engine
  without them, built once with their parts kept, put back from the parts on a new disk, put
  together by the Slumbot run and never built there), the exact rule against the same-play
  rule, SIGTERM in a check and in a hand (exit 75, then the restart), the pilot and match with
  their files, the token kept out of every artifact, an outage that waits then pauses and goes
  on, three aborted hands in a row, and the reader, which works every decision out again
  (Parts A and B included) and flags one the rules don't give.
- `engine/crates/search`: `search serve` against the agent itself (the same chances as
  `action_probs`, the errors, the all-in equity), and the nightly cloud test runs `serve`,
  `--leaf` (also with `--preflop on`: refused without the preflop tables, played with them)
  and `match --against search` with side B's options through the binary.
- `tools/cloud/tests`: `REUSE_ARTIFACTS` (restored, never uploaded, logged when missing), the
  Python trainer's settings checks, its bundle, and the startup script that makes the built
  binary its engine.
