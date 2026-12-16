//! Counts candidate six-max menus for the second blueprint's design
//! (`docs/research/runs/s1b/blueprint2/DESIGN.md`), with what `table_sizes` doesn't print:
//! opens by seat, any limp rule, actions by street (so slots can be worked out for any
//! bucket count per street), the number of tree nodes at which each street starts (the
//! leaf tables of a depth-limited search are built per node), and the slots a tree would
//! have if postflop trees were shared between preflop lines that reach the same flop
//! start with the same last raiser, or (an estimate) by pot class: who is in, who raised
//! last and how many raises there were, with each class's largest subtree counted once.
//!
//! ```text
//! cargo run --release -p abstract_game --example bp2_sizes -- KEY=VALUE ...
//! ```
//!
//! Keys (lists as in `table_sizes`: levels split by `/`, sizes by `,`; `2.5x` times the
//! bet faced, `0.75` a share of the pot, `a` all-in, `m` the minimum raise, `-` none):
//! `players` (6), `stack` (100), `pre_hu`, `pre_mw`, `flop_hu`, `flop_mw`, `turn_hu`,
//! `turn_mw`, `river_hu`, `river_mw`, `open_sb` and `open_N` for seat N (button 0) for
//! that seat's opens, `limp` (`none`, `sb`, `all`, `merged`), `name`. Unset lists are
//! `six-lean`'s. Prints one JSON line.

use std::collections::{HashMap, HashSet};

use abstract_game::{count_table, table_root, uniform_traversal, Limp, Offers, Size, TableMenus};
use nlhe::{Action, Chips, State, MAX_PLAYERS};

fn sizes(list: &str) -> Vec<Size> {
    if list.is_empty() || list == "-" {
        return vec![];
    }
    list.split(',')
        .map(|x| {
            if x == "a" {
                Size::AllIn
            } else if x == "m" {
                Size::MinRaise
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

type Key = (u8, u8, [Chips; MAX_PLAYERS]);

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
    (state.street().index() as u8, folded, committed)
}

fn in_hand(state: &State) -> usize {
    (0..state.num_players())
        .filter(|&i| !state.is_folded(i))
        .count()
}

/// Below a street start: decision points and actions by street and players in, and the
/// nodes at which each later street starts, by players in.
#[derive(Clone, Copy, Default)]
struct Below {
    decisions: [[u64; MAX_PLAYERS + 1]; 4],
    actions: [[u64; MAX_PLAYERS + 1]; 4],
    starts: [[u64; MAX_PLAYERS + 1]; 4],
}

impl Below {
    fn add(&mut self, o: &Below) {
        for s in 0..4 {
            for k in 0..=MAX_PLAYERS {
                self.decisions[s][k] += o.decisions[s][k];
                self.actions[s][k] += o.actions[s][k];
                self.starts[s][k] += o.starts[s][k];
            }
        }
    }
}

struct Walk<'a> {
    menus: &'a TableMenus,
    memo: HashMap<Key, Below>,
    /// Flop starts reached, with the last preflop raiser (6 for none).
    flop_keys: HashSet<(Key, u8)>,
    /// Flop starts by pot class (folded seats, last raiser, preflop raises capped at 3).
    classes: HashMap<(u8, u8, u8), HashSet<Key>>,
}

impl Walk<'_> {
    fn walk(&mut self, state: &State, raiser: u8, raises: u8) -> Below {
        let mut out = Below::default();
        if state.is_terminal() {
            return out;
        }
        let mut actions = Vec::new();
        self.menus.offer(state, &mut actions);
        let street = state.street().index();
        let players = in_hand(state);
        out.decisions[street][players] += 1;
        out.actions[street][players] += actions.len() as u64;
        for &action in &actions {
            let mut next = state.clone();
            next.apply(action).expect("legal");
            let (raiser, raises) = match (street, action) {
                (0, Action::RaiseTo(_)) => (state.current_player().unwrap() as u8, raises + 1),
                _ => (raiser, raises),
            };
            if next.is_terminal() {
                continue;
            }
            if next.street().index() != street {
                let k = key(&next);
                let n = next.street().index();
                out.starts[n][in_hand(&next)] += 1;
                if n == 1 {
                    self.flop_keys.insert((k, raiser));
                    self.classes
                        .entry((k.1, raiser, raises.min(3)))
                        .or_default()
                        .insert(k);
                }
                let below = match self.memo.get(&k) {
                    Some(b) => *b,
                    None => {
                        let b = self.walk(&next, raiser, raises);
                        self.memo.insert(k, b);
                        b
                    }
                };
                out.add(&below);
            } else {
                let below = self.walk(&next, raiser, raises);
                out.add(&below);
            }
        }
        out
    }
}

fn main() {
    let mut args: HashMap<String, String> = HashMap::new();
    for a in std::env::args().skip(1) {
        let (k, v) = a.split_once('=').expect("KEY=VALUE");
        args.insert(k.to_string(), v.to_string());
    }
    let get = |k: &str, d: &str| args.get(k).cloned().unwrap_or_else(|| d.to_string());
    let players: usize = get("players", "6").parse().unwrap();
    let stack: u32 = get("stack", "100").parse().unwrap();
    let pre = "2.5x,a/3x,a/2.25x,a/a";
    let mut opens: [Option<Vec<Size>>; MAX_PLAYERS] = Default::default();
    opens[1] = Some(sizes(&get("open_sb", "3x,a")));
    for (seat, open) in opens.iter_mut().enumerate() {
        if let Some(v) = args.get(&format!("open_{seat}")) {
            *open = Some(sizes(v));
        }
    }
    let limp = match get("limp", "sb").as_str() {
        "none" => Limp::Nobody,
        "all" => Limp::Everyone,
        "merged" => Limp::Merged,
        _ => Limp::SmallBlind,
    };
    let menus = TableMenus {
        heads_up: [
            levels(&get("pre_hu", pre)),
            levels(&get("flop_hu", "0.33,0.75,1.5,a/0.75,a/a")),
            levels(&get("turn_hu", "0.5,1,1.5,a/0.75,a/a")),
            levels(&get("river_hu", "0.5,1,1.5,a/0.75,a/a")),
        ],
        multiway: [
            levels(&get("pre_mw", pre)),
            levels(&get("flop_mw", "0.5,a/a/-")),
            levels(&get("turn_mw", "0.66,a/a/-")),
            levels(&get("river_mw", "0.66,a/a/-")),
        ],
        opens,
        limp,
    };
    menus.validate().expect("a valid menu");
    let root = table_root(players, stack).expect("a table");
    // `skip=1` leaves out the library's count and the traversal estimate (for trees too
    // large for them here); the walk's counts are the tree's unless limp lines are merged.
    let skip = get("skip", "0") == "1";
    let size = (!skip).then(|| count_table(&root, &menus));
    let traversal: f64 = if skip {
        f64::NAN
    } else {
        (0..players)
            .map(|p| uniform_traversal(&root, &menus, p))
            .sum()
    };
    let mut actions = [0u64; 4];
    if let Some(size) = &size {
        for (s, a) in actions.iter_mut().enumerate() {
            *a = size.actions_by_players[s].iter().map(|&x| x as u64).sum();
        }
    }
    // The walk with start nodes (limp lines not merged: with `merged`, the counts above are
    // the tree's and the walk's are what the tree would be without the merge).
    let mut w = Walk {
        menus: &menus,
        memo: HashMap::new(),
        flop_keys: HashSet::new(),
        classes: HashMap::new(),
    };
    let all = w.walk(&root, MAX_PLAYERS as u8, 0);
    let sum_street = |a: &[[u64; MAX_PLAYERS + 1]; 4], s: usize| -> u64 { a[s].iter().sum() };
    // Postflop shared by (flop start, last raiser): each distinct pair's subtree once.
    let mut shared = Below::default();
    for (k, _) in &w.flop_keys {
        shared.add(&w.memo[k]);
        let players = 6 - k.1.count_ones() as usize;
        shared.starts[1][players] += 1;
    }
    let flop_keys_plain: HashSet<Key> = w.flop_keys.iter().map(|(k, _)| *k).collect();
    // Postflop shared by pot class: each class's largest subtree once (an estimate of a tree
    // whose postflop forgets the preflop sizes, keeping who is in, who raised last and how
    // many raises there were).
    // The same by stack-to-pot ratio at the flop instead of the raise count: classes by who
    // is in, who raised last and the ratio's band (coarse: 6 bands; fine: 13).
    let start = root.starting_stacks()[0] as f64;
    let spr_share = |bands: &[f64]| -> (usize, Below) {
        let mut groups: HashMap<(u8, u8, usize), Vec<Key>> = HashMap::new();
        for (k, raiser) in &w.flop_keys {
            let (_, folded, committed) = k;
            let pot: f64 = committed.iter().map(|&c| c as f64).sum();
            let behind = (0..players)
                .filter(|&i| folded >> i & 1 == 0)
                .map(|i| start - committed[i] as f64)
                .fold(f64::INFINITY, f64::min);
            let band = bands.iter().filter(|&&b| behind / pot > b).count();
            groups.entry((*folded, *raiser, band)).or_default().push(*k);
        }
        let total = |b: &Below| -> u64 { (1..4).map(|s| b.actions[s].iter().sum::<u64>()).sum() };
        let mut out = Below::default();
        for starts in groups.values() {
            let biggest = starts
                .iter()
                .map(|k| w.memo[k])
                .max_by_key(|b| total(b))
                .unwrap();
            out.add(&biggest);
        }
        (groups.len(), out)
    };
    let (spr6_n, spr6) = spr_share(&[1.0, 2.0, 4.0, 8.0, 16.0]);
    let (spr13_n, spr13) = spr_share(&[
        0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 11.0, 16.0, 22.0, 32.0,
    ]);
    let mut by_class = Below::default();
    for starts in w.classes.values() {
        let total = |b: &Below| -> u64 { (1..4).map(|s| sum_street(&b.actions, s)).sum() };
        let biggest = starts
            .iter()
            .map(|k| w.memo[k])
            .max_by_key(|b| total(b))
            .expect("a class has a start");
        by_class.add(&biggest);
    }
    let fmt = |a: &[[u64; MAX_PLAYERS + 1]; 4]| -> String {
        let rows: Vec<String> = a
            .iter()
            .map(|r| {
                let v: Vec<String> = r[2..].iter().map(|x| x.to_string()).collect();
                format!("[{}]", v.join(","))
            })
            .collect();
        format!("[{}]", rows.join(","))
    };
    // The library's counts where it ran, else the walk's.
    let walk_by_street =
        |a: &[[u64; MAX_PLAYERS + 1]; 4]| -> [u64; 4] { [0, 1, 2, 3].map(|s| sum_street(a, s)) };
    let rows = |a: &[[u128; MAX_PLAYERS + 1]; 4]| -> String {
        let rows: Vec<String> = a
            .iter()
            .map(|r| {
                let v: Vec<String> = r[2..].iter().map(|x| x.to_string()).collect();
                format!("[{}]", v.join(","))
            })
            .collect();
        format!("[{}]", rows.join(","))
    };
    let (lib_decisions, lib_by_players, lib_starts) = match &size {
        Some(size) => (
            format!("{:?}", size.tree.decisions),
            rows(&size.actions_by_players),
            fmt(&size.starts),
        ),
        None => {
            actions = walk_by_street(&all.actions);
            (
                format!("{:?}", walk_by_street(&all.decisions)),
                fmt(&all.actions),
                "null".to_string(),
            )
        }
    };
    println!(
        "{{\"name\":\"{}\",\"limp\":\"{}\",\"decisions\":{},\"actions\":{:?},\
         \"actions_by_players\":{},\"distinct_starts\":{},\"nodes_per_iteration_uniform\":{:.1},\
         \"walk_decisions\":[{},{},{},{}],\"walk_actions\":[{},{},{},{}],\
         \"start_nodes\":{},\"flop_start_states\":{},\"flop_start_state_raiser\":{},\
         \"shared_actions\":[{},{},{},{}],\"shared_decisions\":[{},{},{},{}],\
         \"pot_classes\":{},\"class_actions\":[{},{},{},{}],\"class_decisions\":[{},{},{},{}],\
         \"spr6_classes\":{},\"spr6_actions\":[{},{},{},{}],\"spr6_decisions\":[{},{},{},{}],\
         \"spr13_classes\":{},\"spr13_actions\":[{},{},{},{}],\"spr13_decisions\":[{},{},{},{}],\
         \"spr13_turn_starts\":{},\"spr6_turn_starts\":{}}}",
        get("name", "?"),
        get("limp", "sb"),
        lib_decisions,
        actions,
        lib_by_players,
        lib_starts,
        traversal,
        sum_street(&all.decisions, 0),
        sum_street(&all.decisions, 1),
        sum_street(&all.decisions, 2),
        sum_street(&all.decisions, 3),
        sum_street(&all.actions, 0),
        sum_street(&all.actions, 1),
        sum_street(&all.actions, 2),
        sum_street(&all.actions, 3),
        fmt(&all.starts),
        flop_keys_plain.len(),
        w.flop_keys.len(),
        sum_street(&all.actions, 0),
        sum_street(&shared.actions, 1),
        sum_street(&shared.actions, 2),
        sum_street(&shared.actions, 3),
        sum_street(&all.decisions, 0),
        sum_street(&shared.decisions, 1),
        sum_street(&shared.decisions, 2),
        sum_street(&shared.decisions, 3),
        w.classes.len(),
        sum_street(&all.actions, 0),
        sum_street(&by_class.actions, 1),
        sum_street(&by_class.actions, 2),
        sum_street(&by_class.actions, 3),
        sum_street(&all.decisions, 0),
        sum_street(&by_class.decisions, 1),
        sum_street(&by_class.decisions, 2),
        sum_street(&by_class.decisions, 3),
        spr6_n,
        sum_street(&all.actions, 0),
        sum_street(&spr6.actions, 1),
        sum_street(&spr6.actions, 2),
        sum_street(&spr6.actions, 3),
        sum_street(&all.decisions, 0),
        sum_street(&spr6.decisions, 1),
        sum_street(&spr6.decisions, 2),
        sum_street(&spr6.decisions, 3),
        spr13_n,
        sum_street(&all.actions, 0),
        sum_street(&spr13.actions, 1),
        sum_street(&spr13.actions, 2),
        sum_street(&spr13.actions, 3),
        sum_street(&all.decisions, 0),
        sum_street(&spr13.decisions, 1),
        sum_street(&spr13.decisions, 2),
        sum_street(&spr13.decisions, 3),
        fmt(&spr13.starts),
        fmt(&spr6.starts),
    );
}
