//! `level=on|off[:HAND]`: the same floor under our own file as under a model in the notes (`docs/research/runs/council/same_floor/README.md`).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{agent, heard, Council, Named, Trial};
use council::notes::Notes;
use council::reading::Level;
use council::File;

#[path = "common/loose.rs"]
mod loose;
#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}
impl File for loose::Loose {}

const HANDS: u32 = 60;
const ON: Level = Level { shown: true, hand: 0.001 };

fn council(words: &str) -> Council {
    let (trial, options) = Trial::split(words).expect("options");
    Council::new(Arc::new(toy::Toy), Named::parse(&format!("toy?{options}")).expect("options").options).on_trial(trial)
}

/// By session, hand and player: the notes after the hand, and in how many of the hands so far the player's cards were shown.
type Told = HashMap<(u64, u32, u32), Notes>;

/// We play our plain file's moves and keep notes on two who call everything, two who play another file and one of us.
fn play(words: &str) -> (Told, HashMap<(u64, u32), Vec<bool>>) {
    let told: Arc<Mutex<Told>> = Arc::default();
    let write = Arc::clone(&told);
    let listener = move |session: u64, hands: u32, _me: u32, notes: &HashMap<u32, Notes>| {
        write.lock().expect("no thread has died").extend(notes.iter().map(|(&id, x)| ((session, hands, id), x.clone())));
    };
    let us = heard("council", Arc::new(council(&format!("salt=9&home=seat&moves=off{words}"))), Some(Arc::new(listener)));
    let caller = || Agent::new("caller", || arena::bots::builtin("call").expect("a bot").player());
    let alone = |file: Arc<dyn File>| agent("alone", Arc::new(Council::new(file, Named::parse("x?kinds=none&notes=off&gate=off").expect("options").options)));
    let others = vec![caller(), alone(Arc::new(loose::Loose)), caller(), alone(Arc::new(loose::Loose)), alone(Arc::new(toy::Toy))];
    let shown: Mutex<HashMap<(u64, u32), Vec<bool>>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let s = &x.hand.state;
        let mut up = vec![false; 6];
        (0..6).for_each(|p| up[x.ids[p] as usize] = !s.is_folded(p) && s.active_mask().count_ones() > 1);
        shown.lock().expect("no thread has died").insert((x.session, x.number as u32 + 1), up);
    };
    let config = SessionConfig { hands: HANDS, threads: 4, ..SessionConfig::new(1_317_111, 6) };
    play_sessions(&config, &[us], &|_| others.clone(), &seen).expect("a table");
    let told = std::mem::take(&mut *told.lock().expect("no thread has died"));
    (told, shown.into_inner().expect("no thread has died"))
}

/// What a hand added to our file's part of the notes and to every model's.
fn added(told: &Told, (session, hands, id): (u64, u32, u32)) -> (f64, Vec<f64>) {
    let numbers = |hands: u32| told.get(&(session, hands, id)).map(|x| x.line().split_whitespace().skip(1).map(|x| x.parse::<f64>().expect("a number")).collect::<Vec<_>>());
    let after = numbers(hands).expect("notes");
    let before = numbers(hands - 1).unwrap_or(vec![0.0; after.len()]);
    let all: Vec<f64> = after.iter().zip(&before).map(|(a, b)| a - b).collect();
    (all[0], all[1..].to_vec())
}

#[test]
fn the_word_is_read() {
    let level = |x: &str| Trial::split(x).map(|x| x.0.level);
    assert_eq!(level(""), Ok(Level::default()));
    assert_eq!(level("level=off"), Ok(Level::default()));
    assert_eq!(level("level=on"), Ok(ON));
    assert_eq!(level("level=on:1e-4"), Ok(Level { shown: true, hand: 1e-4 }));
    ["level=1", "level=on:", "level=on:0", "level=on:0.1", "level=on:x"].iter().for_each(|x| assert!(level(x).is_err(), "{x}"));
    assert_eq!(Named::parse("f?salt=1&pays=0.19&level=on").map(|x| x.trial.level), Ok(ON));
    for wrong in ["f?level=on", "f?salt=1&notes=off&gate=off&level=on", "f?salt=1&level=2"] {
        assert!(Named::parse(wrong).is_err(), "{wrong}");
    }
}

/// `level=on` touches our file's part of hands with shown cards and nothing else, never downwards, so it never opens a hand that would have been shut.
#[test]
fn on_lifts_our_file_where_cards_were_shown_and_nothing_else() {
    let ((off, shown), (on, _)) = (play(""), play("&level=on"));
    assert_eq!(off, play("&level=off").0);
    assert_eq!(off.len(), on.len());
    let (mut lifted, mut hidden) = (0, 0);
    let us = council("salt=9&home=seat");
    for (&key, notes) in &on {
        let ((file, models), (file_on, models_on)) = (added(&off, key), added(&on, key));
        assert_eq!(models, models_on, "{key:?}: the models say the same");
        assert!(us.sureness(Some(notes)) <= us.sureness(Some(&off[&key])) + 1e-9, "{key:?}");
        if shown[&(key.0, key.1)][key.2 as usize] {
            assert!(file_on >= file - 1e-6, "{key:?}: {file_on} under {file}");
            lifted += (file_on > file + 1e-6) as usize;
        } else {
            assert!((file_on - file).abs() < 1e-9, "{key:?}: nothing was shown");
            hidden += 1;
        }
    }
    assert!(lifted > 50 && hidden > 500, "{lifted} lifted, {hidden} hidden");
}

/// A smaller floor for a whole hand lets a strange hand speak louder on both sides, and leaves every other hand as it was.
#[test]
fn a_smaller_floor_of_a_hand_works_on_both_sides() {
    let ((off, _), (low, _)) = (play(""), play("&level=off:1e-5"));
    let (old, new) = (0.001f64.ln(), 1e-5f64.ln());
    let (mut file, mut models) = (0, 0);
    for &key in low.keys() {
        let ((of_off, by_off), (of_low, by_low)) = (added(&off, key), added(&low, key));
        file += (of_low < old - 1e-6) as usize;
        models += by_low.iter().filter(|&&x| x < old - 1e-6).count();
        for (a, b) in by_off.iter().zip(&by_low).chain([(&of_off, &of_low)]) {
            assert!(*a >= old - 1e-6 && *b >= new - 1e-6, "{key:?}: {a} and {b}");
            assert!((a - b.max(old)).abs() < 1e-6, "{key:?}: {a} and {b}");
        }
    }
    assert!(file > 0 && models > 0, "{file} hands of our file and {models} of the models under 0.001");
}
