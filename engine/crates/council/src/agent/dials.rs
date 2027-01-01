//! Many small dials behind one chair: what each would do at a decision, from play-outs that are made once ([`crate::fixed::dials`]).

use super::*;
use crate::fixed::dials::{judge_dials, Dial, KINDS};

impl Council {
    /// What each of `dials` would do at `s` with `hand`, where the file makes `home`: as [`Council::answer`] if the council is open there, which nobody asks here.
    #[allow(clippy::too_many_arguments)]
    fn dialled(&self, s: &State, hand: [Card; 2], home: Action, followed: &mut Followed, known: &Known<'_>, dials: &[Dial], clock: &Clock) -> Vec<Action> {
        let fixed = self.options.fixed.as_ref().expect("a fixed council");
        let Trial { agree, margin, deals, pool, within, between, keep, pull, allowed, by_file, raises, real_draws, ahead, guests, bold, .. } = self.trial;
        assert!(within == 1.0 && between.is_none() && !pool && guests.is_none() && bold.iter().all(Option::is_none), "the dials are for a council with the usual say of the kinds, beside nobody");
        let starts = Starts::get();
        let hand = if s.board().is_empty() { starts.stands[starts.start[starts.at(hand)] as usize] } else { hand };
        if unstored(&*self.file, s, &[hand])[0] {
            return vec![home; dials.len()];
        }
        let others = if pull.is_some() { self.on_other_terms(fixed, s, known) } else { Others::at(s, self.asked_of_all(fixed, s, known)) };
        let others = others.feeling(followed.moods).louder(self.louder());
        let trusted = self.trial.trust.is_none_or(|line| others.live().iter().all(|&seat| explained(line, seat, known)));
        let (by_file, ahead) = (by_file.at(s) && trusted, ahead.filter(|_| trusted));
        let weighing = Weighing { agree, margin, hedge: self.options.hedge, keep, deals, allowed, by_file, raises, real_draws, ahead };
        judge_dials(s, &others, &self.say, (hand, home), followed, &*self.file, &weighing, dials, mix(fixed.salt, spot(s)), clock)
    }

    /// The dial at which this council stands itself.
    pub fn dial(&self) -> Dial {
        Dial { margin: self.trial.margin, hedge: self.options.hedge, say: [0.0; KINDS] }
    }

    /// The place of a kind in [`Dial::say`].
    pub fn place_of(&self, kind: Kind) -> Option<usize> {
        self.options.kinds.iter().position(|x| *x == kind)
    }
}

impl Adviser {
    /// For a council that changes no moves (`moves=off`): the file's move at `view`, and whether the council is open there. It counts for its accounts at the end of the hand, as
    /// with [`Adviser::act`], so ask at every decision.
    pub fn looks(&mut self, view: &View<'_>) -> (Action, bool) {
        assert!(!self.0.council.trial.moves, "a council that changes moves would think");
        let before = (self.0.followed.open, self.0.followed.found);
        (self.0.followed.open, self.0.followed.found) = Default::default();
        let home = self.0.act(view);
        let now = &mut self.0.followed;
        let open = now.open.contains(&true);
        now.open.iter_mut().zip(before.0).for_each(|(x, y)| *x |= y);
        now.found.iter_mut().flatten().zip(before.1.into_iter().flatten()).for_each(|(x, y)| *x |= y);
        (home, open)
    }

    /// What each of `dials` would do at `view`, where the file makes `home`, whether the council is open there or not. After [`Adviser::looks`].
    pub fn picks(&mut self, view: &View<'_>, home: Action, dials: &[Dial]) -> Vec<Action> {
        let Seated { council, notes, followed, .. } = &mut self.0;
        let (s, known) = (turned(&visible_state(view)), council.known_at(notes, view));
        council.follow(followed, &s, &known);
        council.dialled(&s, view.hole(), home, followed, &known, dials, &Clock::default())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::dice::mix;
    use nlhe::Config;

    mod toy {
        include!("../../tests/common/toy.rs");
    }

    impl File for toy::Toy {}

    /// The say of a kind has no word at the table, so here the council with a louder or a quieter kind is asked the long way.
    #[test]
    fn a_kind_with_another_say_is_the_council_in_which_it_has_it() {
        let words = "salt=1&home=seat&kinds=GTDR&notes=off&gate=off&agree=off&bluffs=off&sizes=agree&margin=0.5&hedge=0.3";
        let (trial, rest) = Trial::split(words).expect("words");
        let council = Council::new(Arc::new(toy::Toy), Named::parse(&format!("toy?{rest}")).expect("options").options).on_trial(trial);
        let (known, usual, fixed) = (std::array::from_fn(|_| None), council.dial(), council.options.fixed.as_ref().expect("fixed"));
        let (mut other, mut asked) = (0, 0);
        for number in 0..40u64 {
            let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
            let mut s = State::from_seed(&config, 1_323_279_000 + number);
            for turn in 0..6 + number % 9 {
                let Some(_) = s.current_player() else { break };
                let fold = !s.legal_actions().check && mix(number, turn) % 100 < 40;
                s.apply(if fold { Action::Fold } else if s.legal_actions().check { Action::Check } else { Action::Call }).expect("a legal move");
            }
            let Some(us) = s.current_player() else { continue };
            let (hand, home) = (s.hole_cards(us), if s.legal_actions().check { Action::Check } else { Action::Fold });
            let s = turned(&s);
            let says = [(0, 2.0f64), (1, 0.5), (2, 2.0), (3, 0.5), (3, 2.0)].map(|(kind, times)| (kind, times.ln()));
            let dials: Vec<Dial> = says.iter().map(|&(kind, x)| {
                let mut dial = usual;
                dial.say[kind] = x;
                dial
            }).chain([usual]).collect();
            let follow = || {
                let mut followed = Followed::default();
                council.follow(&mut followed, &s, &known);
                followed
            };
            let picks = council.dialled(&s, hand, home, &mut follow(), &known, &dials, &Clock::default());
            let stands = if s.board().is_empty() { Starts::get().stands[Starts::get().start[Starts::get().at(hand)] as usize] } else { hand };
            for (louder, pick) in says.iter().map(|x| Some(*x)).chain([None]).zip(&picks) {
                let (mut followed, clock) = (follow(), Clock::default());
                let others = Others::at(&s, council.asked_of_all(fixed, &s, &known)).feeling(followed.moods).louder(louder);
                let weighing = Weighing { agree: false, margin: 0.5, allowed: council.trial.allowed, ..Weighing::usual(0.3) };
                let answer = judge_by(&s, &others, &council.say, &[Asked { hand: stands, homes: vec![home] }], &mut followed, &*council.file, &weighing, mix(fixed.salt, spot(&s)), &clock);
                assert_eq!(answer[0][0], *pick, "hand {number}, {louder:?}");
            }
            asked += 1;
            other += picks.iter().filter(|x| **x != picks[5]).count();
        }
        assert!(asked > 15 && other > 0, "{asked} spots, {other} other moves: this test proves nothing");
    }
}
