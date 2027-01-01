//! A crowd learned on earlier evenings: one more kind of model, **only in a trial** (`crowd=FILE+FILE...`, [`crate::agent::Trial::crowd`],
//! `docs/research/runs/council/crowd/README.md`).
//!
//! It is the blank average of our four kinds (twelve models of each, without notes), corrected by a small file: six questions of [`WORDS`] numbers, learned from what our
//! chair saw on earlier evenings with other people of the same crowd, and the biggest bets that were answered often enough, beyond which nothing is stretched. It reads the
//! hands by itself from the first move on, and plays them out by itself. In the council's average it has a part of its own, which hangs on how well it foretold tonight's
//! players beside the blank average ([`Way::now`]). It has no say in the council's caution: not in the gate, not in the accounts, and not where every kind has to agree.
//!
//! The files are learned by `tools/council/crowd/learn.py` from the rows of [`Lesson`]. They hold sums over all people of some evenings, nothing of a single one.

use std::sync::{Arc, OnceLock};

use nlhe::{Action, Card, Config, State};

use crate::amateur::Holds;
use crate::cards::{draw_of, kind, mask, seen_by_amateur, Laid, OnBoard, Starts, HANDS, KINDS, NO_DRAW, STARTS};
use crate::dice::Dice;
use crate::doubles::{self, Holding};
use crate::models::{library, Boards, Kind, Model};
use crate::spot::{check_or_call, Did, Facts, Seen};
use crate::unlike;

/// The numbers of one question.
pub const WORDS: usize = 37;
/// Models of the blank average, of each kind and in all.
const EACH: usize = 12;
const FOUR: usize = Kind::ALL.len();
pub const MODELS: usize = EACH * FOUR;
/// No model of the blank average is surer than this.
const FLOOR: f64 = 0.03;
/// And no answer of a table.
const SURE: f64 = 0.01;
/// What a table calls a kind of hand: nothing, a weak pair, top pair (each without a draw, with a gutshot, with a strong draw), two pair or trips, a straight or better.
const KIND_OF: [usize; KINDS] = [0, 1, 2, 0, 1, 2, 0, 1, 2, 3, 4, 5, 3, 4, 5, 6, 7, 8, 6, 7, 8, 9, 9, 10, 10];
/// Random hands that a hand is compared with on a board that only a play-out sees.
const GUESSES: usize = 80;
/// A table whose part of the average would be less isn't asked.
const LEAST_PART: f64 = 0.01;

/// What was learned from a crowd.
#[derive(Clone, Debug, PartialEq)]
pub struct Table {
    /// After the flop, then before it: staying in against a bet, raising it, betting when nobody has.
    of: [[[f64; WORDS]; 3]; 2],
    /// The biggest bet, in pots, that was answered often enough, after the flop and before it: for a bigger one the average is corrected no further.
    caps: [f64; 2],
}

impl Table {
    /// From words: 6 times [`WORDS`] numbers and the two biggest bets, with spaces between them; a line that begins with # says something to people.
    pub fn of_words(words: &str) -> Result<Table, String> {
        let numbers = words.lines().filter(|x| !x.starts_with('#')).flat_map(str::split_whitespace).map(str::parse).collect::<Result<Vec<f64>, _>>().map_err(|e| e.to_string())?;
        if numbers.len() != 6 * WORDS + 2 || !numbers.iter().all(|x| x.is_finite()) {
            return Err(format!("{} numbers, a crowd's table has {}", numbers.len(), 6 * WORDS + 2));
        }
        Ok(Table { of: std::array::from_fn(|s| std::array::from_fn(|q| std::array::from_fn(|i| numbers[(3 * s + q) * WORDS + i]))), caps: [numbers[6 * WORDS], numbers[6 * WORDS + 1]] })
    }

    pub fn read(path: &str) -> Result<Table, String> {
        std::fs::read_to_string(path).map_err(|e| e.to_string()).and_then(|x| Table::of_words(&x)).map_err(|e| format!("crowd={path}: {e}"))
    }

    /// A table that corrects nothing: the blank average itself, for tests.
    pub fn nothing() -> Table {
        Table { of: [[[0.0; WORDS]; 3]; 2], caps: [99.0; 2] }
    }
}

/// Which tables a council asks, and how loudly they speak.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Way {
    pub tables: &'static [Table],
    /// The part of the average that the tables have together once it is sure that one of them is right.
    pub part: f64,
    /// How likely it is, before anything was seen tonight, that one of them is right rather than the blank average. Each is as likely as the others.
    pub first: f64,
}

impl Way {
    /// `FILE+FILE...`, each once. The part is 0.6, and before anything was seen each table is as likely as the average. The tables stay as long as the program runs: a trial has a few.
    pub fn of_word(word: &str) -> Result<Way, String> {
        let names: Vec<&str> = word.split('+').collect();
        if (1..names.len()).any(|i| names[..i].contains(&names[i])) {
            return Err(format!("crowd={word}: a table twice"));
        }
        let tables = names.iter().map(|x| Table::read(x)).collect::<Result<Vec<_>, _>>()?;
        let n = tables.len() as f64;
        Ok(Way { tables: Vec::leak(tables), part: 0.6, first: n / (n + 1.0) })
    }

    /// How much each table counts among them now, and the part of the average that they have together; `None` if that is next to nothing. `told`: for each player at the table
    /// how well each of the tables foretold him tonight, and last the average ([`foretold`]), as logarithms. Nothing of somebody who hasn't played on after a flop yet.
    pub(crate) fn now<'a>(&self, told: impl Iterator<Item = &'a [f64]>) -> Option<(Vec<f64>, f64)> {
        let n = self.tables.len();
        let mut lead = vec![0.0; n];
        for told in told.filter(|x| !x.is_empty()) {
            lead.iter_mut().zip(told).for_each(|(sum, x)| *sum += x - told[n]);
        }
        // Against the average, whose own lead is 0.
        let most = lead.iter().copied().fold(0.0, f64::max);
        let counts: Vec<f64> = lead.iter().map(|x| self.first / n as f64 * (x - most).exp()).collect();
        let one_of_them = counts.iter().sum::<f64>();
        let part = self.part * one_of_them / (one_of_them + (1.0 - self.first) * (-most).exp());
        (part >= LEAST_PART).then_some((counts, part))
    }
}

/// The models of the blank average: of each kind those that a council without notes asks, the most different ones.
fn blank() -> &'static [Model] {
    static ALL: OnceLock<Vec<Model>> = OnceLock::new();
    ALL.get_or_init(|| {
        let of_kind = |kind: &Vec<Model>| unlike::order(kind).into_iter().take(EACH).map(|i| kind[i].clone()).collect::<Vec<_>>();
        let all: Vec<Model> = library(&Kind::ALL, 1, None).iter().flat_map(of_kind).collect();
        assert_eq!(all.len(), MODELS);
        all
    })
}

/// What a spot says to a table: the street, the bet in pots, whether it puts the player all in, whether a raise is left, players still in, bets on this street, whether the player
/// made one of them, and whether the last raise of an earlier street was the player's. Then, for whoever learns, the pot, the stack and the bet in big blinds.
pub fn spot(s: &State) -> [f64; 11] {
    let p = s.current_player().expect("somebody is to act");
    let f = Facts::of(s);
    let (mut bets, mut own, mut led) = (0, false, false);
    for m in s.history() {
        if let Action::RaiseTo(_) = m.action {
            if m.street == s.street() {
                bets += 1;
                own |= m.seat as usize == p;
            } else {
                led = m.seat as usize == p;
            }
        }
    }
    let live = (0..s.num_players()).filter(|&q| !s.is_folded(q)).count();
    let (is, stack) = (|yes: bool| yes as u8 as f64, s.stacks()[p] as f64);
    [s.street().index() as f64, f.to_call / (f.pot - f.to_call).max(1.0), is(f.to_call >= stack), is(f.can_raise), live as f64, bets as f64, is(own), is(led), f.pot / f.bb, stack / f.bb, f.to_call / f.bb]
}

fn soft(x: f64) -> f64 {
    1.0 / (1.0 + (-x.clamp(-30.0, 30.0)).exp())
}

fn odds(p: f64) -> f64 {
    let p = p.clamp(0.005, 0.995);
    (p / (1.0 - p)).ln()
}

/// One question at one spot: a constant, what a good hand adds, and more at the very top, what the average's own odds add, a number by kind of hand, and how much more than the
/// average each of the four kinds is heard.
struct Line {
    first: f64,
    top: f64,
    very: f64,
    base: f64,
    kinds: [f64; 11],
    heard: [f64; FOUR],
}

impl Line {
    fn of(b: &[f64; WORDS], x: &[f64; 11]) -> Line {
        let [street, bet, allin, _, live, bets, own, led, ..] = *x;
        let dear = if bet > 0.0 { (bet.clamp(0.1, 12.0) / 0.6).ln().clamp(-1.5, 2.5) } else { 0.0 };
        let is = |yes: bool| yes as u8 as f64;
        // Before the flop: always 1, and whether somebody has raised.
        let early = street == 0.0;
        let (flop, turn, river, many, again) = (is(early || street == 1.0), is(street == 2.0 || early && bets >= 1.0), is(street == 3.0), is(live >= 3.0), is(bets >= 2.0));
        Line {
            first: flop * b[0] + turn * b[1] + river * b[2] + dear * b[3] + dear * flop * b[4] + dear * river * b[5] + many * b[6] + again * b[7] + own * b[8] + led * b[9] + allin * b[10] + dear * dear * 0.5 * b[20],
            top: b[12] + dear * b[13] + turn * b[14] + river * b[15] + many * b[16] + again * b[17] + dear * dear * 0.3 * b[21],
            very: b[18] + dear * b[19],
            base: 1.0 + 0.5 * b[11],
            kinds: std::array::from_fn(|k| if early { 0.0 } else { b[22 + k] }),
            heard: std::array::from_fn(|k| 0.5 * b[33 + k]),
        }
    }

    /// The chance of a yes where the average says `p` and each kind `by_kind`, with a hand of place `z` (from -1 to 1) and of this kind.
    fn yes(&self, p: f64, z: f64, group: u8, by_kind: [f64; FOUR]) -> f64 {
        let top = (0.5 * ((1.02 + z) / (1.02 - z)).ln()).clamp(-1.5, 2.3);
        let (base, mut more) = (odds(p), 0.0);
        if self.heard.iter().any(|x| *x != 0.0) {
            more = (0..FOUR).map(|k| self.heard[k] * (odds(by_kind[k]) - base)).sum();
        }
        soft(self.base * base + more + self.first + self.top * top + self.very * (top - 1.0).max(0.0) + self.kinds[KIND_OF[group as usize]])
    }
}

/// What the average says with one hand: folding and raising, all kinds together and each kind.
#[derive(Clone, Copy, Debug, Default)]
struct Average {
    fold: f64,
    raise: f64,
    kinds: [[f64; 2]; FOUR],
}

/// What a table says at a spot.
struct Says {
    free: bool,
    can_raise: bool,
    stay: Line,
    up: Line,
}

impl Says {
    fn of(t: &Table, x: &[f64; 11]) -> Says {
        let early = (x[0] == 0.0) as usize;
        let (free, can_raise) = (x[1] <= 0.0, x[3] > 0.0);
        let mut x = *x;
        x[1] = x[1].min(t.caps[early]);
        let of = &t.of[early];
        Says { free, can_raise, stay: Line::of(&of[0], &x), up: Line::of(&of[if free { 2 } else { 1 }], &x) }
    }

    /// The chances of folding, staying in without a raise, and raising, with a hand of place `z` and of this kind.
    fn chances(&self, a: &Average, z: f64, group: u8) -> [f64; 3] {
        let least = |x: f64| SURE + (1.0 - 2.0 * SURE) * x;
        if self.free {
            let up = if self.can_raise { least(self.up.yes(a.raise, z, group, a.kinds.map(|x| x[1]))) } else { 0.0 };
            return [0.0, 1.0 - up, up];
        }
        let of_those = |[fold, raise]: [f64; 2]| (raise / (1.0 - fold).max(1e-6)).min(1.0);
        let stay = least(self.stay.yes(1.0 - a.fold, z, group, a.kinds.map(|x| 1.0 - x[0])));
        let up = if self.can_raise { self.up.yes(of_those([a.fold, a.raise]), z, group, a.kinds.map(of_those)) } else { 0.0 };
        [1.0 - stay, stay * (1.0 - up), stay * up]
    }
}

/// By model: how much it counts.
pub(crate) type Row = [f32; MODELS];
/// By model: its chances of folding and of raising.
type Both = [Row; 2];

/// Which of folding, staying in and raising it was.
fn which(did: Did) -> usize {
    match did {
        Did::Fold => 0,
        Did::Raise => 2,
        _ => 1,
    }
}

/// A model's chances of folding and raising, where none is surer than [`FLOOR`].
fn floored(free: bool, can_raise: bool, fold: f64, raise: f64) -> [f32; 2] {
    let least = |x: f64| FLOOR + (1.0 - 2.0 * FLOOR) * x;
    let stays = if free { 1.0 } else { least(1.0 - fold) };
    let raises = if can_raise { least((raise / (1.0 - fold).max(1e-9)).min(1.0)) } else { 0.0 };
    [(1.0 - stays) as f32, (stays * raises) as f32]
}

/// Of each kind: its weight, and that times its chances of folding and of raising.
#[inline]
fn sums(row: &Row, [fold, raise]: &Both) -> [[f32; 3]; FOUR] {
    let mut out = [[0.0; 3]; FOUR];
    for (k, out) in out.iter_mut().enumerate() {
        // Four side by side.
        let mut all = [[0f32; 4]; 3];
        for from in (k * EACH..(k + 1) * EACH).step_by(4) {
            let four = |x: &Row| -> [f32; 4] { x[from..from + 4].try_into().expect("four") };
            let (w, f, r) = (four(row), four(fold), four(raise));
            for i in 0..4 {
                all[0][i] += w[i];
                all[1][i] += w[i] * f[i];
                all[2][i] += w[i] * r[i];
            }
        }
        *out = all.map(|x| x[0] + x[1] + x[2] + x[3]);
    }
    out
}

/// The average of models that count as in `row`, and how much they count together.
fn averaged(row: &Row, both: &Both) -> (f64, Average) {
    let kinds = sums(row, both).map(|x| x.map(|x| x as f64));
    let [whole, fold, raise] = std::array::from_fn(|i| kinds.iter().map(|x| x[i]).sum::<f64>());
    if whole <= 0.0 {
        return (0.0, Average::default());
    }
    let (fold, raise) = (fold / whole, raise / whole);
    // A kind that holds this hand for impossible says what the average says.
    (whole, Average { fold, raise, kinds: kinds.map(|[w, f, r]| if w > 0.0 { [f / w, r / w] } else { [fold, raise] }) })
}

/// One player of a hand, as the blank average reads them and as every table does.
#[derive(Clone, Debug, Default)]
pub(crate) struct Reading {
    /// Moves read.
    read: usize,
    /// By starting hand before the flop and by hand after it: how much each model of the average counts, which is how likely it made all that the player did. Of every kind all
    /// hands together are one.
    rows: Vec<Row>,
    /// By table, then by hand as in `rows`: how likely the player holds it.
    own: Vec<Vec<f64>>,
}

/// What a decision says before it is counted: by hand the average's range and what the average says, and the models' chances by what the hands look like to them.
struct Told {
    w: Vec<f64>,
    average: Vec<Average>,
    both: Vec<Both>,
}

/// How good each hand is, from -1 to 1, its kind, and which row of [`Told::both`] is its own.
struct Looks<'a> {
    place: Vec<f64>,
    kind: &'a [u8],
    row: Vec<u16>,
}

fn looks<'a>(boards: &'a Boards, street: usize) -> Looks<'a> {
    static NONE: [u8; STARTS] = [0; STARTS];
    if street == 0 {
        return Looks { place: Starts::get().places.iter().map(|x| 1.0 - 2.0 * x).collect(), kind: &NONE, row: (0..STARTS as u16).collect() };
    }
    let b = boards.on(street);
    Looks { place: b.place.iter().map(|&x| 2.0 * x as f64 - 1.0).collect(), kind: &b.kind, row: b.alike.clone() }
}

/// What every model of the blank average does at the spot of `o`, by starting hand or by [`OnBoard::alike`].
fn by_models(boards: &Boards, o: &Seen) -> Vec<Both> {
    let (free, can_raise) = (o.facts.free(), o.facts.can_raise);
    let mut out = vec![[[0.0; MODELS]; 2]; if o.street == 0 { STARTS } else { boards.on(o.street).alikes }];
    for (m, model) in blank().iter().enumerate() {
        let [fold, raise] = model.fold_and_raise_alike(boards, o);
        for ((out, fold), raise) in out.iter_mut().zip(fold).zip(raise) {
            [out[0][m], out[1][m]] = floored(free, can_raise, fold, raise);
        }
    }
    out
}

impl Reading {
    /// Hands of a card of `dead` are put aside, and of every kind all hands together count one again. After the flop the hands are told apart one by one.
    fn clear(&mut self, street: usize, dead: u64, tables: usize) {
        let starts = Starts::get();
        if self.rows.is_empty() {
            self.rows = vec![[1.0; MODELS]; if street == 0 { STARTS } else { HANDS }];
            self.own = vec![if street == 0 { starts.count.clone() } else { vec![1.0; HANDS] }; tables];
        }
        if street > 0 {
            if self.rows.len() == STARTS {
                self.rows = starts.start.iter().map(|&k| self.rows[k as usize]).collect();
                self.own.iter_mut().for_each(|own| *own = starts.start.iter().map(|&k| own[k as usize] / starts.count[k as usize]).collect());
            }
            for (i, _) in starts.hands.iter().enumerate().filter(|x| dead & mask(x.1) != 0) {
                self.rows[i] = [0.0; MODELS];
                self.own.iter_mut().for_each(|own| own[i] = 0.0);
            }
        }
        let count = (self.rows.len() == STARTS).then_some(&starts.count);
        let mut whole = [0f64; FOUR];
        for (h, row) in self.rows.iter().enumerate() {
            let times = count.map_or(1.0, |x| x[h]);
            whole.iter_mut().zip(row.chunks(EACH)).for_each(|(sum, x)| *sum += times * x.iter().sum::<f32>() as f64);
        }
        let by = whole.map(|x| if x > 0.0 { (1.0 / x) as f32 } else { 0.0 });
        self.rows.iter_mut().for_each(|row| row.chunks_mut(EACH).zip(by).for_each(|(x, by)| x.iter_mut().for_each(|x| *x *= by)));
        for own in &mut self.own {
            let whole: f64 = own.iter().sum();
            own.iter_mut().for_each(|w| *w /= whole.max(1e-300));
        }
    }

    /// The player is about to do `o`: what the average says of it.
    fn told(&mut self, boards: &Boards, o: &Seen, looks: &Looks<'_>, dead: u64, tables: usize) -> Told {
        self.clear(o.street, dead, tables);
        let both = by_models(boards, o);
        let count = (o.street == 0).then_some(&Starts::get().count);
        let (w, average) = self.rows.iter().zip(&looks.row).enumerate().map(|(h, (row, &k))| {
            let (w, average) = averaged(row, &both[k as usize]);
            (w * count.map_or(1.0, |x| x[h]) / FOUR as f64, average)
        }).unzip();
        Told { w, average, both }
    }

    /// The player did it. How likely each table, and last the average, held that, if somebody wants to know.
    fn see(&mut self, tables: &[Table], o: &Seen, looks: &Looks<'_>, told: &Told, mut likely: Option<&mut Vec<f64>>) {
        let (x, did) = (spot(&o.at), which(o.did));
        for (t, own) in tables.iter().zip(&mut self.own) {
            let says = Says::of(t, &x);
            let (mut before, mut after) = (0.0, 0.0);
            for h in (0..own.len()).filter(|&h| told.w[h] > 0.0) {
                before += own[h];
                own[h] *= says.chances(&told.average[h], looks.place[h], looks.kind[h])[did];
                after += own[h];
            }
            if let Some(likely) = &mut likely {
                likely.push(after / before.max(1e-300));
            }
        }
        if let Some(likely) = likely {
            let of = |a: &Average| [a.fold, 1.0 - a.fold - a.raise, a.raise][did];
            likely.push(told.w.iter().zip(&told.average).map(|(w, a)| w * of(a)).sum::<f64>() / told.w.iter().sum::<f64>());
        }
        for (row, &k) in self.rows.iter_mut().zip(&looks.row) {
            let [fold, raise] = &told.both[k as usize];
            for (m, w) in row.iter_mut().enumerate() {
                *w *= match did {
                    0 => fold[m],
                    2 => raise[m],
                    _ => 1.0 - fold[m] - raise[m],
                };
            }
        }
    }

    /// Reads the moves of `seen` that it hasn't read yet. Only the board's cards are put aside, as everybody at the table does.
    pub(crate) fn follow<'a>(&mut self, tables: &[Table], boards: &Boards, seen: impl ExactSizeIterator<Item = &'a Seen>) {
        let all = seen.len();
        for o in seen.skip(self.read) {
            let looks = looks(boards, o.street);
            let told = self.told(boards, o, &looks, mask(o.at.board()), tables.len());
            self.see(tables, o, &looks, &told, None);
        }
        self.read = all;
    }

    /// On `board`, after all that was read: the player as each of `tables` has them, with what they hold.
    pub(crate) fn now(&self, tables: &'static [Table], board: &[Card]) -> Vec<(Model, Vec<f64>)> {
        let mut now = self.clone();
        now.clear(if board.is_empty() { 0 } else { 1 }, mask(board), tables.len());
        let starts = Starts::get();
        let rows = Arc::new(now.rows);
        let by_hand = |own: Vec<f64>| if own.len() == HANDS { own } else { starts.start.iter().map(|&k| own[k as usize] / starts.count[k as usize]).collect() };
        tables.iter().zip(now.own).map(|(table, own)| (Model::Crowd(Arc::new(Player { table, rows: Arc::clone(&rows), board: board.to_vec() })), by_hand(own))).collect()
    }
}

/// The hand is over at `s`: how well each of `tables`, and last the blank average, foretold what `seat` did before the flop and after it, as the logarithm of the chance of all of it.
/// `None` if the player did nothing after the flop: what comes before it says little about a crowd, and only the second number is used. Our own cards are put aside too.
pub fn foretold(tables: &[Table], s: &State, us: usize, seat: usize) -> Option<Vec<[f64; 2]>> {
    if !s.history().iter().any(|m| m.seat as usize == seat && m.street.index() > 0) {
        return None;
    }
    let mut out = vec![[0.0; 2]; tables.len() + 1];
    for (street, likely) in along(tables, s, us, seat, |_, _, _, _, _| {}) {
        out.iter_mut().zip(likely).for_each(|(sum, x)| sum[(street > 0) as usize] += x.max(1e-9).ln());
    }
    Some(out)
}

/// Goes through a hand that is over at `s` with one player. Before each of the moves is counted `visit` gets the spot, the average's word, the looks of the hands and the reading so far.
/// By move: the street, and how likely each table, and last the average, held it.
fn along(tables: &[Table], s: &State, us: usize, seat: usize, mut visit: impl FnMut(&State, &Told, &Looks<'_>, &Reading, &Seen)) -> Vec<(usize, Vec<f64>)> {
    let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that was played");
    let mut at = State::new(&config, *s.deal()).expect("the same cards");
    let (mut reading, mut boards, mut out) = (Reading::default(), Boards::default(), vec![]);
    let last = s.history().iter().rposition(|m| m.seat as usize == seat).map_or(0, |k| k + 1);
    for m in &s.history()[..last] {
        if m.seat as usize == seat {
            boards.see(at.board());
            let o = Seen::new(&at, m.action);
            let looks = looks(&boards, o.street);
            let told = reading.told(&boards, &o, &looks, mask(&s.hole_cards(us)) | mask(at.board()), tables.len());
            visit(&at, &told, &looks, &reading, &o);
            let mut likely = vec![];
            reading.see(tables, &o, &looks, &told, Some(&mut likely));
            out.push((o.street, likely));
        }
        at.apply(m.action).expect("a legal move");
    }
    out
}

/// A player of a crowd at the spot where we think: what [`Model::Crowd`] holds.
#[derive(Debug)]
pub struct Player {
    table: &'static Table,
    /// By starting hand or by hand: how much each model of the average counts after all that the player did.
    rows: Arc<Vec<Row>>,
    /// The cards on the board there.
    board: Vec<Card>,
}

/// What a hand is to every model of the average, and to the tables, on one street.
#[derive(Clone, Copy, Debug)]
pub(crate) struct Look {
    /// How good it is, from -1 to 1, and its kind.
    z: f64,
    kind: u8,
    /// To an invented player: its place before the flop (0 the best), and its draw after it.
    place: f64,
    draw: u8,
    amateur: Holds,
    /// The column of the learned types.
    column: u8,
    double: Holding,
}

impl Player {
    /// How much each model counts if the player holds `hand`. A kind counts as it does here however the hand is played out; what the player does on the way only says more about the
    /// models within it ([`Player::act`]).
    pub(crate) fn models(&self, hand: [Card; 2]) -> Row {
        let starts = Starts::get();
        let i = starts.at(hand);
        self.rows[if self.rows.len() == HANDS { i } else { starts.start[i] as usize }]
    }

    /// What `hand` is on this board. On the board where we think its place is known, on later ones it is guessed from a few random hands.
    pub(crate) fn look(&self, hand: [Card; 2], board: &[Card], dice: &mut Dice) -> Look {
        let starts = Starts::get();
        let i = starts.at(hand);
        if board.is_empty() {
            let (place, column) = (starts.place[i], starts.start[i]);
            return Look { z: 1.0 - 2.0 * place, kind: 0, place, draw: NO_DRAW, amateur: Holds { place: starts.looks[i], ..Holds::default() }, column, double: doubles::before(hand) };
        }
        let place = if board == &self.board[..] { OnBoard::shared(board).place[i] as f64 } else { Laid::out(board).beaten::<GUESSES>(hand, mask(&hand) | mask(board), dice) / GUESSES as f64 };
        let (kind, draw) = (kind(hand, board), draw_of(false, hand, board));
        let amateur = Holds { place: 0.0, made: seen_by_amateur(hand, board), draw: board.len() < 5 && draw != NO_DRAW };
        // An invented player sees hundredths ([`OnBoard::row`]).
        Look { z: 2.0 * place - 1.0, kind, place: (place * 100.0).round() / 100.0, draw, amateur, column: kind, double: doubles::after(place as f32, kind) }
    }

    /// The chances of folding, staying in and raising at `s` with a hand that looks like this, where the models count as in `row`; and each model's.
    fn chances(&self, s: &State, f: &Facts, look: &Look, row: &Row) -> ([f64; 3], Both) {
        let (free, mut both) = (f.free(), [[0.0; MODELS]; 2]);
        for (m, [fold, raise]) in Model::folds_and_raises(blank(), s, f, look.place, look.draw, &look.amateur, look.column, &look.double).into_iter().enumerate() {
            [both[0][m], both[1][m]] = floored(free, f.can_raise, fold, raise);
        }
        let (_, average) = averaged(row, &both);
        (Says::of(self.table, &spot(s)).chances(&average, look.z, look.kind), both)
    }

    /// The move at `s`, and how much the models count after it.
    pub(crate) fn act(&self, s: &State, look: &Look, row: &Row, dice: &mut Dice) -> (Action, Row) {
        let f = Facts::of(s);
        let (chances, [fold, raise]) = self.chances(s, &f, look, row);
        let x = dice.unit();
        let did = if x < chances[0] { 0 } else if x < chances[0] + chances[1] || !f.can_raise { 1 } else { 2 };
        let action = match did {
            0 => return (Action::Fold, *row),
            1 => check_or_call(&f),
            _ => {
                // As high as one of the models raises, drawn by how likely it is to.
                let whole: f32 = row.iter().zip(&raise).map(|(w, x)| w * x).sum();
                let mut x = dice.unit() as f32 * whole;
                let of = row.iter().zip(&raise).position(|(w, p)| {
                    x -= w * p;
                    x < 0.0
                });
                blank()[of.unwrap_or(0)].raises_to(s, &f, &look.amateur, dice)
            }
        };
        let mut after = *row;
        for (k, after) in after.chunks_mut(EACH).enumerate() {
            let before: f32 = after.iter().sum();
            for (w, m) in after.iter_mut().zip(k * EACH..) {
                *w *= if did == 2 { raise[m] } else { 1.0 - fold[m] - raise[m] };
            }
            let now: f32 = after.iter().sum();
            if now > 0.0 {
                after.iter_mut().for_each(|w| *w *= before / now);
            }
        }
        (action, after)
    }
}

/// What a learner gets to see of an evening: one row for each decision of somebody else, as it was seen from our chair ([`Lesson::hand`]).
#[derive(Default)]
pub struct Lesson(pub Vec<f32>);

impl Lesson {
    /// Numbers a row: the evening, the hand, the player, what was done (0 fold, 1 call, 2 raise; 3 a check and 4 a bet where nobody had bet); of a hand that was turned up its kind
    /// (else -1), its place, and what the average says of it, folding and raising, then each of the four kinds; [`spot`]; and by kind of hand how likely it is, its mean place, and
    /// again what the average and each kind say. Before the flop the kinds of hand are 25 equal parts of the starting hands, by place.
    pub const EACH: usize = 4 + 4 + 2 * FOUR + 11 + KINDS * (4 + 2 * FOUR);

    /// The hand is over at `s`. `ids`: who sat where, 0 in our chair. Before the flop only every third hand counts.
    pub fn hand(&mut self, evening: u64, number: usize, s: &State, ids: &[u32]) {
        let us = ids.iter().position(|&id| id == 0).expect("we sit somewhere");
        let (early, up) = (number % 3 == 0, s.active_mask().count_ones() >= 2);
        let starts = Starts::get();
        for seat in (0..s.num_players()).filter(|&p| p != us) {
            if !s.history().iter().any(|m| m.seat as usize == seat && (early || m.street.index() > 0)) {
                continue;
            }
            let shown = (up && !s.is_folded(seat)).then(|| starts.at(s.hole_cards(seat)));
            let out = &mut self.0;
            along(&[], s, us, seat, |at, told, looks, _, o| {
                if o.street == 0 && !early {
                    return;
                }
                let parts: Vec<u8>;
                let (kinds, shown) = if o.street > 0 { (looks.kind, shown) } else {
                    parts = looks.place.iter().map(|z| (((z + 1.0) * 12.5) as usize).min(KINDS - 1) as u8).collect();
                    (&parts[..], shown.map(|h| starts.start[h] as usize))
                };
                let did = which(o.did) + if o.facts.free() { 2 } else { 0 };
                out.extend([evening as f32, number as f32, ids[seat] as f32, did as f32]);
                out.extend(shown.map_or([-1.0, 0.0, 0.0, 0.0], |h| [kinds[h] as f32, looks.place[h] as f32, told.average[h].fold as f32, told.average[h].raise as f32]));
                out.extend(shown.map_or([0.0; 2 * FOUR], |h| std::array::from_fn(|i| told.average[h].kinds[i / 2][i % 2] as f32)));
                out.extend(spot(at).map(|x| x as f32));
                let mut cells = vec![[0.0f64; 4 + 2 * FOUR]; KINDS];
                for h in (0..told.w.len()).filter(|&h| told.w[h] > 0.0) {
                    let (w, a, c) = (told.w[h], &told.average[h], &mut cells[kinds[h] as usize]);
                    c[0] += w;
                    c[1] += w * looks.place[h];
                    c[2] += w * a.fold;
                    c[3] += w * a.raise;
                    (0..2 * FOUR).for_each(|i| c[4 + i] += w * a.kinds[i / 2][i % 2]);
                }
                let whole: f64 = told.w.iter().sum();
                out.extend(cells.iter().flat_map(|c| (0..4 + 2 * FOUR).map(move |i| if c[0] <= 0.0 { 0.0 } else if i == 0 { (c[0] / whole) as f32 } else { (c[i] / c[0]) as f32 })));
            });
        }
    }
}

/// For a test against another program's figures: at each move of `seat` in a hand that is over at `s`, what `table` says with each hand (folding, staying in, raising) and how likely the
/// player holds it, as the table has it before the move; by starting hand before the flop.
pub fn by_hand(table: &Table, s: &State, us: usize, seat: usize) -> Vec<Vec<(f64, [f64; 3])>> {
    let mut out = vec![];
    along(std::slice::from_ref(table), s, us, seat, |at, told, looks, reading, _| {
        let says = Says::of(table, &spot(at));
        out.push((0..told.w.len()).map(|h| if told.w[h] > 0.0 { (reading.own[0][h], says.chances(&told.average[h], looks.place[h], looks.kind[h])) } else { (0.0, [0.0; 3]) }).collect());
    });
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A table in which every number says something.
    fn some() -> &'static [Table] {
        let numbers: Vec<String> = (0..6 * WORDS + 2).map(|i| if i < 6 * WORDS { (0.6 * (i as f64 * 1.7).sin()).to_string() } else { "3".into() }).collect();
        Vec::leak(vec![Table::of_words(&numbers.join(" ")).expect("a table"), Table::nothing()])
    }

    /// A hand of six who do anything, over.
    fn played(number: u64) -> State {
        let game = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
        let (mut s, mut dice) = (State::from_seed(&game, 1_318_270_300 + number), Dice::new(number));
        while s.current_player().is_some() {
            let f = Facts::of(&s);
            let x = dice.unit();
            let raise = s.legal_actions().raise.map(|r| Action::RaiseTo((r.min_to + (dice.unit() * 300.0) as u32).min(r.max_to)));
            let action = if x < 0.25 { raise.unwrap_or(check_or_call(&f)) } else if x < 0.4 && !f.free() { Action::Fold } else { check_or_call(&f) };
            s.apply(action).expect("a legal move");
        }
        s
    }

    /// What is asked of one hand in a play-out is what the reading asks of all hands at once: by model, and the table's word.
    #[test]
    fn one_hand_is_asked_as_all_are() {
        let (tables, mut seen) = (some(), [0; 4]);
        for number in 0..10 {
            let s = played(number);
            let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a table");
            let mut at = State::new(&config, *s.deal()).expect("the same cards");
            let (mut boards, mut all): (Boards, [Vec<Seen>; 6]) = Default::default();
            for m in s.history() {
                boards.see(at.board());
                let (seat, street) = (m.seat as usize, at.street().index());
                // Everything the player did before, as a decision of ours reads it, and then what this spot says of all hands.
                let mut reading = Reading::default();
                reading.follow(tables, &boards, all[seat].iter());
                let players = reading.now(tables, at.board());
                let o = Seen::new(&at, m.action);
                let looks = looks(&boards, street);
                let told = reading.told(&boards, &o, &looks, mask(at.board()), 2);
                let (f, mut dice) = (Facts::of(&at), Dice::new(number));
                for (t, (model, own)) in players.iter().enumerate() {
                    let Model::Crowd(player) = model else { unreachable!("a crowd") };
                    let says = Says::of(&tables[t], &spot(&at));
                    for i in (0..HANDS).skip(7).step_by(171).filter(|&i| mask(&Starts::get().hands[i]) & mask(at.board()) == 0) {
                        let hand = Starts::get().hands[i];
                        let h = if street == 0 { Starts::get().start[i] as usize } else { i };
                        let look = player.look(hand, at.board(), &mut dice);
                        let (chances, both) = player.chances(&at, &f, &look, &player.models(hand));
                        let (want, all) = (says.chances(&told.average[h], looks.place[h], looks.kind[h]), &told.both[looks.row[h] as usize]);
                        let other: Vec<_> = (0..MODELS).filter(|&m| (0..2).any(|i| (both[i][m] - all[i][m]).abs() >= 1e-5)).map(|m| (m, both[0][m], all[0][m], both[1][m], all[1][m])).collect();
                        assert!(other.is_empty(), "a model says something else: street {street}, {hand:?}: {other:?}");
                        assert!(chances.iter().zip(want).all(|(a, b)| (a - b).abs() < 1e-5), "{chances:?} and {want:?}: street {street}, {hand:?}");
                        assert!((own[i] * if street == 0 { Starts::get().count[h] } else { 1.0 } - reading.own[t][h]).abs() < 1e-12);
                        seen[street] += 1;
                    }
                }
                all[seat].push(o);
                at.apply(m.action).expect("a legal move");
            }
        }
        assert!(seen.iter().all(|&x| x > 50), "{seen:?}");
    }

    /// A play-out's moves are as often folds, calls and raises as the table says, and a kind counts as much after a move as before it.
    #[test]
    fn it_plays_as_it_says() {
        let (tables, s) = (some(), played(3));
        let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a table");
        let mut at = State::new(&config, *s.deal()).expect("the same cards");
        let mut checked = 0;
        for m in s.history() {
            let players = Reading::default().now(tables, at.board());
            let Model::Crowd(player) = &players[0].0 else { unreachable!("a crowd") };
            let (hand, f, mut dice) = (at.hole_cards(m.seat as usize), Facts::of(&at), Dice::new(9));
            let (look, row) = (player.look(hand, at.board(), &mut dice), player.models(hand));
            let (chances, _) = player.chances(&at, &f, &look, &row);
            let mut did = [0.0; 3];
            for _ in 0..4000 {
                let (action, after) = player.act(&at, &look, &row, &mut dice);
                assert!(at.legal_actions().allows(action), "{action:?}");
                did[which(Did::of(action))] += 1.0 / 4000.0;
                let by_kind = |row: &Row| -> Vec<f32> { row.chunks(EACH).map(|x| x.iter().sum()).collect() };
                assert!(by_kind(&row).iter().zip(by_kind(&after)).all(|(a, b)| (a - b).abs() <= 1e-4 * a), "a kind counts as before");
            }
            assert!(did.iter().zip(chances).all(|(a, b)| (a - b).abs() < 0.035), "{did:?} and {chances:?}");
            checked += 1;
            at.apply(m.action).expect("a legal move");
        }
        assert!(checked > 5);
    }

    /// The brake: a table counts by how much better than the average it foretold tonight's players, all of them together.
    #[test]
    fn the_brake() {
        let way = Way { tables: some(), part: 0.6, first: 2.0 / 3.0 };
        let now = |told: &[&[f64]]| way.now(told.iter().copied());
        let close = |a: f64, b: f64| assert!((a - b).abs() < 1e-9, "{a} and {b}");
        let (counts, part) = now(&[]).expect("nobody has spoken against it");
        close(counts[0], counts[1]);
        close(part, 0.4);
        // The first is 2 ahead of the average over two players, the second 1 behind.
        let (counts, part) = now(&[&[-10.0, -12.0, -11.0], &[], &[-3.0, -4.0, -4.0]]).expect("the first is heard");
        close(counts[0] / counts[1], 3f64.exp());
        close(part, 0.6 * (2f64.exp() + (-1f64).exp()) / (2f64.exp() + (-1f64).exp() + 1.0));
        // Far behind, and far ahead: no number is too big.
        assert_eq!(now(&[&[-900.0, -950.0, -20.0]]), None);
        close(now(&[&[-20.0, -950.0, -2000.0]]).expect("it is heard").1, 0.6);
        // Told from the start that it is unlikely.
        assert_eq!(Way { first: 0.01, ..way }.now([].into_iter()), None);
        close(Way { first: 0.2, ..way }.now([].into_iter()).expect("a small part").1, 0.12);
    }
}
