//! Part 4 (strategy file save and load by group) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract. Gated until part 4 lands;
//! part 4 removes the gate and every test here passes unchanged.
//!
//! - Unshared files stay format 1, byte for byte (`tests/bp2_golden.rs`), with no `groups`
//!   in the header.
//! - A shared game's file is format 2 with its groups, saves and loads to the same file, and
//!   opens only against a game with the same groups.
//! - A permuted identity's file holds the unshared file's probabilities and weights, read
//!   through `Layout::node_start`.
//! - BR6 against a shared file trains the responding seat on exact decision points (its own
//!   key is `bucket x decision points + node`, perfect recall) while the fixed seats read the
//!   shared file: against a permuted identity the response file and the response value are
//!   the unshared ones, byte for byte.

#![cfg(feature = "bp2-contracts")]

mod common;

use std::sync::Arc;

use abstract_game::TableGame;
use blueprint::{
    response_value, Layout, ResponseGame, StrategyFile, FORMAT_VERSION, FORMAT_VERSION_SHARED,
};
use cfr::{Game, Mccfr, MccfrConfig, Sampling, Solver};
use common::bp2::{coarse, reversed, trained};
use common::{table, Category};

fn perm(players: usize) -> TableGame<Category> {
    let g = table(players, 8);
    let map = reversed(g.tree());
    g.with_group_map(map).unwrap()
}

fn export(solver: &Mccfr<TableGame<Category>>) -> StrategyFile {
    StrategyFile::from_table_solver(solver, None, None, 0.0).file
}

#[test]
fn unshared_files_stay_format_1_and_shared_ones_are_format_2() {
    let plain = export(&trained(table(3, 8), false, 500, 3));
    assert_eq!(plain.header.format, FORMAT_VERSION);
    assert_eq!(plain.header.game.groups, None);
    assert!(!serde_json::to_string(&plain.header)
        .unwrap()
        .contains("groups"));

    let g = table(3, 8);
    let map = coarse(g.tree());
    let fingerprint = map.fingerprint();
    let shared = export(&trained(g.with_group_map(map).unwrap(), false, 500, 3));
    assert_eq!(shared.header.format, FORMAT_VERSION_SHARED);
    assert_eq!(
        shared.header.game.groups.as_ref().unwrap().fingerprint,
        fingerprint
    );
    let dir = std::env::temp_dir().join(format!("bp2-p4-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let path = dir.join("shared.bps");
    shared.save(&path).unwrap();
    let loaded = StrategyFile::load(&path).unwrap();
    assert_eq!(loaded.to_bytes(), shared.to_bytes());
    let again = table(3, 8);
    let same = again.with_group_map(coarse(table(3, 8).tree())).unwrap();
    let layout = loaded.check_game(&same).unwrap();
    assert!(layout.is_shared());
    assert!(
        loaded.check_game(&table(3, 8)).is_err(),
        "not the unshared game"
    );
    assert!(loaded.check_game(&perm(3)).is_err(), "not other groups");
    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn a_permuted_identity_s_file_holds_the_unshared_strategy() {
    for players in [2, 3, 6] {
        let a = StrategyFile::from_table_solver(
            &trained(table(players, 8), false, 800, 5),
            None,
            None,
            0.0,
        );
        let b = StrategyFile::from_table_solver(
            &trained(perm(players), false, 800, 5),
            None,
            None,
            0.0,
        );
        let (la, lb) = (
            Layout::of_table(&table(players, 8)),
            Layout::of_table(&perm(players)),
        );
        assert_eq!(la.slots(), lb.slots());
        let (fa, fb) = (la.first_info_sets(), lb.first_info_sets());
        for node in 0..la.nodes() as u32 {
            let n = la.node_actions(node);
            assert_eq!(lb.node_actions(node), n);
            for bucket in 0..la.node_buckets(node) {
                let (sa, sb) = (la.node_start(node, bucket), lb.node_start(node, bucket));
                assert_eq!(
                    a.file.probs[sa..sa + n],
                    b.file.probs[sb..sb + n],
                    "{players} seats: node {node} bucket {bucket}"
                );
                let wa = a.weights[(fa[node as usize] + bucket) as usize];
                let wb = b.weights[(fb[lb.block_of(node) as usize] + bucket) as usize];
                assert_eq!(wa.to_bits(), wb.to_bits(), "{players} seats: node {node}");
            }
        }
        assert_eq!(a.file.header.visited, b.file.header.visited);
        assert_eq!(a.from_regrets, b.from_regrets);
    }
}

#[test]
fn br6_against_a_permuted_identity_is_br6_against_the_unshared_file() {
    let plain_file = export(&trained(table(3, 8), false, 500, 3));
    let perm_file = export(&trained(perm(3), false, 500, 3));
    let br = |game: Arc<TableGame<Category>>, file: &StrategyFile| {
        let response = ResponseGame::new(game, file).unwrap();
        let mut solver = Mccfr::new(response, MccfrConfig::new(Sampling::External, 1));
        solver.run(3_000);
        StrategyFile::from_file_game(&solver, None, None, None, 0.0).file
    };
    let br_plain = br(Arc::new(table(3, 8)), &plain_file);
    let br_perm = br(Arc::new(perm(3)), &perm_file);
    assert_eq!(br_perm.header.game.groups, None, "the response is exact");
    assert_eq!(br_plain.to_bytes(), br_perm.to_bytes());
    let v_plain = response_value(&table(3, 8), &br_plain, &plain_file, None, 5_000, 3).unwrap();
    let v_perm = response_value(&perm(3), &br_perm, &perm_file, None, 5_000, 3).unwrap();
    assert_eq!(v_plain, v_perm);
    // The responder's own key is the exact one.
    let response = ResponseGame::new(Arc::new(perm(3)), &perm_file).unwrap();
    let mut rng = cfr::Rng::new(4);
    let mut scratch = Vec::new();
    let plain = table(3, 8);
    let mut met = 0;
    for _ in 0..200 {
        let mut s = response.root();
        loop {
            match response.node(&s) {
                cfr::Node::Terminal => break,
                cfr::Node::Chance => {
                    let a = response.sample_chance(&s, &mut rng, &mut scratch);
                    response.apply(&mut s, a);
                }
                cfr::Node::Player(_) => {
                    assert_eq!(
                        response.info_key(&s),
                        plain.info_key(&s.table),
                        "exact keys"
                    );
                    met += 1;
                    let mut legal = Vec::new();
                    response.legal_actions(&s, &mut legal);
                    response.apply(&mut s, legal[rng.below(legal.len())]);
                }
            }
        }
    }
    assert!(met > 100, "{met}");
}
