//! Design B's shared plumbing (part 0 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`):
//! what every part codes against, tested before any part lands. An unshared game is today's;
//! a game with a group map keys its information sets by group, so a permuted identity (every
//! decision point its own group, numbered backwards) trains as the unshared game does, number
//! for number; a shared game's file records its groups and its layout has a block per group;
//! a table spec reads and writes the share rule, and leaves it out when unset.

mod common;

use abstract_game::{GroupMap, ShareError, ShareSpec, TableGame};
use blueprint::{FileGame, GroupsInfo, Layout, ShareRule, StrategyFile, TableBlueprint, TableSpec};
use common::bp2::{coarse, numbers, reversed, same_numbers_reversed, trained};
use common::{table, Category};

#[test]
fn an_unshared_game_has_a_group_per_decision_point() {
    let g = table(3, 10);
    let n = g.tree().len();
    assert!(g.group_map().is_none());
    assert_eq!(g.groups(), n);
    assert!((0..n as u32).all(|id| g.group_of(id) == id));
    assert_eq!(g.stored_size(), g.size().tree);
    let layout = Layout::of_table(&g);
    assert!(!layout.is_shared());
    assert_eq!(layout.len(), n);
    assert_eq!(layout.nodes(), n);
    assert!((0..n as u32)
        .all(|id| layout.block_of(id) == id && layout.node_start(id, 0) == layout.start(id, 0)));
    assert_eq!(g.game_info().groups, None);
    // The identity as a map is the same game.
    let identity = table(3, 10)
        .with_group_map(GroupMap::identity(g.tree()))
        .unwrap();
    assert_eq!(identity.groups(), n);
    assert!(GroupMap::identity(g.tree()).is_identity());
}

#[test]
fn a_permuted_identity_trains_as_the_unshared_game_does() {
    for players in [2, 3, 6] {
        let plain = trained(table(players, 10), false, 1_000, 9);
        let g = table(players, 10);
        let map = reversed(g.tree());
        let perm = trained(g.with_group_map(map).unwrap(), false, 1_000, 9);
        assert_eq!(plain.stats(), perm.stats(), "{players} seats");
        let nodes = plain.game().tree().len() as u64;
        same_numbers_reversed(nodes, &numbers(&plain), &numbers(&perm));
    }
}

#[test]
fn a_shared_game_keys_by_group_and_its_file_records_the_groups() {
    let g = table(3, 10);
    let map = coarse(g.tree());
    let fingerprint = map.fingerprint();
    let groups = map.len();
    assert!(groups < g.tree().len());
    let shared = g.with_group_map(map).unwrap();
    assert_eq!(shared.groups(), groups);
    assert!(shared.info_sets() < table(3, 10).info_sets());
    let solver = trained(shared, false, 1_000, 3);
    let game = solver.game();
    // Every key is a stored information set of a group.
    for (key, _) in numbers(&solver) {
        assert!((key % groups as u64) < groups as u64);
    }
    let layout = Layout::of_table(game);
    assert!(layout.is_shared());
    assert_eq!(layout.len(), groups);
    assert_eq!(layout.nodes(), game.tree().len());
    for id in 0..game.tree().len() as u32 {
        let gid = game.group_of(id);
        assert_eq!(layout.block_of(id), gid);
        assert_eq!(layout.node_start(id, 0), layout.start(gid, 0));
        assert_eq!(layout.node_actions(id), game.tree().node(id).num_actions());
    }
    assert_eq!(layout.info_sets() as u128, game.info_sets());
    let export = StrategyFile::from_table_solver(&solver, None, None, 0.0);
    assert_eq!(
        export.file.header.game.groups,
        Some(GroupsInfo {
            count: groups as u64,
            share: None,
            fingerprint,
        })
    );
    assert!(export.file.check_game(game).is_ok());
    // Not the unshared game's file, nor the other way round.
    assert!(export.file.check_game(&table(3, 10)).is_err());
    // Play reads node ids until part 5 moves it to `Layout::node_*`: a shared file is refused
    // there rather than misread (part 5 replaces this check with its equivalence test).
    let again = table(3, 10)
        .with_group_map(coarse(table(3, 10).tree()))
        .unwrap();
    assert!(TableBlueprint::new(again, export.file).is_err());
}

#[test]
fn building_by_band_waits_for_part_2() {
    let g = table(3, 10);
    assert_eq!(
        g.shared(&ShareSpec::spr13()).err(),
        Some(ShareError::NotBuilt)
    );
    let wrong = GroupMap::identity(table(2, 10).tree());
    assert!(table(3, 10).with_group_map(wrong).is_err());
    let _ = Category;
}

#[test]
fn a_spec_reads_and_writes_its_share_rule() {
    for (text, rule) in [
        ("spr13", ShareRule::Spr13),
        ("spr6", ShareRule::Spr6),
        ("bands:2+4+8", ShareRule::Bands(vec![2, 4, 8])),
    ] {
        assert_eq!(ShareRule::parse(text), Ok(rule.clone()), "{text}");
        assert_eq!(rule.to_string(), text);
        assert_eq!(ShareRule::of(&rule.spec()), rule);
    }
    assert_eq!(ShareRule::Spr13.spec(), ShareSpec::spr13());
    assert_eq!(ShareRule::Spr13.spec().bands(), 13);
    for bad in [
        "",
        "spr",
        "bands:",
        "bands:0+2",
        "bands:4+2",
        "bands:2+2",
        "bands:x",
    ] {
        assert!(ShareRule::parse(bad).is_err(), "{bad}");
    }
    let json = r#"{
  "players": 6,
  "stack_bb": 100,
  "menu": "six-lean",
  "abstraction": "/tables/k10",
  "training": {"seed": 1, "threads": 1}
}"#;
    let plain = TableSpec::from_json(json).unwrap();
    assert_eq!(plain.share, None);
    assert!(!plain.to_json().contains("share"));
    let shared = TableSpec {
        share: Some(ShareRule::Spr13),
        ..plain.clone()
    };
    let text = shared.to_json();
    assert!(text.contains(r#""share": "spr13""#), "{text}");
    assert_eq!(TableSpec::from_json(&text).unwrap(), shared);
    assert_eq!(shared.share_spec(), Some(ShareSpec::spr13()));
    assert!(TableSpec::from_json(&text.replace("spr13", "spr99")).is_err());
}

#[test]
fn a_menu_by_text_waits_for_part_1() {
    assert!(blueprint::table_menus("spec:pre_hu=2.5x,a").is_err());
    assert!(blueprint::table_menus("six-lean").is_ok());
    let _: Option<TableGame<Category>> = None;
}
