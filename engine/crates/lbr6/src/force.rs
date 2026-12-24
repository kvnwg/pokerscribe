//! `force:LINE:SPEC`: the strategy SPEC names, made to take one preflop line whenever the line's
//! spot comes. Written for the limp review's stress tests of the limp lines a tree leaves out
//! (`docs/research/runs/s1b/limp_review/mechanism/`).
//!
//! It is meant as LBR6's own strategy (`--play`), so LBR6's seat takes the line with every
//! hand. With `fcpa6`, LBR6 then plays its local best response after the flop: the worst case
//! of the line, as far as LBR6 can find it. With `play6`, LBR6's seat plays SPEC on every
//! street: a deviator that takes the line and otherwise plays like SPEC. Anywhere the line's spot
//! is not reached, the strategy is SPEC's, so a run with the line and a run without it play the
//! same hands the same way until the spot (each decision draws its own random number, `arena`'s
//! `View::rng`), and their rows pair deal by deal.
//!
//! **Counting.** A limper is a seat other than the small blind that called the big blind
//! before anyone raised. The small blind's complete is not a limp here: it is counted on its
//! own. Everything is read from the public history before the flop.
//!
//! **LINE** is a first step and, for some, a second step after `+`:
//!
//! | First step | Spot (the seat's first decision before the flop, nobody having raised) | Action |
//! | --- | --- | --- |
//! | `limp-utg`, `limp-hj`, `limp-co`, `limp-btn` | that position, everyone before it folded | call (an open-limp) |
//! | `overlimp-1` | not a blind, exactly one limper before it | call |
//! | `overlimp-2` | not a blind, two or more limpers before it (the third limper or later) | call |
//! | `complete-1` | the small blind, exactly one limper before it | call (complete) |
//! | `complete-2` | the small blind, two or more limpers before it | call (complete) |
//! | `bbcheck` | the big blind, one or more limpers | check |
//! | `iso-X` | any seat, one or more limpers (and the small blind's complete, if any) | raise to X big blinds |
//!
//! | Second step | Spot (the seat's second decision before the flop, its first was the first step, someone has raised since) | Action |
//! | --- | --- | --- |
//! | `+call` | as said | call |
//! | `+fold` | as said | fold |
//! | `+allin` | as said | raise all in |
//! | `+raise-X` | as said | raise to X times the bet faced |
//!
//! A raise is kept inside the legal range (moved up to the minimum raise or down to all in).
//! Where the forced action is not legal (no raise left), the seat calls.

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Street};

use crate::player::Shared;

/// The prefix of the strategy names (module notes).
pub const PREFIX: &str = "force:";

/// The first step of a forced line (module notes).
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum First {
    /// An open-limp from this position (counted from the button: 3 UTG, 4 HJ, 5 CO, 0 BTN at a
    /// table of six).
    OpenLimp(usize),
    /// A limp behind exactly one limper (`exactly`) or behind at least two.
    OverLimp { two_or_more: bool },
    /// The small blind's complete behind exactly one limper, or behind at least two.
    Complete { two_or_more: bool },
    /// The big blind's check behind at least one limper.
    BbCheck,
    /// A raise to this many big blinds behind at least one limper.
    Iso(f64),
}

/// The second step of a forced line (module notes).
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Second {
    Call,
    Fold,
    AllIn,
    /// A raise to this many times the bet faced.
    Raise(f64),
}

/// A forced line: a first step and, optionally, a second.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Line {
    pub first: First,
    pub second: Option<Second>,
}

impl Line {
    /// Parses LINE (module notes) for a table of `players` (positions by `arena`'s names).
    pub fn parse(text: &str) -> Result<Line, String> {
        let bad = || format!("force: {text:?} is no line (see the lbr6 force module)");
        let (first, second) = match text.split_once('+') {
            Some((a, b)) => (a, Some(b)),
            None => (text, None),
        };
        let number = |s: &str| -> Result<f64, String> {
            s.parse::<f64>()
                .ok()
                .filter(|x| x.is_finite() && *x > 0.0)
                .ok_or_else(bad)
        };
        let first = match first {
            "limp-utg" => First::OpenLimp(3),
            "limp-hj" => First::OpenLimp(4),
            "limp-co" => First::OpenLimp(5),
            "limp-btn" => First::OpenLimp(0),
            "overlimp-1" => First::OverLimp { two_or_more: false },
            "overlimp-2" => First::OverLimp { two_or_more: true },
            "complete-1" => First::Complete { two_or_more: false },
            "complete-2" => First::Complete { two_or_more: true },
            "bbcheck" => First::BbCheck,
            other => match other.strip_prefix("iso-") {
                Some(x) => First::Iso(number(x)?),
                None => return Err(bad()),
            },
        };
        let second = match second {
            None => None,
            Some("call") => Some(Second::Call),
            Some("fold") => Some(Second::Fold),
            Some("allin") => Some(Second::AllIn),
            Some(other) => match other.strip_prefix("raise-") {
                Some(x) => Some(Second::Raise(number(x)?)),
                None => return Err(bad()),
            },
        };
        if second.is_some() && first == First::BbCheck {
            return Err(format!(
                "force: {text:?}: the big blind's check ends the betting"
            ));
        }
        Ok(Line { first, second })
    }
}

/// What the public history before the flop says at the seat to act.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Preflop {
    /// Limpers before (module notes: not the small blind's complete).
    pub limpers: usize,
    /// Whether the small blind completed.
    pub completed: bool,
    /// Whether anyone raised.
    pub raised: bool,
    /// The seat's own moves before the flop so far.
    pub own: usize,
    /// The seat's first move, if any.
    pub own_first: Option<Action>,
    /// Whether someone raised after the seat's first move.
    pub raised_since_own: bool,
    /// Limpers before the seat's first move, and whether anyone had raised then.
    pub limpers_at_own: usize,
    pub raised_at_own: bool,
}

/// Reads the history before the flop for the seat to act at `public` (`None` after the flop
/// or with nobody to act).
pub fn preflop(public: &PublicState<'_>) -> Option<Preflop> {
    if public.street() != Street::Preflop {
        return None;
    }
    let me = public.current_player()?;
    let small_blind = public.small_blind_seat();
    let mut p = Preflop::default();
    for m in public.history() {
        if m.street != Street::Preflop {
            break;
        }
        let seat = m.seat as usize;
        if seat == me {
            p.own += 1;
            if p.own_first.is_none() {
                p.own_first = Some(m.action);
                p.limpers_at_own = p.limpers;
                p.raised_at_own = p.raised;
            }
        }
        match m.action {
            Action::Call if !p.raised => {
                if seat == small_blind {
                    p.completed = true;
                } else {
                    p.limpers += 1;
                }
            }
            Action::RaiseTo(_) => {
                p.raised = true;
                if p.own_first.is_some() {
                    p.raised_since_own = true;
                }
            }
            _ => {}
        }
    }
    Some(p)
}

/// The action the line forces at `public`, if its spot is there (module notes).
pub fn forced(line: &Line, public: &PublicState<'_>) -> Option<Action> {
    let p = preflop(public)?;
    let me = public.current_player()?;
    let n = public.num_players();
    let position = (me + n - public.button()) % n;
    let small_blind = public.small_blind_seat() == me;
    let big_blind = public.big_blind_seat() == me;
    let legal = public.legal_actions();
    let bb = public.big_blind();
    let raise_to = |to: f64| -> Action {
        match legal.raise {
            Some(r) => Action::RaiseTo((to.round() as Chips).clamp(r.min_to, r.max_to)),
            None => Action::Call,
        }
    };
    let blind = small_blind || big_blind;
    // Whether the first step's spot holds with `limpers` before and `raised` (its legality
    // aside).
    let spot = |limpers: usize, raised: bool| -> bool {
        !raised
            && match line.first {
                First::OpenLimp(pos) => pos == position && !blind && limpers == 0,
                First::OverLimp { two_or_more } => {
                    !blind
                        && if two_or_more {
                            limpers >= 2
                        } else {
                            limpers == 1
                        }
                }
                First::Complete { two_or_more } => {
                    small_blind
                        && if two_or_more {
                            limpers >= 2
                        } else {
                            limpers == 1
                        }
                }
                First::BbCheck => big_blind && limpers >= 1,
                First::Iso(_) => limpers >= 1,
            }
    };
    if p.own == 0 {
        if !spot(p.limpers, p.raised) {
            return None;
        }
        return match line.first {
            First::OpenLimp(_) | First::OverLimp { .. } | First::Complete { .. } => {
                legal.call.is_some().then_some(Action::Call)
            }
            First::BbCheck => legal.check.then_some(Action::Check),
            First::Iso(x) => Some(raise_to(x * bb as f64)),
        };
    }
    let second = line.second?;
    // The second step answers only the first step: the seat's first move was the first
    // step's action, taken at its spot.
    let first_was_the_step = spot(p.limpers_at_own, p.raised_at_own)
        && match line.first {
            First::Iso(_) => matches!(p.own_first, Some(Action::RaiseTo(_))),
            First::BbCheck => false,
            _ => p.own_first == Some(Action::Call),
        };
    if p.own != 1 || !first_was_the_step || !p.raised_since_own {
        return None;
    }
    Some(match second {
        Second::Call => {
            if legal.call.is_some() {
                Action::Call
            } else {
                Action::Check
            }
        }
        Second::Fold => Action::Fold,
        Second::AllIn => match legal.raise {
            Some(r) => Action::RaiseTo(r.max_to),
            None => Action::Call,
        },
        Second::Raise(times) => raise_to(times * public.max_bet() as f64),
    })
}

/// SPEC's strategy, taking one line wherever its spot comes (module notes).
#[derive(Clone)]
pub struct Force {
    line: Line,
    inner: Shared,
}

impl Force {
    pub fn new(line: Line, inner: Shared) -> Force {
        Force { line, inner }
    }
}

impl Strategy for Force {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        match forced(&self.line, public) {
            Some(a) => {
                out.clear();
                out.push(a, 1.0);
            }
            None => self.inner.action_probs(public, hole, out),
        }
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        match forced(&self.line, public) {
            Some(a) => out[..hands.len()].fill(if a == action { 1.0 } else { 0.0 }),
            None => self.inner.action_prob_for_range(public, action, hands, out),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::Arc;

    use nlhe::{Config, Deal, State};

    /// Folds everything (checks when free).
    struct Folder;

    impl Strategy for Folder {
        fn action_probs(&self, public: &PublicState<'_>, _hole: [Card; 2], out: &mut ActionProbs) {
            out.clear();
            out.push(
                if public.legal_actions().check {
                    Action::Check
                } else {
                    Action::Fold
                },
                1.0,
            );
        }
    }

    /// A six-handed hand with button 0 (small blind 1, big blind 2, UTG 3, HJ 4, CO 5), 100bb.
    fn six() -> State {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
        let hole: Vec<[Card; 2]> = (0..6u8).map(|s| [2 * s, 2 * s + 1]).collect();
        let board: [Card; 5] = [20, 21, 22, 23, 24];
        State::new(&config, Deal::new(&hole, board).expect("a deal")).expect("a state")
    }

    fn at(line: &str, state: &State) -> Option<Action> {
        forced(&Line::parse(line).unwrap(), &PublicState::new(state))
    }

    #[test]
    fn lines_parse_and_bad_ones_are_refused() {
        assert_eq!(
            Line::parse("limp-utg+raise-3").unwrap(),
            Line {
                first: First::OpenLimp(3),
                second: Some(Second::Raise(3.0))
            }
        );
        assert_eq!(Line::parse("iso-4.5").unwrap().first, First::Iso(4.5));
        for bad in [
            "limp-sb",
            "iso-",
            "iso-x",
            "overlimp-3",
            "limp-utg+raise",
            "bbcheck+call",
            "",
        ] {
            assert!(Line::parse(bad).is_err(), "{bad}");
        }
    }

    #[test]
    fn open_limps_only_first_in_at_their_position() {
        let mut s = six();
        assert_eq!(at("limp-utg", &s), Some(Action::Call));
        assert_eq!(at("limp-hj", &s), None, "UTG is to act");
        s.apply(Action::Fold).unwrap(); // UTG folds
        assert_eq!(at("limp-hj", &s), Some(Action::Call));
        s.apply(Action::Call).unwrap(); // HJ limps
        assert_eq!(at("limp-co", &s), None, "not first in");
        assert_eq!(at("overlimp-1", &s), Some(Action::Call));
        assert_eq!(at("overlimp-2", &s), None);
        s.apply(Action::Call).unwrap(); // CO limps behind
        assert_eq!(at("overlimp-2", &s), Some(Action::Call), "the third limper");
        assert_eq!(at("iso-4", &s), Some(Action::RaiseTo(400)));
        s.apply(Action::Fold).unwrap(); // the button folds
        assert_eq!(at("complete-2", &s), Some(Action::Call));
        assert_eq!(at("complete-1", &s), None);
        assert_eq!(at("overlimp-2", &s), None, "the small blind does not limp");
        s.apply(Action::Call).unwrap(); // the small blind completes
        assert_eq!(at("bbcheck", &s), Some(Action::Check));
        assert_eq!(at("iso-3", &s), Some(Action::RaiseTo(300)));
    }

    #[test]
    fn a_raise_before_ends_every_first_step() {
        let mut s = six();
        s.apply(Action::RaiseTo(250)).unwrap(); // UTG opens
        for line in ["limp-hj", "overlimp-1", "iso-4", "complete-1"] {
            assert_eq!(at(line, &s), None, "{line}");
        }
        // The small blind's complete alone is no limper for the big blind's check.
        let mut s = six();
        for _ in 0..4 {
            s.apply(Action::Fold).unwrap();
        }
        s.apply(Action::Call).unwrap();
        assert_eq!(at("bbcheck", &s), None);
        assert_eq!(at("iso-4", &s), None);
    }

    #[test]
    fn the_second_step_answers_a_raise_after_the_first() {
        let mut s = six();
        s.apply(Action::Call).unwrap(); // UTG limps (the forced seat)
        s.apply(Action::RaiseTo(500)).unwrap(); // HJ isolates to 5bb
        for _ in 0..4 {
            s.apply(Action::Fold).unwrap(); // CO, BTN, SB, BB fold
        }
        assert_eq!(s.current_player(), Some(3), "back to UTG");
        assert_eq!(at("limp-utg+call", &s), Some(Action::Call));
        assert_eq!(at("limp-utg+fold", &s), Some(Action::Fold));
        assert_eq!(at("limp-utg+raise-3", &s), Some(Action::RaiseTo(1500)));
        assert_eq!(at("limp-utg+allin", &s), Some(Action::RaiseTo(10_000)));
        assert_eq!(at("limp-utg", &s), None, "no second step");
        // The forced seat's first move must be the first step's kind.
        assert_eq!(at("iso-4+call", &s), None);
    }

    #[test]
    fn the_second_step_needs_the_first_at_its_spot() {
        // HJ limps behind UTG's fold: an open-limp from HJ, not the line limp-utg.
        let mut s = six();
        s.apply(Action::Fold).unwrap(); // UTG folds
        s.apply(Action::Call).unwrap(); // HJ limps (the seat's own play, not limp-utg)
        s.apply(Action::RaiseTo(500)).unwrap(); // CO isolates
        for _ in 0..4 {
            s.apply(Action::Fold).unwrap(); // BTN, SB, BB fold... and UTG has folded already
            if s.current_player() == Some(4) {
                break;
            }
        }
        assert_eq!(s.current_player(), Some(4), "back to HJ");
        assert_eq!(
            at("limp-utg+raise-3", &s),
            None,
            "HJ's limp was not limp-utg's"
        );
        assert_eq!(at("limp-hj+raise-3", &s), Some(Action::RaiseTo(1500)));
        assert_eq!(at("overlimp-1+call", &s), None, "nobody limped before HJ");
    }

    #[test]
    fn the_wrapper_forces_its_spot_and_plays_the_inner_strategy_elsewhere() {
        let f = Force::new(Line::parse("limp-utg").unwrap(), Arc::new(Folder));
        let s = six();
        let mut out = ActionProbs::new();
        f.action_probs(&PublicState::new(&s), [40, 41], &mut out);
        assert_eq!(out.as_slice(), &[(Action::Call, 1.0)]);
        let mut range = [0.5; 2];
        f.action_prob_for_range(
            &PublicState::new(&s),
            Action::Call,
            &[[40, 41], [42, 43]],
            &mut range,
        );
        assert_eq!(range, [1.0, 1.0]);
        let mut s = six();
        s.apply(Action::Fold).unwrap();
        f.action_probs(&PublicState::new(&s), [40, 41], &mut out);
        assert_eq!(
            out.as_slice(),
            &[(Action::Fold, 1.0)],
            "HJ: the inner strategy"
        );
    }

    #[test]
    fn a_raise_is_kept_legal() {
        let mut s = six();
        s.apply(Action::Call).unwrap(); // UTG limps
                                        // iso-1.5 is below the minimum raise (to 2bb): moved up to it.
        assert_eq!(at("iso-1.5", &s), Some(Action::RaiseTo(200)));
        // iso-500 is above the stack: all in.
        assert_eq!(at("iso-500", &s), Some(Action::RaiseTo(10_000)));
    }
}

#[cfg(test)]
mod settings_tests {
    //! The limp review's settings (`play6`, `fca6`, `menu6`, `potbet6`, `off6`) and `Bet::BetPot`.
    use crate::config::{Bet, Lbr6Config, StreetPolicy};
    use crate::player::raise_targets;
    use nlhe::{Action, Config, Deal, State, Street};

    fn flop() -> State {
        let config = Config::new(&[10_000; 3], 50, 100, 0, 0).expect("a table");
        let hole: Vec<[nlhe::Card; 2]> = (0..3u8).map(|s| [2 * s, 2 * s + 1]).collect();
        let mut s = State::new(&config, Deal::new(&hole, [20, 21, 22, 23, 24]).unwrap()).unwrap();
        // Button limps, the small blind completes, the big blind checks: a pot of 300.
        for a in [Action::Call, Action::Call, Action::Check] {
            s.apply(a).unwrap();
        }
        assert_eq!(s.street(), Street::Flop);
        s
    }

    #[test]
    fn the_review_settings_are_named() {
        let p = Lbr6Config::named("play6").unwrap();
        assert!(p.streets.iter().all(|s| *s == StreetPolicy::Play));
        assert_eq!(p.name, "play6");
        let a = Lbr6Config::named("fca6").unwrap();
        assert_eq!(a.streets[0], StreetPolicy::Play);
        assert_eq!(
            a.streets[1],
            StreetPolicy::Local {
                bets: vec![Bet::AllIn]
            }
        );
        let m = Lbr6Config::named("menu6").unwrap();
        assert_eq!(
            m.streets[3],
            StreetPolicy::Local {
                bets: vec![Bet::BetPot(0.66), Bet::AllIn]
            }
        );
    }

    #[test]
    fn a_bet_of_the_pot_is_only_a_first_bet_after_the_flop() {
        let mut s = flop();
        let me = s.current_player().unwrap();
        let mut out = Vec::new();
        let bets = [Bet::BetPot(0.5), Bet::AllIn];
        raise_targets(&bets, &s, me, s.legal_actions().raise.unwrap(), &mut out);
        assert_eq!(out, vec![150, 9_900], "half the pot of 300, and all in");
        s.apply(Action::RaiseTo(150)).unwrap(); // a bet: the next player faces it
        let me = s.current_player().unwrap();
        raise_targets(&bets, &s, me, s.legal_actions().raise.unwrap(), &mut out);
        assert_eq!(out, vec![9_900], "facing a bet: all in only");
    }

    #[test]
    fn potbet6_has_fcpa6s_first_bets_and_menu6s_raises() {
        let c = Lbr6Config::named("potbet6").unwrap();
        assert_eq!(c.name, "potbet6");
        assert_eq!(c.streets[0], StreetPolicy::Play);
        let local = |c: &Lbr6Config, street: usize| match &c.streets[street] {
            StreetPolicy::Local { bets } => bets.clone(),
            other => panic!("{other:?}"),
        };
        for street in 1..4 {
            // The targets of fcpa6, menu6 and potbet6 as the first to act and facing a bet.
            let mut first = Vec::new();
            let mut facing = Vec::new();
            for name in ["fcpa6", "menu6", "potbet6"] {
                let bets = local(&Lbr6Config::named(name).unwrap(), street);
                let mut out = Vec::new();
                let mut s = flop();
                let me = s.current_player().unwrap();
                raise_targets(&bets, &s, me, s.legal_actions().raise.unwrap(), &mut out);
                first.push(out.clone());
                s.apply(Action::RaiseTo(300)).unwrap();
                let me = s.current_player().unwrap();
                raise_targets(&bets, &s, me, s.legal_actions().raise.unwrap(), &mut out);
                facing.push(out);
            }
            assert_eq!(first[2], vec![300, 9_900], "one pot of 300, and all in");
            assert_eq!(first[2], first[0], "the first bets of fcpa6");
            assert_ne!(first[2], first[1]);
            assert_eq!(facing[2], vec![9_900], "facing a bet: all in only");
            assert_eq!(facing[2], facing[1], "the raises of menu6");
            assert_ne!(facing[2], facing[0]);
        }
    }

    #[test]
    fn off6_never_bets_or_raises_one_pot() {
        let c = Lbr6Config::named("off6").unwrap();
        assert_eq!(c.name, "off6");
        assert_eq!(c.streets[0], StreetPolicy::Play);
        for street in 1..4 {
            let StreetPolicy::Local { bets } = &c.streets[street] else {
                panic!("a local decision after the flop");
            };
            let mut out = Vec::new();
            let mut s = flop();
            let me = s.current_player().unwrap();
            raise_targets(bets, &s, me, s.legal_actions().raise.unwrap(), &mut out);
            assert_eq!(out, vec![150, 600, 9_900], "half of 300, twice 300, all in");
            s.apply(Action::RaiseTo(300)).unwrap();
            let me = s.current_player().unwrap();
            raise_targets(bets, &s, me, s.legal_actions().raise.unwrap(), &mut out);
            // The pot is 900 after a call of 300: one pot, fcpa6's raise, would be to 1,200.
            assert_eq!(out, vec![750, 2_100, 9_900]);
        }
    }
}
