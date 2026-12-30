//! Somebody who knows the others' own ways and plans ahead. **For measurements only** (`docs/research/runs/council/rest/PLANNING.md`).
//!
//! [`judge_by`] plays a move out and lets us go on by a few simple plans. Here we go on by asking [`judge_by`] itself at every later decision of ours, with the same
//! knowledge of the others and fewer deals: what they hold is read anew from all that they have done by then, never from the cards that were dealt. So a move is worth what
//! somebody makes of it who will know next time, too, whom it plays against.

use std::collections::HashMap;

use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Deal, EvalRanker, State};

use crate::cards::mask;
use crate::deals::{dealt, Dealt};
use crate::dice::{mix, Dice};
use crate::fixed::{judge_by, spot, Asked, Candidate, Clock, Followed, Others, Weighing, MOST};
use crate::models::Model;
use crate::people::Moods;
use crate::playout::lost;
use crate::rule::{moves, pick, LOOKS};
use crate::spot::SEATS;
use crate::File;

/// One of our decisions, and what is decided about the later ones on the way.
pub struct Planner<'a> {
    /// Our cards.
    pub hand: [Card; 2],
    /// By seat of a [`crate::fixed::turned`] hand: the players themselves, each with a number of its own.
    pub them: [Option<(usize, &'a Model)>; SEATS],
    pub moods: [Moods; SEATS],
    pub file: &'a dyn File,
    /// How we choose later. Its [`Weighing::deals`] says with how many deals.
    pub later: Weighing,
    pub seed: u64,
    /// Our later moves, by [`spot`].
    kept: HashMap<u64, Action>,
}

impl<'a> Planner<'a> {
    pub fn new(hand: [Card; 2], them: [Option<(usize, &'a Model)>; SEATS], moods: [Moods; SEATS], file: &'a dyn File, later: Weighing, seed: u64) -> Planner<'a> {
        Planner { hand, them, moods, file, later, seed, kept: HashMap::new() }
    }

    /// Later decisions that were asked about.
    pub fn asked(&self) -> usize {
        self.kept.len()
    }

    fn others(&self, s: &State) -> Others<'a> {
        let us = s.current_player().expect("our turn");
        let of = |k: usize| self.them[k].filter(|_| k != us && k < s.num_players() && !s.is_folded(k));
        let asked: [Vec<Candidate<'a>>; SEATS] = std::array::from_fn(|k| of(k).map_or(vec![], |(number, model)| vec![(number, model, 1.0)]));
        Others::at(s, vec![asked]).feeling(self.moods)
    }

    /// Our move at `s`, where the file would make `home`, by as many deals as [`judge_by`] looks at. `followed` has read the hand so far. The best move is taken, however little better.
    pub fn act(&mut self, s: &State, home: Action, followed: &mut Followed) -> Action {
        let us = s.current_player().expect("our turn");
        let others = self.others(s);
        let suspects = &others.of_kind(0, followed).suspects;
        let mut all = moves(s);
        if !all.contains(&home) {
            all.push(home);
        }
        let at_home = all.iter().position(|a| *a == home).expect("it is there");
        let ours = mask(&self.hand);
        let mut chips: Vec<Vec<f64>> = vec![vec![]; all.len()];
        let mut open: Vec<bool> = vec![true; all.len()];
        let (mut next, stream) = (0u64, mix(self.seed, 1));
        for look in LOOKS {
            if open.iter().filter(|x| **x).count() < 2 {
                break;
            }
            let mut had = 0;
            while had < look && next < MOST as u64 {
                let mut deal = dealt(s, others.live(), mix(stream, next), |k, dice| {
                    let (model, hands) = pick(&suspects[k], dice);
                    (Some(model), hands)
                })
                .feeling(self.moods);
                next += 1;
                if deal.clashes(ours) {
                    continue;
                }
                had += 1;
                deal.at = self.holding(&deal.at, us, others.live());
                for (a, chips) in all.iter().zip(&mut chips).zip(&open).filter(|x| *x.1).map(|x| x.0) {
                    chips.push(self.play_on(&mut deal, *a, us, followed));
                }
            }
            if had < look {
                // Our cards clash with nearly everything they could hold.
                return home;
            }
            for a in (0..all.len()).filter(|&a| a != at_home) {
                if open[a] {
                    let (mean, se) = gain(&chips[a], &chips[at_home]);
                    open[a] = mean + 1.5 * se > 0.0;
                }
            }
        }
        let worth = |a: usize| gain(&chips[a], &chips[at_home]).0;
        let best = (0..all.len()).filter(|&a| a != at_home && open[a]).max_by(|&a, &b| worth(a).total_cmp(&worth(b)));
        best.filter(|&a| worth(a) > 0.0).map_or(home, |a| all[a])
    }

    /// The same deal with our own cards in our hand. Those who folded get any others.
    fn holding(&self, s: &State, us: usize, live: &[usize]) -> State {
        let mut hole = s.deal().hole;
        hole[us] = self.hand;
        let used = live.iter().fold(mask(&s.deal().board) | mask(&self.hand), |m, &p| m | mask(&hole[p]));
        let mut spare = (0..52 as Card).filter(|c| used & 1 << c == 0);
        for p in (0..s.num_players()).filter(|p| *p != us && !live.contains(p)) {
            hole[p] = [spare.next().expect("a card"), spare.next().expect("a card")];
        }
        s.with_deal(Deal { hole, board: s.deal().board }).expect("different cards")
    }

    /// Our chips at the end if we make this move and choose anew each time that it is our turn again.
    fn play_on(&mut self, deal: &mut Dealt<'a>, action: Action, us: usize, followed: &Followed) -> f64 {
        if action == Action::Fold {
            return lost(&deal.at, us);
        }
        let mut s = deal.at.clone();
        s.apply(action).expect("a legal move");
        let mut turns = [0u8; SEATS];
        while let Some(p) = s.current_player() {
            turns[p] += 1;
            let action = if p == us { self.later(&s, followed) } else { deal.acts(&s, p, &mut deal.dice(p, turns[p])) };
            if p == us && action == Action::Fold {
                return lost(&s, us);
            }
            s.apply(action).expect("a legal move");
        }
        s.payouts(&EvalRanker).expect("the hand is over")[us] as f64
    }

    /// Our move at a later spot, by what the table can see there and our own cards.
    fn later(&mut self, s: &State, followed: &Followed) -> Action {
        let spot = spot(s);
        if let Some(action) = self.kept.get(&spot) {
            return *action;
        }
        let us = s.current_player().expect("our turn");
        let seed = mix(self.seed, spot);
        let mut probs = ActionProbs::new();
        self.file.chances(&PublicState::new(s), self.hand, &mut probs);
        let home = probs.sample(Dice::new(seed).unit()).expect("the file has a move");
        let mut followed = followed.clone();
        followed.follow(s, us);
        let others = self.others(s);
        let asked = [Asked { hand: self.hand, homes: vec![home] }];
        let action = judge_by(s, &others, &[0], &asked, &mut followed, self.file, &self.later, seed, &Clock::default())[0][0];
        self.kept.insert(spot, action);
        action
    }
}

/// The mean of `a` over `b`, deal by deal, and its standard error.
fn gain(a: &[f64], b: &[f64]) -> (f64, f64) {
    let n = a.len().min(b.len()) as f64;
    let d = || a.iter().zip(b).map(|(a, b)| a - b);
    let mean = d().sum::<f64>() / n;
    (mean, (d().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
}
