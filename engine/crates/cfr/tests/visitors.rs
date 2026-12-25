//! Players from outside at the practice table (`cfr::Visitors`): without them a run is bit for bit
//! the one it was. With them the play that comes out answers the mixture of itself and of them,
//! and they themselves learn nothing and add nothing.

mod common;

use std::collections::HashMap;
use std::sync::Arc;

use cfr::{
    best_response_value, child, expected_values, After, Game, HandGame, Mccfr, MccfrConfig, Node, Policy, Rng,
    Sampling, Sharing, Solver, Visiting, Visitors,
};
use common::run_state;
use toygames::hands::{Toy, ToyDeal};
use toygames::{Leduc, ToyCards};

type Game3 = Toy<Leduc>;

/// Somebody with a fixed and very odd way to play: each situation has one favourite, made up from
/// its number. Each of the others is one with chance `chance`, for the whole deal.
#[derive(Clone, Copy)]
struct Odd {
    chance: f64,
}

/// The chances of an odd player at a situation.
fn odd(key: u64, out: &mut [f64]) {
    let n = out.len();
    out.fill(0.2 / n as f64);
    out[(key.wrapping_mul(0x9E37_79B9_7F4A_7C15) >> 40) as usize % n] += 0.8;
}

impl<G: ToyCards + 'static> Visitors<Toy<G>> for Odd {
    fn visiting(&self) -> Box<dyn Visiting<Toy<G>>> {
        Box::new(*self)
    }
}

impl<G: ToyCards> Visiting<Toy<G>> for Odd {
    fn sit(&mut self, game: &Toy<G>, deal: &ToyDeal, player: usize, rng: &mut Rng) -> u16 {
        assert_eq!(deal.others()[player], u8::MAX);
        let mut seats = 0;
        // Nobody at all: not one number is drawn.
        if self.chance > 0.0 {
            for seat in 0..game.num_players() {
                seats |= ((rng.next_f64() < self.chance) as u16) << seat;
            }
        }
        seats
    }

    fn act(&mut self, game: &Toy<G>, deal: &ToyDeal, path: &[u8], id: u32, rng: &mut Rng) -> usize {
        // The path leads here.
        let end = path.iter().fold(After::Point(game.first()), |at, &a| match at {
            After::Point(id) => game.after(id, a as usize),
            After::End(_) => panic!("the hand was over"),
        });
        assert_eq!(end, After::Point(id), "{path:?}");
        let p = game.point(id);
        let bucket = game.other_bucket(deal, p.seat as usize, p.round as usize);
        let groups = game.layout().groups() as u64;
        let mut probs = vec![0.0; p.actions as usize];
        odd(bucket as u64 * groups + id as u64, &mut probs);
        rng.sample(&probs)
    }
}

fn config(seed: u64) -> MccfrConfig {
    MccfrConfig::new(Sampling::EveryHand, seed)
}

fn solver(players: usize, cfg: MccfrConfig, chance: Option<f64>) -> Mccfr<Game3> {
    let game = Toy::new(Leduc::new(players));
    let layout = game.layout();
    let mut s = Mccfr::every_hand(game, cfg, layout);
    if let Some(chance) = chance {
        s.set_visitors(Some(Arc::new(Odd { chance })));
    }
    s
}

#[test]
fn without_them_a_run_is_the_same_bit_for_bit() {
    let real = config(9).compact(1_000.0).regret_floor(-300.0).linear(500, 5_000);
    for cfg in [config(9), real, real.hands_per_deal(2)] {
        let mut never = solver(3, cfg, None);
        never.run(4_000);
        let mut off = solver(3, cfg, None);
        off.run(2_000);
        off.set_visitors(None);
        off.run(2_000);
        assert_eq!(run_state(&never), run_state(&off));
        // The door is open and nobody comes.
        let mut empty = solver(3, cfg, Some(0.0));
        empty.run(4_000);
        assert_eq!(run_state(&never), run_state(&empty));
        // With them a seed still gives one run.
        let mut on = solver(3, cfg, Some(0.2));
        on.run(4_000);
        assert_ne!(run_state(&never), run_state(&on));
        let mut again = solver(3, cfg, Some(0.2));
        (0..4).for_each(|_| again.run(1_000));
        assert_eq!(run_state(&on), run_state(&again));
    }
}

/// Two players, one of whom plays a policy and the other another.
struct Seats<'a>([&'a dyn Policy; 2], &'a Game3);

impl Policy for Seats<'_> {
    fn action_probs(&self, key: u64, out: &mut [f64]) {
        let groups = self.1.layout().groups() as u64;
        let seat = self.1.point((key % groups) as u32).seat as usize;
        self.0[seat].action_probs(key, out)
    }
}

struct AnOdd;

impl Policy for AnOdd {
    fn action_probs(&self, key: u64, out: &mut [f64]) {
        odd(key, out)
    }
}

/// The policy of somebody who is odd with chance `chance` for a whole hand and plays `ours`
/// otherwise: at each situation the two by how likely each of them gets there.
struct Mixture(HashMap<u64, Vec<f64>>);

impl Mixture {
    fn new(game: &Game3, ours: &dyn Policy, chance: f64) -> Mixture {
        let mut m = Mixture(HashMap::new());
        m.walk(game, ours, &game.root(), [[1.0 - chance, chance]; 2]);
        m
    }

    fn walk(&mut self, game: &Game3, ours: &dyn Policy, s: &<Game3 as Game>::State, ways: [[f64; 2]; 2]) {
        match game.node(s) {
            Node::Terminal => {}
            Node::Chance => {
                let mut outcomes = Vec::new();
                game.chance_outcomes(s, &mut outcomes);
                outcomes.iter().for_each(|&(a, _)| self.walk(game, ours, &child(game, s, a), ways));
            }
            Node::Player(p) => {
                let (mut actions, key) = (Vec::new(), game.info_key(s));
                game.legal_actions(s, &mut actions);
                let mut each = [vec![0.0; actions.len()], vec![0.0; actions.len()]];
                ours.action_probs(key, &mut each[0]);
                odd(key, &mut each[1]);
                let all = ways[p][0] + ways[p][1];
                let mixed = |i: usize| (ways[p][0] * each[0][i] + ways[p][1] * each[1][i]) / all;
                self.0.entry(key).or_insert_with(|| (0..actions.len()).map(mixed).collect());
                for (i, &a) in actions.iter().enumerate() {
                    let mut next = ways;
                    (0..2).for_each(|k| next[p][k] *= each[k][i]);
                    self.walk(game, ours, &child(game, s, a), next);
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

/// What both players together could still win by answering the mixture perfectly.
fn left(game: &Game3, ours: &dyn Policy, chance: f64) -> f64 {
    let them = Mixture::new(game, ours, chance);
    let gap = |me: usize| {
        let mut seats: [&dyn Policy; 2] = [&them, &them];
        seats[me] = ours;
        best_response_value(game, &them, me) - expected_values(game, &Seats(seats, game))[me]
    };
    gap(0) + gap(1)
}

/// Its answer is the restricted Nash response: the best one against a player who is odd with
/// that chance and plays the answer itself otherwise. In both number formats, with some of the
/// hands a deal, on one thread and on four that keep copies.
#[test]
fn the_play_answers_the_mixture() {
    let chance = 0.3;
    let compact = config(1).compact(1_000.0);
    let mut alone = solver(2, config(1), None);
    alone.run(200_000);
    let before = left(alone.game(), &alone.average_policy(), chance);
    for (cfg, copies) in [(config(1), false), (compact.hands_per_deal(2), false), (compact.threads(4), true)] {
        let mut s = solver(2, cfg, Some(chance));
        if copies {
            s.set_sharing(Sharing { patient: true, merge_every: 8 });
        }
        s.run(200_000);
        let after = left(s.game(), &s.average_policy(), chance);
        println!("left to win: {before:.3} by the play that never met them, {after:.3} by the one that did");
        assert!(before > 0.3 && after < 0.12, "{before} and {after}");
        // And it wins more from them.
        let wins = |ours: &dyn Policy| -> f64 {
            let game = alone.game();
            (0..2).map(|me| expected_values(game, &Seats(if me == 0 { [ours, &AnOdd] } else { [&AnOdd, ours] }, game))[me]).sum()
        };
        let (b, a) = (wins(&alone.average_policy()), wins(&s.average_policy()));
        println!("won from them: {b:.3} and {a:.3}");
        assert!(a > b + 0.1);
    }
}

/// Where all the others are visitors nobody else decides anything, so the average stays empty.
#[test]
fn they_add_nothing_to_the_average() {
    let mut s = solver(3, config(3), Some(1.0));
    s.run(2_000);
    let groups = s.dense_layout().unwrap().groups();
    let (mut sums, mut learned) = (0.0, 0);
    s.for_each_dense_set(0..groups, |_, r, x| {
        sums += x.iter().sum::<f64>();
        learned += r.iter().any(|&r| r != 0.0) as usize;
    });
    assert_eq!(sums, 0.0);
    assert!(learned > 100, "{learned} situations of ours learned");
}

#[test]
#[should_panic(expected = "only every-hand runs have visitors")]
fn todays_trainer_refuses_them() {
    let game = Toy::new(Leduc::new(2));
    let layout = game.layout();
    let mut s = Mccfr::dense(game, MccfrConfig::new(Sampling::External, 1), layout);
    s.set_visitors(Some(Arc::new(Odd { chance: 0.1 })));
}
