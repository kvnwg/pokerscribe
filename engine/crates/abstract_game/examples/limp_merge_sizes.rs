//! Sizes of the limp alternatives that share postflop strategy between preflop lines
//! (`docs/research/runs/phase8b/s1a/LIMP_ALTERNATIVES.md`, alternatives (ii) and (v)),
//! counted without building a tree. A prototype for the write-up's table, not used by
//! training or play.
//!
//! ```text
//! cargo run --release -p abstract_game --example limp_merge_sizes -- [PLAYERS STACK_BB]
//! ```
//!
//! For `six-lean` at a table of six (100 big blinds unless given), it walks every preflop
//! line of the tree in which every seat may limp, and marks each line that has a limp
//! `six-lean` doesn't allow (a call of the big blind, before any raise, by a seat other than
//! the small blind). At each flop start it keys the line by the state the flop starts in
//! (who is in and what each seat has put in) and counts the postflop tree below it once per
//! key. It prints one JSON line per layout:
//!
//! - `six_lean`, `everyone`: the two trees as built (every preflop line its own postflop
//!   tree), as a check against `blueprint size`;
//! - `merge_limp_lines`: `six-lean`'s tree as it is, plus the limp lines' preflop, with one
//!   postflop tree per flop start reached by a limp line (limp lines that start the flop in
//!   the same state share it; imperfect recall of the preflop order);
//! - `merge_reuse`: as `merge_limp_lines`, but a limp line whose flop start is also reached
//!   by a `six-lean` line plays that line's postflop tree (pot-correct reuse of the existing
//!   strategy), so only flop starts no `six-lean` line reaches get a new tree;
//! - `merge_all`: one postflop tree per flop start for every line, `six-lean`'s too;
//! - `coarse_K`: the tree with limps, every postflop decision point of a limp line at K
//!   buckets instead of 200 (a smaller card abstraction in limped pots).
//!
//! Each line has decision points and actions by street (preflop first), information sets and
//! regret slots at 200 buckets after the flop (169 preflop), and the memory of the dense
//! layout as built (4 bytes a slot, 8 more a preflop slot, 24 a decision point), the full
//! average everywhere (12 bytes a slot) and a strategy file (2 bytes a slot).

use std::collections::HashMap;

use abstract_game::{count_table, table_root, Limp, Offers, TableMenus, TableSize};
use nlhe::{Action, Chips, State, Street, MAX_PLAYERS};

type Key = (u8, [Chips; MAX_PLAYERS]);

fn key(state: &State) -> Key {
    let mut committed = [0; MAX_PLAYERS];
    let n = state.num_players();
    committed[..n].copy_from_slice(&state.committed()[..n]);
    let mut folded = 0u8;
    for i in 0..n {
        if state.is_folded(i) {
            folded |= 1 << i;
        }
    }
    (folded, committed)
}

/// Decision points and actions by street.
#[derive(Clone, Copy, Default, Debug)]
struct Count {
    decisions: [u128; 4],
    actions: [u128; 4],
}

impl Count {
    fn add(&mut self, other: &Count, times: u128) {
        for s in 0..4 {
            self.decisions[s] += other.decisions[s] * times;
            self.actions[s] += other.actions[s] * times;
        }
    }

    fn from_size(size: &TableSize) -> Count {
        Count {
            decisions: size.tree.decisions,
            actions: size.tree.actions,
        }
    }
}

/// What the preflop walk found.
#[derive(Default)]
struct Walk {
    /// Preflop decision points and actions of `six-lean` lines and of limp lines.
    preflop_own: Count,
    preflop_limp: Count,
    /// Flop starts, each with how many `six-lean` lines and limp lines reach it.
    starts: HashMap<Key, (u128, u128, State)>,
}

fn walk(state: &State, menus: &TableMenus, limp_line: bool, raised: bool, out: &mut Walk) {
    let Some(seat) = state.current_player() else {
        return;
    };
    if state.street() != Street::Preflop {
        let entry = out
            .starts
            .entry(key(state))
            .or_insert_with(|| (0, 0, state.clone()));
        if limp_line {
            entry.1 += 1;
        } else {
            entry.0 += 1;
        }
        return;
    }
    let mut actions = Vec::new();
    menus.offer(state, &mut actions);
    let count = if limp_line {
        &mut out.preflop_limp
    } else {
        &mut out.preflop_own
    };
    count.decisions[0] += 1;
    count.actions[0] += actions.len() as u128;
    for action in actions {
        let mut next = state.clone();
        next.apply(action).expect("the menus offer legal actions");
        let limp = !raised && action == Action::Call && seat != state.small_blind_seat();
        let raise = matches!(action, Action::RaiseTo(_));
        walk(&next, menus, limp_line || limp, raised || raise, out);
    }
}

fn line(name: &str, c: &Count, buckets: u128) -> String {
    let per = |s: usize| if s == 0 { 169 } else { buckets };
    let info_sets: u128 = (0..4).map(|s| c.decisions[s] * per(s)).sum();
    let slots: u128 = (0..4).map(|s| c.actions[s] * per(s)).sum();
    let dp: u128 = c.decisions.iter().sum();
    let preflop_slots = c.actions[0] * 169;
    let gb = |b: f64| (b / 1e7).round() / 100.0;
    format!(
        "{{\"layout\":\"{name}\",\"decision_points\":{:?},\"actions\":{:?},\"decision_points_all\":{dp},\
         \"info_sets\":{info_sets},\"slots\":{slots},\"dense_gb\":{},\"full_average_gb\":{},\"strategy_file_gb\":{}}}",
        c.decisions,
        c.actions,
        gb(4.0 * slots as f64 + 8.0 * preflop_slots as f64 + 24.0 * dp as f64),
        gb(12.0 * slots as f64),
        gb(2.0 * slots as f64),
    )
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let players: usize = a.get(1).map_or(6, |x| x.parse().expect("PLAYERS"));
    let stack: u32 = a.get(2).map_or(100, |x| x.parse().expect("STACK_BB"));
    let own = TableMenus::by_name("six-lean").expect("six-lean");
    let everyone = TableMenus {
        limp: Limp::Everyone,
        ..own.clone()
    };
    let root = table_root(players, stack).expect("a table");
    let mut found = Walk::default();
    walk(&root, &everyone, false, false, &mut found);
    // The postflop tree below each flop start (the same menus: after the flop the limp rule
    // plays no part).
    let mut below: HashMap<Key, Count> = HashMap::new();
    for (k, (_, _, state)) in &found.starts {
        below.insert(*k, Count::from_size(&count_table(state, &everyone)));
    }
    let mut own_tree = found.preflop_own;
    let mut full = found.preflop_own;
    full.add(&found.preflop_limp, 1);
    let mut limp_postflop = Count::default();
    let mut merge_limp = Count::default();
    let mut merge_reuse = Count::default();
    let mut merge_all = Count::default();
    for (k, (own_lines, limp_lines, _)) in &found.starts {
        let c = &below[k];
        own_tree.add(c, *own_lines);
        full.add(c, own_lines + limp_lines);
        limp_postflop.add(c, *limp_lines);
        if *limp_lines > 0 {
            merge_limp.add(c, 1);
            if *own_lines == 0 {
                merge_reuse.add(c, 1);
            }
        }
        merge_all.add(c, 1);
    }
    let b = 200;
    println!("{}", line("six_lean", &own_tree, b));
    println!("{}", line("everyone", &full, b));
    let mut base = own_tree;
    base.add(&found.preflop_limp, 1);
    let mut m = base;
    m.add(&merge_limp, 1);
    println!("{}", line("merge_limp_lines", &m, b));
    let mut m = base;
    m.add(&merge_reuse, 1);
    println!("{}", line("merge_reuse", &m, b));
    let mut m = found.preflop_own;
    m.add(&found.preflop_limp, 1);
    m.add(&merge_all, 1);
    println!("{}", line("merge_all", &m, b));
    // Coarse buckets in limp lines after the flop: their slots and sets scaled by K / 200.
    for k in [10u128, 20, 50] {
        let c = |x: &Count, s: usize| (x.decisions[s], x.actions[s]);
        let mut sets = own_tree.decisions[0] * 169 + found.preflop_limp.decisions[0] * 169;
        let mut slots = own_tree.actions[0] * 169 + found.preflop_limp.actions[0] * 169;
        for s in 1..4 {
            sets += c(&own_tree, s).0 * b + c(&limp_postflop, s).0 * k;
            slots += c(&own_tree, s).1 * b + c(&limp_postflop, s).1 * k;
        }
        let dp: u128 = full.decisions.iter().sum();
        let preflop_slots = (own_tree.actions[0] + found.preflop_limp.actions[0]) * 169;
        let gb = |x: f64| (x / 1e7).round() / 100.0;
        println!(
            "{{\"layout\":\"coarse_{k}\",\"decision_points_all\":{dp},\"info_sets\":{sets},\"slots\":{slots},\
             \"dense_gb\":{},\"full_average_gb\":{},\"strategy_file_gb\":{}}}",
            gb(4.0 * slots as f64 + 8.0 * preflop_slots as f64 + 24.0 * dp as f64),
            gb(12.0 * slots as f64),
            gb(2.0 * slots as f64)
        );
    }
    let limp_starts = found.starts.values().filter(|v| v.1 > 0).count();
    let shared = found.starts.values().filter(|v| v.1 > 0 && v.0 > 0).count();
    let limp_lines: u128 = found.starts.values().map(|v| v.1).sum();
    let own_lines: u128 = found.starts.values().map(|v| v.0).sum();
    println!(
        "{{\"flop_starts\":{},\"flop_starts_of_limp_lines\":{limp_starts},\"of_which_six_lean_reaches\":{shared},\
         \"limp_lines_to_the_flop\":{limp_lines},\"six_lean_lines_to_the_flop\":{own_lines}}}",
        found.starts.len()
    );
}
