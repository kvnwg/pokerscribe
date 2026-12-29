//! The review of the weak seats (docs/research/runs/trainer_hands/weak_seats/REVIEW.md), in Leduc,
//! where the best answer can be computed exactly.
//!
//! 1. Weak players whose moves give their hands away: does the every-hand trainer find the best
//!    answer to the mixture of them and of itself, with two players and with three?
//! 2. Is that the restricted Nash response? Both forms are solved exactly (full-width CFR) and
//!    compared: what they win from the weak player and what a perfect attacker wins from them.
//!
//! Copy into engine/crates/cfr/tests of a tree with the weak seats and run
//! `cargo test --release -p cfr --test review_weak_seats -- --nocapture`.

use std::collections::HashMap;
use std::sync::Arc;

use cfr::{
    best_response_value, child, expected_values, exploitability, Action, Cfr, Game, HandGame, InfoKey, Mccfr,
    MccfrConfig, Node, Policy, Rng, Sampling, Sharing, Solver, Variant, Visiting, Visitors,
};
use toygames::hands::{Toy, ToyDeal};
use toygames::{Leduc, LeducState};

const FOLD: Action = 0;
const CALL: Action = 1;
const RAISE: Action = 2;

#[derive(Clone, Copy, Debug, PartialEq)]
enum Weak {
    /// Bets and raises with the best rank or a pair and with nothing else, folds the rest to any bet.
    Honest,
    /// Never folds and never raises.
    Station,
}

impl Weak {
    fn plays(self, players: usize, s: &LeducState) -> Action {
        let card = s.private_card(s.current());
        let good = card as usize / 2 == players || s.public_card().is_some_and(|b| b / 2 == card / 2);
        let mut legal = Vec::new();
        Leduc::new(players).legal_actions(s, &mut legal);
        match self {
            Weak::Station => CALL,
            Weak::Honest if good => if legal.contains(&RAISE) { RAISE } else { CALL },
            Weak::Honest => if legal.contains(&FOLD) { FOLD } else { CALL },
        }
    }
    fn probs(self, players: usize, s: &LeducState, legal: &[Action]) -> Vec<f64> {
        let a = self.plays(players, s);
        legal.iter().map(|&x| (x == a) as u8 as f64).collect()
    }
}

// ---- the trainer under review ----

#[derive(Clone, Copy)]
struct Guests {
    weak: Weak,
    chance: f64,
}

impl Visitors<Toy<Leduc>> for Guests {
    fn visiting(&self) -> Box<dyn Visiting<Toy<Leduc>>> {
        Box::new(*self)
    }
}

impl Visiting<Toy<Leduc>> for Guests {
    fn sit(&mut self, game: &Toy<Leduc>, _: &ToyDeal, player: usize, rng: &mut Rng) -> u16 {
        (0..game.num_players()).filter(|&q| q != player).fold(0, |m, q| m | ((rng.next_f64() < self.chance) as u16) << q)
    }
    fn act(&mut self, game: &Toy<Leduc>, deal: &ToyDeal, path: &[u8], id: u32, _: &mut Rng) -> usize {
        // The hand played out with the deal's own cards, as the bridge does it.
        let cards: Vec<u8> = deal.others().iter().map(|&c| if c == u8::MAX { deal.hands()[0] } else { c }).collect();
        let mut s = game.dealt(&cards);
        let mut legal = Vec::new();
        for &a in path {
            if game.inner.node(&s) == Node::Chance {
                game.inner.apply(&mut s, deal.public().unwrap() as Action);
            }
            legal.clear();
            game.inner.legal_actions(&s, &mut legal);
            game.inner.apply(&mut s, legal[a as usize]);
        }
        if game.inner.node(&s) == Node::Chance {
            game.inner.apply(&mut s, deal.public().unwrap() as Action);
        }
        assert_eq!(s.current(), game.point(id).seat as usize);
        legal.clear();
        game.inner.legal_actions(&s, &mut legal);
        let a = self.weak.plays(game.num_players(), &s);
        legal.iter().position(|&x| x == a).unwrap()
    }
}

/// Somebody who is weak with chance `chance` for a whole hand and plays `ours` otherwise.
struct Mixture(HashMap<u64, Vec<f64>>);

impl Mixture {
    fn new(game: &Toy<Leduc>, ours: &dyn Policy, weak: Weak, chance: f64) -> Mixture {
        let mut m = Mixture(HashMap::new());
        m.walk(game, ours, weak, &game.root(), [[1.0 - chance, chance]; 3]);
        m
    }
    fn walk(&mut self, game: &Toy<Leduc>, ours: &dyn Policy, weak: Weak, s: &LeducState, ways: [[f64; 2]; 3]) {
        match game.node(s) {
            Node::Terminal => {}
            Node::Chance => {
                let mut out = Vec::new();
                game.chance_outcomes(s, &mut out);
                out.iter().for_each(|&(a, _)| self.walk(game, ours, weak, &child(game, s, a), ways));
            }
            Node::Player(p) => {
                let (mut legal, key) = (Vec::new(), game.info_key(s));
                game.legal_actions(s, &mut legal);
                let mut own = vec![0.0; legal.len()];
                ours.action_probs(key, &mut own);
                let its = weak.probs(game.num_players(), s, &legal);
                let all = ways[p][0] + ways[p][1];
                let mixed = |i: usize| if all > 0.0 { (ways[p][0] * own[i] + ways[p][1] * its[i]) / all } else { own[i] };
                self.0.entry(key).or_insert_with(|| (0..legal.len()).map(mixed).collect());
                for (i, &a) in legal.iter().enumerate() {
                    let mut next = ways;
                    next[p] = [ways[p][0] * own[i], ways[p][1] * its[i]];
                    self.walk(game, ours, weak, &child(game, s, a), next);
                }
            }
        }
    }
}

impl Policy for Mixture {
    fn action_probs(&self, key: u64, out: &mut [f64]) {
        out.copy_from_slice(&self.0[&key])
    }
}

/// `ours` in seat `me`, `them` in the others.
struct Table<'a>(&'a Toy<Leduc>, &'a dyn Policy, &'a dyn Policy, usize);

impl Policy for Table<'_> {
    fn action_probs(&self, key: u64, out: &mut [f64]) {
        let id = (key % self.0.layout().groups() as u64) as u32;
        let who = if self.0.point(id).seat as usize == self.3 { self.1 } else { self.2 };
        who.action_probs(key, out)
    }
}

/// For each seat what `ours` wins there against the mixture, and what a perfect answer wins.
fn seats(game: &Toy<Leduc>, ours: &dyn Policy, weak: Weak, chance: f64) -> Vec<[f64; 2]> {
    let them = Mixture::new(game, ours, weak, chance);
    (0..game.num_players())
        .map(|me| [expected_values(game, &Table(game, ours, &them, me))[me], best_response_value(game, &them, me)])
        .collect()
}

#[test]
fn a_hand_behind_every_move() {
    for (players, rounds, most) in [(2usize, 400_000u64, 0.06), (3, 300_000, 0.12)] {
        for weak in [Weak::Honest, Weak::Station] {
            for chance in [0.0, 0.1, 0.6] {
                let cfg = MccfrConfig::new(Sampling::EveryHand, 11);
                let compact = cfg.compact(1_000.0);
                for (name, cfg, copies) in [("all hands", cfg, false), ("2 hands, compact, 4 threads", compact.hands_per_deal(2).threads(4), true)] {
                    let game = Toy::new(Leduc::new(players));
                    let layout = game.layout();
                    let mut s = Mccfr::every_hand(game, cfg, layout);
                    s.set_visitors(Some(Arc::new(Guests { weak, chance })));
                    if copies {
                        s.set_sharing(Sharing { patient: true, merge_every: 8 });
                    }
                    s.run(rounds);
                    let ours = s.average_policy();
                    let each = seats(s.game(), &ours, weak, chance);
                    let left: Vec<f64> = each.iter().map(|x| x[1] - x[0]).collect();
                    println!("{players} players, {weak:?} with chance {chance}, {name}: a perfect answer wins {left:.4?} chips more, by seat");
                    assert!(left.iter().all(|&x| x < most), "{left:?}");
                }
            }
        }
    }
}

// ---- both forms, solved exactly ----

/// Leduc for two where each seat is the weak player with its own chance, drawn first and told to nobody.
#[derive(Clone, Copy)]
struct Typed {
    weak: Weak,
    chance: [f64; 2],
}

#[derive(Clone, Copy)]
struct TypedState {
    s: LeducState,
    kind: [Option<bool>; 2],
}

const TWO: fn() -> Leduc = || Leduc::new(2);

impl Game for Typed {
    type State = TypedState;
    fn num_players(&self) -> usize {
        2
    }
    fn root(&self) -> TypedState {
        TypedState { s: TWO().root(), kind: [None; 2] }
    }
    fn node(&self, x: &TypedState) -> Node {
        if x.kind.contains(&None) {
            return Node::Chance;
        }
        match TWO().node(&x.s) {
            Node::Player(p) if x.kind[p] == Some(true) => Node::Chance,
            n => n,
        }
    }
    fn chance_outcomes(&self, x: &TypedState, out: &mut Vec<(Action, f64)>) {
        if let Some(p) = x.kind.iter().position(|k| k.is_none()) {
            let c = self.chance[p];
            out.extend([(0, 1.0 - c), (1, c)].into_iter().filter(|o| o.1 > 0.0));
        } else if TWO().node(&x.s) == Node::Chance {
            TWO().chance_outcomes(&x.s, out);
        } else {
            out.push((self.weak.plays(2, &x.s), 1.0));
        }
    }
    fn legal_actions(&self, x: &TypedState, out: &mut Vec<Action>) {
        TWO().legal_actions(&x.s, out)
    }
    fn apply(&self, x: &mut TypedState, a: Action) {
        match x.kind.iter().position(|k| k.is_none()) {
            Some(p) => x.kind[p] = Some(a == 1),
            None => TWO().apply(&mut x.s, a),
        }
    }
    fn info_key(&self, x: &TypedState) -> InfoKey {
        TWO().info_key(&x.s)
    }
    fn utility(&self, x: &TypedState, player: usize) -> f64 {
        TWO().utility(&x.s, player)
    }
}

/// A strategy for both seats of Leduc.
struct Both(HashMap<u64, Vec<f64>>);

impl Policy for Both {
    fn action_probs(&self, key: u64, out: &mut [f64]) {
        out.copy_from_slice(&self.0[&key])
    }
}

/// Takes the strategy of `seat` out of `p`.
fn take(p: &dyn Policy, seat: usize, into: &mut Both, s: &LeducState) {
    let g = TWO();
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

fn solve(weak: Weak, chance: [f64; 2]) -> cfr::TabularPolicy {
    let mut s = Cfr::new(Typed { weak, chance }, Variant::DCFR);
    (0..3_000).for_each(|_| s.iterate());
    s.average_policy()
}

/// What `ours` wins a hand from the weak player, over both seats.
fn wins(ours: &Both, weak: Weak) -> f64 {
    (0..2)
        .map(|me| {
            let mut chance = [1.0; 2];
            chance[me] = 0.0;
            expected_values(&Typed { weak, chance }, ours)[me] / 2.0
        })
        .sum()
}

#[test]
fn against_the_restricted_nash_response() {
    for weak in [Weak::Honest, Weak::Station] {
        println!("{weak:?}: chance | as built: won from it, lost to a perfect attacker | restricted Nash response: the same two");
        for p in [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7] {
            let mut built = Both(HashMap::new());
            let one = solve(weak, [p, p]);
            (0..2).for_each(|seat| take(&one, seat, &mut built, &TWO().root()));
            let mut nash = Both(HashMap::new());
            take(&solve(weak, [0.0, p]), 0, &mut nash, &TWO().root());
            take(&solve(weak, [p, 0.0]), 1, &mut nash, &TWO().root());
            let x = [&built, &nash].map(|o| [wins(o, weak), exploitability(&TWO(), o)]);
            println!("{p:.2} | {:.4} {:.4} | {:.4} {:.4}", x[0][0], x[0][1], x[1][0], x[1][1]);
        }
    }
}

// ---- three players: the form as built, and one with a second set of numbers for the free opponents ----

/// Leduc with a mode drawn first. As built (`two` false): each seat plays our strategy or is weak, with chance `chance` each.
/// With two sets of numbers: half the time one seat learns our strategy and each other seat is weak or a free opponent; half the
/// time one seat learns the free opponents' strategy and everybody else plays ours. With two players that is the restricted Nash response.
#[derive(Clone, Copy)]
struct Roles {
    players: usize,
    weak: Weak,
    chance: f64,
    two: bool,
}

#[derive(Clone, Copy, PartialEq)]
enum Role {
    Ours,
    Free,
    Weak,
}

#[derive(Clone, Copy)]
struct RolesState {
    s: LeducState,
    /// The seat that learns and whether it is ours; `None` before the draw.
    learns: Option<(usize, bool)>,
    roles: [Option<Role>; 3],
}

impl Roles {
    fn open(&self, x: &RolesState) -> Option<usize> {
        x.roles[..self.players].iter().position(|r| r.is_none())
    }
}

impl Game for Roles {
    type State = RolesState;
    fn num_players(&self) -> usize {
        self.players
    }
    fn root(&self) -> RolesState {
        RolesState { s: Leduc::new(self.players).root(), learns: None, roles: [None; 3] }
    }
    fn node(&self, x: &RolesState) -> Node {
        if x.learns.is_none() || self.open(x).is_some() {
            return Node::Chance;
        }
        match Leduc::new(self.players).node(&x.s) {
            Node::Player(p) if x.roles[p] == Some(Role::Weak) => Node::Chance,
            n => n,
        }
    }
    fn chance_outcomes(&self, x: &RolesState, out: &mut Vec<(Action, f64)>) {
        let n = self.players;
        if x.learns.is_none() {
            let modes = if self.two { 2 * n } else { n };
            out.extend((0..modes).map(|m| (m as Action, 1.0 / modes as f64)));
        } else if self.open(x).is_some() {
            out.extend([(0, 1.0 - self.chance), (1, self.chance)]);
        } else if Leduc::new(n).node(&x.s) == Node::Chance {
            Leduc::new(n).chance_outcomes(&x.s, out);
        } else {
            out.push((self.weak.plays(n, &x.s), 1.0));
        }
    }
    fn legal_actions(&self, x: &RolesState, out: &mut Vec<Action>) {
        Leduc::new(self.players).legal_actions(&x.s, out)
    }
    fn apply(&self, x: &mut RolesState, a: Action) {
        let (n, a_) = (self.players, a as usize);
        if x.learns.is_none() {
            let (seat, ours) = (a_ % n, a_ < n);
            x.learns = Some((seat, ours));
            x.roles[seat] = Some(if ours { Role::Ours } else { Role::Free });
            if !ours {
                (0..n).filter(|&q| q != seat).for_each(|q| x.roles[q] = Some(Role::Ours));
            }
        } else if let Some(q) = self.open(x) {
            x.roles[q] = Some(if a == 1 { Role::Weak } else if self.two { Role::Free } else { Role::Ours });
        } else {
            Leduc::new(n).apply(&mut x.s, a);
        }
    }
    fn info_key(&self, x: &RolesState) -> InfoKey {
        let free = x.roles[x.s.current()] == Some(Role::Free);
        Leduc::new(self.players).info_key(&x.s) | (free as u64) << 63
    }
    fn utility(&self, x: &RolesState, player: usize) -> f64 {
        // Only the seat that learns wants anything. The others get nothing, so that nothing moves them.
        if x.learns.unwrap().0 == player { Leduc::new(self.players).utility(&x.s, player) } else { 0.0 }
    }
}

/// One policy in seat `me` of Leduc, another in the others'. By the seat in the state, so it is walked here.
fn seat_value(players: usize, me: usize, mine: &dyn Policy, theirs: &dyn Policy, weak: Option<Weak>, s: &LeducState) -> f64 {
    let g = Leduc::new(players);
    match g.node(s) {
        Node::Terminal => g.utility(s, me),
        Node::Chance => {
            let mut out = Vec::new();
            g.chance_outcomes(s, &mut out);
            out.iter().map(|&(a, p)| p * seat_value(players, me, mine, theirs, weak, &child(&g, s, a))).sum()
        }
        Node::Player(q) => {
            let mut legal = Vec::new();
            g.legal_actions(s, &mut legal);
            let mut x = vec![0.0; legal.len()];
            match (q == me, weak) {
                (true, _) => mine.action_probs(g.info_key(s), &mut x),
                (_, Some(w)) => x = w.probs(players, s, &legal),
                _ => theirs.action_probs(g.info_key(s), &mut x),
            }
            legal.iter().zip(&x).filter(|y| *y.1 > 0.0).map(|(&a, &p)| p * seat_value(players, me, mine, theirs, weak, &child(&g, s, a))).sum()
        }
    }
}

#[test]
#[ignore = "about ten minutes"]
fn a_second_set_of_numbers() {
    let rounds: u64 = std::env::var("ROUNDS").map_or(6_000_000, |x| x.parse().unwrap());
    for players in [2usize, 3] {
        let train = |weak, chance, two, seed| {
            let mut s = Mccfr::new(Roles { players, weak, chance, two }, MccfrConfig::new(Sampling::External, seed).threads(4));
            s.run(rounds);
            s.average_policy()
        };
        let base = train(Weak::Honest, 0.0, false, 5);
        let root = Leduc::new(players).root();
        let line = |name: &str, weak: Weak, ours: &dyn Policy| {
            let mean = |f: &dyn Fn(usize) -> f64| (0..players).map(f).sum::<f64>() / players as f64;
            println!(
                "{players} players, {weak:?}, {name}: wins {:+.4} from weak players only, {:+.4} alone among those who never met any; a perfect attacker alone among it wins {:+.4}",
                mean(&|me| seat_value(players, me, ours, ours, Some(weak), &root)),
                mean(&|me| seat_value(players, me, ours, &base, None, &root)),
                mean(&|me| best_response_value(&Leduc::new(players), ours, me)),
            );
        };
        for weak in [Weak::Honest, Weak::Station] {
            line("never met any", weak, &base);
            for chance in [0.1, 0.3] {
                line(&format!("as built, {chance}"), weak, &train(weak, chance, false, 6));
                line(&format!("two sets, {chance}"), weak, &train(weak, chance, true, 7));
            }
        }
    }
}
