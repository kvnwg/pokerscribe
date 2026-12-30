//! Counts table menus written as text, each once as its own trees and once with the trees after
//! the flop shared (`docs/research/runs/shared_tree/README.md`). One line of the input is `NAME
//! TEXT`, as for `menu_counts`. Six players, 100 big blinds.
//!
//! ```text
//! cargo run --release -p abstract_game --example shared_sizes -- FILE [CARD_GROUPS] [MOST_POINTS_M] [BANDS]
//! ```
//!
//! BANDS is `spr13` (the default), `spr6` or the edges' doubles, `1+2+4`, as in a spec's
//! `bands:1+2+4`. The shared tree is built, so it needs its memory; one of over MOST_POINTS_M
//! million decision points is only counted. The last column is the groups' actions on each street:
//! times the card groups there, they are the places.

use abstract_game::{
    count_table, count_table_for_sharing, parse_table_menus, table_root, GroupMap, ShareSpec,
    TableMenus, TableTree,
};

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let cards: u64 = args
        .get(1)
        .map_or(200, |x| x.parse().expect("a number of card groups"));
    let most: f64 = args.get(2).map_or(120.0, |x| x.parse().expect("millions"));
    let spec = match args.get(3).map_or("spr13", String::as_str) {
        "spr13" => ShareSpec::spr13(),
        "spr6" => ShareSpec::spr6(),
        list => ShareSpec {
            band_halves: list
                .split('+')
                .map(|x| x.parse().expect("an edge"))
                .collect(),
        },
    };
    let stack: u32 = args.get(4).map_or(100, |x| x.parse().expect("big blinds"));
    let root = table_root(6, stack.into()).expect("a table");
    let of = |t: &abstract_game::TreeSize| t.regrets([169, cards, cards, cards]) as f64 / 1e9;
    println!("name own_points_M own_slots_B shared_tree_points_M shared_groups_M preflop flop turn river shared_slots_B tree_GB places_per_group actions_by_street");
    for line in std::fs::read_to_string(&args[0]).expect("the file").lines() {
        let Some((name, text)) = line.trim().split_once(' ') else {
            continue;
        };
        let menus = TableMenus::by_name(text.trim()).map_or_else(|| parse_table_menus(text), Ok);
        let menus = match menus {
            Ok(m) => m,
            Err(e) => {
                println!("{name}: {e}");
                continue;
            }
        };
        let own = count_table(&root, &menus).tree;
        let tree = count_table_for_sharing(&root, &menus).tree;
        let points = tree.decision_points() as f64 / 1e6;
        print!(
            "{name} {:.1} {:.2} {points:.1}",
            own.decision_points() as f64 / 1e6,
            of(&own)
        );
        if points > most {
            println!(" too large to build here");
            continue;
        }
        let built = TableTree::build_for_sharing(&root, &menus, &nlhe::Rake::NONE);
        match GroupMap::build(&built, &root, &menus, &spec) {
            Ok(map) => {
                let s = map.size();
                print!(" {:.3}", map.len() as f64 / 1e6);
                s.decisions.iter().for_each(|d| print!(" {d}"));
                println!(
                    " {:.2} {:.2} {:.1} {:?}",
                    of(&s),
                    built.bytes() as f64 / 1e9,
                    map.nodes() as f64 / map.len() as f64,
                    s.actions
                );
            }
            Err(e) => println!(" {e}"),
        }
    }
}
