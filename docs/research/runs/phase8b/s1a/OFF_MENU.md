# S1a: off-menu raises, part (a) built (2 Dec 2026)

ROADMAP 4.1 item 2 (`docs/research/ROADMAP.md`), part (a), for Manager Fred. $0, this
container (4 cores, 15 GB). A play-time setting, off by default. Built and proved exact; no
strategy compared: a setting that changes play waits for Kevin's gate approval (ROADMAP 4.1,
"Sub-steps"), so the screen of items 2a, 2b and 6 on Mark 3 ("How the play-time fixes are
judged") is not run here. Parts (b) and (c) are not built yet (below).

## What was built

- **`blueprint::ReadRules`** (`engine/crates/blueprint/src/table_play.rs`), held by a
  `TableBlueprint` (`with_read_rules`, `read_rules`), the default being Phase 8's reading.
  One rule so far, `never_all_in` (item 2a): where a real raise that isn't all in reaches a
  node whose raises are the menu's all-in and at least one other, the pseudo-harmonic mapping
  chooses among the other raises only, never the all-in. A real all-in is still the menu's
  all-in, and a node whose only raise is all in (every raise in a multiway pot on `six-lean`)
  still reads any raise as it.
- **The same change as G4's counterfactual** (`runs/phase8/g4_diagnosis/no_all_in_reads.patch`,
  a diagnostic behind an environment variable, never committed), now a setting: the same
  condition, the same raises dropped, the same mapping over the rest. So G4's counterfactual
  figures (below) are this rule's on the 6M file. The 6M file is not in this container, so
  they are not reproduced here.
- **By name** (`ReadRules::parse`, `name`, `split`): `FILE?read=never-all-in`, or `none`.
  `blueprint table-match` (a file with and without rules is two agents, loaded apart and named
  apart), `lbr6`'s `blueprint:` opponents, the Python bindings' `blueprint:` agents and
  `Strategy` (`<file>?tables=<dir>&read=never-all-in&map=1`; refused for a heads-up file and
  for `search:`), and `tools/battery.py`, which passes it on to `lbr6`.
- Nothing changes in training, in strategy files, or for heads-up blueprints.

## The proof

| Asked | Shown by |
| --- | --- |
| Off, nothing changes | The default rules take the old path (one `if` on the rule), and every existing test of `TableBlueprint` passes unchanged: `tests/table_play.rs` (the stored strategy on the menu, the mapping within 4 standard errors, the range reading), `tests/mapped.rs`, `tests/table_arena.rs`, the arena and LBR6 tests |
| On, only where meant | `tests/read_rules.rs`, `never_all_in_changes_the_reading_only_where_a_raise_was_read_as_all_in`: a trained three-seat table at 40 big blinds, 400 random hands with raises of any size (the minimum, all in, anything between), both readings at every decision. Until they first differ, the line, the node and play are the same, bit for bit (over 1,000 decisions). The first difference is always a raise that isn't all in, read as the menu's all-in by default at a node with another raise, and as another raise with the rule (over 50). With the rule no such raise is ever read as the all-in, a real all-in still is where the menu has one (over 50), and the range reading is play's own number for every action |
| Mutations caught | The rule ignored (fails: a raise read as all in with the rule); the wrong raise dropped (`&raises[1..]`; fails: the first difference isn't an all-in read) |
| The names | `rules_are_named_and_split_from_a_file_name`; `lbr6`'s `a_blueprint_opponent_takes_read_rules_and_refuses_unknown_ones`; the ignored `table_match_plays_strategy_files_in_the_arena` (run here on k10, passes: a file with the rule and without it, two agents, no illegal action, every decision explained by AIVAT; an unknown rule refused); `test_a_table_blueprint_takes_read_rules_in_its_name` (the bindings) and `test_battery.py` (the battery's names) |

## Trade-offs (safeguard 1)

| Trade-off | Saves or costs | Estimated effect on play | How it would be measured | Status |
| --- | --- | --- | --- | --- |
| `never_all_in` on | Nothing in memory or time (one comparison per raise read) | G4's counterfactual, the 6M file, the same hands and draws: +19.0 ± 4.3 bb/100 pooled on the held-out tables (reported, never a choice); +16.5 ± 7.0 at `mixed` and -11.8 ± 5.4 at `stations` (tuning tables). Decisions off the tree fall from 3% to 26% to 0.5% to 5.6%. In the arena among blueprints and B0 about 0 (0.27% of raises read as all in there, G4 (e)). The 1,024M file and LBR6-wide-T: unknown | ROADMAP 4.1, "How the play-time fixes are judged": on Mark 3 against the training tables and LBR6-wide-T, with 2b and 6; never chosen on the development tables | to Kevin (changes play) |
| Where it costs | At `stations`, whose rare raises are strong: an odd raise read as a smaller one keeps the blueprint in with hands that should fold to strength (-11.8 ± 5.4 there) | Depends on how many opponents raise odd sizes only with strong hands; the screen's tables split it | The same screen, by table | to Kevin |
| What it leaves | Most of G4's loss: the blueprint's preflop raises where B0 folds and its bluffs against callers (G4: the loss shrank by about a quarter) | No gain claimed beyond G4's figures | S0-min item 7 (G4's split on the 1,024M file) | ROADMAP |

## Not built yet

- **(b)** Off the tree, play the last decision point's strategy for the hand instead of
  checking or calling everything (G4: 2,353 of 2,353 bets called off the tree). The roadmap
  doesn't define it; a definition is proposed to Manager Fred and waits for the answer.
- **(c)** Preflop search for raises and limps off the menu with four or fewer players left. A
  heads-up preflop search exists (Phase 7, `search::preflop`); three- and four-way preflop
  search needs a new multiway preflop solve. The scope waits for Manager Fred's answer.
- No seeds were used (the tests' seeds are fixed in the code).
