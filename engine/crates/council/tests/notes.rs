//! The notes' word on whether a player is like our file, with and without a cap on a single hand.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{agent, heard, Council, Named};
use council::notes::{Notes, GATE};
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

const NOTHING_NEW: [f64; 4] = [0.0; 4];

/// Plays our file, but in every fifth hand it moves all in at its first turn.
struct Loud {
    file: Box<dyn Player>,
    hands: u32,
}

impl Player for Loud {
    fn begin_hand(&mut self, view: &View<'_>) {
        self.hands += 1;
        self.file.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let home = self.file.act(view);
        if self.hands >= 5 {
            self.hands = 0;
            return view.raise_to(u32::MAX);
        }
        home
    }
}

/// By hand: how sure one council is that the first player isn't like our file, with a cap and without.
fn told(who: Agent, options: &str) -> Vec<Vec<(f64, f64)>> {
    let named = Named::parse(options).expect("options").options;
    let council = Arc::new(Council::new(Arc::new(toy::Toy), named));
    let told: Arc<Mutex<HashMap<u64, Vec<(f64, f64)>>>> = Arc::default();
    let write = Arc::clone(&told);
    let listener = move |session: u64, _hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
        if let (1, Some(notes)) = (me, notes.get(&0)) {
            let line = (notes.capped(NOTHING_NEW, 1.0), notes.unlike_us(NOTHING_NEW));
            write.lock().expect("no thread has died").entry(session).or_default().push(line);
        }
    };
    let councils = heard("council", council, Some(Arc::new(listener)));
    let config = SessionConfig { hands: 60, threads: 4, ..SessionConfig::new(1_317_111, 8) };
    play_sessions(&config, &[who], &|_| vec![councils.clone(); 5], &|_| ()).expect("a table");
    let told = std::mem::take(&mut *told.lock().expect("no thread has died"));
    told.into_values().collect()
}

fn file() -> Agent {
    let none = Named::parse("toy?kinds=none&notes=off&gate=off").expect("options").options;
    agent("file", Arc::new(Council::new(Arc::new(toy::Toy), none)))
}

fn open(sure: f64) -> bool {
    sure >= (GATE / (1.0 - GATE)).ln()
}

/// With the cap no hand adds more than it, whatever it is; what a hand says for "like us" counts whole.
#[test]
fn no_hand_says_more_than_the_cap() {
    let mut louder = 0;
    for hands in told(Agent::new("weak", || arena::bots::builtin("call").expect("a bot").player()), "toy?salt=9&loudest=1") {
        let mut before = (0.0, 0.0);
        for now in hands {
            let (capped, whole) = (now.0 - before.0, now.1 - before.1);
            assert!((capped - whole.min(1.0)).abs() < 1e-9, "{capped} of {whole}");
            louder += (whole > 1.0) as usize;
            before = now;
        }
    }
    assert!(louder > 10, "only {louder} hands were loud");
}

/// Somebody who plays our file but for an odd hand now and then: with the cap the gate is open for it less than half
/// as often. (The toy is a loose file, so nothing is as odd to it as a limp is to a trained one.)
#[test]
fn an_odd_hand_now_and_then_opens_the_gate_far_less() {
    let loud = || Agent::new("loud", || Box::new(Loud { file: file().player(), hands: 0 }));
    let sessions = told(loud(), "toy?salt=9&loudest=1");
    let share = |pick: fn(&(f64, f64)) -> f64| {
        let all: Vec<bool> = sessions.iter().flatten().map(|x| open(pick(x))).collect();
        all.iter().filter(|&&x| x).count() as f64 / all.len() as f64
    };
    let (capped, whole) = (share(|x| x.0), share(|x| x.1));
    println!("the gate is open after {:.0}% of the hands, with the cap {:.0}%", 100.0 * whole, 100.0 * capped);
    assert!(whole > 0.2 && 2.0 * capped < whole, "{whole} and {capped}");
    // and a weak player who is weak all the time still opens it
    let weak = told(Agent::new("weak", || arena::bots::builtin("call").expect("a bot").player()), "toy?salt=9&loudest=1");
    assert!(weak.iter().all(|hands| open(hands.last().expect("a hand").0)));
}
