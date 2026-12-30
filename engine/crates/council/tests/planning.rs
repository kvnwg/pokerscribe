//! Somebody who knows the others' ways and plans ahead (`council::planning`, `docs/research/runs/council/rest/PLANNING.md`): it sees no cards, and where nothing is left
//! for us to decide it is `judge_by` itself.

use std::sync::Arc;

use council::agent::{Council, Named};
use council::fixed::{judge_by, spot, turned, Asked, Clock, Followed, Others, Weighing};
use council::models::{Kind, Model};
use council::people::Moods;
use council::planning::Planner;
use nlhe::{Action, Config, Deal, State};

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

fn council() -> Council {
    let mut options = Named::parse("toy?salt=9&home=seat").expect("options").options;
    options.kinds = vec![Kind::Invented];
    Council::new(Arc::new(toy::Toy), options)
}

fn table(number: u64, stack: u32) -> State {
    let config = Config::new(&[stack as _; 6], 50, 100, 0, number as usize % 6).expect("a table");
    State::from_seed(&config, 1_320_692_500 + number)
}

fn home(s: &State) -> Action {
    if s.legal_actions().check { Action::Check } else { Action::Fold }
}

/// By seat of the turned hand: one player of the council's own for everybody.
fn five(council: &Council) -> [Option<(usize, &Model)>; 6] {
    std::array::from_fn(|k| Some((k, &council.library()[0][k])))
}

fn inside() -> Weighing {
    Weighing { margin: 0.0, deals: 16.0 / 96.0, ..Weighing::usual(0.0) }
}

/// Its move at `s`, and how many later decisions it thought of.
fn planned(council: &Council, s: &State) -> (Action, usize) {
    let (hand, home) = (s.hole_cards(s.current_player().expect("our turn")), home(s));
    let s = turned(s);
    let mut followed = Followed::default();
    followed.follow(&s, s.current_player().expect("our turn"));
    let mut planner = Planner::new(hand, five(council), [Moods::default(); 6], council.file(), inside(), spot(&s));
    (planner.act(&s, home, &mut followed), planner.asked())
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

/// Whoever still sits there pushed everything in and we are the last: no later decision, so the same deals and the same answer as `judge_by`'s.
#[test]
fn where_nothing_is_left_to_decide_it_is_judge_by_itself() {
    let council = council();
    let (mut asked, mut stays) = (0, 0);
    for number in 0..120 {
        let mut s = table(number, 300 + 50 * (number as u32 % 9));
        for _ in 0..4 {
            s.apply(Action::Fold).expect("a legal move");
        }
        s.apply(Action::RaiseTo(s.legal_actions().raise.expect("a raise").max_to)).expect("all in");
        let hand = s.hole_cards(s.current_player().expect("our turn"));
        let (plan, later) = planned(&council, &s);
        let s = turned(&s);
        let known = five(&council).map(|x| x.map(|(i, m)| vec![(i, m, 1.0)]).unwrap_or_default());
        let us = s.current_player().expect("our turn");
        let others = Others::at(&s, vec![std::array::from_fn(|k| if k == us || s.is_folded(k) { vec![] } else { known[k].clone() })]);
        let mut followed = Followed::default();
        followed.follow(&s, us);
        let ask = [Asked { hand, homes: vec![Action::Fold] }];
        let whole = Weighing { deals: 1.0, ..inside() };
        let judged = judge_by(&s, &others, &[0], &ask, &mut followed, council.file(), &whole, spot(&s), &Clock::default())[0][0];
        assert_eq!((plan, later), (judged, 0), "hand {number}");
        asked += 1;
        stays += (plan == Action::Call) as usize;
    }
    assert!(stays > 10 && stays < asked - 10, "{stays} calls of {asked}: too little to say anything");
}

/// The others' true cards and the board to come are nothing to it, and asked twice it says the same.
#[test]
fn it_sees_no_cards_but_its_own() {
    let council = council();
    let (mut asked, mut thought, mut changed) = (0, 0, 0);
    for s in (0..45).filter_map(went_on) {
        let (us, deal, seen) = (s.current_player().expect("our turn"), s.deal(), s.board().len());
        let mut cards: Vec<_> = (0..6).filter(|k| *k != us).flat_map(|k| deal.hole[k]).chain(deal.board[seen..].iter().copied()).collect();
        cards.rotate_left(3);
        let mut other = Deal { hole: deal.hole, board: deal.board };
        for (at, k) in (0..6).filter(|k| *k != us).enumerate() {
            other.hole[k] = [cards[2 * at], cards[2 * at + 1]];
        }
        other.board[seen..].copy_from_slice(&cards[10..]);
        let swapped = s.with_deal(other).expect("the same cards");
        assert_ne!(s.hole_cards((us + 1) % 6), swapped.hole_cards((us + 1) % 6));
        let answer = planned(&council, &s);
        assert_eq!(answer, planned(&council, &swapped));
        asked += 1;
        thought += (answer.1 > 0) as usize;
        changed += (answer.0 != home(&s)) as usize;
    }
    assert!(asked > 25 && thought > 20 && changed > 3, "{asked} spots, {thought} with later decisions, {changed} other moves: too little to say anything");
}
