//! Stand-ins for the simulator's bots (`tools/simulate.py`, `bot_decide`), heads-up, until
//! F1 brings the simulator's bots into the arena; the check then uses those. A port of the
//! Python as it stands: the same seven numbers a style, the same extras for the held-out
//! bots, the same strength (the app's pre-flop ranking; after the flop the share of hands
//! beaten, squared up by 2.2, with draws lifted to 0.45 or 0.3), the same sizes. Random
//! numbers come from the arena's per-decision generator, so they differ from Python's, not
//! in distribution.

use arena::{Player, View};
use eval::{Category, Hand};
use nlhe::{Action, Card};

const BB: f64 = 100.0;

/// vpip, pfr, 3-bet, bet strength, call strength, bluff, aggression.
pub type Numbers = [f64; 7];

pub const STYLES: [(&str, Numbers); 6] = [
    ("station", [0.50, 0.08, 0.02, 0.80, 0.30, 0.02, 0.15]),
    ("nit", [0.14, 0.11, 0.03, 0.80, 0.70, 0.03, 0.50]),
    ("tag", [0.22, 0.18, 0.06, 0.65, 0.55, 0.12, 0.65]),
    ("lag", [0.35, 0.28, 0.10, 0.55, 0.45, 0.30, 0.80]),
    ("maniac", [0.60, 0.45, 0.20, 0.40, 0.35, 0.50, 0.95]),
    ("fish247", [0.40, 0.06, 0.01, 0.85, 0.35, 0.02, 0.20]),
];

/// The tuning bots (the simulator's `TUNING_TABLES` styles) and the held-out ones
/// (`HELD_OUT`), never used to set a constant.
pub const TUNING: [&str; 6] = ["station", "nit", "tag", "lag", "maniac", "fish247"];
pub const HELD_OUT: [&str; 7] = ["overbettor", "minbettor", "trapper", "mimic", "switcher", "regular", "wildcard"];

/// `wildcard(j)` of the simulator for j = 0..5 (Python's `random.Random(1000 + j)`, drawn
/// there and copied here).
const WILDCARDS: [Numbers; 5] = [
    [0.531999, 0.320208, 0.059142, 0.558837, 0.487163, 0.276648, 0.932647],
    [0.542225, 0.127518, 0.053058, 0.788217, 0.33651, 0.453196, 0.778717],
    [0.396103, 0.179336, 0.040768, 0.458652, 0.493583, 0.320523, 0.646897],
    [0.383591, 0.159572, 0.064263, 0.601025, 0.481344, 0.032444, 0.417921],
    [0.343196, 0.269637, 0.098323, 0.711869, 0.503545, 0.11015, 0.814097],
];

#[derive(Clone, Copy, Debug, Default)]
struct Extra {
    size: Option<(f64, f64)>,
    trap: Option<f64>,
    raise: Option<f64>,
}

#[derive(Clone, Copy, Debug)]
enum Kind {
    Plain(&'static str, Numbers, Extra),
    Switcher,
}

/// A simulator bot. `number` is its number in its table (the switcher's phase offset and
/// the wildcard's style); `hand` counts the hands it has played.
pub struct SimBot {
    kind: Kind,
    number: u64,
    hand: u64,
}

fn style(name: &str) -> Option<Numbers> {
    STYLES.iter().find(|(n, _)| *n == name).map(|(_, s)| *s)
}

impl SimBot {
    pub fn new(name: &str, number: u64) -> Option<SimBot> {
        let none = Extra::default();
        let kind = match name {
            "overbettor" => Kind::Plain("overbettor", [0.30, 0.20, 0.07, 0.60, 0.50, 0.25, 0.75], Extra { size: Some((1.1, 1.8)), ..none }),
            "minbettor" => Kind::Plain("minbettor", [0.32, 0.14, 0.05, 0.50, 0.45, 0.25, 0.80], Extra { size: Some((0.25, 0.35)), ..none }),
            "trapper" => Kind::Plain(
                "trapper",
                [0.25, 0.12, 0.05, 0.85, 0.45, 0.05, 0.40],
                Extra { trap: Some(0.7), raise: Some(0.8), ..none },
            ),
            "mimic" => Kind::Plain("mimic", [0.14, 0.11, 0.03, 0.45, 0.40, 0.45, 0.90], none),
            "switcher" => Kind::Switcher,
            "regular" => Kind::Plain("regular", [0.30, 0.18, 0.06, 0.45, 0.35, 0.30, 0.75], none),
            "wildcard" => Kind::Plain("wildcard", WILDCARDS[(number % 5) as usize], none),
            other => {
                let n = STYLES.iter().find(|(n, _)| *n == other)?.0;
                Kind::Plain(n, style(n)?, none)
            }
        };
        Some(SimBot { kind, number, hand: 0 })
    }

    /// The style this hand: name, numbers, extras.
    fn now(&self) -> (&'static str, Numbers, Extra) {
        match self.kind {
            Kind::Plain(n, s, e) => (n, s, e),
            Kind::Switcher => {
                let phase = ((self.hand + 7 * self.number) / 30) % 2;
                let n = if phase == 0 { "station" } else { "maniac" };
                (n, style(n).unwrap(), Extra::default())
            }
        }
    }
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

/// The class name of two cards (`"AKs"`, `"77"`, `"T9o"`).
fn class_name(hole: [Card; 2]) -> String {
    let (a, b) = if hole[0] / 4 >= hole[1] / 4 { (hole[0], hole[1]) } else { (hole[1], hole[0]) };
    let (ra, rb) = (RANKS[(a / 4) as usize] as char, RANKS[(b / 4) as usize] as char);
    if a / 4 == b / 4 {
        format!("{ra}{rb}")
    } else {
        format!("{ra}{rb}{}", if a % 4 == b % 4 { 's' } else { 'o' })
    }
}

/// `preflop_percentile`: the share of all combos ranked at or above this class.
pub fn preflop_percentile(hole: [Card; 2]) -> f64 {
    let name = class_name(hole);
    let mut total = 0usize;
    for c in PREFLOP_RANKING {
        total += match c.len() {
            2 => 6,
            _ if c.ends_with('s') => 4,
            _ => 12,
        };
        if c == name {
            return total as f64 / 1326.0;
        }
    }
    1.0
}

fn eval_hand(cards: &[Card]) -> eval::HandRank {
    let mut h = Hand::new();
    for &c in cards {
        h = h.add(eval::Card::from_index(c).expect("a card is below 52"));
    }
    h.eval()
}

/// The highest straight in a set of ranks (bit r for rank r, 0 a two, 12 an ace; the ace
/// also counts low): its top rank (3 for the five-high wheel), as `_straight_high`.
fn straight_high(ranks: u16) -> Option<u8> {
    // Bit 0 the low ace, bit r + 1 rank r.
    let m = (ranks << 1) | ((ranks >> 12) & 1);
    (4..=13u8).rev().find(|&top| {
        let five = 0b11111u16 << (top - 4);
        m & five == five
    }).map(|top| top - 1)
}

/// `hands.draws` reduced to what `strength` reads: the best draw label's lift (0.45 for a
/// flush draw, a backdoor flush draw or an open-ended straight draw, as the simulator's
/// `"flush" in x or "open-ended" in x` reads them; 0.3 for a gutshot), flop and turn only.
fn draw_lift(hole: [Card; 2], board: &[Card], rank: eval::HandRank) -> Option<f64> {
    if !(board.len() == 3 || board.len() == 4) {
        return None;
    }
    let cat = rank.category();
    let mut best: Option<f64> = None;
    if cat < Category::Flush {
        let mut suits = [0u8; 4];
        for &c in hole.iter().chain(board) {
            suits[(c % 4) as usize] += 1;
        }
        for s in 0..4u8 {
            let in_hole = hole.iter().filter(|&&c| c % 4 == s).count();
            let on_board = board.iter().filter(|&&c| c % 4 == s).count();
            if suits[s as usize] == 4 && in_hole >= 1 {
                best = Some(0.45);
            } else if suits[s as usize] == 3 && board.len() == 3 && in_hole >= 1 && on_board <= 2 {
                best = Some(0.45);
            }
        }
    }
    if cat < Category::Straight {
        let mut mine = 0u16;
        for &c in hole.iter().chain(board) {
            mine |= 1 << (c / 4);
        }
        let mut board_only = 0u16;
        for &c in board {
            board_only |= 1 << (c / 4);
        }
        let outs = (0..13u16)
            .filter(|&r| mine & (1 << r) == 0)
            .filter(|&r| straight_high(mine | 1 << r).is_some() && straight_high(board_only | 1 << r).is_none())
            .count();
        if outs >= 2 {
            best = Some(0.45);
        } else if outs == 1 {
            best = Some(best.unwrap_or(0.0).max(0.3));
        }
    }
    best
}

/// `strength(cards, board)` of the simulator.
pub fn strength(hole: [Card; 2], board: &[Card]) -> f64 {
    if board.is_empty() {
        return 1.0 - preflop_percentile(hole);
    }
    let mut cards = vec![hole[0], hole[1]];
    cards.extend_from_slice(board);
    let rank = eval_hand(&cards);
    // treys' rank is 7463 - value: 1 - (rank - 1) / 7461.
    let mut base = ((rank.value() as f64 - 1.0) / 7461.0).powf(2.2);
    if let Some(lift) = draw_lift(hole, board, rank) {
        base = base.max(lift);
    }
    base
}

impl Player for SimBot {
    fn begin_hand(&mut self, _view: &View<'_>) {}

    fn end_hand(&mut self, _view: &View<'_>) {
        self.hand += 1;
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let (name, numbers, extra) = self.now();
        let [vpip, pfr, three, bet_s, call_s, bluff, aggr] = numbers;
        let mut rng = view.rng();
        let mut random = || (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64;
        let seat = view.seat();
        let current = view.max_bet() as f64;
        let to_call = view.to_call() as f64;
        let total = (view.stacks()[seat] + view.bets()[seat]) as f64;
        let check_or = |fold: bool| if to_call <= 0.0 { Action::Check } else if fold { Action::Fold } else { Action::Call };
        let raise = |to: f64| view.raise_to(to.round().max(0.0) as nlhe::Chips);
        let station = name == "station";
        let hole = view.hole();
        if view.board().is_empty() {
            let pct = preflop_percentile(hole);
            let raised = current > BB;
            let short = total <= 15.0 * BB;
            if !raised {
                if pct <= pfr {
                    return raise(if short { total } else { total.min((3.0 + random()) * BB) });
                }
                if pct <= vpip {
                    return check_or(false);
                }
                return check_or(true);
            }
            let big = current >= 25.0 * BB;
            if pct <= three * if big { 0.5 } else { 1.0 } {
                return raise(if total <= 20.0 * BB { total } else { total.min(current * 3.0) });
            }
            let mut call_pct = (vpip - pfr) * 0.6 + pfr * 0.5;
            if big {
                call_pct *= 0.4;
            }
            if pct <= call_pct || (station && pct <= vpip * 0.7 && !big) {
                return check_or(false);
            }
            return check_or(true);
        }
        let st = strength(hole, view.board());
        let pot = view.pot() as f64;
        if to_call <= 0.0 {
            if st >= bet_s || (random() < bluff && st < 0.35) {
                if let Some(trap) = extra.trap {
                    if st >= 0.9 && random() < trap {
                        return Action::Check;
                    }
                }
                if random() < aggr || st >= 0.9 {
                    let frac = match extra.size {
                        None => 0.5 + 0.4 * random(),
                        Some((a, b)) => a + (b - a) * random(),
                    };
                    return raise(total.min(current + BB.max(frac * pot)));
                }
            }
            return Action::Check;
        }
        let price = to_call / (pot + to_call);
        if st >= (bet_s + 0.15).max(0.85) && random() < extra.raise.unwrap_or(aggr) {
            return raise(total.min(current * 3.0 + pot * 0.2));
        }
        let need = price * if station { 0.6 } else { 1.0 };
        if st >= (call_s * (0.6 + price)).max(need + 0.1) || (station && st >= 0.3) {
            return Action::Call;
        }
        Action::Fold
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn percentiles_and_strength_match_the_simulator() {
        let c = |s: &str| nlhe::parse_card(s).unwrap();
        // AA is the top class: 6 of 1,326 combos.
        assert!((preflop_percentile([c("Ah"), c("As")]) - 6.0 / 1326.0).abs() < 1e-12);
        // 32o is last.
        assert_eq!(preflop_percentile([c("3h"), c("2s")]), 1.0);
        // A made flush is not lifted; a flush draw is.
        let draw = strength([c("Ah"), c("2h")], &[c("Kh"), c("9h"), c("4c")]);
        assert!((draw - 0.45).abs() < 1e-12 || draw > 0.45, "{draw}");
        let wheel = straight_high(0b1_0000_0000_1111);
        assert_eq!(wheel, Some(3), "A2345 is a five-high straight");
        assert_eq!(straight_high(0b1_1111_0000_0000), Some(12));
        assert_eq!(straight_high(0b1_0101_0101_0101), None);
    }
}
