//! A trembling hand (`cfr::Tremble`): off, a run is bit for bit the one it was. On, it trains
//! places that no strategy ever plays to. Corrected, it still reaches the game's own known
//! answers; plain, another game's.

mod common;

use cfr::{expected_values, nash_conv, Mccfr, MccfrConfig, Sampling, Sharing, Solver, Tremble};
use common::run_state;
use toygames::{Kuhn, Leduc, Toy, ToyCards};

fn solver<G: ToyCards>(inner: G, cfg: MccfrConfig, tremble: Option<Tremble>) -> Mccfr<Toy<G>> {
    let game = Toy::new(inner);
    let layout = game.layout();
    let mut s = Mccfr::every_hand(game, cfg, layout);
    s.set_tremble(tremble);
    s
}

fn config(seed: u64) -> MccfrConfig {
    MccfrConfig::new(Sampling::EveryHand, seed)
}

/// Corrected, a visit to a place that nobody plays to counts a tenth.
fn hand(chance: f64, corrected: bool) -> Option<Tremble> {
    Some(Tremble { chance, corrected: corrected.then_some(0.1) })
}

#[test]
fn without_it_a_run_is_the_same_bit_for_bit() {
    let real = config(9).compact(1_000.0).regret_floor(-300.0).linear(500, 5_000);
    for cfg in [config(9), real, real.hands_per_deal(2)] {
        let game = Toy::new(Leduc::new(3));
        let layout = game.layout();
        let mut never = Mccfr::every_hand(game, cfg, layout);
        never.run(4_000);
        let mut off = solver(Leduc::new(3), cfg, None);
        off.run(2_000);
        off.set_tremble(None);
        off.run(2_000);
        assert_eq!(run_state(&never), run_state(&off));
        for corrected in [false, true] {
            let mut on = solver(Leduc::new(3), cfg, hand(0.05, corrected));
            on.run(4_000);
            assert_ne!(run_state(&never), run_state(&on));
            // And with it a seed still gives one run.
            let mut again = solver(Leduc::new(3), cfg, hand(0.05, corrected));
            (0..4).for_each(|_| again.run(1_000));
            assert_eq!(run_state(&on), run_state(&again));
        }
    }
}

/// So far ahead that no regret of a short run moves the play.
const HOLD: f64 = 1e10;

/// What every action of every situation wins more than the play, a round, everybody holding to
/// one mixed strategy that never makes some of the moves.
fn held(tremble: Option<Tremble>, rounds: u64) -> Vec<(u64, Vec<f64>)> {
    let mut s = solver(Leduc::new(3), config(5), tremble);
    let groups = s.dense_layout().unwrap().groups();
    let play = |key: u64, n: usize| -> Vec<f64> {
        let first = key as usize % n;
        let mut p = vec![0.0; n];
        p[first] = 0.75;
        p[(first + 1) % n] += 0.25;
        p
    };
    let edit = |s: &mut Mccfr<Toy<Leduc>>, sign: f64| {
        s.edit_dense_sets(0..groups, |key, r, _| {
            let p = play(key, r.len());
            r.iter_mut().zip(p).for_each(|(r, p)| *r += sign * HOLD * p);
        })
    };
    edit(&mut s, 1.0);
    s.run(rounds);
    edit(&mut s, -1.0);
    let mut out = Vec::new();
    s.for_each_dense_set(0..groups, |key, r, _| {
        out.push((key, r.iter().map(|x| x / rounds as f64).collect()))
    });
    out.sort_by_key(|x| x.0);
    out
}

/// The first player's first decision is met in every round, whatever the others do. Corrected,
/// its regrets are those without trembling, on average, times 1.1 (a full weight and the least
/// one); plain, they aren't. And both learn at places the strategy never plays to.
#[test]
fn corrected_values_are_the_games_own() {
    let rounds = 400_000;
    let (none, corrected, plain) = (
        held(None, rounds),
        held(hand(0.3, true), rounds),
        held(hand(0.3, false), rounds),
    );
    let first = |x: &[(u64, Vec<f64>)]| -> Vec<f64> {
        let groups = Toy::new(Leduc::new(3)).layout().groups() as u64;
        x.iter().filter(|(key, _)| key % groups == 0).flat_map(|(_, r)| r.clone()).collect()
    };
    let apart = |a: &[f64], b: &[f64]| a.iter().zip(b).map(|(x, y)| (x - y).abs()).fold(0.0, f64::max);
    let (n, mut c, p) = (first(&none), first(&corrected), first(&plain));
    c.iter_mut().for_each(|x| *x /= 1.1);
    println!("without {n:.3?}\ncorrected {c:.3?}\nplain {p:.3?}");
    assert!(apart(&n, &c) < 0.02, "corrected is {} off", apart(&n, &c));
    assert!(apart(&n, &p) > 0.1, "plain is only {} off", apart(&n, &p));

    let learned = |x: &[(u64, Vec<f64>)]| x.iter().filter(|(_, r)| r.iter().any(|v| v.abs() > 1e-9)).count();
    println!("situations that learned: {} without, {} corrected, {} plain, of {}", learned(&none), learned(&corrected), learned(&plain), none.len());
    assert!(learned(&none) < none.len() / 2);
    // Some buckets can't be: a card that is on the table and in the hand once too often.
    assert!(learned(&corrected) > none.len() * 85 / 100);
    assert!(learned(&plain) > none.len() * 85 / 100);
}

/// Corrected, it gets to the known answers of the game itself, with two players and three, in
/// both number formats, on one thread and on four that keep copies.
#[test]
fn corrected_trembles_reach_the_known_values() {
    let mut s = solver(Kuhn::new(2), config(1), hand(0.2, true));
    s.run(200_000);
    let v = expected_values(s.game(), &s.average_policy())[0];
    assert!((v + 1.0 / 18.0).abs() < 5e-3, "Kuhn: value {v}");

    let conv = |tremble, threads: usize, compact: bool| {
        let mut cfg = config(1).threads(threads);
        if compact {
            cfg = cfg.compact(1_000.0);
        }
        let mut s = solver(Leduc::new(2), cfg, tremble);
        if threads > 1 {
            s.set_sharing(Sharing { patient: true, merge_every: 8 });
        }
        s.run(200_000);
        let policy = s.average_policy();
        (nash_conv(s.game(), &policy), expected_values(s.game(), &policy)[0])
    };
    let without = conv(None, 1, false);
    let plain = conv(hand(0.2, false), 1, false);
    println!("Leduc 2: without {without:?}, plain {plain:?}");
    for (threads, compact) in [(1, false), (1, true), (4, true)] {
        let (c, v) = conv(hand(0.2, true), threads, compact);
        println!("corrected, {threads} threads, integers {compact}: {c:.4}, value {v:.4}");
        assert!(c < 0.12, "{threads} threads: NashConv {c}");
        assert!((v + 0.0856).abs() < 0.02, "{threads} threads: value {v}");
        // A fifth of all moves at random is a different game: its answer is far off in this one.
        assert!(plain.0 > 2.0 * c, "plain {} against corrected {c}", plain.0);
    }
}

#[test]
#[should_panic(expected = "only every-hand runs can tremble")]
fn todays_trainer_refuses_it() {
    let game = Toy::new(Kuhn::new(2));
    let layout = game.layout();
    Mccfr::dense(game, MccfrConfig::new(Sampling::External, 1), layout).set_tremble(hand(0.1, true));
}
