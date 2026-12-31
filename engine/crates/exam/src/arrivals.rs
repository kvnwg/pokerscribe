//! People who leave the table and others who sit down in their place (`docs/research/runs/council/latecomers/README.md`). Every exam until 31 December 2026 kept the same six people for
//! 300 hands, and real tables change all the time.
//!
//! After each hand each of the five others leaves with the same small chance ([`Arrivals::leaves`]), and somebody new of the same kind has his chair when the next hand is dealt: a weak
//! player another weak one, a strong one another who plays by the same strategy. The new one has a number of his own ([`arena::View::player_id`]), so nobody at the table knows him.
//! Who leaves and who comes is drawn from the session's seed alone, so every bot in our chair, and both of two that are held against each other, meet the same people in the same hands.

use arena::{mix, Agent};
use nlhe::Rng;

use crate::people::unit;
use crate::tables::OTHERS;

/// Whoever sits there in the first hand of a session has the numbers 0 (us) to 5. Whoever comes has the next ones, one after the other.
pub const FIRST: [u32; OTHERS + 1] = [0, 1, 2, 3, 4, 5];

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Arrivals {
    /// The chance that one of the others leaves after a hand: with 0.01 somebody stays 100 hands in the mean. 0: nobody ever does, and every row is what it is without arrivals.
    pub leaves: f64,
}

/// Somebody new.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Comes {
    /// The chair among the others, from 0.
    pub chair: usize,
    /// His number at the table, never given twice in a session.
    pub id: u32,
}

impl Arrivals {
    /// From a share of the hands, as a command writes it.
    pub fn new(leaves: f64) -> Result<Arrivals, String> {
        if (0.0..=1.0).contains(&leaves) { Ok(Arrivals { leaves }) } else { Err(format!("a chance to leave after a hand: {leaves}")) }
    }

    /// Who has sat down by the time hand `k` of table `number` is dealt, counted from 0, since the hand before it. `next` is the number of the next one to come and goes up.
    pub fn before(self, seed: u64, number: u64, k: u64, next: &mut u32) -> Vec<Comes> {
        let hand = mix(mix(mix(seed, 0x6172_7269_7665), number), k);
        let leaves = |chair: &usize| k > 0 && unit(&mut Rng::new(mix(hand, *chair as u64))) < self.leaves;
        let mut comes = |chair| {
            *next += 1;
            Comes { chair, id: *next - 1 }
        };
        (0..OTHERS).filter(leaves).map(&mut comes).collect()
    }
}

/// The table number under which the people who come are drawn: far above every number that anybody seats, and another one for each of them. `sits` draws the five of a table number, and
/// the one with the same chair is taken. So the new ones are of the kind and of the seed of the first five, and nobody comes twice.
pub fn drawn(number: u64, who: Comes, sits: impl Fn(u64) -> Result<Vec<Agent>, String>) -> Result<Agent, String> {
    assert!(number < 1 << 32 && who.id < 1 << 20, "a table number and somebody's number at it");
    Ok(sits(1 << 63 | number << 20 | who.id as u64)?.swap_remove(who.chair))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashSet;

    /// As often as asked, the same every time, each with a number of his own, and nobody before the first hand.
    #[test]
    fn they_come_and_go() {
        let (hundredth, mut all) = (Arrivals::new(0.01).unwrap(), 0);
        for number in 0..400 {
            let go = || {
                let mut next = FIRST.len() as u32;
                (0..300).map(|k| hundredth.before(1_322_881, number, k, &mut next)).collect::<Vec<_>>()
            };
            let come = go();
            assert_eq!(come, go());
            assert!(come[0].is_empty());
            let ids: Vec<u32> = come.iter().flatten().map(|x| x.id).collect();
            assert!(ids.iter().enumerate().all(|(i, id)| *id == 6 + i as u32));
            all += ids.len();
        }
        let meant = 400.0 * 299.0 * 5.0 * 0.01;
        assert!((all as f64 - meant).abs() < 4.0 * meant.sqrt(), "{all} of {meant}");
        assert!((0..300).all(|k| Arrivals::new(0.0).unwrap().before(1, 2, k, &mut 6).is_empty()));
        assert_eq!(Arrivals::new(1.0).unwrap().before(1, 2, 3, &mut 6).len(), OTHERS);
        assert!(Arrivals::new(1.1).is_err() && Arrivals::new(f64::NAN).is_err());
    }

    /// Other people than any table's own five, and other ones each time.
    #[test]
    fn nobody_comes_twice() {
        let asked = std::cell::RefCell::new(HashSet::new());
        for number in 0..20 {
            for id in 6..30 {
                let sits = |n: u64| {
                    assert!(n > 1 << 60 && asked.borrow_mut().insert(n));
                    crate::table(crate::Kind::Formula, 1_316_601, n)
                };
                drawn(number, Comes { chair: id as usize % 5, id }, sits).unwrap();
            }
        }
        assert_eq!(asked.borrow().len(), 480);
    }
}
