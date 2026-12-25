//! A thread's own copies of the busiest decision points.
//!
//! Every traversal passes the first decisions before the flop. With a lock for each visit
//! ([`crate::hands`]) all threads queue for those few rows, and a queue that has formed stays:
//! on 64 cores a run was stuck at a quarter of its speed
//! (`docs/research/runs/many_cores/README.md`). So each thread keeps copies of the rows it
//! passes most, reads and adds to its copies only, and *merges* them every few of its rounds:
//! under the row's lock it adds to the shared row what its copy gained since it was last read,
//! and reads the row again.
//!
//! **Nothing is lost.** What a copy gained goes into the shared row once, under the lock. All
//! copies are merged before the threads stop ([`Copies::settle`]), so whatever happens between
//! two stretches of training (a discount, a save, a strategy file, a stop) sees every update.
//!
//! **How old a number can be.** A row lacks at most what the other threads did since their
//! last merges: `threads x merge_every` rounds, 4,096 for 64 threads and 64 rounds. At the
//! start, when a few thousand rounds are most of the training, copies are merged more often:
//! never more than a sixteenth of the rounds so far are missing ([`Copies::end_round`]).
//!
//! **Which points.** Each thread counts for itself what it passes, over 64 rounds, first at its
//! start and again whenever its rounds have doubled, and copies the points it passed at least
//! once in [`SELDOM`] rounds. No thread knows another's choice, and none needs to.

use std::collections::HashMap;

use crate::dense::DenseLayout;
use crate::hands::Locks;
use crate::store::{fit, RegretStorage, Regrets, Sums};

/// Rounds over which a thread counts what it passes.
const COUNTED: u64 = 64;
/// A point passed less often than once in this many rounds stays shared.
const SELDOM: u64 = 8;
/// Copies a thread has at most.
const MOST: usize = 1024;
/// While training is young, at most this part of its rounds waits to be merged.
const YOUNG: u64 = 16;

#[derive(Clone, Copy, PartialEq)]
enum State {
    /// To be read before it is used.
    Old,
    /// Read at the last merge and not used since.
    Read,
    Used,
}

/// One decision point's copy.
struct Copy {
    group: u32,
    /// Its slots in the shared arrays, and in the thread's own (the same place for both).
    regrets: usize,
    sums: Option<usize>,
    slots: usize,
    own: usize,
    state: State,
}

/// Where a copy's numbers are in the thread's own arrays.
#[derive(Clone, Copy)]
pub(crate) struct Own {
    pub first: usize,
    pub sums: bool,
}

pub(crate) struct Copies {
    merge_every: u64,
    threads: u64,
    /// The thread's rounds, at its last merge, and when it counts again.
    rounds: u64,
    merged: u64,
    count_at: u64,
    /// Visits of each point while counting.
    visits: Option<HashMap<u32, u32>>,
    /// Copy numbers by decision point: open addressing, a quarter full at most.
    table: Vec<(u32, u32)>,
    copies: Vec<Copy>,
    /// The copies' regrets, the same as they were when last read, and what the thread added to
    /// the strategy sums since then.
    pub regrets: Regrets,
    seen: Regrets,
    pub sums: Sums,
    /// Copies merged so far.
    pub merges: u64,
}

const FREE: u32 = u32::MAX;

impl Copies {
    pub fn new(
        merge_every: u32,
        threads: usize,
        storage: RegretStorage,
        floor: Option<f64>,
    ) -> Copies {
        Copies {
            merge_every: merge_every as u64,
            threads: threads as u64,
            rounds: 0,
            merged: 0,
            count_at: 0,
            visits: Some(HashMap::new()),
            table: vec![(FREE, 0); 4],
            copies: Vec::new(),
            regrets: Regrets::new(storage, floor),
            seen: Regrets::new(storage, None),
            sums: Sums::new(),
            merges: 0,
        }
    }

    /// Points copied now.
    pub fn len(&self) -> usize {
        self.copies.len()
    }

    #[inline]
    fn cell(&self, group: u32) -> usize {
        let bits = self.table.len().trailing_zeros();
        (group.wrapping_mul(0x9E37_79B9) >> (32 - bits)) as usize
    }

    /// The copy of `group`, ready to be read and added to, if this thread has one.
    #[inline]
    pub fn find(&mut self, group: u32, shared: &Regrets) -> Option<Own> {
        if let Some(visits) = &mut self.visits {
            *visits.entry(group).or_default() += 1;
        }
        let mut i = self.cell(group);
        loop {
            let (g, k) = self.table[i];
            if g == FREE {
                return None;
            }
            if g == group {
                let c = &mut self.copies[k as usize];
                if c.state == State::Old {
                    shared.copy_to(c.regrets, &self.regrets, &self.seen, c.own, c.slots);
                }
                c.state = State::Used;
                return Some(Own {
                    first: c.own,
                    sums: c.sums.is_some(),
                });
            }
            i = (i + 1) & (self.table.len() - 1);
        }
    }

    /// The end of the thread's round, which was the run's round `t`: merges when it is time,
    /// and chooses the points anew when they have been counted.
    pub fn end_round(&mut self, t: u64, shared: &mut Shared<'_>) {
        self.rounds += 1;
        let every = (t / (YOUNG * self.threads)).clamp(1, self.merge_every);
        if self.rounds - self.merged >= every {
            self.merge(shared);
        }
        if self.visits.is_none() {
            if self.rounds >= self.count_at {
                self.visits = Some(HashMap::new());
                self.count_at = self.rounds;
            }
        } else if self.rounds >= self.count_at + COUNTED {
            self.settle(shared);
            self.choose(shared.layout);
            self.count_at = 2 * self.rounds;
        }
    }

    /// Merges everything and forgets what was read: from here on the shared rows are whole, and
    /// may be changed by others than this trainer's threads.
    pub fn settle(&mut self, shared: &mut Shared<'_>) {
        self.merge(shared);
        for c in &mut self.copies {
            c.state = State::Old;
        }
    }

    /// Merges every copy used since the last merge and reads it again. A copy that wasn't used
    /// is read again before its next use, so none is ever older than one merge.
    fn merge(&mut self, shared: &mut Shared<'_>) {
        self.merged = self.rounds;
        for c in &mut self.copies {
            if c.state != State::Used {
                c.state = State::Old;
                continue;
            }
            c.state = State::Read;
            self.merges += 1;
            let _held = shared.locks.hold(c.group, shared.waits);
            let regrets = shared.regrets;
            regrets.merge(c.regrets, &self.regrets, &self.seen, c.own, c.slots);
            if let Some(sums) = c.sums {
                shared.sums.merge(sums, &self.sums, c.own, c.slots);
            }
        }
    }

    /// Copies the points that were passed often enough from now on, the most used first. The
    /// old copies are merged.
    fn choose(&mut self, layout: &DenseLayout) {
        let visits = self.visits.take().unwrap_or_default();
        let mut often: Vec<(u32, u32)> = visits
            .into_iter()
            .filter(|&(_, n)| n as u64 * SELDOM >= COUNTED)
            .map(|(group, n)| (n, group))
            .collect();
        often.sort_unstable_by(|a, b| b.cmp(a));
        often.truncate(MOST);
        self.table = vec![(FREE, 0); (4 * often.len()).next_power_of_two().max(4)];
        self.copies.clear();
        let mut at = 0;
        for (_, group) in often {
            let g = layout.group(group as usize);
            let place = layout.member(group, 0, g.actions);
            let slots = g.sets as usize * g.actions;
            let own = fit(at, slots);
            at = own + slots;
            self.regrets.ensure(own);
            self.seen.ensure(own);
            self.sums.ensure(own);
            let mut i = self.cell(group);
            while self.table[i].0 != FREE {
                i = (i + 1) & (self.table.len() - 1);
            }
            self.table[i] = (group, self.copies.len() as u32);
            self.copies.push(Copy {
                group,
                regrets: place.offset,
                sums: place.sum,
                slots,
                own,
                state: State::Old,
            });
        }
    }
}

/// What a merge needs of the shared side.
pub(crate) struct Shared<'a> {
    pub layout: &'a DenseLayout,
    pub regrets: &'a Regrets,
    pub sums: &'a Sums,
    pub locks: &'a Locks,
    pub waits: &'a mut u64,
}
