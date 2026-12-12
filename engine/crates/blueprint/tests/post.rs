//! Post-processing a table strategy file for play (Phase 8's check A5, `blueprint::post`):
//! every reached information set thresholded or purified on its own, unreached ones left
//! uniform, the same bytes on any number of threads, the header saying what was done, and
//! files as trained written exactly as before.

mod common;

use blueprint::{decode, Layout, PostProcess, StrategyFile, TableSpec, Training};
use common::table_trained;

fn trained_file() -> (StrategyFile, Layout) {
    let iterations = if cfg!(debug_assertions) { 500 } else { 5_000 };
    let solver = table_trained(3, 8, iterations);
    let spec = TableSpec {
        players: 3,
        stack_bb: 8,
        menu: "test".into(),
        abstraction: "/nowhere".into(),
        training: Training::default(),
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    };
    let file = StrategyFile::from_table_solver(&solver, Some(spec), None, 1.0).file;
    let layout = file.check_game(solver.game()).unwrap();
    (file, layout)
}

/// Every information set of `file` as probabilities, with whether it was reached.
fn sets(file: &StrategyFile, layout: &Layout) -> Vec<(Vec<f64>, bool)> {
    let mut out = Vec::new();
    for node in 0..layout.len() as u32 {
        let n = layout.block_actions(node);
        for bucket in 0..layout.block_buckets(node) {
            let s = layout.block_start(node, bucket);
            let stored = &file.probs[s..s + n];
            let mut p = vec![0.0; n];
            decode(stored, &mut p);
            out.push((p, stored.iter().any(|&q| q > 0)));
        }
    }
    out
}

#[test]
fn thresholding_drops_every_rare_action_and_nothing_else() {
    let (file, layout) = trained_file();
    let before = sets(&file, &layout);
    let mut after_file = file.clone();
    let at = 0.10;
    let (all, streets) = after_file
        .post_process(&layout, PostProcess::Threshold { at })
        .unwrap();
    let after = sets(&after_file, &layout);
    let (mut visited, mut changed) = (0, 0);
    for ((b, reached), (a, _)) in before.iter().zip(&after) {
        if !reached {
            assert_eq!(a, b, "an unreached set stays uniform");
            continue;
        }
        visited += 1;
        // Kept: the actions at or over the threshold (on the stored numbers, as the rule
        // reads them), and the most likely one.
        let top = b.iter().cloned().fold(0.0, f64::max);
        let keep: Vec<bool> = b.iter().map(|&p| p >= at || p == top).collect();
        let kept: f64 = b
            .iter()
            .zip(&keep)
            .filter(|(_, &k)| k)
            .map(|(p, _)| p)
            .sum();
        if (a.iter().zip(b).map(|(x, y)| (x - y).abs()).sum::<f64>()) > 1e-12 {
            changed += 1;
        }
        for ((&pa, &pb), &k) in a.iter().zip(b).zip(&keep) {
            if k {
                assert!((pa - pb / kept).abs() < 1e-3, "{b:?} -> {a:?}");
            } else {
                assert_eq!(pa, 0.0, "{b:?} -> {a:?}");
            }
        }
    }
    assert_eq!(all.visited, visited);
    assert_eq!(all.changed, changed);
    assert!(changed > 0, "a trained strategy has rare actions somewhere");
    assert_eq!(streets.iter().map(|s| s.visited).sum::<u64>(), visited);
    assert_eq!(after_file.header.post, Some(PostProcess::Threshold { at }));
    // Done once: a second post-processing is refused.
    assert!(after_file
        .post_process(&layout, PostProcess::Purify)
        .is_err());
}

#[test]
fn purification_plays_the_most_likely_action() {
    let (file, layout) = trained_file();
    let before = sets(&file, &layout);
    let mut pure = file.clone();
    let (all, _) = pure.post_process(&layout, PostProcess::Purify).unwrap();
    let after = sets(&pure, &layout);
    for ((b, reached), (a, _)) in before.iter().zip(&after) {
        if !reached {
            assert_eq!(a, b);
            continue;
        }
        let top = b.iter().cloned().fold(0.0, f64::max);
        let ties = b.iter().filter(|&&p| (p - top).abs() < 1e-12).count();
        for (&pa, &pb) in a.iter().zip(b) {
            if (pb - top).abs() < 1e-12 {
                assert!((pa - 1.0 / ties as f64).abs() < 1e-4, "{b:?} -> {a:?}");
            } else {
                assert_eq!(pa, 0.0, "{b:?} -> {a:?}");
            }
        }
    }
    assert!(all.changed > 0 && all.mean_moved() > 0.0);
    assert_eq!(pure.header.post, Some(PostProcess::Purify));
}

#[test]
fn the_same_bytes_on_any_number_of_threads_and_a_playable_file() {
    let (file, layout) = trained_file();
    let mut bytes = Vec::new();
    let mut figures = Vec::new();
    for threads in [1, 3] {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(threads)
            .build()
            .unwrap();
        let mut f = file.clone();
        let stats = pool
            .install(|| f.post_process(&layout, PostProcess::Threshold { at: 0.15 }))
            .unwrap();
        bytes.push(f.to_bytes());
        figures.push(stats);
    }
    assert_eq!(bytes[0], bytes[1]);
    assert_eq!(figures[0], figures[1]);
    // Read back whole, it is a file of the same game, with what was done in its header.
    let back = StrategyFile::from_bytes(&bytes[0]).unwrap();
    assert!(back.check_game(&common::table(3, 8)).is_ok());
    assert_eq!(back.header.post, Some(PostProcess::Threshold { at: 0.15 }));
    assert_eq!(back.header.iterations, file.header.iterations);
    assert_eq!(back.header.visited, file.header.visited);
}

#[test]
fn files_as_trained_have_no_post_field() {
    let (file, _) = trained_file();
    let header = serde_json::to_value(&file.header).unwrap();
    assert!(header.get("post").is_none(), "{header}");
    assert_eq!(file.header.post, None);
    // A header written before this field reads back with none.
    let back = StrategyFile::from_bytes(&file.to_bytes()).unwrap();
    assert_eq!(back.header.post, None);
}
