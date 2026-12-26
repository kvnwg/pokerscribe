//! REVIEW, LAB: the leaf values of `search::live` against something exact
//! (`docs/research/runs/search_road/REVIEW_1.md`). Copy to `engine/crates/search/examples` and build it there.
//!
//! review_exact walk --file F --tables DIR --spots N --seed S
//!     every version's value of drawn pairs of hands at every leaf, played out by a second walk of my own that knows
//!     only the rules (`nlhe::State`) and the file's strategy; and a table over all 2,352 turns and rivers against the plain
//!     mean of these
//! review_exact peek ...
//!     the same public hand with other hidden cards (the others' hands, the next cards, our own hand): nothing may change
//! review_exact fall --ways a,b,... --judge RUNOUTS
//!     how far off the values are with few drawn cards, and what the solve gives up, both judged with every turn and
//!     river (2,352). A way: `RUNOUTS:PARTNERS:CLASSES[:new][:salt][:fine]`, CLASSES `own`, `file`, `sN`, `cN`; `new` makes the
//!     classes from other cards than the values; `salt` lets every leaf meet the same drawn partners; `v` only the values; `fine`
//!     solves to 0.3% of the pot, not to the searcher's own 1%
//! review_exact lines --spots N
//!     flops from all eight open tables: how often a leaf's pot isn't the pot of the file's line that values it, by how
//!     much, and how often the file has no line at all (the leaf is then checked down)
//! review_exact full --hands 24 --rounds R --ways ...
//!     a small game solved to the river: N hands a player, all cards to come, the file's own bet sizes. What a
//!     flop's play gives up when both play perfectly from the turn on
use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::Arc;
use std::time::Instant;

use abstract_game::{Bucketer, TableNext};
use blueprint::{Buckets, TableBlueprint};
use lbr::PublicState;
use nlhe::{Action, Card, Deal, State, Street};
use rayon::prelude::*;
use search::cards::{card_mask, combo_cards, eval_card, mix};
use search::equity::flop_equity;
use search::flop::{solve_until, Leaf, Problem, Sigma, Solver};
use search::live::{Alike, Draw, Rest, Runouts};
use search::quality::hands::file_probs;
use search::quality::spots::{collect, Spot, SpotKind};
use search::six::{Search6, SixSettings};
use search::solve::{live_combos, Play};
use search::street::{pot_seats, Kind, StreetTree};
use search::Load;
use serde_json::{json, Value};

type File = Arc<TableBlueprint<Arc<Buckets>>>;

fn main() {
    let mut it = std::env::args().skip(1);
    let command = it.next().expect("walk, peek, fall or full");
    let mut o = HashMap::new();
    while let Some(k) = it.next() {
        o.insert(k.trim_start_matches("--").to_string(), it.next().expect("a value"));
    }
    let read = blueprint::ReadRules::parse("never-all-in+near-all-in").unwrap();
    let mut settings = SixSettings::gate();
    settings.two.blind = 0.2;
    let (file, dir) = (PathBuf::from(&o["file"]), PathBuf::from(&o["tables"]));
    let agent = Search6::open_without_leaf(&file, Some(&dir), [false, true, true], read, settings, Load::Map).unwrap();
    let get = |k: &str, d: u64| o.get(k).map_or(d, |v| v.parse().unwrap());
    let seed = get("seed", 1_318_313);
    let count = if command == "lines" { 0 } else { get("spots", 6) as usize };
    let spots = collect(&agent.bp, SpotKind::Flop2, count, seed, 1_000_000, Some("copies"));
    let spots: Vec<Spot> = spots
        .into_iter()
        .filter(|s| (get("least", 0)..=get("most", 1_000_000)).contains(&(s.state.pot() as u64)))
        .skip(get("skip", 0) as usize)
        .collect();
    let ways: Vec<String> = o.get("ways").map(|w| w.split(',').map(str::to_string).collect()).unwrap_or_default();
    match command.as_str() {
        "walk" => spots.iter().for_each(|s| walk(&agent, s, seed)),
        "peek" => spots.iter().for_each(|s| peek(&agent, s, seed)),
        "fall" => spots.iter().for_each(|s| fall(&agent, s, seed, &ways, get("judge", 2_352) as usize)),
        "lines" => lines(&agent, get("spots", 200) as usize, seed),
        "full" => spots.iter().for_each(|s| full(&agent, s, seed, &ways, get("rounds", 200) as u32)),
        c => panic!("{c}"),
    }
}

/// A flop to solve (the glue of `leaf_ways.rs`).
struct Flop {
    tree: StreetTree,
    combos: [Vec<usize>; 2],
    weights: [Vec<f64>; 2],
    pot: f64,
    board: Vec<Card>,
    equity: search::equity::Equity,
    leaves: Vec<Option<(u32, State)>>,
    searcher: usize,
}

fn flop_of(agent: &Search6<Arc<Buckets>>, state: &State) -> Flop {
    let public = PublicState::new(state);
    let ranges = agent.start_ranges_for(&public, Street::Flop, 0, state.hole_cards(0));
    let seats = pot_seats(state);
    let tree = StreetTree::build(state, agent.bp.game().menus(), &[]);
    let mask = card_mask(public.board());
    let (c0, w0) = live_combos(ranges.seat(seats[0]), mask, 0.0);
    let (c1, w1) = live_combos(ranges.seat(seats[1]), mask, 0.0);
    let leaves = tree
        .nodes
        .iter()
        .map(|n| match n.kind {
            Kind::End => {
                let (node, abs, _) = agent.bp.walk(&PublicState::new(&n.state));
                node.map(|d| (d, abs))
            }
            _ => None,
        })
        .collect();
    Flop {
        equity: flop_equity(public.board(), [&c0, &c1]),
        tree,
        combos: [c0, c1],
        weights: [w0, w1],
        pot: state.pot() as f64,
        board: public.board().to_vec(),
        leaves,
        searcher: usize::from(seats[1] == 0),
    }
}

impl Flop {
    fn problem(&self, leaves: Vec<Leaf>, classes: [Vec<u32>; 2], sizes: [usize; 2]) -> Problem<'_> {
        Problem {
            tree: &self.tree,
            combos: self.combos.clone(),
            weights: self.weights.clone(),
            pot: self.pot,
            equity: &self.equity,
            leaves,
            buckets: classes,
            num_buckets: sizes,
            choices: [4, 4],
            frozen: vec![None; self.tree.nodes.len()],
            restricted: Vec::new(),
            net: None,
            rake: subgame::Rake::NONE,
            ip_tables: Vec::new(),
        }
    }

    fn ends(&self, mut value: impl FnMut(usize, u32, &State) -> Vec<f32>) -> Vec<Leaf> {
        self.tree
            .nodes
            .iter()
            .enumerate()
            .map(|(id, n)| match (&n.kind, &self.leaves[id]) {
                (Kind::End, Some((d, abs))) if abs.street() == Street::Turn => Leaf::Table(value(id, *d, abs)),
                (Kind::End, _) => Leaf::Equity,
                _ => Leaf::None,
            })
            .collect()
    }

    fn own(&self) -> ([Vec<u32>; 2], [usize; 2]) {
        ([0, 1].map(|p| (0..self.combos[p].len() as u32).collect()), [0, 1].map(|p| self.combos[p].len()))
    }

    fn by_file(&self, bp: &File) -> ([Vec<u32>; 2], [usize; 2]) {
        let mut names: [Vec<u64>; 2] = Default::default();
        let classes = [0, 1].map(|p| {
            let mut class = Vec::new();
            for &c in &self.combos[p] {
                let g = bp.game().bucketer().bucket(combo_cards(c), &self.board);
                let at = names[p].iter().position(|&x| x == g).unwrap_or_else(|| {
                    names[p].push(g);
                    names[p].len() - 1
                });
                class.push(at as u32);
            }
            class
        });
        (classes, [names[0].len(), names[1].len()])
    }

    /// The classes, their numbers and the leaves of a way.
    fn way(&self, bp: &File, way: &str, seed: u64) -> ([Vec<u32>; 2], [usize; 2], Vec<Leaf>) {
        let parts: Vec<&str> = way.split(':').collect();
        let draw = Draw { runouts: parts[0].parse().unwrap(), partners: parts[1].parse().unwrap(), seed };
        let cards = Runouts::new(bp.game().bucketer(), &self.board, [&self.combos[0], &self.combos[1]], &draw);
        let (classes, sizes) = match parts[2] {
            "own" => self.own(),
            "file" => self.by_file(bp),
            w => {
                let alike = if w.starts_with('s') { Alike::Spread } else { Alike::Cards };
                let other;
                let from = if parts.contains(&"new") {
                    let draw = Draw { runouts: 98, partners: 0, seed: mix(seed ^ 0x6e65_7721) };
                    other = Runouts::new(bp.game().bucketer(), &self.board, [&self.combos[0], &self.combos[1]], &draw);
                    &other
                } else {
                    &cards
                };
                let made = [0, 1].map(|p| from.classes(p, w[1..].parse().unwrap(), alike));
                let sizes = [made[0].1, made[1].1];
                (made.map(|m| m.0), sizes)
            }
        };
        let same = parts.contains(&"salt");
        let leaves = self.ends(|id, d, abs| {
            let salt = if same { 0 } else { id as u64 };
            Rest::new(bp, d, abs).unwrap().table(&cards, [&classes[0], &classes[1]], sizes, &draw, salt)
        });
        (classes, sizes, leaves)
    }

    fn file_play(&self, bp: &File) -> Sigma {
        let node = self
            .tree
            .nodes
            .par_iter()
            .map(|n| match &n.kind {
                Kind::Decision { player, actions, .. } => self.combos[*player]
                    .iter()
                    .flat_map(|&c| {
                        let mut row = vec![0.0; actions.len()];
                        for &(a, p) in file_probs(bp, &n.state, combo_cards(c)).as_slice() {
                            row[actions.iter().position(|&x| x == a).unwrap_or(0)] += p;
                        }
                        row
                    })
                    .collect(),
                _ => Vec::new(),
            })
            .collect();
        let leaf = [0, 1].map(|p| {
            let one = |(id, n): (usize, &search::street::Node)| match n.kind {
                Kind::End if self.leaves[id].is_some() => (0..self.combos[p].len()).flat_map(|_| [1.0, 0.0, 0.0, 0.0]).collect(),
                _ => Vec::new(),
            };
            self.tree.nodes.iter().enumerate().map(one).collect()
        });
        Sigma { node, leaf }
    }
}

// ---------------------------------------------------------------------------------------------------------------
// walk: a second walk that knows the rules and the file, and nothing of live.rs

struct Mine<'a> {
    bp: &'a File,
    seats: [usize; 2],
    pot: f64,
    start: f64,
}

impl Mine<'_> {
    /// Adds to `sum[out's version * 4 + in's version]` the share of the pot that the player out of position ends with.
    fn go(&self, node: u32, s: &State, groups: &[[u64; 2]; 2], won: f64, reach: [[f64; 4]; 2], sum: &mut [f64; 16]) {
        let tree = self.bp.game().tree();
        let player = usize::from(s.current_player() != Some(self.seats[0]));
        assert_eq!(s.current_player(), Some(self.seats[player]));
        let probs = self.bp.strategy(node, groups[player][usize::from(s.street() == Street::River)]);
        let actions: Vec<Action> = tree.actions(node).collect();
        let versions: Vec<Vec<f64>> = (0..4)
            .map(|v| {
                let up = |a: &Action| match (v, a) {
                    (1, Action::Fold) | (2, Action::Check | Action::Call) | (3, Action::RaiseTo(_)) => 5.0,
                    _ => 1.0,
                };
                let raw: Vec<f64> = probs.iter().zip(&actions).map(|(p, a)| p * up(a)).collect();
                let all: f64 = raw.iter().sum();
                raw.iter().map(|x| x / all).collect()
            })
            .collect();
        for (i, &a) in actions.iter().enumerate() {
            let mut next = s.clone();
            next.apply(a).unwrap();
            let mut r = reach;
            (0..4).for_each(|v| r[player][v] *= versions[v][i]);
            if next.is_terminal() {
                let take = if next.is_folded(self.seats[0]) {
                    0.0
                } else if next.is_folded(self.seats[1]) {
                    1.0
                } else {
                    won
                };
                let share = (take * next.pot() as f64 - next.committed()[self.seats[0]] as f64 + self.start) / self.pot;
                (0..16).for_each(|l| sum[l] += r[0][l / 4] * r[1][l % 4] * share);
            } else {
                let TableNext::Node(to) = tree.next(node, i) else { panic!("the rules go on, the file's tree doesn't") };
                self.go(to, &next, groups, won, r, sum);
            }
        }
    }
}

fn strength(hole: [Card; 2], board: &[Card]) -> u16 {
    let cards: Vec<eval::Card> = hole.iter().chain(board).map(|&c| eval_card(c)).collect();
    eval::eval(&cards).value()
}

fn walk(agent: &Search6<Arc<Buckets>>, spot: &Spot, seed: u64) {
    let (bp, f) = (&agent.bp, flop_of(agent, &spot.state));
    let mut rng = cfr::Rng::new(mix(seed ^ mix(spot.deal ^ 0x7761)));
    // Four hands each, and all cards to come.
    let few = [0, 1].map(|p| {
        let mut v: Vec<usize> = (0..4).map(|_| f.combos[p][(rng.next_f64() * f.combos[p].len() as f64) as usize]).collect();
        v.sort_unstable();
        v.dedup();
        v
    });
    let draw = Draw { runouts: 2_352, partners: 0, seed };
    let on = Runouts::new(bp.game().bucketer(), &f.board, [&few[0], &few[1]], &draw);
    let own = [0, 1].map(|p| (0..few[p].len() as u32).collect::<Vec<u32>>());
    let (mut leaves, mut looks, mut worst, mut worst_mean) = (0, 0u64, 0f64, 0f64);
    let mut none = 0;
    for (d, abs) in f.leaves.iter().flatten() {
        let Some(rest) = Rest::new(bp, *d, abs) else {
            none += 1;
            continue;
        };
        leaves += 1;
        let table = rest.table(&on, [&own[0], &own[1]], [few[0].len(), few[1].len()], &draw, 0);
        let seats = pot_seats(abs);
        let mine = Mine { bp, seats, pot: abs.pot() as f64, start: abs.committed()[seats[0]] as f64 };
        for (i, &a) in few[0].iter().enumerate() {
            for (j, &b) in few[1].iter().enumerate() {
                let (h, g) = (combo_cards(a), combo_cards(b));
                if h.iter().any(|c| g.contains(c)) {
                    continue;
                }
                let live: Vec<Card> = (0..52).filter(|c| !f.board.contains(c) && !h.contains(c) && !g.contains(c)).collect();
                let boards: Vec<(Card, Card)> =
                    live.iter().flat_map(|&t| live.iter().filter(move |&&r| r != t).map(move |&r| (t, r))).collect();
                assert_eq!(boards.len(), 45 * 44);
                // Mine on every 30th runout, theirs pair by pair on the same ones, and the mean of theirs over all.
                let each: Vec<([f64; 16], f64)> = boards
                    .par_iter()
                    .enumerate()
                    .map(|(k, &(t, r))| {
                        let board = [f.board[0], f.board[1], f.board[2], t, r];
                        let of = |x| [bp.game().bucketer().bucket(x, &board[..4]), bp.game().bucketer().bucket(x, &board)];
                        let groups = [of(h), of(g)];
                        let (x, y) = (strength(h, &board), strength(g, &board));
                        let result = if x > y { 2 } else { usize::from(x == y) };
                        let short = |g: [u64; 2]| (g[0] as u16, g[1] as u16);
                        let theirs = rest.value(short(groups[0]), short(groups[1]), result);
                        let mut far = 0f64;
                        if k % 30 == 7 {
                            let mut sum = [0.0; 16];
                            mine.go(*d, abs, &groups, result as f64 / 2.0, [[1.0; 4]; 2], &mut sum);
                            far = sum.iter().zip(&theirs).map(|(a, &b)| (a - b as f64).abs()).fold(0.0, f64::max);
                        }
                        (theirs.map(|x| x as f64), far)
                    })
                    .collect();
                looks += each.len() as u64 / 30 * 16;
                worst = each.iter().map(|e| e.1).fold(worst, f64::max);
                for lane in 0..16 {
                    let mean = each.iter().map(|e| e.0[lane]).sum::<f64>() / each.len() as f64;
                    let got = table[(i * few[1].len() + j) * 16 + lane] as f64;
                    worst_mean = worst_mean.max((got - mean).abs());
                }
            }
        }
    }
    println!(
        "{}",
        json!({"deal": spot.deal, "pot": f.pot, "leaves": leaves, "leaves_without": none, "values_compared": looks,
               "largest_difference_of_one_value": worst, "largest_difference_of_a_mean_over_all_cards": worst_mean})
    );
}

// ---------------------------------------------------------------------------------------------------------------
// peek: other hidden cards, the same answers

fn peek(agent: &Search6<Arc<Buckets>>, spot: &Spot, seed: u64) {
    let n = spot.state.num_players();
    let board: Vec<Card> = PublicState::new(&spot.state).board().to_vec();
    let mut rng = cfr::Rng::new(mix(seed ^ mix(spot.deal ^ 0x7065)));
    let mut answers = Vec::new();
    // 0: as it was. 1 to 3: the others' hands and the next cards changed. 4 to 6: ours too.
    for k in 0..7 {
        let state = if k == 0 {
            spot.state.clone()
        } else {
            let mine = spot.state.hole_cards(0);
            let keep: Vec<Card> = if k < 4 { board.iter().chain(&mine).copied().collect() } else { board.clone() };
            let mut deck: Vec<Card> = (0..52).filter(|c| !keep.contains(c)).collect();
            for i in (1..deck.len()).rev() {
                deck.swap(i, (rng.next_f64() * (i + 1) as f64) as usize);
            }
            let hole: Vec<[Card; 2]> =
                (0..n).map(|s| if s == 0 && k < 4 { mine } else { [deck.pop().unwrap(), deck.pop().unwrap()] }).collect();
            let cards = [board[0], board[1], board[2], deck.pop().unwrap(), deck.pop().unwrap()];
            spot.state.with_deal(Deal::new(&hole, cards).unwrap()).unwrap()
        };
        let f = flop_of(agent, &state);
        let (classes, sizes, leaves) = f.way(&agent.bp, "98:8:s60", seed);
        let nodes: Vec<Option<u32>> = f.leaves.iter().map(|l| l.as_ref().map(|x| x.0)).collect();
        let tables: Vec<Vec<f32>> = leaves.iter().map(|l| if let Leaf::Table(q) = l { q.clone() } else { Vec::new() }).collect();
        answers.push((f.combos.clone(), f.weights.clone(), nodes, classes, sizes, tables));
    }
    let same: Vec<bool> = answers.iter().map(|a| a == &answers[0]).collect();
    println!("{}", json!({"deal": spot.deal, "same_with_other_hidden_cards": &same[1..4], "same_with_another_hand_of_ours": &same[4..]}));
}

// ---------------------------------------------------------------------------------------------------------------
// lines: is the file's line at a leaf the real one?

fn lines(agent: &Search6<Arc<Buckets>>, count: usize, seed: u64) {
    let bp = &agent.bp;
    let spots = collect(bp, SpotKind::Flop2, count, seed, 1_000_000, None);
    let mut by: std::collections::BTreeMap<&str, [f64; 7]> = Default::default();
    for spot in &spots {
        let tree = StreetTree::build(&spot.state, bp.game().menus(), &[]);
        let row = by.entry(spot.table).or_default();
        row[0] += 1.0;
        let mut worst = 0f64;
        for n in tree.nodes.iter().filter(|n| matches!(n.kind, Kind::End)) {
            let (node, abs, _) = bp.walk(&PublicState::new(&n.state));
            row[1] += 1.0;
            // Chips behind over the pot, the smaller stack.
            let depth = |s: &State| {
                let q = pot_seats(s);
                s.stacks()[q[0]].min(s.stacks()[q[1]]) as f64 / s.pot() as f64
            };
            if node.is_none() || abs.street() != Street::Turn {
                row[2] += 1.0;
                continue;
            }
            let far = (depth(&abs) / depth(&n.state)).ln().abs();
            worst = worst.max(far);
            row[3] += f64::from(far > 1.1f64.ln());
            row[4] += f64::from(far > 1.25f64.ln());
            row[5] += f64::from(far > 1.5f64.ln());
        }
        row[6] += f64::from(worst > 1.1f64.ln());
    }
    for (name, r) in by {
        println!(
            "{}",
            json!({"table": name, "flops": r[0], "leaves": r[1], "no_line": r[2] / r[1], "depth_off_by_10": r[3] / r[1],
                   "by_25": r[4] / r[1], "by_50": r[5] / r[1], "flops_with_a_leaf_off_by_10": r[6] / r[0]})
        );
    }
}

// ---------------------------------------------------------------------------------------------------------------
// fall: how the error falls with the number of drawn cards

/// What every hand of `player` is worth against the other's whole range, by its own version, the other playing the file's:
/// the share of the pot at the leaf.
fn worth(f: &Flop, q: &[f32], classes: &[Vec<u32>; 2], sizes: [usize; 2], player: usize) -> Vec<[f64; 4]> {
    let cards = [0, 1].map(|p| f.combos[p].iter().map(|&c| combo_cards(c)).collect::<Vec<_>>());
    (0..f.combos[player].len())
        .into_par_iter()
        .map(|h| {
            let (mut sum, mut all) = ([0.0; 4], 0.0);
            for (j, &w) in f.weights[1 - player].iter().enumerate() {
                if cards[player][h].iter().any(|c| cards[1 - player][j].contains(c)) {
                    continue;
                }
                let (a, b) = if player == 0 { (h, j) } else { (j, h) };
                let cell = &q[(classes[0][a] as usize * sizes[1] + classes[1][b] as usize) * 16..][..16];
                for (v, s) in sum.iter_mut().enumerate() {
                    *s += w * if player == 0 { cell[v * 4] as f64 } else { 1.0 - cell[v] as f64 };
                }
                all += w;
            }
            sum.map(|s| s / all.max(1e-12))
        })
        .collect()
}

fn fall(agent: &Search6<Arc<Buckets>>, spot: &Spot, seed: u64, ways: &[String], judge: usize) {
    let (bp, f) = (&agent.bp, flop_of(agent, &spot.state));
    let t0 = Instant::now();
    let (own, sizes, truth) = f.way(bp, &format!("{judge}:0:own"), mix(seed ^ mix(spot.deal) ^ 0x7472_7574));
    let exact: Vec<Option<[Vec<[f64; 4]>; 2]>> = truth
        .iter()
        .map(|l| if let Leaf::Table(q) = l { Some([0, 1].map(|p| worth(&f, q, &own, sizes, p))) } else { None })
        .collect();
    let exact_s = t0.elapsed().as_secs_f64();
    let p = f.problem(truth, own, sizes);
    let judged = |sigma: &Sigma| {
        let mut s = Solver::new(&p);
        s.parallel = true;
        let both = s.exploitability_of(sigma);
        // What the other wins at best against the searcher's side alone, and the searcher against the other's.
        (100.0 * both, 100.0 * s.best_response_to(1 - f.searcher, sigma) / f.pot)
    };
    // The best there is with these leaves: solved on the judge's own values.
    let best = solve_until(&p, 0.003, 400, true, Play::Average, None, None);
    eprintln!("deal {}: judged with {judge} cards in {exact_s:.0} s, best in {:.0} s", spot.deal, t0.elapsed().as_secs_f64() - exact_s);
    let mut picks = best.picks.clone().map(|x| x);
    let full = |own: &mut [Vec<Vec<f64>>; 2]| {
        for (q, side) in own.iter_mut().enumerate() {
            for (id, v) in side.iter_mut().enumerate() {
                if matches!(p.leaves[id], Leaf::Table(_)) && v.len() != f.combos[q].len() * 4 {
                    *v = (0..f.combos[q].len()).flat_map(|_| [1.0, 0.0, 0.0, 0.0]).collect();
                }
            }
        }
    };
    full(&mut picks);
    let floor = judged(&Sigma { node: best.strategy.clone(), leaf: picks });
    let file = judged(&f.file_play(bp));
    let mut lines = serde_json::Map::new();
    lines.insert("best".into(), json!({"exploitable": floor.0, "other_wins": floor.1}));
    lines.insert("file".into(), json!({"exploitable": file.0, "other_wins": file.1}));
    for way in ways {
        let t0 = Instant::now();
        let (classes, sizes, leaves) = f.way(bp, way, mix(seed ^ mix(spot.deal ^ 0x6c69) ^ 5));
        let leaf_s = t0.elapsed().as_secs_f64();
        // Hands against ranges: the root of the mean square error, and how much too good the best of four versions looks.
        let (mut square, mut high, mut n) = (0.0, 0.0, 0.0);
        for (id, l) in leaves.iter().enumerate() {
            let (Leaf::Table(q), Some(right)) = (l, &exact[id]) else { continue };
            for side in 0..2 {
                let got = worth(&f, q, &classes, sizes, side);
                let all: f64 = f.weights[side].iter().sum();
                for ((g, r), w) in got.iter().zip(&right[side]).zip(&f.weights[side]) {
                    let top = |x: &[f64; 4]| x.iter().copied().fold(f64::MIN, f64::max);
                    square += w / all * (g[0] - r[0]) * (g[0] - r[0]);
                    high += w / all * (top(g) - top(r));
                }
                n += 1.0;
            }
        }
        let errors = (100.0 * f64::sqrt(square / n), 100.0 * high / n);
        if way.ends_with(":v") {
            lines.insert(way.clone(), json!({"value_error": errors.0, "best_of_four_too_high": errors.1, "leaf_seconds": leaf_s}));
            continue;
        }
        let q = f.problem(leaves, classes, sizes);
        // The searcher's own stop on the flop, or a finer one.
        let (target, most) = if way.split(':').any(|x| x == "fine") { (0.003, 1_000) } else { (0.01, 400) };
        let s = solve_until(&q, target, most, true, Play::Average, None, None);
        let seconds = t0.elapsed().as_secs_f64();
        let mut picks = s.picks.clone();
        full(&mut picks);
        let e = judged(&Sigma { node: s.strategy, leaf: picks });
        lines.insert(
            way.clone(),
            json!({"exploitable": e.0, "other_wins": e.1, "value_error": errors.0, "best_of_four_too_high": errors.1,
                   "seconds": seconds, "leaf_seconds": leaf_s}),
        );
    }
    println!(
        "{}",
        json!({"deal": spot.deal, "pot": f.pot, "combos": [f.combos[0].len(), f.combos[1].len()], "searcher": f.searcher, "exact_seconds": exact_s, "ways": lines})
    );
}

// ---------------------------------------------------------------------------------------------------------------
// full: a small game solved to the river

/// Hands a player holds in the small game.
const N: usize = 24;
type Row = [f32; N];
const ZERO: Row = [0.0; N];

enum To {
    Point(usize),
    /// Who folded; else the player out of position's chips when it loses and when it wins the pot.
    End(Option<usize>, [f32; 2]),
}
struct Point {
    player: usize,
    river: bool,
    at: usize,
    next: Vec<To>,
}
/// The rest of the hand after one leaf, from the rules.
struct After {
    points: Vec<Point>,
    turn: usize,
    river: usize,
}

impl After {
    fn grow(&mut self, bp: &File, node: u32, s: &State, seats: [usize; 2], money: &dyn Fn(&State, f64) -> f32) -> usize {
        let tree = bp.game().tree();
        let id = self.points.len();
        let river = s.street() == Street::River;
        let actions: Vec<Action> = tree.actions(node).collect();
        let slot = if river { &mut self.river } else { &mut self.turn };
        let at = *slot;
        *slot += actions.len() * N;
        self.points.push(Point { player: usize::from(s.current_player() != Some(seats[0])), river, at, next: Vec::new() });
        for (i, &a) in actions.iter().enumerate() {
            let mut next = s.clone();
            next.apply(a).unwrap();
            let to = if next.is_terminal() {
                To::End(seats.iter().position(|&x| next.is_folded(x)), [money(&next, 0.0), money(&next, 1.0)])
            } else {
                let TableNext::Node(c) = tree.next(node, i) else { panic!("the tree ends early") };
                To::Point(self.grow(bp, c, &next, seats, money))
            };
            self.points[id].next.push(to);
        }
        id
    }
}

struct Small<'a> {
    f: &'a Flop,
    after: Vec<Option<After>>,
    live: Vec<Card>,
    /// `[player whose values][the other's hand][own hand]`: may meet; and by unordered pair of cards, by turn card, on the
    /// flop: how much of the pot the own hand wins, on boards that neither hand blocks.
    meet: [[Row; N]; 2],
    river: Vec<[[Row; N]; 2]>,
    turn: Vec<[[Row; N]; 2]>,
    flop: [[Row; N]; 2],
    /// By live card: 1 where the hand doesn't hold it.
    free: [Vec<Row>; 2],
    /// Ways the two hands can be dealt, weighed.
    deals: f64,
}

#[derive(Clone, Copy, PartialEq)]
enum Mode {
    Learn(f32),
    /// The best reply to the other's average play.
    Best,
}

/// Flop regrets and sums a node, and one block a leaf and turn card.
struct Memory {
    flop: Vec<[Vec<f32>; 2]>,
    blocks: Vec<(usize, usize, Vec<f32>, Vec<f32>)>,
}

#[inline]
fn against(m: &[Row; N], op: &Row) -> Row {
    let mut out = ZERO;
    for (row, &w) in m.iter().zip(op) {
        if w != 0.0 {
            for h in 0..N {
                out[h] += w * row[h];
            }
        }
    }
    out
}

fn play(reg: &[f32], sum: &[f32], k: usize, average: bool, out: &mut [Row]) {
    let from = if average { sum } else { reg };
    let mut all = ZERO;
    for a in 0..k {
        for h in 0..N {
            all[h] += from[a * N + h].max(0.0);
        }
    }
    for a in 0..k {
        for h in 0..N {
            out[a][h] = if all[h] > 0.0 { from[a * N + h].max(0.0) / all[h] } else { 1.0 / k as f32 };
        }
    }
}

/// One decision: the values of its actions are asked for one by one.
#[allow(clippy::too_many_arguments)]
fn decide(
    me: usize, player: usize, k: usize, mode: Mode, mine: &Row, op: &Row, fixed: Option<&[f32]>, reg: &mut [f32], sum: &mut [f32], at: usize,
    child: &mut dyn FnMut(usize, &Row, &Row, &mut [f32], &mut [f32]) -> Row,
) -> Row {
    let mut s = [ZERO; 12];
    match fixed {
        Some(x) => (0..k).for_each(|a| s[a].copy_from_slice(&x[a * N..(a + 1) * N])),
        None => play(&reg[at..at + k * N], &sum[at..at + k * N], k, mode == Mode::Best && player != me, &mut s),
    }
    let mut out = ZERO;
    if player != me {
        for (a, row) in s.iter().enumerate().take(k) {
            let mut o = *op;
            (0..N).for_each(|h| o[h] *= row[h]);
            if o.iter().all(|&x| x == 0.0) {
                continue;
            }
            let v = child(a, mine, &o, reg, sum);
            (0..N).for_each(|h| out[h] += v[h]);
        }
        return out;
    }
    let mut v = [ZERO; 12];
    for a in 0..k {
        let mut m = *mine;
        (0..N).for_each(|h| m[h] *= s[a][h]);
        v[a] = child(a, &m, op, reg, sum);
    }
    if mode == Mode::Best && fixed.is_none() {
        out = [f32::MIN; N];
        (0..k).for_each(|a| (0..N).for_each(|h| out[h] = out[h].max(v[a][h])));
        return out;
    }
    (0..k).for_each(|a| (0..N).for_each(|h| out[h] += s[a][h] * v[a][h]));
    if let (Mode::Learn(t), None) = (mode, fixed) {
        for a in 0..k {
            for h in 0..N {
                let r = &mut reg[at + a * N + h];
                *r = (*r + v[a][h] - out[h]).max(0.0);
                sum[at + a * N + h] += t * mine[h] * s[a][h];
            }
        }
    }
    out
}

fn unordered(a: usize, b: usize) -> usize {
    let (a, b) = if a < b { (a, b) } else { (b, a) };
    b * (b - 1) / 2 + a
}

impl<'a> Small<'a> {
    fn new(bp: &File, f: &'a Flop) -> Small<'a> {
        assert!(f.combos.iter().all(|c| c.len() == N));
        let live: Vec<Card> = (0..52).filter(|c| !f.board.contains(c)).collect();
        let cards = [0, 1].map(|p| f.combos[p].iter().map(|&c| combo_cards(c)).collect::<Vec<_>>());
        let has = |p: usize, h: usize, c: Card| cards[p][h].contains(&c);
        let meet = [0, 1].map(|me: usize| {
            std::array::from_fn(|j| std::array::from_fn(|h| f32::from(!cards[me][h].iter().any(|c| cards[1 - me][j].contains(c)))))
        });
        let mut pairs: Vec<(usize, usize)> = Vec::new();
        for b in 1..49 {
            pairs.extend((0..b).map(|a| (a, b)));
        }
        let river: Vec<[[Row; N]; 2]> = pairs
            .par_iter()
            .map(|&(a, b)| {
                let board = [f.board[0], f.board[1], f.board[2], live[a], live[b]];
                let v = [0, 1].map(|p| (0..N).map(|h| strength(cards[p][h], &board)).collect::<Vec<_>>());
                [0, 1].map(|me: usize| {
                    std::array::from_fn(|j| {
                        std::array::from_fn(|h| {
                            let gone = has(me, h, live[a]) || has(me, h, live[b]) || has(1 - me, j, live[a]) || has(1 - me, j, live[b]);
                            if gone || meet_of(&meet, me, j, h) == 0.0 {
                                0.0
                            } else {
                                match v[me][h].cmp(&v[1 - me][j]) {
                                    std::cmp::Ordering::Greater => 1.0,
                                    std::cmp::Ordering::Equal => 0.5,
                                    std::cmp::Ordering::Less => 0.0,
                                }
                            }
                        })
                    })
                })
            })
            .collect();
        let mean = |list: &[usize], over: f32| -> [[Row; N]; 2] {
            [0, 1].map(|me| std::array::from_fn(|j| std::array::from_fn(|h| list.iter().map(|&i| river[i][me][j][h]).sum::<f32>() / over)))
        };
        let turn = (0..49).map(|t| mean(&(0..49).filter(|&r| r != t).map(|r| unordered(t, r)).collect::<Vec<_>>(), 44.0)).collect();
        let flop = mean(&(0..river.len()).collect::<Vec<_>>(), 990.0);
        let free = [0, 1].map(|p: usize| live.iter().map(|&c| std::array::from_fn(|h| f32::from(!has(p, h, c)))).collect());
        let mut deals = 0.0;
        for i in 0..N {
            for j in 0..N {
                deals += f.weights[0][i] * f.weights[1][j] * meet[0][j][i] as f64;
            }
        }
        let after = f
            .tree
            .nodes
            .iter()
            .zip(&f.leaves)
            .map(|(n, l)| match (&n.kind, l) {
                (Kind::End, Some((d, abs))) if abs.street() == Street::Turn => {
                    let seats = pot_seats(abs);
                    let (pot, start) = (abs.pot() as f64, abs.committed()[seats[0]] as f64);
                    let real = f.pot + n.put[0] + n.put[1];
                    let put = n.put[0];
                    // The player out of position's chips since the flop's start, in shares of the flop's pot.
                    let money = move |s: &State, take: f64| {
                        let share = (take * s.pot() as f64 - s.committed()[seats[0]] as f64 + start) / pot;
                        ((share * real - put) / f.pot) as f32
                    };
                    let mut a = After { points: Vec::new(), turn: 0, river: 0 };
                    a.grow(bp, *d, abs, seats, &money);
                    Some(a)
                }
                (Kind::End, _) => panic!("a leaf that the file can't follow"),
                _ => None,
            })
            .collect();
        Small { f, after, live, meet, river, turn, flop, free, deals }
    }

    fn memory(&self) -> Memory {
        let flop = self.f.tree.nodes.iter().map(|n| match &n.kind {
            Kind::Decision { actions, .. } => [vec![0.0; actions.len() * N], vec![0.0; actions.len() * N]],
            _ => [Vec::new(), Vec::new()],
        });
        let mut blocks = Vec::new();
        for (id, a) in self.after.iter().enumerate() {
            if let Some(a) = a {
                for t in 0..49 {
                    let len = a.turn + 49 * a.river;
                    blocks.push((id, t, vec![0.0; len], vec![0.0; len]));
                }
            }
        }
        Memory { flop: flop.collect(), blocks }
    }

    fn end(&self, me: usize, folded: Option<usize>, pay: [f32; 2], op: &Row, wins: &[Row; N]) -> Row {
        // The player in position gets the pot less the other's chips.
        let (lose, win) = if me == 0 { (pay[0], pay[1]) } else { (1.0 - pay[1], 1.0 - pay[0]) };
        let all = against(&self.meet[me], op);
        let mut out = ZERO;
        match folded {
            Some(who) => {
                let v = if who == me { lose } else { win };
                (0..N).for_each(|h| out[h] = v * all[h]);
            }
            None => {
                let w = against(wins, op);
                (0..N).for_each(|h| out[h] = lose * all[h] + (win - lose) * w[h]);
            }
        }
        out
    }

    #[allow(clippy::too_many_arguments)]
    fn go(&self, a: &After, id: usize, me: usize, mode: Mode, t: usize, r: Option<usize>, mine: &Row, op: &Row, reg: &mut [f32], sum: &mut [f32]) -> Row {
        let p = &a.points[id];
        let at = p.at + r.map_or(0, |r| a.turn + r * a.river);
        decide(me, p.player, p.next.len(), mode, mine, op, None, reg, sum, at, &mut |i, m, o, reg, sum| match &p.next[i] {
            To::End(folded, pay) => {
                let wins = match r {
                    Some(r) => &self.river[unordered(t, r)][me],
                    None => &self.turn[t][me],
                };
                self.end(me, *folded, *pay, o, wins)
            }
            To::Point(to) if a.points[*to].river && r.is_none() => {
                let mut out = ZERO;
                for r in (0..49).filter(|&r| r != t) {
                    let (fm, fo) = (&self.free[me][r], &self.free[1 - me][r]);
                    let (mut m, mut o) = (*m, *o);
                    (0..N).for_each(|h| m[h] *= fm[h]);
                    (0..N).for_each(|h| o[h] *= fo[h]);
                    let v = self.go(a, *to, me, mode, t, Some(r), &m, &o, reg, sum);
                    (0..N).for_each(|h| out[h] += fm[h] * v[h]);
                }
                out.map(|x| x / 44.0)
            }
            To::Point(to) => self.go(a, *to, me, mode, t, r, m, o, reg, sum),
        })
    }

    /// One pass for `me`: its hands' values at the start of the flop, weighed by the other's.
    fn pass(&self, mem: &mut Memory, me: usize, mode: Mode, fixed: &[Option<Vec<f32>>]) -> Row {
        let nodes = &self.f.tree.nodes;
        // Down: both players' chances at every node.
        let start = [0, 1].map(|p| std::array::from_fn(|h| self.f.weights[p][h] as f32));
        let mut reach: Vec<[Row; 2]> = vec![[ZERO; 2]; nodes.len()];
        reach[0] = start;
        for id in 0..nodes.len() {
            if let Kind::Decision { player, children, .. } = &nodes[id].kind {
                let mut s = [ZERO; 12];
                let [reg, sum] = &mem.flop[id];
                match &fixed[id] {
                    Some(x) => (0..children.len()).for_each(|a| s[a].copy_from_slice(&x[a * N..(a + 1) * N])),
                    None => play(reg, sum, children.len(), mode == Mode::Best && *player != me, &mut s),
                }
                for (a, &c) in children.iter().enumerate() {
                    reach[c] = reach[id];
                    (0..N).for_each(|h| reach[c][*player][h] *= s[a][h]);
                }
            }
        }
        // The leaves, a turn card at a time.
        let parts: Vec<(usize, Row)> = mem
            .blocks
            .par_iter_mut()
            .map(|(id, t, reg, sum)| {
                let (mut m, mut o) = (reach[*id][me], reach[*id][1 - me]);
                (0..N).for_each(|h| m[h] *= self.free[me][*t][h]);
                (0..N).for_each(|h| o[h] *= self.free[1 - me][*t][h]);
                let v = self.go(self.after[*id].as_ref().unwrap(), 0, me, mode, *t, None, &m, &o, reg, sum);
                (*id, std::array::from_fn(|h| v[h] * self.free[me][*t][h] / 45.0))
            })
            .collect();
        let mut value: Vec<Row> = vec![ZERO; nodes.len()];
        for (id, v) in parts {
            (0..N).for_each(|h| value[id][h] += v[h]);
        }
        // Up.
        for id in (0..nodes.len()).rev() {
            let (put, pot) = (nodes[id].put, self.f.pot);
            let pay = [(-put[0] / pot) as f32, ((pot + put[1]) / pot) as f32];
            match &nodes[id].kind {
                Kind::Fold { folder } => value[id] = self.end(me, Some(*folder), pay, &reach[id][1 - me], &self.flop[me]),
                Kind::Showdown => value[id] = self.end(me, None, pay, &reach[id][1 - me], &self.flop[me]),
                Kind::Decision { player, children, .. } => {
                    let [reg, sum] = &mut mem.flop[id];
                    let (mine, op) = (reach[id][me], reach[id][1 - me]);
                    // The children's values already hold the other's play.
                    value[id] = if *player != me {
                        let mut out = ZERO;
                        children.iter().for_each(|&c| (0..N).for_each(|h| out[h] += value[c][h]));
                        out
                    } else {
                        let given = &value;
                        decide(me, me, children.len(), mode, &mine, &op, fixed[id].as_deref(), reg, sum, 0, &mut |a, _, _, _, _| given[children[a]])
                    };
                }
                Kind::End => (),
            }
        }
        value[0]
    }

    fn total(&self, me: usize, v: &Row) -> f64 {
        (0..N).map(|h| self.f.weights[me][h] * v[h] as f64).sum::<f64>() / self.deals
    }

    /// Solves with some flop nodes fixed: what `me` surely gets, and what it could get at most, in shares of the pot.
    fn solve(&self, rounds: u32, me: usize, fixed: &[Option<Vec<f32>>]) -> ([f64; 2], Memory) {
        let mut mem = self.memory();
        for t in 1..=rounds {
            for p in 0..2 {
                self.pass(&mut mem, p, Mode::Learn(t as f32), fixed);
            }
        }
        let other = self.pass(&mut mem, 1 - me, Mode::Best, fixed);
        let mine = self.pass(&mut mem, me, Mode::Best, fixed);
        ([1.0 - self.total(1 - me, &other), self.total(me, &mine)], mem)
    }
}

fn meet_of(m: &[[Row; N]; 2], me: usize, j: usize, h: usize) -> f32 {
    m[me][j][h]
}

fn full(agent: &Search6<Arc<Buckets>>, spot: &Spot, seed: u64, ways: &[String], rounds: u32) {
    let bp = &agent.bp;
    let mut f = flop_of(agent, &spot.state);
    // N hands a player, drawn by their chance, each as likely as the next.
    let mut rng = cfr::Rng::new(mix(seed ^ mix(spot.deal ^ 0x6675)));
    for p in 0..2 {
        let mut w = f.weights[p].clone();
        let mut some = Vec::new();
        while some.len() < N {
            let mut x = rng.next_f64() * w.iter().sum::<f64>();
            let i = w.iter().position(|&y| { x -= y; x < 0.0 }).unwrap_or(w.len() - 1);
            if w[i] > 0.0 {
                some.push(f.combos[p][i]);
                w[i] = 0.0;
            }
        }
        some.sort_unstable();
        f.combos[p] = some;
        f.weights[p] = vec![1.0; N];
    }
    f.equity = flop_equity(&f.board, [&f.combos[0], &f.combos[1]]);
    let t0 = Instant::now();
    let small = Small::new(bp, &f);
    let points: usize = small.after.iter().flatten().map(|a| a.points.len()).sum();
    let free = vec![None; f.tree.nodes.len()];
    let ([low, high], mem) = small.solve(rounds, 0, &free);
    let solve_s = t0.elapsed().as_secs_f64();
    let mut lines = serde_json::Map::new();
    let mut add = |name: &str, sigma: &[Vec<f64>]| {
        // Each side's flop play held fast, all the rest free. The value of the free game is between low and high.
        let mut out = [0.0; 2];
        let mut open = [0.0; 2];
        for me in 0..2 {
            let mut fixed: Vec<Option<Vec<f32>>> = vec![None; f.tree.nodes.len()];
            for (id, n) in f.tree.nodes.iter().enumerate() {
                if let Kind::Decision { player, actions, .. } = &n.kind {
                    if *player == me {
                        let k = actions.len();
                        fixed[id] = Some((0..k * N).map(|x| sigma[id][(x % N) * k + x / N] as f32).collect());
                    }
                }
            }
            let ([a, b], _) = small.solve(rounds, me, &fixed);
            let best = if me == 0 { (low + high) / 2.0 } else { 1.0 - (low + high) / 2.0 };
            out[me] = 100.0 * (best - (a + b) / 2.0);
            open[me] = 100.0 * (b - a) / 2.0;
        }
        eprintln!("  {name}: gives up {out:.3?} % of the pot, known to {open:.3?}");
        lines.insert(name.into(), json!({"gives_up": out, "known_to": open}));
    };
    // The game's own answer, as a check of the instrument: it must give up nothing.
    let answer: Vec<Vec<f64>> = f.tree.nodes.iter().enumerate().map(|(id, n)| match &n.kind {
        Kind::Decision { actions, .. } => {
            let k = actions.len();
            let mut s = [ZERO; 12];
            play(&mem.flop[id][0], &mem.flop[id][1], k, true, &mut s);
            (0..N * k).map(|x| s[x % k][x / k] as f64).collect()
        }
        _ => Vec::new(),
    }).collect();
    drop(mem);
    add("answer", &answer);
    for way in ways {
        let sigma = match way.as_str() {
            "file" => f.file_play(bp).node,
            "equity" => {
                let (own, sizes) = f.own();
                let leaves = f.tree.nodes.iter().map(|n| if matches!(n.kind, Kind::End) { Leaf::Equity } else { Leaf::None }).collect();
                solve_until(&f.problem(leaves, own, sizes), 0.001, 2_000, true, Play::Average, None, None).strategy
            }
            w => {
                let (classes, sizes, leaves) = f.way(bp, w, mix(seed ^ mix(spot.deal ^ 0x6c69) ^ 5));
                solve_until(&f.problem(leaves, classes, sizes), 0.001, 2_000, true, Play::Average, None, None).strategy
            }
        };
        add(way, &sigma);
    }
    let _: &[Card] = &small.live;
    let line: Value = json!({"deal": spot.deal, "pot": f.pot, "points": points, "solve_seconds": solve_s, "answer_known_to": 50.0 * (high - low), "ways": lines});
    println!("{line}");
}
