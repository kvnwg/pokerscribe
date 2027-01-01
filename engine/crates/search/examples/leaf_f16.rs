//! What f16 leaf values change (`docs/research/experiments.md`, "Phase 7: the leaf tables'
//! layout and f16"), on small cases, f16 against f32:
//!
//! 1. **A flop solve the size of the 200 big blind agent's** (the made-up flop of the
//!    `leaf_layout` example, every pair of choices): the leaf values rounded to f16, and for
//!    scale the same values with Monte Carlo noise of `--noise` (the build's own error, about
//!    0.02 of the pot a cell at 200 big blinds); the strategies' differences and the
//!    exploitability of each solve's strategy in the f32 game.
//! 2. **The agent on a small trained blueprint** (20 big blinds, the 9 hand categories a
//!    street, as `tests/agent.rs`, 16 lanes): the tables' rounding error and, for scale, the
//!    difference between two builds on other seeds; the f16 agent's probabilities at every
//!    decision of the f32 agent in `--hands` hands; and a duplicate match of the two with
//!    shared randomness (`--deals`).
//!
//! ```text
//! cargo run --release -p search --example leaf_f16 -- [--combos 900] [--buckets 170]
//!     [--iterations 400] [--noise 0.02] [--hands 300] [--deals 2000] [--leaf-deals 200000]
//! ```

use std::collections::HashMap;
use std::sync::Arc;

use abstract_game::{preflop_class, AbstractGame, Bucketer, Card, GameConfig, Menus, Street};
use blueprint::{Blueprint, StrategyFile};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver as _};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal, State};
use search::cards::{card_mask, combo_cards, mix, NUM_COMBOS};
use search::equity::flop_equity;
use search::flop::{solve_as, Leaf, Problem, Sigma, Solution, Solver, LANES};
use search::leaf::{build, BuildConfig, LeafValues, Start, BOTH_LANES};
use search::runs::{head_to_head_with, play_hands, Side};
use search::solve::{LeafChoice, Play};
use search::street::{Kind, StreetTree};
use search::{SearchAgent, Settings};

fn arg<T: std::str::FromStr>(opts: &HashMap<String, String>, k: &str, d: T) -> T {
    opts.get(k).and_then(|v| v.parse().ok()).unwrap_or(d)
}

fn card(s: &str) -> u8 {
    nlhe::parse_card(s).unwrap()
}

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

/// A normal draw from two uniform ones (Box and Muller).
fn normal(k: u64) -> f64 {
    let u = ((mix(k) >> 11) as f64 + 0.5) / (1u64 << 53) as f64;
    let v = ((mix(k ^ 0x5eed) >> 11) as f64 + 0.5) / (1u64 << 53) as f64;
    (-2.0 * u.ln()).sqrt() * (std::f64::consts::TAU * v).cos()
}

/// Strategy differences between two solves: the largest and the mean over every
/// probability (decisions and picks), and the largest total variation of a combo's row.
fn differences(a: &Solution, b: &Solution) -> (f64, f64, f64) {
    let (mut max, mut sum, mut count, mut tv) = (0f64, 0f64, 0usize, 0f64);
    let rows = a
        .strategy
        .iter()
        .zip(&b.strategy)
        .chain(a.picks[0].iter().zip(&b.picks[0]))
        .chain(a.picks[1].iter().zip(&b.picks[1]));
    for (x, y) in rows {
        for (u, v) in x.iter().zip(y) {
            let d = (u - v).abs();
            max = max.max(d);
            sum += d;
            count += 1;
        }
    }
    // Rows by node: each combo's total variation needs the node's actions; the picks are
    // four a combo.
    for (x, y) in a.picks[0]
        .iter()
        .zip(&b.picks[0])
        .chain(a.picks[1].iter().zip(&b.picks[1]))
    {
        for (r, s) in x.chunks(LANES).zip(y.chunks(LANES)) {
            let d: f64 = r.iter().zip(s).map(|(u, v)| (u - v).abs()).sum::<f64>() / 2.0;
            tv = tv.max(d);
        }
    }
    (max, sum / count.max(1) as f64, tv)
}

fn solve_level(opts: &HashMap<String, String>) {
    let n: usize = arg(opts, "combos", 900);
    let nb: usize = arg(opts, "buckets", 170);
    let iterations: u32 = arg(opts, "iterations", 400);
    let noise: f64 = arg(opts, "noise", 0.02);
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
    let combos = [combos(n, 3, dead), combos(n, 4, dead)];
    let equity = flop_equity(&flop, [&combos[0], &combos[1]]);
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
    // A bucket's mean equity against the other's, so the values look like pot shares.
    let mut bucket_eq = vec![0f64; nb * nb];
    let mut bucket_n = vec![0f64; nb * nb];
    for (i, &bi) in buckets[0].iter().enumerate() {
        for (j, &bj) in buckets[1].iter().enumerate() {
            let w = equity.w[i * combos[1].len() + j] as f64;
            if w != 0.0 {
                bucket_eq[bi as usize * nb + bj as usize] += w;
                bucket_n[bi as usize * nb + bj as usize] += 1.0;
            }
        }
    }
    let pairs = LANES * LANES;
    for (model, value) in [
        (
            "random",
            &(|id: usize, cell: usize, pair: usize| {
                let h = mix(11 ^ mix(((id * 64 + pair) * 1_000_003 + cell) as u64));
                (h >> 40) as f32 as f64 / (1u64 << 24) as f64 * 1.6 - 0.3
            }) as &dyn Fn(usize, usize, usize) -> f64,
        ),
        ("equity", &|id: usize, cell: usize, pair: usize| {
            let e = if bucket_n[cell] > 0.0 {
                bucket_eq[cell] / bucket_n[cell]
            } else {
                0.5
            };
            let (c0, c1) = (pair / LANES, pair % LANES);
            // The continuations move the share a little, more for the biased ones.
            let bias =
                0.04 * (c0 as f64 - 1.5) - 0.03 * (c1 as f64 - 1.5) + 0.02 * ((c0 * c1) % 3) as f64;
            e + bias + 0.05 * normal(((id * 64 + pair) * 1_000_003 + cell) as u64)
        }),
    ] {
        let make = |round: &dyn Fn(f64, u64) -> f32| -> Vec<Leaf> {
            tree.nodes
                .iter()
                .enumerate()
                .map(|(id, node)| match node.kind {
                    Kind::End => Leaf::Table(
                        (0..nb * nb * pairs)
                            .map(|k| {
                                let (cell, pair) = (k / pairs, k % pairs);
                                round(value(id, cell, pair), (id * 7_000_003 + k) as u64)
                            })
                            .collect(),
                    ),
                    _ => Leaf::None,
                })
                .collect()
        };
        let problem = |leaves: Vec<Leaf>| Problem {
            tree: &tree,
            combos: combos.clone(),
            weights: weights.clone(),
            pot: 200.0,
            equity: &equity,
            leaves,
            buckets: buckets.clone(),
            num_buckets: [nb, nb],
            choices: [LANES, LANES],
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
        let exact = problem(make(&|v, _| v as f32));
        let half = problem(make(&|v, _| search::leaf::round_f16(v as f32)));
        let noisy = problem(make(&|v, k| (v + noise * normal(k ^ 0xabc)) as f32));
        // The table differences.
        let (mut max_e, mut sum_e, mut cnt) = (0f64, 0f64, 0usize);
        for (a, b) in exact.leaves.iter().zip(&half.leaves) {
            if let (Leaf::Table(a), Leaf::Table(b)) = (a, b) {
                for (x, y) in a.iter().zip(b) {
                    let d = (*x as f64 - *y as f64).abs();
                    max_e = max_e.max(d);
                    sum_e += d;
                    cnt += 1;
                }
            }
        }
        let base = solve_as(&exact, 0.0, iterations, true, Play::Average);
        let mut judge = Solver::new(&exact);
        judge.parallel = true;
        let mut in_exact = |s: &Solution| {
            judge.exploitability_of(&Sigma {
                node: s.strategy.clone(),
                leaf: s.picks.clone(),
            })
        };
        let base_e = in_exact(&base);
        for (what, p) in [("f16", &half), ("noise", &noisy)] {
            let s = solve_as(p, 0.0, iterations, true, Play::Average);
            let (max, mean, tv) = differences(&base, &s);
            println!(
                "{{\"solve\": \"200bb-size flop\", \"values\": \"{model}\", \"against_f32\": \"{what}\", \"iterations\": {iterations}, \"table_max_abs_error\": {}, \"table_mean_abs_error\": {}, \"strategy_max_abs_diff\": {max:.3e}, \"strategy_mean_abs_diff\": {mean:.3e}, \"pick_max_total_variation\": {tv:.3e}, \"exploitability_f32_solve\": {base_e:.6e}, \"exploitability_in_f32_game\": {:.6e}}}",
                if what == "f16" { format!("{max_e:.3e}") } else { format!("{:.3e}", noise * 4.0) },
                if what == "f16" { format!("{:.3e}", sum_e / cnt as f64) } else { format!("{:.3e}", noise * 0.798) },
                in_exact(&s)
            );
        }
    }
}

/// The 169 starting hands, then the category of the best hand (9 buckets a street).
#[derive(Clone, Copy, Debug, Default)]
struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            9
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards).category() as u64
    }
}

fn agent_level(opts: &HashMap<String, String>) {
    let hands: u64 = arg(opts, "hands", 300);
    let deals: u64 = arg(opts, "deals", 2000);
    let leaf_deals: u64 = arg(opts, "leaf-deals", 200_000);
    let game = AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap();
    let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 7));
    solver.run(3_000);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let config = solver.game().config().clone();
    let bp = Arc::new(Blueprint::new(AbstractGame::new(config, Category).unwrap(), file).unwrap());
    let strategy = std::env::current_exe().unwrap(); // any file: only hashed
    let tables = |seed: u64| {
        let config = BuildConfig {
            start: Start::Turn,
            deals: leaf_deals,
            seed,
            block: 1 << 14,
            lanes: BOTH_LANES,
            rake: Default::default(),
        };
        build(&bp, &strategy, &config, |_| {}).unwrap()
    };
    let exact = tables(3);
    let other = tables(4);
    let half = exact.to_precision(LeafValues::F16);
    let (a, b, c) = (exact.file_values(), half.file_values(), other.file_values());
    let stats = |x: &[f32], y: &[f32]| {
        let d: Vec<f64> = x
            .iter()
            .zip(y)
            .map(|(u, v)| (*u as f64 - *v as f64).abs())
            .collect();
        let max = d.iter().cloned().fold(0.0, f64::max);
        (max, d.iter().sum::<f64>() / d.len() as f64)
    };
    let (rmax, rmean) = stats(&a, &b);
    let (smax, smean) = stats(&a, &c);
    let range = a
        .iter()
        .fold((f32::MAX, f32::MIN), |(lo, hi), &x| (lo.min(x), hi.max(x)));
    println!(
        "{{\"tables\": \"20bb, 9 buckets, 16 lanes, {leaf_deals} deals\", \"values\": {}, \"range\": [{}, {}], \"f16_max_abs_error\": {rmax:.3e}, \"f16_mean_abs_error\": {rmean:.3e}, \"another_seed_max_abs_diff\": {smax:.3e}, \"another_seed_mean_abs_diff\": {smean:.3e}, \"bytes_f32\": {}, \"bytes_f16\": {}}}",
        a.len(),
        range.0,
        range.1,
        exact.value_bytes(),
        half.value_bytes()
    );
    let settings = |values: LeafValues| Settings {
        flop_iterations: 200,
        turn_iterations: 60,
        river_iterations: 200,
        prune: 0.01,
        leaf_choice: LeafChoice::Both,
        leaf_values: values,
        ..Settings::default()
    };
    let f32_agent = SearchAgent::new(
        Arc::clone(&bp),
        Some(Arc::new(exact)),
        settings(LeafValues::F32),
    );
    let f16_agent = SearchAgent::new(
        Arc::clone(&bp),
        Some(Arc::new(half)),
        settings(LeafValues::F16),
    );
    let (mut n, mut flop_n, mut tv_max, mut tv_sum, mut argmax_differs) =
        (0u64, 0u64, 0f64, 0f64, 0u64);
    let (mut flop_tv_sum, mut flop_tv_max) = (0f64, 0f64);
    play_hands(&f32_agent, hands, 9101, |state, seat, _| {
        if state.street() == nlhe::Street::Preflop {
            return;
        }
        let public = PublicState::new(state);
        let hole = state.hole_cards(seat);
        let (mut p, mut q) = (ActionProbs::new(), ActionProbs::new());
        f32_agent.action_probs(&public, hole, &mut p);
        f16_agent.action_probs(&public, hole, &mut q);
        let tv: f64 = p
            .as_slice()
            .iter()
            .map(|&(a, x)| {
                let y = q
                    .as_slice()
                    .iter()
                    .find(|(b, _)| *b == a)
                    .map_or(0.0, |&(_, y)| y);
                (x - y).abs()
            })
            .sum::<f64>()
            / 2.0;
        let best = |r: &ActionProbs| {
            r.as_slice()
                .iter()
                .fold(
                    (None, -1.0),
                    |(ba, bp), &(a, x)| if x > bp { (Some(a), x) } else { (ba, bp) },
                )
                .0
        };
        n += 1;
        tv_sum += tv;
        tv_max = tv_max.max(tv);
        if best(&p) != best(&q) {
            argmax_differs += 1;
        }
        if state.street() == nlhe::Street::Flop {
            flop_n += 1;
            flop_tv_sum += tv;
            flop_tv_max = flop_tv_max.max(tv);
        }
    });
    println!(
        "{{\"agent\": \"20bb small blueprint, both choose\", \"hands\": {hands}, \"postflop_decisions\": {n}, \"flop_decisions\": {flop_n}, \"total_variation_mean\": {:.3e}, \"total_variation_max\": {tv_max:.3e}, \"flop_total_variation_mean\": {:.3e}, \"flop_total_variation_max\": {flop_tv_max:.3e}, \"most_likely_action_differs\": {argmax_differs}}}",
        tv_sum / n.max(1) as f64,
        flop_tv_sum / flop_n.max(1) as f64
    );
    let stack = bp.game().config().stack;
    let report = head_to_head_with(
        Side {
            name: "search-f16",
            strategy: Arc::new(f16_agent),
            answers: false,
        },
        Side {
            name: "search-f32",
            strategy: Arc::new(f32_agent),
            answers: false,
        },
        stack,
        deals,
        9201,
        0,
        true,
    )
    .unwrap();
    println!("{}", report.summary());
}

fn main() {
    let all: Vec<String> = std::env::args().skip(1).collect();
    let opts: HashMap<String, String> = all
        .chunks(2)
        .filter_map(|c| Some((c[0].strip_prefix("--")?.to_string(), c.get(1)?.clone())))
        .collect();
    let threads: usize = arg(&opts, "threads", 4);
    rayon::ThreadPoolBuilder::new()
        .num_threads(threads)
        .build_global()
        .unwrap();
    if opts.get("part").map_or(true, |p| p == "solve") {
        solve_level(&opts);
    }
    if opts.get("part").map_or(true, |p| p == "agent") {
        agent_level(&opts);
    }
}
