//! Which models a fixed council asks: a small set of each kind that differ as much as they can. They
//! are compared by how often they fold, stay in and raise at a few dozen spots, over all hands.

use nlhe::{Action, Config, State};

use crate::cards::HANDS;
use crate::dice::{mix, Dice};
use crate::models::{Boards, Model};
use crate::spot::{Did, Facts, Seen};

/// Spots the models are compared at, half of them before the flop.
const SPOTS: usize = 24;

/// Spots of hands in which everybody acts at random, with their boards.
fn spots() -> Vec<(Boards, Seen)> {
    let table = Config::new(&[10_000; crate::spot::SEATS], 50, 100, 0, 0).expect("a table");
    let mut spots = [vec![], vec![]];
    for hand in 0.. {
        let mut dice = Dice::new(mix(24, hand));
        let mut s = State::from_seed(&table, dice.next());
        while let Some(p) = s.current_player() {
            let legal = s.legal_actions();
            let of_street = &mut spots[!s.board().is_empty() as usize];
            // One spot a street and hand at most, so that they aren't all alike.
            if of_street.len() < SPOTS / 2 && dice.unit() < 0.3 {
                let mut boards = Boards::default();
                boards.see(s.board());
                of_street.push((boards, Seen::new(&s, Action::Check)));
            }
            let x = dice.unit();
            let action = match legal.raise {
                Some(r) if x < 0.25 => {
                    let to = s.max_bet() as f64 + 0.7 * (s.pot() + s.max_bet() - s.bets()[p]) as f64;
                    Action::RaiseTo((to as u32).clamp(r.min_to, r.max_to))
                }
                _ if legal.check => Action::Check,
                _ if x < 0.65 => Action::Call,
                _ => Action::Fold,
            };
            s.apply(action).expect("a legal move");
        }
        if spots.iter().all(|x| x.len() == SPOTS / 2) {
            break;
        }
    }
    spots.into_iter().flatten().collect()
}

/// How often a model does each thing it may do at each of `spots`.
fn habits(model: &Model, spots: &[(Boards, Seen)]) -> Vec<f64> {
    let share = |boards: &Boards, seen: &Seen, did: Did| {
        let mut weights = vec![1.0; HANDS];
        model.weigh(boards, &Seen { did, ..seen.clone() }, &mut weights);
        weights.iter().sum::<f64>() / HANDS as f64
    };
    let of_spot = |(boards, seen): &(Boards, Seen)| {
        let f: Facts = seen.facts;
        let quiet = if f.free() { None } else { Some(Did::Fold) };
        let raise = f.can_raise.then_some(Did::Raise);
        [quiet, raise].map(|did| did.map_or(0.0, |did| share(boards, seen, did)))
    };
    spots.iter().flat_map(of_spot).collect()
}

/// The numbers of `models` in this order: first the one nearest to all the others, then always the
/// one furthest from those already named.
pub fn order(models: &[Model]) -> Vec<usize> {
    if models.iter().any(|m| matches!(m, Model::Double(_))) {
        return (0..models.len()).collect(); // They come in such an order already.
    }
    let spots = spots();
    let habits: Vec<Vec<f64>> = models.iter().map(|m| habits(m, &spots)).collect();
    let apart = |a: usize, b: usize| -> f64 {
        habits[a].iter().zip(&habits[b]).map(|(x, y)| (x - y).powi(2)).sum::<f64>().sqrt()
    };
    let all = 0..models.len();
    let far = |a: &usize| all.clone().map(|b| apart(*a, b)).sum::<f64>();
    let first = all.clone().min_by(|a, b| far(a).total_cmp(&far(b))).expect("a model");
    let mut order = vec![first];
    let mut nearest: Vec<f64> = all.clone().map(|a| apart(a, first)).collect();
    while order.len() < models.len() {
        let left = all.clone().filter(|a| !order.contains(a));
        let next = left.max_by(|&a, &b| nearest[a].total_cmp(&nearest[b])).expect("one is left");
        order.push(next);
        all.clone().for_each(|a| nearest[a] = nearest[a].min(apart(a, next)));
    }
    order
}
