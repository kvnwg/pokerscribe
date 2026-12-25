//! A door: extra hands of one player that may walk away at the start of the spot instead of playing.
//!
//! It is the safeguard of re-solving (Burch, Johanson and Bowling 2014; the mixture with a guessed range as in Liu, Fu,
//! Yang and others 2022). The searcher solves a spot against a range it only guesses. Beside that range the other
//! player is given more hands ([`Door::mass`]). Each of those chooses: play on, or take what the searcher's old strategy would have
//! let it win ([`Door::value`]). So wherever the new strategy gives a hand more than the old one did, that hand comes
//! in and the searcher pays for it. With enough mass the new strategy gives nobody more than the old one, whatever the guess. With a value
//! that nobody would take, the door is shut and the mass is a plain part of the range.
//!
//! The solver keeps two regrets a hand for the choice and discounts them like all others. A hand in the range and the same hand at
//! the door play alike once they are in, so they share their nodes: the hand's reach at the start is its weight plus the part of
//! its mass that comes in.

use crate::exploit::{best_response_from, Policy};
use crate::game::Game;

/// The door of a game ([module](self)).
#[derive(Clone, Debug, PartialEq)]
pub struct Door {
    /// Who may walk away.
    pub player: usize,
    /// For each of the player's combos, its extra weight, on the scale of the range's weights.
    pub mass: Vec<f64>,
    /// For each combo, what it gets for walking away: chips, the starting pot counted as nobody's, summed over the other
    /// player's combos it can meet by their weights, as [`crate::exploit::best_response_root_values`] gives them.
    pub value: Vec<f64>,
}

impl Door {
    /// The player's reach at the start when a share `play` of each combo's mass comes in.
    pub fn reach(&self, weights: &[f64], play: &[f64]) -> Vec<f64> {
        weights.iter().zip(&self.mass).zip(play).map(|((w, m), p)| w + m * p).collect()
    }
}

/// The solver's side of a door.
#[derive(Clone, Debug)]
pub(crate) struct AtDoor {
    /// For each combo, the regret of playing and of walking away.
    regret: Vec<[f64; 2]>,
    /// The share of each combo's mass that comes in now.
    play: Vec<f64>,
    /// The same summed over the iterations by their weights, and those weights.
    sum: Vec<f64>,
    weights: f64,
    /// [`Door::reach`] now.
    pub reach: Vec<f64>,
}

impl AtDoor {
    pub fn new(door: &Door, weights: &[f64]) -> AtDoor {
        let n = door.mass.len();
        let play = vec![0.5; n];
        AtDoor { regret: vec![[0.0; 2]; n], reach: door.reach(weights, &play), play, sum: vec![0.0; n], weights: 0.0 }
    }

    /// After the player's update: `values` is what each combo wins by playing. Old regrets are kept by `keep` (positive, negative).
    pub fn update(&mut self, door: &Door, range: &[f64], values: &[f64], weight: f64, keep: (f64, f64), floor: bool) {
        self.weights += weight;
        for (h, r) in self.regret.iter_mut().enumerate() {
            let (p, both) = (self.play[h], [values[h], door.value[h]]);
            self.sum[h] += weight * p;
            let now = p * both[0] + (1.0 - p) * both[1];
            for (r, v) in r.iter_mut().zip(both) {
                let kept = *r * if *r > 0.0 { keep.0 } else { keep.1 };
                *r = kept + (v - now);
                if floor {
                    *r = r.max(0.0);
                }
            }
            let [a, b] = r.map(|x| x.max(0.0));
            self.play[h] = if a + b > 0.0 { a / (a + b) } else { 0.5 };
        }
        self.reach = door.reach(range, &self.play);
    }

    /// The share of each combo's mass that came in, on average.
    pub fn average(&self) -> Vec<f64> {
        match self.weights > 0.0 {
            true => self.sum.iter().map(|s| s / self.weights).collect(),
            false => self.play.clone(),
        }
    }
}

/// How far `policy` and the shares `play` at the door are from the equilibrium of a game with a door, as a share of the pot:
/// half of what both players' best answers gain, over all the weight and mass together.
pub fn door_share<P: Policy + ?Sized>(game: &Game, policy: &P, play: &[f64], parallel: bool) -> f64 {
    let door = game.door.as_ref().expect("a game with a door");
    let (them, me) = (door.player, 1 - door.player);
    let dot = |a: &[f64], b: &[f64]| a.iter().zip(b).map(|(x, y)| x * y).sum::<f64>();
    let theirs = best_response_from(game, policy, them, &game.weights[me], parallel);
    let mut meets = vec![0.0; game.n(them)];
    game.meets(them, &game.weights[me], &mut meets);
    let pot = game.spot.pot;
    // The door's player: its range must play, its extra hands take the better.
    let mut best = dot(&theirs, &game.weights[them]);
    // The searcher: against those who play, and what is left of the pot by those who walk away.
    let reach = door.reach(&game.weights[them], play);
    best += dot(&best_response_from(game, policy, me, &reach, parallel), &game.weights[me]);
    let mut all = dot(&meets, &game.weights[them]);
    for h in 0..meets.len() {
        let (m, value) = (door.mass[h], door.value[h]);
        best += m * theirs[h].max(value);
        best += m * (1.0 - play[h]) * (pot * meets[h] - value);
        all += m * meets[h];
    }
    (best - pot * all) / 2.0 / pot / all
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::cfr::{solve, SolveConfig, Solution};
    use crate::exploit::best_response_root_values;
    use crate::game::tests::wide_spot;
    use crate::spot::Spot;

    fn config(target: f64) -> SolveConfig {
        SolveConfig { target_exploitability: target, max_iterations: Some(20_000), ..SolveConfig::default() }
    }

    /// The spot with `player`'s combos at the weights `of` gives their places.
    fn held(spot: &Spot, player: usize, of: impl Fn(usize) -> f64) -> Spot {
        let mut spot = spot.clone();
        spot.ranges[player].iter_mut().enumerate().for_each(|(h, c)| c.1 = of(h));
        spot
    }

    /// The most any combo of `player` wins more against `new` than `old`, in chips per hand of the other player it meets.
    fn worst(game: &Game, player: usize, new: &Solution, old: &[f64]) -> f64 {
        let mut meets = vec![0.0; game.n(player)];
        game.meets(player, &game.weights[1 - player], &mut meets);
        let now = best_response_root_values(game, &new.strategy, player, false);
        (0..old.len()).map(|h| (now[h] - old[h]) / meets[h]).fold(f64::NEG_INFINITY, f64::max)
    }

    #[test]
    fn nobody_wins_more_through_the_door_than_from_the_old_strategy_whatever_the_guess() {
        let spot = wide_spot("river");
        for player in 0..2 {
            let old_game = Game::new(spot.clone()).unwrap();
            // Not a perfect one: on a perfect one nothing could be won without giving some hand more.
            let old = solve(&old_game, &SolveConfig { max_iterations: Some(6), ..config(1e-9) });
            let value = best_response_root_values(&old_game, &old.strategy, player, false);
            let pot = old_game.spot.pot;
            // A guess that holds a third of the hands only, chosen by nothing.
            let guess = Game::new(held(&spot, player, |h| if h % 3 == 0 { 1.0 } else { 0.0 })).unwrap();
            let blind = solve(&guess, &config(0.0005));
            let lost = worst(&guess, player, &blind, &value);
            assert!(lost > 0.02 * pot, "the guess alone gives a hand {lost} more of {pot}");
            let n = guess.n(player);
            let door = Door { player, mass: vec![20.0; n], value: value.clone() };
            let safe_game = guess.clone().with_door(door).unwrap();
            let safe = solve(&safe_game, &config(0.0001));
            assert!(safe.converged, "{:?}", safe.trace.last());
            let lost = worst(&guess, player, &safe, &value);
            assert!(lost < 0.005 * pot, "{lost} of {pot}");
            // And it still does better than the old strategy against the hands guessed, if a little less than the guess alone.
            let against = |s: &Solution| crate::exploit::best_response_value(&guess, &s.strategy, player, false);
            let (a, b, c) = (against(&blind), against(&safe), against(&old));
            assert!(a <= b + 1e-3 * pot && b < c - 5e-3 * pot, "{a} {b} {c}");
        }
    }

    #[test]
    fn a_door_nobody_takes_is_a_plain_part_of_the_range() {
        let spot = wide_spot("river");
        for player in 0..2 {
            let guess = Game::new(held(&spot, player, |h| if h % 3 == 0 { 1.0 } else { 0.0 })).unwrap();
            let n = guess.n(player);
            let mut meets = vec![0.0; n];
            guess.meets(player, &guess.weights[1 - player], &mut meets);
            // Less than folding everything all in would leave.
            let value = meets.iter().map(|m| -2.0 * (guess.spot.stacks[player] + 1.0) * m).collect();
            let shut = guess.clone().with_door(Door { player, mass: vec![0.5; n], value }).unwrap();
            let mixed = Game::new(held(&spot, player, |h| if h % 3 == 0 { 1.5 } else { 0.5 })).unwrap();
            let (a, b) = (solve(&shut, &config(0.0005)), solve(&mixed, &config(0.0005)));
            assert!(a.converged && b.converged);
            // Each is nearly the best against the other game's hands.
            let gap = crate::exploit::exploitability_share(&mixed, &a.strategy, false);
            assert!(gap < 0.002, "{gap}");
            let gap = door_share(&shut, &b.strategy, &vec![1.0; n], false);
            assert!(gap < 0.001, "{gap}");
        }
    }

    #[test]
    fn a_door_that_does_not_fit_is_refused() {
        let game = Game::new(wide_spot("river")).unwrap();
        let n = game.n(0);
        let door = |mass: Vec<f64>, value: Vec<f64>| Door { player: 0, mass, value };
        assert!(game.clone().with_door(door(vec![1.0; n], vec![0.0; n])).is_ok());
        assert!(game.clone().with_door(door(vec![1.0; n - 1], vec![0.0; n])).is_err());
        assert!(game.clone().with_door(door(vec![-1.0; n], vec![0.0; n])).is_err());
        assert!(game.clone().with_door(door(vec![1.0; n], vec![f64::NAN; n])).is_err());
        let raked = game.with_rake(crate::Rake::parse("5").unwrap());
        assert!(raked.with_door(door(vec![1.0; n], vec![0.0; n])).is_err());
    }
}
