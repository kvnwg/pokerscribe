//! `opens=start`: the gate as the notes had it when the hand started. No move of the hand being played opens it or shuts it, so nobody can open it only when the cards are
//! good (`docs/research/runs/council/alone/PICKS.md`).

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::notes::Notes;
use nlhe::{Action, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

const RULE: &str = "toy?salt=9&home=seat&pays=0.1&credit=60&counts=now&copies=2&lent=1&rise=0.02";

fn council(options: &str) -> Arc<Council> {
    let (trial, options) = Trial::split(options).expect("options");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&options).expect("options").options).on_trial(trial))
}

/// Notes after `hands` hands that stand `above` the gate's line.
fn notes(council: &Council, hands: u32, above: f64) -> Notes {
    let mut notes = Notes::new(council.library());
    for _ in 0..3 {
        let now = council.stands(2, 0, &std::array::from_fn(|p| (p == 1).then_some(&notes)), 1)[0];
        let mut words: Vec<String> = notes.line().split(' ').map(String::from).collect();
        // Our file's own chance: the smaller it is, the surer the notes are.
        words[1] = format!("{:?}", words[1].parse::<f64>().expect("a number") - (above - now));
        notes = council.recall(&words.join(" "), hands).expect("notes");
    }
    notes.settle(0.0, 60.0);
    notes
}

#[test]
fn the_word_is_read_with_its_rules() {
    let start = |options: &str| Named::parse(options).map(|x| x.trial.start);
    assert_eq!((start(RULE), start(&format!("{RULE}&opens=start")), start(&format!("{RULE}&opens=any"))), (Ok(false), Ok(true), Ok(false)));
    for wrong in ["opens=start&notes=off&gate=off", "opens=start&gate=off", "opens=on", "opens="] {
        assert!(start(&format!("{RULE}&{wrong}")).is_err(), "{wrong}");
    }
}

fn of(him: usize, notes: &Notes) -> Known<'_> {
    std::array::from_fn(|p| (p == him).then_some(notes))
}

/// Two players: the small blind limps or raises, and the council sits in the big blind.
#[test]
fn no_move_of_the_hand_opens_the_gate_or_shuts_it() {
    let (usual, start) = (council(RULE), council(&format!("{RULE}&opens=start")));
    let game = Config::new(&[10_000; 2], 50, 100, 0, 0).expect("a table");
    let mut by_move = vec![];
    for action in [Action::Call, Action::RaiseTo(250)] {
        let mut s = State::from_seed(&game, 1_317_111);
        let him = s.current_player().expect("the small blind");
        s.apply(action).expect("a legal move");
        let us = s.current_player().expect("the big blind");
        // How much this one move says.
        let level = notes(&usual, 30, 0.0);
        let (says, _) = usual.stands_now(&s, &of(him, &level), him).expect("he is still in");
        assert!(says.is_finite() && says.abs() > 0.02, "{action:?} says {says}");
        by_move.push(says);
        // Notes half of that away from the line, on the other side.
        let near = notes(&usual, 30, -says / 2.0);
        assert!((usual.stands(2, us, &of(him, &near), him)[0] + says / 2.0).abs() < 1e-6);
        let before = says < 0.0;
        assert_eq!(usual.open_against(2, us, &of(him, &near))[him].is_some(), before);
        assert_eq!(usual.opens(&s, &of(him, &near)), !before, "{action:?}: the usual gate moves with the hand");
        assert_eq!(start.open_against(2, us, &of(him, &near))[him].is_some(), before);
        assert_eq!(start.opens(&s, &of(him, &near)), before, "{action:?}: this one stays as it was");
        // Far from the line nothing is different.
        for above in [-30.0, 30.0] {
            let far = notes(&usual, 30, above);
            assert_eq!((usual.opens(&s, &of(him, &far)), start.opens(&s, &of(him, &far))), (above > 0.0, above > 0.0));
        }
    }
    assert!(by_move[0] > 0.0 || by_move[1] > 0.0, "one of the two moves is weak: {by_move:?}");
}
