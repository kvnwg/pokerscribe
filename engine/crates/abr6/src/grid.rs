//! The actions ABR6 chooses among: its policy's columns.
//!
//! Column 0 folds (legal only facing a bet), column 1 checks or calls (always legal), and each
//! further column is one raise. A grid of bet sizes (`wide-t`, `wide-h`, `fcpa`) gives column
//! `2 + j` to the street's `j`-th bet, made a legal amount as LBR6 makes it
//! (`lbr6::raise_targets`'s rule: pot fractions after the call, opens in big blinds when
//! nobody has raised before the flop, the minimum raise, all in; moved up to the minimum raise
//! or down to all in); a column whose amount an earlier column already raises to is masked.
//! The `menu` grid gives the target's own menu at the decision (its raises, smallest first,
//! up to [`MENU_RAISES`]), the way BR6 plays inside the abstract game.
//!
//! The size grids are LBR6's (`lbr6::config`): LBR6-wide-T's training grid and LBR6-wide-H's
//! held-out grid (ROADMAP 2.6). **wide-h is held back for gates**: [`Grid::named`] refuses it
//! unless the caller says a registered gate asked for it, and nothing in this crate runs it.

use lbr::PublicState;
use lbr6::Bet;
use nlhe::{Action, Chips, State, Street};
use serde::Serialize;

use crate::target::Target;

/// The most raise columns the `menu` grid offers (`six-lean` has at most 4 at a node).
pub const MENU_RAISES: usize = 6;

/// The most columns any grid has.
pub const MAX_COLUMNS: usize = 16;

/// What the raise columns are.
#[derive(Clone, Debug, PartialEq, Serialize)]
pub enum Raises {
    /// Bet sizes, one list before the flop and one after it.
    Sizes {
        preflop: Vec<Bet>,
        postflop: Vec<Bet>,
    },
    /// The target's own menu at the decision.
    Menu,
}

/// An action grid.
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct Grid {
    pub name: String,
    pub raises: Raises,
}

impl Grid {
    /// The grid by name: `wide-t` (LBR6-wide-T's sizes), `fcpa` (pot and all in on every
    /// street), `menu` (the target's own), or `wide-h` (LBR6-wide-H's sizes: refused unless
    /// `held_out_allowed`, which only a registered gate may set).
    pub fn named(name: &str, held_out_allowed: bool) -> Result<Grid, String> {
        let raises = match name {
            "wide-t" | "wide" => Raises::Sizes {
                preflop: lbr6::bets_wide_preflop(),
                postflop: lbr6::bets_wide(),
            },
            "fcpa" => Raises::Sizes {
                preflop: lbr6::bets_fcpa(),
                postflop: lbr6::bets_fcpa(),
            },
            "wide-h" => {
                if !held_out_allowed {
                    return Err(
                        "wide-h is LBR6-wide-H's grid, held back for gates (ROADMAP 2.6): \
                                only a gate registered in docs/research/seeds.json may run it"
                            .into(),
                    );
                }
                Raises::Sizes {
                    preflop: lbr6::bets_wide_h_preflop(),
                    postflop: lbr6::bets_wide_h(),
                }
            }
            "menu" => Raises::Menu,
            other => {
                return Err(format!(
                    "unknown grid {other:?}: wide-t, fcpa, menu (or wide-h for a gate)"
                ))
            }
        };
        let name = if name == "wide" { "wide-t" } else { name };
        Ok(Grid {
            name: name.to_string(),
            raises,
        })
    }

    /// The number of columns.
    pub fn columns(&self) -> usize {
        match &self.raises {
            Raises::Sizes { preflop, postflop } => 2 + preflop.len().max(postflop.len()),
            Raises::Menu => 2 + MENU_RAISES,
        }
    }

    /// A name for each column, for reports.
    pub fn column_names(&self) -> Vec<String> {
        let mut out = vec!["fold".to_string(), "check or call".to_string()];
        match &self.raises {
            Raises::Sizes { preflop, postflop } => {
                for j in 0..preflop.len().max(postflop.len()) {
                    let name = |b: Option<&Bet>| b.map_or("-".to_string(), bet_name);
                    out.push(format!(
                        "preflop {}, postflop {}",
                        name(preflop.get(j)),
                        name(postflop.get(j))
                    ));
                }
            }
            Raises::Menu => {
                for j in 0..MENU_RAISES {
                    out.push(format!("menu raise {}", j + 1));
                }
            }
        }
        out
    }

    /// The real action of each column at `state` for the player to act (who must be `me`),
    /// `None` where the column is masked. `target` answers the `menu` grid.
    pub fn options(&self, state: &State, target: &dyn Target, out: &mut Vec<Option<Action>>) {
        out.clear();
        out.resize(self.columns(), None);
        let legal = state.legal_actions();
        if legal.fold {
            out[0] = Some(Action::Fold);
        }
        out[1] = Some(if legal.check {
            Action::Check
        } else {
            Action::Call
        });
        let Some(range) = legal.raise else {
            return;
        };
        let mut seen: Vec<Chips> = Vec::new();
        match &self.raises {
            Raises::Sizes { preflop, postflop } => {
                let bets = if state.street() == Street::Preflop {
                    preflop
                } else {
                    postflop
                };
                let me = state.current_player().expect("someone is to act");
                let mut one = Vec::new();
                for (j, bet) in bets.iter().enumerate() {
                    lbr6::raise_targets(std::slice::from_ref(bet), state, me, range, &mut one);
                    if let Some(&to) = one.first() {
                        if !seen.contains(&to) {
                            seen.push(to);
                            out[2 + j] = Some(Action::RaiseTo(to));
                        }
                    }
                }
            }
            Raises::Menu => {
                let Some(menu) = target.menu(&PublicState::new(state)) else {
                    return;
                };
                let mut raises: Vec<Chips> = menu
                    .iter()
                    .filter_map(|a| match a {
                        Action::RaiseTo(to) if legal.allows(*a) => Some(*to),
                        _ => None,
                    })
                    .collect();
                raises.sort_unstable();
                raises.dedup();
                for (j, to) in raises.into_iter().take(MENU_RAISES).enumerate() {
                    out[2 + j] = Some(Action::RaiseTo(to));
                }
            }
        }
    }
}

/// A short name for a bet size.
pub fn bet_name(b: &Bet) -> String {
    match b {
        Bet::Pot(f) => format!("{f} pot"),
        Bet::MinRaise => "min-raise".into(),
        Bet::OpenBb(x) => format!("open {x} bb"),
        Bet::BetPot(f) => format!("bet {f} pot"),
        Bet::AllIn => "all in".into(),
    }
}
