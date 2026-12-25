//! Weak players of Leduc who sit at the practice table (`cfr::Visitors`), and what is won from
//! them and by a perfect attacker, computed exactly.

use std::collections::HashMap;

use cfr::{
    best_response_value, child, expected_values, exploitability, Action, Cfr, Game, HandGame, InfoKey, Node, Policy,
    Rng, Solver, Variant, Visiting, Visitors,
};
use toygames::hands::{Toy, ToyDeal};
use toygames::{Leduc, LeducState};

const FOLD: Action = 0;
const CALL: Action = 1;
const RAISE: Action = 2;

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Weak {
    /// Bets and raises with the best rank or a pair and with nothing else, folds the rest to any bet.
    Honest,
    /// Never folds and never raises.
    Station,
}

impl Weak {
    pub fn plays(self, players: usize, s: &LeducState) -> Action {
        let card = s.private_card(s.current());
        let good = card as usize / 2 == players || s.public_card().is_some_and(|b| b / 2 == card / 2);
        let mut legal = Vec::new();
        Leduc::new(players).legal_actions(s, &mut legal);
        match self {
            Weak::Station => CALL,
            Weak::Honest if good && legal.contains(&RAISE) => RAISE,
            Weak::Honest if !good && legal.contains(&FOLD) => FOLD,
            Weak::Honest => CALL,
        }
    }
}

/// Each of the others is `weak` with chance `chance`, for the whole deal.
#[derive(Clone, Copy)]
pub struct Guests {
    pub weak: Weak,
    pub chance: f64,
}

impl Visitors<Toy<Leduc>> for Guests {
    fn visiting(&self) -> Box<dyn Visiting<Toy<Leduc>>> {
        Box::new(*self)
    }

    fn mark(&self) -> u64 {
        self.chance.to_bits() ^ self.weak as u64
    }
}

impl Visiting<Toy<Leduc>> for Guests {
    fn sit(&mut self, game: &Toy<Leduc>, _: &ToyDeal, player: usize, rng: &mut Rng) -> u16 {
        let others = (0..game.num_players()).filter(|&q| q != player && self.chance > 0.0);
        others.fold(0, |seats, q| seats | ((rng.next_f64() < self.chance) as u16) << q)
    }

    /// The hand played out with the deal's own cards.
    fn act(&mut self, game: &Toy<Leduc>, deal: &ToyDeal, path: &[u8], id: u32, _: &mut Rng) -> usize {
        let card = |&c: &u8| if c == u8::MAX { deal.hands()[0] } else { c };
        let cards: Vec<u8> = deal.others().iter().map(card).collect();
        let (mut s, mut legal) = (game.dealt(&cards), Vec::new());
        let public = |s: &mut LeducState| {
            if game.inner.node(s) == Node::Chance {
                game.inner.apply(s, deal.public().unwrap() as Action);
            }
        };
        for &a in path {
            public(&mut s);
            legal.clear();
            game.inner.legal_actions(&s, &mut legal);
            game.inner.apply(&mut s, legal[a as usize]);
        }
        public(&mut s);
        assert_eq!(s.current(), game.point(id).seat as usize);
        legal.clear();
        game.inner.legal_actions(&s, &mut legal);
        let a = self.weak.plays(game.num_players(), &s);
        legal.iter().position(|&x| x == a).unwrap()
    }
}

/// Leduc for two where each seat is the weak player with its own chance, drawn first and told
/// to nobody.
#[derive(Clone, Copy)]
struct Typed {
    weak: Weak,
    chance: [f64; 2],
}

#[derive(Clone, Copy)]
struct TypedState {
    s: LeducState,
    weak: [Option<bool>; 2],
}

pub fn two() -> Leduc {
    Leduc::new(2)
}

impl Game for Typed {
    type State = TypedState;

    fn num_players(&self) -> usize {
        2
    }

    fn root(&self) -> TypedState {
        TypedState { s: two().root(), weak: [None; 2] }
    }

    fn node(&self, x: &TypedState) -> Node {
        if x.weak.contains(&None) {
            return Node::Chance;
        }
        match two().node(&x.s) {
            Node::Player(p) if x.weak[p] == Some(true) => Node::Chance,
            n => n,
        }
    }

    fn chance_outcomes(&self, x: &TypedState, out: &mut Vec<(Action, f64)>) {
        if let Some(p) = x.weak.iter().position(|k| k.is_none()) {
            let c = self.chance[p];
            out.extend([(0, 1.0 - c), (1, c)].into_iter().filter(|o| o.1 > 0.0));
        } else if two().node(&x.s) == Node::Chance {
            two().chance_outcomes(&x.s, out);
        } else {
            out.push((self.weak.plays(2, &x.s), 1.0));
        }
    }

    fn legal_actions(&self, x: &TypedState, out: &mut Vec<Action>) {
        two().legal_actions(&x.s, out)
    }

    fn apply(&self, x: &mut TypedState, a: Action) {
        match x.weak.iter().position(|k| k.is_none()) {
            Some(p) => x.weak[p] = Some(a == 1),
            None => two().apply(&mut x.s, a),
        }
    }

    fn info_key(&self, x: &TypedState) -> InfoKey {
        two().info_key(&x.s)
    }

    fn utility(&self, x: &TypedState, player: usize) -> f64 {
        two().utility(&x.s, player)
    }
}

/// A strategy for both seats of Leduc.
pub struct Both(HashMap<u64, Vec<f64>>);

impl Policy for Both {
    fn action_probs(&self, key: u64, out: &mut [f64]) {
        out.copy_from_slice(&self.0[&key])
    }
}

/// What a trainer on `game` plays by its own keys, as a strategy of Leduc.
pub fn in_leduc(game: &Toy<Leduc>, play: &dyn Policy) -> Both {
    let mut both = Both(HashMap::new());
    translate(game, play, &mut both, &game.root());
    both
}

fn translate(game: &Toy<Leduc>, play: &dyn Policy, into: &mut Both, s: &LeducState) {
    let mut next = Vec::new();
    match game.node(s) {
        Node::Terminal => return,
        Node::Chance => {
            let mut out = Vec::new();
            game.chance_outcomes(s, &mut out);
            next.extend(out.iter().map(|x| x.0));
        }
        Node::Player(_) => {
            game.legal_actions(s, &mut next);
            into.0.entry(game.inner.info_key(s)).or_insert_with(|| {
                let mut x = vec![0.0; next.len()];
                play.action_probs(game.info_key(s), &mut x);
                x
            });
        }
    }
    next.iter().for_each(|&a| translate(game, play, into, &child(game, s, a)));
}

/// Takes the strategy of `seat` out of `p`.
fn take(p: &dyn Policy, seat: usize, into: &mut Both, s: &LeducState) {
    let g = two();
    match g.node(s) {
        Node::Terminal => {}
        Node::Chance => {
            let mut out = Vec::new();
            g.chance_outcomes(s, &mut out);
            out.iter().for_each(|&(a, _)| take(p, seat, into, &child(&g, s, a)));
        }
        Node::Player(q) => {
            let mut legal = Vec::new();
            g.legal_actions(s, &mut legal);
            if q == seat {
                let mut x = vec![0.0; legal.len()];
                p.action_probs(g.info_key(s), &mut x);
                into.0.insert(g.info_key(s), x);
            }
            legal.iter().for_each(|&a| take(p, seat, into, &child(&g, s, a)));
        }
    }
}

/// The restricted Nash response of two-player Leduc for both seats: each plays against somebody
/// who is `weak` with chance `chance` and otherwise free to answer it. Solved over the whole tree.
pub fn restricted_nash_response(weak: Weak, chance: f64) -> Both {
    let mut both = Both(HashMap::new());
    for seat in 0..2 {
        let mut chances = [chance; 2];
        chances[seat] = 0.0;
        let mut s = Cfr::new(Typed { weak, chance: chances }, Variant::DCFR);
        (0..2_000).for_each(|_| s.iterate());
        take(&s.average_policy(), seat, &mut both, &two().root());
    }
    both
}

/// What `ours` wins a hand from the weak player, over both seats of two-player Leduc.
pub fn wins(ours: &dyn Policy, weak: Weak) -> f64 {
    let from = |me: usize| {
        let mut chance = [1.0; 2];
        chance[me] = 0.0;
        expected_values(&Typed { weak, chance }, ours)[me] / 2.0
    };
    from(0) + from(1)
}

/// What a perfect attacker wins a hand from `ours`, over both seats of two-player Leduc.
pub fn loses(ours: &dyn Policy) -> f64 {
    exploitability(&two(), ours)
}

/// What the restricted Nash response makes as large as it can be.
pub fn worth(ours: &dyn Policy, weak: Weak, chance: f64) -> f64 {
    chance * wins(ours, weak) - (1.0 - chance) * loses(ours)
}

/// The mean over the seats of what one seat of `ours` wins from others who are all weak.
pub fn wins_from_all(players: usize, ours: &dyn Policy, weak: Weak) -> f64 {
    let g = Leduc::new(players);
    (0..players).map(|me| seat_wins(&g, me, ours, weak, &g.root())).sum::<f64>() / players as f64
}

fn seat_wins(g: &Leduc, me: usize, ours: &dyn Policy, weak: Weak, s: &LeducState) -> f64 {
    match g.node(s) {
        Node::Terminal => g.utility(s, me),
        Node::Chance => {
            let mut out = Vec::new();
            g.chance_outcomes(s, &mut out);
            out.iter().map(|&(a, p)| p * seat_wins(g, me, ours, weak, &child(g, s, a))).sum()
        }
        Node::Player(q) if q == me => {
            let mut legal = Vec::new();
            g.legal_actions(s, &mut legal);
            let mut x = vec![0.0; legal.len()];
            ours.action_probs(g.info_key(s), &mut x);
            let each = legal.iter().zip(&x).filter(|y| *y.1 > 0.0);
            each.map(|(&a, &p)| p * seat_wins(g, me, ours, weak, &child(g, s, a))).sum()
        }
        Node::Player(_) => seat_wins(g, me, ours, weak, &child(g, s, weak.plays(g.num_players(), s))),
    }
}

/// The mean over the seats of what a perfect attacker wins there, alone among `ours`.
pub fn attacker_wins(players: usize, ours: &dyn Policy) -> f64 {
    let g = Leduc::new(players);
    (0..players).map(|me| best_response_value(&g, ours, me)).sum::<f64>() / players as f64
}
