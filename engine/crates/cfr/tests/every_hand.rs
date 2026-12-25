//! The every-hand traversal (`cfr::hands`): on Kuhn and Leduc, where every number can be
//! checked, it is the sum of today's updates over the hands, reaches the known answers,
//! resumes bit for bit, and loses no update on several threads.

mod common;
#[path = "common/slow_hands.rs"]
mod slow_hands;

use cfr::{
    draw_hands, expected_values, exploitability, nash_conv, Mccfr, MccfrConfig, Rng, Sampling,
    Sharing, Solver,
};
use common::{run_state, TempDir};
use slow_hands::{Dealt, Slow};
use toygames::{Kuhn, Leduc, Toy, ToyCards, ToyDeal};

fn config(seed: u64) -> MccfrConfig {
    MccfrConfig::new(Sampling::EveryHand, seed)
}

fn solver<G: ToyCards>(inner: G, cfg: MccfrConfig) -> Mccfr<Toy<G>> {
    let game = Toy::new(inner);
    let layout = game.layout();
    Mccfr::every_hand(game, cfg, layout)
}

impl<G: ToyCards> Dealt for Toy<G> {
    fn state(&self, deal: &ToyDeal, player: usize, hand: usize) -> G::State {
        let mut private = deal.others().to_vec();
        private[player] = deal.hands()[hand];
        self.dealt(&private)
    }
    fn public(&self, deal: &ToyDeal) -> u32 {
        deal.public().expect("a public card") as u32
    }
}

fn is_the_sum_over_the_hands<G: ToyCards>(name: &str, inner: G, keep: Option<u32>) {
    let game = Toy::new(inner);
    let mut slow = Slow::new(&game, game.layout().groups(), 5);
    slow.keep = keep.map(|k| k as usize);
    let cfg = config(5);
    let mut fast = solver(inner, keep.map_or(cfg, |k| cfg.hands_per_deal(k)));
    for _ in 0..12 {
        for _ in 0..25 {
            slow.iterate();
        }
        fast.run(25);
        // The traversal computes in 32-bit floats.
        slow.check(name, &fast, 2e-3);
    }
}

#[test]
fn an_update_is_the_sum_of_today_s_over_the_hands() {
    is_the_sum_over_the_hands("Kuhn 2", Kuhn::new(2), None);
    is_the_sum_over_the_hands("Kuhn 3", Kuhn::new(3), None);
    is_the_sum_over_the_hands("Leduc 2", Leduc::new(2), None);
    is_the_sum_over_the_hands("Leduc 3", Leduc::new(3), None);
}

/// With some of the hands a deal, the update is the sum over the hands that were drawn.
#[test]
fn some_hands_a_deal_are_the_sum_over_those() {
    is_the_sum_over_the_hands("Kuhn 3, 1 hand", Kuhn::new(3), Some(1));
    for keep in [1, 2, 3] {
        is_the_sum_over_the_hands("Leduc 2, some hands", Leduc::new(2), Some(keep));
        is_the_sum_over_the_hands("Leduc 3, some hands", Leduc::new(3), Some(keep));
    }
}

/// As many hands a deal as there are, or more, is the run without the setting, bit for bit.
/// Leduc's deck has two cards more than twice the players; the others' and the public one are out.
#[test]
fn all_hands_a_deal_is_the_run_without_the_setting() {
    for players in [2, 3] {
        for cfg in [config(11), real(11)] {
            let run = |cfg| {
                let mut s = solver(Leduc::new(players), cfg);
                s.run(6_000);
                run_state(&s)
            };
            let all = run(cfg);
            let hands = players as u32 + 2;
            assert!(run(cfg.hands_per_deal(hands)) == all);
            assert!(run(cfg.hands_per_deal(1_000)) == all);
            assert!(run(cfg.hands_per_deal(hands - 1)) != all);
        }
    }
}

/// Each of the 10 pairs of 5 hands comes up a tenth of the time.
#[test]
fn every_choice_of_hands_is_as_likely() {
    let mut rng = Rng::new(12);
    let mut met = [0u32; 32];
    let draws = 100_000;
    for _ in 0..draws {
        let mut hands = [0, 1, 2, 3, 4];
        draw_hands(5, 2, &mut rng, |i, j| hands.swap(i, j));
        met[1 << hands[0] | 1 << hands[1]] += 1;
    }
    let pairs: Vec<u32> = met.into_iter().filter(|&n| n > 0).collect();
    assert_eq!(pairs.len(), 10);
    for n in pairs {
        // Five standard errors.
        assert!((n as f64 - 10_000.0).abs() < 5.0 * 95.0, "{n} of {draws}");
    }
}

/// It gets to the known answers with one hand a deal and with two, on two players, and close
/// to perfect play on three.
#[test]
fn some_hands_a_deal_reach_the_known_values() {
    for keep in [1, 2] {
        let mut s = solver(Kuhn::new(3), config(1).hands_per_deal(keep));
        s.run(200_000);
        let conv = nash_conv(s.game(), &s.average_policy());
        println!("Kuhn 3, {keep} a deal: {conv:.4}");
        assert!(conv < 0.05, "Kuhn 3, {keep} a deal: NashConv {conv}");
        let mut s = solver(Leduc::new(2), config(1).hands_per_deal(keep));
        let mut last = f64::MAX;
        for iterations in [2_000, 20_000, 200_000] {
            s.run(iterations - s.iterations());
            let conv = nash_conv(s.game(), &s.average_policy());
            println!("Leduc 2, {keep} a deal, {iterations}: {conv:.4}");
            assert!(conv < last, "Leduc 2, {keep} a deal: {conv} after {last}");
            last = conv;
        }
        assert!(last < 0.15, "Leduc 2, {keep} a deal: NashConv {last}");
        let v = expected_values(s.game(), &s.average_policy())[0];
        assert!(
            (v + 0.0856).abs() < 0.02,
            "Leduc 2, {keep} a deal: value {v}"
        );
        let mut s = solver(Leduc::new(3), config(1).hands_per_deal(keep));
        let mut last = f64::MAX;
        for iterations in [1_000, 10_000, 60_000] {
            s.run(iterations - s.iterations());
            let conv = nash_conv(s.game(), &s.average_policy());
            println!("Leduc 3, {keep} a deal, {iterations}: {conv:.4}");
            assert!(conv < last, "Leduc 3, {keep} a deal: {conv} after {last}");
            last = conv;
        }
    }
}

/// Kuhn's known value for the first player is -1/18 with two players.
#[test]
fn kuhn_reaches_its_known_value() {
    for seed in [1, 2, 3] {
        let mut s = solver(Kuhn::new(2), config(seed));
        s.run(200_000);
        let policy = s.average_policy();
        let e = exploitability(s.game(), &policy);
        assert!(e < 5e-3, "seed {seed}: exploitability {e}");
        let v = expected_values(s.game(), &policy)[0];
        assert!((v + 1.0 / 18.0).abs() < 5e-3, "seed {seed}: value {v}");
    }
}

/// OpenSpiel's value of two-player Leduc for the first player (`leduc_openspiel.rs`), and a
/// distance from perfect play no larger than today's trainer's after as many iterations.
fn leduc_two(iterations: u64, bar: f64, value_bar: f64, seeds: &[u64]) {
    for &seed in seeds {
        let mut every = solver(Leduc::new(2), config(seed));
        every.run(iterations);
        let policy = every.average_policy();
        let conv = nash_conv(every.game(), &policy);
        let v = expected_values(every.game(), &policy)[0];
        let game = Toy::new(Leduc::new(2));
        let layout = game.layout();
        let mut one = Mccfr::dense(game, MccfrConfig::new(Sampling::External, seed), layout);
        one.run(iterations);
        let today = nash_conv(one.game(), &one.average_policy());
        println!("Leduc 2, {iterations}, seed {seed}: every hand {conv:.4}, one hand {today:.4}, value {v:.4}");
        assert!(conv < bar, "seed {seed}: NashConv {conv}");
        assert!(conv <= today, "seed {seed}: {conv} against today's {today}");
        assert!((v + 0.0856).abs() < value_bar, "seed {seed}: value {v}");
    }
}

#[test]
fn leduc_gets_closer_than_today_s_trainer() {
    leduc_two(20_000, 0.25, 0.03, &[1, 2]);
}

#[test]
#[ignore = "about a minute"]
fn leduc_reaches_its_known_value() {
    leduc_two(1_000_000, 0.03, 5e-3, &[1, 2, 3]);
}

/// Three players have no known answer: the bar is today's trainer after as many iterations.
/// The audit of 23 December 2026 measured 0.109 against today's 0.354 after 300,000.
fn leduc_three(iterations: u64) -> f64 {
    let mut every = solver(Leduc::new(3), config(1));
    every.run(iterations);
    let conv = nash_conv(every.game(), &every.average_policy());
    let game = Toy::new(Leduc::new(3));
    let layout = game.layout();
    let mut one = Mccfr::dense(game, MccfrConfig::new(Sampling::External, 1), layout);
    one.run(iterations);
    let today = nash_conv(one.game(), &one.average_policy());
    println!("Leduc 3, {iterations}: every hand {conv:.4}, one hand {today:.4}");
    assert!(conv <= today, "{conv} against today's {today}");
    conv
}

#[test]
fn leduc_with_three_players_gets_closer_than_today_s_trainer() {
    leduc_three(10_000);
}

#[test]
#[ignore = "about half a minute"]
fn leduc_with_three_players_gets_close() {
    assert!(leduc_three(300_000) < 0.2);
}

/// Integer regrets, the discount and the floor, as a real run has them.
fn real(seed: u64) -> MccfrConfig {
    config(seed)
        .compact(1_000.0)
        .regret_floor(-300.0)
        .linear(500, 5_000)
}

#[test]
fn a_seed_on_one_thread_gives_one_run() {
    for cfg in [config(9), real(9), real(9).hands_per_deal(2)] {
        let mut a = solver(Leduc::new(2), cfg);
        let mut b = solver(Leduc::new(2), cfg);
        a.run(8_000);
        (0..8).for_each(|_| b.run(1_000));
        assert_eq!(run_state(&a), run_state(&b));
        let mut c = solver(Leduc::new(2), MccfrConfig { seed: 10, ..cfg });
        c.run(8_000);
        assert_ne!(run_state(&a), run_state(&c));
    }
}

#[test]
fn integer_regrets_play_as_floats_do() {
    let mut a = solver(Leduc::new(2), config(4).linear(500, 5_000));
    let mut b = solver(Leduc::new(2), config(4).linear(500, 5_000).compact(1_000.0));
    a.run(20_000);
    b.run(20_000);
    let a = nash_conv(a.game(), &a.average_policy());
    let b = nash_conv(b.game(), &b.average_policy());
    assert!((a - b).abs() < 0.05, "{a} and {b}");
}

#[test]
fn a_resumed_run_is_the_unbroken_one() {
    let dir = TempDir::new("every-hand");
    let path = dir.file("run.ckpt");
    for cfg in [config(6), real(6), real(6).hands_per_deal(2)] {
        let mut whole = solver(Leduc::new(2), cfg);
        whole.run(9_000);
        let mut first = solver(Leduc::new(2), cfg);
        first.run(3_700);
        first.save(&path).unwrap();
        let game = Toy::new(Leduc::new(2));
        let layout = game.layout();
        let mut rest = Mccfr::resume_every_hand(game, layout, &path).unwrap();
        assert_eq!(rest.config(), first.config());
        rest.run(5_300);
        assert_eq!(run_state(&rest), run_state(&whole));
    }
}

/// Every number of a run by its situation: the regrets and the strategy sums.
fn numbers<G: cfr::Game + Sync>(s: &Mccfr<G>) -> Vec<(u64, Vec<f64>, Vec<f64>)> {
    let mut all = Vec::new();
    (0..s.set_parts()).for_each(|part| {
        s.for_each_set_in(part, |key, regrets, sums| all.push((key, regrets.to_vec(), sums.to_vec())))
    });
    all.sort_by_key(|x| x.0);
    all
}

/// A training that goes on past its plan needs room above: a quarter of the units a chip.
#[test]
fn a_run_goes_on_in_another_unit() {
    let dir = TempDir::new("every-hand-unit");
    let path = dir.file("run.ckpt");
    let resume = || {
        let game = Toy::new(Leduc::new(2));
        let layout = game.layout();
        Mccfr::resume_every_hand(game, layout, &path).unwrap()
    };
    let cfg = real(6).hands_per_deal(2);
    let mut first = solver(Leduc::new(2), cfg);
    first.run(20_000);
    first.save(&path).unwrap();
    let mut on = resume();
    on.go_on_with(250.0, cfg.regret_floor, cfg.linear);
    assert_eq!(*on.config(), MccfrConfig { storage: cfg.compact(250.0).storage, ..cfg });
    let (before, after) = (numbers(&first), numbers(&on));
    assert_eq!(before.len(), after.len());
    for ((key, r, sums), (key2, r2, sums2)) in before.iter().zip(&after) {
        assert_eq!((key, sums), (key2, sums2));
        assert!(r.iter().zip(r2).all(|(a, b)| (a - b).abs() <= 0.5 / 250.0 + 1e-9), "{r:?} {r2:?}");
    }
    // It trains on from there, its checkpoints hold the new unit, and it learns as well as before.
    on.run(3_000);
    on.save(&path).unwrap();
    let mut rest = resume();
    assert_eq!(rest.config(), on.config());
    on.run(37_000);
    rest.run(37_000);
    assert_eq!(run_state(&rest), run_state(&on));
    first.run(40_000);
    let [old, new] = [&first, &on].map(|s| nash_conv(s.game(), &s.average_policy()));
    assert!((old - new).abs() < 0.03, "{old} in the old unit, {new} in the new one");
}

/// A floor that goes down holds nothing any more: what sat there falls on, the rest is as before.
#[test]
fn a_run_goes_on_with_a_lower_floor() {
    let lowest = |s: &Mccfr<Toy<Leduc>>| s.regrets().into_iter().fold(0.0, f64::min);
    let cfg = MccfrConfig { regret_floor: Some(-20.0), linear: None, ..real(9) };
    let mut on = solver(Leduc::new(2), cfg);
    on.run(5_000);
    let before = numbers(&on);
    assert_eq!(lowest(&on), -20.0);
    on.go_on_with(1_000.0, Some(-500.0), None);
    assert_eq!(numbers(&on), before, "nothing changes at once");
    assert_eq!(on.config().regret_floor, Some(-500.0));
    on.run(500);
    let low = lowest(&on);
    assert!((-500.0..-20.0).contains(&low), "{low}");
    on.run(200_000);
    assert_eq!(lowest(&on), -500.0);
}

/// Discounts that start again count what was learned before as if they had never stopped.
#[test]
fn discounts_start_again_where_the_run_stands() {
    let mass = |s: &Mccfr<Toy<Leduc>>| -> f64 { numbers(s).iter().flat_map(|x| &x.2).sum() };
    let cfg = MccfrConfig { linear: None, ..real(3) };
    let mut plain = solver(Leduc::new(2), cfg);
    let mut again = solver(Leduc::new(2), cfg);
    plain.run(7_000);
    again.run(7_000);
    again.go_on_with(1_000.0, cfg.regret_floor, real(3).linear(1_000, 9_000).linear);
    assert_eq!(run_state(&plain), run_state(&again), "nothing changes at once");
    let at = mass(&plain);
    again.run(1_000);
    plain.run(1_000);
    // Both ran the same rounds, and the first discount comes after them: 8/9.
    assert!((mass(&again) / mass(&plain) - 8.0 / 9.0).abs() < 1e-9 && mass(&plain) > at);
    let left = mass(&again);
    again.run(1);
    assert!(mass(&again) > left, "no second discount before round 9,000");
}

#[test]
fn the_two_traversals_refuse_each_other_s_checkpoints() {
    let dir = TempDir::new("every-hand-mixed");
    let path = dir.file("run.ckpt");
    let game = || Toy::new(Leduc::new(2));
    let layout = game().layout();
    solver(Leduc::new(2), config(1)).save(&path).unwrap();
    let error = |r: std::io::Result<Mccfr<Toy<Leduc>>>| r.err().expect("refused").to_string();
    let e = error(Mccfr::resume_dense(game(), layout.clone(), &path));
    assert!(e.contains("every-hand run"), "{e}");
    let one = MccfrConfig::new(Sampling::External, 1);
    Mccfr::dense(game(), one, layout.clone())
        .save(&path)
        .unwrap();
    let e = error(Mccfr::resume_every_hand(game(), layout, &path));
    assert!(e.contains("one hand a traversal"), "{e}");
}

/// Today's locks, the patient ones, and copies merged every round, every few and every many.
fn sharings() -> [Sharing; 5] {
    [(false, 0), (true, 0), (true, 1), (false, 7), (true, 64)].map(|(patient, merge_every)| {
        Sharing {
            patient,
            merge_every,
        }
    })
}

/// Every traversal of another player passes the first decision point and adds a strategy that
/// sums to 1 there, so the sums there count the traversals. A lost update would leave them
/// short by one.
#[test]
fn several_threads_lose_no_update() {
    let some = config(2).threads(4).hands_per_deal(1);
    let all = [2, 4, 8].map(|threads| config(2).threads(threads));
    for cfg in all.into_iter().chain([some]) {
        for sharing in sharings() {
            let threads = cfg.threads;
            let mut s = solver(Kuhn::new(3), cfg);
            s.set_sharing(sharing);
            let iterations = 100_000;
            s.run(iterations);
            let groups = s.dense_layout().unwrap().groups() as u64;
            let mut total = 0.0;
            s.for_each_set(|key, _, sums| {
                if key % groups == 0 {
                    total += sums.iter().sum::<f64>();
                }
            });
            let expected = 2.0 * iterations as f64;
            assert!(
                (total - expected).abs() < 1e-3,
                "{threads} threads, {sharing:?}: {total} of {expected}, {} waits",
                s.lock_waits()
            );
            let e = nash_conv(s.game(), &s.average_policy());
            assert!(e < 0.1, "{threads} threads, {sharing:?}: NashConv {e}");
            let (points, merges) = s.copies();
            assert_eq!(
                (points > 0, merges > 0),
                (sharing.merge_every > 0, sharing.merge_every > 0)
            );
        }
    }
}

/// What the shared rows hold: the regrets as whole numbers, and the strategy sums.
fn held<G: cfr::Game + Sync>(s: &Mccfr<G>, scale: f64) -> (i64, f64) {
    let (mut regrets, mut sums) = (0, 0.0);
    s.for_each_set(|_, r, q| {
        regrets += r.iter().map(|x| (x * scale).round() as i64).sum::<i64>();
        sums += q.iter().sum::<f64>();
    });
    (regrets, sums)
}

/// Every whole number any thread added to any regret is there, and every strategy, after each
/// of many short stretches: some end by their rounds, some by the clock, and threads are dropped
/// and added, and the run saved and resumed on another number of them, in between.
#[test]
fn every_update_of_every_thread_is_there_at_every_stop() {
    let dir = TempDir::new("every-hand-exact");
    let path = dir.file("run.ckpt");
    let scale = 1_000.0;
    for sharing in sharings() {
        for hands in [None, Some(2)] {
            let mut cfg = config(8).compact(scale).threads(4);
            cfg.hands_per_deal = hands;
            let mut s = solver(Leduc::new(3), cfg);
            s.set_sharing(sharing);
            s.count_updates();
            let mut before = (0, 0.0);
            let check = |s: &Mccfr<Toy<Leduc>>, before: (i64, f64)| {
                let (added, now) = (s.added(), held(s, scale));
                assert_eq!(now.0 - before.0, added.regrets, "{sharing:?}, {hands:?}");
                let strategies = now.1 - before.1;
                assert!(
                    (strategies - added.strategies as f64).abs() < 1e-3,
                    "{sharing:?}, {hands:?}: {strategies} of {}",
                    added.strategies
                );
                assert!(added.strategies > 0);
                now
            };
            for rounds in [1, 2, 60, 300, 5_000] {
                s.run(rounds);
                check(&s, before);
                s.iterate();
                check(&s, before);
            }
            for _ in 0..5 {
                let time = std::time::Duration::from_millis(3);
                assert!(s.train_for(u64::MAX, time).is_none());
                check(&s, before);
            }
            for threads in [2, 6] {
                s.set_threads(threads);
                s.run(500);
                check(&s, before);
            }
            for threads in [8, 1, 3] {
                before = check(&s, before);
                s.save(&path).unwrap();
                let game = Toy::new(Leduc::new(3));
                let layout = game.layout();
                s = Mccfr::resume_every_hand(game, layout, &path).unwrap();
                s.set_sharing(sharing);
                s.set_threads(threads);
                s.count_updates();
                s.run(2_000);
            }
            check(&s, before);
        }
    }
}

/// NashConv on Leduc after `rounds` rounds with the discount and the floor of a real run, the
/// average of `seeds` runs. The threads take turns on one core, so each lacks exactly what it
/// would lack on cores of its own, however busy the machine is.
fn conv_in_turns(threads: usize, merge_every: u32, rounds: u64, seeds: u64) -> f64 {
    let run = |seed| {
        let cfg = real(seed).linear(rounds / 200, rounds / 5).threads(threads);
        let mut s = solver(Leduc::new(2), cfg);
        s.set_sharing(Sharing {
            patient: true,
            merge_every,
        });
        s.take_turns(1);
        s.run(rounds);
        nash_conv(s.game(), &s.average_policy())
    };
    std::thread::scope(|scope| {
        let runs: Vec<_> = (1..=seeds).map(|i| scope.spawn(move || run(i))).collect();
        runs.into_iter().map(|r| r.join().unwrap()).sum::<f64>() / seeds as f64
    })
}

/// A strategy at the busiest points is as old as the threads' lag, `threads x merge_every`
/// rounds, so what counts is how often it can change in a run: rounds / lag. The full-size run
/// changes it about 270,000 times, this one 25,000 times, and gets as close to perfect play as a
/// run whose threads share every number at once.
#[test]
fn copies_learn_as_well() {
    let [today, copies] = [0, 4].map(|merge_every| conv_in_turns(4, merge_every, 400_000, 4));
    println!("NashConv: today's locks {today:.4}, copies {copies:.4}");
    assert!(copies < 0.1 && copies < 1.1 * today, "{copies} and {today}");
}

/// With few changes the lag does cost, and the cost falls nearly in step with their number: four
/// times as many leave about a third of it. So it is measured where it shows, and a long run has
/// next to none.
#[test]
fn a_lags_cost_falls_with_the_number_of_changes() {
    let rounds = 400_000;
    let today = conv_in_turns(64, 0, rounds, 2);
    let [few, many] = [16, 4].map(|merge_every| {
        let changes = (rounds / (64 * merge_every as u64)) as f64;
        let cost = conv_in_turns(64, merge_every, rounds, 2) - today;
        println!(
            "{changes:.0} changes: {cost:.4} worse, times the changes {:.0}",
            cost * changes
        );
        (cost, cost * changes)
    });
    assert!(few.0 > 2.5 * many.0, "{few:?} and {many:?}");
    assert!(few.1 < 60.0 && many.1 < 60.0, "{few:?} and {many:?}");
}

/// Turns change where the threads run, not what they do: on one core a run is the same bit for bit
/// every time, and on any number of cores no update is lost.
#[test]
fn threads_that_take_turns_lose_nothing() {
    let run = |cores, merge_every| {
        let mut s = solver(Kuhn::new(3), config(4).threads(10));
        s.set_sharing(Sharing {
            patient: true,
            merge_every,
        });
        s.take_turns(cores);
        s.count_updates();
        for rounds in [1, 9, 20_000] {
            s.run(rounds);
        }
        s
    };
    for merge_every in [0, 1, 64] {
        let [a, b] = [(); 2].map(|_| run(1, merge_every));
        assert!(run_state(&a) == run_state(&b), "{merge_every}");
        for cores in [0, 1, 3, 4, 10, 99] {
            let s = run(cores, merge_every);
            assert_eq!(s.iterations(), 20_010);
            let mut strategies = 0.0;
            s.for_each_set(|_, _, sums| strategies += sums.iter().sum::<f64>());
            assert!(
                (strategies - s.added().strategies as f64).abs() < 1.0,
                "{cores} {merge_every}"
            );
        }
    }
}

/// One thread shares nothing: its run is the same bit for bit.
#[test]
fn sharing_changes_nothing_on_one_thread() {
    let run = |sharing: Option<Sharing>| {
        let mut s = solver(Leduc::new(2), real(9).hands_per_deal(2));
        if let Some(sharing) = sharing {
            s.set_sharing(sharing);
        }
        s.run(5_000);
        assert_eq!((s.copies(), s.lock_waits()), ((0, 0), 0));
        run_state(&s)
    };
    let plain = run(None);
    for sharing in sharings() {
        assert!(run(Some(sharing)) == plain, "{sharing:?}");
    }
}

#[test]
#[should_panic(expected = "Mccfr::every_hand")]
fn only_its_own_constructor_makes_one() {
    Mccfr::new(Kuhn::new(2), config(1));
}

#[test]
#[should_panic(expected = "a number of hands a deal is for every-hand runs only")]
fn some_hands_a_deal_are_refused_elsewhere() {
    Mccfr::new(
        Kuhn::new(2),
        MccfrConfig::new(Sampling::External, 1).hands_per_deal(2),
    );
}

#[test]
#[should_panic(expected = "pruning is only defined for external sampling")]
fn pruning_is_refused() {
    solver(Kuhn::new(2), config(1).pruning(0, -1.0, 0.95));
}

/// Copying one run's numbers into a fresh one gives the same strategy, average and further
/// training as the run itself, in both storages, and writing back what is there changes nothing.
#[test]
fn numbers_can_be_moved_into_a_fresh_run() {
    for cfg in [config(11), real(11)] {
        let mut old = solver(Leduc::new(3), cfg);
        old.run(2_000);
        let groups = old.dense_layout().unwrap().groups();
        let before = run_state(&old);
        old.edit_dense_sets(0..groups, |_, _, _| {});
        assert!(run_state(&old) == before);

        let mut numbers = std::collections::HashMap::new();
        old.for_each_dense_set(0..groups, |key, r, s| {
            numbers.insert(key, (r.to_vec(), s.to_vec()));
        });
        let mut fresh = solver(Leduc::new(3), cfg);
        let mut seen = 0;
        fresh.edit_dense_sets(0..groups, |key, r, s| {
            let (regrets, sums) = &numbers[&key];
            r.copy_from_slice(regrets);
            s.copy_from_slice(sums);
            seen += 1;
        });
        assert_eq!(seen, numbers.len());
        assert_eq!(fresh.regrets(), old.regrets());
        assert_eq!(fresh.strategy_sums(), old.strategy_sums());
    }
    // Integers stay in their range: at the floor below, at the largest above.
    let mut s = solver(Leduc::new(2), real(1));
    s.edit_dense_sets(0..1, |_, r, _| {
        r[0] = -1e30;
        r[1] = 1e30;
    });
    let floor = real(1).regret_floor.unwrap();
    s.for_each_dense_set(0..1, |_, r, _| {
        assert_eq!(r[0], floor);
        assert!(r[1] > 1e5, "{r:?}");
    });
}

/// Threads that keep copies of the busiest rows play from the edited numbers at once: with one
/// action far ahead everywhere, nobody plays another one again, as an old copy would.
#[test]
fn edited_numbers_reach_the_threads_copies() {
    for sharing in sharings() {
        let mut s = solver(Kuhn::new(3), config(12).threads(4));
        s.set_sharing(sharing);
        s.run(20_000);
        assert_eq!(s.copies().0 > 0, sharing.merge_every > 0);
        let groups = s.dense_layout().unwrap().groups();
        s.edit_dense_sets(0..groups, |_, r, sums| {
            r.fill(-1e6);
            r[0] = 1e6;
            sums.fill(0.0);
        });
        s.run(1_000);
        let mut first = 0.0;
        s.for_each_dense_set(0..groups, |key, _, sums| {
            first += sums[0];
            assert_eq!(sums[1..].iter().sum::<f64>(), 0.0, "{sharing:?}: set {key:#x}");
        });
        assert!(first > 0.0);
    }
}
