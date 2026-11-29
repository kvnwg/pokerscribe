//! Counts a table game for a menu written on the command line, to compare menus quickly
//! (`blueprint size --players N --menu NAME` does the same for the named menus).
//!
//! ```text
//! cargo run --release -p abstract_game --example table_sizes -- \
//!     PLAYERS STACK_BB PRE_HU PRE_MW FLOP_HU FLOP_MW TURN_HU TURN_MW RIVER_HU RIVER_MW [LIMP]
//! ```
//!
//! Each street's list gives the sizes for the first bet or raise, the next, and so on,
//! separated by `/`; within one, sizes are separated by commas: `0.75` is three quarters
//! of the pot, `3x` three times the last bet (preflop, the big blind), `a` all-in, `-` no
//! raise. `HU` lists apply while two players are in, `MW` lists with three or more. LIMP
//! is `none`, `sb` (the default: only the small blind may complete) or `all`. For
//! six-lean at 100bb:
//!
//! ```text
//! table_sizes 6 100 2.5x,a/3x,a/2.25x,a/a 2.5x,a/3x,a/2.25x,a/a \
//!     0.33,0.75,1.5,a/0.75,a/a 0.5,a/a/- 0.5,1,1.5,a/0.75,a/a 0.66,a/a/- \
//!     0.5,1,1.5,a/0.75,a/a 0.66,a/a/-
//! ```
//!
//! (six-lean also lets the small blind open to 3x, which this form can't say.) Prints the
//! decision points, information sets and slots at 200 buckets (169 preflop), the share of
//! slots in pots of three or more, the expected betting nodes of one iteration under
//! uniform play, and the actions by street and players still in.

use std::time::Instant;

use abstract_game::{count_table, table_root, uniform_traversal, Limp, Size, TableMenus};

fn sizes(list: &str) -> Vec<Size> {
    if list.is_empty() || list == "-" {
        return vec![];
    }
    list.split(',')
        .map(|x| {
            if x == "a" {
                Size::AllIn
            } else if let Some(t) = x.strip_suffix('x') {
                Size::Times(t.parse().expect("a number before x"))
            } else {
                Size::Pot(x.parse().expect("a fraction of the pot"))
            }
        })
        .collect()
}

fn levels(spec: &str) -> Vec<Vec<Size>> {
    spec.split('/').map(sizes).collect()
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    if a.len() < 11 {
        eprintln!("usage: table_sizes PLAYERS STACK_BB PRE_HU PRE_MW FLOP_HU FLOP_MW TURN_HU TURN_MW RIVER_HU RIVER_MW [none|sb|all]");
        std::process::exit(2);
    }
    let players: usize = a[1].parse().expect("PLAYERS");
    let stack: u32 = a[2].parse().expect("STACK_BB");
    let menus = TableMenus {
        heads_up: [levels(&a[3]), levels(&a[5]), levels(&a[7]), levels(&a[9])],
        multiway: [levels(&a[4]), levels(&a[6]), levels(&a[8]), levels(&a[10])],
        opens: Default::default(),
        limp: match a.get(11).map(|s| s.as_str()) {
            Some("none") => Limp::Nobody,
            Some("all") => Limp::Everyone,
            _ => Limp::SmallBlind,
        },
    };
    menus.validate().expect("a valid menu");
    let root = table_root(players, stack).expect("a table");
    let start = Instant::now();
    let size = count_table(&root, &menus);
    let seconds = start.elapsed().as_secs_f64();
    let b = [169u64, 200, 200, 200];
    let traversal: f64 = (0..players)
        .map(|p| uniform_traversal(&root, &menus, p))
        .sum();
    let slots = size.slots(b) as f64;
    println!(
        "{players} players, {stack}bb: {:.4e} decision points {:?}, {:.4e} information sets, \
         {:.4e} slots, {:.0}% multiway, {traversal:.0} betting nodes an iteration, {seconds:.1} s",
        size.tree.decision_points() as f64,
        size.tree.decisions,
        size.info_sets(b) as f64,
        slots,
        100.0 * size.multiway_slots(b) as f64 / slots,
    );
    for (street, name) in ["preflop", "flop", "turn", "river"].iter().enumerate() {
        println!(
            "  {name}: actions with 2..6 players in {:?}, street starts {:?}",
            &size.actions_by_players[street][2..],
            &size.starts[street][2..],
        );
    }
}
