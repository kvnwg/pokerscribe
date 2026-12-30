//! Doubles of single real people: one small network that is told the spot, the hand and six numbers
//! that say how a player plays, and answers how likely that player folds, stays in and raises
//! (`data/README.md`).

use folknet::num::{bell, exp, unit};
use nlhe::{Action, Card, Rng, State, Street};

use crate::cards::{kind, made, mask, OnBoard, Starts, HANDS, KINDS, STARTS};
use crate::dice::Dice;
use crate::invented::LEAST;
use crate::learned::Reader;
use crate::spot::{calls, raise_to, Did, Facts, Seen};

const SPOT: usize = 44;
const HOLDING: usize = 13 + KINDS;
const STYLE: usize = 6;
const FIRST: usize = 64;
const SECOND: usize = 48;

/// What everybody can see, for the network.
pub type Situation = [f32; SPOT];
pub(crate) type Holding = [f32; HOLDING];
/// The six numbers that say how somebody plays.
pub type Style = [f32; STYLE];

/// The bet sizes people used, [`Sizes::EACH`] of each kind.
#[derive(Clone, Debug)]
pub struct Sizes(Vec<Vec<f32>>);

impl Sizes {
    const EACH: usize = 64;
    const KINDS: usize = 6;

    pub(crate) fn read(r: &mut Reader<'_>) -> Result<Sizes, String> {
        (0..Sizes::KINDS).map(|_| r.floats(Sizes::EACH)).collect::<Result<_, _>>().map(Sizes)
    }

    /// The sizes that were seen, by [`Sizes::kind`], each kind as [`Sizes::EACH`] of its usual ones. A kind that never came up is `other`'s.
    pub fn of(mut seen: [Vec<f32>; 6], other: &Sizes) -> Sizes {
        let of = |(k, x): (usize, &mut Vec<f32>)| {
            x.sort_by(f32::total_cmp);
            if x.is_empty() { other.0[k].clone() } else { (0..Sizes::EACH).map(|i| x[(2 * i + 1) * x.len() / (2 * Sizes::EACH)]).collect() }
        };
        Sizes(seen.iter_mut().enumerate().map(of).collect())
    }

    /// Which kind of bet somebody would make here.
    fn kind(s: &State, f: &Facts) -> usize {
        match (f.preflop, f.bet) {
            (true, _) => !f.unraised() as usize,
            (false, 0.0) => 1 + s.street().index(),
            _ => 5,
        }
    }

    /// Which kind of bet a raise to `to` is, and its size.
    pub fn size(s: &State, f: &Facts, to: f64) -> (usize, f32) {
        let kind = Sizes::kind(s, f);
        let size = match kind {
            0 => to / f.bb - calls(s),
            1 | 5 => to / f.bet,
            _ => to / f.pot,
        };
        (kind, size as f32)
    }

    /// A bet or raise of one of these sizes.
    pub fn raise(&self, s: &State, f: &Facts, dice: &mut Dice) -> Action {
        let kind = Sizes::kind(s, f);
        let size = self.0[kind][dice.below(Sizes::EACH)] as f64;
        let to = match kind {
            0 => (size + calls(s)) * f.bb,
            1 | 5 => f.bet * size,
            _ => (size * f.pot).max(f.bb),
        };
        raise_to(s, to)
    }
}

/// The network's weights, layer by layer.
#[derive(Clone, Debug)]
struct Net {
    spot: Vec<f32>,
    holding: Vec<f32>,
    style: Vec<f32>,
    first: Vec<f32>,
    to_second: Vec<f32>,
    second: Vec<f32>,
    to_last: Vec<f32>,
    last: Vec<f32>,
}

/// The network and the people it can copy.
#[derive(Clone, Debug)]
pub struct Doubles {
    net: Net,
    /// Each person's numbers, and how often they played.
    people: Vec<(Style, f32)>,
    pub sizes: Sizes,
}

fn bent(x: f32) -> f32 {
    if x > 0.0 {
        x
    } else {
        0.05 * x
    }
}

/// `out[j] += x * weights[j]`.
fn add(out: &mut [f32], x: f32, weights: &[f32]) {
    out.iter_mut().zip(weights).for_each(|(o, w)| *o += x * w);
}

/// One bell curve over the six numbers.
#[derive(Clone, Debug)]
struct Bell {
    /// Its part of all people.
    share: f64,
    middle: [f64; STYLE],
    /// By number: how strongly each of the bell's dice pulls it.
    pulls: Vec<Vec<f64>>,
}

/// A smooth distribution of styles, from which people are drawn whom nobody ever was (`data/styles.txt`, `docs/research/runs/council/smooth_d/README.md`).
#[derive(Clone, Debug)]
pub struct Styles {
    /// By number: a lopsided one is drawn as a logarithm, `log(x + shift)`.
    shifts: [Option<f64>; STYLE],
    bells: Vec<Bell>,
}

impl Styles {
    /// Nobody lies further from the middle of their bell than this, in spreads of each number. The limit comes from the curve, never from a person.
    const FAR: f64 = 3.0;

    /// The shape called `name` in a file like `data/styles.txt`.
    pub fn read(file: &str, name: &str) -> Result<Styles, String> {
        let mut lines = file.lines().map(str::trim).filter(|x| !x.is_empty() && !x.starts_with('#')).skip_while(|x| *x != format!("shape {name}"));
        lines.next().ok_or(format!("no shape {name}"))?;
        let number = |x: &str| x.parse::<f64>().ok().filter(|x| x.is_finite()).ok_or(format!("{x}: not a number"));
        let six = |x: Vec<f64>| <[f64; STYLE]>::try_from(x).map_err(|x| format!("six numbers, not {}", x.len()));
        let (mut shifts, mut bells) = ([None; STYLE], Vec::<Bell>::new());
        let mut thread = [0.0; STYLE];
        for line in lines.take_while(|x| !x.starts_with("shape ")) {
            let (word, rest) = line.split_once(' ').ok_or(format!("{line}: no numbers"))?;
            let rest = rest.split_whitespace();
            if word == "shift" {
                let all: Vec<Option<f64>> = rest.map(|x| if x == "-" { Ok(None) } else { number(x).map(Some) }).collect::<Result<_, _>>()?;
                shifts = all.try_into().map_err(|_| "six shifts".to_string())?;
                continue;
            }
            let numbers = rest.map(number).collect::<Result<Vec<f64>, _>>()?;
            if word == "bell" {
                bells.push(Bell { share: numbers[0], middle: [0.0; STYLE], pulls: vec![] });
                continue;
            }
            let bell = bells.last_mut().ok_or("a bell comes first")?;
            match word {
                "middle" => bell.middle = six(numbers)?,
                "pull" => bell.pulls.push(numbers),
                // One hidden number pulls all six, and each has a die of its own.
                "thread" => thread = six(numbers)?,
                "own" => {
                    let own = six(numbers)?;
                    bell.pulls = (0..STYLE).map(|k| (0..=STYLE).map(|j| if j == 0 { thread[k] } else if j == k + 1 { own[k] } else { 0.0 }).collect()).collect();
                }
                _ => return Err(format!("{word}?")),
            }
        }
        if bells.is_empty() || bells.iter().any(|x| x.pulls.len() != STYLE) || (bells.iter().map(|x| x.share).sum::<f64>() - 1.0).abs() > 1e-9 {
            return Err(format!("shape {name} isn't whole"));
        }
        Ok(Styles { shifts, bells })
    }

    /// How many figures the shape is kept in.
    pub fn figures(&self) -> usize {
        let pulls = |x: &Bell| x.pulls.iter().flatten().filter(|p| **p != 0.0).count();
        self.shifts.iter().flatten().count() + self.bells.len() - 1 + self.bells.iter().map(|x| STYLE + pulls(x)).sum::<usize>()
    }

    /// Somebody new.
    fn somebody(&self, rng: &mut Rng) -> Style {
        loop {
            let mut left = unit(rng);
            let one = self.bells.iter().find(|x| {
                left -= x.share;
                left < 0.0
            });
            let one = one.unwrap_or(&self.bells[self.bells.len() - 1]);
            let dice: Vec<f64> = (0..one.pulls.iter().map(Vec::len).max().expect("six pulls")).map(|_| bell(rng)).collect();
            let off: Vec<f64> = one.pulls.iter().map(|x| x.iter().zip(&dice).map(|(p, d)| p * d).sum()).collect();
            let near = |(x, pulls): (&f64, &Vec<f64>)| x.abs() <= Styles::FAR * pulls.iter().map(|p| p * p).sum::<f64>().sqrt();
            if off.iter().zip(&one.pulls).all(near) {
                return std::array::from_fn(|k| {
                    let x = one.middle[k] + off[k];
                    self.shifts[k].map_or(x, |shift| exp(x) - shift) as f32
                });
            }
        }
    }

    /// `count` new people. The first is the one nearest the middle of them all, by the numbers that say how far two people are apart.
    pub fn crowd(&self, count: usize, seed: u64) -> Vec<Style> {
        let mut rng = Rng::new(seed);
        let mut all: Vec<Style> = (0..count).map(|_| self.somebody(&mut rng)).collect();
        let of = |k: usize| {
            let mean = all.iter().map(|x| x[k] as f64).sum::<f64>() / count as f64;
            (mean, all.iter().map(|x| (x[k] as f64 - mean).powi(2)).sum::<f64>() / count as f64)
        };
        let middle: [(f64, f64); APART] = std::array::from_fn(of);
        let off = |x: &Style| middle.iter().zip(x).map(|((mean, var), &x)| (x as f64 - mean).powi(2) / var).sum::<f64>();
        let first = (0..count).min_by(|&a, &b| off(&all[a]).total_cmp(&off(&all[b]))).expect("somebody");
        all.swap(0, first);
        all
    }
}

/// So many of the six numbers say how far two people are apart: the first ones.
const APART: usize = 5;

/// `count` of these people who differ as much as they can: the first one, then always the one furthest from those already in.
pub fn furthest(people: &[Style], count: usize) -> Vec<Style> {
    let apart = |a: &Style, b: &Style| (0..APART).map(|k| (a[k] - b[k]).powi(2)).sum::<f32>();
    let mut kept = vec![people[0]];
    let mut nearest: Vec<f32> = people.iter().map(|x| apart(x, &people[0])).collect();
    while kept.len() < count.min(people.len()) {
        let next = (0..people.len()).max_by(|&a, &b| nearest[a].total_cmp(&nearest[b])).expect("somebody");
        kept.push(people[next]);
        nearest.iter_mut().zip(people).for_each(|(near, x)| *near = near.min(apart(x, &people[next])));
    }
    kept
}

impl Doubles {
    pub fn from_bytes(bytes: &[u8]) -> Result<Doubles, String> {
        let mut r = Reader(bytes);
        let net = Net {
            spot: r.floats(SPOT * FIRST)?,
            holding: r.floats(HOLDING * FIRST)?,
            style: r.floats(STYLE * FIRST)?,
            first: r.floats(FIRST)?,
            to_second: r.floats(FIRST * SECOND)?,
            second: r.floats(SECOND)?,
            to_last: r.floats(SECOND * 3)?,
            last: r.floats(3)?,
        };
        let sizes = Sizes::read(&mut r)?;
        let count = r.count()?;
        let people = (0..count)
            .map(|_| {
                let numbers = r.floats(STYLE)?;
                Ok((numbers.try_into().expect("six numbers"), r.float()?))
            })
            .collect::<Result<_, String>>()?;
        r.end()?;
        Ok(Doubles { net, people, sizes })
    }

    /// The same network with `count` people who differ as much as they can: first the one who
    /// played most, then always the one furthest from those already in.
    pub fn unlike(mut self, count: usize) -> Doubles {
        self.people.sort_by(|a, b| b.1.total_cmp(&a.1));
        let people: Vec<Style> = self.styles().copied().collect();
        self.peopled(furthest(&people, count))
    }

    /// The same network with these people after its own.
    pub(crate) fn and(mut self, more: impl IntoIterator<Item = Style>) -> Doubles {
        self.people.extend(more.into_iter().map(|style| (style, 0.0)));
        self
    }

    /// The same network with these people in place of its own.
    pub fn peopled(&self, people: impl IntoIterator<Item = Style>) -> Doubles {
        Doubles { people: vec![], ..self.clone() }.and(people)
    }

    /// Everybody's six numbers.
    pub fn styles(&self) -> impl Iterator<Item = &Style> {
        self.people.iter().map(|x| &x.0)
    }

    pub fn len(&self) -> usize {
        self.people.len()
    }

    pub fn is_empty(&self) -> bool {
        self.people.is_empty()
    }

    /// The first layer's sum without the cards: the same for every hand.
    fn spot_part(&self, spot: &Situation, person: usize) -> [f32; FIRST] {
        let mut out = [0.0; FIRST];
        out.copy_from_slice(&self.net.first);
        for (&x, w) in spot.iter().zip(self.net.spot.chunks_exact(FIRST)).filter(|(x, _)| **x != 0.0) {
            add(&mut out, x, w);
        }
        for (&x, w) in self.people[person].0.iter().zip(self.net.style.chunks_exact(FIRST)) {
            add(&mut out, x, w);
        }
        out
    }

    /// The network's three answers before they are made chances.
    #[inline(always)]
    fn answers(&self, spot_part: &[f32; FIRST], h: &Holding) -> [f32; 3] {
        let mut a = *spot_part;
        for (&x, w) in h.iter().zip(self.net.holding.chunks_exact(FIRST)).filter(|(x, _)| **x != 0.0) {
            add(&mut a, x, w);
        }
        let mut b = [0.0; SECOND];
        b.copy_from_slice(&self.net.second);
        for (&x, w) in a.iter().zip(self.net.to_second.chunks_exact(SECOND)) {
            add(&mut b, bent(x), w);
        }
        let mut z = [self.net.last[0], self.net.last[1], self.net.last[2]];
        for (&x, w) in b.iter().zip(self.net.to_last.chunks_exact(3)) {
            add(&mut z, bent(x), w);
        }
        z
    }

    /// The same sums, eight numbers at a time where the processor can. The results are the same bit
    /// for bit: nothing is multiplied and added in one step.
    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    fn answers_by_eight(&self, spot_part: &[f32; FIRST], h: &Holding) -> [f32; 3] {
        self.answers(spot_part, h)
    }

    /// The chances of folding, staying in and raising.
    fn chances(&self, spot_part: &[f32; FIRST], h: &Holding, can_fold: bool, can_raise: bool) -> [f32; 3] {
        #[cfg(target_arch = "x86_64")]
        let mut z = if std::arch::is_x86_feature_detected!("avx2") {
            // SAFETY: the processor has AVX2, asked for one line above.
            unsafe { self.answers_by_eight(spot_part, h) }
        } else {
            self.answers(spot_part, h)
        };
        #[cfg(not(target_arch = "x86_64"))]
        let mut z = self.answers(spot_part, h);
        if !can_fold {
            z[0] = -1e9;
        }
        if !can_raise {
            z[2] = -1e9;
        }
        let top = z.iter().copied().fold(f32::MIN, f32::max);
        let p = z.map(|x| (x - top).exp());
        let all = p[0] + p[1] + p[2];
        p.map(|x| x / all)
    }

    /// The chance that this person does `o` with a hand.
    fn chance_of(&self, spot_part: &[f32; FIRST], o: &Seen, h: &Holding) -> f64 {
        let which = match o.did {
            Did::Fold => 0,
            Did::Raise => 2,
            _ => 1,
        };
        let p = self.chances(spot_part, h, !o.facts.free(), o.facts.can_raise);
        (p[which] as f64).max(LEAST)
    }

    /// The same for hand `i`, whose place and kind on the board are `on_board` (nothing before the flop).
    pub fn chance(&self, person: usize, o: &Seen, i: usize, on_board: Option<(f32, u8)>) -> f64 {
        let h = on_board.map_or_else(|| before(Starts::get().hands[i]), |(place, kind)| after(place, kind));
        self.chance_of(&self.spot_part(&o.situation, person), o, &h)
    }

    /// The chance that this person does `o`, a move before the flop, by starting hand.
    pub fn before(&self, person: usize, o: &Seen) -> [f64; STARTS] {
        let spot = self.spot_part(&o.situation, person);
        let mut chances = [f64::NAN; STARTS];
        for (hand, &start) in Starts::get().hands.iter().zip(&Starts::get().start) {
            let x = &mut chances[start as usize];
            if x.is_nan() {
                *x = self.chance_of(&spot, o, &before(*hand));
            }
        }
        chances
    }

    /// Multiplies each hand's weight by the chance that this person does `o` with it on board `b`.
    pub fn weigh(&self, person: usize, o: &Seen, b: &OnBoard, weights: &mut [f64]) {
        let spot = self.spot_part(&o.situation, person);
        // Hands that look the same to the network are asked once.
        let mut asked = vec![f64::NAN; b.alikes];
        for (i, w) in weights.iter_mut().enumerate().filter(|(_, w)| **w != 0.0) {
            let x = &mut asked[b.alike[i] as usize];
            if x.is_nan() {
                *x = self.chance_of(&spot, o, &after(b.place[i], b.kind[i]));
            }
            *w *= *x;
        }
    }

    /// The chances of folding and of raising, by starting hand before the flop and by hand after it, wherever `asked` says so.
    pub(crate) fn by_hand(&self, person: usize, o: &Seen, on_board: Option<&OnBoard>, asked: impl Fn(usize) -> bool) -> [Vec<f64>; 2] {
        let spot = self.spot_part(&o.situation, person);
        let of = |h: &Holding| {
            let [fold, _, raise] = self.chances(&spot, h, !o.facts.free(), o.facts.can_raise);
            [fold, raise].map(|x| (x as f64).max(LEAST))
        };
        let (n, alikes) = on_board.map_or((STARTS, STARTS), |b| (HANDS, b.alikes));
        let mut known = vec![[f64::NAN; 2]; alikes];
        let mut out = [vec![0.0; n], vec![0.0; n]];
        for i in (0..n).filter(|&i| asked(i)) {
            let x = &mut known[on_board.map_or(i, |b| b.alike[i] as usize)];
            if x[0].is_nan() {
                *x = of(&on_board.map_or_else(|| before(Starts::get().stands[i]), |b| after(b.place[i], b.kind[i])));
            }
            (out[0][i], out[1][i]) = (x[0], x[1]);
        }
        out
    }

    /// The chances of the four actions with a hand ([`holding`]).
    pub(crate) fn chances_at(&self, person: usize, s: &State, h: &Holding) -> [f64; 4] {
        let legal = s.legal_actions();
        let [fold, stay, raise] = self.chances(&self.spot_part(&situation(s), person), h, !legal.check, legal.raise.is_some());
        let [fold, stay, raise] = [fold, stay, raise].map(|x| x as f64);
        if legal.check { [0.0, stay, 0.0, raise] } else { [fold, 0.0, stay, raise] }
    }

    /// What the person does with a hand ([`holding`]).
    pub(crate) fn act(&self, person: usize, s: &State, f: &Facts, h: &Holding, dice: &mut Dice) -> Action {
        let legal = s.legal_actions();
        let spot = self.spot_part(&situation(s), person);
        let [fold, stay, _] = self.chances(&spot, h, !legal.check, legal.raise.is_some());
        let x = dice.unit() as f32;
        if x < fold {
            Action::Fold
        } else if x - fold < stay || legal.raise.is_none() {
            crate::spot::check_or_call(f)
        } else {
            self.sizes.raise(s, f, dice)
        }
    }
}

/// Random hands a hand is compared with in a play-out.
const GUESSES: usize = 80;

/// The share of other hands beaten, from a few random ones.
fn guess(hand: [Card; 2], board: &[Card], dice: &mut Dice) -> f32 {
    let used = mask(&hand) | mask(board);
    let mine = made(hand, board);
    let points = (0..GUESSES).map(|_| {
        let other = made(dice.hand(used), board);
        if other < mine {
            1.0
        } else if other == mine {
            0.5
        } else {
            0.0
        }
    });
    points.sum::<f32>() / GUESSES as f32
}

/// A hand as the network sees it. After the flop its place is guessed from [`GUESSES`] random hands.
pub(crate) fn holding(hand: [Card; 2], board: &[Card], dice: &mut Dice) -> Holding {
    if board.is_empty() {
        before(hand)
    } else {
        after(guess(hand, board, dice), kind(hand, board))
    }
}

pub(crate) fn before(hand: [Card; 2]) -> Holding {
    let starts = Starts::get();
    let mut x = [0.0; HOLDING];
    let (a, b) = ((hand[0] / 4) as f32, (hand[1] / 4) as f32);
    let (high, low) = (a.max(b), a.min(b));
    let place = 1.0 - starts.place[starts.at(hand)] as f32;
    x[0] = 1.0;
    x[1] = one(high == low);
    x[2] = one(hand[0] % 4 == hand[1] % 4);
    x[3] = high / 12.0;
    x[4] = low / 12.0;
    x[5] = (high - low) / 12.0;
    x[6] = place;
    x[7] = place * place * place;
    x[8] = one(high - low <= 2.0 && high != low);
    x[9] = if high == low { high / 12.0 } else { 0.0 };
    x
}

pub(crate) fn after(place: f32, kind: u8) -> Holding {
    let mut x = [0.0; HOLDING];
    x[10] = place;
    x[11] = place * place * place;
    x[12] = (place - 0.5).abs() * 2.0;
    x[13 + kind as usize] = 1.0;
    x
}

fn one(yes: bool) -> f32 {
    yes as u8 as f32
}

/// What everybody at the table can see, for the player to act.
pub fn situation(s: &State) -> Situation {
    let mut x = [0f32; SPOT];
    let p = s.current_player().expect("somebody is to act");
    let n = s.num_players();
    let bb = s.big_blind() as f32;
    let street = s.street();
    let after_flop = street != Street::Preflop;
    let owed = (s.max_bet() - s.bets()[p]).min(s.stacks()[p]) as f32;
    let pot = s.pot() as f32;
    let stack = s.stacks()[p] as f32;
    x[street.index()] = 1.0;
    x[4] = owed / (pot + owed).max(1.0);
    x[5] = owed / stack.max(1.0);
    x[6] = (pot / bb).max(0.1).ln() / 4.0;

    let others = || (1..n).map(|k| (p + k) % n).filter(|&q| !s.is_folded(q));
    let live = others().count();
    let deepest = others().map(|q| s.stacks()[q] as f32).fold(0.0, f32::max);
    // Who still acts after this player on this street if nobody raises.
    let settled = |q: usize| {
        s.bets()[q] >= s.max_bet() && s.history().iter().any(|m| m.street == street && m.seat as usize == q)
    };
    let behind = others().filter(|&q| !s.is_all_in(q) && !settled(q)).count();
    x[7] = (deepest.min(stack) / pot.max(1.0) + 0.05).ln() / 3.0;
    x[8 + live.clamp(1, 5) - 1] = 1.0;
    x[13] = behind as f32 / 5.0;
    x[14 + ((p + n - s.button()) % n).min(5)] = 1.0;

    let (mut limps, mut mine, mut theirs, mut in_it) = (0, 0, 0, false);
    // Raises, calls and checks of the street; the last raise's step in big blinds and as a multiple
    // of the bet before (kept while the next street has seen nothing but checks).
    let (mut raises, mut called, mut checks, mut step, mut times) = (0, 0, 0, 0f32, 0f32);
    let mut top = bb;
    // Who raised last, on this street or before, and before this street began.
    let (mut leader, mut led) = (None, None);
    let mut at = Street::Preflop;
    for m in s.history() {
        if m.street != at {
            at = m.street;
            led = leader;
            (raises, called, checks, top) = (0, 0, 0, 0.0);
        }
        let me = m.seat as usize == p;
        match m.action {
            Action::RaiseTo(to) => {
                raises += 1;
                called = 0;
                *if me { &mut mine } else { &mut theirs } += 1;
                leader = Some(me);
                step = (to as f32 - top) / bb;
                times = to as f32 / top.max(bb);
                top = to as f32;
            }
            Action::Call => {
                *if at == Street::Preflop && raises == 0 { &mut limps } else { &mut called } += 1;
                in_it |= me;
            }
            Action::Check => checks += 1,
            Action::Fold => {}
        }
    }
    if at != street {
        led = leader;
        (raises, called, checks, step, times) = (0, 0, 0, 0.0, 0.0);
    }
    let few = |n: i32, most: i32| n.min(most) as f32 / 2.0;
    x[20 + raises.min(3)] = 1.0;
    x[24] = few(called, 3);
    x[25] = few(limps, 4);
    x[26] = few(mine, 4);
    x[27] = few(theirs, 5);
    x[28] = one(in_it);
    x[29] = one(after_flop && led == Some(true));
    x[30] = one(after_flop && led != Some(true) && raises == 0);
    x[31] = few(checks, 4);
    x[32] = (step + 0.3).max(0.1).ln() / 3.0;
    x[33] = times.min(12.0) / 5.0;
    x[34] = owed / bb / 20.0;
    x[35] = one(owed <= 0.0);
    let board = s.board();
    if let Some((&last, before)) = board.split_last() {
        let mut suits = [0u8; 4];
        let mut ranks = [0u8; 13];
        for &c in board {
            suits[(c % 4) as usize] += 1;
            ranks[(c / 4) as usize] += 1;
        }
        let suited = suits.into_iter().max().expect("four suits");
        let close = (0..9).map(|r| ranks[r..r + 5].iter().filter(|&&k| k > 0).count()).max();
        x[36] = one(suited >= 3);
        x[37] = one(suited == 2);
        x[38] = one(ranks.iter().any(|&r| r >= 2));
        x[39] = board.iter().map(|c| c / 4).max().expect("a board") as f32 / 12.0;
        x[40] = close.expect("nine places") as f32 / 5.0;
        if board.len() > 3 {
            // What the last card changed: a pair on the board, a third of a suit, a new high card.
            x[41] = one(ranks[(last / 4) as usize] >= 2);
            x[42] = one(suits[(last % 4) as usize] >= 3);
            x[43] = one(before.iter().all(|c| c / 4 < last / 4));
        }
    }
    x
}
