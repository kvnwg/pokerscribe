//! What one bot wins more than another from a turn of two players on, over every hand that both could hold: for two searchers whose words differ on the turn and the river alone
//! ([`crate::forks::Job::turns`]; `docs/research/runs/exam/thinker/more_sizes/README.md`, "The kit").
//!
//! Every line of play is followed for both bots at once, each hand by its own chances. No cards of theirs are dealt and no dice are thrown, so what is left of luck is which spots come up
//! and which river cards.
//!
//! - **Which river cards:** so many of them, drawn once for a spot, the same for both bots and after every line ([`Late::rivers`]). An all-in on the turn is worked out over all of them.
//! - **What isn't exact:** a line that comes up more rarely than [`Late::rare`] of the spot is played on by the file, for both bots. The cards of those who folded are known, as in
//!   [`crate::forks`]: no hand and no river card can have them.

use std::sync::Arc;

use arena::mix;
use lbr::{card_mask, PublicState};
use nlhe::{Action, Card, Rng, State, Street};
use search::cards::{combo_cards, NUM_COMBOS};
use search::over::raises;
use search::quality::rest::{oddness, Hands, Moves};
use search::real::{config, rebuild};

use crate::forks::{Shared, Together, HERO};
use crate::people::unit;

/// Somebody who says its chances: move by move, and for all its hands at a decision at once.
#[derive(Clone)]
pub struct Who {
    pub says: Shared,
    pub moves: Arc<dyn Moves + Send + Sync>,
}

struct Asked(Shared);

impl Moves for Asked {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        Together(&self.0).moves(public, hands, weights)
    }
}

impl Who {
    pub fn new(says: Shared) -> Who {
        Who { moves: Arc::new(Asked(Arc::clone(&says))), says }
    }
}

pub struct Late {
    /// What plays on in rare lines.
    pub file: Shared,
    pub ours: [Who; 2],
    pub theirs: Who,
    /// They think for seconds, so in rare lines the file plays for them too.
    pub slow: bool,
    /// Who plays in his place from the first bet of ours on that our file doesn't make there ([`oddness`]), but in rare lines.
    pub wakes: Option<Who>,
    pub rivers: usize,
    pub rare: f64,
}

impl Late {
    /// What each of the two wins from `state` on, the start of a turn or a river of two, less what the seat had put in. `mine` and `theirs` are both players' chances to be here with
    /// each hand, `gone` the cards that nobody can have.
    pub fn worth(&self, state: &State, him: usize, gone: u64, mine: &[f64], theirs: &[f64], seed: u64) -> [f64; 2] {
        let all = dot(mine, &meets(theirs));
        if all <= 0.0 {
            return [0.0; 2];
        }
        let free: Vec<Card> = (0..52).filter(|&c| gone & (1 << c) == 0).collect();
        let (mut cards, mut rng) = (free.clone(), Rng::new(mix(seed, 51)));
        let count = self.rivers.clamp(1, cards.len());
        for i in 0..count {
            let j = i + (unit(&mut rng) * (cards.len() - i) as f64) as usize;
            cards.swap(i, j);
        }
        cards.truncate(count);
        let mut walk = Walk { job: self, him, free, cards, boards: (0..52).map(|_| None).collect(), whole: (state.street() == Street::River).then(|| Hands::on(state.board())), all };
        let values = walk.go(state, At { theirs: theirs.to_vec(), mine: [mine.to_vec(), mine.to_vec()], file: false, awake: false });
        values.map(|v| dot(&v, mine) / all)
    }
}

struct Walk<'a> {
    job: &'a Late,
    him: usize,
    /// The cards that nobody is known to have.
    free: Vec<Card>,
    /// The river cards that are looked at.
    cards: Vec<Card>,
    /// By river card, the hands that it leaves.
    boards: Vec<Option<Hands>>,
    /// The same if the river was there at the start.
    whole: Option<Hands>,
    /// All pairs of hands that can meet at the start, weighted.
    all: f64,
}

/// Both players' chances to be here with each of the 1,326 hands, ours for each bot, whether the line is too rare to think about, and whether he is awake ([`Late::wakes`]).
struct At {
    theirs: Vec<f64>,
    mine: [Vec<f64>; 2],
    file: bool,
    awake: bool,
}

/// For each of the two bots what each hand of ours wins from here on, against all hands of his together.
type Values = [Vec<f64>; 2];

impl Walk<'_> {
    fn go(&mut self, state: &State, at: At) -> Values {
        let Some(seat) = state.current_player() else { return self.end(state, &at.theirs) };
        if self.whole.is_none() && state.street() == Street::River && state.history().last().is_some_and(|m| m.street == Street::Turn) {
            return self.river(state, at);
        }
        self.decision(state, seat, at)
    }

    fn river(&mut self, state: &State, at: At) -> Values {
        let (cards, mut sum) = (self.cards.clone(), nothing());
        // A pair of hands leaves so many of the free cards, and each of them comes equally often.
        let times = self.free.len() as f64 / cards.len() as f64 / (self.free.len() - 4) as f64;
        for card in cards {
            let mut board = state.board()[..4].to_vec();
            board.push(card);
            let dealt = rebuild(&config(&PublicState::new(state)), state.history(), &board);
            let on = |w: &[f64]| without(w, 1 << card);
            let values = {
                let at = At { theirs: on(&at.theirs), mine: at.mine.each_ref().map(|m| on(m)), ..at };
                self.board(&dealt);
                self.decision(&dealt, dealt.current_player().expect("both have chips"), at)
            };
            for (s, v) in sum.iter_mut().zip(values) {
                s.iter_mut().zip(v).enumerate().filter(|(h, _)| card_mask(&combo_cards(*h)) & (1 << card) == 0).for_each(|(_, (s, v))| *s += times * v);
            }
        }
        sum
    }

    fn decision(&mut self, state: &State, seat: usize, at: At) -> Values {
        let (job, public) = (self.job, PublicState::new(state));
        let meets_his = meets(&at.theirs);
        let share = at.mine.iter().map(|m| dot(m, &meets_his)).fold(0.0, f64::max) / self.all;
        let mut sum = nothing();
        if share <= 0.0 {
            return sum;
        }
        let file = at.file || share < job.rare;
        let ask = |who: &dyn Moves, weights: &[f64]| -> Vec<(Action, Vec<f64>)> {
            let live: Vec<usize> = (0..NUM_COMBOS).filter(|&h| weights[h] > 0.0).collect();
            let hands: Vec<[Card; 2]> = live.iter().map(|&h| combo_cards(h)).collect();
            let has: Vec<f64> = live.iter().map(|&h| weights[h]).collect();
            let spread = |p: Vec<f64>| {
                let mut out = vec![0.0; NUM_COMBOS];
                live.iter().zip(p).for_each(|(&h, p)| out[h] = p);
                out
            };
            who.moves(&public, &hands, &has).into_iter().map(|(a, p)| (a, spread(p))).collect()
        };
        let plain = Together(&job.file);
        if seat == self.him {
            let who: &dyn Moves = match &job.wakes {
                Some(wakes) if at.awake && !file => &*wakes.moves,
                _ if file && job.slow => &plain,
                _ => &*job.theirs.moves,
            };
            for (action, p) in ask(who, &at.theirs) {
                let theirs = times(&at.theirs, &p);
                let values = self.after(state, action, At { theirs, mine: at.mine.clone(), file, awake: at.awake });
                add(&mut sum, values);
            }
            return sum;
        }
        // Whoever can't be here isn't asked. In a rare line both play as the file.
        let comes = at.mine.each_ref().map(|m| m.iter().any(|x| *x > 0.0));
        let plays: [Vec<(Action, Vec<f64>)>; 2] = std::array::from_fn(|k| match (comes[k], file) {
            (false, _) => vec![],
            (_, true) => ask(&plain, &at.mine[k]),
            _ => ask(&*job.ours[k].moves, &at.mine[k]),
        });
        let mut actions: Vec<Action> = vec![];
        for a in plays.iter().flatten().map(|x| x.0) {
            if !actions.contains(&a) {
                actions.push(a);
            }
        }
        let never = vec![0.0; NUM_COMBOS];
        let known = if job.wakes.is_some() && !at.awake && !file && actions.iter().any(|a| matches!(a, Action::RaiseTo(_))) {
            let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).filter(|&h| at.mine.iter().any(|m| m[h] > 0.0)).map(combo_cards).collect();
            Some(raises(&*job.file, &public, &hands))
        } else {
            None
        };
        for action in actions {
            let chance = plays.each_ref().map(|play| play.iter().find(|x| x.0 == action).map_or(&never, |x| &x.1));
            let mine = std::array::from_fn(|k| times(&at.mine[k], chance[k]));
            let awake = at.awake || known.as_ref().is_some_and(|known| oddness(&public, action, known.iter().copied()) > 0);
            let values = self.after(state, action, At { theirs: at.theirs.clone(), mine, file, awake });
            add(&mut sum, std::array::from_fn(|k| times(&values[k], chance[k])));
        }
        sum
    }

    fn after(&mut self, state: &State, action: Action, at: At) -> Values {
        let mut next = state.clone();
        next.apply(action).expect("a legal move");
        self.go(&next, at)
    }

    fn board(&mut self, state: &State) -> usize {
        let card = state.board()[4] as usize;
        self.boards[card].get_or_insert_with(|| Hands::on(state.board()));
        card
    }

    fn end(&mut self, state: &State, theirs: &[f64]) -> Values {
        let (pot, paid) = (state.pot() as f64, state.committed()[HERO] as f64);
        let folded = |wins: f64| meets(theirs).into_iter().map(|m| wins * m).collect::<Vec<f64>>();
        let one = if state.is_folded(HERO) {
            folded(-paid)
        } else if state.is_folded(self.him) {
            folded(pot - paid)
        } else if state.history().last().is_some_and(|m| m.street == Street::River) {
            let hands = match &self.whole {
                Some(hands) => hands,
                None => self.boards[state.board()[4] as usize].as_ref().expect("this river is looked at"),
            };
            showdown(hands, theirs, pot, paid)
        } else {
            // All in on the turn: every river card.
            let mut sum = vec![0.0; NUM_COMBOS];
            for &card in &self.free {
                let mut board = state.board()[..4].to_vec();
                board.push(card);
                let hands = self.boards[card as usize].get_or_insert_with(|| Hands::on(&board));
                showdown(hands, theirs, pot, paid).into_iter().zip(&mut sum).for_each(|(v, s)| *s += v / (self.free.len() - 4) as f64);
            }
            sum
        };
        [one.clone(), one]
    }
}

fn showdown(hands: &Hands, theirs: &[f64], pot: f64, paid: f64) -> Vec<f64> {
    let reach: Vec<f64> = hands.combos.iter().map(|&c| theirs[c]).collect();
    let ((wins, ties), meets) = (hands.against(&reach), hands.meets(&reach));
    let mut out = vec![0.0; NUM_COMBOS];
    hands.combos.iter().enumerate().for_each(|(h, &c)| out[c] = pot * (wins[h] + 0.5 * ties[h]) - paid * meets[h]);
    out
}

fn nothing() -> Values {
    [vec![0.0; NUM_COMBOS], vec![0.0; NUM_COMBOS]]
}

fn add(sum: &mut Values, values: Values) {
    sum.iter_mut().zip(values).for_each(|(s, v)| s.iter_mut().zip(v).for_each(|(s, v)| *s += v));
}

fn times(a: &[f64], b: &[f64]) -> Vec<f64> {
    a.iter().zip(b).map(|(x, y)| x * y).collect()
}

fn dot(a: &[f64], b: &[f64]) -> f64 {
    a.iter().zip(b).map(|(x, y)| x * y).sum()
}

/// These weights without the hands that hold one of the cards in `mask`.
fn without(weights: &[f64], mask: u64) -> Vec<f64> {
    weights.iter().enumerate().map(|(h, &w)| if card_mask(&combo_cards(h)) & mask == 0 { w } else { 0.0 }).collect()
}

/// For each hand, how much of `reach` it can meet: the hands that share no card with it.
fn meets(reach: &[f64]) -> Vec<f64> {
    let (mut total, mut card) = (0.0, [0.0; 52]);
    for (h, &x) in reach.iter().enumerate().filter(|x| *x.1 != 0.0) {
        let [a, b] = combo_cards(h);
        total += x;
        card[a as usize] += x;
        card[b as usize] += x;
    }
    (0..NUM_COMBOS)
        .map(|h| {
            let [a, b] = combo_cards(h);
            total - card[a as usize] - card[b as usize] + reach[h]
        })
        .collect()
}
