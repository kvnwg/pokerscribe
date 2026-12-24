//! The reference for rivers with three or more players: a solver that updates every hand of
//! every seat at once (vector-form CFR with discounts 1.5, 0.5 and 2), on the multiway search's
//! own betting tree. It takes a turn too, played over every river card ([`River::on_turn`]): the
//! slow judge of repair 4 (`docs/research/runs/search_next/PLAN.md`), in no standing check.
//!
//! The search itself samples: an iteration deals one hand a seat. This one walks the whole tree
//! once a seat a pass, for all hands together, so it converges in a hundred passes or so where the
//! sampled solve needs millions of iterations. It is slow (seconds a spot) and only for checking.
//!
//! **One approximation.** A hand's value at a showdown multiplies the other seats' hands below,
//! equal and above it, each counted without the hands that share a card with it. That two other
//! seats can't hold the same card is left out, as it is in most multiway solvers. The best reply
//! and the plays scored against it use the same values, so the loss is not biased by it.

use eval::Hand;
use lbr::{card_mask, combo_cards, NUM_COMBOS};
use nlhe::{Card, Street, MAX_PLAYERS};

use crate::cards::{blocked, eval_card};
use crate::multi::{DealRange, Kind, MultiTree};

/// The strength of every combo on a full board, higher is better (0 for the ones it blocks).
pub fn ranks_on(board: &[Card]) -> Vec<u32> {
    let mask = card_mask(board);
    let on = board.iter().fold(Hand::new(), |h, &c| h.add(eval_card(c)));
    let rank = |c: usize| {
        if blocked(c, mask) {
            return 0;
        }
        let [a, b] = combo_cards(c);
        on.add(eval_card(a)).add(eval_card(b)).eval().value() as u32
    };
    (0..NUM_COMBOS).map(rank).collect()
}

/// One seat's hands.
struct Side {
    seat: usize,
    combos: Vec<u16>,
    cards: Vec<[u8; 2]>,
    weights: Vec<f32>,
    /// The hands, weakest first.
    order: Vec<u16>,
    /// Each hand's rank among every hand of every seat, equal for equal hands.
    class: Vec<u16>,
}

impl Side {
    fn len(&self) -> usize {
        self.combos.len()
    }
}

/// One full board: the seats' hands by strength on it, and which of them it leaves (1 or 0).
struct Board {
    sides: Vec<Side>,
    open: Vec<Vec<f32>>,
}

/// A river with any number of seats, being solved; or a turn, over every river card.
pub struct River<'a> {
    tree: &'a MultiTree,
    /// The seats' hands. On a turn their order means nothing: no hand is over before the river
    /// with more than one seat in, but for all-ins, which are run out on every board.
    sides: Vec<Side>,
    /// The board, or on a turn one for each river card.
    boards: Vec<Board>,
    /// The chance of each of `boards`, the seats' hands given.
    chance: f32,
    /// By node: `[action * hands + hand]` for the seat to act, empty at the ends; on a turn's
    /// river nodes one such block a board.
    regret: Vec<Vec<f32>>,
    sum: Vec<Vec<f32>>,
    passes: u32,
}

/// The seats of `ranges` with their hands ranked by `rank`, by combo.
fn sides_by(rank: &dyn Fn(u16) -> u32, ranges: &[DealRange]) -> Vec<Side> {
    let mut known: Vec<u32> = ranges.iter().flat_map(|r| r.combos.iter().map(|&c| rank(c))).collect();
    known.sort_unstable();
    known.dedup();
    let side = |r: &DealRange| {
        let class = |&c: &u16| known.binary_search(&rank(c)).expect("a known rank") as u16;
        let class: Vec<u16> = r.combos.iter().map(class).collect();
        let mut order: Vec<u16> = (0..r.combos.len() as u16).collect();
        order.sort_by_key(|&h| class[h as usize]);
        Side {
            seat: r.seat,
            cards: r.combos.iter().map(|&c| combo_cards(c as usize)).collect(),
            weights: r.weights.iter().map(|&w| w as f32).collect(),
            combos: r.combos.clone(),
            order,
            class,
        }
    };
    ranges.iter().map(side).collect()
}

impl Board {
    fn new(board: &[Card], ranges: &[DealRange]) -> Board {
        let (rank, mask) = (ranks_on(board), card_mask(board));
        let open = |r: &DealRange| r.combos.iter().map(|&c| !blocked(c as usize, mask) as u8 as f32).collect();
        Board {
            sides: sides_by(&|c| rank[c as usize], ranges),
            open: ranges.iter().map(open).collect(),
        }
    }

    /// `reach` with the hands this board blocks taken out.
    fn left(&self, reach: &[Vec<f32>]) -> Vec<Vec<f32>> {
        let one = |(r, open): (&Vec<f32>, &Vec<f32>)| r.iter().zip(open).map(|(x, o)| x * o).collect();
        reach.iter().zip(&self.open).map(one).collect()
    }
}

/// How the seat a value is for plays on.
#[derive(Clone, Copy, PartialEq)]
enum Plays {
    Best,
    Average,
}

/// For each hand of `me`, the weight in `reach` of the other seat's hands below it, equal to it
/// and above it, without those that share a card with it.
fn masses(me: &Side, him: &Side, reach: &[f32]) -> [Vec<f32>; 3] {
    let n = me.len();
    let mut out = [vec![0f32; n], vec![0f32; n], vec![0f32; n]];
    let (mut total, mut by_card) = (0f32, [0f32; 52]);
    for (cards, &x) in him.cards.iter().zip(reach) {
        total += x;
        by_card[cards[0] as usize] += x;
        by_card[cards[1] as usize] += x;
    }
    let (mut below, mut below_card) = (0f32, [0f32; 52]);
    let (mut i, mut j) = (0, 0);
    while i < n {
        let class = me.class[me.order[i] as usize];
        while j < him.len() && him.class[him.order[j] as usize] < class {
            let h = him.order[j] as usize;
            below += reach[h];
            below_card[him.cards[h][0] as usize] += reach[h];
            below_card[him.cards[h][1] as usize] += reach[h];
            j += 1;
        }
        let mut end = j;
        while end < him.len() && him.class[him.order[end] as usize] == class {
            end += 1;
        }
        while i < n && me.class[me.order[i] as usize] == class {
            let h = me.order[i] as usize;
            let [a, b] = me.cards[h];
            let mut equal = 0f32;
            for &g in &him.order[j..end] {
                let [x, y] = him.cards[g as usize];
                if x != a && x != b && y != a && y != b {
                    equal += reach[g as usize];
                }
            }
            let lower = below - below_card[a as usize] - below_card[b as usize];
            // The other seat holding these very two cards was taken off twice.
            let same = him.combos.binary_search(&me.combos[h]).map_or(0.0, |g| reach[g]);
            let all = total - by_card[a as usize] - by_card[b as usize] + same;
            out[0][h] = lower;
            out[1][h] = equal;
            out[2][h] = all - lower - equal;
            i += 1;
        }
    }
    out
}

impl<'a> River<'a> {
    /// The river of `tree` on the full `board`, the seats holding `ranges` (a solve's own:
    /// [`crate::multi::MultiGame::ranges`]).
    pub fn new(tree: &'a MultiTree, board: &[Card], ranges: &[DealRange]) -> River<'a> {
        let boards = vec![Board::new(board, ranges)];
        let rank = ranks_on(board);
        River::over(tree, sides_by(&|c| rank[c as usize], ranges), boards, 1.0)
    }

    /// The turn of `tree` on the four cards of `board`, played to the end of the hand over every
    /// river card.
    pub fn on_turn(tree: &'a MultiTree, board: &[Card], ranges: &[DealRange]) -> River<'a> {
        assert_eq!(board.len(), 4, "a turn's board");
        let full = |c: Card| board.iter().copied().chain([c]).collect::<Vec<_>>();
        let cards = (0..52).filter(|c| !board.contains(c));
        let boards: Vec<Board> = cards.map(|c| Board::new(&full(c), ranges)).collect();
        // Each combo a rank of its own: nothing before the river reads who is ahead.
        let chance = 1.0 / (boards.len() - 2 * ranges.len()) as f32;
        River::over(tree, sides_by(&|c| c as u32, ranges), boards, chance)
    }

    fn over(tree: &'a MultiTree, sides: Vec<Side>, boards: Vec<Board>, chance: f32) -> River<'a> {
        let size = |id: u32| {
            let n = tree.node(id);
            let blocks = if tree.state(id).street() == Street::River { boards.len() } else { 1 };
            match n.kind {
                Kind::Decision => blocks * tree.num_actions(id) * sides[side_of(&sides, n.seat as usize)].len(),
                Kind::Leaf => panic!("a round solved to the end of the hand"),
                _ => 0,
            }
        };
        let regret: Vec<Vec<f32>> = (0..tree.len() as u32).map(|id| vec![0.0; size(id)]).collect();
        River {
            sum: regret.clone(),
            tree,
            sides,
            boards,
            chance,
            regret,
            passes: 0,
        }
    }

    /// The board a solve starts on: the river's one; none yet on a turn.
    fn root(&self) -> Option<usize> {
        (self.tree.state(0).street() == Street::River).then_some(0)
    }

    /// The part of a node's numbers that belongs to board `b`.
    fn block(&self, node: u32, b: Option<usize>) -> std::ops::Range<usize> {
        let side = side_of(&self.sides, self.tree.node(node).seat as usize);
        let size = self.tree.num_actions(node) * self.sides[side].len();
        let from = b.unwrap_or(0) * size;
        from..from + size
    }

    /// `passes` more passes over the whole tree, each updating every seat once.
    pub fn run(&mut self, passes: u32) {
        for _ in 0..passes {
            self.passes += 1;
            for k in 0..self.sides.len() {
                let reach: Vec<Vec<f32>> = self.sides.iter().map(|s| s.weights.clone()).collect();
                self.walk(0, self.root(), k, &reach);
            }
        }
    }

    fn walk(&mut self, node: u32, b: Option<usize>, k: usize, reach: &[Vec<f32>]) -> Vec<f32> {
        let tree = self.tree;
        match tree.node(node).kind {
            Kind::Decision => {}
            Kind::Chance => {
                let next = tree.chance_child(node);
                return self.over_boards(k, reach, &mut |me, b, left| me.walk(next, Some(b), k, left));
            }
            _ => return self.ending(node, b, k, reach),
        }
        let block = self.block(node, b);
        let j = side_of(&self.sides, tree.node(node).seat as usize);
        let (m, n, nj) = (tree.num_actions(node), self.sides[k].len(), self.sides[j].len());
        let play = distribution(&self.regret[node as usize][block.clone()], m, nj);
        let mut value = vec![0f32; n];
        let mut next = reach.to_vec();
        if j != k {
            for a in 0..m {
                let mut any = false;
                for h in 0..nj {
                    next[j][h] = reach[j][h] * play[a * nj + h];
                    any |= next[j][h] != 0.0;
                }
                if any {
                    let below = self.walk(tree.child(node, a), b, k, &next);
                    value.iter_mut().zip(below).for_each(|(v, x)| *v += x);
                }
            }
            return value;
        }
        let mut values = Vec::with_capacity(m);
        for a in 0..m {
            for h in 0..n {
                next[k][h] = reach[k][h] * play[a * n + h];
            }
            let below = self.walk(tree.child(node, a), b, k, &next);
            for h in 0..n {
                value[h] += play[a * n + h] * below[h];
            }
            values.push(below);
        }
        let t = self.passes as f64;
        let positive = (t.powf(1.5) / (t.powf(1.5) + 1.0)) as f32;
        let average = (t / (t + 1.0)).powi(2) as f32;
        let regret = &mut self.regret[node as usize][block.clone()];
        let sum = &mut self.sum[node as usize][block];
        for a in 0..m {
            for h in 0..n {
                let r = &mut regret[a * n + h];
                *r += values[a][h] - value[h];
                *r *= if *r > 0.0 { positive } else { 0.5 };
                let s = &mut sum[a * n + h];
                *s = (*s + reach[k][h] * play[a * n + h]) * average;
            }
        }
        value
    }

    /// Side `k`'s value of every hand before the river card: `below(self, board, reach there)` on
    /// each board, by its chance, a hand the board blocks worth nothing on it.
    fn over_boards(
        &mut self,
        k: usize,
        reach: &[Vec<f32>],
        below: &mut dyn FnMut(&mut Self, usize, &[Vec<f32>]) -> Vec<f32>,
    ) -> Vec<f32> {
        let mut out = vec![0f32; reach[k].len()];
        for b in 0..self.boards.len() {
            let left = self.boards[b].left(reach);
            let value = below(self, b, &left);
            for ((o, v), open) in out.iter_mut().zip(value).zip(&self.boards[b].open[k]) {
                *o += v * open * self.chance;
            }
        }
        out
    }

    /// Side `k`'s value of every hand at terminal `node`, the others there with `reach`: on board
    /// `b`, or before the river card run out on every board when more than one seat is in.
    fn ending(&self, node: u32, b: Option<usize>, k: usize, reach: &[Vec<f32>]) -> Vec<f32> {
        if let Some(b) = b {
            return self.settle(node, &self.boards[b].sides, k, reach);
        }
        if self.tree.ending(node).contenders.count_ones() == 1 {
            return self.settle(node, &self.sides, k, reach);
        }
        let mut out = vec![0f32; reach[k].len()];
        for board in &self.boards {
            let value = self.settle(node, &board.sides, k, &board.left(reach));
            for ((o, v), open) in out.iter_mut().zip(value).zip(&board.open[k]) {
                *o += v * open * self.chance;
            }
        }
        out
    }

    /// Side `k`'s value of every hand at terminal `node` with the hands ranked as in `sides`.
    fn settle(&self, node: u32, sides: &[Side], k: usize, reach: &[Vec<f32>]) -> Vec<f32> {
        let me = &sides[k];
        let others: Vec<usize> = (0..sides.len()).filter(|&j| j != k).collect();
        let masses: Vec<[Vec<f32>; 3]> =
            others.iter().map(|&j| masses(me, &sides[j], &reach[j])).collect();
        let mut out = vec![0f32; me.len()];
        let mut product = vec![0f32; me.len()];
        // Every way the others can stand to this hand: 0 below, 1 equal, 2 above.
        for code in 0..3usize.pow(others.len() as u32) {
            let mut ranks = [0u32; MAX_PLAYERS];
            ranks[me.seat] = 1;
            let mut rest = code;
            let mut places = Vec::with_capacity(others.len());
            for &j in &others {
                places.push(rest % 3);
                ranks[sides[j].seat] = (rest % 3) as u32;
                rest /= 3;
            }
            let pays = self.tree.payoff(node, &ranks, me.seat) as f32;
            if pays == 0.0 {
                continue;
            }
            product.fill(pays);
            for (mass, &place) in masses.iter().zip(&places) {
                product.iter_mut().zip(&mass[place]).for_each(|(p, x)| *p *= x);
            }
            out.iter_mut().zip(&product).for_each(|(o, p)| *o += p);
        }
        out
    }

    /// The average strategy at decision `node` on board `b`, `[action * hands + hand]`.
    fn average_rows(&self, node: u32, b: Option<usize>) -> Vec<f32> {
        let n = self.sides[side_of(&self.sides, self.tree.node(node).seat as usize)].len();
        let sum = &self.sum[node as usize][self.block(node, b)];
        distribution(sum, sum.len() / n, n)
    }

    /// Side `k`'s value of every hand from `node` on board `b`, the others playing their average
    /// and `k` as `plays` says.
    fn reply(&self, node: u32, b: usize, k: usize, reach: &[Vec<f32>], plays: Plays) -> Vec<f32> {
        let tree = self.tree;
        if tree.node(node).kind == Kind::Terminal {
            return self.ending(node, Some(b), k, reach);
        }
        let j = side_of(&self.sides, tree.node(node).seat as usize);
        let (m, n) = (tree.num_actions(node), reach[j].len());
        let rows = if j == k && plays == Plays::Best { Vec::new() } else { self.average_rows(node, Some(b)) };
        let mut out = vec![if j == k && plays == Plays::Best { f32::MIN } else { 0.0 }; reach[k].len()];
        for a in 0..m {
            let mut next = reach.to_vec();
            if j != k {
                next[j].iter_mut().zip(&rows[a * n..]).for_each(|(x, p)| *x *= p);
            }
            let below = self.reply(tree.child(node, a), b, k, &next, plays);
            for (h, (o, v)) in out.iter_mut().zip(below).enumerate() {
                match (j == k, plays) {
                    (true, Plays::Best) => *o = o.max(v),
                    (true, Plays::Average) => *o += rows[a * n + h] * v,
                    _ => *o += v,
                }
            }
        }
        out
    }

    /// The average strategy of `combo` at decision `node`, for [`crate::multi::exact_on`].
    pub fn average(&self, node: u32, combo: usize, out: &mut [f64]) {
        self.average_on(node, None, combo, out)
    }

    /// [`River::average`] at a decision after the river card of a turn: on the `b`th board, the
    /// cards the turn's board leaves in their order.
    pub fn average_on(&self, node: u32, b: Option<usize>, combo: usize, out: &mut [f64]) {
        let side = &self.sides[side_of(&self.sides, self.tree.node(node).seat as usize)];
        let h = side.combos.binary_search(&(combo as u16)).expect("a hand of the range");
        let (n, sum) = (side.len(), &self.sum[node as usize][self.block(node, b)]);
        let total: f64 = (0..out.len()).map(|a| sum[a * n + h] as f64).sum();
        for (a, o) in out.iter_mut().enumerate() {
            *o = match total > 0.0 {
                true => sum[a * n + h] as f64 / total,
                false => 1.0 / n_actions(sum, n) as f64,
            };
        }
    }

    /// What `seat` can win against the others' average strategies. From a turn, a play is scored
    /// up to the river card, with `seat`'s best play after it.
    pub fn against(&self, seat: usize) -> Against<'_> {
        self.against_with(seat, Plays::Best)
    }

    /// [`River::against`] from a turn with `seat`'s own average play after the river card.
    pub fn against_own_rivers(&self, seat: usize) -> Against<'_> {
        self.against_with(seat, Plays::Average)
    }

    fn against_with(&self, seat: usize, rivers: Plays) -> Against<'_> {
        let k = side_of(&self.sides, seat);
        let reach: Vec<Vec<f32>> = self.sides.iter().map(|s| s.weights.clone()).collect();
        let mut ends = vec![Vec::new(); self.tree.len()];
        self.reach_ends(0, k, &reach, rivers, &mut ends);
        let me = &self.sides[k];
        let mut mass = vec![1f64; me.len()];
        for (j, side) in self.sides.iter().enumerate().filter(|&(j, _)| j != k) {
            let [a, b, c] = masses(me, side, &reach[j]);
            for (h, m) in mass.iter_mut().enumerate() {
                *m *= (a[h] + b[h] + c[h]).max(0.0) as f64;
            }
        }
        Against {
            tree: self.tree,
            seat,
            combos: &me.combos,
            weights: &me.weights,
            ends,
            mass,
        }
    }

    fn reach_ends(&self, node: u32, k: usize, reach: &[Vec<f32>], rivers: Plays, ends: &mut [Vec<f32>]) {
        let tree = self.tree;
        match tree.node(node).kind {
            Kind::Decision => {}
            Kind::Chance => {
                let mut out = vec![0f32; reach[k].len()];
                for (b, board) in self.boards.iter().enumerate() {
                    let value = self.reply(tree.chance_child(node), b, k, &board.left(reach), rivers);
                    for ((o, v), open) in out.iter_mut().zip(value).zip(&board.open[k]) {
                        *o += v * open * self.chance;
                    }
                }
                ends[node as usize] = out;
                return;
            }
            _ => {
                ends[node as usize] = self.ending(node, self.root(), k, reach);
                return;
            }
        }
        let j = side_of(&self.sides, tree.node(node).seat as usize);
        let rows = if j == k { Vec::new() } else { self.average_rows(node, self.root()) };
        for a in 0..tree.num_actions(node) {
            if j == k {
                self.reach_ends(tree.child(node, a), k, reach, rivers, ends);
                continue;
            }
            let mut next = reach.to_vec();
            let row = &rows[a * next[j].len()..];
            next[j].iter_mut().zip(row).for_each(|(x, p)| *x *= p);
            self.reach_ends(tree.child(node, a), k, &next, rivers, ends);
        }
    }
}

fn n_actions(sum: &[f32], hands: usize) -> usize {
    sum.len() / hands
}

fn side_of(sides: &[Side], seat: usize) -> usize {
    sides.iter().position(|s| s.seat == seat).expect("a seat in the hand")
}

/// Positive parts of `[action * hands + hand]` made distributions over the actions, uniform for a
/// hand without any.
fn distribution(x: &[f32], actions: usize, hands: usize) -> Vec<f32> {
    let mut total = vec![0f32; hands];
    let mut out: Vec<f32> = x.iter().map(|v| v.max(0.0)).collect();
    for row in out.chunks_exact(hands) {
        total.iter_mut().zip(row).for_each(|(t, v)| *t += v);
    }
    for row in out.chunks_exact_mut(hands) {
        for (v, &t) in row.iter_mut().zip(&total) {
            *v = if t > 0.0 { *v / t } else { 1.0 / actions as f32 };
        }
    }
    out
}

/// One seat's chances against the others' fixed strategies ([`River::against`]): the value of
/// every ending for every hand, so any play of the seat is scored by a walk of the tree.
pub struct Against<'a> {
    tree: &'a MultiTree,
    seat: usize,
    pub combos: &'a [u16],
    pub weights: &'a [f32],
    ends: Vec<Vec<f32>>,
    /// The weight of the others' hands each hand can meet: what a value is divided by to be in
    /// chips a deal.
    mass: Vec<f64>,
}

impl Against<'_> {
    /// Hand `h`'s chance of being dealt, up to a factor: its weight times the hands it can meet.
    pub fn dealt(&self, h: usize) -> f64 {
        self.weights[h] as f64 * self.mass[h]
    }

    /// Chips a deal hand `h` wins with its best reply.
    pub fn best(&self, h: usize) -> f64 {
        self.walk(0, h, &mut None) / self.mass[h]
    }

    /// Chips a deal hand `h` wins with the play `row(node, out)` gives at the seat's decisions.
    pub fn value(&self, h: usize, row: &mut dyn FnMut(u32, &mut [f64])) -> f64 {
        self.walk(0, h, &mut Some(row)) / self.mass[h]
    }

    fn walk(&self, node: u32, h: usize, row: &mut Option<&mut dyn FnMut(u32, &mut [f64])>) -> f64 {
        let n = self.tree.node(node);
        if n.kind != Kind::Decision {
            return self.ends[node as usize][h] as f64;
        }
        let m = self.tree.num_actions(node);
        let values: Vec<f64> = (0..m).map(|a| self.walk(self.tree.child(node, a), h, row)).collect();
        if n.seat as usize != self.seat {
            return values.iter().sum();
        }
        match row {
            None => values.into_iter().fold(f64::MIN, f64::max),
            Some(row) => {
                let mut play = vec![0.0; m];
                row(node, &mut play);
                play.iter().zip(&values).map(|(p, v)| p * v).sum()
            }
        }
    }
}
