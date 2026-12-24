//! The focused traversal of the batched MCCFR (`Game::focus`, the multiway search's fix,
//! `docs/research/runs/s1b/multiway_fix/DESIGN.md`) and its update counts
//! (`BatchConfig::count_updates`).
//!
//! On a small game whose counts are exact: one more traversal an iteration, the focused
//! player's with the hand the game focuses on; only that hand's row learns in it (one regret
//! and one average update an iteration more), nobody else's strategy is accumulated there, the
//! player's usual traversals deal as before, and the run is the same on any number of threads.
//! Counting changes no sum.

use cfr::{Action, BatchConfig, BatchedMccfr, Game, InfoKey, Node, Solver};

/// Hands player 0 can be dealt.
const HANDS: u32 = 8;

/// Player 0 is dealt a hand (uniform), passes or bets; player 1, not seeing it, folds or
/// calls. A bet called wins 2 with the top half of the hands and loses 2 with the bottom
/// half; a bet folded to wins 1; a pass shows down for 1.
struct Guess {
    /// Player 0's hand the focused traversal deals, if any.
    focus: Option<u32>,
}

#[derive(Clone, Copy, Debug)]
struct S {
    hand: Option<u32>,
    bet: Option<u32>,
    call: Option<u32>,
    focus: bool,
}

/// Player 1's information set after player 0's action.
const AFTER: InfoKey = 100;

impl Game for Guess {
    type State = S;

    fn num_players(&self) -> usize {
        2
    }

    fn root(&self) -> S {
        S {
            hand: None,
            bet: None,
            call: None,
            focus: false,
        }
    }

    fn node(&self, s: &S) -> Node {
        match (s.hand, s.bet, s.call) {
            (None, _, _) => Node::Chance,
            (Some(_), None, _) => Node::Player(0),
            (Some(_), Some(_), None) => Node::Player(1),
            _ => Node::Terminal,
        }
    }

    fn chance_outcomes(&self, s: &S, out: &mut Vec<(Action, f64)>) {
        match (s.focus, self.focus) {
            (true, Some(h)) => out.push((h, 1.0)),
            _ => out.extend((0..HANDS).map(|h| (h, 1.0 / HANDS as f64))),
        }
    }

    fn legal_actions(&self, _: &S, out: &mut Vec<Action>) {
        out.extend([0, 1]);
    }

    fn apply(&self, s: &mut S, a: Action) {
        match (s.hand, s.bet) {
            (None, _) => s.hand = Some(a),
            (Some(_), None) => s.bet = Some(a),
            _ => s.call = Some(a),
        }
    }

    fn info_key(&self, s: &S) -> InfoKey {
        match s.bet {
            None => s.hand.unwrap() as InfoKey,
            Some(b) => AFTER + b as InfoKey,
        }
    }

    fn utility(&self, s: &S, player: usize) -> f64 {
        let top = s.hand.unwrap() >= HANDS / 2;
        let u0 = match (s.bet.unwrap(), s.call.unwrap()) {
            (1, 1) => {
                if top {
                    2.0
                } else {
                    -2.0
                }
            }
            (1, _) => 1.0,
            _ => {
                if top {
                    1.0
                } else {
                    -1.0
                }
            }
        };
        if player == 0 {
            u0
        } else {
            -u0
        }
    }

    fn focus(&self) -> Option<(usize, S)> {
        self.focus.map(|_| {
            (
                0,
                S {
                    focus: true,
                    ..self.root()
                },
            )
        })
    }

    fn focused(&self, s: &S) -> bool {
        s.focus && s.bet.is_none()
    }
}

const ITERATIONS: u64 = 640;

fn run(focus: Option<u32>, threads: usize, count: bool) -> BatchedMccfr<Guess> {
    let cfg = BatchConfig::new(3)
        .batch(64)
        .threads(threads)
        .count_updates(count);
    let mut s = BatchedMccfr::new(Guess { focus }, cfg);
    s.run(ITERATIONS);
    s
}

/// Every information set's key, sums' bits (average and current) and updates, in table order.
fn fingerprint(s: &BatchedMccfr<Guess>) -> Vec<(InfoKey, Vec<u64>, Option<[u64; 2]>)> {
    let table = s.table();
    table
        .keys()
        .iter()
        .map(|&k| {
            let (mut a, mut c) = ([0.0; 2], [0.0; 2]);
            s.average(k, &mut a);
            s.current(k, &mut c);
            let bits = a.iter().chain(&c).map(|x| x.to_bits()).collect();
            (k, bits, s.updates(k))
        })
        .collect()
}

#[test]
fn counting_changes_no_sum() {
    let plain = run(None, 1, false);
    let counted = run(None, 1, true);
    let strip = |f: Vec<(InfoKey, Vec<u64>, Option<[u64; 2]>)>| {
        f.into_iter().map(|(k, b, _)| (k, b)).collect::<Vec<_>>()
    };
    assert_eq!(strip(fingerprint(&plain)), strip(fingerprint(&counted)));
    assert_eq!(plain.nodes_touched(), counted.nodes_touched());
    assert_eq!(plain.updates(0), None, "no counts unless asked");
    // Player 1 learns at the set its traversal reaches (one an iteration) and accumulates its
    // average at both in player 0's traversals (which try both of player 0's actions).
    let [r0, a0] = counted.updates(AFTER).unwrap();
    let [r1, a1] = counted.updates(AFTER + 1).unwrap();
    assert_eq!(r0 + r1, ITERATIONS);
    assert_eq!((a0, a1), (ITERATIONS, ITERATIONS));
    // Player 0's hands: one regret update in each of its traversals (at the hand dealt), one
    // average update in each of player 1's.
    let total = |i: usize| -> u64 {
        (0..HANDS as InfoKey)
            .map(|h| counted.updates(h).unwrap()[i])
            .sum()
    };
    assert_eq!((total(0), total(1)), (ITERATIONS, ITERATIONS));
}

#[test]
fn the_focused_hand_learns_once_more_an_iteration_and_nobody_else_learns_there() {
    let h = 5;
    let without = run(None, 1, true);
    let with = run(Some(h), 1, true);
    for g in 0..HANDS {
        let [r, a] = without.updates(g as InfoKey).unwrap();
        let [rf, af] = with.updates(g as InfoKey).unwrap();
        if g == h {
            assert_eq!((rf, af), (r + ITERATIONS, a + ITERATIONS), "hand {g}");
        } else {
            // The usual traversals deal as before: the focused one comes after them.
            assert_eq!((rf, af), (r, a), "hand {g}");
        }
    }
    // Player 1's average is not accumulated in the focused traversal.
    for k in [AFTER, AFTER + 1] {
        assert_eq!(with.updates(k).unwrap()[1], ITERATIONS, "{k}");
    }
    // The focused traversal's states are counted: the deal, player 0's node, and for each of
    // its two actions player 1's node and an end, 6 an iteration.
    assert_eq!(
        with.nodes_touched(),
        without.nodes_touched() + 6 * ITERATIONS
    );
    // The focused hand is the top half's: betting wins (2 called, 1 folded to) against a
    // pass's 1, so its row learns to bet.
    let mut p = [0.0; 2];
    with.average(h as InfoKey, &mut p);
    assert!(p[1] > 0.9, "{p:?}");
}

#[test]
fn a_focused_run_is_the_same_bit_for_bit_on_any_number_of_threads() {
    let one = fingerprint(&run(Some(2), 1, true));
    for threads in [2, 3, 8] {
        assert_eq!(fingerprint(&run(Some(2), threads, true)), one, "{threads}");
    }
}
