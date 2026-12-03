//! Batched Monte Carlo CFR (Phase 8b, S3): the same run bit for bit on any number of
//! threads, and it converges as plain external sampling does (two-player Kuhn and Leduc to
//! their values; three-player Kuhn's NashConv falling).

mod common;

use cfr::{
    nash_conv, BatchConfig, BatchedMccfr, Game, InfoKey, Mccfr, MccfrConfig, Policy, Sampling,
    Solver,
};
use common::measure;
use toygames::{Kuhn, Leduc};

/// Leduc's value for player 0 (OpenSpiel, CFR+ to 4e-6).
const LEDUC_VALUE: f64 = -0.085606;

/// Every information set's average strategy, in the table's order, as bits.
fn fingerprint<G>(solver: &BatchedMccfr<G>) -> Vec<(InfoKey, Vec<u64>)>
where
    G: Game + Sync,
    G::State: Send,
{
    let policy = solver.average_policy();
    let table = solver.table();
    table
        .keys()
        .iter()
        .zip(table.sets())
        .map(|(&key, set)| {
            let mut probs = vec![0.0; set.num_actions as usize];
            policy.action_probs(key, &mut probs);
            (key, probs.iter().map(|p| p.to_bits()).collect())
        })
        .collect()
}

#[test]
fn a_run_is_the_same_bit_for_bit_on_any_number_of_threads() {
    let iterations = if cfg!(debug_assertions) {
        2_000
    } else {
        40_000
    };
    for players in [2, 3] {
        let runs: Vec<_> = [1, 2, 3, 8]
            .into_iter()
            .map(|threads| {
                let cfg = BatchConfig::new(7).batch(50).threads(threads);
                let mut s = BatchedMccfr::new(Kuhn::new(players), cfg);
                s.run(iterations);
                assert_eq!(s.iterations(), iterations);
                (fingerprint(&s), s.nodes_touched())
            })
            .collect();
        for r in &runs[1..] {
            assert!(
                r == &runs[0],
                "{players} players: a thread count changed the run"
            );
        }
        assert_eq!(runs[0].0.len(), if players == 2 { 12 } else { 48 });
    }
    let leduc = |threads| {
        let mut s = BatchedMccfr::new(Leduc::new(2), BatchConfig::new(3).threads(threads));
        s.run(if cfg!(debug_assertions) { 640 } else { 6_400 });
        fingerprint(&s)
    };
    assert!(leduc(1) == leduc(4));
}

/// A run that `go_on` stops between batches is a run of the iterations it reached, to the bit,
/// on any number of threads; `go_on` is asked before each batch with the iterations and nodes
/// touched so far.
#[test]
fn a_run_stopped_between_batches_is_a_run_of_the_iterations_it_reached() {
    let (batch, stop_at) = (50u64, 1_000u64);
    let plain = {
        let mut s = BatchedMccfr::new(Leduc::new(2), BatchConfig::new(9).batch(batch as usize));
        s.run_batches(stop_at);
        (fingerprint(&s), s.nodes_touched())
    };
    for threads in [1, 3] {
        let cfg = BatchConfig::new(9).batch(batch as usize).threads(threads);
        let mut s = BatchedMccfr::new(Leduc::new(2), cfg);
        let mut asked = Vec::new();
        s.run_batches_while(100 * stop_at, |_, done, nodes| {
            asked.push((done, nodes));
            done < stop_at
        });
        assert_eq!(s.iterations(), stop_at, "{threads} threads");
        assert!(
            (fingerprint(&s), s.nodes_touched()) == plain,
            "{threads} threads"
        );
        let done: Vec<u64> = asked.iter().map(|a| a.0).collect();
        let every: Vec<u64> = (0..=stop_at / batch).map(|b| b * batch).collect();
        assert_eq!(done, every, "asked before each batch and once more");
        assert_eq!(asked.last().unwrap().1, plain.1);
        assert!(asked.windows(2).all(|w| w[0].1 < w[1].1));
    }
    // Stopped before the first batch: nothing runs.
    let mut s = BatchedMccfr::new(Leduc::new(2), BatchConfig::new(9).threads(2));
    s.run_batches_while(stop_at, |_, _, _| false);
    assert_eq!(
        (s.iterations(), s.nodes_touched(), s.info_sets()),
        (0, 0, 0)
    );
}

#[test]
fn the_seed_and_the_batch_size_make_the_run() {
    let run = |seed, batch| {
        let mut s = BatchedMccfr::new(Kuhn::new(3), BatchConfig::new(seed).batch(batch));
        s.run(4_800);
        fingerprint(&s)
    };
    assert!(run(1, 16) == run(1, 16));
    assert!(run(1, 16) != run(2, 16));
    assert!(run(1, 16) != run(1, 32));
    // Whole batches only.
    let mut s = BatchedMccfr::new(Kuhn::new(2), BatchConfig::new(1).batch(64));
    s.run(100);
    assert_eq!(s.iterations(), 128);
    s.iterate();
    assert_eq!(s.iterations(), 192);
}

#[test]
fn the_current_and_average_strategies_are_uniform_where_never_met() {
    let s = BatchedMccfr::new(Kuhn::new(2), BatchConfig::new(1));
    let mut out = [0.0; 2];
    s.current(12345, &mut out);
    assert_eq!(out, [0.5, 0.5]);
    s.average(12345, &mut out);
    assert_eq!(out, [0.5, 0.5]);
    assert_eq!(s.info_sets(), 0);
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn batches_of_one_converge_on_two_player_kuhn_as_plain_external_sampling_does() {
    // Plain external sampling's bar (`tests/kuhn2.rs`): exploitability under 1e-3 and the
    // value within 1e-3 after 2 million iterations.
    for until in [Some(100_000), None] {
        let cfg = BatchConfig::new(1).batch(1).linear_until(until);
        let mut s = BatchedMccfr::new(Kuhn::new(2), cfg);
        s.run(2_000_000);
        let (expl, value) = measure(&Kuhn::new(2), &s);
        println!("Kuhn, batches of 1, linear until {until:?}: {expl:.2e}, value {value:.6}");
        assert!(expl < 1e-3, "{expl}");
        assert!((value + 1.0 / 18.0).abs() < 1e-3, "{value}");
    }
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn batches_of_64_converge_with_the_lag_they_cost() {
    // Two-player Kuhn meets every information set at every iteration, so a batch's lag is
    // at its worst there: after 2 million iterations batches of 64 are at 1.2e-3 to 1.8e-3
    // over seeds 1 to 5, batches of one and plain external sampling at 3e-4 to 9e-4.
    let cfg = BatchConfig::new(1).linear_until(Some(100_000));
    let mut s = BatchedMccfr::new(Kuhn::new(2), cfg);
    s.run(2_000_000);
    let (expl, value) = measure(&Kuhn::new(2), &s);
    println!("Kuhn, batches of 64: exploitability {expl:.2e}, value {value:.6}");
    assert!(expl < 2.5e-3, "{expl}");
    assert!((value + 1.0 / 18.0).abs() < 2.5e-3, "{value}");
    // Leduc on 4 threads, beside plain external sampling on one with the same iterations.
    let iterations = 2_000_000;
    let mut batched = BatchedMccfr::new(Leduc::new(2), BatchConfig::new(1).threads(4));
    batched.run(iterations);
    let mut plain = Mccfr::new(Leduc::new(2), MccfrConfig::new(Sampling::External, 1));
    plain.run(iterations);
    let (e_batched, v_batched) = measure(&Leduc::new(2), &batched);
    let (e_plain, v_plain) = measure(&Leduc::new(2), &plain);
    println!(
        "Leduc: batched {e_batched:.2e} (value {v_batched:.6}), plain {e_plain:.2e} \
         (value {v_plain:.6})"
    );
    assert_eq!(batched.info_sets(), 936);
    assert!(e_batched < 2.5e-2, "{e_batched}");
    assert!((v_batched - LEDUC_VALUE).abs() < 5e-2, "{v_batched}");
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow in a debug build: cargo test --release"
)]
fn three_player_kuhn_nash_conv_falls() {
    let game = Kuhn::new(3);
    let cfg = BatchConfig::new(1).threads(4).linear_until(Some(100_000));
    let mut s = BatchedMccfr::new(Kuhn::new(3), cfg);
    let mut curve = Vec::new();
    for c in [10_000, 100_000, 1_000_000, 4_000_000] {
        s.run(c - s.iterations());
        curve.push(nash_conv(&game, &s.average_policy()));
    }
    let shown: Vec<String> = curve.iter().map(|x| format!("{x:.2e}")).collect();
    println!("3-player Kuhn, batched: NashConv {}", shown.join(", "));
    for w in curve.windows(2) {
        assert!(w[1] < w[0], "NashConv rose: {curve:?}");
    }
    assert!(*curve.last().unwrap() < 5e-3, "{curve:?}");
}

/// A hash of a run: every information set's key, its average and current strategies' bits,
/// in the table's order, and the nodes touched.
fn run_hash<G>(solver: &BatchedMccfr<G>) -> u64
where
    G: Game + Sync,
    G::State: Send,
{
    let mut h = 0xcbf2_9ce4_8422_2325u64;
    let mut eat = |x: u64| {
        for b in x.to_le_bytes() {
            h = (h ^ b as u64).wrapping_mul(0x0100_0000_01b3);
        }
    };
    for (key, bits) in fingerprint(solver) {
        eat(key);
        let mut current = vec![0.0; bits.len()];
        solver.current(key, &mut current);
        for (b, c) in bits.iter().zip(&current) {
            eat(*b);
            eat(c.to_bits());
        }
    }
    eat(solver.nodes_touched());
    h
}

/// A run and the hash S3a's implementation gave it.
struct Golden {
    game: &'static str,
    seed: u64,
    batch: usize,
    until: Option<u64>,
    iterations: u64,
    hash: u64,
}

#[test]
fn runs_are_the_ones_s3a_made() {
    // S3e made batches apply in parallel and hands a batch's iterations out in chunks; every
    // run is still S3a's to the bit (these hashes are S3a's implementation's), on any number
    // of threads. The last case has chunks of 85 iterations on 3 threads, the last one short.
    let golden = |game, seed, batch, until, iterations, hash| Golden {
        game,
        seed,
        batch,
        until,
        iterations,
        hash,
    };
    let cases = [
        golden("kuhn3", 7, 50, Some(u64::MAX), 4_000, 0xa0fe_499c_cb2f_ca64),
        golden("kuhn3", 11, 1, Some(300), 1_000, 0x79f3_95f5_1d72_60c7),
        golden("leduc", 3, 64, Some(u64::MAX), 1_280, 0x1c0e_8a39_159c_95a8),
        golden("leduc", 5, 200, None, 2_000, 0xeca2_4986_f514_3b34),
        golden(
            "leduc",
            9,
            4_096,
            Some(u64::MAX),
            8_192,
            0xcb68_bd5c_33fc_e3df,
        ),
    ];
    for c in cases {
        for threads in [1, 2, 3, 8] {
            let cfg = BatchConfig::new(c.seed)
                .batch(c.batch)
                .threads(threads)
                .linear_until(c.until);
            let h = if c.game == "kuhn3" {
                let mut s = BatchedMccfr::new(Kuhn::new(3), cfg);
                s.run(c.iterations);
                run_hash(&s)
            } else {
                let mut s = BatchedMccfr::new(Leduc::new(2), cfg);
                s.run(c.iterations);
                run_hash(&s)
            };
            assert_eq!(
                h, c.hash,
                "{} seed {} batch {} on {threads} threads",
                c.game, c.seed, c.batch
            );
        }
    }
}

/// A decision problem for one player: take the detour A (then X, worth 3, or Y, worth 0) or
/// stay home with B (worth 1). Information sets: 0 at the start, 1 after A.
struct Detour;

impl Game for Detour {
    /// The actions taken (0 or 1 each), and how many.
    type State = ([u32; 2], usize);

    fn num_players(&self) -> usize {
        1
    }

    fn root(&self) -> Self::State {
        ([0; 2], 0)
    }

    fn node(&self, s: &Self::State) -> cfr::Node {
        match s {
            (_, 0) => cfr::Node::Player(0),
            ([0, _], 1) => cfr::Node::Player(0),
            _ => cfr::Node::Terminal,
        }
    }

    fn chance_outcomes(&self, _: &Self::State, _: &mut Vec<(cfr::Action, f64)>) {
        unreachable!("no chance node")
    }

    fn legal_actions(&self, _: &Self::State, out: &mut Vec<cfr::Action>) {
        out.extend([0, 1]);
    }

    fn apply(&self, s: &mut Self::State, a: cfr::Action) {
        s.0[s.1] = a;
        s.1 += 1;
    }

    fn info_key(&self, s: &Self::State) -> InfoKey {
        s.1 as InfoKey
    }

    fn utility(&self, s: &Self::State, _: usize) -> f64 {
        match s.0 {
            [1, _] => 1.0,
            [0, 0] => 3.0,
            _ => 0.0,
        }
    }
}

#[test]
fn a_lone_player_accumulates_its_own_average_weighted_by_its_reach() {
    // Before the fix nobody else traversed, so both averages stayed uniform.
    let close = |got: [f64; 2], want: [f64; 2]| {
        assert!(
            (got[0] - want[0]).abs() < 1e-12 && (got[1] - want[1]).abs() < 1e-12,
            "{got:?} against {want:?}"
        );
    };
    for threads in [1, 2] {
        let mut s = BatchedMccfr::new(Detour, BatchConfig::new(1).batch(1).threads(threads));
        s.run(2);
        let (mut start, mut after_a) = ([0.0; 2], [0.0; 2]);
        s.average(0, &mut start);
        s.average(1, &mut after_a);
        // Iteration 1 (weight 1) plays uniformly: the start adds (0.5, 0.5), and after A,
        // reached half the time, (0.25, 0.25). Its regrets: (0.25, -0.25) at the start (A is
        // worth 1.5, B 1), (1.5, -1.5) after A. Iteration 2 (weight 2) plays A then X,
        // reached always: (2, 0) at both.
        close(start, [2.5 / 3.0, 0.5 / 3.0]);
        close(after_a, [2.25 / 2.5, 0.25 / 2.5]);
    }
    // Over many iterations the average takes the detour and X.
    let mut s = BatchedMccfr::new(Detour, BatchConfig::new(1).batch(16));
    s.run(4_096);
    let (mut start, mut after_a) = ([0.0; 2], [0.0; 2]);
    s.average(0, &mut start);
    s.average(1, &mut after_a);
    assert!(
        start[0] > 0.99 && after_a[0] > 0.99,
        "{start:?} {after_a:?}"
    );
}
