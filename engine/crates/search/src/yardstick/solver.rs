//! The yardstick's solver: Linear CFR on drawn boards, every hand of a player carried at once, for any number of
//! players (`docs/research/runs/pluribus_yardstick/README.md`, section 2).
//!
//! **One pass** ([`Solver::pass`]) improves one player. A board is drawn, the tree is walked once with that player's hands as one
//! row of numbers, and everybody else's as rows of chances to have come here. What two hands are worth to each other at an ending
//! is one sweep over both rows in the order of their strength ([`Against::sweep`]).
//!
//! **What is exact and what isn't.** With two players a pass is exact but for the drawn cards. With more, each opponent's hands
//! are held against the player's own (the same card can't be in both), but not against each other's: the chance to beat two
//! opponents is the product of the two chances. That keeps an ending as cheap with five opponents as with one.
//!
//! **The information sets.** In the round the subgame starts in every hand is its own (before the flop: one of the 169 starting
//! hands). In later rounds it is the book's card group.
//!
//! **Where the subgame stops** ([`Kind::Leaf`]) every player with chips picks one of the four ways to play on
//! ([`crate::multi::rollout::CONTINUATIONS`]), the same wherever he can't tell the difference, and the rest of the hand is walked
//! by the book on the drawn board ([`super::beyond`]).

use abstract_game::Bucketer;
use cfr::Rng;
use nlhe::{Action, Card, Street, MAX_PLAYERS};

use super::beyond::{Beyond, LANES};
use crate::cards::{card_mask, combo_cards, eval_card, NUM_COMBOS};
use crate::multi::tree::{Kind, MultiTree};

pub const NONE: u16 = u16::MAX;

/// Card groups of the later rounds.
pub type Groups<'a> = &'a (dyn Bucketer + Sync);

/// How a solve is run.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct How {
    /// Boards drawn; on each, every player who decides is improved once.
    pub iterations: u32,
    /// Hands under this share of a range's largest weight are left out.
    pub prune: f64,
    /// A line that the others play together less often than this is followed only now and then, by how rare it is, and then counts as many
    /// times more: the same mean for less work. 0: every line, every time.
    pub rare: f32,
    pub seed: u64,
}

impl Default for How {
    fn default() -> How {
        How { iterations: 500, prune: 0.001, rare: 0.0, seed: 1 }
    }
}

/// A hand's cards in the sweeps: 0 to 51, and two more numbers for the blank hand at the end of every list.
const CARDS: usize = 54;

/// One player's hands in the subgame. The last one is blank: never held, always blocked. Whoever looks for a hand that isn't in the
/// list finds it, so that no loop has to ask.
#[derive(Clone, Debug)]
pub struct Holder {
    pub seat: usize,
    pub combos: Vec<u16>,
    pub cards: Vec<[Card; 2]>,
    /// Summing to 1.
    pub weight: Vec<f32>,
    /// The hand's own number in the first round: its place in the list, or before the flop one of 169.
    pub key: Vec<u16>,
    pub keys: usize,
    /// By combo index: the place in the list.
    pub place: Vec<u16>,
}

/// One of the 169 starting hands: pairs, then suited, then offsuit by both ranks.
pub fn starting_hand(hand: [Card; 2]) -> u16 {
    let (a, b) = (hand[0] / 4, hand[1] / 4);
    let (hi, lo) = (a.max(b) as u16, a.min(b) as u16);
    if hand[0] % 4 == hand[1] % 4 { hi * 13 + lo } else { lo * 13 + hi }
}

impl Holder {
    /// The hands of `range` (a weight a combo) that `board` doesn't block and that aren't under `prune` of the largest. `None` when
    /// nothing is left.
    pub fn new(seat: usize, range: &[f64], board: &[Card], prune: f64) -> Option<Holder> {
        let on = card_mask(board);
        let free = |c: &usize| card_mask(&combo_cards(*c)) & on == 0;
        let top = (0..NUM_COMBOS).filter(free).map(|c| range[c]).fold(0.0, f64::max);
        if top <= 0.0 {
            return None;
        }
        let list: Vec<usize> = (0..NUM_COMBOS).filter(free).filter(|&c| range[c] > 0.0 && range[c] >= prune * top).collect();
        let all: f64 = list.iter().map(|&c| range[c]).sum();
        let cards: Vec<[Card; 2]> = list.iter().map(|&c| combo_cards(c)).chain([[52, 53]]).collect();
        let mut place = vec![NONE; NUM_COMBOS];
        list.iter().enumerate().for_each(|(i, &c)| place[c] = i as u16);
        let (key, keys) = match board.len() {
            0 => (list.iter().map(|&c| starting_hand(combo_cards(c))).chain([0]).collect(), 169),
            _ => ((0..=list.len() as u16).collect(), list.len() + 1),
        };
        Some(Holder {
            seat,
            weight: list.iter().map(|&c| (range[c] / all) as f32).chain([0.0]).collect(),
            combos: list.iter().map(|&c| c as u16).chain([NONE]).collect(),
            cards,
            key,
            keys,
            place,
        })
    }

    /// Its hands, the blank one with them.
    pub fn len(&self) -> usize {
        self.combos.len()
    }

    pub fn is_empty(&self) -> bool {
        self.combos.len() < 2
    }
}

/// Where each hand of one holder stands in another's list, [by the first][by the second]: the blank hand if it isn't there.
pub struct Same(Vec<Vec<Vec<u16>>>);

impl Same {
    pub fn new(holders: &[Holder]) -> Same {
        let find = |a: &Holder, b: &Holder| -> Vec<u16> {
            let blank = b.len() as u16 - 1;
            a.combos.iter().map(|&c| if c == NONE { blank } else { b.place[c as usize].min(blank) }).collect()
        };
        Same(holders.iter().map(|a| holders.iter().map(|b| find(a, b)).collect()).collect())
    }
}

/// How the hand ends somewhere, in chips.
#[derive(Clone, Debug)]
pub struct End {
    /// The holders still in, a bit each.
    pub in_hand: u8,
    /// The pots: chips, and who can win them.
    pub pots: Vec<(f32, u8)>,
    /// What each holder has put in since the subgame started.
    pub put: [f32; MAX_PLAYERS],
}

impl End {
    /// `committed` by seat, of whom the `holders` (seats) with a bit in `in_hand` haven't folded. `start` is what each seat had put
    /// in when the subgame started.
    pub fn new(committed: &[u32], start: &[u32], holders: &[usize], in_hand: u8) -> End {
        let mut put = [0f32; MAX_PLAYERS];
        holders.iter().enumerate().for_each(|(k, &s)| put[k] = (committed[s] - start[s]) as f32);
        let mut levels: Vec<u32> = (0..holders.len()).filter(|k| in_hand >> k & 1 == 1).map(|k| committed[holders[k]]).collect();
        levels.sort_unstable();
        levels.dedup();
        let mut pots = Vec::with_capacity(levels.len());
        let mut under = 0;
        for (i, &level) in levels.iter().enumerate() {
            // Chips over the last level would belong to somebody who folded with more in; the last pot takes them.
            let top = if i + 1 == levels.len() { u32::MAX } else { level };
            let chips: u32 = committed.iter().map(|&c| c.min(top) - c.min(under)).sum();
            let who = (0..holders.len()).filter(|&k| in_hand >> k & 1 == 1 && committed[holders[k]] >= level).fold(0u8, |m, k| m | 1 << k);
            pots.push((chips as f32, who));
            under = level;
        }
        End { in_hand, pots, put }
    }
}

/// A hand in the order of strength.
#[derive(Clone, Copy, Debug)]
pub struct Hand {
    pub strength: u16,
    /// Its place in the holder's list.
    pub at: u16,
    pub cards: [Card; 2],
}

/// One drawn board as the solver needs it: who is blocked, the order of strength, the later rounds' groups.
pub struct Table {
    /// By holder: 1, or 0 when a drawn card is in the hand.
    pub free: Vec<Vec<f32>>,
    /// By holder: the hands that aren't blocked, weakest first, with their strength and cards.
    pub order: Vec<Vec<Hand>>,
    /// By holder and street: each hand's card group, the number after the last one for a blocked hand. Empty where nobody asks.
    pub groups: Vec<[Vec<u16>; 4]>,
}

impl Table {
    /// `board`: all five cards, of which the first `known` lie on the table when the subgame starts. `streets`: the rounds whose groups are
    /// asked for.
    pub fn new(holders: &[Holder], groups: Groups<'_>, board: &[Card; 5], known: usize, streets: [bool; 4]) -> Table {
        let drawn = card_mask(&board[known..]);
        let on = eval::Hand::from_cards(&board.map(eval_card));
        let mut t = Table { free: vec![], order: vec![], groups: vec![] };
        for h in holders {
            let blank = h.len() - 1;
            let free: Vec<f32> = h.cards[..blank].iter().map(|c| if card_mask(c) & drawn == 0 { 1.0 } else { 0.0 }).chain([0.0]).collect();
            let mut order: Vec<Hand> = (0..blank)
                .filter(|&i| free[i] > 0.0)
                .map(|i| {
                    let cards = h.cards[i];
                    Hand { strength: on.add(eval_card(cards[0])).add(eval_card(cards[1])).eval7().value(), at: i as u16, cards }
                })
                .collect();
            order.sort_unstable_by_key(|h| (h.strength as u32) << 16 | h.at as u32);
            let mut by = [vec![], vec![], vec![], vec![]];
            for street in [Street::Flop, Street::Turn, Street::River] {
                if streets[street.index()] {
                    let seen = &board[..street.board_len()];
                    let none = groups.num_buckets(street) as u16;
                    by[street.index()] = h.cards.iter().zip(&free).map(|(&c, &f)| if f > 0.0 { groups.bucket(c, seen) as u16 } else { none }).collect();
                }
            }
            t.free.push(free);
            t.order.push(order);
            t.groups.push(by);
        }
        t
    }
}

/// Chances summed up: by card held, and all of them.
struct Held {
    card: [f32; CARDS],
    all: f32,
}

impl Held {
    const NOBODY: Held = Held { card: [0.0; CARDS], all: 0.0 };

    #[inline(always)]
    fn add(&mut self, cards: [Card; 2], r: f32) {
        self.all += r;
        self.card[cards[0] as usize] += r;
        self.card[cards[1] as usize] += r;
    }

    /// Without those who hold one of these cards. A hand with both was taken out twice.
    #[inline(always)]
    fn without(&self, cards: [Card; 2]) -> f32 {
        self.all - self.card[cards[0] as usize] - self.card[cards[1] as usize]
    }
}

/// One player's hands against one opponent's chances.
pub struct Against<'a> {
    pub mine: &'a Holder,
    pub other: &'a Holder,
    /// Where the player's hands stand in the other's list.
    same: &'a [u16],
    /// Indices of the two into the [`Table`].
    who: [usize; 2],
}

impl<'a> Against<'a> {
    pub fn new(holders: &'a [Holder], same: &'a Same, me: usize, other: usize) -> Against<'a> {
        Against { mine: &holders[me], other: &holders[other], same: &same.0[me][other], who: [me, other] }
    }

    fn whole(&self, reach: &[f32]) -> Held {
        let mut held = Held::NOBODY;
        self.other.cards.iter().zip(reach).for_each(|(&c, &r)| held.add(c, r));
        held
    }

    /// The other's chances that the player's hand allows, multiplied into `out`.
    pub fn mass(&self, reach: &[f32], out: &mut [f32]) {
        let held = self.whole(reach);
        for ((&c, &same), o) in self.mine.cards.iter().zip(self.same).zip(out) {
            *o *= (held.without(c) + reach[same as usize]).max(0.0);
        }
    }

    /// Two hands are shown for one pot of `chips`, of which `put` came from each since the subgame's start: what the player's hands win,
    /// multiplied into `out`.
    fn show(&self, table: &Table, reach: &[f32], chips: f32, put: f32, out: &mut [f32], rows: &mut Rows) {
        let [me, you] = self.who;
        let theirs = &table.order[you];
        // The other's weaker hands twice and his equal ones once.
        let mut held = Held::NOBODY;
        let (mut a, mut b) = (0, 0);
        let mut won = rows.take(out.len());
        for h in &table.order[me] {
            while a < b && theirs[a].strength < h.strength {
                held.add(theirs[a].cards, reach[theirs[a].at as usize]);
                a += 1;
            }
            if a == b {
                while b < theirs.len() && theirs[b].strength < h.strength {
                    held.add(theirs[b].cards, 2.0 * reach[theirs[b].at as usize]);
                    b += 1;
                }
                a = b;
                while b < theirs.len() && theirs[b].strength == h.strength {
                    held.add(theirs[b].cards, reach[theirs[b].at as usize]);
                    b += 1;
                }
            }
            won[h.at as usize] = held.without(h.cards) + reach[self.same[h.at as usize] as usize];
        }
        let held = self.whole(reach);
        let half = 0.5 * chips;
        for (((&c, &same), &w), o) in self.mine.cards.iter().zip(self.same).zip(&won).zip(out) {
            *o *= half * w - put * (held.without(c) + reach[same as usize]);
        }
        rows.give(won);
    }

    /// For each of the player's hands that isn't blocked: the other's chances with a weaker hand, with an equal one, and with any.
    fn sweep(&self, table: &Table, reach: &[f32], out: &mut [[f32; 3]]) {
        let [me, you] = self.who;
        let theirs = &table.order[you];
        let (mut under, mut upto) = (Held::NOBODY, Held::NOBODY);
        let (mut a, mut b) = (0, 0);
        for h in &table.order[me] {
            while a < theirs.len() && theirs[a].strength < h.strength {
                under.add(theirs[a].cards, reach[theirs[a].at as usize]);
                a += 1;
            }
            while b < theirs.len() && theirs[b].strength <= h.strength {
                upto.add(theirs[b].cards, reach[theirs[b].at as usize]);
                b += 1;
            }
            let (w, e) = (under.without(h.cards), upto.without(h.cards) + reach[self.same[h.at as usize] as usize]);
            out[h.at as usize] = [w.max(0.0), (e - w).max(0.0), 0.0];
        }
        let held = self.whole(reach);
        for ((&c, &same), o) in self.mine.cards.iter().zip(self.same).zip(out) {
            o[2] = (held.without(c) + reach[same as usize]).max(0.0);
        }
    }
}

/// Rows of numbers that are used again and again.
#[derive(Default)]
pub struct Rows(Vec<Vec<f32>>, Vec<Vec<[f32; 3]>>);

impl Rows {
    fn take3(&mut self, len: usize) -> Vec<[f32; 3]> {
        let mut v = self.1.pop().unwrap_or_default();
        v.clear();
        v.resize(len, [0.0; 3]);
        v
    }

    /// `len` zeros.
    pub fn take(&mut self, len: usize) -> Vec<f32> {
        let mut v = self.0.pop().unwrap_or_default();
        v.clear();
        v.resize(len, 0.0);
        v
    }

    pub fn give(&mut self, v: Vec<f32>) {
        self.0.push(v);
    }
}

/// What the player's hands win at an ending, in chips times the others' chances: `reach` by holder (nothing for the player), `scale`
/// what the opponents who are out leave of it.
#[allow(clippy::too_many_arguments)]
pub fn worth(holders: &[Holder], same: &Same, table: &Table, me: usize, end: &End, reach: &[Vec<f32>], scale: &[f32], out: &mut [f32], rows: &mut Rows) {
    let put = end.put[me];
    let others = || (0..holders.len()).filter(|&k| k != me && end.in_hand >> k & 1 == 1);
    out.copy_from_slice(scale);
    let against = |k: usize| Against::new(holders, same, me, k);
    if end.in_hand >> me & 1 == 0 {
        others().for_each(|k| against(k).mass(&reach[k], out));
        out.iter_mut().for_each(|x| *x *= -put);
        return;
    }
    if end.in_hand == 1 << me {
        let win = end.pots.iter().map(|p| p.0).sum::<f32>() - put;
        out.iter_mut().for_each(|x| *x *= win);
        return;
    }
    if let ([(chips, _)], 2) = (&end.pots[..], end.in_hand.count_ones()) {
        let k = others().next().expect("the other one");
        return against(k).show(table, &reach[k], *chips, put, out, rows);
    }
    let mut met = [const { Vec::new() }; MAX_PLAYERS];
    for k in others() {
        met[k] = rows.take3(holders[me].len());
        against(k).sweep(table, &reach[k], &mut met[k]);
    }
    for (h, x) in out.iter_mut().enumerate() {
        if *x == 0.0 {
            continue;
        }
        let mut all = 1.0;
        others().for_each(|k| all *= met[k][h][2]);
        let mut won = 0.0;
        for &(chips, who) in &end.pots {
            if who >> me & 1 == 0 {
                continue;
            }
            // By how many tie with him: the chance that nobody beats him.
            let mut ties = [0f32; MAX_PLAYERS];
            ties[0] = 1.0;
            let mut out_of_it = 1.0;
            let mut most = 0;
            for k in others() {
                let [w, t, m] = met[k][h];
                if who >> k & 1 == 0 {
                    out_of_it *= m;
                    continue;
                }
                most += 1;
                for i in (0..=most).rev() {
                    ties[i] = ties[i] * w + if i > 0 { ties[i - 1] * t } else { 0.0 };
                }
            }
            won += chips * out_of_it * ties[..=most].iter().enumerate().map(|(i, p)| p / (i + 1) as f32).sum::<f32>();
        }
        *x *= won - put * all;
    }
    met.into_iter().filter(|m| !m.is_empty()).for_each(|m| rows.1.push(m));
}

/// A node, as the walk reads it.
struct Spot {
    kind: Kind,
    /// The holder who acts.
    who: usize,
    street: usize,
    next: Vec<u32>,
    /// The move that gives up.
    fold: Option<usize>,
    /// Where its numbers stand, and how many keys it has.
    at: usize,
    keys: usize,
    end: Option<End>,
}

/// The numbers of an information set, [by move][by key].
pub struct Solver<'a> {
    pub tree: &'a MultiTree,
    pub holders: Vec<Holder>,
    same: Same,
    /// How often the others play the line that is being walked, never less than [`How::rare`].
    path: f32,
    groups: Groups<'a>,
    board: Vec<Card>,
    beyond: Option<Beyond<'a>>,
    spots: Vec<Spot>,
    /// The holders who decide somewhere.
    deciders: Vec<usize>,
    streets: [bool; 4],
    regret: Vec<f32>,
    sum: Vec<f32>,
    /// By spot (its place in `leaf_at`) and holder: the regrets of the four ways to play on, [by way][by key].
    leaf_at: Vec<[usize; MAX_PLAYERS]>,
    leaf_regret: Vec<f32>,
    how: How,
    rng: Rng,
    rows: Rows,
    done: u32,
    /// Boards of the next card in a shuffled order, so that each comes up equally often.
    deck: Vec<Card>,
    /// The table of a board that is all there.
    fixed: Option<Table>,
    /// A hand whose moves stand: holder, its place in the list, and by spot the chances.
    pub held: Option<(usize, usize, Vec<(u32, Vec<f32>)>)>,
    /// Everybody plays the average and nothing is learned ([`Solver::moves_worth`]).
    judging: bool,
}

/// Regret matching in rows: `out` [by move][by key], from the regrets in the same form. Each row of `out` is `stride` long, at least the
/// keys, and what is over stays as it is.
fn matched(regret: &[f32], keys: usize, out: &mut [f32], stride: usize) {
    let n = regret.len() / keys;
    let mut sum = [0f32; MOST_KEYS];
    let sum = &mut sum[..keys];
    for (o, r) in out.chunks_exact_mut(stride).zip(regret.chunks_exact(keys)) {
        for ((o, &r), s) in o.iter_mut().zip(r).zip(&mut *sum) {
            *o = r.max(0.0);
            *s += *o;
        }
    }
    // Nothing to be sorry for: every move alike.
    let even = 1.0 / n as f32;
    sum.iter_mut().for_each(|s| *s = if *s > 0.0 { 1.0 / *s } else { 0.0 });
    for o in out.chunks_exact_mut(stride) {
        for (o, &s) in o[..keys].iter_mut().zip(&*sum) {
            *o = if s > 0.0 { *o * s } else { even };
        }
    }
}

/// The most hands or groups an information set's row can have.
const MOST_KEYS: usize = 1 << 14;

impl<'a> Solver<'a> {
    /// A solve of `tree` (from its root's round, `board` the cards on the table there), `ranges` a weight a combo by seat. `None` when
    /// somebody has no hand left.
    pub fn new(tree: &'a MultiTree, board: &[Card], ranges: &[Vec<f64>], groups: Groups<'a>, beyond: Option<Beyond<'a>>, how: How) -> Option<Solver<'a>> {
        let seats: Vec<usize> = (0..tree.num_seats()).filter(|s| tree.holders() >> s & 1 == 1).collect();
        let holders = seats.iter().map(|&s| Holder::new(s, &ranges[s], board, how.prune)).collect::<Option<Vec<_>>>()?;
        let place = |seat: usize| seats.iter().position(|&s| s == seat).expect("in the hand");
        let root = tree.node(0).street.index();
        let mut streets = [false; 4];
        let (mut size, mut leaves, mut leaf_at) = (0, 0, vec![]);
        let mut spots = Vec::with_capacity(tree.len());
        for id in 0..tree.len() as u32 {
            let node = tree.node(id);
            let mut spot = Spot { kind: node.kind, who: 0, street: node.street.index(), next: vec![], fold: None, at: 0, keys: 0, end: None };
            match node.kind {
                Kind::Decision => {
                    spot.who = place(node.seat as usize);
                    let n = tree.num_actions(id);
                    spot.next = (0..n).map(|i| tree.child(id, i)).collect();
                    spot.fold = tree.actions(id).position(|a| a == Action::Fold);
                    spot.keys = if spot.street == root { holders[spot.who].keys } else { groups.num_buckets(node.street) as usize };
                    streets[spot.street] |= spot.street != root;
                    (spot.at, size) = (size, size + n * spot.keys);
                }
                Kind::Chance => spot.next = vec![tree.chance_child(id)],
                Kind::Terminal => {
                    let e = tree.ending(id);
                    let in_hand = seats.iter().enumerate().fold(0u8, |m, (k, &s)| m | (e.contenders >> s & 1) << k);
                    spot.end = Some(End::new(&e.committed[..tree.num_seats()], tree.root_committed(), &seats, in_hand));
                }
                Kind::Leaf => {
                    let mut at = [usize::MAX; MAX_PLAYERS];
                    for (k, h) in holders.iter().enumerate().filter(|(k, _)| tree.choosers(id) >> seats[*k] & 1 == 1) {
                        at[k] = leaves;
                        leaves += LANES * h.keys;
                    }
                    spot.at = leaf_at.len();
                    leaf_at.push(at);
                }
            }
            spots.push(spot);
        }
        if beyond.is_some() {
            // The book is asked for its groups from the leaf's round on.
            for s in root.max(1)..4 {
                streets[s] = true;
            }
        }
        let deciders = (0..seats.len()).filter(|&k| tree.deciders() >> seats[k] & 1 == 1).collect();
        Some(Solver {
            tree,
            same: Same::new(&holders),
            path: 1.0,
            holders,
            groups,
            board: board.to_vec(),
            beyond,
            spots,
            deciders,
            streets,
            regret: vec![0.0; size],
            sum: vec![0.0; size],
            leaf_at,
            leaf_regret: vec![0.0; leaves],
            how,
            rng: Rng::new(crate::cards::mix(how.seed ^ 0x7961_7264)),
            rows: Rows::default(),
            done: 0,
            deck: vec![],
            fixed: None,
            held: None,
            judging: false,
        })
    }

    /// Runs the solve to its end.
    pub fn run(&mut self) {
        while self.done < self.how.iterations {
            self.iterate();
        }
    }

    /// One board, and a pass for every player who decides.
    pub fn iterate(&mut self) {
        self.done += 1;
        let table = match self.fixed.take() {
            Some(t) => t,
            None => {
                let board = self.draw();
                Table::new(&self.holders, self.groups, &board, self.board.len(), self.streets)
            }
        };
        for i in 0..self.deciders.len() {
            self.pass(&table, self.deciders[i]);
        }
        if self.board.len() == 5 {
            self.fixed = Some(table);
        }
    }

    /// Five cards: those on the table, the next one from the shuffled deck, the rest at random.
    fn draw(&mut self) -> [Card; 5] {
        let mut out = [0; 5];
        let known = self.board.len();
        out[..known].copy_from_slice(&self.board);
        if known < 5 {
            if self.deck.is_empty() {
                self.deck = (0..52).filter(|c| !self.board.contains(c)).collect();
                for i in (1..self.deck.len()).rev() {
                    let j = (self.rng.next_f64() * (i + 1) as f64) as usize;
                    self.deck.swap(i, j);
                }
            }
            out[known] = self.deck.pop().expect("a card");
            for i in known + 1..5 {
                out[i] = loop {
                    let c = (self.rng.next_f64() * 52.0) as Card;
                    if !out[..i].contains(&c) {
                        break c;
                    }
                };
            }
        }
        out
    }

    /// Improves one player on one board.
    fn pass(&mut self, table: &Table, me: usize) {
        let mut reach: Vec<Vec<f32>> = self.holders.iter().zip(&table.free).map(|(h, f)| h.weight.iter().zip(f).map(|(w, f)| w * f).collect()).collect();
        let own = std::mem::take(&mut reach[me]);
        let mut scale = table.free[me].clone();
        let mut out = self.rows.take(own.len());
        self.path = 1.0;
        self.walk(table, me, 0, &own, &mut reach, &mut scale, &mut out);
        self.rows.give(out);
    }

    /// The keys of a spot for a holder's hands: his own hands, or the round's groups.
    fn keys<'t>(&self, table: &'t Table, spot: &Spot, holder: &'t [u16]) -> &'t [u16] {
        if spot.street == self.tree.node(0).street.index() { holder } else { &table.groups[spot.who][spot.street] }
    }

    /// The chances of every move for every hand at a spot, [by move][by hand]. Blocked hands get 0.
    fn chances(&mut self, table: &Table, id: u32, average: bool) -> Vec<f32> {
        let spot = &self.spots[id as usize];
        let (n, hands) = (spot.next.len(), self.holders[spot.who].len());
        let numbers = if average { &self.sum } else { &self.regret };
        let from = &numbers[spot.at..spot.at + n * spot.keys];
        let first = spot.street == self.tree.node(0).street.index();
        // For the judge: a hand that the average never brings here plays what it learned here, as in [`Solver::strategy`], and not any move alike.
        let regret = &self.regret[spot.at..spot.at + n * spot.keys];
        let learned = |by_key: &mut [f32], stride: usize| {
            if !(average && self.judging) {
                return;
            }
            for key in (0..spot.keys).filter(|k| (0..n).all(|a| from[a * spot.keys + k] == 0.0)) {
                let good = |a: usize| regret[a * spot.keys + key].max(0.0);
                let all: f32 = (0..n).map(good).sum();
                if all > 0.0 {
                    (0..n).for_each(|a| by_key[a * stride + key] = good(a) / all);
                }
            }
        };
        let mut out = if first && !self.board.is_empty() {
            let mut by_key = self.rows.take(n * spot.keys);
            matched(from, spot.keys, &mut by_key, spot.keys);
            learned(&mut by_key, spot.keys);
            by_key
        } else {
            // One number more in every row: 0, for the blocked hands.
            let stride = spot.keys + 1;
            let mut by_key = self.rows.take(n * stride);
            matched(from, spot.keys, &mut by_key, stride);
            learned(&mut by_key, stride);
            let mut out = self.rows.take(n * hands);
            let keys = self.keys(table, spot, &self.holders[spot.who].key);
            for (o, k) in out.chunks_exact_mut(hands).zip(by_key.chunks_exact(stride)) {
                o.iter_mut().zip(keys).for_each(|(o, &key)| *o = k[key as usize]);
            }
            self.rows.give(by_key);
            out
        };
        if let Some((who, hand, moves)) = &self.held {
            if *who == self.spots[id as usize].who {
                if let Some((_, p)) = moves.iter().find(|m| m.0 == id) {
                    p.iter().enumerate().for_each(|(a, &p)| out[a * hands + hand] = p);
                }
            }
        }
        out
    }

    /// What the player's hands are worth at a node, into `out`: chips since the subgame's start, times the others' chances.
    #[allow(clippy::too_many_arguments)]
    fn walk(&mut self, table: &Table, me: usize, id: u32, own: &[f32], reach: &mut [Vec<f32>], scale: &mut Vec<f32>, out: &mut [f32]) {
        let spot = &self.spots[id as usize];
        let (kind, who, n, first) = (spot.kind, spot.who, spot.next.len(), spot.street == self.tree.node(0).street.index());
        match kind {
            Kind::Terminal => {
                let end = spot.end.as_ref().expect("an ending");
                worth(&self.holders, &self.same, table, me, end, reach, scale, out, &mut self.rows);
            }
            Kind::Chance => {
                let next = spot.next[0];
                self.walk(table, me, next, own, reach, scale, out);
            }
            Kind::Leaf => self.leaf(table, me, id, own, reach, scale, out),
            Kind::Decision if who == me => {
                let hands = own.len();
                let p = self.chances(table, id, self.judging);
                let mut values = self.rows.take(n * hands);
                for a in 0..n {
                    let (next, folds) = (self.spots[id as usize].next[a], self.spots[id as usize].fold == Some(a));
                    let v = &mut values[a * hands..(a + 1) * hands];
                    if folds {
                        self.given_up(me, next, reach, scale, v);
                        continue;
                    }
                    let mut mine = self.rows.take(hands);
                    mine.iter_mut().zip(own).zip(&p[a * hands..]).for_each(|((m, o), p)| *m = o * p);
                    self.walk(table, me, next, &mine, reach, scale, v);
                    self.rows.give(mine);
                }
                out.fill(0.0);
                for (v, p) in values.chunks_exact(hands).zip(p.chunks_exact(hands)) {
                    out.iter_mut().zip(v).zip(p).for_each(|((o, v), p)| *o += v * p);
                }
                if self.judging {
                    self.rows.give(values);
                    self.rows.give(p);
                    return;
                }
                let (spot, w) = (&self.spots[id as usize], self.done as f32);
                let range = spot.at..spot.at + n * spot.keys;
                let (regret, sum) = (&mut self.regret[range.clone()], &mut self.sum[range]);
                if first && !self.board.is_empty() {
                    for a in 0..n {
                        let (v, p) = (&values[a * hands..(a + 1) * hands], &p[a * hands..(a + 1) * hands]);
                        for (((r, v), o), f) in regret[a * hands..].iter_mut().zip(v).zip(&*out).zip(&table.free[me]) {
                            *r += w * f * (v - o);
                        }
                        for ((s, p), o) in sum[a * hands..].iter_mut().zip(p).zip(own) {
                            *s += w * p * o;
                        }
                    }
                } else {
                    let keys = if first { &self.holders[me].key } else { &table.groups[me][spot.street] };
                    let weight = &self.holders[me].weight;
                    for a in 0..n {
                        let (v, p) = (&values[a * hands..(a + 1) * hands], &p[a * hands..(a + 1) * hands]);
                        let (r, s) = (&mut regret[a * spot.keys..(a + 1) * spot.keys], &mut sum[a * spot.keys..(a + 1) * spot.keys]);
                        for (h, &key) in keys.iter().enumerate().filter(|(h, _)| table.free[me][*h] > 0.0) {
                            r[key as usize] += w * weight[h] * (v[h] - out[h]);
                            s[key as usize] += w * p[h] * own[h];
                        }
                    }
                }
                self.rows.give(values);
                self.rows.give(p);
            }
            Kind::Decision => {
                let hands = self.holders[who].len();
                let p = self.chances(table, id, self.judging);
                let mut mass = [0f32; 16];
                for a in 0..n {
                    mass[a] = reach[who].iter().zip(&p[a * hands..(a + 1) * hands]).map(|(r, p)| r * p).sum();
                }
                let all: f32 = mass[..n].iter().sum();
                out.fill(0.0);
                if all <= 0.0 {
                    self.rows.give(p);
                    return;
                }
                let mut value = self.rows.take(out.len());
                for a in 0..n {
                    if mass[a] <= 0.0 {
                        continue;
                    }
                    let before = self.path;
                    self.path *= mass[a] / all;
                    let mut more = 1.0;
                    if self.path < self.how.rare {
                        let chance = self.path / self.how.rare;
                        if self.rng.next_f64() as f32 >= chance {
                            self.path = before;
                            continue;
                        }
                        (more, self.path) = (1.0 / chance, self.how.rare);
                    }
                    let (next, folds) = (self.spots[id as usize].next[a], self.spots[id as usize].fold == Some(a));
                    let mut row = self.rows.take(hands);
                    row.iter_mut().zip(&reach[who]).zip(&p[a * hands..]).for_each(|((x, r), p)| *x = r * p * more);
                    if folds {
                        let mut left = self.rows.take(scale.len());
                        left.copy_from_slice(scale);
                        Against::new(&self.holders, &self.same, me, who).mass(&row, &mut left);
                        std::mem::swap(scale, &mut left);
                        // He is out: nobody asks for his hands any more.
                        self.walk(table, me, next, own, reach, scale, &mut value);
                        std::mem::swap(scale, &mut left);
                        self.rows.give(left);
                    } else {
                        std::mem::swap(&mut reach[who], &mut row);
                        self.walk(table, me, next, own, reach, scale, &mut value);
                        std::mem::swap(&mut reach[who], &mut row);
                    }
                    self.path = before;
                    self.rows.give(row);
                    out.iter_mut().zip(&value).for_each(|(o, v)| *o += v);
                }
                self.rows.give(value);
                self.rows.give(p);
            }
        }
    }

    /// The player gives up: he loses what he put in, whatever the others do then.
    fn given_up(&mut self, me: usize, next: u32, reach: &[Vec<f32>], scale: &[f32], out: &mut [f32]) {
        let seat = self.holders[me].seat;
        let state = self.tree.state(next);
        let put = (state.committed()[seat] - self.tree.root_committed()[seat]) as f32;
        out.copy_from_slice(scale);
        for k in (0..self.holders.len()).filter(|&k| k != me && !state.is_folded(self.holders[k].seat)) {
            Against::new(&self.holders, &self.same, me, k).mass(&reach[k], out);
        }
        out.iter_mut().for_each(|x| *x *= -put);
    }

    /// Where the subgame stops: everybody picks a way to play on, and the book plays the hand to its end.
    #[allow(clippy::too_many_arguments)]
    fn leaf(&mut self, table: &Table, me: usize, id: u32, own: &[f32], reach: &mut [Vec<f32>], scale: &mut [f32], out: &mut [f32]) {
        let at = self.leaf_at[self.spots[id as usize].at];
        let first_groups = self.board.is_empty();
        // The chances of each way, [by way][by hand], by holder.
        let picks: Vec<Vec<f32>> = self
            .holders
            .iter()
            .enumerate()
            .map(|(k, h)| {
                if at[k] == usize::MAX {
                    return vec![];
                }
                let mut by_key = vec![0.0; LANES * h.keys];
                matched(&self.leaf_regret[at[k]..at[k] + LANES * h.keys], h.keys, &mut by_key, h.keys);
                if !first_groups {
                    return by_key;
                }
                by_key.chunks_exact(h.keys).flat_map(|row| h.key.iter().map(move |&x| row[x as usize])).collect()
            })
            .collect();
        let beyond = self.beyond.as_mut().expect("a book to play on with");
        let state = self.tree.state(id);
        let values = beyond.play_on(&self.holders, &self.same, table, me, id, state, reach, &picks, scale, &mut self.rng, &mut self.rows);
        let hands = own.len();
        if at[me] == usize::MAX || values.len() == hands {
            // All in, or the ways are all the same.
            out.copy_from_slice(&values[..hands]);
            self.rows.give(values);
            return;
        }
        out.fill(0.0);
        for (v, p) in values.chunks_exact(hands).zip(picks[me].chunks_exact(hands)) {
            out.iter_mut().zip(v).zip(p).for_each(|((o, v), p)| *o += v * p);
        }
        if self.judging {
            self.rows.give(values);
            return;
        }
        let (h, w) = (&self.holders[me], self.done as f32);
        let regret = &mut self.leaf_regret[at[me]..at[me] + LANES * h.keys];
        for (row, v) in regret.chunks_exact_mut(h.keys).zip(values.chunks_exact(hands)) {
            for (i, &key) in h.key.iter().enumerate() {
                row[key as usize] += w * h.weight[i] * table.free[me][i] * (v[i] - out[i]);
            }
        }
        self.rows.give(values);
    }

    /// What every move of the player who decides at `node` is worth to each of his hands, all others and his own later moves by the averages of
    /// the solve: his place in the holders, then sums over `boards` drawn boards, [by move][by hand], in chips times the others' chances, and by hand
    /// those chances. A worth in chips is the one over the other. Behind a leaf everybody plays on in his last way.
    pub fn moves_worth(&mut self, node: u32, boards: u32) -> (usize, Vec<Vec<f64>>, Vec<f64>) {
        let mut path = vec![];
        let mut at = node;
        while at != 0 {
            let up = (0..at).rev().find(|&i| self.spots[i as usize].next.contains(&at)).expect("a tree");
            path.push((up, self.spots[up as usize].next.iter().position(|&n| n == at).expect("its child")));
            at = up;
        }
        path.reverse();
        let (me, n) = (self.spots[node as usize].who, self.spots[node as usize].next.len());
        let hands = self.holders[me].len();
        let (mut worths, mut mass) = (vec![vec![0f64; hands]; n], vec![0f64; hands]);
        self.judging = true;
        for _ in 0..boards {
            let board = self.draw();
            let table = Table::new(&self.holders, self.groups, &board, self.board.len(), self.streets);
            let mut reach: Vec<Vec<f32>> = self.holders.iter().zip(&table.free).map(|(h, f)| h.weight.iter().zip(f).map(|(w, f)| w * f).collect()).collect();
            let mut scale = table.free[me].clone();
            for &(id, a) in &path {
                let (who, folds) = (self.spots[id as usize].who, self.spots[id as usize].fold == Some(a));
                if self.spots[id as usize].kind != Kind::Decision || who == me {
                    continue;
                }
                let p = self.chances(&table, id, true);
                let theirs = self.holders[who].len();
                reach[who].iter_mut().zip(&p[a * theirs..]).for_each(|(r, p)| *r *= p);
                if folds {
                    Against::new(&self.holders, &self.same, me, who).mass(&reach[who], &mut scale);
                }
                self.rows.give(p);
            }
            let own = std::mem::take(&mut reach[me]);
            let mut all = scale.clone();
            let state = self.tree.state(node);
            for k in (0..self.holders.len()).filter(|&k| k != me && !state.is_folded(self.holders[k].seat)) {
                Against::new(&self.holders, &self.same, me, k).mass(&reach[k], &mut all);
            }
            mass.iter_mut().zip(&all).for_each(|(m, x)| *m += *x as f64);
            for (a, worth) in worths.iter_mut().enumerate() {
                let next = self.spots[node as usize].next[a];
                let mut v = self.rows.take(hands);
                self.path = 1.0;
                match self.spots[node as usize].fold == Some(a) {
                    true => self.given_up(me, next, &reach, &scale, &mut v),
                    false => self.walk(&table, me, next, &own, &mut reach, &mut scale, &mut v),
                }
                worth.iter_mut().zip(&v).for_each(|(w, v)| *w += *v as f64);
                self.rows.give(v);
            }
        }
        self.judging = false;
        (me, worths, mass)
    }

    pub fn iterations(&self) -> u32 {
        self.done
    }

    /// Leaves the book can't follow so far.
    pub fn lost(&self) -> usize {
        self.beyond.as_ref().map_or(0, |b| b.lost)
    }

    /// The first round's strategy: the average, or the one the next iteration would play. [by spot][by move][by hand], nothing where
    /// nobody decides or in a later round. A hand nobody ever got here with has no row ([`Strategy::row`]).
    pub fn strategy(&self, average: bool) -> Strategy {
        let numbers = if average { &self.sum } else { &self.regret };
        let first = self.tree.node(0).street.index();
        let rows = self
            .spots
            .iter()
            .map(|s| {
                if s.kind != Kind::Decision || s.street != first {
                    return vec![];
                }
                let n = s.next.len();
                let (at, keys) = (s.at..s.at + n * s.keys, s.keys);
                let mut by_key = vec![0.0; n * keys];
                matched(&numbers[at.clone()], keys, &mut by_key, keys);
                let empty = |of: &[f32], key: usize| (0..n).all(|a| of[a * keys + key] == 0.0);
                let mut last = vec![0.0; if average { n * keys } else { 0 }];
                if average {
                    matched(&self.regret[at.clone()], keys, &mut last, keys);
                }
                for key in (0..keys).filter(|&k| empty(&numbers[at.clone()], k)) {
                    // A hand that the average never brings here plays what it learned here all the same. Never looked at: no answer.
                    let known = average && !empty(&self.regret[at.clone()], key);
                    (0..n).for_each(|a| by_key[a * keys + key] = if known { last[a * keys + key] } else { f32::NAN });
                }
                by_key
            })
            .collect();
        Strategy { rows, holders: self.holders.iter().map(|h| (h.seat, h.keys, h.place.clone(), h.key.clone())).collect() }
    }

    /// Everybody's average strategy in the whole subgame against a player who plays as well as he can against it, `me`, over `boards`
    /// (every one that can come, for the true figure): what he wins, in chips a hand. The leaves' ways to play on are not
    /// looked at: only for a subgame that goes to its end.
    pub fn best(&mut self, me: usize, boards: &[[Card; 5]], average: bool) -> f64 {
        assert!(self.beyond.is_none(), "to the end of the hand");
        let tables: Vec<Table> = boards.iter().map(|b| Table::new(&self.holders, self.groups, b, self.board.len(), self.streets)).collect();
        let known = self.board.len();
        let every: Vec<usize> = (0..tables.len()).collect();
        let start: Vec<Vec<Vec<f32>>> =
            tables.iter().map(|t| self.holders.iter().zip(&t.free).map(|(h, f)| h.weight.iter().zip(f).map(|(w, f)| w * f).collect()).collect()).collect();
        let scales: Vec<Vec<f32>> = tables.iter().map(|t| t.free[me].clone()).collect();
        let v = self.best_from(&tables, boards, &every, me, 0, known, &start, &scales, average);
        let weight = &self.holders[me].weight;
        // By the chance that the two hands and the board go together.
        let mut all = 0f64;
        for (t, table) in tables.iter().enumerate() {
            let mut mass = scales[t].clone();
            for k in (0..self.holders.len()).filter(|&k| k != me) {
                Against::new(&self.holders, &self.same, me, k).mass(&start[t][k], &mut mass);
            }
            all += mass.iter().zip(weight).map(|(m, w)| (m * w) as f64).sum::<f64>();
            let _ = table;
        }
        v.iter().zip(weight).map(|(v, w)| *v as f64 * *w as f64).sum::<f64>() / all
    }

    /// [`Solver::best`] from a node on, summed over the `at` boards that look the same up to here.
    #[allow(clippy::too_many_arguments)]
    fn best_from(&mut self, tables: &[Table], boards: &[[Card; 5]], at: &[usize], me: usize, id: u32, seen: usize, reach: &[Vec<Vec<f32>>], scale: &[Vec<f32>], average: bool) -> Vec<f32> {
        let hands = self.holders[me].len();
        let (kind, who, next) = (self.spots[id as usize].kind, self.spots[id as usize].who, self.spots[id as usize].next.clone());
        let mut out = vec![0f32; hands];
        match kind {
            Kind::Leaf => unreachable!("to the end of the hand"),
            Kind::Terminal => {
                let mut v = vec![0f32; hands];
                for (i, &t) in at.iter().enumerate() {
                    let end = self.spots[id as usize].end.clone().expect("an ending");
                    worth(&self.holders, &self.same, &tables[t], me, &end, &reach[i], &scale[i], &mut v, &mut self.rows);
                    out.iter_mut().zip(&v).for_each(|(o, v)| *o += v);
                }
            }
            Kind::Chance => {
                let mut cards: Vec<Card> = at.iter().map(|&t| boards[t][seen]).collect();
                cards.sort_unstable();
                cards.dedup();
                for c in cards {
                    let part: Vec<usize> = (0..at.len()).filter(|&i| boards[at[i]][seen] == c).collect();
                    let v = self.best_from(
                        tables,
                        boards,
                        &part.iter().map(|&i| at[i]).collect::<Vec<_>>(),
                        me,
                        next[0],
                        seen + 1,
                        &part.iter().map(|&i| reach[i].clone()).collect::<Vec<_>>(),
                        &part.iter().map(|&i| scale[i].clone()).collect::<Vec<_>>(),
                        average,
                    );
                    out.iter_mut().zip(&v).for_each(|(o, v)| *o += v);
                }
            }
            Kind::Decision if who == me => {
                out.fill(f32::NEG_INFINITY);
                for n in next {
                    let v = self.best_from(tables, boards, at, me, n, seen, reach, scale, average);
                    out.iter_mut().zip(&v).for_each(|(o, v)| *o = o.max(*v));
                }
            }
            Kind::Decision => {
                let theirs = self.holders[who].len();
                let p: Vec<Vec<f32>> = at.iter().map(|&t| self.chances(&tables[t], id, average)).collect();
                for (a, n) in next.into_iter().enumerate() {
                    let folds = self.spots[id as usize].fold == Some(a);
                    let (mut reach, mut scale) = (reach.to_vec(), scale.to_vec());
                    for (i, p) in p.iter().enumerate() {
                        reach[i][who].iter_mut().zip(&p[a * theirs..]).for_each(|(r, p)| *r *= p);
                        if folds {
                            Against::new(&self.holders, &self.same, me, who).mass(&reach[i][who], &mut scale[i]);
                        }
                    }
                    let v = self.best_from(tables, boards, at, me, n, seen, &reach, &scale, average);
                    out.iter_mut().zip(&v).for_each(|(o, v)| *o += v);
                }
            }
        }
        out
    }
}

/// A solve's answer for its first round.
pub struct Strategy {
    /// By spot: the chances, [by move][by key].
    rows: Vec<Vec<f32>>,
    /// Seat, keys, a combo's place in the list, and the place's key.
    #[allow(clippy::type_complexity)]
    holders: Vec<(usize, usize, Vec<u16>, Vec<u16>)>,
}

impl Strategy {
    /// The chances of the moves of `seat` at tree node `id` with a hand, by its combo index. `None` for a hand the solve left out.
    pub fn row(&self, id: u32, seat: usize, combo: usize) -> Option<Vec<f64>> {
        let (_, keys, place, key) = self.holders.iter().find(|h| h.0 == seat)?;
        let i = place[combo];
        let rows = &self.rows[id as usize];
        if i == NONE || rows.is_empty() {
            return None;
        }
        let k = key[i as usize] as usize;
        let row: Vec<f64> = rows.chunks_exact(*keys).map(|r| r[k] as f64).collect();
        let all: f64 = row.iter().sum();
        (all.is_finite() && all > 0.0).then(|| row.iter().map(|x| x / all).collect())
    }

    /// Bytes held.
    pub fn bytes(&self) -> usize {
        self.rows.iter().map(|r| 4 * r.len()).sum()
    }
}
