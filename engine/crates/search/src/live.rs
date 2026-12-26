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

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};

use abstract_game::{winnings, Bucketer, TableNext};
use blueprint::TableBlueprint;
use cfr::Rng;
use nlhe::{Card, State, Street, MAX_PLAYERS};
use outside::plcp::{reader::Reader, small::Stored, walk::Walk};
use rayon::prelude::*;

use crate::cards::{combo_cards, eval_card, mix};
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

const LANES: usize = CHOICES * CHOICES;
const NONE: u16 = u16::MAX;

/// Hands on drawn turn and river cards: their groups and who beats whom.
pub struct Runouts {
    /// The combos of each player, as the solve lists them.
    combos: [Vec<usize>; 2],
    cards: Vec<(Card, Card)>,
    /// `[runout][combo]` a player: the turn group ([`NONE`] when a card is blocked), the river group,
    /// the hand's strength.
    hands: [Vec<Vec<(u16, u16, u16)>>; 2],
}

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
        let hands = combos.map(|list| {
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
        Runouts { combos: combos.map(|c| c.to_vec()), cards, hands }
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

/// What works a flop solve's leaf values out: `ends` are the hands at the ends of the flop, `choices` the
/// versions each player picks from.
pub trait LeafWorker: Sync {
    fn values(&self, how: &How, flop: &[Card], combos: [&[usize]; 2], ends: &[&State], choices: [usize; 2]) -> Values;
}

impl<B: Bucketer + Sync + Send> LeafWorker for TableBlueprint<B> {
    fn values(&self, how: &How, flop: &[Card], combos: [&[usize]; 2], ends: &[&State], choices: [usize; 2]) -> Values {
        values_by(self.game().bucketer(), how, flop, combos, ends, choices, |state| {
            let (node, at, _) = self.walk(&lbr::PublicState::new(state));
            Rest::with_real_chips(self, node?, &at, state)
        })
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
    // The same flop and the same hands draw the same cards, so a match repeats.
    let seed = flop.iter().chain([&99]).fold(0x5eed, |h, &c| mix(h ^ c as u64));
    let draw = Draw { runouts: how.runouts, partners: how.partners, seed };
    let on = Runouts::new(groups, flop, combos, &draw);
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
    let classes = made.map(|m| m.0);
    let tables: Vec<_> = ends
        .par_iter()
        .enumerate()
        .map(|(i, state)| Some(pick(rest(state)?.table(&on, [&classes[0], &classes[1]], sizes, &draw, i as u64), choices)))
        .collect();
    let lost = tables.iter().filter(|t| t.is_none()).count();
    WORKED[0].fetch_add(tables.len() as u64, Relaxed);
    WORKED[1].fetch_add(lost as u64, Relaxed);
    Values { classes, sizes, tables }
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
    parts: [[Vec<Vec<f32>>; 2]; 2],
    /// Decision points, for the reports.
    pub decisions: usize,
}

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
        let street = at.street();
        if bp.game().tree().node(node).street != street || real.street() != street || !matches!(street, Street::Turn | Street::River) {
            return None;
        }
        let two = |s: &State| (0..s.num_players()).filter(|&x| !s.is_folded(x)).count() == 2;
        if !two(at) || !two(real) {
            return None;
        }
        Some(Rest::from_ends(bp, |points, shares| {
            let seats = [pot_seats(at), pot_seats(real)];
            let (start, pot) = (real.committed()[seats[1][0]] as f64, real.pot() as f64);
            grow_real(bp, node, [at.clone(), real.clone()], seats, points, &mut |s| {
                let (all, put) = (s.pot() as f64, s.committed()[seats[1][0]] as f64);
                let share = |take: f64| ((take * all - put + start) / pot) as f32;
                shares.push(match (s.is_folded(seats[1][0]), s.is_folded(seats[1][1])) {
                    (true, _) => [share(0.0); 3],
                    (_, true) => [share(1.0); 3],
                    _ => [share(0.0), share(0.5), share(1.0)],
                });
                shares.len() - 1
            });
        }))
    }

    fn from_ends<B: Bucketer + Sync>(bp: &TableBlueprint<B>, ends: impl FnOnce(&mut Vec<Point>, &mut Vec<[f32; 3]>)) -> Rest {
        let mut points: Vec<Point> = Vec::new();
        let mut shares: Vec<[f32; 3]> = Vec::new();
        ends(&mut points, &mut shares);
        let groups = [bp.game().bucketer().num_buckets(Street::Turn), bp.game().bucketer().num_buckets(Street::River)];
        Rest::made(points, shares, groups, &|node, group, out| bp.strategy_into(node, group, out))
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
        Rest::made(points, shares, groups.map(|g| g as u64), &|node, group, out| match &held[node as usize][group as usize] {
            Some(stored) => {
                let all: f64 = stored[..out.len()].iter().map(|&q| q as f64).sum();
                out.iter_mut().zip(stored).for_each(|(o, &q)| *o = q as f64 / all);
            }
            // A hand that never got here while the bot learned: it plays any move.
            None => out.fill(1.0 / out.len() as f64),
        })
    }

    /// `play` writes the chances of the file's moves at a point's place for a card group.
    fn made(points: Vec<Point>, shares: Vec<[f32; 3]>, groups: [u64; 2], play: &(dyn Fn(u32, u64, &mut [f64]) + Sync)) -> Rest {
        let parts = [0, 1].map(|player| {
            [0, 1].map(|river| {
                (0..groups[river] as usize)
                    .into_par_iter()
                    .with_min_len(8)
                    .map(|g| part(play, &points, shares.len(), player, river == 1, g as u64))
                    .collect()
            })
        });
        Rest { shares, parts, decisions: points.len() }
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
        let cells = sizes[0] * sizes[1];
        let width = CHOICES * self.ends();
        // A piece of runouts at a time, each with its own sums, added up in order: the same on any
        // number of threads.
        let piece = |first: usize| {
            let mut sum = vec![0f32; cells * LANES];
            let mut count = vec![0f32; cells];
            let mut rng = Rng::new(mix(draw.seed ^ mix(salt ^ first as u64)));
            let mut keys: [Keys; 2] = [Keys::default(), Keys::default()];
            for k in first..(first + PIECE).min(on.len()) {
                let hands = [&on.hands[0][k], &on.hands[1][k]];
                for p in 0..2 {
                    keys[p].fill(self, p, hands[p]);
                }
                let [out, inn] = &keys;
                // The other player's chances times what each end pays, for each result.
                let paid: Vec<Vec<f32>> = (0..3)
                    .map(|result| {
                        let pays = self.shares.iter().map(|s| s[result]);
                        let row = |r: &[f32]| -> Vec<f32> {
                            r.chunks_exact(CHOICES).zip(pays.clone()).flat_map(|(v, x)| [v[0] * x, v[1] * x, v[2] * x, v[3] * x]).collect()
                        };
                        inn.reach.chunks_exact(width).flat_map(row).collect()
                    })
                    .collect();
                if draw.partners == 0 {
                    // Every pair of keys once a result, then every pair of hands.
                    let (a, b) = (out.count(width), inn.count(width));
                    let mut value = vec![[0f32; LANES]; a * b * 3];
                    for (i, x) in out.reach.chunks_exact(width).enumerate() {
                        for (result, paid) in paid.iter().enumerate() {
                            for (j, y) in paid.chunks_exact(width).enumerate() {
                                value[(i * b + j) * 3 + result] = pair(x, y);
                            }
                        }
                    }
                    for (i, h) in hands[0].iter().enumerate().filter(|(_, h)| h.0 != NONE) {
                        let hole = combo_cards(on.combos[0][i]);
                        for (j, g) in hands[1].iter().enumerate().filter(|(_, g)| g.0 != NONE) {
                            let other = combo_cards(on.combos[1][j]);
                            if hole.iter().any(|c| other.contains(c)) {
                                continue;
                            }
                            let v = &value[(out.of[i] as usize * b + inn.of[j] as usize) * 3 + result_of(h.2, g.2)];
                            let cell = classes[0][i] as usize * sizes[1] + classes[1][j] as usize;
                            count[cell] += 1.0;
                            sum[cell * LANES..(cell + 1) * LANES].iter_mut().zip(v).for_each(|(s, v)| *s += v);
                        }
                    }
                    continue;
                }
                for (i, h) in hands[0].iter().enumerate().filter(|(_, h)| h.0 != NONE) {
                    let hole = combo_cards(on.combos[0][i]);
                    let x = &out.reach[out.of[i] as usize * width..][..width];
                    for _ in 0..draw.partners {
                        let j = (rng.next_f64() * hands[1].len() as f64) as usize;
                        let g = hands[1][j];
                        let other = combo_cards(on.combos[1][j]);
                        if g.0 == NONE || hole.iter().any(|c| other.contains(c)) {
                            continue;
                        }
                        let v = pair(x, &paid[result_of(h.2, g.2)][inn.of[j] as usize * width..][..width]);
                        let cell = classes[0][i] as usize * sizes[1] + classes[1][j] as usize;
                        count[cell] += 1.0;
                        sum[cell * LANES..(cell + 1) * LANES].iter_mut().zip(&v).for_each(|(s, v)| *s += v);
                    }
                }
            }
            (sum, count)
        };
        let firsts: Vec<usize> = (0..on.len()).step_by(PIECE).collect();
        let mut sum = vec![0f64; cells * LANES];
        let mut count = vec![0f64; cells];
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
}

/// Runouts that share one stream of draws.
const PIECE: usize = 16;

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

/// The hands of one runout by their two groups: hands with the same ones play alike.
#[derive(Default)]
struct Keys {
    of: Vec<u32>,
    reach: Vec<f32>,
    seen: std::collections::HashMap<(u16, u16), u32>,
}

impl Keys {
    fn fill(&mut self, rest: &Rest, player: usize, hands: &[(u16, u16, u16)]) {
        self.of.clear();
        self.reach.clear();
        self.seen.clear();
        for &(turn, river, _) in hands {
            if turn == NONE {
                self.of.push(0);
                continue;
            }
            let next = self.seen.len() as u32;
            let at = *self.seen.entry((turn, river)).or_insert(next);
            if at == next {
                rest.reach(player, turn, river, &mut self.reach);
            }
            self.of.push(at);
        }
    }

    fn count(&self, width: usize) -> usize {
        self.reach.len() / width
    }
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
        then.apply(crate::street::legalize(real, same)).expect("a legal move");
        let to = match tree.next(node, i) {
            TableNext::Node(c) if !then.is_terminal() => Ok(grow_real(bp, c, [next, then], seats, points, end)),
            _ => Err(end(&then)),
        };
        points[here].next.push((kind(a), to));
    }
    here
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
