//! How a gut player thinks.
//!
//! At every decision three questions are asked, in this order:
//!
//! 1. *How do I feel about my hand?* ([`Gut::hope`]) Before the flop: how much the cards please.
//!    After it: a few hands the other could hold are pictured, the cards to come are imagined, and
//!    the wins are counted. The pictures stay for the hand. A bet changes some of them.
//! 2. *How would each choice end, and how would that feel?* ([`Gut::choose`]) Winning and losing are
//!    felt from where the evening stands, with everything already put in this hand.
//! 3. *What feels best?* With some wobble.
//!
//! The mood comes from the player's own chips and cards alone. No player number is ever read
//! except to know that there is an evening at all (a session): in a match of single hands every
//! hand starts in a neutral mood.

use arena::ranker::to_eval;
use arena::{Player, View};
use eval::Hand;
use nlhe::{Action, Card, Chips, Rng, Street};

use crate::traits::{unit, Likes, Traits};

/// The most hands anybody pictures, and how many times they imagine the cards to come for each.
const MOST: usize = 8;
const RUNS: usize = 3;
/// A loss of this many big blinds stings, for this many hands.
const BIG_LOSS: f64 = 20.0;
const STING_HANDS: f64 = 12.0;

/// How the evening goes.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Evening {
    /// The result so far, in big blinds.
    pub result: f64,
    /// 1 right after a big loss, down to 0 twelve hands later.
    pub sting: f64,
    /// Hands since the player last put money in by choice.
    pub waiting: f64,
}

/// What is in the player's head during a hand.
#[derive(Clone, Copy, Debug, Default)]
struct Head {
    pictured: [[Card; 2]; MOST],
    count: usize,
    /// How much of the history has been taken in.
    seen: usize,
    /// The best hope of the hand so far.
    best: f64,
    /// Put money in by choice.
    entered: bool,
}

/// A gut player.
#[derive(Clone, Debug)]
pub struct Gut {
    pub traits: Traits,
    pub evening: Evening,
    /// At a session's table; a match of single hands has no evening.
    session: bool,
    head: Head,
}

/// The state of the betting in big blinds, as the player feels it.
struct Money {
    pot: f64,
    owed: f64,
    /// Put in this hand so far.
    mine: f64,
    /// Behind.
    left: f64,
    bet: f64,
    my_bet: f64,
    /// How much of the hand is still to come: 1 before the flop, 0 on the river.
    ahead: f64,
}

impl Gut {
    pub fn new(traits: Traits) -> Gut {
        Gut { traits, evening: Evening::default(), session: false, head: Head::default() }
    }

    /// The feeling of ending `x` big blinds up or down.
    fn feel(&self, x: f64) -> f64 {
        if x >= 0.0 {
            x.powf(self.traits.bend)
        } else {
            -self.traits.hurt * (-x).powf(self.traits.bend)
        }
    }

    /// How likely winning feels, 0 to 1.
    fn hope(&mut self, view: &View<'_>, rng: &mut Rng) -> f64 {
        let (me, n) = (view.seat(), view.num_players());
        let history = view.history();
        if view.street() == Street::Preflop {
            let raises = history.iter().filter(|m| m.seat as usize != me && is_raise(m.action)).count();
            let liked = self.traits.likes.of(view.hole());
            let hope = 0.60 * liked.powf(2.4) + 0.20 * liked.powi(20);
            // Hearing a raise: he must have something too.
            let hope = hope * (1.0 - 0.12 * self.traits.hears.max(0.0)).powi(raises as i32);
            self.head.best = self.head.best.max(if liked > 0.95 { hope } else { 0.0 });
            self.head.seen = history.len();
            return hope;
        }
        let board = view.board();
        let board_hand = board.iter().fold(Hand::new(), |h, &c| h.add(to_eval(c)));
        let dead = view.hole().iter().chain(board).fold(0u64, |m, &c| m | 1 << c);
        self.picture(view, dead, rng);
        self.listen(view, board_hand, dead, rng);

        // Imagine the rest of the board against each picture.
        let mine = board_hand.add(to_eval(view.hole()[0])).add(to_eval(view.hole()[1]));
        let to_come = 5 - board.len();
        let runs = if to_come == 0 { 1 } else { RUNS };
        let mut wins = 0.0;
        for theirs in &self.head.pictured[..self.head.count] {
            let used = dead | 1 << theirs[0] | 1 << theirs[1];
            let their = board_hand.add(to_eval(theirs[0])).add(to_eval(theirs[1]));
            for _ in 0..runs {
                let mut result = run_out(mine, their, used, to_come, rng);
                if result < 0.5 && to_come > 0 && unit(rng) < self.traits.wish {
                    result = run_out(mine, their, used, to_come, rng);
                }
                wins += result;
            }
        }
        let now = (wins + 0.3) / ((self.head.count * runs) as f64 + 0.6);
        let others = (0..n).filter(|&s| s != me && !view.is_folded(s)).count();
        let now = now.powf(1.0 + self.traits.crowd * (others as f64 - 1.0));
        // A hope once high doesn't fall at once.
        let hope = now + self.traits.clings * (self.head.best - now).max(0.0);
        self.head.best = self.head.best.max(now);
        hope
    }

    /// Fills the pictures at the first look after the flop, and replaces those that the board has
    /// made impossible.
    fn picture(&mut self, view: &View<'_>, dead: u64, rng: &mut Rng) {
        let me = view.seat();
        let raised = view.history().iter().any(|m| m.street == Street::Preflop && m.seat as usize != me && is_raise(m.action));
        let looks = if raised { 5 } else { 3 };
        let wanted = self.traits.pictures.clamp(1, MOST);
        for i in 0..wanted {
            let fine = i < self.head.count && self.head.pictured[i].iter().all(|&c| dead & (1 << c) == 0);
            if !fine {
                self.head.pictured[i] = playable(dead, looks, rng);
            }
        }
        self.head.count = wanted;
    }

    /// Takes in what the others did since the last look.
    fn listen(&mut self, view: &View<'_>, board: Hand, dead: u64, rng: &mut Rng) {
        let (me, street) = (view.seat(), view.street());
        let history = view.history();
        let mut bets = history[..self.head.seen.min(history.len())].iter().filter(|m| m.street == street && is_raise(m.action)).count();
        let hears = self.traits.hears;
        for m in &history[self.head.seen.min(history.len())..] {
            if m.seat as usize == me || m.street == Street::Preflop {
                continue;
            }
            // How loud it is: a check whispers, a raise shouts, and a bet with no card to come is meant.
            let (loud, better) = match m.action {
                Action::RaiseTo(_) => {
                    if m.street == street {
                        bets += 1;
                    }
                    (if bets >= 2 { 7 } else { 4 } + 2 * (street == Street::River) as usize, hears > 0.0)
                }
                Action::Check if hears > 0.0 => (0, false),
                _ => continue,
            };
            let chance = if loud == 0 { 0.3 * hears } else { hears.abs() };
            for theirs in self.head.pictured[..self.head.count].iter_mut() {
                for _ in 0..loud.max(1) {
                    if unit(rng) < chance {
                        let other = playable(dead, 3, rng);
                        let strong = |h: [Card; 2]| board.add(to_eval(h[0])).add(to_eval(h[1])).eval();
                        if (strong(other) > strong(*theirs)) == better {
                            *theirs = other;
                        }
                    }
                }
            }
        }
        self.head.seen = history.len();
    }

    /// The choice that feels best.
    fn choose(&self, view: &View<'_>, hope: f64, rng: &mut Rng) -> Action {
        let t = &self.traits;
        let bb = view.big_blind() as f64;
        let me = view.seat();
        let street = view.street();
        let preflop = street == Street::Preflop;
        let m = Money {
            pot: view.pot() as f64 / bb,
            owed: view.to_call() as f64 / bb,
            mine: view.committed()[me] as f64 / bb,
            left: view.stacks()[me] as f64 / bb,
            bet: view.max_bet() as f64 / bb,
            my_bet: view.bets()[me] as f64 / bb,
            ahead: [1.0, 0.67, 0.33, 0.0][street.index()],
        };
        let evening = (t.carry * self.evening.result).clamp(-150.0, 150.0);
        let start = evening - m.mine;
        let hope = hope.clamp(0.01, 0.99);

        // Checking or calling.
        let pot = m.pot + m.owed;
        let after = (m.left - m.owed).max(0.0);
        let small = m.owed * m.owed / (m.owed + t.change).max(1e-9);
        let win = self.feel(start + m.pot + (t.dream * pot * m.ahead).min(after));
        let lose = self.feel(start - small - (t.dread * pot * m.ahead).min(after));
        let range = (win - lose).max(1e-6);
        let mut stay = hope;
        // The fun of it, and the wish to see.
        let e = &self.evening;
        let fun = t.itch + t.bored * (e.waiting / 15.0).min(1.0) + t.sting * e.sting;
        let fun = if preflop { fun } else { t.curious * fun };
        let out = if m.owed > 0.0 { (self.feel(start) - lose) / range } else { f64::NEG_INFINITY };
        if m.owed > 0.0 {
            stay += fun;
        }

        // Betting or raising: three sizes come to mind, one is kept.
        let wobble = t.wobble * (1.0 + 0.5 * e.sting);
        let mut raise = None;
        if let Some(range_of) = view.legal().raise {
            let others = (0..view.num_players()).filter(|&s| s != me && !view.is_folded(s));
            let against = others.clone().count() as f64;
            // Nobody thinks of all five.
            let against = 1.0 + 0.5 * (against - 1.0);
            let deepest = others.map(|s| (view.stacks()[s] + view.bets()[s]) as f64 / bb).fold(0.0, f64::max);
            let led = view.history().iter().rfind(|x| is_raise(x.action)).is_some_and(|x| x.seat as usize == me && x.street != street);
            let shy = t.shy[!preflop as usize] - if led { t.fires_on } else { 0.0 } - 0.05 * e.sting;
            let usual = self.usual(view, &m);
            let mut options = [(0.0, 0 as Chips); 3];
            for (option, times) in options.iter_mut().zip([0.7, 1.0, 1.6]) {
                let to = self.round(usual * times, &m, bb, range_of.min_to, range_of.max_to);
                let put = to as f64 / bb - m.my_bet;
                let more = (to as f64 / bb - m.bet).min(deepest - m.bet).max(0.0);
                let share = more / pot.max(0.1);
                let answered = m.bet > 0.0 && !preflop;
                let scared = (t.scares * 1.6 * share / (share + 0.6) * if answered { 0.6 } else { 1.0 }).min(0.95);
                let folds = scared.powf(against);
                // Whoever calls has something, if one thinks of it.
                let called = hope - (0.04 + 0.12 * t.hears.max(0.0)) * (if m.bet > 0.0 { 1.2 - 0.5 * m.ahead } else { 2.0 - 1.3 * m.ahead }) * (share.min(1.5) + if m.bet > 1.0 { if preflop { 1.0 } else { 0.3 } } else { 0.0 });
                let bigger = m.pot + put + more;
                let behind = (m.left - put).max(0.0);
                let won = self.feel(start + m.pot + more + (t.dream * bigger * m.ahead).min(behind));
                let lost = self.feel(start - put - (t.dread * bigger * m.ahead).min(behind));
                let taken = self.feel(start + m.pot);
                let felt = folds * taken + (1.0 - folds) * (called * won + (1.0 - called) * lost);
                *option = ((felt - lose) / range - shy + if preflop { fun } else { 0.0 }, to);
            }
            let kept = pick(&options.map(|o| o.0), wobble, rng);
            raise = Some(options[kept]);
        }
        let felt = [out, stay, raise.map_or(f64::NEG_INFINITY, |r| r.0)];
        match pick(&felt, wobble, rng) {
            0 => Action::Fold,
            1 => view.check_or_call(),
            _ => Action::RaiseTo(raise.expect("only a raise that was thought of is picked").1),
        }
    }

    /// The size that comes to mind first, as this street's total bet in big blinds.
    fn usual(&self, view: &View<'_>, m: &Money) -> f64 {
        let t = &self.traits;
        if view.street() == Street::Preflop && m.bet <= 1.0 {
            let limps = view.history().iter().filter(|x| x.action == Action::Call).count();
            t.open + limps as f64
        } else if m.bet > 0.0 {
            t.again * m.bet
        } else if t.in_blinds {
            t.bet
        } else {
            t.bet * m.pot
        }
    }

    /// A round number people would say, inside the legal range; all in when most of it goes in.
    fn round(&self, to: f64, m: &Money, bb: f64, least: Chips, most: Chips) -> Chips {
        let step = if to < 5.0 { 0.5 } else if to < 20.0 { 1.0 } else { 5.0 };
        let to = (to / step).round() * step;
        if to - m.my_bet >= 0.6 * m.left {
            return most;
        }
        ((to * bb).round() as Chips).clamp(least, most)
    }
}

fn is_raise(action: Action) -> bool {
    matches!(action, Action::RaiseTo(_))
}

/// One of the options, the better it feels the likelier.
fn pick<const N: usize>(felt: &[f64; N], wobble: f64, rng: &mut Rng) -> usize {
    let best = felt.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    let weight = felt.map(|x| ((x - best) / wobble).exp());
    let mut x = unit(rng) * weight.iter().sum::<f64>();
    for (i, w) in weight.iter().enumerate() {
        if x < *w {
            return i;
        }
        x -= w;
    }
    weight.iter().position(|&w| w == 1.0).unwrap_or(0)
}

fn card(used: u64, rng: &mut Rng) -> Card {
    loop {
        let c = ((rng.next_u64() >> 32) * 52) >> 32;
        if used & (1 << c) == 0 {
            return c as Card;
        }
    }
}

/// A hand somebody might play: the best liked of a few.
fn playable(dead: u64, looks: usize, rng: &mut Rng) -> [Card; 2] {
    let common = Likes::common();
    let mut best = ([0; 2], -1.0);
    for _ in 0..looks {
        let a = card(dead, rng);
        let b = card(dead | 1 << a, rng);
        let liked = common.of([a, b]);
        if liked > best.1 {
            best = ([a, b], liked);
        }
    }
    best.0
}

/// 1 when `mine` wins once `to_come` more cards are out, 0.5 for a tie.
fn run_out(mut mine: Hand, mut their: Hand, mut used: u64, to_come: usize, rng: &mut Rng) -> f64 {
    for _ in 0..to_come {
        let c = card(used, rng);
        used |= 1 << c;
        mine = mine.add(to_eval(c));
        their = their.add(to_eval(c));
    }
    match mine.eval().cmp(&their.eval()) {
        std::cmp::Ordering::Greater => 1.0,
        std::cmp::Ordering::Equal => 0.5,
        std::cmp::Ordering::Less => 0.0,
    }
}

impl Player for Gut {
    fn act(&mut self, view: &View<'_>) -> Action {
        let mut rng = view.rng();
        let hope = self.hope(view, &mut rng);
        let action = self.choose(view, hope, &mut rng);
        self.head.entered |= matches!(action, Action::Call | Action::RaiseTo(_));
        action
    }

    fn begin_session(&mut self, _session: u64) {
        self.evening = Evening::default();
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.head = Head::default();
        self.session = view.player_id(view.seat()).is_some();
    }

    fn end_hand(&mut self, view: &View<'_>) {
        // Without a session there is no evening: every hand starts in a neutral mood.
        if !self.session {
            return;
        }
        let e = &mut self.evening;
        let won = view.net().unwrap_or(0) as f64 / view.big_blind() as f64;
        e.result += won;
        e.sting = if won <= -BIG_LOSS { 1.0 } else { (e.sting - 1.0 / STING_HANDS).max(0.0) };
        e.waiting = if self.head.entered { 0.0 } else { e.waiting + 1.0 };
    }
}
