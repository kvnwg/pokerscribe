//! The guess at a strong player who isn't one of us ([`council::flat`]): counted as the notes count our own file, and it tells a flatter player from a copy.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use blueprint::seat::visible_state;
use council::agent::{agent, heard, Council, Named};
use council::flat::{told, Flat};
use council::notes::Notes;
use lbr::{ActionProbs, PublicState};
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

const GUESSES: [Flat; 2] = [Flat { power: 1.0, slip: 0.0 }, Flat { power: 0.5, slip: 0.02 }];
const HANDS: u32 = 60;

/// Plays the toy, each chance to a power.
struct Flatter(f64);

impl Player for Flatter {
    fn act(&mut self, view: &View<'_>) -> Action {
        let state = visible_state(view);
        let mut probs = ActionProbs::new();
        toy::Toy.chances(&PublicState::new(&state), view.hole(), &mut probs);
        let weights: Vec<f64> = probs.as_slice().iter().map(|x| if x.1 > 0.0 { x.1.powf(self.0) } else { 0.0 }).collect();
        probs.as_slice()[view.pick(&weights)].0
    }
}

/// By session: what the notes of a council say of our file, for the first player after all hands, and what [`told`] adds up to, our file first.
fn play(who: Agent) -> Vec<(f64, Vec<f64>)> {
    let named = Named::parse("toy?salt=9").expect("options").options;
    let council = Arc::new(Council::new(Arc::new(toy::Toy), named));
    let notes: Arc<Mutex<HashMap<u64, f64>>> = Arc::default();
    let write = Arc::clone(&notes);
    let listener = move |session: u64, hands: u32, me: u32, all: &HashMap<u32, Notes>| {
        if let (HANDS, 1, Some(x)) = (hands, me, all.get(&0)) {
            let file = x.line().split(' ').nth(1).expect("our file").parse().expect("a number");
            write.lock().expect("no thread has died").insert(session, file);
        }
    };
    let councils = heard("council", council, Some(Arc::new(listener)));
    let sums: Mutex<HashMap<u64, Vec<f64>>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let s = &x.hand.state;
        let at = |id: u32| x.ids.iter().position(|&i| i == id).expect("a seat");
        let up: Vec<bool> = (0..6).map(|p| !s.is_folded(p) && s.active_mask().count_ones() > 1).collect();
        if let Some(now) = &told(s, at(1), &up, &toy::Toy, &GUESSES)[at(0)] {
            let mut sums = sums.lock().expect("no thread has died");
            let sum = sums.entry(x.session).or_insert(vec![0.0; 3]);
            sum.iter_mut().zip(now).for_each(|(a, b)| *a += b.max(1e-3).ln());
        }
    };
    let config = SessionConfig { hands: HANDS, threads: 4, ..SessionConfig::new(1_317_111, 12) };
    play_sessions(&config, &[who], &|_| vec![councils.clone(); 5], &seen).expect("a table");
    let (notes, sums) = (notes.lock().expect("no thread has died").clone(), sums.into_inner().expect("no thread has died"));
    assert_eq!((notes.len(), sums.len()), (12, 12));
    notes.into_iter().map(|(k, x)| (x, sums[&k].clone())).collect()
}

fn copy() -> Agent {
    let none = Named::parse("toy?kinds=none&notes=off&gate=off").expect("options").options;
    agent("file", Arc::new(Council::new(Arc::new(toy::Toy), none)))
}

#[test]
fn our_file_counts_as_in_the_notes() {
    for who in [copy(), Agent::new("flatter", || Box::new(Flatter(0.5)))] {
        for (notes, sums) in play(who) {
            assert!((notes - sums[0]).abs() < 1e-3 * notes.abs().max(1.0), "{notes} and {sums:?}");
            assert!((sums[1] - sums[0]).abs() < 1e-9, "the guess that changes nothing says something else: {sums:?}");
        }
    }
}

/// How much better the flat guess explains him than our file does, all sessions together.
fn better(who: Agent) -> f64 {
    play(who).iter().map(|x| x.1[2] - x.1[0]).sum()
}

#[test]
fn a_flatter_player_is_told_from_a_copy() {
    let (copy, flatter) = (better(copy()), better(Agent::new("flatter", || Box::new(Flatter(0.5)))));
    println!("the flat guess explains a copy {copy:.1} better, and a flatter player {flatter:.1}");
    assert!(copy < 0.0 && flatter > 0.0 && flatter - copy > 10.0, "{copy} and {flatter}");
}
