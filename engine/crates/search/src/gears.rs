//! Two gears for the thinking (`docs/research/runs/two_gears/README.md`): the usual one, and a high one for a hand in which the council's notes don't lean to
//! "unlike us" for the player who is still in.
//!
//! By name, before the two names of a `both:` bot, alone or in front of `hands=` ([`crate::both`]): `both:gear=unsure/MOST/HANDS/WORDS:COUNCIL|SEARCHER`.
//!
//! - WORDS are words of the searcher's name that the high gear has in place of the usual ones, or on top: `blind=0.05`, `anchor=4&floor=0.0001`
//!   ([`Over::in_another_gear`]). Everything else the two share, the strategy and what plays where three or more are in among it.
//! - **On which bets it solves** where the usual gear weighs more than its file knows (`more-turn=`, `more-river=`; `docs/research/runs/pieces/README.md`): on the same ones,
//!   unless the high gear's river holds on to the file (`step=` or `anchor=`). Then that river is solved on the file's own bets.
//! - **When it is high**: a round of two, HANDS hands or more on the notes about the other player, and the logarithm of the odds that he isn't like us at most MOST, both
//!   as they were when the hand began. So the gear never changes while the same two play a hand on, and each gear knows its own earlier moves by its own solves.
//! - **Everywhere else** it is the very searcher of the name without the word, to the last digit: without notes, with too few hands, against anybody whom the notes
//!   begin to call unlike us, and where more than two are in.

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Arc;

use council::strategy::Frozen;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};

use crate::agents::Shared;

/// Questions after the flop with two in that a bot with two gears left to its thinking in this program, and those that the high gear answered. Where every hand is asked about, each is one.
static ASKED: [AtomicU64; 2] = [AtomicU64::new(0), AtomicU64::new(0)];

/// How often the thinking was asked, and how often in the high gear: only to say how often the gear is on ([`Geared`]).
pub fn asked() -> [u64; 2] {
    [ASKED[0].load(Relaxed), ASKED[1].load(Relaxed)]
}

/// When the gear is high.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Sign {
    /// The most that the notes may lean to "unlike us": the logarithm of the odds.
    pub most: f64,
    /// The hands that they must hold.
    pub hands: u32,
}

/// What `gear=` says: the sign, and the words of the high gear.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Gear<'a> {
    pub sign: Sign,
    pub words: &'a str,
}

impl Gear<'_> {
    pub fn parse(word: &str) -> Result<Gear<'_>, String> {
        let wrong = || format!("gear={word}: unsure/MOST/HANDS/WORDS, such as unsure/1/100/blind=0.05");
        let [sign, most, hands, words] = word.splitn(4, '/').collect::<Vec<_>>()[..] else { return Err(wrong()) };
        let most = most.parse::<f64>().ok().filter(|x| x.is_finite());
        // Without a single hand on the notes nobody is known, and that is no sign of strength.
        let hands = hands.parse::<u32>().ok().filter(|&n| n > 0);
        match (sign, most, hands, words.is_empty()) {
            ("unsure", Some(most), Some(hands), false) => Ok(Gear { sign: Sign { most, hands }, words }),
            _ => Err(wrong()),
        }
    }
}

impl Sign {
    /// Whether the gear is high at `public`, for the player to act, with `notes` as they were when the hand began.
    pub fn is_high(&self, notes: &Frozen, public: &PublicState<'_>) -> bool {
        let Some(me) = public.current_player() else { return false };
        let n = public.num_players();
        let mut others = (0..n).filter(|&seat| seat != me && !public.is_folded(seat));
        let (Some(him), None) = (others.next(), others.next()) else { return false };
        let chair = |seat: usize| (seat + n - public.button()) % n;
        notes.known(n, chair(me))[chair(him)].is_some_and(|x| !x.is_on_nobody() && x.hands() >= self.hands && x.leaning() <= self.most)
    }
}

/// The searcher of one hand: the high gear where the sign says so, and the usual one.
pub struct Geared {
    pub usual: Shared,
    pub high: Shared,
    pub sign: Sign,
    pub notes: Frozen,
}

impl Geared {
    fn at(&self, public: &PublicState<'_>) -> &(dyn Strategy + Send + Sync) {
        if self.sign.is_high(&self.notes, public) { &*self.high } else { &*self.usual }
    }
}

impl Strategy for Geared {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        if public.street() != Street::Preflop && (0..public.num_players()).filter(|&seat| !public.is_folded(seat)).count() == 2 {
            ASKED[0].fetch_add(1, Relaxed);
            ASKED[1].fetch_add(self.sign.is_high(&self.notes, public) as u64, Relaxed);
        }
        self.at(public).action_probs(public, hole, out)
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.at(public).action_prob_for_range(public, action, hands, out)
    }
}

/// The two gears of a bot, before it knows anybody.
#[derive(Clone)]
pub struct Gears {
    /// On a shelf the searcher of each book ([`crate::shelf`]), else a list of one.
    pub high: Arc<crate::depth::Depths<crate::both::Searcher>>,
    pub sign: Sign,
}
