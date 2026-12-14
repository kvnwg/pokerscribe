//! Part 4 (strategy file save and load by group) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract, written by part 0 and
//! ungated by part 4 with every test passing unchanged; part 4's own tests follow it.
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

/// Part 4's own tests: every reader refuses a file whose format and groups disagree, a mapped
/// shared file reads as a loaded one, post-processing works by block (a permuted identity is
/// the unshared file, a shared group is rounded once), the change between two files of a
/// permuted identity is the unshared one, and BR6 against a shared file trains an exact
/// responder while the fixed seats play their group's numbers.
mod part4 {
    use super::*;

    use std::collections::{HashMap, HashSet};
    use std::path::Path;

    use abstraction::xxh64::Xxh64;
    use blueprint::file::MAGIC;
    use blueprint::{decode, GameInfo, Header, Load, PostProcess, ShareRule, TableSpec};
    use cfr::Node;

    fn shared3() -> TableGame<Category> {
        let g = table(3, 8);
        let map = coarse(g.tree());
        g.with_group_map(map).unwrap()
    }

    fn temp_dir(name: &str) -> std::path::PathBuf {
        let dir = std::env::temp_dir().join(format!("bp2-p4-{name}-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        dir
    }

    /// `bytes` (a whole strategy file) with the format number after the magic set to
    /// `version` and the checksum made right again: a file another writer could have made.
    fn with_version(bytes: &[u8], version: u32) -> Vec<u8> {
        assert_eq!(&bytes[..8], MAGIC);
        let mut b = bytes.to_vec();
        b[8..12].copy_from_slice(&version.to_le_bytes());
        let n = b.len() - 8;
        let mut hash = Xxh64::new(0);
        hash.update(&b[..n]);
        let sum = hash.finish().to_le_bytes();
        b[n..].copy_from_slice(&sum);
        b
    }

    /// Every reader of a strategy file on `bytes` (written to `path`): from memory, loaded,
    /// opened read and mapped, and the header alone. Each gives the header or its error.
    fn every_reader(path: &Path, bytes: &[u8]) -> Vec<(&'static str, Result<Header, String>)> {
        std::fs::write(path, bytes).unwrap();
        let e = |e: std::io::Error| e.to_string();
        vec![
            (
                "from_bytes",
                StrategyFile::from_bytes(bytes).map(|f| f.header).map_err(e),
            ),
            (
                "load",
                StrategyFile::load(path).map(|f| f.header).map_err(e),
            ),
            (
                "open read",
                StrategyFile::open(path, Load::Read)
                    .map(|f| f.header)
                    .map_err(e),
            ),
            (
                "open map",
                StrategyFile::open(path, Load::Map)
                    .map(|f| f.header)
                    .map_err(e),
            ),
            ("read_header", StrategyFile::read_header(path).map_err(e)),
        ]
    }

    #[test]
    fn a_file_whose_format_and_groups_disagree_is_refused_by_every_reader() {
        let dir = temp_dir("readers");
        let path = dir.join("file.bps");
        let shared = export(&trained(shared3(), false, 500, 3));
        let plain = export(&trained(table(3, 8), false, 500, 3));
        assert_eq!(shared.header.format, FORMAT_VERSION_SHARED);
        assert_eq!(plain.header.format, FORMAT_VERSION);
        for f in [&shared, &plain] {
            for (reader, got) in every_reader(&path, &f.to_bytes()) {
                assert_eq!(got.as_ref().ok(), Some(&f.header), "{reader}: {got:?}");
            }
        }
        // A format 1 file that records groups (what part 0 wrote before format 2), and a
        // format 2 file without them, each written whole (prefix and header agree).
        let half = StrategyFile {
            header: Header {
                format: FORMAT_VERSION,
                ..shared.header.clone()
            },
            probs: shared.probs.clone(),
        };
        let no_groups = StrategyFile {
            header: Header {
                format: FORMAT_VERSION_SHARED,
                ..plain.header.clone()
            },
            probs: plain.probs.clone(),
        };
        let cases = [
            ("format 1 with groups", half.to_bytes()),
            ("format 2 without groups", no_groups.to_bytes()),
            (
                "a shared file whose prefix says 1",
                with_version(&shared.to_bytes(), FORMAT_VERSION),
            ),
            (
                "an unshared file whose prefix says 2",
                with_version(&plain.to_bytes(), FORMAT_VERSION_SHARED),
            ),
            ("format 3", with_version(&shared.to_bytes(), 3)),
        ];
        for (what, bytes) in cases {
            for (reader, got) in every_reader(&path, &bytes) {
                let err = got.expect_err(&format!("{what}: {reader} must refuse it"));
                assert!(err.contains("format"), "{what}: {reader}: {err}");
            }
        }
        // In memory, a header whose format is not its game's is refused against the game.
        assert!(half.check_game(&shared3()).is_err());
        assert!(no_groups.check_game(&table(3, 8)).is_err());
        // A shared file mapped reads the loaded numbers and checks against its game alone.
        let mapped_path = dir.join("mapped.bps");
        shared.save(&mapped_path).unwrap();
        let mapped = StrategyFile::open(&mapped_path, Load::Map).unwrap();
        assert!(mapped.probs.is_mapped());
        assert_eq!(mapped.probs.to_vec(), shared.probs);
        assert!(mapped.check_game(&shared3()).unwrap().is_shared());
        assert!(mapped.check_game(&table(3, 8)).is_err());
        drop(mapped);
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn post_processing_a_permuted_identity_is_post_processing_the_unshared_file() {
        for players in [2, 3, 6] {
            for how in [PostProcess::Purify, PostProcess::Threshold { at: 0.15 }] {
                let what = format!("{players} seats, {how:?}");
                let mut a = export(&trained(table(players, 8), false, 800, 5));
                let mut b = export(&trained(perm(players), false, 800, 5));
                let la = a.check_game(&table(players, 8)).unwrap();
                let lb = b.check_game(&perm(players)).unwrap();
                let (all_a, streets_a) = a.post_process(&la, how).unwrap();
                let (all_b, streets_b) = b.post_process(&lb, how).unwrap();
                // Counts exactly; the distance moved is the same sets' distances added in
                // another order (blocks are numbered backwards).
                for (x, y) in
                    std::iter::once((&all_a, &all_b)).chain(streets_a.iter().zip(&streets_b))
                {
                    assert_eq!((x.visited, x.changed), (y.visited, y.changed), "{what}");
                    assert!(
                        (x.moved - y.moved).abs() <= 1e-12 * x.moved.max(1.0),
                        "{what}"
                    );
                }
                assert!(all_a.changed > 0, "{what}: something to post-process");
                assert_eq!(a.header.post, b.header.post);
                for node in 0..la.nodes() as u32 {
                    let n = la.node_actions(node);
                    for bucket in 0..la.node_buckets(node) {
                        let (sa, sb) = (la.node_start(node, bucket), lb.node_start(node, bucket));
                        assert_eq!(
                            a.probs[sa..sa + n],
                            b.probs[sb..sb + n],
                            "{what}: node {node} bucket {bucket}"
                        );
                    }
                }
            }
        }
    }

    #[test]
    fn post_processing_a_shared_file_rounds_each_group_once() {
        let game = shared3();
        let before = export(&trained(shared3(), false, 1_000, 3));
        let mut file = before.clone();
        let layout = file.check_game(&game).unwrap();
        let how = PostProcess::Threshold { at: 0.2 };
        let (all, _) = file.post_process(&layout, how).unwrap();
        assert_eq!(all.visited, file.header.visited, "a stored set each");
        // Every stored set (a group and a bucket) is its own numbers post-processed once.
        let (mut weights, mut out) = (Vec::new(), Vec::new());
        let mut changed = 0;
        for block in 0..layout.len() as u32 {
            let n = layout.block_actions(block);
            for bucket in 0..layout.block_buckets(block) {
                let s = layout.block_start(block, bucket);
                let mut set = before.probs[s..s + n].to_vec();
                if how.apply(&mut set, &mut weights, &mut out) > 0.0 {
                    changed += 1;
                }
                assert_eq!(
                    file.probs[s..s + n],
                    set[..],
                    "group {block} bucket {bucket}"
                );
            }
        }
        assert_eq!(all.changed, changed);
        assert!(changed > 0);
        // It stays a file of the shared game: format 2, with its post-processing.
        let back = StrategyFile::from_bytes(&file.to_bytes()).unwrap();
        assert_eq!(back, file);
        assert_eq!(back.header.format, FORMAT_VERSION_SHARED);
        assert_eq!(back.header.post, Some(how));
        assert!(back.check_game(&game).unwrap().is_shared());
    }

    #[test]
    fn a_permuted_identity_s_change_is_the_unshared_one() {
        for players in [3, 6] {
            let change = |game: TableGame<Category>| {
                let layout = Layout::of_table(&game);
                let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 5));
                solver.run(400);
                let first = StrategyFile::from_table_solver(&solver, None, None, 0.0);
                solver.run(400);
                let second = StrategyFile::from_table_solver(&solver, None, None, 0.0);
                second
                    .file
                    .change_from(&first.file, &layout, &second.weights)
            };
            let (a, b) = (change(table(players, 8)), change(perm(players)));
            assert!(a > 0.0);
            // The same sets' terms, added in another order.
            assert!((a - b).abs() <= 1e-12 * a, "{players} seats: {a} and {b}");
        }
    }

    #[test]
    fn br6_against_a_shared_file_trains_an_exact_responder() {
        let file = export(&trained(shared3(), false, 800, 3));
        let game = Arc::new(shared3());
        let plain = table(3, 8);
        let layout = Layout::of_table(&*game);
        assert!(layout.is_shared());
        let response = ResponseGame::new(Arc::clone(&game), &file).unwrap();
        let groups = game.groups() as u64;
        let nodes = game.tree().len() as u64;
        // Played at random: the fixed seats draw from their group's numbers, the responder's
        // keys are exact (members of one group apart).
        let mut rng = cfr::Rng::new(9);
        let (mut scratch, mut outcomes, mut legal) = (Vec::new(), Vec::new(), Vec::new());
        let (mut fixed, mut own) = (0, 0);
        let mut met: HashMap<u32, HashSet<u32>> = HashMap::new();
        for _ in 0..300 {
            let mut s = response.root();
            loop {
                match response.node(&s) {
                    Node::Terminal => break,
                    Node::Chance => {
                        if let Some(node) = game.decision_point(&s.table) {
                            let bucket = game.info_key(&s.table) / groups;
                            let start = layout.node_start(node, bucket);
                            let stored = &file.probs[start..start + layout.node_actions(node)];
                            let mut want = vec![0.0; stored.len()];
                            decode(stored, &mut want);
                            outcomes.clear();
                            response.chance_outcomes(&s, &mut outcomes);
                            assert_eq!(outcomes.len(), want.iter().filter(|&&p| p > 0.0).count());
                            for &(a, p) in &outcomes {
                                assert_eq!(p.to_bits(), want[a as usize].to_bits(), "node {node}");
                            }
                            fixed += 1;
                        }
                        let a = response.sample_chance(&s, &mut rng, &mut scratch);
                        response.apply(&mut s, a);
                    }
                    Node::Player(_) => {
                        let node = game.decision_point(&s.table).unwrap();
                        let bucket = game.info_key(&s.table) / groups;
                        let key = response.info_key(&s);
                        assert_eq!(key, bucket * nodes + node as u64);
                        assert_eq!(key, plain.info_key(&s.table));
                        met.entry(game.group_of(node)).or_default().insert(node);
                        own += 1;
                        legal.clear();
                        response.legal_actions(&s, &mut legal);
                        response.apply(&mut s, legal[rng.below(legal.len())]);
                    }
                }
            }
        }
        assert!(fixed > 100 && own > 100, "{fixed} {own}");
        assert!(
            met.values().any(|members| members.len() > 1),
            "the responder met two members of one group, each under its own key"
        );
        // Trained, the response is a file of the exact game: format 1, no groups, a block per
        // decision point, and a spec without `share` (it opens by its spec as that game).
        let mut solver = Mccfr::new(response, MccfrConfig::new(Sampling::External, 1));
        solver.run(3_000);
        let spec = TableSpec::from_json(
            r#"{"players": 3, "stack_bb": 8, "menu": "six-lean", "abstraction": "/tables/x",
                "training": {"seed": 1, "threads": 1}, "share": "spr13"}"#,
        )
        .unwrap();
        assert_eq!(spec.share, Some(ShareRule::Spr13));
        let br = StrategyFile::from_file_game(&solver, None, Some(spec), None, 0.0).file;
        assert_eq!(br.header.format, FORMAT_VERSION);
        assert_eq!(br.header.game, GameInfo::of_table(&plain));
        assert_eq!(br.header.game, GameInfo::of_table_exact(&*game));
        assert_eq!(br.header.table.as_ref().unwrap().share, None);
        assert_eq!(br.header.slots, Layout::of_table(&plain).slots());
        assert!(br.header.info_sets > file.header.info_sets);
        assert!(br.check_game(&plain).is_ok());
        assert!(!br.check_exact_table(&*game).unwrap().is_shared());
        assert!(
            br.check_game(&*game).is_err(),
            "not a file of the shared game"
        );
        let back = StrategyFile::from_bytes(&br.to_bytes()).unwrap();
        assert_eq!(back, br);
        // Its value against the shared file; a response must be of the exact game and the
        // file of the game.
        let v = response_value(&game, &br, &file, None, 4_000, 3).unwrap();
        assert!(v.bb_per_100.is_finite() && v.std_err.is_finite(), "{v:?}");
        assert_eq!(
            v,
            response_value(&game, &br, &file, None, 4_000, 3).unwrap()
        );
        assert!(response_value(&game, &file, &file, None, 100, 1).is_err());
        assert!(response_value(&plain, &br, &file, None, 100, 1).is_err());
        // A fixed seat trains too.
        let one = ResponseGame::new(Arc::clone(&game), &file).unwrap().seat(1);
        let mut solver = Mccfr::new(one, MccfrConfig::new(Sampling::External, 2));
        solver.run(500);
        let br1 = StrategyFile::from_file_game(&solver, None, None, None, 0.0).file;
        let v1 = response_value(&game, &br1, &file, Some(1), 2_000, 4).unwrap();
        assert_eq!(v1.by_seat[1].2, 2_000);
    }
}
