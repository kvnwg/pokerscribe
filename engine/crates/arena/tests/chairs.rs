//! A player that only knows tables of six at tables with empty chairs ([`arena::filled`]).

use std::sync::{Arc, Mutex};

use arena::{bots, filled, play_sessions, simbots, Agent, Player, SessionConfig, View};
use nlhe::{Action, Config, State};

/// Plays only at tables of six, and writes down what it is shown.
struct Six {
    seen: Arc<Mutex<Vec<Seen>>>,
}

#[derive(Clone, Debug, PartialEq)]
struct Seen {
    /// Who sits in each chair from the button on, itself 0; `None` for an empty one.
    who: Vec<Option<u32>>,
    shown: usize,
    net: Option<i64>,
}

fn seen(view: &View<'_>) -> Seen {
    let from_button = |k: usize| (view.button() + k) % 6;
    Seen { who: (0..6).map(|k| view.player_id(from_button(k))).collect(), shown: (0..6).filter(|&s| view.shown(s).is_some()).count(), net: view.net() }
}

impl Player for Six {
    fn act(&mut self, view: &View<'_>) -> Action {
        assert_eq!((view.num_players(), view.player_id(view.seat())), (6, Some(0)));
        for chair in 0..6 {
            assert_eq!(view.is_empty_chair(chair), view.player_id(chair).is_none());
            assert!(!view.is_empty_chair(chair) || (view.is_folded(chair) && view.shown(chair).is_none()));
        }
        // Raises now and then, by its own dice.
        if view.rng().next_u64().is_multiple_of(5) { view.raise_pot(0.7) } else { view.check_or_call() }
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.seen.lock().unwrap().push(seen(view));
    }
}

#[test]
fn it_is_shown_a_table_of_six_and_plays_by_the_rules() {
    for others in 2..=4 {
        let told: Arc<Mutex<Vec<Seen>>> = Arc::default();
        let write = told.clone();
        let six = filled(Agent::new("six", move || Box::new(Six { seen: write.clone() })), 6);
        // The same moves by somebody who plays at any table.
        let any = Agent::new("any", || Box::new(|view: &View<'_>| if view.rng().next_u64().is_multiple_of(5) { view.raise_pot(0.7) } else { view.check_or_call() }));
        let config = SessionConfig { hands: 60, threads: 1, ..SessionConfig::new(1_320_911, 4) };
        let table = |s: u64| simbots::table(["mixed", "stations"][s as usize % 2]).unwrap().0[..others].to_vec();
        let rows = play_sessions(&config, &[six, any], &table, &|_| {}).unwrap();
        for r in rows {
            assert_eq!(r.illegal, [0, 0]);
            assert_eq!(r.bb_per_100[0], r.bb_per_100[1], "the same dice, the same moves, the same money");
        }
        let told = told.lock().unwrap();
        assert_eq!(told.len(), 240);
        for s in told.iter() {
            let ids: Vec<u32> = s.who.iter().flatten().copied().collect();
            assert_eq!(ids.len(), others + 1);
            assert!((0..=others as u32).all(|id| ids.contains(&id)));
            // The chairs after the big blind are the empty ones.
            assert!((0..6).all(|k| s.who[k].is_none() == (3..3 + 5 - others).contains(&k)));
            assert!(s.net.is_some());
        }
        assert!(told.iter().any(|s| s.shown > 1), "somebody's cards were seen");
    }
}

/// At a full table, and with two players, it is the agent itself.
#[test]
fn a_full_table_is_shown_as_it_is() {
    for n in [2, 6] {
        let state = State::from_seed(&Config::new(&vec![10_000; n], 50, 100, 0, 1).unwrap(), 5);
        let view = View::new(&state, state.current_player().unwrap(), 9);
        view.filled(6, |shown| {
            assert!(std::ptr::eq(shown, &view));
            assert_eq!(shown.num_players(), n);
        });
    }
    let config = SessionConfig { hands: 60, ..SessionConfig::new(1_320_911, 6) };
    let tag = bots::builtin("tag").unwrap();
    let rows = play_sessions(&config, &[tag.clone(), filled(tag, 6)], &|_| simbots::table("mixed").unwrap().0, &|_| {}).unwrap();
    assert!(rows.iter().all(|r| r.bb_per_100[0] == r.bb_per_100[1]));
}
