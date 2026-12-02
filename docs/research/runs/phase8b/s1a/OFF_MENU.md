# S1a: off-menu raises and off the tree, parts (a) and (b) built (2 Dec 2026)

ROADMAP 4.1 item 2 (`docs/research/ROADMAP.md`), parts (a) and (b), for Manager Fred. $0,
this container (4 cores, 15 GB). Play-time settings, off by default. Built and proved exact; no
strategy compared: a setting that changes play waits for Kevin's gate approval (ROADMAP 4.1,
"Sub-steps"), so the screen of items 2a, 2b and 6 on Mark 3 ("How the play-time fixes are
judged") is not run here. Part (c) is scoped below (Manager Fred, 2 Dec: pots of two players
only).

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

## Part (c), preflop search

Scoped by Manager Fred on 2 Dec: preflop search for raises and limps off the menu in pots of two
players only (the heads-up preflop solver of Phase 7, `search::preflop`, run on a table file),
built next in this PR. **Deferred: three- and four-way preflop search** (Pluribus searched
preflop with up to four players left): it needs a new multiway preflop solve with leaf values
at multiway flop starts, days of work, and Phase 7's heads-up preflop search was inconclusive
(LBR -60.8 ± 39.9 bb/100), a doubtful return. Its effect in bb/100 is unknown: for Kevin's
trade-off list, as the limps' numbers are.
- No seeds were used (the tests' seeds are fixed in the code).
