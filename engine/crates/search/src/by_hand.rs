//! What every hand gets from somebody who goes on as one of several files does, each hand by itself (`lean-ends=hand`, [`crate::lean`]).
//!
//! **Why.** The tables of [`crate::live`] say what a class of our hands is worth against a class of the other player's, about twenty hands in each. Where the other player answers
//! freely that is good enough. Whoever leans on the files takes the best move against them, and then what is wrong for the class is made with all twenty hands
//! (`docs/research/runs/lean_on_several/BY_HAND.md`).
//!
//! **What.** What a file does after the end of a round hangs on nothing that the solve looks for. So one number is enough for each end of the round, each hand of ours and each of our ways
//! to go on: its share of the pot against all his hands there, each counted as often as the files bring it there. No classes, no drawn partners, and the cards that two hands
//! share are taken off exactly.
//!
//! **How.** On every drawn turn and river both players' hands are gone through by strength, with running sums over his hands, all of them and those with each card, for all ends of the whole hand
//! side by side.
//!
//! **The luck of the drawn cards.** How often each hand has the better one over all the cards to come is known exactly (the solve has a table of it). How much more often it had it on the
//! drawn ones is luck, and what it won by that is taken off again, hand by hand, as far as the two went together.

use rayon::prelude::*;

use super::{KeysOfAll, Parts, Rest, Runouts, NONE, PIECE};
use crate::cards::combo_cards;
use crate::equity::Equity;
use crate::leaf::CHOICES;

/// Ends side by side.
const WIDE: usize = 8;

/// What is added up for each hand over the drawn cards: how many hands it met, how many of them it beat (a tie is half a one), the three products of those two, and for each way
/// what it got, and that times the first two.
const ABOUT: usize = 5;
const EACH: usize = ABOUT + 3 * CHOICES;

const NOBODY: u32 = u32::MAX;

/// Who is met there, and on which cards.
pub(super) struct Meeting<'a> {
    pub on: &'a Runouts,
    /// The one who goes on as the files do: 0 out of position.
    pub him: usize,
    /// How many ways to go on the other one has, from the first on.
    pub ways: usize,
    /// His hands by the card groups of the files beside our own ([`Runouts::in_groups_of`]).
    pub keys: &'a [[KeysOfAll; 2]],
    /// For each of our hands, the same two cards among his.
    pub same: Vec<u32>,
    /// Both players' cards.
    pub cards: [Vec<[usize; 2]>; 2],
}

impl<'a> Meeting<'a> {
    pub fn new(on: &'a Runouts, him: usize, ways: usize, keys: &'a [[KeysOfAll; 2]]) -> Meeting<'a> {
        let same = on.combos[1 - him].iter().map(|c| on.combos[him].binary_search(c).map_or(NOBODY, |j| j as u32)).collect();
        let cards = [0, 1].map(|p: usize| on.combos[p].iter().map(|&c| combo_cards(c).map(usize::from)).collect());
        Meeting { on, him, ways, keys, same, cards }
    }
}

/// The ends of the rest of a hand, those that nobody gets to left out: first those where the better hand is paid, then those that pay the same whoever has it. Both parts are filled up to
/// whole numbers of [`WIDE`].
struct Columns {
    shown: usize,
    all: usize,
    /// What we get with the worse hand; how much more for a tie, and for the better hand than for a tie (the last two for the shown ones alone).
    lose: Vec<f32>,
    tie: Vec<f32>,
    win: Vec<f32>,
    /// `[turn, river]`: our chances by group, way and column.
    ours: [Vec<f32>; 2],
    /// By file, our own first: his by group and column. `None` for a file that can't follow the hand to here.
    his: Vec<Option<[Vec<f32>; 2]>>,
}

impl Columns {
    fn of(rest: &Rest, him: usize, files: &[Option<Parts>], ways: usize) -> Columns {
        let me = 1 - him;
        // Whether any group of the turn and any of the river get to an end by one of the first `lanes` ways.
        let gets = |parts: &Parts, lanes: usize, end: usize| parts.iter().all(|street| street.iter().any(|row| row[end * CHOICES..][..lanes].iter().any(|&x| x > 0.0)));
        let own = &*rest.parts[him];
        let there = |&e: &usize| gets(&rest.parts[me], ways, e) && (gets(own, 1, e) || files.iter().flatten().any(|parts| gets(parts, 1, e)));
        let (shown, same): (Vec<usize>, Vec<usize>) = (0..rest.ends()).filter(there).partition(|&e| rest.shares[e] != [rest.shares[e][0]; 3]);
        let mut ends: Vec<Option<usize>> = shown.into_iter().map(Some).collect();
        ends.resize(ends.len().next_multiple_of(WIDE), None);
        let shown = ends.len();
        ends.extend(same.into_iter().map(Some));
        ends.resize(ends.len().next_multiple_of(WIDE), None);
        let all = ends.len();
        // With the worse hand, a tie, the better one.
        let pays = |e: &Option<usize>| e.map_or([0.0; 3], |e| if me == 0 { rest.shares[e] } else { [1.0 - rest.shares[e][2], 1.0 - rest.shares[e][1], 1.0 - rest.shares[e][0]] });
        let pays: Vec<[f32; 3]> = ends.iter().map(pays).collect();
        let by = |parts: &Parts, lanes: usize| -> [Vec<f32>; 2] {
            [0, 1].map(|street: usize| {
                let mut out = vec![0f32; parts[street].len() * lanes * all];
                for (to, row) in out.chunks_exact_mut((lanes * all).max(1)).zip(&parts[street]) {
                    for (way, to) in to.chunks_exact_mut(all).enumerate() {
                        to.iter_mut().zip(&ends).for_each(|(x, e)| *x = e.map_or(0.0, |e| row[e * CHOICES + way]));
                    }
                }
                out
            })
        };
        Columns {
            shown,
            all,
            lose: pays.iter().map(|p| p[0]).collect(),
            tie: pays[..shown].iter().map(|p| p[1] - p[0]).collect(),
            win: pays[..shown].iter().map(|p| p[2] - p[1]).collect(),
            ours: by(&rest.parts[me], ways),
            his: std::iter::once(Some(by(own, 1))).chain(files.iter().map(|parts| parts.as_ref().map(|parts| by(parts, 1)))).collect(),
        }
    }
}

impl Rest {
    /// What part of the pot each of our hands gets on average from him, by way and hand (`[way][hand]`). `there`: by file, our own first, how often each of his hands is there as that
    /// file. `files`: how the files beside our own go on ([`Rest::beside`]). A hand that meets nobody gets 0.
    pub(super) fn by_hand(&self, files: &[Option<Parts>], meeting: &Meeting<'_>, there: &[Vec<f64>], equity: &Equity) -> Vec<f32> {
        let (him, n) = (meeting.him, meeting.same.len());
        let columns = Columns::of(self, him, files, meeting.ways);
        let there: Vec<Vec<f32>> = there.iter().map(|x| x.iter().map(|&x| x as f32).collect()).collect();
        let firsts: Vec<usize> = (0..meeting.on.len()).step_by(PIECE).collect();
        let mut sums = vec![0f64; n * EACH];
        for some in firsts.chunks(16) {
            let done: Vec<Vec<f64>> = some.par_iter().map(|&first| columns.piece(meeting, &there, first)).collect();
            done.iter().for_each(|piece| sums.iter_mut().zip(piece).for_each(|(a, b)| *a += b));
        }
        let exact = known(meeting, &there, equity);
        let mut out = vec![0f32; meeting.ways * n];
        for (i, (s, exact)) in sums.chunks_exact(EACH).zip(exact).enumerate().filter(|x| x.1 .0[0] > 0.0) {
            let (met, beat) = (s[0], s[1] / s[0]);
            // How far the hands beaten swung around their mean on the drawn cards, and below how far what a way got swung with them.
            let swing = s[4] - 2.0 * beat * s[3] + beat * beat * s[2];
            for (way, v) in s[ABOUT..].chunks_exact(3).take(meeting.ways).enumerate() {
                let mean = v[0] / met;
                let with = v[2] - beat * v[1] - mean * s[3] + mean * beat * s[2];
                let slope = if swing > 1e-9 * s[2] { with / swing } else { 0.0 };
                out[way * n + i] = (mean - slope * (beat - exact)) as f32;
            }
        }
        out
    }
}

/// How often each of our hands has the better one over all the cards to come, a tie half, against his hands that are there.
fn known(meeting: &Meeting<'_>, there: &[Vec<f32>], equity: &Equity) -> Vec<f64> {
    let (him, n) = (meeting.him, meeting.same.len());
    let weight: Vec<f64> = (0..equity.n[him]).map(|j| there.iter().map(|x| x[j] as f64).sum()).collect();
    let cards = &meeting.cards;
    let (mut all, mut with) = (0.0, [0f64; 52]);
    for (w, c) in weight.iter().zip(&cards[him]) {
        all += w;
        c.iter().for_each(|&c| with[c] += w);
    }
    // The table's shares are those of the player out of position.
    let mut won = vec![0f64; n];
    for (i, row) in equity.w.chunks_exact(equity.n[1]).enumerate() {
        match him {
            1 => won[i] = row.iter().zip(&weight).map(|(&x, w)| x as f64 * w).sum(),
            _ => won.iter_mut().zip(row).for_each(|(to, &x)| *to += x as f64 * weight[i]),
        }
    }
    let met = |i: usize| all - cards[1 - him][i].iter().map(|&c| with[c]).sum::<f64>() + weight.get(meeting.same[i] as usize).unwrap_or(&0.0);
    (0..n).map(|i| {
        let met = met(i);
        if met <= 1e-12 { 0.0 } else if him == 1 { won[i] / met } else { 1.0 - won[i] / met }
    }).collect()
}

/// Sums over his hands: of all of them, and of those with each card.
struct Running {
    wide: usize,
    all: Vec<f32>,
    with: Vec<f32>,
}

impl Running {
    fn new(wide: usize) -> Running {
        Running { wide, all: vec![0.0; wide], with: vec![0.0; 52 * wide] }
    }

    #[inline(always)]
    fn clear(&mut self) {
        self.all.fill(0.0);
        self.with.fill(0.0);
    }

    #[inline(always)]
    fn add(&mut self, row: &[f32], cards: [usize; 2]) {
        let w = self.wide;
        self.all.iter_mut().zip(row).for_each(|(to, x)| *to += x);
        for c in cards {
            self.with[c * w..][..w].iter_mut().zip(row).for_each(|(to, x)| *to += x);
        }
    }

    /// `to += pay * (those without these two cards)`; `own` is the row of the same two cards, which was taken off twice.
    #[inline(always)]
    fn pay(&self, to: &mut [f32], pay: &[f32], cards: [usize; 2], own: &[f32]) {
        let w = self.wide;
        let (to, pay, own, all) = (&mut to[..w], &pay[..w], &own[..w], &self.all[..w]);
        let (a, b) = (&self.with[cards[0] * w..][..w], &self.with[cards[1] * w..][..w]);
        for c in 0..w {
            to[c] += pay[c] * (all[c] - a[c] - b[c] + own[c]);
        }
    }
}

/// The product of three rows added up, [`WIDE`] sums side by side.
#[inline(always)]
fn added(a: &[f32], b: &[f32], c: &[f32]) -> f32 {
    let mut sums = [0f32; WIDE];
    for ((a, b), c) in a.chunks_exact(WIDE).zip(b.chunks_exact(WIDE)).zip(c.chunks_exact(WIDE)) {
        for l in 0..WIDE {
            sums[l] += a[l] * b[l] * c[l];
        }
    }
    sums.iter().sum()
}

impl Columns {
    /// The sums of [`PIECE`] runouts from `first` on, [`EACH`] a hand. The same bit for bit with and without wide registers.
    fn piece(&self, meeting: &Meeting<'_>, there: &[Vec<f32>], first: usize) -> Vec<f64> {
        #[cfg(target_arch = "x86_64")]
        if std::arch::is_x86_feature_detected!("avx2") {
            // SAFETY: the processor has AVX2, asked for one line above.
            return unsafe { self.piece_by_eight(meeting, there, first) };
        }
        self.piece_plain(meeting, there, first)
    }

    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    fn piece_by_eight(&self, meeting: &Meeting<'_>, there: &[Vec<f32>], first: usize) -> Vec<f64> {
        self.piece_plain(meeting, there, first)
    }

    #[inline(always)]
    fn piece_plain(&self, meeting: &Meeting<'_>, there: &[Vec<f32>], first: usize) -> Vec<f64> {
        let Meeting { on, him, ways, keys, same, cards } = meeting;
        let (him, ways, width) = (*him, *ways, self.all);
        let [ours, his] = [1 - him, him].map(|p| &cards[p]);
        let weight: Vec<f32> = (0..his.len()).map(|j| there.iter().map(|x| x[j]).sum()).collect();
        let mut sums = vec![0f64; ours.len() * EACH];
        // His chance to be there with a hand and to get to each end, a row a hand in the order of their strength, and one of zeros after them.
        let mut rows: Vec<f32> = Vec::new();
        let mut row_of = vec![NOBODY; his.len()];
        let (mut everybody, mut worse) = (Running::new(width), Running::new(self.shown));
        // The same for how many there are.
        let (mut counted, mut under) = (Running::new(1), Running::new(1));
        let (mut his_order, mut our_order): (Vec<usize>, Vec<usize>) = (Vec::new(), Vec::new());
        // For the hands of one strength: what is paid at each end, and whom they met and beat.
        let (mut paid, mut met): (Vec<f32>, Vec<[f32; 2]>) = (Vec::new(), Vec::new());
        for k in first..(first + PIECE).min(on.len()) {
            let (our_hands, his_hands) = (&on.hands[1 - him][k], &on.hands[him][k]);
            his_order.clear();
            his_order.extend((0..his.len()).filter(|&j| his_hands[j].0 != NONE && weight[j] > 0.0));
            his_order.sort_unstable_by_key(|&j| (his_hands[j].2, j));
            our_order.clear();
            our_order.extend((0..ours.len()).filter(|&i| our_hands[i].0 != NONE));
            our_order.sort_unstable_by_key(|&i| (our_hands[i].2, i));
            rows.clear();
            rows.resize((his_order.len() + 1) * width, 0.0);
            row_of.fill(NOBODY);
            [&mut everybody, &mut worse, &mut counted, &mut under].into_iter().for_each(Running::clear);
            let others = &keys[k][0];
            for (at, &j) in his_order.iter().enumerate() {
                row_of[j] = at as u32;
                let row = &mut rows[at * width..][..width];
                let own = (his_hands[j].0, his_hands[j].1);
                let theirs = &others.groups[others.of[j] as usize];
                for (file, (parts, there)) in self.his.iter().zip(there).enumerate().filter(|x| x.1 .1[j] > 0.0) {
                    let (parts, (turn, river)) = match parts {
                        Some(parts) => (parts, if file == 0 { own } else { theirs[file - 1] }),
                        None => (self.his[0].as_ref().expect("our own file follows the hand"), own),
                    };
                    let (turn, river) = (&parts[0][turn as usize * width..][..width], &parts[1][river as usize * width..][..width]);
                    let often = there[j];
                    for c in 0..width {
                        row[c] += often * (turn[c] * river[c]);
                    }
                }
                everybody.add(row, his[j]);
                counted.add(&weight[j..j + 1], his[j]);
            }
            let nothing = his_order.len();
            let (mut next, mut at) = (0, 0);
            while at < our_order.len() {
                let strength = our_hands[our_order[at]].2;
                let some = our_order[at..].iter().take_while(|&&i| our_hands[i].2 == strength).count();
                let equal = &our_order[at..at + some];
                at += some;
                let mut meet = |worse: &mut Running, under: &mut Running, until: &dyn Fn(u16) -> bool| {
                    while next < nothing && until(his_hands[his_order[next]].2) {
                        let j = his_order[next];
                        worse.add(&rows[next * width..][..self.shown], his[j]);
                        under.add(&weight[j..j + 1], his[j]);
                        next += 1;
                    }
                };
                meet(&mut worse, &mut under, &|x| x < strength);
                paid.clear();
                paid.resize(some * width, 0.0);
                // The row of the same two cards among his, and how often he is there with them.
                let twice = |i: usize| match same[i] {
                    NOBODY => (nothing, 0.0),
                    j if row_of[j as usize] == NOBODY => (nothing, 0.0),
                    j => (row_of[j as usize] as usize, weight[j as usize]),
                };
                met.clear();
                met.resize(some, [0.0; 2]);
                for ((&i, paid), [all, beat]) in equal.iter().zip(paid.chunks_exact_mut(width)).zip(&mut met) {
                    let (row, often) = twice(i);
                    everybody.pay(paid, &self.lose, ours[i], &rows[row * width..][..width]);
                    // His hand with the same two cards is never the worse one.
                    worse.pay(paid, &self.win, ours[i], &rows[nothing * width..][..self.shown]);
                    counted.pay(std::slice::from_mut(all), &[1.0], ours[i], &[often]);
                    under.pay(std::slice::from_mut(beat), &[0.5], ours[i], &[0.0]);
                }
                meet(&mut worse, &mut under, &|x| x == strength);
                for ((&i, paid), [all, beat]) in equal.iter().zip(paid.chunks_exact_mut(width)).zip(&mut met) {
                    let (row, often) = twice(i);
                    worse.pay(paid, &self.tie, ours[i], &rows[row * width..][..self.shown]);
                    under.pay(std::slice::from_mut(beat), &[0.5], ours[i], &[often]);
                    let (all, beat) = (*all as f64, *beat as f64);
                    let to = &mut sums[i * EACH..][..EACH];
                    for (to, x) in to.iter_mut().zip([all, beat, all * all, all * beat, beat * beat]) {
                        *to += x;
                    }
                    let (turn, river, _) = our_hands[i];
                    let (turn, river) = (&self.ours[0][turn as usize * ways * width..][..ways * width], &self.ours[1][river as usize * ways * width..][..ways * width]);
                    for (way, to) in to[ABOUT..].chunks_exact_mut(3).take(ways).enumerate() {
                        let got = added(&turn[way * width..][..width], &river[way * width..][..width], paid) as f64;
                        to.iter_mut().zip([got, got * all, got * beat]).for_each(|(to, x)| *to += x);
                    }
                }
            }
        }
        sums
    }
}

#[cfg(test)]
mod tests {
    use super::super::tests::{rest, Sums};
    use super::super::{Draw, GoesOn, Move};
    use super::*;
    use cfr::Rng;
    use nlhe::{Card, State, Street};
    use std::sync::Arc;

    /// Another file's card groups, which are all that is asked of it here.
    struct Other(Sums);

    impl GoesOn for Other {
        fn groups(&self, street: Street) -> u64 {
            abstract_game::Bucketer::num_buckets(&self.0, street)
        }

        fn group(&self, hole: [Card; 2], board: &[Card]) -> u64 {
            let moved = hole.map(|c| (c + 7) % 52);
            abstract_game::Bucketer::bucket(&self.0, moved, board)
        }

        fn place(&self, _: &State) -> Option<(u32, Vec<Move>)> {
            None
        }

        fn play(&self, _: u32, _: u64, _: &mut [f64]) {}
    }

    fn some_combos(rng: &mut Rng, board: &[Card], n: usize) -> Vec<usize> {
        let mut all: Vec<usize> = (0..crate::cards::NUM_COMBOS).filter(|&c| combo_cards(c).iter().all(|x| !board.contains(x))).collect();
        (0..n).for_each(|i| all.swap(i, i + (rng.next_f64() * (1000 - i) as f64) as usize));
        all.truncate(n);
        all.sort_unstable();
        all
    }

    fn equity_of(board: &[Card], combos: [&[usize]; 2]) -> Equity {
        if board.len() == 3 { crate::equity::flop_equity(board, combos) } else { crate::equity::turn_equity(board, combos) }
    }

    /// Over all the cards to come every hand gets what all pairs of hands say, each worked out by itself: in and out of position, with files that can follow the hand and one that
    /// can't, hands of his that are ours too, ties, and ends that pay whatever the cards say.
    #[test]
    fn every_hand_gets_what_all_pairs_of_hands_say() {
        let mut rng = Rng::new(5);
        for (board, runouts, [n0, n1]) in [(vec![5, 18, 40, 51], 48, [150, 170]), (vec![5, 18, 40], 2352, [24, 30])] {
            let combos = [some_combos(&mut rng, &board, n0), some_combos(&mut rng, &board, n1)];
            let draw = Draw { runouts, partners: 0, seed: 3 };
            let groups = [6usize, 9];
            let on = Runouts::new(&Sums(groups[0] as u64, groups[1] as u64), &board, [&combos[0], &combos[1]], &draw);
            let equity = equity_of(&board, [&combos[0], &combos[1]]);
            let other = Other(Sums(4, 5));
            for him in [0, 1] {
                let (me, ends) = (1 - him, 13);
                let mut whole = rest(&mut rng, ends, groups, false);
                // Three folds, one pays the better hand all there is, and nobody gets to one of them.
                whole.shares[..3].iter_mut().for_each(|s| *s = [s[0]; 3]);
                let parts = |rng: &mut Rng| -> Parts { Arc::unwrap_or_clone(rest(rng, ends, [4, 5], false).parts[0].clone()) };
                let files = [Some(parts(&mut rng)), None];
                let there: Vec<Vec<f64>> = (0..3).map(|f| combos[him].iter().enumerate().map(|(j, _)| if j % 7 == f { 0.0 } else { rng.next_f64() }).collect()).collect();
                let keys = on.in_groups_of(him, &board, &[&other, &other]);
                for ways in [1, CHOICES] {
                    let meeting = Meeting::new(&on, him, ways, &keys);
                    let got = whole.by_hand(&files, &meeting, &there, &equity);
                    let (columns, there_too) = (Columns::of(&whole, him, &files, ways), there.iter().map(|x| x.iter().map(|&x| x as f32).collect()).collect::<Vec<Vec<f32>>>());
                    assert_eq!(columns.piece(&meeting, &there_too, 0), columns.piece_plain(&meeting, &there_too, 0), "wide registers change nothing");
                    let n = combos[me].len();
                    for (i, &mine) in combos[me].iter().enumerate() {
                        let (mut met, mut sum) = (0.0, [0.0; CHOICES]);
                        for (k, (ours, theirs)) in on.hands[me].iter().zip(&on.hands[him]).enumerate().filter(|x| x.1 .0[i].0 != NONE) {
                            let a = &ours[i];
                            for (j, b) in theirs.iter().enumerate().filter(|x| x.1 .0 != NONE) {
                                if combo_cards(combos[him][j]).iter().any(|c| combo_cards(mine).contains(c)) {
                                    continue;
                                }
                                met += there.iter().map(|x| x[j]).sum::<f64>();
                                // Who has the better hand, as the player out of position sees it.
                                let (out, inn) = if me == 0 { (a.2, b.2) } else { (b.2, a.2) };
                                let result = (out >= inn) as usize + (out > inn) as usize;
                                let alike = keys[k][0].groups[keys[k][0].of[j] as usize];
                                for e in 0..ends {
                                    let own = |p: &Parts, (t, r): (u16, u16)| (p[0][t as usize][e * CHOICES] * p[1][r as usize][e * CHOICES]) as f64;
                                    let plain = own(&whole.parts[him], (b.0, b.1));
                                    let his = there[0][j] * plain + there[1][j] * own(files[0].as_ref().unwrap(), alike[0]) + there[2][j] * plain;
                                    let share = whole.shares[e][result] as f64;
                                    let pays = if me == 0 { share } else { 1.0 - share };
                                    for (way, sum) in sum.iter_mut().enumerate().take(ways) {
                                        let (t, r) = (&whole.parts[me][0][a.0 as usize], &whole.parts[me][1][a.1 as usize]);
                                        *sum += (t[e * CHOICES + way] * r[e * CHOICES + way]) as f64 * his * pays;
                                    }
                                }
                            }
                        }
                        for (way, sum) in sum.iter().enumerate().take(ways) {
                            let want = if met > 0.0 { sum / met } else { 0.0 };
                            assert!((got[way * n + i] as f64 - want).abs() < 2e-5 * (1.0 + want.abs()), "{} cards, him {him}, hand {i}, way {way} of {ways}: {} and {want}", board.len(), got[way * n + i]);
                        }
                    }
                }
            }
        }
    }

    /// A hand that is checked down gets exactly its share of the pot, whatever cards were drawn: the luck of the drawn cards is taken off.
    #[test]
    fn the_luck_of_the_drawn_cards_is_taken_off() {
        let mut rng = Rng::new(9);
        let board = vec![2, 17, 33];
        let combos = [some_combos(&mut rng, &board, 70), some_combos(&mut rng, &board, 80)];
        let equity = equity_of(&board, [&combos[0], &combos[1]]);
        let sure = || Arc::new([vec![vec![1.0; CHOICES]; 3], vec![vec![1.0; CHOICES]; 4]]);
        let down = Rest { shares: vec![[0.0, 0.5, 1.0]], parts: [sure(), sure()], river: false, decisions: 0 };
        for him in [0, 1] {
            let there = vec![combos[him].iter().map(|_| rng.next_f64()).collect::<Vec<f64>>()];
            let on = Runouts::new(&Sums(3, 4), &board, [&combos[0], &combos[1]], &Draw { runouts: 20, partners: 0, seed: 1 });
            let keys = on.in_groups_of(him, &board, &[]);
            let meeting = Meeting::new(&on, him, 1, &keys);
            let got = down.by_hand(&[], &meeting, &there, &equity);
            let want = known(&meeting, &[there[0].iter().map(|&x| x as f32).collect()], &equity);
            assert!(got.iter().zip(&want).all(|(a, b)| (*a as f64 - b).abs() < 1e-4), "player {him}");
            assert!(want.iter().any(|x| *x > 0.6) && want.iter().any(|x| *x < 0.4));
        }
    }
}
