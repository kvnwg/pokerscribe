//! Leaf values on the spot: what a flop's leaves are worth, worked out on the real flop while
//! the searcher thinks, with no leaf tables on the disk
//! (`docs/research/runs/search_road/README.md`). Off unless somebody asks for it.
//!
//! **What it is.** A leaf of the flop is a start of the turn. From there on both players play the
//! blueprint, each in one of its four versions ([`crate::leaf::CHOICES`]), exactly as in the leaf
//! tables. A leaf table holds the answers averaged over every flop that puts the two hands into
//! the same two flop groups; here the flop is the real one, so only its own turn and river
//! cards are played out.
//!
//! **Why it is fast.** Below a leaf a hand's play hangs on its turn group and its river group
//! alone. So each player's chance to reach every end of the hand is a product of two factors, one
//! a turn group and one a river group ([`Rest`]), and what two hands are worth to each other is one
//! pass over the ends ([`Rest::pair`]), all sixteen pairs of versions at once.
//!
//! **What is drawn.** Turn and river cards ([`Runouts`]): every turn card equally often, then
//! rivers without repeats. For each, every hand of the player out of position meets a few drawn hands
//! of the other one ([`Draw::partners`]), or all of them (0). The same cards serve every leaf, so
//! the leaves differ by their betting and not by their luck.

use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Arc;

use abstract_game::{winnings, Bucketer, TableNext};
use blueprint::TableBlueprint;
use cfr::Rng;
use nlhe::{Card, State, Street, MAX_PLAYERS};
use outside::plcp::{reader::Reader, small::Stored, walk::Walk};
use rayon::prelude::*;

use crate::cards::{card_mask, combo_cards, eval_card, mix};
use crate::flop::WAYS;
use crate::leaf::{biased, kind, CHOICES, MAX_EDGES, PRIOR_DEALS};
use crate::street::pot_seats;

/// How much is drawn for the leaves of one flop.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Draw {
    /// Turn and river cards drawn, 2,352 at most (all there are on a flop, in order).
    pub runouts: usize,
    /// Hands in position that each hand out of position meets on each of them; 0: all.
    pub partners: usize,
    pub seed: u64,
}

#[path = "by_hand.rs"]
mod by_hand;

const LANES: usize = CHOICES * CHOICES;
const NONE: u16 = u16::MAX;

/// Hands on drawn turn and river cards: their groups and who beats whom.
#[derive(Clone)]
pub struct Runouts {
    /// The combos of each player, as the solve lists them.
    combos: [Vec<usize>; 2],
    cards: Vec<(Card, Card)>,
    /// `[runout][combo]` a player: the turn group ([`NONE`] when a card is blocked), the river group,
    /// the hand's strength.
    hands: [Vec<Vec<(u16, u16, u16)>>; 2],
    /// `[player][runout]`: the hands by both groups, and by the river's alone.
    keys: [Vec<[Keys; 2]>; 2],
    /// Each combo's two cards, a bit a card.
    masks: [Vec<u64>; 2],
    /// By combo of the first player, those of the second one that share a card with it.
    apart: Vec<Vec<u32>>,
}

/// The hands of one player on one runout by their groups: hands with the same ones play alike.
#[derive(Clone)]
struct Keys<G = (u16, u16)> {
    /// By combo; a blocked one has 0.
    of: Vec<u32>,
    /// The turn and the river group of each key.
    groups: Vec<G>,
}

impl<G: Copy + Eq + std::hash::Hash> Keys<G> {
    fn of(hands: impl ExactSizeIterator<Item = Option<G>>) -> Keys<G> {
        let (mut of, mut groups, mut seen) = (Vec::with_capacity(hands.len()), Vec::new(), HashMap::new());
        for key in hands {
            of.push(key.map_or(0, |key| {
                *seen.entry(key).or_insert_with(|| {
                    groups.push(key);
                    groups.len() as u32 - 1
                })
            }));
        }
        Keys { of, groups }
    }
}

impl Keys {
    /// With `river` the river's group alone counts.
    fn new(hands: &[(u16, u16, u16)], river: bool) -> Keys {
        Keys::of(hands.iter().map(|&(turn, group, _)| (turn != NONE).then_some(if river { (0, group) } else { (turn, group) })))
    }
}

/// The same hands by the groups of [`CHOICES`] files at once: hands that are alike for all of them play alike.
type KeysOfAll = Keys<[(u16, u16); CHOICES]>;

impl Runouts {
    /// On a flop, or on a turn, where only the river is drawn.
    pub fn new<B: Bucketer + Sync>(bucketer: &B, on: &[Card], combos: [&[usize]; 2], draw: &Draw) -> Runouts {
        assert!(on.len() == 3 || on.len() == 4, "a flop or a turn");
        let live: Vec<Card> = (0..52).filter(|c| !on.contains(c)).collect();
        let mut rng = Rng::new(mix(draw.seed ^ 0x6c69_7665));
        let mut shuffled = |mut v: Vec<Card>| {
            for i in (1..v.len()).rev() {
                v.swap(i, (rng.next_f64() * (i + 1) as f64) as usize);
            }
            v
        };
        let turns = if on.len() == 4 { vec![on[3]] } else { shuffled(live.clone()) };
        let rivers: Vec<Vec<Card>> = turns
            .iter()
            .map(|&t| shuffled(live.iter().copied().filter(|&c| c != t).collect()))
            .collect();
        let k = turns.len();
        let n = draw.runouts.clamp(1, k * 48);
        let cards: Vec<(Card, Card)> = (0..n).map(|i| (turns[i % k], rivers[i % k][i / k])).collect();
        let hands: [Vec<Vec<(u16, u16, u16)>>; 2] = combos.map(|list| {
            let one = |&(t, r): &(Card, Card)| {
                let board = [on[0], on[1], on[2], t, r];
                let on = eval::Hand::from_cards(&board.map(eval_card));
                let hand = |&c: &usize| {
                    let hole = combo_cards(c);
                    if hole.iter().any(|h| board[3..].contains(h)) {
                        return (NONE, 0, 0);
                    }
                    let strength = on.add(eval_card(hole[0])).add(eval_card(hole[1])).eval7().value();
                    let turn = bucketer.bucket(hole, &board[..4]) as u16;
                    (turn, bucketer.bucket(hole, &board) as u16, strength)
                };
                list.iter().map(hand).collect()
            };
            cards.par_iter().map(one).collect()
        });
        let keys = [0, 1].map(|p: usize| hands[p].par_iter().map(|h| [Keys::new(h, false), Keys::new(h, true)]).collect());
        let masks: [Vec<u64>; 2] = combos.map(|list| list.iter().map(|&c| card_mask(&combo_cards(c))).collect());
        let shares = |&a: &u64| masks[1].iter().enumerate().filter(|(_, &b)| a & b != 0).map(|(j, _)| j as u32).collect();
        let apart = masks[0].par_iter().map(shares).collect();
        Runouts { combos: combos.map(|c| c.to_vec()), cards, hands, keys, masks, apart }
    }

    /// By runout: `player`'s hands on the flop or turn `on` by the card groups of `files`, with the turn's and by the river's alone ([`CHOICES`] files at most; a place without one has group 0).
    fn in_groups_of(&self, player: usize, on: &[Card], files: &[&dyn GoesOn]) -> Vec<[KeysOfAll; 2]> {
        let one = |(hands, &(t, r)): (&Vec<(u16, u16, u16)>, &(Card, Card))| {
            let board = [on[0], on[1], on[2], t, r];
            let groups = |(hand, &c): (&(u16, u16, u16), &usize)| {
                (hand.0 != NONE).then(|| {
                    let (hole, mut all) = (combo_cards(c), [(0, 0); CHOICES]);
                    all.iter_mut().zip(files).for_each(|(to, file)| *to = (file.group(hole, &board[..4]) as u16, file.group(hole, &board) as u16));
                    all
                })
            };
            let all: Vec<Option<[(u16, u16); CHOICES]>> = hands.iter().zip(&self.combos[player]).map(groups).collect();
            [Keys::of(all.iter().copied()), Keys::of(all.iter().map(|x| x.map(|all| all.map(|(_, river)| (0, river)))))]
        };
        self.hands[player].par_iter().zip(&self.cards).map(one).collect()
    }

    pub fn len(&self) -> usize {
        self.cards.len()
    }

    pub fn is_empty(&self) -> bool {
        self.cards.is_empty()
    }

    /// `most` classes of `player`'s hands made for this flop alone: hands that end up about as strong on
    /// the drawn cards go together. `alike` [`Alike::Spread`] asks how often a hand ends strong or weak,
    /// [`Alike::Cards`] on which cards. A class a hand, and how many there are.
    pub fn classes(&self, player: usize, most: usize, alike: Alike) -> (Vec<u32>, usize) {
        let n = self.combos[player].len();
        let looks = self.len().min(LOOKS);
        // By look: the share of the other player's hands that this one beats, ties half.
        let mut at = vec![0f32; n * looks];
        for k in 0..looks {
            let mut other: Vec<u16> = self.hands[1 - player][k].iter().filter(|h| h.0 != NONE).map(|h| h.2).collect();
            other.sort_unstable();
            let under = |x: u16, or_equal: bool| other.partition_point(|&y| y < x || or_equal && y == x) as f32;
            for (h, hand) in self.hands[player][k].iter().enumerate() {
                at[h * looks + k] = match hand.0 {
                    NONE => f32::NAN,
                    _ => (under(hand.2, false) + under(hand.2, true)) / (2 * other.len()).max(1) as f32,
                };
            }
        }
        // A blocked look counts as the hand's mean.
        let mut mean = vec![0f32; n];
        for (row, m) in at.chunks_exact_mut(looks).zip(&mut mean) {
            let (sum, count) = row.iter().filter(|x| !x.is_nan()).fold((0.0, 0), |(s, c), x| (s + x, c + 1));
            *m = sum / count.max(1) as f32;
            row.iter_mut().filter(|x| x.is_nan()).for_each(|x| *x = *m);
            if alike == Alike::Spread {
                row.sort_unstable_by(f32::total_cmp);
            }
        }
        let most = most.clamp(1, n);
        let mut order: Vec<usize> = (0..n).collect();
        order.sort_by(|&a, &b| mean[a].total_cmp(&mean[b]).then(a.cmp(&b)));
        let mut middle: Vec<f32> = (0..most).flat_map(|c| at[order[(2 * c + 1) * n / (2 * most)] * looks..][..looks].to_vec()).collect();
        let mut class = vec![0u32; n];
        for _ in 0..ROUNDS {
            class.par_iter_mut().enumerate().for_each(|(h, c)| {
                let row = &at[h * looks..][..looks];
                let far = |m: &[f32]| row.iter().zip(m).map(|(a, b)| (a - b) * (a - b)).sum::<f32>();
                let best = middle.chunks_exact(looks).map(far).enumerate().min_by(|a, b| a.1.total_cmp(&b.1));
                *c = best.expect("a class").0 as u32;
            });
            let (mut sum, mut count) = (vec![0f32; most * looks], vec![0f32; most]);
            for (h, &c) in class.iter().enumerate() {
                count[c as usize] += 1.0;
                sum[c as usize * looks..][..looks].iter_mut().zip(&at[h * looks..]).for_each(|(s, x)| *s += x);
            }
            for c in (0..most).filter(|&c| count[c] > 0.0) {
                middle[c * looks..][..looks].iter_mut().zip(&sum[c * looks..]).for_each(|(m, s)| *m = s / count[c]);
            }
        }
        // Empty classes go.
        let mut number = vec![u32::MAX; most];
        let mut used = 0;
        for c in &mut class {
            if number[*c as usize] == u32::MAX {
                number[*c as usize] = used;
                used += 1;
            }
            *c = number[*c as usize];
        }
        (class, used as usize)
    }
}

/// What makes two hands alike on one flop ([`Runouts::classes`]).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Alike {
    Spread,
    Cards,
}

/// Turn and river cards that the classes of one flop are made from, and passes over the hands.
const LOOKS: usize = 98;
const ROUNDS: usize = 8;

/// How a searcher works its leaf values out on the spot ([`crate::solve::Settings::live`], `live=98/2/c200` in a
/// `search6:` name: turn and river cards drawn, partners, and the hands' classes).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct How {
    pub runouts: usize,
    pub partners: usize,
    /// Classes made for the one flop, at most so many a player; `None`: the file's own flop groups.
    pub classes: Option<(Alike, usize)>,
}

impl How {
    pub fn parse(text: &str) -> Result<How, String> {
        let bad = || format!("{text}: CARDS/PARTNERS/CLASSES, such as 98/16/s60 or 98/all/s200 (c by cards, s by spread, file: the file's own groups)");
        let parts: Vec<&str> = text.split('/').collect();
        let [runouts, partners, classes] = parts[..] else { return Err(bad()) };
        let number = |s: &str| s.parse::<usize>().ok().filter(|&n| n > 0).ok_or_else(bad);
        let classes = match classes.split_at_checked(1) {
            _ if classes == "file" => None,
            Some(("c", n)) => Some((Alike::Cards, number(n)?)),
            Some(("s", n)) => Some((Alike::Spread, number(n)?)),
            _ => return Err(bad()),
        };
        // No partners asked for: every one.
        let partners = if partners == "all" { 0 } else { number(partners)? };
        Ok(How { runouts: number(runouts)?, partners, classes })
    }

    pub fn name(&self) -> String {
        let classes = match self.classes {
            None => "file".into(),
            Some((Alike::Cards, n)) => format!("c{n}"),
            Some((Alike::Spread, n)) => format!("s{n}"),
        };
        let partners = if self.partners == 0 { "all".into() } else { self.partners.to_string() };
        format!("{}/{partners}/{classes}", self.runouts)
    }
}

/// The leaf values of one flop solve: a class a hand, the classes a player, and each end's table
/// (`None`: no start of the turn in the file's tree).
pub struct Values {
    pub classes: [Vec<u32>; 2],
    pub sizes: [usize; 2],
    pub tables: Vec<Option<Vec<f32>>>,
}

/// A file that another player goes on by from the end of a round, while the betting stays on our own file's tree
/// (`lean-ends=files`, [`crate::lean`]): its card groups, and what it does in a real hand. A file that reads a bet it doesn't know by a coin throws it on the cards that lie there; here
/// that is once for all the cards to come.
pub trait GoesOn: Sync {
    fn groups(&self, street: Street) -> u64;
    fn group(&self, hole: [Card; 2], board: &[Card]) -> u64;
    /// Its place in its own game at a real hand, and its moves there; `None` once it can't follow the hand, where it checks and calls with everything.
    fn place(&self, at: &State) -> Option<(u32, Vec<Move>)>;
    /// Its chances of those moves with a card group.
    fn play(&self, place: u32, group: u64, out: &mut [f64]);
}

impl<B: Bucketer + Sync + Send> GoesOn for TableBlueprint<B> {
    fn groups(&self, street: Street) -> u64 {
        self.game().bucketer().num_buckets(street)
    }

    fn group(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        self.game().bucketer().bucket(hole, board)
    }

    fn place(&self, at: &State) -> Option<(u32, Vec<Move>)> {
        let (node, own, _) = self.walk(&lbr::PublicState::new(at));
        let node = node?;
        Some((node, self.game().tree().actions(node).map(|a| Move::of(&own, a)).collect()))
    }

    fn play(&self, place: u32, group: u64, out: &mut [f64]) {
        self.strategy_into(place, group, out);
    }
}

/// A move by what it says and not by its chips, so that one file's can be found among another one's.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Move {
    Fold,
    /// A check or a call.
    Pass,
    /// A bet or a raise by this share of the pot after a call.
    Raise(f64),
    /// The same with everything that is left.
    AllIn(f64),
}

impl Move {
    /// What `action` says at `at`, where somebody is to act.
    pub fn of(at: &State, action: nlhe::Action) -> Move {
        match action {
            nlhe::Action::Fold => Move::Fold,
            nlhe::Action::Check | nlhe::Action::Call => Move::Pass,
            nlhe::Action::RaiseTo(x) => {
                let seat = at.current_player().expect("somebody acts");
                let (bet, pot) = (at.max_bet() as f64, (at.pot() + at.max_bet() - at.bets()[seat]) as f64);
                let all = at.bets()[seat] + at.stacks()[seat];
                let share = ((x.min(all) as f64 - bet) / pot).max(1e-6);
                if x >= all { Move::AllIn(share) } else { Move::Raise(share) }
            }
        }
    }

    /// Which of `ours` says the same, or comes nearest to it: the raise whose share of the pot is nearest as a ratio, all in for all in.
    pub fn among(self, ours: &[Move]) -> usize {
        let pass = || ours.iter().position(|m| *m == Move::Pass).expect("everybody can check or call");
        let share = match self {
            Move::Fold => return ours.iter().position(|m| *m == Move::Fold).unwrap_or_else(pass),
            Move::Pass => return pass(),
            Move::AllIn(share) => match ours.iter().position(|m| matches!(m, Move::AllIn(_))) {
                Some(all) => return all,
                None => share,
            },
            Move::Raise(share) => share,
        };
        let far = |m: &Move| match m {
            Move::Raise(x) | Move::AllIn(x) => Some((x / share).ln().abs()),
            _ => None,
        };
        ours.iter().enumerate().filter_map(|(i, m)| Some((i, far(m)?))).min_by(|a, b| a.1.total_cmp(&b.1)).map_or_else(pass, |x| x.0)
    }
}

/// Somebody who goes on from the ends of a round as one of several files does ([`LeafWorker::values_by_hand`]).
pub struct AsFiles<'a> {
    /// Which player he is, 0 out of position.
    pub him: usize,
    /// The files beside our own, up to [`CHOICES`].
    pub files: &'a [&'a dyn GoesOn],
    /// By end and file, our own file first: how often each of his combos is there as that file.
    pub there: &'a [Vec<Vec<f64>>],
    /// The showdown share of every pair of hands over all the cards to come.
    pub equity: &'a crate::equity::Equity,
}

/// By end what every hand of the other player gets from him, by way to go on and combo; `None` where the file has no start of the next round.
pub type ByHand = Vec<Option<Vec<f32>>>;

/// What works a flop solve's leaf values out: `ends` are the hands at the ends of the flop, `choices` the
/// versions each player picks from.
pub trait LeafWorker: Sync {
    fn values(&self, how: &How, flop: &[Card], combos: [&[usize]; 2], ends: &[&State], choices: [usize; 2]) -> Values;

    /// [`LeafWorker::values`] where the other player `him`, who has four ways to go on in `choices`, has [`WAYS`](crate::flop::WAYS): those four, and one for each of `files`, the
    /// first way over again where there is no such file, or where it can't follow the hand there. `None`: this file doesn't know how.
    #[allow(clippy::too_many_arguments)]
    fn values_beside(&self, _how: &How, _flop: &[Card], _combos: [&[usize]; 2], _ends: &[&State], _choices: [usize; 2], _him: usize, _files: &[&dyn GoesOn]) -> Option<Values> {
        None
    }

    /// [`LeafWorker::values`], and on the same cards what part of the pot every hand of the one who isn't `him` gets from somebody who goes on as his files do, each hand by itself and against the
    /// very hands that he has there as them. A file that can't follow the hand to an end goes on as our own does. `None`: this file doesn't know how.
    fn values_by_hand(&self, _how: &How, _flop: &[Card], _combos: [&[usize]; 2], _ends: &[&State], _choices: [usize; 2], _his: &AsFiles<'_>) -> Option<(Values, ByHand)> {
        None
    }

    /// Whether the file's own game can follow the hand to this decision ([`crate::anchor::Rule::unless_lost`]).
    fn follows(&self, _public: &lbr::PublicState<'_>) -> bool {
        true
    }

    /// Whether everybody sat down with exactly the big blinds that the file was trained at.
    fn own_stacks(&self, _public: &lbr::PublicState<'_>) -> bool {
        true
    }
}

impl<B: Bucketer + Sync + Send> LeafWorker for TableBlueprint<B> {
    fn values(&self, how: &How, flop: &[Card], combos: [&[usize]; 2], ends: &[&State], choices: [usize; 2]) -> Values {
        values_by(self.game().bucketer(), how, flop, combos, ends, choices, |state| {
            let (node, at, _) = self.walk(&lbr::PublicState::new(state));
            Rest::with_real_chips(self, node?, &at, state)
        })
    }

    fn values_beside(&self, how: &How, flop: &[Card], combos: [&[usize]; 2], ends: &[&State], choices: [usize; 2], him: usize, files: &[&dyn GoesOn]) -> Option<Values> {
        assert!(files.len() <= CHOICES && choices[him] == CHOICES, "{CHOICES} files at most beside our own, and his {CHOICES} ways by it");
        let (draw, on) = drawn(self.game().bucketer(), how, flop, combos);
        let (classes, sizes) = classes_of(self.game().bucketer(), how, flop, combos, &on);
        let theirs = on.in_groups_of(him, flop, files);
        // How many ways we have, and where his way `way` against our `own` lies among them in a pair of classes.
        let ours = choices[1 - him];
        let lies = |way: usize, own: usize, ways: usize| if him == 1 { own * ways + way } else { way * ours + own };
        let one = |i: usize, state: &State| {
            let (node, at, _) = self.walk(&lbr::PublicState::new(state));
            let (rest, others) = Rest::beside(self, node?, &at, state, him, files)?;
            let table = |files: Option<&ByFiles>| pick(rest.table_by(files, &on, [&classes[0], &classes[1]], sizes, &draw, i as u64), choices);
            let (first, more) = (table(None), table(Some(&ByFiles { him, keys: &theirs, parts: &others })));
            let mut all = vec![0f32; 2 * first.len()];
            let cells = first.chunks_exact(CHOICES * ours).zip(more.chunks_exact(CHOICES * ours));
            for (to, (four, more)) in all.chunks_exact_mut(WAYS * ours).zip(cells) {
                for own in 0..ours {
                    for way in 0..CHOICES {
                        to[lies(way, own, WAYS)] = four[lies(way, own, CHOICES)];
                        let follows = others.get(way).is_some_and(|x| x.is_some());
                        to[lies(CHOICES + way, own, WAYS)] = if follows { more[lies(way, own, CHOICES)] } else { four[lies(0, own, CHOICES)] };
                    }
                }
            }
            Some(all)
        };
        let tables: Vec<Option<Vec<f32>>> = ends.par_iter().enumerate().map(|(i, state)| one(i, state)).collect();
        count_worked(&tables);
        Some(Values { classes, sizes, tables })
    }

    fn values_by_hand(&self, how: &How, flop: &[Card], combos: [&[usize]; 2], ends: &[&State], choices: [usize; 2], his: &AsFiles<'_>) -> Option<(Values, ByHand)> {
        assert!(his.files.len() <= CHOICES && his.there.len() == ends.len(), "{CHOICES} files at most beside our own, and his hands at each end");
        let (draw, on) = drawn(self.game().bucketer(), how, flop, combos);
        let (classes, sizes) = classes_of(self.game().bucketer(), how, flop, combos, &on);
        let keys = on.in_groups_of(his.him, flop, his.files);
        let meeting = by_hand::Meeting::new(&on, his.him, choices[1 - his.him], &keys);
        let one = |(i, state): (usize, &&State)| {
            let (node, at, _) = self.walk(&lbr::PublicState::new(state));
            let (rest, files) = Rest::beside(self, node?, &at, state, his.him, his.files)?;
            let table = pick(rest.table(&on, [&classes[0], &classes[1]], sizes, &draw, i as u64), choices);
            Some((table, rest.by_hand(&files, &meeting, &his.there[i], his.equity)))
        };
        let (tables, by_hand): (Vec<_>, Vec<_>) = ends.par_iter().enumerate().map(one).map(|x| x.map_or((None, None), |(table, hands)| (Some(table), Some(hands)))).unzip();
        count_worked(&tables);
        Some((Values { classes, sizes, tables }, by_hand))
    }

    fn follows(&self, public: &lbr::PublicState<'_>) -> bool {
        self.decision_point(public).is_some()
    }

    fn own_stacks(&self, public: &lbr::PublicState<'_>) -> bool {
        self.trained_for(public)
    }
}

/// The outside bot's file: from the end of the flop on it plays its own game ([`outside::plcp::walk`]). A hand whose betting
/// it can't follow has no values.
impl LeafWorker for Reader {
    fn values(&self, how: &How, flop: &[Card], combos: [&[usize]; 2], ends: &[&State], choices: [usize; 2]) -> Values {
        values_by(&ReaderGroups(self), how, flop, combos, ends, choices, |state| Rest::of_reader(self, state))
    }
}

struct ReaderGroups<'a>(&'a Reader);

impl Bucketer for ReaderGroups<'_> {
    fn num_buckets(&self, street: Street) -> u64 {
        self.0.groups().counts[street.index()] as u64
    }

    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        self.0.groups().of(hole, board) as u64
    }
}

/// [`LeafWorker::values`] with the card groups `groups` and the rest of the hand from each end by `rest`.
fn values_by<G: Bucketer + Sync>(
    groups: &G,
    how: &How,
    flop: &[Card],
    combos: [&[usize]; 2],
    ends: &[&State],
    choices: [usize; 2],
    rest: impl Fn(&State) -> Option<Rest> + Sync,
) -> Values {
    let (draw, on) = drawn(groups, how, flop, combos);
    let (classes, sizes) = classes_of(groups, how, flop, combos, &on);
    let tables: Vec<_> = ends
        .par_iter()
        .enumerate()
        .map(|(i, state)| Some(pick(rest(state)?.table(&on, [&classes[0], &classes[1]], sizes, &draw, i as u64), choices)))
        .collect();
    count_worked(&tables);
    Values { classes, sizes, tables }
}

/// The turn and river cards of one solve, and its hands on them.
fn drawn<G: Bucketer + Sync>(groups: &G, how: &How, flop: &[Card], combos: [&[usize]; 2]) -> (Draw, Runouts) {
    // The same flop and the same hands draw the same cards, so a match repeats.
    let seed = flop.iter().chain([&99]).fold(0x5eed, |h, &c| mix(h ^ c as u64));
    let draw = Draw { runouts: how.runouts, partners: how.partners, seed };
    (draw, Runouts::new(groups, flop, combos, &draw))
}

/// Each player's hands by classes, and how many there are ([`How::classes`]).
fn classes_of<G: Bucketer + Sync>(groups: &G, how: &How, flop: &[Card], combos: [&[usize]; 2], on: &Runouts) -> ([Vec<u32>; 2], [usize; 2]) {
    let made = [0, 1].map(|p| match how.classes {
        Some((alike, most)) => on.classes(p, most, alike),
        None => {
            let mut names: Vec<u64> = Vec::new();
            let class = combos[p].iter().map(|&c| {
                let g = groups.bucket(combo_cards(c), flop);
                names.iter().position(|&x| x == g).unwrap_or_else(|| {
                    names.push(g);
                    names.len() - 1
                }) as u32
            });
            (class.collect(), names.len())
        }
    });
    let sizes = [made[0].1, made[1].1];
    (made.map(|m| m.0), sizes)
}

fn count_worked(tables: &[Option<Vec<f32>>]) {
    WORKED[0].fetch_add(tables.len() as u64, Relaxed);
    WORKED[1].fetch_add(tables.iter().filter(|t| t.is_none()).count() as u64, Relaxed);
}

static WORKED: [AtomicU64; 2] = [AtomicU64::new(0), AtomicU64::new(0)];

/// How many ends of a round this program has worked out on the spot, and how many of them had betting the file can't follow
/// (those are checked down).
pub fn worked() -> [u64; 2] {
    [0, 1].map(|i: usize| WORKED[i].load(Relaxed))
}

/// The pairs of versions that `choices` leaves of a table of all sixteen.
pub fn pick(table: Vec<f32>, choices: [usize; 2]) -> Vec<f32> {
    if choices == [CHOICES; 2] {
        return table;
    }
    table.chunks_exact(LANES).flat_map(|v| (0..choices[0]).flat_map(move |a| (0..choices[1]).map(move |b| v[a * CHOICES + b]))).collect()
}

/// The rest of the hand from one start of the turn: its ends, and each player's chance to get to them.
pub struct Rest {
    /// By end: the share of the pot (at the start of the turn) of the player out of position when
    /// the player in position has the better hand, when they tie, and when the other one has it.
    shares: Vec<[f32; 3]>,
    /// `[player][turn, river][group]`: by end and version, the product of the player's chances on that
    /// street. Player 0 is out of position.
    parts: [Arc<Parts>; 2],
    /// Nobody decides on the turn any more, so a hand's turn group says nothing.
    river: bool,
    /// Decision points, for the reports.
    pub decisions: usize,
}

/// One player's chances on the turn and on the river, by card group: each end and version.
type Parts = [Vec<Vec<f32>>; 2];

/// The player `him` of a [`Rest`] with [`CHOICES`] files' own play for his versions ([`Rest::table_by`]).
struct ByFiles<'a> {
    him: usize,
    /// His hands by those files' groups ([`Runouts::in_groups_of`]).
    keys: &'a [[KeysOfAll; 2]],
    /// By file its chances; a file that isn't there or can't follow the hand never gets anywhere.
    parts: &'a [Option<Parts>],
}

impl ByFiles<'_> {
    /// The chances of a hand with these groups to get to each of the `ends`, by file.
    fn reach(&self, groups: &[(u16, u16); CHOICES], ends: usize, out: &mut Vec<f32>) {
        let from = out.len();
        out.resize(from + ends * CHOICES, 0.0);
        for (file, (&(turn, river), parts)) in groups.iter().zip(self.parts).enumerate() {
            let Some([on_turn, on_river]) = parts else { continue };
            let both = on_turn[turn as usize].chunks_exact(CHOICES).zip(on_river[river as usize].chunks_exact(CHOICES));
            out[from..].chunks_exact_mut(CHOICES).zip(both).for_each(|(to, (a, b))| to[file] = a[0] * b[0]);
        }
    }
}

/// What was known at a point of a real hand ([`Rest::beside`]): the hand, and our file's moves there.
type Spot = (State, Vec<Move>);

#[derive(Clone)]
struct Point {
    /// Where the file is asked: the decision point of its tree, or this point's own number.
    node: u32,
    player: usize,
    river: bool,
    /// Each action's kind, and where it leads: a later point or an end.
    next: Vec<(usize, Result<usize, usize>)>,
}

impl Rest {
    /// `node` is a decision point of the blueprint's tree where the turn or the river starts with two seats
    /// in, and `at` the abstract hand there ([`TableBlueprint::walk`]).
    pub fn new<B: Bucketer + Sync>(bp: &TableBlueprint<B>, node: u32, at: &State) -> Option<Rest> {
        let tree = bp.game().tree();
        let street = at.street();
        if tree.node(node).street != street || !matches!(street, Street::Turn | Street::River) {
            return None;
        }
        if (0..at.num_players()).filter(|&s| !at.is_folded(s)).count() != 2 {
            return None;
        }
        Some(Rest::from_ends(bp, |points, shares| {
            let seats = pot_seats(at);
            let (committed, pot) = (at.committed()[seats[0]] as f64, at.pot() as f64);
            grow(bp, node, seats, points, &mut |net| {
                shares.push(net.map(|x| ((x + committed) / pot) as f32));
                shares.len() - 1
            });
        }))
    }

    /// [`Rest::new`] with the real hand's chips: the file's strategy as before, but every bet is the same share of the
    /// real pot (all in stays all in), so the ends pay what the real pot and stacks pay. After a size the file doesn't know the
    /// two differ. `real` is the real hand at the start of the same street.
    pub fn with_real_chips<B: Bucketer + Sync>(bp: &TableBlueprint<B>, node: u32, at: &State, real: &State) -> Option<Rest> {
        Rest::beside(bp, node, at, real, 0, &[]).map(|x| x.0)
    }

    /// The same, and how the player `him` (0 out of position) goes on there as each of `files` does, by its own card groups; the betting stays our file's:
    /// a size that the other file likes and ours doesn't have is ours that comes nearest ([`Move`]). `None` for a file that can't follow the hand to here.
    #[allow(clippy::type_complexity)]
    fn beside<B: Bucketer + Sync>(bp: &TableBlueprint<B>, node: u32, at: &State, real: &State, him: usize, files: &[&dyn GoesOn]) -> Option<(Rest, Vec<Option<Parts>>)> {
        let street = at.street();
        if bp.game().tree().node(node).street != street || real.street() != street || !matches!(street, Street::Turn | Street::River) {
            return None;
        }
        let two = |s: &State| (0..s.num_players()).filter(|&x| !s.is_folded(x)).count() == 2;
        if !two(at) || !two(real) {
            return None;
        }
        let (mut points, mut shares, mut spots) = (Vec::new(), Vec::new(), Vec::new());
        {
            let seats = [pot_seats(at), pot_seats(real)];
            let (start, pot) = (real.committed()[seats[1][0]] as f64, real.pot() as f64);
            let known = (!files.is_empty()).then_some(&mut spots);
            grow_real(bp, node, [at.clone(), real.clone()], seats, &mut points, known, &mut |s| {
                let (all, put) = (s.pot() as f64, s.committed()[seats[1][0]] as f64);
                let share = |take: f64| ((take * all - put + start) / pot) as f32;
                shares.push(match (s.is_folded(seats[1][0]), s.is_folded(seats[1][1])) {
                    (true, _) => [share(0.0); 3],
                    (_, true) => [share(1.0); 3],
                    _ => [share(0.0), share(0.5), share(1.0)],
                });
                shares.len() - 1
            });
        }
        let ours = Rest::of_file(bp, points, shares);
        let others = files.iter().map(|file| ours.0.going_on_by(*file, him, &ours.1, &spots)).collect();
        Some((ours.0, others))
    }

    /// The chances of `him` in this rest of the hand if he goes on as `file` does. `points` and `spots`: its decisions.
    fn going_on_by(&self, file: &dyn GoesOn, him: usize, points: &[Point], spots: &[Spot]) -> Option<Parts> {
        file.place(&spots[0].0)?;
        // By point of his: the file's place, and for each of its moves which of ours it is.
        let places: Vec<Option<(u32, Vec<usize>)>> = points.iter().zip(spots).map(|(p, (real, ours))| {
            let (place, moves) = file.place(real).filter(|_| p.player == him)?;
            Some((place, moves.into_iter().map(|m| m.among(ours)).collect()))
        }).collect();
        let numbered: Vec<Point> = points.iter().enumerate().map(|(i, p)| Point { node: i as u32, ..p.clone() }).collect();
        let play = |point: u32, group: u64, out: &mut [f64]| {
            out.fill(0.0);
            match &places[point as usize] {
                Some((place, to)) => {
                    let mut own = [0f64; MAX_EDGES];
                    file.play(*place, group, &mut own[..to.len()]);
                    to.iter().zip(&own).for_each(|(&t, x)| out[t] += x);
                }
                None => out[Move::Pass.among(&spots[point as usize].1)] = 1.0,
            }
        };
        Some(parts_of(&play, &numbered, self.shares.len(), him, [Street::Turn, Street::River].map(|s| file.groups(s))))
    }

    fn from_ends<B: Bucketer + Sync>(bp: &TableBlueprint<B>, ends: impl FnOnce(&mut Vec<Point>, &mut Vec<[f32; 3]>)) -> Rest {
        let mut points: Vec<Point> = Vec::new();
        let mut shares: Vec<[f32; 3]> = Vec::new();
        ends(&mut points, &mut shares);
        Rest::of_file(bp, points, shares).0
    }

    fn of_file<B: Bucketer + Sync>(bp: &TableBlueprint<B>, points: Vec<Point>, shares: Vec<[f32; 3]>) -> (Rest, Vec<Point>) {
        let groups = [bp.game().bucketer().num_buckets(Street::Turn), bp.game().bucketer().num_buckets(Street::River)];
        (Rest::made(&points, shares, groups, &|node, group, out| bp.strategy_into(node, group, out)), points)
    }

    /// The same for the outside bot's file, from the real hand at the start of the turn or the river.
    pub fn of_reader(reader: &Reader, start: &State) -> Option<Rest> {
        if start.is_terminal() || (0..start.num_players()).filter(|&s| !start.is_folded(s)).count() != 2 {
            return None;
        }
        let at = reader.situation(&lbr::PublicState::new(start));
        let walk = at.walk();
        if at.lost() || walk.street() != start.street() || !matches!(start.street(), Street::Turn | Street::River) {
            return None;
        }
        let groups = [Street::Turn, Street::River].map(|s| reader.groups().counts[s.index()]);
        Some(Rest::of_walk(walk, pot_seats(start), groups, &|walk| reader.held(walk)))
    }

    /// The same from a place in the bot's game where the turn or the river starts: `seats` out of and in position, the card groups of
    /// the turn and the river, and what the file holds for each of them (`None`: nothing).
    pub fn of_walk(walk: &Walk, seats: [usize; 2], groups: [usize; 2], held: &dyn Fn(&Walk) -> Vec<Option<Stored>>) -> Rest {
        let mut grown = Grown {
            ask: held,
            seats,
            committed: walk.game().committed()[seats[0]] as f64,
            pot: walk.game().pot() as f64,
            points: Vec::new(),
            shares: Vec::new(),
            held: Vec::new(),
        };
        grown.grow(walk);
        let Grown { points, shares, held, .. } = grown;
        Rest::made(&points, shares, groups.map(|g| g as u64), &|node, group, out| match &held[node as usize][group as usize] {
            Some(stored) => {
                let all: f64 = stored[..out.len()].iter().map(|&q| q as f64).sum();
                out.iter_mut().zip(stored).for_each(|(o, &q)| *o = q as f64 / all);
            }
            // A hand that never got here while the bot learned: it plays any move.
            None => out.fill(1.0 / out.len() as f64),
        })
    }

    /// `play` writes the chances of the file's moves at a point's place for a card group.
    fn made(points: &[Point], shares: Vec<[f32; 3]>, groups: [u64; 2], play: &(dyn Fn(u32, u64, &mut [f64]) + Sync)) -> Rest {
        let parts = [0, 1].map(|player| Arc::new(parts_of(play, points, shares.len(), player, groups)));
        Rest { shares, parts, river: points.iter().all(|p| p.river), decisions: points.len() }
    }

    pub fn ends(&self) -> usize {
        self.shares.len()
    }

    /// What two hands are worth on one turn and river: `out` and `inn` the turn and river groups of the
    /// players out of and in position, `result` 0 when the second has the better hand, 1 for a tie, 2.
    pub fn value(&self, out: (u16, u16), inn: (u16, u16), result: usize) -> [f32; 16] {
        let (mut a, mut b) = (Vec::new(), Vec::new());
        self.reach(0, out.0, out.1, &mut a);
        self.reach(1, inn.0, inn.1, &mut b);
        b.chunks_exact_mut(CHOICES).zip(&self.shares).for_each(|(v, s)| v.iter_mut().for_each(|x| *x *= s[result]));
        pair(&a, &b)
    }

    /// The chance of `player` with a turn and a river group to get to each end, by version.
    fn reach(&self, player: usize, turn: u16, river: u16, out: &mut Vec<f32>) {
        let (t, r) = (&self.parts[player][0][turn as usize], &self.parts[player][1][river as usize]);
        out.extend(t.iter().zip(r).map(|(a, b)| a * b));
    }

    /// The leaf's table on this flop: the share of the pot of the player out of position, by the two
    /// hands' classes and pair of versions, `[class][class][version x 4 + version]`.
    pub fn table(&self, on: &Runouts, classes: [&[u32]; 2], sizes: [usize; 2], draw: &Draw, salt: u64) -> Vec<f32> {
        self.table_by(None, on, classes, sizes, draw, salt)
    }

    /// With `files` one player's four versions are four files' own play.
    fn table_by(&self, files: Option<&ByFiles>, on: &Runouts, classes: [&[u32]; 2], sizes: [usize; 2], draw: &Draw, salt: u64) -> Vec<f32> {
        added(on, sizes, |first| self.piece(files, on, classes, sizes, draw, salt, first))
    }

    /// The sums and counts of [`PIECE`] runouts from `first` on, eight numbers at a time where the processor can. The results are the
    /// same bit for bit: nothing is multiplied and added in one step.
    #[allow(clippy::too_many_arguments)]
    fn piece(&self, files: Option<&ByFiles>, on: &Runouts, classes: [&[u32]; 2], sizes: [usize; 2], draw: &Draw, salt: u64, first: usize) -> (Vec<f32>, Vec<f32>) {
        #[cfg(target_arch = "x86_64")]
        if std::arch::is_x86_feature_detected!("avx2") {
            // SAFETY: the processor has AVX2, asked for one line above.
            return unsafe { self.piece_by_eight(files, on, classes, sizes, draw, salt, first) };
        }
        self.piece_plain(files, on, classes, sizes, draw, salt, first)
    }

    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    #[allow(clippy::too_many_arguments)]
    fn piece_by_eight(&self, files: Option<&ByFiles>, on: &Runouts, classes: [&[u32]; 2], sizes: [usize; 2], draw: &Draw, salt: u64, first: usize) -> (Vec<f32>, Vec<f32>) {
        self.piece_plain(files, on, classes, sizes, draw, salt, first)
    }

    /// Every hand out of position in order, and for each its partners in the order they are drawn. Few of the pairs differ for the
    /// file ([`Keys`]), so what a pair is worth is worked out when it first comes up and then looked up. The values are added
    /// up pair by pair, in the order of the draws: the same sums as with every pair worked out ([`Rest::table_by_pair`]).
    #[inline(always)]
    #[allow(clippy::too_many_arguments)]
    fn piece_plain(&self, files: Option<&ByFiles>, on: &Runouts, classes: [&[u32]; 2], sizes: [usize; 2], draw: &Draw, salt: u64, first: usize) -> (Vec<f32>, Vec<f32>) {
        let cells = sizes[0] * sizes[1];
        let width = CHOICES * self.ends();
        let mut sum = vec![0f32; cells * LANES];
        let mut count = vec![0f32; cells];
        let mut rng = Rng::new(mix(draw.seed ^ mix(salt ^ first as u64)));
        let n = on.hands[1].first().map_or(0, Vec::len);
        let (mut out, mut inn, mut paid) = (Vec::new(), Vec::new(), Vec::new());
        let mut held: Vec<Held> = Vec::with_capacity(n);
        let (mut strengths, mut codes, mut drawn) = (Vec::with_capacity(n), Vec::with_capacity(n), vec![0u32; draw.partners]);
        // Many partners: what a hand meets in each of them is looked up in a row made for it.
        let by_row = draw.partners == 0 || draw.partners >= n / 16;
        let mut row = vec![APART; n];
        // One place more than there are partners: a pair that shares a card is written there and forgotten.
        let mut met = vec![0u32; if draw.partners == 0 { n } else { draw.partners } + 1];
        let (mut place, mut values, mut new, mut since) = (Vec::new(), Vec::new(), Vec::new(), 1u32);
        let mut lines = Lines::default();
        // By result: what each end pays, once for each version.
        let by_result: [Vec<f32>; 3] = std::array::from_fn(|result| self.shares.iter().flat_map(|s| [s[result]; CHOICES]).collect());
        for k in first..(first + PIECE).min(on.len()) {
            // By player: the key of each hand, and how many there are.
            let keys = |p: usize, reach: &mut Vec<f32>| {
                reach.clear();
                if let Some(files) = files.filter(|x| x.him == p) {
                    let keys = &files.keys[k][self.river as usize];
                    keys.groups.iter().for_each(|groups| files.reach(groups, self.ends(), reach));
                    return (&keys.of[..], keys.groups.len());
                }
                let keys = &on.keys[p][k][self.river as usize];
                keys.groups.iter().for_each(|&(turn, river)| self.reach(p, turn, river, reach));
                (&keys.of[..], keys.groups.len())
            };
            let keys = [keys(0, &mut out), keys(1, &mut inn)];
            // The other player's chances times what each end pays, for each result.
            paid.clear();
            paid.resize(3 * inn.len(), 0.0);
            for (three, row) in paid.chunks_exact_mut((3 * width).max(1)).zip(inn.chunks_exact(width.max(1))) {
                for (to, share) in three.chunks_exact_mut(width).zip(&by_result) {
                    to.iter_mut().zip(row.iter().zip(share)).for_each(|(to, (v, s))| *to = v * s);
                }
            }
            held.clear();
            held.extend(on.hands[1][k].iter().zip(&on.masks[1]).zip(keys[1].0).zip(classes[1]).map(|(((h, &mask), &key), &class)| Held {
                // Blocked by the board: as if it held every card.
                mask: if h.0 == NONE { u64::MAX } else { mask },
                strength: h.2 as u32,
                code: class << 16 | 3 * key,
            }));
            strengths.clear();
            strengths.extend(held.iter().map(|g| g.strength));
            codes.clear();
            codes.extend(held.iter().map(|g| if g.mask == u64::MAX { APART } else { g.code }));
            let wide = 3 * keys[1].1;
            // Places count on from one runout to the next: what stands here from those before is under `since`, so nothing is wiped.
            since += values.len() as u32;
            values.clear();
            if place.len() < keys[0].1 * wide {
                place.resize(keys[0].1 * wide, 0);
            }
            lines.clear(keys[0].1);
            for (i, h) in on.hands[0][k].iter().enumerate().filter(|(_, h)| h.0 != NONE) {
                let (mask, strength) = (on.masks[0][i], h.2 as u32);
                // Which of the pairs of keys and results it is, and the partner's class.
                let code = |g: &Held| g.code + (strength >= g.strength) as u32 + (strength > g.strength) as u32;
                let mut many = 0;
                partners(&mut rng, n, &mut drawn);
                if by_row {
                    for ((to, &code), &other) in row.iter_mut().zip(&codes).zip(&strengths) {
                        *to = code + (strength >= other) as u32 + (strength > other) as u32;
                    }
                    for &j in &on.apart[i] {
                        row[j as usize] = APART;
                    }
                    let mut meet = |code: u32| {
                        met[many] = code;
                        many += (code < APART) as usize;
                    };
                    if draw.partners == 0 {
                        row.iter().for_each(|&code| meet(code));
                    }
                    for &j in &drawn {
                        meet(row[j as usize]);
                    }
                } else {
                    for &j in &drawn {
                        let g = &held[j as usize];
                        met[many] = code(g);
                        many += (mask & g.mask == 0) as usize;
                    }
                }
                let met = &mut met[..many];
                // Pairs that didn't come up before on these cards.
                let key = keys[0].0[i] as usize;
                let places = &mut place[key * wide..][..wide];
                new.clear();
                for code in met.iter() {
                    let at = &mut places[(code & 0xffff) as usize];
                    if *at < since {
                        *at = since + (values.len() + new.len()) as u32;
                        new.push(code & 0xffff);
                    }
                }
                if !new.is_empty() {
                    lines.values(key, &out[key * width..][..width], &paid, &new, &mut values);
                }
                let cells = classes[0][i] as usize * sizes[1];
                let (sums, counts) = (&mut sum[cells * LANES..][..sizes[1] * LANES], &mut count[cells..][..sizes[1]]);
                for &code in met.iter() {
                    let class = (code >> 16) as usize;
                    counts[class] += 1.0;
                    let to: &mut [f32; LANES] = (&mut sums[class * LANES..][..LANES]).try_into().unwrap();
                    // Whole, not number by number in place: that keeps it eight at a time.
                    let (mut s, v) = (*to, &values[(places[(code & 0xffff) as usize] - since) as usize]);
                    for l in 0..LANES {
                        s[l] += v[l];
                    }
                    *to = s;
                }
            }
        }
        (sum, count)
    }

    /// [`Rest::table`] with every pair of hands worked out by itself: the reference.
    #[cfg(test)]
    fn table_by_pair(&self, on: &Runouts, classes: [&[u32]; 2], sizes: [usize; 2], draw: &Draw, salt: u64) -> Vec<f32> {
        added(on, sizes, |first| {
            let mut sum = vec![0f32; sizes[0] * sizes[1] * LANES];
            let mut count = vec![0f32; sizes[0] * sizes[1]];
            let mut rng = Rng::new(mix(draw.seed ^ mix(salt ^ first as u64)));
            for k in first..(first + PIECE).min(on.len()) {
                let hands = [&on.hands[0][k], &on.hands[1][k]];
                for (i, h) in hands[0].iter().enumerate().filter(|(_, h)| h.0 != NONE) {
                    let hole = combo_cards(on.combos[0][i]);
                    for j in 0..if draw.partners == 0 { hands[1].len() } else { draw.partners } {
                        let j = if draw.partners == 0 { j } else { (rng.next_f64() * hands[1].len() as f64) as usize };
                        let g = hands[1][j];
                        let other = combo_cards(on.combos[1][j]);
                        if g.0 == NONE || hole.iter().any(|c| other.contains(c)) {
                            continue;
                        }
                        let v = self.value((h.0, h.1), (g.0, g.1), result_of(h.2, g.2));
                        let cell = classes[0][i] as usize * sizes[1] + classes[1][j] as usize;
                        count[cell] += 1.0;
                        sum[cell * LANES..(cell + 1) * LANES].iter_mut().zip(&v).for_each(|(s, v)| *s += v);
                    }
                }
            }
            (sum, count)
        })
    }
}

/// The table made of pieces of runouts, each with its own sums, added up in order: the same on any number of threads.
fn added(on: &Runouts, sizes: [usize; 2], piece: impl Fn(usize) -> (Vec<f32>, Vec<f32>) + Sync) -> Vec<f32> {
    let firsts: Vec<usize> = (0..on.len()).step_by(PIECE).collect();
    let mut sum = vec![0f64; sizes[0] * sizes[1] * LANES];
    let mut count = vec![0f64; sizes[0] * sizes[1]];
    // Few pieces at a time in memory: a table of every pair of hands is large.
    for some in firsts.chunks(16) {
        let done: Vec<(Vec<f32>, Vec<f32>)> = some.par_iter().map(|&f| piece(f)).collect();
        for (s, c) in done {
            sum.iter_mut().zip(&s).for_each(|(a, &b)| *a += b as f64);
            count.iter_mut().zip(&c).for_each(|(a, &b)| *a += b as f64);
        }
    }
    smooth(&sum, &count, sizes)
}

/// A hand in position on one runout.
struct Held {
    mask: u64,
    strength: u32,
    /// Its class, and in the lower half three times its place among the [`Keys`]: both are under 2,000.
    code: u32,
}

/// Codes from here on: the two hands can't be there together.
const APART: u32 = u32::MAX - 2;

/// Draws of `0..n`, each `(rng.next_f64() * n) as usize`.
#[inline(always)]
fn partners(rng: &mut Rng, n: usize, out: &mut [u32]) {
    let mut own = rng.clone();
    let mut raw = [0u64; 64];
    for out in out.chunks_mut(64) {
        for x in &mut raw[..out.len()] {
            *x = own.next_u64();
        }
        for (to, x) in out.iter_mut().zip(&raw) {
            let x = (x >> 11) as f64 * (1.0 / (1u64 << 53) as f64) * n as f64;
            // SAFETY: from 0 to `n`, which is at most 1,326.
            *to = unsafe { x.to_int_unchecked::<i32>() } as u32;
        }
    }
    *rng = own;
}

/// The chances of the player out of position without the ends it never gets to, for each of its [`Keys`] that was asked for.
#[derive(Default)]
struct Lines {
    /// By key: where its line starts and stops, once it is made.
    at: Vec<Option<(usize, usize)>>,
    /// The places of the ends in a player's chances.
    ends: Vec<usize>,
    /// For each of them the four versions' chances, each four times, a number for each of the other player's versions.
    chances: Vec<[f32; LANES]>,
}

impl Lines {
    fn clear(&mut self, keys: usize) {
        self.at.clear();
        self.at.resize(keys, None);
        self.ends.clear();
        self.chances.clear();
    }

    /// What this key, with the chances `reach`, is worth against each of these rows of `paid`: the two players' chances, one of them
    /// already times the pay, added up over the ends for each pair of versions.
    #[inline(always)]
    fn values(&mut self, key: usize, reach: &[f32], paid: &[f32], rows: &[u32], out: &mut Vec<[f32; LANES]>) {
        let (from, to) = match self.at[key] {
            Some(x) => x,
            None => {
                let from = self.ends.len();
                for (e, v) in reach.chunks_exact(CHOICES).enumerate().filter(|(_, v)| v.iter().any(|&x| x != 0.0)) {
                    self.ends.push(e * CHOICES);
                    self.chances.push(std::array::from_fn(|l| v[l / CHOICES]));
                }
                *self.at[key].insert((from, self.ends.len()))
            }
        };
        let (ends, chances, width) = (&self.ends[from..to], &self.chances[from..to], reach.len());
        let row = |r: &u32| &paid[*r as usize * width..][..width];
        let mut some = rows.chunks_exact(TOGETHER);
        for r in &mut some {
            out.extend(sums::<TOGETHER>(ends, chances, std::array::from_fn(|i| row(&r[i]))));
        }
        for r in some.remainder() {
            out.extend(sums::<1>(ends, chances, [row(r)]));
        }
    }
}

/// Rows of the other player worked out side by side.
const TOGETHER: usize = 4;

#[inline(always)]
fn sums<const N: usize>(ends: &[usize], chances: &[[f32; LANES]], paid: [&[f32]; N]) -> [[f32; LANES]; N] {
    let mut v = [[0f32; LANES]; N];
    for (&e, x) in ends.iter().zip(chances) {
        for (v, paid) in v.iter_mut().zip(&paid) {
            let y: &[f32; CHOICES] = paid[e..e + CHOICES].try_into().unwrap();
            for l in 0..LANES {
                v[l] += x[l] * y[l % CHOICES];
            }
        }
    }
    v
}

/// Runouts that share one stream of draws.
const PIECE: usize = 16;

#[cfg(test)]
fn result_of(out: u16, inn: u16) -> usize {
    match out.cmp(&inn) {
        std::cmp::Ordering::Less => 0,
        std::cmp::Ordering::Equal => 1,
        std::cmp::Ordering::Greater => 2,
    }
}

/// The two players' chances, one of them already times the pay, added up over the ends for each pair
/// of versions.
#[inline]
fn pair(out: &[f32], paid: &[f32]) -> [f32; LANES] {
    let mut v = [0f32; LANES];
    for (a, b) in out.chunks_exact(CHOICES).zip(paid.chunks_exact(CHOICES)) {
        for (row, x) in v.chunks_exact_mut(CHOICES).zip(a) {
            for (s, y) in row.iter_mut().zip(b) {
                *s += x * y;
            }
        }
    }
    v
}

/// Copies the tree under `node` and returns its place among the points.
fn grow<B: Bucketer + Sync>(
    bp: &TableBlueprint<B>,
    node: u32,
    seats: [usize; 2],
    points: &mut Vec<Point>,
    end: &mut dyn FnMut([f64; 3]) -> usize,
) -> usize {
    let tree = bp.game().tree();
    let n = *tree.node(node);
    let here = points.len();
    points.push(Point {
        node,
        player: usize::from(n.player as usize != seats[0]),
        river: n.street == Street::River,
        next: Vec::new(),
    });
    let kinds: Vec<usize> = tree.actions(node).map(kind).collect();
    for (i, k) in kinds.into_iter().enumerate() {
        let to = match tree.next(node, i) {
            TableNext::Node(c) => Ok(grow(bp, c, seats, points, end)),
            TableNext::End(e) => {
                let ending = &tree.endings()[e as usize];
                let net = [(1, 2), (1, 1), (2, 1)].map(|(out, inn)| {
                    let mut ranks = [0u32; MAX_PLAYERS];
                    (ranks[seats[0]], ranks[seats[1]]) = (out, inn);
                    let won = winnings(ending, bp.game().players(), &ranks);
                    won[seats[0]] as f64 - ending.committed[seats[0]] as f64
                });
                Err(end(net))
            }
        };
        points[here].next.push((k, to));
    }
    here
}

/// [`grow`] in the outside bot's own game.
struct Grown<'a> {
    ask: &'a dyn Fn(&Walk) -> Vec<Option<Stored>>,
    seats: [usize; 2],
    /// By the player out of position, and the pot, at the start.
    committed: f64,
    pot: f64,
    points: Vec<Point>,
    shares: Vec<[f32; 3]>,
    /// By point: what the file holds for each card group.
    held: Vec<Vec<Option<Stored>>>,
}

impl Grown<'_> {
    fn grow(&mut self, walk: &Walk) -> usize {
        let here = self.points.len();
        let seat = walk.game().current_player().expect("someone is to act");
        let river = walk.street() == Street::River;
        self.points.push(Point { node: here as u32, player: usize::from(seat != self.seats[0]), river, next: Vec::new() });
        self.held.push((self.ask)(walk));
        for (i, &a) in walk.moves().as_slice().iter().enumerate() {
            let after = walk.after(i);
            let to = match after.game().is_terminal() {
                false => Ok(self.grow(&after)),
                true => {
                    let game = after.game();
                    let (paid, pot) = (game.committed()[self.seats[0]] as f64, game.pot() as f64);
                    let won = match self.seats.map(|s| game.is_folded(s)) {
                        [true, _] => [0.0; 3],
                        [_, true] => [pot; 3],
                        _ => [0.0, pot / 2.0, pot],
                    };
                    self.shares.push(won.map(|w| ((w - paid + self.committed) / self.pot) as f32));
                    Err(self.shares.len() - 1)
                }
            };
            self.points[here].next.push((kind(a), to));
        }
        here
    }
}

/// [`grow`] along the real hand as well: `at` the file's hand and the real one. A real hand that is over ends the line there.
fn grow_real<B: Bucketer + Sync>(
    bp: &TableBlueprint<B>,
    node: u32,
    at: [State; 2],
    seats: [[usize; 2]; 2],
    points: &mut Vec<Point>,
    mut spots: Option<&mut Vec<Spot>>,
    end: &mut dyn FnMut(&State) -> usize,
) -> usize {
    let tree = bp.game().tree();
    let n = *tree.node(node);
    let here = points.len();
    let [abs, real] = &at;
    points.push(Point {
        node,
        player: usize::from(abs.current_player() != Some(seats[0][0])),
        river: n.street == Street::River,
        next: Vec::new(),
    });
    if let Some(spots) = spots.as_deref_mut() {
        spots.push((real.clone(), Vec::new()));
    }
    for (i, a) in tree.actions(node).collect::<Vec<_>>().into_iter().enumerate() {
        let same = match a {
            nlhe::Action::RaiseTo(x) => {
                let seat = abs.current_player().expect("somebody acts");
                let all_in = x >= abs.bets()[seat] + abs.stacks()[seat];
                let over = |s: &State| (s.max_bet() as f64, (s.pot() + s.max_bet() - s.bets()[s.current_player().unwrap()]) as f64);
                let ((bet, base), (real_bet, real_base)) = (over(abs), over(real));
                nlhe::Action::RaiseTo(if all_in { u32::MAX } else { (real_bet + (x as f64 - bet) / base * real_base).round() as u32 })
            }
            a => a,
        };
        let (mut next, mut then) = (abs.clone(), real.clone());
        next.apply(a).expect("the file's own move");
        let same = crate::street::legalize(real, same);
        if let Some(spots) = spots.as_deref_mut() {
            spots[here].1.push(Move::of(real, same));
        }
        then.apply(same).expect("a legal move");
        let to = match tree.next(node, i) {
            TableNext::Node(c) if !then.is_terminal() => Ok(grow_real(bp, c, [next, then], seats, points, spots.as_deref_mut(), end)),
            _ => Err(end(&then)),
        };
        points[here].next.push((kind(a), to));
    }
    here
}

/// One player's chances on the turn and on the river, with so many groups on each.
fn parts_of(play: &(dyn Fn(u32, u64, &mut [f64]) + Sync), points: &[Point], ends: usize, player: usize, groups: [u64; 2]) -> Parts {
    [0, 1].map(|river| (0..groups[river] as usize).into_par_iter().with_min_len(8).map(|g| part(play, points, ends, player, river == 1, g as u64)).collect())
}

/// One player's chances on one street with one group, by end and version.
fn part(play: &(dyn Fn(u32, u64, &mut [f64]) + Sync), points: &[Point], ends: usize, player: usize, river: bool, group: u64) -> Vec<f32> {
    let mut out = vec![0f32; ends * CHOICES];
    let mut todo = vec![(0usize, [1f64; CHOICES])];
    while let Some((at, reach)) = todo.pop() {
        let p = &points[at];
        let n = p.next.len();
        let mut chance = [[1f64; MAX_EDGES]; CHOICES];
        if p.player == player && p.river == river {
            let mut probs = [0f64; MAX_EDGES];
            play(p.node, group, &mut probs[..n]);
            let mut kinds = [0usize; MAX_EDGES];
            kinds.iter_mut().zip(&p.next).for_each(|(k, x)| *k = x.0);
            chance[0] = probs;
            for f in 0..CHOICES - 1 {
                biased(&probs[..n], &kinds[..n], f, &mut chance[f + 1][..n]);
            }
        }
        for (i, &(_, to)) in p.next.iter().enumerate() {
            let mut r = reach;
            r.iter_mut().zip(&chance).for_each(|(r, c)| *r *= c[i]);
            match to {
                Ok(next) => todo.push((next, r)),
                Err(e) => out[e * CHOICES..(e + 1) * CHOICES].iter_mut().zip(&r).for_each(|(o, &r)| *o = r as f32),
            }
        }
    }
    out
}

/// Cell means pulled toward row plus column by a few made-up draws, as the leaf tables do.
fn smooth(sum: &[f64], count: &[f64], sizes: [usize; 2]) -> Vec<f32> {
    let [rows, columns] = sizes;
    let mut out = vec![0f32; sum.len()];
    let mean = |s: f64, n: f64, other: f64| if n > 0.0 { s / n } else { other };
    let all_n: f64 = count.iter().sum();
    let (mut row_n, mut column_n) = (vec![0.0; rows], vec![0.0; columns]);
    for i in 0..rows {
        for j in 0..columns {
            row_n[i] += count[i * columns + j];
            column_n[j] += count[i * columns + j];
        }
    }
    for lane in 0..LANES {
        let (mut row, mut column) = (vec![0.0; rows], vec![0.0; columns]);
        for i in 0..rows {
            for j in 0..columns {
                let s = sum[(i * columns + j) * LANES + lane];
                row[i] += s;
                column[j] += s;
            }
        }
        let all = mean(row.iter().sum(), all_n, 0.5);
        for i in 0..rows {
            let r = mean(row[i], row_n[i], all);
            for j in 0..columns {
                let prior = r + mean(column[j], column_n[j], all) - all;
                let at = i * columns + j;
                out[at * LANES + lane] = ((sum[at * LANES + lane] + PRIOR_DEALS * prior) / (count[at] + PRIOR_DEALS)) as f32;
            }
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Card groups out of thin air: by the sum of the cards, `turn` and `river` of them.
    pub(super) struct Sums(pub u64, pub u64);

    impl Bucketer for Sums {
        fn num_buckets(&self, street: Street) -> u64 {
            if street == Street::Turn { self.0 } else { self.1 }
        }

        fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
            let all = hole.iter().chain(board).fold(7, |h, &c| mix(h + c as u64));
            all % self.num_buckets(if board.len() == 4 { Street::Turn } else { Street::River })
        }
    }

    /// The rest of a hand with made-up chances, a good part of them 0, and ends that pay from under nothing to more than the pot.
    pub(super) fn rest(rng: &mut Rng, ends: usize, groups: [usize; 2], river: bool) -> Rest {
        let mut chances = |groups: usize, sure: bool| -> Vec<Vec<f32>> {
            (0..groups)
                .map(|_| (0..ends).flat_map(|_| if sure { [1.0; CHOICES] } else { [(rng.next_f64() - 0.4).max(0.0); CHOICES].map(|x| (x * rng.next_f64()) as f32) }).collect())
                .collect()
        };
        let parts = [0, 1].map(|_| Arc::new([chances(groups[0], river), chances(groups[1], false)]));
        let shares = (0..ends).map(|_| [0; 3].map(|_| (3.0 * rng.next_f64() - 1.0) as f32)).collect();
        Rest { shares, parts, river, decisions: 0 }
    }

    /// Every value worked out once and looked up, eight numbers at a time or one by one, is the table of every pair worked out by
    /// itself, bit for bit: with few groups and with many, on a flop and on a turn, with drawn partners and with all of them.
    #[test]
    fn a_table_is_the_same_as_with_every_pair_worked_out() {
        let mut rng = Rng::new(11);
        let bits = |t: Vec<f32>| t.iter().map(|x| x.to_bits()).collect::<Vec<_>>();
        for (board, groups, ends) in [(3, [3, 4], 9), (3, [40, 60], 70), (4, [40, 5], 21), (4, [2, 90], 33)] {
            let flop: Vec<Card> = [5, 18, 40, 51][..board].to_vec();
            let mut list = |n: usize| -> Vec<usize> {
                let mut all: Vec<usize> = (0..crate::cards::NUM_COMBOS).filter(|&c| combo_cards(c).iter().all(|x| !flop.contains(x))).collect();
                (0..n).for_each(|i| all.swap(i, i + (rng.next_f64() * (1000 - i) as f64) as usize));
                all.truncate(n);
                all.sort_unstable();
                all
            };
            let combos = [list(130), list(90)];
            let rest = rest(&mut rng, ends, groups, board == 4);
            for partners in [0, 1, 7, 40] {
                let draw = Draw { runouts: 21, partners, seed: 3 };
                let on = Runouts::new(&Sums(groups[0] as u64, groups[1] as u64), &flop, [&combos[0], &combos[1]], &draw);
                let classes = [on.classes(0, 12, Alike::Spread), on.classes(1, 9, Alike::Cards)];
                let (class, sizes) = ([&classes[0].0[..], &classes[1].0[..]], [classes[0].1, classes[1].1]);
                let want = bits(rest.table_by_pair(&on, class, sizes, &draw, 8));
                assert_eq!(bits(rest.table(&on, class, sizes, &draw, 8)), want, "{board} cards, {groups:?}, {partners} partners");
                assert_eq!(bits(added(&on, sizes, |first| rest.piece_plain(None, &on, class, sizes, &draw, 8, first))), want, "one by one");
            }
        }
    }
}
