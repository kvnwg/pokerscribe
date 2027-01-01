//! The flop solve's cost with the leaf values side by side, on a made-up flop the size of
//! the 200 big blind agent's (`docs/research/experiments.md`, "Phase 7: the leaf tables' layout
//! and f16"): the limped flop at 200 big blinds (the standard menu), `--combos` combos a
//! player, `--buckets` local flop buckets each (by a hash), random leaf values, every pair
//! of continuation choices. Prints each solve's time and a fingerprint of its strategy,
//! picks and exploitability (the same on every machine for the same code), then the cost of
//! reading a flop's leaf tables out of the full tables, f32 and f16.
//!
//! ```text
//! cargo run --release -p search --example leaf_layout -- [--combos 900] [--buckets 170]
//!     [--iterations 400] [--repeats 3] [--threads 4]
//! ```
//!
//! With `--write FILE --nodes N` it writes a table file of `N` turn starts at 200 buckets
//! and 16 lanes (2.56 MB a node; random values) and stops; with `--load FILE --values f32|f16`
//! it loads one and prints the time, the values' bytes and the process's peak memory (run
//! each load in its own process, so the peak is that load's).

use std::collections::HashMap;
use std::time::Instant;

use abstract_game::Menus;
use nlhe::{Action, Config, Deal, State};
use search::cards::{card_mask, combo_cards, mix, NUM_COMBOS};
use search::equity::flop_equity;
use search::flop::{solve_as, Leaf, Problem, Solution, LANES};
use search::leaf::{fnv, Header, LeafTables, LeafValues, Start, BOTH_LANES, FNV_START};
use search::solve::{leaf_table, Play};
use search::street::{Kind, StreetTree};

fn arg<T: std::str::FromStr>(opts: &HashMap<String, String>, k: &str, d: T) -> T {
    opts.get(k).and_then(|v| v.parse().ok()).unwrap_or(d)
}

fn card(s: &str) -> u8 {
    nlhe::parse_card(s).unwrap()
}

/// `n` combos not on the board, chosen by `seed`, sorted.
fn combos(n: usize, seed: u64, dead: u64) -> Vec<usize> {
    let mut all: Vec<(u64, usize)> = (0..NUM_COMBOS)
        .filter(|&i| {
            let [a, b] = combo_cards(i);
            dead & (1 << a | 1 << b) == 0
        })
        .map(|i| (mix(seed ^ i as u64), i))
        .collect();
    all.sort_unstable();
    let mut out: Vec<usize> = all.into_iter().take(n).map(|(_, i)| i).collect();
    out.sort_unstable();
    out
}

/// One table per pair of picks, the values 32-bit floats (as the leaf tables hold them).
fn tables(seed: u64, id: usize, cells: usize, pairs: usize) -> Vec<Vec<f64>> {
    (0..pairs)
        .map(|k| {
            (0..cells)
                .map(|c| {
                    let h = mix(seed ^ mix(((id * 64 + k) * 1_000_003 + c) as u64));
                    ((h >> 40) as f32 / (1u64 << 24) as f32 * 1.6 - 0.3) as f64
                })
                .collect()
        })
        .collect()
}

/// The table leaf of `pairs` (one table per pair of picks).
fn table_leaf(pairs: Vec<Vec<f64>>) -> Leaf {
    Leaf::from_pairs(&pairs)
}

fn fingerprint(s: &Solution) -> String {
    let mut h = FNV_START;
    for row in s.strategy.iter().chain(&s.picks[0]).chain(&s.picks[1]) {
        for x in row {
            h = fnv(h, &x.to_bits().to_le_bytes());
        }
    }
    h = fnv(h, &s.exploitability.to_bits().to_le_bytes());
    format!("{h:016x}")
}

fn main() {
    let all: Vec<String> = std::env::args().skip(1).collect();
    let opts: HashMap<String, String> = all
        .chunks(2)
        .filter_map(|c| Some((c[0].strip_prefix("--")?.to_string(), c.get(1)?.clone())))
        .collect();
    let n: usize = arg(&opts, "combos", 900);
    let nb: usize = arg(&opts, "buckets", 170);
    let iterations: u32 = arg(&opts, "iterations", 400);
    let repeats: usize = arg(&opts, "repeats", 3);
    let threads: usize = arg(&opts, "threads", 4);
    rayon::ThreadPoolBuilder::new()
        .num_threads(threads)
        .build_global()
        .unwrap();
    if let Some(path) = opts.get("write") {
        let nodes: u32 = arg(&opts, "nodes", 400);
        let full = 200usize;
        let header = Header {
            start: Start::Turn,
            nodes: (0..nodes).collect(),
            buckets: full,
            lanes: BOTH_LANES,
            deals: 0,
            seed: 0,
            bias: 5.0,
            prior_deals: 3.0,
            strategy: String::new(),
            strategy_hash: String::new(),
            cell_deals: [0; 3],
            seconds: 0.0,
            rake: None,
            groups: None,
            cells: None,
        };
        let mut f = std::io::BufWriter::new(std::fs::File::create(path).unwrap());
        search::leaf::write_header(&mut f, &header).unwrap();
        let size = BOTH_LANES * full * full;
        for d in 0..nodes as usize {
            let v: Vec<f32> = (0..size)
                .map(|k| {
                    (mix((d * size + k) as u64) >> 40) as f32 / (1u64 << 24) as f32 * 1.6 - 0.3
                })
                .collect();
            search::leaf::write_f32s(&mut f, &v).unwrap();
        }
        std::io::Write::flush(&mut f).unwrap();
        println!(
            "{{\"wrote\": \"{path}\", \"nodes\": {nodes}, \"value_bytes\": {}}}",
            nodes as usize * size * 4
        );
        return;
    }
    if let Some(path) = opts.get("load") {
        let values =
            LeafValues::named(opts.get("values").map_or("f32", |v| v)).expect("f32 or f16");
        let before = blueprint::peak_resident_bytes().unwrap_or(0);
        let t = Instant::now();
        let lt = LeafTables::load_as(std::path::Path::new(path), values).unwrap();
        println!(
            "{{\"load\": \"{path}\", \"values\": \"{}\", \"seconds\": {:.2}, \"value_bytes\": {}, \"peak_resident_bytes_before\": {before}, \"peak_resident_bytes\": {}}}",
            values.name(),
            t.elapsed().as_secs_f64(),
            lt.value_bytes(),
            blueprint::peak_resident_bytes().unwrap_or(0)
        );
        return;
    }

    let flop = [card("Kh"), card("7d"), card("2c")];
    let dead = card_mask(&flop);
    let config = Config::new(&[20_000, 20_000], 50, 100, 0, 0).unwrap();
    let deal = Deal::new(
        &[[card("As"), card("Ad")], [card("9c"), card("8c")]],
        [card("Kh"), card("7d"), card("2c"), card("Js"), card("4h")],
    )
    .unwrap();
    let mut start = State::new(&config, deal).unwrap();
    for a in [Action::Call, Action::Check] {
        start.apply(a).unwrap();
    }
    let tree = StreetTree::build(&start, &Menus::standard(), &[]);
    let ends = tree
        .nodes
        .iter()
        .filter(|n| matches!(n.kind, Kind::End))
        .count();
    let combos = [combos(n, 3, dead), combos(n, 4, dead)];
    let t0 = Instant::now();
    let equity = flop_equity(&flop, [&combos[0], &combos[1]]);
    let equity_ms = t0.elapsed().as_secs_f64() * 1000.0;
    let buckets = [0, 1].map(|q: usize| {
        combos[q]
            .iter()
            .map(|&i| (mix(i as u64 ^ 0xb0c ^ (q as u64) << 30) % nb as u64) as u32)
            .collect::<Vec<_>>()
    });
    let weights = [0, 1].map(|q: usize| {
        (0..n)
            .map(|i| 0.05 + (mix(i as u64 ^ (q as u64) << 20) % 1000) as f64 / 1050.0)
            .collect::<Vec<f64>>()
    });
    println!(
        "{{\"tree_nodes\": {}, \"table_leaves\": {ends}, \"combos\": {n}, \"buckets\": {nb}, \"threads\": {threads}, \"equity_ms\": {equity_ms:.0}}}",
        tree.nodes.len()
    );
    for (name, choices) in [("opponent", [1, LANES]), ("both", [LANES, LANES])] {
        let pairs = choices[0] * choices[1];
        let leaves: Vec<Leaf> = tree
            .nodes
            .iter()
            .enumerate()
            .map(|(id, node)| match node.kind {
                Kind::End => table_leaf(tables(11, id, nb * nb, pairs)),
                _ => Leaf::None,
            })
            .collect();
        let problem = Problem {
            tree: &tree,
            combos: combos.clone(),
            weights: weights.clone(),
            pot: 200.0,
            equity: &equity,
            leaves,
            buckets: buckets.clone(),
            num_buckets: [nb, nb],
            choices,
            frozen: Vec::new(),
            restricted: Vec::new(),
            beside: None,
            net: None,
            rake: subgame::Rake::NONE,
            ip_tables: Vec::new(),
            barred: Vec::new(),
            plays_on: [0.0; 2],
            goes_on: Vec::new(),
        };
        let mut ms = Vec::new();
        let mut print = String::new();
        for _ in 0..repeats {
            let s = solve_as(&problem, 0.0, iterations, threads > 1, Play::Average);
            ms.push(s.elapsed_ms);
            print = format!(
                "\"iterations\": {}, \"exploitability\": {:e}, \"fingerprint\": \"{}\"",
                s.iterations,
                s.exploitability,
                fingerprint(&s)
            );
        }
        ms.sort_by(|a, b| a.partial_cmp(b).unwrap());
        println!(
            "{{\"leaf_choice\": \"{name}\", \"solve_ms_min\": {:.0}, \"solve_ms_median\": {:.0}, {print}}}",
            ms[0],
            ms[ms.len() / 2]
        );
    }

    // Reading a flop's tables out of 200-bucket, 16-lane tables: `ends` nodes, every pair.
    let full = 200usize;
    let nodes: Vec<u32> = (0..ends as u32).collect();
    let values: Vec<f32> = (0..nodes.len() * BOTH_LANES * full * full)
        .map(|k| (mix(k as u64) >> 40) as f32 / (1u64 << 24) as f32 * 1.6 - 0.3)
        .collect();
    let header = Header {
        start: Start::Turn,
        nodes: nodes.clone(),
        buckets: full,
        lanes: BOTH_LANES,
        deals: 0,
        seed: 0,
        bias: 5.0,
        prior_deals: 3.0,
        strategy: String::new(),
        strategy_hash: String::new(),
        cell_deals: [0; 3],
        seconds: 0.0,
        rake: None,
        groups: None,
        cells: None,
    };
    let global = [0, 1].map(|q: usize| {
        let mut g: Vec<u64> = (0..full as u64)
            .filter(|b| mix(b ^ q as u64) % 200 < nb as u64)
            .collect();
        g.rotate_left(q * 7);
        g
    });
    let choices = [LANES, LANES];
    // As before the layout changed: each pair's lane read alone from `[node][lane][bb][sb]`.
    let by_lane = |d: u32| -> Vec<Vec<f64>> {
        let size = full * full;
        let mut qs = Vec::new();
        for c0 in 0..choices[0] {
            for c1 in 0..choices[1] {
                let lane = search::leaf::lane_of(BOTH_LANES, c1, c0).unwrap();
                let t = &values[(d as usize * BOTH_LANES + lane) * size..][..size];
                let mut q = vec![0.0; global[0].len() * global[1].len()];
                for (i, &go) in global[0].iter().enumerate() {
                    for (j, &gi) in global[1].iter().enumerate() {
                        q[i * global[1].len() + j] = t[go as usize * full + gi as usize] as f64;
                    }
                }
                qs.push(q);
            }
        }
        qs
    };
    let time = |f: &dyn Fn() -> usize| {
        let mut best = f64::MAX;
        let mut sink = 0;
        for _ in 0..repeats.max(1) {
            let t = Instant::now();
            sink += f();
            best = best.min(t.elapsed().as_secs_f64() * 1000.0);
        }
        (best, sink)
    };
    let (old_ms, _) = time(&|| nodes.iter().map(|&d| by_lane(d).len()).sum());
    let mut report = format!(
        "{{\"read_a_flop_of_tables\": {{\"nodes\": {}, \"local_buckets\": [{}, {}], \"by_lane_f64_ms\": {old_ms:.1}",
        nodes.len(),
        global[0].len(),
        global[1].len()
    );
    let f32_tables = LeafTables::new(header, values.clone());
    for precision in [LeafValues::F32, LeafValues::F16] {
        let lt = f32_tables.to_precision(precision);
        let (ms, _) = time(&|| {
            nodes
                .iter()
                .map(|&d| leaf_table(&lt, d, &global, choices).unwrap().len())
                .sum()
        });
        report += &format!(
            ", \"side_by_side_{}_ms\": {ms:.1}, \"{}_table_bytes\": {}",
            precision.name(),
            precision.name(),
            lt.value_bytes()
        );
    }
    println!("{report}}}}}");
}
