//! The sealed week bot (`../../bot`, not a letter changed) as a [`lbr::Strategy`]: the same moves with the same chances as its server gives, without the
//! server, and a river that was solved once is kept. `examples/same.rs` asks both the same questions.
//!
//! What is kept: the solver's tree is the same for every way through it whose bets are the tree's own, so one solving answers all of them. A
//! bet of another size changes the tree and is solved anew, as in the bot. The bot lifts the weight of the hand it holds to 0.02 if it is
//! smaller, and then its solving is for that hand alone: [`Strategy::action_probs`] does the same. Asked about all hands at once
//! ([`Strategy::action_prob_for_range`]), such hands are answered from the common solving, which is not exact for them.
#![allow(dead_code)]
#[path = "../../../bot/src/bot.rs"]
pub mod bot;
#[path = "../../../bot/src/cards.rs"]
pub mod cards;
#[path = "../../../bot/src/game.rs"]
pub mod game;
#[path = "../../../bot/src/groups.rs"]
pub mod groups;
#[path = "../../../bot/src/river.rs"]
pub mod river;
#[path = "../../../bot/src/server.rs"]
pub mod server;
#[path = "../../../bot/src/table.rs"]
pub mod table;
#[path = "../../../bot/src/train.rs"]
pub mod train;

use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};

use bot::{clean, Brain, Seen, Ways, BEST};
use game::{Act, Hand, N};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};
use river::Solver;

/// How many solved rivers are kept in each of the shelves.
const KEPT: usize = 24;
const SHELVES: usize = 64;

type Key = (Vec<i32>, Vec<u8>, usize);
struct River {
    /// Weights by seat (first and second to act) and hand.
    ranges: [Vec<f32>; 2],
    solver: Solver,
}

pub struct Week {
    pub brain: Brain,
    shelves: Vec<Mutex<HashMap<Key, Arc<River>>>>,
    pub solved: AtomicU64,
    pub found: AtomicU64,
}

/// A question: the hand so far as the bot sees it.
struct Asked {
    stacks: [i32; N],
    board: Vec<u8>,
    played: Vec<Act>,
    /// As it stands now, and at the start of the river with the moves before it.
    now: Hand,
    river: Option<(Hand, usize)>,
}

/// Whether the bot's own river tree has this bet (or check, call, fold), and stays the same if it is played: `sizes` in the bot's `river.rs`.
fn own_move(h: &Hand, a: Act) -> bool {
    let Act::To(x) = a else { return true };
    let Some((min, max)) = h.raise_range() else { return false };
    let i = h.actor as usize;
    let j = (0..N).find(|&j| j != i && h.folded >> j & 1 == 0).unwrap();
    let max = max.min(h.stacks[j] + h.bets[j]).max(min);
    let pot = (h.pot() + h.max_bet - h.bets[i]) as f32;
    let left = (max - h.max_bet) as f32 / pot;
    let (f, jam): (&[f32], f32) = match h.bumps {
        0 => (&[0.33, 0.75, 1.4], 4.0),
        1 => (&[0.7], 4.0),
        2 => (&[0.7], 9.0),
        _ => (&[], 99.0),
    };
    let mut bets: Vec<i32> = f.iter().map(|f| ((h.max_bet as f32 + f * pot) as i32).max(min)).filter(|&t| (t as f32) < 0.75 * max as f32).collect();
    if left <= jam || bets.is_empty() {
        bets.push(max);
    }
    let near = |t: i32| (0.72..1.38).contains(&((t - h.max_bet) as f32 / (x - h.max_bet) as f32));
    bets.contains(&x) && bets.iter().all(|&t| t == x || !near(t))
}

fn action(h: &Hand, a: Act) -> Action {
    match a {
        Act::Fold => Action::Fold,
        Act::Call if h.to_call() > 0 => Action::Call,
        Act::Call => Action::Check,
        Act::To(x) => Action::RaiseTo(x as _),
    }
}

impl Week {
    pub fn load(groups: &str, file: &str) -> Week {
        Week { brain: Brain::load(groups, file), shelves: (0..SHELVES).map(|_| Mutex::default()).collect(), solved: AtomicU64::new(0), found: AtomicU64::new(0) }
    }

    fn asked(&self, p: &PublicState<'_>) -> Asked {
        assert!(p.num_players() == N && p.small_blind() == 50 && p.big_blind() == 100 && p.ante() == 0, "six seats, blinds 50 and 100");
        let mut stacks = [0; N];
        (0..N).for_each(|s| stacks[(s + N - p.button()) % N] = p.starting_stacks()[s] as i32);
        let mut now = Hand::new(stacks);
        let (mut played, mut river) = (vec![], None);
        for (i, m) in p.history().iter().enumerate() {
            if now.street == 3 && river.is_none() {
                river = Some((now, i));
            }
            debug_assert_eq!(now.actor as usize, (m.seat as usize + N - p.button()) % N);
            let a = match m.action {
                Action::Fold => Act::Fold,
                Action::Check | Action::Call => Act::Call,
                Action::RaiseTo(x) => Act::To(x as i32),
            };
            now.apply(a);
            played.push(a);
        }
        if now.street == 3 && river.is_none() {
            river = Some((now, played.len()));
        }
        Asked { stacks, board: p.board().to_vec(), played, now, river }
    }

    /// The solved river of this question, with this hand's weight lifted if it is asked for (1326: nobody's).
    fn river(&self, q: &Asked, lifted: usize) -> Arc<River> {
        let (start, moves) = q.river.as_ref().expect("the river");
        // The tree depends on the moves before the river, and on the river's moves up to the last bet that isn't the tree's own.
        let (mut h, mut keep) = (*start, *moves);
        for (i, &a) in q.played.iter().enumerate().skip(*moves) {
            if !own_move(&h, a) {
                keep = i + 1;
            }
            h.apply(a);
        }
        let told: Vec<i32> = q.stacks.iter().copied().chain(q.played[..keep].iter().map(|a| match a { Act::Fold => -1, Act::Call => -2, Act::To(x) => *x })).collect();
        let key = (told, q.board.clone(), lifted);
        let mut sum = 0xcbf2_9ce4_8422_2325u64;
        for x in key.0.iter().map(|&x| x as u64).chain(key.1.iter().map(|&x| x as u64)).chain([lifted as u64]) {
            sum = (sum ^ x).wrapping_mul(0x100_0000_01b3);
        }
        let shelf = &self.shelves[(sum >> 20) as usize % SHELVES];
        if let Some(had) = shelf.lock().expect("no panic").get(&key) {
            self.found.fetch_add(1, Ordering::Relaxed);
            return Arc::clone(had);
        }
        self.solved.fetch_add(1, Ordering::Relaxed);
        let first = start.actor as usize;
        let second = (0..N).find(|&j| j != first && start.folded >> j & 1 == 0).expect("two are left");
        let seats = [first, second];
        let seen = Seen { stacks: q.stacks, hole: [0, 1], board: &q.board, played: &q.played };
        let mut ranges = self.brain.ranges(&seen, *moves, seats);
        if lifted < 1326 {
            let k = usize::from(q.now.actor as usize == second);
            ranges[k][lifted] = ranges[k][lifted].max(0.02);
        }
        let board = q.board.iter().fold(0u64, |m, &c| m | 1 << c);
        let mut solver = Solver::new(&self.brain.t.eval, &self.brain.t.combos, board, start, seats, [&ranges[0], &ranges[1]], &q.played[*moves..keep]);
        solver.solve();
        let new = Arc::new(River { ranges, solver });
        let mut shelf = shelf.lock().expect("no panic");
        if shelf.len() >= KEPT {
            shelf.clear();
        }
        shelf.insert(key, Arc::clone(&new));
        new
    }

    fn two_on_the_river(&self, q: &Asked) -> bool {
        q.river.as_ref().is_some_and(|r| r.0.live().count_ones() == 2)
    }

    /// The bot's moves and their chances for one hand. `exact`: as the bot itself, also for a hand it would hardly hold here.
    fn moves(&self, q: &Asked, hole: [Card; 2], exact: bool) -> Vec<(Act, f32)> {
        if self.two_on_the_river(q) {
            let hand = self.brain.t.combos.of(hole[0], hole[1]);
            let (start, moves) = q.river.as_ref().expect("the river");
            let k = usize::from(q.now.actor != start.actor);
            let mut river = self.river(q, 1326);
            if exact && river.ranges[k][hand] < 0.02 {
                river = self.river(q, hand);
            }
            if let Some(mut v) = river.solver.answer(&q.played[*moves..], hand) {
                clean(&mut v, BEST.clean);
                return v;
            }
        }
        let seen = Seen { stacks: q.stacks, hole, board: &q.board, played: &q.played };
        self.brain.decide(&seen, Ways { river: false, ..BEST }).0
    }
}

impl Strategy for Week {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let q = self.asked(public);
        for (a, p) in self.moves(&q, hole, true) {
            if p > 0.0 {
                out.push(action(&q.now, a), p as f64);
            }
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, wanted: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let q = self.asked(public);
        for (hand, slot) in hands.iter().zip(out) {
            *slot = self.moves(&q, *hand, false).into_iter().filter(|&(a, _)| action(&q.now, a) == wanted).map(|x| x.1 as f64).sum();
        }
    }
}
