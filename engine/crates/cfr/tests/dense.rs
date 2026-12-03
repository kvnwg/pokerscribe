//! The dense layout (Pluribus's, `cfr::dense`): where the algorithm is the index's, the run
//! is the index's bit for bit; where it keeps no strategy sums, only those are missing; a
//! dense run resumes bit for bit; a checkpoint of one layout is refused by the other.

mod common;

use cfr::{exploitability, DenseGroup, Mccfr, MccfrConfig, Sampling, Solver};
use common::{numbers, Averages, Densified, TempDir};
use toygames::{Kuhn, Leduc};

fn configs() -> Vec<(&'static str, MccfrConfig)> {
    let es = MccfrConfig::new(Sampling::External, 21);
    vec![
        ("es", es),
        (
            "es-linear-prune-floor",
            es.linear(100, 4_000)
                .pruning(1_500, -20.0, 0.95)
                .regret_floor(-300.0),
        ),
        (
            "os-linear",
            MccfrConfig::new(Sampling::OUTCOME, 21).linear(250, 5_000),
        ),
        (
            "es-integers-linear-prune",
            es.compact(1_000.0)
                .regret_floor(-300.0)
                .linear(100, 4_000)
                .pruning(1_500, -20.0, 0.95),
        ),
        (
            "es-integers-linear-prune-weighted",
            es.compact(1_000.0)
                .regret_floor(-300.0)
                .linear(100, 4_000)
                .pruning(1_500, -20.0, 0.95)
                .importance_weighted(),
        ),
    ]
}

/// `dense` is `indexed` bit for bit: the same iterations, counters and regrets, and the
/// same strategy sums wherever `kept(key)` (inner keys of `game`) and none elsewhere. A set
/// the index met may be missing from the dense run's read-outs only if all its numbers are
/// zero (the dense layout can't tell it from a set never reached).
fn same_run<G: cfr::Game + Sync, H: cfr::Game + Sync>(
    name: &str,
    indexed: &Mccfr<G>,
    dense: &Mccfr<H>,
    rename: impl Fn(u64) -> u64,
    kept: impl Fn(u64) -> bool,
) {
    assert_eq!(indexed.iterations(), dense.iterations(), "{name}");
    assert_eq!(indexed.stats(), dense.stats(), "{name}");
    let a = numbers(indexed);
    let b = numbers(dense);
    let mut missing = 0;
    for (key, (regrets, sums)) in &a {
        match b.get(&rename(*key)) {
            Some((r, s)) => {
                assert_eq!(r, regrets, "{name}: regrets of {key:#x}");
                if kept(*key) {
                    assert_eq!(s, sums, "{name}: sums of {key:#x}");
                } else {
                    assert!(s.is_empty(), "{name}: {key:#x} keeps no sums");
                }
            }
            None => {
                missing += 1;
                assert!(
                    regrets.iter().all(|&x| f64::from_bits(x) == 0.0)
                        && (!kept(*key) || sums.iter().all(|&x| f64::from_bits(x) == 0.0)),
                    "{name}: {key:#x} has numbers but the dense run lists it not"
                );
            }
        }
    }
    assert_eq!(
        b.len() + missing,
        a.len(),
        "{name}: the dense run met no other sets"
    );
}

#[test]
fn where_the_algorithm_is_the_same_the_run_is_the_same() {
    for (name, cfg) in configs() {
        let raw = {
            let mut s = Mccfr::new(Leduc::new(2), cfg);
            s.run(4_000);
            s
        };
        for averages in [Averages::All, Averages::FirstRound] {
            let game = Densified::new(Leduc::new(2), averages, &[]);
            let layout = game.layout();
            let keys = game.keys.clone();
            let first_round = game.first_round.clone();
            let mut indexed = Mccfr::new(Densified::new(Leduc::new(2), averages, &[]), cfg);
            indexed.run(4_000);
            let mut dense = Mccfr::dense(game, cfg, layout);
            dense.run(4_000);
            // Renumbering the keys changes nothing: the index runs the raw game's run.
            same_run(name, &raw, &indexed, |k| keys[&k], |_| true);
            // The dense layout runs it too, all but the sums it doesn't keep.
            let kept = |k: u64| averages == Averages::All || first_round.contains(&k);
            same_run(name, &raw, &dense, |k| keys[&k], kept);
            assert!(dense.dense_layout().is_some() && indexed.dense_layout().is_none());
            if averages == Averages::All {
                // The same average strategy, so the same exploitability.
                let (x, y) = (indexed.average_policy(), dense.average_policy());
                assert_eq!(
                    exploitability(indexed.game(), &x).to_bits(),
                    exploitability(dense.game(), &y).to_bits(),
                    "{name}"
                );
            }
        }
    }
}

#[test]
fn the_average_policy_is_the_current_one_where_no_sums_are_kept() {
    let cfg = MccfrConfig::new(Sampling::External, 3);
    let game = Densified::new(Leduc::new(2), Averages::FirstRound, &[]);
    let layout = game.layout();
    let mut dense = Mccfr::dense(game, cfg, layout);
    dense.run(2_000);
    let (average, current) = (dense.average_policy(), dense.current_policy());
    let sums = dense.strategy_sums();
    let (mut first, mut later) = (0, 0);
    for (i, set) in average.table().sets().iter().enumerate() {
        let key = average.table().key(i as u32);
        let inner = *dense.game().keys.iter().find(|(_, &v)| v == key).unwrap().0;
        if dense.game().first_round.contains(&inner) {
            first += 1;
            continue;
        }
        later += 1;
        assert!(sums[set.range()].iter().all(|&x| x == 0.0));
        assert_eq!(average.get(key), current.get(key));
    }
    assert!(first > 0 && later > 0);
}

#[test]
fn a_dense_run_resumes_bit_for_bit() {
    let dir = TempDir::new("dense-resume");
    for (name, cfg) in configs() {
        let make = || Densified::new(Leduc::new(2), Averages::FirstRound, &[]);
        let layout = make().layout();
        let mut whole = Mccfr::dense(make(), cfg, layout.clone());
        whole.run(6_000);

        let path = dir.file(name);
        let mut first = Mccfr::dense(make(), cfg, layout.clone());
        first.run(2_500);
        first.save(&path).unwrap();
        let at_save = numbers(&first);
        drop(first);
        let mut second = Mccfr::resume_dense(make(), layout.clone(), &path).unwrap();
        assert_eq!(second.config(), &cfg, "{name}");
        assert_eq!(numbers(&second), at_save, "{name}: loading changes nothing");
        second.run(1_501);
        second.save(&path).unwrap();
        drop(second);
        let mut third = Mccfr::resume_dense(make(), layout.clone(), &path).unwrap();
        third.run(1_999);
        assert_eq!(third.iterations(), 6_000);
        assert_eq!(third.stats(), whole.stats(), "{name}");
        assert_eq!(numbers(&third), numbers(&whole), "{name}");
        // And the same checkpoint, byte for byte: generators, counters and arrays.
        let (a, b) = (
            dir.file(&format!("{name}-a")),
            dir.file(&format!("{name}-b")),
        );
        third.save(&a).unwrap();
        whole.save(&b).unwrap();
        assert_eq!(
            std::fs::read(&a).unwrap(),
            std::fs::read(&b).unwrap(),
            "{name}"
        );
    }
}

#[test]
fn a_checkpoint_is_refused_by_the_other_layout_and_by_another_layout() {
    let dir = TempDir::new("dense-refused");
    let cfg = MccfrConfig::new(Sampling::External, 9).compact(1_000.0);
    let make = |averages| Densified::new(Leduc::new(2), averages, &[]);
    let mut dense = Mccfr::dense(
        make(Averages::FirstRound),
        cfg,
        make(Averages::FirstRound).layout(),
    );
    dense.run(500);
    dense.save(dir.file("dense")).unwrap();
    let mut indexed = Mccfr::new(make(Averages::FirstRound), cfg);
    indexed.run(500);
    indexed.save(dir.file("index")).unwrap();

    let err = Mccfr::resume(make(Averages::FirstRound), dir.file("dense"))
        .err()
        .expect("refused");
    assert!(err.to_string().contains("dense layout"), "{err}");
    let err = Mccfr::resume_dense(
        make(Averages::FirstRound),
        make(Averages::FirstRound).layout(),
        dir.file("index"),
    )
    .err()
    .expect("refused");
    assert!(err.to_string().contains("with the index"), "{err}");
    // Averages kept in other groups: another layout.
    let err = Mccfr::resume_dense(
        make(Averages::All),
        make(Averages::All).layout(),
        dir.file("dense"),
    )
    .err()
    .expect("refused");
    assert!(err.to_string().contains("layout"), "{err}");
    // A damaged byte anywhere in the arrays is caught by the checksum.
    let mut bytes = std::fs::read(dir.file("dense")).unwrap();
    let at = bytes.len() - 100;
    bytes[at] ^= 1;
    std::fs::write(dir.file("damaged"), &bytes).unwrap();
    let err = Mccfr::resume_dense(
        make(Averages::FirstRound),
        make(Averages::FirstRound).layout(),
        dir.file("damaged"),
    )
    .err()
    .expect("refused");
    assert!(err.to_string().contains("checksum"), "{err}");
}

#[test]
fn memory_is_the_layouts() {
    let game = Densified::new(
        Kuhn::new(3),
        Averages::FirstRound,
        &[DenseGroup {
            sets: 1_000,
            actions: 3,
            player: 0,
            average: false,
        }],
    );
    let layout = game.layout();
    let cfg = MccfrConfig::new(Sampling::External, 1).compact(100.0);
    let mut solver = Mccfr::dense(game, cfg, layout.clone());
    solver.run(100);
    let m = solver.memory();
    assert_eq!(m.info_sets as u64, layout.info_sets());
    assert_eq!(m.slots as u64, layout.slots());
    assert_eq!(m.regret_bytes as u64, 4 * layout.slots());
    assert_eq!(m.strategy_bytes as u64, 8 * layout.sum_slots());
    assert_eq!(m.index_bytes, 24 * layout.groups());
    assert_eq!(solver.info_sets() as u64, layout.info_sets());
    // Kuhn has one betting round: every one of its sets keeps sums, the extra group none.
    assert_eq!(layout.sum_slots(), layout.slots() - 3_000);
}

#[test]
fn threads_share_the_dense_arrays_and_converge() {
    // Every group keeps its average, so the bound is the index's (`tests/parallel.rs`).
    let iterations = if cfg!(debug_assertions) {
        200_000
    } else {
        4_000_000
    };
    let game = Densified::new(Leduc::new(2), Averages::All, &[]);
    let layout = game.layout();
    let cfg = MccfrConfig::new(Sampling::External, 7).threads(4);
    let mut solver = Mccfr::dense(game, cfg, layout);
    solver.run(iterations);
    assert_eq!(solver.iterations(), iterations);
    let e = exploitability(solver.game(), &solver.average_policy());
    if !cfg!(debug_assertions) {
        assert!(e < 2.5e-2, "exploitability {e}");
    }
}
