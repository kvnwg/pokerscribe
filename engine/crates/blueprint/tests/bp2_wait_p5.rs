//! A tripwire for part 5 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`: play refuses a strategy file with shared storage until
//! part 5 sets `SHARED_LOOKUP` in `src/table_play.rs`.
//! Part 5 deletes this file (its one allowed edit outside its own files: the file is
//! part 5's) when its contract (`blueprint/tests/bp2_p5_play.rs`) passes; no other part touches it. Review
//! finding 3 of #242.

mod common;

use blueprint::{StrategyFile, TableBlueprint};
use common::bp2::{coarse, trained};
use common::table;

#[test]
fn play_of_a_shared_file_waits_for_part_5() {
    let shared = || {
        table(3, 10)
            .with_group_map(coarse(table(3, 10).tree()))
            .unwrap()
    };
    let solver = trained(shared(), false, 500, 3);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    assert!(TableBlueprint::new(shared(), file).is_err());
}
