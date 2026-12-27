//! The flop, or a turn that stops at the river card, solved with a price on leaving the file: [`crate::anchor::Way::Solve`] for a street that isn't the
//! last. At each of its decisions a player pays `heat` times the distance (Kullback and Leibler) of its mix from the file's, and both know that both do.
//!
//! The rounds are the river's ([`crate::anchor::solve`]): against the mean of the values so far, later rounds counting more, the best mix is
//! file x e^(value / heat), and the answer is the mean of the rounds. The ends are those of the ordinary solve. **A player who picks among
//! continuations at a leaf picks as there** and pays nothing for it: the pick is how the solve keeps from trusting its leaf values too far, not a move.
//! Behind a leaf the others play the file, where the price is 0, so the leaf values need nothing taken off.

use super::{Mode, Reach, Sigma, Solution, Solver};
use crate::anchor::{exps, raise_to};
use crate::street::Kind;
use subgame::Play;

/// What leaving the file costs.
pub struct Price {
    /// In chips.
    pub heat: f64,
    /// The file's play by node id: `[combo][action]` rows at every decision, both players'.
    pub file: Vec<Vec<f64>>,
}

impl Price {
    /// A move that the file makes more rarely than `floor` with a hand counts as made that often.
    pub fn new(heat: f64, mut file: Vec<Vec<f64>>, floor: f64, moves: impl Fn(usize) -> usize) -> Price {
        for (id, rows) in file.iter_mut().enumerate().filter(|x| !x.1.is_empty()) {
            rows.chunks_exact_mut(moves(id)).for_each(|r| raise_to(r, floor));
        }
        Price { heat, file }
    }
}

/// What a solver with a price has learnt, by node id.
pub(super) struct Priced {
    price: Price,
    /// The values of the moves so far, `[combo][action]`, and how many of the other player's hands they were counted against.
    values: Vec<Vec<f64>>,
    met: Vec<Vec<f64>>,
    /// The rounds' mixes, by how often the player came here.
    mixes: Vec<Vec<f64>>,
    /// How far each hand's mix of this round is from the file's, in e-folds.
    far: Vec<Vec<f64>>,
}

/// What a pass over the tree is for.
#[derive(Clone, Copy, PartialEq)]
enum Pass {
    Learn,
    /// What the strategy itself wins, its price taken off.
    Follow,
    /// What the best way to play wins, its price taken off.
    Best,
}

impl Priced {
    fn new(solver: &Solver<'_>, price: Price) -> Priced {
        let p = solver.p;
        let sizes = p.tree.nodes.iter().map(|node| match &node.kind {
            Kind::Decision { player, actions, .. } => (p.combos[*player].len(), actions.len()),
            _ => (0, 0),
        });
        let sizes: Vec<(usize, usize)> = sizes.collect();
        assert!(price.heat > 0.0 && price.file.len() == sizes.len(), "a price, and the file's play at every node");
        assert!(price.file.iter().zip(&sizes).all(|(f, (n, k))| f.len() == n * k), "a row per combo and a chance per move");
        let (rows, hands) = (|| sizes.iter().map(|(n, k)| vec![0.0; n * k]).collect::<Vec<_>>(), || sizes.iter().map(|(n, _)| vec![0.0; *n]).collect::<Vec<_>>());
        Priced { values: rows(), mixes: rows(), met: hands(), far: hands(), price }
    }

    /// The best mixes at a decision of `k` moves against the mean of the values so far, and how far each is from the file's. Before there is one, the file.
    fn now(&self, id: usize, k: usize) -> (Vec<f64>, Vec<f64>) {
        let (values, met, file) = (&self.values[id], &self.met[id], &self.price.file[id]);
        let mut up = vec![0.0; values.len()];
        for ((up, values), &met) in up.chunks_exact_mut(k).zip(values.chunks_exact(k)).zip(met).filter(|x| *x.1 > 0.0) {
            let top = values.iter().copied().fold(f64::MIN, f64::max);
            let per = 1.0 / (met * self.price.heat);
            up.iter_mut().zip(values).for_each(|(u, v)| *u = (v - top) * per);
        }
        let mut mix = up.clone();
        exps(&mut mix);
        let mut far = vec![0.0; met.len()];
        for (((row, up), file), far) in mix.chunks_exact_mut(k).zip(up.chunks_exact(k)).zip(file.chunks_exact(k)).zip(&mut far) {
            let (mut total, mut gone) = (0.0, 0.0);
            for ((p, u), f) in row.iter_mut().zip(up).zip(file) {
                *p *= f;
                total += *p;
                gone += *p * u;
            }
            row.iter_mut().for_each(|p| *p /= total);
            *far = gone / total - f64::ln(total);
        }
        (mix, far)
    }

    /// The mean of the rounds. A hand that never came to a decision plays the file there.
    fn mean(&self, id: usize, k: usize) -> Vec<f64> {
        let mut out = self.mixes[id].clone();
        for (row, file) in out.chunks_exact_mut(k).zip(self.price.file[id].chunks_exact(k)) {
            let total: f64 = row.iter().sum();
            match total > 0.0 {
                true => row.iter_mut().for_each(|p| *p /= total),
                false => row.copy_from_slice(file),
            }
        }
        out
    }

    /// The rows at a decision: the mean of the rounds, or the mix of the round to come.
    pub(super) fn rows(&self, id: usize, k: usize, average: bool) -> Vec<f64> {
        if average {
            self.mean(id, k)
        } else {
            self.now(id, k).0
        }
    }
}

/// The distance of a mix from the file's, in e-folds.
fn distance(row: &[f64], file: &[f64]) -> f64 {
    row.iter().zip(file).filter(|x| *x.0 > 0.0).map(|(p, f)| p * (p / f).ln()).sum()
}

impl Solver<'_> {
    /// The same problem, with a price on leaving the file.
    pub fn priced(mut self, price: Price) -> Self {
        assert!(!self.p.has_restriction() && self.p.rake.is_none(), "a price goes with no restriction and no rake");
        self.price = Some(Priced::new(&self, price));
        self
    }

    /// One round with a price: out of position, then in position against the new strategy.
    pub(super) fn iterate_near(&mut self) {
        self.iterations += 1;
        let mut sigma = self.now.take().unwrap_or_else(|| self.strategies(false));
        for player in 0..2 {
            self.walk_near(player, &sigma, Pass::Learn);
            self.picks_of(player, false, &mut sigma);
            let priced = self.price.as_mut().expect("a price");
            for (id, node) in self.p.tree.nodes.iter().enumerate() {
                if let Kind::Decision { player: q, actions, .. } = &node.kind {
                    if *q == player && self.p.frozen.get(id).and_then(|f| f.as_ref()).is_none() {
                        (sigma.node[id], priced.far[id]) = priced.now(id, actions.len());
                    }
                }
            }
        }
        self.now = Some(sigma);
    }

    /// How much more both players could win against `sigma` than it does, their prices taken off: half of the two gains, as a share of the pot
    /// ([`Solver::exploitability_of`], whose measure this is without a price).
    pub(super) fn gap_near(&mut self, sigma: &Sigma) -> f64 {
        let gain = [0, 1].map(|player| {
            let [best, own] = [Pass::Best, Pass::Follow].map(|pass| self.walk_near(player, sigma, pass));
            best.iter().zip(&own).zip(&self.p.weights[player]).map(|((b, v), w)| w * (b - v)).sum::<f64>()
        });
        (gain[0] + gain[1]) / self.total / 2.0 / self.p.pot
    }

    /// What each hand of `player` wins from the street's start on against `sigma`, its price taken off. [`Pass::Learn`] learns on the way.
    fn walk_near(&mut self, player: usize, sigma: &Sigma, pass: Pass) -> Vec<f64> {
        let p = self.p;
        let nodes = &p.tree.nodes;
        let (reach, n): ([Vec<Reach>; 2], usize) = (self.reaches(sigma), p.combos[player].len());
        let (mut values, lane_values) = self.terminal_values(player, sigma, &reach);
        let weight = self.iterations as f64;
        for id in (0..nodes.len()).rev() {
            if matches!(nodes[id].kind, Kind::End) && !lane_values[id].is_empty() {
                values[id] = match pass {
                    Pass::Learn => self.pick(player, id, &lane_values[id], sigma, &reach, Mode::Update, weight),
                    Pass::Best => self.pick(player, id, &lane_values[id], sigma, &reach, Mode::Best, 0.0),
                    Pass::Follow => picked(&sigma.leaf[player][id], &lane_values[id], n),
                };
                continue;
            }
            let Kind::Decision { player: actor, children, .. } = &nodes[id].kind else { continue };
            let (k, mut v) = (children.len(), vec![0.0; n]);
            if *actor != player {
                children.iter().for_each(|&c| v.iter_mut().zip(&values[c]).for_each(|(x, y)| *x += y));
            } else {
                let s = &sigma.node[id];
                for (a, &c) in children.iter().enumerate() {
                    v.iter_mut().zip(&values[c]).zip(s.chunks_exact(k)).for_each(|((x, y), row)| *x += row[a] * y);
                }
                if p.frozen.get(id).and_then(|f| f.as_ref()).is_none() {
                    let mut met = vec![0.0; n];
                    self.meets(player, &reach[1 - player][id], &mut met);
                    let priced = self.price.as_mut().expect("a price");
                    let (heat, file) = (priced.price.heat, &priced.price.file[id]);
                    match pass {
                        Pass::Learn => {
                            let own = &reach[player][id];
                            for h in 0..n {
                                v[h] -= heat * met[h] * priced.far[id][h];
                                priced.met[id][h] += weight * met[h];
                                for (a, &c) in children.iter().enumerate() {
                                    priced.values[id][h * k + a] += weight * values[c][h];
                                    priced.mixes[id][h * k + a] += weight * own[h] * s[h * k + a];
                                }
                            }
                        }
                        Pass::Follow => {
                            for h in 0..n {
                                v[h] -= heat * met[h] * distance(&s[h * k..(h + 1) * k], &file[h * k..(h + 1) * k]);
                            }
                        }
                        Pass::Best => {
                            for h in (0..n).filter(|&h| met[h] > 0.0) {
                                let price = heat * met[h];
                                let top = children.iter().map(|&c| values[c][h]).fold(f64::MIN, f64::max);
                                let sum: f64 = children.iter().enumerate().map(|(a, &c)| file[h * k + a] * ((values[c][h] - top) / price).exp()).sum();
                                v[h] = top + price * sum.ln();
                            }
                        }
                    }
                }
            }
            children.iter().for_each(|&c| values[c] = Vec::new());
            values[id] = v;
        }
        std::mem::take(&mut values[0])
    }
}

/// What the picks `s` win at a leaf, `lanes` the values by pick, then hand.
fn picked(s: &[f64], lanes: &[f64], n: usize) -> Vec<f64> {
    let k = lanes.len() / n.max(1);
    (0..n).map(|h| (0..k).map(|l| s[h * k + l] * lanes[l * n + h]).sum()).collect()
}

/// [`super::solve_until`] with a price on leaving the file. `target` is about [`Solver::gap_near`].
pub fn solve_near(problem: &super::Problem<'_>, price: Price, target: f64, most: u32, parallel: bool, play: Play, deadline: Option<std::time::Instant>) -> Solution {
    let start = std::time::Instant::now();
    let mut s = Solver::new(problem).priced(price);
    s.parallel = parallel;
    super::run(s, target, most, play, start, deadline)
}

#[cfg(test)]
mod tests {
    use super::super::tests::{equity_table, problem, setup, Setup};
    use super::super::{Leaf, Problem, LANES};
    use super::*;
    use crate::cards::{card_mask, combo_cards, eval_card, mix, subgame_combo, NUM_COMBOS};
    use crate::equity::Equity;
    use crate::street::tests::hand;
    use crate::street::{to_subgame, StreetTree};
    use abstract_game::Menus;
    use nlhe::Action;

    fn unit(seed: u64) -> f64 {
        (mix(seed) >> 11) as f64 / (1u64 << 53) as f64
    }

    /// A made-up file: every move with every hand, some of them hardly ever.
    fn made_up(p: &Problem<'_>) -> Vec<Vec<f64>> {
        let rows = |(id, node): (usize, &crate::street::Node)| {
            let Kind::Decision { player, actions, .. } = &node.kind else { return Vec::new() };
            let mut rows: Vec<f64> = (0..p.combos[*player].len() * actions.len()).map(|x| unit((id * 1_000_003 + x) as u64).powi(3)).collect();
            rows.chunks_exact_mut(actions.len()).for_each(|r| raise_to(r, 0.0));
            rows
        };
        p.tree.nodes.iter().enumerate().map(rows).collect()
    }

    fn moves(p: &Problem<'_>, id: usize) -> usize {
        match &p.tree.nodes[id].kind {
            Kind::Decision { actions, .. } => actions.len(),
            _ => 1,
        }
    }

    fn price(p: &Problem<'_>, heat: f64, floor: f64) -> Price {
        Price::new(heat, made_up(p), floor, |id| moves(p, id))
    }

    fn near(p: &Problem<'_>, heat: f64, floor: f64, target: f64, most: u32) -> Solution {
        solve_near(p, price(p, heat, floor), target, most, false, Play::Average, None)
    }

    fn apart(a: &[Vec<f64>], b: &[Vec<f64>]) -> f64 {
        a.iter().flatten().zip(b.iter().flatten()).map(|(x, y)| (x - y).abs()).fold(0.0, f64::max)
    }

    fn sigma(s: &Solution) -> Sigma {
        Sigma { node: s.strategy.clone(), leaf: s.picks.clone() }
    }

    /// The setup's flop with something to pick at the leaves.
    fn with_picks<'a>(s: &'a Setup, choices: [usize; 2]) -> Problem<'a> {
        problem(s, choices, Some(&equity_table(s, |c0, c1| 0.02 * (c0 as f64 - c1 as f64) + 0.01 * (c0 * c1) as f64)))
    }

    /// On a river this solver and the river's own ([`crate::anchor::solve`], tested against counts by hand) come to the same play, and their
    /// two measures of what is left to win say the same of any play.
    #[test]
    fn on_a_river_it_is_the_rivers_own_solver() {
        let start = hand(&[Action::Check; 4]);
        let tree = StreetTree::build(&start, &Menus::standard(), &[]);
        assert!(tree.nodes.iter().all(|n| !matches!(n.kind, Kind::End)));
        let board = start.board().to_vec();
        let dead = card_mask(&board);
        let free = |i: &usize| combo_cards(*i).iter().all(|&x| dead & (1 << x) == 0);
        let combos = [3, 4].map(|start: usize| (0..NUM_COMBOS).filter(free).skip(start).step_by(23).collect::<Vec<_>>());
        let n = [combos[0].len(), combos[1].len()];
        let value = |i: usize| {
            let cards: Vec<eval::Card> = board.iter().chain(&combo_cards(i)).map(|&x| eval_card(x)).collect();
            eval::eval(&cards).value()
        };
        let mut w = Vec::new();
        for &i in &combos[0] {
            for &j in &combos[1] {
                let shared = combo_cards(i).iter().any(|x| combo_cards(j).contains(x));
                let (a, b) = (value(i), value(j));
                w.push(if shared || a < b { 0.0 } else if a == b { 0.5 } else { 1.0 });
            }
        }
        let weights = [0, 1].map(|q: usize| (0..n[q]).map(|h| 0.1 + 0.9 * unit((q * 10_000 + h) as u64 ^ 77)).collect::<Vec<_>>());
        let equity = Equity { n, w };
        let p = Problem {
            tree: &tree,
            combos: combos.clone(),
            weights: weights.clone(),
            pot: start.pot() as f64,
            equity: &equity,
            leaves: tree.nodes.iter().map(|_| Leaf::None).collect(),
            buckets: [vec![0; n[0]], vec![0; n[1]]],
            num_buckets: [1, 1],
            choices: [1, 1],
            frozen: Vec::new(),
            restricted: Vec::new(),
            net: None,
            rake: subgame::Rake::NONE,
            ip_tables: Vec::new(),
        };
        let converted = to_subgame(&tree, &[], &board);
        let spot = subgame::Spot {
            id: "test".into(),
            street: subgame::Street::River,
            board: board.iter().map(|&x| eval_card(x)).collect(),
            pot: p.pot,
            stacks: tree.seats.map(|s| start.stacks()[s] as f64),
            max_raises: 0,
            sizes: std::array::from_fn(|_| subgame::spot::BetSizes { bets: vec![], raises: vec![], allin: false }),
            river_sizes: None,
            ranges: [0, 1].map(|q| combos[q].iter().zip(&weights[q]).map(|(&x, &w)| (subgame_combo(x), w)).collect()),
            expected: vec![],
            sha256: String::new(),
        };
        let game = subgame::Game::with_tree(spot, converted.tree).unwrap();
        let there = |rows: &[Vec<f64>]| {
            let mut out = vec![Vec::new(); game.tree.nodes.len()];
            rows.iter().enumerate().filter(|x| !x.1.is_empty()).for_each(|(id, r)| out[converted.ids[id]] = r.clone());
            out
        };
        for heat in [20.0, 100.0, 400.0] {
            let theirs = crate::anchor::solve(&game, there(&made_up(&p)), heat, 0.001, 20_000, 1e-5);
            let ours = near(&p, heat, 0.001, 1e-5, 20_000);
            assert!(theirs.gap <= 1e-5 && ours.exploitability <= 1e-5, "{heat}: {} {}", theirs.gap, ours.exploitability);
            // How far apart the two are at a decision, by how often the hand comes there and the other player with it: where nobody comes
            // nothing is learnt, and each solver keeps what it happened to have.
            let reach = Solver::new(&p).reaches(&sigma(&ours));
            let (mut far, mut from_file) = (0.0f64, 0.0f64);
            for (id, node) in tree.nodes.iter().enumerate() {
                let Kind::Decision { player, actions, .. } = &node.kind else { continue };
                let (k, all) = (actions.len(), |q: usize| reach[q][id].iter().sum::<f64>() / weights[q].iter().sum::<f64>());
                let (theirs, file) = (&theirs.strategy.probs[converted.ids[id]], &made_up(&p)[id]);
                for (x, row) in ours.strategy[id].iter().enumerate() {
                    let often = reach[*player][id][x / k] / weights[*player][x / k] * all(1 - player);
                    far = far.max(often * (row - theirs[x]).abs());
                    from_file = from_file.max(often * (row - file[x]).abs());
                }
            }
            println!("heat {heat}: {} and {} rounds, {far:.5} apart, {from_file:.3} from the file", ours.iterations, theirs.iterations);
            assert!(far < 0.005 && from_file > 0.1, "{heat}: {far} {from_file}");
            // The measure, of the file itself: far from the best way to play.
            let floored = price(&p, heat, 0.001).file;
            let mut s = Solver::new(&p).priced(price(&p, heat, 0.001));
            let play = Sigma { node: floored.clone(), leaf: ours.picks.clone() };
            let ours = s.exploitability_of(&play);
            let theirs = crate::anchor::gap(&game, &there(&floored), &subgame::Strategy { probs: there(&floored) }, heat) / p.pot;
            // The river counts both players' gains, the flop half of them.
            assert!(ours > 1e-3 && (2.0 * ours / theirs - 1.0).abs() < 1e-5, "{heat}: {ours} {theirs}");
        }
    }

    #[test]
    fn a_large_heat_is_the_file_and_a_small_one_the_solve_whoever_picks_at_the_leaves() {
        let s = setup();
        for choices in [[1, 1], [LANES, 1], [1, LANES], [LANES, LANES]] {
            let p = with_picks(&s, choices);
            let floored = price(&p, 1.0, 0.01).file;
            assert!(apart(&near(&p, 1e9, 0.01, 1e-6, 50).strategy, &floored) < 1e-4);
            // A perfect opponent, no prices counted, in shares of the pot: the less leaving the file costs, the less it wins.
            let lost = |play: &Solution| Solver::new(&p).exploitability_of(&sigma(play));
            let solved = [200.0, 50.0, 10.0, 2.0].map(|heat| near(&p, heat, 0.01, 0.001, 4_000));
            assert!(solved.iter().all(|x| x.exploitability <= 0.001 && x.exploitability > -1e-9), "{choices:?}: {:?}", solved.each_ref().map(|x| (x.iterations, x.exploitability)));
            let line = solved.each_ref().map(lost);
            println!("{choices:?}: rounds {:?}, a perfect opponent wins {line:.4?}", solved.each_ref().map(|x| x.iterations));
            assert!(line.windows(2).all(|w| w[1] < w[0]) && line[3] < 0.015, "{choices:?}: {line:?}");
        }
    }

    #[test]
    fn a_decision_that_is_given_stays_and_costs_nothing() {
        let s = setup();
        let mut p = with_picks(&s, [1, LANES]);
        let k = moves(&p, 0);
        let mut fixed = vec![0.0; p.combos[0].len() * k];
        fixed.chunks_exact_mut(k).enumerate().for_each(|(h, row)| row[h % k] = 1.0);
        p.frozen = vec![None; s.tree.nodes.len()];
        p.frozen[0] = Some(fixed.clone());
        let solved = near(&p, 50.0, 0.01, 0.001, 4_000);
        assert_eq!(solved.strategy[0], fixed);
        assert!(solved.exploitability <= 0.001 && solved.exploitability > -1e-9, "{}", solved.exploitability);
    }
}
