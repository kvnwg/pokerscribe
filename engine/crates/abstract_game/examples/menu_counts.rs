//! Counts table menus written as text (`abstract_game::menu_spec`), to choose the next tree
//! (`docs/research/runs/next_tree/PLAN.md`). One line of the input is `NAME TEXT`, TEXT as a spec names a menu after `spec:`,
//! or the name of a stored menu. Six players, 100 big blinds.
//!
//! ```text
//! cargo run --release -p abstract_game --example menu_counts -- FILE [GROUPS]
//! ```

use abstract_game::{count_table, parse_table_menus, table_root, TableMenus};

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let groups: u64 = args.get(1).map_or(200, |x| x.parse().expect("a number of card groups"));
    let root = table_root(6, 100).expect("a table");
    println!("name decision_points_M slots_B preflop two_flop two_turn two_river more_flop more_turn more_river flop_starts_two flop_starts_more");
    for line in std::fs::read_to_string(&args[0]).expect("the file").lines() {
        let Some((name, text)) = line.trim().split_once(' ') else { continue };
        let menus = TableMenus::by_name(text.trim()).map_or_else(|| parse_table_menus(text), Ok);
        let size = match menus {
            Ok(m) => count_table(&root, &m),
            Err(e) => {
                println!("{name}: {e}");
                continue;
            }
        };
        // The cards before the flop are the 169 kinds of hands, not the groups.
        let of = |s: usize, k: std::ops::Range<usize>| {
            let cards = if s == 0 { 169 } else { groups };
            size.actions_by_players[s][k].iter().sum::<u128>() as f64 * cards as f64 / 1e9
        };
        let parts = [of(0, 2..7), of(1, 2..3), of(2, 2..3), of(3, 2..3), of(1, 3..7), of(2, 3..7), of(3, 3..7)];
        let points: u128 = size.tree.decisions.iter().sum();
        let starts = size.starts[1];
        print!("{name} {:.1} {:.2}", points as f64 / 1e6, parts.iter().sum::<f64>());
        parts.iter().for_each(|p| print!(" {p:.2}"));
        println!(" {} {}", starts[2], starts[3..].iter().sum::<u64>());
    }
}
