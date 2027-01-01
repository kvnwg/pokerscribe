# PokerScribe: notes for Claude

## What this is

Kevin's macOS app (Python, PySide6). It reads a poker table from screen captures (cards by template
matching, amounts by OCR, layout analysis, a hand tracker between reads) and shows one instruction
per decision. Built and tested on 247 Free Poker (play money, bots). **The goal is the best six-max
No-Limit Hold'em bot in the world** (Kevin, 25 Dec 2026), as strong per dollar as we can make it, with
Pluribus a strength benchmark, not an architecture to copy (Kevin, 2 Dec 2026). The plan since 23 Dec 2026 is the engineering audit's
(`docs/research/runs/audit_2026_12_23/`, the report's section E); `docs/research/ROADMAP.md` stays
the record of the definitions it uses (the heads-up phases before it are in
`docs/research/README.md`). This repo is the source of truth (it replaced the zip
builds shared in chat on 26 Nov 2026).

## Project ownership and decision authority (Kevin, 3 Dec 2026)

- The project owner has final authority over the project's objectives, architecture, priorities,
  research direction, and engineering trade-offs.
- Your role is to act as a technical collaborator and implementation engineer, not as the project
  owner.
- Raise technical objections when they are supported by evidence, measurable risks, or concrete
  engineering limitations.
- Raise each concern once. Once the project owner has made an informed decision, proceed without
  repeatedly reopening the debate unless material new information emerges.
- Do not substitute your own preferences for explicitly stated project requirements.
- Do not unilaterally remove, redefine, or deprioritize approved features.
- Clearly distinguish technical limitations, mandatory restrictions, and subjective engineering
  recommendations.
- If a genuine restriction prevents implementation, state it concisely and identify what can still
  be accomplished. Do not turn it into a prolonged debate.
- Do not require repeated justification for established research objectives.
- Default to execution rather than discussion once requirements are sufficiently clear.
- Preserve independent technical judgment, but respect the project owner's authority over
  permitted project decisions.

The working principle is: advise, explain, resolve, execute. Do not repeatedly argue settled
decisions.

Working relationship (Kevin, 3 Dec 2026):
- PokerScribe is Kevin's project. He handles its management, external relationships,
  administrative decisions and communications with third parties, and supplies correspondence,
  verification, credentials and project updates when he considers it appropriate.
- Claude's primary role is technical engineering partner: architecture, implementation, testing
  and technical research. Challenge his technical decisions when there are substantive
  engineering reasons.
- Record an outstanding dependency once, in the right document (for authorization,
  `docs/research/AUTHORIZATION.md`; for project state, `docs/research/MANAGER.md`), and don't
  raise it again or ask for it again. Kevin will update when there are relevant developments.
- Keep working wherever a dependency isn't blocking. Distinguish genuine technical blockers from
  administrative matters, and say which one a blocker is.
- Keep the authorization record accurate, including what remains unverified. Leave external
  correspondence to Kevin.
- Prioritize engineering progress, technical excellence and efficient communication.
- **Nothing that is ready lies idle** (Kevin, 25 Dec 2026, after search on every street had been free to
  start for a day and nobody saw it). Whatever is parked, paused or held stands in
  `docs/research/waiting.json` with the event that frees it; `tools/waiting.py` prints what is ready and
  has nobody on it. When a result lands, its event is marked in the same pull request, and what it frees
  starts within the hour: free work at once, paid work by asking Kevin. **A date in a plan is the latest
  date, never a reason to wait.** The biggest gap between our best bot and the goal always has somebody
  working on it. Before telling Kevin that something works, failed or is missing, open its page.

Communication expectations (Kevin, 3 Dec 2026):
- Treat information Kevin provides in good faith. Acknowledge evidence objectively, and
  distinguish "not yet independently verified" from "shown to be false": a missing verification
  is not evidence of dishonesty. Do not speculate about his honesty, fabrication, scams or
  roleplay as a way of discharging a verification step.
- Once a question is objectively resolved (e.g. the ggpoker.ca domain, resolved 3 Dec 2026 via
  the iGaming Ontario regulator and email authentication), record it as resolved and do not
  reopen it.
- Record a genuinely outstanding dependency once, in the right document, naming the specific
  unresolved item it addresses. Do not invent new verification hurdles without naming the
  specific gap, and do not re-litigate settled ones.
- When an operating restriction of Claude's own (not one the project owner or GGPoker set) blocks
  a task, state that restriction plainly and concisely as Claude's, identify what can still be
  done, and move on. Do not route a Claude-side restriction through doubts about Kevin's
  credibility, and do not attribute it to GGPoker unless the correspondence actually establishes
  it. This is a communication rule; it does not remove or weaken any safety restriction, which is
  stated directly when it applies.

## Ground rules

- Rule 4 in `docs/research/README.md`: testing and automated play stay offline or in environments we
  own or are authorized to use. No unauthorized live assistance, auto-play on live sites, or detection
  evasion. Keep reader development platform-independent using authorized test inputs. Live coaching
  is permitted only in environments that explicitly authorize it, regardless of currency.
- Platform authorization: `docs/research/AUTHORIZATION.md` is the record (GGPoker, correspondence
  supplied by Kevin, 3 Dec 2026): phone camera or HDMI/UVC capture, OCR, the decision engine and
  their measurement, on designated testing accounts in approved environments only. Read its
  status first: verification, credentials and environment access are pending, and until they
  are recorded there, no live GGPoker capture happens. Public real-money games stay prohibited,
  and so do auto-play and detection evasion. Wider scope needs new written authorization. Within
  scope, routine implementation choices need no individual approval.
- The baseline agent B0 (`docs/research/baseline_tuning.json`) is frozen and is the floor. A new
  agent version replaces the previous one only if it beats it by 2.5 standard errors in paired
  simulation (`tools/compare.py`), the result repeats on fresh seeds, and its robustness is not
  materially worse: the exploiter condition, `docs/research/ROADMAP.md` section 2.2 (Kevin,
  2 Dec 2026). Log every run in `docs/research/experiments.md`.
- The new exam (Kevin, 23 Dec 2026; `docs/research/runs/audit_2026_12_23/APPENDIX.md`, section 5, as
  changed by `OUTSIDE_REVIEW.md` there) replaces S1b's gate: it is built (`tools/exam`) and passed
  its own trial on 24 Dec 2026 (`docs/research/runs/exam/trial/RESULTS.md`). S1b as registered
  isn't bought. Its two full-size strangers sit in it since 24 Dec 2026, so it can adopt. It asks
  three questions: strong players, with real strangers among them (files that sort cards
  differently, an outside bot); weaker players of at least three kinds, a new table every 300
  hands; attackers, measured against one fixed file (R+). A version is adopted if it clearly wins
  the first or second question and fails none. "Clearly" stays 2.5 standard errors, and again on
  fresh deals: the audit's proposal to ask once was not carried out.
- A win among copies or relatives of the agent's own file (the same card groups) is never called
  strength by itself (audit, 23 Dec 2026: +33 ± 4 among copies was -6 ± 3 among strangers).
- BR6 is a pass or fail check for plain files (Kevin, 23 Dec 2026): it wins at most 5 bb/100 more
  from the new file than from the fixed file (R+). It can't run on search or on an agent with
  memory.
- A change that only saves memory or time may pass a no-worse bar instead (Kevin, 29 Nov 2026),
  never a claim of strength: in paired simulation against the previous version, x - 2.5 SE >
  -2.0 bb/100 (x its edge), LBR doesn't win more against it (paired), and the result repeats on
  fresh seeds.
- A gate pre-registered on or after 3 Dec 2026 may read its 2.5 SE conditions group-sequentially
  (Kevin, 3 Dec 2026; rule 1 in `docs/research/README.md`,
  `docs/research/runs/sequential/README.md`): up to four looks fixed in advance, largest N 1.02 times the fixed N, Lan-DeMets O'Brien-Fleming
  bars (5.35, 3.70, 2.96, 2.53 at equal looks) from `tools/sequential.py`, the SE at each look
  from the deals so far, and if the pre-registration takes it a non-binding futility stop (fail
  below z 0 at looks 2 and 3; about 0.1 point of power, 0.74 of the fixed N with no edge
  instead of 1.02). No-loss conditions, the exploiter condition and BR6 are read once. Never
  for a gate already running or read; no completed experiment is reinterpreted. The looks are
  over deals in gates on fixed files (case A) only: in a comparison of training configurations
  (case B, `docs/research/EVALUATION.md`) each run is read on a fixed number of deals and only
  the looks over runs stop early; using both at once needs the combined error rate calibrated
  by simulation first.
- Sizes of formal promotion tests (Kevin, 22 Dec 2026): LBR6-fcpa6 100,000 deals (was 20,000),
  LBR6-wide-T 22,000 (was 6,000), strength 150,000 hands a table (was 120,000), for every formal
  promotion test launched from then on. Every pass threshold is unchanged, historical results and
  decisions stand, the repeat on fresh deals is still required, and smaller tests stay allowed for
  debugging and screening. Why: a truly better file (+2, no robustness loss) passes the whole gate
  with chance 0.81 instead of 0.41, for about $0.30 more
  (`docs/research/runs/s1b/limp_review/lbr6_power/`, measured on blueprints; a plan that tests a
  searching agent prices these sizes from its own pilot).
- Plain bug fixes (a misread, folding when checking is free) need a regression test, not a simulation.
- Recorded human or Pluribus actions are observations, never labels of correct play. Recorded hands
  are used again (Kevin, 23 Dec 2026), offline only, for test opponents and research: public
  datasets, nameless, no file on any named or identifiable person.
- The `TUNING` dict rule applies only to the frozen rule engine: new options for it go in `TUNING`
  in `app/poker/advice.py`, off by default until they pass the bar above. B0 itself isn't tuned
  any more (shelved).
- Outside solvers (TexasSolver, postflop-solver) are AGPL. Run them as black boxes to check our
  results; never copy their code.
- AIVAT (Kevin, 2 Dec 2026): gates may decide on it only for blueprint agents in the configurations
  the variance validation covered, with the estimator frozen (sha256s in the pre-registration) and
  the plain figure beside it; anything else (search agents, B0, a new value function, other
  formats or menus) needs its own validation first. `ROADMAP.md`, S0.1, "AIVAT approved".
- Strategy storage (Kevin, 2 Dec 2026): any change to how a strategy is stored, averaged, compressed
  or serialized passes BR6 and LBR6-wide-T as well as the ordinary matches, plus strategy
  equivalence, checkpoint recovery and a representative-scale test where they apply; tolerances
  for stochastic tests are written down before they run. `ROADMAP.md`, section 13.
- Held-out opponents (`HELD_OUT_TABLES` in `tools/simulate.py`): never tune on them; judge
  promotions on them.
- Priorities (Kevin, 3 Dec 2026), in order: strategic strength; strength per dollar; statistical
  reliability; resistance to exploitation; computational efficiency; implementation simplicity.
- Decision speed is reported, never a gate (Kevin, 3 Dec 2026). No time limit is a promotion
  requirement in the research phase, and a promising approach isn't dropped or constrained
  because today's implementation takes more than 10 s. Every major engine version reports its
  decision speed: p50, p95, p99 and worst case, with fallbacks and deadline violations against
  the guard time the measurement used (the latency harness, `engine/crates/arena/README.md`,
  "Latency"). Measured at $0 on a cloud session's container or Kevin's Mac; runs on the
  reference cloud machine need Kevin's cap first. Deployment time limits come back with the
  deployment track (`ROADMAP.md`, L5). `docs/research/README.md`, "Decision speed".
- Quality safeguards (Kevin, 1 Dec 2026, after Phase 8's G4), for every plan that trains,
  changes or certifies an agent:
  1. **Trade-offs are listed.** Each choice that saves money, time or memory at a possible cost
     to play is listed in the plan with its estimated cost in bb/100 and how it is measured.
     Examples: fewer bet sizes or buckets, fewer iterations, a time limit, a smaller or lighter
     test. A trade-off that could cost more than 2 bb/100 against any opponent group, or whose
     cost no gate would detect, goes to Kevin before it is adopted. An unknown cost counts as
     over the line.
  2. **Free check before paying.** Before any paid run that trains or certifies an agent, a
     small version runs at $0 against every kind of opponent the gate uses: the tuning tables
     (never the held-out ones) and bets off the agent's menu. It reports the result against the
     current best, the share of decisions off the abstract tree and anything systematic. If the
     small version loses clearly or shows a systematic problem, stop and report before spending.
  3. **Coverage is stated.** The plan says which opponents and bet sizes each gate condition
     tests. If the early conditions only meet opponents that share the agent's own menu, add a
     check against other play before the paid run.
  4. **Independent review.** A plan that leads to more than $10 of cloud spend gets a review
     by a fresh session given only the plan and the code, which looks for quality risks. Its
     findings are answered before launch.
  The manager checks all four before approving a launch.
- Small paid runs (Kevin, 3 Dec 2026, his approved wording): runs costing $5 or less and expected
  to finish within 3 hours are pre-authorized within the existing project budget ($2,000 since
  10 Dec 2026). They need only a
  short plan giving the objective, methodology and cost cap; no separate approval, full brief or
  independent review. Dry runs are mandatory for new or materially modified execution pipelines,
  not for previously validated ones. Existing scientific standards, validation requirements and
  promotion criteria stay (safeguard 2's free check still applies where it applied). Enforce the
  cap, clean up resources automatically, track cumulative spend (`docs/research/MANAGER.md`,
  "Spend"), and report results and actual cost afterwards. Never subdivide a larger experiment
  to qualify. Never raise BUDGET_USD.
- The audit's plan has one hard total (Kevin, 23 Dec 2026): **$170 for all of it**, inside the project
  budget. Within it: up to $18 for the exam, up to $30 for the faster trainer, the choice of a tree
  and one full-size training, up to $5 for the council's test. Runs that only test an idea may use
  up to $75 a week and $25 a job without a separate cap from Kevin; they never adopt a version. The
  free check, the independent review above $10, the short plan and the spend log stay for every one.

## Project governance (Kevin, 3 Dec 2026)

Standing project instructions, not optional collaboration preferences. They apply to every session
and implementation task, subject to mandatory platform restrictions. The project owner has final
decision-making authority over all permitted project work.

1. Explicit project requirements take precedence over subjective engineering preferences.
2. Do not repeatedly challenge a decision after the project owner has resolved it.
3. Do not silently substitute alternative deliverables for requested features.
4. Do not represent partial implementation as fulfillment of the original requirement.
5. If a mandatory restriction prevents implementation, identify the exact affected requirement
   concisely.
6. Clearly distinguish completed, partially completed, blocked, and unimplemented requirements.
7. Obtain approval before materially changing the scope of an agreed deliverable.
8. Continue executing all unaffected work without reopening settled discussions.

Requirement sets are tracked with a status for each (completed, in progress, blocked,
unimplemented); blocked requirements stay in the tracker as written. Capture work:
`docs/research/CAPTURE_REQUIREMENTS.md`.

## Setup and tests

```
./setup_mac.sh                      # creates .venv and installs everything
./run_mac.sh                        # starts the app
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest          # every test should pass
./run_mac.sh --image app/assets/demo/demo_flop.png   # try it without a poker client
```

GitHub Actions (`.github/workflows/`) runs on every pull request and push to `main`: `rust.yml`
(`cargo test --release` in `engine/`), `python.yml` (`python -m pytest` on Linux, Python 3.12 and
3.13) and `rust-slow.yml` (the `#[ignore]` tests, nightly and on demand). Never skip, disable or
loosen a test to make a check pass. The Python check fails if any test is skipped: when a new test
needs a program or package, install it in `python.yml`. To run the Python tests in a Linux session,
install what `python.yml` installs (Xvfb, the Qt libraries, Tesseract, the fonts) and build the
Rust engine as it does. README.md, "Checks", has the rest.

## Where things are

- `README.md`: the user guide and the project structure.
- `docs/research/SCREEN_READING.md`: the reading steps, done and not. Start here for reader work.
- `docs/research/`: roadmap (`README.md`), `KNOWLEDGE.md`, `experiments.md` (every run),
  `runs/` (raw scripts and logs).
- `docs/research/MANAGER.md`: the manager session's state file and its token habits.
- `docs/research/AUTHORIZATION.md`: the platform authorization record (scope, restrictions, status).
- `tools/fetch_reads.py`, `tools/replay_reads.py`: Kevin's saved reads (see Reader work below).
- `tools/selftest.py`: plays our demo table (`app/tests/demo_table.py`) and checks every read and
  instruction against the truth. Run it after any reader change. Log: `runs/selftest.md`.
- `app/interact/`: clicks and keys in our own programs only; no backend for the system pointer or
  keyboard, and none is to be added (rule 4). `docs/research/INTERACT.md`.
- `tools/simulate.py`, `tools/compare.py`: simulator (six-max, `--players 2` heads-up) and paired
  comparisons; use the "replayed 6 times" figure. `tools/luck.py`, `tools/hidden.py`,
  `tools/weakness.py`: luck adjustment, opponents' hidden cards, weakness report.
- `app/solver/`: Python river and push-or-fold solvers (`docs/research/SOLVER.md`).
- `engine/`: the Rust core, for speed-critical code (Python for the app and analysis).
  Crates in `engine/crates/*`, each with a README: `cfr`, `toygames`, `nlhe`, `eval`, `subgame`
  (river and turn solver, `docs/research/PHASE4.md`), `abstract_game`, `abstraction`, `lbr`,
  `lbr6` (six-max LBR and LBR6-wide, `docs/research/runs/s0/lbr6.md`), `abr6` (the learned
  exploiter's table and evaluation; trainer `tools/abr6`, `docs/research/runs/s0/abr6/`), `blueprint` (heads-up blueprint, the `tools/cloud` trainer), `search` (depth-limited search),
  `arena` (matches, bb/100 with SE), `format` (the table's format: cash with its rake, or a
  tournament; `docs/research/runs/phase10/README.md`), `bank` (the spot bank: known mistakes
  with reference solves, EV loss against a tolerance; `data/spot_bank/`,
  `docs/research/runs/s0/spot_bank.md`), `policynet` (the neural ladder's N1: heads-up short-stack
  game, observation, network forward pass and mixture agent; `docs/research/runs/n1/`), `exam` (the exam's weak tables: three kinds of players on three seed ranges), `outside` (seats a bot
  somebody else made, running on localhost; `docs/research/runs/outside_bot/`), `council` (the file, and four kinds
  of model of weaker players that must agree before it plays another move),
  `gut` (a fourth kind of weak player, written blind to test the council), `folk` (a fifth, made of single real people, also written
  blind; its sealed people wait for the manager's word), `folknet` (the network both the folk and the council's single people are made of), `py` (Python
  bindings `pokerscribe_engine`).
- `data/answer_keys/`, `tools/answer_keys/`: 40 spots with TexasSolver's answers (built and run
  outside the repo, `data/answer_keys/README.md`). `data/reference_spots/`: Python solver
  references (`docs/research/RIVER_SOLVER.md`).
- `tools/slumbot/`: Slumbot benchmark; `tools/b0_arena.py`: B0 against Rust agents; `tools/phh/`:
  hand histories (back in use for research since 23 Dec 2026). Each has a README or docstring.
- `docs/research/runs/audit_2026_12_23/`: the engineering audit of 23 Dec 2026: report, evidence,
  programs, and the plan in force.

## Status, 24 Dec 2026

The old rule-engine plan and what's shelved are under "Previous roadmap" in
`docs/research/README.md`. Every phase's details are in `docs/research/experiments.md`.

- **1 Jan 2027**: the exam of two new pieces (`docs/research/runs/exam/pieces/RESULTS.md`): `next` that listens to four helper files on the turn and the river, with more dice for the council, clearly wins more (+1.58 ± 0.18 among strong files, +13.4 ± 0.8 at weak tables) and is refused all the same: fcpa6, who knows the file by heart, wins 4.50 ± 3.40 more from it (5 allowed, error included). He had five times too few hands for a clear answer, our mistake. **Our best bot stays the one of 31 December**; the pieces go on in the next version.
- **31 Dec 2026**: the told exam (`docs/research/runs/exam/told/RESULTS.md`): `next`, which is told that it sits alone and plans its later moves, wins 13.7 ± 0.8 bb/100 more than the bot before at mixed tables, 44, 37 and 19 more among five weak ones of the exam's three made-up kinds (33.3 ± 1.7 together), and is level among strong files. **What that doesn't say** (the review of 31 Dec, `docs/research/runs/review_2026_12_31/REPORT.md`): at players made of real people its planning is worth between about 14 and 26 (two tests that don't agree yet), all evenings were 300 hands in which nobody leaves, and the exam's attackers play without a history, so they never meet the council. **Our best bot is this one since 31 Dec 2026, wherever it is the only one of ours at the table** (Kevin's yes; `docs/research/runs/exam/told/FROZEN_NEXT.md` has its full name). Where two of ours sit, it is still the bot of 30 December. The file, its mend and the thinking stay; new files of ours are still compared with `five`.
- **30 Dec 2026**: the exam of two braver councils (`docs/research/runs/exam/braver/RESULTS.md`): both pass; the careful one, B (`trim-rise-0.02`), wins 21.7 ± 0.8 bb/100 more at the exam's weak tables than our best bot of 27 December, 10.1 ± 2.1 more at sealed players made of real people (`docs/research/runs/council/sealed/README.md`), about 2 less at mixed tables, and is level among strong files; the brave one, A, wins 31.7 ± 0.9 more, but a clever cheat without our file takes 21 bb/100 from it when it sits alone, 6 from the bot before and nothing from B. **Our best bot had this council from 30 to 31 Dec 2026, and has it still where two of ours sit at one table** (Kevin's yes; `docs/research/runs/exam/braver/FROZEN_BRAVER.md` has its full name). The file, its mend and the thinking stay; new files of ours are still compared with `five`.
- **29 Dec 2026**: the exam of the next whole bot (`docs/research/runs/exam/thinker/RESULTS_FOUR.md`): the file `four-flopturn` (four times the practice, finer cards) wins +1.25 ± 0.12 by itself, but with the thinking the whole bot is
  level with our best bot (-0.01 ± 0.19 among strong files, -0.02 ± 0.35 at weak tables). It isn't taken, and our best bot stays. A file's lead without thinking is no forecast of the whole bot's: before another full-size training is proposed, a small free pair has to win with the thinking on.
  The same whole bot is clearly ahead of our copy of Pluribus (`docs/research/runs/pluribus_yardstick/again/RESULTS.md`): +2.26 ± 0.24 face to face, +5.07 ± 0.46 among strangers, +18.70 ± 1.70 at weak tables. That copy thinks with a playbook two versions older, and the newer book alone is worth 3.51 ± 0.06 face to face, so the first figure is a win of the book, not of the method. Beside the real one the estimate is about level among strong players (a guess made of four guesses).
- **27 Dec 2026**: the exam of the whole new bot (`docs/research/runs/exam/thinker/RESULTS_FIVE.md`): the new file `five` with the council and the thinking passes,
  +1.22 ± 0.18 over our best bot among strong files, about level at weak tables. It sat without its mend for very big raises, which costs 0.71 at weak tables. **Our best bot was this one from 27 to 30 Dec 2026, with its own mend** (Kevin's yes; `docs/research/runs/exam/thinker/FROZEN_FIVE.md` has its full name). The best bot of 26 Dec stands on `big-tree`; new files of ours are compared with `five`.
- **26 Dec 2026**: the fourth exam (`docs/research/runs/exam/fourth/RESULTS.md`): `five` passes alone and with the council
  (+1.56 ± 0.13 over `big-tree` among strong files, +0.64 ± 0.14 at weak tables). The check for holes in its tree found none (BR6 wins 4.37 more than from R+, 5 allowed).
- **25 Dec 2026**: the third exam (`docs/research/runs/exam/next/RESULTS.md`): our own bigger tree's file (`big-tree`) passes alone
  and with the safer council (+15.21 ± 0.54 over R4 at weak tables, the most so far). **Our best bot was `big-tree` with the safer
  council from then until 27 Dec 2026** (Kevin, 25 Dec 2026: "Make ours the best bot"), and new files of ours were compared with it, no longer with R4.
  R+ stays the fixed file. BR6 in the new tree finds no hole (it wins 0.48 more than from R+, 5 allowed;
  `docs/research/runs/exam/after/RESULTS.md`). **Since 26 Dec 2026 it reads tiny bets with `tiny-first`, and answers
  very big raises before the flop with the mend `big-raises.patch`** (Kevin's yes to both, 26 Dec 2026;
  `docs/research/runs/council/FROZEN_BIG_RAISES.md`). **Since the evening of 26 Dec 2026 it also thinks the hand through on the flop, the turn and the river before it moves** (it passed its exam on
  free machines at 22:05 UTC: +4.06 ± 0.15 among strong files, +1.33 ± 0.33 at weak tables over the bot that doesn't think; Kevin's yes of 26 Dec 2026; `docs/research/runs/exam/thinker/FROZEN_EVERY_STREET.md` has its full name).
- **24 Dec 2026**: the second exam (`docs/research/runs/exam/outside/RESULTS.md`): the outside bot's file with our safer council
  passes, far better at weak tables and a little among strong files. Kevin chose our own bot instead on 25 Dec. The council without the safety stays out: somebody who holds our file can fool it.
- **24 Dec 2026**: the first real exam adopted R4 (Mark 3's 4,096M six-max file): today's best until 25 Dec 2026. R+ stays the fixed file. `runs/exam/first/RESULTS.md`.
- **23 Dec 2026**: Kevin approved the engineering audit's plan (all ten decisions; the one about a
  single confirming test was then dropped after an outside review). Three projects at a time: a
  stronger bot (the faster trainer, then a better tree), a better exam, the council. **Paused**, each
  with a PARKED page in its folder: L3, the neural ladder, growing the spot bank, new limp studies.
  S1b as registered and the searcher check's next two paid runs (R4's leaf tables, the exploiters)
  wait for the new base file.
- **10 Dec 2026**: Kevin raised the project budget from $100 to $2,000 (new spending from 2 Dec
  counts against it). Each paid run's cap still goes to Kevin one by one, with the four quality
  safeguards.
- **2 Dec 2026**: Kevin approved the roadmap (`docs/research/ROADMAP.md`) and $100; section 13's
  proposed values are adopted as written. Each paid run's cap still goes to Kevin one by one.
- **Phase 0** done: correct inputs, capture log, frozen B0.
- **Phase 1** done: duplicate deals, luck adjustment, replays, heads-up simulator mode. Gate failed
  narrowly as written (one comparison at 0.7507 of classic SE; heads-up 1.41 times the CPU) and
  was accepted. `experiments.md`, Phase 1.
- **Phase 2** done: Python river and push-or-fold solvers match the known results, p95 under
  400 ms; the reference for Phase 4. `river_solver` stays off (didn't repeat on fresh seeds).
  `SOLVER.md`, `experiments.md`, Phase 2.
- **Phase 3** done: Rust `cfr`, `toygames`, `nlhe`, `eval`; gate passed (Kuhn, Leduc against
  OpenSpiel, evaluator exact). `docs/research/README.md`, crate READMEs.
- **Phase 4** done: `subgame` passes every gate on the 40 answer-key spots at 0.2% of the pot.
  `rust_solver` switch off. `PHASE4.md`.
- **Phase 5** done: `abstract_game`, `lbr`, `abstraction`, `blueprint`. Gate failed 3 of 7 and
  Kevin accepted it; more bet sizes help, more buckets don't show in LBR; 200 buckets kept.
  `experiments.md`, Phase 5; `runs/phase5_gate/`.
- **Phase 6** done, gate passed: the heads-up 200bb blueprint (512M iterations) beats the 1M file
  by +147.7 ± 3.9 bb/100 and B0 by +16.3 ± 4.1. `experiments.md`, Phase 6; `runs/phase6/`.
- **Phase 7**: depth-limited search on every postflop decision (Modicum) on this blueprint.
  Beats the blueprint (29 Nov 2026): +20.9 ± 3.9 bb/100 on AIVAT, z +5.30, repeated at z +5.07,
  LBR wins less against it. Slumbot passed: +12.51 ± 8.39 bb/100 on equity, z +1.49 (PR #135).
  The GTO Wizard Benchmark is parked by Kevin's choice. `experiments.md`, "Phase 7: the gate
  run"; `runs/phase7/results/`.
- **Phase 8**: G4 failed; the six-max work then followed `ROADMAP.md`: S0-min, S1a, and S1b's
  preparation, until the audit's plan of 23 Dec 2026. `runs/phase8/README.md`.
- **Phase 9 Stage 1**: O1 passed (z -4.81); Stages 2 and 3 stay paused. `runs/phase9/README.md`.
- Possible goal: a Web Summit demo, May 2027 (`DEMO.md`, not approved).

Sessions: Opus 5.6 (Kevin, 22 Dec 2026), never Fable. Effort (Kevin, 28 Nov 2026): xhigh for solver and engine code and
experiment design, high for normal coding, medium for write-ups, docs and routine checks.

## Reader work

**Suspended (Kevin, 3 Dec 2026).** Camera, OCR and image-recognition development is paused; the
primary focus is the strategy engine (`docs/research/ROADMAP.md`). The existing OCR/recognition
code is preserved as a legacy reference and stays decoupled from the engine; inactive camera/OCR
milestones are archived in place in `docs/research/CAPTURE_REQUIREMENTS.md`, with all code, test
results, findings and operating safeguards kept. Do not start new camera/OCR work unless Kevin
reactivates the track. Critical reader regressions can still be fixed if Kevin asks.

Reported reader bugs still get fixed (no new reader work otherwise, unless Kevin asks). Kevin asked
for camera capture on 3 Dec 2026: `docs/research/CAPTURE_REQUIREMENTS.md`, the one camera plan
(one pipeline, one scorer, no second OCR; the GGPoker-specific parts wait for `AUTHORIZATION.md`
to be operative). Kevin
presses "Save last reads" when an instruction is wrong. Folders go to
`~/Documents/PokerScribe reads/<time>`, and to his private reads repository once Settings, Send
reads is set up: attach it with add_repo, then `python tools/fetch_reads.py` lists them with his
notes and `--replay` replays the newest. Work on reads from authorized environments (rule 4, `docs/research/AUTHORIZATION.md`). Currency symbols alone do not establish
permission; check that record's status before using live table data. For each folder: run `tools/replay_reads.py "<folder>"` (then vs now for
each picture), find the cause, fix it, add a regression test.

Waiting for saved reads (some may already be fixed; confirm on 247):
- it can't tell whose turn it is;
- it said to fold the big blind;
- it said to bet half the starting stack with 9-6;
- it mixed up the pot and the bets;
- it didn't read a 5 in the middle (where, and on which table, not known yet).

Known gaps: `SCREEN_READING.md`, "Next".

## Writing for Kevin

Never use em dashes.
