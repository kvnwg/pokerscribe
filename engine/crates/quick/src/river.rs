//! The last street between two players, solved on the spot: every hand by itself, CFR+ for a fixed
//! number of rounds, so the same question has the same answer.
use crate::cards::*;
use crate::game::*;

/// How much is worked out for one question, in hands times tree nodes times rounds.
pub const WORK: f64 = 7.0e6;

enum Kind {
    Choice { me: usize, moves: Vec<(Act, usize)>, regret: Vec<f32>, sum: Vec<f32> },
    /// The winner takes this much from the other (half the old pot included).
    Folded { winner: usize, stake: f32 },
    Shown { stake: f32 },
}

struct Side {
    hands: Vec<u16>,
    cards: Vec<[u8; 2]>,
    rank: Vec<u32>,
    weight: Vec<f32>,
}

pub struct Solver {
    nodes: Vec<Kind>,
    side: [Side; 2],
    same: [Vec<usize>; 2],
    rounds: usize,
}

/// The weight of a hand that is there only to be asked about: too small to change any other hand's play.
const GUEST: f32 = 1e-12;

fn sizes(h: &Hand, played: Option<Act>) -> Vec<Act> {
    let mut m = vec![];
    if h.to_call() > 0 {
        m.push(Act::Fold);
    }
    m.push(Act::Call);
    if let Some((min, max)) = h.raise_range() {
        let i = h.actor as usize;
        let j = (0..N).find(|&j| j != i && h.folded >> j & 1 == 0).unwrap();
        let max = max.min(h.stacks[j] + h.bets[j]).max(min);
        let pot = (h.pot() + h.max_bet - h.bets[i]) as f32;
        let left = (max - h.max_bet) as f32 / pot;
        let (f, jam): (&[f32], f32) = match h.bumps {
            0 => (&[0.33, 0.75, 1.4], 4.0),
            1 => (&[0.7], 4.0),
            2 => (&[0.7], 9.0),
            _ => (&[], 99.0),
        };
        let mut bets: Vec<i32> = f.iter().map(|f| ((h.max_bet as f32 + f * pot) as i32).max(min)).filter(|&t| (t as f32) < 0.75 * max as f32).collect();
        if left <= jam || bets.is_empty() {
            bets.push(max);
        }
        if let Some(Act::To(x)) = played {
            // the bet that was really made takes the place of its neighbours
            bets.retain(|&t| {
                let r = (t - h.max_bet) as f32 / (x - h.max_bet) as f32;
                !(0.72..1.38).contains(&r)
            });
            bets.push(x);
        }
        bets.sort();
        bets.dedup();
        m.extend(bets.into_iter().map(Act::To));
    }
    m
}

impl Solver {
    /// `h` stands at the start of the river; `range` is by hand number, for the seats `seats`. A hand with less than half a
    /// percent of the likeliest one's weight is left out, but `asked`'s are all there, those as guests with (almost) no weight.
    #[allow(clippy::too_many_arguments)]
    pub fn new(eval: &Eval, combos: &Combos, board: u64, h: &Hand, seats: [usize; 2], range: [&[f32]; 2], played: &[Act], asked: usize) -> Solver {
        let mut real = 0;
        let side = [0, 1].map(|who| {
            let r = range[who];
            let top = r.iter().cloned().fold(0.0, f32::max);
            let mut v: Vec<(u32, u16)> = (0..1326).filter(|&x| (r[x] > 0.005 * top || who == asked) && combos.mask[x] & board == 0).map(|x| (eval.rank(combos.mask[x] | board), x as u16)).collect();
            v.sort_unstable();
            let in_play = |x: &&(u32, u16)| r[x.1 as usize] > 0.005 * top;
            real += v.iter().filter(in_play).count();
            let sum: f32 = v.iter().filter(in_play).map(|x| r[x.1 as usize]).sum();
            Side {
                hands: v.iter().map(|x| x.1).collect(),
                cards: v.iter().map(|x| combos.cards[x.1 as usize]).collect(),
                rank: v.iter().map(|x| x.0).collect(),
                weight: v.iter().map(|x| if in_play(&x) { r[x.1 as usize] / sum } else { GUEST }).collect(),
            }
        });
        let find = |a: &Side, b: &Side| a.hands.iter().map(|h| b.hands.iter().position(|x| x == h).unwrap_or(usize::MAX)).collect();
        let same = [find(&side[0], &side[1]), find(&side[1], &side[0])];
        let mut s = Solver { nodes: vec![], side, same, rounds: 0 };
        let half = h.old_pot as f32 / 2.0;
        s.grow(h, h, seats, half, Some(played));
        s.rounds = (WORK / real as f64 / s.nodes.len() as f64).clamp(30.0, 400.0) as usize;
        s
    }
    fn grow(&mut self, start: &Hand, h: &Hand, seats: [usize; 2], half: f32, played: Option<&[Act]>) -> usize {
        let at = self.nodes.len();
        if h.over {
            let put = seats.map(|s| (start.stacks[s] - h.stacks[s]) as f32);
            self.nodes.push(if h.live().count_ones() == 1 {
                let winner = usize::from(h.folded >> seats[0] & 1 == 1);
                Kind::Folded { winner, stake: (half + put[1 - winner]) / 100.0 }
            } else {
                Kind::Shown { stake: (half + put[0]) / 100.0 }
            });
            return at;
        }
        let me = usize::from(h.actor as usize == seats[1]);
        let next = played.and_then(|p| p.first().copied());
        let moves = sizes(h, next);
        let n = moves.len() * self.side[me].hands.len();
        self.nodes.push(Kind::Choice { me, moves: vec![], regret: vec![0.0; n], sum: vec![0.0; n] });
        let kids: Vec<(Act, usize)> = moves.into_iter().map(|a| {
            let mut g = *h;
            g.apply(a);
            let on = if Some(a) == next { played.map(|p| &p[1..]) } else { None };
            (a, self.grow(start, &g, seats, half, on))
        }).collect();
        if let Kind::Choice { moves, .. } = &mut self.nodes[at] {
            *moves = kids;
        }
        at
    }
    pub fn solve(&mut self) {
        let mut buf = vec![0f32; 400_000];
        for t in 1..=self.rounds {
            for me in 0..2 {
                let reach = self.side[1 - me].weight.clone();
                let mut value = vec![0f32; self.side[me].hands.len()];
                self.walk(0, me, &reach, &mut value, t as f32, &mut buf);
            }
        }
    }
    /// Values of `me`'s hands at a node, given the chances that the other one gets there with each hand.
    fn walk(&mut self, at: usize, me: usize, reach: &[f32], value: &mut [f32], t: f32, buf: &mut [f32]) {
        match &self.nodes[at] {
            Kind::Folded { winner, stake } => {
                let x = if *winner == me { *stake } else { -*stake };
                self.folded(me, reach, value, x);
            }
            Kind::Shown { stake } => {
                let x = *stake;
                self.shown(me, reach, value, x);
            }
            Kind::Choice { me: who, moves, .. } => {
                let (who, k) = (*who, moves.len());
                let kids: [usize; 8] = std::array::from_fn(|i| moves.get(i).map_or(0, |m| m.1));
                let n = self.side[who].hands.len();
                let value = &mut value[..];
                let (plan, buf) = buf.split_at_mut(k * n);
                self.plan(at, plan);
                if who == me {
                    let (all, rest) = buf.split_at_mut(k * n);
                    for a in 0..k {
                        self.walk(kids[a], me, reach, &mut all[a * n..(a + 1) * n], t, rest);
                    }
                    value.fill(0.0);
                    for a in 0..k {
                        let (p, v) = (&plan[a * n..][..n], &all[a * n..][..n]);
                        for h in 0..n {
                            value[h] += p[h] * v[h];
                        }
                    }
                    let Kind::Choice { regret, .. } = &mut self.nodes[at] else { unreachable!() };
                    for a in 0..k {
                        let (r, v, m) = (&mut regret[a * n..][..n], &all[a * n..][..n], &value[..n]);
                        for h in 0..n {
                            r[h] = (r[h] + v[h] - m[h]).max(0.0);
                        }
                    }
                } else {
                    // the average of the other one's play, weighted by its own reach
                    let Kind::Choice { sum, .. } = &mut self.nodes[at] else { unreachable!() };
                    let w = t * t;
                    for a in 0..k {
                        let (s, p, r) = (&mut sum[a * n..][..n], &plan[a * n..][..n], &reach[..n]);
                        for h in 0..n {
                            s[h] += w * r[h] * p[h];
                        }
                    }
                    value.fill(0.0);
                    let m = value.len();
                    let (r2, buf) = buf.split_at_mut(n);
                    let (v2, rest) = buf.split_at_mut(m);
                    for a in 0..k {
                        let (p, r) = (&plan[a * n..][..n], &reach[..n]);
                        for h in 0..n {
                            r2[h] = r[h] * p[h];
                        }
                        self.walk(kids[a], me, r2, v2, t, rest);
                        for h in 0..m {
                            value[h] += v2[h];
                        }
                    }
                }
            }
        }
    }
    fn plan(&self, at: usize, out: &mut [f32]) {
        let Kind::Choice { regret, moves, me, .. } = &self.nodes[at] else { unreachable!() };
        let (k, n) = (moves.len(), self.side[*me].hands.len());
        let mut total = vec![0f32; n];
        for a in 0..k {
            let r = &regret[a * n..][..n];
            for h in 0..n {
                total[h] += r[h];
            }
        }
        let even = 1.0 / k as f32;
        for a in 0..k {
            let (r, o) = (&regret[a * n..][..n], &mut out[a * n..][..n]);
            for h in 0..n {
                o[h] = if total[h] > 0.0 { r[h] / total[h] } else { even };
            }
        }
    }
    fn folded(&self, me: usize, reach: &[f32], value: &mut [f32], x: f32) {
        let mut card = [0f32; 52];
        let mut all = 0.0;
        for (c, r) in self.side[1 - me].cards.iter().zip(reach) {
            all += r;
            card[c[0] as usize] += r;
            card[c[1] as usize] += r;
        }
        for (i, c) in self.side[me].cards.iter().enumerate() {
            let s = self.same[me][i];
            let own = if s == usize::MAX { 0.0 } else { reach[s] };
            value[i] = x * (all - card[c[0] as usize] - card[c[1] as usize] + own);
        }
    }
    fn shown(&self, me: usize, reach: &[f32], value: &mut [f32], x: f32) {
        let (a, b) = (&self.side[me], &self.side[1 - me]);
        let mut card = [0f32; 52];
        let (mut all, mut j) = (0.0, 0);
        for i in 0..a.hands.len() {
            while j < b.hands.len() && b.rank[j] < a.rank[i] {
                all += reach[j];
                card[b.cards[j][0] as usize] += reach[j];
                card[b.cards[j][1] as usize] += reach[j];
                j += 1;
            }
            value[i] = all - card[a.cards[i][0] as usize] - card[a.cards[i][1] as usize];
        }
        let mut card = [0f32; 52];
        (all, j) = (0.0, b.hands.len());
        for i in (0..a.hands.len()).rev() {
            while j > 0 && b.rank[j - 1] > a.rank[i] {
                j -= 1;
                all += reach[j];
                card[b.cards[j][0] as usize] += reach[j];
                card[b.cards[j][1] as usize] += reach[j];
            }
            value[i] = x * (value[i] - all + card[a.cards[i][0] as usize] + card[a.cards[i][1] as usize]);
        }
    }
    /// The average plan of every hand of the one to act after `played`: the moves, and by hand number their chances. A hand that
    /// never plays this way has none.
    #[allow(clippy::type_complexity)]
    pub fn answers(&self, played: &[Act]) -> Option<(Vec<Act>, Vec<(u16, Vec<f32>)>)> {
        let mut at = 0;
        for a in played {
            let Kind::Choice { moves, .. } = &self.nodes[at] else { return None };
            at = moves.iter().find(|m| m.0 == *a)?.1;
        }
        let Kind::Choice { me, moves, sum, .. } = &self.nodes[at] else { return None };
        let hands = &self.side[*me].hands;
        let n = hands.len();
        let of = |i: usize| {
            let all: f32 = (0..moves.len()).map(|a| sum[a * n + i]).sum();
            (all > 0.0).then(|| (hands[i], (0..moves.len()).map(|a| sum[a * n + i] / all).collect()))
        };
        Some((moves.iter().map(|m| m.0).collect(), (0..n).filter_map(of).collect()))
    }
    /// How much a perfect counter-player would win against the average plans, in big blinds (for tests).
    pub fn hole(&mut self) -> f32 {
        let mut total = 0.0;
        for me in 0..2 {
            let reach = self.side[1 - me].weight.clone();
            let v = self.best(0, me, &reach);
            total += v.iter().zip(&self.side[me].weight).map(|(v, w)| v * w).sum::<f32>();
        }
        total / 2.0
    }
    fn best(&self, at: usize, me: usize, reach: &[f32]) -> Vec<f32> {
        let mut value = vec![0f32; self.side[me].hands.len()];
        match &self.nodes[at] {
            Kind::Folded { winner, stake } => self.folded(me, reach, &mut value, if *winner == me { *stake } else { -*stake }),
            Kind::Shown { stake } => self.shown(me, reach, &mut value, *stake),
            Kind::Choice { me: who, moves, sum, .. } => {
                let n = self.side[*who].hands.len();
                if *who == me {
                    value.fill(f32::MIN);
                }
                for (a, m) in moves.iter().enumerate() {
                    if *who == me {
                        let v = self.best(m.1, me, reach);
                        value.iter_mut().zip(v).for_each(|(x, y)| *x = x.max(y));
                    } else {
                        let r: Vec<f32> = (0..n).map(|h| {
                            let all: f32 = (0..moves.len()).map(|b| sum[b * n + h]).sum();
                            reach[h] * if all > 0.0 { sum[a * n + h] / all } else { 1.0 / moves.len() as f32 }
                        }).collect();
                        let v = self.best(m.1, me, &r);
                        value.iter_mut().zip(v).for_each(|(x, y)| *x += y);
                    }
                }
            }
        }
        value
    }
    pub fn size(&self) -> (usize, usize, usize) {
        (self.nodes.len(), self.side[0].hands.len(), self.side[1].hands.len())
    }
}
