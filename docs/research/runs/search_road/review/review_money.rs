#![allow(dead_code, unused_imports)]
//! REVIEW, LAB: what it costs to value a leaf with the file's pot and stacks instead of the real ones, after sizes the
//! file doesn't know (`docs/research/runs/search_road/REVIEW_1.md`). Needs `real_chips.patch` on `live.rs`.
//!
//! review_money --file F --tables DIR --spots N --seed S [--judge RUNOUTS]
//!     flops of two from the seven open tables of weaker players where some leaf's depth is off by over 10%. Both ways see the
//!     same cards; the judge has the real chips, every hand by itself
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
    let spots = collect(&agent.bp, SpotKind::Flop2, get("spots", 40) as usize, seed, 1_000_000, None);
    let (mut seen, mut off) = (0, 0);
    let check = one_flop;
    for spot in spots.iter().filter(|s| s.table != "copies") {
        seen += 1;
        off += u32::from(check(&agent, spot, seed, get("judge", 490) as usize));
    }
    eprintln!("{seen} flops, {off} with a leaf off by over 10%");
}

fn depth(s: &State) -> f64 {
    let q = pot_seats(s);
    s.stacks()[q[0]].min(s.stacks()[q[1]]) as f64 / s.pot() as f64
}

fn one_flop(agent: &Search6<Arc<Buckets>>, spot: &Spot, seed: u64, judge: usize) -> bool {
    let (bp, f) = (&agent.bp, flop_of(agent, &spot.state));
    let far = f.leaves.iter().zip(&f.tree.nodes).filter_map(|(l, n)| l.as_ref().map(|(_, a)| (depth(a) / depth(&n.state)).ln().abs())).fold(0.0, f64::max);
    if far < 1.1f64.ln() || f.leaves.iter().zip(&f.tree.nodes).any(|(l, n)| matches!(n.kind, Kind::End) && l.as_ref().is_none_or(|x| x.1.street() != Street::Turn)) {
        return false;
    }
    let bucketer = bp.game().bucketer();
    let combos = [&f.combos[0][..], &f.combos[1][..]];
    // Tables with the file's chips or the real ones.
    let tables = |draw: &Draw, classes: &[Vec<u32>; 2], sizes: [usize; 2], cards: &Runouts, real: bool| {
        f.ends_real(|d, abs, now| {
            let rest = if real { Rest::with_real_chips(bp, d, abs, now) } else { Rest::new(bp, d, abs) };
            rest.expect("a start of the turn").table(cards, [&classes[0], &classes[1]], sizes, draw, 0)
        })
    };
    let (own, sizes) = f.own();
    let draw = Draw { runouts: judge, partners: 0, seed: mix(seed ^ mix(spot.deal) ^ 0x7472_7574) };
    let cards = Runouts::new(bucketer, &f.board, combos, &draw);
    let truth = tables(&draw, &own, sizes, &cards, true);
    let filed = tables(&draw, &own, sizes, &cards, false);
    let (mut square, mut n) = (0.0, 0.0);
    for (a, b) in truth.iter().zip(&filed) {
        let (Leaf::Table(a), Leaf::Table(b)) = (a, b) else { continue };
        for side in 0..2 {
            let all: f64 = f.weights[side].iter().sum();
            let (x, y) = (worth(&f, a, &own, sizes, side), worth(&f, b, &own, sizes, side));
            square += x.iter().zip(&y).zip(&f.weights[side]).map(|((x, y), w)| w / all * (x[0] - y[0]).powi(2)).sum::<f64>();
            n += 1.0;
        }
    }
    drop(filed);
    let p = f.problem(truth, own, sizes);
    let few = Draw { runouts: 490, partners: 8, seed: mix(seed ^ mix(spot.deal ^ 0x6c69) ^ 5) };
    let cards = Runouts::new(bucketer, &f.board, combos, &few);
    let made = [0, 1].map(|p| cards.classes(p, 200, Alike::Spread));
    let sizes = [made[0].1, made[1].1];
    let classes = made.map(|m| m.0);
    let mut out = Vec::new();
    for real in [false, true] {
        let q = f.problem(tables(&few, &classes, sizes, &cards, real), classes.clone(), sizes);
        let s = solve_until(&q, 0.005, 800, true, Play::Average, None, None);
        let mut solver = Solver::new(&p);
        solver.parallel = true;
        let sigma = Sigma { node: s.strategy, leaf: s.picks };
        out.push((100.0 * solver.exploitability_of(&sigma), 100.0 * solver.best_response_to(1 - f.searcher, &sigma) / f.pot));
    }
    println!(
        "{}",
        json!({"deal": spot.deal, "table": spot.table, "pot": f.pot, "depth_off_by": far.exp() - 1.0, "value_error": 100.0 * f64::sqrt(square / n),
               "file_chips": {"exploitable": out[0].0, "other_wins": out[0].1}, "real_chips": {"exploitable": out[1].0, "other_wins": out[1].1}})
    );
    true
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

    fn ends_real(&self, mut value: impl FnMut(u32, &State, &State) -> Vec<f32>) -> Vec<Leaf> {
        let mut now = self.tree.nodes.iter().filter(|n| matches!(n.kind, Kind::End)).map(|n| n.state.clone()).collect::<Vec<_>>().into_iter();
        self.ends_all(|d, abs| value(d, abs, &now.next().unwrap()))
    }

    fn ends_all(&self, mut value: impl FnMut(u32, &State) -> Vec<f32>) -> Vec<Leaf> {
        self.ends(|_, d, abs| value(d, abs))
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

