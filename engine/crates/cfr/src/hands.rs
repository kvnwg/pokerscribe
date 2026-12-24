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

use std::any::Any;
use std::sync::atomic::{AtomicBool, Ordering};

use crate::dense::DenseLayout;
use crate::game::Game;
use crate::mccfr::{Core, Places, Worker};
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

/// Hands beyond the traversing player's that another player could hold: its own and those
/// with one card of it, 91 in hold'em with two players.
pub const MAX_MORE: usize = 128;

/// Rows of scratch a thread has (4 MB; what is never used takes no memory). A decision point
/// of the traversing player takes `2 x actions + 1`, a betting round about 30.
const SCRATCH: usize = 4096;

/// Rows a thread has for the others' ranges: one for each of their decisions on a path.
const PATH: usize = 256;

/// What an every-hand run adds to the strategy sums at another player's decision. The
/// regrets don't depend on it: on one thread they are bit for bit the same either way.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Average {
    /// The current strategy of the hand that player was dealt, with weight 1.
    #[default]
    Dealt,
    /// The current strategies of all the hands that player could hold, each weighted by the
    /// chance that it is the one, given how that player has played on the way here: the hands
    /// that aren't among the other cards dealt, times the chance each would have played as
    /// that player did, over their sum. It is what [`Average::Dealt`] adds on average over
    /// that player's hand, so the average strategy goes to the same place with less luck in
    /// it.
    Range {
        /// Only in every so many iterations, to save time: 1 is all of them.
        every: u32,
        /// Iteration `t` weighs `t`, so that the late strategies count for more. Linear
        /// weighting then leaves the sums alone.
        growing: bool,
    },
}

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

    /// The bucket of each of `player`'s hands in `round`, `out` being as long as there are
    /// hands. Called at most once a round for each deal.
    fn hand_buckets(&self, deal: &Self::Deal, round: usize, out: &mut [u8]);

    /// The bucket of another player's hand in `round`.
    fn other_bucket(&self, deal: &Self::Deal, seat: usize, round: usize) -> usize;

    /// The hands another player `seat` could hold that the traversing player could not, with
    /// everybody else's cards and the public ones out: its own hand, and those that share a
    /// card with it. Writes their buckets in `round` to `out`, in an order that is the same
    /// for every round, and returns how many there are, at most [`MAX_MORE`].
    fn more_buckets(&self, deal: &Self::Deal, seat: usize, round: usize, out: &mut [u8]) -> usize;

    /// The rank of each of `player`'s hands at a showdown: higher wins. Called at most once a
    /// deal, before the first [`Payoff::Showdown`] is used.
    fn hand_ranks(&self, deal: &Self::Deal, out: &mut [u32]);

    /// What ending `ending` pays `player`.
    fn payoff(&self, deal: &mut Self::Deal, ending: u32, player: usize) -> Payoff;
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

/// Locks for the groups of a layout, a few thousand of them shared by all groups: two
/// threads wait for each other when they update the same group (or, rarely, two groups with
/// the same lock).
pub(crate) struct Locks(Box<[Lock]>);

/// On two cache lines of its own, so that threads taking neighbouring locks don't slow each
/// other down.
#[repr(align(128))]
struct Lock(AtomicBool);

pub(crate) struct Held<'a>(&'a AtomicBool);

const LOCK_BITS: u32 = 12;

impl Locks {
    pub fn new() -> Locks {
        Locks(
            (0..1usize << LOCK_BITS)
                .map(|_| Lock(AtomicBool::new(false)))
                .collect(),
        )
    }

    /// Waits for `group`'s lock and holds it until the result is dropped. `waited` counts
    /// the times it was taken.
    #[inline]
    pub fn hold(&self, group: u32, waited: &mut u64) -> Held<'_> {
        let i = group.wrapping_mul(0x9E37_79B9) >> (32 - LOCK_BITS);
        let lock = &self.0[i as usize].0;
        if lock.swap(true, Ordering::Acquire) {
            *waited += 1;
            Self::wait(lock);
        }
        Held(lock)
    }

    #[cold]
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
}

impl Drop for Held<'_> {
    #[inline]
    fn drop(&mut self) {
        self.0.store(false, Ordering::Release);
    }
}

/// The hands in one betting round of the deal.
struct Round {
    ready: bool,
    bucket: [u8; MAX_HANDS],
    /// Hands in each bucket.
    count: Row,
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

/// What another player could hold in one betting round of the deal ([`Average::Range`]).
struct Range {
    /// Whether `more` is there for this deal, and `chance` and `mass` for this entry.
    dealt: bool,
    ready: bool,
    /// The buckets of the hands that the traversing player couldn't hold.
    more: [u8; MAX_MORE],
    more_len: usize,
    /// How likely each hand is to have played to the start of the round as it was played: the
    /// traversing player's hands, then the others. Not written in the first round (all 1).
    chance: [f32; MAX_HANDS],
    more_chance: [f32; MAX_MORE],
    /// `chance` added up by bucket.
    mass: Row,
}

/// The others' ranges along a traversal.
struct Ranges {
    /// By round, then player.
    seats: Vec<Range>,
    /// For each of the others' decisions on the path, by bucket: the chance to have played the
    /// round as it was played so far, scaled so that `mass` times it adds up to 1.
    path: Vec<Row>,
    /// Where each round's play ended on this path, and the round it went on from.
    left: [Path; MAX_ROUNDS],
    before: [usize; MAX_ROUNDS],
    /// The strategy at the decision point at hand.
    strategy: Vec<Row>,
}

/// Where the path is: each player's last row of [`Ranges::path`] in this round
/// ([`Path::NONE`] if it hasn't acted), and how many rows are taken.
#[derive(Clone, Copy)]
struct Path {
    last: [u16; MAX_SEATS],
    used: u16,
}

impl Path {
    const NONE: u16 = u16::MAX;
    const START: Path = Path {
        last: [Path::NONE; MAX_SEATS],
        used: 0,
    };
}

/// What a thread keeps between traversals: memory only, nothing a run depends on.
struct Scratch<D> {
    deal: D,
    rows: Vec<Row>,
    rounds: Vec<Round>,
    ranks: Vec<u32>,
    cuts: Vec<Cut>,
    ranges: Ranges,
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
            ranges: Ranges {
                seats: Vec::new(),
                path: Vec::new(),
                left: [Path::START; MAX_ROUNDS],
                before: [0; MAX_ROUNDS],
                strategy: Vec::new(),
            },
        }
    }
}

impl Ranges {
    /// Ready for a new deal.
    fn start(&mut self) {
        if self.seats.is_empty() {
            self.seats = (0..MAX_ROUNDS * MAX_SEATS)
                .map(|_| Range {
                    dealt: false,
                    ready: false,
                    more: [0; MAX_MORE],
                    more_len: 0,
                    chance: [0.0; MAX_HANDS],
                    more_chance: [0.0; MAX_MORE],
                    mass: [0.0; ROW],
                })
                .collect();
            self.path = vec![[0.0; ROW]; PATH];
            // One more for the totals.
            self.strategy = vec![[0.0; ROW]; MAX_ACTIONS + 1];
        }
        for r in &mut self.seats {
            r.dealt = false;
            r.ready = false;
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
}

impl<G: HandGame> EveryHand<G> {
    pub fn new() -> Self {
        EveryHand {
            iteration: iteration::<G>,
            locks: Locks::new(),
        }
    }
}

/// Iteration `t`: one traversal per player, players in order, each on cards of its own.
fn iteration<G: HandGame>(core: &Core<G>, w: &mut Worker, t: u64) {
    let (dealt, range) = match core.cfg.average {
        Average::Dealt => (true, None),
        Average::Range { every, growing } => {
            let weight = if growing { t as f64 } else { 1.0 };
            (false, t.is_multiple_of(every as u64).then_some(weight))
        }
    };
    let mut scratch: Box<Scratch<G::Deal>> =
        match w.hands.take().map(<Box<dyn Any + Send + Sync>>::downcast) {
            Some(Ok(s)) => s,
            _ => Box::new(Scratch::new()),
        };
    for player in 0..core.game.num_players() {
        let s = &mut *scratch;
        let hands = core.game.deal_others(&mut s.deal, player, &mut w.rng);
        assert!(hands <= MAX_HANDS, "at most {MAX_HANDS} hands");
        s.rounds.iter_mut().for_each(|r| r.ready = false);
        if range.is_some() {
            s.ranges.start();
        }
        let Places::Dense(layout) = &core.places else {
            unreachable!("every-hand runs have the dense layout");
        };
        let every = core.every_hand.as_ref().expect("an every-hand run");
        let mut t = Traversal {
            game: &core.game,
            core,
            layout,
            locks: (core.cfg.threads > 1).then_some(&every.locks),
            player,
            first: core.game.point(core.game.first()).round as usize,
            hands,
            deal: &mut s.deal,
            rounds: &mut s.rounds,
            ranks: &mut s.ranks[..hands],
            ranked: false,
            cuts: &mut s.cuts,
            cuts_used: 0,
            others: [[u16::MAX; MAX_ROUNDS]; MAX_SEATS],
            dealt,
            range,
            ranges: &mut s.ranges,
            path: Path::START,
            rng: &mut w.rng,
            nodes: 0,
            waits: 0,
        };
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

struct Traversal<'a, G: HandGame> {
    game: &'a G,
    core: &'a Core<G>,
    layout: &'a DenseLayout,
    /// `None` on one thread.
    locks: Option<&'a Locks>,
    player: usize,
    /// The first betting round.
    first: usize,
    hands: usize,
    deal: &'a mut G::Deal,
    rounds: &'a mut [Round],
    ranks: &'a mut [u32],
    ranked: bool,
    cuts: &'a mut [Cut],
    cuts_used: usize,
    /// The others' buckets, `u16::MAX` where not looked up yet.
    others: [[u16; MAX_ROUNDS]; MAX_SEATS],
    /// Whether the strategy of the hand dealt is added to the sums ([`Average::Dealt`]).
    dealt: bool,
    /// The weight with which the strategies of the whole range are ([`Average::Range`]).
    range: Option<f64>,
    ranges: &'a mut Ranges,
    path: Path,
    rng: &'a mut Rng,
    nodes: u64,
    waits: u64,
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

impl<G: HandGame> Traversal<'_, G> {
    /// Makes sure the hands' buckets in `round` are there.
    fn need_round(&mut self, round: usize) {
        let r = &mut self.rounds[round];
        if r.ready {
            return;
        }
        r.ready = true;
        let bucket = &mut r.bucket[..self.hands];
        self.game.hand_buckets(self.deal, round, bucket);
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
            let count = cut.count[round].as_flattened_mut();
            count.fill(0.0);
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
        let buckets = self.game.buckets(round);
        let seats = self.game.num_players();
        if self.range.is_some() {
            for r in &mut self.ranges.seats[round * MAX_SEATS..][..seats] {
                r.ready = false;
            }
        }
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
            let action = self.other(p, e.round);
            match self.game.after(id, action) {
                After::Point(next) => id = next,
                After::End(ending) => return self.end(ending, e, likely, out),
            }
        }
    }

    /// Another player's decision: adds its strategy to the average and draws its action,
    /// exactly as today's traversal does ([`Average::Dealt`]), or adds its whole range's.
    fn other(&mut self, p: Point, round: usize) -> usize {
        let seat = p.seat as usize;
        let mut bucket = self.others[seat][round] as usize;
        if bucket == u16::MAX as usize {
            bucket = self.game.other_bucket(self.deal, seat, round);
            self.others[seat][round] = bucket as u16;
        }
        let actions = p.actions as usize;
        let place = self.layout.member(p.group, bucket, actions);
        let mut probs = [0f64; MAX_ACTIONS];
        let probs = &mut probs[..actions];
        self.core.regret.matching(place.offset, probs);
        if let (Some(sum), true) = (place.sum, self.dealt) {
            let _held = self.locks.map(|l| l.hold(p.group, &mut self.waits));
            self.core.sums.add_plain(sum, probs);
        }
        let action = self.rng.sample(probs);
        if let Some(weight) = self.range {
            self.add_range(p, round, action, weight);
        }
        action
    }

    /// Makes sure that what player `seat` could hold at the start of `round`, as it has
    /// played so far on this path, is there.
    fn need_range(&mut self, seat: usize, round: usize) {
        let at = round * MAX_SEATS + seat;
        if self.ranges.seats[at].ready {
            return;
        }
        let r = &mut self.ranges.seats[at];
        r.ready = true;
        if !r.dealt {
            r.dealt = true;
            r.more_len = self
                .game
                .more_buckets(self.deal, seat, round, &mut r.more);
        }
        let hands = &self.rounds[round];
        let n = r.more_len;
        if round == self.first {
            // Every hand as likely as any other.
            r.mass = hands.count;
            for &b in &r.more[..n] {
                r.mass[b as usize] += 1.0;
            }
            return;
        }
        let before = self.ranges.before[round];
        let last = self.ranges.left[before].last[seat];
        if before != self.first {
            // It may not have acted there.
            self.need_range(seat, before);
        }
        let (earlier, later) = self.ranges.seats.split_at_mut(at);
        let old = &earlier[before * MAX_SEATS + seat];
        let r = &mut later[0];
        let bucket = &self.rounds[before].bucket[..self.hands];
        let ones;
        let played = if last == Path::NONE {
            ones = [1.0; ROW];
            &ones
        } else {
            &self.ranges.path[last as usize]
        };
        let chance = &mut r.chance[..self.hands];
        for (x, &b) in chance.iter_mut().zip(bucket) {
            *x = played[b as usize];
        }
        for (x, &b) in r.more_chance[..n].iter_mut().zip(&old.more) {
            *x = played[b as usize];
        }
        if before != self.first {
            for (x, &y) in chance.iter_mut().zip(&old.chance) {
                *x *= y;
            }
            for (x, &y) in r.more_chance[..n].iter_mut().zip(&old.more_chance) {
                *x *= y;
            }
        }
        let hands = &self.rounds[round];
        gather(
            self.game.buckets(round),
            &hands.bucket[..self.hands],
            chance,
            &mut r.mass,
        );
        for (&b, &x) in r.more[..n].iter().zip(&r.more_chance) {
            r.mass[b as usize] += x;
        }
    }

    /// Adds the strategies of every hand the player at `p` could hold to the sums, and notes
    /// what its `action` says about its hand ([`Average::Range`]).
    fn add_range(&mut self, p: Point, round: usize, action: usize, weight: f64) {
        let (seat, actions) = (p.seat as usize, p.actions as usize);
        let buckets = self.game.buckets(round);
        self.need_range(seat, round);
        let ranges = &mut *self.ranges;
        let mass = &ranges.seats[round * MAX_SEATS + seat].mass;
        let used = self.path.used as usize;
        assert!(used < PATH, "a betting tree too deep for the scratch");
        let (done, free) = ranges.path.split_at_mut(used);
        let new = &mut free[0];
        let (strategy, total) = ranges.strategy.split_at_mut(actions);
        let total = &mut total[0];
        let place = self.layout.member(p.group, 0, actions);
        self.core
            .regret
            .matching_rows(place.offset, buckets, strategy, total);
        // `total` now holds the chance of each bucket.
        let last = self.path.last[seat];
        if last == Path::NONE {
            let scale = 1.0 / mass[..buckets].iter().sum::<f32>();
            new[..buckets].fill(scale);
        } else {
            new[..buckets].copy_from_slice(&done[last as usize][..buckets]);
        }
        for b in 0..buckets {
            total[b] = mass[b] * new[b];
        }
        if let Some(sum) = place.sum {
            let _held = self.locks.map(|l| l.hold(p.group, &mut self.waits));
            self.core.sums.add_rows(sum, buckets, strategy, total, weight);
        }
        let played = &strategy[action];
        let mut all = 0.0;
        for b in 0..buckets {
            all += total[b] * played[b];
        }
        // The hand dealt plays `action`, so this is never 0, unless another thread changed the
        // regrets in between: then the action tells nothing.
        if all > 0.0 {
            let scale = 1.0 / all;
            for b in 0..buckets {
                new[b] *= played[b] * scale;
            }
        }
        self.path.last[seat] = used as u16;
        self.path.used += 1;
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
        let place = self.layout.member(p.group, 0, actions);
        self.core
            .regret
            .matching_rows(place.offset, buckets, strategy, next);
        let path = self.path;
        for a in 0..actions {
            self.path = path;
            let s = &strategy[a];
            for b in 0..buckets {
                next[b] = likely[b] * s[b];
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
        let _held = self.locks.map(|l| l.hold(p.group, &mut self.waits));
        self.core.regret.add_rows(place.offset, buckets, values);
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
        if self.range.is_some() {
            let round = self.game.point(id).round as usize;
            self.ranges.left[e.round] = self.path;
            self.ranges.before[round] = e.round;
            self.path.last = Path::START.last;
        }
        self.enter(id, value, rows);
        let bucket = &self.rounds[e.round].bucket[..self.hands];
        gather(e.buckets, bucket, value, out);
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
                    e.same.fill(0.0);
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
                    shown.as_flattened_mut().fill(0.0);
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
