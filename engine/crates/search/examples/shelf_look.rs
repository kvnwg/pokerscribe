//! Whether two names of whole bots are one and the same bot, and what each needs (`docs/research/runs/stack_sizes/README.md`, "One set of notes, many books").
//!
//! ```text
//! shelf_look STACKS SESSIONS HANDS SEED THREADS NAME [NAME...]
//! ```
//!
//! Each NAME (`both:council:...|over:...`) plays the same SESSIONS of HANDS hands against five of the simulator's tuning bots. Compared with the first name: every
//! move of ours, all its chances, whose word it was and all the notes after every hand, digit for digit. STACKS: `each:50,100,200` gives everybody the same,
//! another number for every hand; `100` and `drawn:50,100,200` are the arena's. Printed for each name: how many hands differ and where the first one is, how
//! long opening and a hand took, and the memory after opening and after the play (a file that is mapped counts under "of files" as far as it was touched, and
//! the machine takes that back when it needs it). For a name on a shelf also: how many of our moves each book was asked for, and in how many hands another
//! book was asked for a later move than for the first, because somebody had folded.

use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{mix, play_hand_known, Agent, Decisions, Player, Stacks, View};
use lbr::chumps::AlwaysCall;
use lbr::{PublicState, Strategy};
use nlhe::{Action, Chips, Config, Deal, Rake};
use rayon::prelude::*;
use search::agents::visible_state;
use search::both::{Both, From, Seated};
use search::depth::Depths;

/// One hand of ours: its moves, each with its chances and whose word it was, and the notes after it.
#[derive(Clone, Debug, Default, PartialEq)]
struct Hand {
    moves: Vec<(Action, From, Vec<(Action, f64)>)>,
    notes: Vec<(u32, String)>,
    seconds: Vec<f64>,
    /// Which book of a shelf was asked for each move.
    books: Vec<usize>,
}

impl Hand {
    fn same(&self, other: &Hand) -> bool {
        self.moves == other.moves && self.notes == other.notes
    }
}

struct Watched {
    bot: Seated,
    now: Hand,
    hands: Arc<Mutex<Vec<Hand>>>,
    shelf: Option<Arc<Depths>>,
}

impl Player for Watched {
    fn begin_session(&mut self, session: u64) {
        Player::begin_session(&mut self.bot, session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        Player::begin_hand(&mut self.bot, view);
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        if let Some(shelf) = &self.shelf {
            self.now.books.push(shelf.which(&PublicState::new(&visible_state(view))));
        }
        let start = Instant::now();
        let action = self.bot.act(view);
        self.now.seconds.push(start.elapsed().as_secs_f64());
        self.now.moves.push((action, self.bot.from(), Player::probabilities(&self.bot).unwrap_or_default().to_vec()));
        action
    }
    fn end_hand(&mut self, view: &View<'_>) {
        Player::end_hand(&mut self.bot, view);
        self.now.notes = self.bot.adviser().notes().iter().map(|(&about, x)| (about, x.line())).collect();
        self.now.notes.sort();
        self.hands.lock().unwrap().push(std::mem::take(&mut self.now));
    }
}

/// How deep everybody sits in a hand with these cards.
enum Table {
    Each(Vec<Chips>),
    Arena(Stacks),
}

impl Table {
    fn parse(text: &str) -> Table {
        let chips = |x: &str| x.trim().parse::<Chips>().expect("big blinds") * 100;
        match (text.strip_prefix("each:"), text.parse::<Chips>()) {
            (Some(list), _) => Table::Each(list.split(',').map(chips).collect()),
            (_, Ok(all)) => Table::Each(vec![all * 100]),
            _ => Table::Arena(Stacks::parse(text, 100).expect("the stacks")),
        }
    }
    fn at(&self, seed: u64) -> Vec<Chips> {
        match self {
            Table::Each(list) => vec![list[(mix(seed, 3) % list.len() as u64) as usize]; 6],
            Table::Arena(stacks) => stacks.of(10_000, 6, seed),
        }
    }
}

/// The books of a whole bot's shelf by their tables alone, to ask which one a spot belongs to.
fn shelf_of(name: &str) -> Option<Arc<Depths>> {
    let path = name.split_once("@shelf:")?.1;
    let books = search::shelf::read(path).unwrap_or_else(|e| panic!("{e}"));
    Some(Arc::new(Depths::at_tables(books.into_iter().map(|b| (b.table, Arc::new(AlwaysCall) as Arc<dyn Strategy + Send + Sync>)).collect())))
}

fn session(bot: &Arc<Both>, shelf: &Option<Arc<Depths>>, seed: u64, number: u64, hands: u64, table: &Table) -> Vec<Hand> {
    let out = Arc::<Mutex<Vec<Hand>>>::default();
    let watched = Watched { bot: Seated::new(Arc::clone(bot)), now: Hand::default(), hands: Arc::clone(&out), shelf: shelf.clone() };
    let mut players: Vec<Box<dyn Player>> = vec![Box::new(watched)];
    let others = ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"].map(|name| arena::simbots::agent(name).expect("a bot"));
    players.extend(others.iter().map(Agent::player));
    players.iter_mut().for_each(|p| p.begin_session(number));
    let mut decisions = Decisions::new();
    for h in 0..hands {
        let deal = mix(mix(seed, number), h);
        let config = Config::new(&table.at(deal), 50, 100, 0, h as usize % 6).expect("a table");
        let seeds: [u64; 6] = std::array::from_fn(|seat| mix(deal, 100 + seat as u64));
        let hand = play_hand_known(&config, &Rake::NONE, Deal::from_seed(deal, 6, 0), &mut players, &seeds, &[0, 1, 2, 3, 4, 5], &mut decisions).expect("a deal");
        assert_eq!(hand.illegal[0], 0, "an illegal move of ours in session {number}, hand {h}");
    }
    drop(players);
    Arc::try_unwrap(out).expect("nobody else holds it").into_inner().unwrap()
}

/// This program's memory in GB: its own, and pages of files.
fn memory() -> String {
    let status = std::fs::read_to_string("/proc/self/status").unwrap_or_default();
    let of = |what: &str| status.lines().find_map(|x| x.strip_prefix(what)?.split_whitespace().next()?.parse::<f64>().ok()).unwrap_or(0.0) / 1048576.0;
    format!("{:.2} GB of its own and {:.2} GB of files", of("RssAnon:"), of("RssFile:"))
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [stacks, sessions, hands, seed, threads, names @ ..] = &args[..] else { panic!("shelf_look STACKS SESSIONS HANDS SEED THREADS NAME [NAME...]") };
    let [sessions, hands, seed, threads] = [sessions, hands, seed, threads].map(|x| x.parse::<u64>().expect("a number"));
    let table = Table::parse(stacks);
    rayon::ThreadPoolBuilder::new().num_threads(threads as usize).build_global().expect("threads");
    let mut first: Option<Vec<Vec<Hand>>> = None;
    for (i, name) in names.iter().enumerate() {
        let start = Instant::now();
        let bot = search::agents::both_named(name, 0).expect("a name both:council:...|over:...").unwrap_or_else(|e| panic!("{e}"));
        println!("{}: {name}\n    opened in {:.1} s, {}", i + 1, start.elapsed().as_secs_f64(), memory());
        let (start, shelf) = (Instant::now(), shelf_of(name));
        let played: Vec<Vec<Hand>> = (0..sessions).into_par_iter().map(|s| session(&bot, &shelf, seed, s, hands, &table)).collect();
        let took = start.elapsed().as_secs_f64();
        let mut seconds: Vec<f64> = played.iter().flatten().flat_map(|h| h.seconds.iter().copied()).collect();
        seconds.sort_by(f64::total_cmp);
        let at = |share: f64| seconds[((seconds.len() - 1) as f64 * share) as usize];
        let words = played.iter().flatten().flat_map(|h| &h.moves).filter(|m| m.1 == From::Council).count();
        println!("    {} hands, {} moves of ours, {words} of them the council's word", sessions * hands, seconds.len());
        println!("    {:.2} s a hand with {threads} threads; a move: half under {:.3} s, 95 in 100 under {:.2} s, the longest {:.2} s", took / (sessions * hands) as f64, at(0.5), at(0.95), at(1.0));
        println!("    {} after the play", memory());
        if let Some(shelf) = &shelf {
            let hands: Vec<&Hand> = played.iter().flatten().filter(|h| !h.books.is_empty()).collect();
            let of = |i: usize| hands.iter().flat_map(|h| &h.books).filter(|&&b| b == i).count();
            let books: Vec<String> = shelf.tables().iter().enumerate().map(|(i, t)| format!("{} players {} blinds: {}", t.players, t.blinds, of(i))).collect();
            let later = hands.iter().filter(|h| h.books.iter().any(|b| b != &h.books[0])).count();
            println!("    moves by book: {}; hands with another book for a later move: {later} of {} with a move of ours", books.join(", "), hands.len());
        }
        match &first {
            None => first = Some(played),
            Some(first) => {
                let pairs = first.iter().zip(&played).enumerate().flat_map(|(s, (a, b))| a.iter().zip(b).enumerate().map(move |(h, (a, b))| (s, h, a, b)));
                let others: Vec<_> = pairs.filter(|x| !x.2.same(x.3)).collect();
                println!("    hands with another move, another chance or other notes than the first name's: {}", others.len());
                if let Some((s, h, a, b)) = others.first() {
                    println!("    the first: session {s}, hand {h}\n      {:?}\n      {:?}", a.moves, b.moves);
                }
            }
        }
    }
}
