//! Where the flop starts of a table menu lie by stack-to-pot ratio, to choose the bands of
//! shared storage (`docs/research/runs/shared_tree/README.md`). `NAME TEXT` lines as for `shared_sizes`.
//! Prints, for each number of players in, how many flop starts (state and last raiser) and how many
//! different (players in, last raiser) pairs lie in each narrow slice of the ratio.
//!
//! ```text
//! cargo run --release -p abstract_game --example shared_ratios -- FILE
//! ```

use std::collections::{BTreeMap, HashSet};

use abstract_game::{parse_table_menus, table_root, Offers, TableMenus, NO_RAISER};
use nlhe::{Action, State, Street};

type Seen = HashSet<(u8, u8, Vec<u32>)>;

fn walk(state: &State, raiser: u8, menus: &TableMenus, seen: &mut Seen) {
    let Some(seat) = state.current_player() else {
        return;
    };
    if state.street() == Street::Flop {
        let mask = (0..6)
            .filter(|&i| !state.is_folded(i))
            .fold(0u8, |m, i| m | 1 << i);
        seen.insert((mask, raiser, state.committed().to_vec()));
        return;
    }
    let mut actions = Vec::new();
    menus.offer(state, &mut actions);
    for a in actions {
        let mut next = state.clone();
        next.apply(a).expect("a legal action");
        let r = if matches!(a, Action::RaiseTo(_)) {
            seat as u8
        } else {
            raiser
        };
        walk(&next, r, menus, seen);
    }
}

fn main() {
    let file = std::env::args().nth(1).expect("a file");
    for line in std::fs::read_to_string(file).expect("the file").lines() {
        let Some((name, text)) = line.trim().split_once(' ') else {
            continue;
        };
        let menus = TableMenus::by_name(text.trim())
            .unwrap_or_else(|| parse_table_menus(text).expect("a menu"));
        let mut seen = Seen::new();
        walk(&table_root(6, 100).unwrap(), NO_RAISER, &menus, &mut seen);
        // Slices of a tenth of an octave.
        let mut by: BTreeMap<(u32, i32), (u32, HashSet<(u8, u8)>)> = BTreeMap::new();
        for (mask, raiser, put_in) in &seen {
            let behind = (0..6)
                .filter(|i| mask >> i & 1 == 1)
                .map(|i| 10_000 - put_in[i])
                .min()
                .unwrap();
            let ratio = behind as f64 / put_in.iter().sum::<u32>() as f64;
            let slice = if ratio == 0.0 {
                -99
            } else {
                (ratio.log2() * 5.0).floor() as i32
            };
            let e = by.entry((mask.count_ones(), slice)).or_default();
            e.0 += 1;
            e.1.insert((*mask, *raiser));
        }
        println!("{name}: {} flop starts", seen.len());
        for ((n, slice), (count, pairs)) in by {
            println!(
                "{name} {n} {:.2} {count} {}",
                2f64.powf(slice as f64 / 5.0),
                pairs.len()
            );
        }
    }
}
