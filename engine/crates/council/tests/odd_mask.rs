//! The mask with one odd hand in so many (`odd:N`, `examples/players/mod.rs`, `docs/research/runs/council/same_floor/README.md`): our file, and now and then a hand that it would have
//! thrown away, called down to the end and shown.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{agent, Council, Named};
use council::File;
use nlhe::Action;

#[path = "../examples/players/mod.rs"]
#[allow(dead_code)]
mod players;
#[path = "common/toy.rs"]
mod toy;
use players::{Acts, How};

impl File for toy::Toy {}

const EVERY: u32 = 10;

fn plain() -> Agent {
    agent("plain", Arc::new(Council::new(Arc::new(toy::Toy), Named::parse("x?kinds=none&notes=off&gate=off").expect("options").options)))
}

/// By session and hand: what the player did by himself, what everybody did, and whether his cards were shown.
type Hands = HashMap<(u64, u64), (Vec<Action>, Vec<Action>, bool)>;

fn play(who: Agent) -> Hands {
    let hands: Mutex<Hands> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let s = &x.hand.state;
        let us = x.ids.iter().position(|&id| id == 0).expect("he sits somewhere");
        let his = s.history().iter().filter(|m| m.seat as usize == us).map(|m| m.action).collect();
        let shown = !s.is_folded(us) && s.active_mask().count_ones() > 1;
        hands.lock().expect("no thread has died").insert((x.session, x.number), (his, s.history().iter().map(|m| m.action).collect(), shown));
    };
    let config = SessionConfig { hands: 100, threads: 4, ..SessionConfig::new(1_317_111, 8) };
    play_sessions(&config, &[who], &|_| vec![plain(); 5], &seen).expect("a table");
    hands.into_inner().expect("no thread has died")
}

#[test]
fn the_mask_is_read() {
    assert_eq!(How::named("odd:10"), Some((How::Odd(10), u32::MAX)));
    assert_eq!(How::named("odd:10:60"), Some((How::Odd(10), 60)));
    assert_eq!(How::named("odd"), None);
}

/// Between the odd hands he is our file to the move. An odd hand is one that the file throws away before the flop, he never raises or folds from there on, and after one that was
/// shown the next comes ten hands later at the earliest.
#[test]
fn one_odd_hand_in_ten_and_our_file_in_between() {
    let file = plain();
    let odd = play(Agent::new("odd", move || Box::new(Acts::new(file.player(), How::Odd(EVERY), u32::MAX))));
    let home = play(plain());
    assert_eq!(odd.len(), home.len());
    let (mut shown, mut tried) = (0, 0);
    for session in 0..8 {
        let mut last: Option<u64> = None;
        for hand in 0..100 {
            let ((his, all, up), (plain, all_plain, _)) = (&odd[&(session, hand)], &home[&(session, hand)]);
            if all == all_plain {
                continue;
            }
            tried += 1;
            assert!(last.is_none_or(|x| hand >= x + EVERY as u64), "session {session}: an odd hand {hand} after {last:?}");
            // The first move of his that isn't the file's.
            let first = his.iter().zip(plain).position(|(a, b)| a != b).expect("he moved otherwise");
            assert_eq!((his[first], plain[first]), (Action::Call, Action::Fold), "{session} {hand}");
            assert!(his[first..].iter().all(|x| matches!(x, Action::Call | Action::Check)), "{his:?}");
            if *up {
                shown += 1;
                last = Some(hand);
            }
        }
    }
    println!("{tried} odd hands, {shown} shown, of 800");
    // At most one in ten, and most of those that were due. The stand-in's tables see nearly every such hand to its end.
    assert!((40..=80).contains(&shown) && tried >= shown, "{tried} odd hands, {shown} shown");
}
