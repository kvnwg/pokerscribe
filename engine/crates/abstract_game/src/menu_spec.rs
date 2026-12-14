//! Table menus written as text, and design B's named menus (E1,
//! `docs/research/runs/s1b/blueprint2/DESIGN.md` 4; the contract is
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`, part 1).
//!
//! The text is the design counter's arguments (`examples/bp2_sizes.rs` on PR #241), `KEY=VALUE`
//! separated by spaces: `pre_hu`, `pre_mw`, `flop_hu`, `flop_mw`, `turn_hu`, `turn_mw`,
//! `river_hu`, `river_mw` (levels split by `/`, sizes by `,`: `2.5x` times the bet faced,
//! `0.75` a share of the pot, `a` all in, `m` the minimum raise, `-` no raise), `open_N` for
//! seat N's opens (button 0; `open_sb` is `open_1`) and `limp` (`none`, `sb`, `all`,
//! `merged`). Keys not given are `six-lean`'s. A table spec names such a menu as
//! `"menu": "spec:KEY=VALUE ..."` (`blueprint::table_menus`).

use crate::table::TableMenus;

/// The design's named menus, added to [`crate::TABLE_MENU_NAMES`] by part 1.
/// `six-bp2-c` is for counting only: its full tree (1.17 billion decision points) is over
/// the trainer's 2^30 and needs E4b, which is not in this build.
pub const BP2_MENU_NAMES: [&str; 3] = ["six-bp2-a", "six-bp2-b", "six-bp2-c"];

/// Design A (DESIGN.md 4.1): `six-lean-reraises` in pots of two and of three or more, and a
/// multiway flop raise.
pub const BP2_A: &str =
    "pre_hu=2.5x,a/m,3x,1.1,2,a/2.25x,a/a pre_mw=2.5x,a/m,3x,1.1,2,a/2.25x,a/a flop_mw=0.5,a/1,a/-";

/// Design B (DESIGN.md 4.2): opens 2x, 2.5x, 5x or all in (the small blind 2x, 3x, 5x or all
/// in); 3-bets of the min, 3x, 1.1 and 2 pots or all in; 4-bets of the min, 2.25x, 1.1 pots
/// or all in; then all in. After the flop `six-lean`'s menus.
pub const BP2_B: &str = "pre_hu=2x,2.5x,5x,a/m,3x,1.1,2,a/m,2.25x,1.1,a/a \
     pre_mw=2x,2.5x,5x,a/m,3x,1.1,2,a/m,2.25x,1.1,a/a open_sb=2x,3x,5x,a";

/// Design C (DESIGN.md 4.3): B with limps for everyone and the multiway flop raise.
pub const BP2_C: &str = "pre_hu=2x,2.5x,5x,a/m,3x,1.1,2,a/m,2.25x,1.1,a/a \
     pre_mw=2x,2.5x,5x,a/m,3x,1.1,2,a/m,2.25x,1.1,a/a open_sb=2x,3x,5x,a \
     flop_mw=0.5,a/1,a/- limp=all";

/// A table menu from its text (see the module documentation). Part 1.
pub fn parse_table_menus(text: &str) -> Result<TableMenus, String> {
    let _ = text;
    Err("menu text is not read yet (INTERFACES.md part 1, E1)".into())
}

/// `menus` as text with every key, in the order of the module documentation, so that
/// `parse_table_menus(&write_table_menus(m)) == Ok(m)`. Part 1.
pub fn write_table_menus(menus: &TableMenus) -> String {
    let _ = menus;
    todo!("INTERFACES.md part 1 (E1): menu text")
}
