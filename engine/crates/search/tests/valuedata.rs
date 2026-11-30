//! Phase 9's data job (`search::valuedata`) on the small trained blueprint of
//! `tests/agent.rs`: under the trainer contract it stops within a unit and goes on without
//! doing a finished file again, refuses another job's checkpoint, and writes the same files
//! on 1 and 3 threads; its labels are counterfactual values that add up to zero, and every
//! combo off the board has one (solved, or its best response's when the solve left it
//! out); a turn card drawn at random gives labels whose mean over the cards is the exact
//! value at the end of the flop; and the random states' ranges follow hand strength.

use std::sync::Arc;

use abstract_game::{preflop_class, AbstractGame, Bucketer, Card, GameConfig, Menus, Street};
use blueprint::{Blueprint, StrategyFile};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use nlhe::Action;
use rayon::prelude::*;
use search::cards::{blocked, card_mask, combo_index, mix, NUM_COMBOS};
use search::harvest::{self, Pbs, SET_TEST, SET_TRAIN, SOURCE_HARVESTED, SOURCE_RANDOM};
use search::netleaf::average_over_next_card;
use search::valuedata::{
    self, flop_estimate, pruned_ranges, read_examples, recursive_range, solve_example_on,
    strength_order, turn_card, DataConfig, DataEnd, Example,
};

/// The 169 starting hands, then the category of the best hand (9 buckets a street).
#[derive(Clone, Copy, Debug, Default)]
struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            9
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards).category() as u64
    }
}

fn blueprint() -> Arc<Blueprint<Category>> {
    let game = AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap();
    let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 7));
    solver.run(3_000);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let config = solver.game().config().clone();
    Arc::new(Blueprint::new(AbstractGame::new(config, Category).unwrap(), file).unwrap())
}

/// A small job for the test blueprint: 16-lane tables, S both choosing with few
/// iterations, two harvest runs, random states solved and not, shards of 3, the noise pass.
fn small_job(strategy: &std::path::Path) -> DataConfig {
    let text = serde_json::json!({
        "valuedata": 1,
        "strategy": strategy,
        "leaf": {"deals": 2000, "seed": 3, "lanes": 16, "part_nodes": 9},
        "agent": {"leaf_choice": "both", "play": "average", "flop_iterations": 40,
                  "turn_iterations": 16, "river_iterations": 60, "prune": 0.02},
        "harvest": [{"set": "train", "seed": 11, "deals": 20, "chunk": 10},
                    {"set": "test", "seed": 12, "deals": 20, "chunk": 20}],
        "random": [{"set": "train", "seed": 21, "count": 4},
                   {"set": "test", "seed": 22, "count": 2},
                   {"set": "train", "seed": 23, "count": 3, "solve": false, "chunk": 2}],
        "select": {"train": 5, "test": 3},
        "solve": {"target": 0.02, "iterations": 40, "prune": 0.001, "shard": 3},
        "noise": {"count": 2, "target": 0.01, "iterations": 80}
    })
    .to_string();
    DataConfig::from_json(&text).unwrap()
}

fn files(dir: &std::path::Path) -> Vec<(String, Vec<u8>)> {
    let mut out: Vec<(String, Vec<u8>)> = std::fs::read_dir(dir)
        .unwrap()
        .map(|e| e.unwrap().file_name().to_string_lossy().into_owned())
        .filter(|n| [".pbs", ".vex", ".tab"].iter().any(|x| n.ends_with(x)))
        .map(|n| {
            let b = std::fs::read(dir.join(&n)).unwrap();
            (n, b)
        })
        .collect();
    out.sort();
    out
}

#[test]
fn the_data_job_stops_goes_on_and_writes_the_same_files_on_any_threads() {
    let bp = blueprint();
    let strategy = std::env::current_exe().unwrap(); // any file: only hashed
    let config = small_job(&strategy);
    let dir = std::env::temp_dir().join(format!("search-valuedata-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    let three = rayon::ThreadPoolBuilder::new()
        .num_threads(3)
        .build()
        .unwrap();
    let run = |dir: &std::path::Path, resume: bool, stop: &(dyn Fn() -> bool + Sync), events: &mut Vec<serde_json::Value>| {
        valuedata::run(Arc::clone(&bp), &config, dir, resume, stop, &mut |v| events.push(v))
    };
    // --resume with nothing to resume is an error.
    assert!(three.install(|| run(&dir, true, &|| false, &mut Vec::new())).is_err());
    // Stopped once the first shard is written: the second is given up.
    let first = dir.join(valuedata::shard_name("shard", 0));
    let mut events = Vec::new();
    let end = three
        .install(|| run(&dir, false, &|| first.exists(), &mut events))
        .unwrap();
    assert_eq!(end, DataEnd::Stopped);
    let last = events.last().unwrap();
    assert_eq!(last["event"], "saved on SIGTERM");
    assert_eq!(last["step"], "solve");
    for f in [
        "pbs-test.pbs",
        "pbs-train.pbs",
        "pool-train.pbs",
        "pool-test.pbs",
        "pbs.json",
        "tables-test.tab",
        "harvest-train-11-000.pbs",
        "harvest-train-11-001.json",
        "harvest-test-12-000.pbs",
        "random-train-23-000.pbs",
        "random-train-23-001.pbs",
    ] {
        assert!(dir.join(f).exists(), "{f}");
    }
    assert!(!dir.join(valuedata::shard_name("shard", 1)).exists());
    assert!(!dir.join("manifest.json").exists());
    let written = std::fs::metadata(&first).unwrap().modified().unwrap();
    // A checkpoint is there: without --resume, or for another job, it is refused.
    assert!(run(&dir, false, &|| false, &mut Vec::new()).is_err());
    let mut other = config.clone();
    other.solve.target = 0.03;
    assert!(valuedata::run(Arc::clone(&bp), &other, &dir, true, &|| false, &mut |_| {}).is_err());
    // Resumed: the finished shard is kept as it is, the rest are solved.
    let mut resumed = Vec::new();
    let end = three
        .install(|| run(&dir, true, &|| false, &mut resumed))
        .unwrap();
    let DataEnd::Done(manifest) = end else {
        panic!("not done: {resumed:?}");
    };
    assert_eq!(std::fs::metadata(&first).unwrap().modified().unwrap(), written);
    assert!(!resumed
        .iter()
        .any(|e| e["step"] == "solve" && e["shard"] == 0));
    assert!(!resumed.iter().any(|e| e["step"] == "harvest"));
    // Every file is in the manifest with its checksum.
    let all = files(&dir);
    assert_eq!(manifest["files"].as_object().unwrap().len(), all.len());
    for (name, _) in &all {
        assert!(manifest["files"][name].is_string(), "{name}");
    }

    // The states and the examples.
    let test = harvest::read_file(&dir.join("pbs-test.pbs")).unwrap();
    let train = harvest::read_file(&dir.join("pbs-train.pbs")).unwrap();
    assert!(test.iter().all(|p| p.set == SET_TEST) && train.iter().all(|p| p.set == SET_TRAIN));
    let list: Vec<Pbs> = test.iter().chain(&train).cloned().collect();
    for (i, p) in list.iter().enumerate() {
        assert_eq!(p.index as usize, i, "test first, then train, numbered in order");
    }
    for set in [&test, &train] {
        assert!(set.iter().any(|p| p.source == SOURCE_HARVESTED));
        assert!(set.iter().any(|p| p.source == SOURCE_RANDOM));
        // Harvested and random take turns.
        assert_ne!(set[0].source, set[1].source);
    }
    assert_eq!(train.iter().filter(|p| p.source == SOURCE_RANDOM).count(), 4);
    assert_eq!(test.iter().filter(|p| p.source == SOURCE_RANDOM).count(), 2);
    let examples: Vec<Example> = (0..list.len().div_ceil(3))
        .flat_map(|j| read_examples(&dir.join(valuedata::shard_name("shard", j as u64))).unwrap())
        .collect();
    assert_eq!(examples.len(), list.len());
    for (e, p) in examples.iter().zip(&list) {
        assert_eq!(e.index, p.index);
        assert_eq!(e.turn, turn_card(p));
        assert!(!p.flop.contains(&e.turn));
        assert!(e.iterations > 0, "state {} not solved", p.index);
        let ranges = pruned_ranges(p, 0.001);
        let board = card_mask(&p.flop) | 1u64 << e.turn;
        let solved = (0..2).all(|q| (0..NUM_COMBOS).any(|h| e.has(q, h)));
        let mut weighted = 0.0;
        for q in 0..2 {
            let total: f64 = (0..NUM_COMBOS)
                .filter(|&h| e.has(q, h))
                .map(|h| ranges[q][h])
                .sum();
            for h in 0..NUM_COMBOS {
                let x = e.values[q][h];
                assert!(!(e.has(q, h) && e.has_best(q, h)));
                if e.has(q, h) {
                    assert!(ranges[q][h] > 0.0 && !blocked(h, 1u64 << e.turn));
                    assert!(x.is_finite() && x.abs() < 25.0);
                    weighted += ranges[q][h] / total * x as f64;
                } else if e.has_best(q, h) {
                    // Left out of the solve: not in the pruned range, off the board.
                    assert!(ranges[q][h] == 0.0 && !blocked(h, board));
                    assert!(x.is_finite() && x.abs() < 25.0);
                } else {
                    assert_eq!(x, 0.0);
                    // Only the board's combos, or none in an example not solved.
                    assert!(blocked(h, board) || !solved, "state {} player {q} combo {h}", p.index);
                }
            }
            if solved {
                assert!((0..NUM_COMBOS).any(|h| e.has_best(q, h)), "state {}: no best response", p.index);
            }
        }
        // Counterfactual values: both players' range-weighted values add up to zero.
        assert!(weighted.abs() < 1e-4, "state {}: {weighted}", p.index);
    }
    let noise: Vec<Example> = read_examples(&dir.join(valuedata::shard_name("noise", 0))).unwrap();
    assert_eq!(noise.len(), 2);
    for (n, e) in noise.iter().zip(&examples) {
        assert_eq!((n.index, n.turn, &n.mask, &n.best), (e.index, e.turn, &e.mask, &e.best));
        assert!(n.exploitability <= e.exploitability.max(0.01) + 1e-6);
    }
    let tables = valuedata::read_table_values(&dir.join("tables-test.tab")).unwrap();
    assert!(!tables.is_empty(), "no harvested test state with a table");
    assert_eq!(tables.len() % 16, 0);

    // The same job on one thread, from the start: the same files, byte for byte.
    let dir1 = std::env::temp_dir().join(format!("search-valuedata-1-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir1);
    let one = rayon::ThreadPoolBuilder::new()
        .num_threads(1)
        .build()
        .unwrap();
    let end = one.install(|| run(&dir1, false, &|| false, &mut Vec::new())).unwrap();
    assert!(matches!(end, DataEnd::Done(_)));
    let a = files(&dir);
    let b = files(&dir1);
    assert_eq!(
        a.iter().map(|x| &x.0).collect::<Vec<_>>(),
        b.iter().map(|x| &x.0).collect::<Vec<_>>()
    );
    for ((name, x), (_, y)) in a.iter().zip(&b) {
        assert!(x == y, "{name} differs on 1 and 3 threads");
    }
    std::fs::remove_dir_all(&dir1).ok();

    // The trainer's arrays from the finished job.
    the_trainers_arrays_are_the_jobs_files(&dir, &list, &examples);
    std::fs::remove_dir_all(&dir).ok();
}

/// `search::netdata` on a finished job: T's rows are the examples in the standard naming,
/// a network's values at flop-end states are the flop search's, O1 reads every state with
/// a table, and a damaged file is refused.
fn the_trainers_arrays_are_the_jobs_files(dir: &std::path::Path, list: &[Pbs], examples: &[Example]) {
    use search::netdata::{self, Work, META};
    use search::netleaf::{LeafNet, LeafQuery, NetLeaves};
    use valuenet::{Kind, Net, BOARD_AT, INPUTS, OUTPUTS, POT_AT};
    let work = Work::open(dir).unwrap();
    assert_eq!(work.prune, 0.001);
    let ([train, test, noise], empty) = netdata::turn_rows(&work).unwrap();
    let labelled = |e: &Example| (0..2).any(|q| (0..NUM_COMBOS).any(|h| e.has(q, h)));
    assert_eq!(empty, examples.iter().filter(|e| !labelled(e)).count());
    assert_eq!(noise.n, 2);
    for (rows, set) in [(&train, SET_TRAIN), (&test, SET_TEST)] {
        let es: Vec<&Example> = examples.iter().filter(|e| e.set == set && labelled(e)).collect();
        assert_eq!(rows.n, es.len());
        assert_eq!(rows.meta.len(), rows.n * META.len());
        for (i, e) in es.iter().enumerate() {
            let p = &list[e.index as usize];
            let meta = &rows.meta[i * META.len()..(i + 1) * META.len()];
            assert_eq!(
                meta,
                &[e.index as i64, e.set as i64, e.source as i64, e.turn as i64, e.iterations as i64,
                  (e.exploitability as f64 * 1e6).round() as i64, p.origin as i64, p.key as i64]
            );
            let x = &rows.x[i * INPUTS..(i + 1) * INPUTS];
            let y = &rows.y[i * OUTPUTS..(i + 1) * OUTPUTS];
            let m = &rows.m[i * OUTPUTS..(i + 1) * OUTPUTS];
            // Four board cards, each range adding up to 1, the pot's share.
            assert_eq!(x[BOARD_AT..POT_AT].iter().filter(|&&b| b == 1.0).count(), 4);
            assert_eq!(x[BOARD_AT..POT_AT].iter().filter(|&&b| b != 0.0).count(), 4);
            assert_eq!(x[POT_AT], p.pot_share() as f32);
            for q in 0..2 {
                let t: f64 = x[q * NUM_COMBOS..(q + 1) * NUM_COMBOS].iter().map(|&v| v as f64).sum();
                assert!((t - 1.0).abs() < 1e-5, "{t}");
                // The labels are the example's, renamed: the same values, the solved ones
                // (1) where the input's range has weight, the best responses' (2) where it
                // has none.
                for code in [1u8, 2] {
                    let mut ours: Vec<f32> = (0..NUM_COMBOS)
                        .filter(|&g| m[q * NUM_COMBOS + g] == code)
                        .map(|g| y[q * NUM_COMBOS + g])
                        .collect();
                    let mut theirs: Vec<f32> = (0..NUM_COMBOS)
                        .filter(|&h| e.label(q, h) == code)
                        .map(|h| e.values[q][h])
                        .collect();
                    ours.sort_by(f32::total_cmp);
                    theirs.sort_by(f32::total_cmp);
                    assert_eq!(ours, theirs, "code {code}");
                    assert!(!ours.is_empty(), "code {code}");
                }
                for g in 0..NUM_COMBOS {
                    let k = q * NUM_COMBOS + g;
                    assert!(m[k] <= 2);
                    assert!(m[k] != 1 || x[k] > 0.0);
                    assert!(m[k] != 2 || x[k] == 0.0);
                    assert!(m[k] != 0 || y[k] == 0.0);
                }
            }
        }
    }

    // A T network's values at flop-end states, averaged over the turn card: F's labels.
    let pool = harvest::read_file(&dir.join("pool-test.pbs")).unwrap();
    assert!(!pool.is_empty());
    let t = Arc::new(Net::random(Kind::Turn, &[16], 3));
    let (v, rows) = netdata::net_rows(Arc::clone(&t), &pool, 0.001, 3, true).unwrap();
    assert_eq!((v.len(), rows.n), (pool.len(), pool.len()));
    // How many states go to the network at once changes nothing.
    assert_eq!(netdata::net_rows(Arc::clone(&t), &pool, 0.001, 1, true).unwrap(), (v.clone(), rows.clone()));
    // Without the best responses, the same values and the same labels where the range has
    // weight, and none elsewhere.
    let (v_off, rows_off) = netdata::net_rows(Arc::clone(&t), &pool, 0.001, 3, false).unwrap();
    assert_eq!(v_off, v);
    assert_eq!(rows_off.x, rows.x);
    assert_eq!(rows_off.m, rows.m.iter().map(|&b| u8::from(b == 1)).collect::<Vec<u8>>());
    let only_ones: Vec<f32> = rows.y.iter().zip(&rows.m).map(|(&y, &b)| if b == 1 { y } else { 0.0 }).collect();
    assert_eq!(rows_off.y, only_ones);
    let leaves = NetLeaves::new(Arc::clone(&t), 3).unwrap();
    for (i, p) in pool.iter().enumerate() {
        let r = pruned_ranges(p, 0.001);
        let want = leaves.values(&[LeafQuery {
            board: &p.flop, pot: p.pot as f64, behind: p.behind as f64, ranges: [&r[0], &r[1]],
        }]);
        for q in 0..2 {
            let got: Vec<f64> = v[i][q].iter().map(|&x| x as f64).collect();
            let w: Vec<f64> = want[0][q].iter().map(|&x| x as f32 as f64).collect();
            assert_eq!(got, w, "state {i}");
            // Labelled 1 where the pruned range has weight, 2 on the other combos off the
            // flop.
            let m = &rows.m[i * OUTPUTS + q * NUM_COMBOS..i * OUTPUTS + (q + 1) * NUM_COMBOS];
            let live = r[q].iter().filter(|&&x| x > 0.0).count();
            assert_eq!(m.iter().filter(|&&b| b == 1).count(), live);
            assert_eq!(m.iter().filter(|&&b| b == 2).count(), 1_176 - live);
            assert_eq!(m.iter().filter(|&&b| b > 2).count(), 0);
        }
        let x = &rows.x[i * INPUTS..(i + 1) * INPUTS];
        assert_eq!(x[BOARD_AT..POT_AT].iter().filter(|&&b| b == 1.0).count(), 3);
        assert_eq!(rows.meta[i * META.len() + 3], 255);
    }

    // O1 with a made-up F: a line for each solved harvested test state with a table.
    let f = Arc::new(Net::random(Kind::FlopEnd, &[16], 4));
    let (lines, summary) = netdata::o1(&work, Arc::clone(&f)).unwrap();
    let tables = valuedata::read_table_values(&dir.join("tables-test.tab")).unwrap();
    let want: Vec<u32> = examples
        .iter()
        .filter(|e| e.set == SET_TEST && e.source == SOURCE_HARVESTED && labelled(e))
        .filter(|e| tables.iter().any(|t| t.index == e.index))
        .map(|e| e.index)
        .collect();
    assert!(!want.is_empty());
    assert_eq!(lines.iter().map(|l| l["index"].as_u64().unwrap() as u32).collect::<Vec<_>>(), want);
    assert_eq!(summary["states"], want.len());
    for l in &lines {
        let lanes: Vec<f64> = l["lanes"].as_array().unwrap().iter().map(|x| x.as_f64().unwrap()).collect();
        assert_eq!(lanes.len(), 16);
        assert!(lanes.iter().all(|&x| x >= 0.0) && l["f"].as_f64().unwrap() >= 0.0);
        assert_eq!(l["best_lane"].as_f64().unwrap(), lanes.iter().cloned().fold(f64::INFINITY, f64::min));
        // Lane 0's error, worked out here from the files.
        let e = examples.iter().find(|e| e.index as u64 == l["index"].as_u64().unwrap()).unwrap();
        let p = &list[e.index as usize];
        let target = flop_estimate(p, 0.001, e);
        let r = pruned_ranges(p, 0.001);
        let lane0 = tables.iter().find(|t| t.index == e.index && t.lane == 0).unwrap();
        let mut err = 0.0;
        for q in 0..2 {
            let (mut s, mut w) = (0.0, 0.0);
            for h in (0..NUM_COMBOS).filter(|&h| e.has(q, h)) {
                s += r[q][h] * (lane0.values[q][h] as f64 - target[q][h]).powi(2);
                w += r[q][h];
            }
            err += s / w / 2.0;
        }
        assert!((err - lanes[0]).abs() <= 1e-12 * err.max(1e-12), "{err} {}", lanes[0]);
    }
    // O1 takes an F network only.
    assert!(netdata::o1(&work, t).is_err());

    // A file that isn't the one the manifest lists is refused.
    let shard = dir.join(valuedata::shard_name("shard", 0));
    let mut bytes = std::fs::read(&shard).unwrap();
    let at = bytes.len() / 2;
    bytes[at] ^= 1;
    std::fs::write(&shard, &bytes).unwrap();
    assert!(Work::open(dir).is_err());
}

/// A limped pot checked through the flop, a few combos a player.
fn small_state() -> Pbs {
    let flop: [Card; 3] = [4, 29, 46];
    let mask = card_mask(&flop);
    let ranges = [0u64, 1].map(|p| {
        let mut r = vec![0f32; NUM_COMBOS];
        let mut k = 0;
        let mut i = 0;
        while k < 16 {
            let c = (mix(p * 1_000 + i) % NUM_COMBOS as u64) as usize;
            i += 1;
            if blocked(c, mask) || r[c] > 0.0 {
                continue;
            }
            r[c] = 0.05 + (mix(c as u64 + 7 * p) % 1000) as f32 / 1000.0;
            k += 1;
        }
        // One combo under the prune, so it's out of every solve.
        let c = (0..NUM_COMBOS).find(|&c| !blocked(c, mask) && r[c] == 0.0).unwrap();
        r[c] = 1e-5;
        let max = r.iter().cloned().fold(0.0, f32::max);
        r.iter().map(|x| x / max).collect()
    });
    Pbs {
        index: 0,
        origin: 77,
        set: SET_TRAIN,
        source: SOURCE_RANDOM,
        searcher: harvest::NO_SEARCHER,
        flop,
        stacks: [2_000, 2_000],
        small_blind: 50,
        big_blind: 100,
        ante: 0,
        button: 0,
        actions: vec![Action::Call, Action::Check, Action::Check, Action::Check],
        pot: 200.0,
        behind: 1_900.0,
        node: -1,
        iteration: 0,
        iterations: 0,
        key: 1,
        ranges,
    }
}

/// O1's premise (README, section 5): a turn card drawn uniformly gives labels whose mean
/// over the cards is each combo's exact value at the end of the flop. Every turn card of a
/// small state solved, each example's estimate ([`flop_estimate`]) averaged over the cards
/// a combo doesn't hold, against the sum over the cards (`average_over_next_card`, the one
/// T at the flop's leaves uses). A combo is labelled after exactly the cards it doesn't
/// hold, and the job's draw of the card is even over the 49.
#[test]
fn the_mean_of_sampled_card_labels_is_the_exact_average_over_turn_cards() {
    let bp = blueprint();
    let p = small_state();
    let strategy = std::env::current_exe().unwrap();
    let config = small_job(&strategy);
    // The identity holds at any precision: a few iterations do.
    let settings = config.label_settings(0.01, 60).unwrap();
    let menus = bp.game().config().menus.clone();
    let prune = 0.001;
    let dead = card_mask(&p.flop);
    let cards: Vec<Card> = (0..52).filter(|&c| dead & (1 << c) == 0).collect();
    assert_eq!(cards.len(), 49);
    let examples: Vec<Example> = cards
        .par_iter()
        .map(|&c| solve_example_on(&menus, &settings, &p, prune, c, true).unwrap())
        .collect();
    let ranges = pruned_ranges(&p, prune);
    assert!(ranges.iter().all(|r| r.iter().filter(|&&x| x > 0.0).count() == 16));
    let per_card: Vec<[Vec<f64>; 2]> = examples
        .iter()
        .map(|e| e.values.clone().map(|v| v.into_iter().map(|x| x as f64).collect()))
        .collect();
    let exact = average_over_next_card(3, [&ranges[0], &ranges[1]], &cards, &per_card);
    let estimates: Vec<[Vec<f64>; 2]> = examples.iter().map(|e| flop_estimate(&p, prune, e)).collect();
    for q in 0..2 {
        for h in 0..NUM_COMBOS {
            let labelled: Vec<usize> = (0..49).filter(|&k| examples[k].has(q, h)).collect();
            let best: Vec<usize> = (0..49).filter(|&k| examples[k].has_best(q, h)).collect();
            let held: Vec<usize> = (0..49).filter(|&k| blocked(h, 1u64 << cards[k])).collect();
            if ranges[q][h] == 0.0 {
                // Left out of every solve: a best response's label after every card it
                // doesn't hold (none on the flop's combos).
                assert!(labelled.is_empty());
                if blocked(h, dead) {
                    assert!(best.is_empty());
                } else {
                    assert_eq!(best.len(), 47);
                    assert!(held.iter().all(|k| !best.contains(k)));
                }
                continue;
            }
            assert!(best.is_empty());
            assert_eq!(labelled.len(), 47);
            assert!(held.iter().all(|k| !labelled.contains(k)));
            let mean = labelled.iter().map(|&k| estimates[k][q][h]).sum::<f64>() / 47.0;
            assert!(
                (mean - exact[q][h]).abs() < 1e-9 * (1.0 + exact[q][h].abs()),
                "player {q} combo {h}: {mean} against {}",
                exact[q][h]
            );
        }
    }
    // The card the job draws: never on the flop, even over the 49.
    let mut count = vec![0u32; 52];
    for i in 0..9_800u32 {
        let c = turn_card(&Pbs { index: i, ..p.clone() });
        count[c as usize] += 1;
    }
    for c in 0..52usize {
        if dead & (1 << c) != 0 {
            assert_eq!(count[c], 0);
        } else {
            // 200 expected in each: within 5 standard deviations (about 14 each).
            assert!((count[c] as f64 - 200.0).abs() < 70.0, "card {c}: {}", count[c]);
        }
    }
}

/// The random states' ranges: DeepStack's halves add up to 1, combos next to each other in
/// the strength order share their half's weight, and the order puts a set above an
/// overpair above nothing.
#[test]
fn random_ranges_follow_a_strength_order() {
    let flop: [Card; 3] = [0, 21, 46]; // 2c 7d Kh
    let order = strength_order(&flop);
    assert_eq!(order.len(), 1_176);
    let place = |a: Card, b: Card| order.iter().position(|&c| c == combo_index(a, b)).unwrap();
    let set = place(44, 45); // Kc Kd
    let overpair = place(48, 49); // Ac Ad
    let nothing = place(5, 13); // 3d 5d
    assert!(set > overpair && overpair > nothing, "{set} {overpair} {nothing}");
    assert!(set >= 1_170, "{set}");
    let mut stronger = 0.0;
    for seed in 0..200 {
        let r = recursive_range(&order, seed);
        assert!((r.iter().sum::<f64>() - 1.0).abs() < 1e-12);
        assert!(r.iter().enumerate().all(|(c, &x)| x >= 0.0 && (x == 0.0 || !blocked(c, card_mask(&flop)))));
        stronger += order[order.len() / 2..].iter().map(|&c| r[c]).sum::<f64>();
    }
    // Each half gets half on average: the split point is uniform.
    let share = stronger / 200.0;
    assert!((share - 0.5).abs() < 0.1, "{share}");
}

/// The Stage 1 data job pre-registered in `docs/research/runs/phase9/phase9.json` (its
/// `data` key) is a config the job takes as it is, with S's settings (Phase 7's agent, both
/// players choosing on 16-lane tables) and section 10's seeds. The rest of the file is
/// checked against the plan by `tools/valuenet/tests/test_plan.py`.
#[test]
fn the_registered_data_job_reads() {
    let plan: serde_json::Value = serde_json::from_str(include_str!(
        "../../../../docs/research/runs/phase9/phase9.json"
    ))
    .unwrap();
    let text = serde_json::to_string(&plan["data"]).unwrap();
    let c = DataConfig::from_json(&text).unwrap();
    let s = c.agent.settings().unwrap();
    let d = search::Settings::default();
    assert_eq!(s.leaf_choice, search::solve::LeafChoice::Both);
    assert_eq!(c.leaf.lanes, 16);
    assert_eq!(
        (s.flop_iterations, s.turn_iterations, s.river_iterations, s.prune),
        (d.flop_iterations, d.turn_iterations, d.river_iterations, d.prune)
    );
    assert_eq!(s.leaf_source, search::LeafSource::Tables);
    let harvest: Vec<_> = c.harvest.iter().map(|h| (h.set, h.seed, h.deals)).collect();
    use search::valuedata::Set::{Test, Train};
    assert_eq!(
        harvest,
        [(Train, 5211, 2000), (Train, 5212, 2000), (Train, 5213, 1000), (Test, 5214, 1000)]
    );
    let random: Vec<_> = c.random.iter().map(|r| (r.set, r.seed, r.count, r.solve)).collect();
    assert_eq!(
        random,
        [(Train, 5201, 20_000, true), (Test, 5202, 1000, true), (Train, 5261, 900_000, false)]
    );
    assert_eq!((c.select.train, c.select.test), (20_000, 1000));
    assert_eq!((c.solve.target, c.solve.iterations, c.solve.prune), (0.005, 1000, 0.001));
    // The best-response labels, on as registered (README, section 2, amendment of 30 Nov 2026).
    assert!(c.solve.best_response);
    assert!(plan["data"]["solve"]["best_response"] == true);
    assert_eq!(plan["networks"]["training"]["best_response_weight"], 1.0);
    let noise = c.noise.unwrap();
    assert_eq!((noise.count, noise.target), (100, 0.001));
}
