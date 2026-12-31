//! Habits written by machine (`docs/research/runs/exam/thinker/fuzzing/README.md`): one sentence each, WHEN and WHAT, for [`crate::tricks`].
//!
//! `on=WHEN~WHAT`, for example `on=turn.free.last.weak~0.75`: "on the turn, where nobody has bet and I speak last, I bet three quarters of the pot with a weak hand." Such a
//! habit takes the place of whatever the file would do there. Everywhere else he plays as the file.
//!
//! WHEN, words joined by `.`, every one of which must hold:
//!
//! - The street: `pre`, `flop`, `turn`, `river`, or `after` (any of the three after the flop).
//! - What has happened on it: `free` (nobody has bet; before the flop nobody has raised), `bet` (one bet or raise), `again` (it was raised once more).
//! - Where he sits. After the flop `first` or `last` of those who can still move, in the order of speaking. Before the flop `early`, `late` (the button and the one before it)
//!   or `blinds`.
//! - How many are in: `two` or `more`. The pot when the street began: `small` (under 10 big blinds), `mid`, `big` (25 and more).
//! - His hand, by its card group ([`Strength`]): `weak` (the lower half of all hands), `middle`, `good` (the best fifth).
//!
//! WHAT: a share of the pot after a call (`0.33`), `x3` (three times the bet, before the flop three times the big blind where nobody has raised), `min`, `allin`, `call`, `check`,
//! `fold`. He bets or raises by habit once a street. Where the move isn't allowed, the file plays.

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex, OnceLock};

use abstract_game::Bucketer;
use arena::mix;
use blueprint::Buckets;
use lbr::PublicState;
use nlhe::{Action, Card, Chips, Deal, EvalRanker, HandRanker, Street};

#[derive(Clone, Copy, Debug, PartialEq)]
enum Place {
    First,
    Last,
    Early,
    Late,
    Blinds,
}

#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct When {
    /// One bit for each street.
    streets: u8,
    /// Bets and raises on the street so far, 2 for two and more.
    raises: Option<usize>,
    place: Option<Place>,
    two: Option<bool>,
    /// 0 small, 1, 2 big.
    pot: Option<usize>,
    /// A class of [`Strength`].
    hand: Option<usize>,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum What {
    /// To so many times the bet that stands.
    Times(f64),
    /// By this share of the pot after a call.
    Pot(f64),
    Least,
    AllIn,
    Call,
    Check,
    Fold,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Habit {
    pub when: When,
    pub what: What,
}

/// Big blinds in the pot from which it is a middle one, and a big one.
const POTS: [f64; 2] = [10.0, 25.0];

impl When {
    fn parse(text: &str) -> Result<When, String> {
        let mut out = When::default();
        fn once<T>(of: &mut Option<T>, x: T, word: &str) -> Result<(), String> {
            of.replace(x).map_or(Ok(()), |_| Err(format!("{word}: two words about one thing")))
        }
        for word in text.split('.') {
            match word {
                "pre" => out.streets |= 1,
                "flop" => out.streets |= 2,
                "turn" => out.streets |= 4,
                "river" => out.streets |= 8,
                "after" => out.streets |= 14,
                "free" => once(&mut out.raises, 0, word)?,
                "bet" => once(&mut out.raises, 1, word)?,
                "again" => once(&mut out.raises, 2, word)?,
                "first" => once(&mut out.place, Place::First, word)?,
                "last" => once(&mut out.place, Place::Last, word)?,
                "early" => once(&mut out.place, Place::Early, word)?,
                "late" => once(&mut out.place, Place::Late, word)?,
                "blinds" => once(&mut out.place, Place::Blinds, word)?,
                "two" => once(&mut out.two, true, word)?,
                "more" => once(&mut out.two, false, word)?,
                "small" => once(&mut out.pot, 0, word)?,
                "mid" => once(&mut out.pot, 1, word)?,
                "big" => once(&mut out.pot, 2, word)?,
                "weak" => once(&mut out.hand, 0, word)?,
                "middle" => once(&mut out.hand, 1, word)?,
                "good" => once(&mut out.hand, 2, word)?,
                _ => return Err(format!("{word}: no word of a habit's")),
            }
        }
        let before = matches!(out.place, Some(Place::Early | Place::Late | Place::Blinds));
        if out.streets == 0 || out.place.is_some() && (out.streets == 1) != before {
            return Err(format!("{text}: a street, and first or last after the flop, early, late or blinds before it"));
        }
        Ok(out)
    }

    /// Whether everything but the hand is as it says. The player to act has the habit.
    fn here(&self, public: &PublicState<'_>) -> bool {
        let (street, seat) = (public.street(), public.current_player().expect("he acts"));
        if self.streets >> street.index() & 1 == 0 {
            return false;
        }
        let raises = public.history().iter().filter(|m| m.street == street && matches!(m.action, Action::RaiseTo(_))).count();
        if self.raises.is_some_and(|n| n != raises.min(2)) {
            return false;
        }
        let players = public.num_players();
        let from_button = |s: usize| (s + players - public.button()) % players;
        // The button speaks last after the flop.
        let order = |s: usize| (from_button(s) + players - 1) % players;
        let others = || (0..players).filter(|&s| s != seat && !public.is_folded(s) && !public.is_all_in(s));
        let sits = |place| match place {
            Place::First => others().all(|s| order(s) > order(seat)),
            Place::Last => others().all(|s| order(s) < order(seat)),
            Place::Blinds => matches!(from_button(seat), 1 | 2),
            Place::Late => [0, players - 1].contains(&from_button(seat)),
            Place::Early => (3..players - 1).contains(&from_button(seat)),
        };
        if self.place.is_some_and(|p| !sits(p)) {
            return false;
        }
        let left = (0..players).filter(|&s| !public.is_folded(s)).count();
        let pot = (public.pot() - public.bets().iter().sum::<Chips>()) as f64 / public.big_blind() as f64;
        self.two.is_none_or(|two| two == (left == 2)) && self.pot.is_none_or(|p| p == POTS.iter().filter(|&&from| pot >= from).count())
    }
}

impl What {
    fn parse(text: &str) -> Result<What, String> {
        let number = |x: &str| x.parse::<f64>().ok().filter(|x| *x > 0.0).ok_or(format!("{text}: no move of a habit's"));
        Ok(match text {
            "min" => What::Least,
            "allin" => What::AllIn,
            "call" => What::Call,
            "check" => What::Check,
            "fold" => What::Fold,
            _ => text.strip_prefix('x').map_or_else(|| number(text).map(What::Pot), |n| number(n).map(What::Times))?,
        })
    }

    /// The move, if it is allowed, and for a bet or a raise only the first of his on this street.
    fn at(&self, public: &PublicState<'_>) -> Option<Action> {
        let (legal, seat, bet) = (public.legal_actions(), public.current_player().expect("he acts"), public.max_bet());
        let to = match *self {
            What::Call => return legal.call.map(|_| Action::Call),
            What::Check => return legal.check.then_some(Action::Check),
            What::Fold => return (legal.fold && !legal.check).then_some(Action::Fold),
            What::Times(n) => n * bet as f64,
            What::Pot(share) => bet as f64 + share * (public.pot() + bet - public.bets()[seat]) as f64,
            What::Least => 0.0,
            What::AllIn => f64::MAX,
        };
        let range = legal.raise?;
        let his = |m: &nlhe::Move| m.street == public.street() && m.seat as usize == seat && matches!(m.action, Action::RaiseTo(_));
        (!public.history().iter().any(his)).then(|| Action::RaiseTo((to.round() as Chips).clamp(range.min_to, range.max_to)))
    }
}

impl Habit {
    /// `WHEN~WHAT`.
    pub fn parse(text: &str) -> Result<Habit, String> {
        let (when, what) = text.split_once('~').ok_or(format!("{text}: on=WHEN~WHAT"))?;
        Ok(Habit { when: When::parse(when)?, what: What::parse(what)? })
    }

    /// Whether it asks what he holds.
    pub fn looks_at_the_hand(&self) -> bool {
        self.when.hand.is_some()
    }

    /// The move, and with which hands: a class of [`Strength`], or all of them.
    pub fn move_here(&self, public: &PublicState<'_>) -> Option<(Action, Option<usize>)> {
        self.when.here(public).then(|| self.what.at(public)).flatten().map(|a| (a, self.when.hand))
    }
}

/// How strong a hand is by its card group: every group's chance to win against any two cards, with all cards to come, counted on dealt hands. The groups of a street, from
/// the weakest to the strongest, are cut where half of all hands and where four fifths of them are weaker.
pub struct Strength {
    groups: Box<dyn Bucketer + Send + Sync>,
    /// By street, then group.
    class: [Vec<u8>; 4],
}

/// Classes of hands: weak, middle and good.
pub const CLASSES: usize = 3;
const CUTS: [f64; CLASSES - 1] = [0.5, 0.8];
/// Deals for each street. Two hundred groups get four thousand hands each, so a group's chance is known to about one in a hundred.
const DEALS: u64 = 400_000;

impl Strength {
    /// The card groups in `dir`, which is read once however many ask.
    pub fn of(dir: &Path) -> Result<Arc<Strength>, String> {
        static READ: OnceLock<Mutex<HashMap<PathBuf, Arc<Strength>>>> = OnceLock::new();
        let mut read = READ.get_or_init(Mutex::default).lock().expect("no other thread died");
        if let Some(had) = read.get(dir) {
            return Ok(Arc::clone(had));
        }
        let groups = Buckets::load(dir).map_err(|e| format!("{}: {e}", dir.display()))?;
        let new = Arc::new(Strength::counted(Box::new(groups)));
        read.insert(dir.into(), Arc::clone(&new));
        Ok(new)
    }

    pub fn counted(groups: Box<dyn Bucketer + Send + Sync>) -> Strength {
        let class = Street::ALL.map(|street| classes(&*groups, street));
        Strength { groups, class }
    }

    /// 0 weak, 1 middle, 2 good.
    pub fn class(&self, street: Street, hole: [Card; 2], board: &[Card]) -> usize {
        self.class[street.index()][self.groups.bucket(hole, board) as usize] as usize
    }
}

fn classes(groups: &(dyn Bucketer + Send + Sync), street: Street) -> Vec<u8> {
    let count = groups.num_buckets(street) as usize;
    let mut seen = vec![(0.0, 0.0); count];
    for i in 0..DEALS {
        let deal = Deal::from_seed(mix(0x7374_7265_6e67_7468, i), 2, 0);
        let [a, b] = [0, 1].map(|s| {
            let [x, y] = deal.hole[s];
            let [c, d, e, f, g] = deal.board;
            EvalRanker.rank7(&[x, y, c, d, e, f, g])
        });
        // Each of the two hands, against the other.
        for (s, wins) in [(0, a.cmp(&b)), (1, b.cmp(&a))] {
            let x = &mut seen[groups.bucket(deal.hole[s], &deal.board[..street.board_len()]) as usize];
            *x = (x.0 + 0.5 * (1.0 + wins as i32 as f64), x.1 + 1.0);
        }
    }
    let mut order: Vec<usize> = (0..count).collect();
    let chance = |g: usize| if seen[g].1 > 0.0 { seen[g].0 / seen[g].1 } else { 0.0 };
    order.sort_by(|&a, &b| chance(a).total_cmp(&chance(b)));
    let (all, mut below, mut out) = (seen.iter().map(|x| x.1).sum::<f64>(), 0.0, vec![0; count]);
    for g in order {
        let middle = (below + 0.5 * seen[g].1) / all;
        out[g] = CUTS.iter().filter(|&&cut| middle >= cut).count() as u8;
        below += seen[g].1;
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_habit_says_what_it_can_say() {
        assert!(Habit::parse("on").is_err());
        for bad in ["free~0.5", "flop.early~0.5", "pre.first~x3", "turn.free.bet~0.5", "turn.odd~0.5", "turn.free~", "turn.free~x", "turn.free~-1"] {
            assert!(Habit::parse(bad).is_err(), "{bad}");
        }
        assert!(Habit::parse("after.free.last.two.small.weak~1.5").unwrap().looks_at_the_hand());
        assert!(!Habit::parse("pre.bet.blinds~x5").unwrap().looks_at_the_hand());
    }
}
