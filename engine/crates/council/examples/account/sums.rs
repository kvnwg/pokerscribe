//! What somebody wins who knows our councils and plans a whole session around their accounts, on paper: the sums of `docs/research/runs/council/planner/read.py modes`,
//! for a machine without numpy. `tests/account.rs` holds the two together.
//!
//! He pays like one of the payers (whose sessions `planner` wrote down) and strikes when it pays. There are up to two ways to strike out of one account: at open councils,
//! where a hand costs five times P, and at a second file that plays alone, where it costs five times c. All figures are big blinds a hand, unless they say bb/100.

use rayon::prelude::*;

/// Shares of 1.96 errors that push the attacker's way: the open hand, the second file, and what the second and the third payer cost. The highest value of the best plan over
/// these is its upper 95% bound (`read.py`, `PUSH`).
const PUSH: [[f64; 4]; 7] = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.71, 0.71, 0.0, 0.0], [0.92, 0.0, 0.0, 0.38], [0.71, 0.0, 0.0, 0.71], [0.8, 0.5, 0.0, 0.33], [0.0, 0.92, 0.38, 0.0]];
const Z95: f64 = 1.96;
/// The account is followed up to so many blinds.
const MOST: f64 = 40.0;
/// Prices are looked for in whole cents, P and c, up to these.
const DEAREST: (u32, u32) = (50, 15);

/// What a strike wins a hand, and what it books its player on top, each with its error.
#[derive(Clone, Copy, Debug, Default)]
pub struct Strike {
    pub wins: f64,
    pub error: f64,
    pub books: f64,
    pub doubt: f64,
}

/// A way of paying: what it costs a hand against the first payer, with its error, and what each hand of each session is booked.
pub struct Payer {
    cost: (f64, f64),
    booked: Vec<Vec<f64>>,
    /// How likely a hand is booked how many steps: the lowest number of steps, and the chances from there.
    steps: (i64, Vec<f64>),
}

/// How the account is used: open hands before the others, only those, only the second file, or that one in the last 30 hands.
#[derive(Clone, Copy, Debug)]
pub enum How {
    OpenFirst,
    OnlyOpen,
    OnlySecond,
    SecondAtTheEnd,
}

pub struct Account {
    pub payers: Vec<Payer>,
    pub credit: f64,
    pub hands: usize,
    step: f64,
}

/// A form's bound at a pair of prices, bb/100: with full freedom in the middle, the worst fixed plan in the middle, and the highest upper 95% bound of any plan.
#[derive(Clone, Copy, Debug)]
pub struct Bound {
    pub middle: f64,
    pub fixed: f64,
    pub bound: f64,
}

/// What prices are held to against one attacker of the open councils, bb/100: the best plan in the middle, and its upper bound.
#[derive(Clone, Copy, Debug)]
pub struct Bar {
    pub middle: f64,
    pub bound: f64,
}

fn mean(x: &[f64]) -> f64 {
    x.iter().sum::<f64>() / x.len() as f64
}

impl Account {
    /// `payers`: by session what each hand won and what it was booked. The first one pays nothing on purpose; the others' cost is counted against it, session by session.
    pub fn new(payers: Vec<Vec<Vec<(f64, f64)>>>, credit: f64, step: f64) -> Account {
        let hands = payers[0][0].len();
        assert_eq!(payers.len(), 3, "three payers, the first one pays nothing on purpose");
        assert!(payers.iter().all(|x| x.len() == payers[0].len() && x.iter().all(|s| s.len() == hands)), "every payer plays the same sessions");
        let won = |x: &Vec<(f64, f64)>| x.iter().map(|h| h.0).sum::<f64>() / hands as f64;
        let free: Vec<f64> = payers[0].iter().map(won).collect();
        let payers = payers.into_iter().map(|sessions| {
            let gave: Vec<f64> = sessions.iter().zip(&free).map(|(x, f)| f - won(x)).collect();
            let (m, n) = (mean(&gave), gave.len() as f64);
            let error = (gave.iter().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt();
            let booked: Vec<Vec<f64>> = sessions.iter().map(|x| x.iter().map(|h| h.1).collect()).collect();
            let steps = in_steps(booked.iter().flatten().copied(), step);
            Payer { cost: (m, error), booked, steps }
        });
        let account = Account { payers: payers.collect(), credit, hands, step };
        account.steps_of(credit);
        account
    }

    /// An amount in steps. One that lies between two steps would be charged wrongly without a word, so it is refused.
    fn steps_of(&self, amount: f64) -> usize {
        let steps = amount / self.step;
        assert!((steps - steps.round()).abs() < 1e-6, "{amount} isn't a whole number of steps of {}", self.step);
        steps.round() as usize
    }

    /// The share of a session's hands in each way, if the gate is always open. `whole` and `small`: what a hand costs, less what the strike itself books.
    pub fn uses(&self, payer: &Payer, prices: (f64, f64), books: (f64, f64), how: How) -> (f64, f64) {
        let (whole, small) = prices;
        let (mut opens, mut seconds) = (0usize, 0usize);
        for session in &payer.booked {
            let mut account = self.credit;
            for (h, gave) in session.iter().enumerate() {
                let left = self.hands - h;
                let (open, second) = match how {
                    How::OpenFirst => (account >= whole, account >= small),
                    How::OnlyOpen => (account >= whole, false),
                    How::OnlySecond => (false, account >= small),
                    How::SecondAtTheEnd => (account >= whole, account >= small && left <= 30),
                };
                let second = second && !open;
                opens += usize::from(open);
                seconds += usize::from(second);
                let costs = if open { whole - books.0 } else if second { small - books.1 } else { 0.0 };
                account = (account - costs + gave).max(0.0);
            }
        }
        let all = (payer.booked.len() * self.hands) as f64;
        (opens as f64 / all, seconds as f64 / all)
    }

    /// The highest upper bound of the fixed plans, and the highest of them in the middle.
    fn plans(&self, prices: (f64, f64), open: Strike, second: Strike) -> (f64, f64) {
        let mut top = (f64::NEG_INFINITY, f64::NEG_INFINITY);
        for payer in &self.payers {
            for how in [How::OpenFirst, How::OnlyOpen, How::OnlySecond, How::SecondAtTheEnd] {
                let (o, s) = self.uses(payer, prices, (open.books, second.books), how);
                let middle = o * open.wins + s * second.wins - payer.cost.0;
                let error = ((o * open.error).powi(2) + (s * second.error).powi(2) + payer.cost.1.powi(2)).sqrt();
                top = (top.0.max(100.0 * (middle + Z95 * error)), top.1.max(100.0 * middle));
            }
        }
        top
    }

    /// The best plan with full freedom, bb/100: at every hand the best way of paying and the best way of striking, or none, given the account and the hands left.
    pub fn free(&self, prices: (f64, f64), open: Strike, second: Strike, push: [f64; 4]) -> f64 {
        let size = (MOST / self.step).round() as usize + 1;
        let cheaper = [0.0, Z95 * push[2] * self.payers[1].cost.1, Z95 * push[3] * self.payers[2].cost.1];
        // Each way: what it wins, what it takes in steps (a price above any account is never paid), and what it books on top.
        let mut ways = vec![(0.0, 0, 0.0)];
        for (price, strike, share) in [(prices.0, open, push[0]), (prices.1, second, push[1])] {
            if price <= MOST {
                ways.push((strike.wins + Z95 * share * strike.error, self.steps_of(price), strike.books));
            }
        }
        let mut tops: Vec<f64> = Vec::new();
        ways.iter().for_each(|w| if !tops.contains(&w.2) { tops.push(w.2) });
        // By payer and by what is booked on top: the chances of each number of steps, with everything that empties or fills the account in one place.
        let chances: Vec<Vec<Vec<(usize, f64)>>> = self.payers.iter().map(|p| tops.iter().map(|&more| gathered(&shifted(&p.steps, more, self.step), size)).collect()).collect();
        let (mut value, mut wide, mut after) = (vec![0.0; size], vec![0.0; 3 * size], vec![0.0; size]);
        for _ in 0..self.hands {
            wide[..size].fill(value[0]);
            wide[size..2 * size].copy_from_slice(&value);
            wide[2 * size..].fill(value[size - 1]);
            let mut best = vec![f64::NEG_INFINITY; size];
            for (k, payer) in self.payers.iter().enumerate() {
                for (t, more) in tops.iter().enumerate() {
                    after.fill(0.0);
                    for &(from, chance) in &chances[k][t] {
                        for (a, v) in after.iter_mut().zip(&wide[from..from + size]) {
                            *a += chance * v;
                        }
                    }
                    for (gain, takes, _) in ways.iter().filter(|w| w.2 == *more) {
                        let gain = cheaper[k] - payer.cost.0 + gain;
                        for (b, a) in best[*takes..].iter_mut().zip(&after) {
                            *b = b.max(gain + a);
                        }
                    }
                }
            }
            value = best;
        }
        100.0 * value[self.steps_of(self.credit)] / self.hands as f64
    }

    /// The upper 95% bound at a pair of prices (blinds a hand for each of five councils). No `c`: there is no second file.
    pub fn bound(&self, whole: f64, small: Option<f64>, open: Strike, second: Strike) -> Bound {
        let prices = (5.0 * whole, small.map_or(f64::INFINITY, |c| 5.0 * c));
        let fixed = self.plans(prices, open, second);
        let middle = self.free(prices, open, second, [0.0; 4]);
        let pushed = PUSH.par_iter().map(|&push| self.free(prices, open, second, push)).reduce(|| f64::NEG_INFINITY, f64::max);
        let top = fixed.0.max(pushed);
        // The errors of what a strike books are independent of the others, so they add as squares.
        let far = |open: Strike, second: Strike| (self.free(prices, open, second, [0.0; 4]) - middle).max(0.0).powi(2);
        let mut more = 0.0;
        if open.doubt > 0.0 {
            more += far(Strike { books: open.books + Z95 * open.doubt, ..open }, second);
        }
        if second.doubt > 0.0 && small.is_some() {
            more += far(open, Strike { books: second.books + Z95 * second.doubt, ..second });
        }
        let bound = if more > 0.0 { middle + ((top - middle).max(0.0).powi(2) + more).sqrt() } else { top };
        Bound { middle, fixed: fixed.1, bound }
    }

    /// Is nothing at this pair above the bars, whichever attackers come? One may strike at the open councils, held to a bar of its own, and another at the second file.
    pub fn holds(&self, whole: f64, small: Option<f64>, opens: &[(Strike, Bar)], seconds: &[Strike]) -> bool {
        let prices = (5.0 * whole, small.map_or(f64::INFINITY, |c| 5.0 * c));
        let pairs: Vec<((Strike, Bar), Strike)> = opens.iter().flat_map(|&o| seconds.iter().map(move |&s| (o, s))).collect();
        // The cheap sums first: most pairs fail there.
        pairs.par_iter().all(|&((o, bar), s)| self.plans(prices, o, s).0 <= bar.bound)
            && pairs.par_iter().all(|&((o, bar), s)| self.free(prices, o, s, [0.0; 4]) <= bar.middle.min(bar.bound))
            && pairs.par_iter().all(|&((o, bar), s)| self.bound(whole, small, o, s).bound <= bar.bound)
    }

    /// The lowest pair, as the lab picks it (`docs/research/runs/council/two_files/PLAN.md`): first the lowest P in whole cents, from `from` on, for which any c up to P holds,
    /// then the lowest c in whole cents. Without attackers of a second file only P is looked for. The bound falls with either price, so both are found by halving.
    pub fn lowest(&self, from: u32, opens: &[(Strike, Bar)], seconds: &[Strike]) -> Option<(f64, Option<f64>)> {
        let price = |cents: u32| f64::from(cents) / 100.0;
        if seconds.is_empty() {
            let none = [Strike::default()];
            return first(from, DEAREST.0, |cents| self.holds(price(cents), None, opens, &none)).map(|cents| (price(cents), None));
        }
        let whole = first(from, DEAREST.0, |cents| self.holds(price(cents), Some(price(cents.min(DEAREST.1))), opens, seconds))?;
        let small = first(1, whole.min(DEAREST.1), |cents| self.holds(price(whole), Some(price(cents)), opens, seconds))?;
        Some((price(whole), Some(price(small))))
    }
}

/// Those that no other one beats in all four figures. Whoever is beaten there can't set a bound.
pub fn worst(all: &[Strike]) -> Vec<Strike> {
    let beats = |a: &Strike, b: &Strike| a.wins >= b.wins && a.error >= b.error && a.books >= b.books && a.doubt >= b.doubt;
    let equal = |a: &Strike, b: &Strike| beats(a, b) && beats(b, a);
    all.iter().enumerate().filter(|(k, x)| !all.iter().enumerate().any(|(j, y)| j != *k && beats(y, x) && (!equal(y, x) || j < *k))).map(|x| *x.1).collect()
}

/// The first number of a row that holds, if all after it hold too.
fn first(low: u32, high: u32, holds: impl Fn(u32) -> bool) -> Option<u32> {
    let (mut low, mut end) = (low, high + 1);
    while low < end {
        let at = (low + end) / 2;
        if holds(at) {
            end = at;
        } else {
            low = at + 1;
        }
    }
    (low <= high).then_some(low)
}

/// How likely a hand is booked how many steps, drawn up or down so that the mean stays: the lowest number of steps, and the chances from there.
fn in_steps(booked: impl Iterator<Item = f64> + Clone, step: f64) -> (i64, Vec<f64>) {
    let down = |x: f64| (x / step).floor();
    let (mut low, mut high, mut n) = (i64::MAX, i64::MIN, 0usize);
    for x in booked.clone() {
        let d = down(x) as i64;
        (low, high, n) = (low.min(d), high.max(d), n + 1);
    }
    let mut chance = vec![0.0; (high - low) as usize + 2];
    for x in booked {
        let (d, part) = (down(x), x / step - down(x));
        let at = (d as i64 - low) as usize;
        chance[at] += (1.0 - part) / n as f64;
        chance[at + 1] += part / n as f64;
    }
    (low, chance)
}

/// The same chances where every hand books `more` on top.
fn shifted((first, chance): &(i64, Vec<f64>), more: f64, step: f64) -> (i64, Vec<f64>) {
    if more == 0.0 {
        return (*first, chance.clone());
    }
    let down = (more / step + 1e-9).floor();
    let part = (more / step - down).max(0.0);
    let mut out = vec![0.0; chance.len() + 1];
    for (k, x) in chance.iter().enumerate() {
        out[k] += (1.0 - part) * x;
        out[k + 1] += part * x;
    }
    (first + down as i64, out)
}

/// Where in an array of three accounts' length (empty, itself, full) the account lies after so many steps, and how likely. Zeros are left out.
fn gathered((first, chance): &(i64, Vec<f64>), size: usize) -> Vec<(usize, f64)> {
    let n = size as i64;
    let mut out: Vec<(usize, f64)> = Vec::new();
    for (k, &x) in chance.iter().enumerate().filter(|(_, x)| **x > 0.0) {
        let at = (first + k as i64).clamp(-n, n) + n;
        match out.last_mut() {
            Some(last) if last.0 == at as usize => last.1 += x,
            _ => out.push((at as usize, x)),
        }
    }
    out
}
