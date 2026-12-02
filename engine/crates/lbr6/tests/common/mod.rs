//! Test strategies and helpers shared by LBR6's tests.

#![allow(dead_code)]

use lbr::{combo_index, ActionProbs, PublicState, Strategy};
use nlhe::{parse_card, Action, Card};

pub fn cards(s: &str) -> Vec<Card> {
    s.split_whitespace()
        .map(|c| parse_card(c).unwrap_or_else(|| panic!("bad card {c}")))
        .collect()
}

pub fn hand(s: &str) -> [Card; 2] {
    cards(s).try_into().expect("two cards")
}

/// SplitMix64.
pub fn mix(mut z: u64) -> u64 {
    z = z.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

/// A number in [0, 1) from a key.
pub fn unit(key: u64) -> f64 {
    (mix(key) >> 11) as f64 / (1u64 << 53) as f64
}

/// A key for the public situation: the betting so far (seats and actions) and the board.
pub fn public_key(public: &PublicState<'_>) -> u64 {
    let mut k = 0x1234_5678u64;
    for m in public.history() {
        let a = match m.action {
            Action::Fold => 1,
            Action::Check => 2,
            Action::Call => 3,
            Action::RaiseTo(x) => 4 + x as u64,
        };
        k = mix(k ^ (m.seat as u64) << 40 ^ a);
    }
    for &c in public.board() {
        k = mix(k ^ c as u64);
    }
    k
}

fn hand_key(hole: [Card; 2]) -> u64 {
    combo_index(hole[0], hole[1]) as u64
}

/// Folds or calls when facing a bet, by its cards and the situation; checks otherwise.
/// Some hands always fold, some always call, the rest fold with a chance between.
#[derive(Clone, Copy, Debug)]
pub struct FoldCall {
    pub salt: u64,
    /// Every fold chance is multiplied by this (0: never folds).
    pub scale: f64,
}

impl FoldCall {
    pub fn fold_chance(&self, public: &PublicState<'_>, hole: [Card; 2]) -> f64 {
        let u = unit(public_key(public) ^ mix(self.salt) ^ hand_key(hole) << 20);
        let p = if u < 0.25 {
            1.0
        } else if u > 0.75 {
            0.0
        } else {
            (u - 0.25) * 2.0
        };
        p * self.scale
    }
}

impl Strategy for FoldCall {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        out.clear();
        let legal = public.legal_actions();
        if legal.check {
            out.push(Action::Check, 1.0);
            return;
        }
        let f = self.fold_chance(public, hole);
        if f > 0.0 {
            out.push(Action::Fold, f);
        }
        if f < 1.0 {
            out.push(Action::Call, 1.0 - f);
        }
    }
}

/// A strategy that plays every kind of action, by its cards and the situation: fold, check
/// or call, a minimum raise, a pot-sized raise and all in, each with a weight drawn for the
/// hand (some weights 0). It stops raising after 3 raises in a street.
#[derive(Clone, Copy, Debug)]
pub struct Hashed {
    pub salt: u64,
}

impl Strategy for Hashed {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        out.clear();
        let legal = public.legal_actions();
        let key = public_key(public) ^ mix(self.salt) ^ hand_key(hole) << 24;
        let w = |k: u64| {
            let u = unit(key ^ k);
            if u < 0.3 {
                0.0
            } else {
                u
            }
        };
        let mut items: Vec<(Action, f64)> = Vec::new();
        if legal.fold {
            items.push((Action::Fold, w(1)));
        }
        if legal.check {
            items.push((Action::Check, w(2) + 0.5));
        } else {
            items.push((Action::Call, w(3) + 0.2));
        }
        let raises_this_street = public
            .history()
            .iter()
            .filter(|m| m.street == public.street() && matches!(m.action, Action::RaiseTo(_)))
            .count();
        if let Some(r) = legal.raise {
            if raises_this_street < 3 {
                let me = public.current_player().unwrap();
                let to_call = public.max_bet() - public.bets()[me];
                let pot_to = (public.max_bet() + public.pot() + to_call).clamp(r.min_to, r.max_to);
                let mut targets = vec![(r.min_to, w(4) * 0.5), (pot_to, w(5) * 0.4)];
                targets.push((r.max_to, w(6) * 0.1));
                targets.sort_by_key(|t| t.0);
                targets.dedup_by_key(|t| t.0);
                for (to, p) in targets {
                    items.push((Action::RaiseTo(to), p));
                }
            }
        }
        let total: f64 = items.iter().map(|x| x.1).sum();
        for (a, p) in items {
            if p > 0.0 {
                out.push(a, p / total);
            }
        }
    }
}
