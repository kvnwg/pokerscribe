//! The every-hand traversal ([`Sampling::EveryHand`]): external sampling that updates every
//! hand the traversing player could hold, not only the one it was dealt.
//!
//! Today's traversal ([`Sampling::External`]) deals every player a hand and the board, tries
//! every action of one player and samples one action of the others. This one deals the
//! *other* players' hands and the board, samples the others' actions in the same way, and
//! then works out the value of every action for all the hands the traversing player could
//! hold with those cards out. The others' sampled actions don't depend on that player's
//! hand, so each hand gets the very update a traversal with that hand dealt would have given
//! it; the update of an information set is the sum over its hands. The game, the regrets, the
//! strategy sums (added at the others' decision points, weight 1) and the average strategy
//! are the same. What changes is how much is learned from one sample of the cards.
//!
//! **Some of the hands** ([`MccfrConfig::hands_per_deal`](crate::MccfrConfig)): a traversal then
//! draws that many of the hands and updates only those. Each hand is as likely as any other, so
//! an information set gets the same update on average, up to one factor for all of them, which
//! regret matching doesn't see. A betting round's rows then hold only the buckets that the drawn
//! hands fall into, so a deal costs less and more of them fit in the same time.
//!
//! It needs three things from a game ([`HandGame`]): a public betting tree that doesn't
//! depend on the cards, information sets that are a decision point and a *bucket* (at most
//! [`ROW`] a decision point), and endings that pay by fold or by comparing ranks. All hands
//! of a bucket share a strategy, so inside a betting round the work is on rows of one number
//! a bucket. Single hands matter where the round changes and at showdowns.
//!
//! **Memory** is the dense layout's ([`DenseLayout`](crate::DenseLayout)), whose groups are
//! rows already: a group is a decision point, its members the buckets. So checkpoints and
//! read-outs are the dense layout's too.
//!
//! **Threads** share the rows. A thread adds to a group's numbers only while it holds that
//! group's lock ([`Locks`]), so no update is ever lost. Reads take no lock: a thread may
//! read a row while another adds to it, and then sees some numbers from before and some from
//! after that update. The numbers are atomics, so a single number is never torn.
//!
//! On many cores the first decisions before the flop are a bottleneck that way. With
//! [`Sharing::merge_every`] each thread works on copies of its own there ([`crate::copies`]).

use std::any::Any;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;

use crate::copies::{Copies, Own, Shared};
use crate::dense::DenseLayout;
use crate::game::Game;
use crate::mccfr::{Core, FreeOpponents, Places, Worker};
use crate::rng::Rng;

/// Buckets a decision point can have: a bucket is a byte.
pub const ROW: usize = 256;
/// Hands a player can hold in one deal: 990 in hold'em with two players.
pub const MAX_HANDS: usize = 4 * ROW;
/// Betting rounds a game can have.
pub const MAX_ROUNDS: usize = 4;
/// Players a game can have.
pub const MAX_SEATS: usize = 9;
/// Actions a decision point can have.
pub const MAX_ACTIONS: usize = 16;

/// Rows of scratch a thread has (4 MB; what is never used takes no memory). A decision point
/// of the traversing player takes `2 x actions + 1`, a betting round about 30.
const SCRATCH: usize = 4096;

/// One number a bucket.
pub(crate) type Row = [f32; ROW];

/// A decision point of the betting tree.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Point {
    /// Its group in the dense layout.
    pub group: u32,
    pub seat: u8,
    pub round: u8,
    pub actions: u8,
}

/// Where an action leads.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum After {
    Point(u32),
    End(u32),
}

/// What an ending pays the traversing player, whichever hand it holds.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Payoff {
    /// The same for every hand: somebody folded.
    Same(f32),
    /// By rank against `best`, the best rank among the others still in.
    Showdown {
        best: u32,
        win: f32,
        tie: f32,
        lose: f32,
    },
}

/// A game the every-hand traversal can train. Its [`Game`] keys must be the dense layout's
/// (`bucket x groups + group`), as they are what the read-outs give.
pub trait HandGame: Game + Sync {
    /// The cards of one traversal: the others' hands, the board, and the hands left for the
    /// traversing player.
    type Deal: Default + Send + Sync + 'static;

    /// Buckets in a betting round, at most [`ROW`].
    fn buckets(&self, round: usize) -> usize;

    /// The first decision point.
    fn first(&self) -> u32;

    fn point(&self, id: u32) -> Point;

    /// Where action `action` at decision point `id` leads.
    fn after(&self, id: u32, action: usize) -> After;

    /// Deals everyone but `player`, and every public card. Returns how many hands `player`
    /// could hold, at most [`MAX_HANDS`].
    fn deal_others(&self, deal: &mut Self::Deal, player: usize, rng: &mut Rng) -> usize;

    /// Leaves `keep` of the `hands` hands [`HandGame::deal_others`] left for the player, every
    /// choice of them equally likely ([`draw_hands`]).
    fn keep_hands(&self, deal: &mut Self::Deal, hands: usize, keep: usize, rng: &mut Rng);

    /// The bucket of each of `player`'s hands in `round`, `out` being as long as there are
    /// hands. Called at most once a round for each deal.
    fn hand_buckets(&self, deal: &Self::Deal, round: usize, out: &mut [u8]);

    /// The bucket of another player's hand in `round`.
    fn other_bucket(&self, deal: &Self::Deal, seat: usize, round: usize) -> usize;

    /// The rank of each of `player`'s hands at a showdown: higher wins. Called at most once a
    /// deal, before the first [`Payoff::Showdown`] is used.
    fn hand_ranks(&self, deal: &Self::Deal, out: &mut [u32]);

    /// What ending `ending` pays `player`.
    fn payoff(&self, deal: &mut Self::Deal, ending: u32, player: usize) -> Payoff;
}

/// Moves `keep` of `hands` hands to the front, every choice of them equally likely: `swap`
/// exchanges two hands, wherever the game keeps them.
pub fn draw_hands(hands: usize, keep: usize, rng: &mut Rng, mut swap: impl FnMut(usize, usize)) {
    for i in 0..keep.min(hands) {
        swap(i, i + rng.below(hands - i));
    }
}

/// Whether the traversal can run `game` with `layout`: rows of at most [`ROW`] buckets, and
/// no more actions, players or rounds than it has room for.
pub fn fits<G: HandGame>(game: &G, layout: &DenseLayout) -> Result<(), String> {
    let seats = game.num_players();
    if seats > MAX_SEATS {
        return Err(format!(
            "{seats} players, and the every-hand traversal takes {MAX_SEATS}"
        ));
    }
    for g in 0..layout.groups() {
        let group = layout.group(g);
        if group.sets > ROW as u64 || group.actions > MAX_ACTIONS {
            return Err(format!(
                "decision point {g} has {} buckets and {} actions: the every-hand traversal \
                 takes at most {ROW} and {MAX_ACTIONS}",
                group.sets, group.actions
            ));
        }
    }
    Ok(())
}

/// How the threads of an every-hand run share the rows that all of them want. One thread alone
/// shares nothing, and its run is the same with any of these.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Default)]
pub struct Sharing {
    /// A thread that finds a row taken looks again less and less often. Off, it looks all the
    /// time: when the row is let go, every waiting thread reaches for it at once, and the more
    /// they are the longer that takes. With this there are also more locks, so that threads
    /// at different rows seldom meet at one.
    pub patient: bool,
    /// Each thread works on its own copies of the decision points it passes most, and merges
    /// them into the shared rows every this many of its rounds ([`crate::copies`]). 0: no copies.
    pub merge_every: u32,
}

/// A trembling hand: at each decision of the others, with chance `chance` the move is drawn
/// evenly from all of its moves and not from the strategy. So what we answer to moves that our
/// own strategies never make is trained too. What is added to the average is the strategy
/// itself, as always. Nothing trembles unless [`Mccfr::set_tremble`](crate::Mccfr::set_tremble)
/// asks for it.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Tremble {
    /// Above 0, at most 0.5.
    pub chance: f64,
    /// `None`: the others really err, and every value is that of a slightly different game.
    ///
    /// `Some(least)`: the game itself, nearly. A drawn move counts `strategy / chance of drawing
    /// it` times, 0 for one the strategy never makes. That is so in every value *above* it, and
    /// in the updates *behind* it, where `least` is added to the product of these factors.
    /// Without `least` a place that no strategy plays to would never learn. With it, it learns
    /// with a small weight, which regret matching doesn't see, as all of its updates have it.
    /// Where the strategies do play, the others then tremble with a chance of only
    /// `chance x least`.
    pub corrected: Option<f64>,
}

/// Players from outside at the practice table. For a whole deal some of the others may be played
/// by somebody else's rules and not by our own strategy. They learn nothing and add nothing to
/// the average, and the traversing player isn't told who they are. Nobody comes unless
/// [`Mccfr::set_visitors`](crate::Mccfr::set_visitors) asks for it.
///
/// Only one move is drawn for each decision of another player, so a visitor is asked about its
/// own two cards and nothing else.
pub trait Visitors<G: HandGame>: Send + Sync {
    /// A thread's own place for them. It may remember what it likes for speed, but a run must not
    /// depend on it: everything a deal needs is drawn in [`Visiting::sit`].
    fn visiting(&self) -> Box<dyn Visiting<G>>;

    /// A number that names them and how often they come. A checkpoint records it, so that a
    /// resumed run doesn't go on without them or with others.
    fn mark(&self) -> u64 {
        0
    }
}

/// One thread's visitors ([`Visitors::visiting`]).
pub trait Visiting<G: HandGame>: Send + Sync {
    /// The others' cards and the board are dealt: which seats are visitors for this whole deal, a
    /// bit a seat. `player`'s own bit isn't looked at. Whether somebody is one must not depend on
    /// the cards.
    fn sit(&mut self, game: &G, deal: &G::Deal, player: usize, rng: &mut Rng) -> u16;

    /// The action of the visitor to act at decision point `id`, by its place there. `path` holds
    /// the actions from the first decision point to here, in the same way.
    fn act(&mut self, game: &G, deal: &G::Deal, path: &[u8], id: u32, rng: &mut Rng) -> usize;
}

/// Locks for the groups of a layout, a few thousand of them shared by all groups: two
/// threads wait for each other when they update the same group (or, rarely, two groups with
/// the same lock).
pub(crate) struct Locks {
    locks: Box<[Lock]>,
    /// [`Sharing::patient`].
    patient: bool,
}

/// On two cache lines of its own, so that threads taking neighbouring locks don't slow each
/// other down.
#[repr(align(128))]
struct Lock(AtomicBool);

pub(crate) struct Held<'a>(&'a AtomicBool);

const LOCKS: usize = 1 << 12;
const PATIENT_LOCKS: usize = 1 << 15;
/// A patient thread's longest pause between two looks at a lock, a few microseconds.
const LONGEST_PAUSE: u32 = 128;

impl Locks {
    pub fn new(patient: bool) -> Locks {
        let n = if patient { PATIENT_LOCKS } else { LOCKS };
        Locks {
            locks: (0..n).map(|_| Lock(AtomicBool::new(false))).collect(),
            patient,
        }
    }

    /// Waits for `group`'s lock and holds it until the result is dropped. `waited` counts
    /// the times it was taken.
    #[inline]
    pub fn hold(&self, group: u32, waited: &mut u64) -> Held<'_> {
        let bits = self.locks.len().trailing_zeros();
        let i = group.wrapping_mul(0x9E37_79B9) >> (32 - bits);
        let lock = &self.locks[i as usize].0;
        if lock.swap(true, Ordering::Acquire) {
            *waited += 1;
            if self.patient {
                Self::wait_patiently(lock);
            } else {
                Self::wait(lock);
            }
        }
        Held(lock)
    }

    #[cold]
    #[inline(never)] // so that a profile shows it
    fn wait(lock: &AtomicBool) {
        let mut tries = 0u32;
        loop {
            while lock.load(Ordering::Relaxed) {
                tries += 1;
                // More threads than cores: the holder may not be running.
                if tries.is_multiple_of(1 << 10) {
                    std::thread::yield_now();
                } else {
                    std::hint::spin_loop();
                }
            }
            if !lock.swap(true, Ordering::Acquire) {
                return;
            }
        }
    }

    #[cold]
    #[inline(never)] // so that a profile shows it
    fn wait_patiently(lock: &AtomicBool) {
        let mut pause = 4;
        loop {
            (0..pause).for_each(|_| std::hint::spin_loop());
            if !lock.load(Ordering::Relaxed) && !lock.swap(true, Ordering::Acquire) {
                return;
            }
            if pause < LONGEST_PAUSE {
                pause *= 2;
            } else {
                // The holder may not be running.
                std::thread::yield_now();
            }
        }
    }
}

impl Drop for Held<'_> {
    #[inline]
    fn drop(&mut self) {
        self.0.store(false, Ordering::Release);
    }
}

/// The hands in one betting round of the deal. A bucket's *place* in the round's rows is the
/// bucket itself with all hands, and the order in which the hands first meet it with some.
struct Round {
    ready: bool,
    /// Each hand's bucket, by its place.
    bucket: [u8; MAX_HANDS],
    /// Hands in each place.
    count: Row,
    /// Places in use.
    places: usize,
    /// With some of the hands: the bucket at each place.
    of: [u8; ROW],
}

/// The hands against one rank to beat.
struct Cut {
    best: u32,
    /// 0, 256 or 512 for a hand that beats it, ties with it or loses to it.
    class: [u16; MAX_HANDS],
    ready: [bool; MAX_ROUNDS],
    /// For each round, how many hands of each bucket win, tie and lose.
    count: [[Row; 3]; MAX_ROUNDS],
}

/// What a thread keeps between traversals: memory only, nothing a run depends on.
struct Scratch<D> {
    deal: D,
    rows: Vec<Row>,
    rounds: Vec<Round>,
    ranks: Vec<u32>,
    cuts: Vec<Cut>,
    path: Vec<u8>,
}

impl<D: Default> Scratch<D> {
    fn new() -> Scratch<D> {
        Scratch {
            deal: D::default(),
            rows: vec![[0.0; ROW]; SCRATCH],
            rounds: (0..MAX_ROUNDS)
                .map(|_| Round {
                    ready: false,
                    bucket: [0; MAX_HANDS],
                    count: [0.0; ROW],
                    places: 0,
                    of: [0; ROW],
                })
                .collect(),
            ranks: vec![0; MAX_HANDS],
            // One rank to beat an opponent at most.
            cuts: (0..MAX_SEATS)
                .map(|_| Cut {
                    best: 0,
                    class: [0; MAX_HANDS],
                    ready: [false; MAX_ROUNDS],
                    count: [[[0.0; ROW]; 3]; MAX_ROUNDS],
                })
                .collect(),
            path: Vec::with_capacity(64),
        }
    }
}

/// How the solver runs an iteration of this kind: a function made for the game's type where
/// the solver is made, so that a solver on any other game doesn't need a [`HandGame`].
pub(crate) type Iteration<G> = fn(&Core<G>, &mut Worker, u64);

/// What a solver needs beyond the dense layout's arrays to run every-hand iterations.
pub(crate) struct EveryHand<G: Game> {
    pub iteration: Iteration<G>,
    pub locks: Locks,
    /// [`Sharing::merge_every`].
    pub merge_every: u32,
    pub tremble: Option<Tremble>,
    /// An `Arc<dyn Visitors<G>>`, seen by [`iteration_with_visitors`] only.
    pub visitors: Option<Box<dyn Any + Send + Sync>>,
}

impl<G: HandGame> EveryHand<G> {
    pub fn new() -> Self {
        EveryHand {
            iteration: iteration::<G>,
            locks: Locks::new(false),
            merge_every: 0,
            tremble: None,
            visitors: None,
        }
    }
}

impl<G: HandGame + 'static> EveryHand<G> {
    pub fn set_visitors(&mut self, visitors: Option<Arc<dyn Visitors<G>>>) {
        self.iteration = match visitors {
            None => iteration::<G>,
            Some(_) => iteration_with_visitors::<G>,
        };
        self.visitors = visitors.map(|v| Box::new(v) as Box<dyn Any + Send + Sync>);
    }
}

impl<G: Game> Core<G> {
    /// The end of a thread's round, the run's round `t`: its copies are merged when it is time.
    #[inline]
    pub(crate) fn end_round(&self, w: &mut Worker, t: u64) {
        if w.copies.is_some() {
            self.with_copies(w, |copies, shared| copies.end_round(t, shared));
        }
    }

    /// Puts what a thread's copies hold into the shared rows. Every thread does it before it
    /// stops, so that between two stretches of training the shared rows hold everything.
    pub(crate) fn settle(&self, w: &mut Worker) {
        if w.copies.is_some() {
            self.with_copies(w, |copies, shared| copies.settle(shared));
        }
    }

    fn with_copies(&self, w: &mut Worker, f: impl FnOnce(&mut Copies, &mut Shared<'_>)) {
        let (Some(copies), Some(every), Places::Dense(layout)) =
            (&mut w.copies, &self.every_hand, &self.places)
        else {
            unreachable!("only every-hand threads have copies");
        };
        let mut shared = Shared {
            layout,
            regrets: &self.regret,
            sums: &self.sums,
            locks: &every.locks,
            waits: &mut w.lock_waits,
        };
        f(copies, &mut shared);
    }
}

/// Whose strategy learns in a round, and whose the others play. Without free opponents both are
/// ours, always.
#[derive(Clone, Copy, PartialEq)]
enum Turn {
    Ours,
    /// A free opponent learns, and everybody else plays our strategy.
    Free,
}

impl<G: Game> Core<G> {
    /// Whose turn the run's round `t` is ([`crate::MccfrConfig::free_opponents`]).
    fn turn(&self, t: u64) -> Turn {
        match self.cfg.free_opponents {
            Some(FreeOpponents { ours, theirs, .. })
                if (t - 1) % (ours as u64 + theirs as u64) >= ours as u64 =>
            {
                Turn::Free
            }
            _ => Turn::Ours,
        }
    }
}

/// The run's round `t`: one traversal per player, players in order, each on cards of its own.
fn iteration<G: HandGame>(core: &Core<G>, w: &mut Worker, t: u64) {
    any_round(core, w, core.turn(t), None);
}

/// [`iteration`] with some of the others played from outside, where it is our strategy that learns.
fn iteration_with_visitors<G: HandGame + 'static>(core: &Core<G>, w: &mut Worker, t: u64) {
    let turn = core.turn(t);
    if turn == Turn::Free {
        return any_round(core, w, turn, None);
    }
    let mut visiting: Box<Box<dyn Visiting<G>>> =
        match w.visiting.take().map(<Box<dyn Any + Send + Sync>>::downcast) {
            Some(Ok(v)) => v,
            _ => {
                let every = core.every_hand.as_ref().expect("an every-hand run");
                let visitors = every.visitors.as_ref().expect("a run with visitors");
                let visitors: &Arc<dyn Visitors<G>> =
                    visitors.downcast_ref().expect("visitors of this game");
                Box::new(visitors.visiting())
            }
        };
    any_round(core, w, turn, Some(&mut **visiting));
    w.visiting = Some(visiting);
}

/// Compiled twice, so that a run without free opponents asks nowhere whether there are any.
fn any_round<G: HandGame>(
    core: &Core<G>,
    w: &mut Worker,
    turn: Turn,
    visiting: Option<&mut dyn Visiting<G>>,
) {
    match core.cfg.free_opponents {
        None => round::<G, false>(core, w, turn, visiting),
        Some(_) => round::<G, true>(core, w, turn, visiting),
    }
}

fn round<G: HandGame, const FREE: bool>(
    core: &Core<G>,
    w: &mut Worker,
    turn: Turn,
    mut visiting: Option<&mut dyn Visiting<G>>,
) {
    let mut scratch: Box<Scratch<G::Deal>> =
        match w.hands.take().map(<Box<dyn Any + Send + Sync>>::downcast) {
            Some(Ok(s)) => s,
            _ => Box::new(Scratch::new()),
        };
    for player in 0..core.game.num_players() {
        let s = &mut *scratch;
        let mut hands = core.game.deal_others(&mut s.deal, player, &mut w.rng);
        assert!(hands <= MAX_HANDS, "at most {MAX_HANDS} hands");
        let keep = core.cfg.hands_per_deal.map_or(hands, |k| k as usize);
        let some = keep < hands;
        if some {
            core.game.keep_hands(&mut s.deal, hands, keep, &mut w.rng);
            hands = keep;
        }
        s.rounds.iter_mut().for_each(|r| r.ready = false);
        let visitors = match &mut visiting {
            None => 0,
            Some(v) => v.sit(&core.game, &s.deal, player, &mut w.rng) & !(1 << player),
        };
        let Places::Dense(layout) = &core.places else {
            unreachable!("every-hand runs have the dense layout");
        };
        let every = core.every_hand.as_ref().expect("an every-hand run");
        let together = core.cfg.threads > 1;
        let mut free = 0;
        if let (Turn::Ours, Some(of)) = (turn, core.cfg.free_opponents) {
            free = ((1u16 << core.game.num_players()) - 1) & !(visitors | 1 << player);
            if of.alone && free.count_ones() > 1 {
                // One of them, all as likely: the lowest after as many were taken away.
                (0..w.rng.below(free.count_ones() as usize)).for_each(|_| free &= free - 1);
                free &= free.wrapping_neg();
            }
        }
        let mut t = Traversal::<G, FREE> {
            game: &core.game,
            core,
            layout,
            locks: together.then_some(&every.locks),
            copies: w.copies.as_deref_mut(),
            tremble: every.tremble,
            visiting: match &mut visiting {
                Some(v) if visitors != 0 => Some(&mut **v),
                _ => None,
            },
            visitors,
            path: &mut s.path,
            weight: 1.0,
            free,
            averages: turn == Turn::Free,
            learner: (turn == Turn::Free) as u32 * layout.groups() as u32,
            player,
            hands,
            some,
            deal: &mut s.deal,
            rounds: &mut s.rounds,
            ranks: &mut s.ranks[..hands],
            ranked: false,
            cuts: &mut s.cuts,
            cuts_used: 0,
            others: [[u16::MAX; MAX_ROUNDS]; MAX_SEATS],
            rng: &mut w.rng,
            nodes: 0,
            waits: 0,
            added: core.count_updates.then_some(&mut w.added),
        };
        t.path.clear();
        let (value, rows) = s.rows.split_at_mut(MAX_HANDS / ROW);
        t.enter(
            core.game.first(),
            &mut value.as_flattened_mut()[..hands],
            rows,
        );
        w.stats.nodes_touched += t.nodes;
        w.lock_waits += t.waits;
    }
    w.hands = Some(scratch);
}

/// `FREE`: the run has free opponents. Without them [`Traversal::free`], `averages` and `learner`
/// aren't looked at.
struct Traversal<'a, G: HandGame, const FREE: bool> {
    game: &'a G,
    core: &'a Core<G>,
    layout: &'a DenseLayout,
    /// `None` on one thread.
    locks: Option<&'a Locks>,
    /// This thread's own copies of the busiest decision points, if it keeps any.
    copies: Option<&'a mut Copies>,
    tremble: Option<Tremble>,
    /// The visitors' thread and their seats. `None` where nobody visits in this deal.
    visiting: Option<&'a mut dyn Visiting<G>>,
    visitors: u16,
    /// The actions that lead to the decision point being played, kept for visitors only.
    path: &'a mut Vec<u8>,
    /// The product of the factors of the others' moves so far, with [`Tremble::corrected`].
    weight: f32,
    /// The other seats that play the free opponents' strategy.
    free: u16,
    /// Whether the others' strategy is added to the average. With free opponents only in their
    /// rounds, where everybody else plays ours, so that no free opponent's or visitor's moves
    /// decide how much a round of ours counts.
    averages: bool,
    /// What is added to a decision point's group to find the numbers of the player who learns: 0
    /// for our strategy, the layout's groups for a free opponent's, which are behind ours.
    learner: u32,
    player: usize,
    hands: usize,
    /// Only some of the player's hands are there: rows hold the buckets they fall into.
    some: bool,
    deal: &'a mut G::Deal,
    rounds: &'a mut [Round],
    ranks: &'a mut [u32],
    ranked: bool,
    cuts: &'a mut [Cut],
    cuts_used: usize,
    /// The others' buckets, `u16::MAX` where not looked up yet.
    others: [[u16; MAX_ROUNDS]; MAX_SEATS],
    rng: &'a mut Rng,
    nodes: u64,
    waits: u64,
    /// What this thread adds, counted only when a test asks for it.
    added: Option<&'a mut Added>,
}

/// Everything a thread added to the regrets, in their whole numbers, and the strategies it added to
/// the strategy sums, each of which sums to 1.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Added {
    pub regrets: i64,
    pub strategies: u64,
}

/// One betting round's part of a traversal, from the decision point where play entered it.
///
/// A decision point needs, for its regrets, the sum over each bucket's hands of what they
/// get from there on: those rows are what the walk returns. The round before needs what each
/// single hand gets from the round's start on. That is gathered on the side: an ending adds
/// its payoff times how likely each bucket plays to it (`likely`), by the class of hands it
/// pays alike, and [`Traversal::enter`] adds it all up for each hand.
struct Entry<'a> {
    round: usize,
    /// The round's places in use: all buckets, or those the hands fall into.
    buckets: usize,
    /// Each hand's value from the later rounds.
    value: &'a mut [f32],
    /// What endings that pay every hand the same add, a bucket.
    same: &'a mut Row,
    any_same: bool,
    /// For each rank to beat in use: what showdowns add by class (win, tie, lose), a bucket.
    /// The fourth row is spare: an index is then `class + bucket` within 1,024.
    shown: &'a mut [Row],
    shown_used: u32,
}

/// Adds up `x` over the hands of each bucket: `out[bucket[h]] += x[h]`. Four rows take turns
/// so that neighbouring hands of one bucket don't wait for each other.
#[inline(always)]
fn gather(buckets: usize, bucket: &[u8], x: &[f32], out: &mut Row) {
    let mut t = [[0f32; ROW]; 4];
    let (b4, x4) = (bucket.chunks_exact(4), x.chunks_exact(4));
    let (b_rest, x_rest) = (b4.remainder(), x4.remainder());
    for (b, x) in b4.zip(x4) {
        t[0][b[0] as usize] += x[0];
        t[1][b[1] as usize] += x[1];
        t[2][b[2] as usize] += x[2];
        t[3][b[3] as usize] += x[3];
    }
    for (&b, &x) in b_rest.iter().zip(x_rest) {
        t[0][b as usize] += x;
    }
    let [t0, t1, t2, t3] = &t;
    for i in 0..buckets.min(ROW) {
        out[i] = (t0[i] + t1[i]) + (t2[i] + t3[i]);
    }
}

/// [`gather`] for the few hands and places of a traversal with some of the hands.
#[inline(always)]
fn gather_some(places: usize, bucket: &[u8], x: &[f32], out: &mut Row) {
    out[..places].fill(0.0);
    for (&b, &x) in bucket.iter().zip(x) {
        out[b as usize] += x;
    }
}

impl<G: HandGame, const FREE: bool> Traversal<'_, G, FREE> {
    /// Makes sure the hands' buckets in `round` are there.
    fn need_round(&mut self, round: usize) {
        let r = &mut self.rounds[round];
        if r.ready {
            return;
        }
        r.ready = true;
        let bucket = &mut r.bucket[..self.hands];
        self.game.hand_buckets(self.deal, round, bucket);
        if self.some {
            const NONE: u16 = u16::MAX;
            let mut place = [NONE; ROW];
            r.places = 0;
            for b in bucket {
                let p = &mut place[*b as usize];
                if *p == NONE {
                    *p = r.places as u16;
                    r.of[r.places] = *b;
                    r.count[r.places] = 0.0;
                    r.places += 1;
                }
                *b = *p as u8;
                r.count[*b as usize] += 1.0;
            }
            return;
        }
        r.places = self.game.buckets(round);
        let ones = [1.0; MAX_HANDS];
        r.count = [0.0; ROW];
        gather(
            self.game.buckets(round),
            bucket,
            &ones[..self.hands],
            &mut r.count,
        );
    }

    /// The hands against `best`, sorted into winners, ties and losers, and counted by
    /// `round`'s buckets.
    fn need_cut(&mut self, best: u32, round: usize) -> usize {
        if !self.ranked {
            self.ranked = true;
            self.game.hand_ranks(self.deal, self.ranks);
        }
        let k = match self.cuts[..self.cuts_used]
            .iter()
            .position(|c| c.best == best)
        {
            Some(k) => k,
            None => {
                let k = self.cuts_used;
                self.cuts_used += 1;
                let cut = &mut self.cuts[k];
                cut.best = best;
                cut.ready = [false; MAX_ROUNDS];
                for (class, &rank) in cut.class.iter_mut().zip(self.ranks.iter()) {
                    *class = ((rank <= best) as u16 + (rank < best) as u16) * ROW as u16;
                }
                k
            }
        };
        let cut = &mut self.cuts[k];
        if !cut.ready[round] {
            cut.ready[round] = true;
            let places = self.rounds[round].places;
            let count = &mut cut.count[round];
            count.iter_mut().for_each(|row| row[..places].fill(0.0));
            let count = count.as_flattened_mut();
            let bucket = &self.rounds[round].bucket[..self.hands];
            for (&class, &b) in cut.class.iter().zip(bucket) {
                count[class as usize + b as usize] += 1.0;
            }
        }
        k
    }

    /// Plays a betting round from its first decision point here, `id`. `value[h]` is then
    /// what hand `h` gets from there on.
    fn enter(&mut self, id: u32, value: &mut [f32], rows: &mut [Row]) {
        let round = self.game.point(id).round as usize;
        self.need_round(round);
        let buckets = self.rounds[round].places;
        let seats = self.game.num_players();
        let (mine, rows) = rows.split_at_mut(3 + 4 * seats);
        let [likely, out, same, shown @ ..] = mine else {
            unreachable!("three rows and the showdowns'")
        };
        likely[..buckets].fill(1.0);
        value.fill(0.0);
        let mut e = Entry {
            round,
            buckets,
            value,
            same,
            any_same: false,
            shown,
            shown_used: 0,
        };
        self.visit(id, &mut e, likely, out, rows);
        let Entry {
            value,
            same,
            any_same,
            shown,
            shown_used,
            ..
        } = e;
        let bucket = &self.rounds[round].bucket[..self.hands];
        if any_same {
            for (v, &b) in value.iter_mut().zip(bucket) {
                *v += same[b as usize];
            }
        }
        for k in 0..self.cuts_used {
            if shown_used >> k & 1 == 0 {
                continue;
            }
            let shown = shown[4 * k..4 * k + 4].as_flattened();
            for ((v, &b), &class) in value.iter_mut().zip(bucket).zip(&self.cuts[k].class) {
                *v += shown[class as usize + b as usize];
            }
        }
    }

    /// From decision point `id` on, which each bucket's hands play to with chance `likely`
    /// (from the round's start, the others' actions given): `out[b]` is the sum over bucket
    /// `b`'s hands of what they get from here on.
    fn visit(&mut self, id: u32, e: &mut Entry, likely: &Row, out: &mut Row, rows: &mut [Row]) {
        let mut id = id;
        loop {
            let p = self.game.point(id);
            if p.round as usize != e.round {
                return self.next_round(id, e, likely, out, rows);
            }
            self.nodes += 1;
            if p.seat as usize == self.player {
                return self.own(id, p, e, likely, out, rows);
            }
            let (action, counts) = if self.visitors >> p.seat & 1 == 1 {
                (self.visitor(id, p), 1.0)
            } else {
                self.other(p, e.round)
            };
            if self.visiting.is_some() {
                self.path.push(action as u8);
            }
            let after = self.game.after(id, action);
            if counts != 1.0 {
                return self.scaled(after, counts, e, likely, out, rows);
            }
            match after {
                After::Point(next) => id = next,
                After::End(ending) => return self.end(ending, e, likely, out),
            }
        }
    }

    /// The rest of [`Traversal::visit`] behind a move that counts `counts` times
    /// ([`Tremble::corrected`]): in what is returned, in what is gathered on the side for the
    /// round before, and in the weight of the updates behind it.
    #[inline(never)]
    fn scaled(
        &mut self,
        after: After,
        counts: f32,
        e: &mut Entry,
        likely: &Row,
        out: &mut Row,
        rows: &mut [Row],
    ) {
        let mut less = [0.0; ROW];
        for (x, y) in less[..e.buckets].iter_mut().zip(likely) {
            *x = counts * y;
        }
        let before = self.weight;
        self.weight *= counts;
        match after {
            After::Point(next) => self.visit(next, e, &less, out, rows),
            After::End(ending) => self.end(ending, e, &less, out),
        }
        self.weight = before;
        out[..e.buckets].iter_mut().for_each(|x| *x *= counts);
    }

    /// Another player's decision: adds its strategy to the average (a free opponent has none)
    /// and draws its action, exactly as today's traversal does unless hands tremble. Also returns
    /// how many times the action counts: 1, or [`Tremble::corrected`]'s factor.
    #[inline]
    fn other(&mut self, p: Point, round: usize) -> (usize, f32) {
        let seat = p.seat as usize;
        let mut bucket = self.others[seat][round] as usize;
        if bucket == u16::MAX as usize {
            bucket = self.game.other_bucket(self.deal, seat, round);
            self.others[seat][round] = bucket as u16;
        }
        let actions = p.actions as usize;
        let mut probs = [0f64; MAX_ACTIONS];
        let probs = &mut probs[..actions];
        let group = match FREE {
            true => p.group + (self.free >> seat & 1) as u32 * self.layout.groups() as u32,
            false => p.group,
        };
        let own = self.own_copy(group);
        let sums = if let (Some(copies), Some(own)) = (&self.copies, own) {
            let at = own.first + bucket * actions;
            copies.regrets.matching(at, probs);
            let adds = own.sums && (!FREE || self.averages);
            if adds {
                copies.sums.add_plain(at, probs);
            }
            adds
        } else {
            let place = self.layout.member(group, bucket, actions);
            self.core.regret.matching(place.offset, probs);
            let sum = place.sum.filter(|_| !FREE || self.averages);
            if let Some(sum) = sum {
                let _held = self.locks.map(|l| l.hold(group, &mut self.waits));
                self.core.sums.add_plain(sum, probs);
            }
            sum.is_some()
        };
        if let Some(added) = &mut self.added {
            added.strategies += sums as u64;
        }
        let Some(Tremble { chance, corrected }) = self.tremble else {
            return (self.rng.sample(probs), 1.0);
        };
        let action = if self.rng.next_f64() < chance {
            self.rng.below(actions)
        } else {
            self.rng.sample(probs)
        };
        if corrected.is_none() {
            return (action, 1.0);
        }
        let drawn = (1.0 - chance) * probs[action] + chance / actions as f64;
        (action, (probs[action] / drawn) as f32)
    }

    /// The move of a player from outside ([`Visitors`]). Nothing is added to the average.
    #[inline(never)]
    fn visitor(&mut self, id: u32, p: Point) -> usize {
        let visiting = self.visiting.as_deref_mut().expect("somebody visits");
        let action = visiting.act(self.game, self.deal, self.path, id, self.rng);
        assert!(action < p.actions as usize, "a visitor's move is one of the decision point's");
        action
    }

    /// Where this thread's own copy of `group` is, if it has one.
    #[inline]
    fn own_copy(&mut self, group: u32) -> Option<Own> {
        let copies = self.copies.as_deref_mut()?;
        copies.find(group, &self.core.regret)
    }

    /// The traversing player's decision: every action for every bucket, then the regrets.
    fn own(
        &mut self,
        id: u32,
        p: Point,
        e: &mut Entry,
        likely: &Row,
        out: &mut Row,
        rows: &mut [Row],
    ) {
        let (actions, buckets) = (p.actions as usize, e.buckets);
        assert!(
            rows.len() > 2 * actions,
            "a betting tree too deep for the scratch"
        );
        let (mine, rows) = rows.split_at_mut(2 * actions + 1);
        let (strategy, mine) = mine.split_at_mut(actions);
        let (values, next) = mine.split_at_mut(actions);
        let next = &mut next[0];
        let sets = self.game.buckets(e.round);
        let group = if FREE { p.group + self.learner } else { p.group };
        let own = self.own_copy(group);
        let (regret, first) = match (&self.copies, own) {
            (Some(copies), Some(own)) => (&copies.regrets, own.first),
            _ => {
                let place = self.layout.member(group, 0, actions);
                (&self.core.regret, place.offset)
            }
        };
        if self.some {
            let of = &self.rounds[e.round].of[..buckets];
            regret.matching_some(first, sets, of, strategy, next);
        } else {
            regret.matching_rows(first, sets, strategy, next);
        }
        let depth = self.path.len();
        for a in 0..actions {
            let s = &strategy[a];
            for b in 0..buckets {
                next[b] = likely[b] * s[b];
            }
            if self.visiting.is_some() {
                self.path.truncate(depth);
                self.path.push(a as u8);
            }
            match self.game.after(id, a) {
                After::Point(m) => self.visit(m, e, next, &mut values[a], rows),
                After::End(ending) => self.end(ending, e, next, &mut values[a]),
            }
        }
        out[..buckets].fill(0.0);
        for (s, v) in strategy.iter().zip(values.iter()) {
            for b in 0..buckets {
                out[b] += s[b] * v[b];
            }
        }
        for v in values.iter_mut() {
            for b in 0..buckets {
                v[b] -= out[b];
            }
        }
        if let Some(least) = self.tremble.and_then(|t| t.corrected) {
            let weight = self.weight + least as f32;
            for v in values.iter_mut() {
                v[..buckets].iter_mut().for_each(|x| *x *= weight);
            }
        }
        if let Some(added) = &mut self.added {
            added.regrets += self.core.regret.steps(buckets, values);
        }
        // A copy found above is still the thread's: copies change between rounds only.
        let (regret, _held) = match (&self.copies, own) {
            (Some(copies), Some(_)) => (&copies.regrets, None),
            _ => {
                let held = self.locks.map(|l| l.hold(group, &mut self.waits));
                (&self.core.regret, held)
            }
        };
        if self.some {
            let of = &self.rounds[e.round].of[..buckets];
            regret.add_some(first, sets, of, values);
        } else {
            regret.add_rows(first, sets, values);
        }
    }

    /// The betting round is over and `id` starts the next one: on to single hands and back.
    fn next_round(
        &mut self,
        id: u32,
        e: &mut Entry,
        likely: &Row,
        out: &mut Row,
        rows: &mut [Row],
    ) {
        const N: usize = MAX_HANDS / ROW;
        let (value, rows) = rows.split_at_mut(N);
        let value = &mut value.as_flattened_mut()[..self.hands];
        self.enter(id, value, rows);
        let bucket = &self.rounds[e.round].bucket[..self.hands];
        if self.some {
            gather_some(e.buckets, bucket, value, out);
        } else {
            gather(e.buckets, bucket, value, out);
        }
        for ((v, x), &b) in e.value.iter_mut().zip(value.iter()).zip(bucket) {
            *v += likely[b as usize] * x;
        }
    }

    /// An ending: what each bucket's hands get.
    fn end(&mut self, ending: u32, e: &mut Entry, likely: &Row, out: &mut Row) {
        self.nodes += 1;
        let buckets = e.buckets;
        match self.game.payoff(self.deal, ending, self.player) {
            Payoff::Same(x) => {
                let count = &self.rounds[e.round].count;
                if !e.any_same {
                    e.any_same = true;
                    e.same[..buckets].fill(0.0);
                }
                for b in 0..buckets {
                    out[b] = x * count[b];
                    e.same[b] += x * likely[b];
                }
            }
            Payoff::Showdown {
                best,
                win,
                tie,
                lose,
            } => {
                let k = self.need_cut(best, e.round);
                let [wins, ties, losses] = &self.cuts[k].count[e.round];
                for b in 0..buckets {
                    out[b] = win * wins[b] + tie * ties[b] + lose * losses[b];
                }
                let shown = &mut e.shown[4 * k..4 * k + 4];
                if e.shown_used >> k & 1 == 0 {
                    e.shown_used |= 1 << k;
                    shown[..3].iter_mut().for_each(|r| r[..buckets].fill(0.0));
                }
                for (row, x) in shown.iter_mut().zip([win, tie, lose]) {
                    for b in 0..buckets {
                        row[b] += x * likely[b];
                    }
                }
            }
        }
    }
}
