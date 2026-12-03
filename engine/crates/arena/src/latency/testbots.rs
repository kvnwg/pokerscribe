//! Players for checking the guard and the harness, never for strength: one that sleeps, one
//! that keeps a core busy, one that never answers, one that panics, one that answers
//! illegally. Each checks or calls when it does answer.

use std::time::{Duration, Instant};

use nlhe::Action;

use crate::{Agent, Player, View};

/// Sleeps `ms`, then checks or calls.
#[derive(Clone)]
pub struct Sleepy(pub u64);

impl Player for Sleepy {
    fn act(&mut self, view: &View<'_>) -> Action {
        std::thread::sleep(Duration::from_millis(self.0));
        view.check_or_call()
    }
}

/// Keeps one core busy for `ms`, then checks or calls.
#[derive(Clone)]
pub struct Spinner(pub u64);

impl Player for Spinner {
    fn act(&mut self, view: &View<'_>) -> Action {
        let t0 = Instant::now();
        let mut x = 0u64;
        while t0.elapsed() < Duration::from_millis(self.0) {
            x = std::hint::black_box(x.wrapping_mul(6364136223846793005).wrapping_add(1));
        }
        view.check_or_call()
    }
}

/// Panics at every decision.
#[derive(Clone)]
pub struct Panicky;

impl Player for Panicky {
    fn act(&mut self, _: &View<'_>) -> Action {
        panic!("a test player that fails");
    }
}

/// Answers with an action that is never legal.
#[derive(Clone)]
pub struct Illegal;

impl Player for Illegal {
    fn act(&mut self, _: &View<'_>) -> Action {
        Action::RaiseTo(0)
    }
}

/// `sleep:<ms>`, `spin:<ms>`, `hang` (sleeps an hour), `panic`, `illegal`.
pub fn by_name(name: &str) -> Option<Agent> {
    let ms = |p: &str| name.strip_prefix(p).and_then(|v| v.parse::<u64>().ok());
    Some(if let Some(t) = ms("sleep:") {
        Agent::of(name, Sleepy(t))
    } else if let Some(t) = ms("spin:") {
        Agent::of(name, Spinner(t))
    } else {
        match name {
            "hang" => Agent::of(name, Sleepy(3_600_000)),
            "panic" => Agent::of(name, Panicky),
            "illegal" => Agent::of(name, Illegal),
            _ => return None,
        }
    })
}
