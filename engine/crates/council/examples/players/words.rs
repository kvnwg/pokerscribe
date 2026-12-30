//! What a player's whole strategy comes to in the words that our learned types have (`council::learned`): one row of chances for each kind of spot and kind of hand, and nothing
//! finer. The numbers in the rows are as right as they can be, worked out from the open book over thousands of hands with every hand it could hold. So a seer with these
//! models shows what the words can say, and what they can't. **A measuring tool, never part of a bot** (`docs/research/runs/council/rest/README.md`).

use std::cell::RefCell;
use std::sync::Arc;

use arena::{mix, Agent, Player, SessionConfig, View};
use council::cards::{mask, OnBoard, Starts, HANDS, STARTS};
use council::dice::Dice;
use council::learned;
use council::models::{Model, OpenBook};
use council::spot::{drawn, raise_to, Did, Facts};
use nlhe::{Action, Config, State};

/// How finely spots are told apart.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Cut {
    /// As the learned types do.
    Types,
    /// The price of a bet in steps of a fortieth besides.
    Fine,
}

/// More than there are kinds of spot in [`learned::cell`], and steps of the price.
const CELLS: usize = 128;
const PRICES: usize = 24;

impl Cut {
    fn cell(self, s: &State) -> usize {
        let cell = learned::cell(s);
        assert!(cell < CELLS);
        match self {
            Cut::Types => cell,
            Cut::Fine => cell * PRICES + ((Facts::of(s).price() * 40.0) as usize).min(PRICES - 1),
        }
    }
}

/// A row leans on a coarser one as if that were so many decisions with this kind of hand.
const LEAN: f64 = 0.3;

/// `sums` as chances, each row leaning on the one that `on` gives for it.
fn leaning(sums: &[[f64; 4]], on: impl Fn(usize) -> [f64; 4]) -> Vec<[f32; 4]> {
    let row = |(i, row): (usize, &[f64; 4])| {
        let (n, on) = (row.iter().sum::<f64>() + LEAN, on(i));
        std::array::from_fn(|k| ((row[k] + LEAN * on[k]) / n) as f32)
    };
    sums.iter().enumerate().map(row).collect()
}

/// Sits in our chair in every second hand, so that the others are seen in spots that a good player seldom puts them in.
struct Wild;

impl Player for Wild {
    fn act(&mut self, view: &View<'_>) -> Action {
        let s = blueprint::seat::visible_state(view);
        let (f, mut dice) = (Facts::of(&s), Dice::new(view.seed()));
        match dice.unit() {
            x if x < 0.4 => raise_to(&s, f.bet + dice.between(0.3, 1.8) * (f.pot + f.to_call)),
            x if x < 0.8 => council::spot::check_or_call(&f),
            _ => council::spot::check_or_fold(&f),
        }
    }
}

/// By kind of spot and of hand: the chances of folding, checking, calling and raising.
#[derive(Debug)]
pub struct Table {
    cut: Cut,
    chances: Vec<[f32; 4]>,
}

/// By hand, which column of the table it has on this board. Kept, because the same board is asked again and again.
fn columns(board: &[nlhe::Card]) -> Arc<Vec<u8>> {
    type Kept = Vec<(Vec<nlhe::Card>, Arc<Vec<u8>>)>;
    thread_local!(static SEEN: RefCell<Kept> = const { RefCell::new(vec![]) });
    SEEN.with_borrow_mut(|seen| {
        if let Some(x) = seen.iter().find(|x| x.0 == board) {
            return Arc::clone(&x.1);
        }
        let new = Arc::new(if board.is_empty() { Starts::get().start.to_vec() } else { OnBoard::new(board).kind.to_vec() });
        if seen.len() >= 8 {
            seen.remove(0);
        }
        seen.push((board.to_vec(), Arc::clone(&new)));
        new
    })
}

/// Hands played and counted, for a table for each of the five or one for all together.
pub struct Counting {
    /// As finely as [`Cut::Fine`].
    sums: Vec<Vec<[f64; 4]>>,
}

impl Counting {
    pub fn new(tables: usize) -> Counting {
        Counting { sums: vec![vec![[0.0; 4]; CELLS * PRICES * STARTS]; tables] }
    }

    /// Both together, table by table.
    pub fn and(mut self, other: Counting) -> Counting {
        self.sums.iter_mut().flatten().zip(other.sums.into_iter().flatten()).for_each(|(a, b)| a.iter_mut().zip(b).for_each(|(a, b)| *a += b));
        self
    }

    /// Plays `hands` hands of the five, whose books are `books`, with `plain` in our chair, and counts what each could have done. With one table everybody goes into it.
    pub fn play(&mut self, plain: Agent, players: Vec<Agent>, books: &[Model], hands: u64, seed: u64) {
        let usual = SessionConfig::new(seed, 1);
        let game = Config::new(&[usual.stack; 6], usual.small_blind, usual.big_blind, 0, 0).expect("a table");
        let mut players: Vec<Box<dyn Player>> = std::iter::once(plain).chain(players).map(|x| x.player()).collect();
        players.iter_mut().for_each(|p| p.begin_session(0));
        let mut other: Box<dyn Player> = Box::new(Wild);
        let (mut ids, mut decisions) = ((0..6).collect::<Vec<usize>>(), arena::Decisions::new());
        for h in 0..hands {
            let deal = mix(seed, h);
            let seeds: Vec<u64> = ids.iter().map(|&id| mix(mix(deal, 1), id as u64)).collect();
            let names: Vec<u32> = ids.iter().map(|&id| id as u32).collect();
            let hand = arena::play_hand_known(&game, &nlhe::Rake::NONE, nlhe::Deal::from_seed(deal, 6, 0), &mut players, &seeds, &names, &mut decisions).expect("a seeded deal is valid");
            let ours = ids.iter().position(|&id| id == 0).expect("we sit somewhere");
            std::mem::swap(&mut players[ours], &mut other);
            self.count(&game, &hand.state, &ids, books);
            players.rotate_right(1);
            ids.rotate_right(1);
        }
    }

    /// Every decision counts once, spread over the hands that the player may hold there.
    fn count(&mut self, game: &Config, s: &State, ids: &[usize], books: &[Model]) {
        let mut at = State::new(game, *s.deal()).expect("the same cards");
        let mut held: Vec<Vec<f64>> = vec![vec![]; ids.len()];
        for m in s.history() {
            let seat = m.seat as usize;
            if let Some(book) = ids[seat].checked_sub(1) {
                let Model::Open(book) = &books[book] else { unreachable!("open books") };
                let range = &mut held[seat];
                if range.is_empty() {
                    *range = vec![1.0; HANDS];
                }
                let dead = mask(at.board());
                range.iter_mut().zip(&Starts::get().hands).filter(|x| dead & mask(x.1) != 0).for_each(|(w, _)| *w = 0.0);
                let sum: f64 = range.iter().sum();
                if sum > 0.0 {
                    let to = self.sums.len().min(ids[seat]) - 1;
                    let (cell, columns) = (Cut::Fine.cell(&at), columns(at.board()));
                    let free = Facts::of(&at).free();
                    let mut after = vec![];
                    for did in if free { &[Did::Check, Did::Raise][..] } else { &[Did::Fold, Did::Call, Did::Raise] } {
                        let mut weights = range.clone();
                        book.weigh(&at, *did, &mut weights);
                        weights.iter().zip(columns.iter()).filter(|x| *x.0 > 0.0).for_each(|(w, &c)| self.sums[to][cell * STARTS + c as usize][*did as usize] += w / sum);
                        if *did == Did::of(m.action) {
                            after = weights;
                        }
                    }
                    *range = after;
                }
            }
            at.apply(m.action).expect("a legal move");
        }
    }

    /// Where a kind of hand hardly came up, a row leans on the same one without the price, that one on the `crowd`'s, and the crowd's on the whole spot.
    pub fn tables(self, cut: Cut, crowd: Option<&Table>) -> Vec<Arc<Table>> {
        let of = |fine: Vec<[f64; 4]>| {
            let mut coarse = vec![[0f64; 4]; CELLS * STARTS];
            fine.iter().enumerate().for_each(|(i, row)| {
                let to = i / STARTS / PRICES * STARTS + i % STARTS;
                coarse[to].iter_mut().zip(row).for_each(|(a, b)| *a += b);
            });
            let spots: Vec<[f64; 4]> = coarse
                .chunks(STARTS)
                .map(|rows| {
                    let mut all = [0.05, 0.07, 0.04, 0.02];
                    rows.iter().for_each(|row| all.iter_mut().zip(row).for_each(|(a, b)| *a += b));
                    let sum: f64 = all.iter().sum();
                    all.map(|x| x / sum)
                })
                .collect();
            let chances = leaning(&coarse, |i| crowd.map_or(spots[i / STARTS], |c| c.chances[i].map(f64::from)));
            let chances = if cut == Cut::Types { chances } else { leaning(&fine, |i| chances[i / STARTS / PRICES * STARTS + i % STARTS].map(f64::from)) };
            Arc::new(Table { cut, chances })
        };
        self.sums.into_iter().map(of).collect()
    }
}

/// A player as its table says. How high it raises comes from the player itself (`sizes`: one of them, drawn anew each time), so only the words for what it does are looked at.
#[derive(Debug)]
pub struct InWords {
    pub table: Arc<Table>,
    pub sizes: Vec<Model>,
}

impl InWords {
    /// What isn't allowed: a fold becomes a check, anything else staying in.
    fn chances(&self, f: &Facts, cell: usize, column: u8) -> [f64; 4] {
        let row = self.table.chances[cell * STARTS + column as usize].map(f64::from);
        let mut o = if f.free() { [0.0, row[0] + row[1] + row[2], 0.0, row[3]] } else { [row[0], 0.0, row[1] + row[2], row[3]] };
        if !f.can_raise {
            o[if f.free() { 1 } else { 2 }] += std::mem::take(&mut o[3]);
        }
        let sum: f64 = o.iter().sum();
        o.map(|x| x / sum)
    }
}

impl OpenBook for InWords {
    fn weigh(&self, s: &State, did: Did, weights: &mut [f64]) {
        let (f, cell, columns) = (Facts::of(s), self.table.cut.cell(s), columns(s.board()));
        let mut kept = [f64::NAN; STARTS];
        for (w, &c) in weights.iter_mut().zip(columns.iter()).filter(|x| *x.0 > 0.0) {
            let k = &mut kept[c as usize];
            if k.is_nan() {
                *k = self.chances(&f, cell, c)[did as usize].max(council::invented::LEAST);
            }
            *w *= *k;
        }
    }

    fn act(&self, s: &State, seed: u64) -> Action {
        let f = Facts::of(s);
        let hand = s.hole_cards(s.current_player().expect("somebody to act"));
        let mut dice = Dice::new(seed);
        let o = self.chances(&f, self.table.cut.cell(s), learned::column(hand, s.board()));
        match drawn(&o, dice.unit(), if f.free() { 1 } else { 2 }) {
            0 => Action::Fold,
            1 => Action::Check,
            2 => Action::Call,
            _ => {
                let Model::Open(book) = &self.sizes[dice.next() as usize % self.sizes.len()] else { unreachable!("open books") };
                let raised = (0..40).map(|_| book.act(s, dice.next())).find(|a| matches!(a, Action::RaiseTo(_)));
                raised.unwrap_or_else(|| raise_to(s, f.bet + 0.7 * (f.pot + f.to_call)))
            }
        }
    }
}
