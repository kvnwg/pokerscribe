//! Where the file has no stored answer, the council is quiet, and nobody is taken for a stranger because of it.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, View};
use council::agent::{agent, heard, Council, Named};
use council::cards::{mask, Starts};
use council::fixed::{turned, Asked, Clock, Followed};
use council::gaps::QUIET;
use council::notes::{Notes, GATE};
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State};
use rayon::prelude::*;

#[path = "common/holed.rs"]
mod holed;
#[path = "common/toy.rs"]
mod toy;

use holed::{Hole, Holed};

impl File for toy::Toy {}

fn council(hole: Hole, options: &str) -> Arc<Council> {
    let options = Named::parse(options).expect("options").options;
    Arc::new(Council::new(Arc::new(Holed(hole)), options))
}

/// How many of the players at the table a council takes for unlike our file after 100 hands, if they all play
/// our file as it would be without the hole.
fn taken_for_strangers(hole: Hole, options: &str) -> f64 {
    const HANDS: u32 = 100;
    let count: Arc<Mutex<[u32; 2]>> = Arc::default();
    let write = Arc::clone(&count);
    let listener = move |_, hands: u32, _, notes: &HashMap<u32, Notes>| {
        if hands == HANDS {
            let sure = notes.values().filter(|n| n.unlike_us([0.0; 4]) >= (GATE / (1.0 - GATE)).ln());
            let mut count = write.lock().expect("no thread has died");
            count[0] += sure.count() as u32;
            count[1] += 5;
        }
    };
    let ours = heard("council", council(hole, options), Some(Arc::new(listener)));
    let none = Named::parse("toy?kinds=none&notes=off&gate=off").expect("options").options;
    let other = agent("whole", Arc::new(Council::new(Arc::new(toy::Toy), none)));
    let config = SessionConfig { hands: HANDS, threads: 4, ..SessionConfig::new(1_317_111, 8) };
    play_sessions(&config, &[ours], &|_| vec![other.clone(); 5], &|_| ()).expect("a table");
    let count = *count.lock().expect("no thread has died");
    assert_eq!(count[1], 40);
    count[0] as f64 / count[1] as f64
}

#[test]
fn a_hole_makes_no_strangers() {
    let of = |options| taken_for_strangers(Hole::Unraised, options);
    let (as_said, quiet, most) = (of("x?salt=1&home=seat&quiet=off"), of("x?salt=1&home=seat"), of("x?salt=1&home=seat&quiet=1"));
    println!("taken at its word {as_said}, quiet {quiet}, only at its most {most}");
    assert!(as_said >= 0.4, "the hole is too small to say anything");
    assert_eq!((quiet, most), (0.0, 0.0));
    // The same without a salt, where the hand is read in another way.
    assert_eq!(of("x?"), 0.0);
}

/// Spots of hands in which everybody plays the toy file, or checks and calls.
fn spots(count: u64) -> Vec<State> {
    let mut spots = vec![];
    for number in 0..count {
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
        let mut s = State::from_seed(&config, 1_317_111_900 + number);
        for turn in 0.. {
            let Some(p) = s.current_player() else { break };
            let u = arena::mix(number, turn) % 100;
            let mut probs = ActionProbs::new();
            toy::Toy.action_probs(&PublicState::new(&s), s.hole_cards(p), &mut probs);
            let passive = if s.legal_actions().check { Action::Check } else { Action::Call };
            let action = if u < 55 { passive } else { probs.sample((u as f64 - 55.0) / 45.0).expect("a move") };
            if turn % 3 == number % 3 {
                spots.push(s.clone());
            }
            s.apply(action).expect("a legal move");
        }
    }
    spots
}

fn answers(council: &Council, s: &State, hands: &[[Card; 2]]) -> Vec<Vec<Action>> {
    let s = turned(s);
    let mut followed = Followed::default();
    followed.follow(&s, s.current_player().expect("our turn"));
    // Any legal moves do: a quiet council gives back what it was asked with.
    let legal = s.legal_actions();
    let home = if legal.check { Action::Check } else { Action::Fold };
    let asked: Vec<Asked> = hands.iter().map(|&hand| Asked { hand, homes: vec![home] }).collect();
    council.answer(&s, &asked, &mut followed, &[None; 6], &Clock::default())
}

/// The largest gap of those still in.
fn gap(file: &dyn File, s: &State) -> f64 {
    let s = turned(s);
    let us = s.current_player().expect("our turn");
    let mut followed = Followed::default();
    followed.follow(&s, us);
    let live = (0..6).filter(|&p| p != us && !s.is_folded(p));
    live.map(|p| followed.gap(file, p)).fold(0.0, f64::max)
}

/// Quiet for every hand once somebody still in has moved in a hole, and for a hand of ours that is in one.
/// Everywhere else the council says what it says without knowing of any hole.
#[test]
fn it_is_quiet_in_a_hole_and_only_there() {
    let sum = |hole: Hole| -> [usize; 4] {
        let told = council(hole, "x?salt=3&notes=off&gate=off");
        let untold = council(hole, "x?salt=3&notes=off&gate=off&quiet=off");
        let counts = spots(120).into_par_iter().map(|s| {
            let free = Starts::get().hands.iter().copied().filter(|h| mask(s.board()) & mask(h) == 0);
            let hands: Vec<[Card; 2]> = free.step_by(23).chain([[20, 1]].into_iter().filter(|h| mask(s.board()) & mask(h) == 0)).collect();
            let (now, before) = (answers(&told, &s, &hands), answers(&untold, &s, &hands));
            let public = PublicState::new(&s);
            let file_moves = if s.legal_actions().check { Action::Check } else { Action::Fold };
            let gap = gap(&Holed(hole), &s);
            let quiet = gap > QUIET;
            assert_eq!((told.hand_counts(|| gap), untold.hand_counts(|| gap)), (!quiet, true));
            let mut count = [0; 4];
            for ((hand, now), before) in hands.iter().zip(&now).zip(&before) {
                let ours = hole.is_at(&public, *hand);
                if quiet || ours {
                    assert_eq!(now[0], file_moves);
                    count[if quiet { 0 } else { 1 }] += 1;
                    count[2] += (before[0] != file_moves) as usize;
                } else {
                    assert_eq!(now, before);
                    count[3] += (now[0] != file_moves) as usize;
                }
            }
            count
        });
        counts.reduce(|| [0; 4], |a, b| std::array::from_fn(|k| a[k] + b[k]))
    };
    for hole in [Hole::Unraised, Hole::SevenDeuce] {
        let [others, ours, else_changed, changed] = sum(hole);
        println!("{hole:?}: quiet for others' moves {others}, for our hand {ours}; {else_changed} of them would have been changed; {changed} changed elsewhere");
        assert!(others > 0 && ours > 0 && else_changed > 0 && changed > 0, "too little to say anything");
    }
}

/// At the table too, with a salt and without one.
#[test]
fn at_the_table_it_makes_the_files_move_in_a_hole() {
    let hole = Hole::Unraised;
    for salt in ["", "&salt=3&home=seat"] {
        let of = |options: &str| agent("one", council(hole, &format!("x?notes=off&gate=off{salt}{options}")));
        let (told, untold, file) = (of(""), of("&quiet=off"), of("&kinds=none"));
        let act = |agent: &Agent, s: &State| {
            let mut player = agent.player();
            let view = View::new(s, s.current_player().expect("our turn"), 7);
            player.begin_hand(&view);
            player.act(&view)
        };
        let all: Vec<[bool; 2]> = spots(150).par_iter().filter(|s| {
            let hand = s.hole_cards(s.current_player().expect("our turn"));
            hole.is_at(&PublicState::new(s), hand)
        }).map(|s| [act(&told, s) == act(&file, s), act(&untold, s) == act(&file, s)]).collect();
        assert!(all.iter().all(|x| x[0]) && !all.iter().all(|x| x[1]), "{salt}: {} spots", all.len());
    }
}
