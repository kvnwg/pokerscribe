//! The audit's quick thinking step (X28, `docs/research/runs/audit_2026_12_23/programs/x24`,
//! `think_hand`), as an agent by name: `think:FILE[?OPTIONS][&n=50][&heat=1]`.
//!
//! **A known bad version, kept so that the exam can show that it refuses it.** After the flop it
//! takes everybody for a copy of its own file: it reads their cards from the file's chances,
//! plays every move of the file out `n` times with everybody on the file, and moves the file's
//! chances (at least 1% each) towards the better ones, times e to the power of the value in big
//! blinds over `heat`. It wins about 30 bb/100 from copies of its file and nothing from strong
//! files that sort cards differently (the audit's appendix, sections 3 and 5).
//!
//! Two differences from the audit's program: the dice are the arena's, and the made-up cards of
//! a folded player are drawn after the living players' (as there) from the engine's generator.

use std::sync::Arc;

use arena::{mix, Agent, EvalRanker, Player, View};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Deal, Rng, State, MAX_PLAYERS};

use crate::agents::{visible_state, Table};

pub const PREFIX: &str = "think:";
const HANDS: usize = 1326;

/// `REST[&n=N][&heat=H]` (after the file's own options) as the rest, n and heat.
pub fn split(rest: &str) -> Result<(&str, usize, f64), String> {
    let (mut rest, mut n, mut heat) = (rest, 50, 1.0_f64);
    while let Some((head, last)) = rest.rsplit_once(['?', '&']) {
        let bad = |_| format!("{last}: not a number");
        match last.split_once('=') {
            Some(("n", v)) => n = v.parse().map_err(|_| bad(()))?,
            Some(("heat", v)) => heat = v.parse().map_err(|_| bad(()))?,
            _ => break,
        }
        rest = head;
    }
    if n == 0 || heat.is_nan() || heat <= 0.0 {
        return Err("n and heat are above 0".into());
    }
    Ok((rest, n, heat))
}

/// The agent that thinks with the file `base`.
pub fn agent(name: &str, base: Table, n: usize, heat: f64) -> Agent {
    let pairs = (0..52 as Card).flat_map(|a| (a + 1..52).map(move |b| [a, b]));
    let combos: Arc<Vec<[Card; 2]>> = Arc::new(pairs.collect());
    Agent::new(name, move || {
        Box::new(Thinker {
            base: Arc::clone(&base),
            combos: Arc::clone(&combos),
            n,
            heat,
            read: 0,
            weights: vec![vec![1.0; HANDS]; MAX_PLAYERS],
            probs: ActionProbs::new(),
            said: Vec::new(),
        })
    })
}

struct Thinker {
    base: Table,
    combos: Arc<Vec<[Card; 2]>>,
    n: usize,
    heat: f64,
    /// Moves of this hand already read into `weights`.
    read: usize,
    /// How likely each player holds each pair of cards, by the file (not normalised).
    weights: Vec<Vec<f64>>,
    probs: ActionProbs,
    /// The weights its last move was drawn with.
    said: Vec<(Action, f64)>,
}

fn mask(cards: &[Card]) -> u64 {
    cards.iter().fold(0, |m, &c| m | 1 << c)
}

fn unit(rng: &mut Rng) -> f64 {
    (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64
}

impl Thinker {
    /// Reads the moves made since the last look: every hand's weight times the file's chance of
    /// that kind of move with it (at least 0.002, as in the audit's program).
    fn read_moves(&mut self, now: &State) {
        let config = nlhe::Config::new(now.starting_stacks(), now.small_blind(), now.big_blind(), now.ante(), now.button());
        let mut s = State::new(&config.expect("the table's own settings"), *now.deal()).expect("the table's own cards");
        for (k, m) in now.history().iter().enumerate() {
            if k >= self.read {
                self.read_move(&s, m.action);
            }
            s.apply(m.action).expect("the history was legal");
        }
        self.read = now.history().len();
    }

    fn read_move(&mut self, s: &State, action: Action) {
        let seat = s.current_player().expect("somebody moved");
        let public = PublicState::new(s);
        let board = mask(s.board());
        let w = &mut self.weights[seat];
        let on: Vec<usize> = (0..HANDS).filter(|&i| w[i] > 0.0 && mask(&self.combos[i]) & board == 0).collect();
        let hands: Vec<[Card; 2]> = on.iter().map(|&i| self.combos[i]).collect();
        // A raise of any size counts as "a raise": one minus the rest.
        let free = s.legal_actions().check;
        let others: &[Action] = match action {
            Action::RaiseTo(_) if free => &[Action::Check],
            Action::RaiseTo(_) => &[Action::Fold, Action::Call],
            _ => &[],
        };
        let mut chance = vec![0.0; hands.len()];
        if others.is_empty() {
            self.base.action_prob_for_range(&public, action, &hands, &mut chance);
        } else {
            let mut one = vec![0.0; hands.len()];
            chance.fill(1.0);
            for &o in others {
                self.base.action_prob_for_range(&public, o, &hands, &mut one);
                chance.iter_mut().zip(&one).for_each(|(c, p)| *c -= p);
            }
        }
        let mut new = vec![0.0; HANDS];
        for (&i, &c) in on.iter().zip(&chance) {
            new[i] = w[i] * c.max(0.002);
        }
        *w = new;
    }

    /// What each of `actions` is worth in big blinds: the mean of `n` play-outs with everybody on
    /// the file, each on cards drawn from the reading, the same cards and dice for every action.
    fn values(&self, s: &State, hole: [Card; 2], actions: &[Action], seed: u64) -> Vec<f64> {
        let (me, players) = (s.current_player().expect("our turn"), s.num_players());
        let known = mask(&hole) | mask(s.board());
        let live: Vec<(usize, Vec<f64>)> = (0..players)
            .filter(|&q| q != me && !s.is_folded(q))
            .map(|q| {
                let mut sum = 0.0;
                let add = |i: usize| {
                    sum += if mask(&self.combos[i]) & known == 0 { self.weights[q][i] } else { 0.0 };
                    sum
                };
                (q, (0..HANDS).map(add).collect())
            })
            .collect();
        let mut total = vec![0.0; actions.len()];
        let mut probs = ActionProbs::new();
        for k in 0..self.n {
            let mut rng = Rng::new(mix(seed, k as u64));
            let deal = self.deal(s, me, hole, known, &live, &mut rng);
            let dealt = s.with_deal(deal).expect("cards nobody has seen");
            let dice = rng.next_u64();
            for (sum, &a) in total.iter_mut().zip(actions) {
                let mut x = dealt.clone();
                x.apply(a).expect("one of the file's moves");
                *sum += self.play_out(x, me, dice, &mut probs);
            }
        }
        total.iter().map(|x| x / self.n as f64 / s.big_blind() as f64).collect()
    }

    /// Hands for the living players from the reading, everything else at random.
    fn deal(&self, s: &State, me: usize, hole: [Card; 2], known: u64, live: &[(usize, Vec<f64>)], rng: &mut Rng) -> Deal {
        let mut deal = *s.deal();
        let mut used = known;
        'again: for tries in 0.. {
            used = known;
            for (q, sums) in live {
                let x = unit(rng) * sums[HANDS - 1];
                let mut h = self.combos[sums.partition_point(|&v| v <= x).min(HANDS - 1)];
                // Readings that can't all be true at once: any hand that is left.
                while (tries > 200 || sums[HANDS - 1] <= 0.0) && mask(&h) & used != 0 {
                    h = self.combos[(unit(rng) * HANDS as f64) as usize];
                }
                if mask(&h) & used != 0 {
                    continue 'again;
                }
                used |= mask(&h);
                deal.hole[*q] = h;
            }
            break;
        }
        let mut next = || loop {
            let c = (unit(rng) * 52.0) as Card;
            if used & 1 << c == 0 {
                used |= 1 << c;
                return c;
            }
        };
        for q in 0..s.num_players() {
            if q == me {
                deal.hole[q] = hole;
            } else if s.is_folded(q) {
                deal.hole[q] = [next(), next()];
            }
        }
        for k in s.board().len()..5 {
            deal.board[k] = next();
        }
        deal
    }

    /// The rest of the hand with everybody on the file; what the seat `me` ends with, in chips.
    fn play_out(&self, mut s: State, me: usize, dice: u64, probs: &mut ActionProbs) -> f64 {
        let mut k = 0;
        while let Some(seat) = s.current_player() {
            if s.is_folded(me) {
                return -(s.committed()[me] as f64);
            }
            k += 1;
            probs.clear();
            self.base.action_probs_uncounted(&PublicState::new(&s), s.hole_cards(seat), probs);
            let u = unit(&mut Rng::new(mix(dice, k << 8 | seat as u64)));
            s.apply(probs.sample(u).expect("the file has a move")).expect("the file's moves are legal");
        }
        s.payouts(&EvalRanker).expect("the hand is over")[me] as f64
    }
}

impl Player for Thinker {
    fn begin_hand(&mut self, _: &View<'_>) {
        self.read = 0;
        self.weights.iter_mut().for_each(|w| w.fill(1.0));
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let state = visible_state(view);
        self.probs.clear();
        self.base.action_probs_uncounted(&PublicState::new(&state), view.hole(), &mut self.probs);
        let mut weights: Vec<f64> = self.probs.as_slice().iter().map(|x| x.1).collect();
        let actions: Vec<Action> = self.probs.as_slice().iter().map(|x| x.0).collect();
        if view.street() != nlhe::Street::Preflop && actions.len() > 1 {
            self.read_moves(&state);
            let values = self.values(&state, view.hole(), &actions, mix(view.seed(), state.history().len() as u64));
            let top = values.iter().copied().fold(f64::MIN, f64::max);
            for (w, v) in weights.iter_mut().zip(&values) {
                *w = w.max(0.01) * ((v - top) / self.heat).exp();
            }
        }
        self.said = actions.iter().copied().zip(weights.iter().copied()).collect();
        actions[view.pick(&weights)]
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(&self.said)
    }
}

#[cfg(test)]
mod tests {
    use super::split;

    #[test]
    fn its_options_come_after_the_files_own() {
        assert_eq!(split("a.bps?tables=k&map=1").unwrap(), ("a.bps?tables=k&map=1", 50, 1.0));
        assert_eq!(split("a.bps?tables=k&map=1&n=8&heat=0.5").unwrap(), ("a.bps?tables=k&map=1", 8, 0.5));
        assert_eq!(split("a.bps?n=8").unwrap(), ("a.bps", 8, 1.0));
        assert!(split("a.bps&n=0").is_err() && split("a.bps&heat=x").is_err());
    }
}
