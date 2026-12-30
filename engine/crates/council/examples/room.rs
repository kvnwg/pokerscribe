//! How much could still be won at the weak tables, and which of the council's steps leaves it there: a **measurement**.
//!
//! ```text
//! room --file 'FILE?tables=DIR&map=1' --arms 'see=truth&hedge=0,salt=1&home=seat&agree=off&margin=0&hedge=0&gate=off'
//!     --table formula|amateur|learned|loose|gut|folk|G|T|D|R --tables N --seed N [--first K] [--sessions N] [--hands 300]
//!     [--price 60] [--threads 4] [--out ROWS] [--moves MOVES] [--diary DIARY] [--sure SURE] [--track TRACK [--every 30] [--flat '0.6:0.02;...' [--also 'WORD=FILE;...']]] [--log LOG [--worth 240]] [--books BOOKS]
//! ```
//!
//! Like `lab.rs`: the same cards and dice for every arm, the plain file always plays too, and every other move than the
//! file's is priced against the very players at the table. An arm is one of two things:
//!
//! - **A council**, by the options of its name, and with `agree=off`, `margin=X`, `deals=X`, `pool=on`, `within=X`, `between=X`, `keep=X`, `pull=X:X:X`
//!   weighed in another way (`council::agent::Trial`).
//!   With `second=FILE2&second-pays=X` a second file plays some of its hands (`council::second`). Its moves are then the ones that the council's are priced against.
//!   **What the switch brings** is priced too: at our first decision in each of its hands, the whole hand is played `--price` times by either file, against the very
//!   players and hands at the table (column `switched`). With the priced changes on top that is all an arm wins more than our file, without most of the luck.
//!   With `seen=N` it has watched the very five for N hands before the session's first one, on cards of their own and with our plain file in our chair: what learning in one
//!   evening costs. Nothing of those hands counts, and no account is kept with it. **A measuring tool too.**
//!   With `told=holds+answers+leads` besides, or some of the three, its fitted models are told that part of the truth: what each player holds after what it did, what it does
//!   when it has to answer a bet, and when it may check (`council::models::Halves`; the folk's moods aside). `by=` says who tells it: `truth`, the five themselves; `words`, the
//!   same as well as a table of our learned types can say it; `often`, only how often they do each thing in every kind of spot, with the hands that our types would do it with; `mean`, the
//!   mean of 200 others by the right maker; a number, what our chair would have learned on so many earlier evenings with that crowd; `tonight`, what it learns this evening from
//!   what everybody at the table sees, for all five together.
//!   With `met=formula*100+amateur*30` (and `types=K`, `lean=X`) its learned kind has more types: those that our chair would have learned on so many earlier evenings with that crowd,
//!   from the moves and the cards that were shown (`players/words.rs`). None of the people met sits at a table that counts. **A measuring tool as well.**
//! - **`file=PATH`**: that file alone in every hand, on the same card groups as `--file`. Its chips count, and nothing of it is priced.
//! - **Somebody who sees more than anybody at a table can** (`see=`). `see=truth` knows the strategies of the very five who sit
//!   there, never their cards. `see=maker` has 200 others from the same maker and finds out who fits, as the council does.
//!   `see=strangers` has the same others and never finds out. `see=words` knows each of the five as well as our learned types' tables can say it, and no better
//!   (`players/words.rs`), `see=fine` with the price of a bet told more finely, and `see=mean` has one such table for all five: the mean of the 200 others.
//!   `see=remembered&evenings=N&lean=X` has one such table for the crowd too, but learned only from what our chair could see on N evenings at other tables of theirs, on top of the
//!   mean of our own learned types, which is `see=ours`. With `types=K` it sorts the people it watched into K types, a table each, and finds out who fits which.
//!   Hands are read, moves are played out and one is chosen as in the council, by `margin=`, `deals=` and `hedge=`.
//!   `later=N` (only with `see=truth&margin=0&hedge=0`) plans ahead: in the play-outs it chooses each later move of ours the same way, by N deals each
//!   (`council::planning`, `docs/research/runs/council/rest/PLANNING.md`), instead of going on by the best of four simple plans. **These are
//!   measuring tools. They aren't bots, they have no name outside this program, and they may never sit an exam.**
//!
//! `--table G`, `T`, `D` or `R` seats our own practice players (`council::practice`), on whom a council's numbers may be learned.
//!
//! `--table gut` seats the players of `engine/crates/gut`, whose strategies nobody opens (no `see=` there). They have moods, so
//! every play-out starts from a copy of each of them as it was. The program counts the moves in which a copy did as its player.
//!
//! `--table folk` seats the people of `engine/crates/folk` (tuning seeds only; their sealed seeds stay shut). They have moods too and are copied in the
//! same way. `see=truth` knows their styles, and works out their moods from everybody's chips, as anybody could.
//!
//! **Single people as a kind of model** (`kinds=P`, `council::people`): `people=N` of them stand in the library, `voice=X` is their part of an average,
//! and `net=folk` lends the council the folk's own network. **That is for measuring only:** the network learned from the hands that the exam's people come
//! from, and a council's own models never may (`data/README.md`). At `--table folk` it is also the right maker.
//!
//! `--table folk --tables 1317844 --seed 1317844` are the very tables and cards of `folk play --seed 1317844`, where B0 and others have played. The same
//! goes for 1317850.
//!
//! `--table files --five 'NAME;NAME;...'` seats strategy files, the same five in every session (fewer names go round). A name is `FILE?tables=DIR&map=1`,
//! or `council:FILE?...` for a live council. Those remember, so no change can be priced beside them: `--price 0` leaves all prices out.
//!
//! **Only some of the five are weak**, `--weak N --strong 'FILE?tables=DIR&map=1'` (`docs/research/runs/council/mixed/README.md`): N of them are the table's own, and the
//! others are copies of that strategy file. The weak ones move on by a chair from one session to the next. `see=truth` knows the strong ones too: they hold what
//! their file would and play on by it. The rows then end with the hands that were open beside a guest (`guests=`), and each changed move with the weak players still in, the strong
//! ones still in, those of them who haven't acted in the hand yet, and how sure the notes were before the hand that the least sure of all still in isn't one of us (log odds; the gate
//! is 2.94).
//!
//! `--sure` gets a row for each arm, session and tenth of a session: in how many hands it was open, and how often the notes were sure of the strong players and of the weak ones
//! that they aren't one of us (`docs/research/runs/council/alone/STRONG_TABLES.md`). `--weak 0` seats five strong ones.
//! `--track` gets a row for each player every 30 hands: how sure the notes were of him, and in how many hands so far he did more than fold, acted after the flop and showed his cards. `did` is what he
//! does in the hand of the row, `r/cx` for a raise before the flop, a call and a check on it. `--every 1` writes every hand.
//!
//! `--flat 'POWER:SLIP;...'` adds how likely our file was to do all that he did before the hand, as a logarithm, and after it the same for each guess at a strong player who isn't
//! one of us (`council::flat`, `docs/research/runs/council/strong_stranger/README.md`).
//! `--also 'WORD=FILE?tables=DIR&map=1;...'` adds the same for other strong files, each as it is and then with every guess of `--also-flat` (`1:0.02` unless said).
//!
//! `--file 'FILE?tables=DIR&map=1&patch=PATCH'`: the file with its mend for very big raises before the flop, as our best bot has it.
//!
//! At the end it prints how long a decision took, by arm and by street, as `lab` does.
//!
//! With `--weak` a row of `--moves` also says who was still in: weak and strong ones, strong ones who hadn't acted, how sure the notes were of the least sure
//! one (`sure`), and the part of `bb` from play-outs in which no strong one was left when the flop came (`bb_alone`).
//!
//! `--redeal N` (`--weak 0`): every changed move is also priced on N deals of the cards that the five could hold there, each by the moves it has made, folded ones too. Five copies
//! of a file that remembers nothing can be read exactly, so that is the same figure without the luck of the cards that lay there (columns `redealt` and `bb_redealt`;
//! `docs/research/runs/council/alone/loaded_coin/README.md`).
//!
//! `--homes all`: an arm that is a council with `home=seat` is asked at each of its decisions what it would do for **every** move that our file may make there, not only for the one
//! that the dice picked. Each other move is priced and counts as much as the file makes that home move there. That is the same figure once more, without the luck of the file's
//! dice. `changed` still counts the moves that were really made. `--moves` then gets a line for each such pair, `bb` and `bb_redealt` already times that chance, and
//! the chance behind them (`share`). It plays the same hands, and the time that the asking takes is left out of the clock.
//!
//! `--out` gets a row for each session and arm, `--moves` one for each move that isn't the file's. `--diary` gets the same moves of every arm that has the
//! word `diary=X`, with what the council believed when it chose, what it says asked anew on X times the deals, and what the price is made of.
//! `docs/research/runs/council/room/room.py` reads both.
//!
//! `--log` gets every candidate move at every open decision of the arms that have the word `log=on` (`council::ledger`): what each kind of model says of it, what is known
//! of the players, its price like every changed move's (`--price`, everybody with the cards they really held), and with `--worth N` also what it gains against the very
//! players on N deals of the hands they would hold there. That is the same figure with much less luck in it, but needs players who can be opened and have no moods.
//! `docs/research/runs/council/judge/log.py` reads it. `--books` gets who could pay before each hand (`players/books.rs`).

use std::cell::{Cell, RefCell};
use std::collections::HashMap;
use std::io::Write;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex, OnceLock};
use std::time::{Duration, Instant};

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use blueprint::seat::visible_state;
use council::agent::{agent, Adviser, ByFile, Council, Named, Options, Trial};
use council::cards::{mask, OnBoard, Starts, HANDS};
use council::diary;
use council::dice::Dice;
use council::ledger;
use council::flat::{self, Flat};
use council::fixed::{judge_by, spot, turned, Asked, Candidate, Clock, Followed, Others, Weighing};
use council::models::{Drawer, Kind, Model, OpenBook, Part};
use council::people::{self, Moods, Person, Source};
use council::playout;
use council::second;
use council::spot::{Did, SEATS};
use council::File;
use exam::open_book::{hands, Open};
use folk::past::{entered, Past};
use gut::Gut;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, EvalRanker, State};
use nlhe::Rng;
use search::patch::{Patch, Patched};

#[path = "players/books.rs"]
mod books;
#[path = "players/pages.rs"]
mod pages;
#[path = "players/seeds.rs"]
mod seeds;
#[path = "players/own.rs"]
mod own;
#[path = "players/words.rs"]
mod words;
#[path = "../tests/common/toy.rs"]
mod toy;
#[path = "../tests/common/loose.rs"]
mod loose;

impl File for toy::Toy {}
impl File for loose::Loose {}

/// A strategy file, or one of the two small ones by formula that the tests use: `toy`, and `loose`, a second file beside it. With `patch=PATCH` among its options the
/// file with that mend, as our best bot plays it (`search::agents`).
fn open(name: &str) -> Arc<dyn File> {
    match name {
        "toy" => return Arc::new(toy::Toy),
        "loose" => return Arc::new(loose::Loose),
        _ => {}
    }
    let (path, options) = name.split_once('?').unwrap_or((name, ""));
    let (patch, others): (Vec<&str>, Vec<&str>) = options.split('&').partition(|x| x.starts_with("patch="));
    let rest = format!("{path}?{}", others.join("&"));
    let opened = || -> Result<Arc<dyn File>, String> {
        let named = Named::parse(&rest)?;
        let file = named.open_file()?;
        let Some(patch) = patch.first() else { return Ok(file) };
        let patch = Patch::open(&patch["patch=".len()..])?;
        let spec = blueprint::TableBlueprint::spec_of(named.file).map_err(|e| e.to_string())?;
        patch.fits(&spec.ok_or("a mend is for a table strategy file")?.menus()?)?;
        Ok(Arc::new(Patched::<dyn File> { file, patch }))
    };
    opened().unwrap_or_else(|e| panic!("{name}: {e}"))
}

/// The hands of a session where its three parts begin: before 30 hands, 100, and the rest.
const PARTS: [u64; 3] = [0, 30, 100];
/// How sure the notes are that somebody isn't one of us, for `--sure`. The first is the gate.
const LINES: [f64; 4] = [0.95, 0.99, 0.999, 0.9999];
/// Others of the same maker.
const CROWD: u64 = 200;
/// Of them asked about each player, as many as a council asks of a kind.
const ASKED: usize = 12;
/// The council's own floors: what a hand, and a move with the cards shown, can say at most (`council::notes`).
const LEAST_HAND: f64 = 1e-3;
const LEAST_SHOWN: f64 = 0.02;
const SALT: u64 = 1;
/// Whose hands are watched beforehand: their cards come from here.
const WATCHED: u64 = 0x5EE9;

/// One of the exam's weak players whose strategy is known.
#[derive(Clone, Copy)]
struct Book(Open);

impl std::fmt::Debug for Book {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("an open book")
    }
}

impl OpenBook for Book {
    fn weigh(&self, s: &State, did: Did, weights: &mut [f64]) {
        self.0.weigh(&View::new(s, s.current_player().expect("somebody to act"), 0), did as usize, weights);
    }
    fn act(&self, s: &State, seed: u64) -> Action {
        self.0.act(&View::new(s, s.current_player().expect("somebody to act"), seed))
    }
}

/// The five others of every session.
#[derive(Clone, Copy)]
struct Tables {
    /// `None`: the loosest of the amateurs, or the blind kind.
    kind: Option<exam::Kind>,
    /// Our own practice players, by their maker.
    own: Option<Kind>,
    /// Players with moods: the blind kind, or the folk.
    gut: bool,
    folk: bool,
    /// Strategy files, for `--table files`; empty otherwise.
    files: &'static [Agent],
    seed: u64,
    /// Beside so many weak ones: who sits in the other chairs. `None`: all five are weak.
    beside: Option<(usize, &'static Strong)>,
}

/// The strong one of `--strong`.
struct Strong {
    file: Arc<dyn File>,
    alone: Arc<Council>,
}

/// It plays its file and remembers nothing, so it can be copied.
#[derive(Clone)]
struct StrongSeat(Arc<Council>);

impl Player for StrongSeat {
    fn act(&mut self, view: &View<'_>) -> Action {
        self.0.home(view, &visible_state(view), &mut ActionProbs::new())
    }
}

impl Tables {
    fn open(&self, session: u64) -> Vec<Open> {
        assert!(!self.gut && self.files.is_empty(), "nobody looks into the blind kind, or into files");
        match self.kind {
            Some(kind) => Open::table(kind, self.seed, session).expect("a tuning seed"),
            None => Open::loose_table(self.seed, session).expect("a tuning seed"),
        }
    }

    fn folk(&self, session: u64) -> Vec<folk::Person> {
        folk::persons(self.seed, session, 5).expect("a tuning seed")
    }

    /// Which of the five are weak: spread out, one chair further in every session, so that nobody always sits behind them.
    fn weak(&self, session: u64) -> [bool; 5] {
        const ORDER: [usize; 5] = [0, 2, 4, 1, 3];
        let mut weak = [false; 5];
        ORDER[..self.beside.map_or(5, |x| x.0)].iter().for_each(|k| weak[(k + session as usize) % 5] = true);
        weak
    }

    /// Everybody at the table, the strong ones too.
    fn agents(&self, session: u64) -> Vec<Agent> {
        let mut five = self.weak_agents(session);
        if let Some((_, strong)) = self.beside {
            let seat = || StrongSeat(Arc::clone(&strong.alone));
            let of = || if self.gut || self.folk { Agent::of("strong", Moody(seat())) } else { Agent::of("strong", seat()) };
            five.iter_mut().zip(self.weak(session)).filter(|x| !x.1).for_each(|x| *x.0 = of());
        }
        five
    }

    /// The five as open books. A strong one has none: his book is a weak one's that isn't there.
    fn truth(&self, session: u64) -> Vec<Model> {
        match self.own {
            Some(maker) => own::truth(maker, self.seed, session),
            None if self.folk => self.folk(session).iter().map(|x| exactly(x)).collect(),
            None => self.open(session).into_iter().map(|x| Model::Open(Arc::new(Book(x)))).collect(),
        }
    }

    fn weak_agents(&self, session: u64) -> Vec<Agent> {
        if !self.files.is_empty() {
            return self.files.iter().cycle().take(5).cloned().collect();
        }
        if let Some(maker) = self.own {
            return own::agents(maker, self.seed, session);
        }
        if self.folk {
            return self.folk(session).into_iter().map(|x| Agent::of("folk", Moody(x))).collect();
        }
        if self.gut {
            return (0..5).map(|seat| Agent::of("gut", Moody(Gut::new(gut::tables::traits(self.seed, session, seat))))).collect();
        }
        match self.kind {
            Some(kind) => exam::table(kind, self.seed, session).expect("a tuning seed"),
            None => self.open(session).into_iter().map(|x| x.agent("loose")).collect(),
        }
    }

    /// Others of the same maker, none of whom sits at a table.
    fn crowd(&self, seed: u64) -> Vec<Model> {
        assert!(!self.gut && !self.folk && self.own.is_none(), "nobody looks into the blind kind, and ours have no crowd. The folk's is kinds=P&net=folk");
        let kind = self.kind.unwrap_or(exam::Kind::Amateur);
        (0..CROWD).map(|i| Model::Open(Arc::new(Book(Open::drawn(kind, &mut Rng::new(mix(seed, i))))))).collect()
    }
}

/// One of the folk as a model, moods aside.
fn exactly(x: &folk::Person) -> Model {
    let (net, seat, _) = x.open();
    Model::Person(Arc::new(Person::exactly(Arc::clone(net), seat.clone())))
}

/// The people that the word `net=` lends a council.
fn lent(net: Option<&str>, count: usize) -> Option<Source> {
    match net {
        None => people::own().map(|x| Source { count, ..x }),
        Some("folk") => Some(Source { net: Arc::clone(folk::persons(1_317_845, 0, 1).expect("a tuning seed")[0].open().0), count }),
        Some(net) => {
            let bytes = std::fs::read(net).unwrap_or_else(|e| panic!("net={net}: {e}"));
            Some(Source { net: Arc::new(folk::net::Net::from_bytes(&bytes).unwrap_or_else(|e| panic!("net={net}: {e}"))), count })
        }
    }
}

/// A player that can be copied in the middle of a hand.
trait Copied: Player {
    fn copy(&self) -> Box<dyn Copied>;
}

impl<P: Player + Clone + 'static> Copied for P {
    fn copy(&self) -> Box<dyn Copied> {
        Box::new(self.clone())
    }
}

/// Everybody with moods, by seat.
type Moodies = Vec<Option<Box<dyn Copied>>>;

fn copies(all: &Moodies) -> Moodies {
    all.iter().map(|x| x.as_ref().map(|x| (**x).copy())).collect()
}

thread_local! {
    /// The players with moods in the hand being played, by seat, as they were when it began. A session is played on one thread,
    /// and every hand is looked at before the next one begins.
    static MOODS: RefCell<Vec<(usize, Box<dyn Copied>)>> = const { RefCell::new(vec![]) };
}

/// Somebody with moods, who leaves a copy at the start of every hand.
#[derive(Clone)]
struct Moody<P>(P);

impl<P: Player + Clone + 'static> Player for Moody<P> {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view);
        MOODS.with_borrow_mut(|all| all.push((view.seat(), Box::new(self.0.clone()))));
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.0.act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.0.end_hand(view)
    }
}

/// Somebody who sees more than a player can. A measuring tool.
struct Seer {
    /// Makes the file's moves; it asks no model.
    plain: Arc<Council>,
    tables: Tables,
    /// Empty: it knows the five themselves.
    crowd: Arc<Vec<Model>>,
    known: Known,
    weighing: Weighing,
    by_file: ByFile,
    /// So many deals for each of its later decisions, if it plans ahead (`later=`, [`council::planning`]). 0: it goes on by a few simple plans.
    later: f64,
}

/// What of the truth a seer knows (`see=`).
enum Known {
    /// Everything about the five, or about the crowd and by and by who in it fits.
    All,
    /// The crowd, and never who fits.
    Strangers,
    /// Each of the five in the words of our learned types.
    Words(Own),
    /// The same one for all five: the crowd's mean in those words.
    Mean(Model),
}

/// Hands of the five that go into their tables, and tables of the crowd that go into its one, with the hands at each.
const COUNTED: u64 = 20_000;
const CROWDED: (u64, u64) = (40, 4000);

/// How the five of a session are put in words.
#[derive(Clone)]
enum Own {
    /// As well as a table can say it. What a player hardly ever has to answer comes from the crowd's mean.
    Whole(words::Cut, Arc<words::Table>),
    /// Right about how often in every kind of spot, and with the hands that our own learned types would do it with.
    Often(Arc<words::Table>),
}

/// The five of a session in words. A program plays at one kind of table, and counts each session once for all arms that don't ask for prices.
fn in_words(tables: &Tables, plain: &Arc<Council>, session: u64, own: &Own) -> Vec<Model> {
    static COUNTED_ONCE: Mutex<Vec<(u64, Arc<OnceLock<words::Coarse>>)>> = Mutex::new(vec![]);
    let books = tables.truth(session);
    let count = || {
        let mut counting = words::Counting::new(5);
        let five = tables.open(session).into_iter().map(|x| x.agent("open")).collect();
        counting.play(agent("plain", Arc::clone(plain)), five, &books, COUNTED, mix(mix(tables.seed, session), WATCHED + 1));
        counting
    };
    let once = || {
        let mut all = COUNTED_ONCE.lock().expect("nobody failed");
        match all.iter().find(|x| x.0 == session) {
            Some(x) => Arc::clone(&x.1),
            None => {
                all.push((session, Arc::default()));
                Arc::clone(&all[all.len() - 1].1)
            }
        }
    };
    let found = match own {
        Own::Whole(words::Cut::Types, crowd) => once().get_or_init(|| count().coarsely()).tables(crowd),
        Own::Whole(cut, crowd) => count().tables(*cut, Some(crowd)),
        Own::Often(start) => once().get_or_init(|| count().coarsely()).often(start),
    };
    found.into_iter().zip(books).map(|(table, book)| Model::Open(Arc::new(words::InWords { table, sizes: words::Sizes::Books(vec![book]) }))).collect()
}

/// The mean of the crowd in words, worked out once: a program plays at one kind of table and with one seed.
fn mean(tables: &Tables, plain: &Arc<Council>, seed: u64, crowd: &[Model]) -> Arc<words::Table> {
    static ONCE: OnceLock<Arc<words::Table>> = OnceLock::new();
    Arc::clone(ONCE.get_or_init(|| crowds_mean(tables, plain, seed, crowd)))
}

fn crowds_mean(tables: &Tables, plain: &Arc<Council>, seed: u64, crowd: &[Model]) -> Arc<words::Table> {
    let kind = tables.kind.unwrap_or(exam::Kind::Amateur);
    let part = |tables: std::ops::Range<u64>| {
        let mut counting = words::Counting::new(1);
        for table in tables {
            let which = |i: u64| (table * 5 + i) % CROWD;
            let five = (0..5).map(|i| Open::drawn(kind, &mut Rng::new(mix(seed, which(i)))).agent("open")).collect();
            let books: Vec<Model> = (0..5).map(|i| crowd[which(i) as usize].clone()).collect();
            counting.play(agent("plain", Arc::clone(plain)), five, &books, CROWDED.1, mix(mix(seed, table), WATCHED + 2));
        }
        counting
    };
    let all = std::thread::scope(|scope| {
        let parts: Vec<_> = (0..4).map(|k| scope.spawn(move || part(CROWDED.0 * k / 4..CROWDED.0 * (k + 1) / 4))).collect();
        parts.into_iter().map(|x| x.join().expect("a part of the crowd")).reduce(words::Counting::and).expect("four parts")
    });
    all.tables(words::Cut::Types, None).remove(0)
}

/// Tables for a crowd's types, one or more, from what our chair could see in `evenings` evenings of 300 hands, each at another table of people drawn by `seed`: none of them sits
/// at a table that counts.
fn remembered(kind: exam::Kind, plain: &Arc<Council>, seed: u64, evenings: u64, types: usize, lean: f64) -> (Vec<Arc<words::Table>>, council::doubles::Sizes) {
    let part = |evenings: std::ops::Range<u64>| {
        let mut watched = words::Watched::default();
        for e in evenings {
            let five = (0..5).map(|i| Open::drawn(kind, &mut Rng::new(mix(mix(seed, WATCHED + 3), e * 5 + i))).agent("open")).collect();
            watched.watch(agent("plain", Arc::clone(plain)), five, 300, mix(mix(seed, e), WATCHED + 4));
        }
        watched
    };
    let all = std::thread::scope(|scope| {
        let parts: Vec<_> = (0..4).map(|k| scope.spawn(move || part(evenings * k / 4..evenings * (k + 1) / 4))).collect();
        parts.into_iter().map(|x| x.join().expect("some evenings")).reduce(words::Watched::and).expect("four parts")
    });
    let one = all.table(&words::ours(), lean, 12);
    (if types == 1 { vec![one] } else { all.types(&one, types, lean, 8) }, all.sizes())
}

/// Types that our council has learned on earlier evenings, by the words of `met=`: crowds with a + between them, each as `formula*100` (its evenings). They are learned once for all
/// arms, and lent.
fn met(words: &str, plain: &Arc<Council>, seed: u64, types: usize, lean: f64) -> Vec<usize> {
    static KEPT: Mutex<Vec<(String, usize)>> = Mutex::new(vec![]);
    let mut kept = KEPT.lock().expect("nobody failed");
    let one = |word: &str| {
        let key = format!("{word} {types} {lean}");
        if let Some(x) = kept.iter().find(|x| x.0 == key) {
            return x.1;
        }
        let (name, evenings) = word.split_once('*').unwrap_or_else(|| panic!("met={words}: a crowd is formula*100"));
        let (tables, sizes) = remembered(exam::Kind::named(name).unwrap_or_else(|| panic!("met={words}: no kind {name}")), plain, seed, evenings.parse().expect("a number of evenings"), types, lean);
        let file = council::models::lend(words::as_types(&tables, sizes));
        kept.push((key, file));
        file
    };
    words.split('+').map(one).collect()
}

struct SeerSeated {
    seer: Arc<Seer>,
    five: Vec<Model>,
    /// Which of the five are weak.
    weak: [bool; 5],
    /// By [`View::player_id`]: how well each of the crowd foretold the player, as a logarithm.
    notes: HashMap<u32, Vec<f64>>,
    /// What everybody has been through, for the folk's moods.
    pasts: HashMap<u32, Past>,
    followed: Followed,
    probs: ActionProbs,
}

impl SeerSeated {
    fn who(&self, id: u32) -> Vec<Candidate<'_>> {
        if self.seer.crowd.is_empty() {
            return vec![(id as usize, &self.five[id as usize - 1], 1.0)];
        }
        let crowd = &self.seer.crowd;
        let Some(notes) = self.notes.get(&id) else {
            return crowd.iter().take(ASKED).enumerate().map(|(i, m)| (i, m, 1.0)).collect();
        };
        let best = notes.iter().copied().fold(f64::MIN, f64::max);
        let mut order: Vec<usize> = (0..crowd.len()).collect();
        order.sort_by(|&a, &b| notes[b].total_cmp(&notes[a]));
        order.truncate(ASKED);
        order.into_iter().map(|i| (i, &crowd[i], (notes[i] - best).exp())).collect()
    }
}

impl Player for SeerSeated {
    fn begin_session(&mut self, session: u64) {
        self.notes.clear();
        self.pasts.clear();
        self.five = match &self.seer.known {
            Known::Words(own) => in_words(&self.seer.tables, &self.seer.plain, session, own),
            Known::Mean(model) => vec![model.clone(); 5],
            Known::All | Known::Strangers => self.seer.tables.truth(session),
        };
        self.weak = self.seer.tables.weak(session);
    }

    fn begin_hand(&mut self, _view: &View<'_>) {
        self.followed = Followed::default();
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let seer = Arc::clone(&self.seer);
        let s = visible_state(view);
        let home = seer.plain.home(view, &s, &mut self.probs);
        let (n, button) = (s.num_players(), s.button());
        let s = turned(&s);
        let us = s.current_player().expect("our turn");
        let mut followed = std::mem::take(&mut self.followed);
        followed.moods = std::array::from_fn(|k| {
            let id = if k < n { view.player_id((k + button) % n) } else { None };
            id.and_then(|id| self.pasts.get(&id)).map_or(Moods::default(), Past::moods)
        });
        followed.follow(&s, us);
        let answer = {
            let still_in = |k: usize| k < n && k != us && !s.is_folded(k);
            let id = |k: usize| view.player_id((k + button) % n).expect("a session");
            let asked: [Vec<Candidate>; SEATS] = std::array::from_fn(|k| if still_in(k) { self.who(id(k)) } else { vec![] });
            let others = Others::at(&s, vec![asked]).feeling(followed.moods);
            let others = match seer.tables.beside {
                Some((_, strong)) => others.with_guests(std::array::from_fn(|k| still_in(k) && !self.weak[id(k) as usize - 1]), Some(&*strong.file)),
                None => others,
            };
            // Before the flop the suits don't count, as in the council.
            let starts = Starts::get();
            let hand = if s.board().is_empty() { starts.stands[starts.start[starts.at(view.hole())] as usize] } else { view.hole() };
            let asked = [Asked { hand, homes: vec![home] }];
            let clock = Clock::default();
            let seed = council::dice::mix(SALT, spot(&s));
            if seer.later > 0.0 {
                let them = std::array::from_fn(|k| still_in(k).then(|| (id(k) as usize, &self.five[id(k) as usize - 1])));
                let inside = Weighing { deals: seer.later / 96.0, ..seer.weighing };
                let action = council::planning::Planner::new(hand, them, followed.moods, seer.plain.file(), inside, seed).act(&s, home, &mut followed);
                self.followed = followed;
                return action;
            }
            let answers = judge_by(&s, &others, &[0], &asked, &mut followed, seer.plain.file(), &Weighing { by_file: seer.by_file.at(&s), ..seer.weighing }, seed, &clock);
            answers[0][0]
        };
        self.followed = followed;
        answer
    }

    fn end_hand(&mut self, view: &View<'_>) {
        let s = visible_state(view);
        if self.seer.tables.folk {
            let nets = s.payouts(&EvalRanker).expect("the hand is over");
            for seat in 0..s.num_players() {
                let past = self.pasts.entry(view.player_id(seat).expect("a session")).or_default();
                past.add(nets[seat] as f32 / s.big_blind() as f32, entered(s.history(), seat));
            }
        }
        if self.seer.crowd.is_empty() || matches!(self.seer.known, Known::Strangers) {
            return;
        }
        let starts = Starts::get();
        let shown = s.active_mask().count_ones() >= 2;
        // By seat: every one of the crowd, and what each hand weighs, or the hand that was shown.
        let mut chances: Vec<Vec<Vec<f64>>> = vec![vec![]; s.num_players()];
        let mut at = State::new(&view.config(), *s.deal()).expect("the same cards");
        let dead = mask(&s.hole_cards(view.seat())) | mask(s.board());
        let live = starts.hands.iter().filter(|h| dead & mask(&h[..]) == 0).count() as f64;
        for m in s.history() {
            let seat = m.seat as usize;
            if seat != view.seat() {
                let turned_up = shown && !s.is_folded(seat);
                let of_seat = &mut chances[seat];
                if of_seat.is_empty() {
                    let hand = starts.at(s.hole_cards(seat));
                    let start: Vec<f64> = (0..HANDS)
                        .map(|i| if if turned_up { i == hand } else { dead & mask(&starts.hands[i]) == 0 } { 1.0 } else { 0.0 })
                        .collect();
                    *of_seat = vec![start; self.seer.crowd.len()];
                }
                for (model, weights) in self.seer.crowd.iter().zip(of_seat) {
                    let Model::Open(book) = model else { unreachable!("the crowd are open books") };
                    if turned_up {
                        // As in the council's notes, no single move with the cards shown says more than its floor.
                        let i = starts.at(s.hole_cards(seat));
                        let before = std::mem::replace(&mut weights[i], 1.0);
                        book.weigh(&at, Did::of(m.action), weights);
                        weights[i] = before * weights[i].max(LEAST_SHOWN);
                    } else {
                        book.weigh(&at, Did::of(m.action), weights);
                    }
                }
            }
            at.apply(m.action).expect("a legal move");
        }
        for (seat, of_seat) in chances.into_iter().enumerate().filter(|x| !x.1.is_empty()) {
            let turned_up = shown && !s.is_folded(seat);
            let notes = self.notes.entry(view.player_id(seat).expect("a session")).or_insert_with(|| vec![0.0; of_seat.len()]);
            for (note, weights) in notes.iter_mut().zip(of_seat) {
                let sum: f64 = weights.iter().sum();
                let chance = if turned_up { sum } else { sum / live };
                *note += chance.max(LEAST_HAND).ln();
            }
        }
    }
}

/// Somebody who has watched the five for so many hands before the session begins, `seen=N`.
struct Studied {
    inner: Box<dyn Player>,
    /// Sits in our chair in those hands.
    plain: Arc<Council>,
    tables: Tables,
    hands: u64,
    /// The seed of the sessions; the watched hands have others.
    seed: u64,
}

impl Player for Studied {
    fn begin_session(&mut self, session: u64) {
        self.inner.begin_session(session);
        let usual = SessionConfig::new(self.seed, 1);
        let game = Config::new(&[usual.stack; 6], usual.small_blind, usual.big_blind, 0, 0).expect("a table");
        // Players with moods leave copies of themselves for the counted hands only.
        let left = MOODS.with_borrow_mut(std::mem::take);
        let mut players: Vec<Box<dyn Player>> = std::iter::once(agent("plain", Arc::clone(&self.plain))).chain(self.tables.agents(session)).map(|x| x.player()).collect();
        players.iter_mut().for_each(|p| p.begin_session(session));
        let (mut ids, mut decisions) = ((0..6).collect::<Vec<u32>>(), arena::Decisions::new());
        for h in 0..self.hands {
            let deal = mix(mix(mix(self.seed, session), WATCHED), h);
            let seeds: Vec<u64> = ids.iter().map(|&id| mix(mix(deal, 1), 100 + id as u64)).collect();
            let hand = arena::play_hand_known(&game, &nlhe::Rake::NONE, nlhe::Deal::from_seed(deal, 6, 0), &mut players, &seeds, &ids, &mut decisions).expect("a seeded deal is valid");
            let us = ids.iter().position(|&id| id == 0).expect("we sit somewhere");
            let view = View::finished(&hand.state, us, seeds[us], hand.payouts[us]).with_ids(&ids);
            self.inner.begin_hand(&view);
            self.inner.end_hand(&view);
            players.rotate_right(1);
            ids.rotate_right(1);
        }
        MOODS.with_borrow_mut(|all| *all = left);
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.inner.begin_hand(view)
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        self.inner.act(view)
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.inner.end_hand(view)
    }
}

/// A council whose fitted models are told a part of the truth, `told=`.
struct Told {
    adviser: Adviser,
    tables: Tables,
    part: Part,
    by: By,
    /// Tonight's hands, and how many there were ([`By::Tonight`]).
    watched: words::Watched,
    hands: usize,
}

/// Who tells it, `by=`.
#[derive(Clone)]
enum By {
    /// The five themselves.
    Truth,
    /// The five themselves, put in words, with somebody for our chair while they are counted.
    Own(Own, Arc<Council>),
    /// One table for them all: the crowd's mean, or what our chair would have learned on earlier evenings with that crowd.
    Table(Model),
    /// Nobody: one table for all five, learned from this evening's hands so far, with what everybody at the table sees. It leans on this one, so strongly.
    Tonight(Arc<words::Table>, f64),
}

/// After so many hands tonight's table is learned anew.
const ANEW: usize = 10;

impl Player for Told {
    fn begin_session(&mut self, session: u64) {
        self.adviser.begin_session(session);
        (self.watched, self.hands) = (words::Watched::evening(), 0);
        let five = match &self.by {
            By::Truth => self.tables.truth(session),
            By::Own(own, plain) => in_words(&self.tables, plain, session, own),
            By::Table(model) => vec![model.clone(); 5],
            By::Tonight(start, _) => vec![Model::Open(Arc::new(words::InWords { table: Arc::clone(start), sizes: words::Sizes::Seen(self.watched.sizes()) })); 5],
        };
        five.into_iter().zip(1..).for_each(|(truth, id)| self.adviser.told(id, truth, self.part));
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.adviser.begin_hand(view)
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        self.adviser.act(view)
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.adviser.end_hand(view);
        let By::Tonight(start, lean) = &self.by else { return };
        let ids: Vec<u32> = (0..view.num_players()).map(|seat| view.player_id(seat).expect("a session")).collect();
        self.watched.see(&view.config(), &visible_state(view), &ids);
        self.hands += 1;
        if self.hands % ANEW == 0 {
            let table = self.watched.table(start, *lean, 6);
            let model = Model::Open(Arc::new(words::InWords { table, sizes: words::Sizes::Seen(self.watched.sizes()) }));
            (1..=5).for_each(|id| self.adviser.told(id, model.clone(), self.part));
        }
    }
}

/// A file that plays alone, as a council that asks nobody.
fn alone(file: Arc<dyn File>) -> Council {
    Council::new(file, Named::parse("f?kinds=none&notes=off&gate=off").expect("options").options)
}

/// Another file on the same card groups and read in the same way as `name`.
fn beside(name: &str, path: &str) -> Arc<dyn File> {
    open(&name.split_once('?').map_or(path.to_string(), |(_, options)| format!("{path}?{options}")))
}

/// Somebody for `--five`.
fn opponent(name: &str) -> Agent {
    match name.strip_prefix("council:") {
        Some(rest) => agent(name, Arc::new(Named::open_on_trial(rest).unwrap_or_else(|e| panic!("{name}: {e}")))),
        None => agent(name, Arc::new(alone(open(name)))),
    }
}

/// An arm by its words: a seer, or a council with its options, and beside it the file that plays some of its hands, alone. `name`: our file's.
#[allow(clippy::too_many_arguments)]
fn arm(words: &str, name: &str, file: &Arc<dyn File>, tables: Tables, crowd_seed: u64, books: Option<usize>, seed: u64, every: bool) -> (Agent, Option<Council>) {
    if let Some(hands) = words.split('&').find_map(|x| x.strip_prefix("seen=")) {
        assert!(!words.contains("pays=") && !words.starts_with("file="), "seen= is for a council that keeps no accounts, or a seer");
        let hands = hands.parse().expect("seen=: a number of hands");
        let rest: Vec<&str> = words.split('&').filter(|x| !x.starts_with("seen=")).collect();
        let (known, _) = arm(&rest.join("&"), name, file, tables, crowd_seed, None, seed, false);
        let plain = Arc::new(alone(Arc::clone(file)));
        return (Agent::new(words, move || Box::new(Studied { inner: known.player(), plain: Arc::clone(&plain), tables, hands, seed })), None);
    }
    if let Some(path) = words.strip_prefix("file=") {
        return (agent(words, Arc::new(alone(beside(name, path)))), None);
    }
    if let Some(parts) = words.split('&').find_map(|x| x.strip_prefix("told=")) {
        let has = |part: &str| parts.split('+').any(|x| x == part);
        let part = Part { holds: has("holds"), answers: has("answers"), leads: has("leads") };
        assert!(parts.split('+').all(|x| ["holds", "answers", "leads"].contains(&x)), "told=: holds, answers, leads, with a + between them");
        let word = |key: &str| words.split('&').find_map(|x| x.strip_prefix(key));
        let lean = word("lean=").map_or(4.0, |x| x.parse().expect("lean= a number"));
        let plain = Arc::new(alone(Arc::clone(file)));
        let by = match word("by=") {
            None | Some("truth") => By::Truth,
            Some("tonight") => By::Tonight(words::ours(), lean),
            Some("mean") => {
                let people = tables.crowd(crowd_seed);
                By::Table(Model::Open(Arc::new(words::InWords { table: mean(&tables, &plain, crowd_seed, &people), sizes: words::Sizes::Books(people) })))
            }
            Some("words") => By::Own(Own::Whole(words::Cut::Types, mean(&tables, &plain, crowd_seed, &tables.crowd(crowd_seed))), plain),
            Some("often") => By::Own(Own::Often(words::ours()), plain),
            Some("ours") => By::Table(Model::Open(Arc::new(words::InWords { table: words::ours(), sizes: words::Sizes::Seen(words::Watched::default().sizes()) }))),
            Some(evenings) => {
                let kind = tables.kind.unwrap_or(exam::Kind::Amateur);
                let (mut found, sizes) = remembered(kind, &plain, crowd_seed, evenings.parse().expect("by=: truth, words, often, mean, ours, tonight or a number of evenings"), 1, lean);
                By::Table(Model::Open(Arc::new(words::InWords { table: found.remove(0), sizes: words::Sizes::Seen(sizes) })))
            }
        };
        let rest: Vec<&str> = words.split('&').filter(|x| !["told=", "by=", "lean="].iter().any(|key| x.starts_with(key))).collect();
        let council = Arc::new(council(&rest.join("&"), file));
        return (Agent::new(words, move || Box::new(Told { adviser: Adviser::new(Arc::clone(&council)), tables, part, by: by.clone(), watched: words::Watched::evening(), hands: 0 })), None);
    }
    let (trial, rest) = Trial::split(words).unwrap_or_else(|e| panic!("{e}"));
    let see = rest.split('&').find_map(|x| x.strip_prefix("see="));
    let word = |key: &str| rest.split('&').find_map(|x| x.strip_prefix(key));
    let number = |key: &str, usual: f64| word(key).map_or(usual, |x| x.parse().unwrap_or_else(|_| panic!("{key} a number")));
    let people = lent(word("net="), word("people=").map_or(people::PEOPLE, |x| x.parse().expect("people=: a number")));
    let rest: Vec<&str> = rest.split('&').filter(|x| !["see=", "net=", "people=", "met=", "evenings=", "types=", "lean=", "later="].iter().any(|key| x.starts_with(key))).collect();
    // The letter P only leads to people if somebody lends them or the council has its own, so the kinds are read here, and with them W's folder.
    let options = |text: &str| {
        let ours = |x: &str| x.starts_with("wrong=") || x.starts_with("kinds=") && x != "kinds=none";
        let (kinds, words): (Vec<&str>, Vec<&str>) = text.split('&').partition(|x| ours(x));
        let words = format!("file?{}", words.join("&"));
        let named = Named::parse(&words).unwrap_or_else(|e| panic!("{text}: {e}"));
        let strangers = named.open_strangers().unwrap_or_else(|e| panic!("{text}: {e}"));
        let (second, mut options) = (named.second.map(|(path, pays, gate)| (beside(name, path.to_str().expect("a path")), pays, gate)), named.options);
        for x in kinds {
            match x.split_once('=') {
                Some(("wrong", folder)) => options.wrong = Some(folder.into()),
                Some((_, letters)) => options.kinds = Kind::of_letters(letters).unwrap_or_else(|e| panic!("{text}: {e}")),
                None => unreachable!("both have a ="),
            }
        }
        assert_eq!(options.kinds.contains(&Kind::Wrong), options.wrong.is_some(), "{text}: kind W and wrong=DIR go together");
        (options, second, strangers)
    };
    let (ours, second, strangers) = options(&rest.join("&"));
    let Options { hedge, .. } = ours;
    let Some(see) = see else {
        let types = word("met=").map_or(vec![], |x| met(x, &Arc::new(alone(Arc::clone(file))), crowd_seed, number("types=", 1.0) as usize, number("lean=", 4.0)));
        let council = types.into_iter().fold(Council::with_people(Arc::clone(file), ours, people.as_ref()), Council::with_types).on_trial(trial).with_strangers(strangers);
        let Some((second, pays, gate)) = second else {
            let council = Arc::new(council);
            if every {
                return (Agent::new(words, move || Box::new(EveryHome(Adviser::new(Arc::clone(&council))))), None);
            }
            return (books.map_or_else(|| agent(words, Arc::clone(&council)), |arm| books::kept(words, &council, arm)), None);
        };
        return (agent(words, Arc::new(council.with_second(Arc::clone(&second), pays, gate))), Some(alone(second)));
    };
    let mut crowd = match see {
        "truth" => vec![],
        "maker" | "strangers" => tables.crowd(crowd_seed),
        "words" | "fine" | "mean" | "ours" | "remembered" => {
            assert!(!tables.folk && tables.own.is_none() && tables.beside.is_none(), "see={see} is for the exam's three kinds");
            vec![]
        }
        _ => panic!("see=truth, maker, strangers, words, fine, mean, ours or remembered"),
    };
    let weighing = Weighing { agree: true, margin: trial.margin, hedge, keep: 0.0, deals: trial.deals, allowed: trial.allowed, by_file: false, raises: trial.raises };
    let plain = Arc::new(alone(Arc::clone(file)));
    let known = match see {
        "strangers" => Known::Strangers,
        "ours" => Known::Mean(Model::Open(Arc::new(words::InWords { table: words::ours(), sizes: words::Sizes::Books(tables.crowd(crowd_seed)) }))),
        "remembered" => {
            let kind = tables.kind.unwrap_or(exam::Kind::Amateur);
            let (found, sizes) = remembered(kind, &plain, crowd_seed, number("evenings=", 100.0) as u64, number("types=", 1.0) as usize, number("lean=", 4.0));
            crowd = found.into_iter().map(|table| Model::Open(Arc::new(words::InWords { table, sizes: words::Sizes::Seen(sizes.clone()) }))).collect();
            if crowd.len() == 1 { Known::Mean(crowd.remove(0)) } else { Known::All }
        }
        "words" | "fine" | "mean" => {
            let people = tables.crowd(crowd_seed);
            let table = mean(&tables, &plain, crowd_seed, &people);
            match see {
                "words" => Known::Words(Own::Whole(words::Cut::Types, table)),
                "fine" => Known::Words(Own::Whole(words::Cut::Fine, table)),
                _ => Known::Mean(Model::Open(Arc::new(words::InWords { table, sizes: words::Sizes::Books(people) }))),
            }
        }
        _ => Known::All,
    };
    let later = number("later=", 0.0);
    assert!(later == 0.0 || see == "truth" && trial.margin == 0.0 && hedge == 0.0 && tables.beside.is_none(), "later= is for see=truth&margin=0&hedge=0 among five weak players");
    let seer = Arc::new(Seer { plain, tables, crowd: Arc::new(crowd), known, weighing, by_file: trial.by_file, later });
    let agent = Agent::new(words, move || {
        let seer = Arc::clone(&seer);
        Box::new(SeerSeated { seer, five: vec![], weak: [true; 5], notes: HashMap::new(), pasts: HashMap::new(), followed: Followed::default(), probs: ActionProbs::new() })
    });
    (agent, None)
}

/// A council by its words, without a second file and with nobody lent.
fn council(words: &str, file: &Arc<dyn File>) -> Council {
    let (trial, rest) = Trial::split(words).unwrap_or_else(|e| panic!("{e}"));
    let (kinds, rest): (Vec<&str>, Vec<&str>) = rest.split('&').partition(|x| x.starts_with("kinds="));
    let mut options = Named::parse(&format!("file?{}", rest.join("&"))).unwrap_or_else(|e| panic!("{words}: {e}")).options;
    kinds.iter().for_each(|x| options.kinds = Kind::of_letters(&x[6..]).unwrap_or_else(|e| panic!("{words}: {e}")));
    Council::with_people(Arc::clone(file), options, None).on_trial(trial)
}

/// Counts the time an arm thinks, and its moves.
#[derive(Default)]
struct Clocked {
    nanos: AtomicU64,
    moves: AtomicU64,
    /// Every decision: the cards on the board, and its milliseconds without the notes written after a hand.
    each: Mutex<Vec<(usize, f32)>>,
}

/// Decisions slower than this are counted, in milliseconds.
const GUARD: f32 = 250.0;

impl Clocked {
    /// Of all decisions, or of those with so many cards on the board: the middle one, the slowest of the quickest 95% and 99%, and the slowest of all; how many
    /// took longer than [`GUARD`]; and how many there were.
    fn times(&self, board: Option<usize>) -> ([f32; 4], usize, usize) {
        let mut each: Vec<f32> = self.each.lock().expect("no thread has died").iter().filter(|x| board.is_none_or(|b| b == x.0)).map(|x| x.1).collect();
        each.sort_by(f32::total_cmp);
        let at = |share: f64| each.get(((share * each.len() as f64).ceil() as usize).max(1) - 1).copied().unwrap_or(f32::NAN);
        ([0.5, 0.95, 0.99, 1.0].map(at), each.iter().filter(|&&x| x > GUARD).count(), each.len())
    }
}

struct Timed(Box<dyn Player>, Arc<Clocked>);

/// Our decisions of the hand being played, for `--homes all`: each move that the file may make, its chance, and the council's move there.
type Every = Vec<Vec<(Action, f64, Action)>>;

thread_local! {
    static EVERY: RefCell<Every> = const { RefCell::new(vec![]) };
    /// The time spent on asking, which no council at a table needs.
    static SPARE: Cell<Duration> = const { Cell::new(Duration::ZERO) };
}

/// A council in the chair that also says what it would have done for the file's other moves.
struct EveryHome(Adviser);

impl Player for EveryHome {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let action = self.0.act(view);
        let from = Instant::now();
        let every = self.0.every(view);
        EVERY.with_borrow_mut(|all| all.push(every));
        SPARE.set(SPARE.get() + from.elapsed());
        action
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.0.end_hand(view)
    }
}

impl Timed {
    fn timed<T>(&mut self, f: impl FnOnce(&mut Box<dyn Player>) -> T) -> T {
        SPARE.set(Duration::ZERO);
        let from = Instant::now();
        let out = f(&mut self.0);
        self.1.nanos.fetch_add((from.elapsed() - SPARE.get()).as_nanos() as u64, Ordering::Relaxed);
        out
    }
}

impl Player for Timed {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.1.moves.fetch_add(1, Ordering::Relaxed);
        let from = Instant::now();
        let action = self.timed(|p| p.act(view));
        self.1.each.lock().expect("no thread has died").push((view.board().len(), (from.elapsed() - SPARE.get()).as_secs_f32() * 1e3));
        action
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.timed(|p| p.end_hand(view))
    }
}

/// Who plays on in a play-out.
enum Rest<'a> {
    /// Players without a memory, by their number less 1.
    Same(&'a mut [Box<dyn Player>]),
    /// Players with moods, by seat: a new copy for every play-out.
    Moody(&'a Moodies),
}

/// What two moves of ours at `s` bring with everybody's own cards, all play-outs together: `lab.rs`'s.
struct Priced<const N: usize> {
    chips: [i64; N],
    /// Play-outs in which the pot was ours just as it is.
    at_once: [u64; N],
    /// By play-out: the seats, as bits, that were still in when the flop came after the first of the moves (at the end, if it never came), and the chips
    /// that it brought more than the last one.
    stayed: Vec<(u8, i64)>,
}

/// Which hands the others hold at `s`, by seat after ours clockwise, if all of them are players of `file`: every hand as likely as the file was to make the moves with it that its
/// seat has made. Those who folded too: what they threw away says something about the cards that are left.
fn held(s: &State, game: &Config, file: &dyn File) -> (Vec<usize>, Vec<Drawer>) {
    let (us, n) = (s.current_player().expect("our turn"), s.num_players());
    let starts = Starts::get();
    let used = mask(s.board()) | mask(&s.hole_cards(us));
    let (places, free): (Vec<usize>, Vec<[nlhe::Card; 2]>) = starts.hands.iter().copied().enumerate().filter(|(_, h)| used & mask(h) == 0).unzip();
    let mut weights = vec![vec![0.0; HANDS]; n];
    weights.iter_mut().for_each(|x| places.iter().for_each(|&i| x[i] = 1.0));
    let mut at = State::new(game, *s.deal()).expect("the same cards");
    let mut probs = ActionProbs::new();
    for m in s.history() {
        let seat = m.seat as usize;
        if seat != us {
            file.chances_of_each(&PublicState::new(&at), &free, &mut probs, &mut |i, probs| {
                let of = |x: &mut dyn Iterator<Item = &(Action, f64)>| x.map(|x| x.1.max(0.0)).sum::<f64>();
                let whole = of(&mut probs.as_slice().iter());
                weights[seat][places[i]] *= if whole > 0.0 { of(&mut probs.as_slice().iter().filter(|x| x.0 == m.action)) / whole } else { 0.0 };
            });
        }
        at.apply(m.action).expect("a legal move");
    }
    let seats: Vec<usize> = (1..n).map(|k| (us + k) % n).collect();
    let drawers = seats.iter().map(|&p| Drawer::new(weights[p].iter().copied())).collect();
    (seats, drawers)
}

/// By `files` each: who plays on for us after the first of the moves, after the second and so on. No move: that file makes this one too, by its own dice. The others have the cards
/// that they really hold, or with `held` others in every play-out ([`held`]).
#[allow(clippy::too_many_arguments)]
fn price<const N: usize>(
    s: &State,
    moves: [Option<Action>; N],
    seeds: u64,
    n: u64,
    files: [&Council; N],
    others: &mut Rest<'_>,
    ids: &[u32],
    held: Option<&(Vec<usize>, Vec<Drawer>)>,
) -> Priced<N> {
    let us = s.current_player().expect("our turn");
    let mut all = Priced { chips: [0; N], at_once: [0; N], stayed: vec![] };
    let still_in = |s: &State| (0..s.num_players()).filter(|&p| !s.is_folded(p)).fold(0u8, |seats, p| seats | 1 << p);
    let pot = diary::at_once(s, us) as i64;
    let mut probs = ActionProbs::new();
    for k in 0..n {
        let seed = mix(seeds, k);
        let mut dice = Dice::new(seed);
        let dealt = match held {
            None => {
                let mut deal = *s.deal();
                let mut used = deal.hole.iter().fold(mask(s.board()), |m, h| m | mask(h));
                deal.board[s.board().len()..].iter_mut().for_each(|c| *c = dice.card(&mut used));
                s.with_deal(deal).expect("different cards")
            }
            Some((seats, hands)) => playout::dealt(s, us, seats, &mut dice, |k, _| &hands[k]),
        };
        let (mut stayed, mut brought) = (None, [0; N]);
        for (which, action) in moves.into_iter().enumerate() {
            let mut at = dealt.clone();
            let mut moods = if let Rest::Moody(all) = others { copies(all) } else { vec![] };
            if let Some(action) = action {
                at.apply(action).expect("a legal move");
            }
            while let Some(p) = at.current_player() {
                if which == 0 && at.street().index() > 0 {
                    stayed.get_or_insert_with(|| still_in(&at));
                }
                let view = View::new(&at, p, mix(seed, 7 + p as u64));
                let action = match others {
                    _ if p == us => files[which].home(&view, &at, &mut probs),
                    Rest::Same(all) => all[ids[p] as usize - 1].act(&view),
                    Rest::Moody(_) => moods[p].as_mut().expect("a player").act(&view.with_ids(ids)),
                };
                at.apply(action).expect("a legal move");
            }
            let chips = at.payouts(&EvalRanker).expect("the hand is over")[us] as i64;
            if which == 0 {
                stayed.get_or_insert_with(|| still_in(&at));
            }
            brought[which] = chips;
            all.chips[which] += chips;
            all.at_once[which] += (chips == pot) as u64;
        }
        all.stayed.push((stayed.expect("a hand was played"), brought[0] - brought[N - 1]));
    }
    all
}

#[derive(Clone, Copy, Default)]
struct Count {
    /// Chips, by the part of the session.
    priced: [f64; 3],
    played: [f64; 3],
    moves: u64,
    changed: u64,
    /// Of a council with notes: hands that the second file played, hands in which it could change moves, accounts charged the council's price and the
    /// second file's, hands charged for the second file in which it stayed out, and what the others' accounts booked, in big blinds.
    second: u64,
    open: u64,
    /// Of them, those that were open beside a guest.
    beside: u64,
    charged: [u64; 2],
    idle: u64,
    booked: f64,
    /// Chips that the second file's hands are worth more than the same hands by our own file, before the council changes a move.
    switched: f64,
    /// Chips, on other cards of theirs in every play-out ([`held`]).
    redealt: f64,
}

fn main() {
    let mut args: HashMap<String, String> = HashMap::new();
    let mut words = std::env::args().skip(1);
    while let Some(key) = words.next() {
        let value = words.next().unwrap_or_else(|| panic!("{key} needs a value"));
        args.insert(key.trim_start_matches("--").into(), value);
    }
    let get = |key: &str, usual: &str| args.get(key).cloned().unwrap_or(usual.into());
    let number = |key: &str, usual: &str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    assert_eq!(hands(), &Starts::get().hands[..], "both crates count the hands in one order");
    let name = get("file", "");
    let file = open(&name);
    let (seed, weak, table) = (number("seed", "0"), number("tables", "0"), get("table", ""));
    // The folk's open tables that others have played with `folk play` are played on its own cards.
    let as_folk = table == "folk" && weak == seed && [1_317_844, 1_317_850].contains(&seed);
    assert!((1_317_721..=1_317_780).contains(&seed) || own::seed(seed) || seeds::ours(seed) || as_folk, "--seed: one of the council's");
    let own = own::maker(&table);
    let folk = table == "folk";
    let five: Vec<Agent> = get("five", "").split(';').filter(|x| !x.is_empty()).map(opponent).collect();
    assert_eq!(table == "files", !five.is_empty(), "--table files and --five go together");
    let tuning = if table == "files" { true } else if folk { folk::Range::Tuning.seeds().contains(&weak) } else if own.is_some() { own::seed(weak) } else { (1_316_601..=1_316_700).contains(&weak) };
    assert!(tuning, "--tables: a tuning seed, or for our own players one of ours");
    let kind = |name: &str| exam::Kind::named(name).unwrap_or_else(|| panic!("--table: no kind {name}"));
    let gut = table == "gut";
    let beside = args.get("weak").map(|_| {
        let file = open(&get("strong", ""));
        let strong: &'static Strong = Box::leak(Box::new(Strong { alone: Arc::new(alone(Arc::clone(&file))), file }));
        (number("weak", "5") as usize, strong)
    });
    assert!(beside.is_none_or(|x| x.0 <= 5) && (beside.is_none() || table != "files"), "--weak: at most five, and no table of files");
    let tables = Tables { kind: (table != "loose" && !gut && !folk && own.is_none() && five.is_empty()).then(|| kind(&table)), own, gut, folk, files: Vec::leak(five), seed: weak, beside };
    let moody = gut || folk;
    let names: Vec<String> = get("arms", "").split(',').filter(|x| !x.is_empty()).map(String::from).collect();
    let all_homes = match get("homes", "drawn").as_str() {
        "drawn" => false,
        "all" => true,
        x => panic!("--homes {x}: drawn or all"),
    };
    let only = |x: &String| x.split('&').any(|x| x == "home=seat") && !["see=", "told=", "seen=", "second=", "file=", "diary=", "log="].iter().any(|key| x.split('&').any(|x| x.starts_with(key)));
    assert!(!all_homes || !args.contains_key("books") && !args.contains_key("log") && names.iter().all(only), "--homes all is for councils with home=seat alone, without --books and --log");
    let clocks: Vec<Arc<Clocked>> = (0..=names.len()).map(|_| Arc::default()).collect();
    let judge = Arc::new(alone(Arc::clone(&file)));
    let (agents, seconds): (Vec<Agent>, Vec<Option<Council>>) =
        std::iter::once((agent("plain", Arc::clone(&judge)), None))
            .chain(names.iter().enumerate().map(|(k, x)| arm(x, &name, &file, tables, 1_317_723, args.contains_key("books").then_some(k + 1), seed, all_homes)))
            .unzip();
    // Another file's moves aren't changes of ours.
    let other: Vec<bool> = std::iter::once(false).chain(names.iter().map(|x| x.starts_with("file="))).collect();
    let arms: Vec<Agent> = agents
        .into_iter()
        .zip(&clocks)
        .map(|(a, clock)| {
            let clock = Arc::clone(clock);
            Agent::new(a.name().to_string(), move || Box::new(Timed(a.player(), Arc::clone(&clock))))
        })
        .collect();
    // By arm, session and tenth of it, for `--sure`: hands, open ones, big blinds of the priced moves, accounts charged, and of the strong and of the weak players' seats how many
    // there were and in how many the notes were sure by 95, 99, 99.9 and 99.99% that he isn't one of us; last the log odds of the strong and of the weak ones, added up.
    let sures: Mutex<HashMap<(usize, u64, u64), [f64; 16]>> = Mutex::default();
    // For `--track`: by arm, session and player, the hands in which he did more than fold, those in which he acted after the flop and those he showed.
    let track: Mutex<(HashMap<(usize, u64, u32), ([u32; 3], Vec<f64>)>, Vec<String>)> = Mutex::default();
    let guesses = |key: &str, usual: &str| -> Vec<Flat> { get(key, usual).split(';').filter(|x| !x.is_empty()).map(|x| Flat::parse(x).unwrap_or_else(|| panic!("--{key} {x}: POWER:SLIP"))).collect() };
    let (flats, also_flats) = (guesses("flat", ""), guesses("also-flat", "1:0.02"));
    let also = get("also", "");
    let also: Vec<(&str, Arc<dyn File>)> = also.split(';').filter(|x| !x.is_empty()).map(|x| x.split_once('=').expect("--also WORD=FILE")).map(|(word, x)| (word, open(x))).collect();
    // What the columns after `did` say, in their order.
    let of_guess = |word: &str, x: &Flat| format!("{word}{}:{}", x.power, x.slip);
    let mut columns: Vec<String> = if flats.is_empty() && also.is_empty() { vec![] } else { std::iter::once("file".to_string()).chain(flats.iter().map(|x| of_guess("", x))).collect() };
    also.iter().for_each(|(word, _)| columns.extend(std::iter::once(word.to_string()).chain(also_flats.iter().map(|x| of_guess(&format!("{word}-"), x)))));
    let config = SessionConfig {
        first: number("first", "0"),
        hands: number("hands", "300") as u32,
        threads: number("threads", "4") as usize,
        ..SessionConfig::new(seed, number("sessions", "8"))
    };
    let pricing = number("price", "60");
    let redeal: Option<(u64, &dyn File)> = args.get("redeal").map(|_| {
        let (weak, strong) = beside.filter(|_| pricing > 0).expect("--redeal goes with --weak 0, --strong and a price");
        assert!(weak == 0, "--redeal is for five copies of a file: nobody knows what the weak ones hold");
        (number("redeal", "400"), &*strong.file)
    });
    let every = number("every", "30").max(1);
    let counts: Mutex<HashMap<(u64, usize), Count>> = Mutex::default();
    let changes: Mutex<Vec<String>> = Mutex::default();
    let written: Mutex<Vec<String>> = Mutex::default();
    let worth = number("worth", "0") as usize;
    assert!(worth == 0 || !moody, "--worth is for players who can be opened and have no moods");
    let log: Option<Mutex<std::io::BufWriter<std::fs::File>>> = args.get("log").map(|path| {
        let mut out = std::io::BufWriter::new(std::fs::File::create(path).expect("the log is written"));
        names.iter().enumerate().for_each(|(arm, name)| writeln!(out, "# {} {name}", arm + 1).expect("written"));
        Mutex::new(out)
    });
    let books = args.get("books").map(|path| books::Books::new(path, &names));
    // By arm. The plain file writes nothing.
    let diaries: Vec<bool> = std::iter::once(false).chain(names.iter().map(|x| Trial::split(x).is_ok_and(|x| x.0.diary > 0.0))).collect();
    // Moves of the players with moods that their copies repeated, and those they didn't.
    let copied = [AtomicU64::new(0), AtomicU64::new(0)];
    let game = Config::new(&[config.stack; 6], config.small_blind, config.big_blind, 0, 0).expect("a table");
    let bb = config.big_blind as f64;
    let seen = |x: SessionSeen<'_>| {
        let us = x.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
        let part = PARTS.iter().rposition(|&from| x.number >= from).expect("a part");
        let mut count = Count::default();
        count.played[part] = x.won;
        let played = second::take(0).unwrap_or_default();
        (count.second, count.open, count.beside) = (played.second as u64, played.open as u64, played.beside as u64);
        (count.charged, count.booked) = (played.charged.map(u64::from), played.booked);
        count.idle = (played.charged[1] > 0 && !played.second) as u64;
        // Whose moves were the home moves of this hand.
        let strong = &judge;
        let judge = if played.second { seconds[x.arm].as_ref().expect("a second file") } else { strong };
        let mut asked = false;
        let mut others: Vec<Box<dyn Player>> = vec![];
        let mut probs = ActionProbs::new();
        let mut lines = vec![];
        let mut diary_lines = vec![];
        let mut told = diary::take().into_iter();
        let mut homes = EVERY.take().into_iter();
        let mut pages = ledger::take().into_iter().peekable();
        let mut pages_text = String::new();
        let mut followed = Followed::default();
        let mut at = State::new(&game, *x.hand.state.deal()).expect("the same cards");
        let mut moods: Moodies = (0..if moody { 6 } else { 0 }).map(|_| None).collect();
        MOODS.with_borrow_mut(|all| all.drain(..).for_each(|(seat, player)| moods[seat] = Some(player)));
        for (k, m) in x.hand.state.history().iter().enumerate() {
            if m.seat as usize == us {
                count.moves += 1;
                if other[x.arm] {
                    at.apply(m.action).expect("a legal move");
                    continue;
                }
                // At our first decision: the whole hand by the second file, against the whole hand by our own.
                if played.second && pricing > 0 && !std::mem::replace(&mut asked, true) {
                    if others.is_empty() && !moody {
                        others = tables.agents(x.session).iter().map(Agent::player).collect();
                    }
                    let mut rest = if moody { Rest::Moody(&moods) } else { Rest::Same(&mut others) };
                    let priced = price(&at, [None; 2], mix(mix(x.seeds[us], 61), k as u64), pricing, [judge, strong], &mut rest, x.ids, None);
                    count.switched = (priced.chips[0] - priced.chips[1]) as f64 / pricing as f64;
                }
                let home = judge.home(&View::new(&at, us, x.seeds[us]), &at, &mut probs);
                if let (Some(page), Some(_)) = (pages.next_if(|page| page.at == k), &log) {
                    assert_eq!((page.home, page.chosen), (home, m.action), "the log has another move");
                    if others.is_empty() && !moody {
                        others = tables.agents(x.session).iter().map(Agent::player).collect();
                    }
                    let seed = mix(mix(x.seeds[us], 60), k as u64);
                    // Each beside the file's own move, on the same dice as every changed move is priced on.
                    let prices = page.lines.iter().filter(|_| pricing > 0).map(|line| {
                        let mut rest = if moody { Rest::Moody(&moods) } else { Rest::Same(&mut others) };
                        let priced = price(&at, [Some(line.action), Some(home)], seed, pricing, [judge; 2], &mut rest, x.ids, None);
                        (priced.chips[0] - priced.chips[1]) as f64 / pricing as f64
                    });
                    let prices: Vec<f64> = prices.collect();
                    let worths = (worth > 0).then(|| {
                        let s = turned(&at);
                        followed.follow(&s, s.current_player().expect("our turn"));
                        let five = tables.truth(x.session);
                        let asked: [Vec<Candidate>; SEATS] = std::array::from_fn(|p| {
                            let id = x.ids[(p + at.button()) % 6] as usize;
                            if id > 0 && !s.is_folded(p) { vec![(id, &five[id - 1], 1.0)] } else { vec![] }
                        });
                        let moves: Vec<Action> = std::iter::once(home).chain(page.lines.iter().map(|x| x.action)).collect();
                        ledger::worth(&s, &Others::at(&s, vec![asked]), at.hole_cards(us), &moves, judge.file(), &mut followed, mix(seed, 1), worth)
                    });
                    let whose = format!("{},{},{}", x.arm, x.session, x.number);
                    if worths.as_ref().is_none_or(Option::is_some) {
                        pages_text += &pages::paged(&page, &whose, &at, us, &prices, worths.flatten().as_deref(), bb);
                        pages_text.push('\n');
                    }
                }
                count.changed += (home != m.action) as u64;
                // What is priced: the council's move, the file's, and how much of the decision that is.
                let mut pairs = vec![(m.action, home, 1.0)];
                if all_homes && x.arm > 0 {
                    let said = homes.next().expect("the council was asked at every decision");
                    assert!(said.iter().any(|x| (x.0, x.2) == (home, m.action)), "the council was asked and played another move");
                    pairs = said.into_iter().map(|(home, share, action)| (action, home, share)).collect();
                }
                let mut held = None;
                for (action, home, share) in pairs.into_iter().filter(|x| x.0 != x.1) {
                    if x.arm > 0 && pricing > 0 {
                        if others.is_empty() && !moody {
                            others = tables.agents(x.session).iter().map(Agent::player).collect();
                        }
                        // The same dice for every arm that comes here.
                        let seed = mix(mix(x.seeds[us], 60), k as u64);
                        let mut rest = if moody { Rest::Moody(&moods) } else { Rest::Same(&mut others) };
                        let priced = price(&at, [Some(action), Some(home)], seed, pricing, [judge; 2], &mut rest, x.ids, None);
                        let chips = share * (priced.chips[0] - priced.chips[1]) as f64 / pricing as f64;
                        count.priced[part] += chips;
                        let again = redeal.map(|(deals, file)| {
                            let priced = price(&at, [Some(action), Some(home)], mix(seed, 2), deals, [judge; 2], &mut rest, x.ids, Some(held.get_or_insert_with(|| self::held(&at, &game, file))));
                            share * (priced.chips[0] - priced.chips[1]) as f64 / deals as f64
                        });
                        count.redealt += again.unwrap_or(0.0);
                        let hand = Starts::get().at(at.hole_cards(us));
                        let beats = match at.board() {
                            [] => 1.0 - Starts::get().place[hand],
                            board => OnBoard::new(board).place[hand] as f64,
                        };
                        let file = probs.as_slice();
                        let chance = file.iter().filter(|x| x.0 == action).map(|x| x.1).sum::<f64>() / file.iter().map(|x| x.1).sum::<f64>();
                        let most = file.iter().filter_map(|x| if let Action::RaiseTo(to) = x.0 { Some(to) } else { None }).max().unwrap_or(0);
                        let live = (0..6).filter(|&p| p != us && !at.is_folded(p)).count();
                        let mut line = format!(
                            "{},{},{},{},{live},{},{},{},{},{},{:.3},{:.3},{most},{:.4}",
                            x.arm, x.session, x.number, at.street().index(), at.pot(), at.max_bet(), at.bets()[us], pages::word(home), pages::word(action),
                            beats, chance, chips / bb
                        );
                        if tables.beside.is_some() {
                            let weak = tables.weak(x.session);
                            let still = (0..6).filter(|&p| p != us && !at.is_folded(p));
                            let least = still.clone().map(|p| played.sure[p]).fold(f32::INFINITY, f32::min);
                            let (weak, strong): (Vec<usize>, Vec<usize>) = still.partition(|&p| weak[x.ids[p] as usize - 1]);
                            let behind = strong.iter().filter(|&&p| at.history().iter().all(|m| m.seat as usize != p)).count();
                            // The part of `bb` that came where no strong one was still in at the flop.
                            let seats = strong.iter().fold(0u8, |seats, p| seats | 1 << p);
                            let alone: i64 = priced.stayed.iter().filter(|x| x.0 & seats == 0).map(|x| x.1).sum();
                            line += &format!(",{},{},{behind},{least:.2},{:.4}", weak.len(), strong.len(), share * alone as f64 / pricing as f64 / bb);
                            line += &again.map_or(String::new(), |x| format!(",{:.4}", x / bb));
                        }
                        if all_homes {
                            line += &format!(",{share:.4}");
                        }
                        if diaries[x.arm] {
                            let told = told.next().expect("the council wrote this move down");
                            assert_eq!(told.moves, [m.action, home], "the diary has another move");
                            let of = |x: &diary::Reckoned| {
                                let [a, b] = x.worth.map(|x| x / bb);
                                format!("{:.4},{:.4},{a:.4},{b:.4},{:.4},{:.4}", x.gain / bb, x.error / bb, x.at_once[0], x.at_once[1])
                            };
                            let [a, b] = priced.chips.map(|x| x as f64 / pricing as f64 / bb);
                            let [once, homes] = priced.at_once.map(|x| x as f64 / pricing as f64);
                            let pot = diary::at_once(&at, us) as f64 / bb;
                            // By kind, in the order of `kinds=`: how well it foretold them, and what it sees in the move on the deals of the choice, and anew.
                            let row = |x: Vec<f64>| x.iter().map(|x| format!("{x:.4}")).collect::<Vec<_>>().join(";");
                            let gains = |x: &diary::Reckoned| row(x.by_kind.iter().map(|x| x[0] / bb).collect());
                            let kinds = format!("{},{},{}", row(told.told.to_vec()), gains(&told.then), gains(&told.anew));
                            diary_lines.push(format!("{line},{pot:.4},{a:.4},{b:.4},{once:.4},{homes:.4},{},{},{kinds}", of(&told.then), of(&told.anew)));
                        }
                        lines.push(line);
                    }
                }
            }
            if moody && m.seat as usize != us {
                let seat = m.seat as usize;
                let did = moods[seat].as_mut().expect("a player").act(&View::new(&at, seat, x.seeds[seat]).with_ids(x.ids));
                copied[(did != m.action) as usize].fetch_add(1, Ordering::Relaxed);
            }
            at.apply(m.action).expect("a legal move");
        }
        assert!(told.next().is_none(), "the diary has more moves than were made");
        assert!(homes.next().is_none(), "more decisions were asked about than were made");
        if let Some(books) = books.as_ref().filter(|_| x.arm > 0) {
            books.write(&x, us);
        }
        assert!(pages.next().is_none(), "the log has more decisions than were made");
        if let Some(log) = log.as_ref().filter(|_| !pages_text.is_empty()) {
            log.lock().expect("no thread has died").write_all(pages_text.as_bytes()).expect("written");
        }
        if !diary_lines.is_empty() {
            written.lock().expect("no thread has died").append(&mut diary_lines);
        }
        if !lines.is_empty() {
            changes.lock().expect("no thread has died").append(&mut lines);
        }
        if x.arm > 0 && args.contains_key("sure") {
            let weak = tables.weak(x.session);
            let mut row = [1.0, count.open as f64, count.priced[part] / bb, count.charged[0] as f64, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
            for p in (0..6).filter(|&p| p != us) {
                let from = if weak[x.ids[p] as usize - 1] { 9 } else { 4 };
                row[from] += 1.0;
                row[14 + (from == 9) as usize] += played.sure[p] as f64;
                LINES.iter().enumerate().for_each(|(k, line)| row[from + 1 + k] += (played.sure[p] as f64 >= (line / (1.0 - line)).ln()) as u8 as f64);
            }
            let mut sures = sures.lock().expect("no thread has died");
            let all = sures.entry((x.arm, x.session, x.number as u64 * 10 / config.hands as u64)).or_default();
            all.iter_mut().zip(row).for_each(|(a, b)| *a += b);
        }
        if x.arm > 0 && args.contains_key("track") {
            let weak = tables.weak(x.session);
            let s = &x.hand.state;
            let up: Vec<bool> = (0..6).map(|p| !s.is_folded(p) && s.active_mask().count_ones() > 1).collect();
            let mut of_flats = if columns.is_empty() { vec![None; 6] } else { flat::told(s, us, &up, &*file, &flats) };
            for (_, other) in &also {
                let more = flat::told(s, us, &up, &**other, &also_flats);
                of_flats.iter_mut().zip(more).for_each(|(all, more)| if let (Some(all), Some(more)) = (all, more) { all.extend(more) });
            }
            let mut track = track.lock().expect("no thread has died");
            let (told, lines) = &mut *track;
            for p in (0..6).filter(|&p| p != us) {
                let id = x.ids[p];
                let (so_far, likely) = told.entry((x.arm, x.session, id)).or_insert(([0; 3], vec![0.0; columns.len()]));
                if x.number as u64 % every == 0 || x.number as u64 + 1 == config.hands as u64 {
                    let [in_it, after, shown] = *so_far;
                    // What he does in this hand, street by street: f, x, c, r. The notes above are those from before it.
                    let mut did = String::new();
                    for (k, m) in x.hand.state.history().iter().enumerate().filter(|x| x.1.seat as usize == p) {
                        let before = x.hand.state.history()[..k].iter().rev().find(|m| m.seat as usize == p).map_or(0, |m| m.street.index());
                        (before..m.street.index()).for_each(|_| did.push('/'));
                        did.push(['f', 'x', 'c', 'r'][Did::of(m.action) as usize]);
                    }
                    lines.push(format!("{},{},{id},{},{:03},{:.3},{in_it},{after},{shown},{did}{}", x.arm, x.session, weak[id as usize - 1] as u8, x.number, played.sure[p], likely.iter().map(|x| format!(",{x:.3}")).collect::<String>()));
                }
                if let Some(now) = &of_flats[p] {
                    likely.iter_mut().zip(now).for_each(|(sum, x)| *sum += x.max(LEAST_HAND).ln());
                }
                let mine = || x.hand.state.history().iter().filter(|m| m.seat as usize == p);
                let after = mine().any(|m| m.street.index() > 0);
                *so_far = [so_far[0] + mine().any(|m| m.action != Action::Fold) as u32, so_far[1] + after as u32,
                    so_far[2] + (!x.hand.state.is_folded(p) && x.hand.state.active_mask().count_ones() > 1) as u32];
            }
        }
        let mut counts = counts.lock().expect("no thread has died");
        let all = counts.entry((x.session, x.arm)).or_default();
        for part in 0..3 {
            all.priced[part] += count.priced[part];
            all.played[part] += count.played[part];
        }
        all.moves += count.moves;
        all.changed += count.changed;
        all.second += count.second;
        all.open += count.open;
        all.beside += count.beside;
        all.charged = std::array::from_fn(|k| all.charged[k] + count.charged[k]);
        all.idle += count.idle;
        all.booked += count.booked;
        all.switched += count.switched;
        all.redealt += count.redealt;
    };
    let from = Instant::now();
    assert!(!gut || names.iter().all(|x| !x.contains("see=")), "nobody looks into the blind kind");
    let rows = play_sessions(&config, &arms, &|s| tables.agents(s), &seen).expect("a table");
    let took = from.elapsed().as_secs_f64();
    let counts = counts.into_inner().expect("no thread has died");
    let all: Vec<&str> = std::iter::once("plain").chain(names.iter().map(String::as_str)).collect();
    if let Some(path) = args.get("out") {
        let mut text = String::from("table,tables,seed,session,hands,arm,played,priced,played_1,played_2,played_3,priced_1,priced_2,priced_3,moves,changed,illegal,second,open,charged_p,charged_c,idle,booked,switched\n");
        if beside.is_some() {
            text = text.replace('\n', if redeal.is_some() { ",weak,beside,redealt\n" } else { ",weak,beside\n" });
        }
        for row in &rows {
            for (arm, name) in all.iter().enumerate() {
                let c = counts[&(row.session, arm)];
                // Big blinds in the whole session, and in its three parts.
                let parts: Vec<String> = c.played.iter().chain(&c.priced).map(|x| format!("{:.3}", x / bb)).collect();
                let sum = |x: &[f64]| x.iter().sum::<f64>() / bb;
                text += &format!(
                    "{table},{weak},{seed},{},{},{name},{:.3},{:.3},{},{},{},{},{},{},{},{},{},{:.4},{:.3}",
                    row.session, config.hands, sum(&c.played), sum(&c.priced), parts.join(","), c.moves, c.changed, row.illegal[arm],
                    c.second, c.open, c.charged[0], c.charged[1], c.idle, c.booked, c.switched / bb
                );
                text += &beside.map_or(String::new(), |x| format!(",{},{}", x.0, c.beside));
                text += &redeal.map_or("\n".into(), |_| format!(",{:.4}\n", c.redealt / bb));
            }
        }
        std::fs::write(path, &text).expect("the rows are written");
    }
    if let Some(path) = args.get("track") {
        let mut lines = track.into_inner().expect("no thread has died").1;
        lines.sort();
        let head: String = all.iter().enumerate().map(|(arm, name)| format!("# {arm} {name}\n")).collect();
        let names: String = columns.iter().map(|x| format!(",{x}")).collect();
        std::fs::write(path, head + "arm,session,player,weak,hand,sure,in_it,after_flop,shown,did" + &names + "\n" + &lines.join("\n") + "\n").expect("the rows are written");
    }
    if let Some(path) = args.get("sure") {
        let mut lines: Vec<_> = sures.into_inner().expect("no thread has died").into_iter().collect();
        lines.sort_by_key(|x| x.0);
        let mut text: String = all.iter().enumerate().map(|(arm, name)| format!("# {arm} {name}\n")).collect();
        text += "arm,session,tenth,hands,open,bb,charged,strong,strong_95,strong_99,strong_999,strong_9999,weak,weak_95,weak_99,weak_999,weak_9999,strong_odds,weak_odds\n";
        for ((arm, session, tenth), x) in lines {
            let x: Vec<String> = x.iter().enumerate().map(|(k, v)| if k == 2 { format!("{v:.3}") } else { format!("{v}") }).collect();
            text += &format!("{arm},{session},{tenth},{}\n", x.join(","));
        }
        std::fs::write(path, text).expect("the rows are written");
    }
    // The pot that is ours if everybody folds, and after each move our chips and how often that happens: by the price, by the council, and by the council anew.
    let more = "at_once,won,won_home,fold,fold_home,gain,error,worth,worth_home,told_fold,told_fold_home,\
                gain_2,error_2,worth_2,worth_home_2,told_fold_2,told_fold_home_2,kinds_told,kinds_gain,kinds_gain_2";
    for (path, lines, more) in [("moves", changes, "".to_string()), ("diary", written, format!(",{more}"))] {
        let Some(path) = args.get(path) else { continue };
        let mut out = std::io::BufWriter::new(std::fs::File::create(path).expect("the moves are written"));
        all.iter().enumerate().for_each(|(arm, name)| writeln!(out, "# {arm} {name}").expect("written"));
        let more = if all_homes { ",share" } else { &*more };
        writeln!(out, "arm,session,hand,street,live,pot,bet,ours_in,home,move,beats,file_chance,file_most,bb{}{more}", match (&beside, &redeal) {
            (None, _) => "",
            (_, None) => ",weak,strong,behind,sure,bb_alone",
            _ => ",weak,strong,behind,sure,bb_alone,bb_redealt",
        })
        .expect("written");
        let mut lines = lines.into_inner().expect("no thread has died");
        lines.sort();
        lines.iter().for_each(|x| writeln!(out, "{x}").expect("written"));
    }
    let stats = |x: Vec<f64>| {
        let n = x.len() as f64;
        let mean = x.iter().sum::<f64>() / n;
        (mean, (x.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
    };
    println!("{table}, tables {weak}, cards {seed}: {} sessions of {} hands an arm, {took:.0} s", rows.len(), config.hands);
    if moody {
        let [same, not] = copied.map(|x| x.into_inner());
        println!("the players' copies repeated {same} moves and missed {not}");
        assert_eq!(not, 0, "a copy is not its player: the priced figures are worth nothing");
    }
    for (arm, name) in all.iter().enumerate() {
        let scale = 100.0 / bb / config.hands as f64;
        let of = |f: &dyn Fn(&arena::SessionRow) -> f64| stats(rows.iter().map(f).collect());
        let played = of(&|r| r.bb_per_100[arm] - if arm > 0 { r.bb_per_100[0] } else { 0.0 });
        let priced = of(&|r| counts[&(r.session, arm)].priced.iter().sum::<f64>() * scale);
        let sum = |f: &dyn Fn(&Count) -> u64| rows.iter().map(|r| f(&counts[&(r.session, arm)])).sum::<u64>() as f64;
        let ms = clocks[arm].nanos.load(Ordering::Relaxed) as f64 / 1e6 / clocks[arm].moves.load(Ordering::Relaxed) as f64;
        let hands = rows.len() as f64 * config.hands as f64;
        let switched = of(&|r| counts[&(r.session, arm)].switched * scale);
        let redealt = of(&|r| counts[&(r.session, arm)].redealt * scale);
        let modes = if redeal.is_some() {
            format!("  redealt {:+7.3} ± {:.3}", redealt.0, redealt.1)
        } else if seconds[arm].is_some() { format!("  switch priced {:+6.2} ± {:5.2}, second file {:4.1}% of the hands, open {:4.1}%", switched.0, switched.1, 100.0 * sum(&|c| c.second) / hands, 100.0 * sum(&|c| c.open) / hands) } else { String::new() };
        println!(
            "{name:75} played {:+7.2} ± {:5.2}  priced {:+7.2} ± {:5.2}  changed {:5.2}%  {ms:7.3} ms a move{modes}",
            played.0, played.1, priced.0, priced.1, 100.0 * sum(&|c| c.changed) / sum(&|c| c.moves)
        );
    }
    // The two blocks that `lab` prints, without a time limit: `docs/research/runs/council/next_version/council_2/read.py` reads both.
    println!("one decision, in milliseconds: the middle one, 95%, 99%, the slowest; how many above {GUARD}; how often the time was up; the notes");
    for (name, clock) in all.iter().zip(&clocks) {
        let ([middle, most, nearly_all, slowest], slow, moves) = clock.times(None);
        let thought: f64 = clock.each.lock().expect("no thread has died").iter().map(|x| x.1 as f64).sum();
        let notes = (clock.nanos.load(Ordering::Relaxed) as f64 / 1e6 - thought) / moves as f64;
        println!("{name:75} {middle:8.3} {most:8.2} {nearly_all:8.2} {slowest:8.2}  {slow} and 0 of {moves}  {notes:.3}");
    }
    println!("the same by street, and how many decisions");
    for (name, clock) in all.iter().zip(&clocks) {
        for (street, board) in [("preflop", 0), ("flop", 3), ("turn", 4), ("river", 5)] {
            let ([middle, most, nearly_all, slowest], _, moves) = clock.times(Some(board));
            println!("{name:75} {street:7} {middle:8.3} {most:8.2} {nearly_all:8.2} {slowest:8.2}  {moves}");
        }
    }
}
