//! Every candidate move at every open decision, with what each kind of model says of it: **a measurement**, off by default ([`crate::agent::Trial::log`]).
//! Any rule can be counted on it afterwards, move by move (`docs/research/runs/council/judge/README.md`).
//!
//! It is written after the move is chosen, from the same deals, and changes nothing about it.

use std::cell::RefCell;

use nlhe::{Action, Card, State};

use crate::cards::mask;
use crate::deals::{dealt, Ours, Round, Way};
use crate::dice::{mix, Dice};
use crate::fixed::{each, Clock, Followed, Others, Results, Stream, MOST};
use crate::playout::{BY_FILE, PLANS};
use crate::rule::{pick, HEDGE_HANDS, LOOKS};
use crate::surprise::Surprise;
use crate::File;

/// A gain and its standard error, in chips.
pub type Gain = (f64, f64);

/// What the notes know of one player still in beside us.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Player {
    /// Hands of the session before this one.
    pub hands: u32,
    /// How surely the player is unlike us, this hand included: the logarithm of the odds.
    pub sure: f64,
    /// What is left in the account, in big blinds.
    pub paid: f64,
    /// By kind: how many bits better than our own file it foretold the player, before this hand.
    pub told: Vec<f64>,
    /// By kind: how surprised it was, before this hand.
    pub surprises: Vec<Surprise>,
}

/// One candidate.
#[derive(Clone, Debug, PartialEq)]
pub struct Line {
    pub action: Action,
    /// By kind, in the order of the council's `kinds=`: over the file's move after the first look, and after both.
    pub kinds: Vec<[Gain; 2]>,
    /// Its worth over the file's move if everybody still in is a copy of our file.
    pub copies: f64,
    /// How often our file makes it with this hand.
    pub file: f64,
}

/// One open decision.
#[derive(Clone, Debug, PartialEq)]
pub struct Page {
    /// Moves of the hand before it, so that whoever looks at the hand finds the place.
    pub at: usize,
    /// The file's move and the council's.
    pub home: Action,
    pub chosen: Action,
    /// Which of the braver ways the hand is played in ([`crate::agent::Trial::bold`]), and the least that a player still in has left in the account.
    pub bold: Option<usize>,
    pub paid: f64,
    pub lines: Vec<Line>,
    /// Everybody still in beside us.
    pub players: Vec<Player>,
}

thread_local! {
    static LEDGER: RefCell<Vec<Page>> = const { RefCell::new(vec![]) };
}

pub(crate) fn write(page: Page) {
    LEDGER.with_borrow_mut(|all| all.push(page));
}

/// The pages of this thread since the last time.
pub fn take() -> Vec<Page> {
    LEDGER.take()
}

/// What the kind of model `kind` says that each of `moves` with `hand` gains over the first of them, on the very deals on which a council decides
/// ([`crate::fixed::judge_by`]), whatever the others say. `own`: our file, if it is one of the plans; `real`: [`crate::fixed::Weighing::real_draws`]. `None` if too few deals leave us our cards.
#[allow(clippy::too_many_arguments)]
pub(crate) fn says(s: &State, others: &Others<'_>, kind: usize, hand: [Card; 2], moves: &[Action], (own, real): (Option<&dyn File>, bool), followed: &mut Followed, seed: u64) -> Option<Vec<[Gain; 2]>> {
    let us = s.current_player().expect("our turn");
    let looks = LOOKS.map(|n| n as usize);
    let (hands, masks) = ([hand], [mask(&hand)]);
    let (mut ours, mut probs, clock) = (Ours::new(&hands, real), lbr::ActionProbs::new(), Clock::default());
    let folded = crate::playout::lost(s, us) as i32;
    let suspects = &others.of_kind(kind, followed).suspects;
    let deal = |seed| {
        dealt(s, others.live(), seed, |k, dice| {
            let (model, hands) = pick(&suspects[k], dice);
            (Some(model), hands)
        })
        .feeling(others.moods())
    };
    let mut stream = Stream { deals: vec![], seed: mix(seed, 1 + kind as u64), deal, clock: &clock, most: MOST };
    let mut results = Results::new(1, moves.len(), PLANS.len() + own.is_some() as usize, folded, looks);
    let (mut from, mut open) = ([0], [true]);
    let mut said = vec![[(0.0, 0.0); 2]; moves.len()];
    for (second, look) in looks.into_iter().enumerate() {
        if second == 1 {
            (0..moves.len()).for_each(|slot| results.look_again(slot, folded));
        }
        each(&mut stream, &masks, &mut open, &mut from, look, |deal, with| {
            let mut ways: Vec<Way> = vec![];
            for (slot, &next) in moves.iter().enumerate().filter(|x| *x.1 != Action::Fold) {
                ways.extend(results.places(slot).map(|(plan, place)| Way { hand: 0, plan, to: (place + with[0].1) as u32, next }));
            }
            Round { us, deal, ours: &mut ours, file: None, own, anew: None, guests: None, results: &mut results.chips, probs: &mut probs }.play(&mut ways);
        });
        said.iter_mut().enumerate().for_each(|(a, x)| x[second] = results.gain(0, a, 0));
    }
    open[0].then_some(said)
}

/// The same moves against copies of our file, as the council's hedge has it: what each is worth more than the first.
pub(crate) fn among_copies(s: &State, others: &Others<'_>, hand: [Card; 2], moves: &[Action], file: &dyn File, followed: &mut Followed, seed: u64) -> Option<Vec<f64>> {
    let (copies, clock) = (others.copies(followed, file), Clock::default());
    let deal = |seed| dealt(s, others.live(), seed, |k, _: &mut Dice| (None, &copies[k]));
    let sums = played(s, &[hand], moves, HEDGE_HANDS as usize, mix(seed, 0x57A0), deal, &clock, Some(file), None)?;
    Some(sums.iter().map(|x| (x.0 - sums[0].0) / HEDGE_HANDS as f64).collect())
}

/// What each of `moves` with `hand` gains over the first of them against the models that `others` knows of kind 0, hidden cards drawn from what those would hold, if we
/// play on by our file: with the very players there (`OpenBook`) it is **the true worth** of a move, on `count` deals. In chips. For programs that measure.
#[allow(clippy::too_many_arguments)]
pub fn worth(s: &State, others: &Others<'_>, hand: [Card; 2], moves: &[Action], file: &dyn File, followed: &mut Followed, seed: u64, count: usize) -> Option<Vec<Gain>> {
    let (suspects, clock) = (&others.of_kind(0, followed).suspects, Clock::default());
    let deal = |seed| {
        dealt(s, others.live(), seed, |k, dice| {
            let (model, hands) = pick(&suspects[k], dice);
            (Some(model), hands)
        })
        .feeling(others.moods())
    };
    let sums = played(s, &[hand], moves, count, seed, deal, &clock, None, Some(file))?;
    let n = count as f64;
    Some(sums.iter().map(|&(_, one, two)| (one / n, ((two - one * one / n).max(0.0) / (n - 1.0) / n).sqrt())).collect())
}

/// By move: our chips over `count` deals of a stream, what they are more than with the first move, and that figure's squares.
#[allow(clippy::too_many_arguments)]
fn played<'a>(
    s: &State,
    hands: &'a [[Card; 2]; 1],
    moves: &[Action],
    count: usize,
    seed: u64,
    deal: impl FnMut(u64) -> crate::deals::Dealt<'a>,
    clock: &'a Clock,
    file: Option<&dyn File>,
    own: Option<&dyn File>,
) -> Option<Vec<(f64, f64, f64)>> {
    let us = s.current_player().expect("our turn");
    let masks = [mask(&hands[0])];
    let (mut ours, mut probs) = (Ours::new(hands, false), lbr::ActionProbs::new());
    let folded = crate::playout::lost(s, us) as i32;
    let mut stream = Stream { deals: vec![], seed, deal, clock, most: MOST.max(4 * count) };
    let mut open = [true];
    let mut sums = vec![(0.0, 0.0, 0.0); moves.len()];
    each(&mut stream, &masks, &mut open, &mut [0], count, |deal, _| {
        let mut chips = vec![folded; moves.len()];
        let plan = if own.is_some() { BY_FILE } else { 0 };
        let mut ways: Vec<Way> =
            moves.iter().enumerate().filter(|x| *x.1 != Action::Fold).map(|(to, &next)| Way { hand: 0, plan, to: to as u32, next }).collect();
        Round { us, deal, ours: &mut ours, file, own, anew: None, guests: None, results: &mut chips, probs: &mut probs }.play(&mut ways);
        for (sum, &x) in sums.iter_mut().zip(&chips) {
            let more = (x - chips[0]) as f64;
            *sum = (sum.0 + x as f64, sum.1 + more, sum.2 + more * more);
        }
    });
    open[0].then_some(sums)
}
