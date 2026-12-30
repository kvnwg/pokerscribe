//! A learner for the answers: how will this player answer our bet? One small formula for one player, whose numbers start at a first guess from many made-up crowds and are learned at the
//! table, all others together: what they have in common first, then what is each one's own. Off in every named council (`answers=X` of a trial).
//! `docs/research/runs/council/answers/README.md`; tried out in `answers.py` there, which also makes the file `data/answers.bin`.
//!
//! A decision is asked as one or two questions: does the player stay in, and if so, does he raise? Each answer's chance is a logistic formula: a sum of **words** times the player's own
//! **numbers**. A word is one thing about the hand (its place, a draw, a pair) times one thing about the spot (the price, the street).

use std::collections::HashMap;
use std::sync::{Arc, OnceLock};

use nlhe::{Action, Config, State, Street};

use crate::cards::{mask, OnBoard, Starts, HANDS, STARTS};
use crate::dice::{mix, Dice};
use crate::models::Boards;
use crate::spot::{Did, Facts, Seen};

/// What is asked: entering the pot, answering a raise before the flop, answering a bet after it, betting himself after it. Words for staying in and for raising.
const ENTER: usize = 0;
const BEFORE: usize = 1;
const AFTER: usize = 2;
const LEAD: usize = 3;
const STAY: [usize; 4] = [6, 10, 16, 0];
const UP: [usize; 4] = [5, 7, 12, 13];
const START: [usize; 4] = [0, 11, 28, 56];
/// The numbers of a player.
pub const NUMBERS: usize = 69;
pub type Numbers = [f64; NUMBERS];

/// What a hand is to the formula: one, its place from -1 to 1, how far it is above most, how far below, a weak draw, a strong one, and what an amateur sees: a pair, top pair, more.
const LOOKS: usize = 9;
pub type Looks = [f32; LOOKS];
const ONE: u8 = 0;
const PLACE: u8 = 1;
const TOP: u8 = 2;
const LOW: u8 = 3;
const GUTSHOT: u8 = 4;
const DRAW: u8 = 5;
const PAIR: u8 = 6;
const GOOD: u8 = 7;
const MORE: u8 = 8;

pub(crate) fn looks(before: bool, place: f32, draw: u8, sees: u8) -> Looks {
    let z = 2.0 * place - 1.0;
    let yes = |x: bool| x as u8 as f32;
    if before {
        return [1.0, z, (z - 0.6).max(0.0) * 2.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
    }
    [1.0, z, (z - 0.5).max(0.0) * 2.0, (-z - 0.2).max(0.0), yes(draw == 1), yes(draw == 2), yes(sees >= 1), yes(sees >= 2), yes(sees >= 3)]
}

/// What the formula knows of a spot: which question it is, and each word's part of the spot, with the thing about the hand it goes with.
#[derive(Clone, Debug)]
pub struct Spot {
    asked: usize,
    stay: Vec<(u8, f32)>,
    up: Vec<(u8, f32)>,
    owes: bool,
    can: bool,
}

impl Spot {
    /// The spot of the player to act at `s`.
    pub fn of(s: &State) -> Spot {
        let f = Facts::of(s);
        let p = s.current_player().expect("somebody is to act");
        let n = s.num_players();
        let bb = f.bb;
        let (call, pot, put) = (f.to_call / bb, f.pot / bb, s.bets()[p] as f64 / bb);
        let button = (p + n - s.button()) % n;
        let more = ((0..n).filter(|&q| q != p && !s.is_folded(q)).count() as f64 - 1.0) / 2.0;
        let raises = s.history().iter().filter(|m| m.street == s.street() && matches!(m.action, Action::RaiseTo(_))).count();
        let yes = |x: bool| x as u8 as f64;
        let again = yes(raises >= 2);
        let (turn, river) = (yes(s.street() == Street::Turn), yes(s.street() == Street::River));
        let price = 4.0 * (call / (pot + call) - 0.25);
        let (asked, stay, up): (usize, Vec<(u8, f64)>, Vec<(u8, f64)>) = if f.preflop && f.unraised() {
            let (late, limps) = (yes(button == 0 || button == 5), ((pot - 1.5) / 2.0).min(2.0));
            let small = yes(2 * s.bets()[p] == s.big_blind());
            (ENTER, vec![(ONE, 1.0), (PLACE, 1.0), (TOP, 1.0), (ONE, small), (ONE, late), (ONE, limps)], vec![(ONE, 1.0), (PLACE, 1.0), (TOP, 1.0), (ONE, late), (ONE, limps)])
        } else if f.preflop {
            let size = (f.bet / bb / 3.0).log2() / 2.0;
            (
                BEFORE,
                vec![(ONE, 1.0), (PLACE, 1.0), (TOP, 1.0), (ONE, size), (PLACE, size), (ONE, again), (ONE, price), (ONE, put.min(4.0) / 2.0), (ONE, more), (ONE, yes(button == 2))],
                vec![(ONE, 1.0), (PLACE, 1.0), (TOP, 1.0), (ONE, size), (ONE, again), (ONE, more), (ONE, price)],
            )
        } else if !f.free() {
            let deep = (call.max(0.5) / 4.0).log2() / 2.0;
            let hand = [ONE, PLACE, TOP, GUTSHOT, DRAW, PAIR, GOOD, MORE].map(|x| (x, 1.0));
            let spot = [(ONE, price), (PLACE, price), (ONE, deep), (PLACE, deep), (ONE, turn), (ONE, river), (ONE, more), (ONE, again)];
            let up = [ONE, PLACE, TOP, DRAW, GOOD, MORE].map(|x| (x, 1.0));
            (AFTER, [hand, spot].concat(), [up, [(ONE, price), (ONE, deep), (ONE, turn), (ONE, river), (ONE, more), (ONE, again)]].concat())
        } else {
            let hand = [ONE, PLACE, TOP, LOW, DRAW, PAIR, GOOD, MORE].map(|x| (x, 1.0));
            let spot = [(ONE, turn), (ONE, river), (ONE, more), (ONE, (pot / 5.0).log2() / 2.0), (ONE, yes(button == 0))];
            (LEAD, vec![], hand.into_iter().chain(spot).collect())
        };
        debug_assert!(stay.len() == STAY[asked] && up.len() == UP[asked]);
        let small = |x: Vec<(u8, f64)>| x.into_iter().map(|(i, v)| (i, v as f32)).collect();
        Spot { asked, stay: small(stay), up: small(up), owes: !f.free(), can: f.can_raise }
    }

    /// Whether it is an answer to a raise before the flop or to a bet after it: what a council asks the learner for.
    pub fn answers(&self) -> bool {
        matches!(self.asked, BEFORE | AFTER)
    }

    /// With this player's numbers: what each thing about a hand counts for here, for staying in and for raising.
    pub fn with(&self, numbers: &Numbers) -> Here {
        let sum = |words: &[(u8, f32)], from: usize| {
            let mut all = [0.0; LOOKS];
            words.iter().enumerate().for_each(|(k, (i, x))| all[*i as usize] += numbers[from + k] as f32 * x);
            all
        };
        let from = START[self.asked];
        Here { stay: sum(&self.stay, from), up: sum(&self.up, from + STAY[self.asked]), owes: self.owes, can: self.can }
    }
}

/// One player at one spot.
#[derive(Clone, Copy, Debug)]
pub struct Here {
    stay: Looks,
    up: Looks,
    owes: bool,
    can: bool,
}

fn soft(x: f32) -> f32 {
    1.0 / (1.0 + (-x.clamp(-30.0, 30.0)).exp())
}

fn dot(a: &Looks, b: &Looks) -> f32 {
    a.iter().zip(b).map(|(a, b)| a * b).sum()
}

/// The learner is never surer than this of what a player does.
const FLOOR: f32 = 0.01;

impl Here {
    /// The chances of staying in, and of raising if he does.
    fn both(&self, hand: &Looks) -> (f32, f32) {
        (if self.owes { soft(dot(&self.stay, hand)) } else { 1.0 }, if self.can { soft(dot(&self.up, hand)) } else { 0.0 })
    }

    /// The chances of folding, checking, calling and raising ([`Did`]), none nearer to 0 than [`FLOOR`] where the rules allow it.
    pub fn chances(&self, hand: &Looks) -> [f64; 4] {
        let (stay, up) = self.both(hand);
        let along = if self.owes { Did::Call } else { Did::Check } as usize;
        let ways = 1.0 + self.owes as u8 as f32 + self.can as u8 as f32;
        let mut all = [0.0; 4];
        let mut set = |did: usize, x: f32| all[did] = (FLOOR + (1.0 - ways * FLOOR) * x) as f64;
        set(along, stay * (1.0 - up));
        if self.owes {
            set(Did::Fold as usize, 1.0 - stay);
        }
        if self.can {
            set(Did::Raise as usize, stay * up);
        }
        all
    }
}

/// The formula's look at every hand on a board, or at every starting hand before the flop.
pub fn all_looks(boards: &Boards, street: usize) -> Vec<Looks> {
    match street {
        0 => Starts::get().places.iter().map(|&x| looks(true, 1.0 - x as f32, 0, 0)).collect(),
        _ => on_board(boards.on(street)),
    }
}

fn on_board(b: &OnBoard) -> Vec<Looks> {
    (0..HANDS).map(|i| looks(false, b.place[i], b.draw[i], b.amateur[i])).collect()
}

/// Hands that stand for every hand a player could have had, if nobody saw his.
const COULD: usize = 64;

/// A decision that was seen: the spot, what he did, and the look of the hand he had, or of those he could have had.
#[derive(Clone, Debug)]
struct Move {
    spot: Spot,
    did: Did,
    hands: Vec<Looks>,
}

/// What was seen of one player, hand by hand.
#[derive(Clone, Debug, Default)]
struct Watched {
    hands: Vec<Vec<Move>>,
}

/// The curvature of a player's likelihood: [`NUMBERS`] rows, one after the other.
type Square = Vec<f64>;

impl Watched {
    /// How likely each hand is he could have had in a hand of poker, by all he did in it; and the logarithm of the chance of all that.
    fn likely(hand: &[Move], numbers: &Numbers) -> (Vec<f32>, f64) {
        let mut all = vec![0.0f32; hand[0].hands.len()];
        for m in hand {
            let here = m.spot.with(numbers);
            for (x, looks) in all.iter_mut().zip(&m.hands) {
                let (stay, up) = here.both(looks);
                let p = match m.did {
                    Did::Fold => 1.0 - stay,
                    Did::Raise => stay * up,
                    _ => stay * (1.0 - up),
                };
                *x += p.max(1e-12).ln();
            }
        }
        let best = all.iter().copied().fold(f32::MIN, f32::max);
        all.iter_mut().for_each(|x| *x = (*x - best).exp());
        let sum: f32 = all.iter().sum();
        all.iter_mut().for_each(|x| *x /= sum);
        let n = all.len() as f64;
        (all, best as f64 + (sum as f64 / n).ln())
    }

    fn told(&self, numbers: &Numbers) -> f64 {
        self.hands.iter().map(|x| Watched::likely(x, numbers).1).sum()
    }

    /// Where the likelihood climbs, and how it bends.
    fn slope(&self, numbers: &Numbers) -> (Numbers, Square) {
        let (mut g, mut h) = ([0.0; NUMBERS], vec![0.0; NUMBERS * NUMBERS]);
        for hand in &self.hands {
            let likely = Watched::likely(hand, numbers).0;
            for m in hand {
                let here = m.spot.with(numbers);
                let from = START[m.spot.asked];
                // By the things about a hand first: the words share them, so that a decision costs a small table and not a big one.
                let mut stays = ([0f32; LOOKS], [[0f32; LOOKS]; LOOKS]);
                let mut raises = stays;
                for (&w, looks) in likely.iter().zip(&m.hands).filter(|x| *x.0 > 1e-5) {
                    let (stay, up) = here.both(looks);
                    let add = |to: &mut (Looks, [Looks; LOOKS]), yes: bool, p: f32| {
                        let (a, b) = (w * (yes as u8 as f32 - p), w * p * (1.0 - p));
                        for i in 0..LOOKS {
                            to.0[i] += a * looks[i];
                            let row = b * looks[i];
                            if row != 0.0 {
                                (0..LOOKS).for_each(|j| to.1[i][j] += row * looks[j]);
                            }
                        }
                    };
                    if m.spot.owes {
                        add(&mut stays, m.did != Did::Fold, stay);
                    }
                    if m.spot.can && m.did != Did::Fold {
                        add(&mut raises, m.did == Did::Raise, up);
                    }
                }
                for (words, at, sums, asked) in [(&m.spot.stay, from, &stays, m.spot.owes), (&m.spot.up, from + STAY[m.spot.asked], &raises, m.spot.can && m.did != Did::Fold)] {
                    if !asked {
                        continue;
                    }
                    for (k, &(i, x)) in words.iter().enumerate().filter(|x| x.1 .1 != 0.0) {
                        g[at + k] += (sums.0[i as usize] * x) as f64;
                        for (l, &(j, y)) in words.iter().enumerate() {
                            h[(at + k) * NUMBERS + at + l] += (sums.1[i as usize][j as usize] * x * y) as f64;
                        }
                    }
                }
            }
        }
        (g, h)
    }
}

/// Solves `a x = b` for several right sides (the rows of `b` are the unknowns, `width` numbers each), by elimination with the biggest pivot. `a` is used up.
fn solve(mut a: Square, mut b: Vec<f64>, width: usize) -> Vec<f64> {
    let n = NUMBERS;
    for c in 0..n {
        let best = (c..n).max_by(|&i, &j| a[i * n + c].abs().total_cmp(&a[j * n + c].abs())).expect("a row");
        if best != c {
            (0..n).for_each(|k| a.swap(c * n + k, best * n + k));
            (0..width).for_each(|k| b.swap(c * width + k, best * width + k));
        }
        let pivot = 1.0 / a[c * n + c];
        for r in c + 1..n {
            let by = a[r * n + c] * pivot;
            if by != 0.0 {
                let (top, low) = a.split_at_mut(r * n);
                low[c..n].iter_mut().zip(&top[c * n + c..c * n + n]).for_each(|(x, y)| *x -= by * y);
                let (top, low) = b.split_at_mut(r * width);
                low[..width].iter_mut().zip(&top[c * width..(c + 1) * width]).for_each(|(x, y)| *x -= by * y);
            }
        }
    }
    for c in (0..n).rev() {
        let (top, low) = b.split_at_mut(c * width + width);
        let row = &mut top[c * width..];
        for k in c + 1..n {
            let by = a[c * n + k];
            row.iter_mut().zip(&low[(k - c - 1) * width..(k - c) * width]).for_each(|(x, y)| *x -= by * y);
        }
        row.iter_mut().for_each(|x| *x /= a[c * n + c]);
    }
    b
}

fn one() -> Square {
    let mut all = vec![0.0; NUMBERS * NUMBERS];
    (0..NUMBERS).for_each(|i| all[i * NUMBERS + i] = 1.0);
    all
}

fn turn(a: &[f64], x: &[f64]) -> Vec<f64> {
    a.chunks(NUMBERS).map(|row| row.iter().zip(x).map(|(a, x)| a * x).sum()).collect()
}

fn times(a: &[f64], b: &[f64]) -> Square {
    let n = NUMBERS;
    let mut all = vec![0.0; n * n];
    for i in 0..n {
        for k in 0..n {
            let x = a[i * n + k];
            if x != 0.0 {
                let (to, from) = (&mut all[i * n..(i + 1) * n], &b[k * n..(k + 1) * n]);
                to.iter_mut().zip(from).for_each(|(a, b)| *a += x * b);
            }
        }
    }
    all
}

/// The first guess: the middle of all made-up crowds, how unlike two crowds are and how unlike two players of one, turned round for use.
pub struct FirstGuess {
    middle: Numbers,
    /// The inverse of how unlike two players of a crowd are.
    inside: Square,
    /// The inverse of how unlike two crowds are.
    outside: Square,
    /// By the number of players of a table, from 0: what ties them together, their table's middle summed out.
    shared: Vec<Square>,
}

/// Players who can sit beside us.
const OTHERS: usize = 9;

impl FirstGuess {
    /// The one in the program itself.
    pub fn get() -> &'static FirstGuess {
        static GUESS: OnceLock<FirstGuess> = OnceLock::new();
        GUESS.get_or_init(|| FirstGuess::from_bytes(include_bytes!("../data/answers.bin")).expect("the file in the repo is whole"))
    }

    /// The middle of all made-up crowds.
    pub fn middle(&self) -> Numbers {
        self.middle
    }

    /// The middle, then the two tables, as little-endian numbers.
    pub fn from_bytes(bytes: &[u8]) -> Result<FirstGuess, String> {
        let all: Vec<f64> = bytes.chunks_exact(4).map(|x| f32::from_le_bytes(x.try_into().expect("four")) as f64).collect();
        if bytes.len() != 4 * NUMBERS * (1 + 2 * NUMBERS) || all.iter().any(|x| !x.is_finite()) {
            return Err(format!("answers.bin: {} bytes aren't a first guess for {NUMBERS} numbers", bytes.len()));
        }
        let (middle, tables) = all.split_at(NUMBERS);
        let (between, within) = tables.split_at(NUMBERS * NUMBERS);
        let turned = |x: &[f64]| solve(x.to_vec(), one(), NUMBERS);
        let (inside, outside) = (turned(within), turned(between));
        let shared = (0..=OTHERS)
            .map(|n| {
                let sum = outside.iter().zip(&inside).map(|(a, b)| a + n as f64 * b).collect();
                times(&inside, &solve(sum, inside.clone(), NUMBERS))
            })
            .collect();
        Ok(FirstGuess { middle: middle.try_into().expect("the numbers"), inside, outside, shared })
    }

    /// The likeliest numbers of all `players` at once, from `t` on, each pulled to `middle` and to the others (`tied`), by steps that never make it worse.
    fn climb(&self, players: &[&Watched], t: &mut [Numbers], middle: &Numbers, tied: Option<&Square>, rounds: usize) {
        let n = NUMBERS;
        let away = |t: &[Numbers]| -> Vec<Vec<f64>> { t.iter().map(|x| x.iter().zip(middle).map(|(a, b)| a - b).collect()).collect() };
        let sum = |all: &[Vec<f64>]| all.iter().fold(vec![0.0; n], |s, x| s.iter().zip(x).map(|(a, b)| a + b).collect());
        let dot = |a: &[f64], b: &[f64]| a.iter().zip(b).map(|(a, b)| a * b).sum::<f64>();
        let worth = |t: &[Numbers]| {
            let d = away(t);
            let all = sum(&d);
            let pulled: f64 = d.iter().map(|x| dot(x, &turn(&self.inside, x))).sum::<f64>() - tied.map_or(0.0, |b| dot(&all, &turn(b, &all)));
            players.iter().zip(t).map(|(p, x)| p.told(x)).sum::<f64>() - 0.5 * pulled
        };
        let mut now = worth(t);
        for _ in 0..rounds {
            let d = away(t);
            let together = tied.map(|b| turn(b, &sum(&d)));
            // Each player's own step, and how it moves with what the others do.
            let (mut own, mut moves) = (vec![], vec![]);
            for ((p, x), d) in players.iter().zip(t.iter()).zip(&d) {
                let (mut g, mut h) = p.slope(x);
                g.iter_mut().zip(turn(&self.inside, d)).for_each(|(g, x)| *g -= x);
                if let Some(together) = &together {
                    g.iter_mut().zip(together).for_each(|(g, x)| *g += x);
                }
                h.iter_mut().zip(&self.inside).for_each(|(h, x)| *h += x);
                let turned = solve(h, one(), n);
                own.push(turn(&turned, &g));
                moves.push(turned);
            }
            let steps: Vec<Vec<f64>> = match tied {
                None => own,
                Some(b) => {
                    let all = moves.iter().fold(vec![0.0; n * n], |s, x| s.iter().zip(x).map(|(a, b)| a + b).collect::<Vec<_>>());
                    let mut left = one();
                    left.iter_mut().zip(times(&all, b)).for_each(|(a, x)| *a -= x);
                    let pull = turn(b, &solve(left, sum(&own), 1));
                    own.iter().zip(&moves).map(|(own, moves)| own.iter().zip(turn(moves, &pull)).map(|(a, b)| a + b).collect()).collect()
                }
            };
            let mut size = 1.0;
            let gain = loop {
                let new: Vec<Numbers> = t.iter().zip(&steps).map(|(t, s)| std::array::from_fn(|i| t[i] + size * s[i])).collect();
                let gain = worth(&new) - now;
                if gain >= 0.0 {
                    t.copy_from_slice(&new);
                    now += gain;
                    break gain;
                }
                size /= 2.0;
                if size < 1e-2 {
                    break 0.0;
                }
            };
            if gain < 0.05 {
                break;
            }
        }
    }

    /// What the table has in common, from its players' numbers.
    fn common(&self, t: &[Numbers]) -> Numbers {
        let sum: Vec<f64> = (0..NUMBERS).map(|i| t.iter().map(|x| x[i]).sum()).collect();
        let right: Vec<f64> = turn(&self.outside, &self.middle).iter().zip(turn(&self.inside, &sum)).map(|(a, b)| a + b).collect();
        let left = self.outside.iter().zip(&self.inside).map(|(a, b)| a + t.len() as f64 * b).collect();
        solve(left, right, 1).try_into().expect("the numbers")
    }
}

/// Hands after which everybody is learned anew at every hand; later, every so many hands.
const EVERY: usize = 24;
const SELDOM: usize = 4;

/// The learner of one council during a session.
#[derive(Clone, Default)]
pub struct Learner {
    watched: HashMap<u32, Watched>,
    learned: HashMap<u32, Arc<Numbers>>,
    common: Option<Numbers>,
    hands: usize,
}

impl Learner {
    /// A hand is over at `s`: what everybody but `us` did in it. `ids` by seat; `up`: whose cards were turned up. The others' cards aren't looked at.
    pub fn watch(&mut self, s: &State, us: usize, ids: &[Option<u32>], up: impl Fn(usize) -> bool) {
        let starts = Starts::get();
        let n = s.num_players();
        let seen = (0..n).filter(|&p| p != us && up(p)).fold(mask(&s.hole_cards(us)) | mask(s.board()), |all, p| all | mask(&s.hole_cards(p)));
        let sorted = sorted();
        let live: Vec<usize> = sorted.iter().copied().filter(|&i| seen & mask(&starts.hands[i]) == 0).collect();
        let mut hands: Vec<Vec<Move>> = vec![vec![]; n];
        let could: Vec<Vec<usize>> = (0..n)
            .map(|seat| {
                if up(seat) {
                    return vec![starts.at(s.hole_cards(seat))];
                }
                // One of each part of the live hands, from the best to the worst.
                let mut dice = Dice::new(mix(mix(self.hands as u64, seat as u64), 78));
                let step = live.len() as f64 / COULD as f64;
                (0..COULD).map(|k| live[(((k as f64 + dice.unit()) * step) as usize).min(live.len() - 1)]).collect()
            })
            .collect();
        let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
        let mut at = State::new(&config.expect("a hand that was played"), *s.deal()).expect("the same cards");
        let mut boards = Boards::default();
        for m in s.history() {
            let seat = m.seat as usize;
            if seat != us && ids[seat].is_some() {
                let street = at.street().index();
                boards.see(at.board());
                let look = |&i: &usize| match street {
                    0 => looks(true, 1.0 - starts.place[i] as f32, 0, 0),
                    _ => {
                        let b = boards.on(street);
                        looks(false, b.place[i], b.draw[i], b.amateur[i])
                    }
                };
                hands[seat].push(Move { spot: Spot::of(&at), did: Did::of(m.action), hands: could[seat].iter().map(look).collect() });
            }
            at.apply(m.action).expect("a legal move");
        }
        for (hand, id) in hands.into_iter().zip(ids).filter(|x| !x.0.is_empty()) {
            self.watched.entry(id.expect("a player")).or_default().hands.push(hand);
        }
        self.hands += 1;
    }

    /// Learns from all that was seen. `weak`: who counts for what the table has in common, those who are surely not like our file rather than like it. The others are only pulled to it.
    /// Not at every hand once many were seen.
    pub fn learn(&mut self, guess: &FirstGuess, weak: impl Fn(u32) -> bool) {
        if self.hands > EVERY && self.hands % SELDOM != 0 {
            return;
        }
        let mut ids: Vec<u32> = self.watched.keys().copied().collect();
        ids.sort_unstable();
        let (weak, others): (Vec<u32>, Vec<u32>) = ids.into_iter().partition(|&id| weak(id));
        let known = |id: &u32| self.learned.get(id).map_or(guess.middle, |x| **x);
        let mut t: Vec<Numbers> = weak.iter().map(known).collect();
        let watched: Vec<&Watched> = weak.iter().map(|id| &self.watched[id]).collect();
        if !weak.is_empty() {
            guess.climb(&watched, &mut t, &guess.middle, Some(&guess.shared[weak.len()]), 30);
        }
        let common = guess.common(&t);
        let mut theirs: Vec<Numbers> = others.iter().map(known).collect();
        for (id, t) in others.iter().zip(&mut theirs) {
            guess.climb(&[&self.watched[id]], std::slice::from_mut(t), &common, None, 30);
        }
        self.learned.extend(weak.into_iter().chain(others).zip(t.into_iter().chain(theirs).map(Arc::new)));
        self.common = Some(common);
    }

    /// What was learned of a player.
    pub fn numbers(&self, id: u32) -> Option<&Arc<Numbers>> {
        self.learned.get(&id)
    }
}

/// Every hand from the best starting hand to the worst.
fn sorted() -> &'static [usize] {
    static SORTED: OnceLock<Vec<usize>> = OnceLock::new();
    SORTED.get_or_init(|| {
        let mut all: Vec<usize> = (0..HANDS).collect();
        all.sort_by(|&a, &b| Starts::get().place[a].total_cmp(&Starts::get().place[b]));
        all
    })
}

/// The chance that a player with these numbers does `o`, by hand after the flop and by starting hand before it.
pub(crate) fn chances(numbers: &Numbers, boards: &Boards, o: &Seen) -> Vec<f64> {
    let here = Spot::of(&o.at).with(numbers);
    let all = all_looks(boards, o.street);
    debug_assert!(all.len() == if o.street == 0 { STARTS } else { HANDS });
    all.iter().map(|x| here.chances(x)[o.did as usize]).collect()
}
