//! Looks things up: the trained file and the card groups, for one decision.
use crate::cards::*;
use crate::game::*;
use crate::groups::*;
use crate::river::Solver;
use crate::train::Policy;

pub struct Brain {
    pub t: Tables,
    pub p: Policy,
}

impl Brain {
    pub fn load(groups: &str, file: &str) -> Brain {
        Brain { t: Tables::load(groups), p: Policy::load(file) }
    }
    /// Card groups of all 1326 hands on this board (255 where a card is taken).
    pub fn groups(&self, board: &[u8]) -> Vec<u8> {
        if board.is_empty() {
            return self.t.combos.class.clone();
        }
        let found = self.t.boards.find(board);
        (0..1326).map(|h| self.t.at(board.len() - 2, found, h) as u8).collect()
    }
    pub fn show_first_moves(&self) {
        // who opens what, and answers to an open of the button
        let mut spots = vec![];
        let mut h = Hand::new([STACK; N]);
        for name in ["early", "middle", "cutoff", "button", "small blind"] {
            spots.push((format!("first in: {name}"), h));
            h.apply(Act::Fold);
        }
        for (name, folds) in [("early", 0), ("button", 3)] {
            let mut h = Hand::new([STACK; N]);
            (0..folds).for_each(|_| h.apply(Act::Fold));
            h.apply(Act::To(250));
            while h.actor != 1 {
                h.apply(Act::Fold);
            }
            spots.push((format!("small blind against {name}'s 250"), h));
            h.apply(Act::Fold);
            spots.push((format!("big blind against {name}'s 250"), h));
            h.apply(Act::To(1100));
            spots.push((format!("{name} against a reraise to 1100"), h));
            h.apply(Act::To(2400));
            spots.push((format!("big blind against {name}'s 2400"), h));
        }
        for (name, h) in spots {
            println!("\n{name}: {:?}", h.menu(1.0).map(|m| m.map(|a| match a { Act::Fold => 0, Act::Call => 1, Act::To(x) => x })));
            let Some(row) = self.p.row(h.situation()) else { println!("not in the file"); continue };
            let mut mean = [0.0; MOVES];
            for hand in 0..1326 {
                let g = self.t.combos.class[hand] as usize;
                (0..MOVES).for_each(|k| mean[k] += row[g * MOVES + k] as f32 / 255.0 / 13.26);
            }
            println!("share of hands: {:.1?}", mean);
            for hi in (0..13usize).rev() {
                let mut line = String::new();
                for lo in (0..13usize).rev() {
                    let g = hi * 13 + lo;
                    let c = &row[g * MOVES..g * MOVES + MOVES];
                    line += &format!("{:3}/{:<3}", c[1] as u32 * 100 / 255, c[2..].iter().map(|&x| x as u32).sum::<u32>() * 100 / 255);
                }
                println!("{} {line}", b"23456789TJQKA"[hi] as char);
            }
        }
    }
}

#[derive(Clone, Copy, Debug)]
pub struct Ways {
    /// Solve the river when two are left.
    pub river: bool,
    /// Chances below this are dropped.
    pub clean: f32,
}
pub const BEST: Ways = Ways { river: true, clean: 0.2 };

pub struct Seen<'a> {
    pub stacks: [i32; N],
    pub hole: [u8; 2],
    pub board: &'a [u8],
    pub played: &'a [Act],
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

pub fn clean(v: &mut Vec<(Act, f32)>, floor: f32) {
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
    /// The moves and their chances at the seat to act, and where they come from.
    pub fn decide(&self, s: &Seen, w: Ways) -> (Vec<(Act, f32)>, &'static str) {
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
        let hand = self.t.combos.of(s.hole[0], s.hole[1]);
        if let (true, Some((start, i))) = (w.river, river) {
            if start.live().count_ones() == 2 {
                if let Some(mut v) = self.solve_river(s, &start, i, hand, h.actor as usize) {
                    clean(&mut v, w.clean);
                    return (v, "river");
                }
            }
        }
        let group = self.group(s.board, hand);
        let menu = h.menu(1.0);
        for (i, key) in h.alike().into_iter().enumerate() {
            let Some(row) = self.p.row(key) else { continue };
            let c = &row[group * MOVES..group * MOVES + MOVES];
            let mut v: Vec<(Act, f32)> = (0..MOVES).filter_map(|k| menu[k].map(|a| (a, c[k] as f32))).collect();
            if v.iter().map(|x| x.1).sum::<f32>() > 100.0 {
                clean(&mut v, 0.0);
                clean(&mut v, w.clean);
                return (v, if i == 0 { "trained" } else { "alike" });
            }
        }
        // Nothing learned here: pot odds against the hand's plain chance.
        let others = h.live().count_ones() as f32 - 1.0;
        let e = if s.board.is_empty() { self.plain(hand) } else { self.t.mean[s.board.len() - 3][group] }.powf(others.min(2.0));
        let call = h.to_call() as f32;
        let price = call / (h.pot() as f32 + call);
        let raise = (2..MOVES).rev().filter_map(|k| menu[k]).find(|a| *a != Act::To(h.stacks[h.actor as usize] + h.bets[h.actor as usize]) || e > 0.9);
        let a = match raise {
            Some(r) if e > if call > 0.0 { 0.85 } else { 0.7 } => r,
            _ if call > 0.0 && e < price + if h.street == 3 { 0.2 } else { 0.12 } => Act::Fold,
            _ => Act::Call,
        };
        (vec![(a, 1.0)], "rule")
    }
    /// A starting hand's rough chance against a random one.
    fn plain(&self, hand: usize) -> f32 {
        let [a, b] = self.t.combos.cards[hand];
        let (hi, lo) = ((a.max(b) / 4) as f32, (a.min(b) / 4) as f32);
        if hi == lo { 0.5 + 0.0285 * hi } else { 0.32 + 0.02 * hi + 0.0085 * lo + if a % 4 == b % 4 { 0.03 } else { 0.0 } }
    }
    fn group(&self, board: &[u8], hand: usize) -> usize {
        if board.is_empty() { self.t.combos.class[hand] as usize } else { self.t.at(board.len() - 2, self.t.boards.find(board), hand) }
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
                        let g = groups.1[hand] as usize;
                        if g == 255 {
                            r[k][hand] = 0.0;
                            continue;
                        }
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
    fn solve_river(&self, s: &Seen, start: &Hand, moves: usize, hand: usize, me: usize) -> Option<Vec<(Act, f32)>> {
        let first = start.actor as usize;
        let second = (0..N).find(|&j| j != first && start.folded >> j & 1 == 0)?;
        let seats = [first, second];
        let mut r = self.ranges(s, moves, seats);
        let k = usize::from(me == second);
        r[k][hand] = r[k][hand].max(0.02);
        let board = s.board.iter().fold(0u64, |m, &c| m | 1 << c);
        let played = &s.played[moves..];
        let mut solver = Solver::new(&self.t.eval, &self.t.combos, board, start, seats, [&r[0], &r[1]], played);
        solver.solve();
        if std::env::var("WEEKBOT_BENCH").is_ok() {
            let t = std::time::Instant::now();
            solver.solve();
            let ms = t.elapsed().as_secs_f64() * 1e3;
            println!("nodes {:?} rounds {} ms {ms:.1} hole {:.2}% of the pot {:.1}", solver.size(), solver.rounds(), 1e4 * solver.hole() / start.old_pot as f32, start.old_pot as f32 / 100.0);
        }
        solver.answer(played, hand)
    }
}
impl Brain {
    /// A hand's plain chance against a random one.
    pub fn strength(&self, board: &[u8], hole: [u8; 2]) -> f32 {
        let hand = self.t.combos.of(hole[0], hole[1]);
        if board.is_empty() { self.plain(hand) } else { self.t.mean[board.len() - 3][self.group(board, hand)] }
    }
}
