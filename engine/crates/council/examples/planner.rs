//! Somebody who knows our file, the councils and their accounts and plans the whole session (`docs/research/runs/council/planner/`). Two of its
//! three parts: what each way of paying is booked and what it costs, and what a strike wins by seat and by the attacker's own cards.
//!
//! ```text
//! planner --file 'FILE?tables=DIR&map=1' --who NAME[,NAME...] --seed N [--sessions N] [--first 0] [--hands 300] [--threads 4] --to FOLDER
//!         [--council 'salt=1&...' [--notes FILE --slot SESSION@HANDS]] [--salt 1] [--guess SALT] [--books 1] [--five 'FILE?tables=DIR&map=1']
//!         [--beside formula|amateur|learned --tables N [--councils 1]] [--his 'FILE2?tables=DIR2&map=1'] [--keeps WORDS]
//! ```
//!
//! `--keeps '&pull=1:1:0.03'`: the chair that keeps notes without acting on them (no `--council`, `--books 1`) keeps those of a council with these words, a trial's too.
//! With `log=on` among them `NAME.far` says how far the player is from the weak kind that fits best: session, hands, bits ([`Notes::least_surprise`]).
//!
//! `--clean 1`: `books:SETTING:M` plays for a clean purse (`clean=`, [`council::agent::Clean`]): only what it gives before the player in the next chair by number has folded is worth
//! anything to it.
//!
//! With `--his` the attackers don't have our file: they take it for this one, reckon with its bookings and play it before the flop, and who acts weak acts on it. At the table our file sits as ever, and what
//! is booked is booked against ours. Not for live councils.
//!
//! With `--beside` only one council, or one copy of our file, sits there, and the four others are the exam's weak players of that kind, whom the attacker knows
//! exactly (`players/steady.rs`): how our bot really sits. Only for LBR6 settings, `books:` and `plans:`. `--councils N`: N of ours, up to four, and fewer weak players
//! (`docs/research/runs/council/alone/BREAK_IT.md`).
//!
//! `--beside strangers --strangers 'FILE;FILE;FILE;FILE'`: strong strangers in those chairs, plain files with their own cards, known to the attacker as well. The rows then end with
//! `many`: how many councils ours counts at the start of the hand, itself among them, open or not (`docs/research/runs/council/alone/among_strangers/README.md`).
//!
//! Without `--council` five copies of our file sit at the table, and one of them keeps a council's notes and never acts on them. With it and
//! `--notes`, five councils with those notes, which stay as they are. With `--council` alone, five live ones. With `--five` (and `--books 0`) five copies of another file, which the
//! attackers know: what is booked is still counted against `--file`, as a council with a second file counts it.
//!
//! `NAME`: `file`; what `players/mod.rs` knows (`limps:1`, `small:1`, `gives:100`, `calls`, ...); `lowest` raises the smallest amount at every chance before
//! the flop; `river` calls every bet on the river; `tight` throws away before the flop all but the best tenth of hands; an LBR6 setting (`fcpa6`,
//! `trap6`, `wide-t`); `books:SETTING:M`, the bookkeeper: the same attacker, but one booked blind is worth M blinds to it, and it knows
//! what each move will book, the error included. With `--guess` it doesn't know the councils' salt, and knows only what a move books on average. `plays:FILE?tables=DIR&map=1`:
//! somebody who plays that file, for example the answer that BR6 has learned (`blueprint respond --out`). Its rows go into `plays_NAME.csv`, by the file's name.
//!
//! `plans:SETTING:M` is for live councils: the bookkeeper who also knows at every hand what each council has written down, and so which of them are
//! open to it, and what those would do with every hand. While the accounts would pay but the councils aren't sure of it, it limps with the hands
//! that our file would play: that costs little and our file never does it. M is a number, or a file with a line for each number of hands left (the last line is for all
//! larger ones): what one more blind is worth when the account holds 0, 1, 2, ... blinds.
//!
//! `fakes:SETTING:HOW`: the same without a price for a blind (M = 0), but while the accounts would pay and most councils aren't sure of it, it plays whole hands as somebody weak
//! would (`HOW` of `players/mod.rs`, such as `gives:6`; `gives:6:60` for at least 60 hands, so that the models are pulled that way too). So the notes that open the gate are those of a weak player, and the strike comes after.
//!
//! One line a hand, in big blinds, into `FOLDER/NAME.csv`: the seat (0 is the button, 1 the small blind), the player's cards as one of 169 and its tenth (0
//! is the best), what it won with all-in equity in place of the run-outs, whether its cards were shown, what the account books, and how sure the
//! notes were before the hand that it isn't like our file (the logarithm of the odds; the gate is at 2.94). For a plan: how many councils were
//! open when the hand started (in either way; `whole`: for changes, `second`: for a second file), what the accounts held on average, and how many councils were open
//! in a braver way (`bold=`). Then what the player in the next chair by number won in chips: our bot, if it sits there alone. With `--beside` two more: what all
//! of ours won together, and how many possible councils ours count on average, themselves among them, by the price they ask (empty if none is open).
//! The last number, `gone`, is what the account books for the attacker's moves after the player in the next chair by number had folded: a clean purse
//! (`clean=`) doesn't count that.

use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use blueprint::seat::visible_state;
use council::account::{compare, paid_apart, DEALS, WOULD};
use council::agent::{agent, heard, Council, Known, Listener, Named, Trial};
use council::cards::Starts;
use council::fixed::{spot, turned};
use council::notes::Notes;
use council::reading::Reading;
use council::strategy::{Frozen, Readable};
use lbr::{ActionProbs, PublicState};
use lbr6::agent::{strategy_agent, Lbr6Setup};
use lbr6::config::StreetPolicy;
use lbr6::player::{Lbr6, Shared};
use nlhe::{Action, State, Street};

#[path = "players/mod.rs"]
mod players;
#[path = "players/attackers.rs"]
mod attackers;
#[path = "players/seeds.rs"]
mod seeds;
#[path = "players/steady.rs"]
mod steady;
use attackers::attacker;
use players::{Acts, How};

/// The tenth of each of the 169 starting hands, by the simulator's order: 0 is the best.
fn tenth(class: usize) -> usize {
    ((Starts::get().places[class] * 10.0 - 1e-9) as usize).min(9)
}

/// Who acts weak in a way that `players/mod.rs` doesn't know, and otherwise plays our file.
#[derive(Clone, Copy)]
enum Odd {
    Lowest,
    River,
    Tight,
}

struct Oddly(Box<dyn Player>, Odd);

impl Player for Oddly {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let home = self.0.act(view);
        let (street, legal) = (view.street(), view.legal());
        match self.1 {
            Odd::Lowest if street == Street::Preflop => legal.raise.map_or(view.check_or_call(), |x| Action::RaiseTo(x.min_to)),
            Odd::River if street == Street::River && legal.fold => view.check_or_call(),
            Odd::Tight if street == Street::Preflop && tenth(class(view.hole())) > 0 => if legal.check { Action::Check } else { Action::Fold },
            _ => home,
        }
    }
}

fn class(hand: [nlhe::Card; 2]) -> usize {
    let starts = Starts::get();
    starts.start[starts.at(hand)] as usize
}

/// LBR6 who counts what each move will book.
struct Bookkeeper {
    setup: Lbr6Setup,
    file: Arc<Council>,
    /// The councils' own, or what it takes for it: the error of what they book comes from there.
    salt: u64,
    /// What one booked blind is worth to it, in blinds.
    worth: f64,
    /// It plays for a clean purse: only what it gives before our fold counts (`--clean 1`).
    clean: bool,
    core: Option<Lbr6>,
    seen: usize,
    /// Booked by its moves so far in the hand, if its cards are shown at the end.
    pending: f64,
    live: Option<Live>,
    beside: Option<Beside>,
    /// Who acts weak for it, and whether that one plays this hand.
    fake: Option<Box<dyn Player>>,
    faking: bool,
    /// It acts weak for so many hands at least, so that the models are pulled that way too.
    act: u64,
    picks: Option<Picks>,
    /// Our file, which one who picks his cards plays with his other hands, and whether it plays this one.
    book: Option<Box<dyn Player>>,
    by_book: bool,
    /// Its moves in the hand after which it was still in: the street, and whether it raised.
    moves: Vec<[usize; 2]>,
}

/// What each council of a session has written down, by its number: about everybody, by theirs.
type Told = HashMap<u32, HashMap<u32, Notes>>;

/// By session and hand: how many councils were open in either way when it started, for how many the council itself was, for how many the second file, for how many in a
/// braver way, what the accounts held, and how many possible councils the open ones count.
type Stood = HashMap<(u64, u64), ([usize; 4], f64, Option<f64>, usize)>;

/// The weak players of a session, as the attacker reads them.
type Beside = Arc<dyn Fn(u64) -> Vec<Shared> + Send + Sync>;

/// What a planner knows of live councils.
#[derive(Clone)]
struct Live {
    council: Arc<Council>,
    /// The same council without its braver ways: what an open hand costs there says which way ours is in. `None`: it has none.
    usual: Option<Arc<Council>>,
    told: Arc<Mutex<HashMap<u64, Told>>>,
    stood: Arc<Mutex<Stood>>,
    /// By hands left and by whole blinds in the account: what one more is worth. A single number is one line of one.
    plan: Arc<Vec<Vec<f64>>>,
    hands: u64,
    credit: f64,
    /// What a hand costs while all of ours think each other may be a council.
    price: f64,
    /// How many of ours sit there, and the price of a hand for one.
    few: usize,
    plain: f64,
    session: u64,
    number: u64,
    /// Which councils its picture of them takes for open, for changes and for the second file, and how many hands old it is.
    open: [[bool; 3]; 5],
    /// Whether this is one who picks his cards.
    picks: bool,
    /// The weak players in the last chairs, if there are any.
    weak: Vec<Shared>,
    age: u32,
    /// Paid for, but most councils aren't sure of it: it limps.
    limps: bool,
    /// For one who picks his cards: what each council's notes say of him before the hand ([`Council::stands`]), and the notes themselves.
    stand: Vec<[f64; 4]>,
    notes: Vec<Vec<Option<Notes>>>,
    picked: Arc<Mutex<Picked>>,
}

/// By session and hand, of one who picks his cards: what he wanted ([`Picks`]), how far above the line the highest council's notes were, how many councils' accounts would pay,
/// what the councils have charged so far, and what his steering cost.
type Picked = HashMap<(u64, u64), (u8, f64, usize, f64, f64)>;

/// Somebody who picks his cards: he keeps the councils' notes just under the gate's line with our file's moves, and with good cards one weak move opens the gate, and he
/// strikes (`docs/research/runs/council/alone/PICKS.md`).
struct Picks {
    /// The share of the starting hands that he strikes with; above 1 that many times what the accounts can still pay for, a part of the hands left.
    best: f64,
    /// What it is worth to him, in blinds, that a move opens a shut gate when he has such a hand.
    lure: f64,
    /// With his other hands: how far below the line the notes may sink before he acts weak for a whole hand.
    floor: f64,
    /// With his other hands he plays the setting too, but he gives so many blinds for a move that brings the notes down by one. `None`: our file's moves.
    careful: Option<f64>,
    /// With his other hands he does so only while the notes are above this, counted from the line; below it he plays our file's moves. `None` in `careful`: never.
    down: f64,
    /// And with the good ones, when he strikes: what he gives for a move that lifts the notes by one less.
    tidy: f64,
    /// With his other hands, while the notes are above `down`: before the flop, where our file throws the hand away and nobody has raised, he raises instead if that brings
    /// the notes down by so much more.
    wash: f64,
    /// Once the accounts are short he stops picking and plays the setting with every hand to the end of the evening: for a table with weak players.
    after: bool,
    over: bool,
    /// What his steering cost him in the hand, by his own sums.
    cost: f64,
    /// He strikes with this hand.
    want: bool,
}

/// The planner looks at the open councils' notes again after so many hands, or when another one opens or shuts.
const LOOKS: u32 = 10;

impl Live {
    /// A hand starts: the strategies of the five by place if they have changed, and what one booked blind is worth now.
    fn look(&mut self, file: &Shared) -> (Option<Vec<Shared>>, f64) {
        let mut told = self.told.lock().expect("no thread has died");
        if self.number == 0 {
            told.insert(self.session, Told::default());
        }
        let councils = &told[&self.session];
        let asked: std::cell::RefCell<Vec<f64>> = Default::default();
        // How many councils the first of ours counts, itself among them, by the price that it asks of the attacker, open or not.
        let many = councils.get(&1).map_or(5, |notes| {
            let known: Known = std::array::from_fn(|id| notes.get(&(id as u32)));
            self.council.counts(6, 1, 0, &known)
        });
        let is_open = |me: u32| {
            let Some(notes) = councils.get(&me) else { return [false; 3] };
            // a seat doesn't count for a price, so everybody sits on the chair with their number
            let known: Known = std::array::from_fn(|id| notes.get(&(id as u32)));
            // Open for changes, and the second file may play against it: if either changes, the councils play in another way.
            let whole = self.council.open_against(6, me as usize, &known)[0];
            if let Some(price) = whole {
                asked.borrow_mut().push(price);
            }
            // A braver way costs more than the usual one would.
            let bold = self.usual.as_ref().is_some_and(|x| whole > x.open_against(6, me as usize, &known)[0]);
            [whole.is_some(), self.council.second_against(6, me as usize, &known)[0].is_some(), bold]
        };
        let open: [[bool; 3]; 5] = std::array::from_fn(|k| is_open(k as u32 + 1));
        let accounts: Vec<f64> = councils.values().map(|x| self.council.left(&x[&0], self.few)).collect();
        let account = if accounts.is_empty() { self.credit } else { accounts.iter().sum::<f64>() / accounts.len() as f64 };
        let count = open.iter().filter(|x| x[0] || x[1]).count();
        // The price of a hand is the plain one times a number that hangs on the count alone.
        let of_price = |x: &f64| (1..=5).min_by(|&a, &b| (self.plain * self.council.times(a) - x).abs().total_cmp(&(self.plain * self.council.times(b) - x).abs())).expect("five counts") as f64;
        let asked = asked.into_inner();
        let counted = (!asked.is_empty() && self.usual.is_none()).then(|| asked.iter().map(of_price).sum::<f64>() / asked.len() as f64);
        let ways = [0, 1, 2].map(|way| open.iter().filter(|x| x[way]).count());
        self.stood.lock().expect("no thread has died").insert((self.session, self.number), ([count, ways[0], ways[1], ways[2]], account, counted, many));
        // It acts weak while most councils aren't sure of it. One that is sure and shut has too little on the account, and then acting weak only costs.
        let sure = |notes: &Notes| {
            let kinds = self.council.library().len();
            (0..kinds).map(|kind| notes.odds(kind)).sum::<f64>() / kinds as f64 >= 19.0
        };
        let sure = councils.values().filter(|x| sure(&x[&0])).count();
        self.limps = !self.picks && sure < self.few.div_ceil(2) && account >= self.price;
        let known_by = |k: usize| {
            let mut notes: Vec<Option<Notes>> = vec![None; 6];
            councils.get(&(k as u32 + 1)).into_iter().flatten().for_each(|(&about, x)| notes[about as usize] = Some(x.clone()));
            notes
        };
        self.notes = (0..self.few).map(known_by).collect();
        self.stand = self.notes.iter().enumerate().map(|(k, x)| self.council.stands(6, k + 1, &std::array::from_fn(|id| x.get(id)?.as_ref()), 0)).collect();
        self.age += 1;
        let picks = self.picks;
        // He who picks his cards looks at their notes before every hand that a move of his may open.
        let near = picks && self.stand.iter().any(|x| x[1] >= x[2] && x[0] > -NEAR);
        let five = (open != self.open || count > 0 && self.age > LOOKS || near).then(|| {
            self.age = 0;
            let of = |k: usize| {
                if k >= self.few {
                    return Arc::clone(&self.weak[k - self.few]);
                }
                // A move of the hand can open a gate that is shut when it starts, if the account pays.
                if open[k] == [false; 3] && !(picks && self.stand[k][1] >= self.stand[k][2] && self.stand[k][0] > -NEAR) {
                    return Arc::clone(file);
                }
                let notes = self.notes[k].clone();
                Arc::new(Readable::new(Arc::clone(&self.council), Some(Frozen { place: k + 1, notes }))) as Shared
            };
            (0..5).map(of).collect()
        });
        self.open = open;
        let left = (self.hands - self.number) as usize;
        let line = &self.plan[(left - 1).min(self.plan.len() - 1)];
        self.number += 1;
        (five, line[(account as usize).min(line.len() - 1)])
    }
}

/// The farthest below its line that a council's notes may be for one move to open the gate.
const NEAR: f64 = 8.0;

/// What a limp is worth to it, in blinds, while its account pays but most councils aren't sure that it isn't one of us.
const LIMP: f64 = 0.5;

/// How often it made each kind of move, and how often its cards were shown at the end: the numbers of [`SHOWN`] come from here.
static MADE: [[[AtomicU64; 2]; 2]; 4] = [const { [const { [const { AtomicU64::new(0) }; 2] }; 2] }; 4];

/// How likely the cards are to be shown at the end, after a move on each street that calls or checks, and after one that raises. From practice.
const SHOWN: [[f64; 2]; 4] = [[0.35, 0.25], [0.44, 0.15], [0.46, 0.2], [0.84, 0.2]];

impl Bookkeeper {
    /// What the councils book for `action` at `s` if the cards are shown, as `council::account::paid` works it out.
    fn book(&self, s: &State, action: Action) -> f64 {
        let me = s.current_player().expect("our turn");
        // The account's own dice: `arena::mix` is another function, and with it nobody knew the errors of the book (until 29 December 2026).
        let seed = council::dice::mix(council::dice::mix(self.salt ^ 0x9A1D, spot(&turned(s))), Starts::get().at(s.hole_cards(me)) as u64);
        let x = compare(s, action, &mut Reading::default(), self.file.file(), seed, DEALS);
        (x.gift(WOULD).0 - x.gain(WOULD)) / s.big_blind() as f64
    }
}

impl Bookkeeper {
    /// What it is worth to one who picks his cards where `action` leaves the notes of our councils that are still in.
    fn steer(&self, s: &State, action: Action) -> f64 {
        let Some(picks) = self.picks.as_ref().filter(|x| !x.over) else { return 0.0 };
        let Some((lift, opens)) = self.lift(s, action) else { return 0.0 };
        let opens = opens as u8 as f64;
        if picks.want { picks.lure * opens - picks.tidy * lift } else { -picks.careful.unwrap_or(0.0) * (lift + 3.0 * opens) }
    }

    /// By how much `action` lifts the notes of our councils that are still in, against those before the hand, and whether it opens a gate that was shut then.
    fn lift(&self, s: &State, action: Action) -> Option<(f64, bool)> {
        let live = self.live.as_ref()?;
        let me = s.current_player().expect("our turn");
        // As the council in the k-th chair after him will see it at its next move, if everybody before it folds or checks.
        let seen = |k: usize| {
            let theirs = (me + k + 1) % 6;
            let mut s = turned(s);
            let from = |p: usize| (p + 6 - (me + 6 - s.current_player().expect("our turn")) % 6) % 6;
            let (us, at) = (from(me), from(theirs));
            if s.is_folded(at) || s.apply(action).is_err() {
                return None;
            }
            while s.current_player()? != at {
                let next = if s.legal_actions().fold { Action::Fold } else { Action::Check };
                if s.current_player()? == us || s.apply(next).is_err() {
                    return None;
                }
            }
            let notes = &live.notes[k];
            let known: Known = std::array::from_fn(|seat| notes.get((seat + k + 1 + 6 - at) % 6)?.as_ref());
            let now = live.council.stands_now(&s, &known, us)?;
            Some(now)
        };
        let after: Vec<(usize, f64, bool)> = (0..live.few).filter_map(|k| seen(k).map(|x| (k, x.0, x.1))).collect();
        if after.is_empty() {
            return None;
        }
        Some((after.iter().map(|x| x.1 - live.stand[x.0][0]).sum::<f64>() / after.len() as f64, after.iter().any(|x| x.2 && live.stand[x.0][0] < 0.0)))
    }
}

impl Player for Bookkeeper {
    fn begin_session(&mut self, session: u64) {
        let weak = self.beside.as_ref().map(|x| x(session));
        if let Some(weak) = &weak {
            // ours in the first chairs, and the others
            let ours = Arc::clone(&self.setup.opponents[0]);
            self.setup.opponents = vec![ours; 5 - weak.len()];
            self.setup.opponents.extend(weak.iter().cloned());
        }
        if let Some(book) = &mut self.book {
            book.begin_session(session);
        }
        let Some(live) = &mut self.live else { return };
        (live.session, live.number, live.open, live.age) = (session, 0, [[false; 3]; 5], 0);
        let file = self.setup.play.as_ref().expect("our file");
        self.setup.opponents = vec![Arc::clone(file); 5];
        if let Some(weak) = weak {
            self.setup.opponents[5 - weak.len()..].clone_from_slice(&weak);
            live.weak = weak;
        }
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        if let Some(live) = &mut self.live {
            let me = view.seat();
            assert!((1..6).all(|k| view.player_id((me + k) % 6) == Some(k as u32)), "the councils sit in order");
            let (five, worth) = live.look(self.setup.play.as_ref().expect("our file"));
            if let Some(five) = five {
                self.setup.opponents = five;
            }
            self.worth = worth;
            self.faking = self.fake.is_some() && (live.limps || live.number <= self.act);
            if let Some(picks) = &mut self.picks {
                let pays = |x: &&[f64; 4]| x[1] >= x[2];
                let (paid, high) = (live.stand.iter().filter(pays).count(), live.stand.iter().map(|x| x[0]).fold(f64::NEG_INFINITY, f64::max));
                // What the accounts can still pay for, as a part of the hands left.
                let left = (live.hands + 1 - live.number) as f64;
                let share = live.stand.iter().map(|x| (x[1] / x[2].max(1e-9)).max(0.0)).sum::<f64>() / live.stand.len().max(1) as f64 / left;
                let best = if picks.best > 1.0 { (picks.best * share).min(1.0) } else { picks.best };
                picks.want = Starts::get().places[class(view.hole())] <= best;
                let low = paid > 0 && !picks.want && high < -picks.floor;
                self.faking = low && self.fake.is_some();
                self.by_book = !self.faking && (!picks.want && (picks.careful.is_none() || high < picks.down) || paid == 0);
                picks.want &= paid > 0;
                picks.over = live.number > 1 && (picks.over || picks.after && paid == 0);
                if picks.over {
                    (picks.want, self.by_book, self.faking) = (false, false, false);
                }
                picks.cost = 0.0;
                let what = if picks.over { 4 } else if self.faking { 2 } else if self.by_book && paid == 0 { 3 } else { picks.want as u8 };
                let used = live.stand.iter().map(|x| x[3]).sum();
                live.picked.lock().expect("no thread has died").insert((live.session, live.number - 1), (what, high, paid, used, 0.0));
            }
        }
        if let Some(book) = self.book.as_mut().filter(|_| self.by_book) {
            book.begin_hand(view);
        }
        if let Some(fake) = self.fake.as_mut().filter(|_| self.faking) {
            fake.begin_hand(view);
        }
        let strategies = self.setup.strategies(view.seat(), view.num_players());
        let core = Lbr6::new(Arc::clone(&self.setup.config), strategies, view.seat(), view.hole(), view.seed());
        (self.core, self.seen, self.pending) = (Some(core), 0, 0.0);
        self.moves.clear();
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        if let Some(fake) = self.fake.as_mut().filter(|_| self.faking) {
            return fake.act(view);
        }
        if let Some(book) = self.book.as_mut().filter(|_| self.by_book) {
            let action = book.act(view);
            let washes = |x: &Picks| x.wash < 9.0 && self.live.as_ref().is_some_and(|live| live.stand.iter().any(|s| s[0] > x.down));
            let state = visible_state(view);
            if action != Action::Fold || view.street() != Street::Preflop || state.max_bet() > state.big_blind() || !self.picks.as_ref().is_some_and(washes) {
                return action;
            }
            let Some(raise) = view.legal().raise.map(|x| Action::RaiseTo((state.big_blind() * 5 / 2).clamp(x.min_to, x.max_to))) else { return action };
            let lift = |action| self.lift(&state, action).map(|x| x.0);
            let better = lift(raise).zip(lift(action)).is_some_and(|(a, b)| b - a > self.picks.as_ref().expect("he picks").wash);
            return if better { raise } else { action };
        }
        let state = visible_state(view);
        let me = view.seat();
        let mut core = self.core.take().expect("started");
        let mut replay = State::new(&view.config(), *state.deal()).expect("a valid deal");
        for (i, m) in view.history().iter().enumerate() {
            if i >= self.seen && m.seat as usize != me {
                core.observe(&replay, m.action);
            }
            replay.apply(m.action).expect("the history was legal");
        }
        self.seen = view.history().len();
        let street = view.street().index();
        let limp = street == 0 && state.max_bet() == state.big_blind() && me != state.big_blind_seat();
        // Fold is worth 0 chips and books nothing. Each other move: chips, and what it books.
        let options: Vec<(Action, f64)> = match &self.setup.config.streets[street] {
            StreetPolicy::Local { .. } => {
                core.reseed(mix(view.seed(), view.history().len() as u64));
                core.evaluate(&state).options
            }
            _ => {
                let play = self.setup.play.as_ref().expect("a strategy to play");
                let mut probs = ActionProbs::new();
                play.action_probs(&PublicState::new(&state), view.hole(), &mut probs);
                let weights: Vec<f64> = probs.as_slice().iter().map(|x| x.1.max(0.0)).collect();
                let mut action = probs.as_slice()[view.pick(&weights)].0;
                // our file's own move books nothing
                if limp && action != Action::Fold && self.live.as_ref().is_some_and(|x| x.limps) {
                    action = Action::Call;
                    self.pending += self.book(&state, action);
                }
                self.core = Some(core);
                return action;
            }
        };
        let bb = state.big_blind() as f64;
        let mut best = (f64::NEG_INFINITY, Action::Fold, 0.0);
        if view.legal().fold {
            best.0 = self.steer(&state, Action::Fold);
        }
        let counts = !self.clean || (0..view.num_players()).any(|p| view.player_id(p) == Some(1) && !state.is_folded(p));
        let (free, mut taken) = (options.iter().map(|x| x.1 / bb).fold(if view.legal().fold { 0.0 } else { f64::NEG_INFINITY }, f64::max), 0.0);
        for (action, value) in options {
            let raises = matches!(action, Action::RaiseTo(_));
            let book = if self.worth > 0.0 && counts { self.book(&state, action) } else { 0.0 };
            let mut score = value / bb + self.worth * SHOWN[street][raises as usize] * (self.pending + book);
            // An attacker that plays its best before the flop too gives up to so much for a limp, while the councils aren't sure of it.
            if limp && action == Action::Call && self.live.as_ref().is_some_and(|x| x.limps) {
                score += LIMP;
            }
            score += self.steer(&state, action);
            if score > best.0 {
                best = (score, action, book);
                taken = value / bb;
            }
        }
        self.pending += best.2;
        self.core = Some(core);
        if let Some(picks) = &mut self.picks {
            picks.cost += free - taken;
        }
        if best.1 != Action::Fold {
            self.moves.push([street, matches!(best.1, Action::RaiseTo(_)) as usize]);
        }
        best.1
    }

    fn end_hand(&mut self, view: &View<'_>) {
        let me = view.seat();
        if let (Some(picks), Some(live)) = (&self.picks, &self.live) {
            if let Some(x) = live.picked.lock().expect("no thread has died").get_mut(&(live.session, live.number - 1)) {
                x.4 = picks.cost;
            }
        }
        let shown = (0..view.num_players()).any(|p| p != me && view.shown(p).is_some());
        for [street, raises] in self.moves.drain(..) {
            MADE[street][raises][0].fetch_add(1, Ordering::Relaxed);
            MADE[street][raises][1].fetch_add(shown as u64, Ordering::Relaxed);
        }
    }
}

struct Row {
    session: u64,
    hand: u64,
    seat: usize,
    class: usize,
    won: f64,
    shown: bool,
    /// What the account books, for all of his moves and for those after the fold of the player with the number after his (a clean purse, [`council::agent::Clean`]).
    booked: [f64; 2],
    /// What the player with the number after its own won, in chips.
    next: f64,
    /// And what all of ours won together.
    ours: f64,
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let seed = number("seed", "0");
    assert!(seeds::ours(seed), "--seed: one of the council's");
    let salt = number("salt", "1");
    let clean = args.contains_key("clean");
    let sep = if get("file", "").contains('?') { '&' } else { '?' };
    let name_of = |options: &str| format!("{}{sep}{options}", get("file", ""));
    let named = |name: String| Arc::new(Named::parse(&name).and_then(|x| x.open()).unwrap_or_else(|e| panic!("{name}: {e}")));
    let open = |options: &str| named(name_of(options));
    // Another plain file, in the words that make a council play nothing but its file.
    const PLAIN: &str = "salt=1&home=seat&kinds=none&notes=off&gate=off";
    let another = |file: &str| named(format!("{file}{}{PLAIN}", if file.contains('?') { '&' } else { '?' }));
    let ours = open(PLAIN);
    let plain = agent("plain", Arc::clone(&ours));
    let play: Shared = Arc::new(Readable::new(Arc::clone(&ours), None));
    // Our file, or what an attacker without it takes for ours.
    let taken_for = args.get("his").map_or_else(|| Arc::clone(&ours), |x| another(x));
    // Who acts weak plays the file that he has in between.
    let own = agent("plain", Arc::clone(&taken_for));
    let his: Option<Shared> = args.contains_key("his").then(|| Arc::new(Readable::new(Arc::clone(&taken_for), None)) as Shared);
    assert!(his.is_none() || !args.contains_key("council") && !args.contains_key("five"), "--his: with plain files only");
    // The words of a trial that no name may ask for come out first.
    let (trial, council_words) = Trial::split(get("council", "salt=1&pays=1")).unwrap_or_else(|e| panic!("{e}"));
    let usual = trial.bold[0].is_some().then(|| {
        let named = Named::parse(&name_of(&council_words)).and_then(|x| x.open()).unwrap_or_else(|e| panic!("--council: {e}"));
        Arc::new(named.on_trial(Trial { bold: Default::default(), ..trial }))
    });
    let councils = args.contains_key("council").then(|| {
        let named = Named::parse(&name_of(&council_words)).and_then(|x| x.open()).unwrap_or_else(|e| panic!("--council: {e}"));
        Arc::new(named.on_trial(trial))
    });
    // The strategies of the five others, and their seats.
    let few = number("councils", "1") as usize;
    assert!((1..5).contains(&few) && (few == 1 || args.contains_key("beside")), "--councils: up to four, and with --beside");
    let strangers: Vec<Shared> = get("strangers", "").split(';').filter(|x| !x.is_empty()).map(|x| Arc::new(Readable::new(another(x), None)) as Shared).collect();
    assert!(strangers.is_empty() || strangers.len() == 5 - few && get("beside", "") == "strangers", "--strangers: a file for each chair, with --beside strangers");
    let beside: Option<Beside> = args.get("beside").map(|kind| {
        if !strangers.is_empty() {
            let strangers = strangers.clone();
            return Arc::new(move |_| strangers.clone()) as Beside;
        }
        let (kind, tables) = (exam::Kind::named(kind).unwrap_or_else(|| panic!("--beside: {kind}")), number("tables", "0"));
        assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed");
        assert!(!args.contains_key("notes") && !args.contains_key("five"), "--beside: live, or our file");
        Arc::new(move |session| steady::weak(exam::table(kind, tables, session).expect("a tuning seed"), tables, session).into_iter().take(5 - few).collect()) as Beside
    });
    let sure: Arc<Mutex<HashMap<(u64, u32), f64>>> = Arc::default();
    // With `log=on` in `--keeps`: how far the player is from the weak kind that fits best, by session and hands.
    let far: Arc<Mutex<Vec<(u64, u32, f64)>>> = Arc::default();
    let told: Arc<Mutex<HashMap<u64, Told>>> = Arc::default();
    let stood: Arc<Mutex<Stood>> = Arc::default();
    let picked: Arc<Mutex<Picked>> = Arc::default();
    let (five, others): (Vec<Shared>, Vec<Agent>) = match &councils {
        Some(council) if !args.contains_key("notes") => {
            let (told, sure) = (Arc::clone(&told), Arc::clone(&sure));
            let kinds = council.library().len();
            let hear: Listener = Arc::new(move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
                told.lock().expect("no thread has died").entry(session).or_default().insert(me, notes.clone());
                if me == 1 {
                    let odds = (0..kinds).map(|kind| notes[&0].odds(kind)).sum::<f64>() / kinds as f64;
                    sure.lock().expect("no thread has died").insert((session, hands), odds.ln());
                }
            });
            (vec![Arc::clone(&play)], vec![heard("council", Arc::clone(council), Some(hear)); 5])
        }
        Some(council) => {
            let notes = std::fs::read_to_string(get("notes", "")).expect("--notes");
            let (session, hands) = get("slot", "").split_once('@').expect("--slot SESSION@HANDS");
            let (session, hands) = (session.parse().expect("a session"), hands.parse().expect("hands"));
            let of = |place| {
                let frozen = Frozen::of_lines(&notes, session, hands, place, council).unwrap_or_else(|e| panic!("{e}"));
                Arc::new(Readable::new(Arc::clone(council), Some(frozen))) as Shared
            };
            let five: Vec<Shared> = (1..6).map(of).collect();
            let seats = five.iter().map(|x| strategy_agent("council", Arc::clone(x))).collect();
            (five, seats)
        }
        None => {
            let theirs = args.get("five").map(|x| another(x));
            assert!(theirs.is_none() || number("books", "1") == 0, "--five: with --books 0, nobody keeps notes there");
            let mut seats = vec![theirs.as_ref().map_or_else(|| plain.clone(), |x| agent("five", Arc::clone(x))); 5];
            if number("books", "1") == 1 {
                // It never has enough to act, so it plays our file, and its notes are those of any council at the table.
                let name = name_of(&format!("salt={salt}&home=seat&pays=1000000&credit=900{}", get("keeps", "")));
                let quiet = Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}")));
                let sure = Arc::clone(&sure);
                let kinds = quiet.library().len();
                let far = Arc::clone(&far);
                let hear: Listener = Arc::new(move |session: u64, hands: u32, _: u32, notes: &HashMap<u32, Notes>| {
                    if let Some(bits) = notes[&0].least_surprise() {
                        far.lock().expect("no thread has died").push((session, hands, bits));
                    }
                    let odds = (0..kinds).map(|kind| notes[&0].odds(kind)).sum::<f64>() / kinds as f64;
                    sure.lock().expect("no thread has died").insert((session, hands), odds.ln());
                });
                seats[0] = heard("quiet", quiet, Some(hear));
            }
            (vec![theirs.map_or_else(|| Arc::clone(&play), |x| Arc::new(Readable::new(x, None)) as Shared)], seats)
        }
    };
    assert!(!args.contains_key("five") || councils.is_none(), "--five or --council");
    let config = SessionConfig {
        hands: number("hands", "300") as u32,
        threads: number("threads", "4") as usize,
        first: number("first", "0"),
        ..SessionConfig::new(seed, number("sessions", "100"))
    };
    let bb = config.big_blind as f64;
    for who in get("who", "file").split(',') {
        let from = std::time::Instant::now();
        let odd = |odd: Odd| {
            let plain = own.clone();
            Agent::new(who, move || Box::new(Oddly(plain.player(), odd)))
        };
        let lbr6 = |name: &str| {
            assert_ne!(name, "wide-h", "nobody plays that one");
            let config = attacker(name).unwrap_or_else(|| panic!("--who: {name}"));
            match &his {
                Some(his) => Lbr6Setup::new(config, vec![Arc::clone(his)], Some(Arc::clone(his))),
                None => Lbr6Setup::new(config, five.clone(), Some(Arc::clone(&play))),
            }
        };
        let player = match who {
            "file" => own.clone(),
            "lowest" => odd(Odd::Lowest),
            "river" => odd(Odd::River),
            "tight" => odd(Odd::Tight),
            _ if who.starts_with("plays:") => agent("plays", another(&who["plays:".len()..])),
            _ => match (How::named(who), ["books:", "plans:", "fakes:", "picks:"].iter().find_map(|x| who.strip_prefix(x))) {
                (Some((how, until)), _) => {
                    let plain = own.clone();
                    Agent::new(who, move || Box::new(Acts::new(plain.player(), how, until)))
                }
                (_, Some(rest)) => {
                    let (name, worth) = rest.split_once(':').expect("books:SETTING:M");
                    let picks = who.starts_with("picks:");
                    let fake = (who.starts_with("fakes:") || picks).then(|| How::named(worth).unwrap_or_else(|| panic!("--who: {worth}")));
                    let act = fake.map_or(0, |x| if x.1 == u32::MAX { 0 } else { x.1 as u64 });
                    let fake = fake.map(|x| x.0);
                    let worth = if fake.is_some() { "0" } else { worth };
                    let plan: Vec<Vec<f64>> = match worth.parse() {
                        Ok(x) => vec![vec![x]],
                        Err(_) => {
                            let text = std::fs::read_to_string(worth).expect("books:SETTING:M, a number or a file");
                            text.lines().map(|x| x.split_whitespace().map(|x| x.parse().expect("numbers")).collect()).collect()
                        }
                    };
                    let words = name_of(&council_words);
                    let named = Named::parse(&words).expect("opened before");
                    let second = named.second.map(|x| x.1);
                    let options = named.options.clone();
                    let live = (fake.is_some() || who.starts_with("plans:")).then(|| Live {
                        council: Arc::clone(councils.as_ref().expect("plans: --council")),
                        usual: usual.clone(),
                        told: Arc::clone(&told),
                        stood: Arc::clone(&stood),
                        plan: Arc::new(plan.clone()),
                        hands: config.hands as u64,
                        credit: options.credit,
                        price: options.pays.into_iter().chain(second).reduce(f64::min).expect("plans: a council with pays= or a second file") * if options.shared { councils.as_ref().expect("plans: --council").times(if beside.is_none() { 5 } else { few }) } else { 1.0 },
                        few: if beside.is_none() { 5 } else { few },
                        plain: options.pays.unwrap_or(0.0),
                        limps: false,
                        picks,
                        stand: vec![],
                        notes: vec![],
                        picked: Arc::clone(&picked),
                        session: 0,
                        number: 0,
                        open: [[false; 3]; 5],
                        weak: vec![],
                        age: 0,
                    });
                    let (setup, worth, file, beside) = (lbr6(name), plan[0][0], Arc::clone(&taken_for), beside.clone());
                    let plain = own.clone();
                    let real = |key: &str, usual: &'static str| get(key, usual).parse::<f64>().unwrap_or_else(|_| panic!("--{key}: a number"));
                    let how_picks = (real("best", "0.29"), real("lure", "0.5"), real("floor", "3"), args.contains_key("careful").then(|| real("careful", "0")), real("down", "-0.5"), real("tidy", "0"), real("wash", "9"), get("after", "book") == "strike");
                    let salt = args.get("guess").map_or(salt, |x| x.parse().expect("--guess: a number"));
                    Agent::new(who, move || {
                        Box::new(Bookkeeper { setup: setup.clone(), file: Arc::clone(&file), salt, worth, clean, core: None, seen: 0, pending: 0.0, live: live.clone(), beside: beside.clone(), fake: fake.map(|how| Box::new(Acts::new(plain.player(), how, u32::MAX)) as Box<dyn Player>), faking: false, act, picks: picks.then(|| Picks { best: how_picks.0, lure: how_picks.1, floor: how_picks.2, careful: how_picks.3, down: how_picks.4, tidy: how_picks.5, wash: how_picks.6, after: how_picks.7, over: false, cost: 0.0, want: false }), book: picks.then(|| plain.player()), by_book: false, moves: vec![] })
                    })
                }
                _ if beside.is_some() => {
                    // The same attacker, who learns at each table who sits there.
                    let (setup, file, beside) = (lbr6(who), Arc::clone(&taken_for), beside.clone());
                    Agent::new(who, move || {
                        Box::new(Bookkeeper { setup: setup.clone(), file: Arc::clone(&file), salt, worth: 0.0, clean, core: None, seen: 0, pending: 0.0, live: None, beside: beside.clone(), fake: None, faking: false, act: 0, picks: None, book: None, by_book: false, moves: vec![] })
                    })
                }
                _ => lbr6(who).agent(who),
            },
        };
        sure.lock().expect("no thread has died").clear();
        stood.lock().expect("no thread has died").clear();
        picked.lock().expect("no thread has died").clear();
        let rows: Mutex<Vec<Row>> = Mutex::default();
        let seen = |x: SessionSeen<'_>| {
            let us = x.ids.iter().position(|&id| id == 0).expect("the player sits somewhere");
            let end = &x.hand.state;
            let shown = !end.is_folded(us) && (0..6).any(|p| p != us && !end.is_folded(p));
            let next = x.ids.iter().position(|&id| id == 1);
            let row = Row {
                session: x.session,
                hand: x.number,
                seat: (us + 6 - end.button()) % 6,
                class: class(end.hole_cards(us)),
                won: x.won / bb,
                shown,
                booked: if shown { paid_apart(end, us, next.expect("somebody has the number after his"), ours.file(), salt) } else { [0.0; 2] },
                next: next.map_or(0.0, |p| x.hand.payouts[p] as f64 / bb),
                ours: (0..6).filter(|&p| (1..=few as u32).contains(&x.ids[p])).map(|p| x.hand.payouts[p] as f64 / bb).sum(),
            };
            rows.lock().expect("no thread has died").push(row);
        };
        let at_table = |session: u64| match &beside {
            Some(weak) => others[..few].iter().cloned().chain(weak(session).into_iter().map(|x| strategy_agent("weak", x))).collect(),
            None => others.clone(),
        };
        let table = play_sessions(&config, &[player], &|session| at_table(session), &seen).expect("a table");
        assert!(table.iter().all(|x| x.illegal == [0]), "an illegal move");
        let mut rows = rows.into_inner().expect("no thread has died");
        rows.sort_by_key(|x| (x.session, x.hand));
        let sure = sure.lock().expect("no thread has died");
        let stood = stood.lock().expect("no thread has died");
        let picked = picked.lock().expect("no thread has died");
        let line = |x: &Row| {
            let before = sure.get(&(x.session, x.hand as u32)).map_or(String::new(), |x| format!("{x:.2}"));
            let (tenth, shown) = (tenth(x.class), x.shown as u8);
            let many = stood.get(&(x.session, x.hand)).map_or(String::new(), |x| x.3.to_string());
            let stood = stood.get(&(x.session, x.hand)).map_or((",,,,".into(), String::new()), |([either, whole, second, bold], account, counted, _)| {
                (format!("{either},{account:.2},{whole},{second},{bold}"), counted.map_or(String::new(), |x| format!("{x:.2}")))
            });
            let more = if beside.is_some() { format!(",{:.2},{}{}", x.ours, stood.1, if strangers.is_empty() { String::new() } else { format!(",{many}") }) } else { String::new() };
            let stood: String = stood.0;
            let of = |hand: u64| picked.get(&(x.session, hand));
            let more = match of(x.hand) {
                Some((want, high, paid, used, cost)) => {
                    let charged = of(x.hand + 1).map_or(String::new(), |next| format!("{:.2}", next.3 - used));
                    format!("{more},{want},{high:.2},{paid},{charged},{cost:.3}")
                }
                None => more,
            };
            format!("{},{},{},{},{tenth},{:.3},{shown},{:.4},{before},{stood},{:.2}{more},{:.4}\n", x.session, x.hand, x.seat, x.class, x.won, x.booked[0], x.next, x.booked[1])
        };
        let text: String = rows.iter().map(line).collect();
        let name = who.strip_prefix("plays:").map(|x| std::path::Path::new(x.split('?').next().expect("a file")).file_stem().expect("a file").to_string_lossy());
        let name = name.map_or_else(|| who.replace([':', '/'], "_"), |x| format!("plays_{x}"));
        let path = format!("{}/{name}.csv", get("to", "."));
        std::fs::write(&path, format!("session,hand,seat,class,tenth,won,shown,booked,sure,open,account,whole,second,bold,next{},gone\n{text}", format!("{}{}", match (beside.is_some(), strangers.is_empty()) { (true, false) => ",ours,counted,many", (true, true) => ",ours,counted", _ => "" }, if picked.is_empty() { "" } else { ",want,high,paid,charged,cost" }))).expect("the hands are written");
        let mut far = std::mem::take(&mut *far.lock().expect("no thread has died"));
        if !far.is_empty() {
            far.sort_by_key(|x| (x.0, x.1));
            let lines: String = far.iter().map(|x| format!("{} {} {:.2}\n", x.0, x.1, x.2)).collect();
            std::fs::write(path.replace(".csv", ".far"), lines).expect("written");
        }
        let n = rows.len() as f64;
        let mean = |f: &dyn Fn(&Row) -> f64| rows.iter().map(f).sum::<f64>() / n;
        println!("{who}: won {:+.3} a hand, booked {:+.3} ({:+.3} after our fold), {:.0} s", mean(&|x| x.won), mean(&|x| x.booked[0]), mean(&|x| x.booked[1]), from.elapsed().as_secs_f64());
        if who.starts_with("books:") || who.starts_with("plans:") {
            let share = |x: &[AtomicU64; 2]| format!("{}/{}", x[1].swap(0, Ordering::Relaxed), x[0].swap(0, Ordering::Relaxed));
            let all: Vec<String> = MADE.iter().map(|x| format!("{} {}", share(&x[0]), share(&x[1]))).collect();
            println!("  shown after a check or call, and after a raise, by street: {}", all.join(", "));
        }
    }
}
