//! A model fitted to one player. Every model gets small corrections during a session, by kind of question, so that it folds, calls and raises as often
//! as this player did. They are pulled back to nothing when there are few hands ([`Pull`], learned on our own practice players, `crate::practice`).
//! Off in every named council. `docs/research/runs/council/reading/PLAN.md`.
//!
//! A decision is asked as one or two questions with a yes and a no: does the player stay in, and if so, does it raise? Each question's chance is moved
//! on the scale of the logarithm of the odds by one number. **The better hands change their mind first:** a player who folds less than its model
//! calls with the best of the hands that the model would fold, and one who folds more lets go of the worst.

use std::sync::{Arc, OnceLock};

use nlhe::State;

use crate::cards::{mask, Starts, HANDS, STARTS};
use crate::answers::Numbers;
use crate::models::{Answers, Boards, Halves, Model, Part};
use crate::people::Moods;
use crate::spot::{Did, Facts, Seen};

/// What is asked: whether somebody stays in, and whether it raises (or bets), by kind of spot.
pub const QUESTIONS: usize = 13;
/// Before the flop: nobody has raised, somebody has. After it: the flop, the turn and the river, each a bet when nobody has, staying in against a bet, raising it.
const BEFORE: usize = 4;

/// Which question a spot asks, for staying in and for raising. `street` is 0 before the flop.
fn questions(street: usize, f: &Facts) -> (Option<usize>, Option<usize>) {
    let (stay, raise) = if street == 0 {
        let raised = !f.unraised() as usize;
        (raised * 2, raised * 2 + 1)
    } else {
        let at = BEFORE + (street - 1) * 3;
        (at + 1, at + if f.free() { 0 } else { 2 })
    };
    ((!f.free()).then_some(stay), f.can_raise.then_some(raise))
}

/// The steps a correction can take, in the logarithm of the odds: from -4 to 4.
const STEPS: usize = 17;
const STEP: f64 = 0.5;

fn step(k: usize) -> f64 {
    (k as f64 - (STEPS / 2) as f64) * STEP
}

fn soft(x: f64) -> f64 {
    1.0 / (1.0 + (-x).exp())
}

/// The tilts a correction can have besides, if it may ([`Pull::tilt`]): how much more, or less, than its model the player looks at the cards. From -3 to 3, for the best hand; the
/// worst one gets the opposite.
const TILTS: usize = 7;

fn tilt(t: usize) -> f64 {
    t as f64 - (TILTS / 2) as f64
}

/// The chance `p` moved by `by`, for a hand that is better than a share `(1 + z) / 2` of all hands. `floor` keeps every chance away from 0 and 1.
#[inline]
pub fn moved(p: f64, by: f64, z: f64, floor: f64) -> f64 {
    let p = floor + (1.0 - 2.0 * floor) * p;
    if by == 0.0 {
        return p;
    }
    let odds = p / (1.0 - p) * (by + by.abs() * z).exp();
    odds / (1.0 + odds)
}

/// [`moved`], and more for a good hand than for a bad one by `tilt`.
fn tilted(p: f64, by: f64, tilt: f64, z: f64, floor: f64) -> f64 {
    let p = floor + (1.0 - 2.0 * floor) * p;
    let odds = p / (1.0 - p) * (by + (by.abs() + tilt) * z).exp();
    odds / (1.0 + odds)
}

/// How strongly corrections are pulled back, and how sure a model may be.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Pull {
    /// The usual size of a correction (its standard deviation over the practice players): before the flop and after it.
    pub before: f64,
    pub after: f64,
    /// No chance is nearer to 0 or 1 than this.
    pub floor: f64,
    /// The usual size of a tilt. 0: there is none, as in every named council. Without one, a player who folds more than its model always lets go of the worst hands first, and one
    /// who never raises is still thought to raise the best ones (`docs/research/runs/council/rest/README.md`).
    pub tilt: f64,
    /// Where the corrections start: 0 at nothing, as in every named council, 1 where the kind's answers to a bet would be those of the folk's open people ([`FOLK`]).
    pub start: f64,
}

/// By kind (invented, learned, doubles, amateurs) and by street after the flop: the correction of staying in against a bet that makes the kind fold as often as the folk's open people do,
/// who are made of real ones (`docs/research/runs/council/rest/starts.py`).
const FOLK: [[f64; 3]; 4] = [[-1.12, -0.73, -1.33], [0.17, 0.06, 0.12], [0.58, 0.53, 0.46], [-1.06, -1.2, -2.58]];

impl Pull {
    /// Where the corrections of such a model start.
    fn starts(&self, model: &Model) -> [f64; QUESTIONS] {
        let of = match model {
            Model::Invented(_) => 0,
            Model::Learned(..) => 1,
            Model::Double(_) => 2,
            Model::Amateur(_) => 3,
            _ => return [0.0; QUESTIONS],
        };
        std::array::from_fn(|q| if q >= BEFORE && (q - BEFORE) % 3 == 1 { self.start * FOLK[of][(q - BEFORE) / 3] } else { 0.0 })
    }

    fn of(&self, question: usize) -> f64 {
        if question < BEFORE { self.before } else { self.after }
    }
}

/// The corrections of one model for one player.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Fit {
    pub by: [f64; QUESTIONS],
    pub floor: f64,
    /// [`Pull::tilt`].
    pub tilt: [f64; QUESTIONS],
}

impl Fit {
    /// The chances of folding, checking, calling and raising, from the model's of folding and of raising with a hand of place `z` ([`moved`]).
    #[inline]
    pub fn chances(&self, street: usize, f: &Facts, fold: f64, raise: f64, z: f64) -> [f64; 4] {
        let (stay, up) = questions(street, f);
        let moved = |p: f64, q: usize| match self.tilt[q] {
            0.0 => moved(p, self.by[q], z, self.floor),
            tilt => tilted(p, self.by[q], tilt, z, self.floor),
        };
        let stays = stay.map_or(1.0, |q| moved(1.0 - fold, q));
        let raises = up.map_or(0.0, |q| moved((raise / (1.0 - fold).max(1e-9)).min(1.0), q));
        let along = stays * (1.0 - raises);
        if f.free() { [0.0, along, 0.0, stays * raises] } else { [1.0 - stays, 0.0, along, stays * raises] }
    }
}

/// How likely each hand is, and what is asked of it: by starting hand before the flop ([`STARTS`] numbers), by hand after it ([`HANDS`]).
#[derive(Clone, Debug)]
pub struct Range(pub Vec<f64>);

impl Range {
    /// Every hand without a card of `dead`, one as likely as the other. Before the flop nobody asks which suits are gone.
    pub fn any() -> Range {
        Range(Starts::get().count.clone())
    }

    /// The same range by hand, on a board, without the hands that share a card with `dead`.
    pub fn after(&mut self, dead: u64) {
        let starts = Starts::get();
        if self.0.len() == STARTS {
            self.0 = starts.start.iter().map(|&k| self.0[k as usize] / starts.count[k as usize]).collect();
        }
        self.0.iter_mut().zip(&starts.hands).filter(|x| dead & mask(x.1) != 0).for_each(|(w, _)| *w = 0.0);
    }

    pub fn sum(&self) -> f64 {
        self.0.iter().sum()
    }

    /// How likely hand `i` is.
    pub fn of(&self, i: usize) -> f64 {
        let starts = Starts::get();
        if self.0.len() == STARTS { self.0[starts.start[i] as usize] / starts.count[starts.start[i] as usize] } else { self.0[i] }
    }
}

/// What a model does at one spot, by hand as in [`Range`]: how likely it folds, and how likely it raises.
pub struct ByHand {
    pub fold: Vec<f64>,
    pub raise: Vec<f64>,
}

impl ByHand {
    /// Only for hands of a weight above 0.
    pub fn of(model: &Model, boards: &Boards, o: &Seen, range: &Range) -> ByHand {
        let [fold, raise] = model.fold_and_raise(boards, o, &range.0);
        ByHand { fold, raise }
    }
}

/// How good each hand is, from -1 to 1, by hand as in [`Range`].
pub fn places(boards: &Boards, street: usize) -> Vec<f64> {
    match street {
        0 => Starts::get().places.iter().map(|x| 1.0 - 2.0 * x).collect(),
        _ => boards.on(street).place.iter().map(|&x| 2.0 * x as f64 - 1.0).collect(),
    }
}

/// Places told apart by [`Quick`].
const FINE: usize = 64;

/// [`Fit::chances`] of one move for many hands at one spot: the exponentials worked out once.
struct Quick {
    stay: Option<[f64; FINE + 1]>,
    raise: Option<[f64; FINE + 1]>,
    floor: f64,
}

impl Quick {
    fn new(fit: &Fit, o: &Seen) -> Quick {
        let of = |q: usize| std::array::from_fn(|k| (fit.by[q] + (fit.by[q].abs() + fit.tilt[q]) * (2.0 * k as f64 / FINE as f64 - 1.0)).exp());
        let (stay, up) = questions(o.street, &o.facts);
        Quick { stay: stay.map(of), raise: up.map(of), floor: fit.floor }
    }

    #[inline]
    fn yes(&self, by: &Option<[f64; FINE + 1]>, p: f64, z: f64, without: f64) -> f64 {
        let Some(by) = by else { return without };
        let p = self.floor + (1.0 - 2.0 * self.floor) * p;
        let odds = p / (1.0 - p).max(1e-12) * by[((z + 1.0) * 0.5 * FINE as f64 + 0.5) as usize];
        odds / (1.0 + odds)
    }

    #[inline]
    fn chance(&self, did: Did, fold: f64, raise: f64, z: f64) -> f64 {
        let stays = self.yes(&self.stay, 1.0 - fold, z, 1.0);
        let raises = || self.yes(&self.raise, (raise / (1.0 - fold).max(1e-9)).min(1.0), z, 0.0);
        match did {
            Did::Fold => 1.0 - stays,
            Did::Raise => stays * raises(),
            _ => stays * (1.0 - raises()),
        }
    }
}

/// [`Model::weigh`] with the corrections.
pub fn weigh(by_hand: &ByHand, fit: &Fit, o: &Seen, places: &[f64], range: &mut Range) {
    let quick = Quick::new(fit, o);
    for (i, w) in range.0.iter_mut().enumerate().filter(|(_, w)| **w > 0.0) {
        *w *= quick.chance(o.did, by_hand.fold[i], by_hand.raise[i], places[i]);
    }
}

/// Hands sorted by what the model does with them and by how good they are, for [`Curves`].
const BY_ODDS: usize = 24;
const BY_PLACE: usize = 8;

/// By step, by odds and by place: the moved chance.
fn table() -> &'static Vec<[f32; STEPS]> {
    static TABLE: OnceLock<Vec<[f32; STEPS]>> = OnceLock::new();
    TABLE.get_or_init(|| (0..BY_ODDS * BY_PLACE).map(|c| steps(c, 0.0)).collect())
}

/// The same with every tilt.
fn tilted_table() -> &'static Vec<[[f32; STEPS]; TILTS]> {
    static TABLE: OnceLock<Vec<[[f32; STEPS]; TILTS]>> = OnceLock::new();
    TABLE.get_or_init(|| (0..BY_ODDS * BY_PLACE).map(|c| std::array::from_fn(|t| steps(c, tilt(t)))).collect())
}

fn steps(c: usize, tilt: f64) -> [f32; STEPS] {
    let odds = -4.6 + 9.2 * (c / BY_PLACE) as f64 / (BY_ODDS - 1) as f64;
    let z = ((c % BY_PLACE) as f64 + 0.5) / BY_PLACE as f64 * 2.0 - 1.0;
    std::array::from_fn(|k| soft(odds + step(k) + (step(k).abs() + tilt) * z) as f32)
}

/// The cell of a hand whose answer is yes with chance `p` (from 0 to 1).
#[inline]
fn cell(p: f64, z: f64) -> usize {
    static ROWS: OnceLock<[u8; 257]> = OnceLock::new();
    let rows = ROWS.get_or_init(|| {
        std::array::from_fn(|k| {
            let p = 0.01 + 0.98 * k as f64 / 256.0;
            let odds = ((p / (1.0 - p)).ln() + 4.6) / 9.2 * (BY_ODDS - 1) as f64;
            odds.round().clamp(0.0, (BY_ODDS - 1) as f64) as u8
        })
    });
    let place = ((z + 1.0) * 0.5 * BY_PLACE as f64) as usize;
    rows[(p.clamp(0.0, 1.0) * 256.0) as usize] as usize * BY_PLACE + place.min(BY_PLACE - 1)
}

/// How well each step of each question's correction would have foretold a player, as logarithms.
#[derive(Clone, Debug, PartialEq)]
pub struct Curves(pub [[f32; STEPS]; QUESTIONS], Option<Box<Tilted>>);

/// The same for every tilt too.
type Tilted = [[[f32; STEPS]; TILTS]; QUESTIONS];

impl Default for Curves {
    fn default() -> Curves {
        Curves([[0.0; STEPS]; QUESTIONS], None)
    }
}

impl Curves {
    /// Curves for corrections that are pulled back in this way.
    pub fn of(pull: &Pull) -> Curves {
        Curves([[0.0; STEPS]; QUESTIONS], (pull.tilt > 0.0).then(|| Box::new([[[0.0; STEPS]; TILTS]; QUESTIONS])))
    }

    /// The player did `o` with one of the hands of `range`.
    pub fn watch(&mut self, by_hand: &ByHand, o: &Seen, places: &[f64], range: &Range, floor: f64) {
        let weights = &range.0;
        let (stay, up) = questions(o.street, &o.facts);
        let folded = o.did == Did::Fold;
        if let Some(q) = stay {
            self.answer(q, !folded, weights, floor, places, |i| (1.0, 1.0 - by_hand.fold[i]));
        }
        if let (Some(q), false) = (up, folded) {
            self.answer(q, o.did == Did::Raise, weights, floor, places, |i| {
                let stays = (1.0 - by_hand.fold[i]).max(1e-9);
                (stays, (by_hand.raise[i] / stays).min(1.0))
            });
        }
    }

    fn answer(&mut self, q: usize, yes: bool, weights: &[f64], floor: f64, places: &[f64], of: impl Fn(usize) -> (f64, f64)) {
        let mut cells = [0f32; BY_ODDS * BY_PLACE];
        for (i, &w) in weights.iter().enumerate().filter(|(_, w)| **w > 0.0) {
            let (part, p) = of(i);
            cells[cell(floor + (1.0 - 2.0 * floor) * p, places[i])] += (w * part) as f32;
        }
        let mut sums = [0f32; STEPS];
        let mut all = 0f32;
        for (c, moved) in cells.iter().zip(table()).filter(|(c, _)| **c > 0.0) {
            all += c;
            sums.iter_mut().zip(moved).for_each(|(s, m)| *s += c * m);
        }
        if all > 0.0 {
            for (x, s) in self.0[q].iter_mut().zip(sums) {
                let p = s / all;
                *x += (if yes { p } else { 1.0 - p }).max(1e-3).ln();
            }
        }
        let Some(tilted) = self.1.as_mut().filter(|_| all > 0.0) else { return };
        let mut sums = [[0f32; STEPS]; TILTS];
        for (c, moved) in cells.iter().zip(tilted_table()).filter(|(c, _)| **c > 0.0) {
            sums.iter_mut().zip(moved).for_each(|(sums, moved)| sums.iter_mut().zip(moved).for_each(|(s, m)| *s += c * m));
        }
        for (x, s) in tilted[q].iter_mut().flatten().zip(sums.iter().flatten()) {
            let p = s / all;
            *x += (if yes { p } else { 1.0 - p }).max(1e-3).ln();
        }
    }

    /// The likeliest corrections, on average, and how well the model with them foretold the player: the logarithm of the chance of all the answers,
    /// over every correction as likely as [`Pull`] has it.
    pub fn fit(&self, pull: &Pull) -> (Fit, f64) {
        self.fit_from(pull, &[0.0; QUESTIONS])
    }

    /// [`Curves::fit`], where the corrections are pulled back to `start` ([`Pull::start`]).
    fn fit_from(&self, pull: &Pull, start: &[f64; QUESTIONS]) -> (Fit, f64) {
        let mut fit = Fit { floor: pull.floor, ..Fit::default() };
        let mut told = 0.0;
        if let Some(tilted) = self.1.as_ref().filter(|_| pull.tilt > 0.0) {
            for (q, curves) in tilted.iter().enumerate() {
                let usual = pull.of(q).max(1e-6);
                let before = |t: usize, k: usize| -0.5 * (((step(k) - start[q]) / usual).powi(2) + (tilt(t) / pull.tilt).powi(2));
                let all: [[f64; STEPS]; TILTS] = std::array::from_fn(|t| std::array::from_fn(|k| curves[t][k] as f64 + before(t, k)));
                let top = all.iter().flatten().copied().fold(f64::MIN, f64::max);
                let (mut sum, mut by, mut tilts) = (0.0, 0.0, 0.0);
                for (t, row) in all.iter().enumerate() {
                    for (k, x) in row.iter().enumerate() {
                        let likely = (x - top).exp();
                        sum += likely;
                        by += step(k) * likely;
                        tilts += tilt(t) * likely;
                    }
                }
                (fit.by[q], fit.tilt[q]) = (by / sum, tilts / sum);
                told += top + sum.ln() - (0..TILTS).map(|t| (0..STEPS).map(|k| before(t, k).exp()).sum::<f64>()).sum::<f64>().ln();
            }
            return (fit, told);
        }
        for (q, curve) in self.0.iter().enumerate() {
            let usual = pull.of(q);
            if usual <= 0.0 {
                told += curve[STEPS / 2] as f64;
                continue;
            }
            let before = |k: usize| -0.5 * ((step(k) - start[q]) / usual).powi(2);
            let all: Vec<f64> = (0..STEPS).map(|k| curve[k] as f64 + before(k)).collect();
            let top = all.iter().copied().fold(f64::MIN, f64::max);
            let sum: f64 = all.iter().map(|x| (x - top).exp()).sum();
            fit.by[q] = all.iter().enumerate().map(|(k, x)| step(k) * (x - top).exp()).sum::<f64>() / sum;
            told += top + sum.ln() - (0..STEPS).map(|k| before(k).exp()).sum::<f64>().ln();
        }
        (fit, told)
    }
}

/// No chance is nearer to 0 or 1 than this while corrections are learned.
pub const FLOOR: f64 = 0.02;

/// Which models a council fits, and how. Notes on paper say it, so that no other council takes them for its own.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Way {
    pub pull: Pull,
    /// So many of each kind are fitted, from the `set` on ([`crate::agent::Fixed::set`]), and the best `asked` of them are asked.
    pub fitted: usize,
    pub asked: usize,
    pub set: usize,
}

/// The fitted models of one player during a session.
#[derive(Clone, Debug, Default)]
pub struct Tailor {
    pub(crate) way: Option<Way>,
    /// By kind and by model that is fitted. Notes read from paper have none: a council can play with them, but not learn on.
    curves: Vec<Vec<Curves>>,
    /// By kind: the models asked, from the best, with their number and how well each foretold the player, as a logarithm.
    pub(crate) best: Vec<Vec<(usize, Model, f64)>>,
    /// By kind: how well all its models did, each as likely as the others before anything was seen, as a logarithm.
    pub(crate) kinds: Vec<f64>,
    /// For measurements only: the player itself, and which part of it the fitted models are told ([`Halves`]).
    truth: Option<(Model, Part)>,
}

impl PartialEq for Tailor {
    /// Whether a council plays the same with both. The curves only say how they came about.
    fn eq(&self, other: &Tailor) -> bool {
        self.way == other.way && self.kinds == other.kinds && self.best.len() == other.best.len() && self.best.iter().zip(&other.best).all(|(a, b)| fits(a).eq(fits(b)))
    }
}

/// The models asked of a kind: their numbers, their corrections, and how well each foretold the player.
fn fits(best: &[(usize, Model, f64)]) -> impl Iterator<Item = (usize, &Fit, f64)> {
    best.iter().map(|(i, model, told)| {
        let mut model = model;
        while let Model::Answers(x) = model {
            model = &x.ours;
        }
        let Model::Fitted(_, fit) = model else { unreachable!("they are fitted") };
        (*i, fit, *told)
    })
}

impl Tailor {
    /// From the next hand it learns from, its models are told this part of the truth. What they learned stays. For measurements only ([`Halves`]).
    pub(crate) fn hears(&mut self, truth: Model, part: Part) {
        self.truth = Some((truth, part));
    }

    /// The hand is over at `s`: learns from what `seat` did in it, and fits the models anew. `who` are the models that are fitted, by kind and by
    /// their number in it; [`Way::asked`] of each kind are kept. `moods` are the player's in this hand.
    #[allow(clippy::too_many_arguments)]
    pub fn add(&mut self, library: &[Vec<Model>], who: &[Vec<usize>], way: &Way, s: &State, us: usize, seat: usize, moods: &Moods) {
        assert!(self.way.is_none() || !self.curves.is_empty(), "notes from paper don't say what the models learned from");
        self.way = Some(*way);
        self.curves.resize_with(library.len(), Vec::new);
        self.best.clear();
        self.kinds.clear();
        for ((kind, who), curves) in library.iter().zip(who).zip(&mut self.curves) {
            curves.resize_with(who.len(), || Curves::of(&way.pull));
            learn(&who.iter().map(|&i| &kind[i]).collect::<Vec<_>>(), s, us, seat, moods, FLOOR, curves);
            let mut fits: Vec<(usize, Fit, f64)> =
                who.iter().zip(curves).map(|(&i, x)| { let (fit, told) = x.fit_from(&way.pull, &way.pull.starts(&kind[i])); (i, fit, told) }).collect();
            fits.sort_by(|a, b| b.2.total_cmp(&a.2));
            let best = fits[0].2;
            self.kinds.push(best + (fits.iter().map(|x| (x.2 - best).exp()).sum::<f64>() / fits.len() as f64).ln());
            fits.truncate(way.asked);
            let truth = &self.truth;
            let model = |i: usize, fit| {
                let ours = Model::Fitted(Arc::new(kind[i].clone()), fit);
                match truth {
                    Some((truth, part)) => Model::Halves(Arc::new(Halves { ours, truth: truth.clone(), part: *part })),
                    None => ours,
                }
            };
            self.best.push(fits.into_iter().map(|(i, fit, told)| (i, model(i, fit), told)).collect());
        }
    }

    /// The models asked get the learner beside them for a part of their answers ([`Answers`]). For the next hand: they are made anew after each.
    pub(crate) fn beside(&mut self, numbers: &Arc<Numbers>, part: f64) {
        for (_, model, _) in self.best.iter_mut().flatten() {
            let ours = std::mem::replace(model, Model::Learned(0, 0));
            let ours = if let Model::Answers(x) = ours { x.ours.clone() } else { ours };
            *model = Model::Answers(Arc::new(Answers { ours, numbers: Arc::clone(numbers), part }));
        }
    }

    /// As words, and back, to the last digit: the way, and by kind how well it did, how many models are asked, and of each its number, how well it
    /// did and its corrections. What the models learned from isn't in it.
    pub(crate) fn words(&self) -> String {
        let Some(Way { pull: Pull { before, after, floor, tilt, start }, fitted, asked, set }) = self.way else { return String::new() };
        assert!(tilt == 0.0 && start == 0.0, "the notes of a council whose models may be tilted, or start elsewhere, have no form on paper yet");
        assert!(self.best.iter().flatten().all(|x| !matches!(x.1, Model::Answers(_))), "the notes of a council with a learner (answers=) have no form on paper yet");
        let mut words = format!("{before:?}:{after:?}:{floor:?}:{fitted}:{asked}:{set}");
        for (told, best) in self.kinds.iter().zip(&self.best) {
            words += &format!(" {told:?} {}", best.len());
            for (i, fit, told) in fits(best) {
                words += &format!(" {i} {told:?}");
                fit.by.iter().for_each(|x| words += &format!(" {x:?}"));
            }
        }
        words
    }

    pub(crate) fn of_words(words: &str, library: &[Vec<Model>]) -> Result<Tailor, String> {
        fn next<T: std::str::FromStr>(words: &mut dyn Iterator<Item = &str>) -> Result<T, String> {
            let word = words.next().ok_or("notes: the fitted models end too early")?;
            word.parse().map_err(|_| format!("notes: {word:?} among the fitted models"))
        }
        let (way, rest) = words.split_once(' ').unwrap_or((words, ""));
        let (way, rest) = (&mut way.split(':'), &mut rest.split(' ').filter(|x| !x.is_empty()));
        let pull = Pull { before: next(way)?, after: next(way)?, floor: next(way)?, tilt: 0.0, start: 0.0 };
        let way = Way { pull, fitted: next(way)?, asked: next(way)?, set: next(way)? };
        let mut tailor = Tailor { way: Some(way), ..Tailor::default() };
        for kind in library {
            tailor.kinds.push(next(rest)?);
            let mut best = vec![];
            for _ in 0..next::<usize>(rest)? {
                let (i, told): (usize, f64) = (next(rest)?, next(rest)?);
                let mut fit = Fit { floor: pull.floor, ..Fit::default() };
                for x in &mut fit.by {
                    *x = next(rest)?;
                }
                let model = kind.get(i).ok_or(format!("notes: a kind of {} models has no number {i}", kind.len()))?;
                best.push((i, Model::Fitted(Arc::new(model.clone()), fit), told));
            }
            if best.is_empty() {
                return Err("notes: a kind without a fitted model".into());
            }
            tailor.best.push(best);
        }
        if rest.next().is_some() {
            return Err("notes: more fitted models than the council has kinds".into());
        }
        Ok(tailor)
    }
}

/// What `models` learn from a hand that is over at `s`: `curves` are theirs for the player in `seat`. The player's cards count if they were turned up;
/// ours tell which hands it can't have held.
pub fn learn(models: &[&Model], s: &State, us: usize, seat: usize, moods: &Moods, floor: f64, curves: &mut [Curves]) {
    let starts = Starts::get();
    let up = s.active_mask().count_ones() >= 2 && !s.is_folded(seat);
    let hand = starts.at(s.hole_cards(seat));
    let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
    let mut at = State::new(&config.expect("a hand that was played"), *s.deal()).expect("the same cards");
    let mut boards = Boards::default();
    let plain = Fit { floor, ..Fit::default() };
    // The hand that was turned up, or every one it could be.
    let one = |n: usize, i: usize| Range((0..n).map(|k| if k == i { 1.0 } else { 0.0 }).collect());
    let mut ranges = vec![Range::any(); if up { 0 } else { models.len() }];
    let last = s.history().iter().rposition(|m| m.seat as usize == seat);
    for m in &s.history()[..last.map_or(0, |k| k + 1)] {
        if m.seat as usize == seat {
            boards.see(at.board());
            let o = Seen::new(&at, m.action).feeling(moods);
            let places = places(&boards, o.street);
            if up {
                let range = if o.street == 0 { one(STARTS, starts.start[hand] as usize) } else { one(HANDS, hand) };
                for (model, curves) in models.iter().zip(curves.iter_mut()) {
                    curves.watch(&ByHand::of(model, &boards, &o, &range), &o, &places, &range, floor);
                }
            } else {
                let dead = mask(&s.hole_cards(us)) | mask(at.board());
                for ((model, range), curves) in models.iter().zip(&mut ranges).zip(curves.iter_mut()) {
                    if o.street > 0 {
                        range.after(dead);
                    }
                    let by_hand = ByHand::of(model, &boards, &o, range);
                    curves.watch(&by_hand, &o, &places, range, floor);
                    weigh(&by_hand, &plain, &o, &places, range);
                }
            }
        }
        at.apply(m.action).expect("a legal move");
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::models::{library, Kind};

    #[test]
    fn a_correction_moves_the_better_hands_first() {
        // More calls: the best of the folding hands, and hardly the worst.
        assert!(moved(0.0, 3.0, 0.9, 0.02) > 0.8 && moved(0.0, 3.0, -0.9, 0.02) < 0.05);
        // Fewer: the worst of the calling hands, and hardly the best.
        assert!(moved(1.0, -3.0, -0.9, 0.02) < 0.2 && moved(1.0, -3.0, 0.9, 0.02) > 0.95);
        assert_eq!(moved(0.3, 0.0, 0.5, 0.0), 0.3);
    }

    #[test]
    fn a_player_who_calls_more_than_the_model_says_so() {
        let mut curves = Curves::default();
        let (places, weights) = (vec![0.0; HANDS], vec![1.0; HANDS]);
        for _ in 0..30 {
            curves.answer(5, true, &weights, 0.02, &places, |_| (1.0, 0.4));
        }
        let strong = Pull { before: 1.0, after: 1.0, floor: 0.02, tilt: 0.0, start: 0.0 };
        let weak = Pull { after: 0.1, ..strong };
        let ((free, told), (held, same)) = (curves.fit(&strong), curves.fit(&weak));
        assert!(free.by[5] > 1.5 && held.by[5] < 0.3 && held.by[5] > 0.0, "{free:?} {held:?}");
        assert!(told > same && free.by[6].abs() < 1e-9);
    }

    /// With nothing seen the corrections stay where they start, each kind's own, and only those of staying in against a bet after the flop; without the word they start at nothing.
    #[test]
    fn corrections_start_where_real_people_answer() {
        let of = |kind: Kind| library(&[kind], 1, None).remove(0).remove(0);
        let pull = |start: f64| Pull { before: 1.0, after: 1.0, floor: 0.03, tilt: 0.0, start };
        for (kind, at) in [(Kind::Invented, 0), (Kind::Learned, 1), (Kind::Doubles, 2), (Kind::Amateurs, 3)] {
            let model = of(kind);
            assert_eq!(pull(0.0).starts(&model), [0.0; QUESTIONS]);
            let (fit, told) = Curves::default().fit_from(&pull(1.0), &pull(1.0).starts(&model));
            assert!(told.abs() < 1e-9, "nothing was seen, so nothing was foretold: {told}");
            for (street, folk) in FOLK[at].iter().enumerate() {
                let [bet, stay, raise] = std::array::from_fn(|k| fit.by[BEFORE + street * 3 + k]);
                assert!((stay - folk).abs() < 0.2 && bet.abs() < 1e-9 && raise.abs() < 1e-9, "{kind:?} {street}: {bet} {stay} {raise}");
            }
            assert!(fit.by[..BEFORE].iter().all(|x| x.abs() < 1e-9));
        }
    }

    /// Somebody who folds good hands as often as bad ones. Without a tilt the corrections let go of the worst hands and keep the best ones; with it they see that this player doesn't look.
    #[test]
    fn a_tilt_says_that_a_player_does_not_look_at_the_cards() {
        let (n, floor) = (200, 0.02);
        let places: Vec<f64> = (0..n).map(|i| 2.0 * i as f64 / (n - 1) as f64 - 1.0).collect();
        // The model folds the worst hands and calls with the best.
        let by_hand = ByHand { fold: places.iter().map(|z| soft(-2.5 * z)).collect(), raise: vec![0.0; n] };
        let of = |tilt: f64| {
            let pull = Pull { before: 1.0, after: 1.0, floor, tilt, start: 0.0 };
            let mut curves = Curves::of(&pull);
            let place = |i: usize| Range((0..n).map(|k| (k == i) as u8 as f64).collect());
            for round in 0..40 {
                let i = round * 37 % n;
                let answer = |yes: bool, curves: &mut Curves| curves.answer(5, yes, &place(i).0, floor, &places, |i| (1.0, 1.0 - by_hand.fold[i]));
                answer(round % 2 == 0, &mut curves);
            }
            let (fit, told) = curves.fit(&pull);
            let stays = |i: usize| if tilt > 0.0 { tilted(1.0 - by_hand.fold[i], fit.by[5], fit.tilt[5], places[i], floor) } else { moved(1.0 - by_hand.fold[i], fit.by[5], places[i], floor) };
            (stays(n - 1) - stays(0), told)
        };
        let ((plain, foretold), (tilted, better)) = (of(0.0), of(1.5));
        assert!(plain > 0.75 && tilted < 0.45 && better > foretold + 3.0, "{plain} {tilted} {foretold} {better}");
    }
}
