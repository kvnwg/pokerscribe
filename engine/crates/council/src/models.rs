//! The four kinds of model, what each asks of a hand, and what a player's moves say about the cards.

use std::sync::OnceLock;

use nlhe::{Action, Card, State};

use crate::amateur::{Amateur, Holds};
use crate::cards::{self, made, mask, seen_by_amateur, strength, OnBoard, Starts, HANDS, NO_DRAW, STARTS};
use crate::dice::{mix, Dice};
use crate::doubles::{self, Doubles, Holding};
use crate::invented::{Invented, LEAST};
use crate::learned::{self, Types};
use crate::spot::{Did, Facts, Seen};

/// A kind of model. The council holds several models of each, and every kind has its own say.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Kind {
    Invented,
    Learned,
    Doubles,
    Amateurs,
}

impl Kind {
    pub const ALL: [Kind; 4] = [Kind::Invented, Kind::Learned, Kind::Doubles, Kind::Amateurs];

    /// Its letter in an agent's name (`kinds=GTDR`) and in the audit's tables.
    pub fn letter(self) -> char {
        match self {
            Kind::Invented => 'G',
            Kind::Learned => 'T',
            Kind::Doubles => 'D',
            Kind::Amateurs => 'R',
        }
    }

    pub fn of_letter(letter: char) -> Option<Kind> {
        Kind::ALL.into_iter().find(|k| k.letter() == letter)
    }
}

/// A player whose whole strategy is known: a stand-in for a model when somebody **measures** what perfect
/// knowledge of the others would win (`docs/research/runs/council/room/README.md`). **Never part of a bot:** no kind of
/// model is made of these, no agent's name leads to one, and the crate has none of its own.
pub trait OpenBook: Send + Sync + std::fmt::Debug {
    /// Multiplies each hand's weight, in the order of [`Starts::hands`], by the chance that the player to act at `s`
    /// does `did` with it. The cards in `s` aren't looked at.
    fn weigh(&self, s: &State, did: Did, weights: &mut [f64]);
    /// The move at `s` with the cards that `s` gives the player to act; `seed` is new at every decision.
    fn act(&self, s: &State, seed: u64) -> Action;
}

/// One model of a player.
#[derive(Clone, Debug)]
pub enum Model {
    /// For measurements only ([`OpenBook`]).
    Open(std::sync::Arc<dyn OpenBook>),
    Invented(Invented),
    Amateur(Amateur),
    /// The file and the type in it.
    Learned(usize, usize),
    Double(usize),
}

/// The files the models come from, in the program itself (`data/README.md`).
struct Files {
    types: [Types; 2],
    doubles: Doubles,
}

/// People the doubles' network copies.
const DOUBLES: usize = 16;
const INVENTED: usize = 300;
const AMATEURS: usize = 200;

fn files() -> &'static Files {
    static FILES: OnceLock<Files> = OnceLock::new();
    FILES.get_or_init(|| {
        let types = |b: &[u8]| Types::from_bytes(b).expect("the file in the repo is whole");
        let doubles = Doubles::from_bytes(include_bytes!("../data/doubles.bin"));
        Files {
            types: [
                types(include_bytes!("../data/types-small.bin")),
                types(include_bytes!("../data/types-big.bin")),
            ],
            doubles: doubles.expect("the file in the repo is whole").unlike(DOUBLES),
        }
    })
}

/// Every model of the kinds asked for, kind by kind.
pub fn library(kinds: &[Kind], seed: u64) -> Vec<Vec<Model>> {
    let files = files();
    let mut dice = Dice::new(mix(seed, 777_001));
    let invented = (0..INVENTED).map(|_| Model::Invented(Invented::drawn(&mut dice))).collect();
    let amateurs = (0..AMATEURS).map(|_| Model::Amateur(Amateur::drawn(&mut dice))).collect();
    let types = files.types.iter().enumerate();
    let learned = types.flat_map(|(f, t)| (0..t.types.len()).map(move |i| Model::Learned(f, i))).collect();
    let doubles = (0..files.doubles.len()).map(Model::Double).collect();
    let mut all: [Vec<Model>; 4] = [invented, learned, doubles, amateurs];
    let at = |k: &Kind| Kind::ALL.iter().position(|x| x == k).expect("one of the four");
    kinds.iter().map(|k| std::mem::take(&mut all[at(k)])).collect()
}

/// A hand's boards so far, sorted once for everybody.
#[derive(Default)]
pub struct Boards([Option<OnBoard>; 3]);

impl Boards {
    /// Makes sure the board's cards so far are sorted.
    pub fn see(&mut self, board: &[Card]) {
        if board.len() >= 3 {
            self.0[board.len() - 3].get_or_insert_with(|| OnBoard::new(board));
        }
    }

    pub(crate) fn on(&self, street: usize) -> &OnBoard {
        self.0[street - 1].as_ref().expect("the board was seen when the player acted")
    }
}

impl Model {
    /// The chance that this player does `o`, a move before the flop, by starting hand.
    fn before(&self, o: &Seen) -> [f64; STARTS] {
        let starts = Starts::get();
        match self {
            Model::Invented(m) => *m.before(&o.facts, o.did),
            Model::Amateur(m) => std::array::from_fn(|k| {
                let holds = Holds { place: starts.each_looks[k], ..Holds::default() };
                m.chances(&o.facts, &holds, false)[o.did as usize]
            }),
            Model::Learned(file, t) => {
                let t = &files().types[*file].types[*t];
                std::array::from_fn(|k| t.chance(o, k as u8))
            }
            Model::Double(person) => files().doubles.before(*person, o),
            Model::Open(_) => unreachable!("{NEEDS_STATE}"),
        }
    }

    /// Multiplies each hand's weight by the chance that this player does `o` with it. Hands of
    /// weight 0 stay there.
    pub fn weigh(&self, boards: &Boards, o: &Seen, weights: &mut [f64]) {
        if o.street == 0 {
            let before = self.before(o);
            let start = &Starts::get().start;
            return weights.iter_mut().zip(start).for_each(|(w, &s)| *w *= before[s as usize]);
        }
        let b = boards.on(o.street);
        match self {
            Model::Invented(m) => {
                let rows = m.after(&o.facts, o.did, &b.rows);
                weights.iter_mut().zip(&b.row).for_each(|(w, &r)| *w *= rows[r as usize]);
            }
            Model::Amateur(m) => {
                // By what it sees and whether there is a draw.
                let rows: [f64; 8] = std::array::from_fn(|row| {
                    let holds = Holds { place: 0.0, made: (row / 2) as u8, draw: row % 2 == 1 };
                    m.chances(&o.facts, &holds, o.street == 3)[o.did as usize]
                });
                for ((w, &made), &draw) in weights.iter_mut().zip(&b.amateur).zip(&b.draw) {
                    *w *= rows[made as usize * 2 + (draw != NO_DRAW) as usize];
                }
            }
            Model::Learned(file, t) => {
                let t = &files().types[*file].types[*t];
                let chances: [f64; cards::KINDS] = std::array::from_fn(|k| t.chance(o, k as u8));
                weights.iter_mut().zip(&b.kind).for_each(|(w, &c)| *w *= chances[c as usize]);
            }
            Model::Double(person) => files().doubles.weigh(*person, o, b, weights),
            Model::Open(_) => unreachable!("{NEEDS_STATE}"),
        }
    }
}

/// An open book is read from the hand itself ([`Model::weigh_at`]).
const NEEDS_STATE: &str = "an open book needs the whole spot";

impl Model {
    /// [`Model::weigh`] where the hand before the move, `s`, is at hand too.
    pub fn weigh_at(&self, boards: &Boards, o: &Seen, s: &State, weights: &mut [f64]) {
        match self {
            Model::Open(book) => book.weigh(s, o.did, weights),
            _ => self.weigh(boards, o, weights),
        }
    }
}

/// What hand `i` is to an amateur.
fn holds(boards: &Boards, street: usize, i: usize) -> Holds {
    if street == 0 {
        return Holds { place: Starts::get().looks[i], ..Holds::default() };
    }
    let b = boards.on(street);
    Holds { place: 0.0, made: b.amateur[i], draw: b.draw[i] != NO_DRAW }
}

impl Model {
    /// The chance that this player does `o` with hand `i`.
    pub fn chance(&self, boards: &Boards, o: &Seen, i: usize) -> f64 {
        let on = (o.street > 0).then(|| boards.on(o.street));
        match self {
            Model::Invented(m) => {
                let x = on.map_or(Starts::get().place[i], |b| m.worth(b.place[i] as f64, b.draw[i]));
                m.chances(&o.facts, x)[o.did as usize].max(LEAST)
            }
            Model::Amateur(m) => m.chances(&o.facts, &holds(boards, o.street, i), o.street == 3)[o.did as usize],
            Model::Learned(file, t) => {
                let column = on.map_or(Starts::get().start[i], |b| b.kind[i]);
                files().types[*file].types[*t].chance(o, column)
            }
            Model::Double(person) => files().doubles.chance(*person, o, i, on.map(|b| (b.place[i], b.kind[i]))),
            Model::Open(_) => unreachable!("{NEEDS_STATE}"),
        }
    }
}

/// How likely a player of `model` holds each hand after what it was seen doing, not counting hands
/// with a card of `dead`; and the chance of doing all that, over those hands.
pub fn range(model: &Model, boards: &Boards, seen: &[Seen], dead: u64) -> (Vec<f64>, f64) {
    let hands = &Starts::get().hands;
    let mut weights: Vec<f64> = hands.iter().map(|h| if dead & mask(h) == 0 { 1.0 } else { 0.0 }).collect();
    let live = weights.iter().sum::<f64>();
    seen.iter().for_each(|o| model.weigh(boards, o, &mut weights));
    let sum = weights.iter().sum::<f64>();
    (weights, sum / live)
}

/// The second part of [`range`] for a player who was seen before the flop only, over all hands.
pub fn likely_before(model: &Model, seen: &[Seen]) -> f64 {
    let mut chances = [1.0; STARTS];
    for o in seen {
        chances.iter_mut().zip(model.before(o)).for_each(|(c, x)| *c *= x);
    }
    chances.iter().zip(&Starts::get().count).map(|(c, n)| c * n).sum::<f64>() / HANDS as f64
}

/// What a model remembers of its hand during one play-out, street by street.
#[derive(Clone, Copy, Default)]
pub struct Memo([Option<Held>; 4]);

/// What a hand is to a player on one street.
#[derive(Clone, Copy, Debug)]
pub(crate) enum Held {
    Worth(f64),
    Amateur(Holds),
    Column(u8),
    Double(Holding),
    /// An open book looks for itself.
    Open,
}

/// Random hands an invented player compares its own with.
const COMPARED: usize = 20;

impl Model {
    /// What `hand` is to this player on this board (none before the flop). Some guess its place from
    /// a few random hands of `dice`.
    pub(crate) fn hold(&self, hand: [Card; 2], board: &[Card], dice: &mut Dice) -> Held {
        let starts = Starts::get();
        let before = board.is_empty();
        match self {
            Model::Invented(_) if before => Held::Worth(starts.place[starts.at(hand)]),
            Model::Invented(m) => Held::Worth(worth(m, hand, board, dice)),
            Model::Amateur(_) if before => Held::Amateur(Holds { place: starts.looks[starts.at(hand)], ..Holds::default() }),
            Model::Amateur(_) => {
                let draw = board.len() < 5 && strength(hand, board).1 != NO_DRAW;
                Held::Amateur(Holds { place: 0.0, made: seen_by_amateur(hand, board), draw })
            }
            Model::Learned(..) => Held::Column(learned::column(hand, board)),
            Model::Double(_) => Held::Double(doubles::holding(hand, board, dice)),
            Model::Open(_) => Held::Open,
        }
    }

    /// The move of a player of this model whose hand is `held` on this street.
    pub(crate) fn act_holding(&self, s: &State, held: &Held, dice: &mut Dice) -> Action {
        let f = Facts::of(s);
        match (self, held) {
            (Model::Invented(m), Held::Worth(x)) => m.act(s, &f, *x, dice),
            (Model::Amateur(m), Held::Amateur(h)) => m.act(s, &f, h, dice),
            (Model::Learned(file, t), Held::Column(c)) => {
                files().types[*file].types[*t].act(&files().types[0].sizes, s, &f, *c, dice)
            }
            (Model::Double(person), Held::Double(h)) => files().doubles.act(*person, s, &f, h, dice),
            (Model::Open(book), Held::Open) => book.act(s, dice.next()),
            _ => unreachable!("a hand held by another kind of model"),
        }
    }

    /// The move of a player of this model holding `hand`. `dice` is new at every decision.
    pub fn act(&self, s: &State, hand: [Card; 2], memo: &mut Memo, dice: &mut Dice) -> Action {
        if let Model::Double(_) = self {
            // The doubles look at their hand anew each time, as in the audit's program.
            let held = self.hold(hand, s.board(), dice);
            return self.act_holding(s, &held, dice);
        }
        let held = *memo.0[s.street().index()].get_or_insert_with(|| self.hold(hand, s.board(), dice));
        self.act_holding(s, &held, dice)
    }

    /// The audit's program seeded the invented players' dice in another way than the others'.
    pub(crate) fn dice(&self, seed: u64, seat: usize, turn: u64) -> Dice {
        let (seed, turn) = match self {
            Model::Invented(_) => (seed ^ 0x61, turn),
            _ => (seed, turn + 1),
        };
        Dice::new(mix(seed, (seat as u64) << 8 | turn))
    }
}

/// What a hand is worth to an invented player: its place among a few random hands, or its draw.
fn worth(m: &Invented, hand: [Card; 2], board: &[Card], dice: &mut Dice) -> f64 {
    let used = mask(&hand) | mask(board);
    let (mine, draw) = strength(hand, board);
    let beaten = |_| {
        let other = made(dice.hand(used), board);
        if other < mine {
            1.0
        } else if other == mine {
            0.5
        } else {
            0.0
        }
    };
    m.worth((0..COMPARED).map(beaten).sum::<f64>() / COMPARED as f64, draw)
}

/// The running sums of weights, for drawing a hand by them.
#[derive(Clone, Debug)]
pub struct Drawer {
    sums: Vec<f64>,
}

impl Drawer {
    pub fn new(weights: impl Iterator<Item = f64>) -> Drawer {
        let mut sum = 0.0;
        let sums = weights.map(|w| {
            sum += w;
            sum
        });
        Drawer { sums: sums.collect() }
    }

    pub fn total(&self) -> f64 {
        self.sums[HANDS - 1]
    }

    /// The hand at `x` in [0, 1) of the weight.
    pub fn at(&self, x: f64) -> [Card; 2] {
        let x = x * self.total();
        let i = self.sums.partition_point(|s| *s <= x);
        Starts::get().hands[i.min(HANDS - 1)]
    }
}
