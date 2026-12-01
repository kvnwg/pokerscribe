//! Warm starts (A3(c) of `docs/research/IDEAS.md`): a strategy for (some of) a game's
//! nodes that a solve starts from instead of from nothing ([`crate::Solver::warm_start`],
//! [`crate::cfr::solve_warm`]). The strategy can come from anywhere: a previous solve of
//! the spot with other actions ([`WarmStart::mapped`]: the search's solve again after an
//! opponent's action off its menu), or a blueprint's play at each node. A switch, off
//! unless a warm start is given; measured in `docs/research/experiments.md`, "A3(c)".

use std::collections::HashMap;

use crate::exploit::Strategy;
use crate::game::Game;
use crate::tree::{Action, NodeKind};

/// A strategy σ to start a solve from, and how ([`crate::Solver::warm_start`]).
#[derive(Clone, Debug, Default, PartialEq)]
pub struct WarmStart {
    /// By node of the game being solved: `[combo][action]` probabilities, or empty where
    /// the solve starts from nothing.
    pub probs: Vec<Vec<f64>>,
    /// How much the solve trusts σ, as a number of iterations `T` (Brown and Sandholm's
    /// `T`): it scales the regrets, and with `average` and `count` it is the number of
    /// iterations σ counts for. 0 is a cold start.
    pub iterations: u32,
    /// How the regrets are set.
    pub regrets: WarmRegrets,
    /// The strategy sums start as `T` iterations of σ (Brown and Sandholm); otherwise at
    /// nothing, the average made only of the iterations run.
    pub average: bool,
    /// The iteration count (discounts and weights) carries on from `T`; otherwise it
    /// starts at 0 as in a cold solve.
    pub count: bool,
    /// For [`WarmRegrets::Transfer`]: the regrets of the solve before, by node of the game
    /// being solved, `[combo][action]` (an action or combo it didn't have at 0); empty
    /// otherwise.
    pub carried: Vec<Vec<f64>>,
}

/// How a warm start sets the regrets, from σ's instantaneous regrets `r` against σ.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum WarmRegrets {
    /// `T r` (Brown and Sandholm 2016): as if σ had been played `T` times with the same
    /// values. Regret matching then plays what does better than σ, not σ.
    Values,
    /// So that regret matching plays σ: `lambda T rho σ` for the actions σ plays, with
    /// `rho` the combo's `sum |r|` over the node's actions, and `T r` for the others (an
    /// action σ doesn't play gains weight as soon as it would do better).
    Strategy(f64),
    /// The solve before's own regrets (`carried`), times the scale given: "starting from
    /// the earlier solve's regrets, scaled down" (`IDEAS.md`). Needs the solve before's
    /// regrets, not only its strategy.
    Transfer(f64),
}

impl Default for WarmRegrets {
    fn default() -> WarmRegrets {
        WarmRegrets::Strategy(1.0)
    }
}

impl WarmStart {
    /// The strategy `strategy` of the game `from` (the same board; its pot, stacks and
    /// ranges as `game`'s for the strategy to mean the same), carried over to `game` node
    /// by node: a decision node of `game` takes the strategy of the node of `from` reached
    /// by the same actions (the same key, `"x b50 c 7h"`), action by action (an action
    /// `from` doesn't have there starts at 0) and combo by combo (a combo not in `from`'s
    /// range plays evenly there). A node with no such node in `from` (below an action
    /// `from` doesn't have) starts from nothing, and so do the nodes where nothing of the
    /// strategy carries over (no action in common). It starts the way that did best in
    /// the measurements: σ played by the regrets (`WarmRegrets::Strategy(1.0)`), the
    /// average and the iteration count from nothing.
    pub fn mapped(from: &Game, strategy: &Strategy, game: &Game, iterations: u32) -> WarmStart {
        WarmStart {
            probs: carry(from, &strategy.probs, game, true),
            iterations,
            regrets: WarmRegrets::default(),
            average: false,
            count: false,
            carried: Vec::new(),
        }
    }

    /// [`WarmStart::mapped`], and the solve before's regrets (`regrets`, by node of `from`,
    /// `[combo][action]`: [`crate::Solver::regrets`]) carried over the same way, for
    /// [`WarmRegrets::Transfer`] with `scale`.
    pub fn transferred(
        from: &Game,
        strategy: &Strategy,
        regrets: &[Vec<f64>],
        game: &Game,
        iterations: u32,
        scale: f64,
    ) -> WarmStart {
        WarmStart {
            regrets: WarmRegrets::Transfer(scale),
            carried: carry(from, regrets, game, false),
            ..WarmStart::mapped(from, strategy, game, iterations)
        }
    }

    /// The nodes the warm start covers.
    pub fn covered(&self) -> usize {
        self.probs.iter().filter(|p| !p.is_empty()).count()
    }
}

/// A `[combo][action]` table by node of `from` carried over to `game`'s nodes (see
/// [`WarmStart::mapped`]). As probabilities (`probs`), each row is a strategy: an action
/// `from` doesn't have gets 0, the row is scaled back to 1 when one of `from`'s actions is
/// gone, and a combo `from` doesn't have (or a row of zeros) plays evenly. Otherwise
/// (regrets) the missing entries are 0 and nothing is scaled.
fn carry(from: &Game, table: &[Vec<f64>], game: &Game, probs: bool) -> Vec<Vec<f64>> {
    let old: HashMap<&str, usize> = from
        .tree
        .nodes
        .iter()
        .enumerate()
        .filter(|(_, n)| n.player().is_some())
        .map(|(id, n)| (n.key.as_str(), id))
        .collect();
    // where each combo of `game` is in `from`'s range, by player
    let combos: [Vec<Option<usize>>; 2] = [0, 1].map(|p| {
        let at: HashMap<_, _> = from.combos[p]
            .iter()
            .enumerate()
            .map(|(i, &c)| (c, i))
            .collect();
        game.combos[p].iter().map(|c| at.get(c).copied()).collect()
    });
    game.tree
        .nodes
        .iter()
        .map(|node| {
            let NodeKind::Decision {
                player, actions, ..
            } = &node.kind
            else {
                return Vec::new();
            };
            let Some(&id) = old.get(node.key.as_str()) else {
                return Vec::new();
            };
            let before = &from.tree.nodes[id];
            if before.player() != Some(*player) {
                return Vec::new();
            }
            let was = before.actions();
            let same: Vec<Option<usize>> = actions
                .iter()
                .map(|a| was.iter().position(|b| same_action(a, b)))
                .collect();
            if same.iter().all(Option::is_none) {
                return Vec::new();
            }
            let (k, j) = (actions.len(), was.len());
            // every action of `from` is still there: the rows carry over as they are
            let whole = same.iter().flatten().count() == j;
            let old_rows = &table[id];
            let mut out = vec![0.0; game.n(*player) * k];
            for (h, row) in out.chunks_exact_mut(k).enumerate() {
                if let Some(o) = combos[*player][h] {
                    let old_row = &old_rows[o * j..(o + 1) * j];
                    for (y, a) in row.iter_mut().zip(&same) {
                        *y = a.map_or(0.0, |a| old_row[a]);
                    }
                }
                if !probs {
                    continue;
                }
                let total: f64 = row.iter().sum();
                if total <= 0.0 {
                    row.iter_mut().for_each(|y| *y = 1.0 / k as f64);
                } else if !whole {
                    row.iter_mut().for_each(|y| *y /= total);
                }
            }
            out
        })
        .collect()
}

fn same_action(a: &Action, b: &Action) -> bool {
    match (a, b) {
        (Action::Bet(x), Action::Bet(y)) | (Action::Raise(x), Action::Raise(y)) => {
            (x - y).abs() < 1e-9
        }
        _ => a == b,
    }
}
