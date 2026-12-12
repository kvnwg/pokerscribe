//! Design B's leaf-table plumbing (part 0 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`;
//! review finding 5 of #242):
//!
//! - A table file whose header has `groups` or `cells` starts with another magic
//!   (`PSLEAF2`), so a reader that predates them refuses it; every other file keeps
//!   `PSLEAF1`, byte for byte. A file whose magic and header disagree is refused.
//! - `check_groups` ties a table set to its blueprint's storage both ways: tables keyed by
//!   decision point are refused for a blueprint with shared storage (a permuted identity
//!   included), tables keyed by group for one without, and tables of other groups.

mod bp2;

use bp2::{coarse, game, reversed, table_game, Kind, Scratch};
use search::leaf::{
    check_groups, write_header, Header, LeafGroups, LeafTables, Representative, Start,
    MODICUM_LANES,
};

fn header(groups: Option<LeafGroups>) -> Header {
    Header {
        nodes: vec![3, 7],
        buckets: 2,
        start: Start::Turn,
        lanes: MODICUM_LANES,
        deals: 10,
        seed: 1,
        bias: search::leaf::BIAS,
        prior_deals: search::leaf::PRIOR_DEALS,
        strategy: "in memory".into(),
        strategy_hash: "0".into(),
        cell_deals: [0; 3],
        seconds: 0.0,
        rake: None,
        groups,
        cells: None,
    }
}

fn groups(fingerprint: u64) -> LeafGroups {
    LeafGroups {
        fingerprint,
        representative: Representative::MedianSpr,
        representatives: vec![3, 7],
    }
}

#[test]
fn keyed_tables_have_their_own_magic() {
    let dir = Scratch::new("p0-magic");
    let values = vec![0.25f32; 2 * MODICUM_LANES * 4];
    for (name, g, magic) in [
        ("plain", None, b"PSLEAF1\n"),
        ("keyed", Some(groups(9)), b"PSLEAF2\n"),
    ] {
        let path = dir.0.join(format!("{name}.leaf"));
        LeafTables::new(header(g.clone()), values.clone())
            .save(&path)
            .unwrap();
        let bytes = std::fs::read(&path).unwrap();
        assert_eq!(&bytes[..8], magic, "{name}");
        let read = LeafTables::read_header(&path).unwrap();
        assert_eq!(read.groups, g, "{name}");
        assert!(LeafTables::load(&path).is_ok(), "{name}");
        // The other magic with this header is refused.
        let mut wrong = bytes.clone();
        wrong[6] = if magic[6] == b'1' { b'2' } else { b'1' };
        let bad = dir.0.join(format!("{name}-wrong.leaf"));
        std::fs::write(&bad, &wrong).unwrap();
        assert!(LeafTables::read_header(&bad).is_err(), "{name}");
        assert!(LeafTables::load(&bad).is_err(), "{name}");
    }
    // `write_header` chooses the magic the same way.
    let mut out = Vec::new();
    write_header(&mut out, &header(None)).unwrap();
    assert_eq!(&out[..8], b"PSLEAF1\n");
    out.clear();
    write_header(&mut out, &header(Some(groups(1)))).unwrap();
    assert_eq!(&out[..8], b"PSLEAF2\n");
}

#[test]
fn tables_and_blueprint_agree_on_storage_both_ways() {
    let tree = table_game().tree().clone();
    let perm = reversed(&tree);
    let shared = coarse(&tree);
    let identity = abstract_game::GroupMap::identity(&tree);
    let plain = header(None);
    let of = |m: &abstract_game::GroupMap| header(Some(groups(m.fingerprint())));
    // Unshared tables: an unshared blueprint (no map, or the identity) only.
    assert!(check_groups(&plain, None).is_ok());
    assert!(check_groups(&plain, Some(&identity)).is_ok());
    assert!(check_groups(&plain, Some(&perm)).is_err());
    assert!(check_groups(&plain, Some(&shared)).is_err());
    // Group-keyed tables: their own map only.
    assert!(check_groups(&of(&perm), Some(&perm)).is_ok());
    assert!(check_groups(&of(&shared), Some(&shared)).is_ok());
    assert!(check_groups(&of(&perm), Some(&shared)).is_err());
    assert!(check_groups(&of(&shared), None).is_err());
    assert!(check_groups(&of(&shared), Some(&identity)).is_err());
    // A representative per table.
    let mut short = of(&shared);
    short.groups.as_mut().unwrap().representatives.pop();
    assert!(check_groups(&short, Some(&shared)).is_err());
    // Tables solved at every member are keyed by decision point.
    let every = LeafGroups {
        representative: Representative::EveryMember,
        ..groups(shared.fingerprint())
    };
    assert!(!every.keyed_by_group());
    assert!(groups(1).keyed_by_group());
    let _ = game(Kind::Plain);
}
