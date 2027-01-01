//! A shelf of books under the whole bot (`search::shelf`): one set of notes over hands with different stacks, and each hand's questions go to its own book.
//! With one book on it, and with several copies of one, it plays and learns digit for digit as the bot on the plain file. So does the bot whose council tells
//! the searcher what the others hold (`hands=`). The last two tests open shelves by their names, on small files that they train (nightly: they need card
//! groups).

use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex};

use arena::{mix, play_hand_known, Agent, Decisions, Player, View};
use blueprint::{Buckets, TableRun, TableSpec, Training};
use council::agent::{Council, Named};
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Config, Deal, Rake, State, Street};
use search::agents::Shared;
use search::both::{Both, From, Seated, Searcher};
use search::council_river::Telling;
use search::depth::{Depths, Table};
use search::over::Over;
use search::patch::{Answers, Patch};
use search::solve::Settings;

#[path = "../../council/tests/common/toy.rs"]
mod toy;

/// A book: the toy's chances, or those of another player, who takes any move more often. A searcher on it plays high cards faster after the flop.
#[derive(Clone, Default)]
struct Book {
    other: bool,
    thinks: bool,
    /// How many hands' answers it gave.
    asked: Arc<AtomicU64>,
}

impl Strategy for Book {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.asked.fetch_add(1, Relaxed);
        toy::Toy.chances(public, hole, out);
        let fast = if self.thinks && public.street() != Street::Preflop { 0.3 * (hole[0] / 4 + hole[1] / 4) as f64 / 24.0 } else { 0.0 };
        let any = if self.other { 0.3 } else { 0.0 };
        let toy: Vec<(Action, f64)> = out.as_slice().to_vec();
        out.clear();
        for (i, (action, p)) in toy.iter().enumerate() {
            let p = if any > 0.0 { p * (1.0 - any) + any / toy.len() as f64 } else { *p };
            out.push(*action, if fast > 0.0 { p * (1.0 - fast) + if i + 1 == toy.len() { fast } else { 0.0 } } else { p });
        }
    }
}

impl File for Book {}

/// One file that knows by itself what each of two books says: the first with 50 big blinds to play for, the second with 100. Written without the shelf's rule,
/// for tables at which everybody has the one or the other.
struct Knows {
    thinks: bool,
}

impl Strategy for Knows {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let (stacks, us) = (public.starting_stacks(), public.current_player().expect("somebody's turn"));
        let deep = stacks[us] == 10_000 && (0..6).any(|s| s != us && stacks[s] == 10_000 && !public.is_folded(s));
        Book { other: !deep, thinks: self.thinks, ..Book::default() }.action_probs(public, hole, out)
    }
}

impl File for Knows {}

/// A council of the usual kind on `file` and a searcher, as one bot.
fn bot(file: Arc<dyn File>, searcher: Shared) -> Arc<Both> {
    let options = Named::parse("file?salt=1&home=seat&pays=0.06&credit=7.5").expect("options").options;
    Arc::new(Both::new(Arc::new(Council::new(file, options)), searcher).expect("a fixed council"))
}

fn plain(other: bool) -> Arc<Both> {
    let book = |thinks| Book { other, thinks, ..Book::default() };
    bot(Arc::new(book(false)), Arc::new(book(true)))
}

/// The bot on a shelf with these books: for how many big blinds each is, and whether it is the other one. And who counts what each was asked.
fn on_a_shelf(books: &[(u32, bool)]) -> (Arc<Both>, Vec<Arc<AtomicU64>>) {
    let asked: Vec<Arc<AtomicU64>> = books.iter().map(|_| Arc::default()).collect();
    let book = |i: usize, thinks| Book { other: books[i].1, thinks, asked: if thinks { Arc::default() } else { Arc::clone(&asked[i]) } };
    let table = |i: usize| Table { players: 6, blinds: books[i].0 };
    let files = (0..books.len()).map(|i| (table(i), Arc::new(book(i, false)) as Arc<dyn File>)).collect();
    let searchers = (0..books.len()).map(|i| (table(i), Arc::new(book(i, true)) as Shared)).collect();
    (bot(Arc::new(Depths::<dyn File>::at_tables(files)), Arc::new(Depths::at_tables(searchers))), asked)
}

/// What the bot did in a hand, whose word each move was, and all its notes after it.
#[derive(Clone, Debug, Default, PartialEq)]
struct Hand {
    moves: Vec<(Action, From)>,
    notes: Vec<(u32, String)>,
}

struct Watched {
    bot: Seated,
    moves: Vec<(Action, From)>,
    hands: Arc<Mutex<Vec<Hand>>>,
}

impl Player for Watched {
    fn begin_session(&mut self, session: u64) {
        Player::begin_session(&mut self.bot, session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        Player::begin_hand(&mut self.bot, view);
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let action = self.bot.act(view);
        self.moves.push((action, self.bot.from()));
        action
    }
    fn end_hand(&mut self, view: &View<'_>) {
        Player::end_hand(&mut self.bot, view);
        let mut notes: Vec<(u32, String)> = self.bot.adviser().notes().iter().map(|(&about, x)| (about, x.line())).collect();
        notes.sort();
        self.hands.lock().unwrap().push(Hand { moves: std::mem::take(&mut self.moves), notes });
    }
}

/// Five of the simulator's tuning bots of all sorts.
const ALL_SORTS: [&str; 5] = ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"];
/// Two who come along with nearly everything and three who hardly ever do: many rivers of two against somebody who isn't like us.
const TWO_STAY: [&str; 5] = ["sim:station", "sim:nit", "sim:nit#2", "sim:nit#3", "sim:station#2"];

/// The hands `cards` of a session against [`ALL_SORTS`]. `table(h)` is what everybody has in hand `h`.
fn session(bot: &Arc<Both>, number: u64, cards: std::ops::Range<u64>, table: &dyn Fn(u64) -> [Chips; 6]) -> Vec<Hand> {
    against(&ALL_SORTS, bot, number, cards, table)
}

fn against(five: &[&str; 5], bot: &Arc<Both>, number: u64, cards: std::ops::Range<u64>, table: &dyn Fn(u64) -> [Chips; 6]) -> Vec<Hand> {
    let hands = Arc::<Mutex<Vec<Hand>>>::default();
    let watched = Watched { bot: Seated::new(Arc::clone(bot)), moves: vec![], hands: Arc::clone(&hands) };
    let mut players: Vec<Box<dyn Player>> = vec![Box::new(watched)];
    let others = five.map(|name| arena::simbots::agent(name).expect("a bot"));
    players.extend(others.iter().map(Agent::player));
    players.iter_mut().for_each(|p| p.begin_session(number));
    let mut decisions = Decisions::new();
    for h in cards {
        let seed = mix(mix(1_320_776, number), h);
        let config = Config::new(&table(h), 50, 100, 0, h as usize % 6).expect("a table");
        let seeds: [u64; 6] = std::array::from_fn(|seat| mix(seed, 100 + seat as u64));
        let hand = play_hand_known(&config, &Rake::NONE, Deal::from_seed(seed, 6, 0), &mut players, &seeds, &[0, 1, 2, 3, 4, 5], &mut decisions).expect("a deal");
        assert_eq!(hand.illegal[0], 0, "session {number}, hand {h}");
    }
    drop(players);
    Arc::try_unwrap(hands).expect("nobody else holds it").into_inner().unwrap()
}

const FIFTY: [Chips; 6] = [5_000; 6];
const HUNDRED: [Chips; 6] = [10_000; 6];

/// Every hand another table: all with 50, all with 100, or each seat its own.
fn mixed(number: u64) -> impl Fn(u64) -> [Chips; 6] {
    move |h| match mix(number, h) % 4 {
        0 => FIFTY,
        1 => HUNDRED,
        _ => std::array::from_fn(|seat| [5_000, 10_000][(mix(h, 7 + seat as u64) % 2) as usize]),
    }
}

fn spoke(hands: &[Hand]) -> usize {
    hands.iter().flat_map(|h| &h.moves).filter(|x| x.1 == From::Council).count()
}

#[test]
fn with_one_book_it_is_the_bot_on_the_plain_file() {
    let (shelf, plain) = (on_a_shelf(&[(100, false)]).0, plain(false));
    let mut words = 0;
    for number in 0..8 {
        let (a, b) = (session(&shelf, number, 0..60, &mixed(number)), session(&plain, number, 0..60, &mixed(number)));
        assert_eq!(a, b, "session {number}");
        assert!(a.iter().all(|h| h.notes.len() == 5), "it keeps notes about all five");
        words += spoke(&a);
    }
    println!("{words} words of the council");
    assert!(words > 10, "the council did have something to say: {words}");
}

/// Hands that both books could play: whichever was asked, the notes after each hand are the same, and so is every move.
#[test]
fn whichever_book_was_asked_the_notes_are_one_set() {
    let plain = plain(false);
    for books in [&[(50, false), (100, false)][..], &[(20, false), (60, false), (120, false)]] {
        let (shelf, asked) = on_a_shelf(books);
        for number in 20..24 {
            assert_eq!(session(&shelf, number, 0..60, &mixed(number)), session(&plain, number, 0..60, &mixed(number)), "session {number}");
        }
        let asked: Vec<u64> = asked.iter().map(|x| x.load(Relaxed)).collect();
        assert!(asked[asked.len() - 2..].iter().all(|&x| x > 10_000), "two books had the work: {asked:?}");
    }
}

/// Two books that differ are one file that knows its table, in every move of ours, in every word of the council and in every digit of the notes.
#[test]
fn two_books_are_one_file_that_knows_its_table() {
    let (shelf, _) = on_a_shelf(&[(50, true), (100, false)]);
    let knows = bot(Arc::new(Knows { thinks: false }), Arc::new(Knows { thinks: true }));
    let alone = [plain(false), plain(true)];
    let mut others = [0, 0];
    for number in 40..46 {
        let hands = session(&shelf, number, 0..60, &mixed(number));
        assert_eq!(hands, session(&knows, number, 0..60, &mixed(number)), "session {number}");
        for (other, bot) in others.iter_mut().zip(&alone) {
            *other += (hands.last() != session(bot, number, 0..60, &mixed(number)).last()) as usize;
        }
    }
    assert_eq!(others, [6, 6], "and neither of the two books alone");
}

/// The logarithms in a line of notes of how well our file and every model foretold the player: what it learned, without its accounts.
fn learned(line: &str) -> Vec<f64> {
    let numbers: Vec<f64> = line.split_whitespace().map(|x| x.parse().expect("a number")).collect();
    let models = Council::new(Arc::new(Book::default()), Named::parse("file?salt=1&home=seat").expect("options").options).library().iter().flatten().count();
    numbers[1..2 + models].to_vec()
}

/// What it learned about somebody with 100 big blinds counts when they come back with 50, and the other way round: after the first hand at the other table it
/// knows all it knew before and, on top, what that hand alone would have taught it.
#[test]
fn what_it_learned_at_one_table_counts_at_the_other() {
    let (shelf, _) = on_a_shelf(&[(50, true), (100, false)]);
    for (first, then) in [(HUNDRED, FIFTY), (FIFTY, HUNDRED)] {
        let mut compared = 0;
        for number in 60..68 {
            let table = |h: u64| if h < 40 { first } else { then };
            let all = session(&shelf, number, 0..41, &table);
            let alone = session(&shelf, number, 40..41, &table);
            if all[40].moves != alone[0].moves {
                // It knew enough to play the hand differently, so the hand is another one.
                continue;
            }
            for ((before, after), one) in all[39].notes.iter().zip(&all[40].notes).zip(&alone[0].notes) {
                assert!(before.0 == after.0 && before.0 == one.0);
                let [before, after, one] = [before, after, one].map(|x| learned(&x.1));
                assert!(before.iter().zip(&after).zip(&one).all(|((before, after), one)| (before + one - after).abs() < 1e-9));
                assert!(before.iter().any(|x| x.abs() > 1.0), "forty hands do say something");
                compared += one.iter().any(|&x| x != 0.0) as usize;
            }
        }
        println!("{first:?} then {then:?}: {compared} notes");
        assert!(compared > 15, "{compared}");
    }
}

/// A council that is open for whoever isn't like us, and one searcher for each of these books that really thinks, on the river. With `how` the council tells
/// them what the others hold.
fn telling(books: &[(u32, bool)], how: Option<&str>) -> Arc<Both> {
    let options = Named::parse("file?salt=1&home=seat").expect("options").options;
    let table = |blinds| Table { players: 6, blinds };
    let settings = Settings { river_iterations: 20, blind: 0.2, ..Settings::default() };
    let menus = Arc::new(abstract_game::TableMenus::by_name("six-lean").expect("a menu"));
    let searcher = |other| -> Arc<Searcher> {
        let book: Shared = Arc::new(Book { other, ..Book::default() });
        Arc::new(Over::new(book, menus.clone(), settings.clone(), Default::default(), false).expect("settings"))
    };
    let files: Vec<_> = books.iter().map(|x| (table(x.0), Arc::new(Book { other: x.1, ..Book::default() }) as Arc<dyn File>)).collect();
    let mut searchers: Vec<_> = books.iter().map(|x| (table(x.0), searcher(x.1))).collect();
    let how = how.map(|how| Telling::parse(how).expect("how"));
    Arc::new(match (how, files.len()) {
        (Some(how), 1) => Both::telling(Arc::new(Council::new(Arc::clone(&files[0].1), options)), searchers.remove(0).1, how).expect("a fixed council"),
        (Some(how), _) => Both::telling_each(Arc::new(Council::new(Arc::new(Depths::at_tables(files)), options)), Depths::at_tables(searchers), how).expect("a fixed council"),
        (None, _) => Both::new(Arc::new(Council::new(Arc::new(Depths::at_tables(files)), options)), Arc::new(Depths::at_tables(searchers))).expect("a fixed council"),
    })
}

/// The council tells the searchers of a shelf what the others hold as it tells the one on a plain file: copies of one book are that file at any table, and of
/// two books each is its own file where everybody has its stack. The word does change moves.
#[test]
fn every_book_hears_the_councils_word() {
    let [one, other] = [false, true].map(|other| telling(&[(100, other)], Some("posterior@river")));
    let copies = telling(&[(50, false), (100, false)], Some("posterior@river"));
    let two = telling(&[(50, true), (100, false)], Some("posterior@river"));
    let silent = telling(&[(50, true), (100, false)], None);
    let play = |bot: &Arc<Both>, number, table: &dyn Fn(u64) -> [Chips; 6]| against(&TWO_STAY, bot, number, 0..90, table);
    let (mut told, mut rivers) = (0, 0);
    for number in 80..82 {
        assert_eq!(play(&copies, number, &mixed(number)), play(&one, number, &mixed(number)), "session {number}");
        for (alone, stacks) in [(&other, FIFTY), (&one, HUNDRED)] {
            let (hands, without) = (play(&two, number, &|_| stacks), play(&silent, number, &|_| stacks));
            assert_eq!(hands, play(alone, number, &|_| stacks), "session {number}, {stacks:?}");
            rivers += hands.iter().filter(|h| h.moves.len() > 3).count();
            told += hands.iter().zip(&without).filter(|(a, b)| a.moves != b.moves).count();
        }
    }
    println!("{rivers} hands with more than three moves of ours, {told} hands otherwise with the word");
    assert!(told > 0, "the word changes something: {told} of {rivers}");
}

/// A small file for six with so many big blinds, in `dir`.
fn small_file(tables: &Path, dir: &Path, blinds: u32, menu: &str) -> PathBuf {
    let training = Training { threads: 2, ..Training::default() };
    let spec = TableSpec { players: 6, stack_bb: blinds, menu: menu.into(), abstraction: tables.into(), training, ante: 0, rake: Default::default(), limp: None, share: None };
    let mut run = TableRun::open_with(spec, &dir.join(format!("run-{blinds}")), Arc::new(Buckets::load(tables).unwrap())).unwrap();
    run.train(5_000, None).unwrap();
    let path = dir.join(format!("{blinds}.bps"));
    run.export().unwrap().file.save(&path).unwrap();
    path
}

const MENU: &str = "spec:pre_hu=2.5x,a/3x,a/a pre_mw=2.5x,a/3x,a/a open_sb=2.5x,a limp=none flop_hu=1 flop_mw=~ turn_hu=1 turn_mw=~ river_hu=1 river_mw=~";
const FOREIGN: &str = "spec:pre_hu=2x,a/4.3x,a/a pre_mw=2x,a/4.3x,a/a open_sb=2x,a limp=none flop_hu=1 flop_mw=~ turn_hu=1 turn_mw=~ river_hu=1 river_mw=~";

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn a_shelf_by_its_name() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES").map(PathBuf::from) else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = std::env::temp_dir().join(format!("shelf-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    [50, 100].iter().for_each(|&blinds| assert!(small_file(&tables, &dir, blinds, MENU).exists()));
    // A mend for 100 blinds that goes all in after an open to 2.
    let all_in = Answers { actions: vec![Action::Fold, Action::RaiseTo(10_000)], chances: [0.0, 1.0].repeat(169) };
    Patch::new(MENU, FOREIGN, [(vec![200], all_in)].into_iter().collect()).unwrap().save(&dir.join("a.patch")).unwrap();
    let (here, words) = (dir.display(), format!("tables={}&read=never-all-in&map=1", tables.display()));
    let list = |name: &str, books: &[&str]| std::fs::write(dir.join(name), format!("# a list\n{}\n", books.join("\n"))).unwrap();
    let (fifty, hundred) = (format!("blueprint:{{here}}/50.bps?{words}"), format!("patched:blueprint:{{here}}/100.bps?{words}|{{here}}/a.patch"));
    list("one", &[&hundred]);
    list("two", &[&hundred, &fifty]);
    list("twice", &[&hundred, &hundred]);
    // The first book has thinking words of its own.
    let own = "over:streets=turn+river&iters=30/30";
    list("own", &[&format!("{own}@{hundred}"), &fifty]);
    list("nobody", &["blueprint:{here}/none.bps"]);

    let (council, over) = ("salt=1&home=seat&pays=0.06&credit=7.5", "over:streets=river&iters=40/40");
    let plain = |blinds: u32, mend: &str| {
        let file = format!("{here}/{blinds}.bps?{words}");
        let searcher = if mend.is_empty() { format!("{over}@blueprint:{file}") } else { format!("{over}@patched:blueprint:{file}|{here}/{mend}") };
        format!("both:council:{file}{}&{council}|{searcher}", if mend.is_empty() { String::new() } else { format!("&patch={here}/{mend}") })
    };
    let shelf = |name: &str| format!("both:council:shelf:{here}/{name}?{council}|{over}@shelf:{here}/{name}");
    let open = |name: &str| search::agents::both_named(name, 0).expect("a whole bot").unwrap_or_else(|e| panic!("{e}"));
    let evenings = |bot: &str, stacks: [Chips; 6]| {
        let bot = open(bot);
        (90..92).map(|number| session(&bot, number, 0..40, &|_| stacks)).collect::<Vec<_>>()
    };
    let (at_50, at_100) = (evenings(&plain(50, ""), FIFTY), evenings(&plain(100, "a.patch"), HUNDRED));
    assert_eq!(evenings(&shelf("one"), HUNDRED), at_100);
    assert_eq!(evenings(&shelf("two"), HUNDRED), at_100);
    assert_eq!(evenings(&shelf("two"), FIFTY), at_50);
    assert_ne!(evenings(&shelf("one"), FIFTY), at_50, "the book for 100 says something else there");
    let with_own = evenings(&plain(100, "a.patch").replace(over, own), HUNDRED);
    assert_ne!(with_own, at_100, "the other words think otherwise");
    assert_eq!(evenings(&shelf("own"), HUNDRED), with_own);
    assert_eq!(evenings(&shelf("own"), FIFTY), at_50, "and the book beside it thinks with the shelf's words");
    assert!(at_100.iter().flatten().any(|h| !h.moves.is_empty()));

    // Five at the table: the shelf is shown the empty chair as the plain file is.
    let mut five = State::from_seed(&Config::new(&[10_000; 5], 50, 100, 0, 0).expect("a table"), 1_320_776_900);
    let (on_shelf, alone) = (search::agents::strategy(&shelf("two")), search::agents::strategy(&plain(100, "a.patch")));
    for action in [Action::Fold, Action::RaiseTo(250), Action::Fold] {
        let [a, b] = [&on_shelf, &alone].map(|x| {
            let mut out = ActionProbs::new();
            x.as_ref().unwrap_or_else(|e| panic!("{e}")).strategy.action_probs(&PublicState::new(&five), five.hole_cards(five.current_player().expect("somebody")), &mut out);
            out.as_slice().to_vec()
        });
        assert_eq!(a, b);
        five.apply(action).expect("a move");
    }

    // Every name that ends in a shelf opens, as an agent and as a strategy, and says what the mend says where it belongs.
    let after = |stacks: &[Chips; 6]| {
        let mut s = State::from_seed(&Config::new(stacks, 50, 100, 0, 0).expect("a table"), 1_320_776_900);
        s.apply(Action::RaiseTo(200)).expect("a move");
        s
    };
    for name in [format!("shelf:{here}/two"), format!("shelf:{here}/own"), format!("{over}@shelf:{here}/two"), format!("council:shelf:{here}/own?{council}"), shelf("two")] {
        assert!(search::agents::agent(&name, 0, &Rake::NONE).is_ok(), "{name}");
        let read = search::agents::strategy(&name).unwrap_or_else(|e| panic!("{e}")).strategy;
        for (stacks, mended) in [(HUNDRED, true), (FIFTY, false)] {
            let (s, mut probs) = (after(&stacks), ActionProbs::new());
            read.action_probs(&PublicState::new(&s), s.hole_cards(s.current_player().unwrap()), &mut probs);
            assert_eq!(probs.as_slice() == [(Action::RaiseTo(10_000), 1.0)], mended, "{name}: {probs:?}");
        }
    }

    let why = |name: String| search::agents::agent(&name, 0, &Rake::NONE).err().unwrap_or_else(|| panic!("{name} opened"));
    assert!(why(shelf("twice")).contains("two books for 6 players with 100"));
    assert!(why(shelf("nobody")).contains("none.bps"));
    assert!(why(shelf("missing")).contains("missing"));
    assert!(why(format!("council:shelf:{here}/two?{council}&tables={here}")).contains("beside each book"));
    assert!(why(format!("council:shelf:{here}/two?{council}&patch={here}/a.patch")).contains("beside each book"));
    assert!(why(format!("both:council:shelf:{here}/two?{council}|{over}@shelf:{here}/one")).contains("one and the same shelf"));
    assert!(why(format!("both:council:shelf:{here}/two?{council}|{over}@blueprint:{here}/100.bps?{words}")).contains("one and the same shelf"));
    std::fs::remove_dir_all(&dir).expect("the folder goes");
}

/// The two bots of the exam of 30 December 2026 (`docs/research/runs/exam/told/settings.json`), whole, each with FILE and MEND where a file and its mend stand.
const NEXT: &str = "both:hands=posterior@river:council:FILE&patch=MEND&COUNCIL&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree\
                    &pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off|over:SEARCH&unless=lost@patched:blueprint:FILE|MEND";
const SAFE: &str = "both:hands=posterior@river:council:FILE&patch=MEND&COUNCIL&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree\
                    &pull=1:1:0.03&rise=0.02&ahead=12:2&trust=10:0.15|over:SEARCH&unless=lost@patched:blueprint:FILE|MEND";
const COUNCIL: &str = "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat";
const SEARCH: &str = "streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01";

/// A menu with a bet where three or more are in, too.
const MANY: &str = "spec:pre_hu=2.5x,a/3x,a/a pre_mw=2.5x,a/3x,a/a open_sb=2.5x,a limp=none flop_hu=1 flop_mw=1 turn_hu=1 turn_mw=1 river_hu=1 river_mw=~";

/// Both of them on a shelf with books for 50, 100 and 200 big blinds, and the first also with everything that came after them: thinking where three and more
/// are in (`many=`), and two more words for how a file reads a bet. With each of these stacks not one move and not one note differs from the bot's on the plain
/// file for them.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_whole_bots_on_a_shelf() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES").map(PathBuf::from) else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = std::env::temp_dir().join(format!("shelf-whole-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let here = dir.display();
    let depths = [50, 100, 200];
    for blinds in depths {
        assert!(small_file(&tables, &dir, blinds, MANY).exists());
        let all_in = Answers { actions: vec![Action::Fold, Action::RaiseTo(100 * blinds)], chances: [0.5, 0.5].repeat(169) };
        Patch::new(MANY, FOREIGN, [(vec![200], all_in)].into_iter().collect()).unwrap().save(&dir.join(format!("{blinds}.patch"))).unwrap();
    }
    let file = |blinds: u32, read: &str| format!("{here}/{blinds}.bps?tables={}&read=never-all-in+near-all-in+tiny-first{read}&map=1", tables.display());
    let mend = |blinds: u32| format!("{here}/{blinds}.patch?from=1.6");
    let open = |name: &str| search::agents::both_named(name, 0).expect("a whole bot").unwrap_or_else(|e| panic!("{e}"));
    // Two gears on a shelf are two searchers for each book; the high one as soon as there is a hand on the notes.
    let geared = NEXT.replace("both:", "both:gear=unsure/1000000/1/blind-river=0.05&step=4:");
    let pieces = "&many=100/200&more-turn=b0.25&more-river=b0.25";
    for (bot, think, read) in [(NEXT, "", ""), (SAFE, "", ""), (NEXT, "&many=100/200", "+small-folds-many+big-between"), (&geared, pieces, "")] {
        let books = depths.map(|blinds| format!("patched:blueprint:{}|{}\n", file(blinds, read), mend(blinds)));
        std::fs::write(dir.join("books"), books.concat()).unwrap();
        let whole = bot.replace("COUNCIL", COUNCIL).replace("SEARCH", &format!("{SEARCH}{think}"));
        let shelf = whole.replace("council:FILE&patch=MEND&", "council:shelf:LIST?").replace("@patched:blueprint:FILE|MEND", "@shelf:LIST");
        let shelf = open(&shelf.replace("LIST", &format!("{here}/books")));
        for blinds in depths {
            let plain = open(&whole.replace("FILE", &file(blinds, read)).replace("MEND", &mend(blinds)));
            let started = std::time::Instant::now();
            let [a, b] = [&shelf, &plain].map(|bot| session(bot, 95, 0..HANDS, &|_| [100 * blinds; 6]));
            let (moves, late) = (a.iter().map(|h| h.moves.len()).sum::<usize>(), a.iter().filter(|h| h.moves.len() > 1).count());
            println!("{blinds} blinds: {moves} moves, {late} hands with more than one, {} words of the council, {:.0?}", spoke(&a), started.elapsed());
            assert_eq!(a, b, "{blinds} blinds");
            assert!(moves > 10);
        }
    }
    assert!(search::gears::asked()[1] > 0, "the high gear thought, too");
    std::fs::remove_dir_all(&dir).expect("the folder goes");
}

/// How many hands of a session the whole bots play at each depth.
const HANDS: u64 = 24;
