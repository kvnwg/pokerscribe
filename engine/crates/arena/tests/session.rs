//! Sessions: the same players keep their numbers, a new session starts with nothing, and the
//! arms meet the same cards and opponents.

use std::collections::HashMap;
use std::sync::Mutex;

use arena::{bots, play_sessions, simbots, Agent, Player, SessionConfig, Stacks, View};
use nlhe::Action;

/// Counts each player's voluntary calls and raises; plays by the count of the seat it faces.
#[derive(Clone, Default)]
struct Notes {
    session: Option<u64>,
    entered: HashMap<u32, u32>,
    hands: u32,
}

impl Player for Notes {
    fn begin_session(&mut self, session: u64) {
        *self = Notes {
            session: Some(session),
            ..Notes::default()
        };
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        assert!(self.session.is_some(), "a session begins before its first hand");
        // Folds to whoever has entered few pots, else calls.
        let last = view.history().iter().rev().find(|m| matches!(m.action, Action::RaiseTo(_)));
        let tight = last.is_some_and(|m| {
            let id = view.player_id(m.seat as usize).unwrap();
            4 * self.entered.get(&id).copied().unwrap_or(0) < self.hands
        });
        if tight { view.check_or_fold() } else { view.check_or_call() }
    }

    fn end_hand(&mut self, view: &View<'_>) {
        assert_eq!(view.player_id(view.seat()), Some(0), "the arm is player 0");
        self.hands += 1;
        let mut entered: Vec<usize> = view.history().iter()
            .filter(|m| m.action != Action::Fold && m.action != Action::Check)
            .map(|m| m.seat as usize)
            .collect();
        entered.sort_unstable();
        entered.dedup();
        for seat in entered {
            *self.entered.entry(view.player_id(seat).unwrap()).or_default() += 1;
        }
    }
}

fn table(s: u64) -> Vec<Agent> {
    simbots::table(["mixed", "nits", "stations"][s as usize % 3]).unwrap().0
}

fn config(sessions: u64) -> SessionConfig {
    SessionConfig { hands: 60, ..SessionConfig::new(7, sessions) }
}

#[test]
fn sessions_repeat_on_any_number_of_threads_and_in_shards() {
    let arms = [Agent::of("notes", Notes::default()), bots::builtin("tag").unwrap()];
    let play = |c: SessionConfig| play_sessions(&c, &arms, &table, &|_| {}).unwrap();
    let all = play(config(12));
    assert_eq!(all, play(SessionConfig { threads: 1, ..config(12) }));
    let mut shards = play(config(5));
    shards.extend(play(SessionConfig { first: 5, ..config(7) }));
    assert_eq!(all, shards);
    assert!(all.iter().all(|r| r.illegal == [0, 0]));
}

#[test]
fn an_arm_against_itself_is_exactly_zero_and_everyone_keeps_their_number() {
    let arms = [Agent::of("notes", Notes::default()), Agent::of("notes", Notes::default())];
    let sat: Mutex<HashMap<(u64, usize), Vec<Vec<u32>>>> = Mutex::default();
    let rows = play_sessions(&config(6), &arms, &table, &|x| {
        sat.lock().unwrap().entry((x.session, x.arm)).or_default().push(x.ids.to_vec());
    })
    .unwrap();
    for r in rows {
        assert_eq!(r.bb_per_100[0], r.bb_per_100[1]);
    }
    for hands in sat.into_inner().unwrap().values() {
        assert_eq!(hands.len(), 60);
        // The players move one seat a hand and all come back after six.
        assert_eq!(hands[0], [0, 1, 2, 3, 4, 5]);
        assert_eq!(hands[1], [5, 0, 1, 2, 3, 4]);
        assert_eq!(hands[0], hands[6]);
    }
}

#[test]
fn a_match_names_nobody() {
    let nameless = |view: &View<'_>| {
        assert_eq!(view.player_id(0), None);
        view.check_or_call()
    };
    let agents = [Agent::new("nameless", move || Box::new(nameless)), bots::builtin("call").unwrap()];
    arena::run_match(&arena::MatchConfig::heads_up(8, 1), &agents).unwrap();
}

#[test]
fn sessions_agree_with_the_match() {
    // Checking and calling at the maniacs table, as in tests/simbots.rs.
    let arms = [bots::builtin("call").unwrap()];
    let rows = play_sessions(&config(400), &arms, &|_| simbots::table("maniacs").unwrap().0, &|_| {}).unwrap();
    let x: Vec<f64> = rows.iter().map(|r| r.bb_per_100[0]).collect();
    let mean = x.iter().sum::<f64>() / x.len() as f64;
    let var = x.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / (x.len() - 1) as f64;
    let se = (var / x.len() as f64).sqrt();
    assert!((mean + 1_389.0).abs() < 2.5 * se.hypot(38.0), "{mean} ± {se}");
}

/// Six seats of 100 blinds are the usual table to the last digit, and stacks drawn for each hand come from the list, are the same for every arm, and move
/// round the players.
#[test]
fn everybody_can_sit_down_with_another_stack() {
    let arms = [bots::builtin("call").unwrap(), Agent::of("notes", Notes::default())];
    let of = |stacks| SessionConfig { stacks, ..config(4) };
    let usual = play_sessions(&config(4), &arms, &table, &|_| {}).unwrap();
    assert_eq!(play_sessions(&of(Stacks::Seats(vec![10_000; 6])), &arms, &table, &|_| {}).unwrap(), usual);
    let short = play_sessions(&of(Stacks::Seats(vec![2_000; 6])), &arms, &table, &|x| assert!(x.hand.payouts.iter().all(|&p| p >= -2_000))).unwrap();
    assert_ne!(short, usual);
    let sat: Mutex<HashMap<(u64, u64), Vec<Vec<u32>>>> = Mutex::default();
    let list = vec![2_000, 5_000, 25_000];
    play_sessions(&of(Stacks::Drawn(list.clone())), &arms, &table, &|x| {
        sat.lock().unwrap().entry((x.session, x.number)).or_default().push(x.hand.state.starting_stacks().to_vec());
    })
    .unwrap();
    let sat = sat.into_inner().unwrap();
    assert!(sat.values().all(|arms| arms.len() == 2 && arms[0] == arms[1] && arms[0].iter().all(|s| list.contains(s))));
    let all: Vec<u32> = sat.values().flat_map(|arms| arms[0].clone()).collect();
    assert!(list.iter().all(|s| (all.iter().filter(|x| *x == s).count() as f64 / all.len() as f64 - 1.0 / 3.0).abs() < 0.07));
}

/// The arm brings its own stack wherever it sits, the others keep theirs, and an own stack of 100 blinds among others with 100 is the usual table.
#[test]
fn an_arm_can_bring_its_own_stack() {
    let arms = [bots::builtin("call").unwrap()];
    let of = |stacks, own| SessionConfig { stacks, own, ..config(4) };
    let sat = |config: &SessionConfig| {
        let sat = Mutex::new(HashMap::new());
        let rows = play_sessions(config, &arms, &table, &|x| {
            let seat = x.ids.iter().position(|&id| id == 0).unwrap();
            sat.lock().unwrap().insert((x.session, x.number), (seat, x.hand.state.starting_stacks().to_vec(), *x.hand.state.deal()));
        });
        (rows.unwrap(), sat.into_inner().unwrap())
    };
    assert_eq!(sat(&of(Stacks::Equal, Some(10_000))).0, sat(&config(4)).0);
    let drawn = Stacks::Drawn(vec![2_000, 5_000, 10_000]);
    let (theirs, ours) = (sat(&of(drawn.clone(), None)).1, sat(&of(drawn, Some(20_000))).1);
    for (hand, (seat, mut stacks, deal)) in theirs {
        stacks[seat] = 20_000;
        assert_eq!(ours[&hand], (seat, stacks, deal));
    }
    assert!(sat(&of(Stacks::Equal, Some(5_000))).1.values().all(|(seat, stacks, _)| (0..6).all(|s| stacks[s] == if s == *seat { 5_000 } else { 10_000 })));
}
