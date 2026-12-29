//! Books what a council's account would (`council::account`) while an attacker strikes. For the examples `strike` and `lone`.

use std::sync::{Arc, Mutex};

use arena::{Agent, Player, View};
use blueprint::seat::visible_state;
use council::account::paid;
use council::agent::Council;
use lbr6::agent::strategy_agent;
use lbr6::opponents::Opponent;
use lbr6::player::Shared;

/// Sits in the chair behind the attacker, plays as it should, and books the attacker's hands.
struct Clerk {
    seat: Box<dyn Player>,
    /// Holds our own file.
    plain: Arc<Council>,
    salt: u64,
    booked: Arc<Mutex<Vec<f64>>>,
}

impl Player for Clerk {
    fn begin_hand(&mut self, view: &View<'_>) {
        self.seat.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> nlhe::Action {
        self.seat.act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.seat.end_hand(view);
        let n = view.num_players();
        let attacker = (view.seat() + n - 1) % n;
        let gave = if view.shown(attacker).is_some() { paid(&visible_state(view), attacker, self.plain.file(), self.salt) } else { 0.0 };
        self.booked.lock().expect("no thread has died").push(gave);
    }
}

/// The clerk plays `strategy` in this opponent's chair, which must be the one behind the attacker. `plain` holds our own file.
pub fn seat(opponent: &mut Opponent, strategy: &Shared, plain: &Arc<Council>, salt: u64, booked: &Arc<Mutex<Vec<f64>>>) {
    let (strategy, plain, booked) = (Arc::clone(strategy), Arc::clone(plain), Arc::clone(booked));
    opponent.seat = Some(Arc::new(move |name: &str| {
        let (inner, plain, booked) = (strategy_agent(name, Arc::clone(&strategy)), Arc::clone(&plain), Arc::clone(&booked));
        Agent::new(name, move || Box::new(Clerk { seat: inner.player(), plain: Arc::clone(&plain), salt, booked: Arc::clone(&booked) }) as Box<dyn Player>)
    }));
}

/// The hands, blinds a hand and the error. The threads end in any order: sorted, so that the same run writes the same figures.
pub fn sums(booked: &Mutex<Vec<f64>>) -> (f64, f64, f64) {
    let mut booked = std::mem::take(&mut *booked.lock().expect("no thread has died"));
    booked.sort_by(f64::total_cmp);
    let n = booked.len() as f64;
    let mean = booked.iter().sum::<f64>() / n;
    (n, mean, (booked.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
}
