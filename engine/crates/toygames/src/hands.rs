//! Kuhn and Leduc for the every-hand traversal (`cfr::hands`): [`Toy`] is the same game with
//! its information sets numbered the dense layout's way, a decision point of the public
//! betting tree and a bucket. A bucket is the player's card, with the public card once there
//! is one, so nothing is merged and the known answers hold.

use std::collections::HashMap;

use cfr::{
    child, draw_hands, Action, After, DenseGroup, DenseLayout, Game, HandGame, InfoKey, Node,
    Payoff, Point, Rng,
};

use crate::{Kuhn, Leduc};

/// What [`Toy`] needs to know about a game beyond its [`Game`].
pub trait ToyCards: Game + Copy + Sync {
    /// Cards are numbered from 0 to this.
    fn deck(&self) -> usize;
    /// Betting rounds: 1, or 2 with a public card between them.
    fn rounds(&self) -> usize;
    /// The betting round being played, from 0.
    fn round(&self, s: &Self::State) -> usize;
    /// A number for the betting so far, whatever the cards.
    fn betting(&self, s: &Self::State) -> u64;
    fn private(&self, s: &Self::State, player: usize) -> u8;
    fn public(&self, s: &Self::State) -> Option<u8>;
    /// What `player` has put in, at an ending.
    fn put_in(&self, s: &Self::State, player: usize) -> f64;
    /// Whether `player` can win the pot, at an ending.
    fn still_in(&self, s: &Self::State, player: usize) -> bool;
    /// What wins at a showdown: higher is better.
    fn rank(&self, private: u8, public: Option<u8>) -> u32;
}

struct Spot {
    point: Point,
    after: Vec<After>,
}

struct Ending {
    put_in: Vec<f64>,
    still_in: Vec<bool>,
}

/// A toy game with dense keys, which every solver can train, the every-hand one included.
pub struct Toy<G: ToyCards> {
    pub inner: G,
    spots: Vec<Spot>,
    endings: Vec<Ending>,
    /// Decision points by [`ToyCards::betting`].
    ids: HashMap<u64, u32>,
}

/// The cards of one traversal.
#[derive(Default)]
pub struct ToyDeal {
    others: Vec<u8>,
    public: Option<u8>,
    /// The cards left for the traversing player.
    hands: Vec<u8>,
}

impl ToyDeal {
    pub fn others(&self) -> &[u8] {
        &self.others
    }
    pub fn public(&self) -> Option<u8> {
        self.public
    }
    pub fn hands(&self) -> &[u8] {
        &self.hands
    }
}

impl<G: ToyCards> Toy<G> {
    pub fn new(inner: G) -> Toy<G> {
        let mut toy = Toy {
            inner,
            spots: Vec::new(),
            endings: Vec::new(),
            ids: HashMap::new(),
        };
        // The betting is the same whatever the cards: any will do.
        let mut s = inner.root();
        for card in 0..inner.num_players() {
            inner.apply(&mut s, card as Action);
        }
        toy.grow(s);
        toy
    }

    fn grow(&mut self, s: G::State) -> After {
        match self.inner.node(&s) {
            Node::Chance => {
                let public = self.inner.num_players() as Action;
                self.grow(child(&self.inner, &s, public))
            }
            Node::Terminal => {
                let players = 0..self.inner.num_players();
                self.endings.push(Ending {
                    put_in: players.clone().map(|p| self.inner.put_in(&s, p)).collect(),
                    still_in: players.map(|p| self.inner.still_in(&s, p)).collect(),
                });
                After::End(self.endings.len() as u32 - 1)
            }
            Node::Player(p) => {
                let mut actions = Vec::new();
                self.inner.legal_actions(&s, &mut actions);
                let id = self.spots.len() as u32;
                self.ids.insert(self.inner.betting(&s), id);
                self.spots.push(Spot {
                    point: Point {
                        group: id,
                        seat: p as u8,
                        round: self.inner.round(&s) as u8,
                        actions: actions.len() as u8,
                    },
                    after: Vec::new(),
                });
                for a in actions {
                    let next = self.grow(child(&self.inner, &s, a));
                    self.spots[id as usize].after.push(next);
                }
                After::Point(id)
            }
        }
    }

    pub fn layout(&self) -> DenseLayout {
        DenseLayout::new(self.spots.iter().map(|s| DenseGroup {
            sets: self.buckets(s.point.round as usize) as u64,
            actions: s.point.actions as usize,
            player: s.point.seat as usize,
            average: true,
        }))
    }

    fn bucket(&self, private: u8, public: Option<u8>, round: usize) -> usize {
        match round {
            0 => private as usize,
            _ => private as usize * self.inner.deck() + public.expect("a public card") as usize,
        }
    }

    /// The state with these cards at the first decision.
    pub fn dealt(&self, private: &[u8]) -> G::State {
        let mut s = self.inner.root();
        for &card in private {
            self.inner.apply(&mut s, card as Action);
        }
        s
    }
}

impl<G: ToyCards> Game for Toy<G> {
    type State = G::State;
    fn num_players(&self) -> usize {
        self.inner.num_players()
    }
    fn root(&self) -> G::State {
        self.inner.root()
    }
    fn node(&self, s: &G::State) -> Node {
        self.inner.node(s)
    }
    fn chance_outcomes(&self, s: &G::State, out: &mut Vec<(Action, f64)>) {
        self.inner.chance_outcomes(s, out)
    }
    fn legal_actions(&self, s: &G::State, out: &mut Vec<Action>) {
        self.inner.legal_actions(s, out)
    }
    fn apply(&self, s: &mut G::State, a: Action) {
        self.inner.apply(s, a)
    }
    fn info_key(&self, s: &G::State) -> InfoKey {
        let Node::Player(p) = self.inner.node(s) else {
            panic!("not a decision")
        };
        let id = self.ids[&self.inner.betting(s)] as u64;
        let private = self.inner.private(s, p);
        let bucket = self.bucket(private, self.inner.public(s), self.inner.round(s));
        bucket as u64 * self.spots.len() as u64 + id
    }
    fn utility(&self, s: &G::State, player: usize) -> f64 {
        self.inner.utility(s, player)
    }
}

impl<G: ToyCards> HandGame for Toy<G> {
    type Deal = ToyDeal;

    fn buckets(&self, round: usize) -> usize {
        self.inner.deck().pow(round as u32 + 1)
    }

    fn first(&self) -> u32 {
        0
    }

    fn point(&self, id: u32) -> Point {
        self.spots[id as usize].point
    }

    fn after(&self, id: u32, action: usize) -> After {
        self.spots[id as usize].after[action]
    }

    fn deal_others(&self, deal: &mut ToyDeal, player: usize, rng: &mut Rng) -> usize {
        deal.hands.clear();
        deal.hands.extend(0..self.inner.deck() as u8);
        deal.others.clear();
        for q in 0..self.inner.num_players() {
            let card = if q == player {
                u8::MAX
            } else {
                deal.hands.remove(rng.below(deal.hands.len()))
            };
            deal.others.push(card);
        }
        deal.public =
            (self.inner.rounds() > 1).then(|| deal.hands.remove(rng.below(deal.hands.len())));
        deal.hands.len()
    }

    fn keep_hands(&self, deal: &mut ToyDeal, hands: usize, keep: usize, rng: &mut Rng) {
        draw_hands(hands, keep, rng, |i, j| deal.hands.swap(i, j));
        deal.hands.truncate(keep);
    }

    fn hand_buckets(&self, deal: &ToyDeal, round: usize, out: &mut [u16]) {
        for (b, &card) in out.iter_mut().zip(&deal.hands) {
            *b = self.bucket(card, deal.public, round) as u16;
        }
    }

    fn other_bucket(&self, deal: &ToyDeal, seat: usize, round: usize) -> usize {
        self.bucket(deal.others[seat], deal.public, round)
    }

    fn hand_ranks(&self, deal: &ToyDeal, out: &mut [u32]) {
        for (r, &card) in out.iter_mut().zip(&deal.hands) {
            *r = self.inner.rank(card, deal.public);
        }
    }

    fn payoff(&self, deal: &mut ToyDeal, ending: u32, player: usize) -> Payoff {
        let e = &self.endings[ending as usize];
        let pot: f64 = e.put_in.iter().sum();
        let mine = e.put_in[player];
        if !e.still_in[player] {
            return Payoff::Same(-mine as f32);
        }
        let ranks = (0..e.still_in.len())
            .filter(|&q| q != player && e.still_in[q])
            .map(|q| self.inner.rank(deal.others[q], deal.public));
        let Some(best) = ranks.clone().max() else {
            return Payoff::Same((pot - mine) as f32);
        };
        let winners = 1 + ranks.filter(|&r| r == best).count();
        Payoff::Showdown {
            best,
            win: (pot - mine) as f32,
            tie: (pot / winners as f64 - mine) as f32,
            lose: -mine as f32,
        }
    }
}

impl ToyCards for Kuhn {
    fn deck(&self) -> usize {
        self.num_players() + 1
    }
    fn rounds(&self) -> usize {
        1
    }
    fn round(&self, _s: &Self::State) -> usize {
        0
    }
    fn betting(&self, s: &Self::State) -> u64 {
        (0..s.history_len()).fold(1, |h, i| h << 1 | s.bet_at(i) as u64)
    }
    fn private(&self, s: &Self::State, player: usize) -> u8 {
        s.card(player)
    }
    fn public(&self, _s: &Self::State) -> Option<u8> {
        None
    }
    fn put_in(&self, s: &Self::State, player: usize) -> f64 {
        1.0 + self.bet(s, player) as u8 as f64
    }
    fn still_in(&self, s: &Self::State, player: usize) -> bool {
        self.bet(s, player) || (0..self.num_players()).all(|p| !self.bet(s, p))
    }
    fn rank(&self, private: u8, _public: Option<u8>) -> u32 {
        private as u32
    }
}

impl Kuhn {
    fn bet(&self, s: &crate::KuhnState, player: usize) -> bool {
        (player..s.history_len())
            .step_by(self.num_players())
            .any(|i| s.bet_at(i))
    }
}

impl ToyCards for Leduc {
    fn deck(&self) -> usize {
        2 * (self.num_players() + 1)
    }
    fn rounds(&self) -> usize {
        2
    }
    fn round(&self, s: &Self::State) -> usize {
        s.round() as usize - 1
    }
    fn betting(&self, s: &Self::State) -> u64 {
        s.history_digits().fold(1, |h, d| h * 4 + d as u64)
    }
    fn private(&self, s: &Self::State, player: usize) -> u8 {
        s.private_card(player)
    }
    fn public(&self, s: &Self::State) -> Option<u8> {
        s.public_card()
    }
    fn put_in(&self, s: &Self::State, player: usize) -> f64 {
        s.put_in(player) as f64
    }
    fn still_in(&self, s: &Self::State, player: usize) -> bool {
        !s.folded(player)
    }
    /// A pair with the public card beats any other hand; else the higher card.
    fn rank(&self, private: u8, public: Option<u8>) -> u32 {
        let pair = public.is_some_and(|p| p / 2 == private / 2);
        pair as u32 * 100 + private as u32 / 2
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Every ending, with every deal: the payoff of the card class is the game's utility.
    fn payoffs_are_the_game_s<G: ToyCards>(inner: G) {
        let toy = Toy::new(inner);
        let mut rng = Rng::new(3);
        let mut deal = ToyDeal::default();
        let mut seen = 0;
        for player in 0..inner.num_players() {
            for _ in 0..200 {
                toy.deal_others(&mut deal, player, &mut rng);
                for hand in 0..deal.hands.len() {
                    let mut private = deal.others.clone();
                    private[player] = deal.hands[hand];
                    let mut stack = vec![(toy.dealt(&private), After::Point(0))];
                    while let Some((s, at)) = stack.pop() {
                        match (inner.node(&s), at) {
                            (Node::Chance, _) => {
                                let public = deal.public.unwrap() as Action;
                                stack.push((child(&inner, &s, public), at));
                            }
                            (Node::Player(p), After::Point(id)) => {
                                assert_eq!(toy.point(id).seat as usize, p);
                                assert_eq!(toy.info_key(&s) % toy.spots.len() as u64, id as u64);
                                let mut actions = Vec::new();
                                inner.legal_actions(&s, &mut actions);
                                for (i, a) in actions.into_iter().enumerate() {
                                    stack.push((child(&inner, &s, a), toy.after(id, i)));
                                }
                            }
                            (Node::Terminal, After::End(e)) => {
                                let rank = inner.rank(deal.hands[hand], deal.public);
                                let x = match toy.payoff(&mut deal, e, player) {
                                    Payoff::Same(x) => x,
                                    Payoff::Showdown {
                                        best,
                                        win,
                                        tie,
                                        lose,
                                    } => match rank.cmp(&best) {
                                        std::cmp::Ordering::Greater => win,
                                        std::cmp::Ordering::Equal => tie,
                                        std::cmp::Ordering::Less => lose,
                                    },
                                };
                                assert!((x as f64 - inner.utility(&s, player)).abs() < 1e-6);
                                seen += 1;
                            }
                            other => panic!("the trees disagree: {:?}", other.1),
                        }
                    }
                }
            }
        }
        assert!(seen > 1_000);
    }

    #[test]
    fn kuhn_and_leduc_pay_the_same() {
        payoffs_are_the_game_s(Kuhn::new(2));
        payoffs_are_the_game_s(Kuhn::new(3));
        payoffs_are_the_game_s(Leduc::new(2));
        payoffs_are_the_game_s(Leduc::new(3));
    }
}
