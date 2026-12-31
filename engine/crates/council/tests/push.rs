//! `push=X[:people|:stays]`: a margin of its own for a move that raises more than the file's (`council::push`, `docs/research/runs/council/rest/CARE.md`).

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::fixed::{turned, Asked, Clock, Followed};
use council::models::Kind;
use council::notes::Notes;
use council::push::{Against, Push};
use nlhe::{Action, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

fn council(words: &str) -> Council {
    let (trial, rest) = Trial::split(&format!("salt=1&home=seat&kinds=GTDR&gate=off&agree=off&hedge=0{words}")).expect("words");
    Council::new(Arc::new(toy::Toy), Named::parse(&format!("toy?{rest}")).expect("options").options).on_trial(trial)
}

/// Everybody folds or calls by the number of the hand, up to a few moves, or bets now and then, and it is somebody's turn.
fn spot(number: u64) -> Option<State> {
    let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
    let mut s = State::from_seed(&config, 1_322_561_000 + number);
    for turn in 0..number % 11 {
        s.current_player()?;
        let (all, luck) = (s.legal_actions(), arena::mix(number, turn) % 100);
        let raise = all.raise.filter(|_| luck > 88).map(|x| Action::RaiseTo(x.min_to));
        s.apply(raise.unwrap_or(if all.check { Action::Check } else if luck < 50 { Action::Fold } else { Action::Call })).expect("a legal move");
    }
    s.current_player().map(|_| turned(&s))
}

/// What the council says with the cards of whose turn it is, where the file would check, fold or, `calling`, call.
fn answer(council: &Council, s: &State, calling: bool, known: &Known) -> (Action, Action) {
    let us = s.current_player().expect("our turn");
    let home = if s.legal_actions().check { Action::Check } else if calling { Action::Call } else { Action::Fold };
    let mut followed = Followed::default();
    followed.follow(s, us);
    (home, council.answer(s, &[Asked { hand: s.hole_cards(us), homes: vec![home] }], &mut followed, known, &Clock::default())[0][0])
}

fn raises(x: Action) -> bool {
    matches!(x, Action::RaiseTo(_))
}

#[test]
fn the_word() {
    let push = |words: &str| Trial::split(words).map(|x| x.0.push);
    assert_eq!((Trial::default().push, push("salt=1")), (None, Ok(None)));
    for (word, care, against) in [("push=1", 1.0, Against::Everybody), ("push=1.3:people", 1.3, Against::People), ("push=0.5:stays", 0.5, Against::Stays)] {
        assert_eq!(push(word), Ok(Some(Push { care, against })), "{word}");
    }
    assert!(["push=", "push=on", "push=-1", "push=11", "push=1:", "push=1:folk", "push=1:stays:people", "push=NaN"].iter().all(|x| push(x).is_err()));
    assert!(["push=1", "push=1:people", "push=1:stays"].iter().all(|x| Named::parse(&format!("toy?salt=1&agree=off&{x}")).is_err()), "no name asks for it");
}

/// As much care as elsewhere changes nothing. With more of it the council raises more than the file less often, and what it does otherwise stays to the letter.
#[test]
fn it_touches_raises_only() {
    let nobody: Known = [None; 6];
    let (plain, same, more, most) = (council("&margin=0.7"), council("&margin=0.7&push=0.7"), council("&margin=0.7&push=1.5"), council("&margin=0.7&push=10"));
    let mut count = [0; 3];
    for (n, s) in (0..150).filter_map(|n| Some((n, spot(n)?))) {
        let (home, usual) = answer(&plain, &s, n % 2 == 0, &nobody);
        assert_eq!(answer(&same, &s, n % 2 == 0, &nobody).1, usual);
        let [some, few] = [&more, &most].map(|x| answer(x, &s, n % 2 == 0, &nobody).1);
        if raises(usual) {
            count[1] += raises(some) as u32;
            count[2] += raises(few) as u32;
        } else {
            assert_eq!([some, few], [usual; 2], "where it doesn't raise, more care for raises is nothing to it (the file: {home:?})");
        }
        count[0] += raises(usual) as u32;
    }
    assert!(count[0] > 20 && count[1] < count[0] && count[2] < count[1], "raises: {count:?}");
}

/// Notes in which the player is foretold by the kinds as `told` says (logarithms), and gave up `gave_up` of `met` times.
fn notes(council: &Council, told: [f64; 4], met: u32, gave_up: u32) -> Notes {
    let models = council.library().iter().zip(told).flat_map(|(kind, x)| vec![format!("{x:?}"); kind.len()]);
    let line = ["0.0".to_string(), "0.0".to_string()].into_iter().chain(models).collect::<Vec<_>>().join(" ");
    council.recall(&format!("{line} gives-up={met},{gave_up}"), 100).expect("notes")
}

/// `:people` and `:stays` ask as much as the notes say, and the one whom it is meant for most decides.
#[test]
fn as_far_as_the_notes_say() {
    let all = council("&push=1:stays");
    let kinds = Kind::of_letters("GTDR").expect("four kinds");
    let far = |word: &str, who: &[&Notes]| Push::of_word(word).expect("a word").how_far(&kinds, who.iter().copied());
    let near = |x: f64, y: f64| assert!((x - y).abs() < 1e-9, "{x}, not {y}");
    let fresh = notes(&all, [0.0; 4], 0, 0);
    let (made, people) = (notes(&all, [3.0, 0.0, 0.0, 0.0], 90, 80), notes(&all, [0.0, 0.0, 30.0, 0.0], 90, 30));
    near(far("1", &[&fresh]), 1.0);
    near(far("1:people", &[&fresh]), 0.5);
    near(far("1:stays", &[&fresh]), 0.5);
    // 80 of 90 is often, whoever he is; 30 of 90 is seldom, and counts for somebody of our making but not for one whom the taught network foretells.
    let (ours, taught) = (notes(&all, [30.0, 0.0, 0.0, 0.0], 90, 30), notes(&all, [0.0, 30.0, 0.0, 0.0], 90, 30));
    assert!(far("1:people", &[&ours]) < 0.001 && far("1:stays", &[&ours]) > 0.999);
    assert!(far("1:people", &[&taught]) < 0.001 && far("1:stays", &[&taught]) < 0.001);
    near(far("1:people", &[&made]), 2.0 / (3.0 + 3f64.exp()));
    assert!(far("1:people", &[&people]) > 0.999);
    assert_eq!(far("1:stays", &[&made]), far("1:people", &[&made]));
    assert!(far("1:stays", &[&people]) > 0.999);
    for word in ["1:people", "1:stays"] {
        assert_eq!(far(word, &[&made, &people, &fresh]), far(word, &[&people]));
        assert_eq!(far(word, &[]), 0.0);
    }
    assert_eq!(far("1", &[]), 1.0, "everybody is everybody, with notes or without");
    near(Push::of_word("1.3:stays").expect("a word").margin(0.7, &kinds, [&fresh].into_iter()), 1.0);
    let made = notes(&all, [60.0, 0.0, 0.0, 0.0], 90, 80);
    near(Push::of_word("1.3:stays").expect("a word").margin(0.7, &kinds, [&made].into_iter()), 0.7);
}

/// In the council it is the players who are still in. Notes go to a line and back, and a council that needs the count takes none without it.
#[test]
fn whoever_is_out_doesnt_matter_and_notes_are_kept() {
    let (plain, always, stays) = (council("&margin=0.7"), council("&margin=0.7&push=10"), council("&margin=0.7&push=10:stays"));
    let (gives_up, stays_in) = (notes(&stays, [900.0, 0.0, 0.0, 0.0], 90, 85), notes(&stays, [900.0, 0.0, 0.0, 0.0], 90, 30));
    assert_eq!(stays.recall(&stays_in.line(), 100).as_ref(), Ok(&stays_in));
    assert!(stays_in.line().contains(" gives-up=90,30") && stays.recall(&Notes::new(stays.library()).line(), 100).is_err() && stays.recall(&Notes::new(stays.library()).line(), 0).is_ok());
    assert!(!plain.recall(&stays_in.line(), 100).expect("a line").line().contains("gives-up"), "nobody else keeps it");
    let mut other = [0; 2];
    for (n, s) in (0..150).filter_map(|n| Some((n, spot(n)?))) {
        let us = s.current_player().expect("our turn");
        let last = (0..6).rev().find(|&p| p != us && !s.is_folded(p)).expect("somebody is still in");
        let say = |council: &Council, who: &dyn Fn(usize) -> bool| {
            let known: Known = std::array::from_fn(|p| (p != us).then_some(if who(p) { &stays_in } else { &gives_up }));
            answer(council, &s, n % 2 == 0, &known).1
        };
        let (without, with) = (say(&plain, &|_| false), say(&always, &|_| false));
        assert_eq!(say(&stays, &|p| s.is_folded(p)), without, "only somebody who is out stays in");
        assert_eq!(say(&stays, &|p| p == last), with, "one of those who are in is enough");
        other[0] += (without != with) as u32;
        other[1] += s.is_folded((us + 1) % 6) as u32;
    }
    assert!(other.iter().all(|&x| x > 5), "{other:?}: too little to say anything");
}
