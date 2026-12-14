//! A tripwire for part 1 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`: menus by text are refused until part 1
//! parses them.
//! Part 1 deletes this file (its one allowed edit outside its own files: the file is
//! part 1's) when its contract (`abstract_game/tests/bp2_p1_menus.rs`) passes; no other part touches it. Review
//! finding 3 of #242.

#[test]
fn a_menu_by_text_waits_for_part_1() {
    assert!(blueprint::table_menus("spec:pre_hu=2.5x,a").is_err());
    assert!(blueprint::table_menus("six-lean").is_ok());
}
