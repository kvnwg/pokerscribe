//! The search menus of a multiway subgame (Phase 8b, 1.4): a fixed ladder for each round,
//! widest first, and the rule that picks a rung: the widest whose tree has at most
//! [`MAX_DECISIONS`] decision points, counted by the engine on the real state (with the
//! depth rule's leaves and the round's off-menu actions), else the narrowest.
//!
//! A list gives the sizes of the round's first bet, its first raise and so on, as shares of
//! the pot after calling (`abstract_game::Size::Pot`), "a" for all in; past the list only all
//! in is offered. The plan's notation, `"0.33,0.5,1,a/0.75,a"`, is the one
//! `docs/research/runs/phase8b/subgame_count.py` counts.
//!
//! | Round | Rungs, widest first |
//! | --- | --- |
//! | Flop | F1: 0.33, 0.5, 1, all in / 0.75, all in (a leaf right after the second raise) |
//! | Turn | T1: turn 0.33, 0.66, 1, all in / 0.75, all in / all in, river 0.75, all in / all in; T2: turn 0.33, 0.66, 1, all in / all in, river as T1; T3: turn 0.66, all in / all in, river as T1; T4: turn as T3, river all in only |
//! | River | R1: 0.33, 0.66, 1, all in / 0.75, all in / all in; R2: 0.66, 1, all in / all in; R3: 0.66, all in / all in |
//!
//! A round keeps the rung of its first solve: a re-solve after an off-tree action (1.6)
//! passes the same menus, so the searcher's frozen decisions keep their actions.

use abstract_game::{Menus, Size};
use nlhe::{State, Street};

use crate::multi::tree::{DepthRule, MultiTree};
use crate::street::Extra;

/// The most decision points a rung's tree may have to be chosen (1.4).
pub const MAX_DECISIONS: usize = 2_000;

/// One rung of a round's ladder.
#[derive(Clone, Debug)]
pub struct Rung {
    /// The plan's name ("F1", "T3", "R2", ...).
    pub name: &'static str,
    pub menus: Menus,
}

/// The sizes of `spec` in the plan's notation (`"0.33,0.66,1,a/0.75,a"`): a list for each
/// bet or raise level, all in only past the last.
pub fn lists(spec: &str) -> Vec<Vec<Size>> {
    let mut out: Vec<Vec<Size>> = spec
        .split('/')
        .map(|level| {
            level
                .split(',')
                .map(|x| match x.trim() {
                    "a" => Size::AllIn,
                    x => Size::Pot(x.parse().expect("a share of the pot or a")),
                })
                .collect()
        })
        .collect();
    // `Menus` reuses its last list past the end: make that all in only.
    if out.last() != Some(&vec![Size::AllIn]) {
        out.push(vec![Size::AllIn]);
    }
    out
}

/// A rung offering `streets`' lists (in the plan's notation) and no bet elsewhere.
fn rung(name: &'static str, streets: &[(Street, &str)]) -> Rung {
    let mut menus = Menus {
        streets: [vec![], vec![], vec![], vec![]],
        limp: false,
    };
    for &(street, spec) in streets {
        menus.streets[street as usize] = lists(spec);
    }
    Rung { name, menus }
}

/// The ladder of a round starting on `street`, widest first (none before the flop).
pub fn ladder(street: Street) -> Vec<Rung> {
    use Street::*;
    const T_RIVER: &str = "0.75,a/a";
    match street {
        Preflop => vec![],
        Flop => vec![rung("F1", &[(Flop, "0.33,0.5,1,a/0.75,a")])],
        Turn => vec![
            rung("T1", &[(Turn, "0.33,0.66,1,a/0.75,a/a"), (River, T_RIVER)]),
            rung("T2", &[(Turn, "0.33,0.66,1,a/a"), (River, T_RIVER)]),
            rung("T3", &[(Turn, "0.66,a/a"), (River, T_RIVER)]),
            rung("T4", &[(Turn, "0.66,a/a"), (River, "a")]),
        ],
        River => vec![
            rung("R1", &[(River, "0.33,0.66,1,a/0.75,a/a")]),
            rung("R2", &[(River, "0.66,1,a/a")]),
            rung("R3", &[(River, "0.66,a/a")]),
        ],
    }
}

/// The rung a round's subgame is solved with, and its tree.
pub struct Choice {
    pub rung: Rung,
    pub tree: MultiTree,
    /// Whether the tree has at most [`MAX_DECISIONS`] decision points (`false`: no rung fits,
    /// and this is the narrowest).
    pub fits: bool,
}

/// The widest rung of `start`'s round whose tree (with `extras` and the leaves of `depth`)
/// has at most [`MAX_DECISIONS`] decision points, else the narrowest.
pub fn choose(start: &State, extras: &[Extra], depth: DepthRule) -> Choice {
    let rungs = ladder(start.street());
    let last = rungs.last().expect("a round after the flop starts").clone();
    for rung in rungs {
        if let Some(tree) =
            MultiTree::build_capped(start, &rung.menus, extras, depth, MAX_DECISIONS)
        {
            return Choice {
                rung,
                tree,
                fits: true,
            };
        }
    }
    let tree = MultiTree::build(start, &last.menus, extras, depth);
    Choice {
        rung: last,
        tree,
        fits: false,
    }
}
