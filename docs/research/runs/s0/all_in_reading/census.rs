//! How much could still be won at the weak tables, and which of the council's steps leaves it there: a **measurement**.
//!
//! ```text
//! room --file 'FILE?tables=DIR&map=1' --arms 'see=truth&hedge=0,salt=1&home=seat&agree=off&margin=0&hedge=0&gate=off'
//!     --table formula|amateur|learned|loose|gut|folk|G|T|D|R --tables N --seed N [--first K] [--sessions N] [--hands 300]
//!     [--price 60] [--threads 4] [--out ROWS] [--moves MOVES] [--diary DIARY]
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
//! - **`file=PATH`**: that file alone in every hand, on the same card groups as `--file`. Its chips count, and nothing of it is priced.
//! - **Somebody who sees more than anybody at a table can** (`see=`). `see=truth` knows the strategies of the very five who sit
//!   there, never their cards. `see=maker` has 200 others from the same maker and finds out who fits, as the council does.
//!   Hands are read, moves are played out and one is chosen as in the council, by `margin=`, `deals=` and `hedge=`. **These are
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
//! `--out` gets a row for each session and arm, `--moves` one for each move that isn't the file's. `--diary` gets the same moves of every arm that has the
//! word `diary=X`, with what the council believed when it chose, what it says asked anew on X times the deals, and what the price is made of.
//! `docs/research/runs/council/room/room.py` reads both.

use std::cell::RefCell;
use std::collections::{BTreeMap, HashMap};
use std::io::Write;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use blueprint::seat::visible_state;
use council::agent::{agent, Council, Named, Options, Trial};
use council::cards::{mask, OnBoard, Starts, HANDS};
use council::diary;
use council::dice::Dice;
use council::fixed::{judge_by, spot, turned, Asked, Candidate, Clock, Followed, Others, Weighing};
use council::models::{Kind, Model, OpenBook};
use council::people::{self, Moods, Person, Source};
use council::second;
use council::spot::{Did, SEATS};
use council::File;
use exam::open_book::{hands, Open};
use folk::past::{entered, Past};
use gut::Gut;
use lbr::ActionProbs;
use nlhe::{Action, Config, EvalRanker, State};
use nlhe::Rng;

#[path = "players/own.rs"]
mod own;
#[path = "../tests/common/toy.rs"]
mod toy;

impl File for toy::Toy {}

/// A strategy file, or `toy`: the small one by formula that the tests use.
fn open(name: &str) -> Arc<dyn File> {
    if name == "toy" {
        return Arc::new(toy::Toy);
    }
    Named::parse(name).and_then(|named| named.open_file()).unwrap_or_else(|e| panic!("{name}: {e}"))
}

/// The hands of a session where its three parts begin: before 30 hands, 100, and the rest.
const PARTS: [u64; 3] = [0, 30, 100];
/// Others of the same maker.
const CROWD: u64 = 200;
/// Of them asked about each player, as many as a council asks of a kind.
const ASKED: usize = 12;
/// The council's own floors: what a hand, and a move with the cards shown, can say at most (`council::notes`).
const LEAST_HAND: f64 = 1e-3;
const LEAST_SHOWN: f64 = 0.02;
const SALT: u64 = 1;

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

    /// The five as open books.
    fn truth(&self, session: u64) -> Vec<Model> {
        match self.own {
            Some(maker) => own::truth(maker, self.seed, session),
            None if self.folk => self.folk(session).iter().map(|x| exactly(x)).collect(),
            None => self.open(session).into_iter().map(|x| Model::Open(Arc::new(Book(x)))).collect(),
        }
    }

    fn agents(&self, session: u64) -> Vec<Agent> {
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
    weighing: Weighing,
}

struct SeerSeated {
    seer: Arc<Seer>,
    five: Vec<Model>,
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
        self.five = self.seer.tables.truth(session);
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
            // Before the flop the suits don't count, as in the council.
            let starts = Starts::get();
            let hand = if s.board().is_empty() { starts.stands[starts.start[starts.at(view.hole())] as usize] } else { view.hole() };
            let asked = [Asked { hand, homes: vec![home] }];
            let clock = Clock::default();
            let seed = council::dice::mix(SALT, spot(&s));
            let answers = judge_by(&s, &others, &[0], &asked, &mut followed, seer.plain.file(), &seer.weighing, seed, &clock);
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
        if self.seer.crowd.is_empty() {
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
fn arm(words: &str, name: &str, file: &Arc<dyn File>, tables: Tables, crowd_seed: u64) -> (Agent, Option<Council>) {
    if let Some(path) = words.strip_prefix("file=") {
        return (agent(words, Arc::new(alone(beside(name, path)))), None);
    }
    let (trial, rest) = Trial::split(words).unwrap_or_else(|e| panic!("{e}"));
    let see = rest.split('&').find_map(|x| x.strip_prefix("see="));
    let word = |key: &str| rest.split('&').find_map(|x| x.strip_prefix(key));
    let people = lent(word("net="), word("people=").map_or(people::PEOPLE, |x| x.parse().expect("people=: a number")));
    let rest: Vec<&str> = rest.split('&').filter(|x| !["see=", "net=", "people="].iter().any(|key| x.starts_with(key))).collect();
    // The letter P only leads to people if somebody lends them or the council has its own, so the kinds are read here, and with them W's folder.
    let options = |text: &str| {
        let ours = |x: &str| x.starts_with("wrong=") || x.starts_with("kinds=") && x != "kinds=none";
        let (kinds, words): (Vec<&str>, Vec<&str>) = text.split('&').partition(|x| ours(x));
        let words = format!("file?{}", words.join("&"));
        let named = Named::parse(&words).unwrap_or_else(|e| panic!("{text}: {e}"));
        let (second, mut options) = (named.second.map(|(path, pays, gate)| (beside(name, path.to_str().expect("a path")), pays, gate)), named.options);
        for x in kinds {
            match x.split_once('=') {
                Some(("wrong", folder)) => options.wrong = Some(folder.into()),
                Some((_, letters)) => options.kinds = Kind::of_letters(letters).unwrap_or_else(|e| panic!("{text}: {e}")),
                None => unreachable!("both have a ="),
            }
        }
        assert_eq!(options.kinds.contains(&Kind::Wrong), options.wrong.is_some(), "{text}: kind W and wrong=DIR go together");
        (options, second)
    };
    let (ours, second) = options(&rest.join("&"));
    let Options { hedge, .. } = ours;
    let Some(see) = see else {
        let council = Council::with_people(Arc::clone(file), ours, people.as_ref()).on_trial(trial);
        let Some((second, pays, gate)) = second else { return (agent(words, Arc::new(council)), None) };
        return (agent(words, Arc::new(council.with_second(Arc::clone(&second), pays, gate))), Some(alone(second)));
    };
    let crowd = match see {
        "truth" => vec![],
        "maker" => tables.crowd(crowd_seed),
        _ => panic!("see=truth or see=maker"),
    };
    let weighing = Weighing { agree: true, margin: trial.margin, hedge, keep: 0.0, deals: trial.deals, allowed: trial.allowed };
    let plain = Arc::new(alone(Arc::clone(file)));
    let seer = Arc::new(Seer { plain, tables, crowd: Arc::new(crowd), weighing });
    let agent = Agent::new(words, move || {
        let seer = Arc::clone(&seer);
        Box::new(SeerSeated { seer, five: vec![], notes: HashMap::new(), pasts: HashMap::new(), followed: Followed::default(), probs: ActionProbs::new() })
    });
    (agent, None)
}

/// Counts the time an arm thinks, and its moves.
#[derive(Default)]
struct Clocked {
    nanos: AtomicU64,
    moves: AtomicU64,
}

struct Timed(Box<dyn Player>, Arc<Clocked>);

impl Timed {
    fn timed<T>(&mut self, f: impl FnOnce(&mut Box<dyn Player>) -> T) -> T {
        let from = Instant::now();
        let out = f(&mut self.0);
        self.1.nanos.fetch_add(from.elapsed().as_nanos() as u64, Ordering::Relaxed);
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
        self.timed(|p| p.act(view))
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
struct Priced {
    chips: [i64; 2],
    /// Play-outs in which the pot was ours just as it is.
    at_once: [u64; 2],
}

/// By `files` each: who plays on for us after the first of the two moves, and after the second. No move: that file makes this one too, by its own dice.
fn price(s: &State, moves: [Option<Action>; 2], seeds: u64, n: u64, files: [&Council; 2], others: &mut Rest<'_>, ids: &[u32]) -> Priced {
    let us = s.current_player().expect("our turn");
    let mut all = Priced { chips: [0; 2], at_once: [0; 2] };
    let pot = diary::at_once(s, us) as i64;
    let mut probs = ActionProbs::new();
    for k in 0..n {
        let seed = mix(seeds, k);
        let mut dice = Dice::new(seed);
        let mut deal = *s.deal();
        let mut used = deal.hole.iter().fold(mask(s.board()), |m, h| m | mask(h));
        deal.board[s.board().len()..].iter_mut().for_each(|c| *c = dice.card(&mut used));
        let dealt = s.with_deal(deal).expect("different cards");
        for (which, action) in moves.into_iter().enumerate() {
            let mut at = dealt.clone();
            let mut moods = if let Rest::Moody(all) = others { copies(all) } else { vec![] };
            if let Some(action) = action {
                at.apply(action).expect("a legal move");
            }
            while let Some(p) = at.current_player() {
                let view = View::new(&at, p, mix(seed, 7 + p as u64));
                let action = match others {
                    _ if p == us => files[which].home(&view, &at, &mut probs),
                    Rest::Same(all) => all[ids[p] as usize - 1].act(&view),
                    Rest::Moody(_) => moods[p].as_mut().expect("a player").act(&view.with_ids(ids)),
                };
                at.apply(action).expect("a legal move");
            }
            let chips = at.payouts(&EvalRanker).expect("the hand is over")[us] as i64;
            all.chips[which] += chips;
            all.at_once[which] += (chips == pot) as u64;
        }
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
    charged: [u64; 2],
    idle: u64,
    booked: f64,
    /// Chips that the second file's hands are worth more than the same hands by our own file, before the council changes a move.
    switched: f64,
}

/// F, X, C, or R with the chips it raises to.
fn word(action: Action) -> String {
    match action {
        Action::Fold => "F".into(),
        Action::Check => "X".into(),
        Action::Call => "C".into(),
        Action::RaiseTo(to) => format!("R{to}"),
    }
}

/// What part of the pot our hand gets on average if everybody still in holds any two cards.
fn any_two(s: &State, us: usize, seed: u64) -> f64 {
    let mut dice = Dice::new(seed);
    let (mut got, all) = (0.0, 300);
    for _ in 0..all {
        let mut used = mask(s.board()) | mask(&s.hole_cards(us));
        let mut board = s.board().to_vec();
        while board.len() < 5 { board.push(dice.card(&mut used)); }
        let rank = |hole: [nlhe::Card; 2]| { let mut c = board.clone(); c.extend(hole); nlhe::HandRanker::rank7(&EvalRanker, &c.try_into().expect("seven cards")) };
        let ours = rank(s.hole_cards(us));
        let (mut best, mut same) = (true, 1.0);
        for p in (0..6).filter(|&p| p != us && !s.is_folded(p)) {
            let _ = p;
            let r = rank([dice.card(&mut used), dice.card(&mut used)]);
            if r > ours { best = false }
            if r == ours { same += 1.0 }
        }
        if best { got += 1.0 / same }
    }
    got / all as f64
}

/// How our file follows the hand to our decision at `s`: `facing` a bet that isn't all in, leaves more than a quarter of the pot behind and was read as all in; `later`: off the tree
/// after such a bet; `behind`: such a bet lies earlier, and the tree goes on; `off`: off the tree for another reason; `on`. And what the last such raiser had left, in chips.
fn misread(file: &blueprint::TableBlueprint<Arc<blueprint::Buckets>>, s: &State) -> (&'static str, f64) {
    let us = s.current_player().expect("our turn");
    let public = lbr::PublicState::new(s);
    let (node, abs, _) = file.walk(&public);
    let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a table");
    let mut real = State::new(&config, *s.deal()).expect("the same cards");
    let (mut found, mut left) = (None, 0.0);
    let last = s.history().iter().rposition(|m| matches!(m.action, Action::RaiseTo(_)));
    // The abstract hand once more, move by move
    let mut paper = State::new(&Config::new(abs.starting_stacks(), abs.small_blind(), abs.big_blind(), abs.ante(), abs.button()).expect("a table"), *abs.deal()).expect("the same cards");
    for (i, m) in s.history().iter().enumerate() {
        if let Some(a) = abs.history().get(i) {
            let seat = a.seat as usize;
            paper.apply(a.action).expect("a legal move");
            if let (Action::RaiseTo(to), Action::RaiseTo(_)) = (m.action, a.action) {
                let p = m.seat as usize;
                let put = to - real.bets()[p];
                let behind = real.stacks()[p] - put;
                if p != us && paper.stacks()[seat] == 0 && behind > 0 && !blueprint::commits(&real, to) {
                    found = Some(i);
                    left = behind as f64;
                }
            }
        }
        real.apply(m.action).expect("a legal move");
    }
    let what = match (found, node) {
        (Some(i), Some(_)) if Some(i) == last && s.history()[i].street == s.street() => "facing",
        (Some(_), None) => "later",
        (Some(_), Some(_)) => "behind",
        (None, None) => "off",
        (None, Some(_)) => "on",
    };
    (what, left / s.big_blind() as f64)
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
    assert!((1_317_721..=1_317_780).contains(&seed) || own::seed(seed) || council::is_ours(seed) || as_folk, "--seed: one of the council's");
    let own = own::maker(&table);
    let folk = table == "folk";
    let five: Vec<Agent> = get("five", "").split(';').filter(|x| !x.is_empty()).map(opponent).collect();
    assert_eq!(table == "files", !five.is_empty(), "--table files and --five go together");
    let tuning = if table == "files" { true } else if folk { folk::Range::Tuning.seeds().contains(&weak) } else if own.is_some() { own::seed(weak) } else { (1_316_601..=1_316_700).contains(&weak) };
    assert!(tuning, "--tables: a tuning seed, or for our own players one of ours");
    let kind = |name: &str| exam::Kind::named(name).unwrap_or_else(|| panic!("--table: no kind {name}"));
    let gut = table == "gut";
    let tables = Tables { kind: (table != "loose" && !gut && !folk && own.is_none() && five.is_empty()).then(|| kind(&table)), own, gut, folk, files: Vec::leak(five), seed: weak };
    let moody = gut || folk;
    let names: Vec<String> = get("arms", "").split(',').filter(|x| !x.is_empty()).map(String::from).collect();
    let clocks: Vec<Arc<Clocked>> = (0..=names.len()).map(|_| Arc::default()).collect();
    let judge = Arc::new(alone(Arc::clone(&file)));
    let looks = { let n = Named::parse(&name).expect("a name"); blueprint::TableBlueprint::open(n.file, n.tables, n.load).expect("our own file").with_read_rules(n.read) };
    let events: Mutex<Vec<String>> = Mutex::default();
    let tally: Mutex<BTreeMap<String, u64>> = Mutex::default();
    let (agents, seconds): (Vec<Agent>, Vec<Option<Council>>) =
        std::iter::once((agent("plain", Arc::clone(&judge)), None)).chain(names.iter().map(|x| arm(x, &name, &file, tables, 1_317_723))).unzip();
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
    let config = SessionConfig {
        first: number("first", "0"),
        hands: number("hands", "300") as u32,
        threads: number("threads", "4") as usize,
        ..SessionConfig::new(seed, number("sessions", "8"))
    };
    let pricing = number("price", "60");
    let counts: Mutex<HashMap<(u64, usize), Count>> = Mutex::default();
    let changes: Mutex<Vec<String>> = Mutex::default();
    let written: Mutex<Vec<String>> = Mutex::default();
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
        (count.second, count.open) = (played.second as u64, played.open as u64);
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
                if x.arm == 0 {
                    let (what, at_raise) = misread(&looks, &at);
                    *tally.lock().unwrap().entry(format!("{} {what}", at.street().index())).or_default() += 1;
                    if what == "facing" || what == "later" {
                        if others.is_empty() && !moody {
                            others = tables.agents(x.session).iter().map(Agent::player).collect();
                        }
                        let home = judge.home(&View::new(&at, us, x.seeds[us]), &at, &mut probs);
                        let legal = at.legal_actions();
                        let owed = at.max_bet() > at.bets()[us];
                        let passive = if owed { Action::Call } else { Action::Check };
                        let mut worth = |a: Option<Action>| a.map(|a| {
                            let mut rest = if moody { Rest::Moody(&moods) } else { Rest::Same(&mut others) };
                            let p = price(&at, [Some(a), Some(home)], mix(mix(x.seeds[us], 62), k as u64), pricing, [&judge; 2], &mut rest, x.ids);
                            (p.chips[0] - p.chips[1]) as f64 / pricing as f64 / bb
                        });
                        let v = [worth(owed.then_some(Action::Fold)), worth(Some(passive)), worth(legal.raise.map(|r| Action::RaiseTo(r.max_to)))];
                        let share = any_two(&at, us, mix(x.seeds[us], 63 + k as u64));
                        let owes = (at.max_bet() - at.bets()[us]).min(at.stacks()[us]) as f64;
                        let cost = owes / (at.pot() as f64 + owes);
                        let live = (0..6).filter(|&p| p != us && !at.is_folded(p)).count();
                        let fold = probs.as_slice().iter().filter(|x| x.0 == Action::Fold).map(|x| x.1).sum::<f64>() / probs.as_slice().iter().map(|x| x.1).sum::<f64>();
                        let show = |v: Option<f64>| v.map_or(String::new(), |v| format!("{v:.4}"));
                        events.lock().unwrap().push(format!("{},{},{k},{what},{},{live},{:.2},{:.2},{:.2},{:.2},{},{fold:.3},{share:.3},{cost:.3},{},{},{},{}", x.session, x.number, at.street().index(),
                            at.pot() as f64 / bb, owes / bb, at.stacks()[us] as f64 / bb, at_raise, word(home), show(v[0]), show(v[1]), show(v[2]), owed as u8));
                    }
                }
                // At our first decision: the whole hand by the second file, against the whole hand by our own.
                if played.second && pricing > 0 && !std::mem::replace(&mut asked, true) {
                    if others.is_empty() && !moody {
                        others = tables.agents(x.session).iter().map(Agent::player).collect();
                    }
                    let mut rest = if moody { Rest::Moody(&moods) } else { Rest::Same(&mut others) };
                    let priced = price(&at, [None; 2], mix(mix(x.seeds[us], 61), k as u64), pricing, [judge, strong], &mut rest, x.ids);
                    count.switched = (priced.chips[0] - priced.chips[1]) as f64 / pricing as f64;
                }
                let home = judge.home(&View::new(&at, us, x.seeds[us]), &at, &mut probs);
                if home != m.action {
                    count.changed += 1;
                    if x.arm > 0 && pricing > 0 {
                        if others.is_empty() && !moody {
                            others = tables.agents(x.session).iter().map(Agent::player).collect();
                        }
                        // The same dice for every arm that comes here.
                        let seed = mix(mix(x.seeds[us], 60), k as u64);
                        let mut rest = if moody { Rest::Moody(&moods) } else { Rest::Same(&mut others) };
                        let priced = price(&at, [Some(m.action), Some(home)], seed, pricing, [judge; 2], &mut rest, x.ids);
                        let chips = (priced.chips[0] - priced.chips[1]) as f64 / pricing as f64;
                        count.priced[part] += chips;
                        let hand = Starts::get().at(at.hole_cards(us));
                        let beats = match at.board() {
                            [] => 1.0 - Starts::get().place[hand],
                            board => OnBoard::new(board).place[hand] as f64,
                        };
                        let file = probs.as_slice();
                        let chance = file.iter().filter(|x| x.0 == m.action).map(|x| x.1).sum::<f64>() / file.iter().map(|x| x.1).sum::<f64>();
                        let most = file.iter().filter_map(|x| if let Action::RaiseTo(to) = x.0 { Some(to) } else { None }).max().unwrap_or(0);
                        let live = (0..6).filter(|&p| p != us && !at.is_folded(p)).count();
                        let line = format!(
                            "{},{},{},{},{live},{},{},{},{},{},{:.3},{:.3},{most},{:.4}",
                            x.arm, x.session, x.number, at.street().index(), at.pot(), at.max_bet(), at.bets()[us], word(home), word(m.action),
                            beats, chance, chips / bb
                        );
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
                            diary_lines.push(format!("{line},{pot:.4},{a:.4},{b:.4},{once:.4},{homes:.4},{},{}", of(&told.then), of(&told.anew)));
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
        if !diary_lines.is_empty() {
            written.lock().expect("no thread has died").append(&mut diary_lines);
        }
        if !lines.is_empty() {
            changes.lock().expect("no thread has died").append(&mut lines);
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
        all.charged = std::array::from_fn(|k| all.charged[k] + count.charged[k]);
        all.idle += count.idle;
        all.booked += count.booked;
        all.switched += count.switched;
    };
    let from = Instant::now();
    assert!(!gut || names.iter().all(|x| !x.contains("see=")), "nobody looks into the blind kind");
    let rows = play_sessions(&config, &arms, &|s| tables.agents(s), &seen).expect("a table");
    let took = from.elapsed().as_secs_f64();
    let counts = counts.into_inner().expect("no thread has died");
    let all: Vec<&str> = std::iter::once("plain").chain(names.iter().map(String::as_str)).collect();
    if let Some(path) = args.get("out") {
        let mut text = String::from("table,tables,seed,session,hands,arm,played,priced,played_1,played_2,played_3,priced_1,priced_2,priced_3,moves,changed,illegal,second,open,charged_p,charged_c,idle,booked,switched\n");
        for row in &rows {
            for (arm, name) in all.iter().enumerate() {
                let c = counts[&(row.session, arm)];
                // Big blinds in the whole session, and in its three parts.
                let parts: Vec<String> = c.played.iter().chain(&c.priced).map(|x| format!("{:.3}", x / bb)).collect();
                let sum = |x: &[f64]| x.iter().sum::<f64>() / bb;
                text += &format!(
                    "{table},{weak},{seed},{},{},{name},{:.3},{:.3},{},{},{},{},{},{},{},{},{},{:.4},{:.3}\n",
                    row.session, config.hands, sum(&c.played), sum(&c.priced), parts.join(","), c.moves, c.changed, row.illegal[arm],
                    c.second, c.open, c.charged[0], c.charged[1], c.idle, c.booked, c.switched / bb
                );
            }
        }
        std::fs::write(path, &text).expect("the rows are written");
    }
    // The pot that is ours if everybody folds, and after each move our chips and how often that happens: by the price, by the council, and by the council anew.
    let more = "at_once,won,won_home,fold,fold_home,gain,error,worth,worth_home,told_fold,told_fold_home,\
                gain_2,error_2,worth_2,worth_home_2,told_fold_2,told_fold_home_2";
    for (path, lines, more) in [("moves", changes, "".to_string()), ("diary", written, format!(",{more}"))] {
        let Some(path) = args.get(path) else { continue };
        let mut out = std::io::BufWriter::new(std::fs::File::create(path).expect("the moves are written"));
        all.iter().enumerate().for_each(|(arm, name)| writeln!(out, "# {arm} {name}").expect("written"));
        writeln!(out, "arm,session,hand,street,live,pot,bet,ours_in,home,move,beats,file_chance,file_most,bb{more}").expect("written");
        let mut lines = lines.into_inner().expect("no thread has died");
        lines.sort();
        lines.iter().for_each(|x| writeln!(out, "{x}").expect("written"));
    }
    let hands_all = rows.len() as u64 * config.hands as u64;
    println!("{hands_all} hands; our decisions by street and how the tree follows them:");
    for (k, n) in tally.into_inner().unwrap() { println!("  {k}: {n}"); }
    if let Some(path) = args.get("events") {
        let mut all = events.into_inner().unwrap();
        all.sort();
        std::fs::write(path, format!("session,hand,move,what,street,live,pot,owes,stack,left,home,fold_chance,share_any_two,price,v_fold,v_passive,v_all_in,owed\n{}\n", all.join("\n"))).expect("the events are written");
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
        let modes = if seconds[arm].is_some() { format!("  switch priced {:+6.2} ± {:5.2}, second file {:4.1}% of the hands, open {:4.1}%", switched.0, switched.1, 100.0 * sum(&|c| c.second) / hands, 100.0 * sum(&|c| c.open) / hands) } else { String::new() };
        println!(
            "{name:75} played {:+7.2} ± {:5.2}  priced {:+7.2} ± {:5.2}  changed {:5.2}%  {ms:7.3} ms a move{modes}",
            played.0, played.1, priced.0, priced.1, 100.0 * sum(&|c| c.changed) / sum(&|c| c.moves)
        );
    }
}
