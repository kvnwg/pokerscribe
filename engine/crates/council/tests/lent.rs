//! Types of player that a program lends the learned kind (`Council::with_types`), for measurements only (`docs/research/runs/council/rest/README.md`).

use std::sync::{Arc, Mutex};

use arena::{play_sessions, SessionConfig, SessionSeen};
use council::agent::{agent, Council, Named, Trial};
use council::learned::Types;
use council::models::lend;
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

const WORDS: &str = "salt=1&home=seat&kinds=T&agree=off&gate=off";

/// Every move of two short sessions beside players who call everything.
fn moves(council: Council) -> Vec<Action> {
    let config = SessionConfig { hands: 20, threads: 1, ..SessionConfig::new(1_317_111, 2) };
    let caller = arena::bots::builtin("call").expect("a bot");
    let all: Mutex<Vec<Action>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| all.lock().expect("no thread has died").extend(x.hand.state.history().iter().map(|m| m.action));
    play_sessions(&config, &[agent("council", Arc::new(council))], &|_| vec![caller.clone(); 5], &seen).expect("a table");
    all.into_inner().expect("no thread has died")
}

fn council(lent: Option<usize>) -> Council {
    let (trial, words) = Trial::split(WORDS).expect("options");
    let council = Council::new(Arc::new(toy::Toy), Named::parse(&format!("file?{words}")).expect("options").options);
    lent.into_iter().fold(council, Council::with_types).on_trial(trial)
}

#[test]
fn a_type_that_fits_better_changes_how_we_play() {
    let ours = Types::from_bytes(include_bytes!("../data/types-small.bin")).expect("the file in the repo is whole");
    // Somebody who never folds and never raises, like the players at this table.
    let calls = Types::of(1, |_, _, _| [0.0, 0.5, 0.5, 0.0], ours.sizes.clone());
    let (plain, again, with) = (moves(council(None)), moves(council(None)), moves(council(Some(lend(calls)))));
    assert_eq!(plain, again);
    assert_ne!(plain, with, "the notes find the type that fits, and the council plays by it");
}
