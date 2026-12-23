//! Counts a table tree's two-player turn starts (one leaf table each for the depth-limited
//! search), merged limp lines' shared postflop trees counted once. A counting helper for
//! `results/sizes_k200.md`, not part of the engine. To run it, copy it to
//! `engine/crates/abstract_game/examples/` of a checkout with the menus it names and
//!
//!     cargo run --release -p abstract_game --example turn_starts -- "limp=sb" "limp=merged" "MENU limp=RULE"
//!
//! The first two must print 45999 and 120922.

use std::collections::{HashMap, HashSet};

use abstract_game::{menu_spec::parse_table_menus, table_root, Limp, Offers, TableMenus};
use nlhe::{Action, Chips, State, Street, MAX_PLAYERS};

/// Who is in and what each seat has put in.
type Key = (u8, [Chips; MAX_PLAYERS]);

fn key(state: &State) -> Key {
    let n = state.num_players();
    let mut committed = [0; MAX_PLAYERS];
    committed[..n].copy_from_slice(&state.committed()[..n]);
    let folded = (0..n).filter(|&i| state.is_folded(i)).fold(0, |f, i| f | 1 << i);
    (folded, committed)
}

fn players_in(state: &State) -> usize {
    (0..state.num_players()).filter(|&i| !state.is_folded(i)).count()
}

struct Walk<'a> {
    menus: &'a TableMenus,
    below: HashMap<Key, u64>,
    /// Flop starts that merged limp lines have already reached.
    merged: HashSet<Key>,
}

impl Walk<'_> {
    fn children(&self, state: &State) -> Vec<(Action, State)> {
        let mut actions = Vec::new();
        self.menus.offer(state, &mut actions);
        let play = |a: Action| {
            let mut next = state.clone();
            next.apply(a).expect("the menus offer legal actions");
            (a, next)
        };
        actions.into_iter().map(play).filter(|(_, n)| !n.is_terminal()).collect()
    }

    /// Two-player turn starts below a flop decision.
    fn flop(&self, state: &State) -> u64 {
        let below = |n: &State| match n.street() {
            Street::Flop => self.flop(n),
            Street::Turn => (players_in(n) == 2) as u64,
            _ => 0,
        };
        self.children(state).iter().map(|(_, n)| below(n)).sum()
    }

    fn preflop(&mut self, state: &State, limped: bool, raised: bool) -> u64 {
        let seat = state.current_player().expect("someone to act");
        let mut total = 0;
        for (action, next) in self.children(state) {
            // A limp the small-blind rule doesn't allow.
            let limped = limped || (!raised && action == Action::Call && seat != state.small_blind_seat());
            let raised = raised || matches!(action, Action::RaiseTo(_));
            match next.street() {
                Street::Preflop => total += self.preflop(&next, limped, raised),
                Street::Flop => {
                    let k = key(&next);
                    if self.menus.limp == Limp::Merged && limped && !self.merged.insert(k) {
                        continue;
                    }
                    let known = self.below.get(&k).copied();
                    let n = known.unwrap_or_else(|| self.flop(&next));
                    self.below.insert(k, n);
                    total += n;
                }
                _ => {}
            }
        }
        total
    }
}

fn main() {
    for spec in std::env::args().skip(1) {
        let menus = parse_table_menus(&spec).expect("a menu spec");
        let root = table_root(6, 100).expect("a table");
        let mut walk = Walk { menus: &menus, below: HashMap::new(), merged: HashSet::new() };
        println!("{} | {spec}", walk.preflop(&root, false, false));
    }
}
