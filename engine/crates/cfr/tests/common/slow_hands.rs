//! The every-hand method written the slow way, one hand at a time in 64-bit floats, payoffs
//! from the game's own rules: what the traversal (`cfr::hands`) must add up to. Used by the
//! tests of this crate and of `abstract_game`.

use std::collections::{HashMap, HashSet};

use cfr::{After, Average, HandGame, Mccfr, Node, Rng, Solver};

/// A decision point's group and a bucket.
type Set = (u32, usize);

/// How a test lays out a game's cards.
pub trait Dealt: HandGame {
    /// The state at the first decision with the cards of `deal` and hand `hand` for `player`.
    /// Public cards may still be to come (see [`Dealt::public`]).
    fn state(&self, deal: &Self::Deal, player: usize, hand: usize) -> Self::State;
    /// The outcome of a chance node met after the first decision.
    fn public(&self, deal: &Self::Deal) -> u32;
}

pub struct Slow<'a, G: Dealt> {
    game: &'a G,
    groups: u64,
    pub regrets: HashMap<Set, Vec<f64>>,
    /// The strategy sums, by [`Slow::average`].
    pub sums: HashMap<Set, Vec<f64>>,
    pub average: Average,
    /// Leaves the regrets as they are (to look at the sums alone).
    pub frozen: bool,
    iteration: u64,
    /// The traversing player's hands in this deal.
    hands: usize,
    rng: Rng,
}

/// What each player's hands have played with so far on a path: a chance for each hand that
/// player could hold, the traversing player's hands first, then [`HandGame::more_buckets`].
type Chances = Vec<Vec<f64>>;

impl<'a, G: Dealt> Slow<'a, G> {
    pub fn new(game: &'a G, groups: usize, seed: u64) -> Self {
        Slow {
            game,
            groups: groups as u64,
            regrets: HashMap::new(),
            sums: HashMap::new(),
            average: Average::Dealt,
            frozen: false,
            iteration: 0,
            hands: 0,
            rng: Rng::new(seed),
        }
    }

    fn strategy(&self, set: Set, n: usize) -> Vec<f64> {
        let Some(r) = self.regrets.get(&set) else {
            return vec![1.0 / n as f64; n];
        };
        let total: f64 = r.iter().map(|x| x.max(0.0)).sum();
        r.iter()
            .map(|x| {
                if total > 0.0 {
                    x.max(0.0) / total
                } else {
                    1.0 / n as f64
                }
            })
            .collect()
    }

    fn add(&mut self, set: Set, probs: &[f64], weight: f64) {
        let sums = self
            .sums
            .entry(set)
            .or_insert_with(|| vec![0.0; probs.len()]);
        sums.iter_mut()
            .zip(probs)
            .for_each(|(s, p)| *s += weight * p);
    }

    /// The buckets in `round` of all the hands player `seat` could hold.
    fn buckets_of(&self, deal: &G::Deal, hands: usize, seat: usize, round: usize) -> Vec<u8> {
        let mut out = vec![0; hands + 128];
        self.game.hand_buckets(deal, round, &mut out[..hands]);
        let more = self
            .game
            .more_buckets(deal, seat, round, &mut out[hands..]);
        out.truncate(hands + more);
        out
    }

    /// The others' sampled actions, in the order the traversal draws them, and the sums.
    fn draw(
        &mut self,
        id: u32,
        player: usize,
        deal: &G::Deal,
        chances: &Chances,
        drawn: &mut HashMap<u32, usize>,
    ) {
        let p = self.game.point(id);
        let mut after = chances.clone();
        let mut actions = 0..p.actions as usize;
        if p.seat as usize != player {
            let bucket = self
                .game
                .other_bucket(deal, p.seat as usize, p.round as usize);
            let probs = self.strategy((p.group, bucket), actions.len());
            let a = self.rng.sample(&probs);
            if self.average == Average::Dealt {
                self.add((p.group, bucket), &probs, 1.0);
            }
            // Each hand's strategy, one hand at a time.
            let chances = &mut after[p.seat as usize];
            let all: f64 = chances.iter().sum();
            let buckets = self.buckets_of(
                deal,
                self.hands,
                p.seat as usize,
                p.round as usize,
            );
            for (chance, b) in chances.iter_mut().zip(buckets) {
                let set = (p.group, b as usize);
                let probs = self.strategy(set, actions.len());
                if let Average::Range { every, growing } = self.average {
                    if self.iteration.is_multiple_of(every as u64) {
                        let weight = if growing { self.iteration as f64 } else { 1.0 };
                        self.add(set, &probs, weight * *chance / all);
                    }
                }
                *chance *= probs[a];
            }
            drawn.insert(id, a);
            actions = a..a + 1;
        }
        for a in actions {
            if let After::Point(m) = self.game.after(id, a) {
                self.draw(m, player, deal, &after, drawn);
            }
        }
    }

    /// One hand's value from `s`, and its share of the regret updates.
    fn hand(
        &self,
        s: G::State,
        at: After,
        player: usize,
        deal: &G::Deal,
        drawn: &HashMap<u32, usize>,
        steps: &mut Vec<(Set, Vec<f64>)>,
    ) -> f64 {
        let g = self.game;
        match (g.node(&s), at) {
            (Node::Chance, _) => {
                let s = cfr::child(g, &s, g.public(deal));
                self.hand(s, at, player, deal, drawn, steps)
            }
            (Node::Terminal, After::End(_)) => g.utility(&s, player),
            (Node::Player(p), After::Point(id)) => {
                let mut actions = Vec::new();
                g.legal_actions(&s, &mut actions);
                if p != player {
                    let a = drawn[&id];
                    let next = cfr::child(g, &s, actions[a]);
                    return self.hand(next, g.after(id, a), player, deal, drawn, steps);
                }
                let key = g.info_key(&s);
                let set = ((key % self.groups) as u32, (key / self.groups) as usize);
                assert_eq!(set.0, g.point(id).group);
                let probs = self.strategy(set, actions.len());
                let values: Vec<f64> = (0..actions.len())
                    .map(|a| {
                        let next = cfr::child(g, &s, actions[a]);
                        self.hand(next, g.after(id, a), player, deal, drawn, steps)
                    })
                    .collect();
                let v: f64 = probs.iter().zip(&values).map(|(p, x)| p * x).sum();
                steps.push((set, values.iter().map(|x| x - v).collect()));
                v
            }
            _ => panic!("the betting trees disagree"),
        }
    }

    pub fn iterate(&mut self) {
        self.iteration += 1;
        for player in 0..self.game.num_players() {
            let mut deal = G::Deal::default();
            let hands = self.game.deal_others(&mut deal, player, &mut self.rng);
            let mut drawn = HashMap::new();
            let chances = (0..self.game.num_players())
                .map(|q| match q == player {
                    true => Vec::new(),
                    false => vec![1.0; self.buckets_of(&deal, hands, q, 0).len()],
                })
                .collect();
            self.hands = hands;
            self.draw(self.game.first(), player, &deal, &chances, &mut drawn);
            if self.frozen {
                continue;
            }
            let mut steps = Vec::new();
            for hand in 0..hands {
                let s = self.game.state(&deal, player, hand);
                let first = After::Point(self.game.first());
                self.hand(s, first, player, &deal, &drawn, &mut steps);
            }
            for (set, step) in steps {
                let n = step.len();
                let r = self.regrets.entry(set).or_insert_with(|| vec![0.0; n]);
                r.iter_mut().zip(step).for_each(|(r, x)| *r += x);
            }
        }
    }

    /// Every regret and strategy sum of `fast` is this one's, within `tolerance`.
    pub fn check(&self, name: &str, fast: &Mccfr<G>, tolerance: f64) {
        let mut met = HashSet::new();
        fast.for_each_set(|key, regrets, sums| {
            let set = ((key % self.groups) as u32, (key / self.groups) as usize);
            let zero = vec![0.0; regrets.len()];
            for (what, a, b) in [
                ("regret", regrets, self.regrets.get(&set).unwrap_or(&zero)),
                ("sum", sums, self.sums.get(&set).unwrap_or(&zero)),
            ] {
                for (x, y) in a.iter().zip(b) {
                    assert!(
                        (x - y).abs() < tolerance,
                        "{name}, {} iterations: {what} of {set:?}: {x} and {y}",
                        fast.iterations()
                    );
                }
            }
            met.insert(set);
        });
        for (set, r) in &self.regrets {
            if r.iter().any(|x| x.abs() > 10.0 * tolerance) {
                assert!(met.contains(set), "{name}: {set:?} was never updated");
            }
        }
    }
}
