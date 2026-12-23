Working report of one lane of the audit (23 December 2026), as it was handed in. Later results may have
overruled parts of it: `../REPORT.md` and `../APPENDIX.md` are the final word. Paths starting with `A/` were
the audit's working folder.

# Audit: architecture, tests, reproducibility and side lanes (23 Dec 2026)

Code read at `1bec446c` (its merged copy on main, `145ef8ba`, has the same files). $0, scratch copies only, nothing in the repository changed.
**[M]** measured here, or counted from the repository, GitHub or stored results. **[E]** estimate.
**[U]** unknown. Strength figures are bb/100 ± one SE. The machine was shared (load 5 to 11), so
speeds are per CPU second unless marked. My strength tests use two small lab files I trained here
(k10 buckets, 0.3M and 2M iterations), not the current best agent, whose files are not in the repository.

## Main findings

1. **The bot tables can already run in Rust with the same results.** [M] A Rust copy of the
   simulator's bots has been private to one program since 1 Dec. Seating it in the arena took me about
   100 lines. For the same standard error it needs about 270 to 390 times less CPU than
   `tools/compare.py` when both agents are strategy files.
2. **CI caught no loss of strength from 29 Nov to 23 Dec.** [M] All 35 failed runs were compile errors, pins,
   stubs, timing or environment. Five of my six planted changes to the bots passed the simulator's pinned tests.
3. **The defective multiway search is still reachable by name.** [M] `multi=average` without
   `mfocus=on` still plays it, and the S1b launch builder still writes exactly that.
4. **The shared-decks fix is recorded as done, but the code doesn't have it.** [M]
5. **Readings can be reproduced exactly; play of the best agent can't be, from the repository alone.** [M]
6. **L3's design adapts only where the stored diagnosis finds no loss.** [M]

## 1. Modularity: what can be swapped on its own

| Part | Swappable alone? | Evidence [M] |
| --- | --- | --- |
| Base file | Yes, by name, for any table strategy file. Under the searcher it also needs new leaf tables (117.8 GB, $9.85 for the judged build) | `blueprint:FILE?read=RULES` works in the arena, LBR6, BR6 and the Python simulator |
| Search | Yes as an on/off option string. No as code | see A and B below |
| New table layer that remembers opponents (a gated exploiter) | **No** | see C |
| The exam's opponents | **No** | see D |

**A. The searcher is tied to one kind of base.** `engine/crates/search/src/six.rs:592` holds a concrete
`Arc<TableBlueprint<B>>` (also `search/src/adapt.rs:692`). A mixture, a routed file or an exploiter
layer can't be the base under search. The crate also depends on two parked lanes
(`engine/crates/search/Cargo.toml:23` oppmodel, `:28` valuenet), and 8,633 of its 23,657 source
lines are L3, Phase 9 or the heads-up agent.

**B. An agent's name is parsed in at least six places, each with its own list:**
`engine/crates/py/src/agents.rs:53`, `lbr6/src/opponents.rs:60`, `search/src/seat6.rs:152`,
`search/src/bin/search.rs:1105`, `tools/simulate.py:572`, `tools/battery.py:88-118`. Results of that today:
the spot bank can't score `search6` (`bank/src/bin/bank.rs:320` asks LBR6's list), and the battery's LBR6 slot has
no case for it.

**C. There is no general place for memory between hands.** `lbr::Strategy`
(`engine/crates/lbr/src/strategy.rs:75-81`) sees only the public hand and its own cards: no seat
identity, no history. `arena::Player` has the hooks (`arena/src/player.rs:23-30`), so the arena can
host such a layer. The Python path can't, except for L3's X, recognised by its name
(`tools/compare.py:231-234, 645-647`; `tools/simulate.py:703-707`; `py/src/strategy.rs:161-212`).
LBR6 and BR6 can read only a `Strategy`, so a layer has to be frozen at one state to be read by them.

**D. The exam's opponents are locked in Python.** Bots: `tools/simulate.py:78-88, 877-919`. B0:
`app/poker/advice.py`. The Rust copy of the bots is `engine/crates/oppmodel/src/bin/oppmodel/simbots.rs`,
whose first line says it stands in "until F1 brings the simulator's bots into the arena". F1 is
"Continues" in `ROADMAP.md:1684` and has not been built.

**Size** [M]: Rust 166,159 lines (79,612 code, 57,447 test code). Python app and tools about 112,218.
Parked or finished: 24,286 lines of Rust crates (oppmodel, keeprevert, policynet, valuenet, abr6, bank),
19,222 of finished heads-up tools, 16,365 of finished cloud jobs, 10,637 of reader and camera code.
There are 17 job drivers (13,393 lines), and 46 Python files define their own mean-and-SE function.

## 2. Tests

### Planted faults [M]

I ran the four simulator tests most likely to notice (two of them pin exact results), not the full suite.

| Planted change | Caught? |
| --- | --- |
| Station calls 0.30 to 0.35 | **Caught** |
| Maniac bluffs 0.50 to 0.45 | Missed (even with a pinned maniacs table: it has 12 hands) |
| Nit plays 14% to 20% of hands | Missed |
| fish247 calls 0.35 to 0.45 | Missed |
| Tag bluffs 0.12 to 0.02 | Missed |
| Hand strength power 2.2 to 2.1 (every bot) | Missed |
| Trainer loses one regret update in eight, compact storage | **Not tested**: stopped unfinished at 09:17, on your request |

### Would CI notice?

| Silent change | Answer |
| --- | --- |
| Trainer maths, one thread | Yes: exact hashes on toy games and a 20bb table game [M, by reading] |
| Trainer worse only at production settings (64 threads, schedule values) | No strength floor exists; tests only ask that a trained file beats uniform or simple bots [M, by reading] |
| File read with the wrong buckets | Yes: refused at load by checksum, `blueprint/src/train.rs` [M, by reading] |
| Simulator's bots changed | Mostly no (table above) [M] |
| Searcher given a defective setting | No. The counter `multiway_row_updates` exists, but nothing fails on it [M, by reading] |

### Past bugs: how long they lived [M, dates from git], and the cheap test [proposed]

| Bug | Lived | Found by | Test that would have caught it on day one |
| --- | --- | --- | --- |
| Multiway search barely trains the row it plays (median 3 updates of 6,976) | 13 days; used in the $21.08 judged run and $13.64 of lab runs | A by-product of another check | Fail if under 90% of multiway decisions have 10 or more updates. About 50 decisions should do [E] |
| Pooled SE too small (shared decks) | 5 days, one gate | A fresh reviewer | Pooled SE equals the deck-clustered SE |
| Lone player's average stays uniform | Under 1 day | The spot bank's reference solve | A one-player game worked by hand |
| Bots' raises read as all in (G4) | Until after a paid gate | Diagnosis | A free check with off-menu bets |

### Time [M unless marked]

- 1,132 Rust and 1,132 Python runs: 383 and 446 hours of waiting. Latest weekly medians 32 and 41 minutes, limit 50.
- 61% of the 306 commits on main touched no engine source, and 69% of Rust test time ran on crates that
  commit could not reach. No path filter exists. The cache restores, but all workspace crates still rebuild.
- `search` is 68% of Rust test time. L3 alone is 21%, Phase 9 is 8%, heads-up search about 11%.
- Full link-time optimization in tests costs a lot: `lbr6`'s tests took 188 CPU s to build with it and 25 without. They ran 6% slower without, and 55 of 55 passed both ways.
- Together (no LTO in tests, parked lanes nightly): the Rust job goes from about 42 to about 19 minutes [E].
  Docs-only changes still need a short job: 17 of the 23 Python failures were config, seed or stub pins.

## 3. Reproducibility

| Layer | What I did | Result [M] |
| --- | --- | --- |
| Reading | Judged search run: 15,410 archived files, frozen reader | All sha256s pass; `read.json` identical byte for byte, 3 s |
| Small games | S0.4 on 2- and 3-player Kuhn, from source | 560 of 560 rows identical apart from timings, 7 s |
| Builds | `blueprint` built in two folders | Same sha256 |
| Training, one thread | My lab file trained twice | Same strategy, **different sha256**: the header stores `train_seconds`. The project names files by sha256 |
| Training, production | Not run | Not repeatable by design (many threads), as `MANAGER.md` says |
| Old specs | Used a stored spec's settings | Refused: 3 stored specs use the dropped `first_snapshot` option (`blueprint/src/spec.rs:170`) |
| Play of the current best agent | Not possible here | Files are not in the repository; whether the bucket copies are intact is [U] |

**Settings sprawl** [M]: 24 pre-registrations, 28 launch files, 299 markdown files under `runs/`. The search
budget `iters=400/300/1000` is written by hand in 121 files, the read rules in 134, Mark 3's sha256 in 43.

## 4. The simulator, its bots and the port check

- **Realism**: each bot is seven fixed numbers. No position, no ranges, no memory of earlier streets, no
  adaptation. The numbers are hand-set, not fitted to players. [M, by reading]
- **B0's information**: none extra. Every gate runs with profiles off (`tools/phase8_gate/g4.py:633`,
  `tools/s1a_screen/job.py:767`). Its edge comes from being tuned on these bots beforehand. [M, by reading]

**Port check** [M]

| Check | Python | Rust |
| --- | --- | --- |
| 12,931 bot decisions over 11 styles (the switcher isn't covered) | | Fixed answers: 10,582 of 10,583 the same. Random ones: same frequencies, chi2 2,266 on 2,348 df |
| Check/call hero, stations / maniacs / nits | -147.9 ± 8.8 / -1,389 ± 38 / -116.0 ± 5.9 | -146.1 ± 2.8 / -1,384 ± 12 / -110.1 ± 2.3 |
| My larger lab file minus the smaller, mixed / stations | +129.2 ± 28.5 / +227.8 ± 44.6 | +115.5 ± 8.4 / +228.4 ± 13.1 |
| B0 at stations | +77.7 ± 6.5 (stored judged run) | +74.9 ± 23.3 |
| Speed, strategy file | 5 to 7 paired hands a second | 11,000 to 83,000 hands a second |
| Speed, B0 | 9 to 12 hands a second | 9.9 (B0 itself still runs in Python) |

The one fixed answer that differs is rounding dust in Python, not a different rule: a bot whose stack is
200.00000000000003 chips "raises" a bet of 200.0 where it can only call. In a separate check of 2,161 spots with
over 90bb bet at the maniacs table, 19 differed and all 19 had this cause [M]. Fix it or list it as known.

## 5. Documents against code [M]

| Document says | Code says |
| --- | --- |
| `ROADMAP.md:217` and `:2077`: each table gets its own decks, "a setting" in `compare.py`, with a test | No such setting or test. `tools/compare.py:225` seeds by deck only, `:673` pools tables as independent; `tools/battery.py:217` gives four tables one seed, `:168` pools them the same way. Later gates avoided it by giving each table its own seed. At seven tables on one seed the true SE was 1.52 times the printed one (my lab files, unreplayed hands) |
| `runs/s1b/launch/PLAN.md:71`: the defective search setting must not launch | `tools/s1b_launch/make_config.py:70` still writes it, with no guard |
| `RECHECK_2026-12-22.md`: the defect is a caveat of the judged run | L3's free check used it too (`runs/l3/PREREG_FC.md:18`), and `adapt=on` refuses the fix (`search/README.md:1021`) |
| `ROADMAP.md:1684`: F1 "Continues" | Not started (`runs/s1b/READINESS.md`: "unblocked build, not started") |
| `tools/battery.py:114-116`: the six-max searcher "is not built" | On main since 3 Dec (#168) |
| `experiments.md`, S0-min 6: new versions get a leaderboard row | Five rows, last changed 2 Dec: no 2,048M or 4,096M file, no searcher |
| `tools/simulate.py:836`: strength is the share of random hands beaten on this board | It is the hand's absolute rank to the power 2.2 (`:840-841`) |
| `search/src/lib.rs:1`: a heads-up search crate | It holds the six-max agent |
| `CLAUDE.md:243`: "Status, 2 Dec 2026" | No mention of the 4,096M base candidate, the multiway defect or S_off as the baseline |

## 6. Side lanes

| Lane | Verdict | Reason |
| --- | --- | --- |
| N0/N1 neural | **Park** after N1's running gates | N0 passed 3 of 4 toy games after 7 addenda. N1's two forms lose 7.7 and 9.4 to the tabular file at 20bb heads-up (two seeds each, #305, not on main yet). No decision rests on it before N3 [M] |
| Spot bank | **Park** | It paid off (found a trainer bug in under a day; menu error 0.121, bucket error 0.259), but no gate uses it and it can't score the searcher [M] |
| S0.4 keep-or-revert | **Drop** from daily CI, keep the record | Answered: its limit broke on 158 of 496 depth-limited updates [M] |
| ABR6 | **Keep**, unfunded until a candidate passes strength | Strongest exploiter so far: 1.9 and 1.3 times LBR6-wide-T on two lab files. It ranks them as BR6 does, while LBR6-fcpa6, a gate condition, ranks them the wrong way (z -3.9). Mark 3's check is about $1.60 [M; cost E] |
| L3 | **Drop this design**, keep its bots and observer | +0.92 ± 0.33 over the searcher at the tuning tables, +1.95 ± 1.73 at stations where the gap to B0 is 51. It acts only in two-player pots after the flop; 88% of Mark 3's pooled loss to B0 is before the flop. Stopped at FC-A: it found something to exploit in 24.9% of commits against its own strategy, bar 5% (#271, not on main yet) [M] |
| Design B | **Keep the merged-limp tree plus a pot-size raise in pots of three or more; park the rest** | Its one full training (Route L, $10.57) gained +7.52 ± 0.71 over R+ at the tables but failed both exploiter conditions. At lab scale that raise cuts the extra loss in those pots from +6.87 ± 0.58 to +2.10 ± 0.58 [M]. Its strength at full scale is [U]. I didn't review its other parts |
| Camera, reader | **Park** (already suspended) | 16,394 lines; its tests still run on every push. Move them to nightly [M] |

## 7. The one structural change

**Move the exam into the arena.** One list of agent names used by every program, with the simulator's bots
in it; one command that plays any agent, with or without memory, at any table and writes a row a deal; and B0's
rows played once and stored.

- **Why this one**: it removes B, C and D above at once. It also gives a new table layer a place to live, and lets a
  training run be scored against the bots at each checkpoint in 1 to 6 minutes on one core at a pooled SE of 0.5
  [E, at my lab files' speed; the real files are larger, so slower by an unknown amount].
- **Effort**: the bots and the table command already run in my scratch copy. What's left is about three pull
  requests: one list of names, B0's stored rows, the hook for memory. One to two days at the project's recent pace
  [E, from design B's nine parts, merged on 14 and 15 Dec]. B0's rows at the seven tables: about 115 core-hours, $2.80, for a pooled
  SE of 0.5 [E, from the stored spread per deck].
- **Cheapest check**: (1) the decision check above as a test, 1,000 decisions, about 20 s; it also closes the
  hole the planted faults showed. (2) Play one published reading again where the files are, the 4,096M file minus the
  1,024M (+1.93 ± 0.39, repeat +1.55 ± 0.39), and require agreement within 2.5 joint SE.

**With it, three small safety fixes:**

1. Refuse `multi=average` without `mfocus=on` unless a name asks for the old behaviour on purpose (L3's names must,
   since `adapt=on` refuses the fix). Fail when the row played got under 10 updates; the counter already exists.
2. Pool tables by deck: `u` instead of `(table, u)` at `tools/compare.py:673`, and `d` instead of `(table, d)` at
   `tools/battery.py:168`. No deal changes, so stored runs can be read again. On my seven-table run this is the
   correction from 2.59 to 3.93 [M].
3. Pin about 1,000 bot decisions as a test.

### Attack on it, and what survived

| Objection | Outcome |
| --- | --- |
| The simulator isn't the bottleneck: in the judged run it and B0 took 8.5 of 285 core-hours | **True, and it narrows the claim.** Almost no saving for searcher gates. The gain is for base files, table layers and training against bots |
| B0 still plays 9 hands a second | Survives: B0 is frozen, so its rows are played once. They pay back after about 14 of today's readings, at half the SE [E] |
| Faster loops on the same seven weak bots mean faster overfitting | **The strongest objection.** It survives only with fresh random bots each cycle, scored but never tuned on. Without that rule I would not do it |
| It adds no strength by itself | True. It pays only if table layers or training against bots are the next work. If the next work is only the searcher, do the three safety fixes and stop there |

My second recommendation was more automatic checks on strength. The same attack cut it to the three fixes above:
the project already carries a lot of process, and each new check costs waiting time on every push.

## 8. Not done, and limits

- The trainer fault test didn't finish, and I didn't run the full suite under any planted fault.
- No run of the current best agent, the searcher or the held-out tables as an exam. I played the held-out bots
  only to compare the two copies of their code and to time them.
- The 270 to 390 times figure is for two very different lab files. For files that play more alike it could be
  higher or lower; I didn't measure that [U].
- The 1.52 ratio is for raw paired hands. For the "replayed 6 times" figure it is [U]; G4's was 1.31 at four tables.
- L3's and N1's latest figures come from open pull requests (#271, #305) that can still change.
- Scratch: `lab/` (your x-runs read files there, so I left it), `equiv.py`, `callcheck.py`, `b0_rust_table.py`,
  and the prototype in `work/engine/crates/oppmodel/src/bin/simtable.rs` and `work/engine/crates/arena/src/simbots.rs`.
