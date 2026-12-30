//! `ahead=N:K`: when a move is played out, the council may be asked again at each later decision of ours (`council::again`,
//! `docs/research/runs/council/rest/PLANNING_BUILD.md`).

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::cards::mask;
use council::fixed::{turned, Ahead, Asked, Clock, Followed};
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
    let home = home(s);
    let s = turned(s);
    let mut followed = Followed::default();
    followed.follow(&s, s.current_player().expect("our turn"));
    let known: Known = std::array::from_fn(|_| None);
    let asked: Vec<Asked> = hands.iter().map(|&hand| Asked { hand, homes: vec![home] }).collect();
    council.answer(&s, &asked, &mut followed, &known, &Clock::default()).into_iter().map(|x| x[0]).collect()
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
fn it_is_off_and_no_name_may_hold_it() {
    let ahead = |words: &str| Trial::split(words).map(|x| x.0.ahead);
    assert_eq!(Trial::default().ahead, None);
    assert_eq!(ahead("salt=1"), Ok(None));
    assert_eq!(ahead("salt=1&ahead=16:4"), Ok(Some(Ahead { deals: 16.0, few: 4 })));
    for wrong in ["ahead=16", "ahead=4:4", "ahead=16:0", "ahead=200:4", "ahead=on"] {
        assert!(ahead(wrong).is_err(), "{wrong}");
    }
    assert!(Named::parse("toy?salt=1").is_ok() && Named::parse("toy?salt=1&ahead=16:4").is_err());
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
