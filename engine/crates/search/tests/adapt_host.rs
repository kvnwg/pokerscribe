//! L3's X in the hosts (`search::adapt_host`; DESIGN 9): the constants file, strictly read;
//! the ids an arena lineup's players get. X's seat in a match, the table-match and LBR6 runs
//! and their equivalences are in `tests/adapt.rs` (on an in-memory blueprint) and, on built
//! tables, in `tests/seat6.rs`.

use oppmodel::ModelConfig;
use search::adapt::{L3Config, Safety};
use search::adapt_host::{arena_id, arena_ids, L3File, L3_FORMAT};

#[test]
fn the_l3_file_takes_the_defaults_and_refuses_what_it_doesn_t_know() {
    let f = L3File::parse(&format!(r#"{{"format": "{L3_FORMAT}"}}"#)).unwrap();
    assert_eq!(f, L3File::default());
    assert_eq!(f.l3, L3Config::default());
    assert_eq!(f.model, ModelConfig::default());
    // The default written out reads back as itself.
    let text = serde_json::to_string_pretty(&L3File::default()).unwrap();
    assert_eq!(L3File::parse(&text).unwrap(), L3File::default());
    // Values set, notes free.
    let f = L3File::parse(&format!(
        r#"{{"format": "{L3_FORMAT}", "l3": {{"p_max": 0.5, "gamma": 0}},
             "model": {{"n0": 40}}, "notes": {{"why": "a reason"}}}}"#
    ))
    .unwrap();
    assert_eq!(f.l3.p_max, 0.5);
    assert_eq!(f.l3.gamma, 0.0);
    assert_eq!(f.model.n0, 40.0);
    assert_eq!(f.l3.eps0_bb, L3Config::default().eps0_bb);
    // Refused: another format, unknown keys at any level, values L3Config::check refuses.
    let bad = |text: String| L3File::parse(&text).err().unwrap();
    assert!(bad(r#"{"format": "pokerscribe-l3/2"}"#.into()).contains("format"));
    assert!(bad(r#"{}"#.into()).contains("format"));
    assert!(bad(format!(r#"{{"format": "{L3_FORMAT}", "extra": 1}}"#)).contains("extra"));
    assert!(bad(format!(r#"{{"format": "{L3_FORMAT}", "l3": {{"pmax": 1}}}}"#)).contains("pmax"));
    assert!(bad(format!(r#"{{"format": "{L3_FORMAT}", "model": {{"n_0": 1}}}}"#)).contains("n_0"));
    assert!(!bad(format!(r#"{{"format": "{L3_FORMAT}", "l3": {{"gamma": 0.5}}}}"#)).is_empty());
    assert!(!bad(format!(r#"{{"format": "{L3_FORMAT}", "l3": {{"safety": "kappa"}}}}"#)).is_empty());
    assert_eq!(L3Config::default().safety, Safety::Measured);
}

#[test]
fn arena_ids_name_each_place_s_agent_without_directories() {
    assert_eq!(
        arena_id("search6:/m/lab/lab_n.bps?preflop=two", 3),
        "arena:search6:lab_n.bps?preflop=two#3"
    );
    assert_eq!(arena_id("/m/r0.bps", 1), "arena:r0.bps#1");
    assert_eq!(arena_id("r0.bps?read=never-all-in", 2), "arena:r0.bps?read=never-all-in#2");
    assert_eq!(arena_id("tag", 4), "arena:tag#4");
    let names = vec!["/m/r0.bps".to_string(), "search6:/m/x.bps?adapt=on".to_string()];
    // X (agent 1) at place 2 among five R.
    let ids = arena_ids(&names, &[0, 0, 1, 0, 0, 0], 2);
    assert_eq!(ids.len(), 6);
    assert_eq!(ids[2], None);
    for q in [0, 1, 3, 4, 5] {
        assert_eq!(ids[q].as_deref(), Some(format!("arena:r0.bps#{q}").as_str()));
    }
    // Every id is in the arena's namespace.
    let arena = oppmodel::Environment::arena();
    for id in ids.iter().flatten() {
        arena.check_id(id).unwrap();
    }
}

#[test]
fn the_simulator_s_ids_name_x_s_seat_once_and_the_others_in_its_namespace() {
    use search::adapt_host::simulator_seat;
    let ids = |v: &[Option<&str>]| v.iter().map(|x| x.map(String::from)).collect::<Vec<_>>();
    assert_eq!(simulator_seat(&ids(&[None, Some("sim:a"), Some("sim:b")])), Ok(0));
    assert_eq!(simulator_seat(&ids(&[Some("sim:a"), None])), Ok(1));
    for bad in [
        ids(&[None, None, Some("sim:a")]),
        ids(&[Some("sim:a"), Some("sim:b")]),
        ids(&[None, Some("arena:r0.bps#1")]),
        ids(&[None, Some("sim:")]),
        ids(&[None, Some("live:gg/1")]),
    ] {
        assert!(simulator_seat(&bad).is_err(), "{bad:?}");
    }
}

#[test]
fn the_repository_s_l3_file_loads() {
    // docs/research/runs/l3/l3.json, the free check's constants (PREREG_FC.md freezes it).
    let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../docs/research/runs/l3/l3.json");
    let f = L3File::load(&path).unwrap();
    assert_eq!(f.format, L3_FORMAT);
    f.l3.check().unwrap();
    assert!(f.notes.is_some(), "the file says why its values are what they are");
    // N1-6's oracle constants (FC-M): l3.json's, forgetting and change points off, and nothing
    // else changed.
    let o = L3File::load(&path.with_file_name("l3_oracle.json")).unwrap();
    assert_eq!(o.format, L3_FORMAT);
    assert_eq!(o.l3, f.l3);
    assert!(o.model.half_life >= 1e300 && o.model.hazard_hands >= 1e12, "{:?}", o.model);
    let same = ModelConfig { half_life: f.model.half_life, hazard_hands: f.model.hazard_hands, ..o.model.clone() };
    assert_eq!(same, f.model);
    assert!(o.notes.is_some());
}
