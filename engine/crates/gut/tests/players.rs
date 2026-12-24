//! Gut players repeat, play legally anywhere, stay near real people, and have an evening.

use std::sync::Mutex;

use arena::{play_sessions, run_match, Agent, MatchConfig, Player, SessionConfig, SessionSeen, View};
use gut::alike::Answers;
use gut::figures::{is_judged, Figures, NAMES};
use gut::tables::{players, table, traits, OTHERS};
use gut::{Gut, Traits};
use nlhe::{Action, Config, Deal, Rng, State};

const SEED: u64 = 1_317_344;

/// Every hand of some tables of six, move by move, the counts, and the illegal moves.
fn played(seed: u64, tables: u64, hands: u32, threads: usize) -> (Vec<String>, Figures, u64) {
    let config = SessionConfig { hands, threads, ..SessionConfig::new(seed, tables) };
    let seen = Mutex::new((Vec::new(), Figures::default()));
    let first = players(seed, 0, 6).remove(5);
    let rows = play_sessions(&config, &[first], &|s| table(seed, s), &|s: SessionSeen<'_>| {
        let mut seen = seen.lock().unwrap();
        seen.1.add(&s.hand.state, |seat| s.ids[seat] > 0, |_| true);
        seen.0.push(format!("{} {:?}", s.session, s.hand.state.history()));
    })
    .unwrap();
    let (mut lines, figures) = seen.into_inner().unwrap();
    lines.sort();
    (lines, figures, rows.iter().flat_map(|r| &r.illegal).sum())
}

#[test]
fn the_seeds_are_registered() {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../../docs/research/seeds.json");
    let v: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
    let entry = v["allocations"].as_array().unwrap().iter().find(|e| e["name"] == "weak-kind-gut").unwrap();
    assert_eq!(entry["seeds"], serde_json::json!([1_317_341, 1_317_360]));
}

#[test]
fn the_same_seed_gives_the_same_players_and_the_same_moves() {
    assert_eq!(traits(SEED, 3, 2), traits(SEED, 3, 2));
    assert_ne!(traits(SEED, 3, 2), traits(SEED, 3, 1));
    assert_ne!(traits(SEED, 3, 2), traits(SEED, 4, 2));
    assert_ne!(traits(SEED, 3, 2), traits(SEED + 1, 3, 2));
    assert_eq!(table(SEED, 7).len(), OTHERS);
    assert_eq!(table(SEED, 7)[4].name(), format!("gut:{SEED}/7#4"));
    let (one, _, illegal) = played(SEED, 6, 100, 1);
    assert_eq!(illegal, 0);
    assert_eq!(one, played(SEED, 6, 100, 3).0);
    assert_ne!(one, played(SEED + 1, 6, 100, 3).0);
}

#[test]
fn they_play_legally_at_any_table_and_never_fold_for_free() {
    let mut rng = Rng::new(SEED);
    for i in 0..20_000u64 {
        let n = 2 + rng.below(5) as usize;
        let stacks: Vec<u32> = (0..n).map(|_| 1 + rng.below(if i % 2 == 0 { 600 } else { 40_000 }) as u32).collect();
        let config = Config::new(&stacks, 50, 100, [0, 10][(i % 2) as usize], rng.below(n as u64) as usize).unwrap();
        let mut state = State::from_seed(&config, rng.next_u64());
        let mut six: Vec<Gut> = (0..n as u64).map(|s| Gut::new(traits(SEED, i, s))).collect();
        for (seat, p) in six.iter_mut().enumerate() {
            p.evening.result = rng.below(2000) as f64 - 1000.0;
            p.begin_hand(&View::new(&state, seat, i));
        }
        while let Some(seat) = state.current_player() {
            let legal = state.legal_actions();
            let action = six[seat].act(&View::new(&state, seat, i));
            assert!(legal.allows(action), "{action:?} at {legal:?}");
            assert!(!(legal.check && action == Action::Fold));
            state.apply(action).unwrap();
        }
    }
}

#[test]
fn they_stay_near_real_people() {
    let v: serde_json::Value = serde_json::from_str(include_str!("../data/real.json")).unwrap();
    let real = |key: &str, i: usize| v[key]["percent"][i].as_f64().unwrap();
    let (_, figures, illegal) = played(SEED, 300, 200, 0);
    assert_eq!(illegal, 0);
    for (i, x) in figures.percent().into_iter().enumerate().filter(|x| is_judged(x.0)) {
        assert_eq!(v["figures"][i], NAMES[i]);
        let (a, b) = (real("everybody", i), real("loose", i));
        assert!(x > a.min(b) - 10.0 && x < a.max(b) + 10.0, "{}: {x:.1}, real people {a} and {b}", NAMES[i]);
    }
}

/// The share of deals in which the first player to act, in this mood, plays the hand.
fn plays(change: impl Fn(&mut Gut)) -> f64 {
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let count = 20_000;
    let one = |i: u64| {
        let state = State::from_seed(&config, arena::mix(SEED, i));
        let mut p = Gut::new(traits(SEED, i, 0));
        change(&mut p);
        (p.act(&View::new(&state, 3, i)) != Action::Fold) as u32
    };
    (0..count).map(one).sum::<u32>() as f64 / count as f64
}

#[test]
fn losses_and_boredom_make_them_play_more() {
    let usual = plays(|_| ());
    assert!(plays(|p| p.evening.sting = 1.0) > usual + 0.02);
    assert!(plays(|p| p.evening.waiting = 20.0) > usual + 0.02);
}

#[test]
fn a_session_starts_a_new_evening_and_a_match_has_none() {
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let mut state = State::from_seed(&config, SEED);
    let mut p = Gut::new(traits(SEED, 0, 0));
    let ids: Vec<u32> = (0..6).collect();
    p.begin_hand(&View::new(&state, 1, 0).with_ids(&ids));
    while state.current_player().is_some() {
        state.apply(Action::Fold).unwrap();
    }
    p.end_hand(&View::new(&state, 1, 0).with_ids(&ids));
    assert_eq!(p.evening.waiting, 1.0);
    p.begin_session(1);
    assert_eq!(p.evening, Default::default());
    p.begin_hand(&View::new(&state, 1, 0));
    p.end_hand(&View::new(&state, 1, 0));
    assert_eq!(p.evening, Default::default());
    // So a match repeats whatever the number of threads.
    let agents = players(SEED, 1, 6);
    let result = |threads| {
        let config = MatchConfig { threads, ..MatchConfig::new(&[0, 1, 2, 3, 4, 5], 40, SEED) };
        run_match(&config, &agents).unwrap().results.iter().map(|a| a.bb_per_100).collect::<Vec<_>>()
    };
    assert_eq!(result(1), result(4));
}

#[test]
fn they_never_look_at_who_sits_where() {
    let play = |ids: &'static [u32]| {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
        let mut moves = Vec::new();
        let mut six: Vec<Gut> = (0..6).map(|s| Gut::new(traits(SEED, 9, s))).collect();
        for i in 0..200 {
            let mut state = State::from_seed(&config, arena::mix(SEED, i));
            (0..6).for_each(|s| six[s].begin_hand(&View::new(&state, s, i).with_ids(ids)));
            while let Some(seat) = state.current_player() {
                let action = six[seat].act(&View::new(&state, seat, i).with_ids(ids));
                state.apply(action).unwrap();
                moves.push(action);
            }
            (0..6).for_each(|s| six[s].end_hand(&View::new(&state, s, i).with_ids(ids)));
        }
        moves
    };
    assert_eq!(play(&[0, 1, 2, 3, 4, 5]), play(&[5, 3, 0, 2, 1, 4]));
}

#[test]
fn weaker_players_have_weaker_traits() {
    let mean = |weakness: f64, of: fn(&Traits) -> f64| {
        let mut rng = Rng::new(SEED);
        (0..2000).map(|_| of(&Traits::of(weakness, &mut rng))).sum::<f64>() / 2000.0
    };
    for of in [|t: &Traits| t.hurt, |t: &Traits| t.wish, |t: &Traits| t.itch, |t: &Traits| -t.hears, |t: &Traits| -(t.pictures as f64)] {
        assert!(mean(1.0, of) > mean(0.0, of));
    }
}

#[test]
fn a_hand_is_counted_right() {
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let cards = |t: &str| [nlhe::parse_card(&t[..2]).unwrap(), nlhe::parse_card(&t[2..]).unwrap()];
    let hole = ["2c7d", "3c8d", "KsQs", "AhAd", "4c9d", "5c9h"].map(cards);
    let board = ["Kd", "8h", "2s", "Jc", "3s"].map(|c| nlhe::parse_card(c).unwrap());
    let mut s = State::new(&config, Deal::new(&hole, board).unwrap()).unwrap();
    // Aces raise to 3 blinds, the big blind calls; half the pot is bet and called on the flop, then
    // checks, and the big blind folds to a river bet or, second time, calls it.
    let (f, c, k) = (Action::Fold, Action::Call, Action::Check);
    for a in [Action::RaiseTo(300), f, f, f, f, c, k, Action::RaiseTo(325), c, k, k, k, Action::RaiseTo(1300)] {
        s.apply(a).unwrap();
    }
    let mut ends = [s.clone(), s];
    ends[0].apply(f).unwrap();
    ends[1].apply(c).unwrap();
    let mut x = Figures::default();
    ends.iter().for_each(|s| x.add(s, |_| true, |_| true));
    assert_eq!((x.hands, x.played, x.raised, x.flops, x.showdowns, x.won), (12, 4, 2, 4, 2, 1));
    assert_eq!((x.first_in, x.reraised), ([0, 2], [0, 10]));
    assert_eq!(x.preflop, [2, 2, 8, 0]);
    assert_eq!((x.free, x.sizes), ([[2, 2], [0, 4], [2, 2]], [0, 2, 2, 0]));
    assert_eq!(x.facing, [[0, 2, 0], [0, 0, 0], [1, 1, 0]]);
    assert_eq!((x.winners, x.starts), ([0, 1, 0, 0, 0, 0, 0], [1, 0, 0, 0, 0]));
    let mut a = Answers::default();
    a.add(&ends[1], |_| true);
    assert_eq!(a.0.values().flatten().sum::<f64>(), 14.0);
}

#[test]
fn an_agent_sits_with_five_of_them() {
    let caller = Agent::of("caller", |v: &View<'_>| v.check_or_call());
    let config = SessionConfig { hands: 50, ..SessionConfig::new(SEED + 1, 4) };
    let rows = play_sessions(&config, &[caller], &|s| table(SEED + 1, s), &|_| {}).unwrap();
    assert!(rows.iter().all(|r| r.illegal == [0]));
}
