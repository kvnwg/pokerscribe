//! Audit prototype (search lane): a vector-form CFR for a river pot of three (or more)
//! against the crate's hand-sampled MCCFR on the same spot, judged by the crate's own exact
//! NashConv. Every hand of a seat's range is updated on every visit; the opponents' hands are
//! treated as independent of each other (only the cards they share with the traverser's own
//! hand are removed), so an ending costs O(hands). The NashConv is exact (true card removal).
//!
//! vec_river [players] [hands] [seed] [menu: r1|wide] [seconds] [what: vec|mc|both]
use std::time::Instant;

use abstract_game::{Menus, Size};
use cfr::Rng;
use lbr::{card_mask, combo_cards, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, Street};
use search::multi::game::round_start;
use search::multi::tree::Kind;
use search::multi::exact::root_actions;
use search::multi::{exact_on, DepthRule, ExactHands, LaterHands, MultiFix, MultiSettings, MultiSolve, MultiSpot, RootKeys};

/// Hands known by equal-size strength classes on the river (a stand-in for the blueprint's buckets).
struct Classes(Vec<u32>);
impl LaterHands for Classes {
    fn hand_id(&self, hole: [Card; 2], _b: &[Card]) -> u32 {
        self.0[lbr::combo_index(hole[0], hole[1])]
    }
}


struct Board {
    rank: Vec<u32>,
}

/// One seat's hands: combo numbers, weights, cards, and the hands' order by rank.
struct Side {
    combos: Vec<u16>,
    cards: Vec<[u8; 2]>,
    w: Vec<f32>,
    /// Indices into `combos`, weakest first, with group starts by equal rank over ALL seats:
    order: Vec<u16>,
    /// rank class number (dense over every live combo of the board) of each hand
    class: Vec<u16>,
}

struct Vecs<'a> {
    game: &'a search::multi::MultiGame<ExactHands>,
    sides: Vec<Side>,
    seats: Vec<usize>,
    /// per node: regrets and strategy sums [a * n + h]
    regret: Vec<Vec<f32>>,
    sum: Vec<Vec<f32>>,
    t: f64,
    ends: u64,
}

/// Mass of a seat's hands below, equal and above each of `mine`'s hands, without the hands
/// that share a card with it.
fn masses(me: &Side, him: &Side, r: &[f32], out: &mut [Vec<f32>; 3]) {
    let mut tot = 0f32;
    let mut card = [0f32; 52];
    for (h, &x) in r.iter().enumerate() {
        if x != 0.0 {
            tot += x;
            card[him.cards[h][0] as usize] += x;
            card[him.cards[h][1] as usize] += x;
        }
    }
    let mut below = 0f32;
    let mut bcard = [0f32; 52];
    let mut j = 0;
    let mut i = 0;
    let (n, m) = (me.order.len(), him.order.len());
    while i < n {
        let c = me.class[me.order[i] as usize];
        // his hands of a lower class
        while j < m && him.class[him.order[j] as usize] < c {
            let h = him.order[j] as usize;
            let x = r[h];
            if x != 0.0 {
                below += x;
                bcard[him.cards[h][0] as usize] += x;
                bcard[him.cards[h][1] as usize] += x;
            }
            j += 1;
        }
        // his hands of my class
        let mut e = 0f32;
        let start = j;
        let mut k = j;
        while k < m && him.class[him.order[k] as usize] == c {
            e += r[him.order[k] as usize];
            k += 1;
        }
        while i < n && me.class[me.order[i] as usize] == c {
            let h = me.order[i] as usize;
            let [a, b] = me.cards[h];
            let mut eq = 0f32;
            if e != 0.0 {
                for q in start..k {
                    let g = him.order[q] as usize;
                    let [x, y] = him.cards[g];
                    if x != a && x != b && y != a && y != b {
                        eq += r[g];
                    }
                }
            }
            let lo = below - bcard[a as usize] - bcard[b as usize];
            // the same two cards held by both would be subtracted twice; same class, so not in `below`
            let all = tot - card[a as usize] - card[b as usize] + same(him, r, me.combos[h]);
            out[0][h] = lo;
            out[1][h] = eq;
            out[2][h] = all - lo - eq;
            i += 1;
        }
    }
}
fn same(him: &Side, r: &[f32], combo: u16) -> f32 {
    match him.combos.binary_search(&combo) {
        Ok(i) => r[i],
        Err(_) => 0.0,
    }
}

impl Vecs<'_> {
    fn new<'g>(game: &'g search::multi::MultiGame<ExactHands>, b: &Board) -> Vecs<'g> {
        let mut ranks: Vec<u32> = vec![];
        for r in game.ranges() {
            for &c in &r.combos {
                ranks.push(b.rank[c as usize]);
            }
        }
        ranks.sort();
        ranks.dedup();
        let sides = game
            .ranges()
            .iter()
            .map(|r| {
                let class: Vec<u16> = r.combos.iter().map(|&c| ranks.binary_search(&b.rank[c as usize]).unwrap() as u16).collect();
                let mut order: Vec<u16> = (0..r.combos.len() as u16).collect();
                order.sort_by_key(|&i| class[i as usize]);
                assert!(r.combos.windows(2).all(|x| x[0] < x[1]));
                Side {
                    combos: r.combos.clone(),
                    cards: r.combos.iter().map(|&c| combo_cards(c as usize)).collect(),
                    w: r.weights.iter().map(|&x| x as f32).collect(),
                    order,
                    class,
                }
            })
            .collect::<Vec<_>>();
        let seats: Vec<usize> = game.ranges().iter().map(|r| r.seat).collect();
        let tree = game.tree();
        let size = |id: u32| {
            let n = tree.node(id);
            if n.kind != Kind::Decision {
                return 0;
            }
            let k = seats.iter().position(|&s| s == n.seat as usize).unwrap();
            tree.num_actions(id) * sides[k].combos.len()
        };
        let regret: Vec<Vec<f32>> = (0..tree.len() as u32).map(|i| vec![0.0; size(i)]).collect();
        let sum = regret.clone();
        Vecs { game, sides, seats, regret, sum, t: 0.0, ends: 0 }
    }
    fn strategy(&self, node: u32, m: usize, n: usize, out: &mut [f32]) {
        let r = &self.regret[node as usize];
        let mut tot = vec![0f32; n];
        for a in 0..m {
            for h in 0..n {
                let x = r[a * n + h].max(0.0);
                out[a * n + h] = x;
                tot[h] += x;
            }
        }
        let u = 1.0 / m as f32;
        for a in 0..m {
            for h in 0..n {
                out[a * n + h] = if tot[h] > 0.0 { out[a * n + h] / tot[h] } else { u };
            }
        }
    }
    fn iterate(&mut self) {
        self.t += 1.0;
        for k in 0..self.sides.len() {
            let reach: Vec<Vec<f32>> = self.sides.iter().map(|s| s.w.clone()).collect();
            self.walk(0, k, &reach);
        }
    }
    fn walk(&mut self, node: u32, k: usize, reach: &[Vec<f32>]) -> Vec<f32> {
        let game = self.game;
        let tree = game.tree();
        let nd = tree.node(node);
        let n = self.sides[k].combos.len();
        match nd.kind {
            Kind::Terminal => self.terminal(node, k, reach),
            Kind::Decision => {
                let j = self.seats.iter().position(|&s| s == nd.seat as usize).unwrap();
                let m = tree.num_actions(node);
                let nj = self.sides[j].combos.len();
                let mut s = vec![0f32; m * nj];
                self.strategy(node, m, nj, &mut s);
                let mut next = reach.to_vec();
                if j == k {
                    let mut vals = Vec::with_capacity(m);
                    for a in 0..m {
                        for h in 0..n {
                            next[k][h] = reach[k][h] * s[a * n + h];
                        }
                        vals.push(self.walk(tree.child(node, a), k, &next));
                    }
                    let mut v = vec![0f32; n];
                    for a in 0..m {
                        for h in 0..n {
                            v[h] += s[a * n + h] * vals[a][h];
                        }
                    }
                    let t = self.t;
                    let pos = (t.powf(1.5) / (t.powf(1.5) + 1.0)) as f32;
                    let neg = 0.5f32;
                    let g = ((t / (t + 1.0)).powi(2)) as f32;
                    let r = &mut self.regret[node as usize];
                    let q = &mut self.sum[node as usize];
                    for a in 0..m {
                        for h in 0..n {
                            let x = &mut r[a * n + h];
                            *x += vals[a][h] - v[h];
                            *x *= if *x > 0.0 { pos } else { neg };
                            let y = &mut q[a * n + h];
                            *y = (*y + reach[k][h] * s[a * n + h]) * g;
                        }
                    }
                    v
                } else {
                    let mut v = vec![0f32; n];
                    for a in 0..m {
                        let mut any = false;
                        for h in 0..nj {
                            let x = reach[j][h] * s[a * nj + h];
                            next[j][h] = x;
                            any |= x != 0.0;
                        }
                        if !any {
                            continue;
                        }
                        let c = self.walk(tree.child(node, a), k, &next);
                        for h in 0..n {
                            v[h] += c[h];
                        }
                    }
                    v
                }
            }
            _ => unreachable!("a river subgame"),
        }
    }
    fn terminal(&mut self, node: u32, k: usize, reach: &[Vec<f32>]) -> Vec<f32> {
        self.ends += 1;
        let tree = self.game.tree();
        let n = self.sides[k].combos.len();
        let others: Vec<usize> = (0..self.sides.len()).filter(|&j| j != k).collect();
        let ms: Vec<[Vec<f32>; 3]> = others
            .iter()
            .map(|&j| {
                let mut o = [vec![0f32; n], vec![0f32; n], vec![0f32; n]];
                masses(&self.sides[k], &self.sides[j], &reach[j], &mut o);
                o
            })
            .collect();
        let mut out = vec![0f32; n];
        let p = others.len();
        let all = 3usize.pow(p as u32);
        for code in 0..all {
            let mut ranks = [0u32; nlhe::MAX_PLAYERS];
            ranks[self.seats[k]] = 1;
            let mut c = code;
            let mut cl = [0usize; 6];
            for i in 0..p {
                cl[i] = c % 3;
                ranks[self.seats[others[i]]] = cl[i] as u32;
                c /= 3;
            }
            let f = tree.payoff(node, &ranks, self.seats[k]) as f32;
            if f == 0.0 {
                continue;
            }
            if p == 2 {
                let (x, y) = (&ms[0][cl[0]], &ms[1][cl[1]]);
                for h in 0..n {
                    out[h] += f * x[h] * y[h];
                }
            } else {
                for h in 0..n {
                    let mut x = f;
                    for i in 0..p {
                        x *= ms[i][cl[i]][h];
                    }
                    out[h] += x;
                }
            }
        }
        out
    }
    /// The average strategy of every hand at `node`, [a * n + h].
    fn avg_all(&self, node: u32) -> Vec<f32> {
        let seat = self.game.tree().node(node).seat as usize;
        let k = self.seats.iter().position(|&s| s == seat).unwrap();
        let n = self.sides[k].combos.len();
        let q = &self.sum[node as usize];
        let m = q.len() / n;
        let mut o = vec![0f32; m * n];
        for h in 0..n {
            let t: f32 = (0..m).map(|a| q[a * n + h]).sum();
            for a in 0..m {
                o[a * n + h] = if t > 0.0 { q[a * n + h] / t } else { 1.0 / m as f32 };
            }
        }
        o
    }
    /// `k`'s values below `node`, everyone (k too) playing the average.
    fn follow(&mut self, node: u32, k: usize, reach: &[Vec<f32>], avg: &[Vec<f32>]) -> Vec<f32> {
        let tree = self.game.tree();
        let nd = tree.node(node);
        if nd.kind == Kind::Terminal {
            return self.terminal(node, k, reach);
        }
        let n = self.sides[k].combos.len();
        let j = self.seats.iter().position(|&s| s == nd.seat as usize).unwrap();
        let nj = self.sides[j].combos.len();
        let m = tree.num_actions(node);
        let s = &avg[node as usize];
        let mut v = vec![0f32; n];
        for a in 0..m {
            let child = tree.child(node, a);
            if j == k {
                let c = self.follow(child, k, reach, avg);
                for h in 0..n {
                    v[h] += s[a * n + h] * c[h];
                }
            } else {
                let mut next = reach.to_vec();
                for h in 0..nj {
                    next[j][h] *= s[a * nj + h];
                }
                let c = self.follow(child, k, &next, avg);
                for h in 0..n {
                    v[h] += c[h];
                }
            }
        }
        v
    }
    fn average(&self, node: u32, combo: usize, out: &mut [f64]) {
        let seat = self.game.tree().node(node).seat as usize;
        let k = self.seats.iter().position(|&s| s == seat).unwrap();
        let n = self.sides[k].combos.len();
        let h = self.sides[k].combos.binary_search(&(combo as u16)).unwrap();
        let m = out.len();
        let q = &self.sum[node as usize];
        let t: f64 = (0..m).map(|a| q[a * n + h] as f64).sum();
        for a in 0..m {
            out[a] = if t > 0.0 { q[a * n + h] as f64 / t } else { 1.0 / m as f64 };
        }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let arg = |i: usize, d: &str| args.get(i).cloned().unwrap_or(d.to_string());
    let players: usize = arg(1, "3").parse().unwrap();
    let hands: usize = arg(2, "200").parse().unwrap();
    let seed: u64 = arg(3, "1").parse().unwrap();
    let menu = arg(4, "r1");
    let secs: f64 = arg(5, "20").parse().unwrap();
    let what = arg(6, "both");
    let board: Vec<Card> = "Kh 8d 5c Qs 2h".split_whitespace().map(|s| parse_card(s).unwrap()).collect();
    let config = Config::new(&vec![10_000; players], 50, 100, 0, 0).unwrap();
    let raised: u32 = std::env::var("RAISE").map_or(0, |s| s.parse().unwrap());
    let mut actions = if raised > 0 {
        // a raise called by everyone (the pot is players x the raise)
        let mut a = vec![Action::RaiseTo(raised)];
        a.extend(vec![Action::Call; players - 1]);
        a
    } else {
        let mut a = vec![Action::Call; players - 1];
        a.push(Action::Check);
        a
    };
    while round_start(&config, &actions).street() != Street::River {
        actions.push(Action::Check);
    }
    let start = round_start(&config, &actions);
    let ranges: Vec<Vec<f64>> = (0..players)
        .map(|k| {
            let mask = card_mask(&board);
            let mut rng = Rng::new(seed * 1000 + k as u64);
            let mut w = vec![0.0; NUM_COMBOS];
            let mut placed = 0;
            while placed < hands.min(1081) {
                let c = rng.below(NUM_COMBOS);
                let [a, b] = combo_cards(c);
                if mask & ((1 << a) | (1 << b)) != 0 || w[c] > 0.0 {
                    continue;
                }
                w[c] = 0.05 + rng.next_f64();
                placed += 1;
            }
            w
        })
        .collect();
    use Size::*;
    let later = if menu == "r1" {
        vec![vec![Pot(0.5), Pot(1.0)], vec![AllIn], vec![]]
    } else {
        vec![vec![Pot(0.33), Pot(0.75), Pot(1.5), AllIn], vec![Pot(1.0), AllIn], vec![AllIn], vec![]]
    };
    let menus = Menus { streets: [vec![vec![Times(2.5)]], later.clone(), later.clone(), later], limp: true };
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: ranges.iter().map(|r| Some(&r[..])).collect(),
        extras: &[],
        depth: DepthRule::END,
        rollout: None,
        frozen: &[],
    };
    let settings = MultiSettings { threads: 1, batch: 64, seed, prune: 0.0, linear_until: Some(u64::MAX), ..MultiSettings::default() };
    let mut solve = MultiSolve::new(&spot, &menus, ExactHands, &settings).unwrap();
    println!("{players} players, {hands} hands, menu {menu}: {} decision points, {} nodes", solve.tree().decisions(), solve.tree().len());
    if what == "loss" {
        return loss(&spot, &menus, &board, seed, &args);
    }
    if what == "round" {
        return round_loss(&spot, &menus, &board, seed, &args);
    }
    if what != "mc" {
        let mut rank = vec![0u32; NUM_COMBOS];
        let mask = card_mask(&board);
        for c in 0..NUM_COMBOS {
            let [a, b] = combo_cards(c);
            if mask & ((1 << a) | (1 << b)) == 0 {
                let mut h = eval::Hand::new();
                for x in board.iter().chain(&[a, b]) {
                    h = h.add(eval::Card::from_index(*x).unwrap());
                }
                rank[c] = h.eval().value() as u32;
            }
        }
        let b = Board { rank };
        let mut v = Vecs::new(solve.game(), &b);
        let (mut used, mut next) = (0.0, 4);
        while used < secs && next <= 4096 {
            let t = Instant::now();
            while (v.t as usize) < next {
                v.iterate();
            }
            used += t.elapsed().as_secs_f64();
            let r = exact_on(solve.game(), &|n: u32, c: usize, o: &mut [f64]| v.average(n, c, o), 1);
            println!("  vec {next:>5} iterations {used:>8.3} s  NashConv {:.3}% of the pot", 100.0 * r.nash_conv_share());
            next *= 2;
        }
    }
    if what != "vec" {
        let (mut used, mut next) = (0.0, 4096u64);
        while used < secs {
            let t = Instant::now();
            solve.run(next - solve.iterations());
            used += t.elapsed().as_secs_f64();
            let r = exact_on(solve.game(), &solve.average_policy(), 1);
            println!("  mc {next:>9} iterations {used:>8.3} s  NashConv {:.3}% of the pot", 100.0 * r.nash_conv_share());
            next *= 4;
        }
    }
}

fn ranks_of(board: &[Card]) -> Vec<u32> {
    let mut rank = vec![0u32; NUM_COMBOS];
    let mask = card_mask(board);
    for c in 0..NUM_COMBOS {
        let [a, b] = combo_cards(c);
        if mask & ((1 << a) | (1 << b)) == 0 {
            let mut h = eval::Hand::new();
            for x in board.iter().chain(&[a, b]) {
                h = h.add(eval::Card::from_index(*x).unwrap());
            }
            rank[c] = h.eval().value() as u32;
        }
    }
    rank
}

/// The loss (share of the pot) of the first decision's play, hand by hand, against a
/// converged solve: S's setting (4,096 iterations, exact hands), S_fix's (focus and classes),
/// and the vector solver at a few iterations.
fn loss(spot: &MultiSpot, menus: &Menus, board: &[Card], seed: u64, args: &[String]) {
    let budget: u64 = args.get(7).map_or(4096, |s| s.parse().unwrap());
    let classes: usize = args.get(8).map_or(30, |s| s.parse().unwrap());
    let settings = MultiSettings { threads: 1, batch: 64, seed, prune: 0.001, linear_until: Some(u64::MAX), ..MultiSettings::default() };
    let solve = MultiSolve::new(spot, menus, ExactHands, &settings).unwrap();
    let game = solve.game();
    let b = Board { rank: ranks_of(board) };
    let mut v = Vecs::new(game, &b);
    let mut rows: Vec<(usize, f64, Vec<Vec<f64>>)> = vec![];
    let tree = game.tree();
    let m = tree.num_actions(0);
    let combos: Vec<usize> = game.ranges()[v.seats.iter().position(|&s| s == tree.node(0).seat as usize).unwrap()].combos.iter().map(|&c| c as usize).collect();
    let t = Instant::now();
    for it in [4usize, 8, 16, 32, 64, 128, 512] {
        while (v.t as usize) < it {
            v.iterate();
        }
        let mut r = vec![];
        for &c in &combos {
            let mut o = vec![0.0; m];
            v.average(0, c, &mut o);
            r.push(o);
        }
        rows.push((it, t.elapsed().as_secs_f64(), r));
    }
    let policy = |n: u32, c: usize, o: &mut [f64]| v.average(n, c, o);
    let r = exact_on(game, &policy, 1);
    let q = root_actions(game, &policy);
    let pot = r.pot;
    println!("  reference: 512 vector iterations, NashConv {:.2}% of the pot; root seat {} with {} actions {:?}", 100.0 * r.nash_conv_share(), q.seat, m, tree.actions(0).collect::<Vec<_>>());
    let val = |a: usize, c: usize| q.values[a][c] / q.mass[c] / pot;
    let one = |c: usize, row: &[f64]| -> f64 {
        let best = (0..m).map(|a| val(a, c)).fold(f64::MIN, f64::max);
        best - (0..m).map(|a| row[a] * val(a, c)).sum::<f64>()
    };
    let wt = |c: usize| q.weights[c] * q.mass[c];
    let avg = |f: &dyn Fn(usize, usize) -> Option<f64>| -> (f64, f64) {
        let (mut s, mut w, mut all) = (0.0, 0.0, 0.0);
        for (i, &c) in combos.iter().enumerate() {
            all += wt(c);
            if let Some(x) = f(i, c) {
                s += x * wt(c);
                w += wt(c);
            }
        }
        (100.0 * s / w, 100.0 * w / all)
    };
    let u = vec![1.0 / m as f64; m];
    println!("  loss of the first decision, % of the pot: uniform {:.2}; always the first action (check) {:.2}", avg(&|_, c| Some(one(c, &u))).0,
        avg(&|_, c| { let mut o = vec![0.0; m]; o[0] = 1.0; Some(one(c, &o)) }).0);
    for (it, secs, r) in &rows {
        println!("  vec {it:>4} iterations {secs:>7.3} s: {:.2}", avg(&|i, c| Some(one(c, &r[i]))).0);
    }
    // S: one solve serves every hand; several seeds.
    let (mut l, mut met, mut secs) = (vec![], vec![], 0.0);
    let mut shove = vec![];
    for k in 0..8u64 {
        let set = MultiSettings { seed: seed * 100 + k, ..settings.clone() };
        let t = Instant::now();
        let mut s = MultiSolve::new_with(spot, menus, ExactHands, &set, &MultiFix { focus: None, keys: RootKeys::Exact, count: true }).unwrap();
        s.run(budget);
        secs += t.elapsed().as_secs_f64();
        let x = avg(&|_, c| {
            s.updates(0, c)?;
            let mut o = vec![0.0; m];
            s.strategy(0, c, &mut o);
            Some(one(c, &o))
        });
        l.push(x.0);
        met.push(x.1);
        let big = avg(&|_, c| { s.updates(0, c)?; let mut o = vec![0.0; m]; s.strategy(0, c, &mut o); Some(o[m - 1]) });
        shove.push(big.0);
    }
    let mean = |x: &[f64]| x.iter().sum::<f64>() / x.len() as f64;
    println!("  S (exact hands), {budget} iterations, {:.3} s a solve: {:.2} (rows met {:.0}% of the weight; last action {:.0}% of the time)", secs / 8.0, mean(&l), mean(&met), mean(&shove));
    let last_ref = avg(&|i, _| Some(rows[rows.len() - 1].2[i][m - 1])).0;
    println!("  the reference plays the last action {last_ref:.0}% of the time");
    // S_fix: a solve a hand.
    let mut live: Vec<(u32, usize)> = (0..NUM_COMBOS).filter(|&c| b.rank[c] > 0).map(|c| (b.rank[c], c)).collect();
    live.sort();
    let mut cls = vec![0u32; NUM_COMBOS];
    for (i, &(_, c)) in live.iter().enumerate() {
        cls[c] = (i * classes / live.len()) as u32;
    }
    let mut rng = Rng::new(seed + 99);
    let tot: f64 = combos.iter().map(|&c| wt(c)).sum();
    for (name, keys, focus) in [("S_fix (focus, classes)", RootKeys::Bucket, true), ("classes only", RootKeys::Bucket, false), ("focus only", RootKeys::Exact, true)] {
        let (mut sum, mut sq, mut n, mut secs, mut sh) = (0.0, 0.0, 0.0, 0.0, 0.0);
        for k in 0..60u64 {
            let mut x = rng.next_f64() * tot;
            let mut hand = combos[0];
            for &c in &combos {
                hand = c;
                x -= wt(c);
                if x <= 0.0 {
                    break;
                }
            }
            let set = MultiSettings { seed: seed * 1000 + k, ..settings.clone() };
            let t = Instant::now();
            let fix = MultiFix { focus: if focus { Some((q.seat, hand)) } else { None }, keys, count: true };
            let mut s = MultiSolve::new_with(spot, menus, Classes(cls.clone()), &set, &fix).unwrap();
            s.run(budget);
            secs += t.elapsed().as_secs_f64();
            let mut o = vec![0.0; m];
            s.strategy(0, hand, &mut o);
            let e = 100.0 * one(hand, &o);
            sum += e;
            sq += e * e;
            n += 1.0;
            sh += o[m - 1];
        }
        let mean = sum / n;
        println!("  {name}, {classes} classes, {budget} iterations, {:.3} s a solve: {mean:.2} +- {:.2} (last action {:.0}%)", secs / n, ((sq / n - mean * mean) / n).sqrt(), 100.0 * sh / n);
    }
}

/// One decision of the round as the reference reaches it.
struct Spotted {
    node: u32,
    k: usize,
    m: usize,
    /// weight of each hand here: own reach times the others' mass
    wt: Vec<f64>,
    /// loss basis: action values per hand, share of the pot at the root
    q: Vec<Vec<f64>>,
}

/// The loss over every decision of the river round, each weighted by how often the reference
/// reaches it, in % of the pot at the start of the round, per three-way river, per seat.
fn round_loss(spot: &MultiSpot, menus: &Menus, board: &[Card], seed: u64, args: &[String]) {
    let budget: u64 = args.get(7).map_or(4096, |s| s.parse().unwrap());
    let classes: usize = args.get(8).map_or(30, |s| s.parse().unwrap());
    let settings = MultiSettings { threads: 1, batch: 64, seed, prune: 0.001, linear_until: Some(u64::MAX), ..MultiSettings::default() };
    let solve = MultiSolve::new(spot, menus, ExactHands, &settings).unwrap();
    let game = solve.game();
    let tree = game.tree();
    let b = Board { rank: ranks_of(board) };
    let mut v = Vecs::new(game, &b);
    let mut marks = vec![];
    let t = Instant::now();
    for it in [16usize, 32, 64, 128, 512] {
        while (v.t as usize) < it {
            v.iterate();
        }
        let a: Vec<Vec<f32>> = (0..tree.len() as u32).map(|i| if tree.node(i).kind == Kind::Decision { v.avg_all(i) } else { vec![] }).collect();
        marks.push((it, t.elapsed().as_secs_f64(), a));
    }
    let r = exact_on(game, &|n: u32, c: usize, o: &mut [f64]| v.average(n, c, o), 1);
    let pot = r.pot;
    let avg = marks[marks.len() - 1].2.clone();
    // Every decision, its reach and its action values.
    let mut spots: Vec<Spotted> = vec![];
    let root: Vec<Vec<f32>> = v.sides.iter().map(|s| s.w.clone()).collect();
    let mut stack = vec![(0u32, root)];
    let mut total = 0f64;
    while let Some((id, reach)) = stack.pop() {
        if tree.node(id).kind != Kind::Decision {
            continue;
        }
        let k = v.seats.iter().position(|&s| s == tree.node(id).seat as usize).unwrap();
        let n = v.sides[k].combos.len();
        let m = tree.num_actions(id);
        let mut mass = vec![1f64; n];
        for j in 0..v.sides.len() {
            if j != k {
                let mut o = [vec![0f32; n], vec![0f32; n], vec![0f32; n]];
                masses(&v.sides[k], &v.sides[j], &reach[j], &mut o);
                for h in 0..n {
                    mass[h] *= (o[0][h] + o[1][h] + o[2][h]).max(0.0) as f64;
                }
            }
        }
        let wt: Vec<f64> = (0..n).map(|h| reach[k][h] as f64 * mass[h]).collect();
        if id == 0 {
            total = wt.iter().sum();
        }
        let q = (0..m)
            .map(|a| {
                let c = v.follow(tree.child(id, a), k, &reach, &avg);
                (0..n).map(|h| if mass[h] > 0.0 { c[h] as f64 / mass[h] / pot } else { 0.0 }).collect()
            })
            .collect();
        for a in 0..m {
            let mut next = reach.clone();
            for h in 0..n {
                next[k][h] *= avg[id as usize][a * n + h];
            }
            stack.push((tree.child(id, a), next));
        }
        spots.push(Spotted { node: id, k, m, wt, q });
    }
    let players = v.sides.len() as f64;
    let one = |s: &Spotted, h: usize, row: &dyn Fn(usize) -> f64| -> f64 {
        let best = (0..s.m).map(|a| s.q[a][h]).fold(f64::MIN, f64::max);
        best - (0..s.m).map(|a| row(a) * s.q[a][h]).sum::<f64>()
    };
    let decisions: f64 = spots.iter().map(|s| s.wt.iter().sum::<f64>()).sum::<f64>() / total / players;
    println!("  reference NashConv {:.2}% of the pot; {:.2} decisions a seat a round; loss in % of the pot per seat per round:", 100.0 * r.nash_conv_share(), decisions);
    let sum_all = |f: &dyn Fn(&Spotted, usize) -> f64| -> f64 {
        let mut x = 0.0;
        for s in &spots {
            for h in 0..s.wt.len() {
                if s.wt[h] > 0.0 {
                    x += s.wt[h] * f(s, h);
                }
            }
        }
        100.0 * x / total / players
    };
    println!("  uniform {:.2}", sum_all(&|s, h| one(s, h, &|_| 1.0 / s.m as f64)));
    for (it, secs, a) in &marks {
        println!("  vec {it:>4} iterations {secs:>7.3} s: {:.2}", sum_all(&|s, h| { let n = s.wt.len(); one(s, h, &|x| a[s.node as usize][x * n + h] as f64) }));
    }
    let (mut l, mut secs) = (0.0, 0.0);
    for k in 0..6u64 {
        let set = MultiSettings { seed: seed * 100 + k, ..settings.clone() };
        let t = Instant::now();
        let mut s = MultiSolve::new(spot, menus, ExactHands, &set).unwrap();
        s.run(budget);
        secs += t.elapsed().as_secs_f64();
        // unmet rows (Mark 3 plays them) are counted as no loss
        l += sum_all(&|sp, h| {
            let c = v.sides[sp.k].combos[h] as usize;
            let mut o = vec![0.0; sp.m];
            s.strategy(sp.node, c, &mut o);
            one(sp, h, &|x| o[x])
        });
    }
    println!("  S (exact hands) {budget} iterations, {:.3} s: {:.2}", secs / 6.0, l / 6.0);
    let mut live: Vec<(u32, usize)> = (0..NUM_COMBOS).filter(|&c| b.rank[c] > 0).map(|c| (b.rank[c], c)).collect();
    live.sort();
    let mut cls = vec![0u32; NUM_COMBOS];
    for (i, &(_, c)) in live.iter().enumerate() {
        cls[c] = (i * classes / live.len()) as u32;
    }
    // S_fix: draw a decision and a hand by their weight, solve with that hand in focus.
    let mut rng = Rng::new(seed + 7);
    let mut cum = vec![];
    let mut acc = 0.0;
    for (i, s) in spots.iter().enumerate() {
        for h in 0..s.wt.len() {
            if s.wt[h] > 0.0 {
                acc += s.wt[h];
                cum.push((acc, i, h));
            }
        }
    }
    let per: f64 = std::env::var("PER").map_or(20.0, |s| s.parse().unwrap());
    for mult in [1u64, 2, 4, 8, 32] {
        let bud = budget * mult;
        let (mut sum, mut sq, mut n, mut secs) = (0.0, 0.0, 0.0, 0.0);
        let (mut bad, mut early) = (0.0, 0.0);
        for k in 0..100_000u64 {
            if secs > per {
                break;
            }
            let x = rng.next_f64() * acc;
            let (_, i, h) = cum[cum.partition_point(|c| c.0 <= x).min(cum.len() - 1)];
            let sp = &spots[i];
            let c = v.sides[sp.k].combos[h] as usize;
            let set = MultiSettings { seed: seed * 1000 + k, ..settings.clone() };
            let fix = MultiFix { focus: Some((v.seats[sp.k], c)), keys: RootKeys::Bucket, count: true };
            let t = Instant::now();
            let mut s = MultiSolve::new_with(spot, menus, Classes(cls.clone()), &set, &fix).unwrap();
            s.run(bud);
            secs += t.elapsed().as_secs_f64();
            let mut o = vec![0.0; sp.m];
            s.strategy(sp.node, c, &mut o);
            let e = 100.0 * decisions * one(sp, h, &|x| o[x]);
            if e > 20.0 {
                bad += 1.0;
            }
            if tree.path(sp.node).iter().all(|a| matches!(a, Action::Check)) {
                early += e;
            }
            sum += e;
            sq += e * e;
            n += 1.0;
        }
        let mean = sum / n;
        println!("  S_fix (focus, {classes} classes) {bud} iterations, {:.3} s: {mean:.2} +- {:.2} ({:.2} of it before any bet; {:.1}% of decisions lose over 16% of the pot; {n} solves)", secs / n, ((sq / n - mean * mean) / n).sqrt(), early / n, 100.0 * bad / n);
    }
}
