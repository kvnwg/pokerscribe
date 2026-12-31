//! More bet sizes for the searcher than its file knows, for its own chair alone ([`crate::over`], `more-turn=` and `more-river=`;
//! `docs/research/runs/exam/thinker/more_sizes/README.md`). The other player keeps the file's bets in the solve and may answer everything.

use abstract_game::Offers;
use nlhe::{Action, Chips, State, Street};

use crate::street::tolerance;

/// Bets and raises as shares of the pot (for a raise the pot after the call, as everywhere).
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Sizes {
    pub bets: Vec<f64>,
    pub raises: Vec<f64>,
}

impl Sizes {
    /// `b0.25+b0.75+r0.5`: `b` a bet where nobody has bet, `r` a raise.
    pub fn parse(text: &str) -> Result<Sizes, String> {
        let mut sizes = Sizes::default();
        for word in text.split('+').filter(|w| !w.is_empty()) {
            let (kind, share) = word.split_at_checked(1).ok_or(format!("{word}: bX or rX"))?;
            let share = share.parse::<f64>().ok().filter(|x| *x > 0.0 && x.is_finite()).ok_or(format!("{word}: bX or rX, X a share of the pot"))?;
            match kind {
                "b" => sizes.bets.push(share),
                "r" => sizes.raises.push(share),
                _ => return Err(format!("{word}: bX for a bet or rX for a raise")),
            }
        }
        Ok(sizes)
    }

    pub fn is_empty(&self) -> bool {
        self.bets.is_empty() && self.raises.is_empty()
    }
}

/// The file's own bets, and on one street more of them for one seat.
pub struct Wider<'a> {
    pub own: &'a dyn Offers,
    pub seat: usize,
    pub street: Street,
    pub more: &'a Sizes,
}

impl Wider<'_> {
    /// What the seat has at `state` beside `own`, the file's bets there. A size that comes within the tolerance of another is that one, and where the
    /// file has no raise left the seat has none either.
    fn beside(&self, state: &State, own: &[Action]) -> Vec<Action> {
        let mut out = vec![];
        if self.more.is_empty() || state.street() != self.street || state.current_player() != Some(self.seat) {
            return out;
        }
        let Some(legal) = state.legal_actions().raise.filter(|_| own.iter().any(|a| matches!(a, Action::RaiseTo(_)))) else { return out };
        let most = state.max_bet();
        let pot = (state.pot() + most - state.bets()[self.seat]) as f64;
        for share in if most == 0 { &self.more.bets } else { &self.more.raises } {
            let to = most + (share * pot).round() as Chips;
            let near = |a: &Action| matches!(a, Action::RaiseTo(x) if x.abs_diff(to) <= tolerance(state));
            if to >= legal.min_to && to < legal.max_to && !own.iter().chain(&out).any(near) {
                out.push(Action::RaiseTo(to));
            }
        }
        out
    }

    /// The moves that only the seat has at `state`, and that the file doesn't know.
    pub fn only(&self, state: &State) -> Vec<Action> {
        let mut own = vec![];
        self.own.offer(state, &mut own);
        self.beside(state, &own)
    }
}

impl Offers for Wider<'_> {
    fn offer(&self, state: &State, out: &mut Vec<Action>) {
        let from = out.len();
        self.own.offer(state, out);
        let more = self.beside(state, &out[from..]);
        if !more.is_empty() {
            out.extend(more);
            out[from..].sort_by_key(|a| if let Action::RaiseTo(x) = a { *x } else { 0 });
        }
    }

    fn merges_limp_lines(&self) -> bool {
        self.own.merges_limp_lines()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A pot of 750 on the river between two of three, the first of them to act, and what each is offered there and after moves.
    fn offered(more: &str, seat_first: bool, street: Street, moves: &[Action]) -> Vec<Action> {
        let mut s = State::from_seed(&nlhe::Config::new(&[10_000; 3], 50, 100, 0, 0).unwrap(), 5);
        [Action::RaiseTo(350), Action::Fold, Action::Call].into_iter().for_each(|a| s.apply(a).unwrap());
        while s.street() != Street::River {
            s.apply(Action::Check).unwrap();
        }
        let first = s.current_player().unwrap();
        let other = (0..3).find(|&x| x != first && !s.is_folded(x)).unwrap();
        moves.iter().for_each(|&a| s.apply(a).unwrap());
        let (own, more) = (abstract_game::TableMenus::by_name("six-lean").unwrap(), Sizes::parse(more).unwrap());
        let mut out = vec![];
        Wider { own: &own, seat: if seat_first { first } else { other }, street, more: &more }.offer(&s, &mut out);
        out
    }

    #[test]
    fn more_sizes_are_offered_to_one_seat_on_one_street() {
        let plain = offered("", true, Street::River, &[]);
        let wide = offered("b0.25+b0.33+r0.5", true, Street::River, &[]);
        let new: Vec<Action> = wide.iter().copied().filter(|a| !plain.contains(a)).collect();
        assert_eq!(new, [Action::RaiseTo(188), Action::RaiseTo(248)]);
        assert!(plain.iter().all(|a| wide.contains(a)));
        assert_eq!(plain, offered("b0.25", false, Street::River, &[]), "not to the other");
        assert_eq!(plain, offered("b0.25", true, Street::Turn, &[]), "not on another street");
        assert_eq!(plain, offered("b0.0001+b500", true, Street::River, &[]), "neither under the least bet nor over all the chips");
        assert_eq!(wide, offered("b0.25+b0.25+b0.33+b0.332", true, Street::River, &[]), "each once");
    }

    #[test]
    fn a_raise_is_a_share_of_the_pot_after_the_call() {
        let bet = [Action::RaiseTo(375)];
        let (plain, wide) = (offered("", false, Street::River, &bet), offered("b0.25+r0.5", false, Street::River, &bet));
        let new: Vec<Action> = wide.iter().copied().filter(|a| !plain.contains(a)).collect();
        assert_eq!(new, [Action::RaiseTo(375 + 750)], "half of 750 + 375 + 375");
    }

    #[test]
    fn sizes_are_written_as_shares() {
        assert_eq!(Sizes::parse("b0.25+r0.5+b2").unwrap(), Sizes { bets: vec![0.25, 2.0], raises: vec![0.5] });
        for wrong in ["0.25", "b", "b-1", "x0.5", "b0", "bNaN", "é"] {
            assert!(Sizes::parse(wrong).is_err(), "{wrong}");
        }
    }
}
