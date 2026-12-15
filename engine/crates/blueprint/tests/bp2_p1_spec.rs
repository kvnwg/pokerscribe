//! Part 1 (E1, named menus) of `docs/research/runs/s1b/blueprint2/INTERFACES.md`, in
//! `blueprint`: a table spec names a menu by its text (`"menu": "spec:KEY=VALUE ..."`,
//! [`blueprint::table_menus`]) as well as by name. This takes over from the tripwire
//! `bp2_wait_p1.rs`, which part 1 deletes; the grammar's own contract is
//! `abstract_game/tests/bp2_p1_menus.rs`.

use abstract_game::menu_spec::{BP2_A, BP2_B, BP2_C};
use abstract_game::{write_table_menus, Limp, Size, TableMenus, TABLE_MENU_NAMES};
use blueprint::{table_menus, LimpRule, TableSpec};

#[test]
fn a_menu_by_text_is_the_named_menu() {
    for (name, text) in [
        ("six-bp2-a", BP2_A),
        ("six-bp2-b", BP2_B),
        ("six-bp2-c", BP2_C),
    ] {
        let by_text = table_menus(&format!("spec:{text}")).unwrap();
        assert_eq!(by_text, table_menus(name).unwrap(), "{name}");
        assert_eq!(by_text, TableMenus::by_name(name).unwrap(), "{name}");
    }
    for name in TABLE_MENU_NAMES {
        let menus = TableMenus::by_name(name).unwrap();
        let text = write_table_menus(&menus);
        assert_eq!(table_menus(&format!("spec:{text}")), Ok(menus), "{name}");
    }
    // Keys left out are six-lean's.
    assert_eq!(table_menus("spec:"), table_menus("six-lean"));
    // The tripwire's text: six-lean with one preflop level in pots of two.
    let mut one_level = table_menus("six-lean").unwrap();
    one_level.heads_up[0] = vec![vec![Size::Times(2.5), Size::AllIn]];
    assert_eq!(table_menus("spec:pre_hu=2.5x,a"), Ok(one_level));
    // Bad text, a heads-up menu's name as text and an unknown name are refused.
    for bad in [
        "spec:pre_hu=2.5q",
        "spec:limp=sometimes",
        "spec:small",
        "spec:six-bp2-b",
        "six-bp2-z",
    ] {
        assert!(table_menus(bad).is_err(), "{bad}");
    }
}

#[test]
fn a_spec_names_its_menu_by_text() {
    let json = format!(
        r#"{{
  "players": 6,
  "stack_bb": 100,
  "menu": "spec:{BP2_B}",
  "abstraction": "/tables/k10",
  "training": {{"seed": 1, "threads": 1}}
}}"#
    );
    let spec = TableSpec::from_json(&json).unwrap();
    assert_eq!(spec.menu, format!("spec:{BP2_B}"));
    assert_eq!(spec.menus(), table_menus("six-bp2-b"));
    assert_eq!(TableSpec::from_json(&spec.to_json()).unwrap(), spec);
    // The spec's limp rule still replaces the menu's.
    let everyone = TableSpec {
        limp: Some(LimpRule::Everyone),
        ..spec.clone()
    };
    assert_eq!(everyone.menus().unwrap().limp, Limp::Everyone);
    // Bad text is refused when the spec's game is built.
    let bad = TableSpec {
        menu: "spec:open_7=2x".into(),
        ..spec
    };
    assert!(bad.menus().is_err());
}
