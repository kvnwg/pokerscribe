//! Part 9 (E3, streamed export) of `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the
//! contract. Gated until part 9 lands; part 9 removes the gate and every test here passes.
//!
//! - The streamed file is the in-memory export's, byte for byte (header, probabilities and
//!   checksum), with the same counters, on one thread and on four; for an unshared game and
//!   for a shared one (the shared case needs part 3's dense layout), and with the cloud
//!   trainer's settings.
//! - Its change from an earlier file equals `change_from` with the in-memory weights, within
//!   1e-12 relative.
//! - An index solver is refused.

#![cfg(feature = "bp2-contracts")]

mod common;

use std::path::Path;

use abstract_game::TableGame;
use blueprint::{export_streamed, Layout, OpenFile, StrategyFile};
use cfr::Mccfr;
use common::bp2::{coarse, trained, trained_with, Settings};
use common::{table, Category};

fn shared(players: usize) -> TableGame<Category> {
    let g = table(players, 10);
    let map = coarse(g.tree());
    g.with_group_map(map).unwrap()
}

fn check(name: &str, solver: &Mccfr<TableGame<Category>>, before: &StrategyFile, dir: &Path) {
    let export = StrategyFile::from_table_solver(solver, None, None, 7.0);
    let want = export.file.to_bytes();
    let change = export
        .file
        .change_from(before, &Layout::of_table(solver.game()), &export.weights);
    let opened: OpenFile = before.clone().into();
    for threads in [1, 4] {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(threads)
            .build()
            .unwrap();
        let path = dir.join(format!("{name}-{threads}.bps"));
        let got = pool
            .install(|| export_streamed(solver, None, None, None, 7.0, &path, Some(&opened)))
            .unwrap();
        assert_eq!(
            std::fs::read(&path).unwrap(),
            want,
            "{name}, {threads} threads: the bytes"
        );
        assert_eq!(got.bytes, want.len() as u64);
        assert_eq!(got.header, export.file.header, "{name}");
        assert_eq!(got.from_regrets, export.from_regrets, "{name}");
        let c = got.change.unwrap();
        assert!(
            (c - change).abs() <= 1e-12 * change.abs().max(1e-300),
            "{name}: {c} {change}"
        );
    }
}

#[test]
fn the_streamed_file_is_the_in_memory_file_byte_for_byte() {
    let dir = std::env::temp_dir().join(format!("bp2-p9-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    for players in [2, 3, 6] {
        let early = trained(table(players, 10), true, 300, 2);
        let before = StrategyFile::from_table_solver(&early, None, None, 0.0).file;
        check(
            &format!("plain {players}"),
            &trained(table(players, 10), true, 1_500, 2),
            &before,
            &dir,
        );
        let early = trained(shared(players), true, 300, 2);
        let before = StrategyFile::from_table_solver(&early, None, None, 0.0).file;
        check(
            &format!("shared {players}"),
            &trained(shared(players), true, 1_500, 2),
            &before,
            &dir,
        );
    }
    // The cloud trainer's settings (integer regrets, so more sets fall back to regret
    // matching; pruning): the shared game at three seats.
    let early = trained_with(shared(3), true, 300, 2, Settings::Cloud);
    let before = StrategyFile::from_table_solver(&early, None, None, 0.0).file;
    check(
        "shared 3, cloud settings",
        &trained_with(shared(3), true, 1_500, 2, Settings::Cloud),
        &before,
        &dir,
    );
    let index = trained(table(3, 10), false, 300, 2);
    assert!(export_streamed(&index, None, None, None, 0.0, &dir.join("index.bps"), None).is_err());
    let _ = std::fs::remove_dir_all(&dir);
}
