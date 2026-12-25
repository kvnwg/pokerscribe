//! Practice players of our own: fresh ones from each of our four makers, none of whom is in the council's library.
//! What the council needs to learn before it plays (how far to trust the notes, how strongly to pull a correction back)
//! is learned on these, **never on the exam's players**. `docs/research/runs/council/reading/PLAN.md`.
//!
//! Each is an open book, so that the truth about it is known to the digit: it acts by its hand's exact place on the board.

use std::cell::RefCell;
use std::sync::Arc;

use nlhe::{Action, Card, State};

use crate::amateur::{Amateur, Holds};
use crate::cards::{Starts, HANDS, NO_DRAW};
use crate::dice::Dice;
use crate::doubles::{self, Doubles};
use crate::invented::Invented;
use crate::learned::{column, Types};
use crate::models::{Boards, Kind, Model, OpenBook};
use crate::spot::{Did, Facts, Seen};

/// One practice player.
#[derive(Clone, Debug)]
pub enum Practice {
    Invented(Invented),
    Amateur(Amateur),
    /// Somebody between two learned types: the first one's part.
    Between(Arc<Types>, [usize; 2], f64),
    Double(Arc<Doubles>, usize),
}

/// Other people than the library's, learned from files of recorded hands that the library's never saw
/// (`docs/research/runs/audit_2026_12_23/programs/pops`, the "odd" ones; no `IPN` folder).
#[derive(Clone, Debug)]
pub struct Others {
    pub types: Vec<Arc<Types>>,
    pub doubles: Vec<Arc<Doubles>>,
}

impl Practice {
    /// A new player of a maker.
    pub fn drawn(kind: Kind, others: &Others, dice: &mut Dice) -> Practice {
        match kind {
            Kind::Invented => Practice::Invented(Invented::drawn(dice)),
            Kind::Amateurs => Practice::Amateur(Amateur::drawn(dice)),
            Kind::Learned => {
                let types = &others.types[dice.below(others.types.len())];
                let n = types.types.len();
                Practice::Between(Arc::clone(types), [dice.below(n), dice.below(n)], dice.unit())
            }
            Kind::People => panic!("no practice players are made of single people"),
            Kind::Doubles => {
                let doubles = &others.doubles[dice.below(others.doubles.len())];
                Practice::Double(Arc::clone(doubles), dice.below(doubles.len()))
            }
            Kind::Wrong => panic!("nobody of kind W is made for practice"),
        }
    }
}

/// Boards kept by each thread.
const KEPT: usize = 16;

/// `f` with this board sorted.
pub(crate) fn on_board<T>(board: &[Card], f: impl FnOnce(&Boards) -> T) -> T {
    thread_local!(static SEEN: RefCell<Vec<(Vec<Card>, std::rc::Rc<Boards>)>> = const { RefCell::new(vec![]) });
    let boards = SEEN.with_borrow_mut(|seen| {
        if let Some(x) = seen.iter().find(|x| x.0 == board) {
            return std::rc::Rc::clone(&x.1);
        }
        let mut boards = Boards::default();
        boards.see(board);
        let boards = std::rc::Rc::new(boards);
        if seen.len() >= KEPT {
            seen.remove(0);
        }
        seen.push((board.to_vec(), std::rc::Rc::clone(&boards)));
        boards
    });
    f(&boards)
}

/// A move of this sort, for [`Seen::new`], which looks at nothing but the sort.
fn some(did: Did, s: &State) -> Action {
    match did {
        Did::Fold => Action::Fold,
        Did::Check => Action::Check,
        Did::Call => Action::Call,
        Did::Raise => Action::RaiseTo(s.max_bet() + 1),
    }
}

impl OpenBook for Practice {
    fn weigh(&self, s: &State, did: Did, weights: &mut [f64]) {
        let o = Seen::new(s, some(did, s));
        on_board(s.board(), |boards| match self {
            Practice::Invented(m) => Model::Invented(m.clone()).weigh(boards, &o, weights),
            Practice::Amateur(m) => Model::Amateur(*m).weigh(boards, &o, weights),
            Practice::Between(types, who, part) => {
                let chance: Vec<f64> = (0..169u8)
                    .map(|k| {
                        let of = |t: usize| if o.street > 0 && k >= 25 { 0.0 } else { types.types[who[t]].chance(&o, k) };
                        part * of(0) + (1.0 - part) * of(1)
                    })
                    .collect();
                let columns = if o.street == 0 { &Starts::get().start } else { &boards.on(o.street).kind };
                weights.iter_mut().zip(columns).for_each(|(w, &k)| *w *= chance[k as usize]);
            }
            Practice::Double(doubles, person) => {
                if o.street == 0 {
                    let before = doubles.before(*person, &o);
                    weights.iter_mut().zip(&Starts::get().start).for_each(|(w, &k)| *w *= before[k as usize]);
                } else {
                    doubles.weigh(*person, &o, boards.on(o.street), weights);
                }
            }
        })
    }

    fn act(&self, s: &State, seed: u64) -> Action {
        let f = Facts::of(s);
        let hand = s.hole_cards(s.current_player().expect("somebody is to act"));
        let i = Starts::get().at(hand);
        debug_assert!(i < HANDS);
        let mut dice = Dice::new(seed);
        on_board(s.board(), |boards| {
            let on = (!s.board().is_empty()).then(|| boards.on(s.street().index()));
            match self {
                Practice::Invented(m) => {
                    let x = on.map_or(Starts::get().place[i], |b| m.worth(b.place[i] as f64, b.draw[i]));
                    m.act(s, &f, x, &mut dice)
                }
                Practice::Amateur(m) => {
                    let holds = match on {
                        None => Holds { place: Starts::get().looks[i], ..Holds::default() },
                        Some(b) => Holds { place: 0.0, made: b.amateur[i], draw: b.draw[i] != NO_DRAW },
                    };
                    m.act(s, &f, &holds, &mut dice)
                }
                Practice::Between(types, who, part) => {
                    let t = who[(dice.unit() >= *part) as usize];
                    types.types[t].act(&types.sizes, s, &f, column(hand, s.board()), &mut dice)
                }
                Practice::Double(doubles, person) => {
                    let h = on.map_or_else(|| doubles::before(hand), |b| doubles::after(b.place[i], b.kind[i]));
                    doubles.act(*person, s, &f, &h, &mut dice)
                }
            }
        })
    }
}
