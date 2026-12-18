//! N1's games (PREREG section 3): heads-up, blinds 50/100, equal stacks, on one of
//! `abstract_game`'s menus, and the network's five action columns.

use abstract_game::{ActionLabel, Menus};
use nlhe::{Action, Chips, Config, Deal, State};

/// The network's output columns: fold, check or call, the menu's first raise size, its
/// second, all in.
pub const COLUMNS: usize = 5;
pub const FOLD: usize = 0;
pub const CHECK_CALL: usize = 1;
pub const ALL_IN: usize = 4;

pub const SMALL_BLIND: Chips = 50;
pub const BIG_BLIND: Chips = 100;

/// One of N1's games.
#[derive(Clone, Debug, PartialEq)]
pub struct HuGame {
    pub name: String,
    /// Each player's starting stack in chips (2,000 at 20 big blinds).
    pub stack: Chips,
    pub menus: Menus,
}

impl HuGame {
    /// `pf20`, `pf10` (push or fold), `hu20`, `hu10` (the `small` menu, limps allowed).
    pub fn named(name: &str) -> Option<HuGame> {
        let (menus, bb) = match name {
            "pf20" => (Menus::push_fold(), 20),
            "pf10" => (Menus::push_fold(), 10),
            "hu20" => (Menus::small(), 20),
            "hu10" => (Menus::small(), 10),
            _ => return None,
        };
        Some(HuGame {
            name: name.to_string(),
            stack: bb * BIG_BLIND,
            menus,
        })
    }

    /// The table with `button` on the button (heads-up, the small blind).
    pub fn config(&self, button: usize) -> Config {
        Config::new(&[self.stack, self.stack], SMALL_BLIND, BIG_BLIND, 0, button)
            .expect("a valid heads-up table")
    }

    /// A new hand on `deal`.
    pub fn new_hand(&self, button: usize, deal: Deal) -> State {
        State::new(&self.config(button), deal).expect("a valid deal")
    }

    /// The largest payoff, the unit of the value targets: the stack.
    pub fn max_payoff(&self) -> f64 {
        self.stack as f64
    }
}

/// The menu's actions at `state` by column (`None` where the column has none).
///
/// Each raise takes the column of the first menu size (of `Menus::sizes` for the street and
/// the raises so far) that lands on its amount, 2 for the first and 3 for the second, or
/// the all-in column when it puts the actor all in. Sizes that land on one amount are one
/// action, so no column is given twice.
pub fn column_actions(menus: &Menus, state: &State) -> [Option<Action>; COLUMNS] {
    let (mut actions, mut labels) = (Vec::with_capacity(6), Vec::with_capacity(6));
    menus.labelled_actions(state, &mut actions, &mut labels);
    let mut out = [None; COLUMNS];
    for (a, l) in actions.into_iter().zip(labels) {
        let col = match l {
            ActionLabel::Fold => FOLD,
            ActionLabel::Check | ActionLabel::Call => CHECK_CALL,
            ActionLabel::Raise(mask) if mask & ActionLabel::ALL_IN != 0 => ALL_IN,
            ActionLabel::Raise(mask) => {
                let first = mask.trailing_zeros() as usize;
                assert!(
                    first < 2,
                    "a raise below all in from menu size {first}: the network has two such columns"
                );
                2 + first
            }
        };
        assert!(out[col].is_none(), "two actions in column {col}");
        out[col] = Some(a);
    }
    out
}

/// The legal mask of [`column_actions`].
pub fn mask_of(cols: &[Option<Action>; COLUMNS]) -> [bool; COLUMNS] {
    cols.map(|c| c.is_some())
}

#[cfg(test)]
mod tests {
    use super::*;
    use nlhe::Rng;

    /// The columns hold exactly the menu's actions, at every state of random hands on
    /// every game.
    #[test]
    fn the_columns_are_the_menus_actions() {
        let mut rng = Rng::new(1);
        for name in ["pf20", "pf10", "hu20", "hu10"] {
            let game = HuGame::named(name).unwrap();
            for hand in 0..2_000u64 {
                let button = (hand % 2) as usize;
                let mut s = game.new_hand(button, Deal::from_seed(hand, 2, button));
                while s.current_player().is_some() {
                    let cols = column_actions(&game.menus, &s);
                    let mut want = Vec::new();
                    game.menus.actions(&s, &mut want);
                    let mut got: Vec<Action> = cols.iter().flatten().copied().collect();
                    let key = |a: &Action| match a {
                        Action::Fold => 0,
                        Action::Check => 1,
                        Action::Call => 2,
                        Action::RaiseTo(x) => 10 + *x,
                    };
                    got.sort_by_key(key);
                    want.sort_by_key(key);
                    assert_eq!(got, want);
                    if let Some(Action::RaiseTo(to)) = cols[ALL_IN] {
                        let seat = s.current_player().unwrap();
                        assert_eq!(to, s.stacks()[seat] + s.bets()[seat]);
                    }
                    let legal: Vec<Action> = cols.iter().flatten().copied().collect();
                    let a = legal[rng.below(legal.len() as u64) as usize];
                    s.apply(a).unwrap();
                }
            }
        }
    }
}
