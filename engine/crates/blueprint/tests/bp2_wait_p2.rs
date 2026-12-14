//! A tripwire for part 2 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`: a group map by bands is not built until part 2
//! builds it.
//! Part 2 deletes this file (its one allowed edit outside its own files: the file is
//! part 2's) when its contract (`abstract_game/tests/bp2_p2_groups.rs`) passes; no other part touches it. Review
//! finding 3 of #242.

mod common;

use abstract_game::{ShareError, ShareSpec};
use common::table;

#[test]
fn building_by_band_waits_for_part_2() {
    for spec in [ShareSpec::spr13(), ShareSpec::spr6()] {
        assert_eq!(table(3, 10).shared(&spec).err(), Some(ShareError::NotBuilt));
    }
}
