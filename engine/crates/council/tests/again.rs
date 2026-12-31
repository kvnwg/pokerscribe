//! `ahead=N:K`: when a move is played out, the council may be asked again at each later decision of ours (`council::again`,
//! `docs/research/runs/council/rest/PLANNING_BUILD.md`).

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial, Upper, LATE};
use council::cards::mask;
use council::fixed::{turned, Ahead, Asked, Clock, Followed};
use council::notes::Notes;
use nlhe::{Action, Card, Config, Deal, State};

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

const OPEN: &str = "salt=1&home=seat&kinds=GT&notes=off&gate=off&agree=off&margin=0&hedge=0";

fn council(words: &str) -> Council {
    let (trial, rest) = Trial::split(&format!("{OPEN}{words}")).expect("words");
    Council::new(Arc::new(toy::Toy), Named::parse(&format!("toy?{rest}")).expect("options").options).on_trial(trial)
}

fn table(number: u64, stack: u32) -> State {
    let config = Config::new(&[stack as _; 6], 50, 100, 0, number as usize % 6).expect("a table");
    State::from_seed(&config, 1_320_692_700 + number)
}

fn home(s: &State) -> Action {
    if s.legal_actions().check { Action::Check } else { Action::Fold }
}

fn answers(council: &Council, s: &State, hands: &[[Card; 2]]) -> Vec<Action> {
    answers_with(council, s, hands, &std::array::from_fn(|_| None))
}

fn answers_with(council: &Council, s: &State, hands: &[[Card; 2]], known: &Known) -> Vec<Action> {
    let home = home(s);
    let s = turned(s);
    let mut followed = Followed::default();
    followed.follow(&s, s.current_player().expect("our turn"));
    let asked: Vec<Asked> = hands.iter().map(|&hand| Asked { hand, homes: vec![home] }).collect();
    council.answer(&s, &asked, &mut followed, known, &Clock::default()).into_iter().map(|x| x[0]).collect()
}

fn ours(s: &State) -> [Card; 2] {
    s.hole_cards(s.current_player().expect("our turn"))
}

/// Everybody folds or calls by the number of the hand, up to a few moves.
fn went_on(number: u64) -> Option<State> {
    let mut s = table(number, 10_000);
    for turn in 0..number % 9 {
        s.current_player()?;
        let fold = !s.legal_actions().check && arena::mix(number, turn) % 100 < 50;
        s.apply(if fold { Action::Fold } else if s.legal_actions().check { Action::Check } else { Action::Call }).expect("a legal move");
    }
    s.current_player().map(|_| s)
}

#[test]
fn it_is_off_unless_a_name_asks_for_it() {
    let ahead = |words: &str| Trial::split(words).map(|x| x.0.ahead);
    assert_eq!(Trial::default().ahead, None);
    assert_eq!(ahead("salt=1"), Ok(None));
    assert_eq!(ahead("salt=1&ahead=16:4"), Ok(Some(Ahead { deals: 16.0, few: 4 })));
    for wrong in ["ahead=16", "ahead=4:4", "ahead=16:0", "ahead=200:4", "ahead=on"] {
        assert!(ahead(wrong).is_err(), "{wrong}");
    }
    let named = |words: &str| Named::parse(&format!("toy?salt=1{words}")).map(|x| (x.trial.ahead, x.trial.trust));
    assert_eq!(named(""), Ok((None, None)));
    assert_eq!(named("&ahead=16:4"), Ok((Some(Ahead { deals: 16.0, few: 4 }), None)));
    assert_eq!(named("&ahead=16:4&trust=10:0.3"), Ok((Some(Ahead { deals: 16.0, few: 4 }), Some(Upper { free: 10.0, rate: 0.3 }))));
    assert_eq!(named("&plans=file&trust=10:0.3"), Ok((None, Some(Upper { free: 10.0, rate: 0.3 }))));
    assert!(["&trust=10:0.3", "&ahead=16:4&trust=10", "&ahead=16:4&trust=10:0.3&notes=off"].iter().all(|x| named(x).is_err()));
}

/// The others' true cards and the board to come are nothing to it, and a hand gets the same answer alone and among others. It isn't the council without the word.
#[test]
fn it_sees_no_cards_and_each_hand_is_alone() {
    let (plain, ahead) = (council(""), council("&ahead=8:2"));
    let (mut asked, mut other) = (0, 0);
    for s in (0..30).filter_map(went_on) {
        let (us, deal, seen) = (s.current_player().expect("our turn"), s.deal(), s.board().len());
        let mut cards: Vec<_> = (0..6).filter(|k| *k != us).flat_map(|k| deal.hole[k]).chain(deal.board[seen..].iter().copied()).collect();
        cards.rotate_left(3);
        let mut swapped = Deal { hole: deal.hole, board: deal.board };
        for (at, k) in (0..6).filter(|k| *k != us).enumerate() {
            swapped.hole[k] = [cards[2 * at], cards[2 * at + 1]];
        }
        swapped.board[seen..].copy_from_slice(&cards[10..]);
        let alone = answers(&ahead, &s, &[ours(&s)]);
        assert_eq!(alone, answers(&ahead, &s.with_deal(swapped).expect("the same cards"), &[ours(&s)]));
        // Two more hands of ours, from cards that aren't on the board.
        let used = mask(s.board()) | mask(&ours(&s));
        let free: Vec<Card> = (0..52).filter(|c| used & 1 << c == 0).collect();
        let hands = [[free[0], free[1]], ours(&s), [free[20], free[33]]];
        assert_eq!(answers(&ahead, &s, &hands), hands.iter().map(|h| answers(&ahead, &s, &[*h])[0]).collect::<Vec<_>>());
        asked += 1;
        other += (alone != answers(&plain, &s, &[ours(&s)])) as usize;
    }
    assert!(asked > 15 && other > 2, "{asked} spots, {other} other moves: too little to say anything");
}

/// Everybody else is out or all in: there is no later decision, so the plan is like the others and the council says what it said without it.
#[test]
fn where_nothing_is_left_to_decide_it_changes_nothing() {
    let (plain, ahead) = (council(""), council("&ahead=16:4"));
    let mut calls = 0;
    for number in 0..60 {
        let mut s = table(number, 300 + 50 * (number as u32 % 9));
        for _ in 0..4 {
            s.apply(Action::Fold).expect("a legal move");
        }
        s.apply(Action::RaiseTo(s.legal_actions().raise.expect("a raise").max_to)).expect("all in");
        let answer = answers(&ahead, &s, &[ours(&s)]);
        assert_eq!(answer, answers(&plain, &s, &[ours(&s)]), "hand {number}");
        calls += (answer[0] == Action::Call) as usize;
    }
    assert!(calls > 5 && calls < 55, "{calls} calls of 60: too little to say anything");
}

/// `trust=`: the plan counts only while a weak kind explains everybody still in, and nobody of them came late; if not, the council says to the letter what it says without the plan.
#[test]
fn it_plans_only_against_those_whom_a_weak_kind_explains() {
    let words = |more: &str| {
        let (trial, rest) = Trial::split(&format!("salt=1&home=seat&kinds=GT&gate=off&agree=off&margin=0&hedge=0{more}")).expect("words");
        Council::new(Arc::new(toy::Toy), Named::parse(&format!("toy?{rest}")).expect("options").options).on_trial(trial)
    };
    let (plain, ahead, trusts) = (words("&log=off"), words("&ahead=8:2"), words("&ahead=8:2&trust=10:0.3"));
    let kinds = trusts.library().len();
    // What the notes hold on a player after so many hands: nothing but how far the kind that fits best is from him.
    let of = |council: &Council, far: f64, hands: u32| -> Notes {
        let by_kind: Vec<String> = (0..kinds).map(|k| format!("9.0,1.0,1.0,2.0,3.0,1.0,{:?}", far + 7.0 * (k != 1) as u8 as f64)).collect();
        council.recall(&format!("{} surprised={}", Notes::new(council.library()).line().split(" surprised=").next().expect("a line"), by_kind.join(";")), hands).expect("notes")
    };
    let mut count = [0; 3];
    // By chairs as the council counts them, from the button on: so the notes lie by chair, too.
    for s in (0..24).filter_map(went_on).map(|s| turned(&s)) {
        let us = s.current_player().expect("our turn");
        let live: Vec<usize> = (0..6).filter(|&p| p != us && !s.is_folded(p)).collect();
        let odd = live[0];
        // His bits, his hands, those of the others, whether the plan counts. The line after 100 hands is 40, after LATE hands 19.
        for (far, his, theirs, trusted) in [(0.0, 100, 100, true), (39.9, 100, 100, true), (40.1, 100, 100, false), (0.0, LATE, 300, true), (0.0, LATE - 1, 300, false), (0.0, LATE - 1, 40, true)] {
            let answer = |council: &Council| {
                let (one, rest) = (of(council, far, his), of(council, 1.0, theirs));
                let known: Known = std::array::from_fn(|p| if p == us { None } else if p == odd { Some(&one) } else { Some(&rest) });
                answers_with(council, &s, &[ours(&s)], &known)
            };
            let (without, with) = (answer(&plain), answer(&ahead));
            assert_eq!(answer(&trusts), if trusted { with.clone() } else { without.clone() }, "{far} bits after {his} hands, the others {theirs}");
            count[trusted as usize] += (with != without) as u32;
        }
        // Whoever is out of the hand doesn't matter.
        if let Some(gone) = (0..6).find(|&p| p != us && s.is_folded(p)) {
            let (one, rest) = (of(&trusts, 400.0, 100), of(&trusts, 1.0, 100));
            let known: Known = std::array::from_fn(|p| if p == us { None } else if p == gone { Some(&one) } else { Some(&rest) });
            let all: Known = std::array::from_fn(|p| (p != us).then_some(&rest));
            assert_eq!(answers_with(&trusts, &s, &[ours(&s)], &known), answers_with(&trusts, &s, &[ours(&s)], &all));
            count[2] += 1;
        }
    }
    assert!(count.iter().all(|&x| x > 2), "{count:?}: too little to say anything");
}
