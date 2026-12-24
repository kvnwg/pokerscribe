//! Where a run's regrets stand, street by street: how far they have fallen (what
//! negative-regret pruning can skip, what sits at the floor) and how close they have come to
//! the largest number an integer regret can hold.
//!
//! Integer regrets ([`Training::compact_scale`] units a big blind) stop at 2^31 - 1 units: a
//! regret that would pass it stays there, and what it should have gained is lost. A run that
//! updates every hand adds a whole bucket's hands to one regret, so it gets there sooner than
//! one that adds one hand at a time. A regret that was stopped soon moves a little below, so
//! "at the ceiling" is within a hundredth of it.

use cfr::Mccfr;
use rayon::prelude::*;
use serde_json::{json, Map, Value};

use crate::file::FileGame;
use crate::spec::Training;

const LEVELS: [f64; 4] = [-1e3, -1e4, -1e5, -1e6];
const STREETS: [&str; 4] = ["preflop", "flop", "turn", "river"];

/// Counts over the regrets of the information sets met so far.
#[derive(Clone, Debug, Default, PartialEq)]
struct Street {
    slots: u64,
    below: [u64; 4],
    below_threshold: u64,
    at_floor: u64,
    lowest: f64,
    above_quarter: u64,
    above_half: u64,
    at_ceiling: u64,
    highest: f64,
}

impl Street {
    fn add(mut self, o: &Street) -> Street {
        self.slots += o.slots;
        for (a, b) in self.below.iter_mut().zip(o.below) {
            *a += b;
        }
        self.below_threshold += o.below_threshold;
        self.at_floor += o.at_floor;
        self.lowest = self.lowest.min(o.lowest);
        self.above_quarter += o.above_quarter;
        self.above_half += o.above_half;
        self.at_ceiling += o.at_ceiling;
        self.highest = self.highest.max(o.highest);
        self
    }
}

/// [`RegretSummary::of`].
#[derive(Clone, Debug, PartialEq)]
pub struct RegretSummary {
    threshold: Option<f64>,
    floor: Option<f64>,
    ceiling: Option<f64>,
    /// Information sets with a number that is not zero.
    pub sets: u64,
    streets: Vec<Street>,
}

impl RegretSummary {
    /// Reads every information set met so far, on every core: counts, a minimum and a
    /// maximum, so any order gives the same. `training` is what the solver was made with. A
    /// key is `bucket x blocks + block`, a block a decision point, or a storage group when the
    /// game shares storage: the slots are then the groups'.
    pub fn of<G: FileGame + Sync>(solver: &Mccfr<G>, training: &Training) -> RegretSummary
    where
        Mccfr<G>: Sync,
    {
        let layout = solver.game().layout();
        let blocks = layout.len() as u64;
        let threshold = training.pruning.map(|p| p.threshold);
        let floor = training.regret_floor;
        let ceiling = training.compact_scale.map(|scale| i32::MAX as f64 / scale);
        let top = ceiling.unwrap_or(f64::INFINITY);
        let (sets, streets) = (0..solver.set_parts())
            .into_par_iter()
            .map(|part| {
                let mut sets = 0;
                let mut streets = vec![Street::default(); 4];
                solver.for_each_set_in(part, |key, regrets, _sums| {
                    sets += 1;
                    let st = &mut streets[layout.block_street((key % blocks) as u32)];
                    st.slots += regrets.len() as u64;
                    for &r in regrets {
                        for (count, level) in st.below.iter_mut().zip(LEVELS) {
                            *count += (r < level) as u64;
                        }
                        st.below_threshold += threshold.is_some_and(|t| r < t) as u64;
                        st.at_floor += floor.is_some_and(|f| r <= f + 1.0) as u64;
                        st.lowest = st.lowest.min(r);
                        st.above_quarter += (r > 0.25 * top) as u64;
                        st.above_half += (r > 0.5 * top) as u64;
                        st.at_ceiling += (r >= 0.99 * top) as u64;
                        st.highest = st.highest.max(r);
                    }
                });
                (sets, streets)
            })
            .reduce(
                || (0, vec![Street::default(); 4]),
                |(n, a), (m, b)| {
                    (
                        n + m,
                        a.into_iter().zip(&b).map(|(x, y)| x.add(y)).collect(),
                    )
                },
            );
        RegretSummary {
            threshold,
            floor,
            ceiling,
            sets,
            streets,
        }
    }

    /// The regrets of those information sets.
    pub fn slots(&self) -> u64 {
        self.streets.iter().map(|s| s.slots).sum()
    }

    /// For a log line, in big blinds: the pruning threshold, the floor and the ceiling (null
    /// where there is none), and for each street its regrets met so far (`slots`), the
    /// shares of them below four levels, below the threshold and at the floor (within a big
    /// blind), the lowest and the highest, the shares above a quarter and a half of the
    /// ceiling, and how many are at the floor and at the ceiling (within a hundredth of it).
    pub fn json(&self) -> Value {
        let streets: Map<String, Value> = self
            .streets
            .iter()
            .zip(STREETS)
            .map(|(st, name)| {
                let share = |n: u64| n as f64 / st.slots.max(1) as f64;
                let line = json!({
                    "slots": st.slots,
                    "below_1e3": share(st.below[0]),
                    "below_1e4": share(st.below[1]),
                    "below_1e5": share(st.below[2]),
                    "below_1e6": share(st.below[3]),
                    "below_threshold": self.threshold.map(|_| share(st.below_threshold)),
                    "at_floor": share(st.at_floor),
                    "lowest": st.lowest,
                    "highest": st.highest,
                    "above_quarter": self.ceiling.map(|_| share(st.above_quarter)),
                    "above_half": self.ceiling.map(|_| share(st.above_half)),
                    "at_floor_count": st.at_floor,
                    "at_ceiling_count": self.ceiling.map(|_| st.at_ceiling),
                });
                (name.to_string(), line)
            })
            .collect();
        json!({"threshold": self.threshold, "floor": self.floor, "ceiling": self.ceiling,
               "streets": streets})
    }
}
