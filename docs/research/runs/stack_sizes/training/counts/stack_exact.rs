//! The size of the tree with a copy for every line, which is what BR6 trains against a file whose lines share their copies (../../../../../engine/crates/blueprint/src/respond.rs).
//! Copy it to engine/crates/abstract_game/examples/ of claude/shared-tree-1 and run `cargo run --release -p abstract_game --example exact_sizes -- FILE`, FILE as for shared_sizes.
use abstract_game::{count_table, count_table_for_sharing, parse_table_menus, table_root, TableMenus};
fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let stack: u32 = args[1].parse().expect("big blinds"); let root = table_root(6, stack).expect("a table");
    for line in std::fs::read_to_string(&args[0]).expect("the file").lines() {
        let Some((name, text)) = line.trim().split_once(' ') else { continue };
        let menus = TableMenus::by_name(text.trim()).map_or_else(|| parse_table_menus(text), Ok).expect("a menu");
        for (what, t) in [("own", count_table(&root, &menus).tree), ("for sharing", count_table_for_sharing(&root, &menus).tree)] {
            println!("{name} {what}: points {} by street {:?} actions {:?} places at 200: {}", t.decision_points(), t.decisions, t.actions, t.regrets([169, 200, 200, 200]));
        }
    }
}
