//! Which preflop lines `Limp::Merged` puts together, and what keeping them apart would cost
//! (`docs/research/runs/s1b/blueprint2/route_l/diagnosis/`). Counted without building a
//! tree; not used by training or play.
//!
//! ```text
//! cargo run --release -p abstract_game --example limp_merge_lines -- [PLAYERS STACK_BB MENU]
//! ```
//!
//! It walks every preflop line of `MENU` (default `six-lean`) with every seat allowed to limp,
//! as `Limp::Merged` and `Limp::Everyone` build it, and marks the lines `Limp::Merged` shares:
//! those with a limp the small-blind rule doesn't allow (a call of the big blind, before any
//! raise, by a seat other than the small blind). Each such line that reaches the flop is keyed
//! as `Limp::Merged` keys it (who has folded and what each seat has put in), and the lines
//! that share a key are counted:
//!
//! - one JSON line `"kind": "merges"` by line type (`limped`: nobody raised before the flop;
//!   `limp-raised`: a raise after the limp) and players at the flop: flop starts, lines, flop
//!   starts reached by more than one line, the lines that reach them, and the most lines at one
//!   flop start;
//! - one JSON line `"kind": "layout"` for each way of keying the limp lines' postflop trees:
//!   `merged` (today's key), `merged+raiser` (the seat of the last raise before the flop added),
//!   `merged+limpers` (the seats that limped added), `merged+raiser+limpers`,
//!   `merged+raisers+limpers` (every seat that raised as well), and `everyone` (no sharing:
//!   every line its own postflop tree). Each gives the
//!   postflop trees of the limp lines, the whole tree's regret slots at 200 buckets after the
//!   flop (169 before) with the menu's own lines and every preflop decision, and the memory of
//!   the full average (12 bytes a slot) and of a strategy file (2 bytes a slot), as
//!   `limp_merge_sizes` counts them.

use std::collections::{HashMap, HashSet};

use abstract_game::{count_table, table_root, Limp, Offers, TableMenus};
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

/// A preflop line as it stands while walking.
#[derive(Clone, Copy, Default)]
struct Line {
    /// A limp the small-blind rule doesn't allow (the lines `Limp::Merged` shares).
    limp: bool,
    raised: bool,
    /// Seats that limped (the small blind's complete included), a bit each.
    limpers: u8,
    /// The seat of the last raise, if any.
    raiser: Option<u8>,
    /// Seats that raised, a bit each.
    raisers: u8,
}

/// One limp line at its flop start.
struct Reached {
    line: Line,
    id: u64,
}

#[derive(Default)]
struct Walk {
    preflop_decisions: u128,
    preflop_actions: u128,
    /// Flop starts of the menu's own lines (no limp the small-blind rule forbids).
    own: HashMap<Key, (u128, State)>,
    /// Flop starts of limp lines, with every line that reaches them.
    limp: HashMap<Key, (Vec<Reached>, State)>,
    lines: u64,
}

fn walk(state: &State, menus: &TableMenus, line: Line, out: &mut Walk) {
    let Some(seat) = state.current_player() else {
        return;
    };
    if state.street() != Street::Preflop {
        if line.limp {
            out.lines += 1;
            let id = out.lines;
            out.limp
                .entry(key(state))
                .or_insert_with(|| (Vec::new(), state.clone()))
                .0
                .push(Reached { line, id });
        } else {
            out.own
                .entry(key(state))
                .or_insert_with(|| (0, state.clone()))
                .0 += 1;
        }
        return;
    }
    let mut actions = Vec::new();
    menus.offer(state, &mut actions);
    out.preflop_decisions += 1;
    out.preflop_actions += actions.len() as u128;
    for action in actions {
        let mut next = state.clone();
        next.apply(action).expect("the menus offer legal actions");
        let call_unraised = !line.raised && action == Action::Call;
        let next_line = Line {
            limp: line.limp || (call_unraised && seat != state.small_blind_seat()),
            raised: line.raised || matches!(action, Action::RaiseTo(_)),
            limpers: line.limpers | if call_unraised { 1 << seat } else { 0 },
            raiser: if matches!(action, Action::RaiseTo(_)) {
                Some(seat as u8)
            } else {
                line.raiser
            },
            raisers: line.raisers
                | if matches!(action, Action::RaiseTo(_)) {
                    1 << seat
                } else {
                    0
                },
        };
        walk(&next, menus, next_line, out);
    }
}

fn players_in(state: &State) -> usize {
    (0..state.num_players())
        .filter(|&i| !state.is_folded(i))
        .count()
}

/// Slots (actions) and decision points of the postflop tree below a flop start.
fn below(state: &State, menus: &TableMenus) -> ([u128; 4], [u128; 4]) {
    let size = count_table(state, menus);
    (size.tree.decisions, size.tree.actions)
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let players: usize = a.get(1).map_or(6, |x| x.parse().expect("PLAYERS"));
    let stack: u32 = a.get(2).map_or(100, |x| x.parse().expect("STACK_BB"));
    let menu = a.get(3).map_or("six-lean", |s| s.as_str());
    let own = TableMenus::by_name(menu).expect("a table menu");
    let everyone = TableMenus {
        limp: Limp::Everyone,
        ..own.clone()
    };
    let root = table_root(players, stack).expect("a table");
    let mut found = Walk::default();
    walk(&root, &everyone, Line::default(), &mut found);

    // What Limp::Merged shares, by line type and players at the flop.
    let mut groups: Vec<(&str, usize)> = Vec::new();
    for kind in ["limped", "limp-raised"] {
        for p in 2..=players {
            groups.push((kind, p));
        }
    }
    for (kind, p) in &groups {
        let raised = *kind == "limp-raised";
        let mut starts = 0u64;
        let mut lines = 0u64;
        let mut shared_starts = 0u64;
        let mut shared_lines = 0u64;
        let mut most = 0usize;
        for (reached, state) in found.limp.values() {
            if players_in(state) != *p {
                continue;
            }
            // A flop start is limped or limp-raised as a whole: the chips each seat has put
            // in say whether anyone raised.
            let these: Vec<&Reached> = reached.iter().filter(|r| r.line.raised == raised).collect();
            assert!(
                these.is_empty() || these.len() == reached.len(),
                "a flop start reached by both limped and limp-raised lines"
            );
            if these.is_empty() {
                continue;
            }
            starts += 1;
            lines += these.len() as u64;
            if these.len() > 1 {
                shared_starts += 1;
                shared_lines += these.len() as u64;
            }
            most = most.max(these.len());
        }
        println!(
            "{{\"kind\":\"merges\",\"line\":\"{kind}\",\"players_at_flop\":{p},\"flop_starts\":{starts},\
             \"lines\":{lines},\"flop_starts_shared\":{shared_starts},\"lines_sharing\":{shared_lines},\
             \"most_lines_at_one_start\":{most}}}"
        );
    }

    // The layouts: how many postflop trees the limp lines get under each key.
    let mut cache: HashMap<Key, ([u128; 4], [u128; 4])> = HashMap::new();
    let mut size_of =
        |k: &Key, state: &State| *cache.entry(*k).or_insert_with(|| below(state, &everyone));
    // The menu's own lines: one postflop tree per line, as the menu's tree has.
    let mut own_slots = [0u128; 4];
    let mut own_points = [0u128; 4];
    let own_starts: Vec<(Key, u128, State)> = found
        .own
        .iter()
        .map(|(k, (n, s))| (*k, *n, s.clone()))
        .collect();
    for (k, n, s) in &own_starts {
        let (d, act) = size_of(k, s);
        for st in 1..4 {
            own_slots[st] += act[st] * n;
            own_points[st] += d[st] * n;
        }
    }
    let limp_starts: Vec<(Key, Vec<(Line, u64)>, State)> = found
        .limp
        .iter()
        .map(|(k, (r, s))| (*k, r.iter().map(|x| (x.line, x.id)).collect(), s.clone()))
        .collect();
    type Sub = (Option<u8>, u8, u8, u64);
    let layouts: [(&str, fn(&Line, u64) -> Sub); 6] = [
        ("merged", |_, _| (None, 0, 0, 0)),
        ("merged+raiser", |l, _| (l.raiser, 0, 0, 0)),
        ("merged+limpers", |l, _| (None, l.limpers, 0, 0)),
        ("merged+raiser+limpers", |l, _| (l.raiser, l.limpers, 0, 0)),
        ("merged+raisers+limpers", |l, _| {
            (l.raiser, l.limpers, l.raisers, 0)
        }),
        ("everyone", |_, id| (None, 0, 0, id)),
    ];
    for (name, sub) in layouts {
        let mut trees = 0u128;
        let mut slots = own_slots;
        let mut points = own_points;
        let mut trees_by_kind = [0u128; 2];
        for (k, reached, s) in &limp_starts {
            let distinct: HashSet<Sub> = reached.iter().map(|(l, id)| sub(l, *id)).collect();
            let n = distinct.len() as u128;
            trees += n;
            trees_by_kind[reached[0].0.raised as usize] += n;
            let (d, act) = size_of(k, s);
            for st in 1..4 {
                slots[st] += act[st] * n;
                points[st] += d[st] * n;
            }
        }
        let b = 200u128;
        let preflop_slots = found.preflop_actions * 169;
        let post_slots: u128 = (1..4).map(|st| slots[st] * b).sum();
        let all_slots = preflop_slots + post_slots;
        let gb = |x: f64| (x / 1e7).round() / 100.0;
        println!(
            "{{\"kind\":\"layout\",\"layout\":\"{name}\",\"limp_postflop_trees\":{trees},\
             \"limped_trees\":{},\"limp_raised_trees\":{},\"slots_k200\":{all_slots},\
             \"full_average_gb\":{},\"strategy_file_gb\":{}}}",
            trees_by_kind[0],
            trees_by_kind[1],
            gb(12.0 * all_slots as f64),
            gb(2.0 * all_slots as f64),
        );
    }
    let own_lines: u128 = found.own.values().map(|v| v.0).sum();
    println!(
        "{{\"kind\":\"totals\",\"menu\":\"{menu}\",\"players\":{players},\"stack_bb\":{stack},\
         \"preflop_decisions\":{},\"own_lines_to_the_flop\":{own_lines},\"own_flop_starts\":{},\
         \"limp_lines_to_the_flop\":{},\"limp_flop_starts\":{}}}",
        found.preflop_decisions,
        found.own.len(),
        found.lines,
        found.limp.len()
    );
}
