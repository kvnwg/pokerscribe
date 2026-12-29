//! Weak players whom an attacker can know: the exam's own, with dice that hang on the spot and the hand alone.

use std::sync::{Arc, Mutex};

use arena::{mix, Agent, Player, View};
use council::fixed::{spot, turned};
use lbr::{ActionProbs, PublicState, Strategy};
use lbr6::player::Shared;
use nlhe::{Action, Card};

/// A weak player whose dice depend on the spot and the hand alone, so that LBR6 can know them.
pub struct Steady {
    who: Agent,
    seed: u64,
    pool: Mutex<Vec<Box<dyn Player>>>,
}

impl Strategy for Steady {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        out.clear();
        let seat = public.current_player().expect("somebody is to act");
        let state = lbr6::agent_strategy::imagined(public, seat, hole);
        let (low, high) = (hole[0].min(hole[1]), hole[0].max(hole[1]));
        let dice = mix(mix(self.seed, spot(&turned(&state))), (low as u64) << 8 | high as u64);
        let mut player = self.pool.lock().expect("no thread has died").pop().unwrap_or_else(|| self.who.player());
        let action = player.act(&View::new(&state, seat, dice));
        self.pool.lock().expect("no thread has died").push(player);
        let legal = state.clone().apply(action).is_ok();
        out.push(if legal { action } else if state.legal_actions().check { Action::Check } else { Action::Fold }, 1.0);
    }
}

/// The first four of a table, as LBR6 reads them.
pub fn weak(table: Vec<Agent>, tables: u64, session: u64) -> Vec<Shared> {
    let seat = |(k, who)| Arc::new(Steady { who, seed: mix(tables, session * 10 + k as u64), pool: Mutex::default() }) as Shared;
    table.into_iter().take(4).enumerate().map(seat).collect()
}
