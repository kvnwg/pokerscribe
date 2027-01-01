//! When a move is played out, the council may be asked again at each later decision of ours (`ahead=N:K`, [`crate::fixed::Ahead`],
//! `docs/research/runs/council/rest/PLANNING_BUILD.md`): one plan more beside the simple ones of [`crate::playout::PLANS`].
//!
//! It is asked with fewer deals and a few of its models for each player, drawn by what it believes at the spot where the move is made and weighed anew by what everybody did on
//! the way. It sees what the table would see there: never the cards that were dealt, nor which model plays them. The later council plays on by the usual plans, so this looks
//! one of our decisions further than they do, and that at every one of them.

use std::cell::RefCell;
use std::collections::HashMap;

use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, State};

use crate::dice::{mix, Dice};
use crate::fixed::{judge_by, spot, Ahead, Asked, Candidate, Clock, Followed, Others, Weighing};
use crate::people::Moods;
use crate::rule::LOOKS;
use crate::spot::SEATS;
use crate::File;

/// Whom we ask at our later decisions of a hand that is played out.
pub struct Again<'a> {
    hands: Vec<[Card; 2]>,
    /// The few models, by kind and seat.
    asked: Vec<[Vec<Candidate<'a>>; SEATS]>,
    order: Vec<usize>,
    /// The hand up to the move that is being tried, read by those models alone.
    followed: Followed,
    moods: [Moods; SEATS],
    louder: Option<(usize, f64)>,
    file: &'a dyn File,
    weighing: Weighing,
    seed: u64,
    /// Our later moves, by [`spot`] and hand.
    kept: RefCell<HashMap<(u64, usize), Action>>,
}

impl<'a> Again<'a> {
    /// For moves at the spot of `others`, which are weighed by `weighing`, with `hands`.
    #[allow(clippy::too_many_arguments)]
    pub(crate) fn new<'x: 'a>(others: &Others<'x>, order: &[usize], followed: &mut Followed, file: &'a dyn File, hands: &[[Card; 2]], weighing: &Weighing, ahead: Ahead, seed: u64) -> Again<'a> {
        let (asked, followed) = others.few(order, followed, ahead.few, seed);
        let deals = ahead.deals / LOOKS.iter().sum::<u64>() as f64;
        // As careful in blinds as with all the deals, not in errors: fewer deals have larger ones.
        let fewer = (deals / weighing.deals).sqrt();
        let (margin, push, each) = (weighing.margin * fewer, weighing.push.map(|x| x * fewer), weighing.each.map(|x| x * fewer));
        Again {
            hands: hands.to_vec(),
            asked,
            order: (0..order.len()).collect(),
            followed,
            moods: others.moods(),
            louder: others.loudest().and_then(|(kind, much)| Some((order.iter().position(|k| *k == kind)?, much))),
            file,
            weighing: Weighing { margin, push, each, hedge: 0.0, deals, boards: 0, ahead: None, ..*weighing },
            seed,
            kept: RefCell::default(),
        }
    }

    /// Our move at `s`, where it is our turn again, with each of `hands` (numbers of those asked about).
    pub(crate) fn moves(&self, s: &State, hands: &[usize]) -> Vec<Action> {
        let at = spot(s);
        let mut kept = self.kept.borrow_mut();
        let mut new: Vec<usize> = hands.iter().copied().filter(|&h| !kept.contains_key(&(at, h))).collect();
        new.sort_unstable();
        new.dedup();
        if !new.is_empty() {
            let (seed, us) = (mix(self.seed, at), s.current_player().expect("our turn"));
            let (state, luck, mut probs) = (PublicState::new(s), Dice::new(seed).unit(), ActionProbs::new());
            let mut ask = |&h: &usize| {
                probs.clear();
                self.file.chances(&state, self.hands[h], &mut probs);
                Asked { hand: self.hands[h], homes: vec![probs.sample(luck).expect("the file has a move")] }
            };
            let asked: Vec<Asked> = new.iter().map(&mut ask).collect();
            let mut followed = self.followed.clone();
            followed.follow(s, us);
            let others = Others::at(s, self.asked.clone()).feeling(self.moods).louder(self.louder);
            let answers = judge_by(s, &others, &self.order, &asked, &mut followed, self.file, &self.weighing, seed, &Clock::default());
            kept.extend(new.iter().zip(answers).map(|(&h, answer)| ((at, h), answer[0])));
        }
        hands.iter().map(|&h| kept[&(at, h)]).collect()
    }
}
