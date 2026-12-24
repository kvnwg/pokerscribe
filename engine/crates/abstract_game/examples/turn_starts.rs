//! Where a street starts in a table tree, by how many seats are still in: each start of the turn
//! with two seats in needs its own table for the flop search at a table (`search`'s
//! `table_leaf`), 200 x 200 cells of 16 numbers of 4 bytes at 200 card groups.
//!
//! ```bash
//! cargo run --release -p abstract_game --example turn_starts -- six-lean six-mwi
//! ```

use abstract_game::{table_root, TableMenus, TableNext, TableTree};
use nlhe::{State, Street};

const TABLE_BYTES: u64 = 200 * 200 * 16 * 4;

fn walk(tree: &TableTree, at: u32, state: &State, seen: &mut [bool], out: &mut [[u64; 7]; 4]) {
    if std::mem::replace(&mut seen[at as usize], true) {
        return;
    }
    let street = state.street();
    for (i, action) in tree.actions(at).enumerate() {
        let TableNext::Node(next) = tree.next(at, i) else {
            continue;
        };
        let mut after = state.clone();
        after.apply(action).expect("the tree's actions are legal");
        if after.street() != street && !seen[next as usize] {
            out[after.street() as usize][(0..6).filter(|&s| !after.is_folded(s)).count()] += 1;
        }
        walk(tree, next, &after, seen, out);
    }
}

fn main() {
    for name in std::env::args().skip(1) {
        let menus = TableMenus::by_name(&name).expect("a table menu's name");
        let root = table_root(6, 100).unwrap();
        let tree = TableTree::build(&root, &menus);
        let mut seen = vec![false; tree.len()];
        let mut out = [[0; 7]; 4];
        walk(&tree, 0, &root, &mut seen, &mut out);
        let turn = out[Street::Turn as usize];
        println!(
            "{name}: turn starts with 2 to 6 seats in {:?}, flop starts {:?}; tables for the turn starts with \
             two seats in: {:.1} GB",
            &turn[2..],
            &out[Street::Flop as usize][2..],
            (turn[2] * TABLE_BYTES) as f64 / 1e9
        );
    }
}
