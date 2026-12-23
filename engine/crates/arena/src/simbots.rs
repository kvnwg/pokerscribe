//! The simulator's bots (`tools/simulate.py`, `bot_decide`) in the arena, by name:
//! `sim:STYLE` or `sim:STYLE#N`, N the bot's number in its table (the switcher's phase and the
//! wildcard's style depend on it).
//!
//! The Python is the original, and this is a port of it as it stands: the same seven numbers a
//! style, the same extras for the held-out bots, the same strength, the same sizes, and random
//! numbers drawn at the same places in the same order. `tests/simbots.rs` replays decisions
//! recorded from the Python (at least 1,000 for every style, the draws included) and asks for
//! the same answers; `app/tests/test_simbots_pinned.py` asks the same file of the Python, so
//! neither copy can change alone.
//!
//! What differs, because this engine plays the rules in whole chips and the simulator plays
//! fractions of a chip:
//!
//! - A raise is rounded to a whole chip (a hundredth of a big blind).
//! - **Rounding dust.** The simulator can leave a bot with 200.00000000000003 chips facing a bet
//!   of 200. Told to raise, it then "raises" by the 0.00000000000003, which here is a call.
//!   It is the one decision of 10,583 on which the audit of 23 Dec 2026 found the two copies
//!   apart. The Python keeps it, so that old runs replay to the same numbers.
//! - After an all-in for less than a full raise the simulator lets a player who has already
//!   acted raise again. The rules don't, and neither does this engine: the bot calls.
//!
//! The held-out bots ([`HELD_OUT`]) are here because the port is of the whole file. What they
//! may be played for doesn't change: judging promotions, never tuning (CLAUDE.md).

use std::sync::OnceLock;

use eval::{Category, Hand};
use nlhe::{Action, Card, Chips};

use crate::player::{Agent, Player, View};
use crate::ranker::to_eval;

/// The prefix of the names.
pub const PREFIX: &str = "sim:";

/// vpip, pfr, 3-bet, bet strength, call strength, bluff, aggression (`STYLES`).
pub type Numbers = [f64; 7];

/// How a bot plays: the simulator's formula with these numbers.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Style {
    pub numbers: Numbers,
    /// The station's extra calls (`style == "station"` in the simulator).
    pub station: bool,
    /// A bet's share of the pot when nobody has bet, between these two.
    pub size: (f64, f64),
    /// The chance of checking a very strong hand instead of betting it.
    pub trap: Option<f64>,
    /// The chance of raising a bet with a strong hand; `None`: the aggression.
    pub raise: Option<f64>,
}

impl Style {
    /// A style with these seven numbers and none of the extras.
    pub const fn plain(numbers: Numbers) -> Style {
        Style {
            numbers,
            station: false,
            size: (0.5, 0.9),
            trap: None,
            raise: None,
        }
    }
}

const STATION: Style = Style {
    station: true,
    ..Style::plain([0.50, 0.08, 0.02, 0.80, 0.30, 0.02, 0.15])
};
const MANIAC: Style = Style::plain([0.60, 0.45, 0.20, 0.40, 0.35, 0.50, 0.95]);

/// The tuning tables' styles (the simulator's `STYLES`).
pub const TUNING: [(&str, Style); 6] = [
    ("station", STATION),
    ("nit", Style::plain([0.14, 0.11, 0.03, 0.80, 0.70, 0.03, 0.50])),
    ("tag", Style::plain([0.22, 0.18, 0.06, 0.65, 0.55, 0.12, 0.65])),
    ("lag", Style::plain([0.35, 0.28, 0.10, 0.55, 0.45, 0.30, 0.80])),
    ("maniac", MANIAC),
    ("fish247", Style::plain([0.40, 0.06, 0.01, 0.85, 0.35, 0.02, 0.20])),
];

/// The held-out styles (the simulator's `HELD_OUT`): never tuned on.
pub const HELD_OUT: [&str; 7] = [
    "overbettor",
    "minbettor",
    "trapper",
    "mimic",
    "switcher",
    "regular",
    "wildcard",
];

/// `wildcard(j)` of the simulator for the five bots of a table (Python's
/// `random.Random(1000 + j)`, drawn there and copied here).
const WILDCARDS: [Numbers; 5] = [
    [0.5319990206312989, 0.32020772913385936, 0.05914200297407748, 0.5588367300355654, 0.48716309716033673, 0.2766481959060212, 0.9326472487299178],
    [0.5422250130187842, 0.12751816849278405, 0.05305825953130806, 0.788216683083041, 0.3365096138584457, 0.4531963695668253, 0.7787168452753025],
    [0.3961026557216117, 0.1793355251506667, 0.040768490298136145, 0.4586516877625176, 0.4935831073731318, 0.3205227038264767, 0.6468974655458991],
    [0.38359095309809577, 0.15957164009156605, 0.06426294858246526, 0.6010245702614285, 0.4813438606385191, 0.03244432576552787, 0.41792071501047523],
    [0.343196200254253, 0.26963703699224917, 0.09832260859382469, 0.7118690475904761, 0.503545134179262, 0.11014955200904555, 0.8140974993160008],
];

/// The switcher plays a station for this many hands, then a maniac for as many, and so on.
const SWITCH_EVERY: u64 = 30;

/// The simulator's tables: the five styles of each (`TABLES`), tuning tables first.
pub const TABLES: [(&str, [&str; 5]); 11] = [
    ("mixed", ["station", "nit", "tag", "lag", "maniac"]),
    ("stations", ["station"; 5]),
    ("nits", ["nit"; 5]),
    ("tags", ["tag"; 5]),
    ("lags", ["lag"; 5]),
    ("maniacs", ["maniac"; 5]),
    ("fish247", ["fish247"; 5]),
    ("heldout", ["overbettor", "minbettor", "trapper", "mimic", "switcher"]),
    ("regulars", ["regular"; 5]),
    ("switchers", ["switcher"; 5]),
    ("wildcards", ["wildcard"; 5]),
];

/// How many of [`TABLES`] are tuning tables; the others are held out.
pub const TUNING_TABLES: usize = 7;

/// The five bots of a simulator table, each with its number in it, and whether the table is
/// held out.
pub fn table(name: &str) -> Option<(Vec<Agent>, bool)> {
    let i = TABLES.iter().position(|(t, _)| *t == name)?;
    let bots = TABLES[i].1.iter().enumerate();
    let bots = bots.map(|(k, s)| agent(&format!("{PREFIX}{s}#{k}")).expect("a style of the table"));
    Some((bots.collect(), i >= TUNING_TABLES))
}

/// The bot `sim:STYLE[#N]` names; an error names the styles.
pub fn agent(name: &str) -> Result<Agent, String> {
    let bot = SimBot::named(name.strip_prefix(PREFIX).unwrap_or(name))?;
    Ok(Agent::of(name, bot))
}

/// A simulator bot.
#[derive(Clone, Debug)]
pub struct SimBot {
    /// `None`: the switcher.
    style: Option<Style>,
    number: u64,
    /// The hands it has finished.
    hand: u64,
}

impl SimBot {
    /// A bot that plays `style`.
    pub fn new(style: Style) -> SimBot {
        SimBot {
            style: Some(style),
            number: 0,
            hand: 0,
        }
    }

    /// The bot `STYLE[#N]` (without the prefix).
    pub fn named(text: &str) -> Result<SimBot, String> {
        let (style, number) = match text.split_once('#') {
            Some((s, n)) => (s, n.parse().map_err(|_| format!("sim:{text}: #{n} is not a bot's number"))?),
            None => (text, 0u64),
        };
        let style = match style {
            "switcher" => None,
            "wildcard" => Some(Style::plain(
                *WILDCARDS
                    .get(number as usize)
                    .ok_or_else(|| format!("sim:{text}: the wildcards are numbered 0 to 4"))?,
            )),
            s => Some(style_of(s).ok_or_else(|| {
                let known = TUNING.iter().map(|(n, _)| *n).chain(HELD_OUT);
                format!("sim:{text}: the styles are {}", known.collect::<Vec<_>>().join(", "))
            })?),
        };
        Ok(SimBot {
            style,
            number,
            hand: 0,
        })
    }

    /// The same bot with `hand` hands behind it.
    pub fn at_hand(mut self, hand: u64) -> SimBot {
        self.hand = hand;
        self
    }

    /// The style it plays this hand.
    pub fn style(&self) -> Style {
        self.style.unwrap_or_else(|| {
            let phase = (self.hand + 7 * self.number) / SWITCH_EVERY % 2;
            if phase == 0 {
                STATION
            } else {
                MANIAC
            }
        })
    }
}

fn style_of(name: &str) -> Option<Style> {
    let sized = |size, numbers| Style {
        size,
        ..Style::plain(numbers)
    };
    Some(match name {
        "overbettor" => sized((1.1, 1.8), [0.30, 0.20, 0.07, 0.60, 0.50, 0.25, 0.75]),
        "minbettor" => sized((0.25, 0.35), [0.32, 0.14, 0.05, 0.50, 0.45, 0.25, 0.80]),
        "trapper" => Style {
            trap: Some(0.7),
            raise: Some(0.8),
            ..Style::plain([0.25, 0.12, 0.05, 0.85, 0.45, 0.05, 0.40])
        },
        "mimic" => Style::plain([0.14, 0.11, 0.03, 0.45, 0.40, 0.45, 0.90]),
        "regular" => Style::plain([0.30, 0.18, 0.06, 0.45, 0.35, 0.30, 0.75]),
        other => TUNING.iter().find(|(n, _)| *n == other)?.1,
    })
}

impl Player for SimBot {
    fn act(&mut self, view: &View<'_>) -> Action {
        let mut rng = view.rng();
        decide(&self.style(), view, &mut || {
            (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64
        })
    }

    fn end_hand(&mut self, _view: &View<'_>) {
        self.hand += 1;
    }
}

/// `bot_decide` of the simulator: what `style` does at `view`, with `random` its next random
/// number in [0, 1).
pub fn decide(style: &Style, view: &View<'_>, random: &mut dyn FnMut() -> f64) -> Action {
    let [vpip, pfr, three, bet_strength, call_strength, bluff, aggression] = style.numbers;
    let seat = view.seat();
    let bb = view.big_blind() as f64;
    let current = view.max_bet() as f64;
    // The whole bet to match, as the simulator prices it, even when the stack is shorter.
    let to_call = (view.max_bet() - view.bets()[seat]) as f64;
    let total = (view.stacks()[seat] + view.bets()[seat]) as f64;
    let raise = |to: f64| view.raise_to(to.round_ties_even() as Chips);
    if view.board().is_empty() {
        let share = preflop_percentile(view.hole());
        if current <= bb {
            if share <= pfr {
                let short = total <= 15.0 * bb;
                return raise(if short { total } else { total.min((3.0 + random()) * bb) });
            }
            return if share <= vpip { view.check_or_call() } else { view.check_or_fold() };
        }
        let big = current >= 25.0 * bb;
        if share <= three * if big { 0.5 } else { 1.0 } {
            return raise(if total <= 20.0 * bb { total } else { total.min(current * 3.0) });
        }
        let mut calls = (vpip - pfr) * 0.6 + pfr * 0.5;
        if big {
            calls *= 0.4;
        }
        return if share <= calls || (style.station && share <= vpip * 0.7 && !big) {
            view.check_or_call()
        } else {
            view.check_or_fold()
        };
    }
    let strength = strength(view.hole(), view.board());
    let pot = view.pot() as f64;
    if to_call <= 0.0 {
        if strength >= bet_strength || (random() < bluff && strength < 0.35) {
            if let Some(trap) = style.trap {
                if strength >= 0.9 && random() < trap {
                    return Action::Check;
                }
            }
            if random() < aggression || strength >= 0.9 {
                let (low, high) = style.size;
                let share = low + (high - low) * random();
                return raise(total.min(current + bb.max(share * pot)));
            }
        }
        return Action::Check;
    }
    let price = to_call / (pot + to_call);
    if strength >= (bet_strength + 0.15).max(0.85) && random() < style.raise.unwrap_or(aggression) {
        return raise(total.min(current * 3.0 + pot * 0.2));
    }
    let need = price * if style.station { 0.6 } else { 1.0 };
    if strength >= (call_strength * (0.6 + price)).max(need + 0.1)
        || (style.station && strength >= 0.3)
    {
        return Action::Call;
    }
    Action::Fold
}

/// The app's pre-flop ranking (`app/poker/ranges.py`, `PREFLOP_RANKING`), strongest first.
const PREFLOP_RANKING: [&str; 169] = [
    "AA", "KK", "QQ", "JJ", "TT", "99", "88", "AKs", "77", "AQs", "AJs", "AKo",
    "AQo", "ATs", "KQs", "AJo", "ATo", "A9s", "KJs", "66", "KQo", "A7s", "55", "A8s",
    "KTs", "A9o", "QJs", "QTs", "A6s", "KJo", "KTo", "K9s", "A4s", "A5s", "A8o", "JTs",
    "A7o", "A3s", "QTo", "K8s", "A5o", "A6o", "K7s", "QJo", "K9o", "A2s", "A4o", "Q9s",
    "44", "J9s", "A3o", "K8o", "K6s", "K7o", "K5s", "K3s", "JTo", "Q8s", "A2o", "Q7s",
    "T9s", "Q9o", "33", "K4s", "K2s", "Q8o", "K6o", "K5o", "Q6s", "Q5s", "J8s", "Q7o",
    "T8s", "J9o", "K3o", "J7s", "T9o", "J8o", "Q6o", "Q5o", "K4o", "K2o", "Q3s", "98s",
    "Q4s", "Q2s", "J6s", "J7o", "T7s", "J5s", "97s", "22", "T8o", "J6o", "Q4o", "Q3o",
    "J4s", "J3s", "T6s", "87s", "Q2o", "98o", "J2s", "J4o", "96s", "97o", "J5o", "T7o",
    "T4s", "86s", "T6o", "T5s", "76s", "J3o", "T3s", "95s", "85s", "J2o", "87o", "94s",
    "T2s", "96o", "T4o", "75s", "T5o", "93s", "65s", "76o", "86o", "84s", "T2o", "T3o",
    "85o", "64s", "95o", "74s", "54s", "92s", "82s", "83s", "75o", "73s", "93o", "65o",
    "92o", "53s", "94o", "84o", "63s", "52s", "43s", "74o", "72s", "62s", "54o", "83o",
    "64o", "32s", "73o", "82o", "53o", "63o", "42s", "43o", "72o", "52o", "62o", "42o",
    "32o",
];

const RANKS: &[u8; 13] = b"23456789TJQKA";

/// `preflop_percentile`: the share of all 1,326 hands ranked at or above this one's class.
pub fn preflop_percentile(hole: [Card; 2]) -> f64 {
    static SHARES: OnceLock<[f64; 169]> = OnceLock::new();
    let shares = SHARES.get_or_init(|| {
        let mut out = [1.0; 169];
        let mut total = 0;
        for name in PREFLOP_RANKING {
            let rank = |i: usize| RANKS.iter().position(|&r| r == name.as_bytes()[i]).unwrap();
            let suited = name.ends_with('s');
            total += if name.len() == 2 { 6 } else if suited { 4 } else { 12 };
            out[class(rank(0), rank(1), suited)] = total as f64 / 1326.0;
        }
        out
    });
    let (a, b) = ((hole[0] / 4) as usize, (hole[1] / 4) as usize);
    shares[class(a.max(b), a.min(b), hole[0] % 4 == hole[1] % 4)]
}

/// A number for each of the 169 starting hands, `high >= low` their ranks.
fn class(high: usize, low: usize, suited: bool) -> usize {
    if suited {
        low * 13 + high
    } else {
        high * 13 + low
    }
}

/// The best straight's top rank in a set of ranks (bit r for rank r, 0 a two; the ace is
/// also low), or `None`.
fn straight(ranks: u16) -> bool {
    let m = (ranks << 1) | ((ranks >> 12) & 1);
    m & (m >> 1) & (m >> 2) & (m >> 3) & (m >> 4) != 0
}

/// What a draw is worth on the flop and turn: 0.45 for a flush draw (a backdoor one too, as the
/// simulator reads its label) or an open-ended straight draw, 0.3 for a gutshot, else 0.
fn draw(hole: [Card; 2], board: &[Card], made: Category) -> f64 {
    if !(board.len() == 3 || board.len() == 4) {
        return 0.0;
    }
    if made < Category::Flush {
        for s in 0..4 {
            let mine = hole.iter().filter(|&&c| c % 4 == s).count();
            let all = mine + board.iter().filter(|&&c| c % 4 == s).count();
            if mine >= 1 && (all == 4 || (all == 3 && board.len() == 3)) {
                return 0.45;
            }
        }
    }
    if made < Category::Straight {
        let set = |cards: &[Card]| cards.iter().fold(0u16, |m, &c| m | 1 << (c / 4));
        let theirs = set(board);
        let mine = theirs | set(&hole);
        let outs = (0..13).filter(|r| {
            mine & (1 << r) == 0 && straight(mine | 1 << r) && !straight(theirs | 1 << r)
        });
        return match outs.count() {
            0 => 0.0,
            1 => 0.3,
            _ => 0.45,
        };
    }
    0.0
}

/// `strength` of the simulator, 0 to 1: before the flop the share of hands ranked below; after
/// it the evaluator's scale to the power 2.2, or the draw's worth if that is more.
pub fn strength(hole: [Card; 2], board: &[Card]) -> f64 {
    if board.is_empty() {
        return 1.0 - preflop_percentile(hole);
    }
    let cards = hole.iter().chain(board);
    let rank = cards.fold(Hand::new(), |h, &c| h.add(to_eval(c))).eval();
    // treys ranks hands 1 (best) to 7462: 1 - (rank - 1) / 7461.
    let made = ((rank.value() as f64 - 1.0) / 7461.0).powf(2.2);
    made.max(draw(hole, board, rank.category()))
}
