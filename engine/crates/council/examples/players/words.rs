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

/// `sums` as chances, each row leaning on the one that `on` gives for it, as if that were `lean` decisions.
fn leaning(sums: &[[f64; 4]], lean: f64, on: impl Fn(usize) -> [f64; 4]) -> Vec<[f32; 4]> {
    let row = |(i, row): (usize, &[f64; 4])| {
        let (n, on) = (row.iter().sum::<f64>() + lean, on(i));
        std::array::from_fn(|k| ((row[k] + lean * on[k]) / n) as f32)
    };
    sums.iter().enumerate().map(row).collect()
}

/// What was counted, by the rows of [`Cut::Types`].
pub struct Coarse(Vec<Vec<[f64; 4]>>);

impl Coarse {
    /// Tables that do each thing as often in every kind of spot as was counted, but with the hands that `start` would do it with.
    pub fn often(&self, start: &Table) -> Vec<Arc<Table>> {
        self.0.iter().map(|sums| Arc::new(Table { cut: Cut::Types, chances: by_spot(sums, 1e12, start) })).collect()
    }

    /// As [`Counting::tables`] with [`Cut::Types`] and somebody to lean on.
    pub fn tables(&self, crowd: &Table) -> Vec<Arc<Table>> {
        self.0.iter().map(|sums| Arc::new(Table { cut: Cut::Types, chances: leaning(sums, LEAN, |i| crowd.chances[i].map(f64::from)) })).collect()
    }
}

/// The rows of [`Cut::Types`] from those of [`Cut::Fine`].
fn coarse(fine: &[[f64; 4]]) -> Vec<[f64; 4]> {
    let mut coarse = vec![[0f64; 4]; CELLS * STARTS];
    fine.iter().enumerate().for_each(|(i, row)| {
        let to = i / STARTS / PRICES * STARTS + i % STARTS;
        coarse[to].iter_mut().zip(row).for_each(|(a, b)| *a += b);
    });
    coarse
}

/// As [`leaning`], but the whole spot is learned first: `on`'s rows of a spot are moved until together they do each thing as often as was seen there, as if `on` had been right in
/// [`LEAN_SPOT`] decisions more. A few evenings say a lot about a spot and little about one kind of hand in it.
fn by_spot(sums: &[[f64; 4]], lean: f64, on: &Table) -> Vec<[f32; 4]> {
    let mut chances = Vec::with_capacity(sums.len());
    for (sums, on) in sums.chunks(STARTS).zip(on.chances.chunks(STARTS)) {
        let mut moved: Vec<[f64; 4]> = on.iter().map(|x| x.map(f64::from)).collect();
        // By what is done: how often it was seen, against how often these rows say.
        for _ in 0..4 {
            let (mut seen, mut said) = ([LEAN_SPOT / 4.0; 4], [LEAN_SPOT / 4.0; 4]);
            for (row, on) in sums.iter().zip(&moved) {
                let n: f64 = row.iter().sum();
                (0..4).for_each(|k| {
                    seen[k] += row[k];
                    said[k] += n * on[k];
                });
            }
            for row in &mut moved {
                let new: [f64; 4] = std::array::from_fn(|k| row[k] * seen[k] / said[k]);
                let sum: f64 = new.iter().sum();
                *row = new.map(|x| x / sum.max(1e-12));
            }
        }
        chances.extend(sums.iter().zip(&moved).map(|(row, on)| {
            let n = row.iter().sum::<f64>() + lean;
            std::array::from_fn::<f32, 4, _>(|k| ((row[k] + lean * on[k]) / n) as f32)
        }));
    }
    chances
}

const LEAN_SPOT: f64 = 4.0;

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

    /// Without the prices.
    pub fn coarsely(self) -> Coarse {
        Coarse(self.sums.iter().map(|x| coarse(x)).collect())
    }

    /// Where a kind of hand hardly came up, a row leans on the same one without the price, that one on the `crowd`'s, and the crowd's on the whole spot.
    pub fn tables(self, cut: Cut, crowd: Option<&Table>) -> Vec<Arc<Table>> {
        let of = |fine: Vec<[f64; 4]>| {
            let coarse = coarse(&fine);
            let spots: Vec<[f64; 4]> = coarse
                .chunks(STARTS)
                .map(|rows| {
                    let mut all = [0.05, 0.07, 0.04, 0.02];
                    rows.iter().for_each(|row| all.iter_mut().zip(row).for_each(|(a, b)| *a += b));
                    let sum: f64 = all.iter().sum();
                    all.map(|x| x / sum)
                })
                .collect();
            let chances = leaning(&coarse, LEAN, |i| crowd.map_or(spots[i / STARTS], |c| c.chances[i].map(f64::from)));
            let chances = if cut == Cut::Types { chances } else { leaning(&fine, LEAN, |i| chances[i / STARTS / PRICES * STARTS + i % STARTS].map(f64::from)) };
            Arc::new(Table { cut, chances })
        };
        self.sums.into_iter().map(of).collect()
    }
}

/// What our chair saw of the others: every hand's moves, and at a showdown the cards of whoever stayed in.
#[derive(Default)]
pub struct Watched {
    /// For each player and hand with a move in it.
    lines: Vec<Line>,
    /// How high they raised, by kind of bet ([`council::doubles::Sizes::size`]).
    raises: [Vec<f32>; 6],
    people: usize,
}

struct Line {
    /// Whose hand it was: everybody who was ever watched has a number.
    who: usize,
    /// Hands the player can hold for all we saw: one if it was shown, else all that don't clash with the board and with our own cards.
    shown: Option<usize>,
    dead: u64,
    moves: Vec<(usize, Arc<Vec<u8>>, Did)>,
}

impl Watched {
    /// Watches so many hands of the five, with `plain` in our chair.
    pub fn watch(&mut self, plain: Agent, five: Vec<Agent>, hands: u64, seed: u64) {
        let usual = SessionConfig::new(seed, 1);
        let game = Config::new(&[usual.stack; 6], usual.small_blind, usual.big_blind, 0, 0).expect("a table");
        let mut players: Vec<Box<dyn Player>> = std::iter::once(plain).chain(five).map(|x| x.player()).collect();
        players.iter_mut().for_each(|p| p.begin_session(0));
        self.people += 5;
        let (mut ids, mut decisions) = ((0..6).collect::<Vec<u32>>(), arena::Decisions::new());
        for h in 0..hands {
            let deal = mix(seed, h);
            let seeds: Vec<u64> = ids.iter().map(|&id| mix(mix(deal, 1), id as u64)).collect();
            let hand = arena::play_hand_known(&game, &nlhe::Rake::NONE, nlhe::Deal::from_seed(deal, 6, 0), &mut players, &seeds, &ids, &mut decisions).expect("a seeded deal is valid");
            self.see(&game, &hand.state, &ids);
            players.rotate_right(1);
            ids.rotate_right(1);
        }
    }

    /// One hand that is over. `ids`: who sat where, 0 is us.
    pub fn see(&mut self, game: &Config, s: &State, ids: &[u32]) {
        let us = ids.iter().position(|&id| id == 0).expect("we sit somewhere");
        let before = self.people - 5;
        let mut at = State::new(game, *s.deal()).expect("the same cards");
        let mut moves: Vec<Vec<(usize, Arc<Vec<u8>>, Did)>> = vec![vec![]; s.num_players()];
        for m in s.history() {
            if m.seat as usize != us {
                moves[m.seat as usize].push((Cut::Types.cell(&at), columns(at.board()), Did::of(m.action)));
                if let Action::RaiseTo(to) = m.action {
                    let (kind, by) = council::doubles::Sizes::size(&at, &Facts::of(&at), to as f64);
                    self.raises[kind].push(by);
                }
            }
            at.apply(m.action).expect("a legal move");
        }
        let showdown = s.active_mask().count_ones() >= 2;
        for (seat, moves) in moves.into_iter().enumerate().filter(|x| !x.1.is_empty()) {
            let shown = (showdown && !s.is_folded(seat)).then(|| Starts::get().at(s.hole_cards(seat)));
            self.lines.push(Line { who: before + ids[seat] as usize - 1, shown, dead: mask(s.board()) | mask(&s.hole_cards(us)), moves });
        }
    }

    /// For somebody who sees the hands of one evening one by one.
    pub fn evening() -> Watched {
        Watched { people: 5, ..Watched::default() }
    }

    pub fn and(mut self, other: Watched) -> Watched {
        self.lines.extend(other.lines.into_iter().map(|x| Line { who: x.who + self.people, ..x }));
        self.people += other.people;
        self.raises.iter_mut().zip(other.raises).for_each(|(a, b)| a.extend(b));
        self
    }

    /// Raises as high as those that were seen.
    pub fn sizes(&self) -> council::doubles::Sizes {
        council::doubles::Sizes::of(self.raises.clone(), &files().sizes)
    }

    /// Goes round once: which hands were likely by each table, and what was done with them. By table, the decisions by row; and by person and table, how well it foretells them.
    /// `says`: by person, how much each table counts.
    fn round(&self, tables: &[Arc<Table>], says: &[Vec<f64>]) -> (Vec<Vec<[f64; 4]>>, Vec<Vec<f64>>) {
        let part = |lines: &[Line]| {
            let mut sums = vec![vec![[0f64; 4]; CELLS * STARTS]; tables.len()];
            let mut fits = vec![vec![0f64; tables.len()]; self.people];
            let (mut start, mut weights) = (vec![0f64; HANDS], vec![0f64; HANDS]);
            for line in lines {
                match line.shown {
                    Some(hand) => {
                        start.fill(0.0);
                        start[hand] = 1.0;
                    }
                    None => start.iter_mut().zip(&Starts::get().hands).for_each(|(w, h)| *w = if line.dead & mask(h) == 0 { 1.0 } else { 0.0 }),
                }
                let live: f64 = start.iter().sum();
                for (t, table) in tables.iter().enumerate() {
                    weights.copy_from_slice(&start);
                    for (cell, columns, did) in &line.moves {
                        let row: [f64; STARTS] = std::array::from_fn(|c| (table.chances[cell * STARTS + c][*did as usize] as f64).max(council::invented::LEAST));
                        weights.iter_mut().zip(columns.iter()).for_each(|(w, &c)| *w *= row[c as usize]);
                    }
                    let sum: f64 = weights.iter().sum();
                    fits[line.who][t] += (sum / live).ln();
                    let say = says[line.who][t] / sum;
                    if says[line.who][t] > 1e-6 {
                        for (cell, columns, did) in &line.moves {
                            weights.iter().zip(columns.iter()).filter(|x| *x.0 > 0.0).for_each(|(w, &c)| sums[t][cell * STARTS + c as usize][*did as usize] += w * say);
                        }
                    }
                }
            }
            (sums, fits)
        };
        std::thread::scope(|scope| {
            let parts: Vec<_> = self.lines.chunks(self.lines.len().div_ceil(4).max(1)).map(|lines| scope.spawn(|| part(lines))).collect();
            let add = |mut a: (Vec<Vec<[f64; 4]>>, Vec<Vec<f64>>), b: (Vec<Vec<[f64; 4]>>, Vec<Vec<f64>>)| {
                a.0.iter_mut().flatten().flatten().zip(b.0.iter().flatten().flatten()).for_each(|(a, b)| *a += b);
                a.1.iter_mut().flatten().zip(b.1.iter().flatten()).for_each(|(a, b)| *a += b);
                a
            };
            parts.into_iter().map(|x| x.join().expect("a part")).reduce(add).expect("something was seen")
        })
    }

    /// The one table that makes what was seen the most likely. Each row leans on `start`'s as if that were `lean` decisions.
    pub fn table(&self, start: &Arc<Table>, lean: f64, rounds: usize) -> Arc<Table> {
        let says = vec![vec![1.0]; self.people];
        (0..rounds).fold(Arc::clone(start), |table, _| {
            let (sums, _) = self.round(&[table], &says);
            Arc::new(Table { cut: Cut::Types, chances: by_spot(&sums[0], lean, start) })
        })
    }

    /// Four habits of everybody: how often they stay in and how often they raise, before the flop and after it.
    fn habits(&self) -> Vec<[f64; 4]> {
        let mut n = vec![[[1.0, 2.0]; 4]; self.people];
        for line in &self.lines {
            for (cell, _, did) in &line.moves {
                let at = if *cell < learned::BEFORE { 0 } else { 2 };
                for (k, yes) in [(at, *did != Did::Fold), (at + 1, *did == Did::Raise)] {
                    n[line.who][k][0] += yes as u8 as f64;
                    n[line.who][k][1] += 1.0;
                }
            }
        }
        let mut habits: Vec<[f64; 4]> = n.into_iter().map(|x| x.map(|[yes, all]| yes / all)).collect();
        for k in 0..4 {
            let mean = habits.iter().map(|x| x[k]).sum::<f64>() / habits.len() as f64;
            let spread = (habits.iter().map(|x| (x[k] - mean).powi(2)).sum::<f64>() / habits.len() as f64).sqrt().max(1e-6);
            habits.iter_mut().for_each(|x| x[k] = (x[k] - mean) / spread);
        }
        habits
    }

    /// So many tables, for the types that these people fall into. They begin with people of like habits, the first ones as far apart as can be, and lean on the table of all.
    pub fn types(&self, all: &Arc<Table>, count: usize, lean: f64, rounds: usize) -> Vec<Arc<Table>> {
        let habits = self.habits();
        let far = |a: &[f64; 4], b: &[f64; 4]| a.iter().zip(b).map(|(a, b)| (a - b).powi(2)).sum::<f64>();
        let mut middles = vec![[0.0; 4]];
        while middles.len() < count + 1 {
            let least = |x: &[f64; 4]| middles.iter().map(|m| far(x, m)).fold(f64::MAX, f64::min);
            middles.push(*habits.iter().max_by(|a, b| least(a).total_cmp(&least(b))).expect("somebody was watched"));
        }
        middles.remove(0);
        let near = |x: &[f64; 4], middles: &[[f64; 4]]| (0..middles.len()).min_by(|&a, &b| far(x, &middles[a]).total_cmp(&far(x, &middles[b]))).expect("a middle");
        for _ in 0..20 {
            let mut sums = vec![([0.0; 4], 0.0); count];
            for x in &habits {
                let (sum, n) = &mut sums[near(x, &middles)];
                sum.iter_mut().zip(x).for_each(|(a, b)| *a += b);
                *n += 1.0;
            }
            middles.iter_mut().zip(sums).filter(|x| x.1.1 > 0.0).for_each(|(m, (sum, n))| *m = sum.map(|x| x / n));
        }
        let mut says: Vec<Vec<f64>> = habits.iter().map(|x| (0..count).map(|k| (k == near(x, &middles)) as u8 as f64).collect()).collect();
        let mut tables = vec![Arc::clone(all); count];
        for _ in 0..rounds {
            let (sums, _) = self.round(&tables, &says);
            tables = sums.iter().map(|sums| Arc::new(Table { cut: Cut::Types, chances: by_spot(sums, lean, all) })).collect();
            let (_, fits) = self.round(&tables, &vec![vec![0.0; count]; self.people]);
            says = fits
                .into_iter()
                .map(|x| {
                    let best = x.iter().copied().fold(f64::MIN, f64::max);
                    let says: Vec<f64> = x.iter().map(|x| (x - best).exp()).collect();
                    let sum: f64 = says.iter().sum();
                    says.into_iter().map(|x| x / sum).collect()
                })
                .collect();
        }
        tables
    }
}

/// Our own learned types, those of the small stakes.
fn files() -> learned::Types {
    learned::Types::from_bytes(include_bytes!("../../data/types-small.bin")).expect("the file in the repo is whole")
}

/// Tables as types that a council can be lent ([`council::models::lend`]).
pub fn as_types(tables: &[Arc<Table>], sizes: council::doubles::Sizes) -> learned::Types {
    assert!(tables.iter().all(|t| t.cut == Cut::Types), "tables with the price told finely are no types");
    learned::Types::of(tables.len(), |t, cell, column| tables[t].chances[cell * STARTS + column as usize], sizes)
}

/// The mean of our own learned types: where a table starts before anything was seen.
pub fn ours() -> Arc<Table> {
    let types = files().types;
    let (cells, kinds) = (learned::BEFORE + learned::AFTER, council::cards::KINDS);
    let mut chances = vec![[0.25f32; 4]; CELLS * STARTS];
    for cell in 0..cells {
        for column in 0..if cell < learned::BEFORE { STARTS } else { kinds } {
            let rows = types.iter().map(|t| t.row(cell, column as u8));
            chances[cell * STARTS + column] = rows.fold([0f32; 4], |a, b| std::array::from_fn(|k| a[k] + b[k] / types.len() as f32));
        }
    }
    Arc::new(Table { cut: Cut::Types, chances })
}

/// How high somebody raises.
#[derive(Clone, Debug)]
pub enum Sizes {
    /// As one of these would with this hand, drawn anew each time.
    Books(Vec<Model>),
    /// As somebody was seen to.
    Seen(council::doubles::Sizes),
}

/// A player as its table says.
#[derive(Debug)]
pub struct InWords {
    pub table: Arc<Table>,
    pub sizes: Sizes,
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
                let usual = f.bet + 0.7 * (f.pot + f.to_call);
                match &self.sizes {
                    Sizes::Books(books) => {
                        let Model::Open(book) = &books[dice.next() as usize % books.len()] else { unreachable!("open books") };
                        let raised = (0..40).map(|_| book.act(s, dice.next())).find(|a| matches!(a, Action::RaiseTo(_)));
                        raised.unwrap_or_else(|| raise_to(s, usual))
                    }
                    Sizes::Seen(sizes) => sizes.raise(s, &f, &mut dice),
                }
            }
        }
    }
}
