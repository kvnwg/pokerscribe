//! LAB: ways to get the leaf values of a searched flop in a pot of two, side by side
//! (`docs/research/runs/search_road/README.md`, step 1).
//!
//! leaf_ways count --file F --tables DIR
//!     how many starts of the turn with two players the file's tree has, how many of them the training ever
//!     reached, and what tables for them weigh
//! leaf_ways compare --file F --tables DIR --spots N --seed S --ways a,b,... --out LINES.jsonl
//!     real flops of two from play among copies. Each way gives its leaf values, the flop is solved on
//!     them, and the answer is judged on the same flop with values worked out for every pair of hands
//!     (`--truth RUNOUTS`): how much a best reply wins from it, in % of the pot.
//!
//! A way: `equity` (checked down), `table:DEALS` (today's tables, DEALS a cell of two flop groups), `cells:DIR:DEALS` (the
//! same with other flop groups), `live:RUNOUTS:PARTNERS` (on the spot, the file's flop groups; `:s60` or `:c60` after it makes 60
//! groups for the one flop, by spread or by cards), and with `:one` or
//! `:opp` at the end nobody, or only the other player, picks a version. `file` is the file's own flop. `:final` after a `live` way
//! plays the last iteration instead of the average. `yard:end|cut:MS:last|average`: the yardstick's own solver
//! (`search::yardstick`, `docs/research/runs/pluribus_yardstick/`) for that long, to the end of the hand or to the turn card; the
//! versions after its flop are then the best ones for it, since its own play goes on otherwise.
use std::collections::{BTreeMap, HashMap};
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use abstract_game::Bucketer;
use blueprint::{Buckets, TableBlueprint};
use lbr::PublicState;
use nlhe::{State, Street};
use rayon::prelude::*;
use search::cards::{card_mask, combo_cards};
use search::equity::flop_equity;
use search::flop::{solve_until, Leaf, Problem, Sigma, Solver};
use search::leaf::{build_part, BuildConfig, LeafGame, Start};
use search::live::{Alike, Draw, Rest, Runouts};
use search::quality::hands::file_probs;
use search::quality::spots::{collect, Spot, SpotKind};
use search::six::{Search6, SixSettings};
use search::solve::live_combos;
use search::street::{pot_seats, Kind, StreetTree};
use search::table_leaf::TableLeaves;
use search::solve::Play;
use search::{Cells, Load};
use serde_json::json;

type File = Arc<TableBlueprint<Arc<Buckets>>>;

fn options() -> (String, HashMap<String, String>) {
    let mut it = std::env::args().skip(1);
    let command = it.next().expect("count or compare");
    let mut opts = HashMap::new();
    while let Some(k) = it.next() {
        opts.insert(k.trim_start_matches("--").to_string(), it.next().expect("a value"));
    }
    (command, opts)
}

fn main() {
    let (command, o) = options();
    let (file, dir) = (PathBuf::from(&o["file"]), PathBuf::from(&o["tables"]));
    let read = blueprint::ReadRules::parse("never-all-in+near-all-in").unwrap();
    let mut settings = SixSettings::gate();
    settings.two.blind = 0.2;
    let agent = Search6::open_without_leaf(&file, Some(&dir), [false, true, true], read, settings, Load::Map).unwrap();
    let bp: File = Arc::clone(&agent.bp);
    match command.as_str() {
        "count" => count(&bp),
        "compare" => compare(&agent, &bp, &o),
        c => panic!("{c}"),
    }
}

fn count(bp: &File) {
    let t0 = Instant::now();
    let leaves = TableLeaves::new(&**bp, Start::Turn);
    let groups = bp.game().bucketer().num_buckets(Street::Turn);
    let tree = bp.game().tree();
    // A start is reached when the first decision has a row that training moved.
    let reached = |node: u32| {
        let n = tree.node(node).num_actions();
        (0..groups).filter(|&g| {
            let row = bp.strategy(node, g);
            (0..n).any(|i| (row[i] - 1.0 / n as f64).abs() > 1e-6)
        }).count()
    };
    let rows: Vec<usize> = leaves.leaves().par_iter().map(|l| reached(l.node)).collect();
    let n = leaves.leaves().len();
    let mut states: BTreeMap<(u64, u64, u64), usize> = BTreeMap::new();
    for l in leaves.leaves() {
        *states.entry((l.pot as u64, l.behind as u64, l.committed as u64)).or_default() += 1;
    }
    println!("{}", json!({
        "decision_points": tree.len(), "starts_with_two": n, "starts_with_more": leaves.multiway(),
        "different_pots_and_stacks": states.len(), "subtree_points": leaves.subtree_nodes(),
        "reached": rows.iter().filter(|&&r| r > 0).count(),
        "reached_by_half_the_groups": rows.iter().filter(|&&r| 2 * r as u64 >= groups).count(),
        "gb_200_groups_16_versions_f32": n as f64 * 200.0 * 200.0 * 64.0 / 1e9,
        "seconds": t0.elapsed().as_secs_f64(),
    }));
}

/// A flop to solve, whatever values its leaves.
struct Flop {
    tree: StreetTree,
    combos: [Vec<usize>; 2],
    weights: [Vec<f64>; 2],
    pot: f64,
    board: Vec<u8>,
    equity: search::equity::Equity,
    /// By tree node: the start of the turn in the file's tree and the hand there.
    leaves: Vec<Option<(u32, State)>>,
    searcher: usize,
}

fn flop_of(agent: &Search6<Arc<Buckets>>, spot: &Spot) -> Option<Flop> {
    let public = PublicState::new(&spot.state);
    let hole = spot.state.hole_cards(0);
    let ranges = agent.start_ranges_for(&public, Street::Flop, 0, hole);
    let seats = pot_seats(&spot.state);
    let tree = StreetTree::build(&spot.state, agent.bp.game().menus(), &[]);
    let mask = card_mask(public.board());
    let (c0, w0) = live_combos(ranges.seat(seats[0]), mask, 0.0);
    let (c1, w1) = live_combos(ranges.seat(seats[1]), mask, 0.0);
    if c0.is_empty() || c1.is_empty() {
        return None;
    }
    let leaves = tree.nodes.iter().map(|n| {
        if !matches!(n.kind, Kind::End) {
            return None;
        }
        let (node, abs, _) = agent.bp.walk(&PublicState::new(&n.state));
        node.map(|d| (d, abs))
    }).collect();
    Some(Flop {
        equity: flop_equity(public.board(), [&c0, &c1]),
        tree,
        combos: [c0, c1],
        weights: [w0, w1],
        pot: spot.state.pot() as f64,
        board: public.board().to_vec(),
        leaves,
        searcher: usize::from(seats[1] == 0),
    })
}

impl Flop {
    /// Each hand's class: by `of`, numbered from 0 on.
    fn classes(&self, of: &dyn Fn(usize) -> u64) -> ([Vec<u32>; 2], [Vec<u64>; 2]) {
        let mut names: [Vec<u64>; 2] = Default::default();
        let classes = [0, 1].map(|p| {
            self.combos[p].iter().map(|&c| {
                let g = of(c);
                let at = names[p].iter().position(|&x| x == g).unwrap_or_else(|| {
                    names[p].push(g);
                    names[p].len() - 1
                });
                at as u32
            }).collect()
        });
        (classes, names)
    }

    fn problem(&self, leaves: Vec<Leaf>, classes: [Vec<u32>; 2], sizes: [usize; 2], choices: [usize; 2]) -> Problem<'_> {
        Problem {
            tree: &self.tree,
            combos: self.combos.clone(),
            weights: self.weights.clone(),
            pot: self.pot,
            equity: &self.equity,
            leaves,
            buckets: classes,
            num_buckets: sizes,
            choices,
            frozen: vec![None; self.tree.nodes.len()],
            restricted: Vec::new(),
            net: None,
            rake: subgame::Rake::NONE,
            ip_tables: Vec::new(),
        }
    }

    fn ends(&self, mut value: impl FnMut(usize, u32, &State) -> Option<Vec<f32>>) -> Vec<Leaf> {
        self.tree.nodes.iter().enumerate().map(|(id, n)| match (&n.kind, &self.leaves[id]) {
            (Kind::End, Some((d, abs))) => value(id, *d, abs).map_or(Leaf::Equity, Leaf::Table),
            (Kind::End, None) => Leaf::Equity,
            _ => Leaf::None,
        }).collect()
    }
}

/// The pairs of versions that `choices` leaves of a table of all sixteen.
fn pick(q: Vec<f32>, choices: [usize; 2]) -> Vec<f32> {
    if choices == [4, 4] {
        return q;
    }
    q.chunks_exact(16).flat_map(|v| (0..choices[0]).flat_map(move |a| (0..choices[1]).map(move |b| v[a * 4 + b]))).collect()
}

fn choices(way: &str, searcher: usize) -> [usize; 2] {
    if way.ends_with(":one") {
        [1, 1]
    } else if way.ends_with(":opp") {
        if searcher == 0 { [1, 4] } else { [4, 1] }
    } else {
        [4, 4]
    }
}

fn compare(agent: &Search6<Arc<Buckets>>, bp: &File, o: &HashMap<String, String>) {
    let get = |k: &str, d: usize| o.get(k).map_or(d, |v| v.parse().unwrap());
    let (seed, truth) = (get("seed", 1_318_951) as u64, get("truth", 490));
    let ways: Vec<&str> = o["ways"].split(',').collect();
    let out = o.get("out").map(PathBuf::from);
    let spots = collect(bp, SpotKind::Flop2, get("spots", 8), seed, 1_000_000, Some("copies"));
    let flops: Vec<(u64, Flop)> = spots.iter().filter_map(|s| Some((s.deal, flop_of(agent, s)?))).collect();
    // Today's tables, only at the starts these flops reach.
    let mut nodes: Vec<u32> = flops.iter().flat_map(|(_, f)| f.leaves.iter().flatten().map(|l| l.0)).collect();
    nodes.sort_unstable();
    nodes.dedup();
    let mut built: HashMap<&str, (Vec<f32>, usize, Option<Cells>, f64)> = HashMap::new();
    let plain: Vec<&str> = ways.iter().map(|w| w.trim_end_matches(":one").trim_end_matches(":opp")).collect();
    let needs = plain.iter().any(|w| w.starts_with("table") || w.starts_with("cells"));
    if needs {
        for &w in &plain {
            let parts: Vec<&str> = w.split(':').collect();
            if built.contains_key(w) || !["table", "cells"].contains(&parts[0]) {
                continue;
            }
            let cells = (parts[0] == "cells").then(|| Cells::load(Path::new(parts[1])).unwrap());
            let mut game = TableLeaves::new(&**bp, Start::Turn);
            if let Some(c) = &cells {
                game = game.with_cells(c.clone());
            }
            let n = game.leaf_cells(Start::Turn);
            let deals = parts.last().unwrap().parse::<u64>().unwrap() * (n * n) as u64;
            let keep: Vec<u32> = nodes.iter().copied().filter(|&d| game.leaf_at(d).is_some()).collect();
            assert_eq!(keep.len(), nodes.len());
            let config = BuildConfig { deals, seed: seed ^ 0x7ab1e, lanes: 16, ..BuildConfig::default() };
            let t0 = Instant::now();
            let part = build_part(&game, &nodes, &config, &|| false, |_| ()).unwrap();
            let s = t0.elapsed().as_secs_f64();
            eprintln!("{w}: {} starts, {deals} deals, {s:.1} s, {:.0} walks a second", nodes.len(), nodes.len() as f64 * deals as f64 / s);
            built.insert(w, (part.q, n, cells, s));
        }
    }
    for (deal, f) in &flops {
        let on = |runouts: usize, partners: usize, salt: u64| {
            let draw = Draw { runouts, partners, seed: seed ^ mix(*deal) ^ salt };
            (Runouts::new(bp.game().bucketer(), &f.board, [&f.combos[0], &f.combos[1]], &draw), draw)
        };
        // The judge: every hand its own class, every pair of hands on each drawn runout.
        let t0 = Instant::now();
        let (cards, draw) = on(truth, 0, 0x7472_7574);
        let own: [Vec<u32>; 2] = [0, 1].map(|p| (0..f.combos[p].len() as u32).collect());
        let sizes = [f.combos[0].len(), f.combos[1].len()];
        let mut ends = 0;
        let mut points = 0;
        let leaves = f.ends(|_, d, abs| {
            let rest = Rest::new(bp, d, abs)?;
            ends += rest.ends();
            points += rest.decisions;
            Some(rest.table(&cards, [&own[0], &own[1]], sizes, &draw, 0))
        });
        let count = leaves.iter().filter(|l| matches!(l, Leaf::Table(_))).count();
        let mut judge = f.problem(leaves, own, sizes, [4, 4]);
        let truth_s = t0.elapsed().as_secs_f64();
        let mut lines = BTreeMap::new();
        let mut plays: BTreeMap<&str, Sigma> = BTreeMap::new();
        for &way in &ways {
            let parts: Vec<&str> = way.trim_end_matches(":one").trim_end_matches(":opp").split(':').collect();
            let c = choices(way, f.searcher);
            // `live:98:16:s60:stop0.4`: the solve stops at 0.4% of the pot instead of 1%.
            let stop = parts.iter().find_map(|x| x.strip_prefix("stop")).map_or(0.01, |x| x.parse::<f64>().unwrap() / 100.0);
            let t0 = Instant::now();
            let mut leaf_s = 0.0;
            let sigma = if parts[0] == "file" {
                file_play(bp, f)
            } else if parts[0] == "yard" {
                let node = yard_play(bp, f, parts[1] == "end", parts[2].parse().unwrap(), parts[3] == "average", *deal);
                leaf_s = t0.elapsed().as_secs_f64();
                // The judge's own tables, with this flop held fast.
                judge.frozen = node.iter().map(|r| (!r.is_empty()).then(|| r.clone())).collect();
                let mut s = Solver::new(&judge);
                s.parallel = true;
                (0..40).for_each(|_| s.iterate());
                let leaf = s.average().leaf;
                drop(s);
                judge.frozen = vec![None; f.tree.nodes.len()];
                Sigma { node, leaf }
            } else {
                let (leaves, classes, sizes) = match parts[0] {
                    "equity" => (f.ends(|_, _, _| None), f.combos.clone().map(|c| vec![0; c.len()]), [1, 1]),
                    "live" => {
                        let num = |i: usize| parts[i].parse::<usize>().unwrap();
                        let (cards, draw) = on(num(1), num(2), 0x6c69_7665);
                        let (classes, sizes) = match parts.get(3) {
                            Some(w) => {
                                let alike = if w.starts_with('s') { Alike::Spread } else { Alike::Cards };
                                let made = [0, 1].map(|p| cards.classes(p, w[1..].parse().unwrap(), alike));
                                let sizes = [made[0].1, made[1].1];
                                (made.map(|m| m.0), sizes)
                            }
                            None => {
                                let (classes, names) = f.classes(&|h| bp.game().bucketer().bucket(combo_cards(h), &f.board));
                                (classes, [names[0].len(), names[1].len()])
                            }
                        };
                        let leaves = f.ends(|id, d, abs| {
                            Some(pick(Rest::new(bp, d, abs)?.table(&cards, [&classes[0], &classes[1]], sizes, &draw, id as u64), c))
                        });
                        (leaves, classes, sizes)
                    }
                    _ => {
                        let (q, n, cells, _) = &built[parts.join(":").as_str()];
                        let bucket = |h: usize| match cells {
                            Some(c) => c.cell(combo_cards(h), &f.board),
                            None => bp.game().bucketer().bucket(combo_cards(h), &f.board),
                        };
                        let (classes, names) = f.classes(&bucket);
                        let sizes = [names[0].len(), names[1].len()];
                        let leaves = f.ends(|_, d, _| {
                            let i = nodes.binary_search(&d).unwrap();
                            let t = &q[i * 16 * n * n..(i + 1) * 16 * n * n];
                            let mut v = Vec::with_capacity(sizes[0] * sizes[1] * 16);
                            for &a in &names[0] {
                                for &b in &names[1] {
                                    for lane in 0..16 {
                                        // The file's lane is [in position][out of position].
                                        let l = search::leaf::lane_of(16, lane % 4, lane / 4).unwrap();
                                        v.push(t[l * n * n + a as usize * n + b as usize]);
                                    }
                                }
                            }
                            Some(pick(v, c))
                        });
                        (leaves, classes, sizes)
                    }
                };
                leaf_s = t0.elapsed().as_secs_f64();
                let p = f.problem(leaves, classes, sizes, c);
                let play = if parts.contains(&"final") { Play::Final } else { Play::Average };
                let s = solve_until(&p, stop, 2000, true, play, None, None);
                let own = [0, 1].map(|p| s.picks[p].clone());
                let leaf = [0, 1].map(|p| {
                    own[p].iter().enumerate().map(|(id, v)| {
                        let table = matches!(judge.leaves[id], Leaf::Table(_));
                        if table && v.len() != f.combos[p].len() * 4 {
                            // No picks: the file's own version.
                            (0..f.combos[p].len()).flat_map(|_| [1.0, 0.0, 0.0, 0.0]).collect()
                        } else {
                            v.clone()
                        }
                    }).collect()
                });
                Sigma { node: s.strategy, leaf }
            };
            let seconds = t0.elapsed().as_secs_f64();
            // What a best reply wins from each side's play over what the pair of plays gives, together and for the searcher.
            let mut solver = Solver::new(&judge);
            solver.parallel = true;
            let e = solver.exploitability_of(&sigma);
            let worst = solver.best_response_to(1 - f.searcher, &sigma) / f.pot;
            lines.insert(way, json!({"exploitable": e, "other_wins": worst, "seconds": seconds, "leaf_seconds": leaf_s}));
            plays.insert(way, sigma);
        }
        let line = json!({
            "deal": deal, "pot": f.pot, "leaves": count, "ends": ends, "points": points, "combos": sizes, "searcher": f.searcher,
            "truth_seconds": truth_s, "ways": lines,
        });
        println!("{line}");
        if let Some(out) = &out {
            use std::io::Write;
            let mut w = std::fs::OpenOptions::new().create(true).append(true).open(out).unwrap();
            writeln!(w, "{line}").unwrap();
        }
    }
}

fn mix(x: u64) -> u64 {
    search::cards::mix(x)
}

/// The flop by the yardstick's solver, on the judge's ranges.
fn yard_play(bp: &File, f: &Flop, to_end: bool, ms: f64, average: bool, seed: u64) -> Vec<Vec<f64>> {
    use search::yardstick::{beyond::Beyond, seat::{Settings, Yardstick}, solver::{How, Solver}};
    let start = &f.tree.nodes[0].state;
    let seats = pot_seats(start);
    let bot = Yardstick::new(Arc::clone(bp), Settings { flop_to_end: to_end, ..Settings::default() });
    let tree = bot.tree(start, 2, &[]);
    let mut by_seat = vec![vec![0.0; 1326]; start.num_players()];
    for p in 0..2 {
        f.combos[p].iter().zip(&f.weights[p]).for_each(|(&c, &w)| by_seat[seats[p]][c] = w);
    }
    let beyond = (tree.leaves() > 0).then(|| Beyond::new(&**bp, start.committed(), seats.to_vec()));
    let how = How { iterations: 1, prune: 0.0, draw_later: false, seed };
    let mut s = Solver::new(&tree, &f.board, &by_seat, bp.game().bucketer(), beyond, how).unwrap();
    let t0 = Instant::now();
    while t0.elapsed().as_secs_f64() * 1000.0 < ms {
        s.iterate();
    }
    let play = s.strategy(average);
    let mut out = vec![vec![]; f.tree.nodes.len()];
    let mut todo = vec![(0usize, 0u32)];
    while let Some((id, at)) = todo.pop() {
        let Kind::Decision { player, actions, children, .. } = &f.tree.nodes[id].kind else { continue };
        let mine: Vec<_> = tree.actions(at).collect();
        let place: Vec<usize> = actions.iter().map(|a| mine.iter().position(|b| a == b).expect("the same bets")).collect();
        out[id] = f.combos[*player].iter().flat_map(|&c| {
            let row = play.row(at, seats[*player], c).unwrap_or_else(|| vec![1.0 / mine.len() as f64; mine.len()]);
            place.iter().map(move |&i| row[i]).collect::<Vec<f64>>()
        }).collect();
        todo.extend(children.iter().zip(&place).map(|(&c, &i)| (c, tree.child(at, i))));
    }
    out
}

/// The file's own play on the flop, and its own version after it.
fn file_play(bp: &File, f: &Flop) -> Sigma {
    let node = f.tree.nodes.par_iter().map(|n| match &n.kind {
        Kind::Decision { player, actions, .. } => {
            let mut row = vec![0.0; actions.len()];
            f.combos[*player].iter().flat_map(|&c| {
                row.fill(0.0);
                for &(a, p) in file_probs(bp, &n.state, combo_cards(c)).as_slice() {
                    let at = actions.iter().position(|&x| x == a).unwrap_or(0);
                    row[at] += p;
                }
                row.clone()
            }).collect()
        }
        _ => Vec::new(),
    }).collect();
    let leaf = [0, 1].map(|p| {
        f.tree.nodes.iter().enumerate().map(|(id, n)| match n.kind {
            Kind::End if f.leaves[id].is_some() => (0..f.combos[p].len()).flat_map(|_| [1.0, 0.0, 0.0, 0.0]).collect(),
            _ => Vec::new(),
        }).collect()
    });
    Sigma { node, leaf }
}
