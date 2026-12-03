//! `blueprint::table_match`, the library `blueprint table-match` and `search table-match`
//! share (Phase 8b, S5): seats another crate makes for names it knows ([`SeatHook`]) play
//! beside each other as the files do (names `I:LABEL`, a name loaded once however many places
//! it has, the same match on 1 and 3 threads, every action legal and explained by AIVAT),
//! their reports under the line's `other_seats`, the files' `off_tree` left to files; a seat
//! at another table size or stack, a hook's error and a missing file are refused; and the
//! command's flags read as `blueprint table-match` read them. The files' own match is
//! `tests/tables.rs` (built tables).

mod common;

use std::cell::RefCell;
use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::Arc;

use blueprint::seat::answering_agent;
use blueprint::table_match::{files_only, from_flags, run, OtherSeat, TableMatch};
use blueprint::{Load, TableBlueprint, TableSpec, Training};
use common::{table_play, table_trained, Category};
use serde_json::json;

fn spec(players: usize, stack_bb: u32) -> TableSpec {
    TableSpec {
        players,
        stack_bb,
        menu: "minimal".into(),
        abstraction: PathBuf::new(),
        training: Training::default(),
        ante: 0,
        rake: Default::default(),
        limp: None,
    }
}

fn seat(bp: &Arc<TableBlueprint<Category>>, label: &str, spec: TableSpec) -> OtherSeat {
    let seated = Arc::clone(bp);
    let counted = Arc::clone(bp);
    let label_in_report = label.to_string();
    OtherSeat {
        make: Box::new(move |name| answering_agent(name, Arc::clone(&seated))),
        label: label.into(),
        spec,
        report: Box::new(
            move || json!({"label": label_in_report, "decisions": counted.decisions()}),
        ),
    }
}

#[test]
fn other_seats_play_beside_each_other_as_files_do() {
    let bp = Arc::new(table_play(&table_trained(3, 10, 3_000)));
    let other = Arc::new(table_play(&table_trained(3, 10, 300)));
    let asked = RefCell::new(Vec::new());
    let hook = |name: &str, _: &TableMatch| -> Option<Result<OtherSeat, String>> {
        asked.borrow_mut().push(name.to_string());
        match name {
            "mark3:/a/b.bps" => Some(Ok(seat(&bp, "mark3", spec(3, 10)))),
            "early" => Some(Ok(seat(&other, "early", spec(3, 10)))),
            "deep" => Some(Ok(seat(&other, "deep", spec(3, 20)))),
            "broken" => Some(Err("can't load".into())),
            _ => None,
        }
    };
    let mut m = TableMatch::new(vec![
        "mark3:/a/b.bps".into(),
        "early".into(),
        "mark3:/a/b.bps".into(),
    ]);
    m.lineup = Some(vec![0, 1, 2]);
    m.deals = 40;
    m.seed = 9;
    m.threads = 1;
    let one = run(&m, &hook).unwrap();
    // One call a name, however many places it has.
    assert_eq!(*asked.borrow(), ["mark3:/a/b.bps", "early"]);
    m.threads = 3;
    let three = run(&m, &hook).unwrap();
    assert_eq!(one["report"]["results"], three["report"]["results"]);
    assert_eq!(one["command"], "table-match");
    assert_eq!(one["lineup"], json!([0, 1, 2]));
    assert_eq!(
        one["strategies"],
        json!(["mark3:/a/b.bps", "early", "mark3:/a/b.bps"])
    );
    let results = one["report"]["results"].as_array().unwrap();
    let names: Vec<&str> = results
        .iter()
        .map(|r| r["agent"].as_str().unwrap())
        .collect();
    assert_eq!(names, ["0:mark3", "1:early", "2:mark3"]);
    assert_eq!(one["report"]["hands"], 120);
    for r in results {
        assert_eq!(r["illegal_actions"], 0, "{r}");
        let a = &r["aivat"];
        assert!(a["corrected_decisions"].as_u64().unwrap() > 0, "{a}");
        assert_eq!(a["unknown_decisions"], 0, "{a}");
        assert_eq!(a["unexplained_decisions"], 0, "{a}");
    }
    // Files only in off_tree; each other seat's report once, in the order first named, with
    // its name as given.
    assert_eq!(one["off_tree"], json!([]));
    let others = one["other_seats"].as_array().unwrap();
    assert_eq!(others.len(), 2);
    assert_eq!(others[0]["name"], "mark3:/a/b.bps");
    assert_eq!(others[0]["label"], "mark3");
    assert_eq!(others[1]["name"], "early");
    assert!(others[0]["decisions"].as_u64().unwrap() > 0);

    // Refused: a seat for another stack, a hook's error, a name no one knows (a file that
    // isn't there).
    let deep = TableMatch::new(vec!["mark3:/a/b.bps".into(), "deep".into()]);
    let e = run(&deep, &hook).unwrap_err();
    assert!(e.contains("deep: 3 players at 20 bb"), "{e}");
    let broken = TableMatch::new(vec!["mark3:/a/b.bps".into(), "broken".into()]);
    assert_eq!(
        run(&broken, &hook).unwrap_err(),
        "--strategies: broken: can't load"
    );
    let missing = TableMatch::new(vec!["mark3:/a/b.bps".into(), "/nonexistent/x.bps".into()]);
    assert!(run(&missing, &hook)
        .unwrap_err()
        .contains("/nonexistent/x.bps"));
    let alone = TableMatch::new(vec!["early".into()]);
    assert!(run(&alone, &hook)
        .unwrap_err()
        .contains("two files or more"));
    // Without a hook every name is a file.
    let files = TableMatch::new(vec!["early".into(), "early".into()]);
    assert!(run(&files, &files_only).unwrap_err().contains("early"));
}

fn flags(pairs: &[(&str, &str)]) -> HashMap<String, String> {
    pairs
        .iter()
        .map(|(k, v)| (k.to_string(), v.to_string()))
        .collect()
}

#[test]
fn the_flags_read_as_blueprint_table_match_read_them() {
    let m = from_flags(&flags(&[("strategies", "a.bps,b.bps?read=never-all-in,")])).unwrap();
    assert_eq!(m.strategies, ["a.bps", "b.bps?read=never-all-in"]);
    assert_eq!((m.deals, m.seed, m.threads), (10_000, 1, 0));
    assert_eq!(m.load, Load::Read);
    assert!(m.aivat && !m.shared_randomness && !m.any_rake && !m.any_ante);
    assert_eq!(
        (m.lineup, m.tables, m.rows, m.out),
        (None, None, None, None)
    );

    let m = from_flags(&flags(&[
        ("strategies", "a,b"),
        ("tables", "/t"),
        ("deals", "20_000"),
        ("seed", "7"),
        ("map", "on"),
        ("lineup", "1,0,0"),
        ("threads", "3"),
        ("shared-randomness", "on"),
        ("aivat", "off"),
        ("rows", "r.jsonl"),
        ("out", "o.json"),
        ("any-rake", "1"),
        ("any-ante", "1"),
        ("log", "l.jsonl"),
    ]))
    .unwrap();
    assert_eq!(m.tables, Some(PathBuf::from("/t")));
    assert_eq!((m.deals, m.seed, m.threads), (20_000, 7, 3));
    assert_eq!(m.load, Load::Map);
    assert_eq!(m.lineup, Some(vec![1, 0, 0]));
    assert!(!m.aivat && m.shared_randomness && m.any_rake && m.any_ante);
    assert_eq!(m.rows, Some(PathBuf::from("r.jsonl")));
    assert_eq!(m.out, Some(PathBuf::from("o.json")));

    let refused = |pairs: &[(&str, &str)]| from_flags(&flags(pairs)).unwrap_err();
    assert_eq!(refused(&[]), "--strategies is required");
    let s = ("strategies", "a,b");
    assert!(refused(&[s, ("deals", "many")]).contains("--deals"));
    assert!(refused(&[s, ("map", "yes")]).contains("--map: on or off"));
    assert!(refused(&[s, ("lineup", "1,x")]).contains("--lineup"));
    assert!(refused(&[s, ("any-rake", "2")]).contains("--any-rake: 0 or 1"));
    assert!(refused(&[s, ("any-ante", "2")]).contains("--any-ante: 0 or 1"));
    assert!(refused(&[s, ("aivat", "1")]).contains("--aivat: on or off"));
}
