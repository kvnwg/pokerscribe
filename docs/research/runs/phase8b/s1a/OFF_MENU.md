# S1a: off-menu raises and off the tree, parts (a), (b) and (c) built (2 Dec 2026)

ROADMAP 4.1 item 2 (`docs/research/ROADMAP.md`), parts (a), (b) and (c), for Manager Fred. $0,
this container (4 cores, 15 GB). Play-time settings, off by default. Built and proved exact; no
strategy compared: a setting that changes play waits for Kevin's gate approval (ROADMAP 4.1,
"Sub-steps"), so the screen of items 2a, 2b and 6 on Mark 3 ("How the play-time fixes are
judged") is not run here. Part (c), preflop search, is for pots of two players only (Manager
Fred, 2 Dec); three- and four-way preflop search is deferred (below). Parts (a) and (b) are
PR 139 (merged); part (c) is the PR after it.

## What was built

- **`blueprint::ReadRules`** (`engine/crates/blueprint/src/table_play.rs`), held by a
  `TableBlueprint` (`with_read_rules`, `read_rules`), the default being Phase 8's reading.
  One rule so far, `never_all_in` (item 2a): where a real raise that isn't all in reaches a
  node whose raises are the menu's all-in and at least one other, the pseudo-harmonic mapping
  chooses among the other raises only, never the all-in. A real all-in is still the menu's
  all-in, and a node whose only raise is all in (every raise in a multiway pot on `six-lean`)
  still reads any raise as it.
- **`last_node`** (item 2b, the definition Manager Fred approved on 2 Dec): where the abstract
  game can't follow the hand, the seat to act plays the stored strategy of the last decision
  point of the tree where it acted (the one where its own action left the tree included), for
  its hand's bucket on that point's street, each action carried over by kind as on the tree: a
  fold stays a fold (a check with nothing to call), a check or call stays the check or call, a
  raise is the same share of the real pot (clamped to the legal range), all in stays all in. A
  seat that never acted on the tree still checks or calls. Today's rule (check or call) called
  2,353 of 2,353 bets off the tree in G4. Play, the range reading and the mapped range reading
  all take the same point (`fallback_point` names it); `off_tree_share` still counts every
  decision off the tree.
- **The same change as G4's counterfactual** (`never_all_in`) (`runs/phase8/g4_diagnosis/no_all_in_reads.patch`,
  a diagnostic behind an environment variable, never committed), now a setting: the same
  condition, the same raises dropped, the same mapping over the rest. So G4's counterfactual
  figures (below) are this rule's on the 6M file. The 6M file is not in this container, so
  they are not reproduced here.
- **By name** (`ReadRules::parse`, `name`, `split`): `FILE?read=never-all-in`, `last-node`,
  both joined by `+` (not a comma, which separates `table-match`'s files), or `none`.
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
| `last_node`: on the tree nothing changes; off it, the seat's last point | `tests/read_rules.rs`, `last_node_plays_the_seats_last_decision_point_off_the_tree_and_nothing_else_changes`: the same table and kind of hands (400). On the tree (1,472 decisions) play is the default's bit for bit; a seat that never acted on the tree (32) checks or calls as before. Off it (439), the point played is the seat's last on the tree, found apart from the code by walking the reading's line through the tree; play's fold share is that point's fold share for the hand's bucket on the point's street where a fold is legal, its raise share the point's raises where a raise is legal, every action legal; the range readings are play's numbers. Off the tree it folds facing a bet in over 20 decisions, where the default never does |
| Mutations caught | `never_all_in`: the rule ignored (fails: a raise read as all in with the rule); the wrong raise dropped (`&raises[1..]`; fails: the first difference isn't an all-in read). `last_node`: the point recorded only after a step the tree could read (fails: the seat's own off-tree action's point missed); the bucket on today's board instead of the point's street (fails: the fold or raise share) |
| The names | `rules_are_named_and_split_from_a_file_name`; `lbr6`'s `a_blueprint_opponent_takes_read_rules_and_refuses_unknown_ones`; the ignored `table_match_plays_strategy_files_in_the_arena` (run here on k10, passes: a file with the rule and without it, two agents, no illegal action, every decision explained by AIVAT; an unknown rule refused); `test_a_table_blueprint_takes_read_rules_in_its_name` (the bindings) and `test_battery.py` (the battery's names) |

## Trade-offs (safeguard 1)

| Trade-off | Saves or costs | Estimated effect on play | How it would be measured | Status |
| --- | --- | --- | --- | --- |
| `never_all_in` on | Nothing in memory or time (one comparison per raise read) | G4's counterfactual, the 6M file, the same hands and draws: +19.0 ± 4.3 bb/100 pooled on the held-out tables (reported, never a choice); +16.5 ± 7.0 at `mixed` and -11.8 ± 5.4 at `stations` (tuning tables). Decisions off the tree fall from 3% to 26% to 0.5% to 5.6%. In the arena among blueprints and B0 about 0 (0.27% of raises read as all in there, G4 (e)). The 1,024M file and LBR6-wide-T: unknown | ROADMAP 4.1, "How the play-time fixes are judged": on Mark 3 against the training tables and LBR6-wide-T, with 2b and 6; never chosen on the development tables | to Kevin (changes play) |
| Where it costs | At `stations`, whose rare raises are strong: an odd raise read as a smaller one keeps the blueprint in with hands that should fold to strength (-11.8 ± 5.4 there) | Depends on how many opponents raise odd sizes only with strong hands; the screen's tables split it | The same screen, by table | to Kevin |
| `last_node` on | Nothing in memory; off the tree, a strategy lookup instead of a fixed answer | Unknown. It applies to the decisions off the tree: 3% to 26% of the 6M file's at the tables (G4), 0.5% to 5.6% with `never_all_in`. Facing a bet there the blueprint called every time; with the rule it folds the hands its last point folds. It can also cost: the point's strategy was for another spot (for example a call share facing an all-in, carried to a smaller bet later) | The same screen, with and without `never_all_in` | to Kevin (changes play) |
| What it leaves | Most of G4's loss: the blueprint's preflop raises where B0 folds and its bluffs against callers (G4: the loss shrank by about a quarter) | No gain claimed beyond G4's figures | S0-min item 7 (G4's split on the 1,024M file) | ROADMAP |

Parts (a) and (b): no seeds were used (the tests' seeds are fixed in the code).

## Part (c): preflop search at a table, pots of two (built 2 Dec 2026)

Scoped by Manager Fred on 2 Dec: Pluribus's preflop search, for pots of two players only, with
Phase 7's heads-up preflop solver (`search::preflop`) on the table state. The PR after
PR 139. Off by default; nothing changes for heads-up search or for a table blueprint without it.

### What was built

- **`search::table_preflop::TablePreflop`** (`engine/crates/search/src/table_preflop.rs`), a
  table blueprint with the preflop search on (`settings` `Some`) or off (`None`, the blueprint
  everywhere, bit for bit). By name `pfsearch:<file>` in the Python bindings, with the
  blueprint's options (`?tables=<dir>`, `&read=<rules>`, `&map=1`); a heads-up file is refused.
- **When it searches** (Pluribus's rule): before the flop, after an action of another seat
  more than one big blind (`trigger_bb`) from the size of every action of the blueprint's menu
  at that real state (`off_menu_by`): a raise's size is the amount it raises to, a check or
  call's the bet it matches, a fold never triggers. A limp where the menu has no call (every
  seat but the small blind in `six-lean`) is one when the smallest open is more than a big
  blind above the big blind. Only once the pot is down to two players.
- **The root**: the later of where the pot became one of two and just after the first such
  action. The real state there; the two seats out of position and in position after the flop
  (`pot_seats`); the folded seats' chips as dead money in the pot. Each seat's range is the
  blueprint's reading of every action of that seat before the root, an off-menu raise
  averaged over the mapping's draw (`mapped_action_prob_for_range`, by PR 139's read rules);
  an action nothing in the range explains keeps the range (Phase 7's rule); folded seats
  remove no cards (Pluribus).
- **The solve**: the rest of the preflop over the 169 starting hands, the menu's actions plus
  the real ones off it, as Phase 7's heads-up preflop search
  (`solve_preflop`, now generic over the blueprint and given the table's menus). Flop starts
  are valued from the table file's preflop leaf tables (`<file>.pfleaf`, built by
  `search leaf --start flop` on the table file, for its flop starts with two players), as a
  mix over every flop start the real line can be read as
  (`TableBlueprint::decision_points_mapped`, new: each raise between two menu raises followed
  both ways with the mapping's probabilities, at most 64 readings, as the heads-up one does).
  Later decisions reuse the solve while the other seat's actions are on its tree and solve
  again from the root, with the searcher's earlier decisions fixed, when one is not (Phase
  7's agent; its helpers are now shared, unchanged). Solves are cached by the public state,
  so a match repeats exactly. After the flop the blueprint plays, reading the real line as
  always.
- **Dead money in the preflop solver** (`preflop::Problem::dead`): part of the pot at the
  root and at every end (a fold, a checked-down flop start, an all-in with chips handed back),
  so the two players' values add up to the whole pot. Heads-up it is 0 and nothing changes.

### The proof

| Asked | Shown by |
| --- | --- |
| Heads-up nothing changes | `tests/preflop.rs` and every `search` test unchanged and passing; and a digest of the heads-up search agent's answers with the preflop search on (177 decisions, 135 searched, every probability's bits) the same before and after the change (`48a1bf71991a16f9`; a scratch test, not committed) |
| Off, the table agent is the blueprint | `tests/table_preflop.rs`, `off_it_is_the_blueprint_and_on_it_searches_only_where_the_rule_says`: a trained table of four at 20 big blinds with its preflop leaf tables, 300 hands with raises of any size and limps (1,718 decisions): off, every answer is the blueprint's, bit for bit |
| On, only where meant | The same test: on, at every decision the agent's root is the one the rule gives, worked out apart from the code (`expected_root`), and where there is none the answer and the range reading are the blueprint's bit for bit. Where it searches (36 decisions here), every action is legal, the answer adds up to 1 and the range reading is play's number. `the_root_is_the_later_of_a_pot_of_two_and_the_first_action_off_the_menu`: lines by hand (an open 4 big blinds from the menu's, one within a big blind, a limp, three in the pot, a 3-bet off the menu, the searcher's own odd open, after the flop) |
| The root | `a_searched_decision_starts_from_the_real_pot_with_the_blueprints_ranges`: the big blind facing an open to 7 big blinds after a fold and the small blind's fold solves from the real pot (850, the small blind's 50 in it), out of position; the opener's range is the blueprint's reading of the open, the big blind's untouched; the same answer after the caches are cleared |
| Re-solving | `an_action_off_the_solves_tree_is_solved_again_with_the_earlier_decision_fixed`: after a limp the big blind's raise is on the solve's tree and an all-in answer reuses the solve; a raise to 12 big blinds is solved again, with the raise as an extra action and the big blind's first decision fixed to the strategy it played |
| The dead chips | `the_dead_chips_are_in_the_pot_the_preflop_solve_plays_for`: the big blind faces an open to 3 big blinds, 200 to call into 650 with the small blind's 50. Every hand has more than 30.8% against any hand, so it calls with all of them (32o and 42o too, which would fold at 200 into 600, 33.3%). In `src/preflop.rs`: the dead chips are paid at a fold, a checked-down flop and an all-in with chips handed back, and both players' values add up to the pot with them |
| Mapped readings | `tests/table_play.rs` (blueprint), `every_reading_of_a_line_comes_with_the_draws_probability`: decisions of 240 hands with raises of any size; every reading is a decision point of the street with the seat to act, and over 300 translation seeds each is drawn as often as its probability says (within 5 standard errors), with the default rules and with `never_all_in` |
| Mutations caught | The root at the first off-menu action alone, without the pot of two (4 tests fail); the searcher's own actions as triggers (2); the dead chips left out of the ends' stakes, or of the pot (2 each, `src/preflop.rs`); `dead` 0 in `solve_preflop`; the two readings' probabilities swapped in `decision_points_mapped`. Two survived at first, the ranges skipping the action just before the root and the two ranges swapped going into the solve; the tests now catch both (the 3-bet's reading in the big blind's range; the solve bit for bit against a direct one with the ranges, and not with them swapped). Not caught: dropping the check that each reading ends on the street with the seat to act (no other reading arises in the sample; the check stays as a guard) |
| The name | `test_the_table_preflop_search_is_named_by_its_table_file` (bindings): a file that can't be loaded is an error naming it, with any of the blueprint's options; a heads-up file and an unknown read rule are refused. A table file without its `.pfleaf` is refused by `TablePreflop::open` (not tested: no table file small enough for the bindings' tests) |

### Trade-offs (safeguard 1)

| Trade-off | Saves or costs | Estimated effect on play | How it would be measured | Status |
| --- | --- | --- | --- | --- |
| The preflop search of pots of two on | Time: a solve on `six-lean` at 100 big blinds after an odd open, a limp or an odd 3-bet took 12 to 23 nodes and 5 to 31 ms on one thread, 4 to 20 ms on four, to 1% of the pot (measured here with the flop starts checked down: no six-lean file with leaf tables in this container; Phase 7's heads-up solve after an odd open at 200 big blinds, with tables, took 0.36 s). Memory: the preflop leaf tables, 1,701 flop starts with two players on `six-lean` at 100 big blinds, 169 × 169 cells and 7 lanes each: about 1.36 GB in f32 (0.68 GB in f16), held beside the blueprint; and their build once per table file (`search leaf --start flop`), its time not measured here | Unknown. It applies only before the flop, in a pot of two, after another seat's action more than a big blind from the menu: how often depends on the opponents (all of `six-lean`'s limps but the small blind's, odd opens and 3-bets). Phase 7's heads-up preflop search was inconclusive at its LBR check (-60.8 ± 39.9 bb/100, z -1.52 against a bar of -2.5: LBR may win less, unproved) | ROADMAP 4.1's screen on Mark 3 (training tables, LBR6-wide-T), with and without it, once Kevin approves the gate; how often it searches, counted in the same run | to Kevin (changes play) |
| What it leaves | Three or more in the pot after an off-menu action: the blueprint plays it, reading the action as today (PR 139's rules) | Unknown | The same screen counts those decisions | deferred, below |
| **Deferred: three- and four-way preflop search** | Days of work (about 3 to 5): a multiway preflop solve (the S3 multiway solver from a preflop root), leaf values at three- and four-way flop starts (the preflop leaf tables hold pots of two only) and a range reading for each seat | Unknown in bb/100. Pluribus searched preflop with four or fewer players left. Phase 7's heads-up preflop search was inconclusive (-60.8 ± 39.9), so the return is doubtful until a check with the power settles it (IDEAS B2) | As above, after B2 | a later PR, for Kevin's list |

No seeds were used outside the tests (their seeds are fixed in the code).
