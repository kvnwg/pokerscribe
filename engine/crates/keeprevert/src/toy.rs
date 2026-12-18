//! What the certificate needs to know about a game beyond `cfr::Game`: its public states, each
//! player's private information, and, for the depth-limited game, the kind of each action and
//! where a round's leaves are.

use cfr::{Action, Game, Node};
use toygames::{Kuhn, KuhnState, Leduc, LeducState};

/// A public state: the public tokens so far (actions, public cards), at most 32 of 4 bits.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct PubSeq {
    len: u8,
    toks: u128,
}

impl PubSeq {
    pub const EMPTY: PubSeq = PubSeq { len: 0, toks: 0 };

    pub fn from_tokens(toks: &[u8]) -> PubSeq {
        let mut p = PubSeq::EMPTY;
        for &t in toks {
            p.push(t);
        }
        p
    }

    pub fn push(&mut self, tok: u8) {
        assert!(tok < 16 && self.len < 32, "public token out of range");
        self.toks |= (tok as u128) << (4 * self.len as u32);
        self.len += 1;
    }

    pub fn len(&self) -> usize {
        self.len as usize
    }

    pub fn is_empty(&self) -> bool {
        self.len == 0
    }

    pub fn token(&self, i: usize) -> u8 {
        ((self.toks >> (4 * i as u32)) & 15) as u8
    }

    pub fn tokens(&self) -> Vec<u8> {
        (0..self.len()).map(|i| self.token(i)).collect()
    }

    /// Whether `prefix` is a prefix of this sequence (equal included).
    pub fn starts_with(&self, prefix: &PubSeq) -> bool {
        if prefix.len > self.len {
            return false;
        }
        let bits = 4 * prefix.len as u32;
        let mask = if bits >= 128 {
            u128::MAX
        } else {
            (1u128 << bits) - 1
        };
        self.toks & mask == prefix.toks
    }
}

/// A game the keep-or-revert study runs on. Every action after the private deal is public, and
/// every private card is dealt before the first action (true of Kuhn and Leduc), so a public
/// state's subgame meets the paper's Assumption 1.
pub trait Toy: Game + Sync
where
    Self::State: Copy + Send + Sync,
{
    /// The public state of `s`, or `None` while private cards are still being dealt.
    fn public(&self, s: &Self::State) -> Option<PubSeq>;
    /// `player`'s private information at `s` (its card), once dealt.
    fn private(&self, s: &Self::State, player: usize) -> u32;
    /// The kind of `action` at player node `s`, as our leaves bias it: 0 fold, 1 check or
    /// call, 2 bet or raise (`search::leaf::kind`).
    fn kind(&self, s: &Self::State, action: Action) -> usize;
    /// Whether `player` is still in the hand (has not folded).
    fn in_hand(&self, s: &Self::State, player: usize) -> bool;
    /// Bets and raises so far in the current round.
    fn round_raises(&self, s: &Self::State) -> usize;
    /// Whether `s` is a chance node that deals a public card (the next round's card).
    fn card_leaf(&self, s: &Self::State) -> bool;
    /// A number unique to the history (private cards and public state), for caches.
    fn history_id(&self, s: &Self::State) -> u128;
    /// A readable name of a public state.
    fn name(&self, p: &PubSeq) -> String {
        p.tokens().iter().map(|t| format!("{t:x}")).collect()
    }
}

impl Toy for Kuhn {
    fn public(&self, s: &KuhnState) -> Option<PubSeq> {
        if s.dealt() < self.num_players() {
            return None;
        }
        let mut p = PubSeq::EMPTY;
        for i in 0..s.history_len() {
            p.push(s.bet_at(i) as u8);
        }
        Some(p)
    }

    fn private(&self, s: &KuhnState, player: usize) -> u32 {
        s.card(player) as u32
    }

    fn kind(&self, s: &KuhnState, action: Action) -> usize {
        let bet_so_far = (0..s.history_len()).any(|i| s.bet_at(i));
        match (action, bet_so_far) {
            (toygames::kuhn::PASS, true) => 0,
            (toygames::kuhn::PASS, false) => 1,
            (_, true) => 1,
            (_, false) => 2,
        }
    }

    fn in_hand(&self, s: &KuhnState, player: usize) -> bool {
        let n = self.num_players();
        let first = (0..s.history_len()).find(|&i| s.bet_at(i));
        match first {
            None => true,
            Some(f) => !(f + 1..s.history_len()).any(|i| i % n == player && !s.bet_at(i)),
        }
    }

    fn round_raises(&self, s: &KuhnState) -> usize {
        (0..s.history_len()).filter(|&i| s.bet_at(i)).count()
    }

    fn card_leaf(&self, _s: &KuhnState) -> bool {
        false
    }

    fn history_id(&self, s: &KuhnState) -> u128 {
        let mut id = 0u128;
        for p in 0..s.dealt() {
            id |= (s.card(p) as u128) << (4 * p);
        }
        let mut bets = 0u128;
        for i in 0..s.history_len() {
            bets |= (s.bet_at(i) as u128) << i;
        }
        id | (s.dealt() as u128) << 40 | (s.history_len() as u128) << 48 | bets << 56
    }

    fn name(&self, p: &PubSeq) -> String {
        if p.is_empty() {
            return "-".into();
        }
        p.tokens()
            .iter()
            .map(|&t| if t == 1 { 'b' } else { 'p' })
            .collect()
    }
}

/// Leduc's public tokens: 0 fold, 1 call, 2 raise, 3 the end of round 1, 4 + c the public card c.
impl Toy for Leduc {
    fn public(&self, s: &LeducState) -> Option<PubSeq> {
        if s.private_cards_dealt() < self.num_players() {
            return None;
        }
        let mut p = PubSeq::EMPTY;
        for d in s.history_digits() {
            p.push(d);
            if d == 3 {
                if let Some(c) = s.public_card() {
                    p.push(4 + c);
                }
            }
        }
        Some(p)
    }

    fn private(&self, s: &LeducState, player: usize) -> u32 {
        s.private_card(player) as u32
    }

    fn kind(&self, _s: &LeducState, action: Action) -> usize {
        action as usize
    }

    fn in_hand(&self, s: &LeducState, player: usize) -> bool {
        !s.folded(player)
    }

    fn round_raises(&self, s: &LeducState) -> usize {
        s.raises() as usize
    }

    fn card_leaf(&self, s: &LeducState) -> bool {
        self.node(s) == Node::Chance
            && s.private_cards_dealt() >= self.num_players()
            && s.public_card().is_none()
    }

    fn history_id(&self, s: &LeducState) -> u128 {
        let mut id = 0u128;
        for p in 0..s.private_cards_dealt() {
            id |= (s.private_card(p) as u128) << (4 * p);
        }
        let public = s.public_card().map_or(15, |c| c as u128);
        let mut h = 1u128;
        for d in s.history_digits() {
            h = h * 4 + d as u128;
        }
        id | (s.private_cards_dealt() as u128) << 12 | public << 16 | h << 24
    }

    fn name(&self, p: &PubSeq) -> String {
        if p.is_empty() {
            return "-".into();
        }
        let mut out = String::new();
        for t in p.tokens() {
            match t {
                0 => out.push('f'),
                1 => out.push('c'),
                2 => out.push('r'),
                3 => out.push('/'),
                c => out.push_str(&format!("{}", c - 4)),
            }
        }
        out
    }
}
