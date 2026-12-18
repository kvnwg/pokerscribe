//! The menu error's sample (`bank menu`), and its shards.
//!
//! A sample takes, in each stratum (a street and a number of players, [`stratum`]), the first
//! `per[stratum]` on-tree candidates that solve, in an order drawn from a seed
//! ([`sample_order`]). A spot already in the output counts and isn't solved again, so a run
//! that stops can be started again. A spot whose solve fails is skipped, and the next one in
//! the order takes its place.
//!
//! **Shards.** One sample can be split among processes or machines: shard `k` of `n` takes the
//! places `i` of each stratum's order with `i < per[stratum]` and `i % n == k`, so the shards'
//! places are disjoint and together the sample's first `per[stratum]` places. A shard doesn't
//! replace a spot whose solve fails (it can't know whether another shard will need the next
//! place too). The merge: put the shards' outputs in one file, then run the same sample
//! without a shard on it. That run counts every spot the shards solved, and solves only what
//! takes a failed spot's place: none when every spot solved. The result is the unsharded
//! run's: every spot a shard solves is one the unsharded run takes (its places are among the
//! first `per[stratum]`, and the unsharded run takes every place before its last that solves),
//! and the merge run fills the rest as the unsharded run would. A reference solve gives the
//! same answer on any number of threads (`subgame`'s turn solves, the multiway solver's
//! batches), so the figures are the same too, the solve's seconds apart
//! (`tests/sample.rs`).
//!
//! The order's key is a hash of the id (FNV-1a) started from the seed. Its last step moves the
//! key by less than 2^48 of its 2^64, so ids that differ only in their last character sit next
//! to each other in the order (two decisions of one hand, `...-11` and `...-12`); ids that
//! differ earlier are spread. A simulation of five lineups of equal size with the harvest's ids
//! found the first 30 and 100 places balanced among them at the seeds tried. The key is kept as
//! it is, so S0's sample stays reproducible.

use std::collections::{BTreeMap, HashSet};

use crate::bank::street_letter;
use crate::{Class, Spot};

/// A spot's stratum in a sample: its street's letter and the players in the hand at the
/// decision (`t2`, `r2`, `r3`).
pub fn stratum(spot: &Spot) -> String {
    format!("{}{}", street_letter(spot.street()), spot.players())
}

/// Shard `index` of `count` (`--shard index/count`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Shard {
    pub index: usize,
    pub count: usize,
}

impl Shard {
    /// `K/N`, with `0 <= K < N`.
    pub fn parse(s: &str) -> Result<Shard, String> {
        let bad = || format!("--shard: {s:?} is not K/N with 0 <= K < N");
        let (k, n) = s.split_once('/').ok_or_else(bad)?;
        let index: usize = k.trim().parse().map_err(|_| bad())?;
        let count: usize = n.trim().parse().map_err(|_| bad())?;
        if count == 0 || index >= count {
            return Err(bad());
        }
        Ok(Shard { index, count })
    }

    /// Whether the shard takes the spot at `place` of its stratum's order, when the sample
    /// asks `want` of the stratum.
    pub fn takes(&self, place: usize, want: usize) -> bool {
        place < want && place % self.count == self.index
    }

    /// How many of the stratum's first `want` places the shard takes.
    pub fn share(&self, want: usize) -> usize {
        if self.index >= want {
            0
        } else {
            (want - self.index).div_ceil(self.count)
        }
    }
}

/// The sample's order: the on-tree candidates with their menu, sorted by a hash of each id
/// with the seed. A spot's place among the others depends on its id and the seed only, so
/// leaving candidates out keeps the order of the rest.
pub fn sample_order(candidates: &[Spot], seed: u64) -> Vec<&Spot> {
    by_seed(
        candidates
            .iter()
            .filter(|s| s.class == Class::OnTree && s.menu.is_some())
            .collect(),
        seed,
    )
}

/// `pool` sorted by the sample order's key ([`order_key`]).
pub fn by_seed(mut pool: Vec<&Spot>, seed: u64) -> Vec<&Spot> {
    pool.sort_by_key(|s| order_key(&s.id, seed));
    pool
}

/// The sample order's key of a spot: a hash of its id with the seed.
pub fn order_key(id: &str, seed: u64) -> u64 {
    let mut h = seed ^ 0x9E37_79B9_7F4A_7C15;
    for b in id.bytes() {
        h = (h ^ b as u64).wrapping_mul(0x100_0000_01B3);
    }
    h
}

/// A stratum's count after a walk: the spots the walk asked for (`per[stratum]`, or the
/// shard's share of it) and those in the output (already there or solved now).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Count {
    pub want: usize,
    pub have: usize,
}

/// Walks the sample (with `shard`, its share), calling `solve` on each spot to solve in
/// order; `solve` returns whether the spot solved (and was written). Spots whose ids are in
/// `done` are counted, not solved. Returns each stratum of `per` with its count.
pub fn walk<'a>(
    candidates: &'a [Spot],
    per: &BTreeMap<String, usize>,
    seed: u64,
    shard: Option<Shard>,
    done: &HashSet<String>,
    solve: impl FnMut(&'a Spot) -> bool,
) -> BTreeMap<String, Count> {
    walk_order(
        sample_order(candidates, seed),
        |s| stratum(s),
        per,
        shard,
        done,
        solve,
    )
}

/// [`walk`] over any `order`, each spot in the stratum `stratum_of` gives it (the
/// abstraction errors' sample, `bank errors`: every candidate of a uniform harvest, by
/// `crate::errors::Attributes::stratum`).
pub fn walk_order<'a>(
    order: Vec<&'a Spot>,
    stratum_of: impl Fn(&Spot) -> String,
    per: &BTreeMap<String, usize>,
    shard: Option<Shard>,
    done: &HashSet<String>,
    mut solve: impl FnMut(&'a Spot) -> bool,
) -> BTreeMap<String, Count> {
    let mut counts: BTreeMap<String, Count> = per
        .iter()
        .map(|(k, &want)| {
            let want = shard.map_or(want, |s| s.share(want));
            (k.clone(), Count { want, have: 0 })
        })
        .collect();
    // Each stratum's next place in the order.
    let mut place: BTreeMap<String, usize> = BTreeMap::new();
    for spot in order {
        let key = stratum_of(spot);
        let Some(&want) = per.get(&key) else {
            continue;
        };
        let at = place.entry(key.clone()).or_default();
        let here = *at;
        *at += 1;
        let count = counts.get_mut(&key).expect("every stratum of per");
        match shard {
            Some(s) if !s.takes(here, want) => continue,
            None if count.have >= want => continue,
            _ => {}
        }
        if done.contains(&spot.id) || solve(spot) {
            count.have += 1;
        }
    }
    counts
}
