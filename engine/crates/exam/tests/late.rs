//! What two bots win apart from the turn on, worked out whole (`exam::late`): against a count by hand, and against the forks.

use std::sync::Arc;

use arena::mix;
use exam::forks::{Arm, Five, Hands, Job, New, Plays, Remembers, Rivers, Shared, Turns, HERO};
use exam::late::{Late, Who};
use lbr::{card_mask, ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State, Street};
use search::cards::{combo_cards, NUM_COMBOS};
use search::real::{config, rebuild};
use search::table::RoundRoot;

/// It bets with what it likes, high cards or (`turned`, on these streets, if they began with two players) low ones, by `size` of the pot, and calls the more the more it likes them.
#[derive(Clone, Copy)]
struct Cards {
    turned: &'static [Street],
    size: f64,
}

const PLAIN: Cards = Cards { turned: &[], size: 0.5 };

impl Strategy for Cards {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let legal = public.legal_actions();
        let high = (hole[0] / 4 + hole[1] / 4) as f64 / 24.0;
        let two = || RoundRoot::at(public, public.street()).and_then(|r| r.heads_up()).is_some();
        let turned = self.turned.contains(&public.street()) && two();
        let likes = if turned { 1.0 - high } else { high };
        let size = if turned { self.size } else { 0.5 };
        let bets = public.history().iter().filter(|m| m.street == public.street() && matches!(m.action, Action::RaiseTo(_))).count();
        let mut left = 1.0;
        if let (Some(raise), true) = (legal.raise, bets < 2) {
            let to = public.max_bet() + (public.pot().max(200) as f64 * size) as u32;
            let p = 0.6 * likes * likes;
            out.push(Action::RaiseTo(to.max(raise.min_to).min(raise.max_to)), p);
            left -= p;
        }
        if legal.check {
            return out.push(Action::Check, left);
        }
        let call = left * likes;
        out.push(Action::Call, call);
        out.push(Action::Fold, left - call);
    }
}

fn late(ours: [Cards; 2], theirs: Cards, rare: f64) -> Late {
    let who = |x: Cards| Who::new(Arc::new(x) as Shared);
    Late { file: Arc::new(PLAIN), ours: ours.map(who), theirs: who(theirs), slow: false, rivers: 48, rare }
}

const LATE: Cards = Cards { turned: &[Street::Turn, Street::River], size: 0.25 };
const BIG: Cards = Cards { turned: &[Street::Turn], size: 4.0 };

/// What `ours` wins with one hand against one hand of his, by every move and every river card, less what it had put in.
fn by_hand(state: &State, ours: &Cards, theirs: &Cards, hands: [[Card; 2]; 2], him: usize, dead: u64) -> f64 {
    if state.current_player().is_none() || state.street() == Street::River && state.history().last().unwrap().street == Street::Turn {
        let paid = state.committed()[HERO] as f64;
        if state.is_folded(HERO) {
            return -paid;
        }
        if state.is_folded(him) {
            return state.pot() as f64 - paid;
        }
        if state.history().last().unwrap().street == Street::Turn {
            let used = dead | card_mask(&state.board()[..4]) | card_mask(&hands[0]) | card_mask(&hands[1]);
            let cards: Vec<Card> = (0..52).filter(|&c| used & (1 << c) == 0).collect();
            let on = |&card: &Card| {
                let board: Vec<Card> = state.board()[..4].iter().copied().chain([card]).collect();
                match state.current_player() {
                    Some(_) => play(&rebuild(&config(&PublicState::new(state)), state.history(), &board), ours, theirs, hands, him, dead),
                    None => won(state, &board, hands),
                }
            };
            return cards.iter().map(on).sum::<f64>() / cards.len() as f64;
        }
        return won(state, state.board(), hands);
    }
    play(state, ours, theirs, hands, him, dead)
}

fn won(state: &State, board: &[Card], hands: [[Card; 2]; 2]) -> f64 {
    let value = |hand: [Card; 2]| board.iter().chain(&hand).fold(eval::Hand::new(), |h, &c| h.add(search::cards::eval_card(c))).eval().value();
    let (a, b) = (value(hands[0]), value(hands[1]));
    state.pot() as f64 * if a > b { 1.0 } else if a == b { 0.5 } else { 0.0 } - state.committed()[HERO] as f64
}

fn play(state: &State, ours: &Cards, theirs: &Cards, hands: [[Card; 2]; 2], him: usize, dead: u64) -> f64 {
    let mine = state.current_player() == Some(HERO);
    let mut probs = ActionProbs::new();
    (if mine { ours } else { theirs }).action_probs(&PublicState::new(state), hands[!mine as usize], &mut probs);
    let after = |&(action, p): &(Action, f64)| {
        let mut next = state.clone();
        next.apply(action).unwrap();
        p * by_hand(&next, ours, theirs, hands, him, dead)
    };
    probs.as_slice().iter().filter(|x| x.1 > 0.0).map(after).sum()
}

/// A turn of two, ours one of them, and the seat of the other.
fn turn(number: u64) -> (State, usize) {
    let us = (number % 2) as usize * 3;
    let mut s = State::from_seed(&nlhe::Config::new(&[10_000; 6], 50, 100, 0, 2 + us).unwrap(), mix(7, number));
    // Ours raises or calls, one other stays, and the flop is checked.
    while s.street() == Street::Preflop {
        let seat = s.current_player().unwrap();
        let action = match (seat == HERO || seat == 4, s.max_bet() > 100) {
            (true, false) => Action::RaiseTo(300),
            (true, true) => Action::Call,
            _ if s.legal_actions().check => Action::Check,
            _ => Action::Fold,
        };
        s.apply(action).unwrap();
    }
    while s.street() == Street::Flop {
        s.apply(Action::Check).unwrap();
    }
    let him = (1..6).find(|&x| !s.is_folded(x)).unwrap();
    (s, him)
}

#[test]
fn it_is_what_a_count_by_hand_gives() {
    for number in 0..6 {
        let (state, him) = turn(number);
        let dead = (0..6).filter(|&s| state.is_folded(s)).fold(0, |m, s| m | card_mask(&state.hole_cards(s)));
        let hands = [state.hole_cards(HERO), state.hole_cards(him)];
        let one = |hand: [Card; 2]| {
            let mut w = vec![0.0; NUM_COMBOS];
            (0..NUM_COMBOS).filter(|&c| card_mask(&combo_cards(c)) == card_mask(&hand)).for_each(|c| w[c] = 0.7);
            w
        };
        let got = late([LATE, BIG], Cards { turned: &[Street::River], size: 1.0 }, 0.0).worth(&state, him, dead | card_mask(state.board()), &one(hands[0]), &one(hands[1]), 5);
        let theirs = Cards { turned: &[Street::River], size: 1.0 };
        for (got, ours) in got.into_iter().zip([LATE, BIG]) {
            let want = by_hand(&state, &ours, &theirs, hands, him, dead);
            assert!((got - want).abs() < 1e-6 * (1.0 + want.abs()), "{number}: {got} {want}");
        }
    }
}

#[test]
fn over_many_hands_it_is_the_mean_of_every_pair() {
    // Three hands of each: every pair that can meet counts by both chances.
    let (state, him) = turn(1);
    let dead = (0..6).filter(|&s| state.is_folded(s)).fold(0, |m, s| m | card_mask(&state.hole_cards(s)));
    let gone = dead | card_mask(state.board());
    let open: Vec<usize> = (0..NUM_COMBOS).filter(|&c| card_mask(&combo_cards(c)) & gone == 0).collect();
    let (mut mine, mut his) = (vec![0.0; NUM_COMBOS], vec![0.0; NUM_COMBOS]);
    for (k, &p) in [0.2, 0.9, 0.5].iter().enumerate() {
        mine[open[100 + 217 * k]] = p;
        his[open[101 + 180 * k]] = 1.0 - p;
        his[open[100 + 217 * k]] += 0.3;
    }
    let got = late([LATE, PLAIN], BIG, 0.0).worth(&state, him, gone, &mine, &his, 5);
    for (got, ours) in got.into_iter().zip([LATE, PLAIN]) {
        let (mut sum, mut all) = (0.0, 0.0);
        for (a, p) in mine.iter().enumerate().filter(|x| *x.1 > 0.0) {
            for (b, q) in his.iter().enumerate().filter(|x| *x.1 > 0.0) {
                if card_mask(&combo_cards(a)) & card_mask(&combo_cards(b)) == 0 {
                    sum += p * q * by_hand(&state, &ours, &BIG, [combo_cards(a), combo_cards(b)], him, dead);
                    all += p * q;
                }
            }
        }
        assert!((got - sum / all).abs() < 1e-6, "{got} {}", sum / all);
    }
}

struct Chair(Shared);

impl Remembers for Chair {
    fn begin_session(&mut self, _: u64) {}
    fn begin_hand(&mut self, _: &arena::View<'_>) {}
    fn chances(&mut self, view: &arena::View<'_>) -> Vec<(Action, f64)> {
        let mut out = ActionProbs::new();
        self.0.action_probs(&PublicState::new(&search::agents::visible_state(view)), view.hole(), &mut out);
        out.as_slice().to_vec()
    }
    fn end_hand(&mut self, _: &arena::View<'_>) {}
    fn this_hand(&self) -> Option<Shared> {
        Some(Arc::clone(&self.0))
    }
}

fn mean(x: &[f64]) -> (f64, f64) {
    let n = x.len() as f64;
    let m = x.iter().sum::<f64>() / n;
    (m, (x.iter().map(|v| (v - m).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
}

/// The two in one chair, fork by fork or their turns whole.
fn job(ours: [Cards; 2], theirs: Cards, turns: Option<Turns>) -> Job {
    let new = |s: Cards| -> New { Arc::new(move || Box::new(Chair(Arc::new(s)))) };
    Job {
        plain: Arc::new(PLAIN),
        arms: vec![Arm { plays: Plays::Versus(ours.map(new)), same_before_flop: false }],
        five: Five::Strong(Arc::new(theirs)),
        his: None,
        lone: false,
        players: 0,
        seed: 1_318_968,
        hands: 100,
        stacks: arena::Stacks::Equal,
        chairs: 6,
        pairs: 6,
        ways: vec![Hands::All],
        own_parts: 1,
        last_cards: 1,
        own: None,
        whole_from: 0.0,
        awake: false,
        from_three: false,
        from_new: false,
        until: Street::River,
        asked: None,
        side: 0,
        pile: None,
        rivers: None,
        turns,
    }
}

/// The same as the forks of the two in one chair, and calmer; with spots taken by their pots and few river cards too.
#[test]
fn it_says_what_the_forks_say() {
    let theirs = Cards { turned: &[Street::Turn], size: 1.0 };
    let count = |turns: Option<Turns>| mean(&(0..60).map(|n| job([LATE, PLAIN], theirs, turns.clone()).row(n).unwrap().arms[0].ways[2] / 100.0).collect::<Vec<f64>>());
    let ((a, ea), (b, eb)) = (count(None), count(Some(Turns { pot: 40.0, rivers: 2, rare: 0.0, thinks: None })));
    println!("forks {a} ± {ea}, whole {b} ± {eb}");
    assert!((a - b).abs() < 4.0 * (ea * ea + eb * eb).sqrt(), "forks {a} ± {ea}, whole {b} ± {eb}");
    assert!(eb < ea && b.abs() > 4.0 * eb, "it has to see something: {b} ± {eb}");
}

#[test]
fn two_that_play_alike_leave_nothing_and_a_rare_line_is_the_file_s() {
    // If every line is rare, the file plays them all, whoever sits there.
    for (ours, rare) in [([LATE, LATE], 0.0), ([LATE, PLAIN], 1.1)] {
        let job = job(ours, BIG, Some(Turns { pot: 1.0, rivers: 2, rare, thinks: None }));
        let row = job.row(3).unwrap();
        assert_eq!(row.arms[0].streets[Street::Turn.index()], 0.0);
    }
    // The hands are the same whether their turns are counted whole or fork by fork, and so is what those who don't think in them see of them.
    let nets = |turns| job([LATE, PLAIN], BIG, turns).row(3).unwrap().arms[0].chips;
    assert_eq!(nets(None), nets(Some(Turns { pot: 40.0, rivers: 2, rare: 0.0, thinks: None })));
}

/// A river of two whose turn had more players: the same as the older way of working it out, and if the one who thinks plays as he does, the second figure is the first.
#[test]
fn a_river_of_two_is_worked_out_as_before() {
    let theirs = Cards { turned: &[Street::Turn], size: 1.0 };
    let rivers = |job: Job| -> Vec<(u64, [f64; 2])> {
        let rows = (0..12).flat_map(|n| job.row(n).unwrap().forks.remove(0));
        rows.filter(|f| f.street == Street::River.index()).map(|f| (f.deal, [f.value, f.thinks])).collect()
    };
    let before = rivers(Job { rivers: Some(Rivers { draws: 0, rare: 0.0 }), ..job([LATE, PLAIN], theirs, None) });
    let after = rivers(job([LATE, PLAIN], theirs, Some(Turns { pot: 1e9, rivers: 1, rare: 0.0, thinks: Some(Arc::new(theirs)) })));
    assert!(after.len() > 5, "{}", after.len());
    for (deal, [value, thinks]) in after {
        let had = before.iter().find(|x| x.0 == deal).expect("the same river").1[0];
        assert!((value - had).abs() < 1e-6 * (1.0 + had.abs()) && value == thinks, "{deal}: {value} {thinks} {had}");
    }
}

/// The second figure is the first one of a table where the other one plays so from the turn on.
#[test]
fn the_one_who_thinks_sits_there_from_the_turn_on() {
    /// As the file before the turn, and as another from there on.
    struct From(Cards);
    impl Strategy for From {
        fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
            (if public.street() < Street::Turn { PLAIN } else { self.0 }).action_probs(public, hole, out)
        }
    }
    let turns = |thinks| Some(Turns { pot: 40.0, rivers: 2, rare: 0.0, thinks });
    let theirs = |who: Shared, thinks| Job { five: Five::Strong(who), ..job([LATE, PLAIN], PLAIN, turns(thinks)) };
    let other = || Arc::new(From(Cards { turned: &[Street::Turn, Street::River], size: 1.0 })) as Shared;
    let spots = |job: Job| job.row(3).unwrap().forks.remove(0).into_iter().filter(|f| f.players == 2).map(|f| (f.deal, f.pot, f.value, f.thinks)).collect::<Vec<_>>();
    let (two, alone) = (spots(theirs(Arc::new(PLAIN), Some(other()))), spots(theirs(other(), None)));
    let mut seen = 0;
    for (deal, pot, value, thinks) in two {
        // The same turns; a river whose turn had more players came another way.
        if let Some(x) = alone.iter().find(|x| x.0 == deal && x.1 == pot) {
            assert_eq!(x.2, thinks, "{deal}");
            seen += u32::from(value != thinks);
        }
    }
    assert!(seen > 5, "{seen}");
}
