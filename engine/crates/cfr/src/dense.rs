//! The dense layout (Pluribus's, ROADMAP 4.1 item 4): information sets found by arithmetic on
//! their keys instead of through the index, and strategy sums kept only where the game asks
//! for them.
//!
//! A game whose information sets fall into groups of the same shape numbers its keys
//! `member * groups + group`: group `g` holds `sets` information sets of `actions` actions
//! each, all acting for one `player`. Both abstract games number their keys this way (a
//! decision point is a group, a bucket of its street a member). The regrets of a group are
//! laid out in member order, the groups one after the other in group order, so the first
//! slot of an information set is `first[g] + member * actions[g]`: no key is stored and no
//! index is probed. Strategy sums get the same layout in an array of their own, for the
//! groups marked `average` only (Pluribus: the first betting round).
//!
//! The arrays are the store's ([`crate::store`]): segments that double, allocated zeroed for
//! the whole layout when the solver is made. Memory the system has never been asked to
//! write takes none, so the regrets of information sets that play never reaches cost
//! nothing beyond the address space (by page: 4 KiB, or 2 MiB where huge pages back the
//! arrays). A group never straddles two segments; the few slots skipped to keep it so are
//! zeros.
//!
//! [`DenseLayout::with_free`] lays out a second set of regrets behind the first, for free
//! opponents ([`crate::MccfrConfig::free_opponents`]): group `g`'s are those of group
//! `groups + g`, for whoever asks for it by number. They have no strategy sums, no keys, and no
//! part in any count of information sets.

use crate::game::InfoKey;
use crate::store::fit;

/// One group of a [`DenseLayout`]: `sets` information sets of `actions` actions each, all
/// for `player`, with strategy sums kept if `average`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct DenseGroup {
    pub sets: u64,
    pub actions: usize,
    pub player: usize,
    pub average: bool,
}

/// Where one group's information sets are.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
#[repr(C)]
struct Group {
    /// First regret slot.
    first: u64,
    /// First strategy sum slot, or [`NO_SUMS`].
    first_sum: u64,
    sets: u32,
    actions: u16,
    player: u8,
}

const NO_SUMS: u64 = u64::MAX;

/// One information set's place in a dense layout.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct DensePlace {
    pub offset: usize,
    /// First strategy sum slot, if the layout keeps sums for the set.
    pub sum: Option<usize>,
    pub num_actions: usize,
    pub player: usize,
}

/// The dense layout of a game's information sets: see the module documentation.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct DenseLayout {
    /// The groups, and behind them the free opponents' in the same order, if there are any.
    groups: Vec<Group>,
    /// The groups themselves.
    own: usize,
    info_sets: u64,
    /// Slots that belong to an information set, regrets and sums.
    slots: u64,
    sum_slots: u64,
    /// One past the last slot laid out, skipped slots included.
    used: usize,
    used_sums: usize,
}

impl DenseLayout {
    /// The layout of `groups`, given in group order.
    pub fn new(groups: impl IntoIterator<Item = DenseGroup>) -> DenseLayout {
        let mut out = Vec::new();
        let (mut at, mut at_sum) = (0usize, 0usize);
        let (mut info_sets, mut slots, mut sum_slots) = (0u64, 0u64, 0u64);
        for g in groups {
            assert!(
                g.actions >= 1 && g.actions <= u16::MAX as usize,
                "a group's information sets have 1 to 65,535 actions"
            );
            assert!(
                g.sets <= u32::MAX as u64,
                "at most 2^32 - 1 sets in a group"
            );
            assert!(g.player <= u8::MAX as usize, "at most 256 players");
            let n = g.sets as usize * g.actions;
            let first = fit(at, n);
            at = first + n;
            let first_sum = if g.average {
                let s = fit(at_sum, n);
                at_sum = s + n;
                sum_slots += n as u64;
                s as u64
            } else {
                NO_SUMS
            };
            info_sets += g.sets;
            slots += n as u64;
            out.push(Group {
                first: first as u64,
                first_sum,
                sets: g.sets as u32,
                actions: g.actions as u16,
                player: g.player as u8,
            });
        }
        DenseLayout {
            own: out.len(),
            groups: out,
            info_sets,
            slots,
            sum_slots,
            used: at,
            used_sums: at_sum,
        }
    }

    /// This layout with a second set of regrets for free opponents, laid out behind the first
    /// as if its groups were given again.
    pub(crate) fn with_free(mut self) -> DenseLayout {
        assert!(!self.has_free(), "one set for free opponents is enough");
        assert!(self.own <= u32::MAX as usize / 2, "group numbers are 32-bit");
        for g in 0..self.own {
            let x = self.groups[g];
            let n = x.sets as usize * x.actions as usize;
            let first = fit(self.used, n);
            self.used = first + n;
            self.groups.push(Group {
                first: first as u64,
                first_sum: NO_SUMS,
                ..x
            });
        }
        self
    }

    /// Whether free opponents have regrets of their own here.
    pub fn has_free(&self) -> bool {
        self.groups.len() > self.own
    }

    /// Groups, not counting the free opponents'.
    pub fn groups(&self) -> usize {
        self.own
    }

    /// Group `g` as it was given (from [`DenseLayout::groups`] on: the free opponents').
    pub fn group(&self, g: usize) -> DenseGroup {
        let x = &self.groups[g];
        DenseGroup {
            sets: x.sets as u64,
            actions: x.actions as usize,
            player: x.player as usize,
            average: x.first_sum != NO_SUMS,
        }
    }

    /// Information sets in all groups.
    pub fn info_sets(&self) -> u64 {
        self.info_sets
    }

    /// Regret slots of all information sets, not counting the free opponents'.
    pub fn slots(&self) -> u64 {
        self.slots
    }

    /// Strategy sum slots: those of the groups that keep an average.
    pub fn sum_slots(&self) -> u64 {
        self.sum_slots
    }

    /// One past the last regret slot, slots skipped between segments and the free opponents'
    /// included.
    pub fn used_slots(&self) -> usize {
        self.used
    }

    /// One past the last strategy sum slot, skipped slots included.
    pub fn used_sum_slots(&self) -> usize {
        self.used_sums
    }

    /// Bytes the layout itself takes: a 24-byte record a group.
    pub fn bytes(&self) -> usize {
        self.groups.len() * std::mem::size_of::<Group>()
    }

    /// The key of member `member` of group `g`.
    #[inline]
    pub fn key(&self, g: usize, member: u64) -> InfoKey {
        member * self.own as u64 + g as u64
    }

    /// A number that changes with any group's shape: a checkpoint records it, so a run is
    /// never resumed with another layout.
    pub fn fingerprint(&self) -> u64 {
        let mut h = 0xcbf2_9ce4_8422_2325u64;
        let mut word = |w: u64| {
            h = (h ^ w).wrapping_mul(0x9E37_79B9_7F4A_7C15);
            h ^= h >> 29;
        };
        word(self.own as u64);
        for g in &self.groups {
            word(g.sets as u64);
            word(
                g.actions as u64
                    | (g.player as u64) << 16
                    | ((g.first_sum != NO_SUMS) as u64) << 24,
            );
        }
        h
    }

    /// Where the information set with `key` is, for a set of `num_actions` actions.
    #[inline]
    pub(crate) fn place(&self, key: InfoKey, num_actions: usize) -> DensePlace {
        let n = self.own as u64;
        let (g, member) = ((key % n) as usize, key / n);
        let x = &self.groups[g];
        assert!(
            member < x.sets as u64,
            "information set {key:#x} is member {member} of group {g}, which has {}",
            x.sets
        );
        debug_assert_eq!(
            x.actions as usize, num_actions,
            "information set {key:#x} seen with another action count than its group's"
        );
        let step = member as usize * x.actions as usize;
        DensePlace {
            offset: x.first as usize + step,
            sum: (x.first_sum != NO_SUMS).then(|| x.first_sum as usize + step),
            num_actions: x.actions as usize,
            player: x.player as usize,
        }
    }

    /// Where member `member` of group `group` is: [`DenseLayout::place`] for its key,
    /// without the division. A group number past the groups is a free opponent's.
    #[inline]
    pub(crate) fn member(&self, group: u32, member: usize, num_actions: usize) -> DensePlace {
        let x = &self.groups[group as usize];
        assert!(member < x.sets as usize && num_actions == x.actions as usize);
        let step = member * num_actions;
        DensePlace {
            offset: x.first as usize + step,
            sum: (x.first_sum != NO_SUMS).then(|| x.first_sum as usize + step),
            num_actions,
            player: x.player as usize,
        }
    }

    /// Every information set of groups `from..to`, in group then member order, as
    /// (key, place).
    pub(crate) fn sets_in(
        &self,
        from: usize,
        to: usize,
    ) -> impl Iterator<Item = (InfoKey, DensePlace)> + '_ {
        (from..to).flat_map(move |g| {
            let x = self.groups[g];
            (0..x.sets as u64).map(move |member| {
                let step = member as usize * x.actions as usize;
                (
                    self.key(g, member),
                    DensePlace {
                        offset: x.first as usize + step,
                        sum: (x.first_sum != NO_SUMS).then(|| x.first_sum as usize + step),
                        num_actions: x.actions as usize,
                        player: x.player as usize,
                    },
                )
            })
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn group(sets: u64, actions: usize, average: bool) -> DenseGroup {
        DenseGroup {
            sets,
            actions,
            player: 1,
            average,
        }
    }

    #[test]
    fn groups_follow_each_other_and_never_straddle_a_segment() {
        // 4,096 slots in the first segment: 1,000 x 3 fit, the next 400 x 3 don't.
        let layout = DenseLayout::new([
            group(1_000, 3, true),
            group(400, 3, false),
            group(5, 2, true),
        ]);
        assert_eq!(layout.groups(), 3);
        assert_eq!(layout.info_sets(), 1_405);
        assert_eq!(layout.slots(), 3_000 + 1_200 + 10);
        assert_eq!(layout.sum_slots(), 3_010);
        let p = layout.place(layout.key(0, 999), 3);
        assert_eq!((p.offset, p.sum, p.player), (2_997, Some(2_997), 1));
        // The second group starts the second segment, 1,096 slots skipped.
        let p = layout.place(layout.key(1, 0), 3);
        assert_eq!((p.offset, p.sum), (4_096, None));
        let p = layout.place(layout.key(2, 4), 2);
        assert_eq!((p.offset, p.sum), (4_096 + 1_200 + 8, Some(3_008)));
        assert_eq!(layout.used_slots(), 4_096 + 1_210);
        assert_eq!(layout.used_sum_slots(), 3_010);
        // Every set once, in order, at the place `place` gives.
        let all: Vec<_> = layout.sets_in(0, 3).collect();
        assert_eq!(all.len(), 1_405);
        for (key, p) in all {
            assert_eq!(layout.place(key, p.num_actions), p);
        }
        assert_eq!(layout.group(1), group(400, 3, false));
        // Another shape, another fingerprint.
        let other = DenseLayout::new([
            group(1_000, 3, true),
            group(400, 3, true),
            group(5, 2, true),
        ]);
        assert_ne!(layout.fingerprint(), other.fingerprint());
        assert_eq!(layout.fingerprint(), layout.clone().fingerprint());
    }

    #[test]
    fn free_opponents_come_behind_and_change_nothing_before_them() {
        let given = [group(1_000, 3, true), group(400, 3, false), group(5, 2, true)];
        let plain = DenseLayout::new(given);
        let both = plain.clone().with_free();
        assert!(both.has_free() && !plain.has_free());
        assert_eq!((both.groups(), both.info_sets(), both.slots()), (3, 1_405, plain.slots()));
        assert_eq!(both.used_sum_slots(), plain.used_sum_slots());
        assert!(both.sets_in(0, 3).eq(plain.sets_in(0, 3)));
        assert_ne!(both.fingerprint(), plain.fingerprint());
        // Theirs start where ours end, don't overlap, keep no sums and straddle no segment.
        let mut at = plain.used_slots();
        for (g, of) in given.iter().enumerate() {
            let first = both.member(3 + g as u32, 0, of.actions);
            let last = both.member(3 + g as u32, of.sets as usize - 1, of.actions);
            assert!(first.offset >= at && first.sum.is_none());
            at = last.offset + of.actions;
            assert!(crate::store::Cursor::fits(first.offset, at - first.offset));
        }
        assert_eq!(both.used_slots(), at);
    }

    #[test]
    #[should_panic(expected = "member 5 of group 2")]
    fn a_member_outside_its_group_is_refused() {
        let layout = DenseLayout::new([group(10, 2, true), group(10, 2, true), group(5, 2, true)]);
        layout.place(layout.key(2, 5), 2);
    }
}
