//! Somebody who folds to the one-blind question on purpose: so many folds an evening, only of hands as bad as he was told, and raises from then on.

use std::sync::Mutex;

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use exam::bait::{After, Bait};
use nlhe::{Action, Config, State, Street};

const BLIND: u32 = 100;

/// Raises to three blinds and a half before the flop and calls everything, and asks wherever he can.
fn asker() -> Agent {
    Agent::new("asker", || {
        Box::new(|view: &View<'_>| {
            let late = matches!(view.street(), Street::Turn | Street::River);
            if view.street() == Street::Preflop && view.max_bet() == BLIND {
                return view.raise_to(350);
            }
            if late && view.max_bet() == 0 && view.pot() >= 7 * BLIND { view.raise_to(BLIND) } else { view.check_or_call() }
        }) as Box<dyn Player>
    })
}

/// The answers of player 1 by evening, against five of whom he alone baits.
fn answers(folds: u32, under: f64, after: After) -> Vec<Vec<Action>> {
    let caller = || Agent::new("caller", || Box::new(|view: &View<'_>| if view.to_call() > 4 * BLIND { Action::Fold } else { view.check_or_call() }) as Box<dyn Player>);
    let bait = Agent::new("bait", move || Box::new(Bait { who: caller().player(), folds, under, after, done: 0 }) as Box<dyn Player>);
    let folder = Agent::new("folder", || Box::new(|view: &View<'_>| view.check_or_fold()) as Box<dyn Player>);
    let five = [bait, folder.clone(), folder.clone(), folder.clone(), folder];
    let config = SessionConfig { hands: 60, threads: 2, ..SessionConfig::new(1_321_299, 6) };
    let all: Mutex<Vec<(u64, u64, Action)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let end = &x.hand.state;
        let mut s = State::new(&Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), 0, end.button()).unwrap(), end.deal().clone()).unwrap();
        let mut open = false;
        for m in end.history() {
            if open && x.ids[m.seat as usize] == 1 {
                all.lock().unwrap().push((x.session, x.number, m.action));
            }
            open = matches!(s.street(), Street::Turn | Street::River) && s.max_bet() == 0 && m.action == Action::RaiseTo(BLIND) && s.pot() >= 7 * BLIND;
            s.apply(m.action).unwrap();
        }
    };
    let rows = play_sessions(&config, &[asker()], &|_| five.to_vec(), &seen).unwrap();
    assert!(rows.iter().all(|r| r.illegal[0] == 0));
    let mut all = all.into_inner().unwrap();
    all.sort_by_key(|x| (x.0, x.1));
    (0..6).map(|evening| all.iter().filter(|x| x.0 == evening).map(|x| x.2).collect()).collect()
}

#[test]
fn he_folds_so_often_and_raises_from_then_on() {
    for (after, folds) in [(After::Pot, 3), (After::Least, 1), (After::Himself, 2)] {
        for evening in answers(folds, 1.0, after) {
            assert!(evening.len() > 12, "he was asked {} times", evening.len());
            let (first, rest) = evening.split_at(folds as usize);
            assert!(first.iter().all(|x| *x == Action::Fold), "{evening:?}");
            let right = |x: &Action| match after {
                After::Pot => matches!(x, Action::RaiseTo(to) if *to >= 9 * BLIND),
                After::Least => *x == Action::RaiseTo(2 * BLIND),
                After::Himself => *x == Action::Call,
            };
            assert!(rest.iter().all(right), "{after:?} {evening:?}");
        }
    }
}

#[test]
fn he_can_keep_his_good_hands() {
    let evenings = answers(3, 0.3, After::Least);
    let first_three_folded = evenings.iter().filter(|x| x[..3].iter().all(|a| *a == Action::Fold)).count();
    assert!(first_three_folded < 6, "sometimes he has a good hand first");
    for evening in evenings {
        assert!(evening.iter().filter(|a| **a == Action::Fold).count() <= 3, "{evening:?}");
        assert!(evening.contains(&Action::Call) || evening.contains(&Action::Fold));
    }
}

#[test]
fn his_words() {
    assert_eq!(Bait::named("3<0.3:himself:blueprint:x:y").unwrap(), (3, 0.3, After::Himself, "blueprint:x:y"));
    assert_eq!(Bait::named("2:pot:same").unwrap(), (2, 1.0, After::Pot, "same"));
    for bad in ["3:pot", "x:pot:a", "3:never:a", "3<x:least:a"] {
        assert!(Bait::named(bad).is_err(), "{bad}");
    }
}
