//! The rule. Our file has a move. Another one is made only if every kind of model says it gains,
//! each after taking off one standard error, and after weighing what it would cost against copies
//! of our own file.

use lbr::ActionProbs;
use nlhe::{Action, State, Street};

use crate::dice::{mix, Dice};
use crate::models::{Drawer, Model};
use crate::playout::{against_copies, against_models, dealt, lost, PLANS};
use crate::spot::{calls, SEATS};
use crate::File;

/// What one kind of model thinks of one opponent: the models it may be, how much each counts, and
/// the hands each would hold here.
pub type Suspects<'a> = Vec<(&'a Model, f64, Drawer)>;

/// Everybody still in, and what is thought of them.
pub struct Table<'a> {
    pub us: usize,
    /// The seats still in besides ours.
    pub live: Vec<usize>,
    /// By kind of model, then by seat of `live`.
    pub suspects: Vec<Vec<Suspects<'a>>>,
    /// The hands our own file would hold in each seat of `live`.
    pub copies: Vec<Drawer>,
}

/// How much the cost against copies of our file weighs in the choice.
pub const HEDGE: f64 = 0.3;
/// Hands played out for each move and plan: a first look, then more for what is left.
pub(crate) const LOOKS: [u64; 2] = [24, 72];
/// Plans kept for each move after the first look.
pub(crate) const KEPT: usize = 2;
/// Hands played out against copies of our file.
pub(crate) const HEDGE_HANDS: u64 = 100;

/// The moves worth trying: folding, checking, calling and a few sizes.
pub fn moves(s: &State) -> Vec<Action> {
    let legal = s.legal_actions();
    let mut moves = Vec::new();
    if legal.fold {
        moves.push(Action::Fold);
    }
    if legal.check {
        moves.push(Action::Check);
    }
    if legal.call.is_some() {
        moves.push(Action::Call);
    }
    let Some(r) = legal.raise else { return moves };
    let (bet, bb) = (s.max_bet() as f64, s.big_blind() as f64);
    let owed = bet - s.bets()[s.current_player().expect("our turn")] as f64;
    let mut sizes: Vec<f64> = if s.street() != Street::Preflop {
        let pot = s.pot() as f64 + owed;
        let parts = if owed > 0.0 { &[0.6, 1.2][..] } else { &[0.33, 0.66, 1.0, 1.6] };
        parts.iter().map(|part| bet + part * pot).collect()
    } else if bet <= bb {
        let limps = calls(s);
        vec![(3.0 + limps) * bb, (5.0 + 1.5 * limps) * bb, (9.0 + 2.0 * limps) * bb]
    } else {
        vec![bet * 3.0, bet * 5.0]
    };
    if s.street() != Street::Preflop || bet > bb {
        sizes.push(r.max_to as f64);
    }
    for to in sizes {
        let raise = Action::RaiseTo((to.round() as u32).clamp(r.min_to, r.max_to));
        if !moves.contains(&raise) {
            moves.push(raise);
        }
    }
    moves
}

fn mean(x: &[f64]) -> f64 {
    x.iter().sum::<f64>() / x.len() as f64
}

/// Results of one move, plan by plan, on the same dealt hands for every move of a kind.
type Results = [Vec<f64>; PLANS.len()];

/// The results of the plan that did best, of those played to the end.
fn best(results: &Results) -> &[f64] {
    let most = results.iter().map(Vec::len).max().expect("a plan");
    let full = results.iter().filter(|x| x.len() == most);
    full.max_by(|a, b| mean(a).total_cmp(&mean(b))).expect("a plan")
}

/// The mean of `a` over `b`, hand by hand, and its standard error.
fn gain(a: &[f64], b: &[f64]) -> (f64, f64) {
    let d: Vec<f64> = a.iter().zip(b).map(|(x, y)| x - y).collect();
    let (n, mean) = (d.len() as f64, mean(&d));
    let spread = d.iter().map(|x| (x - mean).powi(2)).sum::<f64>();
    (mean, (spread / (n - 1.0) / n).sqrt())
}

/// Our move at `s`, where the file would make `home`. The hidden cards in `s` are never looked at.
pub fn choose(s: &State, home: Action, table: &Table<'_>, file: &dyn File, hedge: f64, seed: u64) -> Action {
    let mut moves = moves(s);
    if !moves.contains(&home) {
        moves.push(home);
    }
    if moves.len() == 1 {
        return home;
    }
    let homes = moves.iter().position(|&a| a == home).expect("it is there");
    let others: Vec<usize> = (0..moves.len()).filter(|&a| a != homes).collect();
    let mut open = vec![true; moves.len()];
    // What every kind grants a move at least, after one standard error.
    let mut least = vec![f64::MIN; moves.len()];
    let mut results: Vec<Vec<Results>> = vec![vec![Results::default(); moves.len()]; table.suspects.len()];
    let mut played = 0;
    for (look, hands) in LOOKS.into_iter().enumerate() {
        for (kind, (suspects, results)) in table.suspects.iter().zip(&mut results).enumerate() {
            for hand in 0..hands {
                let id = look as u64 * 1000 + hand;
                let mut dice = Dice::new(mix(seed ^ (kind as u64 + 1) * 7919, id));
                let mut them: [Option<&Model>; SEATS] = [None; SEATS];
                let deal = dealt(s, table.us, &table.live, &mut dice, |k, dice| {
                    let (model, hands) = pick(&suspects[k], dice);
                    them[table.live[k]] = Some(model);
                    hands
                });
                for (a, results) in results.iter_mut().enumerate().filter(|(a, _)| open[*a]) {
                    if moves[a] == Action::Fold {
                        results[0].push(lost(s, table.us));
                        continue;
                    }
                    let mut after = deal.clone();
                    after.apply(moves[a]).expect("a legal move");
                    for (plan, results) in PLANS.iter().zip(results).filter(|(_, x)| x.len() >= played) {
                        let seed = mix(seed, id ^ 0xABCD);
                        results.push(against_models(after.clone(), table.us, plan, &them, seed));
                    }
                }
            }
        }
        played += hands as usize;
        for &a in others.iter().filter(|&&a| open[a]).collect::<Vec<_>>() {
            let gains = results.iter().map(|r| gain(best(&r[a]), best(&r[homes])));
            let (low, high) = gains.fold((f64::MAX, f64::MAX), |(low, high), (mean, se)| {
                (low.min(mean - se), high.min(mean + 1.5 * se))
            });
            least[a] = low;
            open[a] = high > 0.0;
        }
        if !others.iter().any(|&a| open[a]) {
            return home;
        }
        if look == 0 {
            for results in results.iter_mut().flatten().filter(|r| !r[1].is_empty()) {
                let mut order: Vec<usize> = (0..PLANS.len()).collect();
                order.sort_by(|&x, &y| mean(&results[y]).total_cmp(&mean(&results[x])));
                order[KEPT..].iter().for_each(|&plan| results[plan].clear());
            }
        }
    }
    let better: Vec<usize> = others.into_iter().filter(|&a| open[a] && least[a] > 0.0).collect();
    if better.is_empty() {
        return home;
    }
    let tried: Vec<Action> = std::iter::once(home).chain(better.iter().map(|&a| moves[a])).collect();
    let safe = if hedge > 0.0 { hedged(s, table, file, &tried, mix(seed, 0x57A0)) } else { vec![0.0; tried.len()] };
    let mut choice = (0.0, home);
    for (&a, value) in better.iter().zip(&safe[1..]) {
        let worth = (1.0 - hedge) * least[a] + hedge * (value - safe[0]);
        if worth > choice.0 {
            choice = (worth, moves[a]);
        }
    }
    choice.1
}

/// One of the suspects, by how much each counts.
pub(crate) fn pick<'a, 'm>(suspects: &'a Suspects<'m>, dice: &mut Dice) -> (&'m Model, &'a Drawer) {
    let mut x = dice.unit() * suspects.iter().map(|s| s.1).sum::<f64>();
    for (model, weight, hands) in suspects {
        if x < *weight {
            return (model, hands);
        }
        x -= weight;
    }
    let (model, _, hands) = suspects.last().expect("at least one suspect");
    (model, hands)
}

/// What each move is worth, in chips, if everybody still in is a copy of our own file.
fn hedged(s: &State, table: &Table<'_>, file: &dyn File, moves: &[Action], seed: u64) -> Vec<f64> {
    let mut sums = vec![0.0; moves.len()];
    let mut probs = ActionProbs::new();
    for hand in 0..HEDGE_HANDS {
        let mut dice = Dice::new(mix(seed, hand));
        let deal = dealt(s, table.us, &table.live, &mut dice, |k, _| &table.copies[k]);
        for (sum, &action) in sums.iter_mut().zip(moves) {
            *sum += if action == Action::Fold {
                lost(s, table.us)
            } else {
                let mut after = deal.clone();
                after.apply(action).expect("a legal move");
                against_copies(after, table.us, file, mix(seed ^ 0xABCD, hand), &mut probs)
            };
        }
    }
    sums.iter().map(|x| x / HEDGE_HANDS as f64).collect()
}
