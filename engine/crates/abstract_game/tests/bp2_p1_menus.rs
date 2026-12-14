//! Part 1 (E1, named menus) of `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract.
//! Gated until part 1 lands; part 1 removes the gate and every test here passes unchanged.
//!
//! The design's menus are known by name and by text, text and name agree, every named menu
//! survives its text, bad text is refused, and designs A and B have the counter's sizes
//! (`docs/research/runs/s1b/blueprint2/sizes/counts.jsonl` on PR #241: `Q_re_mwr` and
//! `Q_joint+4b`), six-lean's unchanged.

#![cfg(feature = "bp2-contracts")]

use abstract_game::menu_spec::{BP2_A, BP2_B, BP2_C};
use abstract_game::{
    count_table, parse_table_menus, table_root, write_table_menus, Limp, TableMenus,
    BP2_MENU_NAMES, TABLE_MENU_NAMES,
};

#[test]
fn the_design_s_menus_are_known_by_name_and_by_text() {
    for name in BP2_MENU_NAMES {
        assert!(TABLE_MENU_NAMES.contains(&name), "{name}");
        let m = TableMenus::by_name(name).unwrap();
        assert_eq!(m.validate(), Ok(()), "{name}");
    }
    for (name, text) in [
        ("six-bp2-a", BP2_A),
        ("six-bp2-b", BP2_B),
        ("six-bp2-c", BP2_C),
    ] {
        assert_eq!(
            parse_table_menus(text).unwrap(),
            TableMenus::by_name(name).unwrap(),
            "{name}"
        );
    }
    assert_eq!(
        TableMenus::by_name("six-bp2-b").unwrap().limp,
        Limp::SmallBlind
    );
    assert_eq!(
        TableMenus::by_name("six-bp2-c").unwrap().limp,
        Limp::Everyone
    );
}

#[test]
fn every_named_menu_survives_its_text() {
    for name in TABLE_MENU_NAMES {
        let m = TableMenus::by_name(name).unwrap();
        let text = write_table_menus(&m);
        assert_eq!(parse_table_menus(&text).unwrap(), m, "{name}: {text}");
    }
    // Keys left out are six-lean's.
    assert_eq!(
        parse_table_menus("").unwrap(),
        TableMenus::by_name("six-lean").unwrap()
    );
    let mut lean = TableMenus::by_name("six-lean").unwrap();
    lean.limp = Limp::Everyone;
    assert_eq!(parse_table_menus("limp=all").unwrap(), lean);
}

#[test]
fn bad_text_is_refused() {
    for bad in [
        "pre_hu",
        "pre_hu=",
        "pre_hu=2.5q",
        "pre_hu=2.5x,,a",
        "flop_xx=0.5",
        "limp=sometimes",
        "open_7=2x",
        "pre_hu=2.5x pre_hu=3x",
        "pre_hu=-1",
    ] {
        assert!(parse_table_menus(bad).is_err(), "{bad}");
    }
}

/// The counter's counts (PR #241), at six seats and 100 big blinds. Counting is memoized:
/// seconds, not the full trees.
#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow without optimizations: run with --release"
)]
fn designs_a_and_b_have_the_counter_s_sizes() {
    let root = table_root(6, 100).unwrap();
    let count = |name: &str| count_table(&root, &TableMenus::by_name(name).unwrap()).tree;
    let lean = count("six-lean");
    assert_eq!(lean.decisions, [38_836, 584_724, 2_036_672, 4_269_338]);
    let a = count("six-bp2-a");
    assert_eq!(a.decisions, [153_340, 1_753_792, 7_201_054, 15_063_314]);
    assert_eq!(a.actions, [328_377, 3_863_426, 15_464_428, 31_961_456]);
    let b = count("six-bp2-b");
    assert_eq!(b.decisions, [1_119_024, 10_269_272, 40_441_972, 97_728_032]);
    assert_eq!(b.actions, [2_399_949, 22_475_640, 87_813_726, 208_126_162]);
}
