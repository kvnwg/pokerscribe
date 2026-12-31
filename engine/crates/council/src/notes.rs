//! Notes on the players of a session: how well each model foretold what a player did, and how well
//! our own file did. With them the council asks the models that fit a player best, and only once
//! it is clear that the player isn't like us. Nothing outlives the session.

use folknet::past::{entered, Past};
use nlhe::{EvalRanker, State};

use crate::cards::{mask, Starts};
use crate::fitted::{Tailor, Way};
use crate::models::{likely_before, range, Model};
use crate::people::Moods;
use crate::reading::Reading;
use crate::spot::Did;
use crate::surprise::{Surprise, Surprises};

/// The surest a player must be unlike us before the council may act.
pub const GATE: f64 = 0.95;
/// A single hand can't speak louder than this against a model.
const LEAST_HAND: f64 = 1e-3;
/// With the cards shown, a single move can't speak louder than this.
const LEAST_SHOWN: f64 = 0.02;
/// Between the numbers of a line and the models fitted to the player.
const FITTED: &str = " fitted=";
/// Before the blinds of price that were used, if a trial keeps them apart.
const USED: &str = " used=";
/// Before what is in the clean purse, if a trial keeps one.
const CLEAN: &str = " clean=";
/// Before what our second file says of it.
const ALSO: &str = " also=";
/// Before what the files of strong strangers say of it.
const STRANGE: &str = " strange=";
/// Before how surprised each kind was by the player ([`crate::surprise`]), if a trial asks for it.
const SURPRISED: &str = " surprised=";
/// Before how often the player stood before a bet after the flop, and how often he gave up there, if a trial asks for it.
const GIVES_UP: &str = " gives-up=";
/// Before what the player has been through at the table.
const PAST: &str = " past=";

/// The notes on one player.
#[derive(Clone, Debug, PartialEq)]
pub struct Notes {
    /// By kind, then by model: the logarithm of the chance of all it was seen doing.
    pub(crate) models: Vec<Vec<f64>>,
    /// The same for our own file.
    pub(crate) file: f64,
    /// Only with a second file ([`crate::second`]), which may play for one of us too: the same if that file played every hand, and if either of our files
    /// did with one half in each hand.
    pub(crate) also: Option<[f64; 2]>,
    /// By file of a strong stranger ([`crate::agent::Council::with_strangers`]): the same if that file played every hand. Whom one of them explains isn't called weak either.
    pub(crate) strange: Vec<f64>,
    /// How sure it is that the player isn't like us, where no hand may say more than so much
    /// ([`Notes::add_capped`]): the logarithm of the odds.
    pub(crate) sure: f64,
    /// What it has paid and we haven't used yet, in big blinds ([`crate::account`]); 0 without `pays=`.
    pub(crate) paid: f64,
    /// With [`crate::agent::Trial::now`]: the blinds of price used on the player, each counted once and not once for every possible council, and not yet
    /// taken off `paid` ([`Notes::left`]). Otherwise 0.
    pub(crate) used: f64,
    /// With [`crate::agent::Trial::clean`]: what is left in the clean purse, which only the door of a council that is told that it sits alone uses. Otherwise 0.
    pub(crate) clean: f64,
    /// Models fitted to the player, if a trial asks for them ([`crate::fitted`]).
    pub(crate) tailor: Option<Box<Tailor>>,
    /// Hands of the session, if a trial counts them. Not in [`Notes::line`]: a line of a file says the hands itself ([`crate::strategy::Frozen::line`]).
    pub(crate) hands: u32,
    /// What the player has been through at the table, for the moods of single people ([`crate::people`]). Kept only if they are asked.
    pub past: Past,
    /// How surprised each kind was by the player, if a trial asks for it ([`crate::surprise`]).
    pub(crate) surprises: Option<Box<Surprises>>,
    /// How often the player stood before a bet or a raise after the flop, and how often he gave up there, if a trial asks for it ([`crate::push::Against::Stays`]).
    pub(crate) gives_up: Option<[u32; 2]>,
    /// Nobody sits there ([`Notes::on_nobody`]). Not in [`Notes::line`]: nobody writes down what is known of an empty chair.
    pub(crate) nobody: bool,
}

impl Notes {
    pub fn new(library: &[Vec<Model>]) -> Notes {
        Notes {
            models: library.iter().map(|kind| vec![0.0; kind.len()]).collect(),
            file: 0.0,
            also: None,
            strange: vec![],
            sure: 0.0,
            paid: 0.0,
            used: 0.0,
            clean: 0.0,
            tailor: None,
            hands: 0,
            past: Past::default(),
            surprises: None,
            gives_up: None,
            nobody: false,
        }
    }

    /// What is known of an empty chair ([`arena::View::is_empty_chair`]). It is not the same as knowing nothing: a player we know nothing of may be one of us,
    /// who shares what the others give, and a hand in which such a player still is waits for the notes. An empty chair is neither.
    pub fn on_nobody(library: &[Vec<Model>]) -> Notes {
        Notes { nobody: true, ..Notes::new(library) }
    }

    /// With `credit` big blinds in the account.
    pub fn with_credit(self, credit: f64) -> Notes {
        Notes { paid: credit, ..self }
    }

    /// As one line, and back. First the numbers every council has, then the account, only if there is something in it, what a second file says, if there is one, and then what
    /// the player has been through, only if single people are asked, and the models fitted to the player, only if there are any: about 15 KB with twelve
    /// of each of the four kinds.
    pub fn line(&self) -> String {
        let paid = Some(&self.paid).filter(|&&x| x != 0.0);
        let all = [&self.sure, &self.file].into_iter().chain(self.models.iter().flatten()).chain(paid);
        let numbers = all.map(|x| format!("{x:?}")).collect::<Vec<_>>().join(" ");
        let also = self.also.map_or(String::new(), |x| format!("{ALSO}{:?},{:?}", x[0], x[1]));
        let strange = if self.strange.is_empty() { String::new() } else { format!("{STRANGE}{}", self.strange.iter().map(|x| format!("{x:?}")).collect::<Vec<_>>().join(",")) };
        let past = if self.past == Past::default() { String::new() } else { format!("{PAST}{}", self.past.words()) };
        let fitted = self.tailor.as_ref().map_or(String::new(), |x| format!("{FITTED}{}", x.words()));
        let used = if self.used == 0.0 { String::new() } else { format!("{USED}{:?}", self.used) };
        let clean = if self.clean == 0.0 { String::new() } else { format!("{CLEAN}{:?}", self.clean) };
        let surprised = self.surprises.as_ref().map_or(String::new(), |x| format!("{SURPRISED}{}", x.words()));
        let gives_up = self.gives_up.map_or(String::new(), |[met, gave_up]| format!("{GIVES_UP}{met},{gave_up}"));
        numbers + &used + &clean + &also + &strange + &surprised + &gives_up + &past + &fitted
    }

    /// What the line says. The notes that a council would have at the table are [`crate::agent::Council::recall`]'s.
    pub fn of_line(line: &str, library: &[Vec<Model>]) -> Result<Notes, String> {
        let (line, fitted) = line.split_once(FITTED).map_or((line, None), |(line, x)| (line, Some(x)));
        let (line, past) = line.split_once(PAST).map_or((line, None), |(line, x)| (line, Some(x)));
        let (line, gives_up) = line.split_once(GIVES_UP).map_or((line, None), |(line, x)| (line, Some(x)));
        let (line, surprised) = line.split_once(SURPRISED).map_or((line, None), |(line, x)| (line, Some(x)));
        let (line, strange) = line.split_once(STRANGE).map_or((line, None), |(line, x)| (line, Some(x)));
        let (line, also) = line.split_once(ALSO).map_or((line, None), |(line, x)| (line, Some(x)));
        let (line, clean) = line.split_once(CLEAN).map_or((line, None), |(line, x)| (line, Some(x)));
        let (line, used) = line.split_once(USED).map_or((line, None), |(line, x)| (line, Some(x)));
        let numbers: Result<Vec<f64>, _> = line.split_whitespace().map(str::parse).collect();
        let numbers = numbers.map_err(|e| format!("notes: {e}"))?;
        let mut notes = Notes::new(library);
        let places = notes.models.iter().map(|x| x.len()).sum::<usize>() + 2;
        if numbers.len() != places && numbers.len() != places + 1 {
            return Err(format!("notes on {} models, the council has {}", numbers.len().saturating_sub(2), places - 2));
        }
        (notes.sure, notes.file) = (numbers[0], numbers[1]);
        notes.models.iter_mut().flatten().zip(&numbers[2..]).for_each(|(x, &n)| *x = n);
        notes.paid = numbers.get(places).copied().unwrap_or(0.0);
        notes.used = used.map_or(Ok(0.0), |x| x.trim().parse()).map_err(|e| format!("notes: used: {e}"))?;
        notes.clean = clean.map_or(Ok(0.0), |x| x.trim().parse()).map_err(|e| format!("notes: clean: {e}"))?;
        let two = |x: &str| x.split_once(',').and_then(|(a, b)| Some([a.trim().parse().ok()?, b.trim().parse().ok()?]));
        notes.also = also.map(|x| two(x).ok_or("notes: not what a second file says")).transpose()?;
        let all: Result<Vec<f64>, _> = strange.map_or(Ok(vec![]), |x| x.split(',').map(|x| x.trim().parse()).collect());
        notes.strange = all.map_err(|e| format!("notes: strange: {e}"))?;
        notes.past = past.map_or(Some(Past::default()), Past::of_words).ok_or("notes: not what somebody has been through")?;
        let of_kinds = |x: &str| Surprises::of_words(x).filter(|x| x.0.len() == library.len()).map(Box::new).ok_or("notes: not how surprised each kind was");
        notes.surprises = surprised.map(of_kinds).transpose()?;
        let counts = |x: &str| x.split_once(',').and_then(|(a, b)| Some([a.trim().parse().ok()?, b.trim().parse().ok()?]));
        notes.gives_up = gives_up.map(|x| counts(x).ok_or("notes: not how often somebody gives up")).transpose()?;
        notes.tailor = fitted.map(|x| Tailor::of_words(x, library)).transpose()?.map(Box::new);
        Ok(notes)
    }

    /// By kind, then by model: the logarithm of the chance that it gave to all the player was seen doing.
    pub fn foretold(&self) -> &[Vec<f64>] {
        &self.models
    }

    /// What the player has paid and we haven't used yet, in big blinds.
    pub fn paid(&self) -> f64 {
        self.paid
    }

    /// The same where the price used is kept apart and counts `times`: once for every council that may share what the player gives ([`crate::agent::Council::times`]).
    pub fn left(&self, times: f64) -> f64 {
        self.paid - times * self.used
    }

    /// What is left in the clean purse ([`crate::agent::Trial::clean`]).
    pub fn clean(&self) -> f64 {
        self.clean
    }

    /// The clean purse after a hand that cost it `cost` and in which the player gave `gave` that counts there. Never below 0, unless it may have `debts`.
    pub fn settle_clean(&mut self, cost: f64, gave: f64, debts: bool) {
        let after = self.clean - cost + gave;
        self.clean = if debts { after } else { after.max(0.0) };
    }

    /// Whether the account covers a hand at `price`.
    pub fn covers(&self, price: f64) -> bool {
        self.paid >= price
    }

    /// The hand is over at `s`: what `seat` won or lost in it, and whether it entered the pot. Everybody at the table can see both.
    pub fn lived(&mut self, s: &State, seat: usize) {
        let net = s.payouts(&EvalRanker).map_or(0, |x| x[seat]);
        self.past.add(net as f32 / s.big_blind().max(1) as f32, entered(s.history(), seat));
    }

    /// The hand is over: takes off what it cost and adds what the player gave away in it. The account never goes below 0.
    pub fn settle(&mut self, cost: f64, gave: f64) {
        self.paid = (self.paid - cost + gave).max(0.0);
    }

    /// The same for an account that may go below 0 ([`crate::agent::Trial::debts`]): then bad luck in what is booked isn't forgotten either.
    pub fn settle_with_debts(&mut self, cost: f64, gave: f64) {
        self.paid += gave - cost;
    }

    /// The same with the price kept apart ([`crate::agent::Trial::now`]): `price` was used on the player, and as far as we know now what was used counts
    /// `times`: once for every council that may share what the player gives, or [`crate::agent::Trial::own`]. Bad luck in what is booked takes the account no
    /// lower than 0, or even that with `debts`. An account that is below 0 because there turned out to be more possible councils than we had counted isn't
    /// lifted.
    pub fn settle_apart(&mut self, price: f64, gave: f64, times: f64, debts: bool) {
        self.settle_lent(price, gave, times, 0.0, debts)
    }

    /// The same where `kept` of the credit is kept back as far as we know now ([`crate::agent::Trial::lent`]): the account is empty that much earlier.
    pub fn settle_lent(&mut self, price: f64, gave: f64, times: f64, kept: f64, debts: bool) {
        self.used += price;
        let after = self.paid + gave;
        self.paid = if gave >= 0.0 || debts { after } else { after.max(self.paid.min(times * self.used + kept)) };
    }

    /// How much each model of a kind counts: 1 for the one that fits best.
    pub fn weights(&self, kind: usize) -> Vec<f64> {
        let best = self.models[kind].iter().copied().fold(f64::MIN, f64::max);
        self.models[kind].iter().map(|x| (x - best).exp()).collect()
    }

    /// How far the player is from the kind that fits best: the least over the kinds of the bits lost above what the kind itself expected, by the moves and the hands turned up,
    /// added up hand by hand and never below 0 ([`crate::surprise::Surprise::far`]). `None` unless a trial asks for it ([`crate::agent::Trial::fits`], `log=on`).
    pub fn least_surprise(&self) -> Option<f64> {
        self.surprises.as_ref()?.0.iter().map(|x| x.far).reduce(f64::min)
    }

    /// How much better a kind foretold the player than our own file did, before this hand.
    pub fn odds(&self, kind: usize) -> f64 {
        self.log_odds(kind).exp()
    }

    fn log_odds(&self, kind: usize) -> f64 {
        let models = &self.models[kind];
        let best = models.iter().copied().fold(f64::MIN, f64::max);
        let mean = models.iter().map(|x| (x - best).exp()).sum::<f64>() / models.len() as f64;
        mean.ln() + best - self.like_us([1.0; 2], &[])
    }

    /// The logarithm of the chance of all the player was seen doing if it is one of us: by the guess that explains it best. Without a second file there is one
    /// guess, our file. With one there are three, each at its full weight, so that nobody is unlike us whom any of them explains.
    /// The files of strong strangers are further guesses: whom one of them explains isn't one of us, but not weak either, and the council leaves him alone in the same way.
    /// `now`: what both files say of a hand that isn't over yet, as chances, and `strange` what each stranger's file says of it (nothing: 1).
    fn like_us(&self, now: [f64; 2], strange: &[f64]) -> f64 {
        let file = self.file + now[0].ln();
        let ours = self.also.map_or(file, |[second, either]| file.max(second + now[1].ln()).max(either + ((now[0] + now[1]) / 2.0).ln()));
        self.strange.iter().enumerate().fold(ours, |best, (k, x)| best.max(x + strange.get(k).copied().unwrap_or(1.0).ln()))
    }

    /// How likely one of us, or a strong stranger, was to act as the player did in the hand being played, beside all that was seen before: `now` as our two files say, and
    /// `strange` as each stranger's file does.
    pub(crate) fn as_us(&self, now: [f64; 2], strange: &[f64]) -> f64 {
        (self.like_us(now, strange) - self.like_us([1.0; 2], &[])).exp()
    }

    /// The logarithm of the odds that the player isn't like our file, all kinds together. `now` is what
    /// each kind says of a hand that isn't over yet, the logarithm of how much better than our file.
    pub fn unlike_us(&self, now: impl IntoIterator<Item = f64>) -> f64 {
        let all: Vec<f64> = now.into_iter().enumerate().map(|(kind, now)| self.log_odds(kind) + now).collect();
        let best = all.iter().copied().fold(f64::NEG_INFINITY, f64::max);
        if best == f64::NEG_INFINITY {
            return best;
        }
        best + (all.iter().map(|x| (x - best).exp()).sum::<f64>() / all.len() as f64).ln()
    }

    /// How far the notes lean to "not like us", by all hands before this one: the logarithm of the odds, all kinds of model counted alike. 0 if nothing is known.
    pub fn leaning(&self) -> f64 {
        self.before()
    }

    /// The hands they hold, if the council counts them.
    pub fn hands(&self) -> u32 {
        self.hands
    }

    /// Whether they are on an empty chair.
    pub fn is_on_nobody(&self) -> bool {
        self.nobody
    }

    fn before(&self) -> f64 {
        self.unlike_us(self.models.iter().map(|_| 0.0))
    }

    /// How sure it is that the player isn't like us, the hand being played included, where no hand
    /// may say more than `loudest`. What it says for "like us" isn't bounded.
    pub fn capped(&self, now: impl IntoIterator<Item = f64>, loudest: f64) -> f64 {
        self.sure + (self.unlike_us(now) - self.before()).min(loudest)
    }

    /// [`Notes::add`], and no hand may say more than `loudest` for "not like us".
    #[allow(clippy::too_many_arguments)]
    pub fn add_capped(&mut self, library: &[Vec<Model>], reading: &Reading, s: &State, us: usize, seat: usize, up: bool, loudest: f64) {
        let before = self.before();
        self.add(library, reading, s, us, seat, up);
        self.sure += (self.before() - before).min(loudest);
    }

    /// The hand is over at `s`: fits models to `seat` anew, whose cards count if they were turned `up` ([`Tailor::add`]).
    #[allow(clippy::too_many_arguments)]
    pub(crate) fn fit(&mut self, library: &[Vec<Model>], who: &[Vec<usize>], way: &Way, s: &State, us: usize, seat: usize, up: bool, moods: &Moods) {
        self.tailor.get_or_insert_default().add(library, who, way, s, us, seat, up, moods);
    }

    /// How well all models of a kind foretold the player, each as likely as the others before anything was seen, as a logarithm.
    pub(crate) fn told(&self, kind: usize) -> f64 {
        self.log_odds(kind) + self.like_us([1.0; 2], &[])
    }

    /// The hand is over at `s`: adds what `seat` did in it. Its cards count only if they were
    /// turned up (`up`); ours tell which hands it can't have held.
    pub fn add(&mut self, library: &[Vec<Model>], reading: &Reading, s: &State, us: usize, seat: usize, up: bool) {
        let seen = &reading.seen[seat];
        if seen.is_empty() {
            return;
        }
        let hand = up.then(|| Starts::get().at(s.hole_cards(seat)));
        let dead = mask(&s.hole_cards(us)) | mask(s.board());
        let out_early = seen.iter().all(|o| o.street == 0);
        for (kind, notes) in library.iter().zip(&mut self.models) {
            for (model, note) in kind.iter().zip(notes) {
                let chance = match hand {
                    Some(i) => seen.iter().map(|o| model.chance(&reading.boards, o, i).max(LEAST_SHOWN)).product(),
                    None if out_early => likely_before(model, seen),
                    None => range(model, &reading.boards, seen, dead).1,
                };
                *note += chance.max(LEAST_HAND).ln();
            }
        }
        self.file += reading.as_copy(hand, seat, dead).max(LEAST_HAND).ln();
    }

    /// The hand is over at `s`, before it is added: how surprised each kind was by what `seat` did in it. `asked`: by kind, the models it would have been asked by.
    pub(crate) fn surprise(&mut self, library: &[Vec<Model>], asked: &[Vec<(usize, f64)>], reading: &Reading, s: &State, us: usize, seat: usize, up: bool) {
        let shown = up.then(|| Starts::get().at(s.hole_cards(seat)));
        let dead = mask(&s.hole_cards(us)) | mask(s.board());
        let all = self.surprises.get_or_insert_with(|| Box::new(Surprises(vec![Surprise::default(); library.len()])));
        for ((sum, models), asked) in all.0.iter_mut().zip(library).zip(asked) {
            sum.add(asked.iter().map(|&(i, weight)| (&models[i], weight)), &reading.boards, &reading.seen[seat], dead, shown);
        }
    }

    /// The hand is over: how often `seat` stood before a bet or a raise after the flop in it, and whether he gave up.
    pub(crate) fn stood(&mut self, reading: &Reading, seat: usize) {
        let [met, gave_up] = self.gives_up.get_or_insert_default();
        for x in reading.seen[seat].iter().filter(|x| x.street > 0 && !x.facts.free()) {
            *met += 1;
            *gave_up += (x.did == Did::Fold) as u32;
        }
    }

    /// The hand is over at `s`: how likely each stranger's file was to act as `seat` did in it, counted as our own file is. `by`: a reading of the hand by each.
    pub(crate) fn add_strangers(&mut self, by: &[Reading], s: &State, us: usize, seat: usize, up: bool) {
        let hand = up.then(|| Starts::get().at(s.hole_cards(seat)));
        let dead = mask(&s.hole_cards(us)) | mask(s.board());
        for (sum, by) in self.strange.iter_mut().zip(by).filter(|x| !x.1.seen[seat].is_empty()) {
            *sum += by.as_copy(hand, seat, dead).max(LEAST_HAND).ln();
        }
    }

    /// The hand is over at `s`: what `seat` did in it if our second file may have played it ([`crate::second`]). Both readings have followed the hand, the
    /// first by our file, the other by the second.
    pub(crate) fn add_second(&mut self, by: [&Reading; 2], s: &State, us: usize, seat: usize, up: bool) {
        let Some(also) = self.also.as_mut().filter(|_| !by[0].seen[seat].is_empty()) else { return };
        let hand = up.then(|| Starts::get().at(s.hole_cards(seat)));
        let dead = mask(&s.hole_cards(us)) | mask(s.board());
        let [file, second] = by.map(|x| x.as_copy(hand, seat, dead));
        also[0] += second.max(LEAST_HAND).ln();
        also[1] += ((file + second) / 2.0).max(LEAST_HAND).ln();
    }
}
