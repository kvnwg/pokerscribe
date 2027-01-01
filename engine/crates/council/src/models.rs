//! The kinds of model, what each asks of a hand, and what a player's moves say about the cards.

use std::path::Path;
use std::sync::{Arc, OnceLock};

use nlhe::{Action, Card, State, Street};

use crate::amateur::{Amateur, Holds};
use crate::crowd;
use crate::cards::{self, draw_of, mask, seen_by_amateur, Laid, OnBoard, Starts, HANDS, NO_DRAW, STARTS};
use crate::dice::{mix, Dice};
use crate::doubles::{self, furthest, Doubles, Holding, Style, Styles};
use crate::fitted::{self, places, ByHand, Fit, Range};
use crate::invented::{Invented, LEAST};
use crate::learned::{self, Types};
use crate::people::{self, Moods, Person, Sorted, Source};
use crate::shy::{left, Shy};
use crate::spot::{drawn, Did, Facts, Seen};
use crate::wrong::{self, Wrong};

/// A kind of model. The council holds several models of each, and every kind has its own say.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Kind {
    Invented,
    Learned,
    Doubles,
    Amateurs,
    /// Players with a wrong goal ([`crate::wrong`]). Only for a council that is asked for them and given their files.
    Wrong,
    /// Single people, only where they are asked for ([`crate::people`]).
    People,
}

impl Kind {
    /// The four that a council asks unless its name says otherwise.
    pub const ALL: [Kind; 4] = [Kind::Invented, Kind::Learned, Kind::Doubles, Kind::Amateurs];

    /// Its letter in an agent's name (`kinds=GTDR`) and in the audit's tables.
    pub fn letter(self) -> char {
        match self {
            Kind::Invented => 'G',
            Kind::Learned => 'T',
            Kind::Doubles => 'D',
            Kind::Amateurs => 'R',
            Kind::Wrong => 'W',
            Kind::People => 'P',
        }
    }

    pub fn of_letter(letter: char) -> Option<Kind> {
        Kind::ALL.into_iter().chain([Kind::Wrong, Kind::People]).find(|k| k.letter() == letter)
    }

    /// The kinds that `letters` name: each once, and at least one.
    pub fn of_letters(letters: &str) -> Result<Vec<Kind>, String> {
        let kind = |c| Kind::of_letter(c).ok_or(format!("kinds={letters}: {c:?} is no kind of model"));
        let kinds = letters.chars().map(kind).collect::<Result<Vec<_>, _>>()?;
        if kinds.is_empty() || (1..kinds.len()).any(|i| kinds[..i].contains(&kinds[i])) {
            return Err(format!("kinds={letters}: each kind once, and at least one"));
        }
        Ok(kinds)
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
    Open(Arc<dyn OpenBook>),
    Invented(Invented),
    Amateur(Amateur),
    /// The file and the type in it.
    Learned(usize, usize),
    Double(usize),
    Wrong(Arc<Wrong>),
    Person(Arc<Person>),
    /// One of the others with the corrections of [`crate::fitted`]. No kind of model is made of these either: a council makes them during a session if it is
    /// asked to.
    Fitted(Arc<Model>, Fit),
    /// One of the others who folds to big bets more often than it says ([`crate::shy`]). Only in a council that a trial asks for it.
    Shy(Arc<Model>, Shy),
    /// For measurements only ([`Halves`]).
    Halves(Arc<Halves>),
    /// A player of a crowd that was learned on earlier evenings ([`crate::crowd`]). Only in a council that a trial gives tables of one, which reads the hands with it in its own way.
    Crowd(Arc<crowd::Player>),
}

/// A model that is told a part of the truth about its player: what a council would win if that part of its models were right. **For measurements only,** as [`OpenBook`]
/// (`docs/research/runs/council/rest/README.md`).
#[derive(Clone, Debug)]
pub struct Halves {
    pub ours: Model,
    pub truth: Model,
    pub part: Part,
}

/// Which part comes from the truth.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Part {
    /// What the player holds after what it did in this hand.
    pub holds: bool,
    /// What it does when it has to answer a bet, in the hand played out.
    pub answers: bool,
    /// What it does when it may check.
    pub leads: bool,
}

impl Halves {
    fn act(&self, s: &State, held: &Held, moods: &Moods, dice: &mut Dice) -> Action {
        if if Facts::of(s).free() { self.part.leads } else { self.part.answers } {
            let held = self.truth.hold(s.hole_cards(s.current_player().expect("its turn")), s.board(), dice);
            self.truth.act_feeling(s, &held, moods, dice)
        } else {
            self.ours.act_feeling(s, held, moods, dice)
        }
    }
}

/// The files the models come from, in the program itself (`data/README.md`).
struct Files {
    types: [Types; 2],
    /// The sixteen of the rows, and after them sixteen of each smooth crowd ([`Smooth::from`]).
    doubles: Doubles,
}

/// People the doubles' network copies.
const DOUBLES: usize = 16;
/// Of so many people they are the ones who differ most: as many as the network learned from.
pub const CROWD: usize = 283;
/// The seeds of the smooth crowds. The first one's is the crowd that may go into a bot, the others only say how much hangs on the draw.
pub const CROWDS: [u64; 4] = [1_321_581, 1_321_582, 1_321_583, 1_321_584];

/// Doubles of people whom nobody ever was, drawn from a smooth distribution of styles, in place of the rows of real ones ([`crate::agent::Trial::smooth`],
/// `docs/research/runs/council/smooth_d/README.md`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Smooth {
    /// Two full bells, or one bell in fewer figures.
    pub large: bool,
    /// Which of [`CROWDS`].
    pub crowd: usize,
}

impl Smooth {
    const ALL: usize = 2 * CROWDS.len();

    /// `large` or `small`, and `:1` to `:3` after it for one of the other crowds.
    pub fn of_word(word: &str) -> Option<Smooth> {
        let (shape, crowd) = word.split_once(':').unwrap_or((word, "0"));
        let crowd = crowd.parse().ok().filter(|x| *x < CROWDS.len())?;
        ["small", "large"].iter().position(|x| *x == shape).map(|k| Smooth { large: k == 1, crowd })
    }

    fn number(k: usize) -> Smooth {
        Smooth { large: k < CROWDS.len(), crowd: k % CROWDS.len() }
    }

    /// Where its sixteen begin among the doubles.
    fn from(self) -> usize {
        DOUBLES * (1 + self.crowd + if self.large { 0 } else { CROWDS.len() })
    }

    /// The distribution.
    pub fn styles(self) -> Styles {
        Styles::read(include_str!("../data/styles.txt"), if self.large { "large" } else { "small" }).expect("the file in the repo is whole")
    }

    /// Everybody of the crowd.
    pub fn people(self) -> Vec<Style> {
        self.styles().crowd(CROWD, CROWDS[self.crowd])
    }
}
const INVENTED: usize = 300;
const AMATEURS: usize = 200;

fn files() -> &'static Files {
    static FILES: OnceLock<Files> = OnceLock::new();
    FILES.get_or_init(|| {
        let types = |b: &[u8]| Types::from_bytes(b).expect("the file in the repo is whole");
        let doubles = Doubles::from_bytes(include_bytes!("../data/doubles.bin")).expect("the file in the repo is whole").unlike(DOUBLES);
        let smooth = (0..Smooth::ALL).flat_map(|k| furthest(&Smooth::number(k).people(), DOUBLES));
        Files {
            types: [
                types(include_bytes!("../data/types-small.bin")),
                types(include_bytes!("../data/types-big.bin")),
            ],
            doubles: doubles.and(smooth),
        }
    })
}

/// Types that a program lends besides the two files. **For measurements only:** no agent's name leads to one ([`lend`]).
static LENT: [OnceLock<Types>; 8] = [const { OnceLock::new() }; 8];

/// Lends the learned types of `types` for as long as the program runs. The number is that of [`Model::Learned`] and [`crate::agent::Council::with_types`].
pub fn lend(types: Types) -> usize {
    let free = LENT.iter().position(|x| x.get().is_none()).expect("a program lends eight sets of types at most");
    LENT[free].set(types).expect("one at a time");
    files().types.len() + free
}

/// The learned types behind a number.
pub(crate) fn types(file: usize) -> &'static Types {
    let ours = &files().types;
    ours.get(file).unwrap_or_else(|| LENT[file - ours.len()].get().expect("types that were lent"))
}

/// How high the learned types raise: ours all alike, those that were lent in their own way.
fn sizes(file: usize) -> &'static crate::doubles::Sizes {
    &types(if file < files().types.len() { 0 } else { file }).sizes
}

impl Model {
    /// The same player, who sees draws as people do, if it is one of those that were written by hand ([`crate::agent::Trial::real_draws`]). The learned ones, the
    /// doubles and single people were learned with their own labels and stay as they are.
    pub fn with_real_draws(self) -> Model {
        match self {
            Model::Invented(mut m) => {
                m.real_draws = true;
                Model::Invented(m)
            }
            Model::Amateur(mut m) => {
                m.real_draws = true;
                Model::Amateur(m)
            }
            other => other,
        }
    }

    /// In place of a double of the rows, the one with the same number in a smooth crowd. Everybody else stays.
    pub fn with_smooth(self, smooth: Smooth) -> Model {
        match self {
            Model::Double(person) if person < DOUBLES => Model::Double(smooth.from() + person),
            other => other,
        }
    }
}

/// Every model of the kinds asked for, kind by kind. `wrong`: the folder of kind W, which has to be a good one if it is asked for
/// ([`wrong::open`]).
pub fn library(kinds: &[Kind], seed: u64, wrong: Option<&Path>) -> Vec<Vec<Model>> {
    library_with(kinds, seed, None, wrong)
}

/// [`library`], where the single people come from `people`.
pub fn library_with(kinds: &[Kind], seed: u64, people: Option<&Source>, wrong: Option<&Path>) -> Vec<Vec<Model>> {
    let files = files();
    let mut dice = Dice::new(mix(seed, 777_001));
    let invented = (0..INVENTED).map(|_| Model::Invented(Invented::drawn(&mut dice))).collect();
    let amateurs = (0..AMATEURS).map(|_| Model::Amateur(Amateur::drawn(&mut dice))).collect();
    let types = files.types.iter().enumerate();
    let learned = types.flat_map(|(f, t)| (0..t.types.len()).map(move |i| Model::Learned(f, i))).collect();
    let doubles = (0..DOUBLES).map(Model::Double).collect();
    let mut all: [Vec<Model>; 4] = [invented, learned, doubles, amateurs];
    let at = |k: &Kind| Kind::ALL.iter().position(|x| x == k).expect("one of the four");
    let of = |k: &Kind| match k {
        Kind::People => Person::drawn(people.expect("somebody lends the people"), seed).into_iter().map(|x| Model::Person(x.into())).collect(),
        Kind::Wrong => {
            let dir = wrong.expect("the folder of the players with a wrong goal");
            wrong::open(dir).unwrap_or_else(|e| panic!("{e}")).into_iter().map(Model::Wrong).collect()
        }
        k => std::mem::take(&mut all[at(k)]),
    };
    kinds.iter().map(of).collect()
}

/// A hand's boards so far, sorted once for everybody.
#[derive(Clone, Default)]
pub struct Boards([Option<Arc<OnBoard>>; 3], [OnceLock<Sorted>; 3], [Card; 5]);

impl Boards {
    /// Makes sure the board's cards so far are sorted.
    pub fn see(&mut self, board: &[Card]) {
        if board.len() >= 3 {
            self.0[board.len() - 3].get_or_insert_with(|| OnBoard::shared(board));
            self.2[..board.len()].copy_from_slice(board);
        }
    }

    pub(crate) fn on(&self, street: usize) -> &OnBoard {
        self.0[street - 1].as_ref().expect("the board was seen when the player acted")
    }

    /// The board's cards on a street that was seen.
    fn cards(&self, street: usize) -> &[Card] {
        &self.2[..street + 2]
    }

    /// The same as single people sort the hands, worked out when it is first asked for.
    pub(crate) fn sorted(&self, street: usize) -> &Sorted {
        self.1[street - 1].get_or_init(|| Sorted::new(self.cards(street)))
    }
}

impl Model {
    /// The chance that this player does `o`, a move before the flop, by starting hand.
    pub(crate) fn before(&self, o: &Seen) -> [f64; STARTS] {
        let starts = Starts::get();
        match self {
            Model::Invented(m) => *m.before(&o.facts, o.did),
            Model::Amateur(m) => std::array::from_fn(|k| {
                let holds = Holds { place: starts.each_looks[k], ..Holds::default() };
                m.chances(&o.facts, &holds, false)[o.did as usize]
            }),
            Model::Learned(file, t) => {
                let t = &types(*file).types[*t];
                std::array::from_fn(|k| t.chance(o, k as u8))
            }
            Model::Double(person) => files().doubles.before(*person, o),
            Model::Wrong(w) => w.before(&o.at, o.did),
            Model::Person(m) => m.before(o),
            Model::Open(_) => unreachable!("{NEEDS_STATE}"),
            Model::Crowd(_) => unreachable!("{BY_ITSELF}"),
            Model::Shy(m, _) => m.before(o),
            Model::Halves(_) => unreachable!("{NEEDS_STATE}"),
            Model::Fitted(..) => {
                let mut range = Range(vec![1.0; STARTS]);
                self.weigh_fitted(&Boards::default(), o, &mut range);
                range.0.try_into().expect("a number for each start")
            }
        }
    }

    /// Multiplies each hand's weight by the chance that a fitted model does `o`.
    fn weigh_fitted(&self, boards: &Boards, o: &Seen, range: &mut Range) {
        let Model::Fitted(model, fit) = self else { unreachable!("a fitted model") };
        let by_hand = ByHand::of(model, boards, o, range);
        fitted::weigh(&by_hand, fit, o, &places(boards, o.street), range);
    }

    /// The chances of folding and of raising at the spot of `o`, by starting hand before the flop and by hand after it, wherever `range` isn't 0.
    pub(crate) fn fold_and_raise(&self, boards: &Boards, o: &Seen, range: &[f64]) -> [Vec<f64>; 2] {
        if o.street > 0 {
            let b = boards.on(o.street);
            if let Some(both) = self.alike_both(b, o) {
                return both.map(|all| b.alike.iter().zip(range).map(|(&k, &w)| if w > 0.0 { all[k as usize] } else { 0.0 }).collect());
            }
        }
        if let Model::Double(person) = self {
            return files().doubles.both_before(*person, o);
        }
        let asked = |did: Did, may: bool| {
            let o = Seen { did, ..o.clone() };
            match (may, o.street) {
                (false, _) => vec![0.0; range.len()],
                (_, 0) => self.before(&o).to_vec(),
                _ => {
                    let mut one: Vec<f64> = range.iter().map(|&w| if w > 0.0 { 1.0 } else { 0.0 }).collect();
                    self.weigh(boards, &o, &mut one);
                    one
                }
            }
        };
        [asked(Did::Fold, !o.facts.free()), asked(Did::Raise, o.facts.can_raise)]
    }

    /// The chances of folding and of raising at the spot of `o`, after the flop, by [`OnBoard::alike`]; `None` if this model looks at more than that has.
    fn alike_both(&self, b: &OnBoard, o: &Seen) -> Option<[Vec<f64>; 2]> {
        let asked = |did: Did, may: bool| {
            let stands = || b.stands.iter().map(|&i| i as usize);
            if !may {
                return Some(vec![0.0; b.alikes]);
            }
            Some(match self {
                Model::Invented(m) if !m.real_draws => {
                    let rows = m.after(&o.facts, did, &b.rows);
                    stands().map(|i| rows[b.row[i] as usize]).collect()
                }
                Model::Amateur(m) if !m.real_draws => {
                    let rows = m.after(&o.facts, did, o.street == 3);
                    stands().map(|i| rows[b.amateur[i] as usize * 2 + (b.draw[i] != NO_DRAW) as usize]).collect()
                }
                Model::Learned(file, t) => {
                    let t = &types(*file).types[*t];
                    let by_kind: [f64; cards::KINDS] = std::array::from_fn(|k| t.does(o, did, k as u8));
                    stands().map(|i| by_kind[b.kind[i] as usize]).collect()
                }
                _ => return None,
            })
        };
        if let Model::Double(person) = self {
            return Some(files().doubles.alike_both(*person, o, b));
        }
        Some([asked(Did::Fold, !o.facts.free())?, asked(Did::Raise, o.facts.can_raise)?])
    }

    /// The chance of `o`, a move after the flop, by [`OnBoard::alike`], for the models that take the most time; `None`: [`Model::weigh`] has another way.
    fn alike(&self, b: &OnBoard, o: &Seen) -> Option<Vec<f64>> {
        match self {
            Model::Double(person) => Some(files().doubles.alike(*person, o, b)),
            Model::Fitted(model, fit) => Some(fitted::alike(&model.alike_both(b, o)?, fit, o, b.stands.iter().map(|&i| fitted::place(b.place[i as usize])))),
            _ => None,
        }
    }

    /// The chance of `o` by starting hand before the flop and by [`OnBoard::alike`] after it, for the models that take the most time.
    pub(crate) fn told(&self, boards: &Boards, o: &Seen) -> Option<Vec<f64>> {
        match (self, o.street) {
            (Model::Double(_) | Model::Fitted(..), 0) => Some(self.before(o).to_vec()),
            (_, 0) => None,
            _ => self.alike(boards.on(o.street), o),
        }
    }

    /// Multiplies each hand's weight by the chance that [`Model::told`] has for it.
    pub(crate) fn weigh_told(boards: &Boards, o: &Seen, told: &[f64], weights: &mut Arc<Vec<f64>>) {
        fn times<K: Copy + Into<usize>>(weights: &mut Arc<Vec<f64>>, numbers: &[K], told: &[f64]) {
            let each = |(w, k): (&f64, &K)| w * told[(*k).into()];
            match Arc::get_mut(weights) {
                Some(weights) => weights.iter_mut().zip(numbers).for_each(|(w, k)| *w = each((w, k))),
                None => *weights = Arc::new(weights.iter().zip(numbers).map(each).collect()),
            }
        }
        match o.street {
            0 => times(weights, &Starts::get().start, told),
            _ => times(weights, &boards.on(o.street).alike, told),
        }
    }

    /// Multiplies each hand's weight by the chance that this player does `o` with it. Hands of
    /// weight 0 stay there.
    pub fn weigh(&self, boards: &Boards, o: &Seen, weights: &mut [f64]) {
        if let Model::Shy(m, shy) = self {
            return m.weigh_shy(shy, boards, o, weights);
        }
        if o.street == 0 {
            let before = self.before(o);
            let start = &Starts::get().start;
            return weights.iter_mut().zip(start).for_each(|(w, &s)| *w *= before[s as usize]);
        }
        let b = boards.on(o.street);
        if let Some(chances) = self.alike(b, o) {
            return b.spread(&chances, weights);
        }
        match self {
            Model::Invented(m) => {
                let (_, row, rows) = b.draws(m.real_draws);
                let rows = m.after(&o.facts, o.did, rows);
                weights.iter_mut().zip(row).for_each(|(w, &r)| *w *= rows[r as usize]);
            }
            Model::Amateur(m) => {
                // By what it sees and whether there is a draw.
                let rows = m.after(&o.facts, o.did, o.street == 3);
                for ((w, &made), &draw) in weights.iter_mut().zip(&b.amateur).zip(b.draws(m.real_draws).0) {
                    *w *= rows[made as usize * 2 + (draw != NO_DRAW) as usize];
                }
            }
            Model::Learned(file, t) => {
                let t = &types(*file).types[*t];
                let chances: [f64; cards::KINDS] = std::array::from_fn(|k| t.chance(o, k as u8));
                weights.iter_mut().zip(&b.kind).for_each(|(w, &c)| *w *= chances[c as usize]);
            }
            Model::Double(_) => unreachable!("it was asked above"),
            Model::Wrong(w) => w.weigh(&o.at, b, o.did, weights),
            Model::Person(m) => m.weigh(o, boards.sorted(o.street), weights),
            Model::Open(_) | Model::Halves(_) => unreachable!("{NEEDS_STATE}"),
            Model::Crowd(_) => unreachable!("{BY_ITSELF}"),
            Model::Shy(..) => unreachable!("it was asked above"),
            Model::Fitted(..) => {
                let mut range = Range(weights.to_vec());
                self.weigh_fitted(boards, o, &mut range);
                weights.copy_from_slice(&range.0);
            }
        }
    }
}

impl Model {
    /// [`Model::weigh`] by this model with a correction.
    fn weigh_shy(&self, shy: &Shy, boards: &Boards, o: &Seen, weights: &mut [f64]) {
        let Some(c) = shy.at(&o.facts) else { return self.weigh(boards, o, weights) };
        let place = &boards.on(o.street).place;
        if o.did != Did::Fold {
            self.weigh(boards, o, weights);
            return weights.iter_mut().zip(place).for_each(|(w, &x)| *w *= left(c, x as f64));
        }
        let mut folds: Vec<f64> = weights.iter().map(|&w| if w > 0.0 { 1.0 } else { 0.0 }).collect();
        self.weigh(boards, o, &mut folds);
        weights.iter_mut().zip(&folds).zip(place).for_each(|((w, &fold), &x)| *w *= 1.0 - (1.0 - fold) * left(c, x as f64));
    }
}

/// Our four kinds as they are, asked for the blank average of [`crate::crowd`].
impl Model {
    /// The chances of folding and of raising at the spot of `o`, by starting hand before the flop and by [`OnBoard::alike`] after it.
    pub(crate) fn fold_and_raise_alike(&self, boards: &Boards, o: &Seen) -> [Vec<f64>; 2] {
        match o.street {
            0 => self.fold_and_raise(boards, o, &[1.0; STARTS]),
            street => self.alike_both(boards.on(street), o).expect(PLAIN),
        }
    }

    /// The same at `s` of each of these models, all with the same hand: its `place` to an invented player (0 the best before the flop, 1 after it) and its `draw`, what it is to an
    /// `amateur`, its `column` in the learned tables, and what the doubles see of it.
    #[allow(clippy::too_many_arguments)]
    pub(crate) fn folds_and_raises(models: &[Model], s: &State, f: &Facts, place: f64, draw: u8, amateur: &Holds, column: u8, double: &Holding) -> Vec<[f64; 2]> {
        let (situation, river, doubles) = (doubles::situation(s), s.street() == Street::River, &files().doubles);
        // Each with the least chance that it has where all hands are asked at once.
        let both = |all: [f64; 4], least: f64| {
            let of = |did: Did, may: bool| if may { all[did as usize].max(least) } else { 0.0 };
            [of(Did::Fold, !f.free()), of(Did::Raise, f.can_raise)]
        };
        let of = |model: &Model| match model {
            Model::Invented(m) => both(m.chances(f, if f.preflop { place } else { m.worth(place, draw) }), LEAST),
            Model::Amateur(m) => both(m.chances(f, amateur, river), 0.0),
            Model::Learned(file, t) => both(types(*file).types[*t].chances(s, column), LEAST),
            Model::Double(person) => {
                let [fold, _, raise] = doubles.chances(&doubles.spot_part(&situation, *person), double, !f.free(), f.can_raise);
                [fold, raise].map(|x| (x as f64).max(LEAST))
            }
            _ => unreachable!("{PLAIN}"),
        };
        models.iter().map(of).collect()
    }

    /// Its bet or raise at `s`, whatever made it raise.
    pub(crate) fn raises_to(&self, s: &State, f: &Facts, amateur: &Holds, dice: &mut Dice) -> Action {
        match self {
            Model::Invented(m) => m.raise(s, f, dice.unit()),
            Model::Amateur(m) => m.raise(s, f, amateur, dice),
            Model::Learned(file, _) => sizes(*file).raise(s, f, dice),
            _ => files().doubles.sizes.raise(s, f, dice),
        }
    }
}

const PLAIN: &str = "a plain model of our four kinds";
/// A player of a crowd is no model that is asked like the others: [`crate::fixed::Followed`] has its own reading, and [`crate::deals::Dealt`] plays it out.
const BY_ITSELF: &str = "a crowd reads and plays by itself";

/// An open book is read from the hand itself ([`Model::weigh_at`]).
const NEEDS_STATE: &str = "an open book needs the whole spot";

impl Model {
    /// [`Model::weigh`] where the hand before the move, `s`, is at hand too.
    pub fn weigh_at(&self, boards: &Boards, o: &Seen, s: &State, weights: &mut [f64]) {
        match self {
            Model::Open(book) => book.weigh(s, o.did, weights),
            Model::Halves(x) => if x.part.holds { &x.truth } else { &x.ours }.weigh_at(boards, o, s, weights),
            _ => self.weigh(boards, o, weights),
        }
    }
}

/// What hand `i` is to an amateur.
fn holds(m: &Amateur, boards: &Boards, street: usize, i: usize) -> Holds {
    if street == 0 {
        return Holds { place: Starts::get().looks[i], ..Holds::default() };
    }
    let b = boards.on(street);
    Holds { place: 0.0, made: b.amateur[i], draw: b.draws(m.real_draws).0[i] != NO_DRAW }
}

impl Model {
    /// The chance that this player does `o` with hand `i`.
    pub fn chance(&self, boards: &Boards, o: &Seen, i: usize) -> f64 {
        let on = (o.street > 0).then(|| boards.on(o.street));
        match self {
            Model::Invented(m) => {
                let x = on.map_or(Starts::get().place[i], |b| m.worth(b.place[i] as f64, b.draws(m.real_draws).0[i]));
                m.chances(&o.facts, x)[o.did as usize].max(LEAST)
            }
            Model::Amateur(m) => m.chances(&o.facts, &holds(m, boards, o.street, i), o.street == 3)[o.did as usize],
            Model::Learned(file, t) => {
                let column = on.map_or(Starts::get().start[i], |b| b.kind[i]);
                types(*file).types[*t].chance(o, column)
            }
            Model::Double(person) => files().doubles.chance(*person, o, i, on.map(|b| (b.place[i], b.kind[i]))),
            Model::Person(m) => m.chance(o, people::sort(Starts::get().hands[i], if o.street == 0 { &[] } else { boards.cards(o.street) })),
            Model::Open(_) | Model::Halves(_) => unreachable!("{NEEDS_STATE}"),
            Model::Crowd(_) => unreachable!("{BY_ITSELF}"),
            Model::Shy(m, shy) => {
                let chance = m.chance(boards, o, i);
                let left = shy.at(&o.facts).map_or(1.0, |c| left(c, boards.on(o.street).place[i] as f64));
                if o.did == Did::Fold { 1.0 - (1.0 - chance) * left } else { chance * left }
            }
            Model::Wrong(_) | Model::Fitted(..) => {
                let mut one: Vec<f64> = (0..HANDS).map(|k| if k == i { 1.0 } else { 0.0 }).collect();
                self.weigh(boards, o, &mut one);
                one[i]
            }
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

/// What a hand is to a player on one street, and for a corrected model how good it is, from -1 to 1.
#[derive(Clone, Copy, Debug)]
pub(crate) struct Held(What, f64);

#[derive(Clone, Copy, Debug)]
enum What {
    Worth(f64),
    Amateur(Holds),
    Column(u8),
    Double(Holding),
    Sort(u8),
    /// An open book or a player with a wrong goal looks for itself.
    Open([Card; 2]),
}

/// Random hands an invented player compares its own with.
const COMPARED: usize = 20;

impl Model {
    /// What `hand` is to this player on this board (none before the flop). Some guess its place from
    /// a few random hands of `dice`.
    pub(crate) fn hold(&self, hand: [Card; 2], board: &[Card], dice: &mut Dice) -> Held {
        if let Model::Halves(x) = self {
            return x.ours.hold(hand, board, dice);
        }
        let (Model::Fitted(model, _) | Model::Shy(model, _)) = self else { return Held(self.what(hand, board, dice), f64::NAN) };
        let what = model.what(hand, board, dice);
        let starts = Starts::get();
        let place = if board.is_empty() { 1.0 - starts.place[starts.at(hand)] } else { beaten(hand, board, dice) };
        Held(what, 2.0 * place - 1.0)
    }

    fn what(&self, hand: [Card; 2], board: &[Card], dice: &mut Dice) -> What {
        let starts = Starts::get();
        let before = board.is_empty();
        match self {
            Model::Invented(_) if before => What::Worth(starts.place[starts.at(hand)]),
            Model::Invented(m) => What::Worth(worth(m, hand, board, dice)),
            Model::Amateur(_) if before => What::Amateur(Holds { place: starts.looks[starts.at(hand)], ..Holds::default() }),
            Model::Amateur(m) => {
                let draw = board.len() < 5 && draw_of(m.real_draws, hand, board) != NO_DRAW;
                What::Amateur(Holds { place: 0.0, made: seen_by_amateur(hand, board), draw })
            }
            Model::Learned(..) => What::Column(learned::column(hand, board)),
            Model::Double(_) => What::Double(doubles::holding(hand, board, dice)),
            Model::Person(_) => What::Sort(people::sort(hand, board)),
            Model::Open(_) | Model::Wrong(_) => What::Open(hand),
            Model::Fitted(..) | Model::Shy(..) | Model::Halves(_) => unreachable!("a corrected model of a corrected model"),
            Model::Crowd(_) => unreachable!("{BY_ITSELF}"),
        }
    }

    /// The move of a player of this model whose hand is `held` on this street.
    pub(crate) fn act_holding(&self, s: &State, held: &Held, dice: &mut Dice) -> Action {
        self.act_feeling(s, held, &Moods::default(), dice)
    }

    /// The same of somebody with these moods. Only single people have any.
    pub(crate) fn act_feeling(&self, s: &State, held: &Held, moods: &Moods, dice: &mut Dice) -> Action {
        let f = Facts::of(s);
        match (self, &held.0) {
            (Model::Invented(m), What::Worth(x)) => m.act(s, &f, *x, dice),
            (Model::Amateur(m), What::Amateur(h)) => m.act(s, &f, h, dice),
            (Model::Learned(file, t), What::Column(c)) => {
                types(*file).types[*t].act(sizes(*file), s, &f, *c, dice)
            }
            (Model::Double(person), What::Double(h)) => files().doubles.act(*person, s, &f, h, dice),
            (Model::Person(m), What::Sort(x)) => m.act(s, &f, *x, moods, dice),
            (Model::Wrong(w), What::Open(hand)) => w.act(s, *hand, dice),
            (Model::Open(book), What::Open(_)) => book.act(s, dice.next()),
            (Model::Halves(x), _) => x.act(s, held, moods, dice),
            (Model::Fitted(model, fit), what) => model.act_corrected(s, &f, what, held.1, fit, moods, dice),
            (Model::Shy(model, shy), _) => {
                let action = model.act_feeling(s, held, moods, dice);
                let goes = |c: f64| dice.unit() >= left(c, (held.1 + 1.0) / 2.0);
                if action != Action::Fold && shy.at(&f).is_some_and(goes) { Action::Fold } else { action }
            }
            _ => unreachable!("a hand held by another kind of model"),
        }
    }

    /// The same with corrections, for a hand of this place.
    #[allow(clippy::too_many_arguments)]
    fn act_corrected(&self, s: &State, f: &Facts, held: &What, place: f64, fit: &Fit, moods: &Moods, dice: &mut Dice) -> Action {
        if let (Model::Wrong(w), What::Open(hand)) = (self, held) {
            let fitted = |by: &[f64; 4]| Some(fit.chances(s.street().index(), f, by[Did::Fold as usize], by[Did::Raise as usize], place));
            return w.act_as(s, *hand, dice, fitted);
        }
        let all = match (self, held) {
            (Model::Invented(m), What::Worth(x)) => m.chances(f, *x),
            (Model::Amateur(m), What::Amateur(h)) => m.chances(f, h, s.street() == Street::River),
            (Model::Learned(file, t), What::Column(c)) => types(*file).types[*t].chances(s, *c),
            (Model::Double(person), What::Double(h)) => files().doubles.chances_at(*person, s, h),
            (Model::Person(m), What::Sort(x)) => m.chances(s, f, *x, moods),
            _ => unreachable!("a hand held by another kind of model"),
        };
        let chances = fit.chances(s.street().index(), f, all[Did::Fold as usize], all[Did::Raise as usize], place);
        match drawn(&chances, dice.unit(), if f.free() { Did::Check } else { Did::Call } as usize) {
            0 => Action::Fold,
            1 => Action::Check,
            2 => Action::Call,
            _ => match (self, held) {
                (Model::Invented(m), _) => m.raise(s, f, dice.unit()),
                (Model::Amateur(m), What::Amateur(h)) => m.raise(s, f, h, dice),
                (Model::Learned(file, _), _) => sizes(*file).raise(s, f, dice),
                (Model::Person(m), What::Sort(x)) => m.raise(s, *x, moods, dice),
                _ => files().doubles.sizes.raise(s, f, dice),
            },
        }
    }

    /// Without the correction for big bets, if it has one.
    fn as_it_was(&self) -> &Model {
        match self {
            Model::Shy(model, _) => model,
            Model::Halves(x) => x.ours.as_it_was(),
            _ => self,
        }
    }

    /// The move of a player of this model holding `hand`. `dice` is new at every decision.
    pub fn act(&self, s: &State, hand: [Card; 2], memo: &mut Memo, dice: &mut Dice) -> Action {
        if let Model::Double(_) = self.as_it_was() {
            // The doubles look at their hand anew each time, as in the audit's program.
            let held = self.hold(hand, s.board(), dice);
            return self.act_holding(s, &held, dice);
        }
        let held = *memo.0[s.street().index()].get_or_insert_with(|| self.hold(hand, s.board(), dice));
        self.act_holding(s, &held, dice)
    }

    /// [`Model::act`] for a hand that is played along many lines at once, as in training: everybody looks at the
    /// hand once a street, the doubles too.
    pub fn act_once_seen(&self, s: &State, hand: [Card; 2], memo: &mut Memo, dice: &mut Dice) -> Action {
        let held = *memo.0[s.street().index()].get_or_insert_with(|| self.hold(hand, s.board(), dice));
        self.act_holding(s, &held, dice)
    }

    /// The audit's program seeded the invented players' dice in another way than the others'.
    pub(crate) fn dice(&self, seed: u64, seat: usize, turn: u64) -> Dice {
        let (seed, turn) = match self.as_it_was() {
            Model::Invented(_) => (seed ^ 0x61, turn),
            _ => (seed, turn + 1),
        };
        Dice::new(mix(seed, (seat as u64) << 8 | turn))
    }
}

/// What a hand is worth to an invented player: its place among a few random hands, or its draw.
fn worth(m: &Invented, hand: [Card; 2], board: &[Card], dice: &mut Dice) -> f64 {
    let draw = draw_of(m.real_draws, hand, board);
    m.worth(beaten(hand, board, dice), draw)
}

/// The share of a few random hands that `hand` beats.
fn beaten(hand: [Card; 2], board: &[Card], dice: &mut Dice) -> f64 {
    Laid::out(board).beaten::<COMPARED>(hand, mask(&hand) | mask(board), dice) / COMPARED as f64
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

#[cfg(test)]
mod tests {
    use super::*;
    use nlhe::{Config, Deal};
    use std::sync::Arc;

    /// A single person who is fitted, and has moods, plays as often as it is foretold to: with no correction as the person, with one as the corrected.
    #[test]
    fn a_fitted_person_does_what_it_is_said_to_do() {
        let person = Person::drawn(&people::own().expect("ours"), 7).swap_remove(3);
        let plain = Arc::new(Model::Person(Arc::new(person)));
        let mut more = Fit::default();
        more.by.iter_mut().for_each(|x| *x = 1.0);
        let fitted = [Fit::default(), more].map(|fit| Model::Fitted(Arc::clone(&plain), fit));
        let mut moods = Moods::default();
        moods.iter_mut().for_each(|x| *x = 0.8);
        let table = Config::new(&[10_000; 6], 50, 100, 0, 5).expect("a table");
        let mut s = State::new(&table, Deal::from_seed(3, 6, 5)).expect("cards");
        let mut told = vec![];
        // Everybody checks and calls, somebody bets now and then: spots with and without a bet, on all streets.
        for number in 0..18 {
            let legal = s.legal_actions();
            let next = if number % 7 == 6 { Action::RaiseTo(legal.raise.expect("room for a raise").min_to) } else if legal.check { Action::Check } else { Action::Call };
            if number % 3 != 0 {
                s.apply(next).expect("a legal move");
                continue;
            }
            let hand = s.hole_cards(s.current_player().expect("somebody is to act"));
            let (at, mut boards) = (Starts::get().at(hand), Boards::default());
            boards.see(s.board());
            let r = s.legal_actions().raise.expect("room for a raise").min_to;
            let of = |model: &Model, moods: &Moods| [Action::Fold, Action::Check, Action::Call, Action::RaiseTo(r)].map(|a| {
                let o = Seen::new(&s, a).feeling(moods);
                if (o.did == Did::Fold || o.did == Did::Call) && o.facts.free() || o.did == Did::Check && !o.facts.free() { 0.0 } else { model.chance(&boards, &o, at) }
            });
            for model in [&*plain, &fitted[0], &fitted[1]] {
                let (said, times) = (of(model, &moods), 6000);
                let mut count = [0.0; 4];
                for k in 0..times {
                    let mut dice = Dice::new(k);
                    let held = model.hold(hand, s.board(), &mut dice);
                    count[Seen::new(&s, model.act_feeling(&s, &held, &moods, &mut dice)).did as usize] += 1.0 / times as f64;
                }
                let of_did = [Did::Fold, Did::Check, Did::Call, Did::Raise].map(|d| count[d as usize]);
                assert!(said.iter().zip(&of_did).all(|(a, b)| (a - b).abs() < 0.04), "spot {number}: {said:?} and {of_did:?}");
                told.push((said, of(model, &Moods::default())));
            }
            s.apply(next).expect("a legal move");
        }
        assert!(!s.board().is_empty(), "spots after the flop too");
        let apart = |a: &[f64; 4], b: &[f64; 4]| a.iter().zip(b).map(|(x, y)| (x - y).abs()).sum::<f64>();
        for three in told.chunks(3) {
            // A person's chances are never read as less than 0.004, so its own three can add up to a little more than 1.
            assert!(apart(&three[0].0, &three[1].0) < 0.01, "no correction, the same person: {:?} and {:?}", three[0].0, three[1].0);
        }
        assert!(told.chunks(3).any(|x| apart(&x[1].0, &x[2].0) > 0.1), "a correction does something");
        assert!(told.chunks(3).any(|x| apart(&x[1].0, &x[1].1) > 0.02), "moods do something to a fitted one");
    }

    /// A model says about all hands at once what it says about each by itself, corrected or not, and also if what it said is kept for later ([`Model::told`]).
    #[test]
    fn all_hands_at_once_are_told_what_each_is_told_by_itself() {
        let all = library(&[Kind::Invented, Kind::Learned, Kind::Doubles, Kind::Amateurs], 5, None);
        let table = Config::new(&[10_000; 6], 50, 100, 0, 5).expect("a table");
        let mut dice = Dice::new(1_320_326);
        let mut seen = [0; 4];
        for deal in 0..60 {
            let mut s = State::new(&table, Deal::from_seed(deal, 6, 5)).expect("cards");
            while !s.is_terminal() {
                let legal = s.legal_actions();
                let raise = legal.raise.filter(|_| dice.below(4) == 0).map(|r| Action::RaiseTo(r.min_to));
                let next = raise.unwrap_or(if legal.check { Action::Check } else if dice.below(5) == 0 { Action::Fold } else { Action::Call });
                let street = s.street().index();
                if dice.below([12, 3, 2, 1][street]) == 0 {
                    let (o, mut boards) = (Seen::new(&s, next), Boards::default());
                    boards.see(s.board());
                    let kind = &all[dice.below(4)];
                    let plain = kind[dice.below(kind.len())].clone();
                    let mut fit = Fit { floor: 0.02, ..Fit::default() };
                    fit.by.iter_mut().for_each(|x| *x = dice.between(-1.5, 1.5));
                    let fitted = Model::Fitted(Arc::new(plain.clone()), fit);
                    let dead = mask(s.board());
                    let start: Vec<f64> = Starts::get().hands.iter().map(|h| if dead & mask(h) == 0 { dice.unit() } else { 0.0 }).collect();
                    // Of the plain model hand by hand, then the corrections the same way. A single person is asked even about what isn't allowed, and gives it the least chance.
                    let always = matches!(plain, Model::Double(_));
                    let by_itself = |did: Did, may: bool| -> Vec<f64> { (0..HANDS).map(|i| if may || always { plain.chance(&boards, &Seen { did, ..o.clone() }, i) } else { 0.0 }).collect() };
                    let by_hand = ByHand { fold: by_itself(Did::Fold, !o.facts.free()), raise: by_itself(Did::Raise, o.facts.can_raise) };
                    let place = |i: usize| if street == 0 { 1.0 - 2.0 * Starts::get().place[i] } else { 2.0 * boards.on(street).place[i] as f64 - 1.0 };
                    let places: Vec<f64> = (0..HANDS).map(place).collect();
                    let mut corrected = Range(start.clone());
                    fitted::weigh(&by_hand, &fit, &o, &places, &mut corrected);
                    let alone = |i: usize| if start[i] > 0.0 { start[i] * plain.chance(&boards, &o, i) } else { 0.0 };
                    for (model, truth) in [(&fitted, corrected.0), (&plain, (0..HANDS).map(alone).collect())] {
                        let near = |a: &[f64]| a.iter().zip(&truth).all(|(a, b)| (a - b).abs() <= 1e-12);
                        let mut weights = start.clone();
                        model.weigh(&boards, &o, &mut weights);
                        // An invented player's own way after the flop is by hundredths of a place.
                        let rough = street > 0 && matches!(plain, Model::Invented(_));
                        assert!(rough || near(&weights), "{model:?} {:?} {:?}", o.facts, o.did);
                        if let Some(told) = model.told(&boards, &o) {
                            let mut kept = Arc::new(start.clone());
                            let before = Arc::clone(&kept);
                            Model::weigh_told(&boards, &o, &told, &mut kept);
                            assert!(*kept == weights && *before == start);
                            drop(before);
                            Model::weigh_told(&boards, &o, &told, &mut kept);
                            model.weigh(&boards, &o, &mut weights);
                            assert_eq!(*kept, weights);
                            seen[street] += 1;
                        }
                    }
                }
                s.apply(next).expect("a legal move");
            }
        }
        assert!(seen.iter().all(|n| *n > 40), "{seen:?}");
    }

    /// Told nothing, a model is ours; told everything, it is the truth: in what it holds and in what it does, with the same dice.
    #[test]
    fn a_model_that_is_told_a_part_takes_that_part_from_the_truth() {
        let all = library(&[Kind::Invented, Kind::Amateurs], 5, None);
        let (ours, truth) = (all[0][3].clone(), all[1][7].clone());
        let told = |holds, answers, leads| Model::Halves(Arc::new(Halves { ours: ours.clone(), truth: truth.clone(), part: Part { holds, answers, leads } }));
        let table = Config::new(&[10_000; 6], 50, 100, 0, 5).expect("a table");
        let mut apart = [0, 0];
        for deal in 0..40 {
            let mut s = State::new(&table, Deal::from_seed(deal, 6, 5)).expect("cards");
            let mut turns = 0;
            while let Some(p) = s.current_player() {
                let (hand, free) = (s.hole_cards(p), Facts::of(&s).free());
                let moves = |m: &Model| (0..12).map(|k| m.act(&s, hand, &mut Memo::default(), &mut m.dice(k, p, 0))).collect::<Vec<_>>();
                let (a, b) = (moves(&ours), moves(&told(true, false, false)));
                assert_eq!(a, b, "its moves are ours unless it is told them");
                // The truth looks at its hand after ours did, so its dice are others: it is asked for what it does, not for the same draw.
                let by = moves(&told(false, true, true));
                assert_eq!(moves(&told(false, !free, free)), by, "only the part that is asked for here counts");
                assert_eq!(moves(&told(false, free, !free)), a, "and the other part doesn't");
                apart[0] += (by != a) as usize;
                let legal = s.legal_actions();
                let next = if turns % 5 == 4 && legal.raise.is_some() { Action::RaiseTo(legal.raise.expect("one").min_to) } else if legal.check { Action::Check } else { Action::Call };
                let (o, mut boards) = (Seen::new(&s, next), Boards::default());
                boards.see(s.board());
                let weights = |m: &Model| {
                    let mut all = vec![1.0; HANDS];
                    m.weigh_at(&boards, &o, &s, &mut all);
                    all
                };
                assert_eq!(weights(&told(true, false, false)), weights(&truth));
                assert_eq!(weights(&told(false, true, true)), weights(&ours));
                apart[1] += (weights(&truth) != weights(&ours)) as usize;
                s.apply(next).expect("a legal move");
                turns += 1;
            }
        }
        assert!(apart[0] > 50 && apart[1] > 50, "the two differ, or this says nothing: {apart:?}");
    }
}
