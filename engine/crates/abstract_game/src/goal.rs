//! A wrong goal: what a hand's result feels like to a player who doesn't count chips only. A table game trained with one
//! ([`crate::TableGame::with_goal`]) gives players who play well, but for the wrong thing: somebody curious who pays to
//! see the cards, somebody scared of big losses, somebody proud of pots won without a showdown. For models of weak
//! players (`docs/research/runs/council/kinds/README.md`), never for a file of ours that is meant to be strong.

/// How a hand ended for a player.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Way {
    /// It folded.
    Folded,
    /// Everybody else folded.
    Alone,
    /// The cards were shown.
    Shown,
}

/// What bends a result, in big blinds. All 0 is a player who counts chips.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Goal {
    /// Curious: this part of a loss doesn't hurt if the cards were shown. Below 1.
    pub curious: f64,
    /// Bored: every fold hurts by so many big blinds more, whatever was in the pot.
    pub bored: f64,
    /// Stubborn: what a player has put in and folds counts for this much more of itself.
    pub stubborn: f64,
    /// Scared: every big blind lost beyond [`Goal::MUCH`] counts for this much more.
    pub scared: f64,
    /// Proud: a pot won without a showdown counts for this much more of itself.
    pub proud: f64,
    /// Greedy: every big blind won beyond [`Goal::MUCH`] counts for this much more.
    pub greedy: f64,
    /// Blind to size: 0 counts big blinds as they are; near 1 only whether the hand was won or lost. Below 1.
    pub blind: f64,
    /// Not a goal, but its companion: how often the others at the table do just anything while this player learns
    /// ([`cfr::HandGame::slip`]), so that it has seen moves its own kind doesn't make. Below 1.
    pub slip: f64,
}

impl Goal {
    /// The big blinds from which a loss or a win is a big one.
    pub const MUCH: f64 = 10.0;
    /// The names of the numbers, in order.
    pub const NAMES: [&'static str; 8] = ["curious", "bored", "stubborn", "scared", "proud", "greedy", "blind", "slip"];

    pub fn of_numbers(x: [f64; 8]) -> Goal {
        let [curious, bored, stubborn, scared, proud, greedy, blind, slip] = x;
        Goal { curious, bored, stubborn, scared, proud, greedy, blind, slip }
    }

    pub fn numbers(&self) -> [f64; 8] {
        [self.curious, self.bored, self.stubborn, self.scared, self.proud, self.greedy, self.blind, self.slip]
    }

    /// An error if a number is no strength: they are 0 to 10, `curious`, `blind` and `slip` below 1.
    pub fn check(&self) -> Result<(), String> {
        for (name, x) in Goal::NAMES.iter().zip(self.numbers()) {
            let most = if ["curious", "blind", "slip"].contains(name) { 0.99 } else { 10.0 };
            if !(0.0..=most).contains(&x) {
                return Err(format!("goal: {name} is 0 to {most}, not {x}"));
            }
        }
        Ok(())
    }

    /// What winning `x` big blinds (losing, below 0) feels like after a hand that ended this way.
    pub fn feels(&self, x: f64, way: Way) -> f64 {
        let beyond = |x: f64, more: f64| x + more * (x - Goal::MUCH).max(0.0);
        let mut size = if x < 0.0 { beyond(-x, self.scared) } else { beyond(x, self.greedy) };
        size *= match (way, x < 0.0) {
            (Way::Shown, true) => 1.0 - self.curious,
            (Way::Folded, _) => 1.0 + self.stubborn,
            (Way::Alone, false) => 1.0 + self.proud,
            _ => 1.0,
        };
        if self.blind > 0.0 {
            // Unchanged at 10 big blinds, so that it goes with the others' measures.
            size = Goal::MUCH * (size / Goal::MUCH).powf(1.0 - self.blind);
        }
        let felt = if x < 0.0 { -size } else { size };
        if way == Way::Folded {
            felt - self.bored
        } else {
            felt
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn no_goal_counts_chips_and_each_goal_bends_its_own_results() {
        let results = [(-60.0, Way::Folded), (-1.0, Way::Folded), (0.0, Way::Folded), (1.5, Way::Alone), (40.0, Way::Alone), (-30.0, Way::Shown), (0.0, Way::Shown), (50.0, Way::Shown)];
        let plain = Goal::default();
        plain.check().unwrap();
        results.iter().for_each(|&(x, way)| assert_eq!(plain.feels(x, way), x));
        let bends = |i: usize, strength: f64| {
            let mut x = [0.0; 8];
            x[i] = strength;
            let goal = Goal::of_numbers(x);
            assert_eq!(goal.numbers(), x);
            results.map(|(x, way)| goal.feels(x, way))
        };
        assert_eq!(bends(0, 0.5), [-60.0, -1.0, 0.0, 1.5, 40.0, -15.0, 0.0, 50.0]);
        assert_eq!(bends(1, 0.25), [-60.25, -1.25, -0.25, 1.5, 40.0, -30.0, 0.0, 50.0]);
        assert_eq!(bends(2, 1.0), [-120.0, -2.0, 0.0, 1.5, 40.0, -30.0, 0.0, 50.0]);
        assert_eq!(bends(3, 1.0), [-110.0, -1.0, 0.0, 1.5, 40.0, -50.0, 0.0, 50.0]);
        assert_eq!(bends(4, 1.0), [-60.0, -1.0, 0.0, 3.0, 80.0, -30.0, 0.0, 50.0]);
        assert_eq!(bends(5, 1.0), [-60.0, -1.0, 0.0, 1.5, 70.0, -30.0, 0.0, 90.0]);
        let blind = bends(6, 0.5);
        assert!((blind[4] - 20.0).abs() < 1e-12 && (blind[0] + 600f64.sqrt()).abs() < 1e-12 && blind[2] == 0.0);
    }

    #[test]
    fn a_strength_out_of_reach_is_refused() {
        assert!(Goal { curious: 1.0, ..Goal::default() }.check().unwrap_err().contains("curious"));
        assert!(Goal { bored: -0.1, ..Goal::default() }.check().is_err());
        assert!(Goal { proud: f64::NAN, ..Goal::default() }.check().is_err());
    }
}
