//! What N0's reinforcement learning needs from the toy games (the neural ladder's first rung,
//! `docs/research/runs/n0/PREREG.md`): an information-state tensor for each game, a batch of
//! games played in lockstep ([`VecEnv`]), every information set listed once ([`info_sets`])
//! and a table of action probabilities over them scored exactly ([`score`]).
//!
//! The learner (`tools/n0`, PyTorch) reaches these through the Python bindings
//! (`pokerscribe_engine.ToyGame`, `ToyEnv`). The game it learns on and the game it is scored
//! on are the same code: this crate's [`Kuhn`] and [`Leduc`], scored by the `cfr` crate's
//! exact best response.
//!
//! An action's id is its column in the policy: Kuhn 0 pass, 1 bet; Leduc 0 fold, 1 call,
//! 2 raise. A column whose action is not legal is masked.

use cfr::{best_response_value, expected_values, Action, Game, InfoKey, Node, Rng, TabularPolicy};

use crate::kuhn::{Kuhn, KuhnState};
use crate::leduc::{Leduc, LeducState, NO_CARD};

/// A game whose information sets have a fixed-length tensor the learner reads.
pub trait InfoTensor: Game {
    /// Length of the information-state tensor.
    fn tensor_len(&self) -> usize;
    /// Number of action columns (the policy's width).
    fn num_actions(&self) -> usize;
    /// Writes the acting player's information-state tensor into `out` (length
    /// [`InfoTensor::tensor_len`]). A function of the information set only.
    fn info_tensor(&self, s: &Self::State, out: &mut [f32]);
    /// The most a player can win or lose in one game, in chips.
    fn max_payoff(&self) -> f64;
}

impl Kuhn {
    /// The most betting actions a game can have: the last player bets first and everyone
    /// else answers.
    fn history_slots(&self) -> usize {
        2 * self.num_players() - 1
    }
}

/// Kuhn: one-hot seat (n), one-hot private card (n + 1), then the betting so far, one slot of
/// two (pass, bet) for each of the 2n - 1 actions a game can have.
impl InfoTensor for Kuhn {
    fn tensor_len(&self) -> usize {
        let n = self.num_players();
        n + (n + 1) + 2 * self.history_slots()
    }

    fn num_actions(&self) -> usize {
        2
    }

    fn info_tensor(&self, s: &KuhnState, out: &mut [f32]) {
        let n = self.num_players();
        debug_assert_eq!(out.len(), self.tensor_len());
        out.fill(0.0);
        let len = s.history_len();
        let player = len % n;
        out[player] = 1.0;
        out[n + s.card(player) as usize] = 1.0;
        let base = n + n + 1;
        for i in 0..len {
            out[base + 2 * i + usize::from(s.bet_at(i))] = 1.0;
        }
    }

    fn max_payoff(&self) -> f64 {
        // Everyone bets: the winner takes 2 from each of the others.
        2.0 * (self.num_players() - 1) as f64
    }
}

impl Leduc {
    fn deck(&self) -> usize {
        2 * (self.num_players() + 1)
    }

    /// The most actions one round can have: up to n - 1 checks, a raise, up to n - 2 calls,
    /// the second raise, then n - 1 calls.
    pub fn round_slots(&self) -> usize {
        3 * self.num_players() - 2
    }
}

/// Leduc: one-hot seat (n), one-hot private card (deck), one-hot public card (deck; zeros
/// before it is dealt), then for each of the two rounds 3n - 2 action slots of three (fold,
/// call, raise).
impl InfoTensor for Leduc {
    fn tensor_len(&self) -> usize {
        let n = self.num_players();
        n + 2 * self.deck() + 2 * self.round_slots() * 3
    }

    fn num_actions(&self) -> usize {
        3
    }

    fn info_tensor(&self, s: &LeducState, out: &mut [f32]) {
        let n = self.num_players();
        let deck = self.deck();
        let slots = self.round_slots();
        debug_assert_eq!(out.len(), self.tensor_len());
        out.fill(0.0);
        let player = s.current();
        out[player] = 1.0;
        out[n + s.private_card(player) as usize] = 1.0;
        let public = s.public_raw();
        if public != NO_CARD {
            out[n + deck + public as usize] = 1.0;
        }
        let base = n + 2 * deck;
        let (mut round, mut slot) = (0usize, 0usize);
        for digit in s.history_digits() {
            if digit == 3 {
                round = 1;
                slot = 0;
            } else {
                assert!(slot < slots, "a Leduc round with more than {slots} actions");
                out[base + (round * slots + slot) * 3 + digit as usize] = 1.0;
                slot += 1;
            }
        }
    }

    fn max_payoff(&self) -> f64 {
        // Each player puts in at most the ante, two raises of 2 and two of 4: 13 chips.
        13.0 * (self.num_players() - 1) as f64
    }
}

/// One information set: its key, whose it is, its legal actions and its tensor.
#[derive(Clone, Debug, PartialEq)]
pub struct InfoSetRow {
    pub key: InfoKey,
    pub player: usize,
    pub legal: Vec<Action>,
    pub tensor: Vec<f32>,
}

/// Every information set of the game, once each, in key order. Walks the whole tree and
/// panics if two histories of one information set disagree on their tensor or their legal
/// actions (the tensor must be a function of the information set).
pub fn info_sets<G: InfoTensor>(game: &G) -> Vec<InfoSetRow> {
    let mut found: std::collections::BTreeMap<InfoKey, InfoSetRow> = Default::default();
    let mut buf = vec![0f32; game.tensor_len()];
    walk(game, &game.root(), &mut found, &mut buf);
    found.into_values().collect()
}

fn walk<G: InfoTensor>(
    game: &G,
    s: &G::State,
    found: &mut std::collections::BTreeMap<InfoKey, InfoSetRow>,
    buf: &mut Vec<f32>,
) {
    match game.node(s) {
        Node::Terminal => {}
        Node::Chance => {
            let mut outcomes = Vec::new();
            game.chance_outcomes(s, &mut outcomes);
            for (a, _) in outcomes {
                walk(game, &cfr::child(game, s, a), found, buf);
            }
        }
        Node::Player(p) => {
            let mut legal = Vec::new();
            game.legal_actions(s, &mut legal);
            game.info_tensor(s, buf);
            let key = game.info_key(s);
            match found.get(&key) {
                Some(row) => {
                    assert!(
                        row.tensor == *buf && row.legal == legal && row.player == p,
                        "information set {key:#x}: two histories disagree on the tensor or the legal actions"
                    );
                }
                None => {
                    found.insert(
                        key,
                        InfoSetRow {
                            key,
                            player: p,
                            legal: legal.clone(),
                            tensor: buf.clone(),
                        },
                    );
                }
            }
            for a in legal {
                walk(game, &cfr::child(game, s, a), found, buf);
            }
        }
    }
}

/// The exact reading of a policy given as a table over [`info_sets`].
#[derive(Clone, Debug, PartialEq)]
pub struct Score {
    /// NashConv divided by the number of players (OpenSpiel's definition).
    pub exploitability: f64,
    /// Sum over players of what a best response gains.
    pub nash_conv: f64,
    /// Each player's best-response value minus its value.
    pub gains: Vec<f64>,
    /// Each player's expected value when everyone plays the policy.
    pub values: Vec<f64>,
}

/// The policy that plays, at the i-th row of `rows`, the probabilities `probs[i * width ..]`
/// of each action column (illegal columns ignored; the legal ones renormalised; a row whose
/// legal probabilities sum to zero, or hold a value that isn't finite, is an error).
pub fn policy_from_columns(
    rows: &[InfoSetRow],
    width: usize,
    probs: &[f32],
) -> Result<TabularPolicy, String> {
    if probs.len() != rows.len() * width {
        return Err(format!(
            "{} probabilities for {} information sets of {width} columns",
            probs.len(),
            rows.len()
        ));
    }
    let mut policy = TabularPolicy::new();
    let mut p = Vec::new();
    for (i, row) in rows.iter().enumerate() {
        p.clear();
        let cols = &probs[i * width..(i + 1) * width];
        for &a in &row.legal {
            let x = cols[a as usize] as f64;
            if !x.is_finite() || x < 0.0 {
                return Err(format!("information set {:#x}: probability {x}", row.key));
            }
            p.push(x);
        }
        let sum: f64 = p.iter().sum();
        if sum <= 0.0 {
            return Err(format!(
                "information set {:#x}: the legal actions' probabilities sum to {sum}",
                row.key
            ));
        }
        p.iter_mut().for_each(|x| *x /= sum);
        policy.insert(row.key, row.player, &p);
    }
    Ok(policy)
}

/// Exploitability, NashConv, each player's gain and value of a policy (exact).
pub fn score<G: Game>(game: &G, policy: &TabularPolicy) -> Score {
    let values = expected_values(game, policy);
    let gains: Vec<f64> = (0..game.num_players())
        .map(|p| best_response_value(game, policy, p) - values[p])
        .collect();
    let nash_conv: f64 = gains.iter().sum();
    Score {
        exploitability: nash_conv / game.num_players() as f64,
        nash_conv,
        gains,
        values,
    }
}

/// What one exact walk of the whole tree gives for a policy table over [`info_sets`], row by
/// row in the rows' order (N0's diagnosis, `docs/research/runs/n0/PREREG.md`, Addendum 5).
#[derive(Clone, Debug, PartialEq)]
pub struct ReachValues {
    /// The owner's own reach of each set: the product of the owner's own action probabilities
    /// on the path to it (the same for every history of the set, by perfect recall). What a
    /// reach-weighted average of policies weighs each set by.
    pub own_reach: Vec<f64>,
    /// Each set's counterfactual reach: the sum over its histories of chance's and the other
    /// players' probabilities of reaching them.
    pub cf_reach: Vec<f64>,
    /// Counterfactual action values, `width` columns a row: for each legal action a, the sum
    /// over the set's histories h of their counterfactual reach times the owner's expected
    /// payoff after a at h, everyone playing the policy afterwards. Illegal columns are 0.
    /// Divided by `cf_reach`, the owner's expected payoff of a given that the set is reached.
    pub cf_values: Vec<f64>,
}

/// The legal columns of each row of `probs` (`width` a row, float64), checked as
/// [`policy_from_columns`] checks them and renormalised; illegal columns set to 0.
pub fn normalized_columns(
    rows: &[InfoSetRow],
    width: usize,
    probs: &[f64],
) -> Result<Vec<f64>, String> {
    if probs.len() != rows.len() * width {
        return Err(format!(
            "{} probabilities for {} information sets of {width} columns",
            probs.len(),
            rows.len()
        ));
    }
    let mut out = vec![0.0; probs.len()];
    for (i, row) in rows.iter().enumerate() {
        let mut sum = 0.0;
        for &a in &row.legal {
            let x = probs[i * width + a as usize];
            if !x.is_finite() || x < 0.0 {
                return Err(format!("information set {:#x}: probability {x}", row.key));
            }
            sum += x;
        }
        if sum <= 0.0 {
            return Err(format!(
                "information set {:#x}: the legal actions' probabilities sum to {sum}",
                row.key
            ));
        }
        for &a in &row.legal {
            out[i * width + a as usize] = probs[i * width + a as usize] / sum;
        }
    }
    Ok(out)
}

/// Own reach, counterfactual reach and counterfactual action values of every information set
/// under the policy `probs` (a table over `rows`, as [`normalized_columns`] reads it), in one
/// exact walk of the tree. `rows` must be [`info_sets`] of `game` (key order).
pub fn reach_values<G: Game>(
    game: &G,
    rows: &[InfoSetRow],
    width: usize,
    probs: &[f64],
) -> Result<ReachValues, String> {
    let table = normalized_columns(rows, width, probs)?;
    let keys: Vec<InfoKey> = rows.iter().map(|r| r.key).collect();
    let n = rows.len();
    let mut out = ReachValues {
        own_reach: vec![f64::NAN; n],
        cf_reach: vec![0.0; n],
        cf_values: vec![0.0; n * width],
    };
    let mut own = vec![1.0; game.num_players()];
    let mut w = RvWalk {
        game,
        keys: &keys,
        width,
        table: &table,
        out: &mut out,
    };
    w.walk(&game.root(), &mut own, 1.0);
    if let Some(i) = out.own_reach.iter().position(|x| x.is_nan()) {
        return Err(format!(
            "information set {:#x} was not reached by the walk",
            keys[i]
        ));
    }
    Ok(out)
}

struct RvWalk<'a, G: Game> {
    game: &'a G,
    keys: &'a [InfoKey],
    width: usize,
    table: &'a [f64],
    out: &'a mut ReachValues,
}

impl<G: Game> RvWalk<'_, G> {
    /// Every player's expected payoff from `s`, everyone playing the table.
    fn walk(&mut self, s: &G::State, own: &mut [f64], chance: f64) -> Vec<f64> {
        let players = own.len();
        match self.game.node(s) {
            Node::Terminal => (0..players).map(|p| self.game.utility(s, p)).collect(),
            Node::Chance => {
                let mut outcomes = Vec::new();
                self.game.chance_outcomes(s, &mut outcomes);
                let mut v = vec![0.0; players];
                for (a, prob) in outcomes {
                    let c = self.walk(&cfr::child(self.game, s, a), own, chance * prob);
                    v.iter_mut().zip(&c).for_each(|(x, y)| *x += prob * y);
                }
                v
            }
            Node::Player(p) => {
                let key = self.game.info_key(s);
                let i = self
                    .keys
                    .binary_search(&key)
                    .expect("every information set is a row");
                self.out.own_reach[i] = own[p];
                let cf: f64 = chance
                    * own
                        .iter()
                        .enumerate()
                        .filter(|&(j, _)| j != p)
                        .map(|(_, x)| x)
                        .product::<f64>();
                self.out.cf_reach[i] += cf;
                let mut legal = Vec::new();
                self.game.legal_actions(s, &mut legal);
                let mut v = vec![0.0; players];
                let saved = own[p];
                for a in legal {
                    let pa = self.table[i * self.width + a as usize];
                    own[p] = saved * pa;
                    let c = self.walk(&cfr::child(self.game, s, a), own, chance);
                    own[p] = saved;
                    self.out.cf_values[i * self.width + a as usize] += cf * c[p];
                    v.iter_mut().zip(&c).for_each(|(x, y)| *x += pa * y);
                }
                v
            }
        }
    }
}

/// A batch of games played in lockstep, one episode each between resets. Chance is dealt by
/// the environment's own generator, so a seed gives the same deals.
///
/// The learner calls [`VecEnv::reset`], then alternates [`VecEnv::observe`] (the games
/// waiting for an action) and [`VecEnv::step`] (one action for each of them, in the order
/// observed) until no game is waiting.
pub struct VecEnv<G: InfoTensor> {
    game: G,
    states: Vec<G::State>,
    waiting: Vec<u32>,
    rng: Rng,
    scratch: Vec<(Action, f64)>,
    legal: Vec<Action>,
}

/// One game that ended in a [`VecEnv::step`]: its index and every player's payoff.
#[derive(Clone, Debug, PartialEq)]
pub struct Ended {
    pub env: u32,
    pub payoffs: Vec<f64>,
}

impl<G: InfoTensor> VecEnv<G> {
    pub fn new(game: G, num_envs: usize, seed: u64) -> Self {
        assert!(num_envs > 0, "at least one game");
        let root = game.root();
        VecEnv {
            states: vec![root; num_envs],
            game,
            waiting: Vec::new(),
            rng: Rng::new(seed),
            scratch: Vec::new(),
            legal: Vec::new(),
        }
    }

    pub fn game(&self) -> &G {
        &self.game
    }

    pub fn num_envs(&self) -> usize {
        self.states.len()
    }

    /// The generator's state, to save with a checkpoint.
    pub fn rng_state(&self) -> [u64; 4] {
        self.rng.state()
    }

    /// Puts back a state from [`VecEnv::rng_state`].
    pub fn set_rng_state(&mut self, state: [u64; 4]) {
        self.rng = Rng::from_state(state);
    }

    fn deal(&mut self, i: usize) {
        while self.game.node(&self.states[i]) == Node::Chance {
            let a = self
                .game
                .sample_chance(&self.states[i], &mut self.rng, &mut self.scratch);
            self.game.apply(&mut self.states[i], a);
        }
    }

    /// Starts a new episode in every game: deals until a player is to act.
    pub fn reset(&mut self) {
        self.waiting.clear();
        for i in 0..self.states.len() {
            self.states[i] = self.game.root();
            self.deal(i);
            if let Node::Player(_) = self.game.node(&self.states[i]) {
                self.waiting.push(i as u32);
            }
        }
    }

    /// The games waiting for an action, in order.
    pub fn waiting(&self) -> &[u32] {
        &self.waiting
    }

    /// For each waiting game: the acting player, its information-state tensor and a mask of
    /// its legal action columns (1 legal, 0 not), appended in the order of
    /// [`VecEnv::waiting`].
    pub fn observe(&mut self, players: &mut Vec<u8>, tensors: &mut Vec<f32>, masks: &mut Vec<u8>) {
        let len = self.game.tensor_len();
        let width = self.game.num_actions();
        for &i in &self.waiting {
            let s = &self.states[i as usize];
            let Node::Player(p) = self.game.node(s) else {
                unreachable!("a waiting game is at a player node")
            };
            players.push(p as u8);
            let start = tensors.len();
            tensors.resize(start + len, 0.0);
            self.game.info_tensor(s, &mut tensors[start..]);
            self.legal.clear();
            self.game.legal_actions(s, &mut self.legal);
            let start = masks.len();
            masks.resize(start + width, 0);
            for &a in &self.legal {
                masks[start + a as usize] = 1;
            }
        }
    }

    /// The information set key of each waiting game, in the order of [`VecEnv::waiting`].
    pub fn keys(&self) -> Vec<InfoKey> {
        self.waiting
            .iter()
            .map(|&i| self.game.info_key(&self.states[i as usize]))
            .collect()
    }

    /// Plays one action in each waiting game (in the order of [`VecEnv::waiting`]) and deals
    /// what chance deals next. Returns the games that ended, with their payoffs. An illegal
    /// action, or the wrong number of them, is an error and changes nothing.
    pub fn step(&mut self, actions: &[u32]) -> Result<Vec<Ended>, String> {
        if actions.len() != self.waiting.len() {
            return Err(format!(
                "{} actions for {} waiting games",
                actions.len(),
                self.waiting.len()
            ));
        }
        for (&i, &a) in self.waiting.iter().zip(actions) {
            self.legal.clear();
            self.game
                .legal_actions(&self.states[i as usize], &mut self.legal);
            if !self.legal.contains(&a) {
                return Err(format!("game {i}: action {a} is not legal"));
            }
        }
        let mut ended = Vec::new();
        let waiting = std::mem::take(&mut self.waiting);
        for (&i, &a) in waiting.iter().zip(actions) {
            let i = i as usize;
            self.game.apply(&mut self.states[i], a);
            self.deal(i);
            match self.game.node(&self.states[i]) {
                Node::Terminal => ended.push(Ended {
                    env: i as u32,
                    payoffs: (0..self.game.num_players())
                        .map(|p| self.game.utility(&self.states[i], p))
                        .collect(),
                }),
                Node::Player(_) => self.waiting.push(i as u32),
                Node::Chance => unreachable!("dealt until a player or the end"),
            }
        }
        Ok(ended)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use cfr::{exploitability, UniformPolicy};

    fn uniform_columns(rows: &[InfoSetRow], width: usize) -> Vec<f32> {
        let mut v = vec![0f32; rows.len() * width];
        for (i, r) in rows.iter().enumerate() {
            for &a in &r.legal {
                v[i * width + a as usize] = 1.0 / r.legal.len() as f32;
            }
        }
        v
    }

    #[test]
    fn tensor_sizes() {
        assert_eq!(Kuhn::new(2).tensor_len(), 11);
        assert_eq!(Kuhn::new(3).tensor_len(), 17);
        assert_eq!(Leduc::new(2).tensor_len(), 2 + 12 + 24);
        assert_eq!(Leduc::new(3).tensor_len(), 3 + 16 + 42);
    }

    #[test]
    fn uniform_scores_as_cfr_does() {
        let g = Leduc::new(2);
        let rows = info_sets(&g);
        let p = policy_from_columns(&rows, 3, &uniform_columns(&rows, 3)).unwrap();
        let s = score(&g, &p);
        assert!((s.exploitability - 2.373611111111).abs() < 1e-9);
        assert!((s.exploitability - exploitability(&g, &UniformPolicy)).abs() < 1e-12);
    }

    /// Under the uniform policy, a player's first decisions are the sets of own reach 1, every
    /// game passes exactly one of them (in Kuhn and Leduc everyone acts in the first round),
    /// so their counterfactual reaches sum to 1 and their policy-weighted counterfactual
    /// values to the player's expected payoff.
    fn check_first_decisions<G: InfoTensor>(g: &G) {
        let rows = info_sets(g);
        let width = g.num_actions();
        let probs: Vec<f64> = uniform_columns(&rows, width)
            .iter()
            .map(|&x| x as f64)
            .collect();
        let rv = reach_values(g, &rows, width, &probs).unwrap();
        let values = cfr::expected_values(g, &UniformPolicy);
        for p in 0..g.num_players() {
            let (mut reach, mut value, mut first) = (0.0, 0.0, 0);
            for (i, r) in rows.iter().enumerate() {
                assert!(rv.own_reach[i] > 0.0 && rv.own_reach[i] <= 1.0);
                if r.player == p && rv.own_reach[i] == 1.0 {
                    first += 1;
                    reach += rv.cf_reach[i];
                    let k = r.legal.len() as f64;
                    value += r
                        .legal
                        .iter()
                        .map(|&a| rv.cf_values[i * width + a as usize] / k)
                        .sum::<f64>();
                }
            }
            assert!(first > 0);
            assert!((reach - 1.0).abs() < 1e-12, "player {p}: {reach}");
            assert!(
                (value - values[p]).abs() < 1e-12,
                "player {p}: {value} {}",
                values[p]
            );
        }
    }

    #[test]
    fn reach_values_add_up_at_the_first_decisions() {
        check_first_decisions(&Kuhn::new(2));
        check_first_decisions(&Kuhn::new(3));
        check_first_decisions(&Leduc::new(2));
    }

    #[test]
    fn reach_values_in_kuhn_by_hand() {
        // 2-player Kuhn, player 0 always bets, player 1 uniform. Player 1 holding the king
        // facing a bet: counterfactual reach 2 x 1/6 (player 0 holds the jack or the queen,
        // and bets), calling wins 2, folding loses 1.
        let g = Kuhn::new(2);
        let rows = info_sets(&g);
        let mut probs: Vec<f64> = uniform_columns(&rows, 2)
            .iter()
            .map(|&x| x as f64)
            .collect();
        let mut target = None;
        for (i, r) in rows.iter().enumerate() {
            let t = &r.tensor;
            if r.player == 0 && t[5..].iter().all(|&x| x == 0.0) {
                probs[2 * i] = 0.0; // pass
                probs[2 * i + 1] = 1.0; // bet
            }
            // seat 1, the king (card 2), the first action a bet
            if r.player == 1 && t[2 + 2] == 1.0 && t[5 + 1] == 1.0 {
                target = Some(i);
            }
        }
        let rv = reach_values(&g, &rows, 2, &probs).unwrap();
        let i = target.unwrap();
        assert!((rv.cf_reach[i] - 1.0 / 3.0).abs() < 1e-12);
        assert!((rv.cf_values[2 * i + 1] / rv.cf_reach[i] - 2.0).abs() < 1e-12);
        assert!((rv.cf_values[2 * i] / rv.cf_reach[i] + 1.0).abs() < 1e-12);
        assert_eq!(rv.own_reach[i], 1.0);
        // Player 0's sets after a pass are never reached by player 0 now.
        for (i, r) in rows.iter().enumerate() {
            if r.player == 0 && r.tensor[5..].iter().any(|&x| x != 0.0) {
                assert_eq!(rv.own_reach[i], 0.0);
            }
        }
        // A table of the wrong length, or a row without probability, is refused.
        assert!(reach_values(&g, &rows, 2, &probs[1..]).is_err());
        probs[0] = 0.0;
        probs[1] = 0.0;
        assert!(reach_values(&g, &rows, 2, &probs).is_err());
    }

    #[test]
    fn bad_probabilities_are_refused() {
        let g = Kuhn::new(2);
        let rows = info_sets(&g);
        let mut v = uniform_columns(&rows, 2);
        assert!(policy_from_columns(&rows, 2, &v[1..]).is_err());
        v[0] = f32::NAN;
        assert!(policy_from_columns(&rows, 2, &v).is_err());
        v[0] = 0.0;
        v[1] = 0.0;
        assert!(policy_from_columns(&rows, 2, &v).is_err());
    }
}
