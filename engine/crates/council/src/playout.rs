//! Playing a hand out: hidden cards are dealt from what the others' moves say, everybody plays on,
//! and we count our chips at the end.

use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Deal, EvalRanker, State};

use crate::cards::{draw_of, made, mask, Starts, GUTSHOT, HANDS, STRONG_DRAW};
use crate::dice::{mix, Dice};
use crate::models::{Drawer, Memo, Model};
use crate::spot::{check_or_call, check_or_fold, drawn, raise_to, Did, Facts, SEATS};
use crate::File;

/// A way for us to play on after the move being tried: the simulator's formula with these numbers.
/// The rule tries several and believes the best of them.
#[derive(Clone, Copy, Debug)]
pub struct Plan {
    /// The best share of hands to play, to raise and to raise again with.
    plays: f64,
    raises: f64,
    reraises: f64,
    /// The strength to bet from, and to call from.
    bets: f64,
    calls: f64,
    bluffs: f64,
    /// How often it bets when it could.
    often: f64,
    size: (f64, f64),
}

pub const PLANS: [Plan; 4] = [
    // Tight and usual.
    Plan { plays: 0.22, raises: 0.18, reraises: 0.06, bets: 0.65, calls: 0.55, bluffs: 0.12, often: 0.65, size: (0.5, 0.9) },
    // Bets its good hands big, never bluffs.
    Plan { plays: 0.25, raises: 0.20, reraises: 0.06, bets: 0.45, calls: 0.50, bluffs: 0.0, often: 1.0, size: (0.8, 1.1) },
    // Quiet, calls.
    Plan { plays: 0.20, raises: 0.10, reraises: 0.03, bets: 0.80, calls: 0.40, bluffs: 0.0, often: 0.5, size: (0.5, 0.9) },
    // Bets and bluffs a lot.
    Plan { plays: 0.35, raises: 0.28, reraises: 0.10, bets: 0.55, calls: 0.45, bluffs: 0.40, often: 0.90, size: (0.5, 0.9) },
];

/// The number of the plan after [`PLANS`]: we play on by our own file ([`crate::fixed::Weighing::by_file`]).
pub const BY_FILE: u8 = PLANS.len() as u8;

/// The number after that: we ask the council again at each later decision ([`crate::again`]).
pub const ANEW: u8 = BY_FILE + 1;

/// A hand's strength as the plans count it. `real`: with the draws that people mean ([`crate::fixed::Weighing::real_draws`]).
pub(crate) fn counted(real: bool, hand: [Card; 2], board: &[Card]) -> f64 {
    let made = made(hand, board).powf(2.2);
    match draw_of(real, hand, board) {
        STRONG_DRAW => made.max(0.45),
        GUTSHOT => made.max(0.3),
        _ => made,
    }
}

/// What a plan does at one spot with one draw of its dice, for every hand: `does[k]` where `k` of the
/// `cuts` lie below the hand's place or strength.
pub(crate) struct Moves {
    cuts: [f64; 3],
    does: [Action; 4],
    /// A hand of just a cut's strength: below it before the flop, above it after.
    preflop: bool,
}

impl Moves {
    #[inline]
    pub(crate) fn with(&self, x: f64) -> Action {
        let below = |cut: &f64| if self.preflop { x > *cut } else { x >= *cut };
        self.does[self.cuts.iter().map(|cut| below(cut) as usize).sum::<usize>()]
    }
}

impl Plan {
    /// [`Plan::act`] for every hand at once.
    pub(crate) fn moves(&self, s: &State, f: &Facts, luck: (f64, f64)) -> Moves {
        let act = |x| self.act(s, f, x, luck);
        let mut cuts = if f.preflop && f.unraised() {
            [self.raises, self.plays, self.plays]
        } else if f.preflop {
            let (reraises, calls) = self.once_raised(f);
            [reraises, calls, calls]
        } else if f.free() {
            [0.35, self.bets, 0.9]
        } else {
            let (calls, raises) = self.once_bet(f);
            [calls, raises, raises]
        };
        cuts.sort_by(f64::total_cmp);
        // Between two cuts it does the same as on the cut that belongs to that side.
        let [a, b, c] = cuts;
        let does = if f.preflop { [act(a), act(b), act(c), act(2.0)] } else { [act(-1.0), act(a), act(b), act(c)] };
        Moves { cuts, does, preflop: f.preflop }
    }

    /// Before the flop, after a raise: up to which place it raises again, and calls.
    fn once_raised(&self, f: &Facts) -> (f64, f64) {
        let big = f.bet >= 25.0 * f.bb;
        let calls = (self.plays - self.raises) * 0.6 + self.raises * 0.5;
        (self.reraises * if big { 0.5 } else { 1.0 }, if big { calls * 0.4 } else { calls })
    }

    /// After a bet: from which strength on it calls, and may raise.
    fn once_bet(&self, f: &Facts) -> (f64, f64) {
        let price = f.price();
        ((self.calls * (0.6 + price)).max(price + 0.1), (self.bets + 0.15).max(0.85))
    }

    /// Our move with a hand of place or strength `x`; `u` and `z` are two random numbers in [0, 1).
    pub(crate) fn act(&self, s: &State, f: &Facts, x: f64, (u, z): (f64, f64)) -> Action {
        let raise = |to: f64| raise_to(s, f.most.min(to));
        if f.preflop {
            if f.unraised() {
                return if x <= self.raises {
                    raise((3.0 + z) * f.bb)
                } else if x <= self.plays {
                    check_or_call(f)
                } else {
                    check_or_fold(f)
                };
            }
            let (reraises, calls) = self.once_raised(f);
            if x <= reraises {
                return raise(if f.most <= 20.0 * f.bb { f.most } else { f.bet * 3.0 });
            }
            return if x <= calls { check_or_call(f) } else { check_or_fold(f) };
        }
        if f.free() {
            let wants = if x >= self.bets {
                1.0
            } else if x < 0.35 {
                self.bluffs
            } else {
                0.0
            };
            let bets = wants * if x >= 0.9 { 1.0 } else { self.often };
            let size = self.size.0 + (self.size.1 - self.size.0) * z;
            return match drawn(&f.chances(bets, 1.0), u, 0) {
                3 => raise(f.bet + f.bb.max(size * f.pot)),
                _ => Action::Check,
            };
        }
        let (calls, raises) = self.once_bet(f);
        let raises = if x >= raises { self.often } else { 0.0 };
        match drawn(&f.chances(raises, if x >= calls { 1.0 } else { 0.0 }), u, 0) {
            k if k == Did::Raise as usize => raise(f.bet * 3.0 + f.pot * 0.2),
            k if k == Did::Call as usize => Action::Call,
            _ => Action::Fold,
        }
    }
}

/// Our chips at the end of the hand from `s`, where every seat has cards, if we play on by `plan`
/// and the others as their models.
pub fn against_models(mut s: State, us: usize, plan: &Plan, them: &[Option<&Model>; SEATS], seed: u64) -> f64 {
    let mut memos = [Memo::default(); SEATS];
    let mut ours = [f64::NAN; 4];
    let mut turns = [0u64; SEATS];
    while let Some(p) = s.current_player() {
        let hand = s.hole_cards(p);
        let action = if p == us {
            let f = Facts::of(&s);
            let x = &mut ours[s.street().index()];
            if x.is_nan() {
                let starts = Starts::get();
                *x = if f.preflop { starts.place[starts.at(hand)] } else { counted(false, hand, s.board()) };
            }
            let mut dice = Dice::new(mix(seed, (p as u64) << 8 | (turns[p] + 1)));
            let action = plan.act(&s, &f, *x, (dice.unit(), dice.unit()));
            if action == Action::Fold {
                return lost(&s, us);
            }
            action
        } else {
            let model = them[p].expect("everybody still in has a model");
            let mut dice = model.dice(seed, p, turns[p]);
            model.act(&s, hand, &mut memos[p], &mut dice)
        };
        turns[p] += 1;
        s.apply(action).expect("a legal move");
    }
    net(&s, us)
}

/// The same if everybody, we too, plays on by our own file.
pub fn against_copies(mut s: State, us: usize, file: &dyn File, seed: u64, probs: &mut ActionProbs) -> f64 {
    let mut moves = 0u64;
    while let Some(p) = s.current_player() {
        moves += 1;
        let u = Dice::new(mix(seed, moves << 8 | p as u64)).unit();
        probs.clear();
        file.chances(&PublicState::new(&s), s.hole_cards(p), probs);
        let action = probs.sample(u).expect("the file has a move");
        if p == us && action == Action::Fold {
            return lost(&s, us);
        }
        s.apply(action).expect("a legal move");
    }
    net(&s, us)
}

/// Our result if we fold now.
pub fn lost(s: &State, us: usize) -> f64 {
    -(s.committed()[us] as f64)
}

fn net(s: &State, us: usize) -> f64 {
    s.payouts(&EvalRanker).expect("the hand is over")[us] as f64
}

/// Deals that clash are thrown away; after this many a clashing hand is replaced by any other.
const TRIES: u32 = 200;

/// `s` with new hidden cards: a hand for each seat of `live` from what `draw` picks (again from the
/// start when two share a card), anything for those who folded, and the board to come.
pub fn dealt<'a>(
    s: &State,
    us: usize,
    live: &[usize],
    dice: &mut Dice,
    mut draw: impl FnMut(usize, &mut Dice) -> &'a Drawer,
) -> State {
    let starts = Starts::get();
    let n = s.num_players();
    let ours = s.hole_cards(us);
    let known = mask(&ours) | mask(s.board());
    let mut deal = Deal { hole: s.deal().hole, board: [0; 5] };
    let mut used;
    let mut tries = 0;
    'again: loop {
        used = known;
        tries += 1;
        for (k, &seat) in live.iter().enumerate() {
            let hands = draw(k, dice);
            let mut hand = hands.at(dice.unit());
            while (tries > TRIES || hands.total() <= 0.0) && used & mask(&hand) != 0 {
                hand = starts.hands[dice.below(HANDS)];
            }
            if used & mask(&hand) != 0 {
                continue 'again;
            }
            used |= mask(&hand);
            deal.hole[seat] = hand;
        }
        break;
    }
    for seat in (0..n).filter(|&p| p != us && !live.contains(&p)) {
        deal.hole[seat] = [dice.card(&mut used), dice.card(&mut used)];
    }
    for (k, card) in deal.board.iter_mut().enumerate() {
        *card = s.board().get(k).copied().unwrap_or_else(|| dice.card(&mut used));
    }
    s.with_deal(deal).expect("different cards")
}
