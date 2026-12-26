//! Looks things up: the trained file and the card groups. The sealed bot answers for the hand it holds; this answers for
//! every hand at once ([`Brain::every`]), so that an attacker can read it.
use crate::game::*;
use crate::groups::*;
use crate::river::Solver;
use crate::train::Policy;

pub struct Brain {
    pub t: Tables,
    pub p: Policy,
}

/// How it plays.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Ways {
    /// Solve the river when two are left.
    pub river: bool,
    /// Chances below this are dropped, unless it is the likeliest move.
    pub clean: f32,
}
/// The sealed bot's.
pub const BEST: Ways = Ways { river: true, clean: 0.2 };

/// A decision as everybody sees it.
pub struct Seen<'a> {
    pub stacks: [i32; N],
    pub board: &'a [u8],
    pub played: &'a [Act],
}

/// Where a hand's answer comes from.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum From {
    Taken,
    Trained,
    Alike,
    River,
    Rule,
}

/// What it does with every hand in one situation.
pub struct Every {
    pub moves: Vec<Act>,
    /// By hand number, the chance of each move. All 0 for a hand that holds a card of the board.
    pub chances: Vec<[f32; WIDE]>,
    pub from: Vec<From>,
}
/// At most this many different moves in one situation.
pub const WIDE: usize = 12;

impl Every {
    fn column(&mut self, a: Act) -> usize {
        self.moves.iter().position(|m| *m == a).unwrap_or_else(|| {
            self.moves.push(a);
            assert!(self.moves.len() <= WIDE);
            self.moves.len() - 1
        })
    }
    fn put(&mut self, hand: usize, v: &[(Act, f32)], from: From) {
        for &(a, p) in v {
            let k = self.column(a);
            self.chances[hand][k] += p;
        }
        self.from[hand] = from;
    }
}

/// For a bet that isn't one of the menu's: how much of each neighbouring size it is.
fn slots_of(h: &Hand, a: Act) -> Vec<(usize, f32)> {
    let m = h.menu(1.0);
    let to = match a {
        Act::Fold => return vec![(0, 1.0)],
        Act::Call => return vec![(1, 1.0)],
        Act::To(x) => x,
    };
    let mut bets: Vec<(i32, usize)> = (2..MOVES).filter_map(|k| match m[k] { Some(Act::To(x)) => Some((x, k)), _ => None }).collect();
    bets.sort();
    let up = bets.iter().position(|b| b.0 >= to);
    match up {
        Some(0) => vec![(bets[0].1, 1.0)],
        None => bets.last().map(|b| (b.1, 1.0)).into_iter().collect(),
        Some(i) => {
            let l = |x: i32| ((x - h.max_bet) as f32).max(1.0).ln();
            let w = (l(to) - l(bets[i - 1].0)) / (l(bets[i].0) - l(bets[i - 1].0));
            vec![(bets[i - 1].1, 1.0 - w), (bets[i].1, w)]
        }
    }
}

pub fn clean(v: &mut [(Act, f32)], floor: f32) {
    let top = v.iter().map(|x| x.1).fold(0.0, f32::max);
    for x in v.iter_mut() {
        if x.1 < floor && x.1 < top {
            x.1 = 0.0;
        }
    }
    let all: f32 = v.iter().map(|x| x.1).sum();
    v.iter_mut().for_each(|x| x.1 /= all);
}

impl Brain {
    pub fn load(groups: &str, file: &str) -> Result<Brain, String> {
        let t = Tables::load(groups)?;
        let p = Policy::load(file, t.groups)?;
        Ok(Brain { t, p })
    }
    /// Card groups of all 1326 hands on this board ([`NONE`] where a card is taken).
    pub fn groups(&self, board: &[u8]) -> Vec<u16> {
        if board.is_empty() {
            return self.t.combos.class.iter().map(|&c| c as u16).collect();
        }
        let found = self.t.boards.find(board);
        (0..1326).map(|h| self.t.at(board.len() - 2, found, h) as u16).collect()
    }

    /// The moves and their chances at the seat to act, for every hand it could hold.
    pub fn every(&self, s: &Seen, w: Ways) -> Every {
        let mut h = Hand::new(s.stacks);
        let mut river = None;
        for (i, a) in s.played.iter().enumerate() {
            if h.street == 3 && river.is_none() {
                river = Some((h, i));
            }
            h.apply(*a);
        }
        if h.street == 3 && river.is_none() {
            river = Some((h, s.played.len()));
        }
        let mut out = Every { moves: vec![], chances: vec![[0.0; WIDE]; 1326], from: vec![From::Taken; 1326] };
        if let (true, Some((start, i))) = (w.river, river) {
            if start.live().count_ones() == 2 {
                self.solve_river(s, &start, i, h.actor as usize, w, &mut out);
            }
        }
        let groups = self.groups(s.board);
        // Whoever has no answer yet asks the trained play, card group by card group.
        let mut open: Vec<usize> = (0..1326).filter(|&x| groups[x] != NONE && out.from[x] == From::Taken).collect();
        if open.is_empty() {
            return out;
        }
        let menu = h.menu(1.0);
        for (i, key) in h.alike().into_iter().enumerate() {
            let Some(row) = self.p.row(key) else { continue };
            open.retain(|&hand| {
                let group = groups[hand] as usize;
                let c = &row[group * MOVES..group * MOVES + MOVES];
                let mut v: Vec<(Act, f32)> = (0..MOVES).filter_map(|k| menu[k].map(|a| (a, c[k] as f32))).collect();
                if v.iter().map(|x| x.1).sum::<f32>() <= 100.0 {
                    return true;
                }
                clean(&mut v, 0.0);
                clean(&mut v, w.clean);
                out.put(hand, &v, if i == 0 { From::Trained } else { From::Alike });
                false
            });
            if open.is_empty() {
                break;
            }
        }
        // Nothing learned here: pot odds against the hand's plain chance.
        for hand in open {
            let a = self.rule(&h, s.board, groups[hand] as usize, hand);
            out.put(hand, &[(a, 1.0)], From::Rule);
        }
        out
    }
    fn rule(&self, h: &Hand, board: &[u8], group: usize, hand: usize) -> Act {
        let others = h.live().count_ones() as f32 - 1.0;
        let e = if board.is_empty() { self.plain(hand) } else { self.t.mean[board.len() - 3][group] }.powf(others.min(2.0));
        let call = h.to_call() as f32;
        let price = call / (h.pot() as f32 + call);
        let menu = h.menu(1.0);
        let raise = (2..MOVES).rev().filter_map(|k| menu[k]).find(|a| *a != Act::To(h.stacks[h.actor as usize] + h.bets[h.actor as usize]) || e > 0.9);
        match raise {
            Some(r) if e > if call > 0.0 { 0.85 } else { 0.7 } => r,
            _ if call > 0.0 && e < price + if h.street == 3 { 0.2 } else { 0.12 } => Act::Fold,
            _ => Act::Call,
        }
    }
    /// A starting hand's rough chance against a random one.
    fn plain(&self, hand: usize) -> f32 {
        let [a, b] = self.t.combos.cards[hand];
        let (hi, lo) = ((a.max(b) / 4) as f32, (a.min(b) / 4) as f32);
        if hi == lo { 0.5 + 0.0285 * hi } else { 0.32 + 0.02 * hi + 0.0085 * lo + if a % 4 == b % 4 { 0.03 } else { 0.0 } }
    }
    /// What the two players of the river may hold: every move before it counts with the chance the
    /// trained play gives it, but never less than a few percent, since nobody plays quite like us.
    pub fn ranges(&self, s: &Seen, moves: usize, seats: [usize; 2]) -> [Vec<f32>; 2] {
        let mut r = [vec![1f32; 1326], vec![1f32; 1326]];
        let mut h = Hand::new(s.stacks);
        let mut groups = (0, self.groups(&[]));
        for a in &s.played[..moves] {
            if h.street != groups.0 {
                groups = (h.street, self.groups(&s.board[..h.street as usize + 2]));
            }
            if let Some(k) = seats.iter().position(|&x| x == h.actor as usize) {
                if let Some(row) = self.p.row(h.situation()) {
                    let slots = slots_of(&h, *a);
                    for hand in 0..1326 {
                        if groups.1[hand] == NONE {
                            r[k][hand] = 0.0;
                            continue;
                        }
                        let g = groups.1[hand] as usize;
                        let c = &row[g * MOVES..g * MOVES + MOVES];
                        let all: f32 = c.iter().map(|&x| x as f32).sum();
                        let p = if all < 100.0 { 0.3 } else { slots.iter().map(|&(m, w)| w * c[m] as f32).sum::<f32>() / all };
                        r[k][hand] *= 0.025 + 0.975 * p;
                    }
                    let top = r[k].iter().cloned().fold(0.0, f32::max);
                    r[k].iter_mut().for_each(|x| *x /= top);
                }
            }
            h.apply(*a);
        }
        r
    }
    /// One solve for every hand of the one to act. The sealed bot solves once a hand, and gives a hand that hardly ever comes
    /// here two percent of the likeliest one's weight first. Such hands get their best play against the other one's all the same.
    fn solve_river(&self, s: &Seen, start: &Hand, moves: usize, me: usize, w: Ways, out: &mut Every) {
        let first = start.actor as usize;
        let Some(second) = (0..N).find(|&j| j != first && start.folded >> j & 1 == 0) else { return };
        let seats = [first, second];
        let r = self.ranges(s, moves, seats);
        let board = s.board.iter().fold(0u64, |m, &c| m | 1 << c);
        let played = &s.played[moves..];
        let mut solver = Solver::new(&self.t.eval, &self.t.combos, board, start, seats, [&r[0], &r[1]], played, usize::from(me == second));
        solver.solve();
        let Some((moves, hands)) = solver.answers(played) else { return };
        for (hand, p) in hands {
            let mut v: Vec<(Act, f32)> = moves.iter().copied().zip(p).collect();
            clean(&mut v, w.clean);
            out.put(hand as usize, &v, From::River);
        }
    }
}
