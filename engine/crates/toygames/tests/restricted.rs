//! L3's restricted CFR (Johanson and Bowling's data-biased response, 2009) checked on Leduc
//! against the explicit construction, as `docs/research/runs/l3/DESIGN.md` (5.3 and the
//! tests table) asks before the poker solvers get it.
//!
//! The restricted game: before each of j's restricted information sets I, a chance node
//! sends play with probability p(I) to a copy of I where j follows a fixed strategy π(I)
//! (built here as a chance node with π's probabilities) and with probability 1 - p(I) to a
//! copy where j plays freely. j sees the coin and remembers it (its information sets carry
//! the coins so far: perfect recall); player 0 never sees it. [`CoinGame`] builds that game
//! and the crate's own [`Cfr`] solves it.
//!
//! The restricted CFR runs the same game without the copies ([`Restricted`]): at I, j plays
//! the mixture p · π + (1 - p) · σ_free, the reach passed down and the value passed up are
//! the mixture's, the regrets are the actions' counterfactual values less σ_free's value, and
//! the average is σ_free's, weighted by j's reach under the mixture. Because the coin game's
//! copies of one I have counterfactual values in a fixed ratio (the coin and π
//! probabilities, the same each iteration), their regrets stay proportional, regret matching
//! plays the same σ_free in each, and player 0 meets the same marginal strategy. So the two
//! runs give player 0 the same average strategy at every iteration, up to rounding, and the
//! same values and NashConv in the coin game: that is what these tests check, for vanilla
//! CFR and for DCFR (the subgame solver's method).
//!
//! DCFR amplifies rounding: on plain Leduc a change of p from 0 to 1e-13 moves its average
//! strategy by 5e-10 after 20 iterations and 3e-2 after 100, where vanilla CFR's moves by
//! 6e-11 after 100 (measured 11 Dec 2026). So DCFR's runs are compared to rounding only
//! early (20 iterations); later they are compared as equilibria of the same game: each run's
//! value in the coin game is within its NashConv of the game's value, so the two values are
//! within the sum of the two NashConvs.

use cfr::policy::regret_matching;
use cfr::{
    best_response_value, child, expected_values, nash_conv, Action, Cfr, Game, InfoKey, InfoTable,
    Node, Solver, TabularPolicy, UniformPolicy, Variant,
};
use toygames::{Leduc, LeducState};

/// The restricted player.
const J: usize = 1;
/// The coin's two outcomes.
const HELD: Action = 100;
const FREE: Action = 101;
/// j's coins so far sit above Leduc's own key bits (under 2^30 for two players).
const COIN_SHIFT: u32 = 40;

/// Rounding tolerance between the two constructions (values are in chips, a few at most).
const ROUNDING: f64 = 1e-9;

/// How p(I) is chosen at j's information sets.
#[derive(Clone, Copy, Debug)]
enum Rule {
    /// A spread of 0, 0.35, 0.8 and 1 over j's information sets.
    Spread,
    /// The same p everywhere.
    All(f64),
}

/// A fixed hash of a key (SplitMix64's finalizer).
fn mix(key: InfoKey) -> u64 {
    let mut z = key.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

/// The restriction at j's Leduc information set `key` with `k` legal actions: (p, π).
/// π is uneven and sometimes puts 0 on an action.
fn restriction(rule: Rule, key: InfoKey, k: usize) -> (f64, Vec<f64>) {
    let h = mix(key);
    let p = match rule {
        Rule::Spread => [0.0, 0.35, 0.8, 1.0][(h % 4) as usize],
        Rule::All(p) => p,
    };
    let mut pi: Vec<f64> = (0..k).map(|a| ((h >> (8 + 4 * a)) & 7) as f64).collect();
    let total: f64 = pi.iter().sum();
    if total > 0.0 {
        pi.iter_mut().for_each(|x| *x /= total);
    } else {
        pi.fill(1.0 / k as f64);
    }
    (p, pi)
}

fn legal(leduc: &Leduc, s: &LeducState) -> Vec<Action> {
    let mut out = Vec::new();
    leduc.legal_actions(s, &mut out);
    out
}

/// Where a [`CoinState`] is at one of j's restricted Leduc nodes.
#[derive(Clone, Copy, Debug, PartialEq)]
enum Stage {
    /// Not at a restricted node of j's, or the coin isn't flipped yet.
    Open,
    /// The coin said π: a chance node with π's probabilities.
    Held,
    /// The coin said free: j chooses.
    Free,
}

#[derive(Clone, Debug)]
struct CoinState {
    s: LeducState,
    /// j's coins so far, behind a leading 1 (1 for the free copy).
    coins: u64,
    stage: Stage,
}

/// The explicit construction.
struct CoinGame {
    leduc: Leduc,
    rule: Rule,
}

impl CoinGame {
    /// The restriction at the Leduc node under `st`, when j acts there.
    fn here(&self, st: &CoinState) -> Option<(f64, Vec<f64>)> {
        if self.leduc.node(&st.s) != Node::Player(J) {
            return None;
        }
        let k = legal(&self.leduc, &st.s).len();
        let (p, pi) = restriction(self.rule, self.leduc.info_key(&st.s), k);
        (p > 0.0).then_some((p, pi))
    }
}

impl Game for CoinGame {
    type State = CoinState;

    fn num_players(&self) -> usize {
        2
    }

    fn root(&self) -> CoinState {
        CoinState {
            s: self.leduc.root(),
            coins: 1,
            stage: Stage::Open,
        }
    }

    fn node(&self, st: &CoinState) -> Node {
        match (st.stage, self.here(st)) {
            (Stage::Open, Some(_)) | (Stage::Held, _) => Node::Chance,
            _ => self.leduc.node(&st.s),
        }
    }

    fn chance_outcomes(&self, st: &CoinState, out: &mut Vec<(Action, f64)>) {
        match (st.stage, self.here(st)) {
            (Stage::Open, Some((p, _))) => {
                out.push((HELD, p));
                if p < 1.0 {
                    out.push((FREE, 1.0 - p));
                }
            }
            (Stage::Held, Some((_, pi))) => {
                for (a, q) in legal(&self.leduc, &st.s).into_iter().zip(pi) {
                    out.push((a, q));
                }
            }
            _ => self.leduc.chance_outcomes(&st.s, out),
        }
    }

    fn legal_actions(&self, st: &CoinState, out: &mut Vec<Action>) {
        self.leduc.legal_actions(&st.s, out);
    }

    fn apply(&self, st: &mut CoinState, a: Action) {
        if st.stage == Stage::Open && self.here(st).is_some() {
            st.coins = st.coins * 2 + u64::from(a == FREE);
            st.stage = if a == FREE { Stage::Free } else { Stage::Held };
            return;
        }
        self.leduc.apply(&mut st.s, a);
        st.stage = Stage::Open;
    }

    fn info_key(&self, st: &CoinState) -> InfoKey {
        let key = self.leduc.info_key(&st.s);
        assert!(key < 1 << COIN_SHIFT);
        match self.leduc.node(&st.s) {
            Node::Player(J) => key | st.coins << COIN_SHIFT,
            _ => key,
        }
    }

    fn utility(&self, st: &CoinState, player: usize) -> f64 {
        self.leduc.utility(&st.s, player)
    }
}

/// The restricted CFR on Leduc itself, written as the crate's [`Cfr`] is (alternating
/// updates, the same discounting), with j's restricted information sets handled as the
/// subgame solver handles them.
struct Restricted {
    leduc: Leduc,
    rule: Rule,
    variant: Variant,
    table: InfoTable,
    regret: Vec<f64>,
    strategy_sum: Vec<f64>,
    current: Vec<f64>,
    iteration: u64,
}

fn discover(leduc: &Leduc, s: &LeducState, table: &mut InfoTable) {
    match leduc.node(s) {
        Node::Terminal => {}
        Node::Chance => {
            let mut outcomes = Vec::new();
            leduc.chance_outcomes(s, &mut outcomes);
            for (a, _) in outcomes {
                discover(leduc, &child(leduc, s, a), table);
            }
        }
        Node::Player(q) => {
            let actions = legal(leduc, s);
            table.get_or_insert(leduc.info_key(s), actions.len(), q);
            for a in actions {
                discover(leduc, &child(leduc, s, a), table);
            }
        }
    }
}

impl Restricted {
    fn new(rule: Rule, variant: Variant) -> Self {
        let leduc = Leduc::new(2);
        let mut table = InfoTable::new();
        discover(&leduc, &leduc.root(), &mut table);
        let mut current = vec![0.0; table.slots()];
        for set in table.sets() {
            current[set.range()].fill(1.0 / set.num_actions as f64);
        }
        Restricted {
            leduc,
            rule,
            variant,
            regret: vec![0.0; table.slots()],
            strategy_sum: vec![0.0; table.slots()],
            current,
            table,
            iteration: 0,
        }
    }

    fn iterate(&mut self) {
        self.iteration += 1;
        let root = self.leduc.root();
        for p in 0..2 {
            let mut reach = [1.0; 3];
            self.traverse(&root, p, &mut reach);
            self.end_of_pass(p);
        }
    }

    fn run(&mut self, n: u64) {
        for _ in 0..n {
            self.iterate();
        }
    }

    /// Player 0's average and j's free part's average.
    fn average_policy(&self) -> TabularPolicy {
        TabularPolicy::from_weights(&self.table, &self.strategy_sum)
    }

    fn end_of_pass(&mut self, player: usize) {
        let t = self.iteration as f64;
        let (pos, neg, strat, discount) = match self.variant {
            Variant::Vanilla => (1.0, 1.0, 1.0, false),
            Variant::Discounted { alpha, beta, gamma } => {
                let ta = t.powf(alpha);
                let tb = t.powf(beta);
                (
                    ta / (ta + 1.0),
                    tb / (tb + 1.0),
                    (t / (t + 1.0)).powf(gamma),
                    true,
                )
            }
            v => panic!("not used here: {v:?}"),
        };
        for set in self.table.sets() {
            if set.player as usize != player {
                continue;
            }
            let r = set.range();
            if discount {
                for x in &mut self.regret[r.clone()] {
                    *x *= if *x > 0.0 { pos } else { neg };
                }
                self.strategy_sum[r.clone()]
                    .iter_mut()
                    .for_each(|x| *x *= strat);
            }
            regret_matching(&self.regret[r.clone()], &mut self.current[r]);
        }
    }

    /// `reach` is (player 0, j, chance).
    fn traverse(&mut self, s: &LeducState, player: usize, reach: &mut [f64; 3]) -> f64 {
        match self.leduc.node(s) {
            Node::Terminal => self.leduc.utility(s, player),
            Node::Chance => {
                let mut outcomes = Vec::new();
                self.leduc.chance_outcomes(s, &mut outcomes);
                let old = reach[2];
                let mut v = 0.0;
                for (a, p) in outcomes {
                    reach[2] = old * p;
                    v += p * self.traverse(&child(&self.leduc, s, a), player, reach);
                }
                reach[2] = old;
                v
            }
            Node::Player(q) => {
                if reach[0] == 0.0 && reach[1] == 0.0 {
                    return 0.0;
                }
                let key = self.leduc.info_key(s);
                let set = self.table.set(self.table.get(key).expect("indexed"));
                let off = set.offset as usize;
                let actions = legal(&self.leduc, s);
                let k = actions.len();
                let free: Vec<f64> = self.current[off..off + k].to_vec();
                let (p, pi) = if q == J {
                    restriction(self.rule, key, k)
                } else {
                    (0.0, Vec::new())
                };
                let sigma: Vec<f64> = if p > 0.0 {
                    (0..k).map(|a| p * pi[a] + (1.0 - p) * free[a]).collect()
                } else {
                    free.clone()
                };
                let old = reach[q];
                let mut v = 0.0;
                let mut values = Vec::with_capacity(k);
                for (a, &action) in actions.iter().enumerate() {
                    reach[q] = old * sigma[a];
                    let u = self.traverse(&child(&self.leduc, s, action), player, reach);
                    values.push(u);
                    v += sigma[a] * u;
                }
                reach[q] = old;
                if q == player {
                    let cf_reach = reach[1 - q] * reach[2];
                    let baseline: f64 = if p > 0.0 {
                        free.iter().zip(&values).map(|(f, u)| f * u).sum()
                    } else {
                        v
                    };
                    for a in 0..k {
                        self.regret[off + a] += cf_reach * (values[a] - baseline);
                        self.strategy_sum[off + a] += old * free[a];
                    }
                }
                v
            }
        }
    }
}

/// The restricted run's strategy as a policy of the coin game: player 0's as it is, j's
/// free part at each free copy (and at each copy of an unrestricted I).
fn as_coin_policy(coin: &Cfr<CoinGame>, merged: &TabularPolicy) -> TabularPolicy {
    let mut out = TabularPolicy::new();
    for (i, &key) in coin.table().keys().iter().enumerate() {
        let set = coin.table().set(i as u32);
        let base = if set.player as usize == J {
            key & ((1 << COIN_SHIFT) - 1)
        } else {
            key
        };
        let probs = merged.get(base).expect("the same Leduc information sets");
        out.insert(key, set.player as usize, probs);
    }
    out
}

fn max_gap(a: &[f64], b: &[f64]) -> f64 {
    a.iter()
        .zip(b)
        .map(|(x, y)| (x - y).abs())
        .fold(0.0, f64::max)
}

/// Player 0's average strategies, compared at every one of player 0's information sets.
fn player0_gap(merged: &TabularPolicy, coin: &TabularPolicy) -> f64 {
    let mut gap: f64 = 0.0;
    for (i, &key) in merged.table().keys().iter().enumerate() {
        if merged.table().set(i as u32).player as usize == J {
            continue;
        }
        let a = merged.get(key).unwrap();
        let b = coin.get(key).expect("player 0's sets are the same in both");
        gap = gap.max(max_gap(a, b));
    }
    gap
}

struct Compared {
    /// Largest difference in player 0's average strategy.
    strategy_gap: f64,
    /// Player 0's value in the coin game, each run's average profile.
    values: (f64, f64),
    /// NashConv in the coin game (the restricted game's), each run's average profile.
    nash_conv: (f64, f64),
}

fn compare(rule: Rule, variant: Variant, iterations: u64) -> Compared {
    let mut merged = Restricted::new(rule, variant);
    let mut coin = Cfr::new(
        CoinGame {
            leduc: Leduc::new(2),
            rule,
        },
        variant,
    );
    merged.run(iterations);
    coin.run(iterations);
    let merged_avg = merged.average_policy();
    let coin_avg = coin.average_policy();
    let as_coin = as_coin_policy(&coin, &merged_avg);
    let game = coin.game();
    Compared {
        strategy_gap: player0_gap(&merged_avg, &coin_avg),
        values: (
            expected_values(game, &as_coin)[0],
            expected_values(game, &coin_avg)[0],
        ),
        nash_conv: (nash_conv(game, &as_coin), nash_conv(game, &coin_avg)),
    }
}

fn check_same(c: &Compared) {
    assert!(
        c.strategy_gap < ROUNDING,
        "player 0's strategies differ by {}",
        c.strategy_gap
    );
    assert!(
        (c.values.0 - c.values.1).abs() < ROUNDING,
        "values differ: {:?}",
        c.values
    );
    assert!(
        (c.nash_conv.0 - c.nash_conv.1).abs() < ROUNDING,
        "NashConv differs: {:?}",
        c.nash_conv
    );
}

/// Leduc's two-player value for player 0 (OpenSpiel: -0.0856).
const LEDUC_VALUE: f64 = -0.0856;

#[test]
fn restricted_cfr_matches_the_explicit_construction_vanilla() {
    let early = compare(Rule::Spread, Variant::Vanilla, 20);
    check_same(&early);
    let late = compare(Rule::Spread, Variant::Vanilla, 400);
    check_same(&late);
    // The runs converge to the restricted game's equilibrium, and it isn't Leduc's: the
    // restriction moves player 0's value well away from -0.0856.
    assert!(
        late.nash_conv.0 < 0.5 * early.nash_conv.0,
        "{} then {}",
        early.nash_conv.0,
        late.nash_conv.0
    );
    assert!(late.nash_conv.0 < 0.03, "NashConv {}", late.nash_conv.0);
    assert!(
        (late.values.0 - LEDUC_VALUE).abs() > 0.1,
        "the restricted value {} is too near Leduc's",
        late.values.0
    );
}

#[test]
fn restricted_cfr_matches_the_explicit_construction_dcfr() {
    check_same(&compare(Rule::Spread, Variant::DCFR, 20));
    // Converged: the same game's equilibrium, within the two NashConvs.
    let late = compare(Rule::Spread, Variant::DCFR, 400);
    let (a, b) = late.nash_conv;
    assert!(a < 0.005 && b < 0.005, "NashConv {a} and {b}");
    assert!(
        (late.values.0 - late.values.1).abs() <= a + b,
        "values {:?} further apart than the NashConvs {a} + {b}",
        late.values
    );
}

/// With the same p everywhere, between 0 and 1.
#[test]
fn restricted_cfr_matches_with_one_p_everywhere() {
    for p in [0.2, 0.6] {
        check_same(&compare(Rule::All(p), Variant::Vanilla, 100));
        check_same(&compare(Rule::All(p), Variant::DCFR, 20));
    }
}

/// At p = 0 the restricted run is the crate's CFR to the last bit.
#[test]
fn p_zero_is_plain_cfr_to_the_bit() {
    for variant in [Variant::Vanilla, Variant::DCFR] {
        let mut merged = Restricted::new(Rule::All(0.0), variant);
        let mut plain = Cfr::new(Leduc::new(2), variant);
        merged.run(50);
        plain.run(50);
        let a = merged.average_policy();
        let b = plain.average_policy();
        for &key in a.table().keys() {
            assert_eq!(a.get(key), b.get(key), "{variant:?} at {key:#x}");
        }
    }
}

/// At p = 1 everywhere j is fixed to π and player 0's average converges to a best response
/// to π: its value against π approaches the best-response value.
#[test]
fn p_one_is_a_best_response_to_the_model() {
    let mut merged = Restricted::new(Rule::All(1.0), Variant::DCFR);
    merged.run(400);
    let avg = merged.average_policy();
    // j plays π; player 0 its average.
    let mut profile = TabularPolicy::new();
    let mut model = TabularPolicy::new();
    for (i, &key) in avg.table().keys().iter().enumerate() {
        let set = avg.table().set(i as u32);
        let k = set.num_actions as usize;
        if set.player as usize == J {
            let (_, pi) = restriction(Rule::All(1.0), key, k);
            profile.insert(key, J, &pi);
            model.insert(key, J, &pi);
        } else {
            profile.insert(key, 0, avg.get(key).unwrap());
        }
    }
    let leduc = Leduc::new(2);
    let ours = expected_values(&leduc, &profile)[0];
    let best = best_response_value(&leduc, &model, 0);
    assert!(
        best - ours >= -ROUNDING,
        "above a best response: {ours} > {best}"
    );
    assert!(
        best - ours < 1e-3,
        "{ours} against a best response's {best}"
    );
    // An honest best response to player 0's strategy (j free) takes more than the model
    // gives it: the restriction is not part of the game.
    let honest = best_response_value(&leduc, &profile, J);
    assert!(
        honest > -ours + 0.05,
        "j's best response {honest}, against the model {}",
        -ours
    );
}

/// The coin game at p = 0 everywhere is Leduc (the same 936 information sets), and with
/// the spread it stays zero-sum.
#[test]
fn the_coin_game_is_well_formed() {
    let coin = CoinGame {
        leduc: Leduc::new(2),
        rule: Rule::All(0.0),
    };
    assert_eq!(Cfr::new(coin, Variant::Vanilla).info_sets(), 936);
    let coin = CoinGame {
        leduc: Leduc::new(2),
        rule: Rule::Spread,
    };
    let ev = expected_values(&coin, &UniformPolicy);
    assert!((ev[0] + ev[1]).abs() < 1e-12);
}
