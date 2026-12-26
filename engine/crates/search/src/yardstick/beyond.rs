//! The rest of a hand behind the yardstick's leaves: everybody plays on by the book, each in one of its four ways
//! ([`crate::multi::rollout`]), with the real chips, on the drawn board.
//!
//! The player who is being improved walks all his moves with all his hands. An opponent's move is drawn, by how often his hands
//! together make it, and his hands' chances are put right for it. So a walk stays short with any number of opponents, and its mean is
//! the true one.

use std::collections::HashMap;
use std::rc::Rc;

use abstract_game::{Bucketer, TableNext};
use blueprint::TableBlueprint;
use cfr::Rng;
use lbr::PublicState;
use nlhe::{Action, State, MAX_PLAYERS};

use super::solver::{worth, Against, End, Holder, Rows, Table, NONE};
use crate::leaf::{kind, BIAS, MAX_EDGES};
use crate::multi::rollout::CONTINUATIONS;

/// The ways to play on.
pub const LANES: usize = CONTINUATIONS;

/// A strategy file as the walk needs it.
pub trait Book: Sync {
    /// The file's decision point for a real hand, and the hand as the file sees it.
    fn find(&self, public: &PublicState<'_>) -> Option<(u32, State)>;
    fn moves(&self, node: u32) -> Vec<(Action, Option<u32>)>;
    fn street(&self, node: u32) -> usize;
    fn groups(&self, street: usize) -> usize;
    fn chances(&self, node: u32, group: u64, out: &mut [f64]);
}

impl<B: Bucketer + Sync> Book for TableBlueprint<B> {
    fn find(&self, public: &PublicState<'_>) -> Option<(u32, State)> {
        let (node, at, _) = self.walk(public);
        Some((node?, at))
    }

    fn moves(&self, node: u32) -> Vec<(Action, Option<u32>)> {
        let tree = self.game().tree();
        let next = |i| match tree.next(node, i) {
            TableNext::Node(c) => Some(c),
            _ => None,
        };
        tree.actions(node).enumerate().map(|(i, a)| (a, next(i))).collect()
    }

    fn street(&self, node: u32) -> usize {
        self.game().tree().node(node).street.index()
    }

    fn groups(&self, street: usize) -> usize {
        const STREETS: [nlhe::Street; 4] = [nlhe::Street::Preflop, nlhe::Street::Flop, nlhe::Street::Turn, nlhe::Street::River];
        self.game().bucketer().num_buckets(STREETS[street]) as usize
    }

    fn chances(&self, node: u32, group: u64, out: &mut [f64]) {
        self.strategy_into(node, group, out)
    }
}

/// Where a move leads.
#[derive(Clone, Copy, Debug, PartialEq)]
enum To {
    /// Nobody has been there yet.
    New,
    Point(u32),
    End(u32),
}

/// A decision of the rest of the hand: the file's, and the real one beside it.
struct Point {
    node: u32,
    /// The holder who acts.
    who: usize,
    street: usize,
    moves: Vec<(Action, Option<u32>)>,
    kinds: [u8; MAX_EDGES],
    to: [To; MAX_EDGES],
    book: Box<State>,
    real: Box<State>,
    /// The file's chances, [by move][by group].
    chances: Option<Rc<Vec<f32>>>,
}

/// The rest of the hand from every leaf of one subgame, found as it is walked.
pub struct Beyond<'a> {
    book: &'a dyn Book,
    points: Vec<Point>,
    ends: Vec<End>,
    from: HashMap<u32, To>,
    /// What every seat had put in when the subgame started, and the holders' seats.
    start: Vec<u32>,
    seats: Vec<usize>,
    /// Leaves whose betting the file can't follow: they are checked down.
    pub lost: usize,
}

/// What stays the same during one walk.
struct Walk<'t> {
    holders: &'t [Holder],
    table: &'t Table,
    me: usize,
}

/// The sum of a holder's ways, by hand.
fn together(ways: &[f32], hands: usize, rows: &mut Rows) -> Vec<f32> {
    let mut out = rows.take(hands);
    for way in ways.chunks_exact(hands) {
        out.iter_mut().zip(way).for_each(|(o, x)| *o += x);
    }
    out
}

/// The chances of every way at a point, [by way][by move][by group].
fn leaning(chances: &[f32], n: usize, kinds: &[u8; MAX_EDGES], rows: &mut Rows) -> Vec<f32> {
    let groups = chances.len() / n;
    let mut out = rows.take(LANES * chances.len());
    out[..chances.len()].copy_from_slice(chances);
    let mut more = rows.take(groups);
    for way in 1..LANES {
        more.fill(1.0);
        for a in (0..n).filter(|&a| kinds[a] as usize + 1 == way) {
            more.iter_mut().zip(&chances[a * groups..]).for_each(|(m, p)| *m += (BIAS as f32 - 1.0) * p);
        }
        more.iter_mut().for_each(|m| *m = 1.0 / *m);
        for a in 0..n {
            let by = if kinds[a] as usize + 1 == way { BIAS as f32 } else { 1.0 };
            let to = &mut out[(way * n + a) * groups..(way * n + a + 1) * groups];
            to.iter_mut().zip(&chances[a * groups..]).zip(&more).for_each(|((o, p), m)| *o = p * by * m);
        }
    }
    rows.give(more);
    out
}

impl<'a> Beyond<'a> {
    /// `start`: what every seat had put in when the subgame started. `seats`: those still in then, in order.
    pub fn new(book: &'a dyn Book, start: &[u32], seats: Vec<usize>) -> Beyond<'a> {
        Beyond { book, points: vec![], ends: vec![], from: HashMap::new(), start: start.to_vec(), seats, lost: 0 }
    }

    /// The hand is over, or nobody bets any more: how it ends.
    fn end(&mut self, state: &State) -> To {
        let mut state = state.clone();
        while !state.is_terminal() {
            let passive = if state.legal_actions().check { Action::Check } else { Action::Call };
            state.apply(passive).expect("a check or a call");
        }
        let in_hand = self.seats.iter().enumerate().filter(|(_, &s)| !state.is_folded(s)).fold(0u8, |m, (k, _)| m | 1 << k);
        self.ends.push(End::new(state.committed(), &self.start, &self.seats, in_hand));
        To::End(self.ends.len() as u32 - 1)
    }

    fn point(&mut self, node: u32, book: State, real: State) -> To {
        // The file counts its seats from the button.
        let n = real.num_players();
        let seat = |s: usize| (s + n - book.button() + real.button()) % n;
        let same = book.current_player().map(seat) == real.current_player() && book.street() == real.street() && self.book.street(node) == real.street().index();
        if !same || real.is_terminal() {
            return self.end(&real);
        }
        let moves = self.book.moves(node);
        let mut kinds = [0; MAX_EDGES];
        kinds.iter_mut().zip(&moves).for_each(|(k, m)| *k = kind(m.0) as u8);
        let acts = real.current_player().expect("somebody acts");
        self.points.push(Point {
            node,
            who: self.seats.iter().position(|&s| s == acts).expect("in the hand"),
            street: real.street().index(),
            moves,
            kinds,
            to: [To::New; MAX_EDGES],
            book: Box::new(book),
            real: Box::new(real),
            chances: None,
        });
        To::Point(self.points.len() as u32 - 1)
    }

    /// Where move `a` leads. A bet is the same share of the real pot as of the file's, all in stays all in.
    fn next(&mut self, at: u32, a: usize) -> To {
        let p = &self.points[at as usize];
        if p.to[a] != To::New {
            return p.to[a];
        }
        let (action, child) = p.moves[a];
        let same = match action {
            Action::RaiseTo(x) => {
                let seat = p.book.current_player().expect("somebody acts");
                let all_in = x >= p.book.bets()[seat] + p.book.stacks()[seat];
                let over = |s: &State| (s.max_bet() as f64, (s.pot() + s.max_bet() - s.bets()[s.current_player().unwrap()]) as f64);
                let ((bet, base), (real_bet, real_base)) = (over(&p.book), over(&p.real));
                Action::RaiseTo(if all_in { u32::MAX } else { (real_bet + (x as f64 - bet) / base * real_base).round() as u32 })
            }
            a => a,
        };
        let (mut book, mut real) = ((*p.book).clone(), (*p.real).clone());
        book.apply(action).expect("the file's own move");
        let legal = crate::street::legalize(&real, same);
        real.apply(legal).expect("a legal move");
        let to = match child {
            Some(c) if !real.is_terminal() => self.point(c, book, real),
            _ => self.end(&real),
        };
        self.points[at as usize].to[a] = to;
        to
    }

    fn chances(&mut self, at: u32) -> Rc<Vec<f32>> {
        let p = &mut self.points[at as usize];
        if let Some(c) = &p.chances {
            return Rc::clone(c);
        }
        let (n, groups) = (p.moves.len(), self.book.groups(p.street));
        let mut out = vec![0f32; n * groups];
        let mut row = [0f64; MAX_EDGES];
        for g in 0..groups {
            self.book.chances(p.node, g as u64, &mut row[..n]);
            (0..n).for_each(|a| out[a * groups + g] = row[a] as f32);
        }
        let out = Rc::new(out);
        p.chances = Some(Rc::clone(&out));
        out
    }

    /// What the hands of `me` are worth at leaf `id` (the real hand there: `state`), chips since the subgame's start times the others'
    /// chances: [by way][by hand], or [by hand] alone when his way makes no difference. `picks`: each holder's chances of the four ways,
    /// [by way][by hand], nothing for one who is all in.
    #[allow(clippy::too_many_arguments)]
    pub fn play_on(&mut self, holders: &[Holder], table: &Table, me: usize, id: u32, state: &State, reach: &[Vec<f32>], picks: &[Vec<f32>], scale: &[f32], rng: &mut Rng, rows: &mut Rows) -> Vec<f32> {
        let to = match self.from.get(&id) {
            Some(&to) => to,
            None => {
                let to = match self.book.find(&PublicState::new(state)) {
                    Some((node, book)) => self.point(node, book, state.clone()),
                    None => {
                        self.lost += 1;
                        self.end(state)
                    }
                };
                self.from.insert(id, to);
                to
            }
        };
        let mut ways: Vec<Vec<f32>> = (0..holders.len())
            .map(|k| {
                if k == me || state.is_folded(holders[k].seat) {
                    return vec![];
                }
                if picks[k].is_empty() {
                    return reach[k].clone();
                }
                picks[k].chunks_exact(reach[k].len()).flat_map(|p| p.iter().zip(&reach[k]).map(|(p, r)| p * r)).collect()
            })
            .collect();
        self.rest(&Walk { holders, table, me }, to, &mut ways, scale, rng, rows)
    }

    fn rest(&mut self, w: &Walk<'_>, to: To, ways: &mut [Vec<f32>], scale: &[f32], rng: &mut Rng, rows: &mut Rows) -> Vec<f32> {
        let me = w.me;
        let hands = w.holders[me].len();
        let at = match to {
            To::New => unreachable!("it was looked up"),
            To::Point(at) => at,
            To::End(e) => {
                let end = &self.ends[e as usize];
                let mut reach = [const { Vec::new() }; MAX_PLAYERS];
                for k in (0..w.holders.len()).filter(|&k| k != me && end.in_hand >> k & 1 == 1) {
                    reach[k] = together(&ways[k], w.holders[k].len(), rows);
                }
                let mut out = rows.take(hands);
                worth(w.holders, w.table, me, end, &reach[..w.holders.len()], scale, &mut out, rows);
                reach.into_iter().filter(|r| !r.is_empty()).for_each(|r| rows.give(r));
                return out;
            }
        };
        let p = &self.points[at as usize];
        let (who, n, street, kinds) = (p.who, p.moves.len(), p.street, p.kinds);
        let chances = self.chances(at);
        let groups = chances.len() / n;
        let group = &w.table.groups[who][street];
        let lean = leaning(&chances, n, &kinds, rows);
        let row = |way: usize, a: usize| &lean[(way * n + a) * groups..(way * n + a + 1) * groups];
        if who == me {
            let mut out = rows.take(LANES * hands);
            for a in 0..n {
                if chances[a * groups..(a + 1) * groups].iter().all(|&p| p <= 0.0) {
                    continue;
                }
                let v = if kinds[a] == 0 {
                    let mut v = rows.take(hands);
                    v.copy_from_slice(scale);
                    let real = &self.points[at as usize].real;
                    let put = (real.committed()[self.seats[me]] - self.start[self.seats[me]]) as f32;
                    for k in (0..w.holders.len()).filter(|&k| k != me && !real.is_folded(self.seats[k])) {
                        let sum = together(&ways[k], w.holders[k].len(), rows);
                        Against { mine: &w.holders[me], other: &w.holders[k], who: [me, k] }.mass(&sum, &mut v);
                        rows.give(sum);
                    }
                    v.iter_mut().for_each(|x| *x *= -put);
                    v
                } else {
                    let next = self.next(at, a);
                    self.rest(w, next, ways, scale, rng, rows)
                };
                for way in 0..LANES {
                    let p = row(way, a);
                    let v = if v.len() == hands { &v[..] } else { &v[way * hands..(way + 1) * hands] };
                    for ((o, v), &g) in out[way * hands..(way + 1) * hands].iter_mut().zip(v).zip(group) {
                        if g != NONE {
                            *o += p[g as usize] * v;
                        }
                    }
                }
                rows.give(v);
            }
            rows.give(lean);
            return out;
        }
        // An opponent: how often his hands together make each move.
        let theirs = w.holders[who].len();
        let mut mass = [0f32; MAX_EDGES];
        let mut by_group = rows.take(LANES * groups);
        for (way, r) in ways[who].chunks_exact(theirs).enumerate() {
            let to = &mut by_group[way * groups..(way + 1) * groups];
            for (r, &g) in r.iter().zip(group) {
                if g != NONE {
                    to[g as usize] += r;
                }
            }
            for (a, m) in mass[..n].iter_mut().enumerate() {
                *m += to.iter().zip(row(way, a)).map(|(r, p)| r * p).sum::<f32>();
            }
        }
        rows.give(by_group);
        let all: f32 = mass[..n].iter().sum();
        if all <= 0.0 {
            rows.give(lean);
            return rows.take(hands);
        }
        let mut left = rng.next_f64() as f32 * all;
        let a = (0..n)
            .find(|&a| {
                left -= mass[a];
                left < 0.0
            })
            .unwrap_or_else(|| (0..n).rfind(|&a| mass[a] > 0.0).expect("a move"));
        let more = all / mass[a];
        let mut then = rows.take(ways[who].len());
        for (way, (to, from)) in then.chunks_exact_mut(theirs).zip(ways[who].chunks_exact(theirs)).enumerate() {
            let p = row(way, a);
            for ((t, f), &g) in to.iter_mut().zip(from).zip(group) {
                *t = if g == NONE { 0.0 } else { f * p[g as usize] * more };
            }
        }
        rows.give(lean);
        let next = self.next(at, a);
        let out = if kinds[a] == 0 {
            let sum = together(&then, theirs, rows);
            let mut scale = scale.to_vec();
            Against { mine: &w.holders[me], other: &w.holders[who], who: [me, who] }.mass(&sum, &mut scale);
            rows.give(sum);
            self.rest(w, next, ways, &scale, rng, rows)
        } else {
            std::mem::swap(&mut ways[who], &mut then);
            let out = self.rest(w, next, ways, scale, rng, rows);
            std::mem::swap(&mut ways[who], &mut then);
            out
        };
        rows.give(then);
        out
    }
}
