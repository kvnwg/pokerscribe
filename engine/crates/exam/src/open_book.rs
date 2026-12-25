//! The exam's weak players as open books: what each of them does with every hand, exactly.
//!
//! **This is a measuring tool and never a bot.** Whoever plays with it knows the others' strategies, which nobody at a
//! table does. It answers one question: how much could somebody win who reads these players perfectly
//! (`docs/research/runs/council/room/README.md`)? So it opens tables of the tuning range only, no agent's name
//! leads here, and nothing that uses it may sit an exam.
//!
//! The chances are written down beside the players' own code ([`crate::amateur`], [`crate::people`],
//! [`arena::simbots::decide`]); `tests/open_book.rs` asks the players themselves and compares.

use std::cell::RefCell;
use std::sync::Arc;

use arena::simbots::{self, decide, Style};
use arena::{Agent, Player, View};
use nlhe::{Action, Card, Rng, Street};

use crate::amateur::{rank, Amateur};
use crate::people::{People, Person};
use crate::spot::{cell, draw, kind};
use crate::tables::{formula, seat_rng, Kind, Range, OTHERS};

/// Folding, checking, calling, raising: where [`Open::chances`] puts them.
pub const FOLD: usize = 0;
pub const CHECK: usize = 1;
pub const CALL: usize = 2;
pub const RAISE: usize = 3;

/// One weak player, seen through.
#[derive(Clone, Copy)]
pub enum Open {
    Formula(Style),
    Amateur(Amateur),
    Learned(Person),
}

/// What every two-card hand is to a kind of player on one board.
pub enum Looks {
    /// To the formula: the share of hands at least as good before the flop, the strength after it. To an amateur
    /// before the flop: the share of hands that look at least as good.
    Number(Vec<f64>),
    /// To a learned player: the kind of hand. To an amateur after the flop: what it goes by, and the draw.
    Class(Vec<u8>),
}

/// Every two-card hand: the higher number first.
pub fn hands() -> &'static [[Card; 2]] {
    static ALL: std::sync::OnceLock<Vec<[Card; 2]>> = std::sync::OnceLock::new();
    ALL.get_or_init(|| (0..52u8).flat_map(|a| (0..a).map(move |b| [a, b])).collect())
}

/// Boards kept by each thread, for each kind of player.
const KEPT: usize = 32;

/// A kind of player (its place in [`Kind::ALL`]), a board, and what every hand is there.
type Seen = (usize, Vec<Card>, Arc<Looks>);

/// What each hand is on a board; a hand that shares a card with it gets anything.
fn looks(kind_of_player: usize, board: &[Card]) -> Arc<Looks> {
    thread_local!(static SEEN: RefCell<Vec<Seen>> = const { RefCell::new(Vec::new()) });
    SEEN.with_borrow_mut(|seen| {
        if let Some(i) = seen.iter().position(|x| x.0 == kind_of_player && x.1 == board) {
            return Arc::clone(&seen[i].2);
        }
        let new = Arc::new(all_looks(kind_of_player, board));
        if seen.len() >= KEPT {
            seen.remove(0);
        }
        seen.push((kind_of_player, board.to_vec(), Arc::clone(&new)));
        new
    })
}

fn all_looks(kind_of_player: usize, board: &[Card]) -> Looks {
    let on_board = |h: &[Card; 2]| board.contains(&h[0]) || board.contains(&h[1]);
    let numbers = |f: &dyn Fn([Card; 2]) -> f64| Looks::Number(hands().iter().map(|h| if on_board(h) { 0.0 } else { f(*h) }).collect());
    let classes = |f: &dyn Fn([Card; 2]) -> u8| Looks::Class(hands().iter().map(|h| if on_board(h) { 0 } else { f(*h) }).collect());
    match (Kind::ALL[kind_of_player], board.is_empty()) {
        (Kind::Formula, true) => numbers(&simbots::preflop_percentile),
        (Kind::Formula, false) => numbers(&|h| simbots::strength(h, board)),
        (Kind::Amateur, true) => numbers(&rank),
        (Kind::Amateur, false) => classes(&|h| kind(h, board) as u8 * 3 + draw(h, board) as u8),
        (Kind::Learned, _) => classes(&|h| kind(h, board) as u8),
    }
}

impl Open {
    /// Somebody of this kind, drawn as the exam draws them.
    pub fn drawn(kind: Kind, rng: &mut Rng) -> Open {
        match kind {
            Kind::Formula => Open::Formula(formula(rng)),
            Kind::Amateur => Open::Amateur(Amateur::drawn(rng)),
            Kind::Learned => Open::Learned(Person::drawn(People::of(Range::Tuning), rng)),
        }
    }

    /// The five players that [`crate::tables::table`] seats. Tuning seeds only.
    pub fn table(kind: Kind, seed: u64, number: u64) -> Result<Vec<Open>, String> {
        match Range::of(seed)? {
            Range::Tuning => Ok((0..OTHERS as u64).map(|seat| Open::drawn(kind, &mut seat_rng(kind, seed, number, seat))).collect()),
            range => Err(format!("seed {seed} is of the {} range: nobody looks into those players", range.name())),
        }
    }

    /// Five of the exam's loosest amateurs: drawn by the same maker, and only those stay who see a flop with half of all hands or more and
    /// pay for a small pair up to 29% of the pot (about one amateur in 24). No table of the exam. Tuning seeds only.
    pub fn loose_table(seed: u64, number: u64) -> Result<Vec<Open>, String> {
        if Range::of(seed)? != Range::Tuning {
            return Err(format!("seed {seed} is not of the tuning range"));
        }
        let one = |seat: u64| {
            let mut rng = seat_rng(Kind::Amateur, seed ^ 0x6C6F_6F73, number, seat);
            loop {
                let x = Amateur::drawn(&mut rng);
                if x.plays >= 0.5 && x.pays[1] >= 0.29 {
                    return Open::Amateur(x);
                }
            }
        };
        Ok((0..OTHERS as u64).map(one).collect())
    }

    /// The player as the exam seats it.
    pub fn agent(self, name: &str) -> Agent {
        match self {
            Open::Formula(style) => Agent::of(name, simbots::SimBot::new(style)),
            Open::Amateur(x) => Agent::of(name, x),
            Open::Learned(x) => Agent::of(name, x),
        }
    }

    /// Its move at `view`, the one the seated player makes.
    pub fn act(&self, view: &View<'_>) -> Action {
        match self {
            Open::Formula(style) => {
                let mut rng = view.rng();
                decide(style, view, &mut || crate::people::unit(&mut rng))
            }
            Open::Amateur(x) => { *x }.act(view),
            Open::Learned(x) => { *x }.act(view),
        }
    }

    fn kind(&self) -> usize {
        match self {
            Open::Formula(_) => Kind::Formula as usize,
            Open::Amateur(_) => Kind::Amateur as usize,
            Open::Learned(_) => Kind::Learned as usize,
        }
    }

    /// Multiplies the weight of each of [`hands`] by the chance that the player to act at `view` does `did`
    /// ([`FOLD`] to [`RAISE`]) with it. The cards in `view` aren't looked at.
    pub fn weigh(&self, view: &View<'_>, did: usize, weights: &mut [f64]) {
        let looks = looks(self.kind(), view.board());
        match (self, &*looks) {
            (Open::Formula(style), Looks::Number(x)) => {
                let spot = Priced::at(view);
                multiply(weights, x, |x| spot.moves(formula_chances(style, view, x))[did]);
            }
            (Open::Amateur(a), Looks::Number(x)) => {
                let spot = Priced::at(view);
                multiply(weights, x, |x| spot.moves(a.before_flop(view, x))[did]);
            }
            (Open::Amateur(a), Looks::Class(x)) => {
                let spot = Priced::at(view);
                let of: Vec<f64> = (0..75).map(|c| spot.moves(a.after_flop(view, c / 3, c % 3))[did]).collect();
                multiply(weights, x, |c| of[c as usize]);
            }
            (Open::Learned(p), Looks::Class(x)) => {
                let (spot, cell) = (Priced::at(view), cell(view));
                let of: Vec<f64> = (0..if view.board().is_empty() { 169 } else { 25 }).map(|k| {
                    let all = p.chances_at(cell, k);
                    let sum: f64 = all.iter().sum();
                    spot.moves(all.map(|x| x / sum))[did]
                }).collect();
                multiply(weights, x, |k| of[k as usize]);
            }
            _ => unreachable!("looks of another kind of player"),
        }
    }

    /// The chances of folding, checking, calling and raising with one hand.
    pub fn chances(&self, view: &View<'_>, hand: [Card; 2]) -> [f64; 4] {
        let i = hands().iter().position(|h| *h == hand || [h[1], h[0]] == hand).expect("a hand");
        std::array::from_fn(|did| {
            let mut weights = vec![0.0; hands().len()];
            weights[i] = 1.0;
            self.weigh(view, did, &mut weights);
            weights[i]
        })
    }
}

fn multiply<T: Copy>(weights: &mut [f64], looks: &[T], chance: impl Fn(T) -> f64) {
    weights.iter_mut().zip(looks).filter(|x| *x.0 > 0.0).for_each(|(w, &x)| *w *= chance(x));
}

/// What the table allows.
struct Priced {
    free: bool,
    can_raise: bool,
}

impl Priced {
    fn at(view: &View<'_>) -> Priced {
        Priced { free: view.max_bet() == view.bets()[view.seat()], can_raise: view.legal().raise.is_some() }
    }

    /// From the chances of getting out, staying in and raising to those of the four moves: a raise that isn't
    /// allowed is a call, or a check.
    fn moves(&self, [out, along, raise]: [f64; 3]) -> [f64; 4] {
        let (along, raise) = if self.can_raise { (along, raise) } else { (along + raise, 0.0) };
        if self.free { [0.0, out + along, 0.0, raise] } else { [out, 0.0, along, raise] }
    }
}

fn yes(x: bool) -> f64 {
    x as u8 as f64
}

/// [`decide`]'s chances of getting out, staying in and raising, for a hand of this place or strength.
fn formula_chances(style: &Style, view: &View<'_>, x: f64) -> [f64; 3] {
    let [vpip, pfr, three, bets, calls, bluff, aggression] = style.numbers;
    let of = |raise: f64, stays: bool| [(1.0 - raise) * yes(!stays), (1.0 - raise) * yes(stays), raise];
    let (bb, current) = (view.big_blind() as f64, view.max_bet() as f64);
    if view.board().is_empty() {
        if current <= bb {
            return of(yes(x <= pfr), x <= vpip);
        }
        let big = current >= 25.0 * bb;
        let mut calls = (vpip - pfr) * 0.6 + pfr * 0.5;
        if big {
            calls *= 0.4;
        }
        let stays = x <= calls || (style.station && x <= vpip * 0.7 && !big);
        return of(yes(x <= three * if big { 0.5 } else { 1.0 }), stays);
    }
    let to_call = (view.max_bet() - view.bets()[view.seat()]) as f64;
    if to_call <= 0.0 {
        let wants = if x >= bets { 1.0 } else if x < 0.35 { bluff } else { 0.0 };
        let wants = wants * if x >= 0.9 { 1.0 - style.trap.unwrap_or(0.0) } else { 1.0 };
        return of(wants * if x >= 0.9 { 1.0 } else { aggression }, true);
    }
    let price = to_call / (view.pot() as f64 + to_call);
    let raise = if x >= (bets + 0.15).max(0.85) { style.raise.unwrap_or(aggression) } else { 0.0 };
    let need = price * if style.station { 0.6 } else { 1.0 };
    of(raise, x >= (calls * (0.6 + price)).max(need + 0.1) || (style.station && x >= 0.3))
}

impl Amateur {
    /// The chances of getting out, staying in and raising before the flop with a hand that looks better than
    /// all but this share.
    fn before_flop(&self, view: &View<'_>, share: f64) -> [f64; 3] {
        let (bb, bet) = (view.big_blind() as f64, view.max_bet() as f64);
        let of = |raise: f64, stays: bool| [(1.0 - raise) * yes(!stays), (1.0 - raise) * yes(stays), raise];
        if bet <= bb {
            return of(yes(share <= self.raises) * (1.0 - self.limps_anyway), share <= self.plays);
        }
        let scare = (3.5 * bb / bet).clamp(0.08, 1.0).sqrt();
        let paid = view.bets()[view.seat()] as f64 / bet;
        of(yes(share <= self.reraises * scare), share <= self.plays * (self.sticks * scare).max(0.8 * paid))
    }

    /// The same after the flop, with this kind of hand and draw ([`crate::spot`]).
    fn after_flop(&self, view: &View<'_>, kind: usize, drawing: usize) -> [f64; 3] {
        let class = match kind {
            21.. => 0,
            15..=20 => 1,
            9..=14 => 2,
            _ if drawing == 2 => 3,
            _ => 4,
        };
        let of = |raise: f64, stays: f64| [(1.0 - raise) * (1.0 - stays), (1.0 - raise) * stays, raise];
        if view.to_call() == 0 {
            let raised = view.history().iter().rfind(|m| m.street == Street::Preflop && matches!(m.action, Action::RaiseTo(_)));
            let led = raised.is_some_and(|m| m.seat as usize == view.seat());
            return of(self.bets[if class == 4 && led && view.street() == Street::Flop { 5 } else { class }], 1.0);
        }
        let owed = view.to_call() as f64;
        let price = owed / (view.pot() as f64 + owed);
        let (raise, pays) = match class {
            0 => return of(self.raises_big, 1.0),
            1 => (0.0, self.pays[0]),
            2 => (0.0, self.pays[1]),
            3 => (self.semi_bluff, self.pays[2]),
            _ if drawing == 1 => (0.0, self.pays[3]),
            _ => (0.0, 0.0),
        };
        let curious = if view.street() == Street::River { self.curious } else { 0.0 };
        of(raise, if price <= pays { 1.0 } else { curious })
    }
}
