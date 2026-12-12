//! Part 3 (dense training layout indexed by group) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract. Gated until part 3 lands;
//! part 3 removes the gate and every test here passes unchanged.
//!
//! - The dense layout of a shared game has a group per storage group (its sets, actions and
//!   seat), so a dense key is the game's information set key.
//! - A permuted identity trains dense as the unshared game does, number for number, on two,
//!   three and six seats, with the small blind's limp and with every seat's, with the
//!   defaults and with the cloud trainer's settings (integer regrets, the floor, linear
//!   weighting, pruning: ROADMAP 13 (1)(a); review finding 6 of #242).
//! - A shared game trains dense as it trains on the index, every regret and strategy sum bit
//!   for bit, and exports the same file byte for byte (ROADMAP 13 (a)), on the same games and
//!   settings.
//! - A shared dense run stopped and resumed twice is the run in one session, checkpoint and
//!   file byte for byte (ROADMAP 13 (d)); a checkpoint is refused by another layout.
//! - Unshared runs are unchanged: `tests/bp2_golden.rs` and `tests/dense.rs` stay green.

#![cfg(feature = "bp2-contracts")]

mod common;

use abstract_game::TableGame;
use blueprint::{FileGame, StrategyFile};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use common::bp2::{
    coarse, numbers, reversed, same_numbers_reversed, table_limps, trained_with, Settings, SETTINGS,
};
use common::{table, Category};

fn shared(players: usize) -> TableGame<Category> {
    let g = table(players, 10);
    let map = coarse(g.tree());
    g.with_group_map(map).unwrap()
}

#[test]
fn the_dense_layout_of_a_shared_game_has_a_group_per_storage_group() {
    let g = shared(3);
    let layout = g.dense_layout().unwrap();
    assert_eq!(layout.groups(), g.groups());
    let buckets = g.buckets();
    for id in 0..g.groups() as u32 {
        let shape = g.group_shape(id);
        let group = layout.group(id as usize);
        assert_eq!(group.sets, buckets[shape.street.index()], "group {id}");
        assert_eq!(group.actions, shape.actions as usize, "group {id}");
        assert_eq!(group.player, shape.player as usize, "group {id}");
        assert!(group.average);
    }
    assert_eq!(layout.info_sets() as u128, g.info_sets());
}

/// The unshared games an equivalence test runs on: two, three and six seats with the small
/// blind's limp, three and six with every seat's (ROADMAP 13 (1)(a)).
fn games() -> Vec<(String, Box<dyn Fn() -> TableGame<Category>>)> {
    let mut out: Vec<(String, Box<dyn Fn() -> TableGame<Category>>)> = Vec::new();
    for players in [2, 3, 6] {
        out.push((
            format!("{players} seats"),
            Box::new(move || table(players, 10)),
        ));
    }
    for players in [3, 6] {
        out.push((
            format!("{players} seats, every seat limps"),
            Box::new(move || table_limps(players, 10)),
        ));
    }
    out
}

#[test]
fn a_permuted_identity_trains_dense_as_the_unshared_game_does() {
    // With the defaults and the cloud trainer's settings (review finding 6 of #242).
    for (what, game) in games() {
        for settings in SETTINGS {
            let plain = trained_with(game(), true, 1_500, 9, settings);
            let g = game();
            let map = reversed(g.tree());
            let perm = trained_with(g.with_group_map(map).unwrap(), true, 1_500, 9, settings);
            assert_eq!(plain.stats(), perm.stats(), "{what}, {settings:?}");
            if settings == Settings::Cloud {
                assert!(plain.stats().pruned_actions > 0, "{what}: pruning ran");
            }
            let nodes = plain.game().tree().len() as u64;
            same_numbers_reversed(nodes, &numbers(&plain), &numbers(&perm));
        }
    }
}

#[test]
fn a_shared_game_trains_dense_as_on_the_index() {
    // Coarse sharing, where members of a group meet different lines and so differ in what
    // pruning skips: with the defaults and the cloud trainer's settings.
    for (what, game) in games() {
        for settings in SETTINGS {
            let what = format!("{what}, {settings:?}");
            let shared = || {
                let g = game();
                let map = coarse(g.tree());
                g.with_group_map(map).unwrap()
            };
            let index = trained_with(shared(), false, 1_500, 4, settings);
            let dense = trained_with(shared(), true, 1_500, 4, settings);
            assert_eq!(index.stats(), dense.stats(), "{what}");
            if settings == Settings::Cloud {
                assert!(index.stats().pruned_actions > 0, "{what}: pruning ran");
            }
            let (a, b) = (numbers(&index), numbers(&dense));
            let zero = |x: &[u64]| x.iter().all(|&v| f64::from_bits(v) == 0.0);
            for (key, (r, s)) in &a {
                match b.get(key) {
                    Some(v) => assert_eq!(v, &(r.clone(), s.clone()), "{what}: {key}"),
                    None => assert!(zero(r) && zero(s), "{what}: {key}"),
                }
            }
            assert!(b.keys().all(|k| a.contains_key(k)), "{what}: no other sets");
            let x = StrategyFile::from_table_solver(&index, None, None, 0.0);
            let y = StrategyFile::from_table_solver(&dense, None, None, 0.0);
            assert_eq!(x.file.to_bytes(), y.file.to_bytes(), "{what}: the file");
        }
    }
}

#[test]
fn a_shared_dense_run_stopped_and_resumed_is_the_run_in_one_session() {
    let dir = std::env::temp_dir().join(format!("bp2-p3-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let cfg = MccfrConfig::new(Sampling::External, 13)
        .compact(100.0)
        .regret_floor(-3.1e6)
        .linear(250, 4_000)
        .pruning(1_500, -2.0, 0.95);
    let n = 3_000;
    let layout = shared(3).dense_layout().unwrap();
    let mut whole = Mccfr::dense(shared(3), cfg, layout.clone());
    whole.run(n);
    let path = dir.join("shared.ckpt");
    let mut first = Mccfr::dense(shared(3), cfg, layout.clone());
    first.run(n / 3);
    first.save(&path).unwrap();
    drop(first);
    let mut second = Mccfr::resume_dense(shared(3), layout.clone(), &path).unwrap();
    second.run(n / 3 + 1);
    second.save(&path).unwrap();
    drop(second);
    let mut third = Mccfr::resume_dense(shared(3), layout.clone(), &path).unwrap();
    third.run(n - third.iterations());
    assert_eq!(third.stats(), whole.stats());
    assert_eq!(numbers(&third), numbers(&whole));
    let (a, b) = (dir.join("a.ckpt"), dir.join("b.ckpt"));
    third.save(&a).unwrap();
    whole.save(&b).unwrap();
    assert_eq!(std::fs::read(&a).unwrap(), std::fs::read(&b).unwrap());
    // The unshared game's layout refuses the shared checkpoint.
    let plain = table(3, 10).dense_layout().unwrap();
    assert!(Mccfr::resume_dense(table(3, 10), plain, &a).is_err());
    let _ = std::fs::remove_dir_all(&dir);
}
