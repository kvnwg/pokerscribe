//! A tripwire for part 4 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`: BR6 refuses a strategy file with shared storage until
//! part 4 trains its responder with exact keys (`EXACT_RESPONDER` in `src/respond.rs`).
//! Part 4 deletes this file (its one allowed edit outside its own files: the file is
//! part 4's) when its contract (`blueprint/tests/bp2_p4_file.rs`) passes; no other part touches it. Review
//! finding 3 of #242.

mod common;

use std::sync::Arc;

use blueprint::{response_value, ResponseGame, StrategyFile};
use common::bp2::{coarse, trained};
use common::table;

#[test]
fn a_response_to_a_shared_file_waits_for_part_4() {
    let shared = || {
        table(3, 10)
            .with_group_map(coarse(table(3, 10).tree()))
            .unwrap()
    };
    let solver = trained(shared(), false, 500, 3);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    assert!(ResponseGame::new(Arc::new(shared()), &file).is_err());
    assert!(response_value(&shared(), &file, &file, None, 100, 1).is_err());
}
