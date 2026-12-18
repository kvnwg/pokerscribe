//! A batch of heads-up hands played in lockstep for training (PREREG section 6): every
//! hand from the environment's own generator, the button alternating by hand, legal actions
//! exactly the menu's, returns in chips with the all-in equity when both players are all in
//! before the river (every runout from the flop on, 128 boards drawn before it).

use nlhe::{Card, Deal, EvalRanker, State, MAX_PLAYERS};

use crate::encode::{observe, strength, ActionRow, OBS_LEN};
use crate::game::{column_actions, HuGame, COLUMNS};

/// Boards drawn for the all-in equity before the flop.
pub const PREFLOP_BOARDS: u32 = 128;

/// SplitMix64 with its state readable, to save with a checkpoint.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Generator(pub u64);

impl Generator {
    pub fn next_u64(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        mix(self.0)
    }
}

/// SplitMix64's finalizer.
pub fn mix(mut z: u64) -> u64 {
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

/// What a finished hand paid each seat, in chips (an expectation over the board for an
/// all-in before the river).
pub fn hand_payoffs(state: &State, deal_seed: u64) -> [f64; 2] {
    debug_assert!(state.is_terminal());
    let pay: [f64; MAX_PLAYERS] = match arena::all_in_runout(state) {
        Some(known) => {
            let sample = (known == 0).then_some((PREFLOP_BOARDS, mix(deal_seed ^ 0x4551_5459)));
            arena::all_in_equity(state, sample).expect("an all-in runout")
        }
        None => state
            .payouts(&EvalRanker)
            .expect("the hand is over")
            .map(|x| x as f64),
    };
    [pay[0], pay[1]]
}

struct Hand {
    state: State,
    rows: Vec<ActionRow>,
    /// Each seat's strength on each street (NaN until asked).
    strength: [[f32; 4]; 2],
    seed: u64,
}

impl Hand {
    fn strength(&mut self, seat: usize) -> f32 {
        let street = self.state.street().index();
        if self.strength[seat][street].is_nan() {
            self.strength[seat][street] = strength(self.state.hole_cards(seat), self.state.board());
        }
        self.strength[seat][street]
    }
}

/// One finished hand: its index in the batch and each seat's payoff in chips.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Ended {
    pub env: u32,
    pub payoffs: [f64; 2],
}

/// The batch.
pub struct HuEnv {
    pub game: HuGame,
    hands: Vec<Hand>,
    rng: Generator,
}

impl HuEnv {
    pub fn new(game: HuGame, num_envs: usize, seed: u64) -> HuEnv {
        assert!(num_envs > 0);
        let mut env = HuEnv {
            game,
            hands: Vec::with_capacity(num_envs),
            rng: Generator(seed),
        };
        for i in 0..num_envs {
            let h = env.deal(i);
            env.hands.push(h);
        }
        // The first reset deals again: the hands above only fill the batch.
        env.rng = Generator(seed);
        env
    }

    fn deal(&mut self, index: usize) -> Hand {
        let seed = self.rng.next_u64();
        let button = index % 2;
        let state = self.game.new_hand(button, Deal::from_seed(seed, 2, button));
        Hand {
            state,
            rows: Vec::new(),
            strength: [[f32::NAN; 4]; 2],
            seed,
        }
    }

    pub fn num_envs(&self) -> usize {
        self.hands.len()
    }

    /// Starts a new hand in every slot.
    pub fn reset(&mut self) {
        for i in 0..self.hands.len() {
            self.hands[i] = self.deal(i);
        }
    }

    pub fn num_waiting(&self) -> usize {
        self.hands.iter().filter(|h| !h.state.is_terminal()).count()
    }

    /// The waiting hands' indices, in order.
    pub fn waiting(&self) -> Vec<u32> {
        (0..self.hands.len() as u32)
            .filter(|&i| !self.hands[i as usize].state.is_terminal())
            .collect()
    }

    /// For the waiting hands, in order: the player to act, the observation and the legal
    /// columns (1 legal, 0 not), appended.
    pub fn observe(&mut self, players: &mut Vec<u8>, obs: &mut Vec<f32>, masks: &mut Vec<u8>) {
        let stack = self.game.stack;
        for h in self.hands.iter_mut() {
            let Some(me) = h.state.current_player() else {
                continue;
            };
            players.push(me as u8);
            let s = h.strength(me);
            let at = obs.len();
            obs.resize(at + OBS_LEN, 0.0);
            observe(
                &h.state,
                h.state.hole_cards(me),
                &h.rows,
                s,
                stack,
                &mut obs[at..],
            );
            let cols = column_actions(&self.game.menus, &h.state);
            masks.extend(cols.iter().map(|c| c.is_some() as u8));
        }
    }

    /// One column for each waiting hand, in order. Returns the hands that ended.
    pub fn step(&mut self, columns: &[u32]) -> Result<Vec<Ended>, String> {
        let waiting = self.waiting();
        if columns.len() != waiting.len() {
            return Err(format!(
                "{} actions for {} waiting hands",
                columns.len(),
                waiting.len()
            ));
        }
        let mut ended = Vec::new();
        for (&i, &col) in waiting.iter().zip(columns) {
            let h = &mut self.hands[i as usize];
            let cols = column_actions(&self.game.menus, &h.state);
            let action = cols
                .get(col as usize)
                .copied()
                .flatten()
                .ok_or_else(|| format!("hand {i}: column {col} is not legal"))?;
            let before = h.state.clone();
            h.state.apply(action).map_err(|e| e.to_string())?;
            let added = h.state.history().last().expect("an action").added;
            h.rows
                .push(ActionRow::new(&before, action, added, self.game.stack));
            if h.state.is_terminal() {
                ended.push(Ended {
                    env: i,
                    payoffs: hand_payoffs(&h.state, h.seed),
                });
            }
        }
        Ok(ended)
    }

    pub fn rng_state(&self) -> u64 {
        self.rng.0
    }

    pub fn set_rng_state(&mut self, state: u64) {
        self.rng = Generator(state);
    }

    /// The state of hand `i` (tests and checks).
    pub fn state(&self, i: usize) -> &State {
        &self.hands[i].state
    }

    /// The cards of seat `seat` in hand `i`.
    pub fn hole(&self, i: usize, seat: usize) -> [Card; 2] {
        self.hands[i].state.hole_cards(seat)
    }
}

/// The columns the network has.
pub const fn columns() -> usize {
    COLUMNS
}

#[cfg(test)]
mod tests {
    use super::*;

    fn play(env: &mut HuEnv, pick: &mut impl FnMut(&[u8]) -> u32) -> Vec<Ended> {
        env.reset();
        let mut out = Vec::new();
        while env.num_waiting() > 0 {
            let (mut p, mut o, mut m) = (Vec::new(), Vec::new(), Vec::new());
            env.observe(&mut p, &mut o, &mut m);
            assert_eq!(o.len(), p.len() * OBS_LEN);
            let acts: Vec<u32> = m.chunks(COLUMNS).map(|row| pick(row)).collect();
            out.extend(env.step(&acts).unwrap());
        }
        out
    }

    /// Every hand ends once, the payoffs are zero-sum, and the same seed and generator
    /// state give the same hands.
    #[test]
    fn hands_end_zero_sum_and_replay_from_the_generator_state() {
        for name in ["pf20", "hu20", "hu10"] {
            let game = HuGame::named(name).unwrap();
            let mut env = HuEnv::new(game.clone(), 64, 7);
            let mut rng = Generator(9);
            let mut pick = |row: &[u8]| {
                let legal: Vec<u32> = (0..COLUMNS as u32)
                    .filter(|&c| row[c as usize] == 1)
                    .collect();
                legal[(rng.next_u64() % legal.len() as u64) as usize]
            };
            let first = play(&mut env, &mut pick);
            assert_eq!(first.len(), 64);
            for e in &first {
                assert!((e.payoffs[0] + e.payoffs[1]).abs() < 1e-9, "{e:?}");
                assert!(e.payoffs[0].abs() <= game.stack as f64);
            }
            let saved = env.rng_state();
            let mut rng2 = Generator(10);
            let mut pick2 = |row: &[u8]| {
                let legal: Vec<u32> = (0..COLUMNS as u32)
                    .filter(|&c| row[c as usize] == 1)
                    .collect();
                legal[(rng2.next_u64() % legal.len() as u64) as usize]
            };
            let a = play(&mut env, &mut pick2);
            env.set_rng_state(saved);
            let mut rng3 = Generator(10);
            let mut pick3 = |row: &[u8]| {
                let legal: Vec<u32> = (0..COLUMNS as u32)
                    .filter(|&c| row[c as usize] == 1)
                    .collect();
                legal[(rng3.next_u64() % legal.len() as u64) as usize]
            };
            let b = play(&mut env, &mut pick3);
            assert_eq!(a, b);
        }
    }

    /// The all-in equity is the payoff averaged over the boards: from the flop on it is the
    /// exact mean of the real payoffs over every runout.
    #[test]
    fn the_all_in_equity_is_the_mean_over_runouts() {
        let game = HuGame::named("hu20").unwrap();
        let mut checked = 0;
        for seed in 0..400u64 {
            let mut s = game.new_hand(0, Deal::from_seed(seed, 2, 0));
            // Limp, check to the flop, then jam and call.
            s.apply(nlhe::Action::Call).unwrap();
            s.apply(nlhe::Action::Check).unwrap();
            assert_eq!(s.board().len(), 3);
            let cols = column_actions(&game.menus, &s);
            s.apply(cols[crate::game::ALL_IN].unwrap()).unwrap();
            s.apply(nlhe::Action::Call).unwrap();
            assert!(s.is_terminal());
            let eq = hand_payoffs(&s, seed);
            // Brute force: every turn and river.
            let deal = *s.deal();
            let mut used = 0u64;
            for c in deal.hole[0]
                .iter()
                .chain(&deal.hole[1])
                .chain(&deal.board[..3])
            {
                used |= 1 << c;
            }
            let (mut total, mut n) = (0.0, 0.0);
            for t in 0..52u8 {
                for r in t + 1..52u8 {
                    if used >> t & 1 == 1 || used >> r & 1 == 1 {
                        continue;
                    }
                    let mut d = deal;
                    d.board[3] = t;
                    d.board[4] = r;
                    let mut x = game.new_hand(0, d);
                    for m in s.history() {
                        x.apply(m.action).unwrap();
                    }
                    total += x.payouts(&EvalRanker).unwrap()[0] as f64;
                    n += 1.0;
                }
            }
            assert!((eq[0] - total / n).abs() < 1e-9, "{} {}", eq[0], total / n);
            checked += 1;
            if checked == 20 {
                break;
            }
        }
    }
}
