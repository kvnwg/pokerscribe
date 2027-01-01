//! Depth-limited search for heads-up No-Limit Hold'em on top of a blueprint (Phase 7
//! groundwork, Modicum: Brown, Sandholm and Amos 2018). See the README.
//!
//! - [`agent`]: the search agent ([`SearchAgent`], an `lbr::Strategy`): Bayesian ranges
//!   from the betting, a solve of each street from its start, re-solving after an
//!   off-tree action.
//! - [`floor`]: range floors (ROADMAP 4.1 item 3, off by default): a share of an opponent's
//!   range at a street's start mixed back in, so its real hand never reaches weight 0.
//! - [`street`]: one street's betting over real states (the blueprint's menu plus the real
//!   off-menu actions), and its conversion to a `subgame::Tree`.
//! - [`solve`]: the solve of one street: the flop depth-limited, the turn and the river
//!   with the subgame crate.
//! - [`flop`]: the depth-limited flop solver (Discounted CFR, Modicum's leaves).
//! - [`leaf`]: the leaf tables (what the rest of the hand is worth by flop buckets, for
//!   the blueprint and its biased versions).
//! - [`leaf_job`]: the leaf tables built in parts, a job that can stop and go on (the
//!   `tools/cloud` trainer contract, and `search leaf`).
//! - [`table_leaf`]: a six-max table blueprint's pots of two as a game the leaf tables are
//!   built for (Phase 8b).
//! - [`table_preflop`]: a table blueprint with the preflop search of pots of two after an
//!   action off the menu (ROADMAP 4.1 item 2c), off by default.
//! - [`multi`]: the multiway solver (Phase 8b): a subgame of three or more players as a
//!   `cfr::Game`, solved by batched MCCFR; exact values and NashConv on river subgames.
//! - [`preflop`]: the depth-limited preflop solver over the 169 starting hands (search of
//!   an off-menu raise before the flop).
//! - [`council_river`]: river search with the other player's hands from the council's models, not used at any table.
//! - [`equity`]: exact flop all-in equity for every pair of combos.
//! - [`netleaf`]: the flop's leaves valued by a value network (Phase 9): the query, the
//!   network directly or averaged over the next card, and a solve's root values as
//!   counterfactual values.
//! - [`harvest`]: the flop leaves' ranges kept from the agent's solves, for the value
//!   networks' data (Phase 9).
//! - [`valuedata`]: Phase 9's data job (the harvest, random states, the turn solves and
//!   their labels, in shards), under the `tools/cloud` trainer contract.
//! - [`play`]: a `Strategy` seated in the arena.
//! - [`paired`]: the preflop search's paired match (two agents on the same deals and draws
//!   against an opponent that raises off the menu before the flop).
//! - [`runs`]: a match, LBR and the decision-time bench, as the `search` commands and the
//!   plan job run them.
//! - [`serve`]: one decision at a time for a program outside the arena (`search serve`,
//!   the Slumbot client).
//! - [`six`]: Mark 4's agent `search6` (Phase 8b): Mark 3 before the flop, then every
//!   round searched from its start by the players in the pot then.
//! - [`both`]: the one bot with both: the council, and a searcher where the council would play as the file.
//! - [`ask`]: any bot with the one-blind question: where it would check late in the hand it bets one blind, against somebody who folds to that too often.
//! - [`table`]: the six-max real state for search (Phase 8b): a round's root, its players in
//!   acting order and dead chips, which subgame a round gets, every seat's range and its
//!   updates, and the census of streets reached.
//! - [`range_check`]: the range check at a table (`search table-ranges`): how often a seat's
//!   real hand is out of its replayed range, with and without a range floor, and the floor's
//!   cost in a two-player turn or river solve.
//! - [`quality`]: is a searcher any good, before a match is paid for (`search quality`): what
//!   its play gives up on real spots, how well it guesses the others' cards, thin rows and
//!   all-ins (`docs/research/runs/search_next/`).
//! - [`plan_job`]: Phase 7's runs as one job on a rented machine (the `tools/cloud` trainer
//!   contract): the leaf tables, the bench and its bounds, the pilot, the gate match, the
//!   reported variants, LBR, and the repeat after a pass.
//! - [`yardstick`]: a bot that thinks by Pluribus's published recipe on one of our files, to measure our own searcher against
//!   (`docs/research/runs/pluribus_yardstick/`).

pub mod adapt;
pub mod adviser;
pub mod adapt_host;
pub mod agent;
pub mod agents;
pub mod anchor;
pub mod ask;
pub mod book_maker;
pub mod borrow;
pub mod both;
pub mod council_river;
pub mod nearer;
pub mod depth;
pub mod cards;
pub mod cells;
pub mod chairs;
pub mod census;
pub mod equity;
pub mod floor;
pub mod gears;
pub mod grow;
pub mod flop;
pub mod leaf;
pub mod lean;
pub mod harvest;
pub mod leaf_job;
pub mod live;
pub mod multi;
pub mod netdata;
pub mod netleaf;
pub mod over;
pub mod paired;
pub mod patch;
pub mod plan_job;
pub mod play;
pub mod preflop;
pub mod quality;
pub mod range_check;
pub mod real;
pub mod runs;
pub mod seat6;
pub mod serve;
pub mod six;
pub mod sizes;
pub mod shares;
pub mod shelf;
pub mod solve;
pub mod street;
pub mod table;
pub mod table_leaf;
pub mod table_preflop;
pub mod think;
pub mod valuedata;
pub mod yardstick;

pub use agent::{leaf_path, preflop_leaf_path, Plan, SearchAgent, SolveRecord};
pub use blueprint::Load;
pub use cells::{check_cells, Cells, CellsInfo, WithCells};
pub use leaf::{check_groups, LeafGroups, LeafPlan, Representative};
pub use solve::{LeafSource, PreflopSettings, Settings, StreetSolve};
